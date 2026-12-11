#!/usr/bin/env python3
"""HW3：NDArray 底层布局（官方 HW3 的站内改编：strides / 索引 / 广播）。"""

import os
import random

from gen_assignments import bi, cases_io, write_package, require_ref, SKELETON_PY

INTRO = bi([
    ("对应官方作业 HW3（NDArray 库、CPU/CUDA 后端与高效算子）的布局部分与第 11–13 讲的存储层级内容。"
     "两道整数题考 Needle NDArray 的底层语义：多维索引怎么经 strides 映射到线性偏移、"
     "转置/重排视图为什么不复制数据、广播怎么用 0 步长「免费」扩维。这是读懂 `compact`、"
     "`make_broadcast` 等官方函数的前提。",
     "Corresponds to the layout part of official homework HW3 (the NDArray library, CPU/CUDA backends and "
     "efficient operators) and the memory-hierarchy material of Lectures 11-13. Two integer tasks test the "
     "underlying semantics of Needle's NDArray: how multi-dimensional indices map through strides to linear "
     "offsets, why transpose/permute views copy no data, and how broadcasting expands dimensions \"for free\" "
     "with zero strides — the prerequisite for reading official functions like `compact` and "
     "`make_broadcast`."),
])


def strided_view_statements():
    paras = [
        ("## 题目：Strides、转置与广播的布局引擎", "## Problem: The Layout Engine — Strides, Permute and Broadcast"),
        ("给定一个张量视图（形状 `shape`、步长 `strides`、起始偏移 `offset`、扁平数据 `data`），回答三类布局问题。"
         "元素 $(i_0, …, i_{k-1})$ 的线性位置是 $\\mathrm{offset} + \\sum_j i_j \\cdot \\mathrm{strides}_j$。",
         "Given a tensor view (shape `shape`, strides `strides`, starting offset `offset`, flat data `data`), "
         "answer three kinds of layout questions. The linear location of element $(i_0, …, i_{k-1})$ is "
         "$\\mathrm{offset} + \\sum_j i_j \\cdot \\mathrm{strides}_j$."),
        ("**第 1 类（元素寻址）**：$K$ 组下标，每组输出「线性偏移 数据值」两个数。"
         "**第 2 类（重排视图）**：给一个置换 $p$（新第 $j$ 轴取原第 $p_j$ 轴），"
         "输出重排视图的形状与步长（$\\mathrm{shape}'_j = \\mathrm{shape}_{p_j}$，"
         "$\\mathrm{strides}'_j = \\mathrm{strides}_{p_j}$——转置不搬数据，只换这两个数组）。"
         "**第 3 类（广播）**：给另一个张量的形状 $S_2$，输出广播后的形状"
         "（右对齐逐轴取 $\\max$），以及两个张量在该广播视图下的步长："
         "某轴上一侧大小为 1 而广播后更大，则该侧步长为 0；对不存在的轴（右侧对齐后缺的），步长 0、大小按 1；"
         "另一张量自身的步长按紧凑行主序计算（从右往左以 1 起累乘）。",
         "**Kind 1 (element addressing)**: for each of $K$ index tuples output two numbers, the linear offset "
         "and the data value. **Kind 2 (permuted view)**: given a permutation $p$ (new axis $j$ takes old axis "
         "$p_j$), output the permuted view's shape and strides ($\\mathrm{shape}'_j = \\mathrm{shape}_{p_j}$, "
         "$\\mathrm{strides}'_j = \\mathrm{strides}_{p_j}$ — a transpose moves no data, it only swaps these two "
         "arrays). **Kind 3 (broadcast)**: given the shape $S_2$ of another tensor, output the broadcast shape "
         "(right-aligned, axis-wise $\\max$) and both tensors' strides in that broadcast view: a side with size "
         "1 on an axis that broadcasts larger gets stride 0 on that axis; axes missing after right-alignment get "
         "size 1 and stride 0."),
        ("## 输入格式", "## Input Format"),
        ("第 1 行整数 $k$（维数，$1 \\le k \\le 4$）。第 2 行 $k$ 个整数是 shape；第 3 行 $k$ 个整数是 strides；"
         "第 4 行一个整数是 offset。第 5 行两个整数 $M$ 和 $K$（数据长度、寻址次数）；第 6 行 $M$ 个整数是 data。"
         "接下来 $K$ 行每行 $k$ 个整数是一组下标。然后一行 $k$ 个整数是置换 $p$。"
         "最后一行：整数 $n_2$ 与 $n_2$ 个整数（另一个张量的形状 $S_2$）。保证寻址下标在 shape 范围内、"
         "所有线性位置落在 data 范围内。",
         "Line 1 holds one integer $k$ (the number of dimensions, $1 \\le k \\le 4$). Line 2 holds $k$ integers "
         "(shape); line 3 holds $k$ integers (strides); line 4 holds one integer (offset). Line 5 holds two "
         "integers $M$ and $K$ (data length and number of addressing queries); line 6 holds $M$ integers (data). "
         "The next $K$ lines hold one index tuple each ($k$ integers). Then one line holds $k$ integers — the "
         "permutation $p$. The last line holds one integer $n_2$ followed by $n_2$ integers — the other "
         "tensor's shape $S_2$. Index tuples stay within the shape; every linear location stays within the "
         "data."),
        ("## 输出格式", "## Output Format"),
        ("前 $K$ 行：每行「线性偏移 数据值」。然后 2 行：重排视图的形状、重排视图的步长。"
         "最后 3 行：广播形状、本张量的广播步长、另一张量的广播步长。数之间空格分隔。",
         "The first $K$ lines: \"linear offset data value\" per query. Then 2 lines: the permuted view's shape "
         "and its strides. Finally 3 lines: the broadcast shape, this tensor's broadcast strides, and the other "
         "tensor's broadcast strides. Numbers are space-separated."),
        ("## 样例", "## Example"),
        ("```text\n输入\n3\n2 3 4\n12 4 1\n2\n28 3\n1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28\n"
         "0 0 0\n1 2 3\n1 0 0\n2 0 1\n2\n3 4\n输出\n2 3\n25 26\n14 15\n4 2 3\n1 12 4\n2 3 4\n12 4 1\n0 4 1\n```\n"
         "解释：下标 $(1,2,3)$ → $2+12+8+3=25$，取 data[25]=26；重排列 $(2,0,1)$ 把 shape 变成 $(4,2,3)$；"
         "广播对象形状 $(3,4)$ 右对齐后是 $(—,3,4)$，缺的轴步长 0。",
         "```text\nInput\n3\n2 3 4\n12 4 1\n2\n28 3\n1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28\n"
         "0 0 0\n1 2 3\n1 0 0\n2 0 1\n2\n3 4\nOutput\n2 3\n25 26\n14 15\n4 2 3\n1 12 4\n2 3 4\n12 4 1\n0 4 1\n```\n"
         "Explanation: index $(1,2,3)$ maps to $2+12+8+3=25$, i.e. data[25]=26; the permutation $(2,0,1)$ "
         "changes the shape to $(4,2,3)$; the broadcast partner's shape $(3,4)$ right-aligns to $(—,3,4)$ with "
         "stride 0 on the missing axis."),
    ]
    return bi(paras)


