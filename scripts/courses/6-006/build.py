"""MIT 6.006 Introduction to Algorithms（6-006，2020 春 OCW 版）课程包构建脚本。

数据来源（官方开源，全部可核对）：
- 讲义：官方 Lecture Notes PDF（MIT OCW 6.006 Spring 2020，© MIT，CC BY-NC-SA 4.0）。
  英文页 <id>.en.md 由 pdftotext 文本经编辑性排版转换生成（内容未改写，公式转 KaTeX），
  转换由人工批次完成并抽查；中文 .md 由 translate.py（EN→ZH 便宜模型管线）生成，
  本脚本只校验存在、不覆盖任何 .en.md / .md。
- 视频：双源——B 站中英字幕全集（BV1fu41127MN，32 分 P 逐讲对齐）+ 官方 YouTube 录像
  （ocw-full/video_galleries/lecture-videos/data.json 里的官方 video id，32 个全部核对）。
- 作业：官方 9 套 Problem Set（含模板代码 zip、官方 tests.py、解答 PDF）改编成 5 份站内
  OJ 作业包（见 scripts/courses/6-006/gen_assignments.py），参考解只放 .staging/6-006-refs/。
- 练手题改编自官方 Quiz 1—3 / Final / Problem Session 材料与讲义要点（origin: official）。

用法（仓库根目录）：
    python3 scripts/courses/6-006/build.py            # 重建 course.json（校验 .en.md 齐全）
    python3 scripts/courses/6-006/build.py --check    # 只对账不写文件

缓存：.staging/course-cache/6-006/（fetch.py 可重跑刷新；官方整课 zip 已解压）。
"""

import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/6-006")
OCW = "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/"

BILI = "https://www.bilibili.com/video/BV1fu41127MN/?p="
YT = "https://youtu.be/"

# ---------------------------------------------------------------- 讲座条目表
# (item_id, 讲次, 中文标题, 英文标题, B站分P, YouTube id, 讲义PDF文件名, 学时)
# PDF 文件名即 OCW 官方地址的文件部分（hash_MIT6_006S20_lecN.pdf），挂到条目 links。

LECTURES = [
    ("lec01", 1, "第 1 讲：算法与计算", "Algorithms and Computation", 1, "ZA-tUyM_y7s",
     "477c78e0af2df61fa205bcc6cb613ceb_MIT6_006S20_lec1.pdf", 2),
    ("lec02", 2, "第 2 讲：数据结构与动态数组", "Data Structures and Dynamic Arrays", 2, "CHhwJjR0mZA",
     "79a07dc1cb47d76dae2ffedc701e3d2b_MIT6_006S20_lec2.pdf", 2),
    ("lec03", 3, "第 3 讲：集合与排序", "Sets and Sorting", 4, "oS9aPzUNG-s",
     "6d1ae5278d02bbecb5c4428928b24194_MIT6_006S20_lec3.pdf", 2),
    ("lec04", 4, "第 4 讲：哈希", "Hashing", 5, "Nu8YGneFCWE",
     "ce9e94705b914598ce78a00a70a1f734_MIT6_006S20_lec4.pdf", 2),
    ("lec05", 5, "第 5 讲：线性排序（计数排序、基数排序）", "Linear Sorting (Counting Sort, Radix Sort)", 7, "yndgIDO0zQQ",
     "78a3c3444de1ff837f81e52991c24a86_MIT6_006S20_lec5.pdf", 2),
    ("lec06", 6, "第 6 讲：二叉树（一）", "Binary Trees, Part 1", 9, "76dhtgZt38A",
     "376714cc85c6c784d90eec9c575ec027_MIT6_006S20_lec6.pdf", 2),
    ("lec07", 7, "第 7 讲：二叉树（二）：AVL 树", "Binary Trees, Part 2: AVL", 10, "U1JYwHcFfso",
     "a2c80596cf4a2b5fbc854afdd2f23dcb_MIT6_006S20_lec7.pdf", 3),
    ("lec08", 8, "第 8 讲：二叉堆", "Binary Heaps", 12, "Xnpo1atN-Iw",
     "40d4851e550507ca14dc778b9b2266cc_MIT6_006S20_lec8.pdf", 2),
    ("lec09", 9, "第 9 讲：广度优先搜索", "Breadth-First Search", 13, "oFVYVzlvk9c",
     "196a95604877d326c6586e60477b59d4_MIT6_006S20_lec9.pdf", 2),
    ("lec10", 10, "第 10 讲：深度优先搜索", "Depth-First Search", 15, "IBfWDYSffUU",
     "f3e349e0eb3288592289d2c81e0c4f4d_MIT6_006S20_lec10.pdf", 2),
    ("lec11", 11, "第 11 讲：加权最短路", "Weighted Shortest Paths", 16, "5cF5Bgv59Sc",
     "aa57a9785adf925bc85c1920f53755a0_MIT6_006S20_lec11.pdf", 2),
    ("lec12", 12, "第 12 讲：Bellman-Ford 算法", "Bellman-Ford", 18, "f9cVS_URPc0",
     "2430d7903a5529451d80c17f89a41fe8_MIT6_006S20_lec12.pdf", 2),
    ("lec13", 13, "第 13 讲：Dijkstra 算法", "Dijkstra", 20, "NSHizBK9JD8",
     "d819e7f4568aced8d5b59e03db6c7b67_MIT6_006S20_lec13.pdf", 2),
    ("lec14", 14, "第 14 讲：全源最短路与 Johnson 算法", "All-Pairs Shortest Paths and Johnson's Algorithm", 22, "EmSmaW-ud6A",
     "7d7d5c35490f41b7b037cafbda7019ad_MIT6_006S20_lec14.pdf", 2),
    ("lec15", 15, "第 15 讲：动态规划（一）：SRTBOT、斐波那契、DAG、保龄球",
     "Dynamic Programming, Part 1: SRTBOT, Fibonacci, DAGs, Bowling", 24, "r4-cftqTcdI",
     "9eb3e9a51a7b5b60b0f67c2277f8b0ee_MIT6_006S20_lec15.pdf", 3),
    ("lec16", 16, "第 16 讲：动态规划（二）：LCS、LIS、硬币",
     "Dynamic Programming, Part 2: LCS, LIS, Coins", 25, "KLBCUx1is2c",
     "28461a74f81101874a13d9679a40584d_MIT6_006S20_lec16.pdf", 3),
    ("lec17", 17, "第 17 讲：动态规划（三）：APSP、括号、钢琴",
     "Dynamic Programming, Part 3: APSP, Parenthesization, Piano", 27, "TDo3r5M1LNo",
     "665523227a175e9e9ce26ea8d3e5b51c_MIT6_006S20_lec17.pdf", 3),
    ("lec18", 18, "第 18 讲：动态规划（四）：钢条、子集和、伪多项式",
     "Dynamic Programming, Part 4: Rods, Subset Sum, Pseudopolynomial", 28, "i9OAOk0CUQE",
     "f62798df9d8020e1c92130bd76a26f20_MIT6_006S20_lec18.pdf", 3),
    ("lec19", 19, "第 19 讲：计算复杂度", "Computational Complexity", 29, "JbafQJx1CIA",
     "fda666a4db1dc65b3d71be08115502bd_MIT6_006S20_lec19.pdf", 2),
    ("lec20", 20, "第 20 讲：课程复习", "Course Review", 31, "2NMtS1ecb3o",
     "aa4f264093faf990054cc4820553bb46_MIT6_006S20_lec20.pdf", 1),
    ("lec21", 21, "第 21 讲：算法的下一步", "Algorithms—Next Steps", 32, "4nXw-f6NJ9s",
     None, 1),
]

