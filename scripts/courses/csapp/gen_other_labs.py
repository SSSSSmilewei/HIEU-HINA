#!/usr/bin/env python3
"""生成 CSAPP 其余五个站内作业包（cachelab、link-lab、shell-lab、malloc-lab、concurrency-lab）。

期望输出（cases[].output）先留空，由 verify_assignments.ts 用参考解
（.staging/csapp-refs/，不进仓库）实跑回填。

运行：python3 scripts/courses/csapp/gen_other_labs.py
"""
import json
import os

ROOT = os.path.join(os.path.dirname(__file__), "../../../content/oj/assignments/csapp")


def write(pack_id, title, intro, problems, source, license_):
    d = os.path.join(ROOT, pack_id)
    os.makedirs(d, exist_ok=True)
    a = {
        "format": "hiana-assignment@1",
        "course": "csapp",
        "id": pack_id,
        "title": title,
        "semester": "fa15",
        "language": "zh",
        "source": source,
        "license": license_,
        "item": pack_id,
        "repoDir": f"lab/{pack_id}",
        "intro": intro,
        "problems": problems,
    }
    with open(os.path.join(d, "assignment.json"), "w", encoding="utf8") as f:
        json.dump(a, f, ensure_ascii=False, indent=1)
    print(f"{pack_id}: {len(problems)} 题")


LICENSE = ("实验题目与讲义 © Randal E. Bryant、David R. O'Hallaron（CS:APP self-study labs，"
           "csapp.cs.cmu.edu/3e/labs.html）；站内判题与数据文件由海纳协会改编制作。仅供本校非商业学习交流使用。")

# ---------------------------------------------------------------- cachelab
csim = {
    "id": "csim",
    "title": "Part A：LRU 缓存模拟器 csim",
    "titleEn": "Part A: the LRU cache simulator csim",
    "kind": "function",
    "languages": ["c"],
    "difficulty": "medium",
    "source": "https://csapp.cs.cmu.edu/3e/cachelab.pdf",
    "license": LICENSE,
    "statement": (
        "实现命令行程序 `./csim -s <s> -E <E> -b <b> -t <trace>`：读入 valgrind 风格的 trace"
        "（` L/S/M 地址,大小`，行首有空格的才是数据访问；`M` 等于一次装载加一次存储），"
        "模拟「S=2^s 组、每组 E 行、每行 2^b 字节」的缓存，统计命中、缺失与 LRU 逐出，"
        "**只输出一行**：\n\n```\nhits:<命中数> misses:<缺失数> evictions:<逐出数>\n```\n\n"
        "要点：\n- 块号 = 地址 >> b；组号 = 块号 & (2^s-1)；标记 = 块号 >> s；\n"
        "- 组相联（E>1）时同组内按 LRU 逐出（最久未访问的行）；\n"
        "- 判题会跑多条 trace、多组 (s,E,b) 参数；trace 文件在判题环境里（`trace1.txt`…，只读）。\n\n"
        "站内改编：官方的 csim-ref 还要支持 -v/-h，站内判题不传这两个参数。"
    ),
    "statementEn": (
        "Implement `./csim -s <s> -E <E> -b <b> -t <trace>`: parse a valgrind-style trace "
        "(data accesses are lines starting with a space; `M` counts as one load plus one store), "
        "simulate a cache with 2^s sets of E lines of 2^b bytes each, and print exactly one line: "
        "`hits:<h> misses:<m> evictions:<e>`. Sets with E>1 evict the LRU line. "
        "The judge runs several traces with several (s,E,b) geometries; trace files are read-only in the working directory."
    ),
    "editable": ["csim.c"],
    "focus": {"file": "csim.c", "symbol": "main"},
    "tests": {
        "kind": "ctest",
        "testFiles": [],
        "cflags": ["-O2", "-Wall"],
        "cases": [
            {"input": "", "output": "", "args": ["-s", "1", "-E", "1", "-b", "1", "-t", "trace1.txt"]},
            {"input": "", "output": "", "args": ["-s", "2", "-E", "1", "-b", "2", "-t", "trace2.txt"]},
            {"input": "", "output": "", "args": ["-s", "3", "-E", "1", "-b", "2", "-t", "trace3.txt"]},
            {"input": "", "output": "", "args": ["-s", "1", "-E", "4", "-b", "3", "-t", "trace4.txt"]},
            {"input": "", "output": "", "args": ["-s", "4", "-E", "2", "-b", "4", "-t", "trace5.txt"], "hidden": True},
        ],
        "compare": "exact",
    },
    "timeMs": 2000,
    "memoryMb": 256,
    "knowledge": [{"label": "第 12 讲：高速缓存（站内讲义）", "href": "/courses/csapp/learn/lec12"}],
    "hints": [
        "数据结构：每个组一个数组，行里存「有效位 + 标记 + 最后访问时间」；时间戳每次访问加一即可实现 LRU。",
        "M 行要按两次访问处理：先 L 再 S；第二次几乎必然命中。",
        "逐出条件：组满且新块不命中时才记一次 eviction；E>1 时挑时间戳最小的行。",
    ],
    "tags": ["缓存", "CSAPP"],
}

