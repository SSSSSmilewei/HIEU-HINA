> 本页由海纳协会依据 MIT 6.1810 2024 秋官方实验说明（pdos.csail.mit.edu/6.828/2024/labs/）编写，用于站内双语教学；实验内容版权归 MIT 课程组所有，仅限本校非商业学习交流使用。

## 实验 4：陷阱——RISC-V 汇编、backtrace 与周期性 alarm

本实验继续拆「用户态与内核态之间那条通道」。三部分循序渐进：先读着 xv6 用户程序的反汇编把 RISC-V 调用约定（calling convention）啃透（答案写进 answers-traps.txt）；再给内核加一个用帧指针（frame pointer）走栈的 backtrace()，panic 时一眼看清「是谁把内核带崩的」；最后实现周期性报警 sigalarm——内核每隔 n 个时钟节拍强制用户进程跳去执行一个处理函数，做完再原样回来，这实际上是用户级中断/缺页处理器的雏形。本实验在站内不做自动判题，需要在本地用 QEMU 跑真实 xv6 内核完成。

### 实验目标与背景

系统调用、中断、异常在 RISC-V 上都走同一条陷入（trap）路径：硬件换栈换页表，trampoline.S 保存用户寄存器到 trapframe，usertrap() 判断来因再分发。上一实验你已经从系统调用这条线看过一次；本实验从三个角度再深入。第一，读汇编：内核排错离不开读反汇编，而编译器会内联、会重排，读之前得知道调用约定——参数走 a0–a7，返回地址在 ra，被调者保存 s0–s11。第二，内核栈回溯：GCC 给每个函数维护栈帧，s0 指向当前帧，返回地址固定在 s0-8、上一帧的帧指针固定在 s0-16，顺着这条链就能从崩溃点一路打回到源头——这是本实验要你写进内核的工具。第三，alarm：sigalarm(interval, handler) 让内核每消耗 interval 个时钟节拍（tick）就把用户进程拉去执行 handler，handler 调 sigreturn 后进程在被打断处原样继续，寄存器现场一个都不能错。这是「用户态安装自己的信号处理逻辑」的最小实现。

### 前置

动代码之前先读材料，站内讲义与官方教材的对应关系如下：

- 教材第 4 章《陷入与系统调用》（站内 book-04）：陷入路径全景、usertrap/usertrapret、寄存器保存约定。
- 站内第 5 讲《系统调用的进入与返回》与第 6 讲《调用约定与栈帧》：后者正好覆盖子任务 1 需要的 RISC-V 汇编知识。
- 源码：kernel/trampoline.S（用户态与内核态切换的汇编）、kernel/trap.c（usertrap、usertrapret、devintr，注意 which_dev 的含义）、kernel/riscv.h（寄存器与 PTE 宏）、kernel/proc.h（struct trapframe、struct proc）、user/call.c 与编译产物 user/call.asm、user/alarmtest.c（本分支自带）。
- RISC-V 指令手册当字典，遇到不认识的指令随手查。

### 准备

官方九个实验共用一个仓库的九个分支，本实验切到 traps 分支：

```bash
git fetch
git checkout traps
make clean
make qemu
```

分支里已经备好 user/call.c（make fs.img 会顺带产出可读的 user/call.asm）、user/bttest.c 与 user/alarmtest.c。注意官方明确要求把 alarmtest 加进 Makefile 的 UPROGS，不然后面编译不通过。工具链安装见站内《学习指南》的环境章节。进 xv6 后先跑一次 make grade，报错清单就是待办：alarmtest 一项必然失败，backtrace 一项要等你实现 kernel/printf.c 里的 backtrace()。

### 任务分解

#### 子任务 1：RISC-V 汇编热身（answers-traps.txt）

先弄清产物怎么来的：make fs.img 编译 user/call.c 时，编译器同时给出可读的反汇编 user/call.asm。逐行读懂其中 g、f、main 三个函数（都很短），然后回答下列问题，写进 answers-traps.txt：

- 哪些寄存器用来传函数参数？在 main 调用 printf 时，参数 13 放在哪个寄存器里？
- main 的汇编代码里，对 f 的调用在哪里？对 g 的调用又在哪里？（提示：编译器可能把函数内联。）
- printf 函数本体位于哪个地址？
- main 中 jalr 跳到 printf 之后，寄存器 ra 的值是多少？
- 运行下面两行代码，输出是什么？已知 RISC-V 是小端（little-endian）：若换成大端，i 要设成多少才能得到同样输出？57616 需要改吗？为什么？

```c
unsigned int i = 0x00646c72;
printf("H%x Wo%s", 57616, (char *) &i);
```

