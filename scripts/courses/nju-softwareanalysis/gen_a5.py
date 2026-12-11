#!/usr/bin/env python3
"""A5：污点分析与 Datalog 求解器（官方 A8 + 第 13、14 讲内容的站内改编）。"""

import os
import random

from gen_assignments import bi, cases_for, write_package, require_ref

INTRO = bi([
    ("本作业对应第 13 讲（面向安全的静态分析：污点分析，官方作业 A8）与第 14 讲（Datalog）。"
     "第 1 题把污点当「对象」、复用指针分析的传播机制（官方 A8 的做法）；第 2 题让你亲手写一个"
     "朴素 Datalog 求值器，体会「规则 + 最小不动点」的语义。",
     "This assignment covers Lecture 13 (static analysis for security: taint analysis, official assignment A8) "
     "and Lecture 14 (Datalog). Task 1 treats taints as objects and reuses the pointer-analysis propagation "
     "machinery (exactly official A8); Task 2 asks you to write a naive Datalog evaluator to internalize the "
     "rules-plus-least-fixed-point semantics."),
])


def taint_statements():
    paras = [
        ("## 题目：流不敏感污点分析（source 到 sink）", "## Problem: Flow-Insensitive Taint Analysis (source to sink)"),
        ("实现官方 A8 口径的污点分析：把 `source` 返回的值当作**污点对象**（第 $i$ 条语句的 `source` 记为 "
         "$o_i$），用与指针分析完全相同的传播规则让污点对象沿赋值与字段读写流动；"
         "`sink a` 检查 $\\mathrm{pt}(a)$ 里有没有污点对象。",
         "Implement taint analysis in the style of official A8: the value returned by `source` is a **taint "
         "object** (the `source` on statement $i$ yields $o_i$); the taint objects flow through assignments and "
         "field accesses by exactly the pointer-analysis rules; `sink a` checks whether $\\mathrm{pt}(a)$ "
         "contains any taint object."),
        ("语句集合与传播规则（对象 = 污点对象；`new` 分配的是普通对象）："
         "$$a = \\texttt{source} \\Rightarrow o_i \\in \\mathrm{pt}(a), \\quad a = b \\Rightarrow \\mathrm{pt}(b) "
         "\\subseteq \\mathrm{pt}(a), \\quad a.f = b \\Rightarrow \\forall o \\in \\mathrm{pt}(a): "
         "\\mathrm{pt}(b) \\subseteq \\mathrm{pt}(o.f), \\quad b = a.f \\Rightarrow \\forall o \\in "
         "\\mathrm{pt}(a): \\mathrm{pt}(o.f) \\subseteq \\mathrm{pt}(b)$$"
         "`a = new T` 的普通对象也参与传播（字段里存的是谁就指向谁），但它**不算污点**。",
         "Statement set and propagation rules (objects here are taints; `new` allocates ordinary objects): "
         "$$a = \\texttt{source} \\Rightarrow o_i \\in \\mathrm{pt}(a), \\quad a = b \\Rightarrow "
         "\\mathrm{pt}(b) \\subseteq \\mathrm{pt}(a), \\quad a.f = b \\Rightarrow \\forall o \\in "
         "\\mathrm{pt}(a): \\mathrm{pt}(b) \\subseteq \\mathrm{pt}(o.f), \\quad b = a.f \\Rightarrow \\forall o "
         "\\in \\mathrm{pt}(a): \\mathrm{pt}(o.f) \\subseteq \\mathrm{pt}(b)$$ "
         "Ordinary objects from `a = new T` also propagate (fields hold what was stored into them) but are "
         "**not taints**."),
        ("这是**流不敏感**的分析：如果污点先流到某变量、后来又被普通对象覆盖，分析仍会报污点"
         "（宁可误报，不可漏报）——与官方 A8 的模型一致。",
         "The analysis is **flow-insensitive**: if a taint flows to a variable and is later overwritten by an "
         "ordinary object, the analysis still reports the taint (over-approximation by design, matching "
         "official A8)."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行整数 $N$。接下来 $N$ 行语句，是六类之一：`a = new T`、`a = source`、`a = b`、`a.f = b`、"
         "`b = a.f`、`sink a`（`sink` 语句的编号就是它在输入里的下标）。",
         "Line 1 holds one integer $N$. Each of the next $N$ statements is one of six kinds: `a = new T`, "
         "`a = source`, `a = b`, `a.f = b`, `b = a.f`, `sink a` (a `sink` statement is numbered by its "
         "0-based index in the input)."),
        ("## 输出格式", "## Output Format"),
        ("输出一行：全部「实参可能带污点」的 `sink` 语句下标，升序空格分隔；没有则 `-`。",
         "Output one line: the indices of all `sink` statements whose argument may be tainted, in ascending "
         "order, space-separated; print `-` if none."),
        ("## 样例", "## Example"),
        ("```text\n输入\n6\nx = source\ny = x\nz = new Z\nx.f = z\nw = x.f\nsink y\nsink w\n输出\n5\n```\n"
         "解释：$o_0 \\in \\mathrm{pt}(x)$（污点），拷贝后 $\\mathrm{pt}(y)=\\{o_0\\}$——语句 5 报污点；"
         "$z$ 存进 $o_0$ 的字段又读出，$\\mathrm{pt}(w)=\\{o_2\\}$ 是普通对象，语句 6 不报。"
         "污点经字段也能流动（把 `x.f = z` 换成 `x.f = y` 再读出来就是例子）。",
         "```text\nInput\n6\nx = source\ny = x\nz = new Z\nx.f = z\nw = x.f\nsink y\nsink w\nOutput\n5\n```\n"
         "Explanation: $o_0 \\in \\mathrm{pt}(x)$ (a taint), copied into $\\mathrm{pt}(y)=\\{o_0\\}$ — sink "
         "statement 5 is reported; the ordinary object $z$ is stored into $o_0$'s field and read back, so "
         "$\\mathrm{pt}(w)=\\{o_2\\}$ is not a taint and statement 6 is not reported. Taints can also travel "
         "through fields (store a tainty variable into `x.f` and load it back to see it)."),
    ]
    return bi(paras)


