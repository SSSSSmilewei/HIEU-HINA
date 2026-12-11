#!/usr/bin/env python3
"""生成 CMU 15-213 (CSAPP) 课程包 course.json。

数据来源（2026-12 整理）：
- 视频学期：CMU 15-213/15-513 Fall 2015（唯一全套公开录屏；B 站分集 1–26 来自
  BV1iW411d7hd，字幕由 EugeneLiu/translationCSAPP 制作，CC BY 4.0）。
- 官方讲义：F15 课程主页每讲幻灯片 PDF（cs.cmu.edu/afs/cs/academic/class/15213-f15/）。
- 实验讲义：csapp.cs.cmu.edu/3e/labs.html 的 self-study 发放（Data Lab、Bomb Lab、
  Attack Lab、Cache Lab、Shell Lab、Malloc Lab、Proxy Lab）。
- 讲义正文：站内 <id>.md / <id>.en.md 由海纳协会依据官方幻灯片与《深入理解计算机系统》
  （Computer Systems: A Programmer's Perspective，第 3 版）自编——没有现成可搬运的
  官方文字稿，属于 docs/learning.md 9.4 的「官方没有时自己编写」情形。
- 练手题：改编自 F15 前后学期公开期中/期末真题与实验讲义。

运行：python3 scripts/courses/csapp/build.py
"""
import json
import os

ROOT = os.path.join(os.path.dirname(__file__), "../../../content/courses/csapp")

BILI = "https://www.bilibili.com/video/BV1iW411d7hd"
YT_PLAYLIST = "https://www.youtube.com/playlist?list=PL22J-I2Pi-Gf0s1CGDVtt4vuvlyjLxfem"
SLIDES = "https://cs.cmu.edu/afs/cs/academic/class/15213-f15/www/lectures"
LABS3E = "https://csapp.cs.cmu.edu/3e"


def link(kind, label, url):
    return {"kind": kind, "label": label, "url": url}


def video(label, url):
    return {"kind": "video", "label": label, "url": url}


def q_text(qid, prompt, answer, explain, origin="official"):
    return {"id": qid, "type": "text", "prompt": prompt, "answer": answer, "explain": explain, "origin": origin}


def q_choice(qid, prompt, options, answer, explain, origin="official"):
    return {"id": qid, "type": "choice", "prompt": prompt, "options": options, "answer": answer, "explain": explain, "origin": origin}


