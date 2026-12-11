#!/usr/bin/env python3
"""A4：指针分析（官方 A5 的站内改编：Andersen 基础版 + 字段敏感 PFG 版）。"""

import os
import random

from gen_assignments import bi, cases_for, write_package, require_ref

INTRO = bi([
    ("对应官方实验作业 A5（非上下文敏感指针分析）与第 8–10 讲内容。站内拆成两题："
     "第 1 题只含分配与拷贝（Andersen 包含式分析），第 2 题加上字段读写（store/load，字段敏感、指针流图传播），"
     "正是官方 A5 的两段式结构。",
     "Corresponds to official assignment A5 (context-insensitive pointer analysis) and Lectures 8-10. It is "
     "split into two tasks: Task 1 handles only allocation and copy (Andersen-style inclusion analysis); "
     "Task 2 adds field stores/loads (field-sensitive, propagated over the pointer flow graph) — exactly the "
     "two-part structure of official A5."),
    ("对象按**分配点**抽象：第 $i$ 条语句（0 起）上的 `new` 对应抽象对象 $o_i$。",
     "Objects are abstracted per **allocation site**: a `new` on statement $i$ (0-indexed) yields the abstract "
     "object $o_i$."),
])


def andersen_statements():
    paras = [
        ("## 题目：Andersen 包含式指针分析", "## Problem: Andersen-Style Inclusion-Based Pointer Analysis"),
        ("实现只含**分配**与**拷贝**两种语句的指针分析：求每个变量的指向集 $\\mathrm{pt}(x)$（may 分析，"
         "流不敏感，输出最小不动点）。",
         "Implement pointer analysis over programs with only **allocation** and **copy** statements: compute the "
         "points-to set $\\mathrm{pt}(x)$ of every variable (a may analysis, flow-insensitive, minimal fixed "
         "point)."),
        ("**两条规则**："
         "$$x = \\texttt{new}\\ T \\ \\Rightarrow\\ o_i \\in \\mathrm{pt}(x), \\qquad x = y\\ \\Rightarrow\\ "
         "\\mathrm{pt}(y) \\subseteq \\mathrm{pt}(x)$$"
         "其中 $o_i$ 是该分配点对应的抽象对象。全部约束建好后，从空集出发迭代传播直到不动点（最小模型）。",
         "**Two rules**: "
         "$$x = \\texttt{new}\\ T \\ \\Rightarrow\\ o_i \\in \\mathrm{pt}(x), \\qquad x = y\\ \\Rightarrow\\ "
         "\\mathrm{pt}(y) \\subseteq \\mathrm{pt}(x)$$ "
         "where $o_i$ is the abstract object of that allocation site. After collecting all constraints, "
         "propagate from empty sets to a fixed point (the least model)."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行两个整数 $N$、$Q$（语句数、查询数）。接下来 $N$ 行，每行是 `a = new T`（类型名 $T$ 任意）或 "
         "`a = b`（$a \\ne b$ 保证成立；变量名是小写字母开头的标识符）。最后 $Q$ 行每行 `query x`。",
         "Line 1 holds two integers $N$ and $Q$ (numbers of statements and queries). Each of the next $N$ lines "
         "is `a = new T` (the type name $T$ is arbitrary) or `a = b` ($a \\ne b$ is guaranteed; variable names "
         "are lowercase identifiers). The last $Q$ lines are `query x`."),
        ("## 输出格式", "## Output Format"),
        ("输出 $Q$ 行：第 $i$ 行是第 $i$ 个查询变量的指向集，形如 `o<下标>`，按下标升序空格分隔；空集输出 `-`。",
         "Output $Q$ lines: line $i$ is the points-to set of the $i$-th queried variable, written as `o<index>` "
         "tokens in ascending index order, space-separated; print `-` for the empty set."),
        ("## 样例", "## Example"),
        ("```text\n输入\n5 3\na = new A\nb = a\nc = new B\nd = b\nb = c\nquery a\nquery b\nquery d\n"
         "输出\no0\no0 o2\no0 o2\n```\n"
         "解释：$o_0 \\in \\mathrm{pt}(a)$，$o_2 \\in \\mathrm{pt}(c)$；拷贝约束 $\\mathrm{pt}(a) \\subseteq "
         "\\mathrm{pt}(b)$、$\\mathrm{pt}(b) \\subseteq \\mathrm{pt}(d)$、$\\mathrm{pt}(c) \\subseteq "
         "\\mathrm{pt}(b)$ 传递到不动点。",
         "```text\nInput\n5 3\na = new A\nb = a\nc = new B\nd = b\nb = c\nquery a\nquery b\nquery d\n"
         "Output\no0\no0 o2\no0 o2\n```\n"
         "Explanation: $o_0 \\in \\mathrm{pt}(a)$ and $o_2 \\in \\mathrm{pt}(c)$; the copy constraints "
         "$\\mathrm{pt}(a) \\subseteq \\mathrm{pt}(b)$, $\\mathrm{pt}(b) \\subseteq \\mathrm{pt}(d)$, "
         "$\\mathrm{pt}(c) \\subseteq \\mathrm{pt}(b)$ propagate to the fixed point."),
    ]
    return bi(paras)