def broadcast_add_statements():
    paras = [
        ("## 题目：广播加法的视图引擎", "## Problem: The Broadcasting Add Engine"),
        ("实现带广播的逐元素加法 $C = A + B$：两个输入张量各带自己的 shape 与 strides（不保证紧凑、"
         "不保证同形，但保证可广播），输出广播形状与**紧凑（行主序）**排布的结果。",
         "Implement the broadcasting elementwise add $C = A + B$: each input tensor carries its own shape and "
         "strides (not necessarily compact, not necessarily the same shape, but guaranteed broadcastable); "
         "output the broadcast shape and the result in **compact (row-major)** layout."),
        ("做法（与 Needle `Compact` + `make_broadcast` 一致）：先求广播形状（右对齐逐轴取 max，"
         "大小为 1 的轴步长置 0），再按行主序遍历广播形状的每个下标，"
         "按各自的步长分别定位 $A$、$B$ 的元素并相加。",
         "Procedure (the same as Needle's `Compact` + `make_broadcast`): compute the broadcast shape "
         "(right-aligned axis-wise max; size-1 axes get stride 0), then walk every index of the broadcast "
         "shape in row-major order, locate the $A$ and $B$ elements through their own strides and add them."),
        ("## 输入格式", "## Input Format"),
        ("两个张量依次给出。每个张量：第 1 行整数 $n$（维数）与 $M$（数据长度）；第 2 行 $n$ 个整数 shape；"
         "第 3 行 $n$ 个整数 strides；第 4 行一个整数 offset；第 5 行 $M$ 个整数 data。"
         "（第一个张量在前。）两张量保证可广播。",
         "The two tensors are given one after the other. Each tensor: line 1 holds two integers $n$ "
         "(dimensions) and $M$ (data length); line 2 holds $n$ integers (shape); line 3 holds $n$ integers "
         "(strides); line 4 holds one integer (offset); line 5 holds $M$ integers (data). The first tensor "
         "comes first. The two shapes are guaranteed broadcastable."),
        ("## 输出格式", "## Output Format"),
        ("第 1 行：广播形状。第 2 行：结果的紧凑扁平数据（按行主序，空格分隔）。",
         "Line 1: the broadcast shape. Line 2: the compact flat data of the result (row-major, space-separated)."),
        ("## 样例", "## Example"),
        ("```text\n输入\n2 6\n2 3\n3 1\n0\n1 2 3 4 5 6\n1 3\n3\n1\n0\n10 20 30\n"
         "输出\n2 3\n11 22 33 14 25 36\n```\n"
         "解释：$B$ 形状 $(3,)$ 广播成 $(2,3)$（缺失轴与大小为 1 的轴步长为 0）；"
         "$C_{ij} = A_{ij} + B_j$。",
         "```text\nInput\n2 6\n2 3\n3 1\n0\n1 2 3 4 5 6\n1 3\n3\n1\n0\n10 20 30\n"
         "Output\n2 3\n11 22 33 14 25 36\n```\n"
         "Explanation: $B$ with shape $(3,)$ broadcasts to $(2,3)$ (missing axes and size-1 axes get stride "
         "0); $C_{ij} = A_{ij} + B_j$."),
    ]
    return bi(paras)


