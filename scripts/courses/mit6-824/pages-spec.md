# MIT 6.5840 实验页与选学讲座页子代理规范

你负责为 MIT 6.5840（原 6.824）编写实验页（站内判题实验 / 官方本地实验指南）或选学经典讲座页。仓库根：`/home/smilewei/1_Shanmoew/600_Coding/HIEU-HINA`。

## 输入（全部已缓存，不需要联网）

- 官方实验说明（HTML 已缓存）：`.staging/course-cache/mit6-824/labs/lab-mr.html`、`lab-kvsrv1.html`、`lab-raft1.html`、`lab-kvraft1.html`、`lab-shard1.html`。
- 站内 OJ 作业题面（JSON，含 statement/statementEn/hints）：`scripts/courses/mit6-824/oj/lab1-mr.json`、`lab2-raft.json`、`lab3-kv.json`。
- 2020 春选修讲义：`.staging/course-cache/mit6-824/notes/2020-l-aurora.txt`、`2020-l-cops.txt`、`2020-l-frangipani.txt`、`2020-l-paxos.txt`、`2020-l-spark.txt`、`2020-l-blockstack.txt`、`2020-l-vm-ft.txt`（2021 有 `2020-l-grove.txt` 则对应 Grove）。
- 对应论文 FAQ：`.staging/course-cache/mit6-824/questions/split/`。
- 每页在课程里的条目信息（标题、链接、视频）见 `scripts/courses/mit6-824/build.py` 的 LABS 与 CLASSICS 表。

## 输出

1. `scripts/courses/mit6-824/notes/<pageid>.md` —— 中文页
2. `scripts/courses/mit6-824/notes/<pageid>.en.md` —— 英文页
3. `scripts/courses/mit6-824/practice/<pageid>.json` —— 练手题（每页 2–3 题）

页面 id（必须一字不差）：站内判题实验 `lab1-mr`、`lab2-raft`、`lab3-kv`；本地实验指南 `lab-kvsrv`、`lab-kvraft`、`lab-shardkv`；选学讲座 `opt-ft`、`opt-aurora`、`opt-frangipani`、`opt-spark`、`opt-cops`。

## 页面结构（与讲义页一致，两边严格同构）

- 第一块：H1。中文页 `# 实验一：…`（用 build.py LABS 表的标题，去掉「实验 N：」前缀写成完整标题也行，但必须是 H1 且全页唯一）；英文页 `# Lab 1: MapReduce` 等对应英文名。
- 第二块：引用块，与讲义页同款免责声明：
  - 中文：`> 本页整理自 MIT 6.5840 官方课程材料（© MIT），仅供协会内部非商业学习使用；非官方翻译。`
  - 英文：`> This page follows the official MIT 6.5840 materials (© MIT), lightly edited. For internal study use only.`
- 之后 `## 小节`若干，逐块对齐。

## 站内判题实验页（lab1-mr / lab2-raft / lab3-kv）写什么

1. `## 这个实验做什么`：用官方实验的动机讲清楚（MapReduce 论文 / Raft 论文 Fig. 2 / at-most-once 与线性一致性），说明站内版把协议核心抽成确定性「输入→输出」题。
2. `## 站内题目`：**逐题**把 `oj/*.json` 里 problems[].statement 与 statementEn 改写成页面上的双语说明（中文页放中文说明、英文页放英文说明，题目输入输出格式要完整保留：样例输入、样例输出、约定），每题给一小节（`### 题目 id`）。题面里的代码块（骨架接口）与公式两边逐字一致。
3. `## 怎么提交与判题`：站内 OJ 的提交入口、Go `io` 判题方式（stdin/stdout）、公开样例可见、隐藏样例存在；建议本地用 `go run` 自测再提交。
4. `## 与官方本地实验的关系`：官方 Lab 用 RPC + 多协程 + `go test -race`，站内版砍掉并发面聚焦协议规则；想挑战完整版的按官方 lab HTML 走。
5. `## 常见坑`：从官方 FAQ（questions/split）与 OJ hints 里挑真正有用的（如 ihash 分区、Figure 8 任期检查、应答为旧值等）。

## 本地实验指南页（lab-kvsrv / lab-kvraft / lab-shardkv）写什么

1. `## 实验目标与背景`
2. `## 架构`：讲清楚官方实验的组件与 RPC 接口（接口定义代码块从官方 HTML 抄，两边逐字一致），数据流图用文字/列表描述。
3. `## 实现步骤`：分阶段（官方 HTML 的 Part A/B/C），每阶段给「做什么 / 官方要求 / 建议思路 / 怎么自测」。
4. `## 本地评测`：`go test -race ./...` 的用法、常见失败含义、超时调参（官方说明里有）。
5. `## 常见坑`：官方提示 + FAQ。
6. 零纯外链：页内必须把关键信息讲全，官方链接只作补充。

## 选学讲座页（opt-*）写什么

与讲义页同规格：把 2020 春该讲官方讲义改写成充实的中英双语页（中文 4000 字级），含：背景与动机、系统架构、核心机制、与主线课程的联系、官方论文要点。每页 2–3 道练手题（origin 尽量 official，改编官方 FAQ/思考题）。

## 双语对齐铁律与自查（与讲义页一致）

- 逐块同构；代码块与 `$$` 公式两边逐字一致；公式内禁 `\text{中文}`；禁图片/HTML/多 H1。
- 自查（`--only` 列你负责的页面 id）：

```bash
cd /home/smilewei/1_Shanmoew/600_Coding/HIEU-HINA
npx -y bun@1.4.4 scripts/courses/mit6-824/validate.mts --only=lab1-mr,lab2-raft
```

必须「双语块对齐：N/N 页通过」「全部通过」。

## 练手题格式

同 `scripts/courses/mit6-824/subagent-spec.md` 的 practice 约定：choice（4 选项 + answer 下标）/ text（answer 数组）；`origin: "official"` 需在 prompt 注明改编来源（官方 FAQ/思考题/实验要求），`"review"` 为自编；数值答案用 python3 实算验证并把输出贴进总结。

## 完成后汇报

每页（中/英）行数与字符数、块数、题目数、Python 验证输出、官方材料里你拿不准而做了取舍的地方。
