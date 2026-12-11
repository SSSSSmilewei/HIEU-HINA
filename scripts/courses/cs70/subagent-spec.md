# CS70 讲义子代理规范（每份 Note 一页双语讲义 + 练手题）

你负责把指定的 UC Berkeley CS70 官方 Note 改写为站内中英双语讲义页。仓库根：`/home/smilewei/1_Shanmoew/600_Coding/HIEU-HINA`。

## 输入（全部已缓存，不需要联网）

- 官方讲义全文（pdftotext 转文本）：`.staging/course-cache/cs70/notes/n<N>.txt`（N 为 Note 编号，如 `n5.txt`）。
- 官方作业与解答：`.staging/course-cache/cs70/hw/hw<NN>.txt` 与 `hw<NN>-sol.txt`（NN 两位，如 `hw03-sol.txt`）。
- 官方讨论课与解答：`.staging/course-cache/cs70/disc/dis<NN>.txt` 与 `dis<NN>-sol.txt`。
- 往年真题：`.staging/course-cache/cs70/exams/*.txt`。
- 各 Note 对应的 HW / Disc 编号、B 站分集、标题（中英）见 `scripts/courses/cs70/build.py` 的 NOTES 表（你的 Note 在表里的那一行是唯一权威）。

## 输出（三个文件，每份 Note 一组）

1. `scripts/courses/cs70/notes/note-<N>.md` —— 中文页
2. `scripts/courses/cs70/notes/note-<N>.en.md` —— 英文页
3. `scripts/courses/cs70/practice/note-<N>.json` —— 练手题数组

页面 id 一律 `note-<N>`（如 `note-5`，不是 `note-05`）。

## 页面结构（两边严格同构，逐块 1-to-1）

- 第一块：H1 标题。中文页 `# 讲次 <讲次号>：<build.py 里的 zh 标题去掉「讲次 N：」前缀后的主题>`；英文页 `# Note <N>: <官方英文标题>`。全页有且只有一个 H1。
- 第二块：引用块（`>` 开头），内容两边各自表达同一意思：
  - 中文：`> 本页翻译整理自 UC Berkeley CS70 官方讲义（© UC Berkeley Regents，eecs70.org），仅供协会内部非商业学习使用；非官方翻译，原文笔误处附「译注」说明。`
  - 英文：`> This page follows the official UC Berkeley CS70 notes (© UC Berkeley Regents, eecs70.org), lightly edited for clarity. For internal study use only.`
- 之后：`## 小节`若干（两边标题层级、数量一致），正文段落、定义、定理、证明、例子、表格逐块对齐。
- 覆盖度：**整份 Note 的全部内容都要覆盖**——每个定义、定理、引理、证明（证明可给完整版或忠实转述，不许只写「证明略」）、例子、习题讨论。长 Note（600+ 行源文本）允许把明显离题的重复例子合并，但不许整节略过。
- 篇幅参考：中文页正文（不含代码/公式字符）通常 4000–9000 字；短 Note（源文本 100–200 行）至少 2500 字。
- 语言：中文用正式书面语、完整句子；英文是官方内容的**清理重写**（pdftotext 有断行噪声，请按官方语义重排为通顺的英文，不得保留乱码/怪异断行），忠实保留全部数学内容。

## 双语对齐铁律（前端按块渲染「上英下中」，错位即事故）

- 两个文件的块序列必须完全同构：块数相等、每块类型相同（标题/段落/列表/表格/引用/公式/代码）、标题层级相同。
- `$$…$$` 独立公式块与代码块（如有）**两边逐字一致**（公式与代码不翻译）；公式内禁止 `\text{中文}`。
- 行内公式 `$…$` 写在文本块里，两边语义相同即可逐字一致优先。
- 严禁：图片、HTML 标签（`<details>`、`<img>`、`<div>` 等）、H1 多于一个、连续两个空行以上造成的空块错位。
- 自查命令（把你负责的页面 id 列进 `--only`）：

```bash
cd /home/smilewei/1_Shanmoew/600_Coding/HIEU-HINA
npx -y bun@1.4.4 scripts/courses/cs70/validate.mts --only=note-5,note-6
```

必须输出「双语块对齐：N/N 页通过」「全部通过」才算完成。

## 练手题（practice JSON）

每份 Note 2–4 题，数组元素字段：

```json
{
  "id": "q1",
  "title": "短标题",
  "origin": "official",           // official=改编自官方 HW/Disc/真题（prompt 里注明出处，如「改编自 HW 3」）；自编才用 "review"
  "type": "choice",              // 平台只有 choice / text 两种：choice=单选或多选（见下）；text=填空
  "prompt": "题干（可多行，可含 $…$）",
  "options": ["选项一", "选项二", "选项三", "选项四"],   // choice 必填，4 个
  "answer": 1,                    // choice 单选：正确选项下标（数字）
  "answer": [0, 2],               // choice 多选：正确选项下标数组（前端自动渲染为多选交互；平台没有 type:"multi"）
  "answer": ["3/8"],             // text：可接受答案数组（首元素为标准形）
  "explain": "完整解题过程与官方答案出处"
}
```

- **严禁 `type: "multi"` 或 `answers` 字段**——平台 Practice schema 只有 choice / text / code，多选用 `type: "choice"` + `answer` 为下标数组表示。

- 题目要考**理解与计算**，不考背诵；优先改编官方作业/讨论/真题里和该 Note 直接相关的题。
- **所有数值答案必须用 Python 实算验证**：`.staging/mitla-venv/bin/python`（有 sympy）或系统 `python3`（有 fractions）。把验证代码和输出贴进你的总结。算错的答案宁可换题。
- text 题答案格式：分数写 `p/q`（如 `3/8`），可附小数等价形式（`["3/8", "0.375"]`）；不要出「答案依赖题面未给常数」的题。
- multi 的 answers 必须非空；choice 的 answer 下标必须有效。

## 完成后汇报

总结里给出：每页（中/英）的行数与字符数、块数（自查输出）、题目数与题型、数值答案的 Python 验证输出、遇到的原文笔误与处理方式。