def gen_strided_case(rng, k, m):
    shape = [rng.randrange(1, 5) for _ in range(k)]
    # 紧凑 strides（行主序）加一个随机重排，保证所有位置落在 data 内
    strides = [1] * k
    acc = 1
    for j in range(k - 1, -1, -1):
        strides[j] = acc
        acc *= shape[j]
    perm = list(range(k))
    rng.shuffle(perm)
    offset = rng.randrange(0, 4)
    need = offset + sum((d - 1) * s for d, s in zip(shape, strides)) + 1
    M = need + rng.randrange(0, 6)
    data = [rng.randrange(-50, 50) for _ in range(M)]
    K = rng.randrange(2, 6)
    idxs = []
    for _ in range(K):
        idxs.append([rng.randrange(d) for d in shape])
    n2 = rng.randrange(1, k + 1)
    s2 = []
    for j in range(n2):
        # 与右对齐轴兼容：要么 1 要么等于对齐后的维
        aligned = shape[k - n2 + j] if j >= k - n2 else 1
        s2.append(rng.choice([1, aligned]) if j >= k - n2 else 1)
    lines = [str(k), " ".join(map(str, shape)), " ".join(map(str, strides)), str(offset),
             f"{M} {K}", " ".join(map(str, data))]
    for idx in idxs:
        lines.append(" ".join(map(str, idx)))
    lines.append(" ".join(map(str, perm)))  # 随机置换
    lines.append(f"{n2} " + " ".join(map(str, s2)))
    return "\n".join(lines) + "\n"


