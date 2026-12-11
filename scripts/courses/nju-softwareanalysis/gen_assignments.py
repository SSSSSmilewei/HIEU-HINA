#!/usr/bin/env python3
"""nju-softwareanalysis 站内作业包生成器。

产出：
  content/oj/assignments/nju-softwareanalysis/<包 id>/assignment.json   （公开版：隐藏用例留空占位）
  content/oj/assignments/nju-softwareanalysis/<包 id>/files/<题>.py      （学员起始代码）
  .local/judge-data/nju-softwareanalysis__<包>__<题>.json               （完整判题数据，含隐藏用例，不进公开仓库）
  （读入）.staging/nju-softwareanalysis-refs/<题>.py                    （参考解：只在本机私有目录，本脚本只核对存在，不内嵌、不写出）

设计口径：把官方太阿（Tai-e）作业 A1–A8 的核心算法改编成语言无关的文本输入输出题
（stdin → stdout），判题语言 Python。题面声明与官方作业的对应关系与差异。
测试用例全部确定性；期望输出由 fill_outputs.py 在判题沙箱里实跑参考解得出。

用法：
  python3 scripts/courses/nju-softwareanalysis/gen_assignments.py     # 生成骨架与 assignment.json（用例占位）
  python3 scripts/courses/nju-softwareanalysis/fill_outputs.py        # 沙箱实跑参考解，回填期望输出
"""

import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
COURSE_DIR = os.path.join(ROOT, "content/oj/assignments/nju-softwareanalysis")
REF_DIR = os.path.join(ROOT, ".staging/nju-softwareanalysis-refs")
JUDGE_DATA_DIR = os.path.join(ROOT, ".local/judge-data")


def require_ref(name):
    """参考解（出题材料）不进公开仓库：只在本机 .staging/nju-softwareanalysis-refs/ 里，本脚本只核对存在、不内嵌、不写出。
    期望输出由 fill_outputs.mts 在判题沙箱实跑这些参考解回填。"""
    path = os.path.join(REF_DIR, name)
    if not os.path.isfile(path):
        raise SystemExit(f"参考解缺失：{path}（出题材料只放本机 .staging，不进公开仓库）")

LICENSE = ("题目改编自南京大学《软件分析》官方实验作业（李樾、谭添，tai-e.pascal-lab.net，仅供学习交流）；"
           "站内判题改造（文本化输入、Python 判题、数据规模裁剪） 海纳协会。仅供本校师生内部非商业学习交流使用。")

# ---------------------------------------------------------------- 语句级双语工具

def bi(paras):
    """[(zh, en), ...] → (statement, statementEn)，逐段 1:1。"""
    return "\n".join(z for z, _ in paras), "\n".join(e for _, e in paras)


# ---------------------------------------------------------------- 迷你三地址码语言的用例生成

OPS = ["+", "-", "*", "/"]
RELOPS = ["==", "!=", "<", "<=", ">", ">="]


def gen_dataflow_program(rng, n_stmt, allow_input=True):
    """生成一段确定性的迷你三地址码程序：return 收尾、下标跳转合法。"""
    lines = []
    n = n_stmt
    i = 0
    while i < n - 1:
        remain = n - 1 - i  # 还要留最后一条 return
        r = rng.random()
        if r < 0.34 and remain >= 3:
            # 赋值 a = b op c / a = b / a = k / a = input
            kind = rng.random()
            a = f"x{rng.randrange(6)}"
            if kind < 0.4:
                b, c = f"x{rng.randrange(6)}", f"x{rng.randrange(6)}"
                lines.append(f"{a} = {b} {rng.choice(OPS)} {c}")
            elif kind < 0.6:
                lines.append(f"{a} = x{rng.randrange(6)}")
            elif kind < 0.8:
                lines.append(f"{a} = {rng.randrange(10)}")
            elif allow_input:
                lines.append(f"{a} = input")
            else:
                lines.append(f"{a} = {rng.randrange(10)}")
        elif r < 0.52 and remain >= 2:
            # if x == k goto t：目标必须在 [i+1, n-2]（跳过 return 行）
            lo, hi = i + 1, n - 2
            if hi >= lo:
                t = rng.randrange(lo, hi + 1)
                lines.append(f"if x{rng.randrange(6)} {rng.choice(RELOPS)} {rng.randrange(10)} goto {t}")
        elif r < 0.62 and remain >= 2:
            t = rng.randrange(i + 1, n - 1)
            lines.append(f"goto {t}")
        elif r < 0.72:
            lines.append(f"print x{rng.randrange(6)}")
        else:
            a = f"x{rng.randrange(6)}"
            b = f"x{rng.randrange(6)}"
            if rng.random() < 0.5:
                lines.append(f"{a} = {b} {rng.choice(OPS)} {rng.randrange(9) + 1}")
            else:
                lines.append(f"{a} = x{rng.randrange(6)}")
        i += 1
    lines.append(f"return x{rng.randrange(6)}")
    return lines