# 作业条目（OJ 作业包，见 gen_assignments.py）：(item_id, module, 标题, 学时, 官方 PSet 资源链接, 习题课视频(B站P, YT id))
PS_PDF = {
    "ps0": ("60f0a029ab154553cad51b54cc25605b_MIT6_006S20_ps0-questions.pdf",
            "cfc7d2d5bc3b9f4df35b5bdc7aa49284_MIT6_006S20_ps0-solutions.pdf",
            "a100caad66c721bdbec9365c4a9d51e3_MIT6_006S20_ps0-template.zip"),
    "ps1": ("dc56bd1995baf20cfcdd3fbabdd2dbc9_MIT6_006S20_ps1-questions.pdf",
            "10e4e3444c1bde4c662a47a8f14dadd3_MIT6_006S20_ps1-solutions.pdf",
            "97dc64778477b4f9522a77fa7df13ac6_MIT6_006S20_ps1-template.zip"),
    "ps2": ("70d9c6b212c6dfce6723259ffb429521_MIT6_006S20_ps2-questions.pdf",
            "b06b8a8baf9b15f98947e75bae55b8bf_MIT6_006S20_ps2-solutions.pdf",
            "50f2e779676fcca76901549a9d37a1ea_MIT6_006S20_ps2-template.zip"),
    "ps3": ("03a34fcf3012a242ffcae5534e9fa511_MIT6_006S20_ps3-questions.pdf",
            "9aede1539e086a709a75d604a89f08b6_MIT6_006S20_ps3-solutions.pdf",
            "cbac55d8c2eccf892a6bde90e785393a_MIT6_006S20_ps3-template.zip"),
    "ps4": ("bff0aaeeb571a77083f10fd8e31f71d4_MIT6_006S20_ps4-questions.pdf",
            "0462839ce975fea99f6a7b8adc8e1477_MIT6_006S20_ps4-solutions.pdf",
            "f17f5875e08b3c968496d54e79b229c3_MIT6_006S20_ps4-template.zip"),
    "ps5": ("8c155b28c87cc1fe3f506de2036bdf1b_MIT6_006S20_ps5_questions.pdf",
            "23d4cf5421c77bb55b3735f7e8f70dfe_MIT6_006S20_ps5_solutions.pdf",
            "205af4c0fa89edb14def915ecd59a382_MIT6_006S20_ps5-template.zip"),
    "ps6": ("0cb5c705752261af9da744c22925a136_MIT6_006S20_ps6_questions.pdf",
            "9073af3b8151002c5f63d06dc7ac961e_MIT6_006S20_ps6_solutions.pdf",
            "347724142015b7f29d89ef586ef85654_MIT6_006S20_ps6-template.zip"),
    "ps7": ("3dff7a1ecbc241e9b91b48e69a1588d4_MIT6_006S20_ps7_questions.pdf",
            "ed996e1569867432dc1fbdeae53e309f_MIT6_006S20_ps7_solutions.pdf",
            "d011a036b639af69793a3611d424163d_MIT6_006S20_ps7-template.zip"),
}