def gen_bcast_case(rng):
    # A：二维（可能非紧凑）；B：一维或二维可广播
    d1 = [rng.randrange(1, 5), rng.randrange(1, 5)]
    t1 = [d1[1], 1]  # 紧凑
    if rng.random() < 0.5:
        t1 = [d1[1] * 2, 2]  # 转置式非紧凑（stride 2），需要更大的 data
    need = (d1[0] - 1) * t1[0] + (d1[1] - 1) * t1[1] + 1
    data1 = [rng.randrange(-30, 30) for _ in range(need)]
    if rng.random() < 0.6:
        n2 = 1
        s2 = [d1[1] if rng.random() < 0.7 else 1]
    else:
        n2 = 2
        s2 = [rng.choice([1, d1[0]]), rng.choice([1, d1[1]])]
    t2 = [1] * n2
    acc = 1
    for j in range(n2 - 1, -1, -1):
        t2[j] = acc
        acc *= s2[j]
    data2 = [rng.randrange(-30, 30) for _ in range(acc)]
    lines = [f"2 {len(data1)}", " ".join(map(str, d1)), " ".join(map(str, t1)), "0",
             " ".join(map(str, data1))]
    lines.append(f"{n2} {len(data2)}")
    lines.append(" ".join(map(str, s2)))
    lines.append(" ".join(map(str, t2)))
    lines.append("0")
    lines.append(" ".join(map(str, data2)))
    return "\n".join(lines) + "\n"


def gen_hw3():
    stmt_zh, stmt_en = strided_view_statements()
    probs = []

    pub = ["3\n2 3 4\n12 4 1\n2\n28 3\n1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28\n"
           "0 0 0\n1 2 3\n1 0 0\n2 0 1\n2\n3 4\n"]
    hid = [gen_strided_case(random.Random(71), 3, 0),
           gen_strided_case(random.Random(72), 2, 0),
           gen_strided_case(random.Random(73), 4, 0),
           gen_strided_case(random.Random(74), 4, 0),
           gen_strided_case(random.Random(75), 1, 0)]
    probs.append({
        "id": "strided-view", "title": "第 1 题：Strides、转置与广播的布局引擎",
        "titleEn": "Task 1: The Layout Engine — Strides, Permute and Broadcast",
        "kind": "function", "languages": ["python"], "difficulty": "medium",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["strided-view.py"],
        "focus": {"file": "strided-view.py"},
        "spec": cases_io(pub, hid),
        "_skeleton": SKELETON_PY,
        "hints": [
            "寻址就是 offset + Σ idx_j·strides_j；data[pos] 直接取值。",
            "重排视图不搬数据：新 shape/strides 就是按 p 重排旧的两个数组。",
            "广播右对齐：两两取 max；大小为 1（或缺轴）的那一侧步长写 0。B 的紧凑步长按行主序从右往左累乘算出。",
        ],
        "knowledge": [
            {"label": "硬件加速与 NDArray 布局（讲义）", "href": "/courses/cmu10-414/learn/l09-hardware"},
        ],
        "tags": ["strides", "广播", "NDArray"],
    })
    require_ref("strided-view.py")

    stmt_zh, stmt_en = broadcast_add_statements()
    pub = ["2 6\n2 3\n3 1\n0\n1 2 3 4 5 6\n1 3\n3\n1\n0\n10 20 30\n"]
    hid = [gen_bcast_case(random.Random(81)),
           gen_bcast_case(random.Random(82)),
           gen_bcast_case(random.Random(83)),
           gen_bcast_case(random.Random(84))]
    probs.append({
        "id": "broadcast-add", "title": "第 2 题：广播加法的视图引擎",
        "titleEn": "Task 2: The Broadcasting Add Engine",
        "kind": "function", "languages": ["python"], "difficulty": "medium",
        "statement": stmt_zh, "statementEn": stmt_en,
        "editable": ["broadcast-add.py"],
        "focus": {"file": "broadcast-add.py"},
        "spec": cases_io(pub, hid),
        "_skeleton": SKELETON_PY,
        "hints": [
            "先把两张量都「升维」到广播维数：左补 1；广播 shape 逐轴取 max。",
            "广播步长：自己那轴大小是 1 → 0，否则原步长；输出要按行主序紧凑排。",
            "用 itertools.product 按字典序枚举广播下标就是行主序；每个下标分别用各自的步长定位两张量的元素。",
        ],
        "knowledge": [
            {"label": "硬件加速与 NDArray 布局（讲义）", "href": "/courses/cmu10-414/learn/l09-hardware"},
        ],
        "tags": ["广播", "紧凑布局", "NDArray"],
    })
    require_ref("broadcast-add.py")

    intro_zh, intro_en = INTRO
    write_package("hw3-ndarray", "作业 3：NDArray 底层布局（Strides 与广播）",
                  "Homework 3: NDArray Layout (Strides and Broadcasting)",
                  "hw3-ndarray", intro_zh, intro_en, probs)
