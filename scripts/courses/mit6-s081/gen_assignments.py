#!/usr/bin/env python3
"""生成 MIT 6.S081 两个站内作业包（lab-util：4 题 io；lab-os-core：3 题 ctest）。

期望输出先留空，由 verify_assignments.ts 用参考解
（.staging/mit6-s081-refs/，不进仓库）实跑回填。

运行：python3 scripts/courses/mit6-s081/gen_assignments.py
"""
import json
import os

ROOT = os.path.join(os.path.dirname(__file__), "../../../content/oj/assignments/mit6-s081")

LICENSE = ("实验题目 © MIT 6.1810/6.S081 课程组（pdos.csail.mit.edu/6.828/2024/labs/util.html）；"
           "站内判题驱动与数据文件由海纳协会改编制作。仅供本校非商业学习交流使用。")


def write(pack_id, title, intro, problems, source, item):
    d = os.path.join(ROOT, pack_id)
    os.makedirs(d, exist_ok=True)
    a = {
        "format": "hiana-assignment@1",
        "course": "mit6-s081",
        "id": pack_id,
        "title": title,
        "semester": "fa24",
        "language": "zh",
        "source": source,
        "license": LICENSE,
        "item": item,
        "repoDir": f"lab/{pack_id}",
        "intro": intro,
        "problems": problems,
    }
    with open(os.path.join(d, "assignment.json"), "w", encoding="utf8") as f:
        json.dump(a, f, ensure_ascii=False, indent=1)
    print(f"{pack_id}: {len(problems)} 题")


def io_problem(pid, title, title_en, stmt, stmt_en, cases, hints, focus, diff, tags):
    return {
        "id": pid,
        "title": title,
        "titleEn": title_en,
        "kind": "io",
        "languages": ["c"],
        "difficulty": diff,
        "source": "https://pdos.csail.mit.edu/6.828/2024/labs/util.html",
        "license": LICENSE,
        "statement": stmt,
        "statementEn": stmt_en,
        "editable": [pid + ".c"],
        "focus": {"file": pid + ".c", "symbol": "main"},
        "tests": {"kind": "io", "cases": cases, "compare": "exact"},
        "timeMs": 3000,
        "memoryMb": 256,
        "knowledge": [{"label": "第 1 讲：导论（站内讲义）", "href": "/courses/mit6-s081/learn/lec01"}],
        "hints": hints,
        "tags": tags,
    }


pingpong = io_problem(
    "pingpong", "pingpong：双管道进程通信", "pingpong: communicate through two pipes",
    "用 fork 建子进程、用两个 pipe 通信：父进程经管道一发 \"ping\"，子进程收到后打印 `received ping`，"
    "再经另一管道回 \"pong\"，父进程收到后打印 `received pong`。**输出必须是这两行（先 ping 后 pong）**。\n\n"
    "官方版每行还带进程号（如 `4: received ping`），站内没有进程号，输出不带数字。"
    "顺序天然由管道同步保证——先收到才能打印。别忘了关闭不用的管道端。",
    "Fork a child; the parent sends \"ping\" through one pipe, the child prints `received ping` and sends "
    "\"pong\" back through the other; the parent prints `received pong`. Close unused pipe ends.",
    [{"input": "", "output": ""}],
    [
        "两个管道：p1 父→子，p2 子→父；fork 之后各自关掉不用的那一端。",
        "读 4 字节、打印、再写 4 字节；先关写端再读，才不会自己阻塞自己。",
        "printf 之后 fflush(stdout)（或用 write），保证缓冲区在退出前刷出去。",
    ],
    "pingpong.c", "easy", ["管道", "fork"],
)

