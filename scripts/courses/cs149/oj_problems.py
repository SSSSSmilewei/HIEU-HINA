#!/usr/bin/env python3
"""CS149 站内编程作业的题目定义（被 gen_oj.py 使用）。

- 9 道 C++ io 题：std::thread / std::atomic / mutex / condition_variable（判题沙箱实测
  g++ 12.2 -std=c++17 无需 -pthread 即可链接 std::thread）。
- 1 道 ctest 题（C + OpenMP）：官方测试驱动只读文件 + cflags -fopenmp。
- 输入数据固定种子生成，重跑不变；「输出与线程调度顺序无关」是全部题目的设计约束，
  骨架可编译可运行、输出必错（WA），参考解见 .staging/cs149-refs/（不进仓库）。"""

import random


def io_lines(*lines):
    return "\n".join(lines) + "\n"


# ---------- pa1-parallel-perf：多线程 Mandelbrot 与同步 ----------

MB_STATIC_IN = io_lines("16 12 32 4")

def mb_static_cases():
    return [
        (False, MB_STATIC_IN),
        (True, io_lines("64 48 256 8")),
        (True, io_lines("100 70 512 3")),   # H 不整除 T，考察行带划分
        (True, io_lines("8 8 64 1")),
    ]


MB_DYN_IN = io_lines("16 12 32 4")

def mb_dyn_cases():
    return [
        (False, MB_DYN_IN),
        (True, io_lines("64 48 256 8")),
        (True, io_lines("100 70 512 5")),
        (True, io_lines("12 9 128 12")),
    ]


SPIN_IN = io_lines("4 100")

def spin_cases():
    return [
        (False, SPIN_IN),
        (True, io_lines("8 5000")),
        (True, io_lines("16 200")),
        (True, io_lines("2 1")),
    ]


# ---------- pa2-task-system：任务图与生产者消费者 ----------

TG_IN = io_lines("6 6", "0 2", "1 2", "2 3", "2 4", "3 5", "4 5")

def tg_dag(seed, n, maxpred=3):
    rng = random.Random(seed)
    deps = []
    for v in range(1, n):
        for u in rng.sample(range(v), min(v, rng.randint(1, maxpred))):
            deps.append((u, v))
    return deps

def task_graph_cases():
    deps = tg_dag(14921, 60, 3)
    big = tg_dag(14922, 200, 4)
    return [
        (False, TG_IN),
        (True, io_lines(f"60 {len(deps)}", *[f"{u} {v}" for u, v in deps])),
        (True, io_lines(f"200 {len(big)}", *[f"{u} {v}" for u, v in big])),
        (True, io_lines("4 3", "0 1", "1 2", "2 3")),  # 纯链
    ]


BQ_IN = io_lines("3 2 5 2")

def bq_cases():
    return [
        (False, BQ_IN),
        (True, io_lines("5 4 1000 8")),
        (True, io_lines("1 1 100000 1")),
        (True, io_lines("8 3 250 3")),
    ]


# ---------- pa3-data-parallel：并行扫描与流压缩 ----------

SCAN_IN = io_lines("8", "3 1 4 1 5 9 2 6")

def scan_cases():
    rng = random.Random(14931)
    small = [rng.randint(-100, 100) for _ in range(64)]
    big = [rng.randint(-1000000, 1000000) for _ in range(65536)]
    return [
        (False, SCAN_IN),
        (True, io_lines("64", " ".join(map(str, small)))),
        (True, io_lines("65536", " ".join(map(str, big)))),
        (True, io_lines("2", "0 0")),
    ]


COMPACT_IN = io_lines("10", "0 7 0 3 0 0 5 2 0 9")

def compact_cases():
    rng = random.Random(14932)
    xs = [rng.choice([0, 0, 0, 1, -2, 5, 0, 100]) for _ in range(10000)]
    allz = [0] * 128
    return [
        (False, COMPACT_IN),
        (True, io_lines("10000", " ".join(map(str, xs)))),
        (True, io_lines("128", " ".join(map(str, allz)))),
        (True, io_lines("5", "1 2 3 4 5")),
    ]


# ---------- pa4-graphs-shared：图计算与共享内存 ----------

PR_IN = io_lines("5 6 3 0.85", "0 1", "0 2", "1 2", "2 3", "3 0", "4 0")

def pr_graph(seed, v, e):
    rng = random.Random(seed)
    edges = set()
    while len(edges) < e:
        u = rng.randrange(v)
        w = rng.randrange(v)
        if u != w:
            edges.add((u, w))
    return sorted(edges)

def pagerank_cases():
    edges = pr_graph(14941, 60, 240)
    big = pr_graph(14942, 200, 800)
    return [
        (False, PR_IN),
        (True, io_lines(f"60 {len(edges)} 20 0.85", *[f"{u} {w}" for u, w in edges])),
        (True, io_lines(f"200 {len(big)} 30 0.85", *[f"{u} {w}" for u, w in big])),
    ]


BFS_IN = io_lines("6 6 0", "0 1", "0 2", "1 3", "2 3", "3 4", "5 5")

def bfs_graph(seed, v, e):
    rng = random.Random(seed)
    edges = set()
    while len(edges) < e:
        u = rng.randrange(v)
        w = rng.randrange(v)
        if u != w:
            edges.add((u, w) if rng.random() < 0.5 else (w, u))
    return sorted(edges)

