#!/usr/bin/env python3
"""MIT 6.007 站内编程作业的题目定义（被 gen_oj.py 使用）。

约定：全部为 Python 3 纯标准库题（判题沙箱无 numpy）；输入第一段是题面示例，
隐藏用例由固定种子生成，保证脚本重跑数据不变。"""

import random


def rnd_seq(rng, n, lo=-3, hi=3, digits=2):
    return [round(rng.uniform(lo, hi), digits) for _ in range(n)]


def fmt(vals, digits=2):
    return " ".join(f"{v:.{digits}f}" for v in vals)


def io_lines(*lines):
    return "\n".join(lines) + "\n"


# ======================= hw1-convolution：卷积与 LTI 系统 =======================

CONV_SUM_IN_EXAMPLE = io_lines("4 3", "1.00 2.00 3.00 -1.00", "0.50 1.00 -2.00")

def conv_sum_cases():
    rng = random.Random(60071)
    x = rnd_seq(rng, 40)
    h = rnd_seq(rng, 17)
    big_x = rnd_seq(rng, 300)
    big_h = rnd_seq(rng, 64)
    return [
        (False, CONV_SUM_IN_EXAMPLE),
        (True, io_lines(f"{len(x)} {len(h)}", fmt(x), fmt(h))),
        (True, io_lines(f"{len(big_x)} {len(big_h)}", fmt(big_x), fmt(big_h))),
        (True, io_lines("1 1", "3.50", "-2.00")),
    ]


CONV_CIRCULAR_IN_EXAMPLE = io_lines("4", "1.00 2.00 3.00 4.00", "2.00 -1.00 0.50 3.00")

def conv_circular_cases():
    rng = random.Random(60072)
    x = rnd_seq(rng, 16)
    h = rnd_seq(rng, 16)
    x2 = rnd_seq(rng, 97)
    h2 = rnd_seq(rng, 97)
    return [
        (False, CONV_CIRCULAR_IN_EXAMPLE),
        (True, io_lines("16", fmt(x), fmt(h))),
        (True, io_lines("97", fmt(x2), fmt(h2))),
        (True, io_lines("1", "2.50", "-4.00")),
    ]


LCCDE_IN_EXAMPLE = io_lines("0.5 0.0 1.0 0.0 0.0 3", "1.00 1.00 1.00")

def lccde_cases():
    rng = random.Random(60073)
    xs = rnd_seq(rng, 40)
    a = ("0.90", "-0.20", "1.00", "0.50", "0.00")
    big = rnd_seq(rng, 200)
    return [
        (False, LCCDE_IN_EXAMPLE),
        (True, io_lines(" ".join(a), f"{len(xs)}", fmt(xs))),
        (True, io_lines(" ".join(("-0.30", "0.40", "1.00", "-1.50", "2.00")), "200", fmt(big))),
        (True, io_lines("0.00 0.00 1.00 0.00 0.00 1", "2.00")),
    ]


# ======================= hw2-fourier：傅里叶分析 =======================

FS_IN_EXAMPLE = io_lines("8 2", "0.00 0.71 1.00 0.71 0.00 -0.71 -1.00 -0.71")

def fs_cases():
    rng = random.Random(60074)
    k1, xs1 = 16, [round(rng.uniform(-2, 2), 2) for _ in range(16)]
    k2, xs2 = 64, [round(rng.uniform(-2, 2), 2) for _ in range(64)]
    k3, xs3 = 24, [round(1.0 if (i * 2 % 3 == 0) else -1.0, 2) for i in range(24)]
    return [
        (False, FS_IN_EXAMPLE),
        (True, io_lines(f"{k1} 4", fmt(xs1))),
        (True, io_lines(f"{k2} 6", fmt(xs2))),
        (True, io_lines(f"{k3} 5", fmt(xs3))),
    ]


def fft_case(rng, n):
    re = [round(rng.uniform(-2, 2), 3) for _ in range(n)]
    im = [round(rng.uniform(-2, 2), 3) for _ in range(n)]
    body = "\n".join(f"{r} {i}" for r, i in zip(re, im))
    return io_lines(f"{n} 0", body), io_lines(f"{n} 1", body)


FFT_IN_EXAMPLE = io_lines("4 0", "1.00 0.00 0.00 0.00 0.00 0.00 0.00 0.00")

def fft_cases():
    rng = random.Random(60075)
    fwd, _ = fft_case(rng, 8)
    _, inv = fft_case(random.Random(60076), 32)
    big, _ = fft_case(random.Random(60077), 512)
    # 逆变换模式（公开示例外的隐藏用例）
    rng2 = random.Random(60078)
    _, inv2 = fft_case(rng2, 128)
    return [(False, FFT_IN_EXAMPLE), (True, fwd), (True, inv), (True, inv2), (True, big)]


DTFT_IN_EXAMPLE = io_lines("3", "1.00 2.00 3.00", "3", "0.00 1.5708 3.1416")

def dtft_cases():
    rng = random.Random(60079)
    xs = rnd_seq(rng, 20)
    ws = [round(rng.uniform(-6.28, 6.28), 4) for _ in range(9)]
    xs2 = rnd_seq(rng, 60)
    ws2 = [round(rng.uniform(-20, 20), 4) for _ in range(12)]
    return [
        (False, DTFT_IN_EXAMPLE),
        (True, io_lines(f"{len(xs)}", fmt(xs), f"{len(ws)}", fmt(ws))),
        (True, io_lines(f"{len(xs2)}", fmt(xs2), f"{len(ws2)}", fmt(ws2))),
        (True, io_lines("1", "5.00", "1", "6.2832")),
    ]


# ======================= hw3-sampling-filtering：采样与滤波 =======================

ALIAS_IN_EXAMPLE = io_lines("100.0", "5", "30 60 90 130 -40")

def alias_cases():
    rng = random.Random(60080)
    fs = 8.0
    fs2 = 44100.0
    f1 = [round(rng.uniform(0, 60), 2) for _ in range(12)]
    f2 = [round(rng.uniform(-50000, 50000), 1) for _ in range(10)]
    return [
        (False, ALIAS_IN_EXAMPLE),
        (True, io_lines(f"{fs}", f"{len(f1)}", fmt(f1))),
        (True, io_lines(f"{fs2}", f"{len(f2)}", fmt(f2))),
        (True, io_lines("2.0", "3", "0.5 1.0 1.9")),
    ]


