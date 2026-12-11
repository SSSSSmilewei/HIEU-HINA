#!/usr/bin/env python3
"""HW1：自动微分框架（官方 HW1 的站内改编）。"""

import math
import os
import random

from gen_assignments import bi, cases_io, write_package, require_ref, SKELETON_PY, FLOAT_CHECKER

INTRO = bi([
    ("对应官方作业 HW1（自动微分框架）。官方在 Needle 里实现 Value/Op/计算图与 nn 模块；站内拆成两题："
     "第 1 题在显式的表达式 DAG 上实现「拓扑排序 + 反向自动微分」，第 2 题把反向传播推广到任意深度的 MLP——"
     "这正是官方讲义第 3–5 讲的招牌例子。",
     "Corresponds to official homework HW1 (the automatic differentiation framework). The official version "
     "implements Value/Op/computational graphs and nn modules inside Needle; the on-site version splits it into "
     "two tasks: Task 1 implements topological sort plus reverse-mode autodiff over an explicit expression DAG, "
     "and Task 2 generalizes backprop to an MLP of arbitrary depth — the flagship example of official "
     "Lectures 3-5."),
])


def autodiff_statements():
    paras = [
        ("## 题目：计算图上的反向自动微分", "## Problem: Reverse-Mode Autodiff on a Computational Graph"),
        ("输入是一个表达式 DAG（每个结点由一行定义），实现 Needle `autodiff` 的两个核心步骤："
         "**拓扑排序**与**反向传播**，输出输出结点的值与它对各输入叶子结点的梯度。",
         "The input is an expression DAG (each node defined by one line). Implement the two core steps of "
         "Needle's `autodiff`: **topological sort** and **backward propagation**, and output the output node's "
         "value and its gradient with respect to each queried input leaf."),
        ("结点 $i$ 由第 $i$ 行定义（0 起）：`in x 3.5`（输入叶子）、`const 2.0`（常数）、"
         "`add a b`、`sub a b`、`mul a b`、`div a b`、`neg a`、`exp a`、`log a`、`tanh a`"
         "（`a`、`b` 是更小结点编号，保证无环）。每个结点要保存局部导数，反向时 "
         "$\\bar{v} = \\sum_{w \\in succ(v)} \\bar{w} \\cdot \\partial w / \\partial v$。",
         "Node $i$ is defined by line $i$ (0-indexed): `in x 3.5` (input leaf), `const 2.0` (constant), "
         "`add a b`, `sub a b`, `mul a b`, `div a b`, `neg a`, `exp a`, `log a`, `tanh a` (`a`, `b` are smaller "
         "node indices; the graph is acyclic). Each node stores its local derivative so that in the backward "
         "pass $\\bar{v} = \\sum_{w \\in succ(v)} \\bar{w} \\cdot \\partial w / \\partial v$."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行两个整数 $N$、$Q$。接下来 $N$ 行是结点定义。然后一行 `out k` 指定输出结点。"
         "最后 $Q$ 行每行 `query i`（$i$ 是输入叶子的编号，保证 `in` 类型）。$1 \\le N \\le 60$。",
         "Line 1 holds two integers $N$ and $Q$. The next $N$ lines define the nodes. Then one line `out k` "
         "names the output node. The last $Q$ lines are queries `query i` ($i$ is an input leaf of type `in`). "
         "$1 \\le N \\le 60$."),
        ("## 输出格式", "## Output Format"),
        ("第 1 行：输出结点的值（6 位小数）。接下来 $Q$ 行：按查询顺序输出 $\\partial \\mathrm{out} / \\partial x_i$"
         "（6 位小数）。",
         "Line 1: the output node's value (6 decimal places). Then $Q$ lines: $\\partial \\mathrm{out} / "
         "\\partial x_i$ for each query, in order (6 decimal places)."),
        ("## 样例", "## Example"),
        ("```text\n输入\n8 2\nin x 3.0\nin y 4.0\nconst 2.0\nadd 0 1\nmul 3 2\ntanh 0\nmul 5 1\nadd 4 6\n"
         "out 7\nquery 0\nquery 1\n输出\n17.980219\n2.039464\n2.995055\n```\n"
         "解释：$f = (x+y) \\cdot 2 + \\tanh(x) \\cdot y$，$f(3,4) = 14 + 3.998219$；"
         "$\\partial f/\\partial x = 2 + y(1-\\tanh^2 x)$，$\\partial f/\\partial y = 2 + \\tanh(x)$。",
         "```text\nInput\n7 2\nin x 3.0\nin y 4.0\nconst 2.0\nadd 0 1\nmul 3 2\ntanh 0\nmul 5 1\n"
         "out 6\nquery 0\nquery 1\nOutput\n17.980219\n2.039464\n2.995055\n```\n"
         "Explanation: $f = (x+y) \\cdot 2 + \\tanh(x) \\cdot y$, $f(3,4) = 14 + 3.998219$; "
         "$\\partial f/\\partial x = 2 + y(1-\\tanh^2 x)$ and $\\partial f/\\partial y = 2 + \\tanh(x)$."),
    ]
    return bi(paras)