def bfs_cases():
    edges = bfs_graph(14951, 100, 260)
    big = bfs_graph(14952, 500, 1200)
    return [
        (False, BFS_IN),
        (True, io_lines(f"100 {len(edges)} 0", *[f"{u} {w}" for u, w in edges])),
        (True, io_lines(f"500 {len(big)} 7", *[f"{u} {w}" for u, w in big])),
    ]


# ctest 用例（OpenMP）：期望输出固定为通过行
OMP_CASES = [
    (False, ""),
    (True, ""),
    (True, ""),
]


# ======================= 题面与骨架 =======================

CPP_SKEL = """// 读入全部输入（骨架：先保证程序能编译运行，把 TODO 补成正确实现）。
#include <cstdio>
#include <thread>
#include <vector>

int main() {
    // TODO: 在这里实现多线程逻辑
    return 0;
}
"""

MB_NOTE = (
    "像素 $(r, c)$（第 $r$ 行第 $c$ 列，从 0 开始）对应复数 $c_0 = -2.5 + 3.5c/W$、"
    "$c_1 = -1.0 + 2.0r/H$。从 $z = 0$ 起迭代 $z \\leftarrow z^2 + (c_0 + j c_1)$，"
    "迭代计数 $t$ 从 0 开始，只要 $t < \\mathit{max\\\\_iter}$ 且 $|z|^2 \\le 4$ 就再迭代一次；"
    "该像素的值就是最终的 $t$。"
)
MB_NOTE_EN = (
    "Pixel $(r, c)$ (row $r$, column $c$, both 0-based) maps to the complex number "
    "$c_0 = -2.5 + 3.5c/W$, $c_1 = -1.0 + 2.0r/H$. Starting from $z = 0$, iterate "
    "$z \\leftarrow z^2 + (c_0 + j c_1)$; the iteration count $t$ starts at 0 and increments as long "
    "as $t < \\mathit{max\\\\_iter}$ and $|z|^2 \\le 4$. The pixel's value is the final $t$."
)

MB_STATIC = {
    "pid": "mandelbrot-static-threads",
    "title_zh": "第 1 题：多线程静态划分渲染 Mandelbrot",
    "title_en": "Task 1: Multi-Threaded Mandelbrot with Static Partitioning",
    "difficulty": "easy",
    "lang": "cpp",
    "statement": (
        "用 $T$ 个**线程**把 Mandelbrot 集渲染按行带**静态划分**并行化（对应官方作业 1 与第 5 讲"
        "「工作分布」）。约定：\n\n" + MB_NOTE + "\n\n"
        "**要求**：起 $T$ 个 `std::thread`，第 $t$ 号线程负责连续行带 $[tH/T,\\\\ (t+1)H/T)$，"
        "每个线程各自累加自己行带的迭代总数。输出与调度无关，判题只查正确性。\n\n"
        "**输入**：一行 4 个整数 $W\\\\ H\\\\ \\\\mathit{max\\\\_iter}\\\\ T$（$1 \\le T \\le 64$）。\n\n"
        "**输出**：先 $T$ 行，每行 `thread t P pixels`（$P$ 是该线程行带的像素数）；"
        "再 $H$ 行，每行 `row r S`（$S$ 为第 $r$ 行全部像素迭代数之和）。"
    ),
    "statement_en": (
        "Parallelize a Mandelbrot renderer across $T$ **threads** using **static partitioning** by row "
        "bands (official Assignment 1 and Lecture 5, work distribution). Conventions:\n\n" + MB_NOTE_EN + "\n\n"
        "**Requirements**: spawn $T$ `std::thread`s; thread $t$ owns the contiguous band "
        "$[tH/T,\\\\ (t+1)H/T)$. Each thread accumulates the total iteration count of its own band. "
        "The output is scheduling-independent; correctness is what the judge checks.\n\n"
        "**Input**: one line of 4 integers $W\\\\ H\\\\ \\\\mathit{max\\\\_iter}\\\\ T$ ($1 \\le T \\le 64$).\n\n"
        "**Output**: first $T$ lines, each `thread t P pixels` ($P$ = pixels in that thread's band); "
        "then $H$ lines, each `row r S` ($S$ = sum of iteration counts over row $r$)."
    ),
    "skeleton": CPP_SKEL,
    "ref_file": "mandelbrot-static.cpp",
    "cases_fn": mb_static_cases,
    "hints": [
        "行带划分用整数公式 lo = (long long)t*H/T、hi = (long long)(t+1)*H/T，避免浮点误差。",
        "每个线程写自己的行（row_sum[r] 互不相邻），不需要锁；join 之后再统一输出。",
        "自查：T=1 的输出必须和 T=8 完全一致（本题输出与线程数无关的部分）。",
    ],
    "knowledge": [{"label": "第 5 讲：性能优化 I：工作分布与调度（讲义）", "href": "/courses/cs149/learn/lec05"}],
    "tags": ["多线程", "静态划分", "Mandelbrot"],
}