HOMEWORKS = [
    ("hw01", "unit-1", "作业 1：序列与链表（官方 Problem Set 0 + 1）", 4,
     ["ps0", "ps1"], [(3, "IPSaG9RRc-k")]),
    ("hw02", "unit-1", "作业 2：区间调度与字符串匹配（官方 Problem Set 2 + 3）", 4,
     ["ps2", "ps3"], [(6, "KlQiwkhLBg0"), (8, "g0bXSXuLVb0")]),
    ("hw03", "unit-1", "作业 3：AVL 树与增广（官方 Problem Set 4）", 5,
     ["ps4"], [(11, "MAyraVVY64")]),
    ("hw04", "unit-2", "作业 4：最短路实战（官方 Problem Set 5 + 6）", 5,
     ["ps5", "ps6"], [(17, "ZLdooNwP7Pw"), (19, None)]),
    ("hw05", "unit-3", "作业 5：SRTBOT 动态规划（官方 Problem Set 7）", 5,
     ["ps7"], [(21, "Md9QOXomxFs")]),
]

UNIT_TITLES = {
    "start": "开始之前",
    "unit-1": "第一单元：算法基础与数据结构",
    "unit-2": "第二单元：图算法",
    "unit-3": "第三单元：动态规划",
    "unit-4": "第四单元：复杂度与收尾",
    "final": "结课考核",
}
UNIT_OF = {f"lec{n:02d}": ("unit-1" if n <= 8 else "unit-2" if n <= 14 else "unit-3" if n <= 18 else "unit-4") for n in range(1, 22)}

