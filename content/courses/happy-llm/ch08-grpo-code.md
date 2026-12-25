# 实现同步版 GRPO

> 来源：《Happy-LLM：从零开始的大语言模型原理与实践教程》（中文原著），作者 宋志学、邹雨衡等及 [Datawhale 开源社区](https://github.com/datawhalechina/happy-llm)，许可协议 CC BY-NC-SA 4.0（署名—非商业性使用—相同方式共享）。海纳协会做了拆页和排版转换，图片转存站内，省略了参考文献等内容。

## 8.1.5 从头实现同步版 GRPO

本节按照同步版脚本的执行顺序，把一份完整的 GRPO 训练代码拆开说明。配套目录提供两个可以独立运行的文件：

| 文件 | 执行方式 | 用途 |
| --- | --- | --- |
| `01-demo-sync.py` | 同步 | 正文逐段讲解的教学主线 |
| `02-demo-async.py` | 异步 | 并发处理同一 batch 中不同 prompt 的 rollout |

两个文件使用相同的数据、reward、advantage、Datum 和 loss。下面只展开同步版，读者先沿着线性的控制流理解一次完整更新。

**（1）定义训练配置与 rollout 数据**

脚本只保留 PyTRIO 直接提供的 `importance_sampling` 和 `ppo` 两种策略更新 loss：

```python
LOSS_FNS = ("importance_sampling", "ppo")
```

`GRPOConfig` 集中保存模型、采样、优化器和 SwanLab 参数。`RolloutSample` 保存一条 completion 后续训练需要的全部信息：

```python
@dataclass
class RolloutSample:
    """一条采样结果，以及构造 importance_sampling 所需的旧策略 logprobs。"""

    tokens: list[int]
    logprobs: list[float]
    text: str
    reward: float
    advantage: float
```

这里的 `logprobs` 必须来自 rollout 时的 Student。策略更新之后重新计算得到的是新策略 logprob，不能替代旧策略概率。`parse_args()` 将命令行参数转换为 `GRPOConfig`，并通过 `choices=LOSS_FNS` 限定只使用这两个内置 loss。

**（2）加载 GSM8K 并构造 prompt**

GSM8K 的标准答案位于 `####` 后面。模型输出则要求把最终数字写在 `\boxed{}` 中。代码对两侧答案做相同的轻量归一化：

```python
def extract_boxed(text: str) -> str | None:
    """取最后一个 \\boxed{...} 作为模型最终答案。"""
    matches = re.findall(r"\\boxed\{([^}]+)\}", text)
    if not matches:
        return None
    return matches[-1].strip()

def normalize_answer(text: str) -> str:
    """GSM8K 答案只做轻量归一化，避免 1,000 和 1000 被判成不同。"""
    return text.replace(",", "").strip().rstrip(".")

def grade_answer(response: str, ground_truth: str) -> float:
    """boxed answer 与标准答案完全一致时给 1，否则给 0。"""
    answer = extract_boxed(response)
    if answer is None:
        return 0.0
    return 1.0 if normalize_answer(answer) == normalize_answer(ground_truth) else 0.0

def extract_gsm8k_answer(answer_text: str) -> str:
    """GSM8K 的最终答案位于 `####` 后面。"""
    match = re.search(r"####\s*(.+)", answer_text)
    if match is None:
        raise ValueError(f"No GSM8K final answer found: {answer_text!r}")
    return normalize_answer(match.group(1))
```

`build_prompt()` 将一个 few-shot 示例与当前问题交给模型自己的 chat template，再编码成 token：

```python
def build_prompt(tokenizer: Any, question: str) -> list[int]:
    messages = [
        *FEWSHOT_PREFIX,
        {"role": "user", "content": question + QUESTION_SUFFIX},
    ]
    prompt_text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )
    prompt_tokens = tokenizer.encode(prompt_text, add_special_tokens=False)
    if not prompt_tokens:
        raise ValueError("Prompt tokens are empty")
    return prompt_tokens