transpose = {
    "id": "transpose",
    "title": "Part B：分块矩阵转置 transpose_submit",
    "titleEn": "Part B: blocked matrix transpose",
    "kind": "function",
    "languages": ["c"],
    "difficulty": "hard",
    "source": "https://csapp.cs.cmu.edu/3e/cachelab.pdf",
    "license": LICENSE,
    "statement": (
        "实现 `transpose_submit(int M, int N, int A[N][M], int B[M][N])`：把 N 行 M 列的 A 转置进 B，"
        "并用分块降低缓存缺失。判题（test_transpose_hiana.c，只读）：\n\n"
        "1. 32×32、64×64、61×67 三种尺寸校验转置正确性（数据按种子生成，提交时另换一个种子）；\n"
        "2. 在 512×512（放不进 L2）上与内置朴素版计时：分块版耗时必须 **不超过朴素版的 75%**，"
        "通过打印 `speedup pass`。小尺寸全塞进 L1 看不出收益，所以计时用大矩阵。\n\n"
        "官方按缺失数评分（32×32 阈值 300 miss、64×64 阈值 1300、61×67 阈值 2000）；"
        "站内判题机没有 valgrind，改用「大矩阵加速比」这道代理指标——正确的分块写法（8×8 / 4×4 分块）"
        "通常只花朴素版的 25–45%，同一个实现既过官方阈值也过站内判题。"
    ),
    "statementEn": (
        "Implement transpose_submit(M, N, A, B) and use blocking to reduce cache misses. "
        "The judge driver checks correctness on 32x32, 64x64 and 61x67, then times your version against a naive "
        "transpose on 512x512 (too big for L2): your version must finish within 75% of the naive time."
    ),
    "editable": ["trans.c"],
    "focus": {"file": "trans.c", "symbol": "transpose_submit"},
    "tests": {
        "kind": "ctest",
        "testFiles": ["test_transpose_hiana.c"],
        "cflags": ["-O2", "-Wall"],
        "cases": [
            {"input": "", "output": "", "args": []},
            {"input": "", "output": "", "args": ["alt"], "hidden": True},
        ],
        "compare": "exact",
    },
    "timeMs": 20000,
    "memoryMb": 256,
    "knowledge": [
        {"label": "第 12 讲：高速缓存（站内讲义）", "href": "/courses/csapp/learn/lec12"},
        {"label": "第 11 讲：存储器层次（站内讲义）", "href": "/courses/csapp/learn/lec11"},
    ],
    "hints": [
        "先保证正确：朴素版转置分块改造不外乎把两层外循环按块走、块内两层循环处理小方块。",
        "块大小从 8×8 或 4×4 试起；32×32 一行 128 字节占 4 个缓存块，8×8 正好整组。",
        "61×67 不是缓存参数的倍数：块边界用「min(i+块大小, N)」夹紧，边缘碎块也要转置正确。",
    ],
    "tags": ["缓存", "分块", "CSAPP"],
}

