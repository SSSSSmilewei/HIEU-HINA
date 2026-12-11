#!/usr/bin/env python3
"""HW0：Softmax 回归与数值稳定性（官方 HW0 的站内改编）。"""

import math
import os
import random

from gen_assignments import bi, cases_io, write_package, require_ref, SKELETON_PY, FLOAT_CHECKER

INTRO = bi([
    ("对应官方作业 HW0（背景复习与 Softmax 回归）。官方在 Needle（Python）里对真实数据集训练 softmax 回归；"
     "站内把数据缩小成文本输入，考两件事：完整走通「损失 → 梯度 → 更新」的训练循环，以及数值稳定的 softmax。",
     "Corresponds to official homework HW0 (background review and softmax regression). The official version trains a "
     "softmax regressor on a real dataset inside Needle (Python); the on-site version shrinks the data to text "
     "input and tests two things: the full loss-to-gradient-to-update training loop, and numerically stable softmax."),
])


def softmax_regression_statements():
    paras = [
        ("## 题目：Softmax 回归的完整训练循环", "## Problem: The Full Softmax Regression Training Loop"),
        ("实现 HW0 的核心：多类 Softmax 回归的**全批量梯度下降**。给定数据 $X \\in \\mathbb{R}^{N \\times D}$、"
         "标签 $y \\in \\{0, …, C-1\\}^N$、初始权重 $W \\in \\mathbb{R}^{D \\times C}$，做 $T$ 步更新，输出最终损失与权重。",
         "Implement the core of HW0: full-batch gradient descent for multiclass softmax regression. Given data "
         "$X \\in \\mathbb{R}^{N \\times D}$, labels $y \\in \\{0, …, C-1\\}^N$ and initial weights "
         "$W \\in \\mathbb{R}^{D \\times C}$, perform $T$ updates and output the final loss and weights."),
        ("每一步：前向算得分 $S = XW$，Softmax 概率 $p_{ik} = e^{s_{ik}} / \\sum_c e^{s_{ic}}$，"
         "交叉熵损失 $L = -\\frac{1}{N}\\sum_i \\log p_{i,y_i}$，梯度 "
         "$\\frac{\\partial L}{\\partial W} = \\frac{1}{N} X^\\top (P - Y)$（$Y$ 是 one-hot），更新 $W \\mathrel{-}= \\alpha \\nabla L$。"
         "$T$ 步之后**再前向一次**输出最终损失与权重。Softmax 必须数值稳定（先减行最大值）。",
         "Each step: forward scores $S = XW$; softmax probabilities "
         "$p_{ik} = e^{s_{ik}} / \\sum_c e^{s_{ic}}$; cross-entropy loss "
         "$L = -\\frac{1}{N}\\sum_i \\log p_{i,y_i}$; gradient "
         "$\\frac{\\partial L}{\\partial W} = \\frac{1}{N} X^\\top (P - Y)$ ($Y$ is one-hot); update "
         "$W \\mathrel{-}= \\alpha \\nabla L$. After $T$ steps, run **one more forward pass** and output the final "
         "loss and weights. The softmax must be numerically stable (subtract the row max)."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行五个数 `N D C T lr`（$1 \\le N \\le 12$，$1 \\le D \\le 6$，$2 \\le C \\le 4$，$1 \\le T \\le 40$，"
         "$0 < \\mathrm{lr} < 1$）。接下来 $N$ 行每行 $D$ 个浮点数是 $X$；1 行 $N$ 个整数是 $y$；"
         "$D$ 行每行 $C$ 个浮点数是初始 $W$。",
         "Line 1 holds five numbers `N D C T lr` ($1 \\le N \\le 12$, $1 \\le D \\le 6$, $2 \\le C \\le 4$, "
         "$1 \\le T \\le 40$, $0 < \\mathrm{lr} < 1$). The next $N$ lines hold $X$ ($D$ floats each); then one line "
         "with $N$ integer labels $y$; then $D$ lines with $C$ floats each — the initial $W$."),
        ("## 输出格式", "## Output Format"),
        ("第 1 行：$T$ 步更新后再前向算出的损失（保留 6 位小数）。接下来 $D$ 行：最终 $W$（每行 $C$ 个数，6 位小数）。",
         "Line 1: the loss computed by a final forward pass after the $T$ updates (6 decimal places). Then $D$ "
         "lines: the final $W$ ($C$ numbers per line, 6 decimal places)."),
        ("## 样例", "## Example"),
        ("```text\n输入\n4 2 3 3 0.5\n1 0\n0 1\n1 1\n0 0\n0 1 2 1\n0.1 0.2 0.3\n0.3 0.2 1.0\n"
         "输出\n0.998160\n0.271434 -0.000369 0.328935\n0.125550 0.398094 0.976356\n```\n"
         "（第 4 个样本特征全零，它不产生梯度，但计入损失的平均。）",
         "```text\nInput\n4 2 3 3 0.5\n1 0\n0 1\n1 1\n0 0\n0 1 2 1\n0.1 0.2 0.3\n0.3 0.2 1.0\n"
         "Output\n0.998160\n0.271434 -0.000369 0.328935\n0.125550 0.398094 0.976356\n```\n"
         "(The fourth sample has an all-zero feature vector: it contributes no gradient but still counts in the "
         "loss average.)"),
    ]
    return bi(paras)