MB_DYN = {
    "pid": "mandelbrot-dynamic-atomic",
    "title_zh": "第 2 题：原子计数器动态取行与完成标志",
    "title_en": "Task 2: Dynamic Row Stealing with an Atomic Counter",
    "difficulty": "medium",
    "lang": "cpp",
    "statement": (
        "把 Mandelbrot 渲染改成**动态负载均衡**（对应官方作业 1 的进阶部分与第 5 讲）：Mandelbrot "
        "图各行的计算量差异很大（集合内部一行要跑满迭代上限，外部很快逃逸），静态划分会浪费。\n\n"
        "约定同第 1 题：\n\n" + MB_NOTE + "\n\n"
        "**要求**：所有线程共享一个**原子行计数器**（`std::atomic<int>`，`fetch_add` 取下一行），"
        "谁取到谁渲染；渲染完一行后，用一次**原子比较交换（CAS）**把该行的完成标志从 0 置 1，"
        "只有成功者才把完成行数加一。\n\n"
        "**输入**：一行 4 个整数 $W\\\\ H\\\\ \\\\mathit{max\\\\_iter}\\\\ T$。\n\n"
        "**输出**：第一行 `count = C`（$C$ 是完成标志成功置 1 的行数，正确实现必等于 $H$）；"
        "随后 $H$ 行 `row r S`（同第 1 题）。"
    ),
    "statement_en": (
        "Turn the Mandelbrot renderer into a **dynamically load-balanced** one (the advanced part of "
        "official Assignment 1 and Lecture 5): rows of the Mandelbrot image vary hugely in cost (rows "
        "inside the set run to the iteration cap, rows outside escape quickly), so static partitioning "
        "wastes work.\n\n"
        "Conventions as in Task 1:\n\n" + MB_NOTE_EN + "\n\n"
        "**Requirements**: all threads share one **atomic row counter** (a `std::atomic<int>`; take the "
        "next row with `fetch_add`) — whoever takes a row renders it. After finishing a row, use an "
        "**atomic compare-and-swap (CAS)** to flip that row's done flag from 0 to 1; only the thread "
        "whose CAS succeeds increments the completed-row counter.\n\n"
        "**Input**: one line of 4 integers $W\\\\ H\\\\ \\\\mathit{max\\\\_iter}\\\\ T$.\n\n"
        "**Output**: the first line `count = C` ($C$ = the number of rows whose flag was successfully "
        "flipped, which must equal $H$ for a correct implementation); then $H$ lines `row r S` (as in "
        "Task 1)."
    ),
    "skeleton": CPP_SKEL,
    "ref_file": "mandelbrot-dynamic.cpp",
    "cases_fn": mb_dyn_cases,
    "hints": [
        "取行：int r = next_row.fetch_add(1); r >= H 时线程收工——这就是 CS149 讲的「自调度」。",
        "完成标志：std::atomic<int> done[H]（或加锁），用 compare_exchange_strong 把 0 换成 1；非原子地读写普通数组在这里就是数据竞争。",
        "想清楚为什么 count < H 能抓住「两个线程渲染了同一行」：行计数器若不是原子，fetch 会撞车，某行就永远没人 CAS 成功。",
    ],
    "knowledge": [{"label": "第 5 讲：性能优化 I：工作分布与调度（讲义）", "href": "/courses/cs149/learn/lec05"},
                  {"label": "第 2 讲：现代多核处理器（讲义）", "href": "/courses/cs149/learn/lec02"}],
    "tags": ["动态调度", "原子操作", "负载均衡"],
}

SPIN_LOCK = {
    "pid": "spin-lock-ttas",
    "title_zh": "第 3 题：TTAS 自旋锁",
    "title_en": "Task 3: A TTAS Spin Lock",
    "difficulty": "medium",
    "lang": "cpp",
    "statement": (
        "实现一个 **test-and-test-and-set（TTAS）自旋锁**并用它保护共享数据（第 12 讲锁的实现）：\n\n"
        "$N$ 个线程各自循环 $K$ 次，每次先 `lock()`、把自己的线程号 `push_back` 进一个共享的 "
        "`std::vector<int>`、再 `unlock()`。\n\n"
        "**锁的实现要求**（用 `std::atomic<bool>`）：\n\n"
        "- `lock()`：先自旋等待 `locked` 变为 false（普通 load，别打扰缓存行），"
        "再用 `exchange(true)` 抢锁；抢失败回到第一步。\n"
        "- `unlock()`：`store(false)`（release 语义）。\n\n"
        "**输入**：一行两个整数 $N\\\\ K$（$1 \\le N \\le 64$，$1 \\le K \\le 10^5$）。\n\n"
        "**输出**：第一行 `size = S`（$S$ 必须恰为 $N \\\\times K$）；随后 $N$ 行 "
        "`thread t C`（$C$ 是该线程号在向量中出现的次数，正确实现必为 $K$）。"
    ),
    "statement_en": (
        "Implement a **test-and-test-and-set (TTAS) spin lock** and use it to protect shared data "
        "(Lecture 12, implementing locks):\n\n"
        "$N$ threads each loop $K$ times: `lock()`, `push_back` their thread id onto a shared "
        "`std::vector<int>`, then `unlock()`.\n\n"
        "**Lock requirements** (using `std::atomic<bool>`):\n\n"
        "- `lock()`: first spin until `locked` reads false (a plain load — don't hammer the cache "
        "line), then attempt `exchange(true)`; on failure go back to the first step.\n"
        "- `unlock()`: `store(false)` with release semantics.\n\n"
        "**Input**: one line with two integers $N\\\\ K$ ($1 \\le N \\le 64$, $1 \\le K \\le 10^5$).\n\n"
        "**Output**: line 1 is `size = S` ($S$ must be exactly $N \\\\times K$); then $N$ lines "
        "`thread t C` ($C$ = occurrences of thread $t$ in the vector, which must be $K$)."
    ),
    "skeleton": CPP_SKEL,
    "ref_file": "spin-lock.cpp",
    "cases_fn": spin_cases,
    "hints": [
        "TTAS 的两层：外层用 relaxed load 等（缓存一致性好），内层才用 exchange 写——这就是第 12 讲 TAS 与 TTAS 的对比。",
        "vector 的 push_back 在锁内完成，读它的统计放在 join 之后单线程做。",
        "不加锁直接 push_back 会发生什么？vector 扩容时两个线程同时写就是丢元素 + 可能越界——size < N×K 就是这么来的。",
    ],
    "knowledge": [{"label": "第 12 讲：锁、细粒度同步与无锁编程（讲义）", "href": "/courses/cs149/learn/lec12"}],
    "tags": ["自旋锁", "原子操作", "互斥"],
}