```

训练集通过 `load_dataset("openai/gsm8k", "main", split="train")` 加载。`pick_batch()` 在小步试跑时允许数据回绕；打开 `--all-data` 后，每条训练样本最多使用一次。

**（3）对同一道题采样一组回答**

`run_rollout_group()` 是 GRPO rollout 的核心。一次 `sample()` 接收一个 prompt，并通过 `num_samples=group_size` 返回同题的一组 completion：

```python
def run_rollout_group(
    sampling_client: Any,
    tokenizer: Any,
    prompt_tokens: list[int],
    ground_truth: str,
    sampling_params: trio.SamplingParams,
    group_size: int,
) -> list[RolloutSample]:
    result = sampling_client.sample(
        prompt=trio.ModelInput.from_ints(prompt_tokens),
        num_samples=group_size,
        sampling_params=sampling_params,
        return_text=True,
    ).result()

    rewards: list[float] = []
    raw_samples: list[tuple[list[int], list[float], str]] = []

    for sequence in result.sequences:
        text = sequence.text
        if text is None:
            text = tokenizer.decode(sequence.tokens, skip_special_tokens=True)

        tokens = list(sequence.tokens)
        logprobs = [float(value) for value in sequence.logprobs]
        if len(tokens) != len(logprobs):
            raise ValueError(
                f"Generated token/logprob length mismatch: "
                f"{len(tokens)} != {len(logprobs)}"
            )

        reward = grade_answer(text, ground_truth)
        rewards.append(reward)
        raw_samples.append((tokens, logprobs, text))

    mean_reward = sum(rewards) / len(rewards)
    return [
        RolloutSample(
            tokens=tokens,
            logprobs=logprobs,
            text=text,
            reward=reward,
            advantage=reward - mean_reward,
        )
        for (tokens, logprobs, text), reward
        in zip(raw_samples, rewards, strict=True)
    ]
```

这段代码依次完成四件事：

1. 保存 completion token；
2. 保存采样时旧策略对每个 completion token 的 logprob；
3. 使用规则判题器得到 0 或 1 的 reward；
4. 计算 `advantage = reward - mean_reward`。

同组回答全部正确或全部错误时，每条 advantage 都为 0。主循环会把这种 group 记为退化组并跳过，避免提交没有训练信号的 Datum。

**（4）构造右移对齐的 PyTRIO Datum**

自回归模型用当前位置 token 预测下一个 token。设 prompt 长度为 $m$，completion 长度为 $T$，脚本构造的四个数组长度均为 $m+T-1$：

```python
def build_grpo_datum(
    prompt_tokens: list[int],
    sample: RolloutSample,
) -> trio.Datum:
    if not sample.tokens:
        raise ValueError("Cannot train on an empty completion")

    observation_len = len(prompt_tokens) - 1
    input_tokens = prompt_tokens + sample.tokens[:-1]
    target_tokens = [0] * observation_len + sample.tokens
    padded_logprobs = [0.0] * observation_len + sample.logprobs
    padded_advantages = (
        [0.0] * observation_len
        + [sample.advantage] * len(sample.tokens)
    )

    if not (
        len(input_tokens)
        == len(target_tokens)
        == len(padded_logprobs)
        == len(padded_advantages)
    ):
        raise ValueError("GRPO datum fields must have the same token length")

    return trio.Datum(
        model_input=trio.ModelInput.from_ints(input_tokens),
        loss_fn_inputs={
            "target_tokens": np.asarray(target_tokens, dtype=np.int64),
            "logprobs": np.asarray(padded_logprobs, dtype=np.float32),
            "advantages": np.asarray(padded_advantages, dtype=np.float32),
        },
    )
```

prompt 区间只提供上下文，因此 `target_tokens`、`logprobs` 和 `advantages` 使用 0 占位。completion 区间放入真实目标 token、旧策略 logprob 和整条回答共享的组内 advantage。

以 3 个 prompt token 和 2 个 completion token 为例：

```text
prompt       = [x1, x2, x3]
completion   = [y1, y2]

model_input  = [x1, x2, x3, y1]
target       = [ 0,  0, y1, y2]
old_logprob  = [ 0,  0, l1, l2]
advantage    = [ 0,  0,  A,  A]
```

最后一个 prompt token `x3` 对应的位置开始预测 `y1`，因此 prompt mask 的长度是 `len(prompt_tokens) - 1`。

**（5）选择 importance sampling 或 PPO**

`importance_sampling` 与 `ppo` 复用同一批 GRPO Datum，只需切换 `loss_fn`。两个 loss 都由 PyTRIO 内置实现：

```python
fwd_bwd_future = training_client.forward_backward(
    datums,
    loss_fn=config.loss_fn,
)
```

选择 `importance_sampling` 时，训练直接使用新旧策略概率比乘以 advantage。选择 `ppo` 时，PyTRIO 在相同数据上应用 PPO clipping。GRPO 的 rollout、reward 与组内 advantage 构造保持不变。

**（6）串联一轮同步训练**

`main()` 先创建训练客户端、采样参数与优化器：

```python
service_client = trio.ServiceClient()
training_client = service_client.create_lora_training_client(
    base_model=config.base_model,
    rank=config.lora_rank,
)
tokenizer = training_client.get_tokenizer()

