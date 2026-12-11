#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MIT 6.006 Introduction to Algorithms（6-006，2020 春 OCW 版）站内 OJ 作业包生成脚本。

改编自官方 9 套 Problem Set 的编程题（官方模板代码、官方测试样例都在）：
  作业 1（hw01）= PS0 + PS1：最长递增子数组计数；双向链表序列（端点操作 / remove+splice）
  作业 2（hw02）= PS2 + PS3：海狸订房（满足请求的预订表）；变位词子串计数
  作业 3（hw03）= PS4：集合 AVL 前缀和增广（max_prefix）；最美披萨切片
  作业 4（hw04）= PS5 + PS6：6.006 Tilt 倾斜迷宫（BFS）；Johnson 全源最短路
  作业 5（hw05）= PS7：做空公司（不跳天的最长递减子序列 DP）

产物（全部由本脚本生成，不手改）：
  content/oj/assignments/6-006/<hw>/assignment.json   公开作业包（隐藏用例输出留空占位）
  content/oj/assignments/6-006/<hw>/files/*.py        学员起始代码（官方模板骨架 + 判题驱动）

公开用例 = 官方 tests.py 的 5 组官方测试数据（按各题输入格式编码）；
隐藏用例由固定种子生成，期望输出一律由参考解在判题沙箱实跑回填（fill_outputs.ts，参考解
只存 .staging/6-006-refs/，不进公开仓库）。题目 id 与 course.json 的作业条目（hw01..hw05）对应。

用法：python3 scripts/courses/6-006/gen_assignments.py [hw-id ...]
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PUB = ROOT / "content" / "oj" / "assignments" / "6-006"

OCW = "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/"
LICENSE = (
    "题目与模板代码改编自 MIT 6.006 Introduction to Algorithms 2020 春季官方 Problem Set"
    "（MIT OpenCourseWare，© MIT，CC BY-NC-SA 4.0 署名—非商业性使用—相同方式共享）；"
    "判题驱动与隐藏用例由海纳协会设计并实跑验证，仅供本校师生内部非商业学习交流使用。"
)

PACKS = {
    "hw01": {
        "id": "hw01", "item": "hw01", "repo": "assignment/hw01",
        "title": "作业 1：序列与链表（官方 Problem Set 0 + 1）",
        "source": OCW + "pages/assignments/",
        "intro": (
            "改编自官方 Problem Set 0 的 `count_long_subarray` 与 Problem Set 1 的 "
            "`Doubly_Linked_List_Seq` 模板题，对应[第 1 讲：算法与计算](/courses/6-006/learn/lec01)"
            "与[第 2 讲：数据结构与动态数组](/courses/6-006/learn/lec02)。"
            "官方模板代码与官方测试样例都在起始文件与用例里；隐藏用例更大更长（期望输出由参考解实跑得出）。"
            "官方书面题（渐近证明、接口设计）见条目链接中的题目与解答 PDF，建议至少读题。"
        ),
    },
    "hw02": {
        "id": "hw02", "item": "hw02", "repo": "assignment/hw02",
        "title": "作业 2：区间调度与字符串匹配（官方 Problem Set 2 + 3）",
        "source": OCW + "pages/assignments/",
        "intro": (
            "改编自官方 Problem Set 2 的 `satisfying_booking`（海狸订房：分治求满足请求的唯一预订表）"
            "与 Problem Set 3 的 `count_anagram_substrings`（滚动频次表数变位词子串），"
            "对应[第 3 讲：集合与排序](/courses/6-006/learn/lec03)、"
            "[第 4 讲：哈希](/courses/6-006/learn/lec04)与[第 5 讲：线性排序](/courses/6-006/learn/lec05)。"
            "公开用例取自官方 `tests.py`；隐藏用例规模更大。"
        ),
    },
    "hw03": {
        "id": "hw03", "item": "hw03", "repo": "assignment/hw03",
        "title": "作业 3：AVL 树与增广（官方 Problem Set 4）",
        "source": OCW + "pages/assignments/",
        "intro": (
            "改编自官方 Problem Set 4 的编程题「πz²a Optimization」：为集合 AVL 树（键值对版）"
            "增加前缀和增广（子问题和、最大前缀和与取得最大前缀和的键），"
            "再用它求最美披萨切片。起始文件里附有官方 `AVL_Tree.py` 与 `Set_AVL_Tree.py`（只读），"
            "对应[第 6 讲：二叉树（一）](/courses/6-006/learn/lec06)、"
            "[第 7 讲：二叉树（二）：AVL 树](/courses/6-006/learn/lec07)与"
            "[第 8 讲：二叉堆](/courses/6-006/learn/lec08)。"
        ),
    },
    "hw04": {
        "id": "hw04", "item": "hw04", "repo": "assignment/hw04",
        "title": "作业 4：最短路实战（官方 Problem Set 5 + 6）",
        "source": OCW + "pages/assignments/",
        "intro": (
            "改编自官方 Problem Set 5 的 `solve_tilt`（6.006 Tilt 倾斜迷宫：格局图上广度优先搜索）"
            "与 Problem Set 6 的 `johnson`（Johnson 全源最短路：Bellman-Ford 再赋权 + Dijkstra），"
            "对应[第 9 讲：广度优先搜索](/courses/6-006/learn/lec09)、"
            "[第 11 讲：加权最短路](/courses/6-006/learn/lec11)、"
            "[第 12 讲：Bellman-Ford 算法](/courses/6-006/learn/lec12)与"
            "[第 14 讲：全源最短路与 Johnson 算法](/courses/6-006/learn/lec14)。"
        ),
    },
    "hw05": {
        "id": "hw05", "item": "hw05", "repo": "assignment/hw05",
        "title": "作业 5：SRTBOT 动态规划（官方 Problem Set 7）",
        "source": OCW + "pages/assignments/",
        "intro": (
            "改编自官方 Problem Set 7 的 `short_company`（做空公司：「不跳天」的最长严格递减价格"
            "子序列动态规划），对应[第 15 讲：动态规划（一）](/courses/6-006/learn/lec15)与"
            "[第 18 讲：动态规划（四）](/courses/6-006/learn/lec18)。"
            "写代码前先把 SRTBOT 六步表（子问题、递推、求解顺序、基例、原问题、复杂度）填好。"
        ),
    },
}

# ================================================================ 题目元数据（题面中英逐段对照）

def L(lec, label):
    return [{"label": label, "href": "/courses/6-006/learn/" + lec}]


PROBLEMS = [
    # ---------------- hw01 ----------------
    {
        "pack": "hw01", "id": "count-long-subarray", "file": "count_long_subarray.py",
        "title": "第 1 题：最长递增子数组计数（PS0）",
        "titleEn": "Task 1: Counting Longest Increasing Subarrays (PS0)",
        "difficulty": "easy", "time_ms": 2000,
        "tags": ["数组", "线性扫描"],
        "knowledge": L("lec01", "第 1 讲：算法与计算"),
        "statement": (
            "给定一个由正整数组成的数组 $A$。**递增子数组**指 $A$ 中一段连续的区间 $A[i..j]$，"
            "满足 $A[i] < A[i+1] < \\dots < A[j]$（单元素也算）。请数出 $A$ 中**最长**的递增子数组共有几个。\n\n"
            "改编自官方 Problem Set 0 的 `count_long_subarray`：隐藏用例 $n \\le 10^5$，"
            "线性扫描即可，$O(n^2)$ 会超时。\n\n"
            "**输入**：第 1 行一个整数 $n$（$1 \\le n \\le 10^5$）；第 2 行 $n$ 个正整数 $A$。\n\n"
            "**输出**：一个整数——最长递增子数组的个数。"
        ),
        "statement_en": (
            "Given an array $A$ of positive integers. An **increasing subarray** is a contiguous "
            "range $A[i..j]$ with $A[i] < A[i+1] < \\dots < A[j]$ (a single element counts). "
            "Count how many **longest** increasing subarrays $A$ contains.\n\n"
            "Adapted from `count_long_subarray` of official Problem Set 0: hidden cases have "
            "$n \\le 10^5$, a single linear scan suffices, and $O(n^2)$ will time out.\n\n"
            "**Input**: line 1, an integer $n$ ($1 \\le n \\le 10^5$); line 2, $n$ positive integers $A$.\n\n"
            "**Output**: one integer — the number of longest increasing subarrays."
        ),
        "hints": [
            "一次从左到右的扫描就能同时维护「当前递增段长度」与「历史最长段」——只看相邻两个元素的大小关系。",
            "维护三个量：当前段长 $run$、历史最长 $best$、达到 $best$ 的段数 $count$；若 $A[i] > A[i-1]$ 则 $run$ 加一，否则 $run$ 重置为 $1$。",
            "更新 $run$ 后：若 $run > best$ 则 $best \\leftarrow run$、$count \\leftarrow 1$；若 $run = best$ 则 $count$ 加一；输出 $count$。",
        ],
    },
    {
        "pack": "hw01", "id": "doubly-linked-list-basic", "file": "doubly_linked_basic.py",
        "title": "第 2 题：双向链表序列——端点操作（PS1 (a)）",
        "titleEn": "Task 2: Doubly Linked-List Sequence — Endpoint Operations (PS1 (a))",
        "difficulty": "medium", "time_ms": 2000,
        "tags": ["链表", "数据结构"],
        "knowledge": L("lec02", "第 2 讲：数据结构与动态数组"),
        "statement": (
            "在官方 `Doubly_Linked_List_Seq` 类中实现四个端点操作：`insert_first(x)`、`insert_last(x)`、"
            "`delete_first()`、`delete_last()`，每个都要 $O(1)$。节点带 `prev` 与 `next` 双指针，"
            "链表维护 `head` 与 `tail` 两个指针、不维护长度（官方约定）。\n\n"
            "判题按指令序列模拟：每条删除指令输出被删除的元素值，全部指令执行完后输出链表内容。\n\n"
            "改编自官方 Problem Set 1 第 1-4 题的第 (a) 部分；保证任何删除指令执行时链表非空。\n\n"
            "**输入**：第 1 行 $q$（$1 \\le q \\le 2\\times10^4$）；随后 $q$ 行指令，每行是 "
            "`insert_first x`、`insert_last x`、`delete_first`、`delete_last` 之一。\n\n"
            "**输出**：每条删除指令输出一行被删除的元素值；最后一行输出最终链表的全部元素，空格分隔（空链表输出空行）。"
        ),
        "statement_en": (
            "Implement the four endpoint operations of the official `Doubly_Linked_List_Seq` class: "
            "`insert_first(x)`, `insert_last(x)`, `delete_first()`, `delete_last()`, each in $O(1)$. "
            "Nodes carry both `prev` and `next` pointers; the list keeps `head` and `tail` but no length "
            "(per the official convention).\n\n"
            "The judge simulates a command sequence: every delete command prints the removed item, and after "
            "all commands the list contents are printed.\n\n"
            "Adapted from part (a) of official Problem Set 1, Problem 1-4; the list is guaranteed non-empty "
            "whenever a delete command executes.\n\n"
            "**Input**: line 1, $q$ ($1 \\le q \\le 2\\times10^4$); then $q$ command lines, each one of "
            "`insert_first x`, `insert_last x`, `delete_first`, `delete_last`.\n\n"
            "**Output**: one line per delete command with the removed item; a final line with all items of the "
            "resulting list, space-separated (an empty list prints an empty line)."
        ),
        "hints": [
            "四个操作都只碰 `head` 与 `tail` 两个指针；先画图分清空表、单元素、一般三种情形再动手。",
            "插入时除了把新节点接到端点，还要更新旧端点的回指指针；单元素表插入后 `head` 与 `tail` 都要指向新节点。",
            "删除时若删后变空表，要把 `head` 与 `tail` 同时置 `None`；`delete_last` 与 `delete_first` 完全对称。",
        ],
    },
    {
        "pack": "hw01", "id": "doubly-linked-list-splice", "file": "doubly_linked_splice.py",
        "title": "第 3 题：双向链表序列——remove 与 splice（PS1 (b)(c)）",
        "titleEn": "Task 3: Doubly Linked-List Sequence — remove and splice (PS1 (b)(c))",
        "difficulty": "medium", "time_ms": 2000,
        "tags": ["链表", "数据结构"],
        "knowledge": L("lec02", "第 2 讲：数据结构与动态数组"),
        "statement": (
            "在第 2 题同一个类上继续实现两个 $O(1)$ 的整段操作（端点四个操作已在起始代码中给出）：\n\n"
            "- `remove(x1, x2)`：把链表 $L$ 中从节点 $x1$ 到 $x2$（含两端）的一整段摘下来，作为新的双向链表返回；\n"
            "- `splice(x, L2)`：把链表 $L2$ 整段接在 $L$ 的节点 $x$ 之后，操作后 $L2$ 变空。\n\n"
            "判题协议与官方 `tests.py` 完全一致：指令 `splice i n` 表示构造一条内容为 $0..n-1$ 的新链表 $L$，"
            "取当前链表从头数第 $i$ 个节点 $x1$，在其后拼接 $L$，然后按官方测试的方式反复摘除再拼回。"
            "删除指令照常输出被删除的元素，最后输出链表内容。\n\n"
            "改编自官方 Problem Set 1 第 1-4 题的第 (b)(c) 部分；保证 `splice` 指令执行时链表至少有两个元素且 $i$ 合法。\n\n"
            "**输入**：第 1 行 $q$；随后 $q$ 行指令：`insert_first x`、`insert_last x`、`delete_first`、"
            "`delete_last`、`splice i n`。\n\n"
            "**输出**：每条删除指令一行被删除的元素值；最后一行输出最终链表全部元素，空格分隔。"
        ),
        "statement_en": (
            "On the same class as Task 2, implement two further $O(1)$ block operations "
            "(the four endpoint operations are given in the starter code):\n\n"
            "- `remove(x1, x2)`: detach the whole segment of $L$ from node $x1$ through node $x2$ (inclusive) "
            "and return it as a new doubly linked list;\n"
            "- `splice(x, L2)`: insert the entire list $L2$ right after node $x$ of $L$; afterwards $L2$ is empty.\n\n"
            "The judging protocol mirrors official `tests.py` exactly: the command `splice i n` builds a fresh list "
            "$L$ holding $0..n-1$, takes the $i$-th node $x1$ from the head of the current list, splices $L$ in "
            "after $x1$, then repeatedly removes and splices back exactly as the official tests do. Delete commands "
            "print removed items as before; the final list is printed at the end.\n\n"
            "Adapted from parts (b)(c) of official Problem Set 1, Problem 1-4; whenever a `splice` command runs, the "
            "list has at least two items and $i$ is valid.\n\n"
            "**Input**: line 1, $q$; then $q$ command lines: `insert_first x`, `insert_last x`, `delete_first`, "
            "`delete_last`, `splice i n`.\n\n"
            "**Output**: one line per delete command with the removed item; a final line with all items of the "
            "resulting list, space-separated."
        ),
        "hints": [
            "两个操作都只改边界处的指针：先把要断开/接上的四条指针画清楚，再一次性赋值。",
            "`remove` 的边界：$x1$ 可能是 `head`、$x2$ 可能是 `tail`，分四种情形处理；摘下的段要把两端指针置 `None`。",
            "`splice` 空表直接返回；否则接好 `L2.head.prev` 与 `L2.tail.next`，再把 `x` 的后继与新表头、旧表尾与新表头连上，最后把 `L2` 的 `head`/`tail` 置 `None`。",
        ],
    },
    # ---------------- hw02 ----------------
    {
        "pack": "hw02", "id": "satisfying-booking", "file": "satisfying_booking.py",
        "title": "第 4 题：海狸订房——满足请求的预订表（PS2）",
        "titleEn": "Task 4: Beaver Bookings — the Satisfying Booking Schedule (PS2)",
        "difficulty": "medium", "time_ms": 4000,
        "tags": ["分治", "排序", "区间调度"],
        "knowledge": L("lec03", "第 3 讲：集合与排序"),
        "statement": (
            "海狸 Tim 在为「Tim Talks」讲座系列排房间：一条演讲请求是二元组 $(s, t)$（$s < t$，正整数时刻）。"
            "一条房间预订是三元组 $(k, s, t)$：在 $[s, t)$ 内订 $k > 0$ 个房间。"
            "**满足请求集合 $R$ 的预订表**是一个有序的预订序列，满足：任意两条预订互不重叠"
            "（区间端点可相等）、起始时间严格递增、且相邻两条预订的房间数不同；"
            "它恰好为每段时刻预订「足够且刚好」的房间数。可以证明，给定 $R$，满足 $R$ 的预订表是**唯一**的。\n\n"
            "请实现 `satisfying_booking(R)`，输出这个唯一的预订表。改编自官方 Problem Set 2 的第 2-5 题"
            "（Beaver Bookings）；隐藏用例 $|R| \\le 1.5\\times10^4$，需要 $O(|R|\\log |R|)$。\n\n"
            "**输入**：第 1 行 $m$（$1 \\le m \\le 1.5\\times10^4$）；随后 $m$ 行，每行两个正整数 $s\\ t$，"
            "表示一条请求 $(s, t)$，$s < t$。\n\n"
            "**输出**：满足请求的预订表，每行三个数 $k\\ s\\ t$，按时间顺序。"
        ),
        "statement_en": (
            "Tim the Beaver is scheduling rooms for the Tim Talks lecture series: a talk request is a pair "
            "$(s, t)$ ($s < t$, positive integer times). A room booking is a triple $(k, s, t)$: reserving "
            "$k > 0$ rooms over $[s, t)$. The **booking schedule satisfying a request set $R$** is an ordered "
            "tuple of bookings such that: every pair of bookings is disjoint (endpoints may touch), start times "
            "strictly increase, and every adjacent pair of books reserves a different number of rooms; it books "
            "exactly enough rooms to host all talks at every moment. One can show that, given $R$, the satisfying "
            "booking schedule is **unique**.\n\n"
            "Implement `satisfying_booking(R)` returning that unique schedule. Adapted from Problem 2-5 "
            "(Beaver Bookings) of official Problem Set 2; hidden cases have $|R| \\le 1.5\\times10^4$ and need "
            "$O(|R|\\log |R|)$.\n\n"
            "**Input**: line 1, $m$ ($1 \\le m \\le 1.5\\times10^4$); then $m$ lines, each with two positive "
            "integers $s\\ t$ for a request $(s, t)$, $s < t$.\n\n"
            "**Output**: the satisfying booking schedule, one triple $k\\ s\\ t$ per line, in time order."
        ),
        "hints": [
            "模仿归并排序：把 $R$ 平分两半，递归求出各自的预订表，再按时间归并——合并两份「部分预订表」就是官方 (a) 问。",
            "归并时维护当前时刻 $x$ 与两份表的下标 $i_1, i_2$，共五种情形：一边耗尽；两边都不覆盖 $x$（推进 $x$）；只有一边覆盖（截到它的终点或另一边的起点）；两边都覆盖（房间数相加，截到较早终点）。",
            "归并完成后扫一遍，把相邻且房间数相同的预订合并成一条；递归基例：单条请求 $(s,t)$ 的预订表是 $((1, s, t))$。",
        ],
    },
    {
        "pack": "hw02", "id": "count-anagram-substrings", "file": "count_anagram.py",
        "title": "第 5 题：变位词子串计数（PS3）",
        "titleEn": "Task 5: Counting Anagram Substrings (PS3)",
        "difficulty": "medium", "time_ms": 4000,
        "tags": ["哈希", "字符串", "滑动窗口"],
        "knowledge": L("lec04", "第 4 讲：哈希"),
        "statement": (
            "给定文本 $T$ 与 $q$ 个**等长**（长度 $k$）的模式串 $S_i$。$S_i$ 的一个**变位词子串**出现是指："
            "$T$ 中某个长度为 $k$ 的子串恰好是 $S_i$ 中字符的一个排列（出现位置不同即计为不同次）。"
            "请对每个 $S_i$ 数出它在 $T$ 中的变位词子串出现次数。\n\n"
            "改编自官方 Problem Set 3 的 `count_anagram_substrings`（Anagram Tweets）；"
            "隐藏用例 $|T| \\le 1.2\\times10^5$，需要对每个长度为 $k$ 的窗口用 $O(1)$ 更新哈希键。\n\n"
            "**输入**：第 1 行文本 $T$（小写字母）；第 2 行两个整数 $k\\ q$；随后 $q$ 行，每行一个长度为 $k$ 的模式串。\n\n"
            "**输出**：$q$ 行，每行一个整数——对应模式的变位词子串出现次数。"
        ),
        "statement_en": (
            "Given a text $T$ and $q$ patterns $S_i$ all of the same length $k$. An occurrence of an **anagram "
            "substring** of $S_i$ is a length-$k$ substring of $T$ that is a permutation of the characters of "
            "$S_i$ (different positions count as different occurrences). For each $S_i$, count its anagram "
            "substring occurrences in $T$.\n\n"
            "Adapted from `count_anagram_substrings` (Anagram Tweets) of official Problem Set 3; hidden cases "
            "have $|T| \\le 1.2\\times10^5$ and require updating the hash key of each length-$k$ window in $O(1)$.\n\n"
            "**Input**: line 1, the text $T$ (lowercase letters); line 2, two integers $k\\ q$; then $q$ lines, "
            "each a pattern of length $k$.\n\n"
            "**Output**: $q$ lines, each the anagram substring count for the corresponding pattern."
        ),
        "hints": [
            "两个长度为 $k$ 的窗口只差「滑出一个字符、滑入一个字符」——26 维字符频次表每步只要两处加减。",
            "把每个窗口的频次表（元组）作为字典键，扫一遍 $T$ 统计每个频次出现多少次；查询时算出模式串自己的频次表再查字典。",
            "`ord(c) - ord('a')` 把字符映到 $[0, 26)$；注意窗口从下标 $k-1$ 起才有效，$k > |T|$ 时所有计数为 $0$（本题数据保证 $k < |T|$）。",
        ],
    },
    # ---------------- hw03 ----------------
    {
        "pack": "hw03", "id": "avl-prefix-max", "file": "avl_prefix.py",
        "title": "第 6 题：集合 AVL 的前缀和增广——max_prefix（PS4 (b)）",
        "titleEn": "Task 6: Prefix-Sum Augmentation on a Set AVL — max_prefix (PS4 (b))",
        "difficulty": "hard", "time_ms": 4000,
        "tags": ["AVL 树", "增广", "前缀和"],
        "knowledge": L("lec07", "第 7 讲：二叉树（二）：AVL 树"),
        "statement": (
            "起始代码附带官方 `avl_tree.py` 与 `set_avl_tree.py`（只读，提供完整的 AVL 树与集合 AVL 实现，"
            "支持键值对）。请按官方 PS4「πz²a Optimization」第 (b) 问增广这棵树：每个节点额外维护三个子树量——"
            "子树价值和 `sum`、子树最大前缀和 `max_prefix`、以及取得该最大前缀和的键 `max_prefix_key`，"
            "使树级操作 `max_prefix()` 在最坏 $O(1)$ 时间返回 $(k, s)$：$k$ 是树中某个使前缀和"
            "$\\text{prefix}(k) = \\sum_{x.key \\le k} x.val$ 最大的键，$s$ 即该最大前缀和。\n\n"
            "约定：插入的键互异（与官方设定一致）；判题指令驱动——`+ k v` 插入键值对 $(k, v)$，"
            "`?` 查询并输出当前树的最大前缀和 $s$。改编自官方 Problem Set 4 第 4-6 题的第 (b) 部分。\n\n"
            "**输入**：第 1 行 $q$（$2 \\le q \\le 3\\times10^4$）；随后 $q$ 行指令：`+ k v` 或 `?`；"
            "保证任何 `?` 之前至少插入过一个键值对。\n\n"
            "**输出**：每个 `?` 一行，输出当前最大前缀和 $s$。"
        ),
        "statement_en": (
            "The starter code ships the official `avl_tree.py` and `set_avl_tree.py` (read-only; the full AVL "
            "and set-AVL implementations supporting key-value items). Following part (b) of the πz²a Optimization "
            "problem from official PS4, augment the tree: every node additionally maintains three subtree "
            "quantities — the subtree value sum `sum`, the subtree maximum prefix sum `max_prefix`, and a key "
            "`max_prefix_key` attaining it — so that the tree-level operation `max_prefix()` returns, in worst-case "
            "$O(1)$, a pair $(k, s)$ where $k$ is a key of the tree maximizing the prefix sum "
            "$\\text{prefix}(k) = \\sum_{x.key \\le k} x.val$ and $s$ is that maximum.\n\n"
            "Keys are guaranteed distinct (matching the official assumption); the judge drives the tree with "
            "commands — `+ k v` inserts the key-value pair $(k, v)$, and `?` queries and prints the current "
            "maximum prefix sum $s$. Adapted from part (b) of Problem 4-6, official Problem Set 4.\n\n"
            "**Input**: line 1, $q$ ($2 \\le q \\le 3\\times10^4$); then $q$ command lines: `+ k v` or `?`; "
            "at least one pair is inserted before any `?`.\n\n"
            "**Output**: for each `?`, one line with the current maximum prefix sum $s$."
        ),
        "hints": [
            "三个增广量都能由节点自身与左右孩子在 $O(1)$ 内算出——这正是它们能随 AVL 旋转维护的原因；把维护写在 `subtree_update` 里即可，旋转代码不用动。",
            "$sum = left.sum + val + right.sum$；$max\\_prefix = \\max(left.max\\_prefix,\\ left.sum + val,\\ left.sum + val + right.max\\_prefix)$；按三个候选谁最大分别取 `max_prefix_key` 为左子树的键、自身键、右子树的键。",
            "不存在的孩子按 $0$（对 $sum$）或 $-\\infty$（对 $max\\_prefix$）处理；`max_prefix()` 直接读根节点的两个增广字段。",
        ],
    },
    {
        "pack": "hw03", "id": "tastiest-slice", "file": "tastiest_slice.py",
        "title": "第 7 题：最美披萨切片（PS4）",
        "titleEn": "Task 7: The Tastiest Pizza Slice (PS4)",
        "difficulty": "hard", "time_ms": 4000,
        "tags": ["AVL 树", "增广", "最优化"],
        "knowledge": L("lec07", "第 7 讲：二叉树（二）：AVL 树"),
        "statement": (
            "一张半径 $z$ 的圆形披萨上有 $n$ 个配料，配料 $i$ 位于整数坐标 $(x_i, y_i)$（坐标互异），"
            "美味值为整数 $t_i$（可负）。选一个点 $(X, Y)$，从它向正下方与正左方各切一刀，取两刀之间的那一角"
            "（满足 $x_i \\le X$ 且 $y_i \\le Y$ 的全部配料），其美味值为这些配料 $t_i$ 之和。"
            "官方保证存在美味值为正的切片，求最大美味值 $T$。\n\n"
            "按官方第 (c) 问的算法实现 `tastiest_slice(toppings)`（返回三元组 $(X, Y, T)$，判题只校验 $T$；"
            "驱动会按官方检查口径验证你返回的 $(X, Y)$ 与 $T$ 自洽后输出 $T$）。"
            "改编自官方 Problem Set 4 第 4-6 题的 (b)(c)(d) 部分；隐藏用例 $n \\le 6000$，需要 $O(n \\log n)$。\n\n"
            "**输入**：第 1 行 $n$；随后 $n$ 行，每行三个整数 $x\\ y\\ t$。\n\n"
            "**输出**：一个整数 $T$——最大切片美味值。"
        ),
        "statement_en": (
            "A round pizza of radius $z$ carries $n$ toppings; topping $i$ sits at integer coordinates "
            "$(x_i, y_i)$ (all distinct) with integer tastiness $t_i$ (possibly negative). Pick a point $(X, Y)$ "
            "and cut straight down and straight left from it, taking the slice containing exactly the toppings "
            "with $x_i \\le X$ and $y_i \\le Y$; its tastiness is the sum of their $t_i$. The input guarantees a "
            "slice of positive tastiness exists; find the maximum tastiness $T$.\n\n"
            "Implement `tastiest_slice(toppings)` with the official part-(c) algorithm (it returns a triple "
            "$(X, Y, T)$; only $T$ is judged — the driver validates your $(X, Y)$ against $T$ exactly as the "
            "official checker does, then prints $T$). Adapted from parts (b)(c)(d) of Problem 4-6, official "
            "Problem Set 4; hidden cases have $n \\le 6000$ and need $O(n \\log n)$.\n\n"
            "**Input**: line 1, $n$; then $n$ lines, each three integers $x\\ y\\ t$.\n\n"
            "**Output**: one integer $T$ — the maximum slice tastiness."
        ),
        "hints": [
            "先按 $x$ 从小到大排序，逐个把配料 $(y_i, t_i)$ 插入「键为 $y$、值为 $t$」的集合 AVL——这样任一时刻树里恰好是 $x \\le X$ 的全部配料。",
            "对每个 $X=x_i$，最优的 $Y$ 由 `max_prefix()` 给出：最大前缀和就是「该列之下」能取到的最大美味值；对每一列取最大即全局答案。",
            "复杂度：排序 $O(n\\log n)$ + $n$ 次 $O(\\log n)$ 插入与 $O(1)$ 查询；第 6 题的增广直接复用。",
        ],
    },
    # ---------------- hw04 ----------------
    {
        "pack": "hw04", "id": "solve-tilt", "file": "solve_tilt.py",
        "title": "第 8 题：6.006 Tilt 倾斜迷宫（PS5）",
        "titleEn": "Task 8: 6.006 Tilt (PS5)",
        "difficulty": "hard", "time_ms": 4000,
        "tags": ["广度优先搜索", "状态空间搜索"],
        "knowledge": L("lec09", "第 9 讲：广度优先搜索"),
        "statement": (
            "6.006 Tilt 是在 $n \\times n$ 棋盘上玩的解谜游戏：格子是 `#`（固定障碍）、`o`（可滑动滑块）或 "
            "`.`（空）。一次「倾斜」把棋盘朝上、下、左、右之一方向倾倒，所有滑块在该方向上滑到撞上棋盘边缘、"
            "障碍或另一个滑块为止。给定初始棋盘 $B$ 与目标格 $t$，求把一个滑块送进目标格的**最少**移动次数；"
            "无解时函数应返回 `None`。\n\n"
            "判题按官方口径重放：驱动对你返回的移动序列逐个执行官方 `move()`，验证目标格是否出现滑块，"
            "并输出移动次数（移动序列必须是最短的；无解输出 $-1$）。"
            "改编自官方 Problem Set 5 第 5-6 题的 (c)(d) 部分（6.006 Tilt）。\n\n"
            "**输入**：第 1 行 $n$（$2 \\le n \\le 7$）；随后 $n$ 行棋盘，每行 $n$ 个字符；最后一行两个整数 "
            "$x_t\\ y_t$（列、行，从 0 起）。\n\n"
            "**输出**：最少移动次数；无解输出 $-1$。"
        ),
        "statement_en": (
            "6.006 Tilt is a puzzle on an $n \\times n$ board whose cells are `#` (fixed obstacles), `o` "
            "(movable sliders) or `.` (empty). A tilt move tips the board in one of the four cardinal directions, "
            "sliding every slider maximally in that direction until it hits the board edge, an obstacle, or "
            "another slider. Given a starting board $B$ and a target square $t$, find the **fewest** moves that "
            "bring a slider onto $t$; if impossible, the function should return `None`.\n\n"
            "The judge replays per the official checker: the driver applies your returned move sequence with the "
            "official `move()` one by one, checks whether a slider occupies the target square, and prints the "
            "number of moves (the sequence must be shortest; unsolvable prints $-1$). Adapted from parts "
            "(c)(d) of Problem 5-6, official Problem Set 5 (6.006 Tilt).\n\n"
            "**Input**: line 1, $n$ ($2 \\le n \\le 7$); then $n$ board lines of $n$ characters; a final line with "
            "two integers $x_t\\ y_t$ (column, row, 0-indexed).\n\n"
            "**Output**: the fewest number of moves; $-1$ if unsolvable."
        ),
        "hints": [
            "把「棋盘格局」整体当作搜索状态：从初始格局出发，每个状态至多 4 个后继（四方向各倾斜一次），边权都是 1。",
            "用元组嵌元组（`tuple(tuple(row))`）做字典键，已访问集合即可去重；目标判定是格局中目标格为 `o`。最短路用广度优先搜索。",
            "初始格局若已经有滑块在目标格，答案是 0；搜索完整个可达状态空间仍未命中则返回 `None`——滑块至多 $s$ 个、格子至多 49 个，状态数有限。",
        ],
    },
    {
        "pack": "hw04", "id": "johnson-apsp", "file": "johnson.py",
        "title": "第 9 题：Johnson 全源最短路（PS6）",
        "titleEn": "Task 9: Johnson's All-Pairs Shortest Paths (PS6)",
        "difficulty": "hard", "time_ms": 6000,
        "tags": ["最短路", "Bellman-Ford", "Dijkstra"],
        "knowledge": L("lec14", "第 14 讲：全源最短路与 Johnson 算法"),
        "statement": (
            "给定 $n$ 个顶点（编号 $0..n-1$）与 $m$ 条**有向**带权边 $(u, v, w)$（权可负），"
            "求每一对顶点之间的最短路长度 $D[u][v]$；不可达记为 $\\text{INF} = 99999$；"
            "若图中存在负权环，整个函数应返回 `None`。\n\n"
            "起始代码附带官方 `bellman_ford`、`dijkstra` 与 `PriorityQueue`（只读，来自官方研习课 R12/R13），"
            "请实现 `johnson(n, S)`。改编自官方 Problem Set 6 的 `johnson`；隐藏用例 $n \\le 50$，需要 "
            "$O(VE + V^2\\log V)$ 量级（官方提供的优先队列实现够用）。\n\n"
            "**输入**：第 1 行两个整数 $n\\ m$；随后 $m$ 行，每行三个整数 $u\\ v\\ w$。\n\n"
            "**输出**：若存在负权环，输出一行 `None`；否则输出 $n$ 行，每行 $n$ 个数（空格分隔），"
            "第 $u$ 行第 $v$ 个数即 $D[u][v]$，对角线为 $0$。"
        ),
        "statement_en": (
            "Given $n$ vertices (numbered $0..n-1$) and $m$ **directed** weighted edges $(u, v, w)$ (weights may "
            "be negative), compute the all-pairs shortest path lengths $D[u][v]$; unreachable pairs read as "
            "$\\text{INF} = 99999$; if the graph contains a negative-weight cycle, the function should return "
            "`None`.\n\n"
            "The starter code ships the official `bellman_ford`, `dijkstra` and `PriorityQueue` (read-only, from "
            "official recitations R12/R13); implement `johnson(n, S)`. Adapted from `johnson` of official "
            "Problem Set 6; hidden cases have $n \\le 50$ and need about $O(VE + V^2\\log V)$ (the provided "
            "priority queue is fast enough).\n\n"
            "**Input**: line 1, two integers $n\\ m$; then $m$ lines, each three integers $u\\ v\\ w$.\n\n"
            "**Output**: if a negative cycle exists, one line `None`; otherwise $n$ lines of $n$ numbers "
            "(space-separated) — entry $v$ of row $u$ is $D[u][v]$, with zeros on the diagonal."
        ),
        "hints": [
            "加一个到所有点连 0 权边的虚拟源点，从它跑一次 Bellman-Ford 得到每个点的势 $h(v)$（有负环则返回 `None`）。",
            "把每条边重赋权 $w'(u,v) = w(u,v) + h(u) - h(v)$，重赋权后所有边权非负且任意 $u \\to v$ 路径长度恰好平移 $h(u)-h(v)$。",
            "对每个源点跑一次 Dijkstra，把得到的距离还原 $d(u,v) = d'(u,v) - h(u) + h(v)$；不可达保持 INF；注意虚拟点不进输出矩阵。",
        ],
    },
    # ---------------- hw05 ----------------
    {
        "pack": "hw05", "id": "short-company", "file": "short_company.py",
        "title": "第 10 题：做空公司——不跳天的最长递减子序列（PS7）",
        "titleEn": "Task 10: Shorting Stocks — No-Skip Decreasing Subsequence (PS7)",
        "difficulty": "hard", "time_ms": 4000,
        "tags": ["动态规划", "子序列"],
        "knowledge": L("lec18", "第 18 讲：动态规划（四）"),
        "statement": (
            "收集了 $s$ 家公司（名字 $C$ 中给出）连续 $n$ 天的股价：公司 $c_i$ 的价格序列 $P_i$ 有 $nk$ 个"
            "正整数，下标 $kj..kj+k-1$ 的价格发生在第 $j$ 天。一家公司的**做空值**是它的价格序列里"
            "**最长严格递减子序列**的长度，且该子序列**不能跳天**：若它用了第 $i$ 天与第 $j$ 天（$i < j$）"
            "的价格，则第 $i$ 到第 $j$ 天中间每一天都至少要用一个价格。\n\n"
            "实现官方 `short_company(C, P, n, k)`：返回做空值最大的公司 $c$（并列时取 $C$ 中最靠前的，"
            "与官方解一致）与它的一条最长不跳天严格递减子序列 $S$。判题驱动按官方检查口径校验 $S$ 合法后，"
            "输出公司名与 $S$ 的长度。改编自官方 Problem Set 7 第 7-5 题；隐藏用例 $s \\le 10$、"
            "$nk \\le 250$，需要官方的 $O(snk^2)$ 动态规划。\n\n"
            "**输入**：第 1 行三个整数 $s\\ n\\ k$；随后 $s$ 行，每行一个公司名（可含空格）；"
            "再 $s$ 行，每行 $nk$ 个正整数。\n\n"
            "**输出**：两行——第一行公司名，第二行该公司最长不跳天递减子序列的长度。"
        ),
        "statement_en": (
            "Stock prices of $s$ companies (named in $C$) were collected over $n$ consecutive days: company "
            "$c_i$'s price sequence $P_i$ holds $nk$ positive integers, with indices $kj..kj+k-1$ occurring on "
            "day $j$. A company's **shorting value** is the length of its **longest strictly decreasing "
            "subsequence** of prices that **does not skip days**: if it uses prices from days $i$ and $j$ "
            "($i < j$), it must use at least one price from every day in between.\n\n"
            "Implement the official `short_company(C, P, n, k)`: return the company $c$ with the highest "
            "shorting value (ties resolved to the earliest in $C$, matching the official solution) together "
            "with one longest strictly decreasing no-skip subsequence $S$ of its prices. The judge driver "
            "validates $S$ per the official checker, then prints the company name and $|S|$. Adapted from "
            "Problem 7-5, official Problem Set 7; hidden cases have $s \\le 10$, $nk \\le 250$, and need the "
            "official $O(snk^2)$ dynamic program.\n\n"
            "**Input**: line 1, three integers $s\\ n\\ k$; then $s$ lines, each a company name (may contain "
            "spaces); then $s$ lines, each with $nk$ positive integers.\n\n"
            "**Output**: two lines — the company name, then the length of its longest strictly decreasing "
            "no-skip subsequence."
        ),
        "hints": [
            "对一家公司定义子问题 $x(j)$：以价格下标 $j$ 结尾（且包含 $P[j]$）的最长不跳天递减子序列的长度；答案是 $\\max_j x(j)$。",
            "递推的关键在「下一个价格可以在同一天里靠后的位置，也可以在第二天」：$x(j) = 1 + \\max(\\{x(d) : j < d \\le f(j),\\ P[j] > P[d]\\} \\cup \\{0\\})$，其中 $f(j)$ 是同日剩余下标与整个次日的并集上界。",
            "自后向前填表即可保证 $x(d)$ 先于 $x(j)$ 就绪；记父指针回溯出 $S$；每家公司 $O(nk^2)$，共 $O(snk^2)$。",
        ],
    },
]

# ================================================================ 官方公开用例（数据由官方 tests.py 程序化提取后注入）
OFFICIAL = json.loads(r"""{
 "count-long-subarray": [
  [
   2,
   2,
   4,
   1,
   4
  ],
  [
   7,
   8,
   5,
   7,
   7,
   3,
   2,
   8
  ],
  [
   7,
   7,
   9,
   1,
   2,
   11,
   9,
   6,
   2,
   8,
   9
  ],
  [
   4,
   18,
   10,
   8,
   13,
   16,
   18,
   1,
   9,
   6,
   11,
   13,
   12,
   5,
   7,
   17,
   13,
   3
  ],
  [
   11,
   16,
   10,
   19,
   20,
   18,
   3,
   19,
   2,
   1,
   8,
   17,
   7,
   13,
   1,
   11,
   1,
   18,
   19,
   9,
   7,
   19,
   24,
   2,
   12
  ]
 ],
 "doubly-linked-list-basic": [
  [
   [
    "insert_last",
    3
   ],
   [
    "insert_first",
    2
   ],
   [
    "insert_last",
    8
   ],
   [
    "insert_first",
    2
   ],
   [
    "insert_last",
    9
   ],
   [
    "insert_first",
    7
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "splice/remove",
    1,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ]
  ],
  [
   [
    "insert_first",
    11
   ],
   [
    "insert_first",
    7
   ],
   [
    "insert_first",
    11
   ],
   [
    "insert_last",
    10
   ],
   [
    "insert_first",
    18
   ],
   [
    "insert_first",
    9
   ],
   [
    "insert_last",
    5
   ],
   [
    "insert_first",
    25
   ],
   [
    "insert_first",
    11
   ],
   [
    "insert_first",
    12
   ],
   [
    "delete_first"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "splice/remove",
    2,
    2
   ],
   [
    "splice/remove",
    3,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ]
  ],
  [
   [
    "insert_first",
    39
   ],
   [
    "insert_first",
    59
   ],
   [
    "insert_last",
    59
   ],
   [
    "insert_first",
    52
   ],
   [
    "insert_first",
    21
   ],
   [
    "insert_last",
    53
   ],
   [
    "insert_first",
    61
   ],
   [
    "insert_first",
    58
   ],
   [
    "insert_last",
    49
   ],
   [
    "insert_last",
    30
   ],
   [
    "insert_last",
    19
   ],
   [
    "insert_first",
    25
   ],
   [
    "insert_first",
    59
   ],
   [
    "insert_last",
    33
   ],
   [
    "insert_first",
    33
   ],
   [
    "insert_last",
    42
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "splice/remove",
    2,
    4
   ],
   [
    "splice/remove",
    5,
    4
   ],
   [
    "splice/remove",
    6,
    4
   ],
   [
    "splice/remove",
    1,
    4
   ],
   [
    "splice/remove",
    6,
    4
   ]
  ],
  [
   [
    "insert_first",
    64
   ],
   [
    "insert_last",
    45
   ],
   [
    "insert_last",
    10
   ],
   [
    "insert_first",
    70
   ],
   [
    "insert_last",
    25
   ],
   [
    "insert_first",
    48
   ],
   [
    "insert_first",
    26
   ],
   [
    "insert_last",
    27
   ],
   [
    "insert_last",
    96
   ],
   [
    "insert_last",
    90
   ],
   [
    "insert_last",
    64
   ],
   [
    "insert_last",
    8
   ],
   [
    "insert_first",
    65
   ],
   [
    "insert_first",
    34
   ],
   [
    "insert_last",
    20
   ],
   [
    "insert_last",
    31
   ],
   [
    "insert_last",
    84
   ],
   [
    "insert_last",
    76
   ],
   [
    "insert_last",
    73
   ],
   [
    "insert_last",
    39
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "splice/remove",
    4,
    5
   ],
   [
    "splice/remove",
    2,
    5
   ],
   [
    "splice/remove",
    7,
    5
   ],
   [
    "splice/remove",
    7,
    5
   ],
   [
    "splice/remove",
    4,
    5
   ]
  ],
  [
   [
    "insert_last",
    105
   ],
   [
    "insert_first",
    105
   ],
   [
    "insert_first",
    142
   ],
   [
    "insert_last",
    130
   ],
   [
    "insert_last",
    83
   ],
   [
    "insert_last",
    75
   ],
   [
    "insert_last",
    78
   ],
   [
    "insert_last",
    83
   ],
   [
    "insert_last",
    82
   ],
   [
    "insert_first",
    49
   ],
   [
    "insert_first",
    117
   ],
   [
    "insert_last",
    75
   ],
   [
    "insert_last",
    122
   ],
   [
    "insert_first",
    99
   ],
   [
    "insert_first",
    14
   ],
   [
    "insert_last",
    6
   ],
   [
    "insert_first",
    17
   ],
   [
    "insert_last",
    103
   ],
   [
    "insert_last",
    101
   ],
   [
    "insert_last",
    142
   ],
   [
    "insert_last",
    62
   ],
   [
    "insert_last",
    85
   ],
   [
    "insert_first",
    47
   ],
   [
    "insert_last",
    82
   ],
   [
    "delete_first"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "splice/remove",
    6,
    6
   ],
   [
    "splice/remove",
    9,
    6
   ],
   [
    "splice/remove",
    10,
    6
   ],
   [
    "splice/remove",
    8,
    6
   ],
   [
    "splice/remove",
    2,
    6
   ]
  ]
 ],
 "doubly-linked-list-splice": [
  [
   [
    "insert_last",
    3
   ],
   [
    "insert_first",
    2
   ],
   [
    "insert_last",
    8
   ],
   [
    "insert_first",
    2
   ],
   [
    "insert_last",
    9
   ],
   [
    "insert_first",
    7
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "splice/remove",
    1,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ]
  ],
  [
   [
    "insert_first",
    11
   ],
   [
    "insert_first",
    7
   ],
   [
    "insert_first",
    11
   ],
   [
    "insert_last",
    10
   ],
   [
    "insert_first",
    18
   ],
   [
    "insert_first",
    9
   ],
   [
    "insert_last",
    5
   ],
   [
    "insert_first",
    25
   ],
   [
    "insert_first",
    11
   ],
   [
    "insert_first",
    12
   ],
   [
    "delete_first"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "splice/remove",
    2,
    2
   ],
   [
    "splice/remove",
    3,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ],
   [
    "splice/remove",
    1,
    2
   ]
  ],
  [
   [
    "insert_first",
    39
   ],
   [
    "insert_first",
    59
   ],
   [
    "insert_last",
    59
   ],
   [
    "insert_first",
    52
   ],
   [
    "insert_first",
    21
   ],
   [
    "insert_last",
    53
   ],
   [
    "insert_first",
    61
   ],
   [
    "insert_first",
    58
   ],
   [
    "insert_last",
    49
   ],
   [
    "insert_last",
    30
   ],
   [
    "insert_last",
    19
   ],
   [
    "insert_first",
    25
   ],
   [
    "insert_first",
    59
   ],
   [
    "insert_last",
    33
   ],
   [
    "insert_first",
    33
   ],
   [
    "insert_last",
    42
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "splice/remove",
    2,
    4
   ],
   [
    "splice/remove",
    5,
    4
   ],
   [
    "splice/remove",
    6,
    4
   ],
   [
    "splice/remove",
    1,
    4
   ],
   [
    "splice/remove",
    6,
    4
   ]
  ],
  [
   [
    "insert_first",
    64
   ],
   [
    "insert_last",
    45
   ],
   [
    "insert_last",
    10
   ],
   [
    "insert_first",
    70
   ],
   [
    "insert_last",
    25
   ],
   [
    "insert_first",
    48
   ],
   [
    "insert_first",
    26
   ],
   [
    "insert_last",
    27
   ],
   [
    "insert_last",
    96
   ],
   [
    "insert_last",
    90
   ],
   [
    "insert_last",
    64
   ],
   [
    "insert_last",
    8
   ],
   [
    "insert_first",
    65
   ],
   [
    "insert_first",
    34
   ],
   [
    "insert_last",
    20
   ],
   [
    "insert_last",
    31
   ],
   [
    "insert_last",
    84
   ],
   [
    "insert_last",
    76
   ],
   [
    "insert_last",
    73
   ],
   [
    "insert_last",
    39
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "splice/remove",
    4,
    5
   ],
   [
    "splice/remove",
    2,
    5
   ],
   [
    "splice/remove",
    7,
    5
   ],
   [
    "splice/remove",
    7,
    5
   ],
   [
    "splice/remove",
    4,
    5
   ]
  ],
  [
   [
    "insert_last",
    105
   ],
   [
    "insert_first",
    105
   ],
   [
    "insert_first",
    142
   ],
   [
    "insert_last",
    130
   ],
   [
    "insert_last",
    83
   ],
   [
    "insert_last",
    75
   ],
   [
    "insert_last",
    78
   ],
   [
    "insert_last",
    83
   ],
   [
    "insert_last",
    82
   ],
   [
    "insert_first",
    49
   ],
   [
    "insert_first",
    117
   ],
   [
    "insert_last",
    75
   ],
   [
    "insert_last",
    122
   ],
   [
    "insert_first",
    99
   ],
   [
    "insert_first",
    14
   ],
   [
    "insert_last",
    6
   ],
   [
    "insert_first",
    17
   ],
   [
    "insert_last",
    103
   ],
   [
    "insert_last",
    101
   ],
   [
    "insert_last",
    142
   ],
   [
    "insert_last",
    62
   ],
   [
    "insert_last",
    85
   ],
   [
    "insert_first",
    47
   ],
   [
    "insert_last",
    82
   ],
   [
    "delete_first"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "delete_first"
   ],
   [
    "delete_last"
   ],
   [
    "delete_first"
   ],
   [
    "splice/remove",
    6,
    6
   ],
   [
    "splice/remove",
    9,
    6
   ],
   [
    "splice/remove",
    10,
    6
   ],
   [
    "splice/remove",
    8,
    6
   ],
   [
    "splice/remove",
    2,
    6
   ]
  ]
 ],
 "satisfying-booking": [
  [
   [
    2,
    19
   ],
   [
    17,
    18
   ],
   [
    12,
    25
   ],
   [
    5,
    15
   ],
   [
    9,
    11
   ]
  ],
  [
   [
    7,
    20
   ],
   [
    35,
    44
   ],
   [
    71,
    80
   ],
   [
    72,
    89
   ],
   [
    2,
    77
   ],
   [
    7,
    78
   ],
   [
    23,
    26
   ],
   [
    36,
    44
   ],
   [
    44,
    86
   ],
   [
    27,
    100
   ]
  ],
  [
   [
    32,
    89
   ],
   [
    112,
    390
   ],
   [
    163,
    247
   ],
   [
    50,
    75
   ],
   [
    107,
    385
   ],
   [
    62,
    276
   ],
   [
    82,
    312
   ],
   [
    18,
    104
   ],
   [
    136,
    351
   ],
   [
    72,
    170
   ],
   [
    151,
    356
   ],
   [
    104,
    175
   ],
   [
    65,
    161
   ],
   [
    215,
    345
   ],
   [
    60,
    179
   ],
   [
    182,
    269
   ],
   [
    101,
    212
   ],
   [
    159,
    278
   ],
   [
    73,
    144
   ],
   [
    216,
    242
   ]
  ],
  [
   [
    273,
    395
   ],
   [
    127,
    623
   ],
   [
    102,
    618
   ],
   [
    141,
    191
   ],
   [
    458,
    899
   ],
   [
    379,
    398
   ],
   [
    16,
    815
   ],
   [
    738,
    843
   ],
   [
    297,
    572
   ],
   [
    87,
    343
   ],
   [
    206,
    788
   ],
   [
    213,
    651
   ],
   [
    679,
    797
   ],
   [
    222,
    255
   ],
   [
    62,
    829
   ],
   [
    109,
    166
   ],
   [
    366,
    617
   ],
   [
    128,
    476
   ],
   [
    122,
    425
   ],
   [
    339,
    703
   ],
   [
    107,
    347
   ],
   [
    213,
    419
   ],
   [
    259,
    407
   ],
   [
    150,
    249
   ],
   [
    127,
    594
   ],
   [
    587,
    813
   ],
   [
    85,
    759
   ],
   [
    242,
    303
   ],
   [
    174,
    579
   ],
   [
    125,
    158
   ]
  ],
  [
   [
    214,
    1957
   ],
   [
    839,
    1997
   ],
   [
    465,
    2371
   ],
   [
    154,
    1369
   ],
   [
    950,
    1804
   ],
   [
    565,
    1715
   ],
   [
    1128,
    1816
   ],
   [
    58,
    1421
   ],
   [
    620,
    1623
   ],
   [
    948,
    1606
   ],
   [
    1034,
    2105
   ],
   [
    323,
    2320
   ],
   [
    1874,
    2171
   ],
   [
    335,
    537
   ],
   [
    969,
    2083
   ],
   [
    1072,
    2355
   ],
   [
    285,
    1975
   ],
   [
    127,
    137
   ],
   [
    257,
    1122
   ],
   [
    479,
    2317
   ],
   [
    1192,
    1325
   ],
   [
    106,
    1858
   ],
   [
    442,
    649
   ],
   [
    339,
    2483
   ],
   [
    587,
    2469
   ],
   [
    566,
    1022
   ],
   [
    1246,
    1753
   ],
   [
    708,
    2197
   ],
   [
    367,
    1190
   ],
   [
    110,
    1899
   ],
   [
    545,
    1745
   ],
   [
    1280,
    1375
   ],
   [
    1313,
    2323
   ],
   [
    703,
    1248
   ],
   [
    142,
    1869
   ],
   [
    265,
    1247
   ],
   [
    670,
    1395
   ],
   [
    362,
    1942
   ],
   [
    321,
    2455
   ],
   [
    548,
    897
   ],
   [
    553,
    605
   ],
   [
    880,
    2305
   ],
   [
    1519,
    1800
   ],
   [
    1536,
    1852
   ],
   [
    797,
    2450
   ],
   [
    496,
    2491
   ],
   [
    348,
    1444
   ],
   [
    1083,
    1315
   ],
   [
    396,
    1071
   ],
   [
    143,
    1757
   ]
  ]
 ],
 "count-anagram-substrings": [
  [
   "esleastealaslatet",
   [
    "tesla"
   ]
  ],
  [
   "lrldrrrllddrrlllrddd",
   [
    "ldl",
    "rld"
   ]
  ],
  [
   "kkkkkvvuvkvkkkvuuvkuukkuvvkukkvkkvuvukuk",
   [
    "vkuk",
    "uvku",
    "kukk"
   ]
  ],
  [
   "trhtrthtrthhhrtthrtrhhhtrrrhhrthrrrttrrttrthhrrrrtrtthhhhrrrtrtthrttthrthhthrhrh",
   [
    "rrrht",
    "tttrr",
    "rttrr",
    "rhrrr"
   ]
  ],
  [
   "hjjijjhhhihhjjhjjhijjihjjihijiiihhihjjjihjjiijjijjhhjijjiijhjihiijjiiiijhihihhiihhiiihhiijhhhiijhijj",
   [
    "jihjhj",
    "hhjiii",
    "ihjhhh",
    "jjjiji"
   ]
  ]
 ],
 "tastiest-slice": [
  [
   [
    -7,
    8,
    5
   ],
   [
    2,
    -4,
    3
   ],
   [
    7,
    10,
    -1
   ],
   [
    4,
    -3,
    9
   ],
   [
    -5,
    1,
    9
   ]
  ],
  [
   [
    15,
    -1,
    0
   ],
   [
    7,
    11,
    -7
   ],
   [
    20,
    -8,
    9
   ],
   [
    -16,
    -4,
    13
   ],
   [
    0,
    -11,
    18
   ],
   [
    19,
    -13,
    -8
   ],
   [
    16,
    1,
    -14
   ],
   [
    -14,
    -3,
    10
   ],
   [
    -7,
    13,
    1
   ],
   [
    6,
    -10,
    17
   ]
  ],
  [
   [
    3,
    11,
    30
   ],
   [
    -25,
    -8,
    16
   ],
   [
    -21,
    6,
    31
   ],
   [
    -3,
    20,
    -3
   ],
   [
    -9,
    -22,
    8
   ],
   [
    -24,
    19,
    -23
   ],
   [
    -7,
    -20,
    11
   ],
   [
    7,
    27,
    29
   ],
   [
    -14,
    22,
    -24
   ],
   [
    24,
    21,
    11
   ],
   [
    -17,
    12,
    -24
   ],
   [
    16,
    -13,
    28
   ],
   [
    -26,
    -27,
    -3
   ],
   [
    -1,
    29,
    -4
   ],
   [
    -16,
    -29,
    -19
   ]
  ],
  [
   [
    -41,
    5,
    -4
   ],
   [
    -43,
    50,
    -1
   ],
   [
    -19,
    -42,
    -32
   ],
   [
    -34,
    34,
    30
   ],
   [
    28,
    -5,
    -10
   ],
   [
    14,
    -29,
    21
   ],
   [
    -31,
    -27,
    -8
   ],
   [
    0,
    -48,
    -21
   ],
   [
    44,
    -32,
    19
   ],
   [
    -3,
    19,
    8
   ],
   [
    8,
    -35,
    -23
   ],
   [
    22,
    36,
    -21
   ],
   [
    -49,
    -16,
    31
   ],
   [
    49,
    15,
    6
   ],
   [
    -40,
    -13,
    2
   ],
   [
    2,
    -9,
    43
   ],
   [
    47,
    3,
    35
   ],
   [
    -44,
    45,
    21
   ],
   [
    17,
    18,
    -10
   ],
   [
    -50,
    -26,
    7
   ],
   [
    -10,
    -47,
    -14
   ],
   [
    -2,
    39,
    -27
   ],
   [
    -36,
    -8,
    2
   ],
   [
    -25,
    -7,
    -13
   ],
   [
    -1,
    -6,
    -27
   ]
  ],
  [
   [
    36,
    -81,
    -4
   ],
   [
    24,
    -36,
    55
   ],
   [
    -37,
    -19,
    -58
   ],
   [
    23,
    -85,
    59
   ],
   [
    46,
    92,
    -73
   ],
   [
    -57,
    12,
    13
   ],
   [
    9,
    -1,
    13
   ],
   [
    -68,
    -94,
    -35
   ],
   [
    -12,
    83,
    11
   ],
   [
    62,
    -82,
    -17
   ],
   [
    71,
    69,
    16
   ],
   [
    -76,
    25,
    -76
   ],
   [
    -67,
    11,
    -75
   ],
   [
    95,
    75,
    -3
   ],
   [
    -39,
    19,
    -77
   ],
   [
    -3,
    -87,
    45
   ],
   [
    -66,
    -31,
    31
   ],
   [
    58,
    22,
    -26
   ],
   [
    -38,
    -89,
    5
   ],
   [
    -79,
    26,
    47
   ],
   [
    -33,
    39,
    3
   ],
   [
    -27,
    97,
    35
   ],
   [
    72,
    -45,
    -11
   ],
   [
    63,
    -30,
    36
   ],
   [
    -21,
    -69,
    -64
   ],
   [
    -73,
    28,
    -53
   ],
   [
    -86,
    66,
    -24
   ],
   [
    32,
    -34,
    33
   ],
   [
    -17,
    -25,
    -60
   ],
   [
    55,
    7,
    0
   ],
   [
    47,
    -93,
    49
   ],
   [
    3,
    -90,
    -76
   ],
   [
    -41,
    78,
    53
   ],
   [
    76,
    -61,
    81
   ],
   [
    17,
    -70,
    36
   ],
   [
    0,
    50,
    -61
   ],
   [
    -51,
    33,
    100
   ],
   [
    98,
    -75,
    -46
   ],
   [
    54,
    81,
    88
   ],
   [
    -52,
    35,
    91
   ],
   [
    -23,
    53,
    49
   ],
   [
    -96,
    -65,
    66
   ],
   [
    -22,
    94,
    -42
   ],
   [
    1,
    45,
    53
   ],
   [
    18,
    -62,
    -12
   ],
   [
    44,
    34,
    -8
   ],
   [
    -16,
    -74,
    -74
   ],
   [
    -92,
    2,
    -42
   ],
   [
    -98,
    96,
    76
   ],
   [
    10,
    -63,
    98
   ]
  ]
 ],
 "solve-tilt": [
  [
   [
    [
     "#",
     "#",
     ".",
     ".",
     "."
    ],
    [
     ".",
     "o",
     "#",
     ".",
     "."
    ],
    [
     ".",
     ".",
     "o",
     ".",
     "."
    ],
    [
     ".",
     ".",
     ".",
     ".",
     "."
    ],
    [
     "#",
     "#",
     "#",
     ".",
     "."
    ]
   ],
   [
    4,
    3
   ]
  ],
  [
   [
    [
     ".",
     ".",
     ".",
     ".",
     "."
    ],
    [
     ".",
     ".",
     "o",
     ".",
     "o"
    ],
    [
     ".",
     ".",
     ".",
     "#",
     "#"
    ],
    [
     ".",
     ".",
     "#",
     "#",
     "."
    ],
    [
     ".",
     ".",
     "#",
     ".",
     "#"
    ]
   ],
   [
    1,
    3
   ]
  ],
  [
   [
    [
     ".",
     ".",
     ".",
     ".",
     "."
    ],
    [
     ".",
     ".",
     ".",
     ".",
     "."
    ],
    [
     ".",
     "#",
     "#",
     ".",
     "."
    ],
    [
     "#",
     ".",
     ".",
     ".",
     "o"
    ],
    [
     "#",
     "#",
     ".",
     "#",
     "o"
    ]
   ],
   [
    1,
    0
   ]
  ],
  [
   [
    [
     "o",
     "#",
     ".",
     ".",
     "."
    ],
    [
     ".",
     "#",
     ".",
     ".",
     "."
    ],
    [
     ".",
     ".",
     ".",
     ".",
     "."
    ],
    [
     ".",
     ".",
     ".",
     ".",
     "."
    ],
    [
     "o",
     ".",
     "#",
     ".",
     "."
    ]
   ],
   [
    2,
    2
   ]
  ],
  [
   [
    [
     ".",
     ".",
     ".",
     ".",
     ".",
     ".",
     "#"
    ],
    [
     ".",
     ".",
     ".",
     ".",
     ".",
     "#",
     "."
    ],
    [
     ".",
     ".",
     ".",
     ".",
     ".",
     "#",
     "#"
    ],
    [
     ".",
     ".",
     ".",
     ".",
     ".",
     "#",
     "#"
    ],
    [
     ".",
     "o",
     "o",
     "o",
     ".",
     ".",
     "."
    ],
    [
     "#",
     "#",
     "#",
     ".",
     ".",
     ".",
     "."
    ],
    [
     "#",
     "#",
     "#",
     "o",
     ".",
     ".",
     "."
    ]
   ],
   [
    3,
    3
   ]
  ]
 ],
 "johnson-apsp": [
  [
   4,
   [
    [
     0,
     1,
     -1
    ],
    [
     0,
     2,
     -2
    ],
    [
     1,
     3,
     -5
    ],
    [
     2,
     1,
     -3
    ],
    [
     2,
     3,
     -4
    ]
   ]
  ],
  [
   4,
   [
    [
     0,
     1,
     -6
    ],
    [
     0,
     2,
     3
    ],
    [
     1,
     3,
     1
    ],
    [
     2,
     1,
     -5
    ],
    [
     3,
     2,
     2
    ]
   ]
  ],
  [
   5,
   [
    [
     0,
     2,
     21
    ],
    [
     0,
     3,
     18
    ],
    [
     0,
     4,
     18
    ],
    [
     2,
     0,
     22
    ],
    [
     2,
     3,
     17
    ],
    [
     3,
     0,
     6
    ],
    [
     3,
     2,
     18
    ],
    [
     4,
     0,
     23
    ],
    [
     4,
     1,
     7
    ],
    [
     4,
     2,
     24
    ],
    [
     4,
     3,
     -4
    ]
   ]
  ],
  [
   5,
   [
    [
     0,
     1,
     10
    ],
    [
     0,
     2,
     17
    ],
    [
     0,
     4,
     4
    ],
    [
     1,
     0,
     -2
    ],
    [
     1,
     2,
     14
    ],
    [
     1,
     3,
     8
    ],
    [
     1,
     4,
     8
    ],
    [
     2,
     0,
     19
    ],
    [
     2,
     1,
     21
    ],
    [
     3,
     0,
     -5
    ],
    [
     3,
     1,
     0
    ],
    [
     3,
     2,
     23
    ],
    [
     3,
     4,
     0
    ],
    [
     4,
     1,
     7
    ],
    [
     4,
     2,
     -8
    ],
    [
     4,
     3,
     24
    ]
   ]
  ],
  [
   10,
   [
    [
     0,
     5,
     20
    ],
    [
     0,
     9,
     15
    ],
    [
     1,
     3,
     30
    ],
    [
     1,
     5,
     7
    ],
    [
     1,
     7,
     97
    ],
    [
     2,
     6,
     56
    ],
    [
     2,
     7,
     28
    ],
    [
     3,
     9,
     -1
    ],
    [
     4,
     9,
     60
    ],
    [
     5,
     4,
     41
    ],
    [
     6,
     0,
     18
    ],
    [
     6,
     2,
     -7
    ],
    [
     6,
     5,
     79
    ],
    [
     7,
     1,
     89
    ],
    [
     7,
     5,
     86
    ],
    [
     7,
     8,
     80
    ],
    [
     8,
     0,
     -1
    ],
    [
     8,
     2,
     26
    ],
    [
     8,
     7,
     30
    ],
    [
     9,
     2,
     81
    ]
   ]
  ]
 ],
 "short-company": [
  [
   [
    "SRTBOT",
    "Try to Relax Inc."
   ],
   [
    [
     13,
     25,
     14,
     2,
     9,
     17,
     16,
     13,
     10,
     16
    ],
    [
     12,
     19,
     7,
     17,
     5,
     10,
     5,
     25,
     4,
     20
    ]
   ],
   5,
   2
  ],
  [
   [
    "BitHub",
    "GitBucket",
    "GitBit"
   ],
   [
    [
     33,
     69,
     91,
     78,
     19,
     40,
     13,
     94,
     10,
     88,
     43,
     61,
     72,
     13,
     46,
     56,
     41,
     79,
     82,
     27,
     71,
     62,
     57,
     67,
     34,
     8,
     71,
     2,
     12,
     93
    ],
    [
     52,
     91,
     86,
     81,
     1,
     79,
     64,
     43,
     32,
     94,
     42,
     91,
     9,
     25,
     73,
     29,
     31,
     19,
     70,
     58,
     12,
     11,
     41,
     66,
     63,
     14,
     39,
     71,
     38,
     91
    ],
    [
     16,
     71,
     43,
     70,
     27,
     78,
     71,
     76,
     37,
     57,
     12,
     77,
     50,
     41,
     74,
     31,
     38,
     24,
     25,
     24,
     5,
     79,
     85,
     34,
     61,
     9,
     12,
     87,
     97,
     17
    ]
   ],
   10,
   3
  ],
  [
   [
    "YouMotion",
    "MeTube",
    "Stumblr",
    "Chirper"
   ],
   [
    [
     225,
     39,
     10,
     216,
     21,
     180,
     213,
     139,
     175,
     101,
     215,
     181,
     135,
     71,
     134,
     208,
     61,
     218,
     56,
     174,
     151,
     212,
     108,
     149,
     71,
     116,
     127,
     170,
     165,
     180,
     204,
     92,
     22,
     84,
     157,
     30,
     125,
     151,
     162,
     86,
     217,
     49,
     63,
     5,
     188,
     70,
     30,
     181,
     57,
     96,
     204,
     44,
     86,
     110,
     209,
     16,
     26,
     201,
     38,
     219
    ],
    [
     179,
     57,
     12,
     210,
     147,
     163,
     137,
     155,
     175,
     19,
     7,
     32,
     163,
     49,
     156,
     213,
     148,
     31,
     101,
     24,
     95,
     214,
     30,
     10,
     156,
     6,
     50,
     48,
     184,
     32,
     123,
     54,
     187,
     205,
     16,
     174,
     6,
     140,
     109,
     159,
     26,
     214,
     67,
     18,
     57,
     19,
     166,
     78,
     90,
     112,
     47,
     16,
     129,
     120,
     11,
     153,
     26,
     180,
     101,
     52
    ],
    [
     67,
     92,
     188,
     121,
     215,
     146,
     44,
     179,
     173,
     53,
     197,
     15,
     202,
     174,
     41,
     217,
     42,
     88,
     136,
     65,
     31,
     153,
     114,
     171,
     45,
     4,
     121,
     175,
     105,
     146,
     224,
     131,
     80,
     167,
     92,
     100,
     215,
     169,
     65,
     40,
     144,
     177,
     4,
     118,
     190,
     21,
     86,
     190,
     12,
     140,
     72,
     35,
     62,
     196,
     124,
     91,
     157,
     74,
     173,
     92
    ],
    [
     152,
     163,
     219,
     159,
     34,
     184,
     80,
     100,
     192,
     107,
     213,
     167,
     21,
     1,
     153,
     50,
     179,
     86,
     41,
     62,
     58,
     164,
     115,
     97,
     182,
     225,
     173,
     146,
     224,
     107,
     9,
     103,
     224,
     180,
     146,
     108,
     198,
     170,
     182,
     12,
     43,
     115,
     17,
     67,
     180,
     41,
     115,
     136,
     125,
     144,
     155,
     194,
     1,
     10,
     127,
     84,
     80,
     215,
     120,
     13
    ]
   ],
   15,
   4
  ],
  [
   [
    "Integer Foods",
    "VaLerdes",
    "pyneAple",
    "Macrohard",
    "Faywair",
    "O. J. Morgan Juice",
    "CosmosY",
    "Digion"
   ],
   [
    [
     213,
     97,
     281,
     325,
     43,
     372,
     67,
     8,
     206,
     348,
     214,
     162,
     2,
     110,
     8,
     368,
     387,
     2,
     346,
     271,
     314,
     51,
     98,
     61,
     312,
     333,
     102,
     155,
     144,
     353,
     94,
     52,
     244,
     204,
     322,
     42,
     12,
     141,
     232,
     60,
     132,
     69,
     335,
     267,
     334,
     331,
     178,
     59,
     80,
     143,
     10,
     22,
     21,
     106,
     349,
     133,
     286,
     162,
     188,
     291,
     22,
     384,
     360,
     312,
     336,
     254,
     365,
     330,
     235,
     328,
     223,
     191,
     276,
     92,
     107,
     193,
     301,
     150,
     5,
     71,
     78,
     139,
     171,
     173,
     189,
     368,
     48,
     174,
     400,
     318,
     19,
     22,
     139,
     84,
     77,
     299,
     149,
     185,
     203,
     281
    ],
    [
     67,
     151,
     59,
     245,
     375,
     123,
     25,
     158,
     92,
     268,
     374,
     37,
     155,
     207,
     169,
     154,
     213,
     56,
     51,
     288,
     247,
     243,
     173,
     176,
     64,
     246,
     60,
     359,
     255,
     219,
     20,
     155,
     172,
     377,
     352,
     80,
     86,
     321,
     290,
     193,
     328,
     45,
     34,
     44,
     102,
     384,
     114,
     32,
     198,
     5,
     51,
     202,
     285,
     266,
     149,
     230,
     251,
     300,
     366,
     348,
     112,
     217,
     43,
     189,
     113,
     134,
     300,
     398,
     86,
     221,
     99,
     184,
     59,
     33,
     360,
     15,
     270,
     232,
     386,
     347,
     104,
     61,
     255,
     204,
     132,
     107,
     329,
     22,
     111,
     320,
     75,
     54,
     102,
     235,
     194,
     186,
     280,
     78,
     54,
     306
    ],
    [
     250,
     76,
     289,
     208,
     327,
     349,
     217,
     267,
     254,
     348,
     166,
     256,
     256,
     326,
     344,
     104,
     278,
     313,
     113,
     5,
     175,
     362,
     383,
     163,
     165,
     19,
     269,
     76,
     132,
     309,
     80,
     195,
     299,
     151,
     368,
     362,
     241,
     34,
     44,
     265,
     21,
     34,
     116,
     67,
     21,
     154,
     8,
     389,
     230,
     170,
     83,
     77,
     336,
     236,
     191,
     259,
     196,
     272,
     258,
     18,
     294,
     47,
     348,
     266,
     389,
     308,
     40,
     383,
     219,
     387,
     106,
     149,
     275,
     307,
     214,
     247,
     199,
     312,
     301,
     120,
     11,
     337,
     1,
     380,
     94,
     155,
     260,
     292,
     131,
     171,
     34,
     253,
     135,
     156,
     396,
     209,
     197,
     197,
     32,
     84
    ],
    [
     329,
     66,
     123,
     147,
     374,
     172,
     29,
     19,
     247,
     214,
     73,
     252,
     309,
     368,
     42,
     345,
     358,
     78,
     181,
     211,
     19,
     314,
     239,
     198,
     235,
     25,
     52,
     242,
     399,
     78,
     11,
     17,
     307,
     317,
     68,
     323,
     166,
     54,
     359,
     282,
     333,
     178,
     100,
     197,
     398,
     399,
     252,
     57,
     31,
     313,
     359,
     240,
     315,
     324,
     173,
     334,
     64,
     350,
     366,
     319,
     152,
     66,
     199,
     151,
     382,
     349,
     63,
     266,
     97,
     20,
     201,
     228,
     191,
     388,
     98,
     234,
     183,
     324,
     39,
     23,
     21,
     249,
     131,
     14,
     267,
     342,
     292,
     293,
     111,
     118,
     48,
     398,
     322,
     400,
     258,
     358,
     269,
     216,
     260,
     157
    ],
    [
     59,
     75,
     219,
     290,
     217,
     44,
     54,
     213,
     33,
     51,
     213,
     397,
     80,
     376,
     16,
     229,
     221,
     352,
     214,
     16,
     255,
     167,
     370,
     130,
     41,
     181,
     37,
     63,
     184,
     355,
     16,
     177,
     179,
     92,
     6,
     119,
     188,
     37,
     306,
     74,
     107,
     2,
     105,
     338,
     345,
     375,
     64,
     383,
     4,
     151,
     189,
     354,
     13,
     310,
     120,
     73,
     96,
     233,
     58,
     245,
     177,
     363,
     133,
     67,
     15,
     107,
     186,
     172,
     243,
     150,
     152,
     284,
     326,
     168,
     95,
     304,
     42,
     53,
     274,
     298,
     158,
     81,
     193,
     76,
     65,
     115,
     162,
     261,
     125,
     122,
     387,
     95,
     150,
     191,
     215,
     340,
     24,
     68,
     308,
     11
    ],
    [
     202,
     40,
     360,
     38,
     68,
     216,
     154,
     282,
     214,
     380,
     73,
     303,
     217,
     153,
     327,
     182,
     44,
     128,
     228,
     324,
     190,
     327,
     271,
     30,
     193,
     210,
     5,
     214,
     373,
     165,
     226,
     105,
     191,
     151,
     242,
     47,
     95,
     56,
     142,
     58,
     286,
     311,
     353,
     79,
     360,
     229,
     205,
     95,
     394,
     216,
     222,
     90,
     127,
     233,
     175,
     268,
     73,
     182,
     237,
     324,
     327,
     45,
     248,
     387,
     105,
     151,
     1,
     358,
     230,
     317,
     237,
     4,
     112,
     153,
     59,
     394,
     323,
     155,
     280,
     312,
     80,
     218,
     362,
     385,
     242,
     48,
     348,
     255,
     390,
     119,
     279,
     391,
     208,
     144,
     324,
     12,
     62,
     139,
     343,
     21
    ],
    [
     1,
     132,
     204,
     270,
     298,
     364,
     203,
     228,
     53,
     383,
     130,
     182,
     146,
     387,
     345,
     101,
     305,
     44,
     19,
     37,
     135,
     157,
     274,
     175,
     61,
     272,
     128,
     391,
     84,
     35,
     213,
     149,
     145,
     267,
     69,
     294,
     268,
     322,
     108,
     273,
     54,
     211,
     325,
     279,
     207,
     380,
     399,
     143,
     150,
     227,
     191,
     291,
     322,
     71,
     81,
     64,
     357,
     62,
     196,
     206,
     303,
     240,
     72,
     287,
     343,
     154,
     182,
     324,
     243,
     381,
     213,
     112,
     245,
     251,
     356,
     257,
     163,
     253,
     334,
     31,
     228,
     154,
     74,
     382,
     254,
     27,
     319,
     111,
     14,
     182,
     242,
     201,
     6,
     270,
     35,
     352,
     42,
     352,
     380,
     343
    ],
    [
     203,
     4,
     185,
     22,
     60,
     318,
     2,
     139,
     328,
     359,
     150,
     373,
     117,
     73,
     385,
     294,
     148,
     98,
     54,
     223,
     236,
     367,
     170,
     197,
     87,
     170,
     216,
     332,
     352,
     223,
     76,
     230,
     363,
     76,
     269,
     162,
     67,
     107,
     96,
     228,
     179,
     200,
     219,
     252,
     200,
     374,
     113,
     101,
     225,
     105,
     301,
     364,
     26,
     199,
     18,
     120,
     325,
     44,
     96,
     187,
     30,
     381,
     327,
     347,
     89,
     120,
     313,
     153,
     314,
     45,
     361,
     263,
     385,
     146,
     395,
     181,
     211,
     235,
     28,
     324,
     357,
     265,
     341,
     333,
     281,
     377,
     221,
     298,
     233,
     251,
     131,
     361,
     244,
     111,
     173,
     137,
     22,
     23,
     27,
     84
    ]
   ],
   20,
   5
  ],
  [
   [
    "Intergy",
    "Jomang",
    "Blorox",
    "Calchemy",
    "Mooz",
    "Ooof",
    "PhaseBook",
    "Marketix",
    "ComLab",
    "Zoogle"
   ],
   [
    [
     180,
     2,
     149,
     336,
     4,
     72,
     33,
     220,
     349,
     114,
     312,
     204,
     286,
     114,
     233,
     99,
     174,
     312,
     53,
     311,
     44,
     164,
     166,
     275,
     234,
     167,
     131,
     15,
     268,
     23,
     98,
     189,
     42,
     108,
     269,
     178,
     97,
     104,
     129,
     345,
     374,
     377,
     155,
     160,
     265,
     197,
     131,
     247,
     177,
     365,
     123,
     23,
     157,
     283,
     38,
     5,
     236,
     254,
     371,
     225,
     25,
     212,
     253,
     236,
     226,
     61,
     44,
     42,
     124,
     51,
     392,
     79,
     212,
     110,
     226,
     314,
     40,
     219,
     287,
     387,
     202,
     21,
     93,
     128,
     251,
     113,
     66,
     143,
     181,
     164,
     223,
     55,
     286,
     147,
     313,
     278,
     104,
     365,
     152,
     399,
     227,
     264,
     310,
     237,
     275,
     325,
     134,
     140,
     119,
     9,
     61,
     315,
     365,
     51,
     89,
     376,
     213,
     128,
     112,
     146,
     377,
     338,
     4,
     380,
     275,
     264,
     220,
     26,
     63,
     197,
     331,
     140,
     61,
     378,
     290,
     184,
     118,
     346,
     367,
     361,
     280,
     339,
     145,
     114,
     379,
     123,
     34,
     266,
     158,
     346,
     168,
     120,
     192,
     322,
     246,
     147,
     299,
     88,
     71,
     8,
     284,
     259,
     168,
     188,
     300,
     326,
     13,
     67,
     203,
     80,
     91,
     262,
     40,
     70,
     392,
     106,
     397,
     255,
     292,
     393,
     357,
     110,
     121,
     376,
     68,
     120,
     390,
     197,
     181,
     312,
     303,
     68,
     323,
     256,
     56,
     316,
     14,
     270,
     306,
     184
    ],
    [
     251,
     234,
     159,
     7,
     113,
     285,
     335,
     84,
     339,
     254,
     378,
     247,
     280,
     161,
     361,
     41,
     133,
     71,
     310,
     206,
     361,
     98,
     163,
     150,
     197,
     31,
     107,
     20,
     162,
     372,
     383,
     128,
     176,
     226,
     343,
     372,
     338,
     337,
     116,
     134,
     177,
     344,
     84,
     157,
     9,
     183,
     294,
     277,
     30,
     375,
     323,
     78,
     181,
     12,
     252,
     322,
     32,
     13,
     124,
     24,
     7,
     116,
     335,
     168,
     35,
     32,
     177,
     340,
     217,
     70,
     111,
     230,
     223,
     73,
     184,
     160,
     91,
     333,
     169,
     373,
     383,
     210,
     196,
     5,
     210,
     136,
     274,
     273,
     377,
     352,
     361,
     237,
     389,
     22,
     290,
     63,
     210,
     200,
     88,
     2,
     257,
     71,
     319,
     339,
     264,
     376,
     359,
     76,
     41,
     169,
     122,
     91,
     127,
     12,
     87,
     381,
     351,
     288,
     87,
     368,
     41,
     219,
     307,
     54,
     318,
     322,
     235,
     364,
     77,
     315,
     309,
     21,
     130,
     175,
     378,
     376,
     193,
     14,
     321,
     19,
     255,
     46,
     184,
     150,
     344,
     78,
     235,
     121,
     260,
     183,
     84,
     377,
     386,
     208,
     173,
     139,
     253,
     202,
     8,
     160,
     272,
     148,
     282,
     241,
     18,
     396,
     273,
     293,
     283,
     135,
     352,
     20,
     234,
     203,
     370,
     62,
     207,
     178,
     254,
     27,
     11,
     140,
     379,
     18,
     131,
     349,
     349,
     298,
     360,
     398,
     149,
     352,
     391,
     107,
     391,
     271,
     265,
     175,
     198,
     129
    ],
    [
     107,
     60,
     290,
     169,
     125,
     301,
     346,
     369,
     273,
     349,
     181,
     84,
     79,
     170,
     383,
     5,
     300,
     27,
     290,
     80,
     177,
     186,
     150,
     321,
     151,
     166,
     254,
     207,
     308,
     221,
     88,
     1,
     73,
     292,
     23,
     227,
     65,
     175,
     5,
     370,
     246,
     341,
     340,
     399,
     132,
     383,
     314,
     97,
     36,
     282,
     218,
     143,
     90,
     272,
     87,
     33,
     338,
     328,
     81,
     297,
     57,
     259,
     324,
     279,
     310,
     197,
     387,
     223,
     137,
     160,
     146,
     7,
     220,
     399,
     368,
     144,
     133,
     276,
     270,
     284,
     163,
     176,
     98,
     362,
     222,
     73,
     4,
     385,
     262,
     80,
     339,
     360,
     289,
     197,
     185,
     238,
     19,
     288,
     211,
     326,
     315,
     390,
     117,
     9,
     186,
     271,
     82,
     349,
     100,
     324,
     182,
     322,
     359,
     255,
     10,
     375,
     377,
     128,
     293,
     124,
     141,
     95,
     389,
     216,
     40,
     294,
     230,
     122,
     381,
     366,
     231,
     261,
     361,
     52,
     97,
     85,
     226,
     34,
     219,
     325,
     203,
     140,
     130,
     224,
     388,
     397,
     183,
     313,
     168,
     47,
     158,
     16,
     253,
     6,
     391,
     129,
     104,
     391,
     204,
     198,
     224,
     398,
     326,
     321,
     345,
     200,
     357,
     20,
     299,
     239,
     182,
     292,
     65,
     289,
     364,
     143,
     168,
     13,
     204,
     243,
     268,
     70,
     22,
     42,
     290,
     178,
     185,
     3,
     36,
     98,
     368,
     57,
     344,
     277,
     242,
     23,
     162,
     13,
     162,
     202
    ],
    [
     65,
     392,
     326,
     141,
     209,
     344,
     73,
     305,
     76,
     207,
     157,
     262,
     31,
     84,
     65,
     69,
     247,
     362,
     329,
     367,
     392,
     371,
     24,
     374,
     267,
     23,
     285,
     354,
     382,
     358,
     324,
     199,
     93,
     177,
     300,
     43,
     42,
     287,
     90,
     136,
     104,
     134,
     168,
     359,
     363,
     130,
     133,
     265,
     234,
     80,
     388,
     230,
     283,
     79,
     20,
     324,
     300,
     91,
     329,
     263,
     18,
     388,
     162,
     37,
     99,
     332,
     234,
     313,
     123,
     235,
     268,
     82,
     364,
     171,
     336,
     70,
     244,
     396,
     285,
     30,
     279,
     43,
     266,
     176,
     2,
     397,
     41,
     54,
     219,
     312,
     181,
     292,
     232,
     172,
     194,
     263,
     186,
     326,
     61,
     70,
     163,
     12,
     94,
     376,
     65,
     10,
     173,
     312,
     99,
     23,
     212,
     331,
     32,
     358,
     160,
     200,
     27,
     308,
     393,
     365,
     87,
     184,
     40,
     210,
     28,
     226,
     182,
     310,
     318,
     388,
     131,
     345,
     159,
     289,
     233,
     212,
     93,
     16,
     233,
     136,
     98,
     199,
     33,
     184,
     50,
     64,
     14,
     180,
     11,
     91,
     207,
     316,
     354,
     335,
     7,
     166,
     234,
     284,
     382,
     356,
     254,
     244,
     42,
     27,
     275,
     206,
     135,
     15,
     332,
     265,
     50,
     42,
     171,
     184,
     51,
     242,
     17,
     79,
     265,
     321,
     147,
     19,
     1,
     193,
     173,
     81,
     281,
     357,
     76,
     83,
     90,
     400,
     82,
     328,
     349,
     125,
     320,
     169,
     13,
     248
    ],
    [
     321,
     348,
     204,
     23,
     116,
     124,
     326,
     145,
     169,
     88,
     122,
     181,
     116,
     84,
     216,
     238,
     187,
     290,
     71,
     198,
     290,
     395,
     7,
     84,
     299,
     3,
     352,
     200,
     368,
     89,
     77,
     10,
     13,
     166,
     262,
     2,
     20,
     25,
     398,
     58,
     294,
     314,
     76,
     399,
     79,
     345,
     195,
     14,
     215,
     224,
     291,
     352,
     171,
     365,
     127,
     71,
     187,
     262,
     111,
     274,
     205,
     38,
     67,
     209,
     290,
     338,
     180,
     50,
     221,
     224,
     126,
     242,
     196,
     116,
     203,
     123,
     331,
     247,
     204,
     298,
     36,
     130,
     142,
     270,
     191,
     278,
     12,
     310,
     314,
     400,
     243,
     122,
     142,
     21,
     313,
     165,
     201,
     321,
     55,
     274,
     25,
     74,
     366,
     201,
     14,
     394,
     216,
     375,
     202,
     222,
     54,
     366,
     236,
     310,
     237,
     83,
     87,
     175,
     243,
     211,
     82,
     303,
     146,
     391,
     258,
     58,
     189,
     177,
     74,
     322,
     184,
     393,
     243,
     323,
     266,
     386,
     28,
     101,
     132,
     91,
     371,
     299,
     167,
     152,
     195,
     325,
     22,
     150,
     283,
     221,
     18,
     350,
     211,
     138,
     193,
     373,
     107,
     178,
     69,
     68,
     57,
     314,
     183,
     85,
     16,
     221,
     296,
     204,
     238,
     39,
     329,
     364,
     363,
     349,
     40,
     399,
     218,
     279,
     372,
     284,
     71,
     87,
     79,
     107,
     85,
     117,
     16,
     269,
     70,
     253,
     183,
     320,
     377,
     148,
     367,
     172,
     351,
     61,
     210,
     396
    ],
    [
     135,
     82,
     176,
     322,
     257,
     170,
     273,
     356,
     75,
     193,
     379,
     381,
     285,
     157,
     121,
     194,
     178,
     200,
     242,
     262,
     157,
     210,
     209,
     51,
     350,
     79,
     76,
     3,
     299,
     305,
     325,
     361,
     265,
     55,
     357,
     399,
     332,
     358,
     105,
     306,
     330,
     309,
     263,
     57,
     137,
     353,
     375,
     315,
     87,
     193,
     44,
     19,
     6,
     60,
     186,
     370,
     247,
     163,
     56,
     347,
     232,
     189,
     300,
     357,
     130,
     342,
     250,
     398,
     118,
     82,
     288,
     283,
     40,
     400,
     261,
     87,
     14,
     330,
     86,
     265,
     210,
     312,
     339,
     107,
     225,
     363,
     351,
     208,
     136,
     11,
     301,
     69,
     199,
     88,
     226,
     290,
     28,
     193,
     45,
     330,
     302,
     208,
     172,
     120,
     260,
     234,
     21,
     246,
     318,
     53,
     138,
     260,
     252,
     283,
     331,
     202,
     243,
     136,
     93,
     118,
     277,
     187,
     82,
     155,
     312,
     74,
     234,
     36,
     36,
     245,
     202,
     290,
     210,
     285,
     48,
     136,
     247,
     118,
     57,
     152,
     73,
     185,
     49,
     71,
     338,
     30,
     341,
     71,
     301,
     287,
     102,
     4,
     17,
     208,
     286,
     359,
     387,
     309,
     252,
     366,
     354,
     55,
     243,
     287,
     178,
     400,
     176,
     50,
     352,
     3,
     124,
     117,
     255,
     160,
     141,
     116,
     5,
     254,
     182,
     261,
     175,
     47,
     40,
     157,
     294,
     217,
     116,
     379,
     189,
     196,
     389,
     75,
     119,
     148,
     103,
     381,
     398,
     247,
     338,
     184
    ],
    [
     145,
     197,
     314,
     67,
     399,
     62,
     206,
     182,
     257,
     242,
     118,
     336,
     364,
     192,
     324,
     184,
     222,
     143,
     184,
     206,
     393,
     393,
     366,
     145,
     54,
     246,
     150,
     62,
     229,
     79,
     177,
     125,
     381,
     96,
     174,
     256,
     118,
     57,
     349,
     197,
     200,
     238,
     263,
     237,
     290,
     317,
     113,
     346,
     205,
     258,
     160,
     250,
     120,
     162,
     266,
     351,
     1,
     48,
     242,
     163,
     202,
     117,
     221,
     25,
     295,
     395,
     21,
     209,
     48,
     135,
     103,
     372,
     168,
     92,
     58,
     93,
     358,
     187,
     15,
     120,
     23,
     5,
     196,
     274,
     3,
     67,
     60,
     310,
     311,
     103,
     42,
     380,
     239,
     102,
     1,
     267,
     319,
     213,
     35,
     275,
     91,
     120,
     117,
     213,
     196,
     244,
     1,
     224,
     108,
     196,
     392,
     22,
     316,
     138,
     15,
     299,
     178,
     361,
     189,
     173,
     347,
     233,
     329,
     69,
     306,
     265,
     48,
     129,
     53,
     366,
     53,
     140,
     13,
     355,
     73,
     318,
     396,
     338,
     70,
     195,
     107,
     294,
     338,
     164,
     104,
     216,
     261,
     257,
     62,
     287,
     55,
     355,
     244,
     64,
     261,
     230,
     241,
     92,
     233,
     281,
     174,
     66,
     214,
     131,
     194,
     41,
     290,
     259,
     172,
     120,
     233,
     128,
     180,
     247,
     397,
     211,
     13,
     229,
     371,
     4,
     283,
     208,
     392,
     397,
     229,
     115,
     220,
     124,
     130,
     245,
     244,
     73,
     117,
     226,
     146,
     185,
     335,
     249,
     307,
     77
    ],
    [
     268,
     351,
     45,
     97,
     154,
     266,
     324,
     345,
     63,
     31,
     80,
     176,
     19,
     172,
     319,
     83,
     393,
     240,
     200,
     348,
     97,
     211,
     255,
     99,
     86,
     201,
     25,
     396,
     174,
     390,
     350,
     267,
     97,
     371,
     168,
     94,
     266,
     278,
     365,
     305,
     299,
     223,
     78,
     325,
     353,
     317,
     253,
     340,
     293,
     110,
     307,
     226,
     17,
     125,
     250,
     310,
     163,
     285,
     375,
     101,
     1,
     23,
     32,
     69,
     125,
     227,
     346,
     313,
     115,
     339,
     351,
     56,
     388,
     265,
     218,
     331,
     325,
     147,
     350,
     174,
     253,
     351,
     99,
     84,
     191,
     286,
     183,
     368,
     225,
     201,
     225,
     340,
     163,
     240,
     35,
     76,
     113,
     387,
     59,
     385,
     80,
     202,
     238,
     363,
     277,
     108,
     189,
     361,
     24,
     11,
     208,
     107,
     45,
     212,
     300,
     292,
     211,
     277,
     108,
     325,
     3,
     343,
     70,
     272,
     330,
     251,
     159,
     195,
     279,
     276,
     34,
     41,
     310,
     375,
     253,
     386,
     8,
     105,
     215,
     316,
     388,
     185,
     160,
     43,
     382,
     12,
     393,
     123,
     315,
     15,
     302,
     263,
     189,
     79,
     239,
     133,
     57,
     304,
     229,
     143,
     113,
     196,
     197,
     382,
     260,
     174,
     117,
     303,
     136,
     46,
     23,
     80,
     162,
     321,
     300,
     289,
     249,
     33,
     270,
     246,
     223,
     164,
     198,
     374,
     13,
     60,
     223,
     311,
     341,
     69,
     390,
     73,
     16,
     61,
     362,
     221,
     127,
     17,
     323,
     140
    ],
    [
     136,
     197,
     60,
     177,
     150,
     192,
     316,
     327,
     98,
     382,
     278,
     278,
     31,
     174,
     264,
     283,
     8,
     83,
     254,
     12,
     327,
     133,
     170,
     71,
     177,
     51,
     315,
     288,
     214,
     389,
     35,
     129,
     293,
     54,
     267,
     39,
     301,
     66,
     249,
     18,
     267,
     115,
     178,
     50,
     286,
     363,
     112,
     91,
     356,
     340,
     118,
     205,
     104,
     312,
     358,
     382,
     225,
     179,
     81,
     138,
     370,
     179,
     281,
     103,
     111,
     239,
     161,
     66,
     142,
     288,
     341,
     398,
     395,
     1,
     43,
     339,
     168,
     158,
     362,
     166,
     18,
     44,
     314,
     8,
     150,
     59,
     86,
     365,
     141,
     104,
     263,
     284,
     178,
     230,
     46,
     213,
     258,
     273,
     210,
     63,
     42,
     304,
     238,
     166,
     90,
     152,
     124,
     322,
     224,
     345,
     358,
     147,
     17,
     12,
     5,
     327,
     138,
     40,
     339,
     161,
     163,
     281,
     335,
     148,
     25,
     363,
     128,
     355,
     265,
     72,
     133,
     306,
     29,
     199,
     215,
     144,
     299,
     116,
     130,
     161,
     273,
     251,
     230,
     363,
     63,
     217,
     192,
     87,
     267,
     27,
     119,
     362,
     245,
     197,
     16,
     123,
     42,
     158,
     51,
     94,
     66,
     225,
     8,
     386,
     186,
     270,
     212,
     64,
     270,
     127,
     256,
     145,
     138,
     207,
     221,
     242,
     358,
     30,
     85,
     364,
     269,
     183,
     104,
     128,
     78,
     114,
     155,
     75,
     96,
     283,
     129,
     279,
     14,
     93,
     120,
     370,
     214,
     362,
     81,
     125
    ],
    [
     389,
     287,
     66,
     298,
     349,
     87,
     382,
     127,
     269,
     397,
     154,
     363,
     380,
     11,
     370,
     236,
     103,
     32,
     211,
     86,
     196,
     259,
     199,
     109,
     198,
     274,
     270,
     253,
     53,
     65,
     45,
     273,
     6,
     42,
     6,
     383,
     125,
     382,
     203,
     231,
     346,
     142,
     212,
     177,
     339,
     203,
     133,
     372,
     40,
     391,
     81,
     301,
     125,
     380,
     108,
     24,
     390,
     28,
     262,
     35,
     355,
     229,
     128,
     231,
     364,
     399,
     390,
     339,
     69,
     308,
     321,
     261,
     149,
     7,
     307,
     76,
     180,
     342,
     184,
     188,
     153,
     257,
     329,
     353,
     130,
     69,
     12,
     246,
     376,
     103,
     312,
     204,
     174,
     243,
     155,
     226,
     72,
     244,
     152,
     359,
     170,
     179,
     327,
     309,
     195,
     203,
     297,
     206,
     357,
     257,
     153,
     346,
     388,
     290,
     121,
     97,
     221,
     111,
     136,
     264,
     86,
     261,
     72,
     306,
     265,
     388,
     273,
     399,
     260,
     332,
     244,
     175,
     133,
     222,
     155,
     234,
     334,
     270,
     27,
     374,
     100,
     132,
     235,
     354,
     36,
     10,
     104,
     306,
     53,
     132,
     1,
     111,
     95,
     317,
     89,
     339,
     185,
     313,
     138,
     5,
     346,
     337,
     9,
     11,
     312,
     86,
     159,
     121,
     202,
     256,
     379,
     186,
     182,
     45,
     299,
     222,
     60,
     359,
     13,
     394,
     89,
     8,
     305,
     273,
     140,
     181,
     379,
     107,
     197,
     101,
     164,
     95,
     92,
     255,
     337,
     78,
     314,
     303,
     259,
     209
    ]
   ],
   20,
   10
  ]
 ],
 "avl-prefix-max": [
  [
   "+ 1 10",
   "?"
  ],
  [
   "+ 1 10",
   "+ 2 -3",
   "?",
   "+ 0 2",
   "?"
  ],
  [
   "+ 5 -4",
   "+ 3 -2",
   "?"
  ],
  [
   "+ 2 4",
   "+ 4 0",
   "?"
  ],
  [
   "+ 0 3",
   "+ 5 7",
   "?",
   "+ 2 -1",
   "?",
   "+ 9 -8",
   "?",
   "+ 7 6",
   "?"
  ]
 ]
}""")


def enc_count_long_subarray(A):
    return "%d\n%s\n" % (len(A), " ".join(map(str, A)))


def enc_dll_ops(ops, keep_splice):
    lines = []
    for op in ops:
        if op[0] == "splice/remove":
            if not keep_splice:
                continue
            lines.append("splice %d %d" % (op[1], op[2]))
        elif len(op) == 1:
            lines.append(op[0])
        else:
            lines.append("%s %d" % (op[0], op[1]))
    return "%d\n%s\n" % (len(lines), "\n".join(lines))


def enc_booking(R):
    return "%d\n%s\n" % (len(R), "\n".join("%d %d" % tuple(r) for r in R))


def enc_anagram(T, S):
    k = len(S[0]) if S else 0
    return "%s\n%d %d\n%s\n" % (T, k, len(S), "\n".join(S))


def enc_avl_prefix(cmds):
    return "%d\n%s\n" % (len(cmds), "\n".join(cmds))


def enc_tastiest(tops):
    return "%d\n%s\n" % (len(tops), "\n".join("%d %d %d" % tuple(t) for t in tops))


def enc_tilt(B, t):
    rows = ["".join(row) for row in B]
    return "%d\n%s\n%d %d\n" % (len(B), "\n".join(rows), t[0], t[1])


def enc_johnson(n, S):
    return "%d %d\n%s\n" % (n, len(S), "\n".join("%d %d %d" % tuple(e) for e in S))


def enc_short_company(C, P, n, k):
    rows = [" ".join(map(str, p)) for p in P]
    return "%d %d %d\n%s\n%s\n" % (len(C), n, k, "\n".join(C), "\n".join(rows))


def public_cases(pid):
    o = OFFICIAL[pid]
    if pid == "count-long-subarray":
        return [enc_count_long_subarray(A) for A in o]
    if pid == "doubly-linked-list-basic":
        return [enc_dll_ops(ops, keep_splice=False) for ops in o]
    if pid == "doubly-linked-list-splice":
        return [enc_dll_ops(ops, keep_splice=True) for ops in o]
    if pid == "satisfying-booking":
        return [enc_booking(R) for R in o]
    if pid == "count-anagram-substrings":
        return [enc_anagram(T, S) for (T, S) in o]
    if pid == "avl-prefix-max":
        return [enc_avl_prefix(c) for c in o]
    if pid == "tastiest-slice":
        return [enc_tastiest(t) for t in o]
    if pid == "solve-tilt":
        return [enc_tilt(B, t) for (B, t) in o]
    if pid == "johnson-apsp":
        return [enc_johnson(n, S) for (n, S) in o]
    if pid == "short-company":
        return [enc_short_company(C, P, n, k) for (C, P, n, k) in o]
    raise KeyError(pid)


# ================================================================ 隐藏用例（固定种子）

def hid_count_long_subarray():
    rng = random.Random(20200601)
    a = [rng.randint(1, 10 ** 9) for _ in range(100000)]
    b = [7] * 100000
    c = list(range(1, 100000))
    return [enc_count_long_subarray(x) for x in (a, b, c)]


def hid_dll(keep_splice):
    rng = random.Random(20200602 if keep_splice else 20200603)
    out = []
    for case in range(2):
        ops, length = [], 0
        for _ in range(20000 if not keep_splice else 900):
            r = rng.random()
            if keep_splice and r < 0.06 and length >= 2:
                ops.append(("splice/remove", rng.randrange(0, length - 1), rng.randint(1, 6)))
                length += ops[-1][2]
            elif r < 0.45 or length == 0:
                x = rng.randint(0, 10 ** 6)
                op = ("insert_first", x) if rng.random() < 0.5 else ("insert_last", x)
                ops.append(op)
                length += 1
            else:
                ops.append(("delete_first",) if rng.random() < 0.5 else ("delete_last",))
                length -= 1
        out.append(enc_dll_ops(ops, keep_splice))
    return out


def hid_booking():
    rng = random.Random(20200604)
    out = []
    for case in range(2):
        R = []
        for _ in range(15000):
            s = rng.randint(1, 10 ** 6)
            t = s + rng.randint(1, 50 if case == 0 else 10 ** 5)
            R.append((s, t))
        out.append(enc_booking(R))
    return out


def hid_anagram():
    rng = random.Random(20200605)
    out = []
    for length, k, q in ((120000, 6, 50), (80000, 3, 80)):
        T = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(length))
        S = []
        for _ in range(q):
            if rng.random() < 0.6:
                i = rng.randrange(0, length - k)
                S.append(T[i:i + k])
            else:
                S.append("".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(k)))
        out.append(enc_anagram(T, S))
    return out


def hid_avl_prefix():
    rng = random.Random(20200606)
    out = []
    for n_ins, n_q in ((10000, 2000), (7000, 1000)):
        keys = rng.sample(range(-2 * 10 ** 5, 2 * 10 ** 5), n_ins)
        cmds = ["+ %d %d" % (k, rng.randint(-50, 50)) for k in keys]
        pos = sorted(rng.sample(range(1, n_ins), n_q))
        merged = []
        ki = 0
        for p in pos:
            while ki < p:
                merged.append(cmds[ki])
                ki += 1
            merged.append("?")
        out.append(enc_avl_prefix(merged))
    return out


def hid_tastiest():
    rng = random.Random(20200607)
    out = []
    for n, tmin in ((6000, -100), (5000, -60)):
        xs = rng.sample(range(-10 ** 4, 10 ** 4), n)
        ys = rng.sample(range(-10 ** 4, 10 ** 4), n)
        tops = [(x, y, rng.randint(tmin, 100)) for x, y in zip(xs, ys)]
        tops[0] = (tops[0][0], tops[0][1], 500)  # 保证存在正切片
        out.append(enc_tastiest(tops))
    return out


def hid_tilt():
    b1 = (
        ("#", ".", ".", ".", ".", ".", "#"),
        (".", ".", ".", ".", "o", ".", "."),
        ("#", ".", "#", ".", ".", ".", "."),
        (".", ".", ".", ".", "#", ".", "."),
        (".", "o", ".", ".", ".", "o", "."),
        ("#", ".", ".", "#", ".", ".", "."),
        (".", ".", "#", ".", ".", ".", "."),
    )
    t1 = (6, 3)
    b2 = (
        (".", ".", ".", "#", "o"),
        (".", "#", ".", ".", "."),
        (".", ".", "#", ".", "."),
        ("o", ".", ".", ".", "#"),
        ("#", ".", ".", ".", "."),
    )
    t2 = (4, 4)
    b3 = (
        (".", ".", "#", "."),
        (".", ".", "#", "."),
        (".", "o", "#", "o"),
        (".", ".", ".", "."),
    )
    t3 = (3, 0)
    return [enc_tilt(b1, t1), enc_tilt(b2, t2), enc_tilt(b3, t3)]


def hid_johnson():
    rng = random.Random(20200608)
    out = []
    # 两个 DAG（按编号连边，无环即无负环）
    for n, m in ((40, 160), (50, 200)):
        edges = set()
        while len(edges) < m:
            u = rng.randrange(0, n - 1)
            v = rng.randrange(u + 1, n)
            edges.add((u, v, rng.randint(-5, 15)))
        out.append(enc_johnson(n, sorted(edges)))
    # 一个带负环的图
    n, edges = 30, set()
    while len(edges) < 87:
        u = rng.randrange(0, n - 1)
        v = rng.randrange(u + 1, n)
        edges.add((u, v, rng.randint(-8, 5)))
    edges = sorted(edges)
    edges += [(5, 6, -3), (6, 7, -2), (7, 5, 0)]
    out.append(enc_johnson(n, edges))
    return out


def hid_short_company():
    rng = random.Random(20200609)
    out = []
    for s, n, k in ((8, 25, 8), (10, 20, 10)):
        C = ["Company-%d" % i for i in range(s)]
        P = [tuple(rng.randint(1, 400) for _ in range(n * k)) for _ in range(s)]
        out.append(enc_short_company(C, P, n, k))
    return out


HIDDEN = {
    "count-long-subarray": hid_count_long_subarray,
    "doubly-linked-list-basic": lambda: hid_dll(False),
    "doubly-linked-list-splice": lambda: hid_dll(True),
    "satisfying-booking": hid_booking,
    "count-anagram-substrings": hid_anagram,
    "avl-prefix-max": hid_avl_prefix,
    "tastiest-slice": hid_tastiest,
    "solve-tilt": hid_tilt,
    "johnson-apsp": hid_johnson,
    "short-company": hid_short_company,
}

# ================================================================ 生成

FILES = json.loads(r"""{
 "hw01/count_long_subarray.py": "def count_long_subarray(A):\n    '''\n    Input:  A     | Python Tuple of positive integers\n    Output: count | number of longest increasing subarrays of A\n    '''\n    count = 0\n    ##################\n    # YOUR CODE HERE #\n    ##################\n    return count\n\n\ndef main():\n    import sys\n    data = sys.stdin.read().split()\n    n = int(data[0])\n    A = tuple(int(x) for x in data[1:1 + n])\n    print(count_long_subarray(A))\n\n\nif __name__ == \"__main__\":\n    main()\n",
 "hw01/doubly_linked_basic.py": "class Doubly_Linked_List_Node:\n    def __init__(self, x):\n        self.item = x\n        self.prev = None\n        self.next = None\n\n    def later_node(self, i):\n        if i == 0: return self\n        assert self.next\n        return self.next.later_node(i - 1)\n\nclass Doubly_Linked_List_Seq:\n    def __init__(self):\n        self.head = None\n        self.tail = None\n\n    def __iter__(self):\n        node = self.head\n        while node:\n            yield node.item\n            node = node.next\n\n    def build(self, X):\n        for a in X:\n            self.insert_last(a)\n\n    def insert_first(self, x):\n        ###########################\n        # Part (a): Implement me! #\n        ###########################\n        pass\n\n    def insert_last(self, x):\n        ###########################\n        # Part (a): Implement me! #\n        ###########################\n        pass\n\n    def delete_first(self):\n        x = None\n        ###########################\n        # Part (a): Implement me! #\n        ###########################\n        return x\n\n    def delete_last(self):\n        x = None\n        ###########################\n        # Part (a): Implement me! #\n        ###########################\n        return x\n\n\ndef main():\n    import sys\n    data = sys.stdin.read().split('\\n')\n    q = int(data[0])\n    DS = Doubly_Linked_List_Seq()\n    out = []\n    for k in range(1, q + 1):\n        op = data[k].split()\n        if op[0] == 'insert_first':\n            DS.insert_first(int(op[1]))\n        elif op[0] == 'insert_last':\n            DS.insert_last(int(op[1]))\n        elif op[0] == 'delete_first':\n            out.append(str(DS.delete_first()))\n        elif op[0] == 'delete_last':\n            out.append(str(DS.delete_last()))\n    out.append(' '.join(str(x) for x in DS))\n    print('\\n'.join(out))\n\n\nif __name__ == \"__main__\":\n    main()\n",
 "hw01/doubly_linked_splice.py": "class Doubly_Linked_List_Node:\n    def __init__(self, x):\n        self.item = x\n        self.prev = None\n        self.next = None\n\n    def later_node(self, i):\n        if i == 0: return self\n        assert self.next\n        return self.next.later_node(i - 1)\n\nclass Doubly_Linked_List_Seq:\n    def __init__(self):\n        self.head = None\n        self.tail = None\n\n    def __iter__(self):\n        node = self.head\n        while node:\n            yield node.item\n            node = node.next\n\n    def build(self, X):\n        for a in X:\n            self.insert_last(a)\n\n    def insert_first(self, x):\n        new = Doubly_Linked_List_Node(x)\n        new.next = self.head\n        if self.head:\n            self.head.prev = new\n        else:\n            self.tail = new\n        self.head = new\n\n    def insert_last(self, x):\n        new = Doubly_Linked_List_Node(x)\n        new.prev = self.tail\n        if self.tail:\n            self.tail.next = new\n        else:\n            self.head = new\n        self.tail = new\n\n    def delete_first(self):\n        x = self.head.item\n        self.head = self.head.next\n        if self.head:\n            self.head.prev = None\n        else:\n            self.tail = None\n        return x\n\n    def delete_last(self):\n        x = self.tail.item\n        self.tail = self.tail.prev\n        if self.tail:\n            self.tail.next = None\n        else:\n            self.head = None\n        return x\n\n    def remove(self, x1, x2):\n        L2 = Doubly_Linked_List_Seq()\n        ###########################\n        # Part (b): Implement me! # \n        ###########################\n        return L2\n\n    def splice(self, x, L2):\n        ###########################\n        # Part (c): Implement me! # \n        ###########################\n        pass\n\n\ndef main():\n    import sys\n    data = sys.stdin.read().split('\\n')\n    q = int(data[0])\n    DS = Doubly_Linked_List_Seq()\n    out = []\n    for k in range(1, q + 1):\n        op = data[k].split()\n        if op[0] == 'insert_first':\n            DS.insert_first(int(op[1]))\n        elif op[0] == 'insert_last':\n            DS.insert_last(int(op[1]))\n        elif op[0] == 'delete_first':\n            out.append(str(DS.delete_first()))\n        elif op[0] == 'delete_last':\n            out.append(str(DS.delete_last()))\n        elif op[0] == 'splice' and DS.head:\n            i, n = int(op[1]), int(op[2])\n            L = Doubly_Linked_List_Seq()\n            L.build(range(n))\n            x1 = DS.head.later_node(i)\n            x2 = x1.next\n            DS.splice(x1, L)\n            assert x2 != None\n            for _ in range(n):\n                L = DS.remove(x1.next, x2.prev)\n                x2 = x1.next\n                DS.splice(x1, L)\n    out.append(' '.join(str(x) for x in DS))\n    print('\\n'.join(out))\n\n\nif __name__ == \"__main__\":\n    main()\n",
 "hw02/count_anagram.py": "def count_anagram_substrings(T, S):\n    '''\n    Input:  T | String\n            S | Tuple of strings S_i of equal length k < |T|\n    Output: A | Tuple of integers a_i:\n              | the anagram substring count of S_i in T\n    '''\n    ##################\n    # YOUR CODE HERE #\n    ##################\n    return tuple(A)\n\n\ndef main():\n    import sys\n    data = sys.stdin.read().split('\\n')\n    T = data[0].strip()\n    k, q = map(int, data[1].split())\n    S = tuple(data[2 + i].strip() for i in range(q))\n    print('\\n'.join(str(a) for a in count_anagram_substrings(T, S)))\n\n\nif __name__ == \"__main__\":\n    main()\n",
 "hw02/satisfying_booking.py": "def satisfying_booking(R):\n    '''\n    Input:  R | Tuple of |R| talk request tuples (s, t)\n    Output: B | Tuple of room booking triples (k, s, t)\n              | that is the booking schedule that satisfies R\n    '''\n    ##################\n    # YOUR CODE HERE #\n    ##################\n    return tuple(B)\n\n\ndef main():\n    import sys\n    data = sys.stdin.read().split()\n    m = int(data[0])\n    R = []\n    idx = 1\n    for _ in range(m):\n        R.append((int(data[idx]), int(data[idx + 1])))\n        idx += 2\n    B = satisfying_booking(tuple(R))\n    print('\\n'.join('%d %d %d' % b for b in B))\n\n\nif __name__ == \"__main__\":\n    main()\n",
 "hw03/avl_prefix.py": "from avl_tree import AVL_Node, AVL_Tree\nfrom set_avl_tree import BST_Node, Set_AVL_Tree\n#######################################\n# DO NOT REMOVE THIS IMPORT STATEMENT #\n# DO NOT MODIFY IMPORTED CODE         #\n#######################################\n\nclass Key_Val_Item:\n    def __init__(self, key, val):\n        self.key = key\n        self.val = val\n\n    def __str__(self):\n        return \"%s,%s\" % (self.key, self.val)\n\nclass Part_B_Node(BST_Node):\n    def subtree_update(A):\n        super().subtree_update()\n        #########################################\n        # ADD ANY NEW SUBTREE AUGMENTATION HERE #\n        #########################################\n\nclass Part_B_Tree(Set_AVL_Tree):\n    def __init__(self):\n        super().__init__(Part_B_Node)\n\n    def max_prefix(self):\n        '''\n        Output: (k, s) | a key k stored in tree whose\n                       | prefix sum s is maximum\n        '''\n        k, s = 0, 0\n        ##################\n        # YOUR CODE HERE #\n        ##################\n        return (k, s)\n\n\ndef main():\n    import sys\n    data = sys.stdin.read().split('\\n')\n    q = int(data[0])\n    B = Part_B_Tree()\n    out = []\n    for i in range(1, q + 1):\n        op = data[i].split()\n        if op[0] == '+':\n            B.insert(Key_Val_Item(int(op[1]), int(op[2])))\n        elif op[0] == '?':\n            k, s = B.max_prefix()\n            out.append(str(s))\n    print('\\n'.join(out))\n\n\nif __name__ == \"__main__\":\n    main()\n",
 "hw03/tastiest_slice.py": "from set_avl_tree import BST_Node, Set_AVL_Tree\n#######################################\n# DO NOT REMOVE THIS IMPORT STATEMENT #\n# DO NOT MODIFY IMPORTED CODE         #\n#######################################\n\nclass Key_Val_Item:\n    def __init__(self, key, val):\n        self.key = key\n        self.val = val\n\n    def __str__(self): \n        return \"%s,%s\" % (self.key, self.val)\n\nclass Part_B_Node(BST_Node):\n    def subtree_update(A):\n        super().subtree_update()\n        #########################################\n        # ADD ANY NEW SUBTREE AUGMENTATION HERE #\n        #########################################\n\nclass Part_B_Tree(Set_AVL_Tree):\n    def __init__(self): \n        super().__init__(Part_B_Node)\n\n    def max_prefix(self):\n        '''\n        Output: (k, s) | a key k stored in tree whose\n                       | prefix sum s is maximum\n        '''\n        k, s = 0, 0\n        ##################\n        # YOUR CODE HERE #\n        ##################\n        return (k, s)\n\ndef tastiest_slice(toppings):\n    '''\n    Input:  toppings | List of integer tuples (x,y,t) representing \n                     | a topping at (x,y) with tastiness t\n    Output: tastiest | Tuple (X,Y,T) representing a tastiest slice \n                     | at (X,Y) with tastiness T\n    '''\n    B = Part_B_Tree()   # use data structure from part (b)\n    X, Y, T = 0, 0, 0\n    ##################\n    # YOUR CODE HERE #\n    ##################\n    return (X, Y, T)\n\ndef main():\n    import sys\n    data = sys.stdin.read().split()\n    m = int(data[0])\n    toppings = []\n    idx = 1\n    for _ in range(m):\n        toppings.append((int(data[idx]), int(data[idx + 1]), int(data[idx + 2])))\n        idx += 3\n    X, Y, T = tastiest_slice(toppings)\n    s = sum(t for (x, y, t) in toppings if x <= X and y <= Y)\n    print(T if s == T else -1)\n\n\nif __name__ == \"__main__\":\n    main()\n",
 "hw04/johnson.py": "INF = 99999     # distance magnitudes will not be larger than this number\n\ndef johnson(n, S):\n    '''\n    Input:  n | Number of vertices in the graph\n            S | Tuple of triples (u, v, w) representing edge (u, v) of weight w\n    Output: D | Tuple of tuples where D[u][v] is the distance from u to v\n              |   or INF if v is not reachable from u\n              |   or None if the input graph contains a negative-weight cycle\n    '''\n    D = [[INF for _ in range(n)] for _ in range(n)]\n    ##################\n    # YOUR CODE HERE #\n    ##################\n    D = tuple(tuple(row) for row in D)\n    return D\n\n####################################\n# USE BUT DO NOT MODIFY CODE BELOW #\n####################################\ndef bellman_ford(Adj, w, s):    # from R12\n    '''\n    Input: Adj | Direct access array mapping a vertex to a list of adjacencies\n             w | Function w(u, v): weight of the edge from u to v\n             s | Vertex where 0 <= s < |Adj|\n    Output:  d | Direct access array mapping a vertex to distance from s\n               |   or INF if v is not reachable from u\n               |   or None if the input graph contains a negative-weight cycle\n        parent | Direct access array mapping a vertex to parent on shortest path\n    '''\n    d = [INF for _ in Adj]\n    parent = [None for _ in Adj]\n    d[s], parent[s] = 0, None\n    V = len(Adj)\n    for k in range(V - 1):\n        for u in range(V):\n            for v in Adj[u]:\n                if (d[v] > d[u] + w(u, v)) and (d[u] < INF):\n                    d[v] = d[u] + w(u, v)\n                    parent[v] = u\n    for u in range(V):\n        for v in Adj[u]:\n            if d[v] > d[u] + w(u,v):\n                return None\n    return d, parent\n\ndef dijkstra(Adj, w, s):        # from R13\n    '''\n    Input: Adj | Direct access array mapping a vertex to a list of adjacencies\n             w | Function w(u, v): non-negative weight of the edge from u to v\n             s | Vertex where 0 <= s < |Adj|\n    Output:  d | Direct access array mapping a vertex to distance from s\n               |   or INF if v is not reachable from u\n        parent | Direct access array mapping a vertex to parent on shortest path\n    '''\n    d = [INF for _ in Adj]\n    parent = [None for _ in Adj]\n    d[s], parent[s] = 0, None\n    Q = PriorityQueue()\n    V = len(Adj)\n    for v in range(V):\n        Q.insert(v, d[v])\n    for _ in range(V):\n        u = Q.extract_min()\n        for v in Adj[u]:\n            if (d[v] > d[u] + w(u, v)) and (d[u] < INF):\n                d[v] = d[u] + w(u, v)\n                parent[v] = u\n            Q.decrease_key(v, d[v])\n    return d, parent\n\nclass Item:\n    def __init__(self, label, key):\n        self.label, self.key = label, key\n\nclass PriorityQueue:\n    def __init__(self):\n        self.A = []\n        self.label2idx = {}\n\n    def min_heapify_up(self, c):            \n        if c == 0: return\n        p = (c - 1) // 2\n        if self.A[p].key > self.A[c].key:   \n            self.A[c], self.A[p] = self.A[p], self.A[c]         \n            self.label2idx[self.A[c].label] = c\n            self.label2idx[self.A[p].label] = p\n            self.min_heapify_up(p)         \n\n    def min_heapify_down(self, p):          \n        if p >= len(self.A): return\n        l = 2 * p + 1\n        r = 2 * p + 2\n        if l >= len(self.A): l = p\n        if r >= len(self.A): r = p\n        c = l if self.A[r].key > self.A[l].key else r \n        if self.A[p].key > self.A[c].key:             \n            self.A[c], self.A[p] = self.A[p], self.A[c]         \n            self.label2idx[self.A[c].label] = c\n            self.label2idx[self.A[p].label] = p\n            self.min_heapify_down(c)       \n\n    def insert(self, label, key):\n        self.A.append(Item(label, key))\n        idx = len(self.A) - 1\n        self.label2idx[self.A[idx].label] = idx\n        self.min_heapify_up(idx)\n\n    def extract_min(self):\n        self.A[0], self.A[-1] = self.A[-1], self.A[0]\n        self.label2idx[self.A[0].label] = 0\n        del self.label2idx[self.A[-1].label]\n        min_label = self.A.pop().label\n        self.min_heapify_down(0)\n        return min_label\n\n    def decrease_key(self, label, key):\n        if label in self.label2idx:\n            idx = self.label2idx[label]\n            if key < self.A[idx].key:\n                self.A[idx].key = key\n                self.min_heapify_up(idx)\n\ndef main():\n    import sys\n    data = sys.stdin.read().split()\n    n, m = int(data[0]), int(data[1])\n    S = []\n    idx = 2\n    for _ in range(m):\n        S.append((int(data[idx]), int(data[idx + 1]), int(data[idx + 2])))\n        idx += 3\n    D = johnson(n, tuple(S))\n    if D is None:\n        print(\"None\")\n    else:\n        print('\\n'.join(' '.join(str(x) for x in row) for row in D))\n\n\nif __name__ == \"__main__\":\n    main()\n",
 "hw04/solve_tilt.py": "def solve_tilt(B, t):\n    '''\n    Input:  B | Starting board configuration\n            t | Tuple t = (x, y) representing the target square\n    Output: M | List of moves that solves B (or None if B not solvable)\n    '''\n    M = []\n    ##################\n    # YOUR CODE HERE #\n    ##################\n    return M\n\n####################################\n# USE BUT DO NOT MODIFY CODE BELOW #\n####################################\ndef move(B, d):\n    '''\n    Input:  B  | Board configuration\n            d  | Direction: either 'up', down', 'left', or 'right'\n    Output: B_ | New configuration made by tilting B in direction d\n    '''\n    n = len(B)\n    B_ = list(list(row) for row in B)\n    if d == 'up':\n        for x in range(n):  \n            y_ = 0          \n            for y in range(n):\n                if (B_[y][x] == 'o') and (B_[y_][x] == '.'):\n                    B_[y][x], B_[y_][x] = B_[y_][x], B_[y][x]\n                    y_ += 1\n                if (B_[y][x] != '.') or (B_[y_][x] != '.'):\n                    y_ = y\n    if d == 'down':\n        for x in range(n):  \n            y_ = n - 1\n            for y in range(n - 1, -1, -1):\n                if (B_[y][x] == 'o') and (B_[y_][x] == '.'):\n                    B_[y][x], B_[y_][x] = B_[y_][x], B_[y][x]\n                    y_ -= 1\n                if (B_[y][x] != '.') or (B_[y_][x] != '.'):\n                    y_ = y\n    if d == 'left':\n        for y in range(n):  \n            x_ = 0          \n            for x in range(n):\n                if (B_[y][x] == 'o') and (B_[y][x_] == '.'):\n                    B_[y][x], B_[y][x_] = B_[y][x_], B_[y][x]\n                    x_ += 1\n                if (B_[y][x] != '.') or (B_[y][x_] != '.'):\n                    x_ = x\n    if d == 'right':\n        for y in range(n):  \n            x_ = n - 1\n            for x in range(n - 1, -1, -1):\n                if (B_[y][x] == 'o') and (B_[y][x_] == '.'):\n                    B_[y][x], B_[y][x_] = B_[y][x_], B_[y][x]\n                    x_ -= 1\n                if (B_[y][x] != '.') or (B_[y][x_] != '.'):\n                    x_ = x\n    B_ = tuple(tuple(row) for row in B_)\n    return B_\n\ndef board_str(B):\n    '''\n    Input:  B | Board configuration\n    Output: s | ASCII string representing configuration B\n    '''\n    n = len(B)\n    rows = ['+' + ('-'*n) + '+']\n    for row in B:\n        rows.append('|' + ''.join(row) + '|')\n    rows.append(rows[0])\n    S = '\\n'.join(rows)\n    return S\n\ndef main():\n    import sys\n    data = sys.stdin.read().split('\\n')\n    n = int(data[0])\n    B = tuple(tuple(data[1 + y].strip()) for y in range(n))\n    xt, yt = map(int, data[1 + n].split())\n    t = (xt, yt)\n    M = solve_tilt(B, t)\n    if M is None:\n        print(-1)\n        return\n    for d in M:\n        B = move(B, d)\n    if B[yt][xt] == 'o':\n        print(len(M))\n    else:\n        print(-1)\n\n\nif __name__ == \"__main__\":\n    main()\n",
 "hw05/short_company.py": "def short_company(C, P, n, k):\n    '''\n    Input:  C | Tuple of s = |C| strings representing names of companies\n            P | Tuple of s lists each of size nk representing prices\n            n | Number of days of price information\n            k | Number of prices in one day\n    Output: c | Name of a company with highest shorting value\n            S | List containing a longest subsequence of \n              | decreasing prices from c that doesn't skip days\n    '''\n    c = C[0]\n    S = []\n    ##################\n    # YOUR CODE HERE #\n    ##################\n    return (c, S)\n\ndef main():\n    import sys\n    data = sys.stdin.read().split('\\n')\n    s, n, k = map(int, data[0].split())\n    C = []\n    for i in range(s):\n        C.append(data[1 + i].rstrip('\\r\\n'))\n    P = []\n    for i in range(s):\n        row = list(map(int, data[1 + s + i].split()))\n        assert len(row) == n * k\n        P.append(tuple(row))\n    c, S = short_company(tuple(C), tuple(P), n, k)\n    idx = None\n    for i in range(s):\n        if c == C[i]:\n            idx = i\n            break\n    if idx is None:\n        print(-1)\n        return\n    for j in range(1, len(S)):\n        if S[j] >= S[j - 1]:\n            print(-1)\n            return\n    q = 0\n    p = P[idx]\n    for j in range(len(p)):\n        if q < len(S) and p[j] == S[q]:\n            q += 1\n    if q != len(S):\n        print(-1)\n        return\n    print(c)\n    print(len(S))\n\n\nif __name__ == \"__main__\":\n    main()\n",
 "hw03/avl_tree.py": "def height(A):\n    if A:   return A.height\n    else:   return -1\n\nclass AVL_Node:\n    def __init__(A, x):                     # O(1)\n        A.item   = x\n        A.left   = None\n        A.right  = None\n        A.parent = None\n        A.subtree_update()\n\n    def subtree_update(A):                  # O(1)\n        A.height = 1 + max(height(A.left), height(A.right))\n\n    def skew(A):                            # O(1)\n        return height(A.right) - height(A.left)\n\n    def subtree_iter(A):                    # O(n)\n        if A.left:   yield from A.left.subtree_iter()\n        yield A\n        if A.right:  yield from A.right.subtree_iter()\n\n    def subtree_first(A):                   # O(log n)\n        if A.left:  return A.left.subtree_first()\n        else:       return A\n\n    def subtree_last(A):                    # O(log n)\n        if A.right: return A.right.subtree_last()\n        else:       return A\n\n    def successor(A):                       # O(log n)\n        if A.right: return A.right.subtree_first()\n        while A.parent and (A is A.parent.right):\n            A = A.parent\n        return A.parent\n\n    def predecessor(A):                     # O(log n)\n        if A.left:  return A.left.subtree_last()\n        while A.parent and (A is A.parent.left):\n            A = A.parent\n        return A.parent\n\n    def subtree_insert_before(A, B):        # O(log n)\n        if A.left:\n            A = A.left.subtree_last()\n            A.right, B.parent = B, A\n        else:\n            A.left,  B.parent = B, A\n        A.maintain()\n\n    def subtree_insert_after(A, B):         # O(log n)\n        if A.right:\n            A = A.right.subtree_first()\n            A.left,  B.parent = B, A\n        else:\n            A.right, B.parent = B, A\n        A.maintain()\n\n    def subtree_delete(A):                 # O(log n)\n        if A.left or A.right:\n            if A.left:  B = A.predecessor()\n            else:       B = A.successor()\n            A.item, B.item = B.item, A.item\n            return B.subtree_delete()\n        if A.parent:\n            if A.parent.left is A:  A.parent.left  = None\n            else:                   A.parent.right = None\n            A.parent.maintain()\n        return A\n\n    def subtree_rotate_right(D):            # O(1)\n        assert D.left\n        B, E = D.left, D.right\n        A, C = B.left, B.right\n        D, B = B, D\n        D.item, B.item = B.item, D.item\n        B.left, B.right = A, D\n        D.left, D.right = C, E\n        if A: A.parent = B\n        if E: E.parent = D\n        B.subtree_update()\n        D.subtree_update()\n\n    def subtree_rotate_left(B):              # O(1)\n        assert B.right\n        A, D = B.left, B.right\n        C, E = D.left, D.right\n        B, D = D, B\n        B.item, D.item = D.item, B.item\n        D.left, D.right = B, E\n        B.left, B.right = A, C\n        if A: A.parent = B\n        if E: E.parent = D              \n        B.subtree_update()\n        D.subtree_update()\n\n    def rebalance(A):                       # O(1)\n        if A.skew() == 2:\n            if A.right.skew() < 0:\n                A.right.subtree_rotate_right()\n            A.subtree_rotate_left()\n        elif A.skew() == -2:\n            if A.left.skew() > 0:\n                A.left.subtree_rotate_left()\n            A.subtree_rotate_right()\n\n    def maintain(A):                        # O(log n)\n        A.rebalance()\n        A.subtree_update()\n        if A.parent: A.parent.maintain()\n\n    def __str__(A):                          # O(n log^2 n)\n        s = str(A.item)\n        SL = str(A.left).split(\"\\n\")  if A.left  else [\"\"]\n        SR = str(A.right).split(\"\\n\") if A.right else [\"\"]\n        wl, ws, wr = len(SL[0]), len(s), len(SR[0])\n        lpad, spad, rpad = [\" \" * w for w in (wl, ws, wr)]\n        cl, cr = len(SL[0].lstrip(\" _\")), len(SR[0].rstrip(\" _\"))\n        S = [\" \"*(wl - cl) + \"_\"*cl + s + \"_\"*cr + \" \"*(wr - cr)]\n        for i in range(max(len(SL), len(SR))):\n            l = SL[i] if i < len(SL) else lpad\n            r = SR[i] if i < len(SR) else rpad\n            S.append(l + spad + r)\n        return \"\\n\".join(S)\n\nclass AVL_Tree:\n    def __init__(T, Node_Type):\n        T.root = None\n        T.size = 0\n        T.Node_Type = Node_Type\n\n    def __str__(T): return str(T.root)\n    def __len__(T): return T.size\n    def __iter__(T): \n        if T.root: \n            for A in T.root.subtree_iter():\n                yield A.item\n",
 "hw03/set_avl_tree.py": "from avl_tree    import AVL_Node, AVL_Tree\n\nclass BST_Node(AVL_Node):\n    def subtree_find(A, k):                # O(log n)\n        if k < A.item.key:\n            if A.left:  return A.left.subtree_find(k)\n        elif k > A.item.key:\n            if A.right: return A.right.subtree_find(k)\n        else:           return A\n        return None\n\n    def subtree_find_next(A, k):           # O(log n)\n        if A.item.key <= k:   \n            if A.right: return A.right.subtree_find_next(k)\n            else:       return None\n        elif A.left:\n            B = A.left.subtree_find_next(k)\n            if B:       return B\n        return A\n\n    def subtree_find_prev(A, k):            # O(log n)\n        if A.item.key >= k:   \n            if A.left:  return A.left.subtree_find_prev(k)\n            else:       return None\n        elif A.right:\n            B = A.right.subtree_find_prev(k)\n            if B:       return B\n        return A\n\n    def subtree_insert(A, B):               # O(log n)\n        if B.item.key < A.item.key:\n            if A.left:  A.left.subtree_insert(B)\n            else:       A.subtree_insert_before(B)\n        elif B.item.key > A.item.key:\n            if A.right: A.right.subtree_insert(B)\n            else:       A.subtree_insert_after(B)\n        else:    A.item = B.item\n\nclass Set_AVL_Tree(AVL_Tree):\n    def __init__(self, Node_Type = BST_Node): \n        super().__init__(Node_Type)\n\n    def iter_order(self): yield from self   # O(n)\n\n    def build(self, A):                     # O(n log n)\n        for x in A: self.insert(x)\n        \n    def find_min(self):                     # O(log n)\n        if self.root:   return self.root.subtree_first().item\n\n    def find_max(self):                     # O(log n)\n        if self.root:   return self.root.subtree_last().item\n\n    def find(self, k):                      # O(log n)\n        if self.root:\n            node = self.root.subtree_find(k)\n            if node:    return node.item\n\n    def find_next(self, k):                 # O(log n)\n        if self.root:\n            node = self.root.subtree_find_next(k)\n            if node:    return node.item\n\n    def find_prev(self, k):                 # O(log n)\n        if self.root:\n            node = self.root.subtree_find_prev(k)\n            if node:    return node.item\n\n    def insert(self, x):                    # O(log n)\n        new_node = self.Node_Type(x)\n        if self.root:   \n            self.root.subtree_insert(new_node)\n            if new_node.parent is None: return False\n        else:           \n            self.root = new_node\n        self.size += 1\n        return True\n\n    def delete(self, k):                    # O(log n)\n        assert self.root\n        node = self.root.subtree_find(k)\n        assert node\n        ext = node.subtree_delete()\n        if ext.parent is None:  self.root = None\n        self.size -= 1\n        return ext.item\n"
}""")
# FILES: {"<pack>/<路径>": 骨架全文}；editable 见下
EDITABLE = {
    "hw01": {"count-long-subarray": ["count_long_subarray.py"],
             "doubly-linked-list-basic": ["doubly_linked_basic.py"],
             "doubly-linked-list-splice": ["doubly_linked_splice.py"]},
    "hw02": {"satisfying-booking": ["satisfying_booking.py"],
             "count-anagram-substrings": ["count_anagram.py"]},
    "hw03": {"avl-prefix-max": ["avl_prefix.py"],
             "tastiest-slice": ["tastiest_slice.py"]},
    "hw04": {"solve-tilt": ["solve_tilt.py"],
             "johnson-apsp": ["johnson.py"]},
    "hw05": {"short-company": ["short_company.py"]},
}
READONLY = {  # 只读伴随文件（官方模板，判题时一并下发）
    "avl-prefix-max": ["avl_tree.py", "set_avl_tree.py"],
    "tastiest-slice": ["avl_tree.py", "set_avl_tree.py"],
}


def problem_json(p):
    pub = public_cases(p["id"])
    hid = HIDDEN[p["id"]]()
    cases = ([{"input": i, "output": "", "hidden": False} for i in pub]
             + [{"input": i, "output": "", "hidden": True} for i in hid])
    editable = list(EDITABLE[p["pack"]][p["id"]])
    files = editable + READONLY.get(p["id"], [])
    prob = {
        "format": "hiana-problem@1",
        "id": p["id"],
        "title": p["title"],
        "titleEn": p["titleEn"],
        "kind": "io",
        "languages": ["python"],
        "difficulty": p["difficulty"],
        "source": PACKS[p["pack"]]["source"],
        "license": LICENSE,
        "statement": p["statement"],
        "statementEn": p["statement_en"],
        "editable": editable,
        "focus": {"file": editable[0]},
        "tests": {"kind": "io", "cases": cases, "compare": "exact"},
        "timeMs": p["time_ms"],
        "memoryMb": 256,
        "knowledge": p["knowledge"],
        "hints": p["hints"],
        "tags": p["tags"],
    }
    tree = {f: FILES["%s/%s" % (p["pack"], f)] for f in files}
    return prob, tree


def build(pack_ids):
    for pack_id in pack_ids:
        pack = PACKS[pack_id]
        probs_meta = [p for p in PROBLEMS if p["pack"] == pack_id]
        problems, trees = [], {}
        for p in probs_meta:
            prob, tree = problem_json(p)
            problems.append(prob)
            trees.update(tree)
        assignment = {
            "format": "hiana-assignment@1",
            "course": "6-006",
            "id": pack_id,
            "title": pack["title"],
            "semester": "sp20",
            "language": "zh",
            "source": pack["source"],
            "license": LICENSE,
            "item": pack["item"],
            "repoDir": pack["repo"],
            "intro": pack["intro"],
            "problems": problems,
        }
        out = PUB / pack_id
        (out / "files").mkdir(parents=True, exist_ok=True)
        for name, text in trees.items():
            (out / "files" / name).write_text(text, encoding="utf8")
        with open(out / "assignment.json", "w", encoding="utf8") as f:
            json.dump(assignment, f, ensure_ascii=False, indent=1)
        n_pub = sum(len([c for c in p["tests"]["cases"] if not c["hidden"]]) for p in problems)
        n_hid = sum(len([c for c in p["tests"]["cases"] if c["hidden"]]) for p in problems)
        print("生成 %s：%d 题（公开用例 %d，隐藏用例 %d），文件 %d 个"
              % (pack_id, len(problems), n_pub, n_hid, len(trees)))


if __name__ == "__main__":
    args = sys.argv[1:] or list(PACKS)
    build(args)