primes = io_problem(
    "primes", "primes：并发素数筛", "primes: the concurrent sieve",
    "输入一个 N（一行，2 <= N <= 280），输出所有小于 N 的素数，每行一个、从小到大。\n\n"
    "要求按官方的**并发筛法**实现（判题只看输出，但请别用单进程筛——这个实验练的就是递归 fork 的"
    "流水线）：第一个进程把 2..N-1 灌进管道；每级筛进程读到的第一个数 p 就是素数（打印），"
    "把余下不能整除 p 的数继续写进自己的下游管道；上游关写端后逐级退出。\n\n"
    "N 的上限为什么是 280：判题沙箱**同时最多 64 个进程**，而流水线每级筛就是一个进程——"
    "N <= 280 时素数不超过 59 个，加上第一个灌数进程正好留有余量；再大就会被沙箱掐断流水线，"
    "判题显示输出不完整。",
    "Read N (2 <= N <= 280) from stdin; print every prime below N, one per line. Implement it as the classic concurrent "
    "sieve: a chain of processes connected by pipes, each level printing the first number it reads and "
    "forwarding the non-multiples. (The judge sandbox allows at most 64 concurrent processes, so the pipeline "
    "cannot exceed ~59 sieve levels — hence the bound on N.)",
    [{"input": "100\n", "output": ""}, {"input": "2\n", "output": ""}, {"input": "280\n", "output": "", "hidden": True}],
    [
        "先让「朴素打印 2..N-1」跑通判题的输出格式，再改成筛法。",
        "每级进程：read 第一个数 p（阻塞到上游有数据）→ 打印 → fork 下游 → 循环读转发。",
        "上游 close 写端后 read 返回 0（EOF），此时 close 自己的写端，下游也就逐级排空退出。",
    ],
    "primes.c", "medium", ["管道", "递归fork", "筛法"],
)

find = io_problem(
    "find", "find：目录树里找文件", "find: locate files by name under a directory",
    "输入两行：根目录、要找的文件名。输出所有名字精确匹配的文件路径（一行一个，顺序不限）。\n\n"
    "判题环境里有一棵现成的目录树（`a/…`，在文件面板里能看到）：根目录 `a`、找 `c.txt` 会命中"
    " `a/b/c.txt`、`a/b/e/c.txt`、`a/d/c.txt`。用 open/fstat 判断目录还是文件、用 opendir/readdir "
    "遍历、跳过 `.` 和 `..`、递归下钻、路径拼完整再打印。",
    "Read a root directory and a file name from stdin; print the full path of every file whose name matches "
    "exactly (any order). A sample tree a/... is shipped read-only with the assignment.",
    [{"input": "a\nc.txt\n", "output": ""}, {"input": "a\nbb.txt\n", "output": ""}, {"input": "a\na.txt\n", "output": ""}],
    [
        "递归函数：参数是当前路径；opendir 失败（不是目录）就返回。",
        "拼接路径用 snprintf，别覆盖缓冲区；打印的路径不带开头的 ./。",
        "readdir 的 d_name 与目标名 strcmp 精确比较；目录要再递归、文件才比较。",
    ],
    "find.c", "medium", ["文件系统", "递归"],
)
find["tests"]["compare"] = "unordered"

xargs = io_problem(
    "xargs", "xargs：标准输入拼参数执行", "xargs: run a command once per input line",
    "输入第一行是要执行的命令（可带参数），接下来每行都会作为命令的额外参数执行一次。\n\n"
    "例：第一行 `echo hello`，随后两行 `one`、`two three` → 执行 `echo hello one` 与 "
    "`echo hello two three`，输出两行。fork + execvp + wait；空行跳过；命令执行失败（不存在）"
    "打印一行错误继续，不要崩溃。",
    "The first input line is the command (with its own args); every following line is executed once with the "
    "line appended as arguments, via fork+execvp+wait.",
    [{"input": "echo hello\none\ntwo three\n", "output": ""}, {"input": "echo x\n1 2\n\n3\n", "output": ""}],
    [
        "读命令行拆成 argv 存着；每读一行，把它按空白拆开接到 argv 后面。",
        "注意 execvp 的数组要 NULL 结尾；用完把追加的指针清掉再处理下一行。",
        "exec 失败只影响子进程（子进程 _exit），父进程继续下一行。",
    ],
    "xargs.c", "medium", ["exec", "参数处理"],
)