write(
    "cachelab",
    "Cache Lab：缓存模拟器与分块转置（站内判题）",
    "CS:APP 第 6 章的两个经典实验：Part A 写一个 LRU 缓存模拟器（判题给 5 条 trace、多组缓存几何），"
    "Part B 写分块转置（判题校验正确性并用大矩阵计时，要求不超过朴素版的 75%）。"
    "两个文件互不影响，可以分别提交。官方讲义与 self-study 发放见本页链接；站内判题的改动都写在题面里。",
    [csim, transpose],
    "https://csapp.cs.cmu.edu/3e/cachelab.pdf",
    LICENSE,
)

# ---------------------------------------------------------------- link-lab
symtab = {
    "id": "elf-dump",
    "title": "迷你 readelf：解析 ELF 节表与符号表",
    "titleEn": "A mini readelf: parse ELF sections and symbols",
    "kind": "function",
    "languages": ["c"],
    "difficulty": "medium",
    "source": "https://cs.cmu.edu/afs/cs/academic/class/15213-f15/www/lectures/13-linking.pdf",
    "license": LICENSE,
    "statement": (
        "`sample.elf` 是一个真实的可重定位目标文件（gcc -c 的产物；判题驱动内置它的字节，"
        "运行时现场写到工作目录）。实现 `symtab.c` 里的六个函数，"
        "让判题驱动（test_symtab_hiana.c，只读）能打印它的标准 dump：\n\n"
        "- `elf_num_sections`：节表项数（ELF 头的 e_shnum）；\n"
        "- `elf_section`：第 i 个节表项的地址（e_shoff + i × e_shentsize）；\n"
        "- `elf_section_name`：节名——第 i 项的 sh_name 是偏移，字符串表在 e_shstrndx 指的那节里；\n"
        "- `elf_num_symbols`：符号表条数——找 sh_type == 2（SHT_SYMTAB）的节，sh_size / sh_entsize；\n"
        "- `elf_symbol`：第 i 个符号的地址；\n"
        "- `elf_symbol_name`：符号名——符号表节的 sh_link 指向它的字符串表（.strtab），st_name 是偏移。\n\n"
        "结构体定义在只读的 `elf_hiana.h` 里；这就是第 7 章「链接」讲的 ELF 头 → 节表 → "
        ".shstrtab / .symtab / .strtab 的完整索引链条，全部指针运算自己写。"
    ),
    "statementEn": (
        "sample.elf is a real relocatable object file. Implement the six functions in symtab.c so the judge "
        "driver can dump its sections and symbols: ELF header -> section table -> .shstrtab for names, "
        "SHT_SYMTAB section -> symbols -> sh_link string table for symbol names. Struct definitions are in the "
        "read-only elf_hiana.h."
    ),
    "editable": ["symtab.c"],
    "focus": {"file": "symtab.c", "symbol": "elf_num_sections"},
    "tests": {
        "kind": "ctest",
        "testFiles": ["test_symtab_hiana.c"],
        "cflags": ["-O2", "-Wall"],
        "cases": [{"input": "", "output": "", "args": []}],
        "compare": "exact",
    },
    "timeMs": 2000,
    "memoryMb": 256,
    "knowledge": [{"label": "第 13 讲：链接（站内讲义）", "href": "/courses/csapp/learn/lec13"}],
    "hints": [
        "先把文件按 unsigned char* 看待：ELF 头就在偏移 0，强转成 Elf64_Ehdr*（小端 x86-64 上可以直接转）。",
        "节表在 e_shoff；每项 e_shentsize 字节。节名字符串表本身也是一个节，下标就是 e_shstrndx。",
        "找符号表不要比较字符串：sh_type == 2 就是 SHT_SYMTAB；它的 sh_link 是 .strtab 的节表下标。",
    ],
    "tags": ["ELF", "链接", "CSAPP"],
}

write(
    "link-lab",
    "链接实验：迷你 readelf（站内判题）",
    "第 7 章「链接」的配套实验：不调 readelf、不调库，用 C 亲手把一个真实目标文件的 ELF 头、"
    "节表、节名表（.shstrtab）、符号表（.symtab）和符号名表（.strtab）完整走一遍。"
    "sample.elf、判题驱动和结构体定义都是只读的；你只写 symtab.c 里的六个指针运算函数。",
    [symtab],
    "https://cs.cmu.edu/afs/cs/academic/class/15213-f15/www/lectures/13-linking.pdf",
    LICENSE,
)