FIR_IN_EXAMPLE = io_lines("3", "0.25 0.50 0.25", "6", "1.00 2.00 3.00 4.00 5.00 6.00")

def fir_cases():
    rng = random.Random(60081)
    b = ["0.10", "-0.20", "0.50", "1.00", "0.50", "-0.20", "0.10"]
    xs = rnd_seq(rng, 50)
    b2 = [f"{round(rng.uniform(-0.5, 0.5), 2):.2f}" for _ in range(15)]
    xs2 = rnd_seq(rng, 120)
    return [
        (False, FIR_IN_EXAMPLE),
        (True, io_lines(f"{len(b)}", " ".join(b), f"{len(xs)}", fmt(xs))),
        (True, io_lines(f"{len(b2)}", " ".join(b2), f"{len(xs2)}", fmt(xs2))),
        (True, io_lines("1", "1.00", "4", "3.00 -1.00 0.00 2.50")),
    ]


LOWPASS_IN_EXAMPLE = io_lines("8 1", "1.00 2.00 3.00 4.00 5.00 6.00 7.00 8.00")

def lowpass_cases():
    rng = random.Random(60082)
    xs = rnd_seq(rng, 64)
    xs2 = rnd_seq(rng, 256)
    return [
        (False, LOWPASS_IN_EXAMPLE),
        (True, io_lines("64 6", fmt(xs))),
        (True, io_lines("256 24", fmt(xs2))),
        (True, io_lines("2 1", "1.00 -1.00")),
    ]


# ======================= hw4-transform-domain：变换域分析 =======================

POLE_IN_EXAMPLE = io_lines("1.00 0.50 -1.20 0.45")

def pole_cases():
    return [
        (False, POLE_IN_EXAMPLE),
        (True, io_lines("1.00 0.00 -1.90 0.84")),
        (True, io_lines("2.00 -1.50 -1.10 0.80")),
        (True, io_lines("0.50 0.25 -0.30 0.40")),
        (True, io_lines("1.00 0.00 -2.50 1.00")),
    ]


BILINEAR_IN_EXAMPLE = io_lines("1.0 1.4142 1.0 0.1")

def bilinear_cases():
    return [
        (False, BILINEAR_IN_EXAMPLE),
        (True, io_lines("2.0 0.7071 2.0 0.01")),
        (True, io_lines("1.0 3.2361 5.24 0.2")),
        (True, io_lines("0.5 1.0 1.0 1.0")),
    ]


SECOND_ORDER_IN_EXAMPLE = io_lines("4.00 2.00 4.00")

def second_order_cases():
    return [
        (False, SECOND_ORDER_IN_EXAMPLE),
        (True, io_lines("9.00 3.00 9.00")),
        (True, io_lines("25.00 5.00 4.00")),
        (True, io_lines("4.00 0.00 4.00")),
        (True, io_lines("1.00 0.10 1.00")),
    ]


# ======================= 题面与骨架 =======================

def skel(header, todo_hint):
    """生成可运行但必然判错的学员骨架。"""
    return header + "\n\ndef main():\n    # TODO: %s\n    pass\n\n\nif __name__ == \"__main__\":\n    main()\n" % todo_hint


PY_SKEL_HDR = "# 读入全部输入（骨架：先保证程序能跑起来，把 TODO 补成正确实现）\nimport sys\n\n\ndef read_tokens():\n    return sys.stdin.read().split()"


CONV_SUM = {
    "pid": "conv-sum",
    "title_zh": "第 1 题：离散时间线性卷积",
    "title_en": "Task 1: Discrete-Time Linear Convolution",
    "difficulty": "easy",
    "statement": (
        "实现离散时间信号的**线性卷积**（第 4 讲；LTI 系统的输出 $y[n] = x[n] * h[n]$）。"
        "两个序列都从 $n=0$ 开始：\n\n$$y[n] = \\sum_{k=-\\infty}^{\\infty} x[k]\\,h[n-k]$$\n\n"
        "长度为 $N$ 的 $x$ 与长度为 $M$ 的 $h$ 卷积得到长度 $N+M-1$ 的 $y$。\n\n"
        "**输入**：第 1 行两个整数 $N$ 和 $M$；第 2 行 $N$ 个浮点数（$x$ 的值）；第 3 行 $M$ 个浮点数（$h$ 的值）。\n\n"
        "**输出**：一行 $N+M-1$ 个浮点数（6 位小数），为 $y[0], y[1], \\dots$ 的值。\n\n"
        "**示例**：$x = (1, 2, 3, -1)$、$h = (0.5, 1, -2)$ 时，输出为 `0.500000 2.000000 1.500000 -1.500000 -7.000000 2.000000`"
        "（与公开测试用例一致）。判题按 $10^{-4}$ 容差比较浮点数。"
    ),
    "statement_en": (
        "Implement the **linear convolution** of discrete-time signals (Lecture 4; the output of an LTI "
        "system, $y[n] = x[n] * h[n]$). Both sequences start at $n = 0$:\n\n"
        "$$y[n] = \\sum_{k=-\\infty}^{\\infty} x[k]\\,h[n-k]$$\n\n"
        "Convolving $x$ of length $N$ with $h$ of length $M$ yields $y$ of length $N+M-1$.\n\n"
        "**Input**: line 1 has two integers $N$ and $M$; line 2 has $N$ floats (the values of $x$); "
        "line 3 has $M$ floats (the values of $h$).\n\n"
        "**Output**: one line of $N+M-1$ floats (6 decimals): $y[0], y[1], \\dots$\n\n"
        "**Example**: with $x = (1, 2, 3, -1)$ and $h = (0.5, 1, -2)$, the output is "
        "`0.500000 2.000000 1.500000 -1.500000 -7.000000 2.000000` (matching the public test case). "
        "Floating-point values are compared with a tolerance of $10^{-4}$."
    ),
    "skeleton": skel(PY_SKEL_HDR, "按定义双重循环求和：y[i+j] += x[i]*h[j]"),
    "ref_file": "conv-sum.py",
    "cases_fn": conv_sum_cases,
    "hints": [
        "按定义写双重循环：初始化 y 为 N+M-1 个 0，对每个 i、j 做 y[i+j] += x[i]*h[j]。",
        "卷积和 $y[n]=\\sum_k x[k]h[n-k]$ 里让 $i+j$ 落在同一 $n$ 上累加，就是「翻转、平移、相乘、求和」的直接翻译。",
        "边界：n-k 必须 同时落在 [0, N) 和 [0, M) 内；输出用 \"%.6f\" 格式化。",
    ],
    "knowledge": [{"label": "第 4 讲：卷积（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec04"}],
    "tags": ["卷积", "LTI 系统"],
}