write(
    "lab-util",
    "Lab util：Unix 工具（pingpong、primes、find、xargs，站内判题）",
    "6.1810 第一个实验的站内改编：四道官方题（pingpong、primes、find、xargs）都能在网页里直接写、"
    "提交、判题。官方版要你在 xv6 用户态写（user/*.c），站内版按题目说明用标准 Linux 系统调用"
    "（fork/pipe/execvp/opendir 等）实现同样的程序——核心练的是同一套 Unix 进程模型。"
    "官方实验说明见本页链接；做完站内版想上真 xv6，跟着学习指南装 QEMU。",
    [pingpong, primes, find, xargs],
    "https://pdos.csail.mit.edu/6.828/2024/labs/util.html",
    "lab-util",
)

# ---------------------------------------------------------------- lab-os-core


def ctest_problem(pid, title, title_en, stmt, stmt_en, driver, hints, focus, diff, tags, knowledge, time_ms=2000):
    return {
        "id": pid,
        "title": title,
        "titleEn": title_en,
        "kind": "function",
        "languages": ["c"],
        "difficulty": diff,
        "source": "https://pdos.csail.mit.edu/6.828/2024/xv6/book-riscv-rev4.pdf",
        "license": LICENSE,
        "statement": stmt,
        "statementEn": stmt_en,
        "editable": [pid + ".c"],
        "focus": {"file": pid + ".c", "symbol": focus},
        "tests": {
            "kind": "ctest",
            "testFiles": [driver],
            "cflags": ["-O2", "-Wall"],
            "cases": [{"input": "", "output": "", "args": []}],
            "compare": "exact",
        },
        "timeMs": time_ms,
        "memoryMb": 256,
        "knowledge": knowledge,
        "hints": hints,
        "tags": tags,
    }


walk = ctest_problem(
    "walk", "walk：Sv39 三级页表遍历", "walk: traverse a Sv39 three-level page table",
    "把 xv6 kernel/vm.c 的 `walk()` 抽出来亲手写：判题驱动里有一块假物理内存 `pm[]`"
    "（每字 8 字节），实现 `uint64_t *walk_hiana(uint32_t root, uint64_t va, int alloc)`——"
    "root 是根页表在 pm 里的字下标，三级索引（VPN2/VPN1/VPN0）逐层往下走，"
    "返回叶级 PTE 槽的地址；中间层 PTE 无效时 alloc=0 返回 NULL、alloc=1 调"
    " `hiana_alloc_page()`（驱动提供，返回全零页的字下标）补上新表再继续。"
    "PTE 的位编码（PTE_V、(pte>>10)<<12 的物理地址）与 RISC-V Sv39 一致，见 walk.c 顶部的说明。",
    "Reimplement xv6's walk() over the fake physical memory pm[]: three levels of Sv39 indices, allocate "
    "intermediate page tables with hiana_alloc_page() when alloc=1, return the leaf PTE slot, or NULL when "
    "alloc=0 and an intermediate PTE is invalid.",
    "test_walk_hiana.c",
    [
        "循环三层：idx = (va >> (12 + 9*level)) & 0x1FF；pte = pm[cur + idx]。",
        "pte & PTE_V 为真时 cur 换成 (pte >> 10) << 9（字节地址除以 8 得字下标）；为假时按 alloc 分支。",
        "造新 PTE：pm[cur + idx] = ((页字下标 * 8) >> 12 << 10) | PTE_V —— 记住先乘 8 变字节地址。",
    ],
    "walk_hiana", "hard", ["页表", "Sv39", "xv6"],
    [{"label": "第 4 讲：页表（站内讲义）", "href": "/courses/mit6-s081/learn/lec04"},
     {"label": "xv6 教材第 3 章《页表》", "href": "/courses/mit6-s081/learn/lec04"}],
)