def datalog_statements():
    paras = [
        ("## 题目：Datalog 规则的最小不动点求值", "## Problem: Evaluating Datalog Rules to the Least Fixed Point"),
        ("写一个**朴素求值器（naive evaluation）**：给定事实（facts）与 Horn 规则（rules），"
         "反复应用规则直到不再产生新事实（最小不动点），然后回答查询谓词。",
         "Write a **naive evaluator**: given facts and Horn rules, apply the rules repeatedly until no new "
         "fact appears (the least fixed point), then answer queries about predicates."),
        ("规则形如 `H(x,y) :- B1(x,z), B2(z,y)`：身体原子全部成立时头原子成立。"
         "**变量**以大写字母开头，**常量**是 $0..99$ 的整数；规则保证安全（头里出现的变量都在身体里出现过）；"
         "没有函数符号、没有否定。",
         "A rule has the form `H(x,y) :- B1(x,z), B2(z,y)`: when all body atoms hold, the head atom holds. "
         "**Variables** start with an uppercase letter; **constants** are integers in $0..99$; rules are "
         "guaranteed safe (every variable in the head also appears in the body); there are no function "
         "symbols and no negation."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行三个整数 $F$、$R$、$Q$。接下来 $F$ 行是事实，每行一个基原子，如 `edge(1,2)`（谓词名小写，"
         "参数是整数常量，元数 $1 \\le k \\le 3$）。接下来 $R$ 行是规则，如 "
         "`reach(X,Y) :- edge(X,Y)` 或 `reach(X,Y) :- edge(X,Z), reach(Z,Y)`（`:-` 两边各一个原子/逗号分隔的原子表）。"
         "最后 $Q$ 行是查询，每行形如 `query reach`。",
         "Line 1 holds three integers $F$, $R$, $Q$. The next $F$ lines are facts, one ground atom each, e.g. "
         "`edge(1,2)` (lowercase predicate names, integer constants, arity $1 \\le k \\le 3$). The next $R$ lines "
         "are rules, e.g. `reach(X,Y) :- edge(X,Y)` or `reach(X,Y) :- edge(X,Z), reach(Z,Y)` (one head atom on "
         "the left of `:-`, a comma-separated body on the right). The last $Q$ lines are queries, one predicate "
         "name per line in the form `query <name>`."),
        ("## 输出格式", "## Output Format"),
        ("输出 $Q$ 行：第 $i$ 行是第 $i$ 个查询谓词的**全部**推导事实（含输入事实），形如 `谓词(a,b)`，"
         "按字符串**字典序**升序、空格分隔；空结果输出 `-`。",
         "Output $Q$ lines: line $i$ lists **all** derived facts (including input facts) of the $i$-th queried "
         "predicate, as `pred(a,b)` tokens in **lexicographic** ascending order, space-separated; print `-` if "
         "there are none."),
        ("## 样例", "## Example"),
        ("```text\n输入\n4 2 1\nedge(1,2)\nedge(2,3)\nedge(3,4)\nedge(4,2)\n"
         "reach(X,Y) :- edge(X,Y)\nreach(X,Y) :- edge(X,Z), reach(Z,Y)\nquery reach\n"
         "输出\nreach(1,2) reach(1,3) reach(1,4) reach(2,2) reach(2,3) reach(2,4) reach(3,2) reach(3,3) "
         "reach(3,4) reach(4,2) reach(4,3) reach(4,4)\n```\n"
         "解释：传递闭包——1 能到 2、3、4；2、3、4 在环上互相可达，各自还能到自己。",
         "```text\nInput\n4 2 1\nedge(1,2)\nedge(2,3)\nedge(3,4)\nedge(4,2)\n"
         "reach(X,Y) :- edge(X,Y)\nreach(X,Y) :- edge(X,Z), reach(Z,Y)\nquery reach\n"
         "Output\nreach(1,2) reach(1,3) reach(1,4) reach(2,2) reach(2,3) reach(2,4) reach(3,2) reach(3,3) "
         "reach(3,4) reach(4,2) reach(4,3) reach(4,4)\n```\n"
         "Explanation: the transitive closure — 1 reaches 2, 3, 4; 2, 3 and 4 lie on a cycle, mutually "
         "reachable, each also reaching itself."),
    ]
    return bi(paras)


