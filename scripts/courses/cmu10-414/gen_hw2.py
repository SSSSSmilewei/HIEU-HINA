#!/usr/bin/env python3
"""HW2：神经网络模块与优化器（官方 HW2 的站内改编：LayerNorm 与 Adam）。"""

import os
import random

from gen_assignments import bi, cases_io, write_package, require_ref, SKELETON_PY, FLOAT_CHECKER

INTRO = bi([
    ("对应官方作业 HW2（神经网络模块、初始化、优化器与数据加载）。站内抽两个最有代表性的模块："
     "数值稳定的 **LayerNorm 前向与反向**（第 9 讲）与 **Adam 优化器的完整更新**（第 6 讲）。",
     "Corresponds to official homework HW2 (NN modules, initialization, optimizers and data loading). Two "
     "representative modules are extracted: the numerically stable **LayerNorm forward/backward** (Lecture 9) "
     "and the **full Adam update rule** (Lecture 6)."),
])


def layernorm_statements():
    paras = [
        ("## 题目：LayerNorm 的前向与反向", "## Problem: LayerNorm Forward and Backward"),
        ("实现按**特征维**归一化的 LayerNorm：对每个样本独立计算均值方差，前向输出 $Y$，"
         "反向给定上游梯度 $\\mathrm{d}Y$ 求对输入、$\\gamma$、$\\beta$ 的梯度。",
         "Implement feature-wise LayerNorm: mean and variance are computed per sample; the forward pass "
         "outputs $Y$, and the backward pass, given the upstream gradient $\\mathrm{d}Y$, computes gradients "
         "with respect to the input, $\\gamma$ and $\\beta$."),
        ("前向（方差用**有偏估计**，除 $D$ 不除 $D-1$）："
         "$$\\mu = \\frac{1}{D}\\sum x, \\quad \\sigma^2 = \\frac{1}{D}\\sum (x-\\mu)^2, \\quad "
         "\\hat{x} = \\frac{x-\\mu}{\\sqrt{\\sigma^2 + \\epsilon}}, \\quad y = \\gamma \\hat{x} + \\beta$$",
         "Forward (the variance is the **biased** estimate, dividing by $D$, not $D-1$): "
         "$$\\mu = \\frac{1}{D}\\sum x, \\quad \\sigma^2 = \\frac{1}{D}\\sum (x-\\mu)^2, \\quad "
         "\\hat{x} = \\frac{x-\\mu}{\\sqrt{\\sigma^2 + \\epsilon}}, \\quad y = \\gamma \\hat{x} + \\beta$$"),
        ("反向（逐样本计算，$\\odot$ 为逐元素乘）："
         "$$\\mathrm{d}\\hat{x} = \\mathrm{d}Y \\odot \\gamma, \\quad "
         "\\mathrm{d}\\sigma^2 = -\\tfrac{1}{2}(\\sigma^2+\\epsilon)^{-3/2} \\sum_k \\mathrm{d}\\hat{x}_k (x_k-\\mu), \\quad "
         "\\mathrm{d}\\mu = -\\frac{1}{\\sqrt{\\sigma^2+\\epsilon}} \\sum_k \\mathrm{d}\\hat{x}_k$$"
         "$$\\mathrm{d}x = \\frac{\\mathrm{d}\\hat{x}}{\\sqrt{\\sigma^2+\\epsilon}} + "
         "\\mathrm{d}\\sigma^2 \\cdot \\frac{2(x-\\mu)}{D} + \\frac{\\mathrm{d}\\mu}{D}, \\qquad "
         "\\mathrm{d}\\gamma = \\sum_{\\text{样本}} \\mathrm{d}Y \\odot \\hat{x}, \\quad "
         "\\mathrm{d}\\beta = \\sum_{\\text{样本}} \\mathrm{d}Y$$",
         "Backward (per sample; $\\odot$ is elementwise): "
         "$$\\mathrm{d}\\hat{x} = \\mathrm{d}Y \\odot \\gamma, \\quad "
         "\\mathrm{d}\\sigma^2 = -\\tfrac{1}{2}(\\sigma^2+\\epsilon)^{-3/2} \\sum_k \\mathrm{d}\\hat{x}_k (x_k-\\mu), \\quad "
         "\\mathrm{d}\\mu = -\\frac{1}{\\sqrt{\\sigma^2+\\epsilon}} \\sum_k \\mathrm{d}\\hat{x}_k$$ "
         "$$\\mathrm{d}x = \\frac{\\mathrm{d}\\hat{x}}{\\sqrt{\\sigma^2+\\epsilon}} + "
         "\\mathrm{d}\\sigma^2 \\cdot \\frac{2(x-\\mu)}{D} + \\frac{\\mathrm{d}\\mu}{D}, \\qquad "
         "\\mathrm{d}\\gamma = \\sum_{\\text{samples}} \\mathrm{d}Y \\odot \\hat{x}, \\quad "
         "\\mathrm{d}\\beta = \\sum_{\\text{samples}} \\mathrm{d}Y$$"),
        ("## 输入格式", "## Input Format"),
        ("第 1 行三个数 `N D eps`（$1 \\le N \\le 10$，$1 \\le D \\le 8$，$\\epsilon$ 如 `1e-5`）。"
         "第 2 行 $D$ 个浮点数是 $\\gamma$；第 3 行 $D$ 个浮点数是 $\\beta$。接下来 $N$ 行每行 $D$ 个浮点数是 $X$；"
         "再 $N$ 行每行 $D$ 个浮点数是 $\\mathrm{d}Y$。",
         "Line 1 holds three numbers `N D eps` ($1 \\le N \\le 10$, $1 \\le D \\le 8$, $\\epsilon$ like `1e-5`). "
         "Line 2 holds $D$ floats ($\\gamma$); line 3 holds $D$ floats ($\\beta$). The next $N$ lines hold $X$ "
         "($D$ floats each); another $N$ lines hold $\\mathrm{d}Y$ ($D$ floats each)."),
        ("## 输出格式", "## Output Format"),
        ("先 $N$ 行：$Y$（每行 $D$ 个数）；再 $N$ 行：$\\mathrm{d}X$（每行 $D$ 个数）；"
         "再 1 行 $\\mathrm{d}\\gamma$（$D$ 个数）；最后 1 行 $\\mathrm{d}\\beta$（$D$ 个数）。全部 6 位小数。",
         "First $N$ lines: $Y$ ($D$ numbers per row); then $N$ lines: $\\mathrm{d}X$ ($D$ numbers per row); then "
         "one line of $\\mathrm{d}\\gamma$ ($D$ numbers); finally one line of $\\mathrm{d}\\beta$ ($D$ numbers). "
         "All with 6 decimal places."),
        ("## 样例", "## Example"),
        ("```text\n输入\n2 3 1e-5\n1.5 1.0 0.5\n0.1 -0.2 0.3\n1.0 2.0 3.0\n0.5 -0.5 1.5\n"
         "0.1 0.2 -0.3\n0.4 -0.1 0.2\n"
         "输出\n-1.737104 -0.200000 0.912368\n0.100000 -1.424736 0.912368\n"
         "-0.081646 0.163298 -0.081652\n0.489894 -0.244949 -0.244945\n"
         "-0.122474 0.122474 -0.122474\n0.500000 0.100000 -0.100000\n```\n"
         "（第一个样本 $\\mu=2$、$\\sigma^2=2/3$；注意 $\\Sigma(x-\\mu)=0$ 让 $\\mathrm{d}\\mu$ 只剩第一项。）",
         "```text\nInput\n2 3 1e-5\n1.5 1.0 0.5\n0.1 -0.2 0.3\n1.0 2.0 3.0\n0.5 -0.5 1.5\n"
         "0.1 0.2 -0.3\n0.4 -0.1 0.2\n"
         "Output\n-1.737104 -0.200000 0.912368\n0.100000 -1.424736 0.912368\n"
         "-0.081646 0.163298 -0.081652\n0.489894 -0.244949 -0.244945\n"
         "-0.122474 0.122474 -0.122474\n0.500000 0.100000 -0.100000\n```\n"
         "(For the first sample $\\mu=2$ and $\\sigma^2=2/3$; note that $\\Sigma(x-\\mu)=0$ leaves only the first "
         "term in $\\mathrm{d}\\mu$.)"),
    ]
    return bi(paras)