TASK_GRAPH = {
    "pid": "task-graph-scheduler",
    "title_zh": "第 4 题：任务依赖图的多线程调度器",
    "title_en": "Task 4: A Multi-Threaded Task-Graph Scheduler",
    "difficulty": "hard",
    "lang": "cpp",
    "statement": (
        "实现一个**线程池任务系统**执行带依赖的任务图（对应官方作业 2 与第 5 讲 work-stealing 的基础版）：\n\n"
        "$T$ 个任务编号 $0..T-1$，依赖边 $u \\to v$ 表示 $v$ 要等 $u$ 完成。任务 $j$ 的取值规则：\n\n"
        "$$\\mathit{val}[j] = \\Big(\\Big(\\textstyle\\sum_{u \\in \\mathrm{pred}(j)} \\mathit{val}[u]\\Big) \\times 31 + 17j + 5\\Big) \\bmod 9973$$\n\n"
        "（没有前驱时求和项为 0。保证输入是无环 DAG，且每条边 $u \\to v$ 满足 $u < v$，"
        "多线程执行的结果与调度顺序无关。）\n\n"
        "**要求**：固定起 $8$ 个工作线程；用**原子入度计数**（每个任务记录还差几个前驱）判断"
        "何时就绪，就绪任务放进互斥锁保护的队列，工作线程循环取任务执行，直到全部完成。"
        "若同步不当（读到了没算完的前驱、或丢任务），输出必然出错。\n\n"
        "**输入**：第 1 行两个整数 $T\\\\ D$；接下来 $D$ 行每行 $u\\\\ v$。\n\n"
        "**输出**：$T$ 行，第 $j$ 行 `task j val[j]`。"
    ),
    "statement_en": (
        "Build a **thread-pool task system** that executes a task graph with dependencies "
        "(official Assignment 2, and the basic cousin of Lecture 5's work stealing):\n\n"
        "$T$ tasks numbered $0..T-1$; a dependency edge $u \\to v$ means $v$ waits for $u$. Task $j$ "
        "computes:\n\n"
        "$$\\mathit{val}[j] = \\Big(\\Big(\\textstyle\\sum_{u \\in \\mathrm{pred}(j)} \\mathit{val}[u]\\Big) \\times 31 + 17j + 5\\Big) \\bmod 9973$$\n\n"
        "(the sum is 0 when a task has no predecessors). The input is guaranteed to be an acyclic "
        "DAG with every edge $u \\to v$ satisfying $u < v$; a correct multi-threaded run is "
        "scheduling-independent.\n\n"
        "**Requirements**: spawn a fixed pool of $8$ worker threads; track each task's remaining "
        "predecessor count with an **atomic in-degree counter** — when it drops to zero the task is "
        "ready and goes into a mutex-protected queue. Workers loop: take a task, run it, repeat until "
        "all tasks finish. Broken synchronization (reading an unfinished predecessor, losing tasks) "
        "corrupts the output.\n\n"
        "**Input**: line 1 has two integers $T\\\\ D$; then $D$ lines, each $u\\\\ v$.\n\n"
        "**Output**: $T$ lines; line $j$ is `task j val[j]`."
    ),
    "skeleton": CPP_SKEL,
    "ref_file": "task-graph.cpp",
    "cases_fn": task_graph_cases,
    "hints": [
        "入度计数：任务 j 完成后，对每个后继 w 做 rem[w].fetch_sub(1)，返回值变成 1（减完是 0）的那个线程负责把 w 入队。",
        "队列用 std::mutex + std::queue；工作线程没任务时可以 std::this_thread::yield() 轮询，或用条件变量——注意别错过唤醒。",
        "终局判断：用 std::atomic<int> 记录完成任务数，等于 T 后所有线程退出；val 的可见性由原子操作的 happens-before 链保证。",
    ],
    "knowledge": [{"label": "第 5 讲：性能优化 I：工作分布与调度（讲义）", "href": "/courses/cs149/learn/lec05"},
                  {"label": "第 4 讲：并行编程基础（讲义）", "href": "/courses/cs149/learn/lec04"}],
    "tags": ["任务图", "线程池", "依赖调度"],
    "time_ms": 4000,
}

