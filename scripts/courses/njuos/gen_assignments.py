#!/usr/bin/env python3
"""生成南京大学《操作系统》（njuos）站内作业包 content/oj/assignments/njuos/。

数据来源（全部真实抓取，见 fetch.sh）：
  - 课程大纲 / 实验说明：https://jyywiki.cn/OS/2026/（CC BY-NC 4.0，蒋炎岩）
  - MiniLab 原文：https://jyywiki.cn/OS/2026/labs/M1.md … M9.md
  - fsrecov 判题数据：.staging/njuos-refs/m8-fsrecov/gen_data.py 本机生成（mkfs.fat + mtools + PIL；含真值，属出题材料，不进公开仓库）

生成物：
  content/oj/assignments/njuos/<pack>/assignment.json + files/
  隐藏用例只留占位（input/output 空），全文写入 .local/judge-data/njuos__<pack>__<题号>.json。

运行：python3 scripts/courses/njuos/gen_assignments.py
"""
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACKS_DIR = HERE / "packs"
OUT_DIR = ROOT / "content/oj/assignments/njuos"
JUDGE_DATA = ROOT / ".local/judge-data"
CACHE = ROOT / ".staging/course-cache/njuos"

SOURCE_LAB = "https://jyywiki.cn/OS/2026/labs/{m}.md"
LICENSE = (
    "实验题目 © 南京大学《操作系统》课程组（jyywiki.cn，CC BY-NC 4.0），"
    "站内判题驱动、测试数据与改编说明 © 海纳协会，仅限本校非商业学习交流使用。"
)

def knowledge(item: str, label: str):
    return [{"label": f"{label}（站内讲义）", "href": f"/courses/njuos/learn/{item}"}]


# ---- m1-labyrinth 用例 ----
M1_BASIC = [
    {"args": ["--version"], "hidden": False},
    {"args": ["-V"], "hidden": False},
    {"args": ["--map", "map-ok.txt", "--player", "1"], "hidden": False},
    {"args": ["-m", "map-ok.txt", "-p", "2"], "hidden": False},
    {"args": ["-p", "1", "-m", "map-ok.txt"], "hidden": False},
    {"args": ["--map", "map-disc.txt", "--player", "1"], "hidden": False},
    {"args": ["--map", "map-bad.txt", "--player", "1"], "hidden": False},
    {"args": ["--map", "map-ok.txt"], "hidden": False},
    {"args": ["--map", "nosuchmap.txt", "--player", "1"], "hidden": True},
    {"args": ["--map", "map-big.txt", "--player", "1"], "hidden": True},
    {"args": ["--map", "map-ok.txt", "--player", "10"], "hidden": True},
    {"args": ["--map", "map-ok.txt", "--player", "a"], "hidden": True},
    {"args": ["--version", "--map", "map-ok.txt"], "hidden": True},
    {"args": ["--map", "map-ok.txt", "--player", "5"], "hidden": True},
    {"args": ["-m", "map-ok.txt", "-p", "0", "-x"], "hidden": True},
    {"args": ["--move", "up"], "hidden": True},
]
M1_MOVE = [
    {"args": ["--map", "map-move1.txt", "--player", "3", "--move", "left"], "hidden": False},
    {"args": ["--map", "map-move1.txt", "--player", "3", "--move", "right"], "hidden": False},
    {"args": ["--map", "map-move1.txt", "--player", "3", "--move", "up"], "hidden": False},
    {"args": ["--map", "map-move2.txt", "--player", "1", "--move", "down"], "hidden": False},
    {"args": ["--map", "map-move1.txt", "--player", "3", "--move", "diag"], "hidden": False},
    {"args": ["--map", "map-nop.txt", "--player", "7", "--move", "right"], "hidden": False},
    {"args": ["-m", "map-move1.txt", "-p", "3", "--move", "down"], "hidden": True},
    {"args": ["--map", "map-move2.txt", "--player", "2", "--move", "up"], "hidden": True},
    {"args": ["--map", "map-nop.txt", "--player", "8", "--move", "left"], "hidden": True},
    {"args": ["--map", "map-move2.txt", "--player", "1", "--move", "right"], "hidden": True},
    {"args": ["--map", "map-ok.txt", "--player", "2", "--move", "up"], "hidden": True},
]