CONV_CIRCULAR = {
    "pid": "conv-circular",
    "title_zh": "第 2 题：N 点循环卷积",
    "title_en": "Task 2: N-Point Circular Convolution",
    "difficulty": "easy",
    "statement": (
        "实现两个 $N$ 点周期序列的**循环卷积**（第 4、10 讲；离散傅里叶级数的卷积性质）：\n\n"
        "$$y[n] = \\sum_{k=0}^{N-1} x[k]\\,h\\big[(n-k) \\bmod N\\big]$$\n\n"
        "循环卷积与 DFT 的关系：$Y[k] = X[k]\\,H[k]$（第 10–11 讲）。\n\n"
        "**输入**：第 1 行一个整数 $N$；第 2 行 $N$ 个浮点数（$x$）；第 3 行 $N$ 个浮点数（$h$）。\n\n"
        "**输出**：一行 $N$ 个浮点数（6 位小数），为 $y[0], \\dots, y[N-1]$。判题按 $10^{-4}$ 容差比较。"
    ),
    "statement_en": (
        "Implement the **circular convolution** of two $N$-point periodic sequences (Lectures 4 and 10; "
        "the convolution property of the discrete Fourier series):\n\n"
        "$$y[n] = \\sum_{k=0}^{N-1} x[k]\\,h\\big[(n-k) \\bmod N\\big]$$\n\n"
        "Circular convolution relates to the DFT through $Y[k] = X[k]\\,H[k]$ (Lectures 10–11).\n\n"
        "**Input**: line 1 is one integer $N$; line 2 has $N$ floats ($x$); line 3 has $N$ floats ($h$).\n\n"
        "**Output**: one line of $N$ floats (6 decimals): $y[0], \\dots, y[N-1]$. Compared with a "
        "tolerance of $10^{-4}$."
    ),
    "skeleton": skel(PY_SKEL_HDR, "双重循环，下标取模 N"),
    "ref_file": "conv-circular.py",
    "cases_fn": conv_circular_cases,
    "hints": [
        "与线性卷积只差一步：下标 (i+j) 对 N 取模。",
        "验证：把 x、h 补零到 2N-1 点做线性卷积再混叠（折叠相加），结果应一致。",
        "Python 的 % 对负数也返回非负余数，直接 y[(i+j) % n] += ... 即可。",
    ],
    "knowledge": [{"label": "第 4 讲：卷积（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec04"},
                  {"label": "第 10 讲：离散时间傅里叶级数（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec10"}],
    "tags": ["循环卷积", "DFS"],
}

LCCDE = {
    "pid": "lccde-response",
    "title_zh": "第 3 题：差分方程的递归响应",
    "title_en": "Task 3: Recursive Response of a Difference Equation",
    "difficulty": "medium",
    "statement": (
        "用递归法计算由**线性常系数差分方程**描述的 LTI 系统的响应（第 6 讲）：\n\n"
        "$$y[n] = a_1 y[n{-}1] + a_2 y[n{-}2] + b_0 x[n] + b_1 x[n{-}1] + b_2 x[n{-}2]$$\n\n"
        "系统因果且初始松弛（$n < 0$ 时 $y[n] = x[n] = 0$）。给定输入序列 $x[0..L-1]$，"
        "输出 $y[0..L-1]$。\n\n"
        "**输入**：第 1 行 5 个数：$a_1\\\\ a_2\\\\ b_0\\\\ b_1\\\\ b_2$；第 2 行一个整数 $L$；第 3 行 $L$ 个浮点数（$x$ 的值）。\n\n"
        "**输出**：一行 $L$ 个浮点数（6 位小数）。判题按 $10^{-4}$ 容差比较。"
    ),
    "statement_en": (
        "Compute the response of an LTI system described by a **linear constant-coefficient difference "
        "equation** by recursion (Lecture 6):\n\n"
        "$$y[n] = a_1 y[n{-}1] + a_2 y[n{-}2] + b_0 x[n] + b_1 x[n{-}1] + b_2 x[n{-}2]$$\n\n"
        "The system is causal and initially at rest ($y[n] = x[n] = 0$ for $n < 0$). Given the input "
        "$x[0..L-1]$, output $y[0..L-1]$.\n\n"
        "**Input**: line 1 has 5 numbers $a_1\\\\ a_2\\\\ b_0\\\\ b_1\\\\ b_2$; line 2 is one integer $L$; "
        "line 3 has $L$ floats (the values of $x$).\n\n"
        "**Output**: one line of $L$ floats (6 decimals). Compared with a tolerance of $10^{-4}$."
    ),
    "skeleton": skel(PY_SKEL_HDR, "从 n=0 起逐点递推，注意 n<2 时缺项的处理"),
    "ref_file": "lccde-response.py",
    "cases_fn": lccde_cases,
    "hints": [
        "从 n=0 开始顺序递推；n=0 时没有 y[-1]、x[-1]，n=1 时没有 y[-2]、x[-2]，这些项直接不加。",
        "递归本身就是系统「记忆」的体现：维护 y[n-1]、y[n-2] 两个变量滚动前进即可。",
        "对照第 6 讲：a1=0.5、输入为单位阶跃时，y 逐点收敛到 2（这是检验你实现的好办法）。",
    ],
    "knowledge": [{"label": "第 6 讲：微分与差分方程表示的系统（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec06"}],
    "tags": ["差分方程", "递归滤波器"],
}