BQ = {
    "pid": "bounded-queue-condvar",
    "title_zh": "第 5 题：有界队列的生产者-消费者",
    "title_en": "Task 5: Producers and Consumers on a Bounded Queue",
    "difficulty": "medium",
    "lang": "cpp",
    "statement": (
        "实现经典**生产者-消费者**：$P$ 个生产者、$C$ 个消费者、容量 $\\\\mathit{CAP}$ 的有界队列"
        "（第 4 讲共享地址空间模型；官方作业 2 的前置练习）。\n\n"
        "生产者 $p$（$0 \\le p < P$）依次放入 $K$ 个值 $v = 100000p + i$（$i = 0..K-1$）；"
        "消费者不断取出并累加。队列满时生产者必须**阻塞等待**，空时消费者必须**阻塞等待**，"
        "全部生产者结束后消费者在取尽最后一件时退出。\n\n"
        "**要求**：用 `std::mutex` + 两个 `std::condition_variable`（not_full、not_empty）实现阻塞；"
        "总和、计数与每生产者件数都要原子或加锁地累加。\n\n"
        "**输入**：一行 4 个整数 $P\\\\ C\\\\ K\\\\ \\\\mathit{CAP}$。\n\n"
        "**输出**：第一行 `sum = S`（全部取出的值之和）；第二行 `count = N`（必为 $PK$）；"
        "随后 $P$ 行 `producer p C_p`（该生产者被消费的件数，必为 $K$）。"
    ),
    "statement_en": (
        "Implement the classic **producer-consumer** setup: $P$ producers, $C$ consumers, and a "
        "bounded queue of capacity $\\\\mathit{CAP}$ (Lecture 4, the shared-address-space model; a "
        "warm-up for official Assignment 2).\n\n"
        "Producer $p$ ($0 \\le p < P$) pushes $K$ values $v = 100000p + i$ ($i = 0..K-1$); consumers "
        "pop and accumulate. Producers must **block** when the queue is full, consumers when it is "
        "empty; after all producers finish, consumers exit once the queue is drained.\n\n"
        "**Requirements**: implement blocking with a `std::mutex` plus two "
        "`std::condition_variable`s (not_full, not_empty); accumulate the sum, the count, and the "
        "per-producer counts atomically or under a lock.\n\n"
        "**Input**: one line of 4 integers $P\\\\ C\\\\ K\\\\ \\\\mathit{CAP}$.\n\n"
        "**Output**: line 1 `sum = S` (sum of all popped values); line 2 `count = N` (must be $PK$); "
        "then $P$ lines `producer p C_p` (items of producer $p$ consumed, each exactly $K$)."
    ),
    "skeleton": CPP_SKEL,
    "ref_file": "bounded-queue.cpp",
    "cases_fn": bq_cases,
    "hints": [
        "两个条件变量：not_full 等队列有空位（生产者 wait，消费者 pop 后 notify），not_empty 反之；wait 一律用带谓词的重载。",
        "消费者退出条件：队列空 且 全部生产者已收工（用原子计数 active_producers，最后一个生产者要 notify_all）。",
        "累加在锁外做就必须用 std::atomic<long long>；否则把统计挪进锁内。",
    ],
    "knowledge": [{"label": "第 4 讲：并行编程基础（讲义）", "href": "/courses/cs149/learn/lec04"},
                  {"label": "第 12 讲：锁、细粒度同步与无锁编程（讲义）", "href": "/courses/cs149/learn/lec12"}],
    "tags": ["生产者消费者", "条件变量", "有界队列"],
}

SCAN = {
    "pid": "parallel-scan",
    "title_zh": "第 6 题：Blelloch 上下坡并行扫描",
    "title_en": "Task 6: Blelloch's Up-Sweep/Down-Sweep Scan",
    "difficulty": "medium",
    "lang": "cpp",
    "statement": (
        "实现**排他（exclusive）前缀和**的 Blelloch 上下坡算法（第 8 讲数据并行思维；$N$ 保证是 2 的幂）：\n\n"
        "**上坡**：对 $d = 1, 2, 4, \\\\dots, N/2$，把 $a[i \\\\cdot 2d + 2d - 1] \\\\mathrel{+}= a[i \\\\cdot 2d + d - 1]$；"
        "结束时 $a[N-1]$ 是全体和。\n\n"
        "**下坡**：置 $a[N-1] = 0$；对 $d = N/2, \\\\dots, 2, 1$：记 $t = a[i \\\\cdot 2d + d - 1]$，"
        "令 $a[i \\\\cdot 2d + d - 1] = a[i \\\\cdot 2d + 2d - 1]$、$a[i \\\\cdot 2d + 2d - 1] \\\\mathrel{+}= t$。\n\n"
        "**要求**：上坡与下坡的每一层用多线程并行执行该层的所有蝶形（层与层之间 join 同步）；"
        "数值用 64 位整数，结果与串行前缀和逐项一致。\n\n"
        "**输入**：第 1 行一个整数 $N$；第 2 行 $N$ 个整数（绝对值 $\\le 10^6$）。\n\n"
        "**输出**：一行 $N$ 个整数，为排他扫描结果（$y[0]=0$，$y[n] = y[n-1] + x[n-1]$）。"
    ),
    "statement_en": (
        "Implement Blelloch's up-sweep/down-sweep **exclusive scan** (Lecture 8, data-parallel "
        "thinking; $N$ is guaranteed to be a power of two):\n\n"
        "**Up-sweep**: for $d = 1, 2, 4, \\\\dots, N/2$, do "
        "$a[i \\\\cdot 2d + 2d - 1] \\\\mathrel{+}= a[i \\\\cdot 2d + d - 1]$; afterwards $a[N-1]$ holds the total "
        "sum.\n\n"
        "**Down-sweep**: set $a[N-1] = 0$; for $d = N/2, \\\\dots, 2, 1$: with $t = a[i \\\\cdot 2d + d - 1]$, "
        "assign $a[i \\\\cdot 2d + d - 1] = a[i \\\\cdot 2d + 2d - 1]$ and $a[i \\\\cdot 2d + 2d - 1] \\\\mathrel{+}= t$.\n\n"
        "**Requirements**: within each sweep level, execute that level's butterflies with multiple "
        "threads (join between levels as the barrier); use 64-bit integers. The result must match the "
        "serial prefix sum element-wise.\n\n"
        "**Input**: line 1 is one integer $N$; line 2 has $N$ integers (absolute value $\\le 10^6$).\n\n"
        "**Output**: one line of $N$ integers — the exclusive scan ($y[0]=0$, $y[n] = y[n-1] + x[n-1]$)."
    ),
    "skeleton": CPP_SKEL,
    "ref_file": "parallel-scan.cpp",
    "cases_fn": scan_cases,
    "hints": [
        "先把串行排他扫描写对（三行），作为对拍基准；再套上下坡。",
        "下坡三行赋值的顺序不能乱：先记左孩子旧值 t，再改左、后改右。",
        "层内并行：把该层 i 的区间切成 T 段各开一个 std::thread，join 后进下一层——这正是 GPU 块内扫描的 CPU 复刻。",
    ],
    "knowledge": [{"label": "第 8 讲：数据并行思维（讲义）", "href": "/courses/cs149/learn/lec08"}],
    "tags": ["并行扫描", "Blelloch", "前缀和"],
}