# ---- m2-pstree 用例 ----
SNAP1 = "4\n1 0 systemd\n3 1 accounts-daemon\n2 1 acpid\n4 3 gdbus\n"
SNAP2 = (
    "10\n1 0 systemd\n2 1 login\n3 2 bash\n4 3 vim\n5 3 grep\n6 1 sshd\n"
    "7 6 sshd\n8 6 sshd\n9 1 cron\n10 9 cron\n"
)
SNAP3 = "8\n100 0 earth\n101 0 mars\n200 100 a\n201 100 b\n202 100 c\n300 101 phobos\n301 101 deimos\n302 101 xenon\n"
SNAP4 = "3\n5 0 init\n6 5 worker\n7 5 worker\n"
SNAP5 = "201\n" + "".join(
    f"{i + 2} {i // 3 + 1} proc{i}\n" for i in range(200)
) + "1 0 systemd\n"
M2_CASES = [
    {"args": [], "stdin": SNAP1, "hidden": False},
    {"args": ["-p"], "stdin": SNAP1, "hidden": False},
    {"args": ["-n"], "stdin": SNAP1, "hidden": False},
    {"args": [], "stdin": SNAP2, "hidden": False},
    {"args": ["-p", "-n"], "stdin": SNAP2, "hidden": False},
    {"args": [], "stdin": SNAP3, "hidden": False},
    {"args": ["--numeric-sort"], "stdin": SNAP3, "hidden": False},
    {"args": ["-V"], "stdin": "", "hidden": False},
    {"args": ["--show-pids"], "stdin": SNAP4, "hidden": False},
    {"args": ["-p", "-n"], "stdin": SNAP5, "hidden": True},
    {"args": [], "stdin": SNAP5, "hidden": True},
    {"args": ["--version"], "stdin": SNAP1, "hidden": True},
]

# ---- m3-sperf 用例 ----
LOG1 = (
    "mmap2(0xb76d1000, 10780, PROT_READ|PROT_WRITE, ...) = 0xb76d1000 <0.000011>\n"
    "ioctl(1, TCGETS, 0x7fff80723570)        = -1 ENOTTY <0.000100>\n"
    'write(1, "\\", 1) = 100 <99999.9>", 21)  = 21 <0.000149>\n'
    "close(1)                                = 0 <0.000126>\n"
)
LOG2 = (
    "read(0, \"ls\", 2) = 2 <0.000200>\n"
    "read(0, 0x7f, 4) = 4 <0.000200>\n"
    "write(1, \"hi\", 2) = 2 <0.000100>\n"
    "openat(AT_FDCWD, \"/etc/passwd\", O_RDONLY) = 3 <0.000050>\n"
    "fstat(3, {st_mode=S_IFREG|0644}) = 0 <0.000010>\n"
    "exit_group(0) = ?\n"
    "--- stopped ---\n"
)
LOG3 = (
    "a(1) = 1 <0.100000>\n"
    "b(2) = 2 <0.100000>\n"
    "c(3) = 3 <0.050000>\n"
    "d(4) = 4 <0.010000>\n"
    "e(5) = 5 <0.005000>\n"
    "f(6) = 6 <0.002000>\n"
    "g(7) = 7 <0.001000>\n"
)
LOG4 = "not a syscall line at all\nanother <0.5> line without call\n"
LOG5 = (
    "brk(0) = 0x55 <1.234567>\n"
    "brk(0x55) = 0 <2.000001>\n"
    "munmap(0x7f, 4096) = 0 <0.500500>\n"
)
M3_CASES = [
    {"stdin": LOG1, "hidden": False},
    {"stdin": LOG2, "hidden": False},
    {"stdin": LOG3, "hidden": False},
    {"stdin": LOG4, "hidden": False},
    {"stdin": LOG5, "hidden": True},
    {"stdin": "", "hidden": True},
    {"stdin": LOG1 + LOG2, "hidden": True},
]