FS_COEFFS = {
    "pid": "fs-ct-coeffs",
    "title_zh": "第 4 题：周期信号的傅里叶级数系数",
    "title_en": "Task 4: Fourier Series Coefficients of a Periodic Signal",
    "difficulty": "medium",
    "statement": (
        "数值计算周期信号的**连续时间傅里叶级数**系数（第 7 讲）：\n\n"
        "$$x(t) = \\sum_{k=-\\infty}^{\\infty} a_k e^{j k \\omega_0 t}, \\qquad "
        "a_k = \\frac{1}{T} \\int_{0}^{T} x(t)\\, e^{-j k \\omega_0 t}\\, dt, \\quad \\omega_0 = \\frac{2\\pi}{T}$$\n\n"
        "周期信号在 $[0, T)$ 上以间隔 $T/K$ 均匀采样 $K$ 个点 $x_i = x(iT/K)$。用**矩形法则**近似积分"
        "（每个采样代表宽 $T/K$ 的小矩形）：\n\n$$a_k \\approx \\frac{1}{K} \\sum_{i=0}^{K-1} x_i\\, "
        "e^{-j 2\\pi k i / K}$$\n\n"
        "**输入**：第 1 行两个整数 $K$ 和 $H$；第 2 行 $K$ 个浮点数（一个周期的采样，按 $t$ 升序）。\n\n"
        "**输出**：$2H+1$ 行，第 $H+1+r$ 行是 $a_r$（$r$ 从 $-H$ 到 $H$）的「实部 虚部」（6 位小数）。"
        "判题按 $10^{-4}$ 容差比较。"
    ),
    "statement_en": (
        "Numerically compute the **continuous-time Fourier series** coefficients of a periodic signal "
        "(Lecture 7):\n\n"
        "$$x(t) = \\sum_{k=-\\infty}^{\\infty} a_k e^{j k \\omega_0 t}, \\qquad "
        "a_k = \\frac{1}{T} \\int_{0}^{T} x(t)\\, e^{-j k \\omega_0 t}\\, dt, \\quad \\omega_0 = \\frac{2\\pi}{T}$$\n\n"
        "The signal is sampled at $K$ uniform points $x_i = x(iT/K)$ over $[0, T)$. Approximate the "
        "integral with the **rectangle rule** (each sample represents a rectangle of width $T/K$):\n\n"
        "$$a_k \\approx \\frac{1}{K} \\sum_{i=0}^{K-1} x_i\\, e^{-j 2\\pi k i / K}$$\n\n"
        "**Input**: line 1 has two integers $K$ and $H$; line 2 has $K$ floats (one period of samples, "
        "in increasing $t$).\n\n"
        "**Output**: $2H+1$ lines; line $H+1+r$ holds $a_r$ (for $r$ from $-H$ to $H$) as \"real imag\" "
        "(6 decimals). Compared with a tolerance of $10^{-4}$."
    ),
    "skeleton": skel(PY_SKEL_HDR, "对每个 k 累加 K 个采样与复指数的乘积，再除以 K"),
    "ref_file": "fs-ct-coeffs.py",
    "cases_fn": fs_cases,
    "hints": [
        "Python 内置复数就够用：cmath.exp(-2j*pi*k*i/K)；把 a_k 写成复数累加。",
        "注意 k 可以是负数——复指数的周期性会自动处理，不需要特殊分支。",
        "自查：对 x(t)=cos(2πt/T) 的采样，a_±1 应等于 0.5；直流信号 a_0 = 平均值。",
    ],
    "knowledge": [{"label": "第 7 讲：连续时间傅里叶级数（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec07"}],
    "tags": ["傅里叶级数", "数值积分"],
}

FFT = {
    "pid": "fft-radix2",
    "title_zh": "第 5 题：Cooley-Tukey 基-2 FFT 与 IFFT",
    "title_en": "Task 5: Cooley-Tukey Radix-2 FFT and IFFT",
    "difficulty": "hard",
    "statement": (
        "从零实现**Cooley-Tukey 基-2 快速傅里叶变换**及其逆变换（第 9 讲末与第 10 讲；"
        "$N$ 保证是 2 的幂）：\n\n"
        "$$X[k] = \\sum_{n=0}^{N-1} x[n]\\, e^{-j 2\\pi nk/N}, \\qquad "
        "x[n] = \\frac{1}{N} \\sum_{k=0}^{N-1} X[k]\\, e^{j 2\\pi nk/N}$$\n\n"
        "要求用 $O(N \\log N)$ 的分治（蝶形）算法：按奇偶分组递归，或迭代位反转 + 蝶形；"
        "直接 $O(N^2)$ 按定义计算在本题的规模下会超时。\n\n"
        "**输入**：第 1 行两个整数 $N$ 和 $\\\\mathit{MODE}$（0 = DFT，1 = IDFT 含 $1/N$ 因子）；"
        "接下来 $N$ 行每行「实部 虚部」。\n\n"
        "**输出**：$N$ 行，每行「实部 虚部」（6 位小数）。判题按 $10^{-4}$ 容差比较。"
    ),
    "statement_en": (
        "Implement the **Cooley-Tukey radix-2 fast Fourier transform** and its inverse from scratch "
        "(end of Lecture 9 and Lecture 10; $N$ is guaranteed to be a power of two):\n\n"
        "$$X[k] = \\sum_{n=0}^{N-1} x[n]\\, e^{-j 2\\pi nk/N}, \\qquad "
        "x[n] = \\frac{1}{N} \\sum_{k=0}^{N-1} X[k]\\, e^{j 2\\pi nk/N}$$\n\n"
        "Use the $O(N \\log N)$ divide-and-conquer (butterfly) algorithm: split into even/odd parts "
        "recursively, or iterate with bit-reversal plus butterflies. The direct $O(N^2)$ definition "
        "will time out at this problem's sizes.\n\n"
        "**Input**: line 1 has two integers $N$ and $\\\\mathit{MODE}$ (0 = DFT, 1 = IDFT with the $1/N$ "
        "factor); then $N$ lines, each \"real imag\".\n\n"
        "**Output**: $N$ lines of \"real imag\" (6 decimals). Compared with a tolerance of $10^{-4}$."
    ),
    "skeleton": skel(PY_SKEL_HDR, "递归或迭代实现基-2 蝶形；MODE=1 时指数取正并除以 N"),
    "ref_file": "fft-radix2.py",
    "cases_fn": fft_cases,
    "hints": [
        "分治：X[k] = E[k] + W^k O[k]、X[k+N/2] = E[k] - W^k O[k]，其中 W = e^{-j2π/N}；奇偶子序列各长 N/2。",
        "迭代写法：先按二进制位反转重排，再按长度 2, 4, 8… 逐级做蝶形；旋转因子用复数乘法更新。",
        "逆变换只是把指数符号翻转、最后整体乘 1/N——不要重新写一套。",
    ],
    "knowledge": [{"label": "第 9 讲：傅里叶变换性质（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec09"},
                  {"label": "第 10 讲：离散时间傅里叶级数（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec10"}],
    "tags": ["FFT", "快速算法"],
    "time_ms": 4000,
}

