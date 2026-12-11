#!/usr/bin/env python3
"""A2：常量传播与死代码检测（官方 A2/A3 的站内改编）。"""

import os
import random

from gen_assignments import bi, cases_for, prog_to_input, write_package, require_ref

INTRO = bi([
    ("对应官方实验作业 A2（常量传播和 Worklist 求解器）与 A3（死代码检测）。语言与第 1 次作业相同"
     "（迷你三地址码，官方 A3 正是「常量折叠剪枝 + 死赋值」两步）。",
     "Corresponds to official assignments A2 (constant propagation with the worklist solver) and A3 (dead code "
     "detection). Same language as Assignment 1 (mini three-address code); official A3 is exactly the two "
     "steps: fold-then-prune plus dead stores."),
])


def constant_propagation_statements():
    paras = [
        ("## 题目：常量传播", "## Problem: Constant Propagation"),
        ("实现**常量传播分析**：判断每个程序点上每个变量的值是「还没定义（UNDEF）」「常量 $c$」还是「非常量（NAC）」。"
         "这是前向的 may 分析，值格为 $\\mathrm{UNDEF} \\sqsubset c \\sqsubset \\mathrm{NAC}$（每个变量独立取值，整体是积格）。",
         "Implement **constant propagation**: decide whether, at each program point, each variable is UNDEF "
         "(not yet defined), a constant $c$, or not-a-constant (NAC). It is a forward may analysis over the "
         "value lattice $\\mathrm{UNDEF} \\sqsubset c \\sqsubset \\mathrm{NAC}$ (one lattice per variable; the "
         "whole state is the product lattice)."),
        ("**合并（meet）规则**（在控制流汇合点按变量逐个合并）："
         "$$\\mathrm{UNDEF} \\sqcap x = x, \\qquad c \\sqcap c = c, \\qquad c_1 \\sqcap c_2 = \\mathrm{NAC}\\ (c_1 \\ne c_2), "
         "\\qquad \\mathrm{NAC} \\sqcap x = \\mathrm{NAC}$$",
         "**Meet rules** (merged per variable at control-flow joins): "
         "$$\\mathrm{UNDEF} \\sqcap x = x, \\qquad c \\sqcap c = c, \\qquad c_1 \\sqcap c_2 = \\mathrm{NAC}\\ (c_1 \\ne c_2), "
         "\\qquad \\mathrm{NAC} \\sqcap x = \\mathrm{NAC}$$"),
        ("**传递函数**：`a = 常数` 得该常数；`a = input` 得 NAC；`a = b` 拷贝 $b$ 的值；"
         "`a = b OP c`：两个操作数都是常量则算出结果（除法按 C 语言**向零截断的整数除法**，除数为 0 记 NAC），"
         "任一操作数是 NAC 则得 NAC，否则（有 UNDEF、无 NAC）得 UNDEF。`if`、`print`、`return`、`goto` 不改变任何值。"
         "入口的 IN 为全 UNDEF。",
         "**Transfer functions**: `a = constant` yields that constant; `a = input` yields NAC; `a = b` copies the "
         "value of `b`; for `a = b OP c`: if both operands are constants, compute the result (division is C-style "
         "truncating integer division; division by zero yields NAC); if any operand is NAC, the result is NAC; "
         "otherwise (some UNDEF, no NAC) the result is UNDEF. `if`, `print`, `return` and `goto` change nothing. "
         "The entry IN is all-UNDEF."),
        ("迭代求不动点（朴素迭代或 Worklist 均可，结果相同）。",
         "Iterate to a fixed point (naive iteration or worklist — same result)."),
        ("## 输入格式", "## Input Format"),
        ("与作业 1 相同的迷你三地址码：第 1 行 $N$，接下来 $N$ 行语句，最后一条保证是 `return`。",
         "The same mini three-address code as Assignment 1: line 1 is $N$, then $N$ statements, the last one "
         "guaranteed to be `return`."),
        ("## 输出格式", "## Output Format"),
        ("设 $V$ 是程序中**出现过的全部变量**（按字典序）。输出 $N$ 行：第 $i$ 行是 $\\mathrm{OUT}[i]$，"
         "按 $V$ 的顺序逐个输出 `变量=值`，值为整数、`nac` 或 `undef`，彼此用空格分隔。",
         "Let $V$ be all variables appearing in the program (sorted lexicographically). Output $N$ lines: "
         "line $i$ is $\\mathrm{OUT}[i]$, written as space-separated `var=value` tokens over $V$ in order, "
         "where each value is an integer, `nac`, or `undef`."),
        ("## 样例", "## Example"),
        ("```text\n输入\n7\nx0 = 3\nx1 = x0 + 1\nx2 = input\nif x0 == 3 goto 5\nx3 = 5\nx4 = x1 + x2\nreturn x4\n"
         "输出\nx0=3 x1=undef x2=undef x3=undef x4=undef\n"
         "x0=3 x1=4 x2=undef x3=undef x4=undef\n"
         "x0=3 x1=4 x2=nac x3=undef x4=undef\n"
         "x0=3 x1=4 x2=nac x3=undef x4=undef\n"
         "x0=3 x1=4 x2=nac x3=5 x4=undef\n"
         "x0=3 x1=4 x2=nac x3=5 x4=nac\n"
         "x0=3 x1=4 x2=nac x3=5 x4=nac\n```\n"
         "解释：语句 5 的 IN 是语句 3（跳转来）与语句 4（顺序来）的合并；$x3$ 一边 UNDEF 一边 5，"
         "按 $\\mathrm{UNDEF} \\sqcap 5 = 5$ 合并。",
         "```text\nInput\n7\nx0 = 3\nx1 = x0 + 1\nx2 = input\nif x0 == 3 goto 5\nx3 = 5\nx4 = x1 + x2\nreturn x4\n"
         "Output\nx0=3 x1=undef x2=undef x3=undef x4=undef\n"
         "x0=3 x1=4 x2=undef x3=undef x4=undef\n"
         "x0=3 x1=4 x2=nac x3=undef x4=undef\n"
         "x0=3 x1=4 x2=nac x3=undef x4=undef\n"
         "x0=3 x1=4 x2=nac x3=5 x4=undef\n"
         "x0=3 x1=4 x2=nac x3=5 x4=nac\n"
         "x0=3 x1=4 x2=nac x3=5 x4=nac\n```\n"
         "Explanation: the IN of statement 5 merges the jump from statement 3 with the fall-through from "
         "statement 4; $x3$ is UNDEF on one side and 5 on the other, merged by $\\mathrm{UNDEF} \\sqcap 5 = 5$."),
    ]
    return bi(paras)