COMPACT = {
    "pid": "stream-compaction",
    "title_zh": "第 7 题：并行流压缩",
    "title_en": "Task 7: Parallel Stream Compaction",
    "difficulty": "medium",
    "lang": "cpp",
    "statement": (
        "实现**流压缩**（第 8 讲）：把序列里的非零元素保序地压缩到前部。数据并行的标准三步：\n\n"
        "1. **标志**：$f[i] = 1$ 当 $x[i] \\ne 0$，否则 0（多线程生成）；\n"
        "2. **扫描**：对 $f$ 做排他前缀和得到目标下标 $\\\\mathit{idx}[i]$（用第 6 题的多线程扫描）；\n"
        "3. **散射**：若 $f[i]=1$，写 $\\\\mathit{out}[\\\\mathit{idx}[i]] = x[i]$（多线程，各写各的槽位）。\n\n"
        "**输入**：第 1 行一个整数 $N$；第 2 行 $N$ 个整数。\n\n"
        "**输出**：第一行一个整数 $C$（非零元素个数）；第二行 $C$ 个整数（压缩后的序列；$C = 0$ 时第二行为空行）。"
    ),
    "statement_en": (
        "Implement **stream compaction** (Lecture 8): squeeze the non-zero elements of a sequence to "
        "the front, preserving order. The standard data-parallel three steps:\n\n"
        "1. **Flags**: $f[i] = 1$ if $x[i] \\ne 0$, else 0 (generate with threads);\n"
        "2. **Scan**: an exclusive prefix sum of $f$ gives the target index $\\\\mathit{idx}[i]$ (use your "
        "multi-threaded scan from Task 6);\n"
        "3. **Scatter**: if $f[i]=1$, write $\\\\mathit{out}[\\\\mathit{idx}[i]] = x[i]$ (with threads; each "
        "write goes to its own slot).\n\n"
        "**Input**: line 1 is one integer $N$; line 2 has $N$ integers.\n\n"
        "**Output**: line 1 is one integer $C$ (the number of non-zero elements); line 2 has $C$ "
        "integers (the compacted sequence; an empty line when $C = 0$)."
    ),
    "skeleton": CPP_SKEL,
    "ref_file": "stream-compaction.cpp",
    "cases_fn": compact_cases,
    "hints": [
        "三步里每一步都可以完全并行：标志是逐元素的、扫描见第 6 题、散射时不同线程写不同下标不冲突。",
        "全零序列是边界：C=0，注意别解引用空数组。",
        "这就是 GPU 上 sparse 数据处理（稀疏化、去重、vocabulary 构建）的核心原语。",
    ],
    "knowledge": [{"label": "第 8 讲：数据并行思维（讲义）", "href": "/courses/cs149/learn/lec08"}],
    "tags": ["流压缩", "扫描", "散射"],
}

PAGERANK = {
    "pid": "pagerank-parallel",
    "title_zh": "第 8 题：多线程 PageRank 迭代",
    "title_en": "Task 8: Multi-Threaded PageRank Iterations",
    "difficulty": "medium",
    "lang": "cpp",
    "statement": (
        "实现 $K$ 轮迭代的 **PageRank**（对应官方作业 4 的图计算主题；第 11 讲的图处理框架思想）：\n\n"
        "$$\\\\mathit{rank}^{(k+1)}[v] = \\frac{1-d}{V} + d \\sum_{u \\to v} \\frac{\\\\mathit{rank}^{(k)}[u]}"
        "{\\\\mathit{outdeg}[u]}$$\n\n"
        "初始 $\\\\mathit{rank}^{(0)}[v] = 1/V$；输入保证每个顶点出度至少为 1（无悬空点）。"
        "自环、重边都不影响公式（重边按出现次数计）。\n\n"
        "**要求**：每一轮把顶点区间划分给多个线程并行更新（读旧数组、写新数组，双缓冲），"
        "轮与轮之间 join 同步——顺序错、同步漏都会算出不同的数。\n\n"
        "**输入**：第 1 行 4 个整数/浮点 $V\\\\ E\\\\ K\\\\ d$；接下来 $E$ 行每行 $u\\\\ v$（有向边 $u \\to v$）。\n\n"
        "**输出**：一行 $V$ 个数（6 位小数），为最终排名。判题按 $10^{-4}$ 容差比较。"
    ),
    "statement_en": (
        "Implement $K$ iterations of **PageRank** (the graph-processing theme of official Assignment 4, "
        "with the mindset of Lecture 11's graph frameworks):\n\n"
        "$$\\\\mathit{rank}^{(k+1)}[v] = \\frac{1-d}{V} + d \\sum_{u \\to v} \\frac{\\\\mathit{rank}^{(k)}[u]}"
        "{\\\\mathit{outdeg}[u]}$$\n\n"
        "Start from $\\\\mathit{rank}^{(0)}[v] = 1/V$. The input guarantees every vertex has out-degree "
        "at least 1 (no dangling nodes). Self-loops and multi-edges are fine (multi-edges count each "
        "occurrence).\n\n"
        "**Requirements**: each iteration partitions the vertices across threads, which read the old "
        "array and write the new one (double buffering); join between iterations. Wrong ordering or "
        "missing barriers change the numbers.\n\n"
        "**Input**: line 1 has $V\\\\ E\\\\ K\\\\ d$; then $E$ lines, each $u\\\\ v$ (directed edge $u \\to v$).\n\n"
        "**Output**: one line of $V$ numbers (6 decimals), the final ranks. Compared with a tolerance "
        "of $10^{-4}$."
    ),
    "skeleton": CPP_SKEL,
    "ref_file": "pagerank.cpp",
    "cases_fn": pagerank_cases,
    "hints": [
        "建图时存两条信息：每个顶点的入边列表 u（给 v 用）和每个顶点的出度。",
        "双缓冲：new_rank 在一轮内只写、rank 只读；join 之后 swap，绝不能边读边写同一个数组。",
        "d 的输入是浮点（如 0.85）；用 double 计算，输出 %.6f。",
    ],
    "knowledge": [{"label": "第 11 讲：缓存一致性（讲义）", "href": "/courses/cs149/learn/lec11"}],
    "tags": ["PageRank", "图计算", "双缓冲"],
    "checker": {"kind": "float", "epsilon": 1e-4},
}