def logsumexp_statements():
    paras = [
        ("## 题目：数值稳定的 Softmax 与 LogSumExp", "## Problem: Numerically Stable Softmax and LogSumExp"),
        ("官方讲义反复强调：直接 $e^{s}$ 在 $s$ 稍大时就溢出。实现稳定版并回答每行的 LogSumExp 与概率。",
         "The official notes stress it repeatedly: computing $e^{s}$ directly overflows as soon as $s$ is "
         "moderately large. Implement the stable version and report each row's LogSumExp and probabilities."),
        ("$$\\mathrm{lse}(s) = m + \\log \\sum_k e^{s_k - m}, \\qquad m = \\max_k s_k, \\qquad "
         "p_k = e^{s_k - m} / \\sum_j e^{s_j - m}$$",
         "$$\\mathrm{lse}(s) = m + \\log \\sum_k e^{s_k - m}, \\qquad m = \\max_k s_k, \\qquad "
         "p_k = e^{s_k - m} / \\sum_j e^{s_j - m}$$"),
        ("## 输入格式", "## Input Format"),
        ("第 1 行两个整数 $N$、$C$。接下来 $N$ 行每行 $C$ 个浮点数（可能达到 $\\pm 10^3$ 量级）。"
         "用 `math.exp` 直接算 $e^{1000}$ 会溢出——这正是本题要你绕开的。",
         "Line 1 holds two integers $N$ and $C$. Each of the next $N$ lines holds $C$ floats (magnitudes may "
         "reach $\\pm 10^3$). Computing $e^{1000}$ with `math.exp` overflows directly — that is exactly what "
         "this task asks you to avoid."),
        ("## 输出格式", "## Output Format"),
        ("输出 $N$ 行：第 $i$ 行是第 $i$ 行得分的 $\\mathrm{lse}$ 与 $C$ 个概率（共 $C+1$ 个数，6 位小数，空格分隔）。",
         "Output $N$ lines: line $i$ holds the $\\mathrm{lse}$ of row $i$ followed by its $C$ probabilities "
         "($C+1$ numbers, 6 decimal places, space-separated)."),
        ("## 样例", "## Example"),
        ("```text\n输入\n3 4\n1000 1000.5 999 0\n-500 -499.5 -500.5 -499\n3 1 2 0\n"
         "输出\n1001.104131 0.331499 0.546549 0.121952 0.000000\n"
         "-498.212661 0.167405 0.276004 0.101536 0.455054\n"
         "3.440190 0.643914 0.087144 0.236883 0.032059\n```\n"
         "解释：第一行减去最大值 1000.5 后最大的项是 $e^0$，连乘后概率稳定；最后一项 $e^{-1000.5}$ 下溢为 0 是"
         "正确结果。",
         "```text\nInput\n3 4\n1000 1000.5 999 0\n-500 -499.5 -500.5 -499\n3 1 2 0\n"
         "Output\n1001.104131 0.331499 0.546549 0.121952 0.000000\n"
         "-498.212661 0.167405 0.276004 0.101536 0.455054\n"
         "3.440190 0.643914 0.087144 0.236883 0.032059\n```\n"
         "Explanation: in the first row, after subtracting the max 1000.5 the largest term is $e^0$ and the "
         "probabilities are stable; the last term $e^{-1000.5}$ underflows to zero, which is the correct result."),
    ]
    return bi(paras)


def gen_softmax_reg_case(rng, n, d, c, t):
    lr = rng.choice([0.1, 0.25, 0.5])
    x = [[round(rng.uniform(-1.5, 1.5), 2) for _ in range(d)] for _ in range(n)]
    y = [rng.randrange(c) for _ in range(n)]
    w = [[round(rng.uniform(-1, 1), 2) for _ in range(c)] for _ in range(d)]
    head = f"{n} {d} {c} {t} {lr}"
    lines = [head] + [" ".join(str(v) for v in row) for row in x] + [" ".join(map(str, y))]
    lines += [" ".join(str(v) for v in row) for row in w]
    return "\n".join(lines) + "\n"