def gen_taint_case(rng, n):
    vars_ = ["x", "y", "z", "w", "u", "v"]
    fields = ["f", "g"]
    lines = []
    for i in range(n):
        v = rng.choice(vars_)
        r = rng.random()
        if r < 0.16:
            lines.append(f"{v} = source")
        elif r < 0.34:
            lines.append(f"{v} = new T{rng.randrange(3)}")
        elif r < 0.55:
            b = rng.choice(vars_)
            if b != v:
                lines.append(f"{v} = {b}")
            else:
                lines.append(f"{v} = new T0")
        elif r < 0.7:
            b = rng.choice(vars_)
            f = rng.choice(fields)
            if b != v:
                lines.append(f"{v}.{f} = {b}")
            else:
                lines.append(f"{v} = new T1")
        elif r < 0.82:
            b = rng.choice(vars_)
            f = rng.choice(fields)
            if b != v:
                lines.append(f"{v} = {b}.{f}")
            else:
                lines.append(f"{v} = new T2")
        else:
            lines.append(f"sink {v}")
    return f"{n}\n" + "\n".join(lines) + "\n"


def gen_datalog_case(rng, nf, nr, nq):
    preds = ["edge", "link", "par"]
    derived = ["reach", "path", "same", "anc"]
    facts = []
    for _ in range(nf):
        p = rng.choice(preds)
        k = 2 if p != "val" else 1
        args = ",".join(str(rng.randrange(9)) for _ in range(k))
        facts.append(f"{p}({args})")
    rules = []
    for _ in range(nr):
        d = rng.choice(derived)
        base = rng.choice(preds)
        if rng.random() < 0.4:
            rules.append(f"{d}(X,Y) :- {base}(X,Y)")
        else:
            rules.append(f"{d}(X,Y) :- {base}(X,Z), {d}(Z,Y)")
    queries = [f"query {rng.choice(derived)}" for _ in range(nq)]
    return f"{len(facts)} {len(rules)} {len(queries)}\n" + "\n".join(facts) + "\n" + "\n".join(rules) + "\n" + "\n".join(queries) + "\n"