sampling_params = trio.SamplingParams(
    max_tokens=config.max_tokens,
    temperature=config.temperature,
    top_p=config.top_p,
    stop=get_stop_sequences(tokenizer),
)
adam_params = trio.AdamParams(
    learning_rate=config.learning_rate,
    beta1=config.beta1,
    beta2=config.beta2,
)
```

每个 step 都先从当前训练权重创建新的 sampler，然后按题目顺序完成 rollout：

```python
for step in range(effective_steps):
    batch_rows = pick_batch(
        train_data,
        step,
        config.batch_size,
        config.all_data,
    )
    sampling_client = (
        training_client.save_weights_and_get_sampling_client()
    )

    datums: list[trio.Datum] = []
    prompt_mean_rewards: list[float] = []
    rollout_lengths: list[int] = []
    n_degenerate = 0

    for row in tqdm(
        batch_rows,
        desc=f"GRPO step {step}",
        unit="prompt",
    ):
        prompt_tokens = build_prompt(tokenizer, row["question"])
        ground_truth = extract_gsm8k_answer(row["answer"])
        rollout_samples = run_rollout_group(
            sampling_client=sampling_client,
            tokenizer=tokenizer,
            prompt_tokens=prompt_tokens,
            ground_truth=ground_truth,
            sampling_params=sampling_params,
            group_size=config.group_size,
        )

        rewards = [sample.reward for sample in rollout_samples]
        prompt_mean_rewards.append(sum(rewards) / len(rewards))
        rollout_lengths.extend(
            len(sample.tokens) for sample in rollout_samples
        )

        if all(
            sample.advantage == 0.0
            for sample in rollout_samples
        ):
            n_degenerate += 1
            continue

        for sample in rollout_samples:
            datums.append(
                build_grpo_datum(prompt_tokens, sample)
            )
```

采样器的刷新位置体现了 on-policy 约束：第 $k$ 步更新完成后，第 $k+1$ 步用新权重重新生成轨迹。同步版在提交前向反向与优化任务后显式等待结果：

```python
optim_future = training_client.optim_step(adam_params)
fwd_bwd_result = fwd_bwd_future.result()
optim_future.result()
loss_metrics = dict(fwd_bwd_result.metrics)
```

脚本最后统计 batch 平均 reward、退化组比例、平均生成长度、有效训练 token 数与 `loss_mean`，并保存可用于采样的 LoRA 权重：

```python
final_weights = training_client.save_weights_for_sampler(
    name=run_name
).result()
print(
    f"Saved weights name: {run_name}, "
    f"path: {final_weights.path}"
)
```

## 8.1.6 运行同步版与异步版

先登录 TRIO，再从仓库根目录运行同步版的一步试验：

```bash
trio login

python docs/chapter8/grpo/01-demo-sync.py \
    --steps 1 \
    --batch-size 1 \
    --group-size 4 \
    --max-tokens 512 \
    --loss-fn importance_sampling \
    --swanlab-mode disabled
```

异步版使用完全相同的训练参数：

```bash
python docs/chapter8/grpo/02-demo-async.py \
    --steps 1 \
    --batch-size 4 \
    --group-size 4 \
    --max-tokens 512 \
    --loss-fn importance_sampling \
    --swanlab-mode disabled
```

异步版的算法数据没有变化，执行方式发生了以下变化：

| 训练环节 | 同步版 | 异步版 |
| --- | --- | --- |
| 单题 rollout | `sample(...).result()` | `await sample_async(...)` |
| batch 内多题 | 依次处理 | `asyncio.gather()` 并发处理 |
| 刷新 sampler | 同步返回 | `await save_weights_and_get_sampling_client_async()` |
| 前向反向 | `forward_backward()` 后 `.result()` | `forward_backward_async()` 后再次 `await` future |
| 优化器 | `optim_step()` 后 `.result()` | `optim_step_async()` 后再次 `await` future |
| 程序入口 | `main(config)` | `asyncio.run(main(config))` |

正文使用同步版建立算法直觉。异步版适合 batch 中含有多个独立 prompt 的正式实验，它通过并发远程请求减少串行等待时间。

训练时应优先观察代码真实记录的指标：

| 指标 | 含义 | 异常现象 |
| --- | --- | --- |
| `reward` | batch 内各 prompt 平均正确率的均值 | 长期不升时检查 reward、数据难度和学习率 |
| `frac_degenerate` | 全对或全错 group 的比例 | 过高时有效相对优势不足 |
| `rollout/avg_gen_len` | completion 平均 token 数 | 接近 `max_tokens` 时检查截断 |
| `train_tokens` | advantage 非零的 completion token 数 | 为 0 时当前 step 没有训练信号 |
| `loss_mean` | 当前策略更新的主 loss | 剧烈波动时检查学习率与概率比 |

至此，我们得到了本章的第一条训练主线：当前策略分组采样，规则环境给出结果奖励，组内比较产生 advantage，PyTRIO 完成策略更新。接下来的 OPD 会保留同样的 on-policy 数据流，同时把训练信号换成 Teacher 对每个 token 的反馈。
