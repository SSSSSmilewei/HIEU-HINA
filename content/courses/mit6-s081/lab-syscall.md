> 本页由海纳协会依据 MIT 6.1810 2024 秋官方实验说明（pdos.csail.mit.edu/6.828/2024/labs/）编写，用于站内双语教学；实验内容版权归 MIT 课程组所有，仅限本校非商业学习交流使用。

## 实验 2：系统调用——trace、gdb 与一次内核攻击

上一个实验（util）里你只是调用系统调用写用户程序；本实验反过来到内核里新增系统调用，把「用户态封装 → ecall 陷入 → 内核查表分发」这条链路亲手接一遍。2024 版实验分三部分：先用 gdb 完成一组内核调试问答（答案写进 answers-syscall.txt），然后实现供调试用的系统调用跟踪（tracing）机制 trace，最后利用一个故意埋下的内核缺陷完成一次安全攻击（attack）。本实验在站内不做自动判题，需要在本地用 QEMU 运行真实 xv6 内核完成。

### 实验目标与背景

系统调用是用户程序进入内核的正门：用户态的封装函数把系统调用号放进 a7 寄存器，执行 ecall 指令让 CPU 陷入管理态（supervisor mode），内核在 syscall() 里根据号码查表调用对应的实现函数。本实验要沿这条链路改三个地方：用户头文件里的函数声明（user/user.h）、由 Perl 脚本生成的汇编封装（user/usys.pl 编译产出 user/usys.S），以及内核的分发表与实现（kernel/syscall.h、kernel/syscall.c、kernel/sysproc.c）。做完之后你应当能独立为 xv6 添加任意新系统调用，并理解为什么内核必须逐个校验用户传来的参数。

trace 的输出格式是「进程号: syscall 系统调用名 -> 返回值」，只在掩码命中的系统调用即将返回时打印一行，用来观察任何程序的系统调用行为——后面实验排错时会反复用到它。attack 部分则演示一个反直觉的事实：内核少清零几页内存这种「不影响功能正确性的小 bug」，同样能被利用来击穿进程隔离、读到别的进程的秘密——这是内核安全最真实的一课。

### 前置

动代码之前先读材料，站内讲义与官方教材的对应关系如下：

- 教材第 2 章《操作系统的组织》（站内 book-02）：内核结构、进程与系统调用分层。
- 教材第 4 章 §4.3 与 §4.4（站内 book-04）：陷入内核的代码路径，以及内核如何用 argraw/argint/argaddr/argstr 取系统调用参数。
- 站内第 3 讲《操作系统组织与系统调用》与第 5 讲《系统调用的进入与返回》。
- 源码：user/usys.pl、user/user.h、kernel/syscall.h、kernel/syscall.c、kernel/sysproc.c、kernel/proc.h、kernel/proc.c。
- 建议顺带浏览站内实验 1（util）页面的调试章节：printk、gdb、kernel/kernel.asm 的用法在本实验全部用得上。

### 准备

官方把九个实验做成同一个仓库的九个 git 分支，每个分支自带该实验的测试程序与评分脚本（conf/lab.mk 里记录 LAB=syscall，make grade 据此调用 grade-lab-syscall）。完整 clone 一次后，用 checkout 切换到本实验分支：

```bash
git clone git://g.csail.mit.edu/xv6-labs-2024
cd xv6-labs-2024
git checkout syscall
make clean
make qemu
```

如果 git 协议（端口 9418）被网络拦截，可在有外网的环境打包同步，或自行托管镜像后按分支名校验。本地工具链（riscv64 交叉编译器、qemu-system-riscv64、gdb-multiarch 或 riscv64-linux-gnu-gdb）的安装见站内《学习指南》的环境章节。make qemu 成功时会打印 "xv6 kernel is booting" 并进入 xv6 shell，按 Ctrl-a x 退出。进入实验后先跑一次 make grade：脚本会因为 trace、attacktest 尚不存在而报错，这份报错清单就是本实验的待办事项。

### 任务分解