DTFT = {
    "pid": "dtft-evaluate",
    "title_zh": "第 6 题：按定义求 DTFT",
    "title_en": "Task 6: Evaluating the DTFT by Definition",
    "difficulty": "easy",
    "statement": (
        "按定义在给定频率点上计算离散时间傅里叶变换（第 11 讲）：\n\n"
        "$$X(e^{j\\omega}) = \\sum_{n=0}^{N-1} x[n]\\, e^{-j\\omega n}$$\n\n"
        "注意 DTFT 关于 $\\omega$ 以 $2\\pi$ 为周期：$X(e^{j(\\omega + 2\\pi)}) = X(e^{j\\omega})$。\n\n"
        "**输入**：第 1 行一个整数 $N$；第 2 行 $N$ 个浮点数（$x[0..N-1]$）；第 3 行一个整数 $W$；"
        "第 4 行 $W$ 个浮点数（角频率 $\\omega$，弧度）。\n\n"
        "**输出**：$W$ 行，每行「实部 虚部」（6 位小数）。判题按 $10^{-4}$ 容差比较。"
    ),
    "statement_en": (
        "Evaluate the discrete-time Fourier transform at given frequencies by its definition "
        "(Lecture 11):\n\n"
        "$$X(e^{j\\omega}) = \\sum_{n=0}^{N-1} x[n]\\, e^{-j\\omega n}$$\n\n"
        "Remember the DTFT is periodic in $\\omega$ with period $2\\pi$: "
        "$X(e^{j(\\omega + 2\\pi)}) = X(e^{j\\omega})$.\n\n"
        "**Input**: line 1 is one integer $N$; line 2 has $N$ floats ($x[0..N-1]$); line 3 is one "
        "integer $W$; line 4 has $W$ floats (angular frequencies $\\omega$, in radians).\n\n"
        "**Output**: $W$ lines of \"real imag\" (6 decimals). Compared with a tolerance of $10^{-4}$."
    ),
    "skeleton": skel(PY_SKEL_HDR, "对每个频率累加 x[n] * exp(-1j*w*n)"),
    "ref_file": "dtft-evaluate.py",
    "cases_fn": dtft_cases,
    "hints": [
        "这就是一个复数求和：用 cmath.exp(-1j*w*n) 逐项累加。",
        "自查：w=0 时 X 是序列之和；w=π 时是交替加减和。",
        "输入的 ω 可以超出 [-π, π]，周期性使结果仍然唯一。", 
    ],
    "knowledge": [{"label": "第 11 讲：离散时间傅里叶变换（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec11"}],
    "tags": ["DTFT"],
}

ALIAS = {
    "pid": "alias-frequency",
    "title_zh": "第 7 题：采样混叠的表观频率",
    "title_en": "Task 7: Apparent Frequency under Aliasing",
    "difficulty": "easy",
    "statement": (
        "以采样率 $f_s$ 对连续时间信号采样时，频率为 $f$ 的正弦在采样序列里的**表观频率**"
        "被折叠进 $[0, f_s/2]$（第 16 讲采样定理与混叠）。计算方法：\n\n"
        "$$r = f \\bmod f_s \\quad (r \\in [0, f_s)), \\qquad f_a = \\begin{cases} r & r \\le f_s/2 \\\\ "
        "f_s - r & r > f_s/2 \\end{cases}$$\n\n"
        "**输入**：第 1 行一个浮点数 $f_s$；第 2 行一个整数 $M$；第 3 行 $M$ 个浮点数（各信号的频率，单位 Hz，可正可负）。\n\n"
        "**输出**：$M$ 行，每行一个表观频率（6 位小数）。判题按 $10^{-4}$ 容差比较。"
    ),
    "statement_en": (
        "When a continuous-time sinusoid of frequency $f$ is sampled at rate $f_s$, its **apparent "
        "frequency** in the sampled sequence folds into $[0, f_s/2]$ (Lecture 16, the sampling theorem "
        "and aliasing). Compute it as:\n\n"
        "$$r = f \\bmod f_s \\quad (r \\in [0, f_s)), \\qquad f_a = \\begin{cases} r & r \\le f_s/2 \\\\ "
        "f_s - r & r > f_s/2 \\end{cases}$$\n\n"
        "**Input**: line 1 is one float $f_s$; line 2 is one integer $M$; line 3 has $M$ floats "
        "(signal frequencies in Hz, possibly negative).\n\n"
        "**Output**: $M$ lines, each one apparent frequency (6 decimals). Compared with a tolerance "
        "of $10^{-4}$."
    ),
    "skeleton": skel(PY_SKEL_HDR, "先取模折进 [0, fs)，再按是否超过 fs/2 折返"),
    "ref_file": "alias-frequency.py",
    "cases_fn": alias_cases,
    "hints": [
        "Python 的 % 对负数也返回非负结果，f % fs 一步到位。",
        "r 恰好等于 fs/2 时折叠到哪边结果一样，按公式 r ≤ fs/2 取 r。",
        "第 16 讲的「表观频率」就是这个折叠：无论原频率多高，采样后都伪装成一个 ≤ fs/2 的低频。",
    ],
    "knowledge": [{"label": "第 16 讲：采样（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec16"}],
    "tags": ["采样定理", "混叠"],
}