def adam_statements():
    paras = [
        ("## 题目：Adam 优化器的完整更新", "## Problem: The Full Adam Update"),
        ("实现 Adam 优化器（第 6 讲官方公式），对一维参数向量连续做 $T$ 步更新。",
         "Implement the Adam optimizer (the official formulas of Lecture 6), performing $T$ consecutive updates "
         "on a parameter vector."),
        ("每步 $t = 1, …, T$（梯度 $g_t$ 已给）："
         "$$m_t = \\beta_1 m_{t-1} + (1-\\beta_1) g_t, \\qquad v_t = \\beta_2 v_{t-1} + (1-\\beta_2) g_t^2$$"
         "$$\\hat{m}_t = \\frac{m_t}{1-\\beta_1^t}, \\qquad \\hat{v}_t = \\frac{v_t}{1-\\beta_2^t}, \\qquad "
         "\\theta_t = \\theta_{t-1} - \\alpha \\frac{\\hat{m}_t}{\\sqrt{\\hat{v}_t} + \\epsilon}$$"
         "$m_0 = v_0 = 0$；偏差修正用的 $t$ 从 1 起算。",
         "For each step $t = 1, …, T$ (gradient $g_t$ given): "
         "$$m_t = \\beta_1 m_{t-1} + (1-\\beta_1) g_t, \\qquad v_t = \\beta_2 v_{t-1} + (1-\\beta_2) g_t^2$$ "
         "$$\\hat{m}_t = \\frac{m_t}{1-\\beta_1^t}, \\qquad \\hat{v}_t = \\frac{v_t}{1-\\beta_2^t}, \\qquad "
         "\\theta_t = \\theta_{t-1} - \\alpha \\frac{\\hat{m}_t}{\\sqrt{\\hat{v}_t} + \\epsilon}$$ "
         "with $m_0 = v_0 = 0$; the bias-correction exponent $t$ starts at 1."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行六个数 `n T alpha beta1 beta2 eps`（$1 \\le n \\le 8$，$1 \\le T \\le 30$）。"
         "第 2 行 $n$ 个浮点数是初始参数。接下来 $T$ 行每行 $n$ 个浮点数是每步梯度 $g_t$。",
         "Line 1 holds six numbers `n T alpha beta1 beta2 eps` ($1 \\le n \\le 8$, $1 \\le T \\le 30$). "
         "Line 2 holds $n$ floats (the initial parameters). The next $T$ lines hold one gradient $g_t$ per line "
         "($n$ floats each)."),
        ("## 输出格式", "## Output Format"),
        ("一行 $n$ 个数：$T$ 步后的参数（6 位小数，空格分隔）。",
         "One line of $n$ numbers: the parameters after $T$ steps (6 decimal places, space-separated)."),
        ("## 样例", "## Example"),
        ("```text\n输入\n2 3 0.1 0.9 0.999 1e-8\n1.0 -2.0\n1.0 0.5\n0.2 -0.4\n0.05 0.1\n"
         "输出\n0.754564 -2.120117\n```\n"
         "（第 1 步 $m_1 = 0.1 g_1$、$v_1 = 0.001 g_1^2$，偏差修正 $1-\\beta_1^1 = 0.1$、$1-\\beta_2^1 = 0.001$，"
         "恰好把 $m$、$v$ 放大成梯度本身：第一步就是 $-\\alpha g/(|g|+\\epsilon)$ 量级的更新。）",
         "```text\nInput\n2 3 0.1 0.9 0.999 1e-8\n1.0 -2.0\n1.0 0.5\n0.2 -0.4\n0.05 0.1\n"
         "Output\n0.754564 -2.120117\n```\n"
         "(In step 1, $m_1 = 0.1 g_1$ and $v_1 = 0.001 g_1^2$; the bias corrections $1-\\beta_1^1 = 0.1$ and "
         "$1-\\beta_2^1 = 0.001$ exactly scale $m$ and $v$ up to the gradient itself, so the first step is an "
         "update of magnitude $-\\alpha g/(|g|+\\epsilon)$.)"),
    ]
    return bi(paras)