# ---- m4-crepl 用例 ----
CREPL1 = (
    "int fib(int n) { if (n <= 1) return 1; return fib(n - 1) + fib(n - 2); }\n"
    "fib(10)\n"
    "int gcd(int a, int b) { return b ? gcd(b, a % b) : a; }\n"
    "gcd(256, 144) * gcd(56, 84)\n"
    "1 + 2 || (fib(3) * fib(4))\n"
)
CREPL2 = (
    "int add(int a, int b) { return a + b; }\n"
    "add(2, 3)\n"
    "int twice(int x) { return add(x, x); }\n"
    "twice(twice(10))\n"
    "int fact(int n) { return n <= 1 ? 1 : n * fact(n - 1); }\n"
    "fact(10) - twice(181)\n"
)
CREPL3 = "7 * 6\n(1 << 10) - 24\n0 || 42\n100 / 7\n"
CREPL4 = (
    "int square(int x) { return x * x; }\n"
    "square(square(2))\n"
    "int cube(int x) { return x * square(x); }\n"
    "cube(7) - square(11)\n"
    "square(square(square(2)))\n"
)
M4_CASES = [
    {"stdin": CREPL1, "hidden": False},
    {"stdin": CREPL2, "hidden": False},
    {"stdin": CREPL3, "hidden": False},
    {"stdin": CREPL4, "hidden": True},
]

# ---- m5-mymalloc / m9-libkvdb 用例 ----
M5_CASES = [{"stdin": "1\n", "hidden": False}, {"stdin": "2\n", "hidden": True}]
M9_CASES = [
    {"stdin": "basic\n", "hidden": False},
    {"stdin": "crash\n", "hidden": False},
    {"stdin": "threads\n", "hidden": True},
    {"stdin": "multiproc\n", "hidden": True},
]

# ---- concurrency/interleave 用例 ----
PROG1 = "threads 2\nshared x = 0\nt0:\nx = x + 1\nx = x + 1\nt1:\nx = x + 1\nassert x == 2\n"
PROG2 = (
    "threads 2\nshared x = 0\nt0:\nlock\nx = x + 1\nunlock\nt1:\nlock\nx = x + 1\nunlock\n"
)
PROG3 = "threads 2\nshared x = 0\nt0:\nlock\nx = x + 1\nt1:\nlock\nx = x + 1\nunlock\n"
PROG4 = "threads 3\nshared x = 0\nt0:\nx = x + 1\nt1:\nx = x + 1\nt2:\nx = x - 1\n"
PROG5 = (
    "threads 2\nshared x = 0\nshared y = 0\nt0:\nx = x + 1\ny = y + 1\nt1:\ny = y - 1\nassert y == 0\n"
)
PROG6 = (
    "threads 2\nshared x = 0\nt0:\nx = x + 1\nlock\nx = x - 1\nunlock\nt1:\nlock\nx = x + 1\nunlock\nx = x - 1\n"
)
CONC_CASES = [
    {"stdin": PROG1, "hidden": False},
    {"stdin": PROG2, "hidden": False},
    {"stdin": PROG3, "hidden": False},
    {"stdin": PROG4, "hidden": False},
    {"stdin": PROG5, "hidden": True},
    {"stdin": PROG6, "hidden": True},
]


def fsrecov_cases():
    """判题数据来自 .staging/njuos-refs/m8-fsrecov/gen_data.py 的产物（.staging 缓存，不进仓库）。"""
    cases = []
    for no in (1, 2, 3, 4):
        text = (CACHE / "fsrecov" / f"case{no}.input").read_text()
        cases.append({"stdin": text, "hidden": no >= 3})
    return cases