def gen_a5():
    stmt_zh, stmt_en = taint_statements()
    probs = []

    pub = ["6\nx = source\ny = x\nz = new Z\nx.f = z\nw = x.f\nsink y\nsink w\n"]
    hid = [gen_taint_case(random.Random(91), 12),
           gen_taint_case(random.Random(92), 18),
           gen_taint_case(random.Random(93), 26),
           gen_taint_case(random.Random(94), 36)]
    probs.append({
        "id": "taint-propagation", "title": "第 1 题：流不敏感污点分析（source 到 sink）",
        "titleEn": "Task 1: Flow-Insensitive Taint Analysis (source to sink)",
        "kind": "function", "languages": ["python"], "difficulty": "hard",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["taint-propagation.py"],
        "focus": {"file": "taint-propagation.py"},
        "tests": cases_for("io", pub, hid, time_ms=3000),
        "hints": [
            "把作业 4 第 2 题整套传播机制搬过来：pt(变量) + fpt[(对象, 字段)]，外加一个 taints 集合（所有 source 语句的 o<i>）。",
            "sink 语句不改变任何集合，只做检查；答案 = pt(实参) ∩ taints 非空的 sink 下标。",
            "new 分配的普通对象也会存进字段、被读出来，但它们不在 taints 里——普通对象可以「携带」污点吗？不行：流动的是指向关系，污点只以 source 对象的身份传播。",
        ],
        "knowledge": [
            {"label": "污点分析（讲义）", "href": "/courses/nju-softwareanalysis/learn/l13-security"},
            {"label": "指针分析基础（讲义）", "href": "/courses/nju-softwareanalysis/learn/l09-pointer-foundations-1"},
        ],
        "tags": ["污点分析", "安全", "source/sink"],
    })
    require_ref("taint-propagation.py")

    stmt_zh, stmt_en = datalog_statements()
    pub = ["4 2 1\nedge(1,2)\nedge(2,3)\nedge(3,4)\nedge(4,2)\n"
           "reach(X,Y) :- edge(X,Y)\nreach(X,Y) :- edge(X,Z), reach(Z,Y)\nquery reach\n"]
    hid = [gen_datalog_case(random.Random(101), 8, 3, 2),
           gen_datalog_case(random.Random(102), 14, 4, 3),
           gen_datalog_case(random.Random(103), 20, 5, 2),
           gen_datalog_case(random.Random(104), 28, 6, 3)]
    probs.append({
        "id": "datalog-fixpoint", "title": "第 2 题：Datalog 规则的最小不动点求值",
        "titleEn": "Task 2: Evaluating Datalog Rules to the Least Fixed Point",
        "kind": "function", "languages": ["python"], "difficulty": "hard",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["datalog-fixpoint.py"],
        "focus": {"file": "datalog-fixpoint.py"},
        "tests": cases_for("io", pub, hid, time_ms=4000),
        "hints": [
            "事实直接存成字符串集合（谓词名(参数表)），去重天然免费。",
            "规则应用 = 对身体里的原子做连接：逐原子用当前事实匹配、扩展变量绑定（大写开头是变量，小写/数字是常量要逐字相等）。",
            "头原子的参数按绑定代换出生成新事实；外层 while 直到没有任何新事实。查询时按谓词名前缀过滤再 sorted()。",
        ],
        "knowledge": [
            {"label": "Datalog 程序分析（讲义）", "href": "/courses/nju-softwareanalysis/learn/l14-datalog"},
        ],
        "tags": ["Datalog", "逻辑规则", "不动点"],
    })
    require_ref("datalog-fixpoint.py")

    intro_zh, intro_en = INTRO
    write_package("a5-security", "作业 5：污点分析与 Datalog 求解器",
                  "Assignment 5: Taint Analysis and a Datalog Solver",
                  "a5-security", intro_zh, intro_en, probs)