# ---------------------------------------------------------------- shell-lab
shell = {
    "id": "mysh",
    "title": "迷你 Shell mysh：进程、管道与后台任务",
    "titleEn": "A mini shell: processes, pipes and background jobs",
    "kind": "io",
    "languages": ["c"],
    "difficulty": "medium",
    "source": "https://csapp.cs.cmu.edu/3e/shlab.pdf",
    "license": LICENSE,
    "statement": (
        "实现 `mysh`（对应官方 Shell Lab 的核心）：从标准输入逐行读命令并执行。判题就是把"
        "固定脚本喂给标准输入、逐字节比对标准输出。要支持的语法：\n\n"
        "- 外部命令 `cmd a b`：fork + execvp + waitpid；\n"
        "- 后台 `cmd &`：立即打印 `[N] started`（N 从 1 递增）；子进程退出时打印 `[N] exited status S`；\n"
        "- 管道 `a | b`：两个子进程 + pipe + dup2，都等；\n"
        "- 重定向 `cmd > file`：子进程里 open + dup2；\n"
        "- 内置 `cd DIR`（无输出）、`exit`、`jobs`（每个还在跑的后台任务一行 `[N] running`）；\n"
        "- 空行与 `#` 注释行忽略。\n\n"
        "关键行为（判题会验证）：后台任务用 SIGCHLD 异步收割，退出一行都不能丢；"
        "标准输入读完（EOF）后要等所有后台任务结束、打完退出行再退出；"
        "命令不存在时打印 `mysh: command not found: <cmd>`。\n\n"
        "站内改编：官方 tsh 的 `tsh> ` 提示符、Ctrl-C（SIGINT）转发给前台作业、`myquit` 内置命令"
        "在判题脚本里用不上，站内不测；后台任务退出行的格式固定为 `[N] exited status S`。"
    ),
    "statementEn": (
        "Implement mysh: read commands from stdin line by line. Support external commands (fork/execvp/wait), "
        "background jobs with `&` (print `[N] started` on start and `[N] exited status S` on reaping via SIGCHLD), "
        "two-stage pipes, `>` redirection, and the builtins cd/exit/jobs. On EOF wait for all background jobs. "
        "Unknown commands print `mysh: command not found: <cmd>`."
    ),
    "editable": ["mysh.c"],
    "focus": {"file": "mysh.c", "symbol": "main"},
    "tests": {
        "kind": "ctest",
        "testFiles": [],
        "cflags": ["-O2", "-Wall"],
        "cases": [
            {"input": "echo hello\necho world\n", "output": "", "args": []},
            {"input": "cd /\npwd\n", "output": "", "args": []},
            {"input": "seq 5 -1 1 | sort -n\n", "output": "", "args": []},
            {"input": "echo hi > out.txt\ncat out.txt\n", "output": "", "args": []},
            {"input": "sleep 0.1 &\nsleep 0.6 &\nsleep 1\njobs\n", "output": "", "args": []},
            {"input": "nosuchcmd 1 2\nexit\necho never\n", "output": "", "args": []},
            {"input": "echo a | cat\necho b c | wc -w\n", "output": "", "args": [], "hidden": True},
        ],
        "compare": "exact",
    },
    "timeMs": 5000,
    "memoryMb": 256,
    "knowledge": [
        {"label": "第 14 讲：进程（站内讲义）", "href": "/courses/csapp/learn/lec14"},
        {"label": "第 15 讲：信号（站内讲义）", "href": "/courses/csapp/learn/lec15"},
    ],
    "hints": [
        "骨架三件套：fgets 逐行读 → strtok 拆词 → fork。后台与前台的区别只在要不要 waitpid。",
        "SIGCHLD 处理函数里用 while (waitpid(-1, &st, WNOHANG) > 0) 循环收割；处理函数里用 write 打印（异步信号安全），不要 printf。",
        "管道两个子进程都要 dup2 后关掉不用的两端；忘了关，读端永远等不到 EOF。",
    ],
    "tags": ["进程", "信号", "管道", "CSAPP"],
}

