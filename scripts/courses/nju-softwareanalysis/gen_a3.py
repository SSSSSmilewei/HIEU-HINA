#!/usr/bin/env python3
"""A3：类层次分析与调用图（官方 A4 的站内改编）。"""

import os
import random

from gen_assignments import bi, cases_for, write_package, require_ref

INTRO = bi([
    ("对应官方实验作业 A4（类层次分析与过程间常量传播）的调用图部分与第 7 讲内容。"
     "官方在 Tai-e 里做 Java 的 CHA；站内把输入简化成显式的类层次与调用点，专注 Dispatch 与 Resolve 两件事。",
     "Corresponds to the call-graph part of official assignment A4 (class hierarchy analysis and interprocedural "
     "constant propagation) and Lecture 7. The official version runs CHA on Java inside Tai-e; the on-site version "
     "gives the class hierarchy and call sites explicitly, focusing on Dispatch and Resolve."),
    ("本题只考察 **virtual call**（静态方法、构造器这类编译期已知目标的调用不需要类层次分析）。"
     "设语言是单继承：每个类至多一个直接父类。",
     "Only **virtual calls** are considered (static calls and constructors have compile-time targets and need no "
     "CHA). The language is single-inheritance: every class has at most one direct parent."),
])


def cha_callgraph_statements():
    paras = [
        ("## 题目：类层次分析构建调用图", "## Problem: Call Graph by Class Hierarchy Analysis"),
        ("实现第 7 讲的 $\\mathrm{Dispatch}$ 与 $\\mathrm{Resolve}$ 两个函数，对每个调用点给出 CHA 解析出的目标方法集合。",
         "Implement the $\\mathrm{Dispatch}$ and $\\mathrm{Resolve}$ functions from Lecture 7 and output, for each "
         "call site, the target method set resolved by CHA."),
        ("$$\\mathrm{Dispatch}(c, m) = \\begin{cases} c.m & c \\text{ 定义了 } m \\\\ \\mathrm{Dispatch}(p_c, m) & "
         "c \\text{ 有父类 } p_c \\text{ 且未定义 } m \\\\ \\varnothing & \\text{否则}\\end{cases}$$",
         "$$\\mathrm{Dispatch}(c, m) = \\begin{cases} c.m & c \\text{ defines } m \\\\ \\mathrm{Dispatch}(p_c, m) & "
         "c \\text{ has parent } p_c \\text{ and does not define } m \\\\ \\varnothing & \\text{otherwise}\\end{cases}$$"),
        ("$$\\mathrm{Resolve}(T, m) = \\bigcup_{c \\,\\sqsubseteq\\, T} \\mathrm{Dispatch}(c, m)$$"
         "其中 $c \\sqsubseteq T$ 表示 $c$ 是 $T$ 或 $T$ 的（直接或间接）子类。"
         "调用点 `call T f` 的目标集合就是 $\\mathrm{Resolve}(T, f)$，注意答案写的是**方法实际定义处**的类名。",
         "$$\\mathrm{Resolve}(T, m) = \\bigcup_{c \\,\\sqsubseteq\\, T} \\mathrm{Dispatch}(c, m)$$ "
         "where $c \\sqsubseteq T$ means $c$ is $T$ or a (direct or indirect) subclass of $T$. The target set of "
         "call site `call T f` is $\\mathrm{Resolve}(T, f)$; note the answer names the class where the method is "
         "**actually defined**."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行三个整数 $C$、$M$、$Q$（类的个数、方法定义数、调用点数）。"
         "接下来 $C$ 行声明类：`class A` 或 `class B extends A`（根类没有 extends）。"
         "接下来 $M$ 行是方法定义：`method X.f` 表示类 $X$ 定义了方法 $f$（同一方法名可在多个类里定义）。"
         "最后 $Q$ 行是调用点：`call T f`（声明类型 $T$、方法名 $f$）。保证 $T$ 是已声明的类，方法名是已出现过的名字。",
         "Line 1 holds three integers $C$, $M$, $Q$ (numbers of classes, method definitions, call sites). "
         "The next $C$ lines declare classes: `class A` or `class B extends A` (roots have no extends). "
         "The next $M$ lines are method definitions: `method X.f` means class $X$ defines method $f$ (the same "
         "method name may be defined in several classes). The last $Q$ lines are call sites: `call T f` "
         "(static type $T$, method name $f$). $T$ is guaranteed to be a declared class and $f$ a name that "
         "appears in the method definitions."),
        ("## 输出格式", "## Output Format"),
        ("输出 $Q$ 行：第 $i$ 行是第 $i$ 个调用点的目标集合，形如 `类.方法`，按字符串**字典序**升序、空格分隔；"
         "空集合输出 `-`。",
         "Output $Q$ lines: line $i$ is the target set of call site $i$, written as `Class.method` tokens in "
         "**lexicographic** ascending order, space-separated; print `-` for the empty set."),
        ("## 样例", "## Example"),
        ("```text\n输入\n5 4 2\nclass A\nclass B extends A\nclass C extends B\nclass D extends A\nclass E\n"
         "method A.f\nmethod C.g\nmethod D.f\nmethod E.g\ncall A f\ncall A g\n输出\nA.f D.f\nC.g\n```\n"
         "解释：`call A f`：$A$ 的子类闭包是 $\\{A,B,C,D\\}$，$\\mathrm{Dispatch}$ 依次给出 $A.f$（$B$、$C$ 继承到 $A.f$）、"
         "$D.f$；`call A g`：只有 $C$ 链上有 $g$，解析为定义处 $C.g$。",
         "```text\nInput\n5 4 2\nclass A\nclass B extends A\nclass C extends B\nclass D extends A\nclass E\n"
         "method A.f\nmethod C.g\nmethod D.f\nmethod E.g\ncall A f\ncall A g\nOutput\nA.f D.f\nC.g\n```\n"
         "Explanation: for `call A f`, the subtype closure of $A$ is $\\{A,B,C,D\\}$ and $\\mathrm{Dispatch}$ gives "
         "$A.f$ ($B$ and $C$ inherit $A.f$) plus $D.f$; for `call A g`, only the $C$ chain has $g$, resolved to "
         "its definition site $C.g$."),
    ]
    return bi(paras)