FIR = {
    "pid": "fir-filter",
    "title_zh": "第 8 题：FIR 滤波器",
    "title_en": "Task 8: FIR Filter",
    "difficulty": "easy",
    "statement": (
        "实现一个因果 **FIR（有限冲激响应）滤波器**（第 12 讲滤波；单位样值响应就是系数组）：\n\n"
        "$$y[n] = \\sum_{k=0}^{B-1} b_k\\, x[n-k]$$\n\n"
        "$n < 0$ 时 $x[n] = 0$（因果、初始松弛）。滑动平均（系数全 $1/B$）是它的特例。\n\n"
        "**输入**：第 1 行一个整数 $B$；第 2 行 $B$ 个浮点数（$b_0, \\\\dots, b_{B-1}$）；"
        "第 3 行一个整数 $L$；第 4 行 $L$ 个浮点数（输入采样）。\n\n"
        "**输出**：一行 $L$ 个浮点数（6 位小数），为 $y[0..L-1]$。判题按 $10^{-4}$ 容差比较。"
    ),
    "statement_en": (
        "Implement a causal **FIR (finite impulse response) filter** (Lecture 12, filtering; the unit "
        "sample response is exactly the coefficient set):\n\n"
        "$$y[n] = \\sum_{k=0}^{B-1} b_k\\, x[n-k]$$\n\n"
        "with $x[n] = 0$ for $n < 0$ (causal, initially at rest). The moving average "
        "(all coefficients $1/B$) is a special case.\n\n"
        "**Input**: line 1 is one integer $B$; line 2 has $B$ floats ($b_0, \\\\dots, b_{B-1}$); line 3 is "
        "one integer $L$; line 4 has $L$ floats (the input samples).\n\n"
        "**Output**: one line of $L$ floats (6 decimals): $y[0..L-1]$. Compared with a tolerance of "
        "$10^{-4}$."
    ),
    "skeleton": skel(PY_SKEL_HDR, "对每个 n 累加 min(B, n+1) 项"),
    "ref_file": "fir-filter.py",
    "cases_fn": fir_cases,
    "hints": [
        "对每个 n，k 只能取到 min(B-1, n)：更早的 x 还不存在。",
        "滑动平均（b 全等）可以先算前缀和做 O(1) 滑窗；一般系数直接 O(L·B) 双重循环就够。",
        "FIR 就是与系数组的离散卷积——你已经会卷积，就会这个。",
    ],
    "knowledge": [{"label": "第 12 讲：滤波（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec12"}],
    "tags": ["FIR", "滤波器"],
}

LOWPASS = {
    "pid": "lowpass-ideal",
    "title_zh": "第 9 题：频域理想低通滤波",
    "title_en": "Task 9: Ideal Low-Pass Filtering in the Frequency Domain",
    "difficulty": "hard",
    "statement": (
        "用 DFT 在频域实现**理想低通滤波**（第 12 讲；频域滤波 = 变换、置零、反变换）：\n\n"
        "$$X[k] = \\sum_{n=0}^{N-1} x[n] e^{-j 2\\pi nk/N}, \\quad \\hat{X}[k] = "
        "\\begin{cases} X[k] & |k|_N \\le C \\\\ 0 & \\text{否则} \\end{cases}, \\quad "
        "y = \\mathrm{IDFT}(\\hat{X})$$\n\n"
        "其中 $|k|_N$ 表示把下标 $k$（$0 \\le k < N$）折算成 $[-N/2, N/2]$ 内的频率单元"
        "（$k \\le N/2$ 时就是 $k$，否则是 $k - N$）。$N$ 保证是 2 的幂。\n\n"
        "**输入**：第 1 行两个整数 $N$ 和 $C$；第 2 行 $N$ 个浮点数（实信号采样）。\n\n"
        "**输出**：一行 $N$ 个浮点数（6 位小数），为 $y[0..N-1]$ 的实部。判题按 $10^{-4}$ 容差比较。"
    ),
    "statement_en": (
        "Implement **ideal low-pass filtering** in the frequency domain using the DFT (Lecture 12; "
        "frequency-domain filtering = transform, zero out, inverse transform):\n\n"
        "$$X[k] = \\sum_{n=0}^{N-1} x[n] e^{-j 2\\pi nk/N}, \\quad \\hat{X}[k] = "
        "\\begin{cases} X[k] & |k|_N \\le C \\\\ 0 & \\text{otherwise} \\end{cases}, \\quad "
        "y = \\mathrm{IDFT}(\\hat{X})$$\n\n"
        "Here $|k|_N$ maps the index $k$ ($0 \\le k < N$) to a frequency bin in $[-N/2, N/2]$ "
        "($k$ itself when $k \\le N/2$, and $k - N$ otherwise). $N$ is guaranteed to be a power of two.\n\n"
        "**Input**: line 1 has two integers $N$ and $C$; line 2 has $N$ floats (real signal samples).\n\n"
        "**Output**: one line of $N$ floats (6 decimals): the real parts of $y[0..N-1]$. Compared "
        "with a tolerance of $10^{-4}$."
    ),
    "skeleton": skel(PY_SKEL_HDR, "DFT -> 按 |k|_N > C 置零 -> IDFT 取实部；用你写的 FFT 加速"),
    "ref_file": "lowpass-ideal.py",
    "cases_fn": lowpass_cases,
    "hints": [
        "三步：正变换、把高频单元置零（k 满足 C < k < N-C 之外的保留）、逆变换。",
        "直接用第 5 题的 FFT/IFFT 即可；C=0 时只保留直流，输出是常数序列（等于均值）。",
        "置零是对称的（k 与 N-k 一起处理），否则滤波后会出现复数残差。",
    ],
    "knowledge": [{"label": "第 12 讲：滤波（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec12"}],
    "tags": ["理想低通", "频域滤波"],
    "time_ms": 4000,
}

