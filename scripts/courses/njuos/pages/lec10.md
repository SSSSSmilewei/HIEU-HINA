> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 10 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 10 讲：C 标准库和实现（二）

### 10.1 编译一份可调试的 libc

上一讲把 musl 选作阅读对象，这一讲把它真正编译出来。原理回到 freestanding：在只有「我的代码」的环境里，除了我什么都没有——控制了 _start，就控制了一切；借助 FFI 与内联汇编可以执行任意指令序列（包括系统调用），于是没有什么是不能实现的。用 -Og -ggdb 编译一份自己的 musl-gcc，库和你的代码就都带上了调试信息。一个真实的教训：上次让 AI「一步到位」搞定编译，它幻觉出了一场成功；这次直接修改配置并逐项检查才真正跑通——AI 的输出永远需要验证。

二进制文件里除了指令和数据，还带着调试信息：它把低级程序状态（PC、寄存器、内存）映射回高级程序状态（栈帧、变量、代码行）。最朴素的调试信息是符号表 .symtab，凭它可以做一个近似版的 addr2line（gcc 还支持用 -gstabs 生成更古老、更好读的 .stab 符号表）；今天的事实标准是 DWARF——里面甚至包含一个小型字节码指令集，能描述「在某个 PC 范围内，某个变量的值存放在哪里、如何计算出来」，即使在优化后的代码里也能恢复部分信息。它支撑着 C++ 异常的栈回退、火焰图与 profiler、crash dump 调试和 AddressSanitizer 的诊断报告；JavaScript 世界里的 source map（node_modules 里随处可见的 .map 文件）是同一思想的产物——调试信息重构「程序意义」的能力，泄漏的 bundle 靠它就能还原出源代码——讲义举过一个热闹的例子：某 AI 编程工具的混淆程序连同 .map 一起发布，社区几乎「光速」还原出了可读源码，发布流水线竟然没有做内部信息泄漏的检查。调试信息是把双刃剑。

### 10.2 调试库函数：gdb、strace、ltrace

gdb 做的事正是第一讲说的：让状态机停下来、看一眼、再走一步——只不过这次你看的状态在 libc 内部。三个工具各管一层，对照着用威力最大：

- gdb：断点、单步、watchpoint；查看 FILE 结构、寄存器与栈帧，info proc mappings 查看地址映射；
- strace：打印系统调用序列与返回值，是程序与内核对话的「窃听器」；
- ltrace：追踪库函数层面的调用，补齐 gdb 与 strace 之间的空隙。

```bash
# step into the library and watch it work
gdb ./a.out
(gdb) break vfprintf
(gdb) run
(gdb) print *stdout
```

调试 printf 时，从 vfprintf 的断点进去可以看到 struct FILE 的「内部」，包括 stdout 变量的缓冲区指针，一路跟到 write 系统调用——与 strace 的输出正好对上。变参函数在 x86-64、aarch64、riscv 等现代 ABI 下经由寄存器传参，va_list 是一个小结构体；老式「把 &n 当数组遍历」的 cdecl hack 在这些机器上都不能正常工作了。

setjmp/longjmp 的行为也可以「看」出来：做一个有趣的 trick——setjmp 之前把所有寄存器写成可识别的值，longjmp 之前再写一遍；跳回之后哪些寄存器的值被恢复，哪些就是 callee-saved，甚至可以逆向出一部分调用约定。再看 gettimeofday：它到底用没用系统调用？调试发现根本没进内核——时间读取由 vDSO 完成：内核把一小段代码映射进每个进程，辅助向量里的 AT_SYSINFO_EHDR 就是它的入口；LD_SHOW_AUXV=1 能在 auxv 里亲眼看到这一项。计算机世界没有魔法。

调试 crt1.o 是另一个值得亲手做一遍的实验：写一个什么都不做的最小程序，用 musl 静态链接后 strace 会发现它几乎没有系统调用；从第一条指令开始单步，看着启动代码从栈上把 argc、argv、envp、auxv 一个个「接出来」，就能反向推出内核布置的 Initial Process Stack——与上一讲读到的 System V ABI 约定完全对上。

### 10.3 动态内存分配：观察 malloc

malloc/free 的 API 非常直观：ptr = malloc(n); free(ptr)。写链表、写队列时没人会追问「内存从哪里来」；直到你在内核或裸机环境里没有 malloc 可用（M5 的 freestanding 分配器正是这个处境），这个问题才变得真实。操作系统并不支持「分配一小段内存」操作系统并不支持「分配一小段内存」，内核发放内存的粒度是整页；应用程序可以每次「多要一点」，再自己在这片内存上实现数据结构。libc 的做法是用 mmap（匿名映射，要多少有多少，短时间超过物理内存上限都行）和 sbrk 向操作系统批发内存，再切成小块零售给应用。