def dead_code_statements():
    paras = [
        ("## 题目：死代码检测", "## Problem: Dead Code Detection"),
        ("按官方作业 A3 的口径实现两类死代码：**不可达语句**（常量折叠剪掉边之后再也到不了）与**死赋值**"
         "（对「赋值之后不再被用」的变量的赋值）。",
         "Implement the two categories of dead code from official assignment A3: **unreachable statements** "
         "(no longer reachable after constant-folded branch pruning) and **dead stores** (assignments to a "
         "variable that is never used afterwards)."),
        ("**第一步：常量传播。** 按第 1 题的规则求每个语句的 $\\mathrm{OUT}$ 到不动点。",
         "**Step 1: constant propagation.** Run Task 1's rules to a fixed point, obtaining $\\mathrm{OUT}$ of "
         "every statement."),
        ("**第二步：剪枝。** 对每条 `if a RELOP k goto t`：若 $a$ 在该语句的 $\\mathrm{OUT}$ 里是常量 $c$，"
         "则求值 $c \\,\\mathrm{RELOP}\\, k$：为真则只保留跳转边（后继只有 $t$），为假则只保留顺序边（后继只有 $i+1$）；"
         "$a$ 是 NAC 或 UNDEF 时两条边都保留。`goto` 不受影响。",
         "**Step 2: pruning.** For each `if a RELOP k goto t`: if $a$ is the constant $c$ in that statement's "
         "$\\mathrm{OUT}$, evaluate $c\\,\\mathrm{RELOP}\\,k$: if true keep only the jump edge (successor is just "
         "$t$); if false keep only the fall-through edge (successor is just $i+1$); if $a$ is NAC or UNDEF keep "
         "both. `goto` statements are unaffected."),
        ("**第三步：可达性。** 在剪枝后的控制流图上，从语句 0 出发做可达性标记；到不了的语句是**不可达语句**。"
         "**第四步：死赋值。** 在只含**可达语句**的剪枝后控制流图上做后向活跃变量分析："
         "一条可达的赋值语句（`a = …`，包括 `a = input`），若 $a \\notin \\mathrm{OUT}[s]$，它是**死赋值**。",
         "**Step 3: reachability.** On the pruned control-flow graph, mark the statements reachable from "
         "statement 0; the rest are **unreachable statements**. **Step 4: dead stores.** Run backward live "
         "variable analysis on the pruned graph restricted to **reachable statements**: a reachable assignment "
         "(`a = ...`, including `a = input`) with $a \\notin \\mathrm{OUT}[s]$ is a **dead store**."),
        ("## 输入格式", "## Input Format"),
        ("与第 1 题相同的迷你三地址码。",
         "The same mini three-address code as Task 1."),
        ("## 输出格式", "## Output Format"),
        ("输出两行：第 1 行是全部**不可达语句**的下标，升序空格分隔（没有则 `-`）；"
         "第 2 行是全部**死赋值**的下标，升序空格分隔（没有则 `-`）。不可达语句不再重复计入死赋值。",
         "Output two lines: line 1 lists the indices of all **unreachable statements** in ascending order "
         "space-separated (`-` if none); line 2 lists the indices of all **dead stores** in ascending order "
         "space-separated (`-` if none). Unreachable statements are not double-counted as dead stores."),
        ("## 样例", "## Example"),
        ("```text\n输入\n7\nx0 = 3\nif x0 == 3 goto 3\nx1 = 7\nx1 = input\nx2 = x0 + 1\nprint x2\nreturn x0\n"
         "输出\n2\n3\n```\n"
         "解释：$x0 \\equiv 3$，语句 1 的条件恒真，语句 2 不可达；语句 3 给 $x1$ 赋值，但 $x1$ 从未被读，是死赋值。",
         "```text\nInput\n7\nx0 = 3\nif x0 == 3 goto 3\nx1 = 7\nx1 = input\nx2 = x0 + 1\nprint x2\nreturn x0\n"
         "Output\n2\n3\n```\n"
         "Explanation: $x0 \\equiv 3$, so the condition at statement 1 is always true and statement 2 is "
         "unreachable; statement 3 assigns $x1$, which is never read, so it is a dead store."),
    ]
    return bi(paras)