kalloc = ctest_problem(
    "kalloc", "kalloc：空闲页链表分配器", "kalloc: the free-list page allocator",
    "把 xv6 kernel/kalloc.c 的 kinit/kalloc/kfree 抽出来写：`kinit_hiana(base, npages)` 把一整段"
    " 4096 字节对齐的内存全部释放进空闲链表；`kalloc_hiana()` 从链表头取一页、返回前把整页填成 0x05"
    "（官方行为），空了返回 NULL；`kfree_hiana(p)` 校验范围与对齐、整页填 0x01、压回链表头，"
    "非法指针返回 -1（xv6 这里 panic，站内改成返回值）。判题检查 LIFO 顺序、恰好取完每页一次、"
    "填充内容、越界拒绝。",
    "Reimplement xv6's kalloc over a page-aligned region: kinit frees every page into a free list, kalloc "
    "pops the head and fills the page with 0x05, kfree validates alignment/range, fills with 0x01 and pushes "
    "onto the head. The driver verifies LIFO order, exact coverage, junk fills and rejection of bad pointers.",
    "test_kalloc_hiana.c",
    [
        "struct run { struct run *next; } 嵌在页的开头——空闲页自己就是链表结点，不占额外内存。",
        "kinit 从最后一页往前 free，链表头自然就是第一页。",
        "kfree 里先 memset 再压栈（压栈会写掉开头 8 字节，判题只检查第 8 字节以后）。",
    ],
    "kinit_hiana", "medium", ["物理内存", "空闲链表", "xv6"],
    [{"label": "第 3 讲：操作系统的组织（站内讲义）", "href": "/courses/mit6-s081/learn/lec03"}],
)

bcache = ctest_problem(
    "bcache", "bcache：LRU 块缓存", "bcache: the LRU block cache",
    "把 xv6 kernel/bio.c 的 bget/brelse 抽出来写（站内单线程、去锁，替换语义不变）："
    "`bcache_init_hiana(nbuf)`；`bcache_get_hiana(dev, blockno)` 命中（已有同 dev+blockno 的缓冲区，"
    "不管引用计数）就刷新时间戳返回下标，缺失则在**引用计数为 0** 的缓冲区里挑时间戳最小的"
    "（相同时取下标最小）；`bcache_relse_hiana(idx)` 清引用、刷新时间戳。时间用驱动提供的"
    " `hiana_tick()` 取（extern 声明已写好）。判题按固定访问序列逐步比对你的选择。",
    "Reimplement xv6's bcache (single-threaded): get() hits on any matching dev/blockno regardless of "
    "refcount, and on a miss picks the LRU buffer among those with zero refcount (ties by lowest index); "
    "relse() drops the refcount and stamps the time. The driver plays a fixed access script and compares "
    "your choices step by step.",
    "test_bcache_hiana.c",
    [
        "每个缓冲区存：valid（缓存里有内容）/ busy（引用计数）/ dev / blockno / ts。",
        "命中扫描不看 busy——释放过的块还在缓存里，再次 get 同块是命中不是缺失。",
        "缺失挑 ts 最小的空闲缓冲区；释放和命中都要把 ts 刷成 hiana_tick()。",
    ],
    "bcache_init_hiana", "medium", ["块缓存", "LRU", "文件系统", "xv6"],
    [{"label": "第 13 讲：文件系统（站内讲义）", "href": "/courses/mit6-s081/learn/lec13"},
     {"label": "第 10 讲：锁（站内讲义）", "href": "/courses/mit6-s081/learn/lec10"}],
)

write(
    "lab-os-core",
    "内核核心数据结构：walk、kalloc、bcache（站内判题）",
    "把 xv6 里三个最有代表性的内核数据结构抽成能在网页里直接写的 C 练习：Sv39 页表遍历"
    "（kernel/vm.c 的 walk）、空闲页链表分配器（kernel/kalloc.c）、LRU 块缓存（kernel/bio.c）。"
    "判题驱动提供假物理内存与固定剧本，逐字节比对结果。需要 QEMU 的完整实验"
    "（syscall、traps、cow、lock、fs、net、mmap）请看站内各实验指南页。",
    [walk, kalloc, bcache],
    "https://pdos.csail.mit.edu/6.828/2024/xv6/book-riscv-rev4.pdf",
    "lab-os-core",
)

print("done")
