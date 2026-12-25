# ReTool：代码执行与训练

> 来源：《Happy-LLM：从零开始的大语言模型原理与实践教程》（中文原著），作者 宋志学、邹雨衡等及 [Datawhale 开源社区](https://github.com/datawhalechina/happy-llm)，许可协议 CC BY-NC-SA 4.0（署名—非商业性使用—相同方式共享）。海纳协会做了拆页和排版转换，图片转存站内，省略了参考文献等内容。

## 8.4.5 代码执行环境与安全边界

执行模型生成的代码具有真实风险。本章 `sandbox.py` 使用本地 subprocess，并加入了以下工程限制：

- 使用参数列表启动 Python，不经过 shell；
- 每次调用创建独立进程；
- 设置 wall-clock timeout 与 CPU 时间上限；
- 超时后终止整个子进程组；
- 限制 BLAS 等数值库的线程数；
- stdout 和 stderr 写入临时文件，并限制读回长度；
- 限制并发执行数量；
- 清理可能破坏 chat template 的特殊标记。

执行入口是 `LocalPythonSandbox.run_code()`。模型代码先被嵌入一个设置 CPU 限制的 bootstrap，再通过参数列表传给新的 Python 进程：

```python
def run_code(self, code: str) -> ExecResult:
    started = time.perf_counter()
    self.stats.calls += 1
    bootstrap = _BOOTSTRAP.format(
        cpu=int(self.timeout) + 5,
        code=repr(code),
    )
    env = {
        **os.environ,
        **_CHILD_ENV_OVERRIDES,
    }

    with self._semaphore:
        with (
            tempfile.TemporaryFile() as stdout_file,
            tempfile.TemporaryFile() as stderr_file,
        ):
            process = subprocess.Popen(
                [
                    self.python,
                    "-B",
                    "-c",
                    bootstrap,
                ],
                stdout=stdout_file,
                stderr=stderr_file,
                env=env,
                start_new_session=True,
            )
            timed_out = False
            try:
                returncode = process.wait(
                    timeout=self.timeout
                )
            except subprocess.TimeoutExpired:
                timed_out = True
                os.killpg(
                    process.pid,
                    signal.SIGKILL,
                )
                returncode = None
                process.wait()

            stdout = _truncate_tail(
                _read_capped(stdout_file)
            )
            stderr = _truncate_tail(
                _read_capped(stderr_file)
            )

    latency = time.perf_counter() - started
    ok = not timed_out and returncode == 0
    if timed_out:
        self.stats.timeouts += 1
    elif ok:
        self.stats.successes += 1
    else:
        self.stats.errors += 1
    self.stats.latency_total += latency
    return ExecResult(
        ok,
        stdout,
        stderr,
        returncode,
        timed_out,
        latency,
    )
```

stdout 和 stderr 写入临时文件而不是 `PIPE`，父进程只读取文件尾部的有限字节，因此模型即使持续打印，也不会把全部输出保存在父进程内存中。超时时使用 `start_new_session=True` 创建的独立进程组，随后由 `killpg()` 一次终止整组子进程。

执行结果被统一转换为一条 tool observation：

```python
def format_tool_content(
    self,
    result: ExecResult,
) -> str:
    if result.timed_out:
        return (
            "Error: execution timed out after "
            f"{self.timeout:.0f} seconds."
        )
    if result.ok:
        return sanitize_tool_content(result.stdout)
    if result.stderr:
        return sanitize_tool_content(result.stderr)
    return (
        "Error: process exited with code "
        f"{result.returncode}."
    )
```

成功时返回 stdout，语法错误和运行时异常返回原始 stderr，超时返回固定错误文本。当前 `run_code()` 不会自动替模型补 `print()`，所以 system prompt 明确要求模型打印希望观察的值；没有打印内容时，成功 observation 就是空字符串。

这些措施主要用于控制意外的死循环、输出洪水和资源消耗。它们不能构成可信安全隔离。本地子进程仍可能读取运行账号可访问的文件、访问网络、读取继承的环境变量，或利用宿主环境中的漏洞。

因此，运行 ReTool 前必须遵守以下安全要求：

1. 不要在含有生产凭证、私钥或敏感数据的主机上直接执行模型代码；
2. 使用一次性容器、低权限虚拟机或专用沙箱服务；
3. 默认关闭网络，并设置只读文件系统与最小化可见目录；
4. 移除无关环境变量和云服务凭证；
5. 为 CPU、内存、进程数、磁盘和执行时间设置硬限制；
6. 保存代码、退出状态与资源指标，便于审计异常轨迹。

工具描述中的“independent execution”表示每次调用不共享 Python 状态，它不代表宿主机级安全隔离。教学试跑也应先放入隔离环境。

## 8.4.6 多轮代码 rollout 怎样推进

`rollout.py` 分开保存可训练的 Assistant 动作、完整轨迹状态和“已经生成、尚未执行”的代码调用：

```python
@dataclass
class AssistantTurn:
    prompt_tokens: list[int]
    completion_tokens: list[int]
    logprobs: list[float]
    text: str

@dataclass
class Trajectory:
    example: MathExample
    group_index: int
    messages: list[dict[str, Any]]
    next_prompt_tokens: list[int] | None = None
    question_index: int = 0
    turns: list[AssistantTurn] = field(
        default_factory=list
    )
    code_calls: int = 0
    final_text: str = ""
    reward: float = -1.0
    advantage: float = 0.0
    valid_format: bool = False
    correct: bool = False
    done: bool = False

@dataclass(frozen=True)
class PendingExecution:
    trajectory: Trajectory
    code: str
    call_id: str
    messages_before_assistant: list[dict[str, Any]]
    assistant_text: str
    prompt_tokens: list[int]
    completion_tokens: list[int]
```

`begin_advance()` 消费一次 Assistant 输出，并决定轨迹是结束还是进入执行环境：

```python
def begin_advance(
    trajectory: Trajectory,
    prompt_tokens: list[int],
    sequence: Any,
    tokenizer: Any,
    config: RolloutConfig,
) -> PendingExecution | None:
    tokens, logprobs, text = read_sequence(
        sequence, tokenizer
    )
    text = text.strip()
    trajectory.turns.append(
        AssistantTurn(
            prompt_tokens,
            tokens,
            logprobs,
            text,
        )
    )
    parsed = parse_assistant(text)

    can_code = (
        parsed.kind == "tool"
        and trajectory.code_calls
        < config.max_code_calls
        and len(trajectory.turns)
        < config.max_assistant_turns
    )
    if not can_code:
        trajectory.messages.append(
            {"role": "assistant", "content": text}
        )
        trajectory.final_text = text
        trajectory.done = True
        return None

    call_id = (
        f"code-{trajectory.question_index}-"
        f"{trajectory.group_index}-"
        f"{trajectory.code_calls + 1}"
    )
    messages_before_assistant = list(
        trajectory.messages
    )
    trajectory.messages.append(
        {"role": "assistant", "content": text}
    )
    return PendingExecution(
        trajectory,
        parsed.code or "",
        call_id,
        messages_before_assistant,
        text,
        prompt_tokens,
        tokens,
    )
```

同一 round 内可能有许多轨迹同时请求执行代码。它们可以并发，但每条轨迹仍必须等待自己的 observation 返回以后才能开始下一轮生成：

```python
async def execute_pending_async(
    pendings: list[PendingExecution],
    sandbox: LocalPythonSandbox,
) -> list[ExecResult]:
    return list(
        await asyncio.gather(
            *(
                sandbox.arun_code(p.code)
                for p in pendings
            )
        )
    )

async def advance_round(
    responses: list[Any],
    requests: list[SampleRequest],
    trajectories: list[Trajectory],
    tokenizer: Any,
    sandbox: LocalPythonSandbox,
    config: RolloutConfig,
    progress_callback: Callable[[int], None] | None,
) -> None:
    pendings: list[PendingExecution] = []
    for request, response in zip(
        requests, responses, strict=True
    ):
        trajectory = trajectories[
            request.trajectory_index
        ]
        pending = begin_advance(
            trajectory,
            request.prompt_tokens,
            response.sequences[0],
            tokenizer,
            config,
        )
        if pending is not None:
            pendings.append(pending)
        elif (
            trajectory.done
            and progress_callback is not None
        ):
            progress_callback(1)

    if not pendings:
        return
    results = await execute_pending_async(
        pendings, sandbox
    )
    for pending, result in zip(
        pendings, results, strict=True
    ):
        finish_advance(
            pending,
            result,
            tokenizer,
            sandbox,
            config,
        )
        if (
            pending.trajectory.done
            and progress_callback is not None
        ):
            progress_callback(1)
```

`finish_advance()` 调用上一节的 `format_tool_content()`，再用 8.4.3 节的 `build_next_prompt()` 构造连续 token。如果执行结果过长，`fit_tool_content()` 会反复保留尾部，因为 traceback 和最终数值通常位于末尾；结果仍放不进轨迹预算时，本条轨迹直接结束。

首轮分支方式与 Search-R1 相同：每个问题只提交一个 prompt，并设置 `num_samples=group_size`。每条返回序列通过 `copy.deepcopy(root)` 变成独立轨迹。执行结果返回以后，各分支的 prompt 已经不同，后续请求全部设置 `num_samples=1`，直到输出最终答案或耗尽代码调用、轮次与 token 预算。

所有轨迹结束以后，状态机才依次调用 `score_trajectory()` 和 `assign_group_advantages()`。因此，一条轨迹的 traceback 可以影响它后续生成的代码，却不会越过轨迹边界影响同组其他分支。

## 8.4.7 使用 PyTRIO 训练 ReTool

首先，使用当前权重创建采样客户端，并生成同题多轮轨迹：

```python
sampling_client = (
    training_client.save_weights_and_get_sampling_client()
)

trajectories = rollout_batch(
    sampling_client=sampling_client,
    tokenizer=tokenizer,
    sandbox=sandbox,
    examples=batch,
    config=rollout_config,
)
```

`rollout_batch()` 完成以下工作：

1. 第一轮对同一问题采样 `group_size` 个分支；
2. 解析每条分支中的 `code_interpreter` 调用；
3. 并发执行模型代码并追加 tool observation；
4. 对仍未结束的轨迹继续采样；
5. 抽取最终答案，计算 reward 与组内 advantage。

每个训练 step 都重新调用 `save_weights_and_get_sampling_client()`，保证 rollout old logprob 来自更新前的当前策略。如果同题所有轨迹都答对或都答错，中心化 advantage 全为 0，`build_training_datums()` 会跳过这一组；没有剩余 `Datum` 时，本 step 不执行 `optim_step()`。

随后，将每条完整轨迹构造为一个 `Datum`。ReTool 的 `build_datum()` 与 8.3.6 节遵循同一套前缀扩展规则，核心循环如下：

```python
for turn_index, turn in enumerate(trajectory.turns):
    if turn_index == 0:
        delta_observation = turn.prompt_tokens
    elif turn.prompt_tokens[
        :len(full_tokens)
    ] == full_tokens:
        delta_observation = turn.prompt_tokens[
            len(full_tokens):
        ]
    else:
        raise ValueError(
            "下一轮 prompt 不是已有轨迹的前缀扩展"
        )

    full_tokens.extend(delta_observation)
    full_tokens.extend(turn.completion_tokens)
    old_logprobs_by_token.extend(
        [0.0] * len(delta_observation)
    )
    old_logprobs_by_token.extend(turn.logprobs)
    advantages_by_token.extend(
        [0.0] * len(delta_observation)
    )
    advantages_by_token.extend(
        [trajectory.advantage]
        * len(turn.completion_tokens)
    )

input_tokens = full_tokens[:-1]
target_tokens = full_tokens[1:]
old_logprobs = old_logprobs_by_token[1:]
advantages = advantages_by_token[1:]

datum = trio.Datum(
    model_input=trio.ModelInput.from_ints(
        input_tokens
    ),
    loss_fn_inputs={
        "target_tokens": np.asarray(
            target_tokens, dtype=np.int64
        ),
        "logprobs": np.asarray(
            old_logprobs, dtype=np.float32
        ),
        "advantages": np.asarray(
            advantages, dtype=np.float32
        ),
    },
)
```

`delta_observation` 中包含初始题目、Assistant 结束符以及 stdout、stderr 或 timeout 文本，它们的 advantage 全为 0；Assistant 推理、代码调用与最终答案共享轨迹 advantage。这就是 interpreter feedback mask 的实际代码形态。

由于轨迹长度差异较大，代码再进行动态 micro-batch 装箱：

```python
datums = build_training_datums(trajectories)
micro_batches = pack_micro_batches(datums)

for micro_batch in micro_batches:
    weighted = weight_micro_batch_for_global_mean(
        micro_batch,
        total_samples=len(trajectories),
    )
    training_client.forward_backward(
        weighted,
        loss_fn="ppo",
        loss_fn_config=PPO_LOSS_CONFIG,
    ).result()

if micro_batches:
    training_client.optim_step(adam_params).result()
```

PyTRIO 会对单次 `forward_backward()` 中的样本取平均。不同 micro-batch 大小不一致时，直接累积会放大小批次的权重。本章按照每个 micro-batch 样本数占全局轨迹数的比例缩放 advantage：

$$
\sum_k \frac{n_k}{N}\mathrm{mean}(\mathcal L_k) = \mathrm{mean}(\mathcal L_{\mathrm{global}}).
$$

这样，动态拆批只改变执行方式，不改变全局样本平均的梯度含义。

## 8.4.8 运行与评测 ReTool

配套目录包含以下文件：

| 文件 | 作用 |
| --- | --- |
| `prepare_data.py` | 准备 DAPO-Math-17k 训练集与 dev 集 |
| `data.py` | 加载统一数学样本 |
| `protocol.py` | 定义代码工具和多轮消息协议 |
| `sandbox.py` | 执行 Python 代码并记录资源指标 |
| `rollout.py` | 执行多轮“生成—运行—观察”状态机 |
| `reward.py` | 抽取 $\boxed{}$ 并做数学等价判定 |
| `train.py` | 构造 feedback mask、micro-batch 并执行 PPO |
| `eval.py` | 统一评测 text-only 与 ReTool 模式 |
| `analysis.py` | 汇总不同 checkpoint 的指标 |

`prepare_data.py` 生成的 DAPO-Math-17k `train.jsonl` 用于 RL，并另外切出 50 道 `dev.jsonl` 做快速检查。正式的 `eval.py` 使用固定 30 道 AIME 2025，避免直接在训练题上报告结果。

在 ReTool 模式下，每道题的 `val_n` 条候选仍由同一个多轮状态机生成：

```python
config = RolloutConfig(
    group_size=args.val_n,
    max_code_calls=args.max_code_calls,
    max_assistant_turns=args.max_assistant_turns,
    max_trajectory_tokens=(
        args.max_trajectory_tokens
    ),
    max_assistant_tokens=args.max_assistant_tokens,
    max_tool_response_tokens=(
        args.max_tool_response_tokens
    ),
    temperature=args.temperature,
    top_p=args.top_p,
    seed=args.seed,
)

trajectories = await rollout_batch_async(
    sampling_client,
    tokenizer,
    sandbox,
    examples,
    config,
)
```

`text-only` 模式则不注册代码工具，直接对同一题采样 `val_n` 个单轮答案。两种模式最终都写出逐题 JSONL，并汇总：

- `Average@N`：全部生成结果中的平均正确率；
- `Pass@N`：至少有一条候选答对的问题比例；
- `format_rate`：能够抽取合法 `\boxed{}` 的比例；
- `mean_code_calls` 与 `mean_turns`：工具成本和轨迹长度。

因此，比较 checkpoint 时至少需要固定题集、`val_n`、temperature、top-p、最大轨迹长度和答案抽取逻辑；比较 text-only 与 ReTool 时，还要额外报告执行延迟和代码调用数。

首先准备数据：

```bash
python docs/chapter8/retool/prepare_data.py
```

确认代码执行器位于隔离环境后，再进行一步试跑：

```bash
python docs/chapter8/retool/train.py \
    --max-steps 1 \
    --questions-per-batch 1 \
    --group-size 4 \
    --max-code-calls 2 \
    --sandbox-workers 2 \
    --swanlab-mode disabled
```

准备好 AIME 2025 本地数据后，可以先跑无工具对照，再跑相同采样参数的 ReTool 评测：

```bash
python docs/chapter8/retool/eval.py \
    --mode text-only \
    --val-n 12 \
    --temperature 1.0 \
    --top-p 0.7 \
    --output docs/chapter8/retool/eval-results/aime25-text-only-base.jsonl

python docs/chapter8/retool/eval.py \
    --mode retool \
    --val-n 12 \
    --temperature 1.0 \
    --top-p 0.7 \
    --output docs/chapter8/retool/eval-results/aime25-retool-base.jsonl
```

评测训练后的模型时，为两条命令增加相同的 `--model-path trio://...`。只有 Base Model、checkpoint、text-only 和 ReTool 使用同一套采样设置时，差异才可以归因于训练或工具环境。

训练指标应同时覆盖任务、策略和环境三个层面：

- **任务结果**：正确率、合法 $\boxed{}$ 比例、退化组比例；
- **工具行为**：代码调用率、每条轨迹平均调用次数、零调用正确率；
- **自我修正**：首次执行报错后重试并最终答对的比例；
- **环境状态**：执行成功率、异常率、超时率、平均 latency；
- **策略稳定性**：PPO probability ratio、clip fraction、response length；
- **系统效率**：rollout、执行器、远端训练和 checkpoint 各阶段耗时。

评测时可以分别运行 text-only 与 ReTool 模式。两者需要使用同一批问题、相同采样参数和相同答案判定器，才能看出工具环境带来的净收益。工具模式还应报告额外延迟与执行成本，因为准确率提升通常伴随更多环境调用。

至此，我们已经从 GRPO 的单轮结果奖励、OPD 的逐 token Teacher 反馈，走到了 Search-R1 与 ReTool 的多轮环境交互。下面的本章小结会把四个模块重新收束到同一条“rollout—反馈—advantage—策略更新”数据流中。