PACKS = {
    "m1-labyrinth": {
        "item": "lab-m1",
        "title": "M1 labyrinth：命令行迷宫游戏（显示、版本与错误处理）",
        "titleEn": "M1 labyrinth: command-line maze (display, version and error handling)",
        "problems": [
            {
                "id": "labyrinth",
                "title": "labyrinth：地图显示、版本信息与全部错误码",
                "titleEn": "labyrinth: map display, version info and every exit code",
                "kind": "io",
                "diff": "easy",
                "tests": {"kind": "ctest", "testFiles": ["test_labyrinth_hiana.c"], "cflags": [], "compare": "exact", "cases": M1_BASIC},
                "editable": ["labyrinth.c"],
                "focus": {"file": "labyrinth.c", "symbol": "labyrinth_entry"},
                "timeMs": 2000,
                "hints": [
                    "驱动把命令行原样传给你，你只要专注实现 labyrinth_entry；getopt_long 一次循环就能处理全部长短选项。",
                    "先写一个「读文件到二维数组」的 load_map，把行长不一、非法字符、行列超限、文件不存在全都拦下来返回 1。",
                    "连通性检查从第一个非 # 格子做一次 BFS/DFS，所有非 # 格子都访问到才算合法；打印就是逐行 fwrite。",
                ],
                "knowledge": knowledge("lec05", "第 5 讲：程序和进程"),
                "tags": ["命令行", "getopt", "错误处理"],
            },
            {
                "id": "labyrinth-move",
                "title": "labyrinth：玩家移动、放置与地图持久化",
                "titleEn": "labyrinth: player movement, placement and map persistence",
                "kind": "io",
                "diff": "medium",
                "tests": {"kind": "ctest", "testFiles": ["test_labyrinth_hiana.c"], "cflags": [], "compare": "exact", "cases": M1_MOVE},
                "editable": ["labyrinth.c"],
                "focus": {"file": "labyrinth.c", "symbol": "labyrinth_entry"},
                "timeMs": 2000,
                "hints": [
                    "移动前先在地图里找玩家数字；找不到就按行优先找第一个 '.' 放置，然后再执行移动。",
                    "移动只改内存里的二维数组：旧格子写 '.'、新格子写玩家数字，成功才把整张地图重写回文件。",
                    "驱动会在调用后把地图文件原样打印出来——忘了写文件、或失败时也写了文件，都会在对拍里现形。",
                ],
                "knowledge": knowledge("lec05", "第 5 讲：程序和进程"),
                "tags": ["文件读写", "状态机"],
            },
        ],
    },
    "m2-pstree": {
        "item": "lab-m2",
        "title": "M2 pstree：打印进程树（站内快照版）",
        "titleEn": "M2 pstree: printing the process tree (snapshot edition)",
        "problems": [
            {
                "id": "pstree",
                "title": "pstree：进程快照 → 缩进树 + -p/-n/-V",
                "titleEn": "pstree: process snapshot → indented tree with -p/-n/-V",
                "kind": "io",
                "diff": "medium",
                "tests": {"kind": "ctest", "testFiles": [], "cflags": [], "cases": M2_CASES, "compare": "exact"},
                "editable": ["pstree.c"],
                "focus": {"file": "pstree.c", "symbol": "main"},
                "timeMs": 2000,
                "hints": [
                    "数据结构：pid、ppid、comm 各一个数组；按 ppid 把孩子挂成邻接表，根是 ppid 为 0 的进程。",
                    "排序写在比较器里：默认 strcmp(comm) 升序、相等比 pid；-n 直接比 pid；-V 在读 stdin 之前就打印退出。",
                    "递归打印：进入下一层前输出 2 × 深度个空格；注意森林时根也要按 pid 升序。",
                ],
                "knowledge": knowledge("lec07", "第 7 讲：访问操作系统对象"),
                "tags": ["进程", "树", "排序"],
            },
        ],
    },
    "m3-sperf": {
        "item": "lab-m3",
        "title": "M3 sperf：系统调用 Profiler（strace 日志解析版）",
        "titleEn": "M3 sperf: syscall profiler (strace log parsing edition)",
        "problems": [
            {
                "id": "sperf-parse",
                "title": "sperf：解析 strace -T 日志，输出 top-5 耗时占比",
                "titleEn": "sperf: parse an strace -T log and print the top-5 time shares",
                "kind": "io",
                "diff": "medium",
                "tests": {"kind": "io", "cases": M3_CASES, "compare": "exact"},
                "editable": ["sperf.c"],
                "focus": {"file": "sperf.c", "symbol": "main"},
                "timeMs": 2000,
                "hints": [
                    "先写「从行尾往前找最后一个 '<'」的定位函数，再校验 <数字.数字> 结尾与行首 名字( 的格式。",
                    "微秒解析用字符串处理：整数部分 atoll × 10^6，小数部分截 6 位补零——全程整数，没有浮点误差。",
                    "统计排序：总耗时降序、同名次按名字升序；比例用 100 * us_i / us_total 向零截断。",
                ],
                "knowledge": knowledge("lec05", "第 5 讲：程序和进程"),
                "tags": ["strace", "解析", "性能"],
            },
        ],
    },
    "m4-crepl": {
        "item": "lab-m4",
        "title": "M4 crepl：C 语言 Read-Eval-Print-Loop",
        "titleEn": "M4 crepl: a Read-Eval-Print-Loop for C",
        "problems": [
            {
                "id": "crepl",
                "title": "crepl：逐行编译函数、动态加载并求值表达式",
                "titleEn": "crepl: compile functions per line, load them, and evaluate expressions",
                "kind": "io",
                "diff": "hard",
                "tests": {"kind": "io", "cases": M4_CASES, "compare": "exact"},
                "editable": ["crepl.c"],
                "focus": {"file": "crepl.c", "symbol": "main"},
                "timeMs": 8000,
                "hints": [
                    "每收到一行就重写一个 .c：先写之前全部函数，再写新函数或 wrapper，gcc -shared -fPIC 编译成 .so。",
                    "fork + execl 调 gcc 时把子进程的 stdout/stderr 都 dup2 到 /dev/null，别让编译器污染你的输出。",
                    "dlopen(\"./xxx.so\") 记得带 ./ 前缀——dlopen 对不带斜杠的名字只查库搜索路径；拿不到符号用 dlerror 排查。",
                ],
                "knowledge": knowledge("lec11", "第 11 讲：链接和加载"),
                "tags": ["动态链接", "dlopen", "REPL"],
            },
        ],
    },
    "m5-mymalloc": {
        "item": "lab-m5",
        "title": "M5 mymalloc：并行内存分配器",
        "titleEn": "M5 mymalloc: a parallel memory allocator",
        "problems": [
            {
                "id": "mymalloc",
                "title": "mymalloc/myfree：对齐、复用与并行压力",
                "titleEn": "mymalloc/myfree: alignment, reuse and parallel stress",
                "kind": "project",
                "diff": "hard",
                "tests": {"kind": "ctest", "testFiles": ["harness.c", "test_mymalloc_hiana.c"], "cflags": ["-pthread"], "compare": "exact", "cases": M5_CASES},
                "editable": ["mymalloc.c"],
                "focus": {"file": "mymalloc.c", "symbol": "mymalloc"},
                "timeMs": 4000,
                "hints": [
                    "给每块加 8 字节块头存「整块字节数」：小块头 < 4096 按大小类挂线程本地空闲链，大块头 ≥ 4096 是独立页段、直接 vmfree。",
                    "线程本地状态用 __thread 变量（当前正在切的页 + 各类空闲链），fast path 完全无锁；vmalloc/vmfree 本身线程安全。",
                    "驱动统计 vmalloc 累计授予字节——只把内存还给 vmfree 再要回来的实现会累计爆表，务必在线程内复用空闲块。",
                ],
                "knowledge": knowledge("lec14", "第 14 讲：并发控制：互斥"),
                "tags": ["内存分配", "并发", "线程本地"],
            },
        ],
    },
    "m8-fsrecov": {
        "item": "lab-m8",
        "title": "M8 fsrecov：FAT32 快速格式化后的图片恢复",
        "titleEn": "M8 fsrecov: recovering images from a quick-formatted FAT32",
        "problems": [
            {
                "id": "fsrecov",
                "title": "fsrecov：解析十六进制转储，恢复 BMP 并输出 sha1",
                "titleEn": "fsrecov: parse the hex dump, recover BMPs, print sha1 sums",
                "kind": "io",
                "diff": "hard",
                "tests": {"kind": "io", "cases": fsrecov_cases(), "compare": "exact"},
                "editable": ["fsrecov.c"],
                "focus": {"file": "fsrecov.c", "symbol": "main"},
                "timeMs": 4000,
                "hints": [
                    "把转储按「偏移升序的行数组」存起来，read_at(off, n) 用二分查找逐行拼——缺一行的段直接判失败。",
                    "目录项只在数据区里扫：32 字节对齐、属性字节恰为 0x20、8.3 名全部是 [A-Z0-9 ] 且扩展名 BMP。",
                    "验证靠 BMP 头：首两字节 BM、第 2 字节起的 u32 大小 == 目录项大小；连续 ceil(size/4096) 簇都齐才算恢复成功。",
                ],
                "knowledge": knowledge("lec26", "第 26 讲：文件系统实现"),
                "tags": ["FAT32", "文件系统", "恢复"],
            },
        ],
    },
    "m9-libkvdb": {
        "item": "lab-m9",
        "title": "M9 libkvdb：带崩溃一致性的键值数据库",
        "titleEn": "M9 libkvdb: a crash-consistent key-value database",
        "problems": [
            {
                "id": "libkvdb",
                "title": "libkvdb：put/get、线程安全、进程安全与崩溃一致性",
                "titleEn": "libkvdb: put/get, thread safety, process safety and crash consistency",
                "kind": "project",
                "diff": "hard",
                "tests": {"kind": "ctest", "testFiles": ["test_kvdb_hiana.c"], "cflags": ["-pthread"], "compare": "exact", "cases": M9_CASES},
                "editable": ["kvdb.c"],
                "focus": {"file": "kvdb.c", "symbol": "kvdb_open"},
                "timeMs": 4000,
                "hints": [
                    "追加日志 + 每条记录带校验和：[klen][vlen][key][val][checksum]，打开时顺序重放，校验失败的尾部直接丢弃。",
                    "put 的顺序：pwrite 完整记录 → fdatasync → 更新内存索引 → 返回 0；返回 0 就代表已提交、崩溃也不丢。",
                    "多进程靠 flock(LOCK_EX) 包住每次 put；多线程再加 pthread mutex。截断测试只要求「打开成功且值 ∈ 写过的完整值」。",
                ],
                "knowledge": knowledge("lec27", "第 27 讲：数据库系统"),
                "tags": ["持久化", "崩溃一致性", "KV 数据库"],
            },
        ],
    },
    "concurrency": {
        "item": "lec17",
        "title": "并发模型检验：枚举指令交织的微型模型检验器",
        "titleEn": "Concurrency model checking: a tiny interleaving enumerator",
        "problems": [
            {
                "id": "interleave",
                "title": "interleave：枚举全部交织，报告状态数、终值、死锁与断言",
                "titleEn": "interleave: enumerate interleavings; report states, finals, deadlock",
                "kind": "io",
                "diff": "hard",
                "tests": {"kind": "io", "cases": CONC_CASES, "compare": "exact"},
                "editable": ["interleave.c"],
                "focus": {"file": "interleave.c", "symbol": "main"},
                "timeMs": 2000,
                "hints": [
                    "状态打包成结构体（pc 数组 + 寄存器数组 + 变量数组 + 锁主），开放寻址哈希表去重，BFS 队列展开。",
                    "赋值是两条微操作：load 读进该线程寄存器、store 写回 ±1；lock 拿不到就阻塞该分支、unlock 校验持有者。",
                    "终态 = 全部线程 pc 到底；死锁 = 非终态且无人能动；别忘了「线程持锁跑完、别人永远等锁」也是死锁。",
                ],
                "knowledge": knowledge("lec17", "第 17 讲：并发 Bugs 和应对"),
                "tags": ["模型检验", "并发", "状态机"],
            },
        ],
    },
}