# ---------------------------------------------------------------- 练手题（改编自官方讲义要点、Problem Session 与 Quiz 材料或自编复习题）
PRACTICE = {
    "lec01": [
        {"id": "q-model-input", "type": "choice", "origin": "official",
         "title": "计算模型与字长",
         "prompt": "6.006 的机器字长模型（$w = \\Theta(\\log n)$）里，为什么认为一次整数运算是 $O(1)$ 的？",
         "options": ["因为 CPU 就是这么快", "因为 $n$ 能装进一个字，操作 $n$ 大小整数的电路是常数规模的",
                     "因为整数运算不需要访问内存", "因为 $w$ 通常等于 64"],
         "answer": 1,
         "explain": "机器字长按问题规模自适应（$w=\\Theta(\\log n)$，指针要能指到 $n$ 个对象），于是「常数时间整数运算」在这个模型里自洽（第 1 讲）。"},
        {"id": "q-alg-vs-prob", "type": "choice", "origin": "review",
         "title": "算法与问题的关系",
         "prompt": "「问题」和「算法」在这门课的定义分别是什么？",
         "options": ["问题是输入到输出的二元关系；算法是把每个输入映射到一个输出的过程（解决问题 = 对每个输入都给出正确输出）",
                     "问题和算法是一回事", "问题是程序，算法是代码", "算法只处理小输入"],
         "answer": 0,
         "explain": "problem 是二值关系（输入→正确输出的集合），algorithm 是输入→单个输出的映射；算法「solves」问题当且仅当它对每个输入都输出一个正确答案（第 1 讲）。"},
    ],
    "lec02": [
        {"id": "q-darray-amortize", "type": "text", "origin": "official",
         "title": "动态数组的摊还分析",
         "prompt": "动态数组按需倍增容量后，从空开始连续 append $n$ 个元素的总代价是 $O(?)$。（写 $n$ 的渐近量，如 `n` 或 `2n`）",
         "answer": ["n", "O(n)", "Θ(n)"],
         "explain": "倍增让总拷贝代价是几何级数 $1+2+4+\\dots+n=O(n)$，摊还每次 append $O(1)$（第 2 讲）。"},
        {"id": "q-seq-insert", "type": "choice", "origin": "review",
         "title": "序列接口的代价",
         "prompt": "数组实现的序列：尾部插入、开头插入的代价分别是？",
         "options": ["都是 $O(1)$", "尾部 $O(1)$ 摊还、开头 $O(n)$（要把后面全部后移）", "尾部 $O(n)$、开头 $O(1)$", "都是 $O(\\log n)$"],
         "answer": 1,
         "explain": "这就是第 2 讲引出链表与各种序列实现的动机：不同实现在不同操作上各有优劣。"},
    ],
    "lec03": [
        {"id": "q-merge-sort", "type": "text", "origin": "official",
         "title": "归并排序的递推",
         "prompt": "归并排序的运行时间递推 $T(n) = 2T(n/2) + \\Theta(n)$ 解出的 $T(n) = \\Theta(?)$。（写如 `n log n`）",
         "answer": ["n log n", "nlogn", "n*logn", "O(n log n)"],
         "explain": "递归树每层总共 $\\Theta(n)$、共 $\\Theta(\\log n)$ 层，$T(n)=\\Theta(n\\log n)$（第 3 讲）。"},
        {"id": "q-permutation-sort", "type": "choice", "origin": "review",
         "title": "排序下界的思路",
         "prompt": "为什么基于比较的排序有 $\\Omega(n\\log n)$ 下界？",
         "options": ["因为 CPU 只会比较两个数", "比较排序对应决策树：$n!$ 种排列至少要有 $n!$ 片叶子，树高 $\\ge \\log_2 n! = \\Omega(n\\log n)$",
                     "因为内存是线性的", "因为归并排序已经最优，别的不会更快"],
         "answer": 1,
         "explain": "决策树论证：$n!\\le 2^h \\Rightarrow h\\ge\\log(n!)\\in\\Omega(n\\log n)$（第 3 讲，也预告了第 5 讲绕开比较的线性排序）。"},
    ],
    "lec04": [
        {"id": "q-hash-chaining", "type": "text", "origin": "official",
         "title": "链地址法的期望",
         "prompt": "简单均匀哈希下，链地址法（chaining）单次查找的期望时间是 $O(?)$（$n$ 个键、$m$ 个槽，写 `1` 或 `n/m` 或 `n`）",
         "answer": ["1", "n/m", "α", "alpha"],
         "explain": "期望链长 $\\alpha=n/m$；若 $m=\\Theta(n)$ 则 $\\alpha=O(1)$，期望 $O(1)$（第 4 讲）。"},
        {"id": "q-hash-lower", "type": "choice", "origin": "review",
         "title": "哈希的下界",
         "prompt": "基于比较的集合操作有 $\\Omega(\\log n)$ 下界，哈希怎么做到期望 $O(1)$ 的？",
         "options": ["哈希其实不满足那个下界：它靠哈希函数的随机性绕开「比较」这个前提，代价是最坏情况退化",
                     "哈希也是 $\\log n$，教材写错了", "哈希用了更快的 CPU 指令", "哈希不存数据"],
         "answer": 0,
         "explain": "下界只约束「比较」模型；哈希把键映射到槽位，用随机化换期望性能（最坏仍可能 $\\Theta(n)$）（第 4 讲）。"},
    ],
    "lec05": [
        {"id": "q-counting-key", "type": "choice", "origin": "official",
         "title": "计数排序的前提",
         "prompt": "计数排序能在 $O(n+k)$ 内排序的关键前提是什么？",
         "options": ["键是不大的整数（$\\le k$，可当数组下标用）", "数据必须随机", "必须递归实现", "键必须是字符串"],
         "answer": 0,
         "explain": "键空间小时直接数每个键出现次数再前缀和回填，绕开比较下界（第 5 讲）。"},
        {"id": "q-radix-order", "type": "text", "origin": "official",
         "title": "基数排序的数字顺序",
         "prompt": "基数排序对 $d$ 位、每位基数 $k$ 的整数排序，应从**哪一位**开始按稳定排序排？（「最低」或「最高」）",
         "answer": ["最低", "最低位", "最右", "LSD", "最低有效位"],
         "explain": "从最低位到最高位（LSD），每轮用稳定排序；$T=\\Theta(d(n+k))$，$d$ 为常数时线性（第 5 讲）。"},
    ],
    "lec06": [
        {"id": "q-bst-height", "type": "text", "origin": "official",
         "title": "退化 BST",
         "prompt": "按**递增顺序**把 $n$ 个互异键逐个插入一棵空二叉搜索树，得到的高度是多少？（用 $n$ 表示，渐近记号，如 `n`）",
         "answer": ["n", "Θ(n)", "O(n)", "n-1"],
         "explain": "每个新节点都成右孩子，树退化成链，高度 $n-1$——这是第 7 讲 AVL 要解决的问题（第 6 讲）。"},
        {"id": "q-bst-ops", "type": "choice", "origin": "review",
         "title": "BST 操作的代价",
         "prompt": "高度 $h$ 的二叉搜索树上 find / insert / delete / find_next 的最坏时间都是？",
         "options": ["$O(1)$", "$O(h)$（沿一条根到叶的路径）", "$O(\\log n)$ 永远成立", "$O(n\\log n)$"],
         "answer": 1,
         "explain": "每个操作沿树下行一条路径，代价 $O(h)$；$h$ 最坏 $n-1$、平衡时 $\\Theta(\\log n)$（第 6 讲）。"},
    ],
    "lec07": [
        {"id": "q-avl-property", "type": "text", "origin": "official",
         "title": "AVL 平衡条件",
         "prompt": "AVL 树要求每个节点的左右子树高度差的绝对值不超过多少？（一个数字）",
         "answer": ["1", "一", "≤1"],
         "explain": "「AVL 属性」：$|\\mathrm{skew}(x)|\\le 1$；破坏就沿路径旋转修复。由此高度 $h=O(\\log n)$（第 7 讲）。"},
        {"id": "q-avl-rotations", "type": "choice", "origin": "official",
         "title": "旋转的复杂度",
         "prompt": "AVL 插入后重新平衡，一次插入最多做多少次旋转？删除呢？",
         "options": ["插入 O(1) 次（最多两次旋转），删除最坏 $O(\\log n)$ 次", "都是 $O(\\log n)$ 次", "都是 1 次", "删除不需要旋转"],
         "answer": 0,
         "explain": "插入只在第一个失衡祖先处做单旋/双旋一次修复；删除可能一路上每处都要旋（第 7 讲）。"},
    ],
    "lec08": [
        {"id": "q-heap-insert", "type": "choice", "origin": "official",
         "title": "二叉堆的操作",
         "prompt": "二叉堆（优先队列）的 insert / delete_min / build_heap 复杂度分别是？",
         "options": ["$O(\\log n)$ / $O(\\log n)$ / $O(n)$（自底向下的 heapify 是线性的）", "都是 $O(\\log n)$",
                     "$O(1)$ / $O(n)$ / $O(n\\log n)$", "$O(n)$ / $O(1)$ / $O(n)$"],
         "answer": 0,
         "explain": "insert/delete_min 沿一条路径交换 $O(\\log n)$；build_heap 用「从最后一个父节点往前 sift-down」，级数和 $O(n)$（第 8 讲）。"},
        {"id": "q-heap-array", "type": "text", "origin": "official",
         "title": "堆的数组表示",
         "prompt": "数组表示的二叉堆里，下标 $i$ 的左孩子、右孩子的下标分别是什么？（写如 `2i`, `2i+1`，逗号分隔，假设从 1 开始编号）",
         "answer": ["2i, 2i+1", "2i,2i+1", "2i 2i+1"],
         "explain": "左孩子 $2i$、右孩子 $2i+1$（从 1 编号），父节点 $\\lfloor i/2 \\rfloor$——完全二叉树天然嵌进数组（第 8 讲）。"},
    ],
    "lec09": [
        {"id": "q-bfs-vertex", "type": "text", "origin": "official",
         "title": "BFS 与最短路",
         "prompt": "无权图上 BFS 得到的生成树满足：每个节点到源点的**路径长**是什么？（两个字：最短）",
         "answer": ["最短", "最短路径", "shortest"],
         "explain": "BFS 按层扩展，第一次到达 $v$ 时走的就是最短边数——线性的 $O(V+E)$（第 9 讲）。"},
        {"id": "q-bfs-queue", "type": "choice", "origin": "review",
         "title": "BFS 的数据结构",
         "prompt": "BFS 用什么数据结构管理「已发现未处理」的边界？",
         "options": ["栈", "队列（先进先出，保证按层扩展）", "优先队列", "哈希表"],
         "answer": 1,
         "explain": "FIFO 队列保证先处理离源近的节点，这正是「广度」的含义；换成栈就变成 DFS（第 9 讲）。"},
    ],
    "lec10": [
        {"id": "q-dfs-edge", "type": "choice", "origin": "official",
         "title": "DFS 的边分类",
         "prompt": "无向图的 DFS 里，非树边一定是？",
         "options": ["前向边或交叉边", "回边（连到祖先）——因为无向图的任何非树边都连到 DFS 树上的祖先", "只能是交叉边", "不存在非树边"],
         "answer": 1,
         "explain": "无向图中非树边 $=(u,v)$ 一定有一端是另一端的 DFS 祖先（前向/交叉边只出现在有向图）；据此能线性判环、拓扑排序（第 10 讲）。"},
        {"id": "q-topo-dfs", "type": "text", "origin": "official",
         "title": "拓扑排序",
         "prompt": "用 DFS 做拓扑排序：按什么顺序输出节点就能得到拓扑序？（「完成时间」相关的顺序，如「递减」或「升序」）",
         "answer": ["完成时间递减", "递减", "完成时间从大到小", "按finish time降序"],
         "explain": "完成时刻（post-visit）递减序即拓扑序；有环时存在回边，排序失败即判环（第 10 讲）。"},
    ],
    "lec11": [
        {"id": "q-relax", "type": "text", "origin": "official",
         "title": "松弛操作",
         "prompt": "加权最短路的核心操作：若 $\\delta(u)+w(u,v) < \\delta(v)$ 则更新 $\\delta(v)$。这个操作叫什么？（两个字）",
         "answer": ["松弛", "relax", "relaxation"],
         "explain": "relax（松弛）沿边把上界收紧；后面 Bellman-Ford、Dijkstra 都是在用不同策略穷尽所有松弛（第 11 讲）。"},
        {"id": "q-general-dijkstra", "type": "choice", "origin": "official",
         "title": "负权边为什么麻烦",
         "prompt": "Dijkstra 为什么要求边权非负？",
         "options": ["没有理由，只是习惯", "Dijkstra 依赖「已确定节点的距离不会再变小」；负权边会让后处理的节点回头缩短前面已定距离，破坏正确性",
                     "负数无法比较", "负权图没有最短路"],
         "answer": 1,
         "explain": "贪心的安全论证建立在非负权上；负权边要改用 Bellman-Ford（第 11—12 讲，Quiz 2 也考过这个坑）。"},
    ],
}