def pfg_statements():
    paras = [
        ("## 题目：字段敏感指针分析与指针流图", "## Problem: Field-Sensitive Pointer Analysis and the PFG"),
        ("在第 1 题的语言里加入**字段写入（store）与字段读取（load）**，实现完整的字段敏感指针分析"
         "（官方 A5 的核心）：",
         "Add **field stores and loads** to the language of Task 1 and implement full field-sensitive pointer "
         "analysis (the core of official A5):"),
        ("$$x.f = y\\ \\Rightarrow\\ \\forall o \\in \\mathrm{pt}(x): \\mathrm{pt}(y) \\subseteq \\mathrm{pt}(o.f), "
         "\\qquad y = x.f\\ \\Rightarrow\\ \\forall o \\in \\mathrm{pt}(x): \\mathrm{pt}(o.f) \\subseteq "
         "\\mathrm{pt}(y)$$",
         "$$x.f = y\\ \\Rightarrow\\ \\forall o \\in \\mathrm{pt}(x): \\mathrm{pt}(y) \\subseteq \\mathrm{pt}(o.f), "
         "\\qquad y = x.f\\ \\Rightarrow\\ \\forall o \\in \\mathrm{pt}(x): \\mathrm{pt}(o.f) \\subseteq "
         "\\mathrm{pt}(y)$$"),
        ("store/load 的规则是**带反馈**的：$\\mathrm{pt}(x)$ 长出新对象时，相关的 store/load 要用新对象再触发一遍"
         "（对应指针流图的动态加边）。迭代到没有任何指向集再增长为止。",
         "The store/load rules are **reactive**: when $\\mathrm{pt}(x)$ gains a new object, the related stores and "
         "loads must fire again with that object (the dynamic edge insertion of the pointer flow graph). "
         "Iterate until no points-to set grows."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行两个整数 $N$、$Q$。接下来 $N$ 行语句是四类之一：`a = new T`、`a = b`、`a.f = b`、`b = a.f`"
         "（字段名单个小写字母或标识符）。最后 $Q$ 行查询：`query x`（查 $\\mathrm{pt}(x)$）或 `query x.f`"
         "（查 $\\bigcup_{o \\in \\mathrm{pt}(x)} \\mathrm{pt}(o.f)$）。",
         "Line 1 holds two integers $N$ and $Q$. Each of the next $N$ statements is one of: `a = new T`, "
         "`a = b`, `a.f = b`, `b = a.f` (field names are single lowercase letters or identifiers). The last $Q$ "
         "query lines are either `query x` (for $\\mathrm{pt}(x)$) or `query x.f` (for "
         "$\\bigcup_{o \\in \\mathrm{pt}(x)} \\mathrm{pt}(o.f)$)."),
        ("## 输出格式", "## Output Format"),
        ("输出 $Q$ 行：每行是对应查询的指向集，`o<下标>` 按下标升序空格分隔；空集输出 `-`。",
         "Output $Q$ lines: each line is the points-to set of the corresponding query, `o<index>` tokens in "
         "ascending index order, space-separated; print `-` for the empty set."),
        ("## 样例", "## Example"),
        ("```text\n输入\n5 3\na = new A\nb = new B\na.f = b\nc = a\nd = c.f\nquery a.f\nquery d\nquery b\n"
         "输出\no1\no1\no1\n```\n"
         "解释：$\\mathrm{pt}(a)=\\{o_0\\}$，store 让 $o_1 \\in \\mathrm{pt}(o_0.f)$；$\\mathrm{pt}(c)=\\{o_0\\}$，"
         "load 把 $\\mathrm{pt}(o_0.f)$ 传给 $d$。查 `a.f` 即 $\\mathrm{pt}(o_0.f)=\\{o_1\\}$。",
         "```text\nInput\n6 3\na = new A\nb = new B\na.f = b\nc = a\nd = c.f\nquery a.f\nquery d\nquery b\n"
         "Output\no1\no1\no1\n```\n"
         "Explanation: $\\mathrm{pt}(a)=\\{o_0\\}$; the store puts $o_1$ into $\\mathrm{pt}(o_0.f)$; "
         "$\\mathrm{pt}(c)=\\{o_0\\}$ and the load moves $\\mathrm{pt}(o_0.f)$ into $d$. The query `a.f` asks for "
         "$\\mathrm{pt}(o_0.f)=\\{o_1\\}$."),
    ]
    return bi(paras)


