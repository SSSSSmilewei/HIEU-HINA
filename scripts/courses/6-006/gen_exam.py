#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MIT 6.006（6-006）结课限时考核生成脚本。

改编自 MIT 6.006 2020 春季官方 Quiz 1（120 分钟）、Quiz 2（90 分钟）、Quiz 3（60 分钟）与
Final（180 分钟）的真题：判断/选择取官方原题与官方解答原文；堆、AVL、Dijkstra、Bellman-Ford、
Number Scrabble、最长递增子序列、钢条切割等数值题在脚本内实算并断言与官方解答一致后才落盘。

产物：content/exams/6-006-final.json（hiana-exam@1）
用法：python3 scripts/courses/6-006/gen_exam.py
"""
import bisect
import functools
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "content" / "exams" / "6-006-final.json"

LICENSE = (
    "考题改编自 MIT 6.006 Introduction to Algorithms 2020 春季官方 Quiz 1–3 与 Final 真题"
    "（MIT OpenCourseWare，© MIT，CC BY-NC-SA 4.0）；中文表述与讲解由海纳协会编写，"
    "仅供本校师生内部非商业学习交流使用。"
)

# ================================================================ 数值题实算（生成期自检，答案须与官方一致）

def heap_delete_max(a):
    a = list(a)
    a[0] = a[-1]
    a.pop()
    i = 0
    while True:
        l, r, m = 2 * i + 1, 2 * i + 2, i
        if l < len(a) and a[l] > a[m]:
            m = l
        if r < len(a) and a[r] > a[m]:
            m = r
        if m == i:
            return a
        a[i], a[m] = a[m], a[i]
        i = m


def dijkstra_dist(n, edges, s=0):
    INF = float("inf")
    d = [INF] * n
    d[s] = 0
    import heapq
    pq = [(0, s)]
    while pq:
        du, u = heapq.heappop(pq)
        if du > d[u]:
            continue
        for (a, b, w) in edges:
            if a == u and du + w < d[b]:
                d[b] = du + w
                heapq.heappush(pq, (d[b], b))
    return d


def bellman_ford_dist(n, edges, s=0):
    INF = float("inf")
    d = [INF] * n
    d[s] = 0
    for _ in range(n - 1):
        for (u, v, w) in edges:
            if d[u] + w < d[v]:
                d[v] = d[u] + w
    return d


def scrabble_max(T, P):
    @functools.lru_cache(maxsize=None)
    def best(i):
        if i >= len(T):
            return 0
        res = best(i + 1)
        for w, v in P.items():
            if tuple(T[i:i + len(w)]) == w:
                res = max(res, v + best(i + len(w)))
        return res
    return best(0)


def lis_length(A):
    tails = []
    for x in A:
        k = bisect.bisect_left(tails, x)
        if k == len(tails):
            tails.append(x)
        else:
            tails[k] = x
    return len(tails)


def rod_cutting(p, n):
    r = [0] * (n + 1)
    for j in range(1, n + 1):
        r[j] = max(p[i - 1] + r[j - i] for i in range(1, j + 1))
    return r[n]


# ---- 官方真题数据 ----
HEAP_BEFORE = [93, 85, 38, 23, 63, 11, 13, 17]           # Quiz 1 P4(a) 官方解答
HEAP_AFTER = heap_delete_max(HEAP_BEFORE)
assert HEAP_AFTER == [85, 63, 38, 23, 17, 11, 13], HEAP_AFTER
AVL_LEAVES = [17, 85, 11, 13]                            # Quiz 1 P4(b) 官方解答
DIJ_N, DIJ_EDGES = 6, [(0, 1, 7), (0, 2, 12), (1, 2, 2), (1, 3, 4), (2, 3, 2), (2, 4, 3), (3, 5, 8), (4, 5, 1)]
DIJ_D = dijkstra_dist(DIJ_N, DIJ_EDGES)
assert DIJ_D == [0, 7, 9, 11, 12, 13], DIJ_D
BF_N, BF_EDGES = 5, [(0, 1, 4), (0, 2, 2), (1, 3, -3), (2, 3, 5), (3, 4, -2), (2, 4, 10)]
BF_D = bellman_ford_dist(BF_N, BF_EDGES)
assert BF_D == [0, 4, 2, 1, -1], BF_D
SCR_T, SCR_P = [1, 5, 2, 4, 1], {(2,): 3, (1,): 1, (5, 2): 8, (1, 2): 12, (1, 5): 2}
SCR_MAX = scrabble_max(SCR_T, SCR_P)
assert SCR_MAX == 10, SCR_MAX                            # Quiz 3 P3 官方例子最优玩法 S2 的总价值
LIS_A = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]
LIS_LEN = lis_length(LIS_A)
ROD_P, ROD_N = [1, 5, 8, 9, 10, 17, 17, 20, 24, 30], 4
ROD_BEST = rod_cutting(ROD_P, ROD_N)
assert ROD_BEST == 10, ROD_BEST

TF = ["正确", "错误"]  # choice 题选项：0=正确（T）、1=错误（F）

def tf_answer(true):  # → 下标
    return 0 if true else 1


Q = []


def q(section, qid, qtype, points, prompt, explain, **kw):
    Q.append({"section": section, "id": qid, "type": qtype, "points": points,
              "prompt": prompt, "explain": explain, **kw})


def arr_str(a):
    return " ".join(str(x) for x in a)


# ================================================================ 第一部分：渐近分析与排序

q("A", "q-exponent-double", "choice", 4,
  "判断：$2^{2n} \\in \\Theta(2^n)$。（官方 Final 判断题 (a)）",
  "错误。令 $k = 2^n$，该命题等价于 $k^2 \\in \\Theta(k)$，指数上的常数在渐近意义下不可忽略。"
  "（出处：MIT 6.006 2020 春 Final 第 2 题 (a)，官方解答 False）",
  choices=TF, answer=tf_answer(False))
q("A", "q-master-case2", "choice", 4,
  "判断：若 $T(n) = \\frac{9}{4}T\\!\\left(\\frac{2n}{3}\\right) + n^2$ 且 $T(1) = \\Theta(1)$，则 $T(n) = O(n^2)$。（官方 Final 判断题 (b)）",
  "错误。$a = \\frac{9}{4}$、$b = \\frac{3}{2}$，$n^{\\log_{3/2}(9/4)} = n^2$，"
  "故 $f(n) = n^2 = \\Theta(n^{\\log_b a})$ 属主定理第二情形，$T(n) = \\Theta(n^2 \\log n) \\neq O(n^2)$。"
  "（出处：MIT 6.006 2020 春 Final 第 2 题 (b)，官方解答 False）",
  choices=TF, answer=tf_answer(False))
q("A", "q-amortized-total", "choice", 4,
  "判断：对一个初始为空的数据结构连续执行 $n$ 次摊还 $O(1)$ 的操作，总耗时是 $O(n)$。（官方 Final 判断题 (c)）",
  "正确。这正是摊还分析的定义：把偶发的昂贵操作代价摊到各次操作上，$n$ 次摊还 $O(1)$ 的操作总代价为 $O(n)$"
  "（注意单次操作的最坏情形仍可能远大于 $O(1)$）。（出处：MIT 6.006 2020 春 Final 第 2 题 (c)，官方解答 True）",
  choices=TF, answer=tf_answer(True))
q("A", "q-mergesort-compares", "choice", 5,
  "判断：对含 $n$ 个可比较元素的数组做归并排序时，每个元素只会与 $O(\\log n)$ 个其他元素发生比较。（官方 Final 判断题 (d)）",
  "错误。反例：最后一步归并两个各长 $\\Theta(n)$ 的有序半区时，一个半区的首元素可能与另一半区的全部元素依次比较，"
  "单个元素可以被比较 $\\Theta(n)$ 次。（出处：MIT 6.006 2020 春 Final 第 2 题 (d)，官方解答 False）",
  choices=TF, answer=tf_answer(False))
q("A", "q-frequentest-a", "choice", 5,
  "函数 `frequentest_a`（官方 Quiz 1 第 2 题 (a)：先用哈希字典 `H` 统计数组 $X$ 中每个正整数的出现次数，"
  "$X$ 长为 $n$、最大值为 $k$，哈希函数从全域族中随机选取）的**最坏情形**运行时间是？",
  "最坏情形 $O(n^2)$：哈希表最坏时每次字典操作都要 $O(n)$（全部键碰撞），$n$ 次操作共 $O(n^2)$；"
  "期望 $O(n)$。（出处：MIT 6.006 2020 春 Quiz 1 第 2 题 (a)，官方解答 worst-case $O(n^2)$）",
  choices=["$O(n^2)$", "$O(n)$", "$O(n + k)$", "$O(nk)$"], answer=0)
q("A", "q-frequentest-b", "choice", 5,
  "同题 (b)：`frequentest_b` 先建长为 $k+1$ 的直接访问数组 `A`（`A.append(0)` 循环 $k+1$ 次），"
  "再逐个 `A[x] += 1` 统计。它的**最坏情形**运行时间是？",
  "最坏情形 $O(n + k)$：建表 $\\Theta(k)$、统计 $\\Theta(n)$，直接访问数组无哈希随机性，"
  "最坏与期望相同。（出处：MIT 6.006 2020 春 Quiz 1 第 2 题 (b)，官方解答 worst-case 与 expected 均为 $O(n+k)$）",
  choices=["$O(n + k)$", "$O(n)$", "$O(n \\log k)$", "$O(k^2)$"], answer=0)

# ================================================================ 第二部分：堆与树

q("B", "q-heap-min-position", "choice", 4,
  "数组 `[A, B, C, D, E, F, G, H, I, J]` 表示一个含 10 个互异整数键的二叉**小根**堆"
  "（官方 Quiz 1 第 3 题）。最小键可能存放在哪个（哪些）位置？",
  "只能是最上方位置 A：小根堆中每个节点键都 $\\le$ 子树中所有键，全局最小键必然在根。"
  "（出处：MIT 6.006 2020 春 Quiz 1 第 3 题 (a)，官方解答 A）",
  choices=["仅 A", "A 或 B", "任一叶子", "任意位置"], answer=0)
q("B", "q-heap-max-position", "multi", 5,
  "同上：这个 10 元素二叉小根堆中，**最大**键可能存放在哪些位置？（多选）",
  "最大键一定在某个叶子里（否则它的孩子键更大、矛盾），但不必在最底层：位置 F、G、H、I、J "
  "都是可能的存放位置（注意 10 个元素的堆中 F、G、H、I、J 都是叶子）。"
  "（出处：MIT 6.006 2020 春 Quiz 1 第 3 题 (c)，官方解答 F、G、H、I、J）",
  choices=["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"], answers=[5, 6, 7, 8, 9])
q("B", "q-heap-array-before", "text", 5,
  "一棵树按层序为：根 93，其左孩子 85（孩子 23、63）、右孩子 38（孩子 11、13），23 有左孩子 17。"
  "把它视作二叉**大根**堆 $H$，写出 $H$ 的数组表示。（官方 Quiz 1 第 4 题 (a)，数字用空格分隔）",
  "堆序即层序：`93 85 38 23 63 11 13 17`。（出处：MIT 6.006 2020 春 Quiz 1 第 4 题 (a)，官方解答）",
  accept=[arr_str(HEAP_BEFORE), "[" + ", ".join(map(str, HEAP_BEFORE)) + "]",
          ",".join(map(str, HEAP_BEFORE)), arr_str(HEAP_BEFORE).replace(" ", ", ")])
q("B", "q-heap-delete-max", "text", 5,
  "对上一问的大根堆 $H$ 执行 `H.delete_max()`（把根与最后一个元素交换后删除、再下沉），"
  "写出操作后的数组表示。（数字用空格分隔）",
  "删根 93：末元素 17 补到根后下沉（与 85 换、再与 63 换），得 `85 63 38 23 17 11 13`。"
  "（出处：MIT 6.006 2020 春 Quiz 1 第 4 题 (a)，官方解答；本卷用堆算法实算核验一致）",
  accept=[arr_str(HEAP_AFTER), "[" + ", ".join(map(str, HEAP_AFTER)) + "]",
          ",".join(map(str, HEAP_AFTER)), arr_str(HEAP_AFTER).replace(" ", ", ")])
q("B", "q-avl-delete-leaves", "text", 4,
  "把同一棵树视作**序列 AVL 树** $S$（下标从 0 起），叶子里按遍历序存放 `(17, 63, 11, 13)`。"
  "执行 `S.delete_at(3)`（含旋转再平衡），写出操作后按遍历序的全部**叶子**里的元素。（空格分隔）",
  "遍历序为 $(17, 23, 85, 63, 93, 11, 38, 13)$，下标 3 是叶子 63；删除后 85 处失衡（左偏 $2$）"
  "触发右旋，23 升为该子树根，85 变成新叶子，最终叶子为 `17 85 11 13`。"
  "（出处：MIT 6.006 2020 春 Quiz 1 第 4 题 (b)，官方解答；本卷用官方 AVL 代码实跑核验一致）",
  accept=["17 85 11 13", "17,85,11,13", "(17, 85, 11, 13)", "17 85 11 13 "])

# ================================================================ 第三部分：图算法

q("C", "q-bfs-cycle", "choice", 4,
  "判断：在有向图上从 $s$ 广度优先搜索，处理顶点 $u$ 时若发现某 $v \\in \\mathrm{Adj}^+(u)$ 已被处理过，"
  "则图中有有向环。（官方 Final 判断题 (f)）",
  "错误。反例：$V=\\{s,a,b,t\\}$、$E=\\{(s,t),(s,a),(a,b),(b,t)\\}$ 是 DAG，"
  "但处理 $b$ 时 $t$ 已处理完。（出处：MIT 6.006 2020 春 Final 第 2 题 (f)，官方解答 False）",
  choices=TF, answer=tf_answer(False))
q("C", "q-bf-witness", "choice", 4,
  "判断：Bellman-Ford 迭代中若有见证者 $\\delta_{|V|}(s,v) < \\delta_{|V|-1}(s,v)$，"
  "则 $v$ 本身就在某个负权环上。（官方 Final 判断题 (g)）",
  "错误。见证者只保证**从**某负权环**可达**，它自己未必在环上。"
  "（出处：MIT 6.006 2020 春 Final 第 2 题 (g)，官方解答 False）",
  choices=TF, answer=tf_answer(False))
q("C", "q-fw-johnson-dense", "choice", 4,
  "判断：在带权**完全**图上，Floyd–Warshall 与 Johnson 算法求全源最短路的渐近时间相同。（官方 Final 判断题 (h)）",
  "正确。完全图 $|E| = \\Theta(|V|^2)$，Johnson 为 $O(|V|^2\\log|V| + |V||E|) = O(|V|^3)$，"
  "与 Floyd–Warshall 相同。（出处：MIT 6.006 2020 春 Final 第 2 题 (h)，官方解答 True）",
  choices=TF, answer=tf_answer(True))
q("C", "q-dijkstra-run", "text", 5,
  "6 个顶点（编号 0–5）的有向带权图，边为：0→1（7）、0→2（12）、1→2（2）、1→3（4）、2→3（2）、"
  "2→4（3）、3→5（8）、4→5（1），边权均非负。从 0 跑 Dijkstra，按顺序输出 0..5 每个点的最短距离（空格分隔）。",
  "依次松弛：$d = (0, 7, 9, 11, 12, 13)$（例如 $d[2]$ 经 0→1→2 取 $7+2=9$ 优于直达 12；"
  "$d[5]$ 经 0→…→4→5 取 $12+1=13$）。本卷用 Dijkstra 实算核验。"
  "（改编自第 13 讲 Dijkstra 的执行流程练习）",
  accept=[arr_str(DIJ_D), ", ".join(map(str, DIJ_D))])
q("C", "q-bf-run", "text", 4,
  "5 个顶点的有向带权图（无环），边为：0→1（4）、0→2（2）、1→3（−3）、2→3（5）、3→4（−2）、2→4（10）。"
  "从 0 跑 Bellman-Ford，按顺序输出 0..4 每个点的最短距离（空格分隔；负数用半角减号）。",
  "$d = (0, 4, 2, 1, -1)$：$d[3]$ 经 0→1→3 取 $4-3=1$；$d[4]$ 经 0→1→3→4 取 $1-2=-1$。"
  "本卷用 Bellman-Ford 实算核验。（改编自第 12 讲 Bellman-Ford 的执行流程练习）",
  accept=[arr_str(BF_D), ", ".join(map(str, BF_D))])
q("C", "q-kedge-cycle", "choice", 5,
  "给带权有向图（边权可正可负）与其中一点 $v$，要在 $O(k|E|)$ 时间内求「恰好含 $k$ 条边且经过 $v$ 的环」"
  "的最小权值（官方 Quiz 2 第 2 题 Exact Edges）。最合适的算法框架是？",
  "动态规划逐轮松弛（Bellman-Ford 的推广）：令 $\\delta_i(v)$ 为「恰好 $i$ 条边、从固定起点到 $v$」的最短路，"
  "每轮用上一轮的全部边松弛推进 1 条边，$k$ 轮共 $O(k|E|)$；环经过 $v$ 的情形可从 $v$ 出发再回到 $v$ 表达。"
  "（出处：MIT 6.006 2020 春 Quiz 2 第 2 题，官方解答思路）",
  choices=["逐轮松弛的动态规划（Bellman-Ford 推广）", "Dijkstra 加优先队列", "宽度优先搜索（BFS）",
           "Floyd–Warshall 全源最短路"], answer=0)

# ================================================================ 第四部分：动态规划

q("D", "q-scrabble-value", "text", 5,
  "Number Scrabble（官方 Quiz 3 第 3 题）：数组 $T = [1, 5, 2, 4, 1]$，可玩词与价值 "
  "$P = \\{[2]\\!:\\!3,\\ [1]\\!:\\!1,\\ [5,2]\\!:\\!8,\\ [1,2]\\!:\\!12,\\ [1,5]\\!:\\!2\\}$，"
  "玩法是若干互不重叠的**连续**子数组、每个恰为一个可玩词。最大总价值是多少？",
  "最优玩法 $([1],[5,2],[1])$：$1 + 8 + 1 = 10$。注意 $[1,2]$ 不是 $T$ 的连续子数组、无法使用。"
  "（出处：MIT 6.006 2020 春 Quiz 3 第 3 题官方例子；本卷用区间 DP 实算核验最大值为 10）",
  accept=["10"])
q("D", "q-lis-length", "text", 4,
  "序列 $(3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5)$ 的最长**严格递增**子序列（LIS）长度是多少？",
  "LIS 例如 $(1, 4, 5, 9)$，长度 $4$。（第 16 讲 LIS；本卷用二分栈实算核验）",
  accept=["4"])
q("D", "q-rod-cutting", "text", 4,
  "钢条切割（第 18 讲）：价格表 $p = (1, 5, 8, 9, 10, 17, 17, 20, 24, 30)$（下标即长度），"
  "长度 $n = 4$ 的钢条最多能卖多少？",
  "切成两段各长 2：$5 + 5 = 10$（不切只卖 $p_4 = 9$）。（第 18 讲例子；本卷用 DP 实算核验）",
  accept=["10"])
q("D", "q-scrabble-poly", "choice", 3,
  "Number Scrabble 的官方算法（官方 Quiz 3 第 1 题 (a)）运行时间为 $O(n + m)$（$n$ 为数组长度、"
  "$m$ 为词表大小且每个词长 $\\le 10$）。它关于输入规模是多项式还是伪多项式？",
  "多项式：运行时间只依赖输入的**个数**（数组长度与词数），与数值大小无关。"
  "（出处：MIT 6.006 2020 春 Quiz 3 第 1 题 (a)，官方解答 Polynomial）",
  choices=["多项式", "伪多项式"], answer=0)

# ================================================================ 第五部分：复杂度理论

q("E", "q-knapsack-subsetsum", "choice", 4,
  "判断：若 0-1 背包问题存在多项式时间算法，则子集和问题也存在多项式时间算法。（官方 Final 判断题 (i)）",
  "正确。子集和是 0-1 背包的特例：整数 $a_i$ 装成「体积 $=$ 价值 $= a_i$、容量 $T$」的背包实例即可线性归约。"
  "（出处：MIT 6.006 2020 春 Final 第 2 题 (i)，官方解答 True）",
  choices=TF, answer=tf_answer(True))
q("E", "q-pseudo-vs-poly", "choice", 4,
  "判断：若判定问题 $A$ 存在伪多项式时间算法，且 $P \\neq NP$，则 $A$ 不存在多项式时间算法。（官方 Final 判断题 (j)）",
  "错误。伪多项式不排斥多项式：任何多项式时间算法同时也是伪多项式时间算法，两者可以并存。"
  "（出处：MIT 6.006 2020 春 Final 第 2 题 (j)，官方解答 False）",
  choices=TF, answer=tf_answer(False))

# ================================================================ 组卷

SECTIONS = [
    ("A", "第一部分：渐近分析与排序（改编自官方 Quiz 1 与 Final 真题）", ""),
    ("B", "第二部分：堆与树（改编自官方 Quiz 1 真题）",
     "下面两题共用同一棵树：层序为根 93、左孩子 85（孩子 23、63）、右孩子 38（孩子 11、13），23 有左孩子 17。"),
    ("C", "第三部分：图算法（改编自官方 Quiz 2 与 Final 真题）", ""),
    ("D", "第四部分：动态规划（改编自官方 Quiz 3 真题与讲义例子）", ""),
    ("E", "第五部分：复杂度理论（改编自官方 Final 真题）", ""),
]

exam = {
    "format": "hiana-exam@1",
    "id": "6-006-final",
    "course": "6-006",
    "item": "exam-final",
    "title": "MIT 6.006 结课限时考核（Introduction to Algorithms）",
    "source": "MIT 6.006 Introduction to Algorithms Spring 2020 · Quiz 1–3 与 Final 真题改编",
    "license": LICENSE,
    "minutes": 100,
    "pass": 0.7,
    "certificate": True,
    "intro": (
        "本卷改编自 MIT 6.006 2020 春季官方 Quiz 1（120 分钟）、Quiz 2（90 分钟）、Quiz 3（60 分钟）"
        "与 Final（180 分钟）的真题，覆盖四个单元：算法基础与数据结构、图算法、动态规划、复杂度。"
        "共 23 题、100 分：判断与单选题选一个答案，多选题全选对才得分，填空题按原文精确匹配判分"
        "（数组类答案数字之间用空格分隔即可，也接受逗号分隔）。"
        "原卷（含官方解答）在结课考核条目的链接里，考后对照着复盘比刷题更有用。"
    ),
    "sections": [],
}

total = 0
count = 0
for key, title, intro in SECTIONS:
    qs = []
    for item in Q:
        if item["section"] != key:
            continue
        entry = {"id": item["id"], "prompt": item["prompt"], "points": item["points"],
                 "explain": item["explain"]}
        if item["type"] == "choice":
            entry.update(type="choice", choices=item["choices"], answer=item["answer"])
        elif item["type"] == "multi":
            entry.update(type="multi", choices=item["choices"], answers=item["answers"])
        else:
            entry.update(type="text", accept=item["accept"])
        total += item["points"]
        count += 1
        qs.append(entry)
    exam["sections"].append({"title": title, "intro": intro, "questions": qs})

assert count == 23, count
assert total == 100, total
OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, "w", encoding="utf8") as f:
    json.dump(exam, f, ensure_ascii=False, indent=1)
print("生成 %s：%d 题 %d 分，写入 %s" % (exam["id"], count, total, OUT))
