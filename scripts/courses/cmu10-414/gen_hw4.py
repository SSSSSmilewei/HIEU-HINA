#!/usr/bin/env python3
"""HW4：卷积与内核（官方 HW4 的站内改编：C++ 分块矩阵乘 + im2col 卷积）。"""

import os
import random

from gen_assignments import bi, cases_io, write_package, require_ref, SKELETON_PY, SKELETON_CPP

INTRO = bi([
    ("对应官方作业 HW4（卷积、RNN、注意力与残差网络）与第 11–14 讲的硬件实现部分。站内抽两个内核题："
     "**分块矩阵乘法**（C++，第 11 讲的 cache/tiling 内容）与 **im2col 卷积**（C++/Python 双语言，"
     "第 14 讲的实现路线）。整数输入、逐字节判题——内核正确性容不得浮点模糊。",
     "Corresponds to official homework HW4 (convolutions, RNNs, attention and residual networks) and the "
     "hardware-implementation part of Lectures 11-14. Two kernel tasks are extracted: **blocked matrix "
     "multiplication** (C++; the cache/tiling material of Lecture 11) and **im2col convolution** (C++/Python; "
     "the implementation route of Lecture 14). Inputs are integers and outputs are compared byte-for-byte — "
     "kernel correctness tolerates no floating-point fuzziness."),
])


def blocked_matmul_statements():
    paras = [
        ("## 题目：C++ 分块矩阵乘法", "## Problem: Blocked Matrix Multiplication in C++"),
        ("实现 $C = A \\times B$（$A$ 是 $N \\times M$，$B$ 是 $M \\times K$），**用分块（tiling）的写法**："
         "以三重「块循环」组织计算，内层把 $A$ 的块、$B$ 的块装进小数组后逐元素累加。"
         "分块是第 11 讲的核心优化——本题按正确性判题，但请按讲义的分块结构写。",
         "Implement $C = A \\times B$ ($A$ is $N \\times M$, $B$ is $M \\times K$), **in blocked (tiled) form**: "
         "organize the computation as triple block loops and stage the $A$-block and $B$-block into small "
         "arrays for the innermost accumulation. Tiling is the core optimization of Lecture 11 — this task is "
         "graded on correctness, but please follow the lecture's blocked structure."),
        ("为什么不直接三重循环逐元素算？朴素写法对 $C$ 的每次乘加都要重新读写 $A$、$B$ 的元素，"
         "访存量是 $\\Theta(NMK)$；按块装进缓存后，一个块内的数据被复用块长次，"
         "访存量降到 $\\Theta(NMK/\\sqrt{S})$（$S$ 为能装进缓存的元素数）——讲义有完整推导。",
         "Why not a plain triple loop? The naive form reloads elements of $A$ and $B$ for every multiply-add "
         "into $C$, giving $\\Theta(NMK)$ memory traffic; after staging blocks into the cache, each staged "
         "element is reused across the block, dropping traffic to $\\Theta(NMK/\\sqrt{S})$ ($S$ = elements "
         "that fit in cache) — the lecture contains the full derivation."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行三个整数 `N M K`（$1 \\le N, M, K \\le 120$）。接下来 $N$ 行每行 $M$ 个整数是 $A$（值在 "
         "$[-9, 9]$）；再 $M$ 行每行 $K$ 个整数是 $B$。",
         "Line 1 holds three integers `N M K` ($1 \\le N, M, K \\le 120$). The next $N$ lines hold $A$ ($M$ "
         "integers per row, values in $[-9, 9]$); then $M$ lines hold $B$ ($K$ integers per row)."),
        ("## 输出格式", "## Output Format"),
        ("输出 $N$ 行每行 $K$ 个整数：$C = AB$（行主序）。结果可能超出 32 位时用 64 位累加。",
         "Output $N$ rows of $K$ integers: $C = AB$ (row-major). Use 64-bit accumulators if the result may "
         "exceed 32 bits."),
        ("## 样例", "## Example"),
        ("```text\n输入\n2 2 2\n1 2\n3 4\n5 6\n7 8\n输出\n19 22\n43 50\n```\n"
         "（$C_{00} = 1\\cdot5 + 2\\cdot7 = 19$。）",
         "```text\nInput\n2 2 2\n1 2\n3 4\n5 6\n7 8\nOutput\n19 22\n43 50\n```\n"
         "($C_{00} = 1\\cdot5 + 2\\cdot7 = 19$.)"),
        ("## 说明", "## Note"),
        ("本题只开 **C++**：官方 HW3/HW4 的内核就是 C++/CUDA 写的，站内保持同一口味；"
         "时限对朴素 C++ 实现也很宽，分数上看的是正确性，写法上练的是分块结构。",
         "Only **C++** is accepted: official HW3/HW4 kernels are written in C++/CUDA, and the on-site version "
         "keeps the same flavor; the time limit is generous even for naive C++, so correctness is what is "
         "graded and the blocked structure is what you practice."),
    ]
    return bi(paras)


