# 实现同步版 OPD

> 来源：《Happy-LLM：从零开始的大语言模型原理与实践教程》（中文原著），作者 宋志学、邹雨衡等及 [Datawhale 开源社区](https://github.com/datawhalechina/happy-llm)，许可协议 CC BY-NC-SA 4.0（署名—非商业性使用—相同方式共享）。海纳协会做了拆页和排版转换，图片转存站内，省略了参考文献等内容。

## 8.2.4 从头实现同步版 OPD

OPD 配套目录同样提供同步和异步两个独立脚本：

| 文件 | 执行方式 | 用途 |
| --- | --- | --- |
| `01-demo-sync.py` | 同步 | 正文逐段讲解的教学主线 |
| `02-demo-async.py` | 异步 | 并发处理 Student rollout 与 Teacher logprob 请求 |

下面按照 `01-demo-sync.py` 的代码顺序，实现从 DeepMath prompt 到 Student 更新的一轮完整 OPD。

**（1）准备参数与 DeepMath 数据**

脚本默认把数据下载到当前代码目录下的 `datasets/DeepMath-103K`：

```python
SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_DIR = SCRIPT_DIR / "datasets" / "DeepMath-103K"
DEEPMATH_SHARDS = 10
```

`parse_args()` 的参数可以分成四组：

- 数据参数：`dataset_repo`、`dataset_dir`、`num_shards`、`sample_size`；
- 模型参数：Student 基座、LoRA rank、Teacher 基座或 Teacher 权重路径；
- 训练参数：step、batch、group、采样长度、KL 系数与优化器参数；
- 记录参数：SwanLab 项目、实验名和日志模式。

DeepMath-103K 在 ModelScope 上包含 10 个 parquet 分片。`shard_name()` 生成远端文件名，`modelscope_file_url()` 生成下载地址，`download_if_needed()` 先写入临时文件再原子替换，避免中断时留下不完整分片。

数据加载函数把本地 parquet 交给 Hugging Face Datasets，只保留训练需要的 `question` 字段：

```python
def load_deepmath(args: argparse.Namespace):
    shard_paths = []

    for index in range(args.num_shards):
        remote_path = shard_name(index)
        local_path = args.dataset_dir / remote_path
        download_if_needed(
            modelscope_file_url(
                args.dataset_repo,
                args.dataset_revision,
                remote_path,
            ),
            local_path,
            args.force_download,
        )
        shard_paths.append(str(local_path))

    dataset = load_dataset(
        "parquet",
        data_files=shard_paths,
        split="train",
        cache_dir=str(
            args.dataset_dir / ".datasets_cache"
        ),
    )

    if "question" not in dataset.column_names:
        raise ValueError(
            "DeepMath must contain 'question', "
            f"got {dataset.column_names}"
        )

    dataset = dataset.shuffle(seed=args.seed)
    if args.sample_size > 0:
        dataset = dataset.select(
            range(min(args.sample_size, len(dataset)))
        )
    return dataset
```

`--num-shards 1` 适合第一次联调，`--num-shards 10` 会覆盖完整数据集。`--sample-size` 控制加载后实际参与 prompt pool 的样本数。

**（2）把问题渲染成 Student prompt**

OPD 使用 prompt-only 数据，不读取 DeepMath 的参考推理过程。`build_prompt()` 把问题和输出要求交给 Student tokenizer：

```python
def build_prompt(
    tokenizer,
    question: str,
    suffix: str,
    enable_thinking: bool,
) -> list[int]:
    content = (
        question.strip()
        if not suffix
        else f"{question.strip()}\n\n{suffix}"
    )
    messages = [{"role": "user", "content": content}]
    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=enable_thinking,
    )
    return tokenizer.encode(
        prompt,
        add_special_tokens=False,
    )
```

prompt 只渲染一次。Teacher 随后直接评价同一组 token，从而保持两边上下文完全一致。

**（3）创建 Student 与 Teacher**

Student 使用 LoRA training client，Teacher 使用只做前向计算的 sampling client：

```python
service_client = trio.ServiceClient()

training_client = (
    service_client.create_lora_training_client(
        base_model=args.base_model,
        rank=args.lora_rank,
        seed=args.seed,
    )
)
tokenizer = training_client.get_tokenizer()

teacher_client = service_client.create_sampling_client(
    base_model=(
        args.teacher_base_model
        or args.base_model
    ),
    model_path=args.teacher_model_path,
)
```

`teacher_model_path` 可以指向已经保存的 sampler 权重。Teacher 不调用 `forward_backward()` 或 `optim_step()`，它的参数在 OPD 过程中保持固定。

**（4）让 Teacher 评价 Student 的同一条轨迹**

Student rollout 返回 completion token 与旧策略 logprob。Teacher 需要看到 `prompt_ids + completion_ids`，再从返回结果中切出 completion 区间：

```python
def completion_teacher_logprobs(
    teacher_client,
    prompt_ids: list[int],
    completion_ids: list[int],
):
    all_ids = prompt_ids + completion_ids
    all_logprobs = teacher_client.compute_logprobs(
        trio.ModelInput.from_ints(all_ids)
    ).result()

    completion_logprobs = all_logprobs[
        len(prompt_ids):
    ]

    if (
        len(completion_logprobs)
        != len(completion_ids)
        or any(
            value is None
            for value in completion_logprobs
        )
    ):
        raise ValueError(
            "Invalid teacher logprobs "
            "for completion tokens"
        )

    return [
        float(value)
        for value in completion_logprobs
    ]
```

长度检查与 `None` 检查用于保护 token 对齐。通过检查后，第 $t$ 个 Student completion token、Student 旧 logprob 和 Teacher logprob 才能组成同一个训练位置。

**（5）构造逐 token OPD Datum**

OPD 与 GRPO 使用相同的 `importance_sampling` schema，差异位于 advantage。GRPO 为整条 completion 复制一个组内 advantage，OPD 为每个 completion token 写入独立的 reverse-KL advantage：

```python
def build_opd_datum(
    prompt_ids: list[int],
    completion_ids: list[int],
    old_logprobs,
    advantages,
):
    prompt_loss_len = len(prompt_ids) - 1

    input_ids = (
        prompt_ids
        + completion_ids[:-1]
    )
    target_ids = (
        [0] * prompt_loss_len
        + completion_ids
    )
    padded_logprobs = (
        [0.0] * prompt_loss_len
        + list(old_logprobs)
    )
    padded_advantages = (
        [0.0] * prompt_loss_len
        + list(advantages)
    )

    if not (
        len(input_ids)
        == len(target_ids)
        == len(padded_logprobs)
        == len(padded_advantages)
    ):
        raise ValueError(
            "OPD datum fields must "
            "have the same length"
        )

    return trio.Datum(
        model_input=trio.ModelInput.from_ints(
            input_ids
        ),
        loss_fn_inputs={
            "target_tokens": np.asarray(
                target_ids,
                dtype=np.int64,
            ),
            "logprobs": np.asarray(
                padded_logprobs,
                dtype=np.float32,
            ),
            "advantages": np.asarray(
                padded_advantages,
                dtype=np.float32,
            ),
        },
    )
```

右移规则与 GRPO 完全一致。prompt 区间的三个 loss 输入继续使用 0 占位，completion 区间一一放入 Student token、Student old logprob 和该 token 的 OPD advantage。

**（6）生成 Student 轨迹并计算 reverse KL**

每个 step 开始时，代码按 `sampler_refresh_steps` 刷新 Student sampler。默认值为 1，因此每一步都使用最新 Student 权重：

```python
if (
    student_sampler is None
    or step % args.sampler_refresh_steps == 0
):
    student_sampler = (
        training_client
        .save_weights_and_get_sampling_client()
    )
```

同步版依次处理当前 batch 的问题。对每个 prompt，Student 先生成 `group_size` 条轨迹，Teacher 再对每条非空 completion 打分：

```python
result = student_sampler.sample(
    prompt=trio.ModelInput.from_ints(
        prompt_ids
    ),
    num_samples=args.group_size,
    sampling_params=sampling_params,
    return_text=False,
).result()

for sequence in result.sequences:
    completion_ids = sequence.tokens
    if not completion_ids:
        continue

    student_lps = [
        float(value)
        for value in sequence.logprobs
    ]
    teacher_lps = completion_teacher_logprobs(
        teacher_client,
        prompt_ids,
        completion_ids,
    )

    reverse_kl = (
        np.asarray(student_lps)
        - np.asarray(teacher_lps)
    )
    advantages = (
        -args.kl_penalty_coef
        * reverse_kl
    )

    datums.append(
        build_opd_datum(
            prompt_ids,
            completion_ids,
            student_lps,
            advantages,
        )
    )
    reverse_kls.extend(reverse_kl.tolist())
    completion_token_counts.append(
        len(completion_ids)
    )
```

`group_size` 在这里扩大同一 prompt 下的 Student 状态覆盖范围。每条轨迹独立得到 Teacher 信号，不进行 GRPO 式的组内中心化。

**（7）更新 Student、记录指标并保存权重**

收集完整个 batch 后，代码执行一次前向反向和一次优化器更新：

```python
if not datums:
    raise RuntimeError(
        "No OPD datums were built"
    )

fwd_bwd = training_client.forward_backward(
    datums,
    loss_fn="importance_sampling",
)
optim = training_client.optim_step(adam)

fwd_bwd_result = fwd_bwd.result()
optim.result()
```

一次 OPD step 的 `tokens/s` 使用 completion token 总数除以整个 step 的耗时。这个耗时同时包含 Student 采样、Teacher logprob、Student 前向反向、优化器更新以及必要的 sampler 刷新：

```python
completion_tokens_total = int(
    sum(completion_token_counts)
)
metrics = {
    "data/datums": len(datums),
    "data/completion_tokens_mean": float(
        np.mean(completion_token_counts)
    ),
    "data/completion_tokens_total": (
        completion_tokens_total
    ),
    "data/completion_tokens_per_second": (
        completion_tokens_total
        / step_elapsed_time
    ),
    "opd/reverse_kl_mean": float(
        np.mean(reverse_kls)
    ),
    "opd/reverse_kl_std": float(
        np.std(reverse_kls)
    ),
    "train/learning_rate": args.learning_rate,
    "time/step_elapsed_time": step_elapsed_time,
}
```

训练结束后保存 Student 的 sampler 权重：

```python
save_result = (
    training_client
    .save_weights_for_sampler(
        args.save_weights_name
    )
    .result()
)
print(f"Saved weights: {save_result.path}")
```

## 8.2.5 运行同步版与异步版

同步版的一步试验会自动下载一个 DeepMath 分片，并从中抽取最多 20 个 prompt：

```bash
python docs/chapter8/opd/01-demo-sync.py \
    --steps 1 \
    --batch-size 1 \
    --group-size 1 \
    --max-tokens 512 \
    --sample-size 20 \
    --num-shards 1 \
    --swanlab-mode disabled
```

异步版使用相同的算法与参数：

```bash
python docs/chapter8/opd/02-demo-async.py \
    --steps 1 \
    --batch-size 4 \
    --group-size 2 \
    --max-tokens 512 \
    --sample-size 20 \
    --num-shards 1 \
    --swanlab-mode disabled
```

异步 OPD 同时利用两层并发：

| 训练环节 | 同步版 | 异步版 |
| --- | --- | --- |
| 创建 Student / Teacher | 同步 client 接口 | `create_lora_training_client_async()` 与 `create_sampling_client_async()` |
| Student rollout | 逐 prompt 调用 `sample().result()` | batch 内并发 `sample_async()` |
| Teacher 打分 | 逐 completion 调用 `compute_logprobs().result()` | 同一 prompt 内并发 `compute_logprobs_async()` |
| 汇总 batch | 顺序追加 Datum | 两层 `asyncio.gather()` 后统一汇总 |
| Student 更新 | 同步 future + `.result()` | async API 提交后再次 `await` future |
| 程序入口 | `main(args)` | `asyncio.run(main(args))` |

正文只展开同步版，因为它能直接呈现“Student 采样 → Teacher 打分 → reverse KL → Student 更新”的因果顺序。异步版保留同样的 token 对齐、advantage 和优化目标。

示例默认使用 `Qwen/Qwen3.5-4B` 作为 Student，使用 `Qwen/Qwen3.6-27B` 作为 Teacher。实际可用模型应以当前 PyTRIO 服务返回的支持列表为准。训练时应同步观察：

- `opd/reverse_kl_mean`：Student 采样 token 与 Teacher 概率的平均差异；
- `opd/reverse_kl_std`：不同 token 蒸馏信号的离散程度；
- `data/completion_tokens_total`：本 step 完成 Teacher 打分的 token 总量；
- `data/completion_tokens_per_second`：整步 OPD 的有效 completion token 吞吐；
- `trainer/*`：PyTRIO 返回的训练指标；
- 独立任务评测与通用能力评测：确认蒸馏后的真实能力变化。

reverse KL 下降说明 Student 的采样分布正在接近 Teacher。任务正确率仍需通过固定的 held-out 评测确认。出现 loss 波动或能力下降时，应依次检查 token 对齐、Teacher 质量、KL 系数、学习率、sampler 刷新频率和 completion 截断比例。

GRPO 和 OPD 到这里都发生在“模型生成一段回答，外部模块提供训练信号”的单轮结构中。下一节的 Search-R1 会进一步改变轨迹形态：模型在完成回答前可以暂停生成、调用搜索环境、读取 observation，再继续决定下一步动作。