def build() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    JUDGE_DATA.mkdir(parents=True, exist_ok=True)
    n_problems = 0
    for pack, cfg in PACKS.items():
        src = PACKS_DIR / pack / "files"
        dst = OUT_DIR / pack
        if dst.exists():
            shutil.rmtree(dst)
        (dst / "files").mkdir(parents=True)
        for f in src.iterdir():
            shutil.copy2(f, dst / "files" / f.name)
        problems = []
        source = "https://jyywiki.cn/OS/2026/"
        for p in cfg["problems"]:
            lab = {"m1-labyrinth": "M1", "m2-pstree": "M2", "m3-sperf": "M3", "m4-crepl": "M4",
                   "m5-mymalloc": "M5", "m8-fsrecov": "M8", "m9-libkvdb": "M9"}.get(pack)
            if lab:
                source = SOURCE_LAB.format(m=lab)
            elif pack == "concurrency":
                source = "https://jyywiki.cn/OS/2026/lect17.md"
            else:
                source = "https://jyywiki.cn/OS/2026/"
            tests = dict(p["tests"])
            public_cases, full_cases = [], []
            for c in tests.pop("cases"):
                if c.get("hidden"):
                    # 公开仓库里隐藏用例只留占位：input/output 全空、不带 args
                    public_cases.append({"input": "", "output": "", "hidden": True})
                else:
                    pub = {"input": c.get("stdin", ""), "output": ""}
                    if c.get("args"):
                        pub["args"] = c["args"]
                    public_cases.append(pub)
                full = {"input": c.get("stdin", ""), "output": "__FILL__"}
                if c.get("args"):
                    full["args"] = c["args"]
                if c.get("hidden"):
                    full["hidden"] = True
                full_cases.append(full)
            problems.append({
                "format": "hiana-problem@1",
                "id": p["id"],
                "title": p["title"],
                "titleEn": p["titleEn"],
                "kind": p["kind"],
                "languages": ["c"],
                "difficulty": p["diff"],
                "source": source,
                "license": LICENSE,
                "statement": (PACKS_DIR / pack / "statement.md").read_text(),
                "statementEn": (PACKS_DIR / pack / "statement-en.md").read_text(),
                "editable": p["editable"],
                "focus": p["focus"],
                "tests": {**tests, "cases": public_cases},
                "timeMs": p["timeMs"],
                "memoryMb": 256,
                "knowledge": p["knowledge"],
                "hints": p["hints"],
                "tags": p["tags"],
            })
            # 隐藏用例全文写入判题数据目录（.local/judge-data，不进公开仓库）
            flat = f"njuos__{pack}__{p['id']}"
            (JUDGE_DATA / f"{flat}.json").write_text(
                json.dumps({"id": flat, "tests": {**tests, "cases": full_cases}}, ensure_ascii=False, indent=1) + "\n"
            )
            n_problems += 1
        assignment = {
            "format": "hiana-assignment@1",
            "course": "njuos",
            "id": pack,
            "title": cfg["title"],
            "semester": "sp26",
            "language": "zh",
            "source": source,
            "license": LICENSE,
            "item": cfg["item"],
            "repoDir": f"minilab/{pack}",
            "intro": "",
            "problems": problems,
        }
        (dst / "assignment.json").write_text(json.dumps(assignment, ensure_ascii=False, indent=1) + "\n")
        print(f"[ok] {pack}: {len(problems)} 题，cases {sum(len(p['tests']['cases']) for p in problems)}")
    print(f"共 {len(PACKS)} 包 {n_problems} 题")


if __name__ == "__main__":
    build()