def cha_reachable_statements():
    paras = [
        ("## 题目：CHA 调用图上的可达方法", "## Problem: Reachable Methods over the CHA Call Graph"),
        ("在上一题的基础上再进一步：**方法体里也有调用**。从 main 的调用点出发，沿 CHA 调用图传递闭包，"
         "求全部可能被执行的方法。",
         "One step beyond the previous task: **method bodies contain calls too**. Starting from main's call "
         "sites, take the transitive closure over the CHA call graph and output every method that may execute."),
        ("可达的定义：目标集合里的每个方法都「可能被调用」；对每个已达方法 $m$，把它方法体里每个调用点 "
         "$\\mathrm{Resolve}$ 出的目标也加入可达集合，直到不动点。",
         "Reachability: every method in a resolved target set is possibly called; for every reached method "
         "$m$, also add the $\\mathrm{Resolve}$ results of each call site in $m$'s body, until a fixed point."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行三个整数 $C$、$M$、$Q$。接下来 $C$ 行类声明（同上一题）。"
         "接下来 $M$ 个方法块，每块第一行是 `method X.f k`（类 $X$ 定义方法 $f$，方法体里有 $k$ 个调用点），"
         "随后 $k$ 行每行一个调用 `call T g`。同一方法名可能定义在多个类；同一对 `X.f` 只出现一次。"
         "最后 $Q$ 行是 main 的调用点 `call T f`。",
         "Line 1 holds three integers $C$, $M$, $Q$. The next $C$ lines declare classes (as in the previous "
         "task). The next $M$ method blocks each start with `method X.f k` (class $X$ defines method $f$ with "
         "$k$ call sites in its body) followed by $k$ lines of calls `call T g`. A method name may be defined "
         "in several classes; a given `X.f` appears at most once. The last $Q$ lines are main's call sites "
         "`call T f`."),
        ("## 输出格式", "## Output Format"),
        ("输出一行：全部可达方法 `类.方法`，按字符串**字典序**升序、空格分隔；空集合输出 `-`。",
         "Output one line: all reachable methods as `Class.method` tokens in **lexicographic** ascending order, "
         "space-separated; print `-` for the empty set."),
        ("## 样例", "## Example"),
        ("```text\n输入\n4 4 1\nclass A\nclass B extends A\nclass C extends B\nclass D extends A\n"
         "method A.start 2\ncall A work\ncall B log\nmethod A.work 1\ncall D log\nmethod B.log 0\n"
         "method D.log 0\ncall A start\n输出\nA.start A.work B.log D.log\n```\n"
         "解释：`call A start` 解析到 $A.start$；其方法体里 `call A work` 解析到 $A.work$、`call B log` 解析到 "
         "$B.log$（$C$ 链继承它）；$A.work$ 里 `call D log` 解析到 $D.log$。传递闭包共四个方法。",
         "```text\nInput\n4 4 1\nclass A\nclass B extends A\nclass C extends B\nclass D extends A\n"
         "method A.start 2\ncall A work\ncall B log\nmethod A.work 1\ncall D log\nmethod B.log 0\n"
         "method D.log 0\ncall A start\nOutput\nA.start A.work B.log D.log\n```\n"
         "Explanation: `call A start` resolves to $A.start$; inside it, `call A work` resolves to $A.work$ and "
         "`call B log` resolves to $B.log$ (inherited along the $C$ chain); inside $A.work$, `call D log` "
         "resolves to $D.log$. The transitive closure contains four methods."),
    ]
    return bi(paras)