# ---------------------------------------------------------------- 讲次定义
# (id, 标题, 课时, B站分集, 幻灯片文件, 教材阅读, 练手题)
LECTURES = [
    ("lec01", "第 1 讲：课程概览", 2, 1, "01-overview.pdf", "第 1 章（计算机系统漫游）", [
        q_text("amdahl", "改编自官方第 1 讲的 Amdahl 定律例题。\n\n程序中 80% 的耗时来自 A 部分、20% 来自 B 部分。把 A 部分加速 4 倍、B 不变，整个程序的加速比是多少？（填小数或分数，如 `2.5` 或 `5/2`）",
               ["2.5", "5/2"], "Amdahl 定律：S = 1 / ((1 - a) + a/k) = 1 / (0.2 + 0.8/4) = 1 / 0.4 = 2.5。加速 100% 的程序只能靠优化全部。"),
        q_text("levels", "官方第 1 讲把「程序从源码到指令在处理器上执行」拆成了若干层。按从高到低写出下面三个层次的名字：应用→【?】→指令集架构→微架构→电路。",
               ["isa", "指令集架构", "ISA"], "课程的核心线索：一个 hello.c 经过预处理器、编译器、汇编器、链接器变成可执行文件；指令集架构（Instruction Set Architecture）是编译器能看到的处理器抽象。"),
    ]),
    ("lec02", "第 2 讲：位、字节与整数（上）", 3, 2, "02-03-bits-ints.pdf", "第 2.1–2.2 节（信息存储、整数表示）", [
        q_text("hex2int", "改编自官方练习：一个 `int` 的十六进制表示是 `0x89ABCDEF`。写出它的十进制值（按 32 位补码解释，写负号或数字）。",
               ["-1985229329"], "0x89ABCDEF 最高位为 1，是负数。值 = 0x89ABCDEF - 0x100000000 = 2309737967 - 4294967296 = -1985229329。"),
        q_choice("byteorder", "改编自官方练习：小端机器上 `int x = 0x01234567` 从低地址到高地址的字节序列是什么？",
                 ["67 45 23 01", "01 23 45 67", "01 45 23 67", "67 23 45 01"], 0,
                 "小端：低位字节放低地址。0x01234567 的最低字节 0x67 在最前面。"),
        q_text("tmin", "32 位补码能表示的最小整数是多少？（写十进制）",
               ["-2147483648", "-2^31"], "TMin = -2^31 = -2147483648，没有对应的正数：-TMin 溢出仍为 TMin。"),
    ]),
    ("lec03", "第 3 讲：位、字节与整数（下）", 3, 3, "02-03-bits-ints.pdf", "第 2.2–2.3 节（整数表示、运算）", [
        q_text("usizeof", "改编自官方练习：`sizeof(unsigned) == sizeof(int) == 4`。`unsigned u = 4294967295u;`（即 2^32 - 1）。`u + 1` 的值是多少（十进制）？",
               ["0"], "无符号数加法模 2^32：(2^32 - 1) + 1 模 2^32 = 0。"),
        q_choice("expand", "官方例题：符号扩展 `short s = -1; int i = s;` 后 i 的十六进制是？",
                 ["0xffffffff", "0x0000ffff", "0x00000001", "0x8000ffff"], 0,
                 "补码的符号扩展是把最高位（符号位 1）复制到高位全部 16 位，得到 0xffffffff。"),
        q_text("mulneg", "改编自官方期中题：`int x = -1; unsigned u = 2147483648u;`（2^31）。`(unsigned)(int)u * (unsigned)x` 等于多少？写成十六进制 `0x??????` 形式。\n\n（提示：乘法都按 32 位回绕，先算再回绕。）",
               ["0x80000000"], "先把 u 转成 int = TMin = 0x80000000；再乘 -1（按 int 回绕）：0x80000000 * 0xffffffff = 0x80000000（模 2^32 回绕后）。"),
    ]),
    ("lec04", "第 4 讲：浮点数", 3, 4, "04-float.pdf", "第 2.4 节（浮点数）", [
        q_text("floatbits", "官方例题：单精度 `float` 的位模式是 `sign(1) exp(8) frac(23)`。写出十进制数 `-0.5` 的十六进制位模式（`0x????????`）。\n\n（提示：0.5 = 2^-1 = 规格化数，E = -1 + 127 = 126。）",
               ["0xbf000000"], "-0.5：s=1，M=1.0（frac=0），e = -1 + bias = 126 = 0x7E，位模式 = 1 01111110 00000000000000000000000 = 0xBF000000。"),
        q_choice("denorm", "官方练习：规格化数的最小值（exp=1, frac=0）是 2^-126。非规格化数（exp=0, frac=1）的值是多少？",
                 ["2^-126 × 2^-23 = 2^-149", "2^-126", "0", "2^-127"], 0,
                 "非规格化数 M = frac/2^23，E = 1 - bias = -126，最小值 2^-23 × 2^-126 = 2^-149，比规格化最小值更小——非规格化数实现到零的平滑过渡。"),
        q_text("nan", "`float f = 0.0f / 0.0f;` 得到 NaN。表达式 `f == f` 的值是 `0` 还是 `1`？",
               ["0"], "IEEE 规定 NaN 与任何数（包括自己）比较都为假，`f != f` 才是真的——很多数学库用它检测 NaN。"),
    ]),
    ("lec05", "第 5 讲：机器级编程 I：基础", 3, 5, "05-machine-basics.pdf", "第 3.1–3.4 节（历史、编码、算术、访问信息）", [
        q_text("attorder", "AT&T 汇编语法里 `movq %rax, %rbx` 是把哪个寄存器的值拷到哪个寄存器？用 `甲到乙` 的格式回答，例如 `rbx到rax`。",
               ["rax到rbx"], "AT&T 语法源操作数在前、目的在后（Intel 语法相反）：把 %rax 拷到 %rbx。"),
        q_choice("movsz", "官方练习：`movzbl %al, %eax` 做了什么？",
                 ["把 %al 零扩展成 32 位放进 %eax", "把 %al 符号扩展成 32 位", "把 %eax 低位字节拷到 %al", "把 %eax 截断成 1 字节"], 0,
                 "movzbl = move zero-extended byte to long：零扩展；对应的 movsbl 做符号扩展。C 里 `unsigned char` → `int` 的转换就编译成 movzbl。"),
        q_text("leaq", "`leaq (%rdi,%rsi,4), %rax` 等价于哪条 C 表达式？写成 `a ? b` 之类（用 x 表示 %rdi、i 表示 %rsi）。",
               ["x + 4*i", "x+4*i", "&x[4*i]"], "lea 计算「内存地址」但不访存：基址 x、变址 i、比例 4，地址 = x + 4i——常被编译器拿来当乘加运算用。"),
    ]),
    ("lec06", "第 6 讲：机器级编程 II：控制", 3, 6, "06-machine-control.pdf", "第 3.5–3.6 节（算术逻辑、控制）", [
        q_text("cmpq", "`cmpq %rax, %rbx` 计算的是 `rbx - rax` 还是 `rax - rbx`？回答前者填 `rbx-rax`，后者填 `rax-rbx`。",
               ["rbx-rax"], "与 mov 一样源在前：cmpq %rax, %rbx 等价于算 rbx - rax 并设置条件码。紧跟着的 je/jne 等据此跳转。"),
        q_choice("setcc", "`sete %al` 把什么值放进 %al？",
                 ["相等（ZF=1）时为 1，否则为 0", "总是 1", "无符号小于时为 1", "有符号小于等于时为 1"], 0,
                 "sete 读 ZF 标志：前一条 cmp 结果相等就写 1。"),
        q_text("switchjump", "官方幻灯片：switch 的跳转表为什么比一长串 if-else 快？答案两个字以内：说它把「逐个比较」换成了什么操作？",
               ["跳转表", "数组访问", "查表", "间接跳转"], "switch 按情况值直接索引跳转表（间接跳转），O(1)；一串 if-else 是 O(n)。"),
    ]),
    ("lec07", "第 7 讲：机器级编程 III：过程", 3, 7, "07-machine-procedures.pdf", "第 3.7 节（过程）", [
        q_choice("callee", "x86-64 System V 调用约定里，哪些是 callee-saved 寄存器（被调方必须保存）？",
                 ["%rbx、%rbp、%r12–%r15", "%rax、%rdi、%rsi、%rdx", "全部寄存器", "只有 %rsp"], 0,
                 "caller-saved：%rax %rdi %rsi %rdx %rcx %r8 %r9；callee-saved：%rbx %rbp %r12–%r15。函数想用 callee-saved 寄存器必须先压栈保存。"),
        q_text("stack16", "官方幻灯片：进入函数时 `%rsp` 保持 16 字节对齐。为什么？",
               ["为了 SSE 指令 16 字节访存的要求", "sse", "SSE 指令要求 16 字节对齐"], "x86-64 ABI 要求 rsp+8 在 call 后 16 字节对齐，否则 movaps 等 SSE 对齐访存指令会触发通用保护异常。"),
        q_text("retaddr", "call 指令把什么压进栈？（四个字）",
               ["返回地址"], "call 压入返回地址再跳转；ret 从栈顶弹出返回地址跳回去——这正是缓冲区溢出攻击篡改的槽位。"),
    ]),
    ("lec08", "第 8 讲：机器级编程 IV：数据", 3, 8, "08-machine-data.pdf", "第 3.8–3.9 节（数组、异质结构）", [
        q_text("align", "官方练习：`struct { char c; int i; char d; };` 在 x86-64 上 `sizeof` 是多少？",
               ["12"], "c 占 1 字节，i 要求 4 字节对齐补 3，d 占 1 字节，结构体按最大成员（int，4）取整到 4 的倍数：1+3+4+1+3 = 12。"),
        q_choice("union", "`union U { double d; char c[8]; };`，先写 `u.c[0] = 1`，再读 `u.d`。哪个说法对？",
                 ["u.d 的值按 IEEE 754 位模式解释那 8 个字节，是一个极小的非规格化数", "u.d 是 1.0", "u.d 是 0", "行为未定义"], 0,
                 "共用体所有成员从偏移 0 共享存储；字节 0x01... 解释为 double 是 2^-1074 量级的非规格化数。"),
        q_text("rowmajor", "C 二维数组 `int a[4][5]` 中 `a[i][j]` 的地址公式（用 `a`、`i`、`j` 写）是？",
               ["a + 20*i + 4*j"], "按行存储：每行 5 个 int = 20 字节，`a[i][j]` 在 `a + 20i + 4j`。"),
    ]),
    ("lec09", "第 9 讲：机器级编程 V：高级主题与缓冲区溢出", 3, 9, "09-machine-advanced.pdf", "第 3.10–3.12 节（指针、越界、缓冲区溢出）", [
        q_choice("gets", "`gets(buf)` 被官方幻灯片列为最危险的函数。它的根本问题是？",
                 ["不检查缓冲区长度，读入超长输入时越过缓冲区覆盖栈上的返回地址", "运行太慢", "不处理 EOF", "只能读数字"], 0,
                 "没有边界检查——超长输入直接改写栈帧（返回地址、保存的寄存器），程序控制流被劫持。现代代码用 fgets 传长度。"),
        q_text("stackrand", "官方对抗缓冲区溢出的三板斧是：栈随机化、限制可执行内存区、以及哪个编译器机制？（两个字）",
               ["金丝雀", "stack canary", "canary"], "栈保护：进入函数前放一个金丝雀值，返回前检查被改没改；破解率与随机化配合显著提高攻击成本。"),
        q_text("rop", "栈不可执行（NX）之后，攻击改用什么手段让程序执行想要的操作？（英文缩写 3 个字母）",
               ["ROP", "rop"], "面向返回编程：不注入代码，而是改写返回地址串联已有指令片段（gadget）。"),
    ]),
    ("lec10", "第 10 讲：程序优化", 2, 10, "10-optimization.pdf", "第 5 章（优化程序性能）", [
        q_text("hoist", "官方例题：把「循环内每次重算数组长度 length」提升（code motion）到循环外。什么情况下这会改变程序语义？两个字，指同一块内存多个名字。",
               ["别名", "aliasing", "别名 aliasing"], "若循环体可能修改 length 所在内存（别名），提升就读到过期值——编译器不敢动，需要程序员显式改写或用 restrict。"),
        q_choice("o1effect", "官方演示：对字符串统计长度循环，开 -O1 从 570 秒级大幅加速主要因为？",
                 ["消除了每轮迭代的函数调用开销（如 strlen）等明显冗余", "换成了 SSE 指令", "多线程并行", "减少了内存占用"], 0,
                 "-O1 挡掉最容易的优化；更高的 -O2/-O3 做指令级并行、循环展开，收益取决于数据依赖。"),
        q_text("cpe", "性能课上用「每元素周期数 CPE」衡量循环。for 循环每次处理 1 个元素耗时 2 个时钟周期（CPE=2），加上固定开销 30 周期，处理 n=100 个元素要多少周期？",
               ["230"], "30 + 2×100 = 230。"),
    ]),
    ("lec11", "第 11 讲：存储器层次结构", 2, 11, "11-memory-hierarchy.pdf", "第 6.1–6.3 节（存储技术、局部性）", [
        q_choice("locality", "官方练习：哪个数组遍历的空间局部性最好？",
                 ["按行连续读 `a[i][j]`（j 是内层）", "按列跳着读 a[i][j]（i 是内层）", "随机访问", "每次访问相差 4096 字节"], 0,
                 "按行遍历顺序访问连续内存，缓存行 64 字节装下 16 个 int，命中率最高。"),
        q_text("block", "缓存与主存之间以什么单位传输？（中文名，两个字）",
               ["缓存行", "cache line", "块"], "缓存行（本课 64 字节）：读 1 个字节也会把整行带进缓存，附近字节顺带受益。"),
        q_text("price-gap", "按书上的存储技术金字塔：越靠近 CPU 的层越快越小越贵。最外层（机械硬盘时代）与 DRAM 的差价是几个数量级？填数字。",
               ["3"], "图上磁盘比 DRAM 便宜约 1000 倍（3 个数量级），慢 1000 万倍——每层都在做容量/速度/价格的权衡。"),
    ]),
    ("lec12", "第 12 讲：高速缓存", 3, 12, "12-cache-memories.pdf", "第 6.2–6.5 节、9.5 节（缓存、地址翻译时的缓存）", [
        q_text("cacheaddr", "32 位地址、s=2、E=1、b=4 的直接映射缓存：标记（tag）、组索引、块偏移各占几位？按顺序写三个数，空格分隔，如 `20 2 10`。",
               ["26 2 4"], "b=4 → 偏移 4 位；s=2 → 组索引 2 位；tag = 32 - 2 - 4 = 26 位。"),
        q_text("conflict", "官方经典例：两个热点变量恰好映射到同一组、交替访问，每次都把对方踢掉（直接映射），命中率骤降。这个现象叫什么？（四个字）",
               ["冲突缺失", "冲突不命中"], "冲突缺失（conflict miss）——增大相联度（E>1）或调整数据布局都能缓解。Cache Lab 的转置分块练习就在治这个。"),
        q_text("writepolicy", "写命中时两种策略：写穿透同时写下一层、写回攒着等逐出时写。写回需要配合缓存行里的哪个位？（两个字）",
               ["脏位", "dirty", "脏标记"], "脏位记下「改过没写下去」，逐出时只把脏行写回，省带宽。"),
    ]),
    ("lec13", "第 13 讲：链接", 2, 13, "13-linking.pdf", "第 7.1–7.6 节（链接、目标文件、符号、重定位）", [
        q_choice("strongweak", "两个 .c 文件都定义了 `int x = 1;`（初始化，强符号）会怎样？",
                 ["链接报错：multiple definition", "任取一个，不报错", "运行时随机选", "第二个文件里的 x 变成 0"], 0,
                 "强符号重复定义链接期报错；未初始化（弱符号）重复定义可以，链接器选强符号或取第一个。"),
        q_text("staticlib", "命令行静态库解析规则：lib 在链接命令中何时才被扫描去解未定义引用？写出符号解析的方向（从库里抽模块的时机）——库里模块被抽出的条件是？一句话。",
               ["当前还有未定义符号且库里有模块能定义它", "扫描到该库时还有未定义引用"], "按命令行从左到右；库只有在「此刻恰好有它能满足的未定义符号」时才被抽入——所以引用者要写在被引用库的左边。"),
        q_text("reloc", "重定位分两步：合并同类节之后，先算什么，再改什么？（用两个词回答）",
               ["符号解析 重定位", "符号定义 重定位", "symbol resolution relocation"], "第一步符号解析（每个引用绑定唯一定义），第二步重定位（合并节、分配地址、改指令里的地址）。"),
    ]),
    ("lec14", "第 14 讲：异常控制流：异常与进程", 3, 14, "14-ecf-procs.pdf", "第 8.1–8.4 节（异常、进程、进程控制）", [
        q_text("forkn", "官方期中原题改编：`fork()` 一次，父子各打印一次 `x`，一共打印几次？（程序本身先打印一次不算）",
               ["2"], "fork 一次得两个进程，各执行一次打印。"),
        q_text("forkret", "`fork()` 在父进程里的返回值是什么？（用孩子来描述）",
               ["子进程的 PID", "子进程pid", "子进程的 PID（0 在子进程里）"], "父进程收子进程 PID（>0），子进程里返回 0——一次调用两种返回值是唯一的区分手段。"),
        q_choice("exec", "`execve(\"/bin/ls\", argv, envp)` 成功后？",
                 ["当前进程的代码段被 ls 替换，PID 不变，没有新进程", "新建一个进程跑 ls", "复制出一个进程跑 ls", "什么都不发生"], 0,
                 "execve 替换当前进程映像，PID 不变——与 fork 搭配才是「新程序」。"),
    ]),
    ("lec15", "第 15 讲：异常控制流：信号与非本地跳转", 3, 15, "15-ecf-signals.pdf", "第 8.5–8.7 节（信号、非本地跳转）", [
        q_text("sigchld", "父进程收到 `SIGCHLD` 说明什么？（六个字以内）",
               ["子进程终止了", "子进程退出", "有子进程终止"], "子进程终止/停止时内核向父进程发 SIGCHLD；处理函数里用 waitpid 收尸，避免僵尸进程长期占表。"),
        q_choice("handlerasync", "信号处理函数里最不该做的事是？",
                 ["调用 printf 这类非异步信号安全的函数", "保存 errno", "用 write 输出", "给全局变量置标志"], 0,
                 "处理函数随时可能打断主程序同在用的 stdio 缓冲区——只该用 write、置 sig_atomic_t 标志等安全操作。"),
        q_text("blocksig", "官方 shlab 的经典坑：父进程在 fork 之后、waitpid 之前收到 SIGCHLD，waitpid 就可能扑空。教科书解法：fork 之前先用哪个调用把 SIGCHLD 挡住，再在 waitpid 前恢复？",
               ["sigprocmask"], "先 sigprocmask 阻塞 SIGCHLD，fork，加子进程进表，解除阻塞再 waitpid——避免竞态。"),
    ]),
    ("lec16", "第 16 讲：系统级 I/O", 2, 16, "16-io.pdf", "第 10 章（系统级 I/O）", [
        q_text("shortcount", "`read()` 为什么可能比请求的字节数少？（五个字以内）",
               ["短计数", "short count", "缓冲区不足"], "遇到 EOF、信号中断或缓冲区数据不足都会短读——健壮的循环必须按实际读到的字节数处理（Rio 包就是这么包的）。"),
        q_choice("stdiobuffer", "`stdout` 接到磁盘文件（全缓冲）和接到终端（行缓冲/不缓冲）的区别最典型地表现为？",
                 ["printf 的内容不一定立刻出现在文件里，直到缓冲满或 fflush", "printf 永远立刻写文件", "两者无区别", "文件描述符不同"], 0,
                 "fork 前没 fflush 导致输出重复的坑就来自这层 stdio 缓冲——理解它才理解调试时的怪现象。"),
        q_text("fdnum", "进程打开的第一个文件描述符编号通常是几？",
               ["3"], "0/1/2 被 stdin/stdout/stderr 占用，新开的从 3 开始。"),
    ]),
    ("lec17", "第 17 讲：虚拟内存：概念", 2, 17, "17-vm-concepts.pdf", "第 9.1–9.3 节（地址空间、VM 作为工具/缓存）", [
        q_text("vmtasks", "官方总结虚拟内存三作用：把内存当磁盘缓存、每个进程独立地址空间，以及保护——第三点靠页表项里的哪一位来隔离进程？",
               ["有效位", "valid", "权限位", "保护位"], "页表项带有效位（还有读/写/执行权限位），未映射或越权的访问触发缺页异常，由内核裁决——隔离由此而来。"),
        q_choice("pagefault", "缺页异常发生时？",
                 ["页不在物理内存：内核查页表，从磁盘把页调入（或终止进程）", "硬件自动丢弃该数据", "缓存行失效", "程序必然崩溃"], 0,
                 "缺页是 VM「缓存不命中」的正常机制，内核按需调页——对上层程序透明（除非真非法）。"),
        q_text("sramvm", "按第 9.3 节的分层：DRAM 缓存磁盘（页粒度），那 VM 里负责缓存页表的「页表缓存」在芯片内、用 SRAM 做的部件叫什么？（3 个字母）",
               ["TLB"], "TLB 缓存页表项，免去每次访存都查多级页表；TLB 命中是性能关键。"),
    ]),
    ("lec18", "第 18 讲：虚拟内存：机制", 3, 18, "18-vm-systems.pdf", "第 9.4–9.8 节（地址翻译、案例）", [
        q_text("vpnbits", "官方练习：64 位 x86-64 实际用 48 位虚拟地址、页 4 KB。VPN（虚页号）占多少位？",
               ["36"], "页内偏移 12 位，VPN = 48 - 12 = 36 位，分成 4 级 × 9 位页表索引。"),
        q_text("multiwhy", "多级页表为什么省内存？（一句话：单级页表的问题是什么）",
               ["单级页表必须给每个虚页都留表项，未用区域也占空间", "单级要为全部虚页预留表项"], "稀疏地址空间下大多 VPN 没用过；多级页表只给用到的区域建下层表，未用分支整个不建。"),
        q_text("tlbwalk", "TLB 不命中时的代价：4 级页表的一次地址翻译最坏要访存几次？",
               ["4"], "逐级查页表 4 次访存才拿到物理页号——所以 TLB 命中率至关重要（课件说 99%+）。"),
    ]),
    ("lec19", "第 19 讲：动态内存分配：基本概念", 3, 19, "19-malloc-basic.pdf", "第 9.9 节（动态内存分配）", [
        q_text("alignment", "官方要求 malloc 返回 16 字节对齐（本站实验按 8 字节判题）。为什么必须对齐？",
               ["为了原子地访问对齐字长数据、SSE 对齐访存要求", "硬件只支持对齐访问"], "对齐访问单指令完成；不对齐访问异常或变慢，某些指令（movaps）干脆要求对齐。"),
        q_text("boundary", "隐式空闲链表靠「边界标记」合并相邻空闲块。边界标记是什么？",
               ["头部之外的脚部：块尾再存一份大小", "脚部", "尾部再存大小信息"], "每块末尾再放一份 size（footer），向前合并时能 O(1) 读到前一块大小，不用从头遍历。"),
        q_text("minblock", "本课实现的分配器最小块是 4 个字（头+体+尾+双字对齐）。为什么不允许任意小块？",
               ["放不下头部和脚部，或凑不满对齐", "头部脚部要占字"], "块越小、每块的管理开销占比越大：4 字最小块保证头尾都在且对齐。"),
    ]),
    ("lec20", "第 20 讲：动态内存分配：进阶策略", 3, 20, "20-malloc-advanced.pdf", "第 9.9–9.11 节（策略、显式空闲链表、垃圾回收）", [
        q_choice("fitpolicy", "首次适应（first fit）相对最佳适应（best fit）的取舍是？",
                 ["找得快，可能把大块切碎留下碎片", "从不产生碎片", "总是找最大块", "必须排序全部空闲块"], 0,
                 "first fit 顺序找第一个能放下的，快但吃掉大块开头；best fit 慢但碎片小——分配器的经典权衡。"),
        q_text("seglist", "显式空闲链表把空闲块按大小分桶（segregated free list）。相比隐式链表，找块的复杂度从「正比于堆内所有块」降到了什么？",
               ["正比于对应桶的长度", "正比于该桶长度"], "每次只扫目标桶；空闲块内部嵌 prev/next 指针成双向链表（块内免费空间）。"),
        q_text("explicit", "显式空闲链表里，空闲块的有效载荷里放什么？（四个字）",
               ["前后指针", "prev next", "前后指针 prev next"], "空闲不吃有效载荷——把指针嵌进块体，已分配块再复用这段空间。"),
    ]),
    ("lec21", "第 21 讲：网络编程 I", 3, 21, "21-netprog1.pdf", "第 11.1–11.4 节（客户端-服务器模型、套接字）", [
        q_text("hostorder", "`htons()` 把什么转成什么？两个词，箭头连接。",
               ["主机字节序到网络字节序", "host到network", "主机序到网络序"], "网络字节序是大端；主机可能是小端——端口和地址字段必须转换，历史教训来自编码差异。"),
        q_choice("connectrole", "TCP 三次握手由谁发起？",
                 ["客户端 connect()", "服务器 accept()", "双方同时", "操作系统随机"], 0,
                 "客户端 connect 发起 SYN；服务器 listen 后 accept 取出已完成的连接。"),
        q_text("dns", "把主机名翻译成 IP 地址（DNS 查询）在程序里调哪个函数？",
               ["getaddrinfo", "gethostbyname"], "现代接口 getaddrinfo 同时替代 gethostbyname/gethostbyaddr，且支持 IPv6。"),
    ]),
    ("lec22", "第 22 讲：网络编程 II", 3, 22, "22-netprog2.pdf", "第 11.5–11.6 节（Web 服务器、综合）", [
        q_text("selectwhy", "单进程 echo 服务器要同时服务多个客户端，I/O 多路复用靠哪个系统调用等一组描述符就绪？",
               ["select"], "select（或 poll/epoll）阻塞到任一 fd 可读/写，一个进程伺候所有连接。"),
        q_text("serverloop", "官方 Tiny 服务器：浏览器请求一个文件，服务器按「读请求行→读请求头→（若 POST）读实体→发响应」处理。哪个环节最容易被初学者忽略导致挂死？（两个字，指不读完就处理）",
               ["请求头", "读头"], "必须把请求头读到空行为止——头没读完就响应，客户端会等，服务器也乱。"),
        q_choice("proxy", "代理服务器（Proxy Lab）对客户端扮演什么角色？",
                 ["服务器；对真实服务器又扮演客户端", "只是转发字节不解析", "只做缓存", "只在 DNS 层工作"], 0,
                 "代理两头各演一边：收请求（server 面）、再向原站发请求（client 面）——端口与 URL 解析是实验的主要坑。"),
    ]),
    ("lec23", "第 23 讲：并发编程", 3, 23, "23-concprog.pdf", "第 12.1–12.3 节（并发、线程、共享变量）", [
        q_text("threadsprocesses", "官方对比：线程相对进程的最大优势（两个词，指同一地址空间的什么东西共享）？",
               ["共享内存", "共享地址空间", "共享数据"], "同进程的线程共享代码、堆、全局变量——切换不用换页表，通信免 IPC；代价是并发 bug。"),
        q_text("racecounter", "官方经典例：两个线程各对全局 `cnt++` 一万次，结果可能少于两万。`cnt++` 需要几步？（读/改/写——写数字）",
               ["3"], "load、inc、store 三步指令序列可交错执行——一次交错就丢一次更新。"),
        q_choice("threadmodel", "三种构建并发服务器的方式（进程、线程、I/O 多路复用）里，线程方式的固有风险是？",
                 ["共享数据竞态，需要同步", "不能共享状态", "每连接一个 fd 太多", "不能利用多核"], 0,
                 "进程隔离但 IPC 贵；事件驱动省资源但代码怪；线程便宜共享但要锁。"),
    ]),
    ("lec24", "第 24 讲：同步：基础", 3, 24, "24-sync-basic.pdf", "第 12.4–12.5 节（信号量、互斥）", [
        q_text("semaphore", "信号量的两个原子操作（P 和 V）分别做什么？用中文两个词回答。",
               ["等待/占用 释放/发信号", "P 等待 V 释放", "减一/加一"], "P（proberen）：拿不到就睡；V（verhogen）：释放资源并唤醒等待者——经典生产者-消费者靠它。"),
        q_text("mutexcount", "用二元信号量做互斥锁保护 `cnt++`：临界区进 P 出 V。两个线程各一万次后 cnt 一定等于多少？",
               ["20000"], "P/V 保证任一时刻只有一个线程在临界区里，交错消失，结果确定。"),
        q_text("prodcond", "经典生产者-消费者：缓冲区大小 n。需要几个信号量？（三个的写「3」并说明用途；只答数字）",
               ["3"], "互斥锁 1 个 + 空槽 1 个（初始 n）+ 条目 1 个（初始 0）。"),
    ]),
    ("lec25", "第 25 讲：同步：进阶", 3, 25, "25-sync-advanced.pdf", "第 12.5–12.6 节（互斥锁、生产者消费者变体、读写锁、并行）", [
        q_text("readerswriters", "读者-写者问题：读可以并行、写要独占。写者可能被源源不断的读者饿死，教科书用哪个原则的排队缓解？（三个词）",
               ["先来先服务", "FCFS", "按到达顺序服务", "排队"], "读者到队尾排队（写者在等时新读者不许插队），避免写者饥饿。"),
        q_text("deadlock", "死锁四条件：互斥、占有并等待、不可抢占、还有什么？（四个字）",
               ["循环等待", "环路等待"], "破除其一即可避免——最实用的是给锁编号并按固定顺序加锁。"),
        q_text("barrier", "并行 sum 例题用「桶 + 主线程合并」而不是一把全局锁，主要为了什么？（两个字，指减少锁上的串行）",
               ["争用", "竞争", "contention"], "本地桶各自累加，最后合并——锁的争用是并行扩展性的头号杀手。"),
    ]),
    ("lec26", "第 26 讲：线程级并行（选学）", 2, 26, "26-parallelism.pdf", "第 12.7 节（并发、通信与 Amdahl 定律）", [
        q_text("tlp4x", "四核（4 硬件线程）跑完全并行的任务，理想加速比是多少？（数字）",
               ["4"], "理想情况核数几倍就快几倍——但内存带宽、缓存一致性会先到天花板。"),
        q_text("amdahl2", "串行占比 10% 的程序在无限核上的加速比上限是多少？（数字）",
               ["10"], "S ≤ 1/0.1 = 10：Amdahl 定律说明串行部分永远封顶。"),
        q_choice("false-sharing", "两个线程频繁写各自变量，但这两个变量落在同一缓存行，性能骤降。这叫？",
                 ["伪共享（false sharing）", "死锁", "竞态", "活锁"], 0,
                 "缓存一致性协议以行为单位，互相把对方的行打失效——按 64 字节对齐隔离热点变量即可治。"),
    ]),
]