def _key(o):
    return int(o[1:])


def gen_andersen_case(rng, n, q):
    vars_ = ["a", "b", "c", "d", "e", "p", "q", "r", "s", "t"][: max(4, min(10, n // 2 + 3))]
    lines = []
    for i in range(n):
        lhs = rng.choice(vars_)
        if rng.random() < 0.35:
            lines.append(f"{lhs} = new T{rng.randrange(4)}")
        else:
            rhs = rng.choice(vars_)
            while rhs == lhs:
                rhs = rng.choice(vars_)
            lines.append(f"{lhs} = {rhs}")
    queries = [f"query {rng.choice(vars_)}" for _ in range(q)]
    return f"{n} {q}\n" + "\n".join(lines) + "\n" + "\n".join(queries) + "\n"


def gen_pfg_case(rng, n, q):
    vars_ = ["a", "b", "c", "d", "e", "u", "v", "w"]
    fields = ["f", "g", "h"]
    lines = []
    for i in range(n):
        lhs = rng.choice(vars_)
        r = rng.random()
        if r < 0.3:
            lines.append(f"{lhs} = new T{rng.randrange(3)}")
        elif r < 0.55:
            rhs = rng.choice(vars_)
            if rhs != lhs:
                lines.append(f"{lhs} = {rhs}")
            else:
                lines.append(f"{lhs} = new T0")
        elif r < 0.78:
            rhs = rng.choice(vars_)
            f = rng.choice(fields)
            if rhs != lhs:
                lines.append(f"{lhs}.{f} = {rhs}")
            else:
                lines.append(f"{lhs} = new T1")
        else:
            rhs_v = rng.choice(vars_)
            f = rng.choice(fields)
            if rhs_v != lhs:
                lines.append(f"{lhs} = {rhs_v}.{f}")
            else:
                lines.append(f"{lhs} = new T2")
    queries = []
    for _ in range(q):
        v = rng.choice(vars_)
        if rng.random() < 0.4:
            queries.append(f"query {v}.{rng.choice(fields)}")
        else:
            queries.append(f"query {v}")
    return f"{n} {q}\n" + "\n".join(lines) + "\n" + "\n".join(queries) + "\n"


def gen_a4():
    stmt_zh, stmt_en = andersen_statements()
    probs = []

    pub = ["5 3\na = new A\nb = a\nc = new B\nd = b\nb = c\nquery a\nquery b\nquery d\n"]
    hid = [gen_andersen_case(random.Random(71), 12, 4),
           gen_andersen_case(random.Random(72), 18, 5),
           gen_andersen_case(random.Random(73), 26, 6),
           gen_andersen_case(random.Random(74), 40, 6)]
    probs.append({
        "id": "andersen-basic", "title": "第 1 题：Andersen 包含式指针分析",
        "titleEn": "Task 1: Andersen-Style Inclusion-Based Pointer Analysis",
        "kind": "function", "languages": ["python"], "difficulty": "medium",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["andersen-basic.py"],
        "focus": {"file": "andersen-basic.py"},
        "tests": cases_for("io", pub, hid),
        "hints": [
            "指向集 pt(x) 用 set 存；new 直接把自己分配点的 o<i> 放进去。",
            "拷贝约束 pt(y) ⊆ pt(x) 是单向包含，不是交换；把全部约束反复扫，直到一轮没有集合变大。",
            "变量没被 new 过也可能非空（纯靠拷贝链）；查询不在任何语句里的变量输出 -。",
        ],
        "knowledge": [
            {"label": "指针分析导论（讲义）", "href": "/courses/nju-softwareanalysis/learn/l08-pointer-analysis"},
            {"label": "指针分析基础：规则与 PFG（讲义）", "href": "/courses/nju-softwareanalysis/learn/l09-pointer-foundations-1"},
        ],
        "tags": ["指针分析", "Andersen", "包含约束"],
    })
    require_ref("andersen-basic.py")

    stmt_zh, stmt_en = pfg_statements()
    pub = ["5 3\na = new A\nb = new B\na.f = b\nc = a\nd = c.f\nquery a.f\nquery d\nquery b\n"]
    hid = [gen_pfg_case(random.Random(81), 12, 4),
           gen_pfg_case(random.Random(82), 18, 5),
           gen_pfg_case(random.Random(83), 26, 6),
           gen_pfg_case(random.Random(84), 38, 7)]
    probs.append({
        "id": "pointer-pfg", "title": "第 2 题：字段敏感指针分析（store / load 与指针流图）",
        "titleEn": "Task 2: Field-Sensitive Pointer Analysis (store/load and the PFG)",
        "kind": "function", "languages": ["python"], "difficulty": "hard",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["pointer-pfg.py"],
        "focus": {"file": "pointer-pfg.py"},
        "tests": cases_for("io", pub, hid, time_ms=3000),
        "hints": [
            "字段指向集按 (对象, 字段) 开键：fpt[(o, f)]；变量指向集 pt[x]。两类集合分开存。",
            "store/load 都要「对 pt(x) 里的每个对象」执行；pt(x) 变化后要重新触发相关语句——最省事的写法是外层 while 扫全部语句直到没有集合变化。",
            "query x.f 是 ∪_{o ∈ pt(x)} fpt[(o,f)]，不是查变量 x 的集合。",
        ],
        "knowledge": [
            {"label": "指针分析基础：字段敏感与算法（讲义）", "href": "/courses/nju-softwareanalysis/learn/l10-pointer-foundations-2"},
            {"label": "指针分析基础：规则与 PFG（讲义）", "href": "/courses/nju-softwareanalysis/learn/l09-pointer-foundations-1"},
        ],
        "tags": ["指针分析", "字段敏感", "PFG", "store/load"],
    })
    require_ref("pointer-pfg.py")

    intro_zh, intro_en = INTRO
    write_package("a4-pointer", "作业 4：指针分析（Andersen 与指针流图）",
                  "Assignment 4: Pointer Analysis (Andersen and the PFG)",
                  "a4-pointer", intro_zh, intro_en, probs)