def mlp_statements():
    paras = [
        ("## 题目：任意深度 MLP 的前向与反向", "## Problem: Forward and Backward for an MLP of Arbitrary Depth"),
        ("实现 $L$ 层全连接网络一轮完整的前向与反向传播（隐层用 $\\tanh$ 激活，输出层不激活、"
         "用 Softmax 交叉熵损失）。这正是官方讲义「手动神经网络」例子的框架化版本：官方讲 2 层，你写任意层。",
         "Implement one full forward/backward pass of an $L$-layer fully-connected network (hidden layers use "
         "$\\tanh$; the output layer has no activation and uses the softmax cross-entropy loss). This is the "
         "frameworked version of the official 'manual neural networks' example: the lecture does two layers, "
         "you write any depth."),
        ("前向：$h_0 = X$；对第 $\\ell$ 层 $z_\\ell = h_{\\ell-1} W_\\ell + b_\\ell$，"
         "$h_\\ell = \\tanh(z_\\ell)$（最后一层不过 $\\tanh$，$z_L$ 即得分）；损失 "
         "$L = -\\frac{1}{N} \\sum_i \\log p_{i, y_i}$（Softmax，数值稳定）。",
         "Forward: $h_0 = X$; for layer $\\ell$, $z_\\ell = h_{\\ell-1} W_\\ell + b_\\ell$ and "
         "$h_\\ell = \\tanh(z_\\ell)$ (the last layer skips $\\tanh$; $z_L$ are the scores); the loss is "
         "$L = -\\frac{1}{N} \\sum_i \\log p_{i, y_i}$ (softmax, numerically stable)."),
        ("反向：从 $\\Delta = P - Y$ 出发逐层回传，$\\partial L/\\partial W_\\ell = h_{\\ell-1}^\\top "
         "\\delta_\\ell / N$，过 $\\tanh$ 门乘 $(1 - h^2)$。输出全部参数梯度。",
         "Backward: starting from $\\Delta = P - Y$, propagate layer by layer: "
         "$\\partial L/\\partial W_\\ell = h_{\\ell-1}^\\top \\delta_\\ell / N$, multiplying by $(1 - h^2)$ at "
         "each $\\tanh$ gate. Output every parameter gradient."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行两个整数 $L$、$N$（层数、样本数，$1 \\le L \\le 3$，$1 \\le N \\le 8$）。"
         "第 2 行 $L+2$ 个整数：$d_0\\ d_1\\ \\cdots\\ d_L\\ d_{L+1}$（特征维、各隐层维、类别数）。"
         "接下来按层给参数：第 $\\ell$ 层先 $d_{\\ell-1}$ 行每行 $d_\\ell$ 个浮点数（$W_\\ell$），"
         "再 1 行 $d_\\ell$ 个浮点数（$b_\\ell$），$\\ell = 1..L$（第 $L$ 层的宽度是 $d_{L+1}$）。"
         "然后 $N$ 行每行 $d_0$ 个浮点数是 $X$；最后 1 行 $N$ 个整数是标签 $y$。",
         "Line 1 holds two integers $L$ and $N$ (number of layers and samples, $1 \\le L \\le 3$, $1 \\le N \\le "
         "8$). Line 2 holds $L+2$ integers: $d_0\\ d_1\\ \\cdots\\ d_L\\ d_{L+1}$ (feature dim, hidden dims, "
         "number of classes). Then the parameters, layer by layer: layer $\\ell$ consists of $d_{\\ell-1}$ rows "
         "of $d_\\ell$ floats ($W_\\ell$) followed by one row of $d_\\ell$ floats ($b_\\ell$), for $\\ell = 1..L$; "
         "the output layer has width $d_L$. Then $N$ rows of $d_0$ floats are $X$; the last line holds $N$ "
         "integer labels $y$."),
        ("## 输出格式", "## Output Format"),
        ("第 1 行：损失（6 位小数）。然后按层输出梯度：第 $\\ell$ 层先 $d_{\\ell-1}$ 行 $\\partial L/\\partial W_\\ell$"
         "（每行 $d_\\ell$ 个数），再 1 行 $\\partial L/\\partial b_\\ell$；全部 6 位小数。",
         "Line 1: the loss (6 decimal places). Then the gradients layer by layer: for layer $\\ell$, first "
         "$d_{\\ell-1}$ rows of $\\partial L/\\partial W_\\ell$ ($d_\\ell$ numbers per row), then one row of "
         "$\\partial L/\\partial b_\\ell$; all with 6 decimal places."),
        ("## 样例", "## Example"),
        ("```text\n输入\n2 2\n2 3 2\n0.2 -0.3 0.1\n0.4 0.2 -0.1\n0.0 0.1 -0.1\n"
         "0.5 -0.2\n0.3 0.1\n-0.4 0.2\n0.05 -0.05\n1 0\n0 1\n0 1\n"
         "输出\n0.799784\n-0.151529 -0.043294 0.135147\n0.189396 0.057876 -0.182337\n"
         "0.037866 0.014582 -0.047190\n0.075688 -0.075688\n0.136575 -0.136575\n"
         "-0.062413 0.062413\n0.090969 -0.090969\n```\n"
         "（$L=2$：一个 $\\tanh$ 隐层加线性输出层；逐行核对时注意第 2 层没有激活门。）",
         "```text\nInput\n2 2\n2 3 2\n0.2 -0.3 0.1\n0.4 0.2 -0.1\n0.0 0.1 -0.1\n"
         "0.5 -0.2\n0.3 0.1\n-0.4 0.2\n0.05 -0.05\n1 0\n0 1\n0 1\n"
         "Output\n0.799784\n-0.151529 -0.043294 0.135147\n0.189396 0.057876 -0.182337\n"
         "0.037866 0.014582 -0.047190\n0.075688 -0.075688\n0.136575 -0.136575\n"
         "-0.062413 0.062413\n0.090969 -0.090969\n```\n"
         "($L=2$: one $\\tanh$ hidden layer plus a linear output layer; note the second layer has no activation "
         "gate when checking line by line.)"),
    ]
    return bi(paras)