#### 子任务 1：gdb 热身（answers-syscall.txt）

打印语句足够应付大多数内核调试，但这次官方要求你用 gdb 实际走一遍。开两个终端：一个跑 make qemu-gdb，另一个跑 gdb-multiarch（或 riscv64-linux-gnu-gdb），在 gdb 里完成下列操作，并把答案写进 answers-syscall.txt：

- 在 syscall 处下断点（b syscall），继续执行（c）后用 backtrace 看调用栈：是哪个函数调用了 syscall()？
- 单步执行到 struct proc *p = myproc(); 之后，用 p /x *p 打印当前进程结构体：p->trapframe->a7 的值是多少、代表什么？提示：去看 user/initcode.S，xv6 启动的第一个用户程序在那里发起系统调用。
- 用 p /x $sstatus 读取管理态寄存器 sstatus：从 SPP 位判断陷入前 CPU 处于什么模式？
- 把 syscall() 开头取系统调用号的语句故意改成解引用空指针（num = *(int *) 0;），制造一次内核缺页。读 panic 打印的 scause/sepc/stval，再在 kernel/kernel.asm 里按 sepc 地址找到出错的那条汇编指令：哪个寄存器对应变量 num？内核为什么会在这里崩溃？提示：对照教材图 3-3，地址 0 在内核地址空间里有没有映射？
- 重新用 gdb 在故障地址下断点复查现场，用 p p->name 打印当时运行的进程名与 pid。

验收：answers-syscall.txt 里逐题写好回答；make grade 里 answers-syscall.txt 一项不再报缺文件。

#### 子任务 2：trace 系统调用

要求：实现 int trace(int mask)。mask 的第 i 位为 1 表示跟踪第 i 号系统调用；某个系统调用即将返回时，如果调用进程的掩码命中它的号码，就打印一行「pid: syscall 名字 -> 返回值」（2024 版不要求打印参数）。掩码对调用进程及其后续 fork 出的子孙生效，不影响其他进程。

需要修改的文件：

- Makefile：把 $U/_trace 加进 UPROGS（用户程序 user/trace.c 官方已提供）。
- user/user.h：加 trace 的函数原型。
- user/usys.pl：加一行 entry("trace");，make 时自动生成 user/usys.S 里的汇编封装。
- kernel/syscall.h：分配系统调用号，顺延现有编号取下一个空号（22）。
- kernel/syscall.c：分发表 syscalls[] 加一项；再加一个系统调用名字符串数组；在 syscall() 分发返回后按掩码打印。
- kernel/sysproc.c：实现 sys_trace()，把掩码存进进程结构体的新字段（kernel/proc.h），allocproc() 里初始化它。
- kernel/proc.c：fork() 时把掩码从父进程复制给子进程。

思路提示：打印必须放在 p->trapframe->a0 = syscalls[num](); 之后，此时返回值刚写入 a0，正对应「即将返回」；名字数组用系统调用号做下标，先确认 num 合法再取。掩码与号码的关系是 1 << SYS_xxx：32 = 1<<5 = 1<<SYS_read，2147483647 是低 31 位全 1。掩码存成 int，别把 1 左移到符号位。

验收命令（在 xv6 shell 里执行）：

```bash
trace 32 grep hello README        # trace only read: 4 lines of syscall read -> N
trace 2147483647 grep hello README # trace every system call
grep hello README                  # no trace: no tracing output at all
trace 2 usertests forkforkfork     # mask 2 = 1<<SYS_fork: all descendants traced
```

输出里的进程号可能与官方示例不同，行为一致即正确；子进程 exec 之后掩码仍要保留。

#### 子任务 3：攻击 xv6（attacktest）

官方在本分支编译时摘掉了三行清零代码（都被 #ifndef LAB_SYSCALL 标记包住）：kernel/vm.c 里新分配页面后的清零 memset(mem, 0, sz)，以及 kernel/kalloc.c 里给空闲页填垃圾的两行 memset。效果是：新分配出去的物理页保留上一次使用时留下的内容。