def im2col_statements():
    paras = [
        ("## 题目：im2col 卷积", "## Problem: im2col Convolution"),
        ("实现第 14 讲的 **im2col** 路线：把卷积展开成矩阵。单通道整数图像 $H \\times W$、"
         "卷积核 $K \\times K$、步幅 $S$、填充 $P$（填充处读 0）。"
         "输出行数 $R = \\lfloor (H + 2P - K)/S \\rfloor + 1$，列数 $K^2$。",
         "Implement the **im2col** route of Lecture 14: unfold a convolution into a matrix. Single-channel "
         "integer image $H \\times W$, kernel $K \\times K$, stride $S$, padding $P$ (padding reads as 0). "
         "The output has $R = \\lfloor (H + 2P - K)/S \\rfloor + 1$ rows and $K^2$ columns."),
        ("**第 1 部分**：im2col 矩阵——第 $r = i \\cdot R + j$ 行是输出位置 $(i, j)$ 的感受野"
         "（按行展开：先核内第 0 行的 $K$ 个数，再第 1 行……）。"
         "**第 2 部分**：把 im2col 矩阵乘上按同样顺序展平的卷积核，得到 $R \\times R$ 的卷积结果。",
         "**Part 1**: the im2col matrix — row $r = i \\cdot R + j$ is the receptive field of output position "
         "$(i, j)$ (unrolled row-major: the $K$ numbers of kernel row 0 first, then row 1, and so on). "
         "**Part 2**: multiply the im2col matrix by the kernel flattened in the same order to obtain the "
         "$R \\times R$ convolution result."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行五个整数 `H W K S P`（$1 \\le H, W \\le 12$，$1 \\le K \\le 4$，$1 \\le S \\le 2$，$0 \\le P \\le 2$，"
         "保证 $R \\ge 1$）。接下来 $H$ 行每行 $W$ 个整数是图像；再 $K$ 行每行 $K$ 个整数是卷积核。值都在 $[-9, 9]$。",
         "Line 1 holds five integers `H W K S P` ($1 \\le H, W \\le 12$, $1 \\le K \\le 4$, $1 \\le S \\le 2$, "
         "$0 \\le P \\le 2$; $R \\ge 1$ is guaranteed). The next $H$ lines hold the image ($W$ integers per "
         "row); then $K$ lines hold the kernel ($K$ integers per row). All values are in $[-9, 9]$."),
        ("## 输出格式", "## Output Format"),
        ("先 $R^2$ 行：im2col 矩阵（第 $iR+j$ 行是输出位置 $(i,j)$ 的感受野展平，每行 $K^2$ 个数）；"
         "再 $R$ 行：卷积结果（每行 $R$ 个数）。共 $R^2+R$ 行。",
         "First $R^2$ lines: the im2col matrix (line $iR+j$ is the flattened receptive field of output "
         "position $(i,j)$, $K^2$ numbers per row); then $R$ lines: the convolution result ($R$ numbers per "
         "row). $R^2+R$ lines in total."),
        ("## 样例", "## Example"),
        ("```text\n输入\n4 4 2 1 0\n1 2 3 4\n5 6 7 8\n9 10 11 12\n13 14 15 16\n1 2\n3 4\n"
         "输出\n1 2 5 6\n2 3 6 7\n3 4 7 8\n5 6 9 10\n6 7 10 11\n7 8 11 12\n9 10 13 14\n10 11 14 15\n"
         "11 12 15 16\n44 54 64\n84 94 104\n124 134 144\n```\n"
         "（左上角感受野 $[1,2;5,6]$ 展平成 `1 2 5 6`；点积 $1\\cdot1+2\\cdot2+5\\cdot3+6\\cdot4=44$。）",
         "```text\nInput\n4 4 2 1 0\n1 2 3 4\n5 6 7 8\n9 10 11 12\n13 14 15 16\n1 2\n3 4\n"
         "Output\n1 2 5 6\n2 3 6 7\n3 4 7 8\n5 6 9 10\n6 7 10 11\n7 8 11 12\n9 10 13 14\n10 11 14 15\n"
         "11 12 15 16\n44 54 64\n84 94 104\n124 134 144\n```\n"
         "(The top-left receptive field $[1,2;5,6]$ flattens to `1 2 5 6`; its dot product is "
         "$1\\cdot1+2\\cdot2+5\\cdot3+6\\cdot4=44$.)"),
        ("## 说明", "## Note"),
        ("**C++ 与 Python 都可提交**：小图上两者都来得及；想练 C++ 内核就用 C++ 写（也是官方 HW4 的口味）。",
         "Both **C++ and Python** are accepted: with these small images either fits comfortably; write it in "
         "C++ if you want kernel practice (the flavor of official HW4)."),
    ]
    return bi(paras)