def gen_autodiff_case(rng, n, q):
    lines = []
    n_in = max(2, n // 4)
    for i in range(n_in):
        lines.append(f"in x{rng.randrange(100)} {round(rng.uniform(-2, 2), 2)}")
    idx = n_in
    while idx < n - 1:
        kind = rng.choice(["add", "sub", "mul", "neg", "tanh", "tanh", "sub"])
        if kind in ("add", "sub", "mul"):
            a, b = rng.randrange(idx), rng.randrange(idx)
            lines.append(f"{kind} {a} {b}")
        elif kind == "neg":
            lines.append(f"neg {rng.randrange(idx)}")
        else:
            lines.append(f"tanh {rng.randrange(idx)}")
        idx += 1
    out = n - 1
    lines.append(f"mul {rng.randrange(n - 1)} {rng.randrange(n - 1)}")
    qs = [f"query {rng.randrange(n_in)}" for _ in range(q)]
    return f"{n} {q}\n" + "\n".join(lines) + f"\nout {out}\n" + "\n".join(qs) + "\n"


def gen_mlp_case(rng, L, N):
    dims = [rng.randrange(2, 5)]
    for _ in range(max(0, L - 1)):
        dims.append(rng.randrange(2, 5))
    dims.append(rng.randrange(2, 4))
    lines = [f"{L} {N}", " ".join(map(str, dims))]
    for l in range(L):
        d_in, d_out = dims[l], dims[l + 1]
        for _ in range(d_in):
            lines.append(" ".join(f"{rng.uniform(-0.5, 0.5):.2f}" for _ in range(d_out)))
        lines.append(" ".join(f"{rng.uniform(-0.1, 0.1):.2f}" for _ in range(d_out)))
    for _ in range(N):
        lines.append(" ".join(f"{rng.uniform(-1.5, 1.5):.2f}" for _ in range(dims[0])))
    lines.append(" ".join(str(rng.randrange(dims[-1])) for _ in range(N)))
    return "\n".join(lines) + "\n"


def gen_hw1():
    stmt_zh, stmt_en = autodiff_statements()
    probs = []

    pub = ["8 2\nin x 3.0\nin y 4.0\nconst 2.0\nadd 0 1\nmul 3 2\ntanh 0\nmul 5 1\nadd 4 6\nout 7\nquery 0\nquery 1\n"]
    hid = [gen_autodiff_case(random.Random(31), 20, 3),
           gen_autodiff_case(random.Random(32), 30, 4),
           gen_autodiff_case(random.Random(33), 45, 4),
           gen_autodiff_case(random.Random(34), 60, 5)]
    probs.append({
        "id": "autodiff-engine", "title": "第 1 题：计算图上的反向自动微分",
        "titleEn": "Task 1: Reverse-Mode Autodiff on a Computational Graph",
        "kind": "function", "languages": ["python"], "difficulty": "medium",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["autodiff-engine.py"],
        "focus": {"file": "autodiff-engine.py"},
        "spec": cases_io(pub, hid, checker=FLOAT_CHECKER),
        "_skeleton": SKELETON_PY,
        "hints": [
            "从 out 做一遍 DFS 得到拓扑序（每个结点只在其全部后继处理完之后才进序列）；先沿正序算全部值。",
            "反向：adj[out]=1，沿逆拓扑序，把每个结点的 adjoint 按它参与的运算分回去——加法直传、乘法互换乘值、tanh 乘 (1-h²)。",
            "梯度是「累加」不是赋值：同一个叶子被多条路径用到时各路径的贡献要加起来。",
        ],
        "knowledge": [
            {"label": "自动微分及其实现（讲义）", "href": "/courses/cmu10-414/learn/l04-autodiff"},
            {"label": "手动神经网络与反向传播（讲义）", "href": "/courses/cmu10-414/learn/l03-manual-neural-nets"},
        ],
        "tags": ["自动微分", "计算图", "拓扑排序"],
    })
    require_ref("autodiff-engine.py")

    stmt_zh, stmt_en = mlp_statements()
    pub = ["2 2\n2 3 2\n0.2 -0.3 0.1\n0.4 0.2 -0.1\n0.0 0.1 -0.1\n"
           "0.5 -0.2\n0.3 0.1\n-0.4 0.2\n0.05 -0.05\n1 0\n0 1\n0 1\n"]
    hid = [gen_mlp_case(random.Random(41), 1, 4),
           gen_mlp_case(random.Random(42), 2, 6),
           gen_mlp_case(random.Random(43), 3, 5),
           gen_mlp_case(random.Random(44), 3, 8)]
    probs.append({
        "id": "mlp-backprop", "title": "第 2 题：任意深度 MLP 的前向与反向",
        "titleEn": "Task 2: Forward and Backward for an MLP of Arbitrary Depth",
        "kind": "function", "languages": ["python"], "difficulty": "hard",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["mlp-backprop.py"],
        "focus": {"file": "mlp-backprop.py"},
        "spec": cases_io(pub, hid, checker=FLOAT_CHECKER),
        "_skeleton": SKELETON_PY,
        "hints": [
            "前向时把每层的激活 hs 都存下来——反向要用；最后一层没有 tanh。",
            "从 Δ = softmax − one-hot 开始，每层先算 dW = h_prev^T δ / N 与 db = mean(δ)，再把 δ 传回上一层并过 tanh 门乘 (1−h²)。",
            "除最后一层外，每层输出都过了 tanh；逐层核对时盯紧「哪一层的激活没有门」。",
        ],
        "knowledge": [
            {"label": "手动神经网络与反向传播（讲义）", "href": "/courses/cmu10-414/learn/l03-manual-neural-nets"},
            {"label": "自动微分及其实现（讲义）", "href": "/courses/cmu10-414/learn/l04-autodiff"},
        ],
        "tags": ["反向传播", "MLP", "tanh"],
    })
    require_ref("mlp-backprop.py")

    intro_zh, intro_en = INTRO
    write_package("hw1-autodiff", "作业 1：自动微分框架",
                  "Homework 1: Automatic Differentiation Framework",
                  "hw1-autodiff", intro_zh, intro_en, probs)