PRACTICE.update({
    "lec12": [
        {"id": "q-bf-rounds", "type": "text", "origin": "official",
         "title": "Bellman-Ford 的轮数",
         "prompt": "Bellman-Ford 最多松弛全部边多少轮就能收敛？（用 $|V|$ 表示，如 `V-1`）",
         "answer": ["V-1", "|V|-1", "n-1", "v-1"],
         "explain": "最短路最多 $|V|-1$ 条边，每轮至少把最短路边数多「推进一层」；$|V|$ 轮还在变短即有负环，返回 None（第 12 讲）。"},
        {"id": "q-bf-detect", "type": "choice", "origin": "official",
         "title": "负环检测",
         "prompt": "Bellman-Ford 怎么判断图里存在从源点可达的负环？",
         "options": ["跑 $|V|$ 轮后还能松弛成功", "看边数是否超过 $|E|$", "看有没有环", "无法判断"],
         "answer": 0,
         "explain": "$|V|-1$ 轮后仍有边可松弛 ⟺ 存在可达负环（此时最短路无定义，算法应报告）（第 12 讲）。"},
    ],
    "lec13": [
        {"id": "q-dijkstra-heap", "type": "text", "origin": "official",
         "title": "Dijkstra 的实现",
         "prompt": "Dijkstra 用什么数据结构每次取出「当前距离最小的未定点」？（中文：优先队列 / 最小堆，任写一个）",
         "answer": ["优先队列", "最小堆", "priority queue", "堆", "binary heap"],
         "explain": "最小堆（优先队列）每次 extract-min $O(\\log n)$，总 $O((V+E)\\log V)$（第 13 讲；作业 4 的 solve_tilt 就用它）。"},
        {"id": "q-dijkstra-greedy", "type": "choice", "origin": "review",
         "title": "Dijkstra 的贪心性质",
         "prompt": "Dijkstra 取出堆顶 $u$ 时，为什么 $\\delta(u)$ 已经是最终答案？",
         "options": ["因为堆总是对的", "因为所有边权非负：任何绕道（经堆里其他点再到 $u$）都不会更短", "因为图是连通的", "因为先到的边少"],
         "answer": 1,
         "explain": "非负权 ⟹ 堆中候选都只能给出 ≥ 当前 $\\delta(u)$ 的路径，贪心安全（第 13 讲）。"},
    ],
    "lec14": [
        {"id": "q-johnson-reweight", "type": "text", "origin": "official",
         "title": "Johnson 的再赋权",
         "prompt": "Johnson 算法加一个虚拟源点 $s$ 跑 Bellman-Ford 得 $h(v)$，再把每条边 $(u,v)$ 的权改成 $w'(u,v) = ?$（写如 `w(u,v)+h(u)-h(v)`）",
         "answer": ["w(u,v)+h(u)-h(v)", "w(u,v) + h(u) - h(v)", "w+h(u)-h(v)"],
         "explain": "$w'=w+h(u)-h(v)$ 非负且保序（任意 $u\\to v$ 路径权恰好平移 $h(u)-h(v)$），于是每对顶点都能跑 Dijkstra（第 14 讲）。"},
        {"id": "q-apsp-cost", "type": "choice", "origin": "official",
         "title": "Johnson 的复杂度",
         "prompt": "稀疏图上 Johnson 求全源最短路的复杂度是？",
         "options": ["$O(VE + V^2\\log V)$（一次 Bellman-Ford + $V$ 次 Dijkstra）", "$O(V^3)$，与 Floyd-Warshall 相同",
                     "$O(VE)$", "$O(E\\log V)$"],
         "answer": 0,
         "explain": "Johnson = 1 次 Bellman-Ford $O(VE)$ + $|V|$ 次 Dijkstra $O(V\\cdot E\\log V)$（二叉堆）；比 $O(V^3)$ 的 Floyd-Warshall 在稀疏图上更快（第 14 讲）。"},
    ],
    "lec15": [
        {"id": "q-srtbot", "type": "text", "origin": "official",
         "title": "SRTBOT 是什么",
         "prompt": "SRTBOT 里的 S、T 各代表什么单词？（两个词，空格分隔：Subproblem relation … 中前两个，首字母大写如 `Subproblem Topological`）",
         "answer": ["Subproblem Topological", "subproblem topological"],
         "explain": "S=Subproblem（子问题定义）、R=Relation（递推）、T=Topological order（子问题求解顺序）、B=Base case、O=Original problem、T=Time（复杂度分析）（第 15 讲）。"},
        {"id": "q-dag-shortest", "type": "choice", "origin": "official",
         "title": "DAG 上的最短路",
         "prompt": "DAG 上单源最短路的最优解法是？",
         "options": ["Bellman-Ford，因为没有别的办法", "拓扑序松弛一遍，$O(V+E)$", "Dijkstra 就够了", "不可能有多项式算法"],
         "answer": 1,
         "explain": "按拓扑序处理每个点、松弛其出边，每条边恰好松弛一次，线性时间（第 15 讲——DP 与最短路的桥梁）。"},
    ],
    "lec16": [
        {"id": "q-lcs-rec", "type": "text", "origin": "official",
         "title": "LCS 的递推",
         "prompt": "最长公共子序列（LCS）：$x_i = y_j$ 时 $L(i,j) = ?$（写如 `L(i-1,j-1)+1`）",
         "answer": ["L(i-1,j-1)+1", "L(i-1, j-1) + 1", "1+L(i-1,j-1)"],
         "explain": "$x_i=y_j$ 时直接延伸：$L(i,j)=1+L(i-1,j-1)$；不等时取 $\\max(L(i-1,j), L(i,j-1))$；$O(mn)$ 个子问题（第 16 讲）。"},
        {"id": "q-lis-parent", "type": "choice", "origin": "review",
         "title": "LIS 与 DAG",
         "prompt": "最长递增子序列（LIS）怎么转化为图上的问题？",
         "options": ["把每个元素当节点、$i<j$ 且 $a_i<a_j$ 连边，LIS = 该 DAG 上的最长路径", "连成完全图再最小生成树", "变成二分图匹配", "LIS 没有图解释"],
         "answer": 0,
         "explain": "偏序 $(i<j, a_i<a_j)$ 构成 DAG，LIS 即最长路径；直接 DP 也是 $O(n^2)$、二分优化 $O(n\\log n)$（第 16 讲）。"},
    ],
    "lec17": [
        {"id": "q-paren-rec", "type": "text", "origin": "official",
         "title": "括号化 DP",
         "prompt": "矩阵链 / 括号化问题的子问题通常定义成 $M(i,j)$ = 「把第 $i$ 到 $j$ 个括起来的最优代价」。递推要枚举什么？（三个字：分割点 / 断点，任写一个词）",
         "answer": ["分割点", "split", "断点", "k"],
         "explain": "$M(i,j)=\\min_{i\\le k<j}(M(i,k)+M(k+1,j)+\\text{合并代价})$——区间 DP 枚举分割点（第 17 讲）。"},
        {"id": "q-interval-order", "type": "choice", "origin": "review",
         "title": "区间 DP 的求解顺序",
         "prompt": "区间 DP（子问题依赖所有更短的区间）应该按什么顺序算？",
         "options": ["按区间长度从小到大", "按左端点排序", "任意顺序", "递归不记忆化"],
         "answer": 0,
         "explain": "先算长度 1 的区间、再长度 2……保证算 $M(i,j)$ 时它的子问题全部就绪（第 17 讲钢琴/括号例子）。"},
    ],
    "lec18": [
        {"id": "q-rod-rec", "type": "text", "origin": "official",
         "title": "钢条切割",
         "prompt": "钢条切割的朴素递归为什么慢？（填：`指数` 或 `2^n` 之类的词——因为重复求解重叠子问题，子问题调用数是关于 n 的什么增长？）",
         "answer": ["指数", "exponential", "2^n", "2^n-1", "指数级"],
         "explain": "每次切分递归两支，不记忆化时调用数 $\\Theta(2^n)$；记忆化后子问题只有 $n$ 个，$O(n^2)$（第 18 讲）。"},
        {"id": "q-pseudo-poly", "type": "choice", "origin": "official",
         "title": "伪多项式",
         "prompt": "子集和的 DP 是 $O(nk)$（$k$ 为目标值）。为什么说它是「伪多项式」而非多项式？",
         "options": ["因为 $k$ 可能大到与输入位数成指数关系：输入里 $k$ 只占 $\\log k$ 位，$n\\cdot k$ 相对输入长度是指数的",
                     "因为算法不是多项式时间的数学证明", "因为它用了递归", "因为 k 不是整数"],
         "answer": 0,
         "explain": "衡量标准是输入的**位数**；$k$ 写在输入里只要 $\\log k$ 位。$O(nk)$ 对位长是指数的——这引出第 19 讲的 NP 与「强弱多项式」讨论（第 18 讲）。"},
    ],
    "lec19": [
        {"id": "q-p-np", "type": "choice", "origin": "official",
         "title": "P 与 NP",
         "prompt": "P、NP 的准确含义是？",
         "options": ["P = 多项式时间内**可判定**的问题类；NP = 多项式时间内**可验证**解的问题类（验证器多项式）",
                     "P = 实际能算的，NP = 算不了的", "NP = 非多项式", "P 与 NP 已证明相等"],
         "answer": 0,
         "explain": "NP 是 nondeterministic polynomial：多项式可验证 ⟺ 非确定性多项式可判定（第 19 讲）。"},
        {"id": "q-reduction", "type": "text", "origin": "official",
         "title": "归约的方向",
         "prompt": "要证明问题 $X$ 至少和 $Y$ 一样难（$Y \\le_p X$），要把哪个问题归约到哪个问题？（写如 `Y 到 X`）",
         "answer": ["Y 到 X", "Y to X", "把 Y 归约到 X", "Y≤X"],
         "explain": "$Y \\le_p X$：多项式时间把 $Y$ 的实例变换成 $X$ 的实例，$X$ 有多项式解法 ⟹ $Y$ 也有；SAT 是 NP 完全的起点（第 19 讲）。"},
    ],
    "lec20": [
        {"id": "q-review-interfaces", "type": "choice", "origin": "review",
         "title": "两大接口",
         "prompt": "全课反复出现的两大 ADT 是？",
         "options": ["序列（按位置读写）与集合（按键查找/排序）", "数组和链表", "栈和队列", "图和树"],
         "answer": 0,
         "explain": "第 20 讲复习的主线：序列接口（数组/链表/树实现）与集合接口（哈希/平衡树实现），各实现按操作代价选型。"},
    ],
    "lec21": [
        {"id": "q-next-steps", "type": "choice", "origin": "review",
         "title": "学完 6.006 之后",
         "prompt": "第 21 讲给的方向包括哪些？",
         "options": ["6.046 高级算法、随机化/近似/在线算法、各应用领域的算法课", "不用再学算法了", "只学机器学习", "转向硬件"],
         "answer": 0,
         "explain": "Next Steps 介绍进阶算法课（6.046 算法设计与分析等）与算法在其他课程里的角色（第 21 讲）。"},
    ],
})