# ---------------------------------------------------------------- 实验定义
# (id, kind, 标题, 课时, 页面标题, 额外 links, 练手题)
LABS = {
    "datalab": ("lab", "实验：Data Lab 位运算谜题（站内判题）", 6, "实验说明：站内怎么做 Data Lab", [
        link("labs", "官方讲义：Data Lab（PDF）", LABS3E + "/datalab.pdf"),
        link("assignments", "官方自学发放（handout.tar）", LABS3E + "/datalab-handout.tar"),
    ], [
        q_text("dl-xor-hint", "官方谜题 `bitXor`（x^y，只能用 ~ 和 &）。德摩根律展开：x^y = (x|y) & ~(x&y)，而 x|y 又等于什么？写出只用 ~ 和 & 的形式。",
               ["~(~x & ~y)"], "x|y = ~(~x & ~y)，所以 x^y = ~(~x & ~y) & ~(x & y)。"),
    ]),
    "bomb-lab": ("lab", "实验：Bomb Lab 二进制拆弹（站内指南 + 本地实验）", 8, "拆弹指南：从反汇编到六个关卡", [
        link("labs", "官方讲义：Bomb Lab（PDF）", LABS3E + "/bomblab.pdf"),
        link("assignments", "官方自学炸弹 bomb.tar（每人生成一颗不同炸弹）", LABS3E + "/bomb.tar"),
    ], [
        q_text("bomb-tools", "拆弹首选工具按课上的用法顺序是哪三个？（反汇编、反编译、跟踪，英文命令名，逗号分隔）",
               ["objdump, gdb", "objdump gdb"], "objdump -d 看全貌、gdb 断点单步看运行时（关 jump_ 之前把答案存进 answer 文件），不猜。"),
        q_choice("bomb-phase1", "第一关 `phase_1` 里 `strings_not_equal` 意味着？",
                 ["输入要等于一个藏在程序里的字符串", "输入是数字", "要输入 6 个数", "是递归序列"], 0,
                 "strings_not_equal 的第一个参数来自 `mov $0x... , %esi`——立即数就是密码串地址，`strings_not_equal` 打印后用 x/s 查看。"),
    ]),
    "attack-lab": ("lab", "实验：Attack Lab 缓冲区溢出攻击（站内指南 + 本地实验）", 8, "攻击指南：RTARGET、栈限制与 ROP", [
        link("labs", "官方讲义：Attack Lab（PDF）", LABS3E + "/attacklab.pdf"),
        link("assignments", "官方 Attack Lab 发放说明", LABS3E + "/attacklab-release.html"),
    ], [
        q_text("attack-rpg", "开栈不可执行（NX）后，第二阶段攻击靠拼接 gadget 地址。注入不了代码时用什么把已有指令串起来？（英文缩写）",
               ["ROP", "rop"], "ROP 链：每段 gadget 以 ret 结尾，栈上依次放地址让 ret 一节节接力——攻击指南里有完整推导。"),
    ]),
    "cachelab": ("lab", "实验：Cache Lab（站内判题）", 8, "实验说明：模拟器与分块转置", [
        link("labs", "官方讲义：Cache Lab（PDF）", LABS3E + "/cachelab.pdf"),
        link("assignments", "官方自学发放（handout.tar）", LABS3E + "/cachelab-handout.tar"),
    ], [
        q_text("cl-lru", "csim 要统计 hits/misses/evictions。组相联 E>1 时哪个替换策略要在你模拟器里实现？",
               ["LRU", "lru", "最近最少使用"], "按官方 csim-ref 的语义：同组内踢最久未用的一行（站内判题与官方一致）。"),
        q_text("cl-why", "61×67 转置官方阈值为 2000 miss 以内（站内同）。它比 32×32 难在哪？",
               ["不是缓存参数整数倍，碎块边缘处理不当就爆"], "61×67 时同一行跨两个缓存行/组，对角块和边缘块要特判；分块大小选 16/17/23 这类不冲突的组合。"),
    ]),
    "link-lab": ("lab", "实验：迷你 readelf（站内判题）", 4, "实验说明：亲手解析 ELF", [
        link("labs", "官方讲义：Linking（F15 幻灯片）", SLIDES + "/13-linking.pdf"),
    ], [
        q_text("ll-shstrtab", "节表里每节的 name 不是内联字符串，而是什么？",
               [".shstrtab 中的偏移"], "节名集中在 .shstrtab 节；sh_name 是它的偏移——实验里你自己实现这条索引逻辑。"),
    ]),
    "shell-lab": ("lab", "实验：迷你 Shell mysh（站内判题）", 6, "实验说明：进程、管道与信号", [
        link("labs", "官方讲义：Shell Lab（PDF）", LABS3E + "/shlab.pdf"),
        link("assignments", "官方自学发放（handout.tar）", LABS3E + "/shlab-handout.tar"),
    ], [
        q_text("sl-zombie", "子进程退出后父进程一直不 wait，子进程成为什么？（两个字）",
               ["僵尸", "zombie"], "僵尸进程占着进程表项直到被收尸；父进程退出后由 init 收养并回收。"),
    ]),
    "malloc-lab": ("lab", "实验：隐式空闲链表分配器（站内判题）", 8, "实验说明：mm_malloc 与 mm_free", [
        link("labs", "官方讲义：Malloc Lab（PDF）", LABS3E + "/malloclab.pdf"),
        link("assignments", "官方自学发放（handout.tar）", LABS3E + "/malloclab-handout.tar"),
    ], [
        q_text("ml-coalesce", "mm_free 里合并相邻空闲块有四种情形：前后都占、前占后空、前空后占，还有一种是什么？",
               ["前后都空"], "前后都空时把三块并成一块，共改两个头部两个脚部——边界标记让每步 O(1)。"),
    ]),
    "proxy-lab": ("lab", "实验：Proxy Lab 并发代理（选做，本地实验）", 8, "指南：并发 Web 代理", [
        link("labs", "官方讲义：Proxy Lab（PDF）", LABS3E + "/proxylab.pdf"),
        link("assignments", "官方自学发放（handout.tar）", LABS3E + "/proxylab-handout.tar"),
    ], []),
    "concurrency-lab": ("lab", "实验：多线程银行与生产者-消费者（站内判题）", 5, "实验说明：互斥锁与条件变量", [], [
        q_text("cc-lostupdate", "两个线程各向同一账户转 1 元，余额少加了一笔。这类 bug 的名字？（三个字）",
               ["竞态", "竞争条件", "race", "竞态条件"], "read-modify-write 不是原子的，交错即丢失更新——用互斥锁把关键步串起来。"),
    ]),
}