def prog_to_input(lines, extra_head=None):
    n = len(lines)
    head = f"{n}" if extra_head is None else f"{n} {extra_head}"
    return head + "\n" + "\n".join(lines) + "\n"


# ---------------------------------------------------------------- 用例数据（公开 2 个 + 隐藏 3–4 个）

def cases_for(kind, public_inputs, hidden_inputs, time_ms=2000, mem=256):
    return {
        "kind": "io",
        "cases": (
            [{"input": inp, "output": "", "hidden": False} for inp in public_inputs]
            + [{"input": inp, "output": "", "hidden": True} for inp in hidden_inputs]
        ),
        "compare": "exact",
        "_timeMs": time_ms,
        "_mem": mem,
    }


# ================================================================ A1 数据流分析

A1_INTRO = bi([
    ("对应官方实验作业 A1（活跃变量分析和迭代求解器）与第 3–4 讲内容。站内把官方在 Tai-e（Java）框架里实现的"
     "作业改编成语言无关的文本题：给定一段迷你三地址码程序与其控制流，实现课堂伪代码里的数据流分析算法，"
     "输出每个程序点的分析结果。",
     "Corresponds to official assignment A1 (live variable analysis and the iterative solver) and Lectures 3-4. "
     "The on-site version turns the official Tai-e (Java) assignment into language-neutral text problems: given a "
     "mini three-address-code program and its control flow, implement the data-flow algorithms from the lecture "
     "pseudocode and output the analysis result at each program point."),
    ("两种输入输出语言都行？本作业只开 Python 判题；想用 Java 做官方原版作业，请到课程页链接的官方实验主页。",
     "Only Python is accepted here; for the original Java/Tai-e version, follow the official assignment pages "
     "linked from the course page."),
])