POLE_ZERO = {
    "pid": "pole-zero-roc",
    "title_zh": "第 10 题：二阶离散系统的极点与稳定性",
    "title_en": "Task 10: Poles and Stability of a Second-Order Discrete System",
    "difficulty": "medium",
    "statement": (
        "分析二阶离散系统的**极点与稳定性**（第 22 讲 Z 变换）：\n\n"
        "$$H(z) = \\frac{b_0 + b_1 z^{-1}}{1 + a_1 z^{-1} + a_2 z^{-2}}$$\n\n"
        "极点是 $z^2 + a_1 z + a_2 = 0$ 的根（用求根公式，判别式可能为负）。"
        "因果 LTI 系统稳定当且仅当全部极点都在单位圆内（模严格小于 1）。\n\n"
        "**输入**：一行 4 个数 $b_0\\\\ b_1\\\\ a_1\\\\ a_2$。\n\n"
        "**输出**：前两行是两个极点「实部 虚部 模」（6 位小数，按实部升序、实部相同按虚部升序），"
        "第三行 `STABLE` 或 `UNSTABLE`。判题按 $10^{-4}$ 容差比较数值。"
    ),
    "statement_en": (
        "Analyze the **poles and stability** of a second-order discrete system (Lecture 22, the "
        "z-transform):\n\n"
        "$$H(z) = \\frac{b_0 + b_1 z^{-1}}{1 + a_1 z^{-1} + a_2 z^{-2}}$$\n\n"
        "The poles are the roots of $z^2 + a_1 z + a_2 = 0$ (use the quadratic formula; the "
        "discriminant may be negative). A causal LTI system is stable if and only if all poles lie "
        "strictly inside the unit circle (magnitude less than 1).\n\n"
        "**Input**: one line of 4 numbers $b_0\\\\ b_1\\\\ a_1\\\\ a_2$.\n\n"
        "**Output**: the first two lines are the poles as \"real imag magnitude\" (6 decimals, sorted "
        "by real part then imaginary part); the third line is `STABLE` or `UNSTABLE`. Numbers are "
        "compared with a tolerance of $10^{-4}$."
    ),
    "skeleton": skel(PY_SKEL_HDR, "求根公式算两个根，再逐个判模长"),
    "ref_file": "pole-zero-roc.py",
    "cases_fn": pole_cases,
    "hints": [
        "判别式 = a1² - 4a2：非负时两实根，负时一对共轭复根（实部 -a1/2、虚部 ±sqrt(-D)/2）。",
        "复数模用 abs(z)（Python 复数内置）；输出排序记得先实部后虚部。",
        "第 22 讲的结论：极点在单位圆内 ↔ 因果系统稳定；实系数系统若有复极点必共轭成对。",
    ],
    "knowledge": [{"label": "第 22 讲：Z 变换（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec22"}],
    "tags": ["Z 变换", "稳定性", "极点"],
}

BILINEAR = {
    "pid": "bilinear-transform",
    "title_zh": "第 11 题：双线性变换设计数字滤波器",
    "title_en": "Task 11: Digital Filter Design via the Bilinear Transform",
    "difficulty": "medium",
    "statement": (
        "用**双线性变换**把模拟低通原型映射成数字滤波器（第 23–24 讲）：对\n\n"
        "$$H(s) = \\frac{b_0}{s^2 + a_1 s + a_0}$$\n\n"
        "代入 $s = \\dfrac{2}{T} \\cdot \\dfrac{1 - z^{-1}}{1 + z^{-1}}$（记 $c = 2/T$），"
        "分子分母同乘 $(1 + z^{-1})^2$ 展开后得到 $H(z) = \\dfrac{n_0 + n_1 z^{-1} + n_2 z^{-2}}"
        "{d_0 + d_1 z^{-1} + d_2 z^{-2}}$，其中：\n\n"
        "$$n_0 = b_0, \\quad n_1 = 2 b_0, \\quad n_2 = b_0$$\n"
        "$$d_0 = c^2 + a_1 c + a_0, \\quad d_1 = -2c^2 + 2a_0, \\quad d_2 = c^2 - a_1 c + a_0$$\n\n"
        "**输入**：一行 4 个数 $b_0\\\\ a_1\\\\ a_0\\\\ T$（$T$ 为采样周期）。\n\n"
        "**输出**：两行，第 1 行 $d_0\\\\ d_1\\\\ d_2$，第 2 行 $n_0\\\\ n_1\\\\ n_2$（6 位小数）。"
        "判题按 $10^{-4}$ 容差比较。"
    ),
    "statement_en": (
        "Map an analog low-pass prototype to a digital filter with the **bilinear transform** "
        "(Lectures 23–24). For\n\n"
        "$$H(s) = \\frac{b_0}{s^2 + a_1 s + a_0}$$\n\n"
        "substitute $s = \\dfrac{2}{T} \\cdot \\dfrac{1 - z^{-1}}{1 + z^{-1}}$ (write $c = 2/T$) and "
        "multiply numerator and denominator by $(1 + z^{-1})^2$. The result "
        "$H(z) = \\dfrac{n_0 + n_1 z^{-1} + n_2 z^{-2}}{d_0 + d_1 z^{-1} + d_2 z^{-2}}$ has:\n\n"
        "$$n_0 = b_0, \\quad n_1 = 2 b_0, \\quad n_2 = b_0$$\n"
        "$$d_0 = c^2 + a_1 c + a_0, \\quad d_1 = -2c^2 + 2a_0, \\quad d_2 = c^2 - a_1 c + a_0$$\n\n"
        "**Input**: one line of 4 numbers $b_0\\\\ a_1\\\\ a_0\\\\ T$ ($T$ is the sampling period).\n\n"
        "**Output**: two lines — first $d_0\\\\ d_1\\\\ d_2$, then $n_0\\\\ n_1\\\\ n_2$ (6 decimals). "
        "Compared with a tolerance of $10^{-4}$."
    ),
    "skeleton": skel(PY_SKEL_HDR, "按公式算 c=2/T 与六个系数"),
    "ref_file": "bilinear-transform.py",
    "cases_fn": bilinear_cases,
    "hints": [
        "先算 c = 2/T，再按题面公式逐个算 d0、d1、d2；分子与 b0 成 1:2:1（(1+z⁻¹)² 展开）。",
        "想清楚来源：分母 = (c(1-z⁻¹))² + a1·c(1-z⁻¹)(1+z⁻¹) + a0(1+z⁻¹)²，同次幂合并即得。",
        "T 很小时 c 很大，数值不会溢出但注意除法精度；用 float 即可。",
    ],
    "knowledge": [{"label": "第 23 讲：连续时间滤波器到离散时间滤波器的映射（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec23"}],
    "tags": ["双线性变换", "滤波器设计"],
}