# ---------------------------------------------------------------- 模块组装
def lecture_item(spec):
    lid, title, periods, part, slide, reading, practice = spec
    return {
        "id": lid,
        "kind": "lecture",
        "title": title,
        "periods": periods,
        "pages": [{"id": lid, "title": "讲义"}],
        "videos": [
            video("哔哩哔哩：中英字幕（Fall 2015，字幕 CC BY 4.0）", f"{BILI}?p={part}"),
            video("YouTube：中英字幕（同学期录像）", YT_PLAYLIST),
        ],
        "links": [
            link("slides", "官方幻灯片（Fall 2015，英文 PDF）", f"{SLIDES}/{slide}"),
            link("textbook", f"教材《深入理解计算机系统（第 3 版）》{reading}", "http://csapp.cs.cmu.edu/3e/home.html"),
        ],
        "practice": practice,
    }


def lab_item(lid, spec, index):
    kind, title, periods, page_title, extra_links, practice = spec
    links = list(extra_links) + [
        link("website", "CS:APP 自学实验室总页（csapp.cs.cmu.edu/3e/labs.html）", LABS3E + "/labs.html"),
    ]
    return {
        "id": lid,
        "kind": kind,
        "title": title,
        "periods": periods,
        "pages": [{"id": lid, "title": page_title}],
        "videos": [],
        "links": links,
        "practice": practice,
    }


