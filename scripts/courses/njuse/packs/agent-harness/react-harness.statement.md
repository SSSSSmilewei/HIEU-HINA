## 题目背景

Agent 的本质是一个循环：把上下文交给模型 → 模型输出 Thought/Action → 调用工具 → 把 Observation 拼回上下文，直到模型给出 Final Answer。ReAct 论文给这套循环起了名字，今天的 Coding Agent、DeepSeek Harness 都是这个骨架的工程化。本实验（改编自南京大学《生成式软件工程》2026 秋「Agent Native 开发」与「DeepSeek Harness」两讲）要求你实现这个循环的执行器（harness）——用一份脚本化的「模型输出」驱动它，检验执行器对协议的每一条约束。

## 实验要求

从标准输入读一个 JSON 对象：

```json
{"tools": [{"name": "<工具名>", "outputs": {"<参数串>": "<结果串>", ...}}, ...],
 "script": ["<第一条 assistant 消息>", "<第二条>", ...],
 "max_steps": <正整数>}
```

执行器按顺序处理 `script` 里的每条 assistant 消息（第 k 条称为第 k 步，从 1 计数），规则如下：

1. 消息必须**恰好**是两种形态之一：
   - `Thought: <任意文本>\nAction: <工具名>[<参数串>]`（`Thought: ` 后到行尾；`Action:` 后是 `工具名[参数]`，中括号原样配对）；
   - `Final Answer: <答案文本>`。
   形态不符 → 立即输出 `INVALID at <k>` 并结束（k 是这条消息的步数）。
2. Action：工具名必须在 `tools` 里注册，否则输出 `ERROR unknown-tool` 结束；用**参数串**在 `outputs` 里查结果——查到则下一条 script 消息必须**逐字节等于** `Observation: <结果>`，否则输出 `INVALID at <k+1>` 结束；查不到则下一条必须是 `Observation: ERROR: tool returned nothing`，同样逐字节比对。
3. `Final Answer` → 输出 `OK <步数> <答案文本>`（步数 = 已处理的 assistant 消息条数）并结束。
4. script 用完仍没有 Final Answer → 输出 `BUDGET <步数>`。`max_steps` 大于 script 长度时不影响判题（执行器只按 script 推进），仅用于表达语义。

## 输入格式

如上 JSON；tools ≤ 20 个，script ≤ 50 条，每条 ≤ 4 KB。

## 输出格式

一行结果（`OK …`/`INVALID at …`/`ERROR unknown-tool`/`BUDGET …`）。

## 样例

输入：

```json
{"tools": [{"name": "search", "outputs": {"南京 天气": "晴，12 度"}}],
 "script": ["Thought: 查天气\nAction: search[南京 天气]", "Observation: 晴，12 度", "Final Answer: 南京今天晴"],
 "max_steps": 8}
```

执行器处理第 1 条（Action），第 2 条 Observation 匹配，第 3 条 Final Answer。输出：

```text
OK 3 南京今天晴
```

若第 2 条写成 `Observation: 晴, 12 度`（逗号不同），输出 `INVALID at 2`。

## 说明与提示

- 「逐字节等于」是协议判定的要点——空格、标点、全角半角都算差异；执行器不做模糊匹配，正如真实 harness 不该容忍模型输出的越界偏离；
- 工具查表是「确定性模拟工具」——真实系统里工具是副作用世界，站内用查表保证判题可复现；
- 处理顺序：先验形态、再验注册、再查结果、再验下一条 Observation——顺序错了会在不同输入上判出不同结果。

## 数据范围与约束

- 如输入格式；时间限制 2000 毫秒，内存限制 256 MB。