def live_variables_statements():
    paras = [
        ("## 题目：活跃变量分析", "## Problem: Live Variable Analysis"),
        ("实现后向的**活跃变量分析（Live Variables Analysis）**：对每条语句 $s$，$\\mathrm{OUT}[s]$ 是「$s$ 执行完之后，"
         "其值在从 $s$ 出发的某条路径上、在 $s$ 之前不会被重新定值地被使用」的变量集合（may 分析，并集合并）。",
         "Implement backward **live variable analysis**: for each statement $s$, $\\mathrm{OUT}[s]$ is the set of "
         "variables whose value may be used, before being overwritten, along some path starting after $s$ "
         "(a may analysis, merged by union)."),
        ("**数据流方程**（$\\mathrm{use}$ 是本条语句读的变量、$\\mathrm{def}$ 是写的变量）："
         "$$\\mathrm{IN}[s] = \\mathrm{use}[s] \\cup (\\mathrm{OUT}[s] - \\mathrm{def}[s]), \\qquad "
         "\\mathrm{OUT}[s] = \\bigcup_{p \\in succ(s)} \\mathrm{IN}[p]$$"
         "没有后继的语句（`return`）$\\mathrm{OUT} = \\varnothing$。",
         "**Data-flow equations** ($\\mathrm{use}$ = variables read, $\\mathrm{def}$ = variable written): "
         "$$\\mathrm{IN}[s] = \\mathrm{use}[s] \\cup (\\mathrm{OUT}[s] - \\mathrm{def}[s]), \\qquad "
         "\\mathrm{OUT}[s] = \\bigcup_{p \\in succ(s)} \\mathrm{IN}[p]$$ "
         "A statement with no successor (`return`) has $\\mathrm{OUT} = \\varnothing$."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行一个整数 $N$（$1 \\le N \\le 200$）。接下来 $N$ 行是语句，第 $i$ 行（从 0 计）是下面之一：",
         "Line 1 holds one integer $N$ ($1 \\le N \\le 200$). The next $N$ lines are statements; line $i$ "
         "(0-indexed) is one of:"),
        ("- `a = b OP c`：二元运算，`OP` 是 `+ - * /` 之一；\n"
         "- `a = b`：拷贝；\n"
         "- `a = 7`：常数装载（右侧是非负整数常量）；\n"
         "- `a = input`：读入未知值（不读任何变量、定义 `a`）；\n"
         "- `if a RELOP k goto t`：条件跳转，`RELOP` 是 `== != < <= > >=` 之一，`k` 是整数常量，"
         "`t`（$0 \\le t < N$）是目标语句下标；\n"
         "- `goto t`：无条件跳转；\n"
         "- `return a`：返回（没有后继）；\n"
         "- `print a`：使用 `a`，不定值。",
         "- `a = b OP c`: binary operation, `OP` is one of `+ - * /`;\n"
         "- `a = b`: copy;\n"
         "- `a = 7`: constant load (right side is a non-negative integer constant);\n"
         "- `a = input`: unknown value (reads nothing, defines `a`);\n"
         "- `if a RELOP k goto t`: conditional jump, `RELOP` is one of `== != < <= > >=`, `k` an integer "
         "constant, `t` ($0 \\le t < N$) the target statement index;\n"
         "- `goto t`: unconditional jump;\n"
         "- `return a`: return (no successors);\n"
         "- `print a`: uses `a`, defines nothing."),
        ("控制流：非跳转语句的后继是 $i+1$（若存在）；`goto t` 的后继只有 $t$；`if … goto t` 的后继是 $t$ 与 $i+1$ "
         "（若存在）；`return` 没有后继。保证 $N-1$ 行（最后一条）是 `return`。",
         "Control flow: a non-jump statement's successor is $i+1$ (if it exists); `goto t` has only $t$; "
         "`if ... goto t` has successors $t$ and $i+1$ (if it exists); `return` has none. The last statement "
         "(line $N-1$) is guaranteed to be `return`."),
        ("## 输出格式", "## Output Format"),
        ("输出 $N$ 行：第 $i$ 行是语句 $i$ 的 $\\mathrm{OUT}[i]$，按变量名**字典序**空格分隔；空集输出 `-`。",
         "Output $N$ lines: line $i$ is $\\mathrm{OUT}[i]$ of statement $i$, variables sorted in "
         "**lexicographic order** and space-separated; print `-` for the empty set."),
        ("## 样例", "## Example"),
        ("```text\n输入\n5\nx0 = 1\nx1 = x0\nx2 = x0 + x1\nprint x1\nreturn x2\n输出\nx0\nx0 x1\nx1 x2\nx2\n- \n```\n"
         "解释：后向走方程——末条 `return x2` 没有后继，OUT 为空；$\\mathrm{OUT}[3]=\\mathrm{IN}[4]=\\{x2\\}$；"
         "$\\mathrm{OUT}[2]=\\mathrm{IN}[3]=\\{x1,x2\\}$；$\\mathrm{OUT}[1]=\\mathrm{IN}[2]=\\{x0,x1\\}$（语句 2 还要读它们）；"
         "$\\mathrm{OUT}[0]=\\mathrm{IN}[1]=\\{x0\\}$。",
         "```text\nInput\n5\nx0 = 1\nx1 = x0\nx2 = x0 + x1\nprint x1\nreturn x2\nOutput\nx0\nx0 x1\nx1 x2\nx2\n- \n```\n"
         "Explanation: walking the backward equations — the final `return x2` has no successors, so its OUT is "
         "empty; $\\mathrm{OUT}[3]=\\mathrm{IN}[4]=\\{x2\\}$; $\\mathrm{OUT}[2]=\\mathrm{IN}[3]=\\{x1,x2\\}$; "
         "$\\mathrm{OUT}[1]=\\mathrm{IN}[2]=\\{x0,x1\\}$ (statement 2 still reads them); "
         "$\\mathrm{OUT}[0]=\\mathrm{IN}[1]=\\{x0\\}$."),
    ]
    return bi(paras)