def build_course():
    old = json.load(open(os.path.join(OUT, "course.json"), encoding="utf8"))

    modules = [{
        "id": "start", "title": UNIT_TITLES["start"],
        "items": [{
            "id": "guide", "kind": "reading", "title": "学习指南：怎样走完这门课", "periods": 1,
            "pages": [{"id": "guide", "title": "学习指南：怎样走完这门课"}],
            "videos": [], "links": [], "practice": [],
        }],
    }]

    items_by_unit = {"unit-1": [], "unit-2": [], "unit-3": [], "unit-4": []}
    for item_id, no, zh, en, bili, yt, pdf, periods in LECTURES:
        videos = [
            {"kind": "video", "label": "讲座录像 · MIT 6.006 2020 春（B 站，中英字幕）", "url": BILI + str(bili)},
            {"kind": "video", "label": "官方录像 · MIT OpenCourseWare 第 %d 讲（YouTube）" % no, "url": YT + yt},
        ]
        links = []
        if pdf:
            links.append({"kind": "notes", "label": "官方讲义 PDF（英文）", "url": OCW + pdf})
        links.append({"kind": "slides", "label": "官方讲义页（OCW）", "url": OCW + "pages/lecture-notes/"})
        items_by_unit[UNIT_OF[item_id]].append({
            "id": item_id, "kind": "lecture", "title": zh, "periods": periods,
            "pages": [{"id": item_id, "title": zh}],
            "videos": videos, "links": links, "practice": PRACTICE.get(item_id, []),
        })

    for hw_id, unit, title, periods, psets, ps_videos in HOMEWORKS:
        links = []
        for ps in psets:
            q, sol, tpl = PS_PDF[ps]
            n = ps[2:]
            links.append({"kind": "assignments", "label": "官方 Problem Set %s 题目 PDF" % n, "url": OCW + q})
            links.append({"kind": "assignments", "label": "官方 Problem Set %s 解答 PDF" % n, "url": OCW + sol})
            links.append({"kind": "repo", "label": "官方 Problem Set %s 代码模板（zip）" % n, "url": OCW + tpl})
        videos = []
        for bili, yt in ps_videos:
            videos.append({"kind": "video", "label": "官方习题课录像（B 站分 P）", "url": BILI + str(bili)})
            if yt:
                videos.append({"kind": "video", "label": "官方习题课录像（YouTube）", "url": YT + yt})
        items_by_unit[unit].append({
            "id": hw_id, "kind": "assignment", "title": title, "periods": periods,
            "pages": [{"id": hw_id, "title": title}],
            "videos": videos, "links": links, "practice": [],
        })

    for uid in ("unit-1", "unit-2", "unit-3", "unit-4"):
        modules.append({"id": uid, "title": UNIT_TITLES[uid], "items": items_by_unit[uid]})

    modules.append({"id": "final", "title": UNIT_TITLES["final"], "items": [{
        "id": "exam-final", "kind": "exam", "title": "结课限时考核（改编自官方 Quiz 1–3 与 Final 真题）", "periods": 3,
        "pages": [{"id": "exam-final", "title": "考核说明"}],
        "videos": [], "links": [
            {"kind": "exams", "label": "官方 Quiz 1（OCW）", "url": OCW + "pages/quizzes/"},
            {"kind": "exams", "label": "官方 Final（OCW）", "url": OCW + "pages/quizzes/"},
        ], "practice": [],
    }]})

    course = {
        "format": "hiana-course@1",
        "slug": "6-006",
        "title": old.get("title", "MIT 6.006: Introduction to Algorithms"),
        "titleEn": old.get("titleEn", "Introduction to Algorithms"),
        "category": old.get("category", "数据结构与算法"),
        "provider": old.get("provider", "MIT"),
        "instructors": ["Erik Demaine", "Jason Ku", "Justin Solomon"],
        "language": old.get("language", "Python"),
        "prerequisites": old.get("prerequisites", "计算机导论(CS50/CS61A or equivalent)"),
        "difficulty": old.get("difficulty", 5),
        "hours": old.get("hours", "100h+"),
        "summary": old.get("summary", ""),
        "tags": old.get("tags", []),
        "license": (
            "介绍文字 © csdiy.wiki，MIT 许可；讲义为 MIT OCW 6.006 2020 春官方 Lecture Notes"
            "（© MIT，CC BY-NC-SA 4.0 署名—非商业性使用—相同方式共享），中文翻译 海纳协会"
            "（非官方机器翻译，仅供本校学习）；作业改编自官方 Problem Set；视频：B 站中英字幕转载与官方 YouTube 录像"
        ),
        "intro": old.get("intro", {}),
        "links": [
            {"kind": "website", "label": "课程网站 · Spring 2020（OCW，站内内容按这一版整理）",
             "url": "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/"},
            {"kind": "video", "label": "官方 YouTube 播放列表（32 个视频）",
             "url": "https://www.youtube.com/playlist?list=PLUl4u3cNGP63EdVPNLG3ToM6LaEUuStEY"},
            {"kind": "assignments", "label": "官方 Problem Sets 页（OCW）", "url": OCW + "pages/assignments/"},
            {"kind": "textbook", "label": "教材 CLRS（Introduction to Algorithms）",
             "url": "https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/"},
        ],
        "modules": modules,
    }
    return course