def gen_ln_case(rng, n, d):
    lines = [f"{n} {d} 1e-5"]
    lines.append(" ".join(f"{rng.uniform(0.2, 2):.2f}" for _ in range(d)))
    lines.append(" ".join(f"{rng.uniform(-0.5, 0.5):.2f}" for _ in range(d)))
    for _ in range(n):
        lines.append(" ".join(f"{rng.uniform(-3, 3):.2f}" for _ in range(d)))
    for _ in range(n):
        lines.append(" ".join(f"{rng.uniform(-0.5, 0.5):.2f}" for _ in range(d)))
    return "\n".join(lines) + "\n"


def gen_adam_case(rng, n, t):
    lines = [f"{n} {t} {rng.choice([0.05, 0.1, 0.2]):g} {rng.choice([0.9, 0.95]):g} {rng.choice([0.999, 0.99]):g} 1e-8"]
    lines.append(" ".join(f"{rng.uniform(-1, 1):.2f}" for _ in range(n)))
    for _ in range(t):
        lines.append(" ".join(f"{rng.uniform(-0.8, 0.8):.2f}" for _ in range(n)))
    return "\n".join(lines) + "\n"


def gen_hw2():
    stmt_zh, stmt_en = layernorm_statements()
    probs = []

    pub = ["2 3 1e-5\n1.5 1.0 0.5\n0.1 -0.2 0.3\n1.0 2.0 3.0\n0.5 -0.5 1.5\n0.1 0.2 -0.3\n0.4 -0.1 0.2\n"]
    hid = [gen_ln_case(random.Random(51), 4, 5),
           gen_ln_case(random.Random(52), 6, 3),
           gen_ln_case(random.Random(53), 8, 8),
           gen_ln_case(random.Random(54), 10, 4)]
    probs.append({
        "id": "layer-norm", "title": "第 1 题：LayerNorm 的前向与反向",
        "titleEn": "Task 1: LayerNorm Forward and Backward",
        "kind": "function", "languages": ["python"], "difficulty": "medium",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["layer-norm.py"],
        "focus": {"file": "layer-norm.py"},
        "spec": cases_io(pub, hid, checker=FLOAT_CHECKER),
        "_skeleton": SKELETON_PY,
        "hints": [
            "前向三件事：μ、有偏方差 σ²、xhat = (x−μ)/√(σ²+ε)；Y = γ·xhat + β。方差除 D 不除 D−1。",
            "反向按公式三项拼：dxhat/√ 项 + dσ²·2(x−μ)/D 项 + dμ/D 项；dμ 里 Σ(x−μ)=0 会消掉一部分。",
            "dγ、dβ 是跨样本求和（不是均值）；每个样本的 dxhat、dσ²、dμ 独立算。",
        ],
        "knowledge": [
            {"label": "归一化与正则化（讲义）", "href": "/courses/cmu10-414/learn/l07-normalization"},
        ],
        "tags": ["LayerNorm", "归一化", "反向传播"],
    })
    require_ref("layer-norm.py")

    stmt_zh, stmt_en = adam_statements()
    pub = ["2 3 0.1 0.9 0.999 1e-8\n1.0 -2.0\n1.0 0.5\n0.2 -0.4\n0.05 0.1\n"]
    hid = [gen_adam_case(random.Random(61), 4, 12),
           gen_adam_case(random.Random(62), 6, 20),
           gen_adam_case(random.Random(63), 8, 30),
           gen_adam_case(random.Random(64), 3, 25)]
    probs.append({
        "id": "adam-optimizer", "title": "第 2 题：Adam 优化器的完整更新",
        "titleEn": "Task 2: The Full Adam Update",
        "kind": "function", "languages": ["python"], "difficulty": "easy",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["adam-optimizer.py"],
        "focus": {"file": "adam-optimizer.py"},
        "spec": cases_io(pub, hid, checker=FLOAT_CHECKER),
        "_skeleton": SKELETON_PY,
        "hints": [
            "状态 m、v 跨步保留（每维独立）；初始为 0。",
            "偏差修正指数是步数 t（从 1 开始），不是超参数；1−β₁ᵗ、1−β₂ᵗ 每步都要重算。",
            "更新分母是 √v̂ + ε——ε 在根号外面，这是 Adam 原文与官方讲义一致的写法。",
        ],
        "knowledge": [
            {"label": "优化与初始化（讲义）", "href": "/courses/cmu10-414/learn/l05-optimization"},
        ],
        "tags": ["Adam", "优化器", "偏差修正"],
    })
    require_ref("adam-optimizer.py")

    intro_zh, intro_en = INTRO
    write_package("hw2-nn-library", "作业 2：神经网络模块与优化器",
                  "Homework 2: NN Modules and Optimizers",
                  "hw2-nn-library", intro_zh, intro_en, probs)