def gen_consty_program(rng, n, force_folds=True):
    """生成富含可折叠分支的程序：x0 先定常数，if 与之比较。"""
    lines = [f"x0 = {rng.randrange(1, 6)}"]
    i = 1
    while i < n - 1:
        r = rng.random()
        if force_folds and r < 0.28 and i + 2 < n - 1:
            t = rng.randrange(i + 1, n - 1)
            lines.append(f"if x0 == {lines[0].split('= ')[1]} goto {t}")
        elif r < 0.45:
            lines.append(f"x{rng.randrange(1, 7)} = x{rng.randrange(0, 7)} {rng.choice(['+', '-', '*'])} {rng.randrange(9)}")
        elif r < 0.6:
            lines.append(f"x{rng.randrange(1, 7)} = {rng.randrange(10)}")
        elif r < 0.7:
            lines.append(f"x{rng.randrange(1, 7)} = input")
        elif r < 0.8:
            t = rng.randrange(1, n - 1)
            lines.append(f"goto {t}")
        elif r < 0.9:
            lines.append(f"print x{rng.randrange(0, 7)}")
        else:
            lines.append(f"if x{rng.randrange(0, 7)} {rng.choice(['==', '!=', '<', '>'])} {rng.randrange(10)} goto {rng.randrange(1, n - 1)}")
        i += 1
    lines.append(f"return x{rng.randrange(0, 7)}")
    # 修正所有跳转目标越界（目标必须 < n-1，避免跳到 return 之外的语句；其实跳到最后一条 return 也合法，保留）
    fixed = []
    n2 = len(lines)
    for s in lines:
        if " goto " in s:
            head, t = s.rsplit(" goto ", 1)
            t = int(t)
            t = max(0, min(t, n2 - 1))
            fixed.append(f"{head} goto {t}")
        else:
            fixed.append(s)
    return fixed