```c
#include <stdio.h>
#include <stdlib.h>

int main() {
    void *big = malloc(1 << 20);   /* large: served by a fresh mmap */
    void *small = malloc(32);      /* small: carved from the existing heap */
    printf("%p %p\n", big, small);
    free(big);                     /* munmap pair, if it was mmap-backed */
    free(small);                   /* stays in the heap for reuse */
    return 0;
}
```

用 strace 跑上面的程序就能验证：分配大块内存出现成对的 mmap/munmap，分配小块内存几乎不产生系统调用——空间来自之前批发来的「堆」。所以分配器本质上是一个用户态数据结构，它的 API 还有一条隐含的契约：在所有可能的路径上都得有一次配对的 free，且之后不再使用。就为了守住这条契约，人类走了无数弯路——托管运行时、RAII、所有权——仍然有无穷无尽的 CVE：use after free、并发 use after free、内存泄漏……Tony Hoare 把他在 1965 年发明的空引用称为「亿万美元的错误」——malloc(0) 的返回值、失败时返回 NULL 的约定，都是这道伤疤的延伸。

实现高效的 malloc/free，先要观察真实的程序：大对象分配之后应当有远超其大小的读写量，否则就是性能 bug；对象越小，创建与分配越频繁——小对象分配/回收的可扩展性才是主要瓶颈，链表与区间树并不是好选择。现代分配器的共同智慧是 fast/slow path（快路径覆盖大部分情况，失败才落入慢路径）加上按尺寸类分组的 segregated free lists（每个尺寸类一块 slab，线程本地分配、回收近似 O(1)）——后者的思想半个多世纪前就已提出。Knuth 的提醒值得抄在这里：Premature optimization is the root of all evil——脱离 workload 做优化就是耍流氓。还有一层理论与实践的差别：实际系统通常不考虑恶意的最坏情况输入——现实中的应用是「正常」的，于是分配器可以为常见情形优化；但这也留下了拒绝服务攻击的机会。讲义引过一段研究者的告诫，大意是：理解真实程序的行为仍然是构建内存管理理论的第一步，跳过它只能得到东拼西凑的工程。

### 10.4 C 标准未定义行为的现实

C 标准故意留下大量「不做规定」的行为，它们都是未定义行为（UB）。编译器被允许假设 UB 永不发生，并据此做优化；于是在 UB 之下任何结果都「正确」——包括「在我机器上能跑」。常见的 UB 有：

- 数组越界读写；
- 解引用悬垂指针（free 之后继续用）或空指针；
- 有符号整数溢出（无符号回绕是有定义的）；
- 多线程不加同步地访问同一数据（数据竞争）；
- 读取未初始化的自动变量；
- 违反严格别名（strict aliasing）规则。

现实的态度是假设自己的代码里潜伏着 UB，用工具把它们逼出来：-fsanitize=address 与 -fsanitize=undefined 在运行时抓现行，valgrind 检查内存错误；大量使用 assert 表达不变量（发布版用 NDEBUG 关闭）；把编译告警全部打开。AI 生成的代码同样要过这些关卡——「能跑」从来不是正确的证据。

为什么标准不干脆把这些行为都规定死？因为「每次越界都检查」意味着每个程序都为错误写法付出性能代价；把「不该发生」的写法划为 UB，等于把检查的责任交还给工具——sanitizer、调试器、模型检验——写对了的程序得以全速运行。代价则是 UB 与「恰好能跑」之间没有清晰的界线，于是这些工具成了现代 C 程序员的标配，而不是可选项。

### 10.5 Takeaways

- libc 屏蔽了几乎全部指令集体系结构与 ABI 细节，许多「角落」必须用机器级 hacking 实现，而不仅仅是系统调用的封装；
- 调试信息 + 调试器 = 重构「程序意义」的能力：backtrace、火焰图、crash dump、ASan 报告都建立在其上；
- malloc 是用户态数据结构：向内核批发（mmap/sbrk），向应用零售；fast/slow path 与尺寸类是现代分配器的共同选择；
- 对 UB 的正确姿势是假设它存在，用工具与断言把它逼出来。

### 10.6 阅读材料

- 在 AI 的帮助下调试 musl libc 中你感兴趣的函数（本讲的固定作业）；
- man 3 malloc、man 3 setjmp、man 1 strace、man 1 ltrace；
- Daniel Kahneman《Thinking, Fast and Slow》——fast/slow path 的灵感来源（选读）；
- 工具链文档：gcc 的 -g 系列选项与 DWARF 标准简介。