SECOND_ORDER = {
    "pid": "second-order-metrics",
    "title_zh": "第 12 题：连续时间二阶系统的标准参数",
    "title_en": "Task 12: Standard Parameters of a Continuous-Time Second-Order System",
    "difficulty": "easy",
    "statement": (
        "把二阶系统写成标准形式并求参数（第 21 讲）：\n\n"
        "$$H(s) = \\frac{B}{s^2 + A_1 s + A_0} = \\frac{\\omega_n^2}{s^2 + 2\\zeta\\omega_n s + \\omega_n^2}$$\n\n"
        "由 $\\omega_n = \\sqrt{A_0}$、$\\zeta = A_1 / (2\\sqrt{A_0})$、$Q = 1/(2\\zeta)$，"
        "再求极点（$s^2 + A_1 s + A_0 = 0$）。\n\n"
        "**输入**：一行 3 个数 $B\\\\ A_1\\\\ A_0$。\n\n"
        "**输出**：第 1 行 $\\omega_n\\\\ \\\\zeta\\\\ Q$（6 位小数；$\\zeta = 0$ 时 $Q$ 按 `inf` 输出）；"
        "接下来两行是两个极点「实部 虚部」（6 位小数，按实部升序、实部相同按虚部升序）。"
        "判题按 $10^{-4}$ 容差比较。"
    ),
    "statement_en": (
        "Put a second-order system into standard form and extract its parameters (Lecture 21):\n\n"
        "$$H(s) = \\frac{B}{s^2 + A_1 s + A_0} = \\frac{\\omega_n^2}{s^2 + 2\\zeta\\omega_n s + \\omega_n^2}$$\n\n"
        "with $\\omega_n = \\sqrt{A_0}$, $\\zeta = A_1 / (2\\sqrt{A_0})$, $Q = 1/(2\\zeta)$; also find "
        "the poles (roots of $s^2 + A_1 s + A_0 = 0$).\n\n"
        "**Input**: one line of 3 numbers $B\\\\ A_1\\\\ A_0$.\n\n"
        "**Output**: line 1 is $\\omega_n\\\\ \\\\zeta\\\\ Q$ (6 decimals; if $\\zeta = 0$, print $Q$ as "
        "`inf`); the next two lines are the poles as \"real imag\" (6 decimals, sorted by real part "
        "then imaginary part). Compared with a tolerance of $10^{-4}$."
    ),
    "skeleton": skel(PY_SKEL_HDR, "算 wn、zeta、Q 与两个极点"),
    "ref_file": "second-order-metrics.py",
    "cases_fn": second_order_cases,
    "hints": [
        "wn = sqrt(A0)；zeta = A1/(2*wn)；Q = 1/(2*zeta)。",
        "极点：判别式 A1²-4A0 为负时实部 -A1/2、虚部 ±sqrt(4A0-A1²)/2。",
        "第 21 讲的图景：zeta<1 欠阻尼（共轭复极点）、=1 临界阻尼、>1 过阻尼（两实极点）。",
    ],
    "knowledge": [{"label": "第 21 讲：连续时间二阶系统（讲义）", "href": "/courses/signals-and-systems-avo/learn/lec21"}],
    "tags": ["二阶系统", "阻尼", "极点"],
}


PACKS = [
    {
        "id": "hw1-convolution",
        "title": "作业 1：卷积与 LTI 系统（第 4–6 讲）",
        "item": "hw1-convolution",
        "repoDir": "hw/hw1",
        "intro": (
            "对应第 4–6 讲（卷积、LTI 系统的性质、微分与差分方程）：三道题覆盖离散线性卷积、"
            "循环卷积和差分方程的递归求解。全部用 Python 3 标准库完成（判题沙箱没有 numpy），"
            "浮点输出统一 6 位小数、按 $10^{-4}$ 容差判题。\n\n"
            "官方课程（MIT RES.6-007，Alan V. Oppenheim）的配套习题在[OCW 作业页]"
            "(https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/pages/assignments/)，"
            "建议先做站内编程题、再挑官方习题纸笔练习。"
        ),
        "problems": [CONV_SUM, CONV_CIRCULAR, LCCDE],
    },
    {
        "id": "hw2-fourier",
        "title": "作业 2：傅里叶分析（第 7–11 讲）",
        "item": "hw2-fourier",
        "repoDir": "hw/hw2",
        "intro": (
            "对应第 7–11 讲（连续时间傅里叶级数与变换、离散时间傅里叶级数与变换）："
            "傅里叶级数系数的数值计算、Cooley-Tukey 基-2 FFT/IFFT 从零实现、按定义求 DTFT。"
            "FFT 题要求 $O(N\\\\log N)$ 分治实现，按定义的 $O(N^2)$ 会超时。"
        ),
        "problems": [FS_COEFFS, FFT, DTFT],
    },
    {
        "id": "hw3-sampling-filtering",
        "title": "作业 3：采样与滤波（第 12、16–19 讲）",
        "item": "hw3-sampling-filtering",
        "repoDir": "hw/hw3",
        "intro": (
            "对应第 12、16–19 讲（滤波、采样定理、插值、连续信号的离散处理）：采样混叠的表观频率、"
            "FIR 滤波、频域理想低通。理想低通一题建议复用作业 2 的 FFT。"
        ),
        "problems": [ALIAS, FIR, LOWPASS],
    },
    {
        "id": "hw4-transform-domain",
        "title": "作业 4：变换域分析（第 20–24 讲）",
        "item": "hw4-transform-domain",
        "repoDir": "hw/hw4",
        "intro": (
            "对应第 20–24 讲（拉普拉斯变换、连续时间二阶系统、Z 变换、连续到离散的滤波器映射、"
            "巴特沃斯滤波器）：二阶系统的极点与稳定性、双线性变换的系数映射、二阶系统标准参数。"
        ),
        "problems": [POLE_ZERO, BILINEAR, SECOND_ORDER],
    },
]