MODULES = [
    {"id": "start", "title": "开始之前", "items": [
        {
            "id": "guide",
            "kind": "reading",
            "title": "学习指南：这门课怎么学",
            "periods": 1,
            "pages": [{"id": "guide", "title": "学习指南"}],
            "videos": [],
            "links": [
                link("website", "CMU 15-213 官网（最新学期讲义与实验）", "https://cs.cmu.edu/~213/"),
                link("website", "Fall 2015 官方课程主页（视频对应学期）", "https://www.cs.cmu.edu/afs/cs/academic/class/15213-f15/www/index.html"),
                link("video", "B 站全套视频（26 集，字幕 CC BY 4.0）", BILI),
                link("textbook", "教材《深入理解计算机系统（第 3 版）》官方主页", "http://csapp.cs.cmu.edu/3e/home.html"),
            ],
            "practice": [],
        },
    ]},
    {"id": "unit-data", "title": "第 1 单元：课程概览与数据表示", "items": [
        lecture_item(LECTURES[0]),
        lecture_item(LECTURES[1]),
        lecture_item(LECTURES[2]),
        lecture_item(LECTURES[3]),
        lab_item("datalab", LABS["datalab"], 0),
    ]},
    {"id": "unit-machine", "title": "第 2 单元：机器级编程", "items": [
        lecture_item(LECTURES[4]),
        lecture_item(LECTURES[5]),
        lecture_item(LECTURES[6]),
        lecture_item(LECTURES[7]),
        lecture_item(LECTURES[8]),
        lab_item("bomb-lab", LABS["bomb-lab"], 0),
        lab_item("attack-lab", LABS["attack-lab"], 0),
    ]},
    {"id": "unit-memory", "title": "第 3 单元：程序优化与存储器层次", "items": [
        lecture_item(LECTURES[9]),
        lecture_item(LECTURES[10]),
        lecture_item(LECTURES[11]),
        lab_item("cachelab", LABS["cachelab"], 0),
    ]},
    {"id": "unit-linking", "title": "第 4 单元：链接", "items": [
        lecture_item(LECTURES[12]),
        lab_item("link-lab", LABS["link-lab"], 0),
    ]},
    {"id": "unit-ecf", "title": "第 5 单元：异常控制流", "items": [
        lecture_item(LECTURES[13]),
        lecture_item(LECTURES[14]),
        lab_item("shell-lab", LABS["shell-lab"], 0),
    ]},
    {"id": "unit-io", "title": "第 6 单元：系统级 I/O", "items": [
        lecture_item(LECTURES[15]),
    ]},
    {"id": "unit-vm", "title": "第 7 单元：虚拟内存", "items": [
        lecture_item(LECTURES[16]),
        lecture_item(LECTURES[17]),
    ]},
    {"id": "unit-malloc", "title": "第 8 单元：动态内存分配", "items": [
        lecture_item(LECTURES[18]),
        lecture_item(LECTURES[19]),
        lab_item("malloc-lab", LABS["malloc-lab"], 0),
    ]},
    {"id": "unit-net", "title": "第 9 单元：网络编程", "items": [
        lecture_item(LECTURES[20]),
        lecture_item(LECTURES[21]),
        lab_item("proxy-lab", LABS["proxy-lab"], 0),
    ]},
    {"id": "unit-conc", "title": "第 10 单元：并发编程", "items": [
        lecture_item(LECTURES[22]),
        lecture_item(LECTURES[23]),
        lecture_item(LECTURES[24]),
        lab_item("concurrency-lab", LABS["concurrency-lab"], 0),
        lecture_item(LECTURES[25]),
    ]},
    {"id": "assessment", "title": "考核", "items": [
        {
            "id": "exam-final",
            "kind": "exam",
            "title": "期末测验（改编自 CMU 15-213 往年真题）",
            "periods": 3,
            "pages": [{"id": "exam-final", "title": "考核说明"}],
            "videos": [],
            "links": [
                link("exams", "CMU 15-213 官网往年试题（最新学期）", "https://cs.cmu.edu/~213/exams.html"),
            ],
            "practice": [],
        },
    ]},
]