write(
    "shell-lab",
    "Shell Lab：迷你 Shell（站内判题）",
    "官方 Shell Lab（tsh）的站内改编版：判题把固定脚本喂给你的 shell、比对输出，"
    "重点练 fork/execvp/waitpid、SIGCHLD 异步收割、两段管道与重定向。"
    "官方讲义与 trace 工具见链接（本地装环境做原版）；站内版不需要装任何东西。",
    [shell],
    "https://csapp.cs.cmu.edu/3e/shlab.pdf",
    LICENSE,
)

# ---------------------------------------------------------------- malloc-lab
mm = {
    "id": "implicit-alloc",
    "title": "隐式空闲链表分配器 mm_malloc/mm_free",
    "titleEn": "Implicit free-list allocator: mm_malloc/mm_free",
    "kind": "function",
    "languages": ["c"],
    "difficulty": "hard",
    "source": "https://csapp.cs.cmu.edu/3e/malloclab.pdf",
    "license": LICENSE,
    "statement": (
        "实现经典 Malloc Lab 的隐式空闲链表版：`mm_init`、`mm_malloc`（首次适应 + 分割）、"
        "`mm_free`（边界标记 + 四情形合并）。判题驱动（mdriver_hiana.c，只读）四组检查：\n\n"
        "1. **对齐/越界/重叠/数据保持**：返回的指针 8 字节对齐、都在模拟堆内、互不重叠、"
        "写入的数据不丢失；\n"
        "2. **合并**：malloc a、b、c 三块，按 b、a、c 的顺序释放后，一次 `malloc(560)` 必须成功且**不扩堆**——"
        "没有全合并就过不了；\n"
        "3. **随机压力**：500 步确定性随机的分配/释放，每步都重复检查第 1 组；\n"
        "4. **复用**：全部释放后，4KB 的大块要能装回原有堆里（仍然不许扩堆）。\n\n"
        "只能用 `mem_sbrk`（memlib_hiana.h，只读）向系统要内存；块头/块脚各存一次大小的"
        "「边界标记」让 mm_free 能 O(1) 找到邻居。官方的吞吐率/利用率评分站内不测。"
    ),
    "statementEn": (
        "Implement the implicit free-list allocator: mm_init, first-fit mm_malloc with splitting, and mm_free "
        "with boundary-tag coalescing. The judge checks alignment/bounds/overlap/data-preservation, full "
        "coalescing (free b,a,c then a 560-byte malloc must not grow the heap), a 500-step deterministic "
        "random workload, and reuse of the freed heap. Only mem_sbrk may be used to get memory."
    ),
    "editable": ["mm.c"],
    "focus": {"file": "mm.c", "symbol": "mm_init"},
    "tests": {
        "kind": "ctest",
        "testFiles": ["mdriver_hiana.c", "memlib_hiana.c"],
        "cflags": ["-O2", "-Wall"],
        "cases": [{"input": "", "output": "", "args": []}],
        "compare": "exact",
    },
    "timeMs": 5000,
    "memoryMb": 256,
    "knowledge": [
        {"label": "第 19 讲：动态内存分配基础（站内讲义）", "href": "/courses/csapp/learn/lec19"},
        {"label": "第 20 讲：分配策略（站内讲义）", "href": "/courses/csapp/learn/lec20"},
    ],
    "hints": [
        "块格式：[头部：大小|1 位分配标记][载荷][脚部：同样内容]。遍历用「当前块地址 + 大小」走到下一块。",
        "首次适应：从堆底走隐式链表找第一个够大的空闲块；放不下就 mem_sbrk（一次多要点，比如 4096 字节，别一次一个字节）。",
        "合并四情形：看前块脚部和后块头部的分配位；前后都空时三块并一块，头脚都要重写。",
    ],
    "tags": ["malloc", "CSAPP"],
}

write(
    "malloc-lab",
    "Malloc Lab：隐式空闲链表分配器（站内判题）",
    "官方 Malloc Lab 的站内改编版：判题驱动检查对齐、不重叠、数据保持、四情形合并与堆复用；"
    "「物理内存」由只读的 memlib_hiana 提供（你只能用 mem_sbrk 扩堆）。"
    "官方按吞吐率与利用率评分的部分站内不测；分桶显式链表等进阶策略请按讲义第 20 讲自行练习。",
    [mm],
    "https://csapp.cs.cmu.edu/3e/malloclab.pdf",
    LICENSE,
)