def available_expressions_statements():
    paras = [
        ("## 题目：可用表达式分析", "## Problem: Available Expressions Analysis"),
        ("实现前向的**可用表达式分析（Available Expressions Analysis）**（must 分析，交集合并）。表达式记法：语句 "
         "`a = b OP c` 生成表达式 `b OP c`（原样字符串，如 `x0 + x1`）；程序里出现过的所有表达式构成全集 $U$。",
         "Implement forward **available expression analysis** (a must analysis, merged by intersection). "
         "Expression notation: statement `a = b OP c` generates the expression `b OP c` (the literal string, "
         "e.g. `x0 + x1`); the universe $U$ is all expressions appearing in the program."),
        ("**数据流方程**："
         "$$\\mathrm{OUT}[s] = \\mathrm{gen}[s] \\cup (\\mathrm{IN}[s] - \\mathrm{kill}[s]), \\qquad "
         "\\mathrm{IN}[s] = \\bigcap_{p \\in pred(s)} \\mathrm{OUT}[p]$$"
         "其中 $\\mathrm{kill}[s] = \\{\\ e \\in U : \\mathrm{def}(s) \\text{ 出现在 } e \\text{ 里}\\ \\}$（凡含被写变量的表达式被杀死），"
         "$\\mathrm{gen}[s] = \\{\\ b\\ \\mathrm{OP}\\ c\\ \\}$（当 $s$ 是 `a = b OP c` 且 $a \\notin \\{b, c\\}$；否则为空）。",
         "**Data-flow equations**: "
         "$$\\mathrm{OUT}[s] = \\mathrm{gen}[s] \\cup (\\mathrm{IN}[s] - \\mathrm{kill}[s]), \\qquad "
         "\\mathrm{IN}[s] = \\bigcap_{p \\in pred(s)} \\mathrm{OUT}[p]$$ "
         "where $\\mathrm{kill}[s] = \\{\\ e \\in U : \\mathrm{def}(s) \\text{ occurs in } e\\ \\}$ (any expression "
         "containing the written variable is killed) and $\\mathrm{gen}[s] = \\{\\ b\\ \\mathrm{OP}\\ c\\ \\}$ when $s$ is "
         "`a = b OP c` with $a \\notin \\{b, c\\}$ (otherwise empty)."),
        ("**边界与初值（本讲最重要的坑）**：入口的 $\\mathrm{IN}$ 为空集；除入口外的所有结点 $\\mathrm{OUT}$ 初始化为全集 $U$；"
         "没有前驱且不是入口的语句，$\\mathrm{IN}$ 保持为 $U$（沿「还没走过」的路径什么都不能排除）；没有后继的语句照常计算。",
         "**Boundary and initialization (the key pitfall)**: the entry's $\\mathrm{IN}$ is the empty set; every "
         "other node's $\\mathrm{OUT}$ starts at the full universe $U$; a node with no predecessors and not the "
         "entry keeps $\\mathrm{IN} = U$ (nothing can be excluded along a not-yet-taken path); nodes without "
         "successors are computed as usual."),
        ("## 输入格式", "## Input Format"),
        ("与第 1 题完全相同的迷你三地址码（同样的语句集合与控制流约定），保证至少有一条二元运算语句。",
         "The same mini three-address code as Task 1 (same statement forms and control-flow conventions); the "
         "program is guaranteed to contain at least one binary-operation statement."),
        ("## 输出格式", "## Output Format"),
        ("输出 $N$ 行：第 $i$ 行是 $\\mathrm{IN}[i]$，按表达式字符串**字典序**空格分隔；空集输出 `-`。",
         "Output $N$ lines: line $i$ is $\\mathrm{IN}[i]$, expressions sorted in **lexicographic order** and "
         "space-separated; print `-` for the empty set."),
        ("## 样例", "## Example"),
        ("```text\n输入\n5\nx0 = 1\nx1 = x0 + 2\nx2 = x0 + 2\nprint x1\nreturn x2\n输出\n- \n- \nx0 + 2\nx0 + 2\nx0 + 2\n```\n"
         "解释：入口（第 0 条语句）的 IN 为空；`x1 = x0 + 2` 之前表达式还没算过，IN 也是空；"
         "从第 2 条语句起 `x0 + 2` 已在所有路径上算出且 `x0` 未被改写，一路可用到出口。",
         "```text\nInput\n5\nx0 = 1\nx1 = x0 + 2\nx2 = x0 + 2\nprint x1\nreturn x2\nOutput\n- \n- \nx0 + 2\nx0 + 2\nx0 + 2\n```\n"
         "Explanation: the entry (statement 0) has empty IN; before `x1 = x0 + 2` the expression has not been "
         "computed yet, so that IN is also empty; from statement 2 onward `x0 + 2` has been computed on every "
         "path and `x0` is never rewritten, so it stays available to the exit."),
    ]
    return bi(paras)