COURSE = {
    "format": "hiana-course@1",
    "slug": "csapp",
    "title": "CMU 15-213：深入理解计算机系统（CSAPP）",
    "titleEn": "Computer Systems: A Programmer's Perspective (CMU 15-213/18-213)",
    "category": "计算机系统基础",
    "provider": "Carnegie Mellon University（卡内基梅隆大学）",
    "instructors": ["Randal E. Bryant", "David R. O'Hallaron"],
    "language": "C、x86-64 汇编",
    "prerequisites": "C 语言（指针、结构体、位运算），建议先修 CS61A 或 CS61B 一类的基础课",
    "difficulty": 5,
    "hours": "约 180 小时",
    "mapBiome": "night",
    "summary": "CMU 镇系神课：从比特与整数的表示出发，一路讲到 x86-64 汇编、缓存、链接、进程与信号、虚拟内存、malloc、网络与并发，配合 Data Lab、Bomb Lab、Cache Lab、Malloc Lab 等一串著名实验。视频为 Fall 2015 全套公开录屏，讲义依据官方幻灯片与 CSAPP 教材自编并附中英对照。",
    "tags": ["CSAPP", "计算机系统", "汇编", "操作系统基础"],
    "license": "视频 © CMU，字幕 EugeneLiu/translationCSAPP（CC BY 4.0）；幻灯片与实验 © Randal E. Bryant、David R. O'Hallaron（CMU 15-213），实验 self-study 发放见 csapp.cs.cmu.edu/3e/labs.html；教材《深入理解计算机系统（第 3 版）》© Pearson。站内讲义由海纳协会依据官方幻灯片与教材自编（非官方翻译），实验题目为官方题目的改编；均仅限本校非商业学习交流使用，版权归原作者所有。",
    "intro": {
        "community": "CMU 大名鼎鼎的镇系神课，以其内容庞杂、Project 巨难而闻名。课程内容覆盖了汇编语言、体系结构、操作系统、编译链接、并行、网络等，作为系统入门课，兼具深度和广度，如果自学确实需要相当的毅力和代码功底。\n\n这门课配合的教材由 CMU 计算机系主任 Bryant 教授执笔，即所谓的 CSAPP，被公认为第一本值得逐页精读的计算机系统教材。这门课由于过于出名，全世界的程序员争相学习，导致其 Project 的答案在网上几乎唾手可得，但如果你真的想锻炼自己的代码能力，请尽量独立完成实验。\n\n认真学完这一门课，你对计算机系统的理解绝对会上升一个台阶。",
        "communitySource": {"kind": "website", "label": "csdiy.wiki", "url": "https://csdiy.wiki/%E8%AE%A1%E7%AE%97%E6%9C%BA%E7%B3%BB%E7%BB%9F%E5%9F%BA%E7%A1%80/CSAPP/"},
        "official": "本课程是卡内基梅隆大学计算机系统入门课程（Introduction to Computer Systems，课程编号 15-213/18-213，研究生版 15-513）。该教材采用「程序员视角」而非传统的「系统实现者视角」来介绍计算机系统，强调学生应该理解完整的系统架构，包括硬件、操作系统、编译器和网络等各个层面。课程涵盖数据表示、机器级 C 程序表示、程序优化、内存层级、链接、异常控制流、虚拟内存和内存管理、系统级 I/O、基础网络编程和并发编程等主要内容。每一个抽象都从「程序在机器上运行时到底发生了什么」讲起，最终目标是让程序员的每行代码都变得可解释、可预测、可优化。",
        "officialSource": {"kind": "website", "label": "cs.cmu.edu/~213", "url": "https://cs.cmu.edu/~213/"},
    },
    "links": [
        link("website", "CMU 15-213 官网（最新学期）", "https://cs.cmu.edu/~213/"),
        link("website", "Fall 2015 官方课程主页（站内视频对应学期）", "https://www.cs.cmu.edu/afs/cs/academic/class/15213-f15/www/index.html"),
        link("video", "B 站：2015 全套课程视频（26 集，中英字幕，字幕 CC BY 4.0）", BILI),
        link("video", "YouTube：同套录像（中英字幕合集）", YT_PLAYLIST),
        link("textbook", "教材《深入理解计算机系统（第 3 版）》官方主页", "http://csapp.cs.cmu.edu/3e/home.html"),
        link("assignments", "CS:APP 自学实验室总页（Data/Bomb/Attack/Cache/Shell/Malloc/Proxy Lab 发放）", LABS3E + "/labs.html"),
        link("notes", "九曲阑干的中文逐章精讲（B 站，辅助参考）", "https://www.bilibili.com/video/BV1cD4y1D7uR"),
        link("website", "翻译与补充：课程视频翻译项目 translationCSAPP（GitHub）", "https://github.com/EugeneLiu/translationCSAPP"),
    ],
    "modules": MODULES,
}

if __name__ == "__main__":
    os.makedirs(ROOT, exist_ok=True)
    with open(os.path.join(ROOT, "course.json"), "w", encoding="utf-8") as f:
        json.dump(COURSE, f, ensure_ascii=False, indent=1)
    items = sum(len(m["items"]) for m in MODULES)
    print(f"course.json 已生成：{len(MODULES)} 个模块、{items} 个条目、26 讲、9 个实验")