BFS = {
    "pid": "bfs-frontier",
    "title_zh": "第 9 题：并行分层 BFS",
    "title_en": "Task 9: Parallel Frontier-Based BFS",
    "difficulty": "hard",
    "lang": "cpp",
    "statement": (
        "实现**按层（frontier）并行扩张的 BFS**（第 11 讲图处理 + 第 4 讲同步）：无向图从源点 "
        "$S$ 出发分层。每轮把当前 frontier 的顶点分配给多个线程：对 frontier 里的每个 $u$，"
        "检查其全部邻居 $w$，用**原子比较交换**把 $\\\\mathit{level}[w]$ 从 $-1$ 改成当前层 $+1$，"
        "成功者把 $w$ 收进下一层（各线程先收集到本地缓冲，再合并）。层与层之间 join 同步。\n\n"
        "**输入**：第 1 行 3 个整数 $V\\\\ E\\\\ S$；接下来 $E$ 行每行 $u\\\\ v$（无向边，$u \\ne v$）。\n\n"
        "**输出**：第一行 $V$ 个整数（各顶点的层号，源点为 0，不可达为 $-1$）；"
        "随后每层一行 `level L C`（第 $L$ 层的顶点数，$L$ 从 0 起，到最深一层为止）。"
    ),
    "statement_en": (
        "Implement **frontier-based parallel BFS** (Lecture 11 graph processing + Lecture 4 "
        "synchronization): level-order BFS on an undirected graph from source $S$. Each round hands "
        "the current frontier's vertices to multiple threads: for every $u$ in the frontier, inspect "
        "all neighbors $w$ and use an **atomic compare-and-swap** to flip $\\\\mathit{level}[w]$ from $-1$ "
        "to the current level $+1$; the winner collects $w$ into the next frontier (threads gather "
        "into thread-local buffers, then merge). Join between levels.\n\n"
        "**Input**: line 1 has 3 integers $V\\\\ E\\\\ S$; then $E$ lines, each $u\\\\ v$ (undirected edge, "
        "$u \\ne v$).\n\n"
        "**Output**: line 1 has $V$ integers (each vertex's level; the source is 0, unreachable is "
        "$-1$); then one line per level `level L C` (the number of vertices at level $L$, from 0 up to "
        "the deepest level)."
    ),
    "skeleton": CPP_SKEL,
    "ref_file": "bfs-levels.cpp",
    "cases_fn": bfs_cases,
    "hints": [
        "CAS 保证每层每个顶点只被收一次；不加原子就同层重复或漏收，下一层就错了。",
        "线程本地 std::vector 收集再合并，避免对共享队列的锁竞争（这题的输出对层内顺序不敏感，判题排序后比较）。",
        "输出第一行本身要求全部顶点的 level，即便不可达也要 -1；每层计数行到最深一层为止。",
    ],
    "knowledge": [{"label": "第 4 讲：并行编程基础（讲义）", "href": "/courses/cs149/learn/lec04"},
                  {"label": "第 11 讲：缓存一致性（讲义）", "href": "/courses/cs149/learn/lec11"}],
    "tags": ["BFS", "frontier", "原子操作"],
    "time_ms": 4000,
}