def gen_lse_case(rng, n, c, big):
    lines = [f"{n} {c}"]
    for _ in range(n):
        if big:
            m = rng.choice([-1000, -500, 500, 1000])
            row = [m + round(rng.uniform(-1.5, 1.5), 2) for _ in range(c)]
        else:
            row = [round(rng.uniform(-4, 4), 2) for _ in range(c)]
        lines.append(" ".join(f"{v:g}" for v in row))
    return "\n".join(lines) + "\n"


def gen_hw0():
    stmt_zh, stmt_en = softmax_regression_statements()
    probs = []

    pub = ["4 2 3 3 0.5\n1 0\n0 1\n1 1\n0 0\n0 1 2 1\n0.1 0.2 0.3\n0.3 0.2 1.0\n"]
    hid = [gen_softmax_reg_case(random.Random(11), 6, 3, 3, 10),
           gen_softmax_reg_case(random.Random(12), 8, 4, 4, 25),
           gen_softmax_reg_case(random.Random(13), 5, 2, 2, 40),
           gen_softmax_reg_case(random.Random(14), 10, 6, 4, 15)]
    probs.append({
        "id": "softmax-regression", "title": "第 1 题：Softmax 回归的完整训练循环",
        "titleEn": "Task 1: The Full Softmax Regression Training Loop",
        "kind": "function", "languages": ["python"], "difficulty": "medium",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["softmax-regression.py"],
        "focus": {"file": "softmax-regression.py"},
        "spec": cases_io(pub, hid, checker=FLOAT_CHECKER),
        "_skeleton": SKELETON_PY,
        "hints": [
            "一行 softmax：m = max(s)，e = [exp(v-m) for v in s]，z = sum(e)，概率 = e/z。损失用 log-sum-exp 形式 -log(p_y) = -(s_y - m - log z) 最稳。",
            "梯度 dW[j][k] = (1/N) * Σ_i X[i][j] * (p_ik - 1[k=y_i])，三重循环直接写；更新时 W[j][k] -= lr * dW[j][k]。",
            "T 步之后要再前向一次才算「最终损失」——别把最后一步更新前的损失当答案。",
        ],
        "knowledge": [
            {"label": "Softmax 回归（讲义）", "href": "/courses/cmu10-414/learn/l02-softmax-regression"},
            {"label": "学习指南（怎么提交作业）", "href": "/courses/cmu10-414/learn/guide"},
        ],
        "tags": ["softmax", "交叉熵", "梯度下降"],
    })
    require_ref("softmax-regression.py")

    stmt_zh, stmt_en = logsumexp_statements()
    pub = ["3 4\n1000 1000.5 999 0\n-500 -499.5 -500.5 -499\n3 1 2 0\n"]
    hid = [gen_lse_case(random.Random(21), 6, 4, True),
           gen_lse_case(random.Random(22), 5, 5, True),
           gen_lse_case(random.Random(23), 8, 3, False),
           gen_lse_case(random.Random(24), 7, 6, True)]
    probs.append({
        "id": "logsumexp-softmax", "title": "第 2 题：数值稳定的 Softmax 与 LogSumExp",
        "titleEn": "Task 2: Numerically Stable Softmax and LogSumExp",
        "kind": "function", "languages": ["python"], "difficulty": "easy",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["logsumexp-softmax.py"],
        "focus": {"file": "logsumexp-softmax.py"},
        "spec": cases_io(pub, hid, checker=FLOAT_CHECKER),
        "_skeleton": SKELETON_PY,
        "hints": [
            "每行先找最大值 m = max(s)，全部减 m 再 exp——最大的项变成 e^0 = 1，分母至少为 1，永远不会上溢。",
            "lse = m + log(sum(exp(s - m)))；概率 = exp(s - m) / sum。两个都只用减过最大值的量。",
            "差的很远的小项 exp 后下溢成 0.0 是正常且正确的（对应概率 0.000000）。",
        ],
        "knowledge": [
            {"label": "数值稳定性（讲义）", "href": "/courses/cmu10-414/learn/l02-softmax-regression"},
        ],
        "tags": ["数值稳定", "softmax", "logsumexp"],
    })
    require_ref("logsumexp-softmax.py")

    intro_zh, intro_en = INTRO
    write_package("hw0-softmax", "作业 0：Softmax 回归与数值稳定性",
                  "Homework 0: Softmax Regression and Numerical Stability",
                  "hw0-softmax", intro_zh, intro_en, probs)