def gen_hierarchy(rng, n_classes, n_methods):
    """生成单继承类层次 + 方法定义。"""
    names = [chr(ord("A") + i) if i < 26 else "K%d" % i for i in range(n_classes)]
    rng.shuffle(names)
    cls_lines, parent = [], {}
    for i, name in enumerate(names):
        if i == 0 or rng.random() < 0.25:
            cls_lines.append(f"class {name}")
        else:
            p = names[rng.randrange(0, i)]
            cls_lines.append(f"class {name} extends {p}")
            parent[name] = p
    method_names = ["work", "run", "help", "log", "step", "init", "go", "act"]
    mdefs = []
    for _ in range(n_methods):
        cls = rng.choice(names)
        mname = rng.choice(method_names)
        if (cls, mname) not in [(a, b) for a, b, _ in mdefs]:
            mdefs.append((cls, mname, cls))
    return cls_lines, mdefs, names, method_names


def gen_callgraph_case(rng, n_classes=6, n_methods=6, n_calls=4):
    cls_lines, mdefs, names, mnames = gen_hierarchy(rng, n_classes, n_methods)
    lines = [f"{n_classes} {len(mdefs)} {n_calls}"]
    lines += cls_lines
    for cls, mname, _ in mdefs:
        lines.append(f"method {cls}.{mname}")
    for _ in range(n_calls):
        lines.append(f"call {rng.choice(names)} {rng.choice(mnames + ['zz'])}")
    return "\n".join(lines) + "\n"


def gen_reachable_case(rng, n_classes=5, n_methods=5, n_main=2):
    cls_lines, mdefs, names, mnames = gen_hierarchy(rng, n_classes, n_methods)
    mdefs = mdefs[:n_methods]
    # 给每个方法随机 0–2 个调用点
    bodies = []
    for cls, mname, _ in mdefs:
        k = rng.randrange(0, 3)
        calls = [f"call {rng.choice(names)} {rng.choice(mnames)}" for _ in range(k)]
        bodies.append((cls, mname, calls))
    main_calls = [f"call {rng.choice(names)} {rng.choice(mnames)}" for _ in range(n_main)]
    total_calls = sum(len(c) for _, _, c in bodies)
    lines = [f"{n_classes} {len(bodies)} {len(main_calls)}"]
    lines += cls_lines
    for cls, mname, calls in bodies:
        lines.append(f"method {cls}.{mname} {len(calls)}")
        lines += calls
    lines += main_calls
    return "\n".join(lines) + "\n"