def gen_matmul_case(rng, n, m, k):
    lines = [f"{n} {m} {k}"]
    for _ in range(n):
        lines.append(" ".join(str(rng.randrange(-9, 10)) for _ in range(m)))
    for _ in range(m):
        lines.append(" ".join(str(rng.randrange(-9, 10)) for _ in range(k)))
    return "\n".join(lines) + "\n"


def gen_im2col_case(rng):
    H, W = rng.randrange(3, 13), rng.randrange(3, 13)
    K = rng.randrange(1, 5)
    S = rng.randrange(1, 3)
    P = rng.randrange(0, 3)
    if (H + 2 * P - K) // S + 1 < 1:
        P = 0
        K = min(K, min(H, W))
    lines = [f"{H} {W} {K} {S} {P}"]
    for _ in range(H):
        lines.append(" ".join(str(rng.randrange(-9, 10)) for _ in range(W)))
    for _ in range(K):
        lines.append(" ".join(str(rng.randrange(-9, 10)) for _ in range(K)))
    return "\n".join(lines) + "\n"


def gen_hw4():
    stmt_zh, stmt_en = blocked_matmul_statements()
    probs = []

    pub = ["2 2 2\n1 2\n3 4\n5 6\n7 8\n"]
    hid = [gen_matmul_case(random.Random(91), 40, 40, 40),
           gen_matmul_case(random.Random(92), 90, 90, 90),
           gen_matmul_case(random.Random(93), 120, 100, 120),
           gen_matmul_case(random.Random(94), 1, 1, 1)]
    probs.append({
        "id": "blocked-matmul", "title": "第 1 题：C++ 分块矩阵乘法",
        "titleEn": "Task 1: Blocked Matrix Multiplication in C++",
        "kind": "function", "languages": ["cpp"], "difficulty": "medium",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["blocked-matmul.cpp"],
        "focus": {"file": "blocked-matmul.cpp"},
        "spec": cases_io(pub, hid, time_ms=3000),
        "_skeleton": SKELETON_CPP,
        "hints": [
            "块循环三层：for i0,j0,l0 按块推进；块内两重循环枚举 (i,l)，最内层一行 C[i][j0..] 顺序累加——对缓存最友好。",
            "块大小取 32 左右（三层块恰好装进 L1/L2）；越界块记得用 min 截断。",
            "累加用 long long（120×120×81 ≈ 1.2e6 的和会超 int）；输出行末没有多余空格也没关系，判题忽略行尾空白。",
        ],
        "knowledge": [
            {"label": "硬件加速：缓存与分块（讲义）", "href": "/courses/cmu10-414/learn/l09-hardware"},
        ],
        "tags": ["矩阵乘法", "分块", "缓存"],
    })
    require_ref("blocked-matmul.cpp")

    stmt_zh, stmt_en = im2col_statements()
    pub = ["4 4 2 1 0\n1 2 3 4\n5 6 7 8\n9 10 11 12\n13 14 15 16\n1 2\n3 4\n"]
    hid = [gen_im2col_case(random.Random(95)),
           gen_im2col_case(random.Random(96)),
           gen_im2col_case(random.Random(97)),
           gen_im2col_case(random.Random(98))]
    probs.append({
        "id": "im2col-conv", "title": "第 2 题：im2col 卷积",
        "titleEn": "Task 2: im2col Convolution",
        "kind": "function", "languages": ["python", "cpp"], "difficulty": "medium",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["im2col-conv.py", "im2col-conv.cpp"],
        "focus": {"file": "im2col-conv.py"},
        "spec": cases_io(pub, hid, time_ms=3000),
        "_skeleton": SKELETON_PY,
        "hints": [
            "行号 r = i*R + j；patch 按「核内行优先」展开：for di, for dj，位置 (i*S-P+di, j*S-P+dj)，越界读 0。",
            "卷积值 = patch 与展平核（同样 di、dj 顺序）的点积。",
            "注意行主序输出 im2col 矩阵的每一行恰好 K*K 个数；填充 P>0 时 R 会比无填充时大。",
        ],
        "knowledge": [
            {"label": "卷积网络与实现（讲义）", "href": "/courses/cmu10-414/learn/l08-convnets"},
        ],
        "tags": ["im2col", "卷积", "内核"],
    })
    require_ref("im2col-conv.py")
    require_ref("im2col-conv.cpp")

    intro_zh, intro_en = INTRO
    write_package("hw4-kernels", "作业 4：卷积与矩阵乘内核",
                  "Homework 4: Convolution and Matmul Kernels",
                  "hw4-kernels", intro_zh, intro_en, probs)
    # write_package 只写 p["editable"][0] 的骨架；补写 im2col 的 C++ 骨架
    from gen_assignments import COURSE_DIR
    with open(os.path.join(COURSE_DIR, "hw4-kernels/files/im2col-conv.cpp"), "w") as f:
        f.write(SKELETON_CPP)