HANDWRITTEN = ["guide", "exam-final", "hw01", "hw02", "hw03", "hw04", "hw05", "lec21"]


def main():
    check_only = "--check" in sys.argv
    course = build_course()

    n_items = sum(len(m["items"]) for m in course["modules"])
    n_pr = sum(len(it.get("practice", [])) for m in course["modules"] for it in m["items"])
    print("对账：%d 模块 / %d 条目 / 练手题 %d 道" % (len(course["modules"]), n_items, n_pr))
    if check_only:
        return

    # 英文页由编辑批次生成（content/courses/6-006/lecNN.en.md），本脚本只校验齐全
    import glob
    for item_id, *_ in LECTURES:
        if item_id == "lec21":
            continue
        if not os.path.exists(os.path.join(OUT, item_id + ".en.md")):
            raise SystemExit("缺英文页：%s.en.md（先完成讲义转换批次）" % item_id)

    for name in HANDWRITTEN:
        for lang in (".md", ".en.md"):
            src = os.path.join(HERE, name + lang)
            if not os.path.exists(src):
                raise SystemExit("缺手写页：%s" % src)
            shutil.copy(src, os.path.join(OUT, name + lang))

    with open(os.path.join(OUT, "course.json"), "w", encoding="utf8") as f:
        json.dump(course, f, ensure_ascii=False, indent=1)

    n_videos = sum(len(it.get("videos", [])) for m in course["modules"] for it in m["items"])
    print("6-006 重建完成：%d 模块 / %d 条目 / 练手题 %d 道 / 视频源 %d 个"
          % (len(course["modules"]), n_items, n_pr, n_videos))


if __name__ == "__main__":
    main()