- 对于 `printf("x=%d y=%d", 3);`，'y=' 后面会打印出什么？（提示：答案不是一个确定的值。）为什么？

验收：answers-traps.txt 逐题写好；助教按官方口径人工复查，make grade 的 answers 项不再报缺文件。做题时对照 call.asm 逐行验证，别凭印象写。

#### 子任务 2：backtrace（内核栈回溯）

内核崩了只留一行 panic 时，最想要的是调用栈。GCC 为每个函数生成栈帧：帧里存返回地址与「指向调用者栈帧的帧指针」，寄存器 s0 永远持有当前帧的帧指针（实际指向栈上保存返回地址的位置加 8）。你要在 kernel/printf.c 实现一个 backtrace()：从 s0 出发逐帧打印保存的返回地址。官方给出读取 s0 的标准写法，把下面这个函数加进 kernel/riscv.h 的 `#ifndef __ASSEMBLER__` 段，backtrace() 里用它取当前帧指针：

```c
static inline uint64
r_fp()
{
  uint64 x;
  asm volatile("mv %0, s0" : "=r" (x) );
  return x;
}
```

栈帧布局口诀：返回地址在帧指针减 8 的位置，上一个帧指针在帧指针减 16 的位置；顺着减 16 那条链往上爬，每帧打印一次减 8 处的返回地址。终止条件自己想：xv6 的每个内核栈恰好一页且页对齐，同一调用链的所有栈帧都在这一页里——用 kernel/riscv.h 的 PGROUNDDOWN(fp) 就能判断「是否已爬出这一页」，此时停止。再把 backtrace() 的原型加进 kernel/defs.h，在 sys_sleep 开头调用一次，xv6 里跑 bttest（它就是调 sys_sleep 的），输出形如：

```text
backtrace:
0x0000000080002cda
0x0000000080002bb6
0x0000000080002898
```

数字多半不同，形如即可。然后退出 QEMU，在宿主机上把地址翻译回源码行：

```text
$ addr2line -e kernel/kernel
0x0000000080002de2
0x0000000080002f4a
0x0000000080002bfc
kernel/sysproc.c:74
kernel/syscall.c:224
kernel/trap.c:85
```

最后按官方建议把 backtrace() 也挂进 panic（kernel/printf.c）：内核崩溃时自动吐出调用栈，后续实验调试都靠它。

验收：bttest 打印出形如样例的地址串；addr2line 能把地址映射到 sysproc.c/syscall.c/trap.c 的行号；panic 时能看到回溯。

#### 子任务 3：周期性报警（alarm，test0–test3）

需求：新增系统调用 sigalarm(interval, handler)。进程调用 sigalarm(n, fn) 后，每消耗 n 个时钟节拍的 CPU 时间，内核就强制该进程执行一次 fn；fn 返回后进程在被打断处原样继续。sigalarm(0, 0) 表示撤销报警。节拍（tick）是 xv6 的计时单位，由硬件定时器中断驱动。官方已替你做了个设计决定：用户态处理函数必须以调用 sigreturn 系统调用收尾（看 alarmtest.c 里 periodic 的写法），内核借 usertrap 与 sys_sigreturn 的配合把现场恢复回去。两个系统调用在用户态的声明是：

```c
int sigalarm(int ticks, void (*handler)());
int sigreturn(void);
```

先过 test0——能跳进处理函数就赢一半。要动的地方：

- Makefile：把 $U/_alarmtest 加入 UPROGS。
- user/user.h：加上面两行原型；user/usys.pl 加 entry("sigalarm"); 与 entry("sigreturn");；kernel/syscall.h 按现有编号顺延取两个新号；kernel/syscall.c 的 syscalls[] 表与函数原型同步补上。
- kernel/proc.h：struct proc 加新字段——报警间隔、处理函数地址、已过节拍数；kernel/proc.c 的 allocproc() 里初始化。
- kernel/trap.c 的 usertrap()：定时器中断会走到这里，只有 which_dev == 2 才是时钟节拍，此时更新节拍计数；计满且设有处理函数时，把进程的 p->trapframe->epc 改成处理函数地址，让它「返回」到 handler 去执行。注意处理函数地址可能是 0，别拿它当「未设置报警」的哨兵值，判断请用间隔是否大于零。
- 本阶段 sys_sigreturn() 返回 0 即可，test0 允许打印 "alarm!" 之后崩溃。

test0 通过后大概率在 test1 上崩或打印 "test1 failed"：跳去 handler 时，被打断代码的寄存器现场全在 trapframe 里，而你把它改成了跳转 handler——现场没了。要过 test1/test2/test3，必须保证 handler 返回后进程从被打断那条指令、带着被打断那套寄存器继续，并且闹钟在每次触发后重新武装。要点：