# ---------------------------------------------------------------- concurrency-lab
bank = {
    "id": "bank-queue",
    "title": "多线程银行与有界队列（互斥锁 + 条件变量）",
    "titleEn": "Thread-safe bank and bounded queue (mutexes + condition variables)",
    "kind": "function",
    "languages": ["c"],
    "difficulty": "medium",
    "source": "https://cs.cmu.edu/afs/cs/academic/class/15213-f15/www/lectures/24-sync-basic.pdf",
    "license": LICENSE,
    "statement": (
        "实现 `bank.c` 里的两组原语（判题驱动 test_bank_hiana.c，只读，会起真实 pthread 线程）：\n\n"
        "1. **银行**：`bank_init(n)`（每账户初始 1000）、`bank_transfer(from, to, amount)`、"
        "`bank_balance(a)`。判题开 8 个线程各做 10000 笔固定转账，结束后打印四个账户余额——"
        "任何丢更新（没加锁）都会对不上；\n"
        "2. **有界队列**：`queue_init(cap)`、`queue_put(v)`（满则等）、`queue_get()`（空则等，"
        "`queue_close()` 后返回 -1）。判题开 1 个生产者放 1..1000、3 个消费者取数，"
        "校验 sum=500500、count=1000——丢数或重复都不对。\n\n"
        "银行用一把全局锁或按账户加锁都行；队列是教科书的生产者-消费者：一把互斥锁 + "
        "not_full/not_empty 两个条件变量，等待一律用 **while 检查条件** 再 pthread_cond_wait。"
    ),
    "statementEn": (
        "Implement the two thread-safe primitives in bank.c. The bank: 8 threads run 10,000 deterministic "
        "transfers each over 4 accounts; final balances must match a sequential simulation. The bounded queue: "
        "1 producer enqueues 1..1000 into a capacity-8 buffer while 3 consumers drain it; the totals must "
        "come out exactly sum=500500, count=1000. Use pthread mutexes and condition variables (recheck the "
        "condition in a while loop after waking)."
    ),
    "editable": ["bank.c"],
    "focus": {"file": "bank.c", "symbol": "bank_init"},
    "tests": {
        "kind": "ctest",
        "testFiles": ["test_bank_hiana.c"],
        "cflags": ["-O2", "-Wall", "-pthread"],
        "cases": [{"input": "", "output": "", "args": []}],
        "compare": "exact",
    },
    "timeMs": 8000,
    "memoryMb": 256,
    "knowledge": [
        {"label": "第 23 讲：并发编程（站内讲义）", "href": "/courses/csapp/learn/lec23"},
        {"label": "第 24 讲：同步基础（站内讲义）", "href": "/courses/csapp/learn/lec24"},
        {"label": "第 25 讲：同步进阶（站内讲义）", "href": "/courses/csapp/learn/lec25"},
    ],
    "hints": [
        "银行最小正确做法：一把全局互斥锁把「读两个余额、写两个余额」整个关键区包起来；按账户加锁更快，但两把锁要按固定顺序拿（死锁！）。",
        "队列：环形数组 + 计数；pthread_cond_wait 要在 while (条件不满足) 里调用——虚假唤醒是允许发生的。",
        "queue_close 要 pthread_cond_broadcast 唤醒所有等待的消费者，让它们看到关闭标志后返回 -1。",
    ],
    "tags": ["多线程", "同步", "CSAPP"],
}

write(
    "concurrency-lab",
    "并发实验：多线程银行与有界队列（站内判题）",
    "第 23–25 讲「并发编程」的配套实验：在判题沙箱里跑真线程——8 线程银行转账验互斥锁、"
    "1 生产者 3 消费者验条件变量。丢更新、丢数据都逃不过判题的逐字节比对。",
    [bank],
    "https://cs.cmu.edu/afs/cs/academic/class/15213-f15/www/lectures/24-sync-basic.pdf",
    LICENSE,
)

print("done")