流程：user/attacktest.c 先运行 user/secret.c——它把一个随机 8 字节的「秘密」写进自己内存后退出（内存随进程释放回空闲表），然后启动你编写的 user/attack.c，等它把那 8 个字节原样写到文件描述符 2。你只允许修改 user/attack.c，内核源码、secret.c、attacktest.c 都不许动。成功时 attacktest 打印 OK: secret is ebb.ebb（每次运行秘密内容不同）。

思路提示：secret 把秘密写在某页开头偏移 32 字节处，退出后这一页带着内容回到空闲表。攻击思路就是「把刚释放的内存再要回来」：用 sbrk 申请新页，逐页检查偏移 32 处的 8 个字节是否像秘密。想一个问题自测：把 secret.c 里的偏移 32 改成 0，你的攻击为什么就失效了？找到之后把 8 字节 write 到 fd 2 即可。

验收：xv6 里运行 attacktest 打印 OK: secret is ...；make grade 的 attack 一项通过。工作目录里还有个 user/sysinfotest.c，那是早年版本实验的遗留文件，2024 版不要求实现 sysinfo、也不计分，不必理会（想练手可以自行实现，但别算进本实验的完成度）。

### 评分与提交

评分脚本 grade-lab-syscall 满分 50 分，构成如下：

| 测试项 | 分值 | 说明 |
| --- | --- | --- |
| answers-syscall.txt | 5 | gdb 问答，助教人工复查 |
| trace 32 grep | 5 | 只跟踪 read |
| trace close grep | 5 | 掩码 2097152 = 1<<21，只跟踪 close |
| trace exec + open grep | 5 | 掩码 32896，只跟踪 exec 与 open |
| trace all grep | 5 | 2147483647 全部跟踪 |
| trace nothing | 5 | 无 trace 时不得出现任何跟踪行 |
| trace children | 5 | usertests forkforkfork 的子孙继承掩码 |
| attack | 14 | attacktest 打印 OK: secret is ... |
| time.txt | 1 | 一行整数：本实验花的小时数 |

提交流程与官方一致：改动先提交进 git（git add 具体文件，不要用 add -A），写好 time.txt，然后：

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab syscall"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

协会学员不用交 Gradescope，把 make grade 的完整输出留存即可。建议每完成一个子任务就先提交一次（git commit -am "checkpoint"），改崩时能回滚到检查点。

### 常见坑与调试技巧

- 忘了把 $U/_trace 加进 UPROGS：make 不报错，但 mkfs 没把 trace 做进文件系统，shell 里提示找不到命令。
- 掩码和系统调用号搞混：mask 的第 i 位对应系统调用号 i，trace 5 跟踪的不是 5 号调用而是第 5 位；先写 1 << SYS_read 再换算数值最不容易错。
- 打印时机放错：放在分发调用之前打印到的是旧 a0；放在 syscall() 之外则拿不到刚写入的返回值。
- fork 忘了复制掩码，「trace children」过不了；exec 之后不清掩码是对的，别画蛇添足。
- 掩码存成 int 后做 1 << num 要先检查 num 的范围，负数或越界号会打出垃圾输出。
- 全量跟踪时 trace 自己也被跟踪（trace 2147483647 的输出里多一行 syscall trace -> 0），这是正常现象。
- gdb 连不上：两个窗口必须在同一台机器上；gdb 报 .gdbinit 自动加载被拒时，按提示把 add-auto-load-safe-path 追加进 ~/.gdbinit。
- 内核 panic 后先读 scause/sepc/stval 三个数，再到 kernel/kernel.asm 搜 sepc 定位指令；addr2line -e kernel/kernel 加地址可以直接吐出源文件与行号。
- attack 里 sbrk 要到的页未必含秘密（可能被别的进程用过），要循环申请逐页找，别只查第一页；也别忘了 xv6 一次 sbrk 多页时是惰性的，真正触发分配的是第一次写入。
- 切换分支后一定 make clean；新旧目标文件混编会出现各种灵异现象。