def gen_a3():
    stmt_zh, stmt_en = cha_callgraph_statements()
    probs = []

    pub = ["5 4 2\nclass A\nclass B extends A\nclass C extends B\nclass D extends A\nclass E\n"
           "method A.f\nmethod C.g\nmethod D.f\nmethod E.g\ncall A f\ncall A g\n"]
    hid = [gen_callgraph_case(random.Random(51), 6, 6, 4),
           gen_callgraph_case(random.Random(52), 8, 8, 6),
           gen_callgraph_case(random.Random(53), 5, 5, 5),
           gen_callgraph_case(random.Random(54), 10, 10, 8)]
    probs.append({
        "id": "cha-callgraph", "title": "第 1 题：类层次分析构建调用图（Dispatch 与 Resolve）",
        "titleEn": "Task 1: Call Graph by CHA (Dispatch and Resolve)",
        "kind": "function", "languages": ["python"], "difficulty": "medium",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["cha-callgraph.py"],
        "focus": {"file": "cha-callgraph.py"},
        "tests": cases_for("io", pub, hid),
        "hints": [
            "先建父类表；Dispatch 写成沿父类链上溯的循环（找不到返回空）；子类闭包可以从每个类反向查父类是否在闭包里。",
            "Resolve 时注意答案记「方法定义处的类」：Dispatch 返回的是找到定义的那一层，不是出发的子类。",
            "同一目标会在多个子类上重复解析出，记得用集合去重再排序。",
        ],
        "knowledge": [
            {"label": "过程间分析：调用图与 CHA（讲义）", "href": "/courses/nju-softwareanalysis/learn/l07-interprocedural"},
        ],
        "tags": ["CHA", "调用图", "类层次分析"],
    })
    require_ref("cha-callgraph.py")

    stmt_zh, stmt_en = cha_reachable_statements()
    pub = ["4 4 1\nclass A\nclass B extends A\nclass C extends B\nclass D extends A\n"
           "method A.start 2\ncall A work\ncall B log\nmethod A.work 1\ncall D log\nmethod B.log 0\n"
           "method D.log 0\ncall A start\n"]
    hid = [gen_reachable_case(random.Random(61), 5, 5, 2),
           gen_reachable_case(random.Random(62), 7, 6, 3),
           gen_reachable_case(random.Random(63), 6, 8, 2),
           gen_reachable_case(random.Random(64), 8, 9, 3)]
    probs.append({
        "id": "cha-reachable", "title": "第 2 题：CHA 调用图上的可达方法",
        "titleEn": "Task 2: Reachable Methods over the CHA Call Graph",
        "kind": "function", "languages": ["python"], "difficulty": "medium",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["cha-reachable.py"],
        "focus": {"file": "cha-reachable.py"},
        "tests": cases_for("io", pub, hid),
        "hints": [
            "读入要按块推进：method 行里有调用点个数 k，接下来 k 行属于这个方法体。",
            "队列 BFS：main 的调用先 Resolve 入队；每弹出一个方法，把它的方法体调用 Resolve 后的新目标入队。",
            "注意「同名方法定义在多个类」时方法体是按 定义类.方法名 区分的，BFS 的键用它。",
        ],
        "knowledge": [
            {"label": "过程间分析：调用图与 CHA（讲义）", "href": "/courses/nju-softwareanalysis/learn/l07-interprocedural"},
        ],
        "tags": ["CHA", "可达性", "调用图"],
    })
    require_ref("cha-reachable.py")

    intro_zh, intro_en = INTRO
    write_package("a3-interprocedural", "作业 3：类层次分析与调用图构建",
                  "Assignment 3: Class Hierarchy Analysis and Call Graph Construction",
                  "a3-interprocedural", intro_zh, intro_en, probs)