- 在 usertrap() 决定跳转 handler 的那一刻，把整份 struct trapframe 保存到进程自己的存储区（struct proc 加一块或指针都行），sys_sigreturn() 里整份恢复——是整份，不是几个寄存器。
- 恢复时记得 a0：sigreturn 本身是系统调用，其返回值按惯例写进 trapframe->a0；恢复完现场，a0 应是被打断代码当时的 a0。
- 防重入：handler 还没 sigreturn 期间不得再次触发（test2 专查此项），加一个「正在处理中」标志。
- 每次触发后把节拍计数清零重新计，周期才稳定（test3 继续考察恢复与时序）。
- 官方验收用的是仓库原版 alarmtest.c；你可以改它辅助调试，但最终必须让原版全绿。

全部通过时的输出形如（usertests -q 也要求全绿）：

```text
$ alarmtest
test0 start
........alarm!
test0 passed
test1 start
...alarm!
..alarm!
...alarm!
..alarm!
...alarm!
..alarm!
...alarm!
..alarm!
...alarm!
...alarm!
..alarm!
test1 passed
test2 start
................alarm!
test2 passed
test3 start
test3 passed
$ usertests -q
...
ALL TESTS PASSED
```

验收：alarmtest 四个 test 全部 passed；usertests -q 通过；make grade 的 alarmtest 项通过。代码量其实不大（官方说「只有几行」），难在把现场保存/恢复想清楚。

### 评分与提交

评分脚本 grade-lab-traps 依次检查下列内容（分数细则以 Gradescope 为准，MIT 学员最终成绩以线上评测为准）：

| 测试项 | 检查内容 |
| --- | --- |
| answers-traps.txt | 汇编六问，助教人工复查 |
| bttest | backtrace 输出地址串且能映射回源码行 |
| alarmtest test0 | 能跳转执行用户态处理函数 |
| alarmtest test1/test2/test3 | 现场完整恢复、防重入、周期重新武装 |
| usertests -q | 改动不破坏内核其余部分 |
| time.txt | 一行整数：本实验花的小时数 |

提交流程与官方一致：改动先提交进 git（git add 具体文件，不要 add -A），写好 time.txt 与 answers-traps.txt，然后：

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab traps"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

协会学员不用交 Gradescope，把 make grade 的完整输出留存即可。建议每过掉一个 test 就提交一次检查点。

### 常见坑与调试技巧

- 不判 which_dev==2 就计数节拍：系统调用、设备中断全被算进去，间隔漂移，test1 过不去。usertrap 里只有 which_dev 等于 2 才是定时器节拍。
- 拿 handler 地址是否为 0 判断「有无报警」：alarmtest 反汇编里 periodic 恰好在地址 0，判断直接反逻辑；用 interval>0 判断。
- 触发后不清零节拍计数：只响一次就哑了，官方要求周期性。
- 到 sys_sigreturn 时才保存现场：太迟了，handler 已经把寄存器用得一塌糊涂；必须在 usertrap 决定跳转那一刻整份保存 trapframe。
- 只保存零散寄存器：恢复后总有几个寄存器对不上，test1 偶发失败最难查——整份 trapframe 拷贝最稳。
- sigreturn 忘了恢复 a0：sigreturn 是系统调用，正常返回会写 a0，把现场里的 a0 盖掉，被打断代码拿到错值。
- test2 防重入没做：handler 没返回又跳进去，栈被反复改写，症状是崩溃或 "test2 failed"。
- alarmtest 没加 UPROGS：shell 里 command not found，编译期就该警觉。
- struct proc 新字段没在 allocproc() 初始化：fork/exec 后字段是残留值，闹钟乱响。
- 调试建议 make CPUS=1 qemu-gdb：单核下时序简单得多；配合 alarmtest.asm 在 gdb 里单步，观察 epc 被改写的瞬间。
- backtrace 打印一串 0 或死循环：八成是没做终止条件，fp 一直走出栈页；用 PGROUNDDOWN 判断换页即停。
- addr2line 映射不准：多行被内联合并到同一地址是正常现象；确认给的是 kernel/kernel（内核 ELF），不是 fs.img。
- 汇编题凭记忆答：逐行对 call.asm 验证再写；第 6 问的「不确定值」正说明少传参数时 a2 里是残值，答「某个垃圾值并解释来源」才得分。
- 改了 usys.pl 后没重跑 make：封装汇编没生成，链接报 undefined reference。