# ================================================================ 通用骨架与参考解（模板）

SKELETON_IO = '''\
# 读入迷你三地址码程序，实现题目要求的分析，输出结果。
# 你只需要修改这个文件；判题用 stdin / stdout。
import sys

def main():
    data = sys.stdin.read().split("\\n")
    n = int(data[0])
    stmts = [data[i + 1] for i in range(n)]
    # TODO: 解析语句、构建控制流、运行分析算法，输出结果
    print(n)  # 占位输出：把它换成真正的答案

if __name__ == "__main__":
    main()
'''



def gen_a1():
    """A1 数据流分析（活跃变量 + 可用表达式）。"""
    pkg = "a1-dataflow"
    stmt_zh, stmt_en = live_variables_statements()
    probs = []

    # 题 1 live-variables
    pub = [prog_to_input(gen_dataflow_program(random.Random(11), 8)),
           prog_to_input(gen_dataflow_program(random.Random(12), 14))]
    hid = [prog_to_input(gen_dataflow_program(random.Random(13), 12)),
           prog_to_input(gen_dataflow_program(random.Random(14), 18)),
           prog_to_input(gen_dataflow_program(random.Random(15), 9)),
           prog_to_input(gen_dataflow_program(random.Random(16), 25))]
    probs.append({
        "id": "live-variables", "title": "第 1 题：活跃变量分析（后向 may 数据流）",
        "titleEn": "Task 1: Live Variable Analysis (backward may dataflow)",
        "kind": "function", "languages": ["python"], "difficulty": "medium",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["live-variables.py"],
        "focus": {"file": "live-variables.py"},
        "tests": cases_for("io", pub, hid),
        "hints": [
            "先把每条语句的 use/def 抽出来（if/print/return 只用不写，input 只写不用，二元运算读两个操作数），再按「goto/if/return/顺序」四类写出后继表。",
            "后向分析要逆序扫描；汇合是并集：OUT[i] = 所有后继 IN 的并。迭代到一轮下来没有任何集合变化为止。",
            "终止性由格保证（每轮每个集合只会变大、变量有限），放心写朴素迭代；输出前对每个集合 sorted()。",
        ],
        "knowledge": [
            {"label": "数据流分析应用（讲义）", "href": "/courses/nju-softwareanalysis/learn/l03-dfa-applications-1"},
            {"label": "学习指南（怎么提交作业）", "href": "/courses/nju-softwareanalysis/learn/guide"},
        ],
        "tags": ["活跃变量", "数据流分析", "后向分析"],
    })
    require_ref("live-variables.py")

    # 题 2 available-expressions
    stmt_zh, stmt_en = available_expressions_statements()
    pub = [prog_to_input(gen_dataflow_program(random.Random(21), 8, allow_input=False)),
           prog_to_input(gen_dataflow_program(random.Random(22), 12, allow_input=False))]
    hid = [prog_to_input(gen_dataflow_program(random.Random(23), 10, allow_input=False)),
           prog_to_input(gen_dataflow_program(random.Random(24), 16, allow_input=False)),
           prog_to_input(gen_dataflow_program(random.Random(25), 20, allow_input=False)),
           prog_to_input(gen_dataflow_program(random.Random(26), 26, allow_input=False))]
    probs.append({
        "id": "available-expressions", "title": "第 2 题：可用表达式分析（前向 must 数据流）",
        "titleEn": "Task 2: Available Expressions Analysis (forward must dataflow)",
        "kind": "function", "languages": ["python"], "difficulty": "medium",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["available-expressions.py"],
        "focus": {"file": "available-expressions.py"},
        "tests": cases_for("io", pub, hid),
        "hints": [
            "全集 U = 程序里所有「a = b OP c」右边的字符串。kill 的判定：表达式拆成 token 后含被写变量即死。",
            "must 分析合并用交集；初始化用全集（入口除外）——想清楚为什么全空初始化会把结果算错（见讲义「边界与初值」）。",
            "没有前驱且不是入口的语句 IN 保持全集；迭代顺序任意，收敛后结果唯一。",
        ],
        "knowledge": [
            {"label": "可用表达式（讲义）", "href": "/courses/nju-softwareanalysis/learn/l04-dfa-applications-2"},
            {"label": "数据流分析基础：格与不动点（讲义）", "href": "/courses/nju-softwareanalysis/learn/l05-dfa-foundations-1"},
        ],
        "tags": ["可用表达式", "数据流分析", "前向分析"],
    })
    require_ref("available-expressions.py")

    intro_zh, intro_en = A1_INTRO
    write_package(pkg, "作业 1：数据流分析（活跃变量与可用表达式）",
                  "Assignment 1: Data Flow Analysis (Live Variables and Available Expressions)",
                  "a1-dataflow", intro_zh, intro_en, probs)