OMP_MB = {
    "pid": "openmp-mandelbrot",
    "title_zh": "第 10 题：OpenMP 并行渲染 Mandelbrot（C 语言）",
    "title_en": "Task 10: OpenMP-Parallel Mandelbrot (in C)",
    "difficulty": "easy",
    "lang": "c",
    "tests_kind": "ctest",
    "statement": (
        "用 **OpenMP** 把 Mandelbrot 渲染并行化（对应官方作业 4 的 OpenMP 主题；判题沙箱实测支持 "
        "`-fopenmp`）。本题为 C 语言：`mandelbrot_omp.c` 里已有串行版 `render_serial`，"
        "你要实现 `render_parallel`——**必须**用 `#pragma omp parallel for` 组织并行（调度方式自选），"
        "并保证结果与串行版逐像素一致。\n\n"
        "约定（与第 1 题相同）：\n\n" + MB_NOTE + "\n\n"
        "判题驱动（只读文件 `test_mandelbrot_omp.c`）自带几组尺寸/线程数，"
        "用串行输出对照你的并行输出，全部一致时打印 `ALL TESTS PASSED`。\n\n"
        "**输入**：无（驱动自含测试配置）。\n\n"
        "**输出**：`ALL TESTS PASSED`（驱动要求你的并行结果与串行完全一致）。"
    ),
    "statement_en": (
        "Parallelize the Mandelbrot renderer with **OpenMP** (the OpenMP theme of official Assignment "
        "4; the judging sandbox is verified to support `-fopenmp`). This task is in C: "
        "`mandelbrot_omp.c` already contains the serial `render_serial`; you implement "
        "`render_parallel` — you **must** structure the parallelism with "
        "`#pragma omp parallel for` (scheduling scheme up to you), and the result must match the "
        "serial version pixel-for-pixel.\n\n"
        "Conventions (same as Task 1):\n\n" + MB_NOTE_EN + "\n\n"
        "The read-only driver `test_mandelbrot_omp.c` carries several size/thread configurations, "
        "checks your parallel output against its serial reference, and prints `ALL TESTS PASSED` when "
        "everything matches.\n\n"
        "**Input**: none (the driver is self-contained).\n\n"
        "**Output**: `ALL TESTS PASSED` (the driver demands exact agreement with the serial version)."
    ),
    "skeleton": None,  # 单独提供（files_extra）
    "ref_file": "mandelbrot_omp.c",
    "cases_fn": lambda: OMP_CASES,
    "hints": [
        "#pragma omp parallel for 放在最外层 for 上即可；行间无依赖，不需要任何原子操作。",
        "omp_set_num_threads(n) 或 pragma 的 num_threads 子句控制线程数；schedule(dynamic) 在负载不均时更好。",
        "别在并行区里做输出/计时；确保 out 数组的每个下标只被一个线程写。",
    ],
    "knowledge": [{"label": "第 14 讲：异构并行与领域专用语言（讲义）", "href": "/courses/cs149/learn/lec14"}],
    "tags": ["OpenMP", "Mandelbrot", "SIMD"],
}

PACKS = [
    {
        "id": "pa1-parallel-perf",
        "title": "作业 1：多线程并行与性能（对应官方 PA1）",
        "item": "pa1-parallel-perf",
        "repoDir": "pa/pa1",
        "intro": (
            "对应官方[作业 1 Analyzing Parallel Program Performance on a Quad-Core CPU]"
            "(https://gfxcourses.stanford.edu/cs149/fall21)（多线程 Mandelbrot：静态划分、动态调度、"
            "自旋锁）。站内把官方图形界面作业改编成纯输入输出的判题题，用 `std::thread`、"
            "`std::atomic` 完成。**输出与线程调度顺序无关**是三道题共同的设计约束；"
            "判题沙箱实测 32 硬件线程可用。性能实验（加速比曲线、伪共享对照）请在本机按讲义第 2、5 讲自行完成。"
        ),
        "problems": [MB_STATIC, MB_DYN, SPIN_LOCK],
    },
    {
        "id": "pa2-task-system",
        "title": "作业 2：任务系统与同步（对应官方 PA2）",
        "item": "pa2-task-system",
        "repoDir": "pa/pa2",
        "intro": (
            "对应官方[作业 2 Scheduling Task Graphs on a Multi-Core CPU]"
            "(https://gfxcourses.stanford.edu/cs149/fall21)：站内改编为任务依赖图调度器与"
            "有界队列生产者-消费者两道题，覆盖线程池、原子入度计数、互斥锁、条件变量。"
            "官方作业的完整版（含 work-stealing 队列与 ISPC 接口）见官方仓库 stanford-cs149/asst2。"
        ),
        "problems": [TASK_GRAPH, BQ],
    },
    {
        "id": "pa3-data-parallel",
        "title": "作业 3：数据并行算法（对应官方 PA3 主题）",
        "item": "pa3-data-parallel",
        "repoDir": "pa/pa3",
        "intro": (
            "对应官方[作业 3 A Simple Renderer in CUDA](https://gfxcourses.stanford.edu/cs149/fall21)"
            "背后的数据并行思维（第 8 讲）：Blelloch 排他扫描与流压缩。判题环境没有 GPU，"
            "站内用 `std::thread` 复刻 GPU 块内扫描的算法结构（层级并行 + 层间同步），"
            "把「扫描」这个 GPU 上最重要的原语真正写一遍。"
        ),
        "problems": [SCAN, COMPACT],
    },
    {
        "id": "pa4-graphs-shared",
        "title": "作业 4：图计算与共享内存（对应官方 PA4）",
        "item": "pa4-graphs-shared",
        "repoDir": "pa/pa4",
        "intro": (
            "对应官方[作业 4 Big Graph Processing in OpenMP]"
            "(https://gfxcourses.stanford.edu/cs149/fall21)：PageRank、并行 BFS，加一道 OpenMP "
            "ctest 题（判题沙箱实测 `-fopenmp` 可用）。图计算的关键是把「每轮一个同步屏障」做好："
            "双缓冲、原子收集、层间 join。官方作业完整版（更大的图、性能门）见官方仓库 stanford-cs149/asst3。"
        ),
        "problems": [PAGERANK, BFS, OMP_MB],
    },
]