def gen_a2():
    stmt_zh, stmt_en = constant_propagation_statements()
    probs = []

    pub = ["7\nx0 = 3\nx1 = x0 + 1\nx2 = input\nif x0 == 3 goto 5\nx3 = 5\nx4 = x1 + x2\nreturn x4\n",
           "6\nx0 = 2\nx1 = x0 * 3\nx2 = x1 - 4\nx3 = x2 / 2\nprint x3\nreturn x3\n"]
    hid = [prog_to_input(gen_consty_program(random.Random(31), 12)),
           prog_to_input(gen_consty_program(random.Random(32), 16)),
           prog_to_input(gen_consty_program(random.Random(33), 10)),
           prog_to_input(gen_consty_program(random.Random(34), 22)),
           prog_to_input(gen_consty_program(random.Random(35), 28, force_folds=False))]
    probs.append({
        "id": "constant-propagation", "title": "第 1 题：常量传播（UNDEF / 常量 / NAC）",
        "titleEn": "Task 1: Constant Propagation (UNDEF / constant / NAC)",
        "kind": "function", "languages": ["python"], "difficulty": "medium",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["constant-propagation.py"],
        "focus": {"file": "constant-propagation.py"},
        "tests": cases_for("io", pub, hid, time_ms=2000),
        "hints": [
            "值用 None（UNDEF）/ 整数 / 字符串 'nac' 三态表示；合并按变量逐个做，UNDEF 是幺元。",
            "二元运算先看有没有 NAC，再看有没有 UNDEF，最后才真正算；除法向零截断用 int(a/b)。",
            "变量集合 V 从全部语句里扫出来（x 开头带数字），输出顺序 sorted(V)；朴素迭代到没有 OUT 变化即可。",
        ],
        "knowledge": [
            {"label": "常量传播与格（讲义）", "href": "/courses/nju-softwareanalysis/learn/l04-dfa-applications-2"},
            {"label": "格与不动点（讲义）", "href": "/courses/nju-softwareanalysis/learn/l05-dfa-foundations-1"},
        ],
        "tags": ["常量传播", "格", "Worklist"],
    })
    require_ref("constant-propagation.py")

    stmt_zh, stmt_en = dead_code_statements()
    pub = ["7\nx0 = 3\nif x0 == 3 goto 3\nx1 = 7\nx1 = input\nx2 = x0 + 1\nprint x2\nreturn x0\n",
           "6\nx0 = input\nx1 = 4\nx2 = x1 + 1\nif x1 == 4 goto 1\nx3 = 9\nreturn x2\n"]
    hid = [prog_to_input(gen_consty_program(random.Random(41), 12)),
           prog_to_input(gen_consty_program(random.Random(42), 18)),
           prog_to_input(gen_consty_program(random.Random(43), 14)),
           prog_to_input(gen_consty_program(random.Random(44), 24)),
           prog_to_input(gen_consty_program(random.Random(45), 30))]
    probs.append({
        "id": "dead-code", "title": "第 2 题：死代码检测（剪枝 + 死赋值）",
        "titleEn": "Task 2: Dead Code Detection (pruning + dead stores)",
        "kind": "function", "languages": ["python"], "difficulty": "hard",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["dead-code.py"],
        "focus": {"file": "dead-code.py"},
        "tests": cases_for("io", pub, hid, time_ms=3000),
        "hints": [
            "完整复用第 1 题：先常量传播到不动点，再按 if 语句 OUT 里的常量值剪边（真→只留跳转，假→只留顺序）。",
            "可达性从语句 0 做一遍 DFS/BFS；不可达语句直接进第一行答案，不参与后面的活跃变量。",
            "死赋值 = 可达赋值语句的写变量 ∉ 该语句的 OUT（活跃变量后向迭代，只在可达子图上算）。",
        ],
        "knowledge": [
            {"label": "死代码检测（讲义）", "href": "/courses/nju-softwareanalysis/learn/l04-dfa-applications-2"},
            {"label": "活跃变量分析（讲义）", "href": "/courses/nju-softwareanalysis/learn/l03-dfa-applications-1"},
        ],
        "tags": ["死代码", "活跃变量", "常量折叠"],
    })
    require_ref("dead-code.py")

    intro_zh, intro_en = INTRO
    write_package("a2-constant", "作业 2：常量传播与死代码检测",
                  "Assignment 2: Constant Propagation and Dead Code Detection",
                  "a2-constant", intro_zh, intro_en, probs)