def main_gen():
    os.makedirs(JUDGE_DATA_DIR, exist_ok=True)
    from gen_a2 import gen_a2
    from gen_a3 import gen_a3
    from gen_a4 import gen_a4
    from gen_a5 import gen_a5
    gen_a1()
    gen_a2()
    gen_a3()
    gen_a4()
    gen_a5()


def write_package(pkg_id, title_zh, title_en, item, intro_zh, intro_en, problems):
    d = os.path.join(COURSE_DIR, pkg_id)
    files_dir = os.path.join(d, "files")
    os.makedirs(files_dir, exist_ok=True)
    public = []
    judge_data_problems = []
    for p in problems:
        t = p["tests"]
        time_ms, mem = t.pop("_timeMs"), t.pop("_mem")
        p["timeMs"], p["memoryMb"] = time_ms, mem
        # 公开版：隐藏用例留空占位
        pub_tests = {"kind": "io",
                     "cases": [{"input": c["input"], "output": c["output"] if not c["hidden"] else "",
                                "hidden": c["hidden"]} for c in t["cases"]],
                     "compare": t["compare"]}
        judge_tests = {"kind": "io",
                       "cases": [{"input": c["input"], "output": c["output"], "hidden": c["hidden"]} for c in t["cases"]],
                       "compare": t["compare"]}
        q = dict(p)
        q["tests"] = pub_tests
        public.append(q)
        jd = {"id": f"nju-softwareanalysis/{pkg_id}/{p['id']}", "tests": judge_tests}
        judge_data_problems.append((p["id"], jd))
        # 起始代码
        open(os.path.join(files_dir, p["editable"][0]), "w").write(SKELETON_IO)
    assign = {
        "format": "hiana-assignment@1", "course": "nju-softwareanalysis", "id": pkg_id,
        "title": title_zh, "semester": "sp20", "language": "zh",
        "source": "https://tai-e.pascal-lab.net/intro/overview.html",
        "license": LICENSE, "item": item, "repoDir": f"assignment/{pkg_id.split('-')[0]}",
        "intro": intro_zh, "introEn": intro_en, "problems": public,
    }
    with open(os.path.join(d, "assignment.json"), "w", encoding="utf8") as f:
        json.dump(assign, f, ensure_ascii=False, indent=1)
    for pid, jd in judge_data_problems:
        flat = jd["id"].replace("/", "__")
        with open(os.path.join(JUDGE_DATA_DIR, flat + ".json"), "w", encoding="utf8") as f:
            json.dump(jd, f, ensure_ascii=False, indent=1)
    print(f"{pkg_id}: {len(problems)} 题")


if __name__ == "__main__":
    main_gen()
