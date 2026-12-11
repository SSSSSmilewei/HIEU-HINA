> 本讲义由海纳协会依据 CMU 15-213/18-213 Fall 2015 官方幻灯片与《深入理解计算机系统（Computer Systems: A Programmer's Perspective，第 3 版）》自编，用于站内双语教学；概念与例题版权归原课程组与教材作者所有，仅限本校非商业学习交流使用。

## 第 15 讲：异常控制流：信号与非本地跳转

上一讲的异常发生在硬件层，进程控制靠的是「主动等待」。本讲补上 ECF 的最后两块拼图：信号（signal）与非本地跳转（nonlocal jump）。信号是内核发给进程的「软件层异常」：子进程死了、定时器到点了、用户按下 Ctrl-C 了，内核不必等进程来问，直接把事件「推」给进程，强迫它中断手头的工作先行响应。非本地跳转则允许程序从深层嵌套中一步跳回外层，不必层层返回——它是 C 语言里唯一打破「调用即返回」契约的机制。

这两块拼图合起来，就是 Unix 并发编程的日常形态：服务器在收到 SIGCHLD 时收割子进程，在收到 SIGINT 时优雅退出，在超时用 siglongjmp 一键回到主循环。本讲按「信号是什么—怎么发—怎么收—怎么写得安全—怎么与非本地跳转配合」展开，全部内容都会在 Shell Lab 里直接验收。

先立一个心智模型：信号像门铃，处理函数像开门。门铃只响一声（同类信号不排队）；你可以贴条子说「别按铃」（阻塞）；也可以把铃拆了（忽略）。后面所有机制——pending、blocked、处理函数——都只是「按铃、听铃、拒铃」三个动作的展开。

两条线索串起全讲：「机制线」是 pending、blocked、handler 三件套的运转；「纪律线」是短、安全、阻塞保护三原则。考试考机制，实验考纪律，两手都要硬。

### 信号：内核发给进程的「软件中断」

信号机制的动因很直白：进程需要响应异步事件。子进程什么时候终止、用户什么时候按 Ctrl-C、定时器什么时候到点，进程事先都不知道；轮询太浪费，所以内核在事件发生时主动把消息递到进程头上。一个信号本质上就是一个小整数编号，内核「投递」它的动作就是通知进程：「编号为 k 的事件发生了，请按你的规则响应」。

注意信号是「贫信息」的：只有编号，没有内容。内核不会告诉你是哪个子进程死了、哪次运算错了，只敲一下门。要「带内容的异步事件」，得自己用管道、共享内存或「信号 + waitpid」组合出来。理解信号的贫信息，才能理解为什么各种接口长成那个样子。

先认识最常见的信号。编号以 x86-64 Linux 为准：

| 信号 | 编号 | 典型触发方式 | 默认动作 |
|---|---|---|---|
| SIGINT | 2 | 键盘 Ctrl-C | 终止进程 |
| SIGKILL | 9 | kill -9 | 终止进程（不可捕获、不可阻塞）|
| SIGSEGV | 11 | 非法内存访问 | 终止并转储核心 |
| SIGALRM | 14 | alarm 定时到点 | 终止进程 |
| SIGCHLD | 17 | 子进程终止或停止 | 忽略 |
| SIGUSR1 / SIGUSR2 | 10 / 12 | 程序自定义用途 | 终止进程 |
| SIGTSTP | 20 | 键盘 Ctrl-Z | 停止进程 |

每个信号都有预定义的默认动作，分五类：终止进程；终止并转储核心（core dump，留下现场供调试）；停止进程；恢复已停止的进程；忽略。进程可以对大多数信号改写处置方式（disposition）：沿用默认、登记忽略、或者登记自己的处理函数（handler）。两个例外是 SIGKILL 与 SIGSTOP：一个「必杀」、一个「必停」，内核特意不给进程任何躲闪的机会——管理员必须有一种杀掉失控进程的手段，这一设计保证了失控的程序拦不住它。

五类默认动作再拆一层：「终止并转储核心」的 core 文件是程序死亡时刻的内存与状态快照，gdb 加载它就能验尸——考场上「段错误后怎么办」的答案常常就是先看 core；「停止 / 恢复」对应 Ctrl-Z 与 fg/bg 的作业控制，这两个动作没有任何「杀意」，却常被误以为等价于终止。处置方式里「忽略」与「默认」的区别也重要：有些信号的默认动作是忽略，但显式写 SIG_IGN 会改变行为——马上在 SIGCHLD 处讲。

### 发送、接收与阻塞：信号机制

信号的生命周期用四个术语描述。发送（sending）：进程 A 让内核向进程 B 递交信号，内核把 B 的待处理集合（pending set）里对应的那一位置为 1。接收（receiving）：内核强迫 B 对信号做出响应——执行默认动作、忽略，或跳去执行 B 登记的处理函数。待处理集合（pending set）：已经置位、尚未响应的信号名单。阻塞集合（blocked mask）：被 B 显式声明「暂缓处理」的信号名单——被阻塞的信号照样可以发送置位，但内核推迟响应。

三个概念一分钟自测：「收到但没处理」叫 pending；「声明暂不处理」叫 blocked；「永远不处理」叫忽略（SIG_IGN）。考试爱考三者的边界，尤其是 SIGCHLD 的默认忽略与显式忽略语义不同——本节末尾展开。

一条必须刻进脑子里的规则：同类信号不排队。pending 集合每个信号只有一位，发三次 SIGCHLD 与发一次效果一样——同一信号在处理完之前至多记录一个「待办」。所以处理 SIGCHLD 的函数要用循环 waitpid 把已死的子进程一次收干净，而不是收到一个信号只收一个。

由此还有一条推论：把信号当「边沿事件」，别当「计数器」。收到一次 SIGCHLD 只说明「至少一个」子进程变了状态，连续按三次 Ctrl-C 未必积累三次中断。处理函数要么一次把事办完，要么记一个「有待办」的标志，等主循环来数具体有几个。

标准之外有个补丁可提：POSIX 的实时信号（SIGRTMIN 到 SIGRTMAX）就是排队投递、保证次序的，sigqueue 还能捎带一个整数或指针。课程实验用不到它们，但知道信号家族有这一档事，遇到「信号丢事件」的工程问题会多一条思路。

发送的手段有四类，都是一两行的事：进程间用 kill；给自己设闹钟用 alarm；键盘 Ctrl-C 向前台进程组发 SIGINT、Ctrl-Z 发 SIGTSTP；子进程的状态变化由内核自动给父进程发 SIGCHLD。

```c
#include <signal.h>
#include <unistd.h>

kill(pid, SIGINT);      /* send SIGINT to process pid */
kill(0, SIGINT);        /* send SIGINT to my process group */
alarm(3);               /* 3 s later the kernel sends me SIGALRM */
```

alarm 有两个细节值得记住：一次只能挂一个闹钟，再调 alarm 会替换旧闹钟并返回旧闹钟的剩余秒数；到点后内核发 SIGALRM，默认动作是终止——没装处理函数的 alarm 等于定时自杀。「定时 + 默认终止」的组合常被用作看门狗：任务在期限内不断喂狗（重设闹钟），超时即杀。

kill 的返回值也要检查：目标不存在时返回 -1、errno 置为 ESRCH；权限不够时 errno 置为 EPERM。「kill 为什么失败」的排错三选一，答案基本都在这两个 errno 里。

接收的时机由内核统一安排：内核在每次即将从内核态返回用户态之前，检查进程的「待处理且未被阻塞」的信号；如果有，就先送达（执行处理函数）再返回；没有就直接返回。这条检查发生在系统调用、中断、上下文切换之后——所以进程从不会「正在处理函数里又被同一处理打断」，处理函数执行期间同类信号最多 pending 一个，新到的只会等着。

这条「返回前检查」的规则还有一个副作用：处理函数可能打断慢系统调用，处理完后系统调用不会自动续上，而是返回 EINTR。sigaction 的 SA_RESTART 能让多数慢系统调用自动重启；不开这个标志，就要自己在代码里处理 EINTR——这是 sigaction 相对 signal 的又一层可控行为。

### 注册处理函数：signal 与 sigaction

登记处置方式的接口有两代。旧的是 signal(sig, handler)：一行登记，简单直接，但不同 Unix 的实现细节不一致（有的处理一次后恢复默认、有的自动重启系统调用、有的不重启），同一个程序换个平台行为就漂移。新的是 sigaction：用结构体把处置方式讲清楚——处理函数是谁、处理函数运行期间要额外阻塞哪些信号、要不要自动重启被打断的慢系统调用。课程作业明确要求用 sigaction，理由就是它的行为是规定出来的，不随平台漂。

signal 的历史包袱具体在哪？早年 Unix 对「信号到达时系统调用要不要重启」「处理函数是一次性还是常驻」各有方言：System V 与 BSD 分道扬镳，POSIX 后来用 sigaction 统一了口径。写新代码用 sigaction，读老代码认得 signal 的歧义，是这门手艺的基本修养。

处理函数的写法只有一条哲学：越短越好。理想的处理函数只做一件事——把一个标志位置起来，其余一切逻辑回到主循环里做：

```c
#include <signal.h>
#include <unistd.h>

volatile sig_atomic_t got_int = 0;

void int_handler(int sig) {
    got_int = 1;                    /* just set the flag */
}

int main(void) {
    struct sigaction sa;
    sa.sa_handler = int_handler;
    sigemptyset(&sa.sa_mask);       /* no extra signals blocked */
    sa.sa_flags = SA_RESTART;       /* auto-restart interrupted syscalls */
    sigaction(SIGINT, &sa, NULL);
    while (!got_int)
        pause();                    /* sleep until a signal arrives */
    return 0;
}
```

这段代码还展示了 pause 的用法：让进程睡到「任意信号被送达」为止。SA_RESTART 的价值也一眼可见：处理函数执行完，被信号打断的慢系统调用（read、waitpid 等）自动重启，主循环不必到处写 EINTR 分支。

处理函数运行期间，内核默认还会屏蔽同类信号（防止递归进入）；sigaction 的 sa_mask 字段可以追加「处理期间一并屏蔽」的其他信号，SA_NODEFER 则放开自我屏蔽。这些旋钮精确控制「处理函数会不会被再次打断」，是信号编程里少数需要通读文档的地方。

同步等待某个信号有专门的正规姿势：sigsuspend。先用 sigprocmask 阻塞目标信号，处理完共享状态后调用 sigsuspend——它原子地完成「解除阻塞并睡到信号来」。老写法「解除阻塞，然后 pause」中间有缝：信号恰好赶在两步之间到达，pause 就会永远睡下去——睡死 bug 的标准病因。sigsuspend 把两步焊成一步，是教科书解法。

补充一个初学者常问的问题：处理函数能传参数吗？不能——签名固定为 void handler(int)，携带的唯一信息就是那个信号编号。要传更多上下文只能借全局变量，而全局变量又必须遵守 sig_atomic_t 的纪律。信号 API 的种种别扭，根子都在「异步、贫信息、不可重来」这三件事上。

### 阻塞与查询：sigprocmask

每个进程都独立维护自己的 pending 集合与 blocked 掩码——它们是进程上下文的一部分，随 fork 复制、随 execve 重置。改掩码的接口是 sigprocmask，配合三个动作：SIG_BLOCK 把一批信号加进阻塞集合、SIG_UNBLOCK 移出一批、SIG_SETMASK 整体替换。集合本身用 sigset_t 表示，用 sigemptyset、sigaddset 一类函数构造；sigpending(&set) 查询当前哪些信号正被挂起：

```c
#include <signal.h>

sigset_t mask, prev;
sigemptyset(&mask);
sigaddset(&mask, SIGCHLD);

sigprocmask(SIG_BLOCK, &mask, &prev);   /* block SIGCHLD now */
/* critical section: SIGCHLD stays pending, never delivered */
sigprocmask(SIG_SETMASK, &prev, NULL); /* restore the old mask */
```

阻塞的直接用途是制造「信号无法送达」的临界区：临界区里改共享数据结构不必担心被处理函数半路打断。这既是写安全处理函数的工具，也是本讲后半那个经典竞态的药方。注意阻塞与忽略是两回事：忽略是「收到了、丢弃」，阻塞是「先攒着、回头处理」。

自检一道小题：挂起的信号在哪儿能看到？sigpending 返回当前 pending 集合；/proc/<pid>/status 里的 SigPnd（pending）与 SigBlk（blocked）字段是同一信息的文本形态。调试信号问题时，先看这两个，再谈玄学。

再补一处执行细节的分工：sigprocmask 只管本进程自己的掩码；掩码会被 fork 继承（这正是竞态修法能工作的前提），被 execve 重置；处理函数运行期间的掩码则由 sigaction 的机制自动管理。三个掩码来源分清楚，排查「信号为什么没到」就有了路线图。

### 写安全的处理函数

处理函数随时可能在两条指令之间把主程序拦腰打断，所以「安全」有专门的定义。异步信号安全（async-signal-safe）：一个函数若在处理函数里调用是安全的（即使主程序同时在调用它），它就是异步信号安全的。man 手册 signal-safety(7) 给了完整的白名单。落到实践，四条守则：

- 处理函数里只调用白名单上的函数：write、waitpid、_exit 在列；printf、malloc、fopen、syslog 都不在列——需要输出就用 write；
- 进入处理函数先保存 errno、返回前恢复：errno 是全局变量，主程序可能正要用它判断系统调用是否失败；
- 处理函数与主程序共享的标志变量一律声明为 volatile sig_atomic_t：volatile 阻止编译器把它缓存进寄存器，sig_atomic_t 保证单次读写不可分割；
- 能不共享就不共享：处理函数只置标志，逻辑回主循环里做；绝不在处理函数里操作链表、哈希表这类复杂结构。

把前两条合起来示范：

```c
#include <errno.h>
#include <unistd.h>

void handler(int sig) {
    int saved = errno;               /* errno is global: save it */
    write(STDOUT_FILENO, "caught\n", 7);  /* async-signal-safe */
    errno = saved;                   /* restore before returning */
}
```

为什么 printf 危险？它内部维护着缓冲区与锁：主程序正打印到一半、缓冲区状态正中间，处理函数再调 printf，缓冲区可能被两路人马交错改写，轻则输出错乱，重则死锁（主程序持有锁、处理函数再抢同一把锁）。malloc 同理——堆的元数据结构正被改到一半时插入一次 malloc，堆就坏了。异步信号安全的函数要么不碰任何共享状态（write 直通系统调用），要么设计上就是可重入的。

「不共享」为什么也难做到？给一个反例：主程序与处理函数都执行 cnt++，cnt 是普通 int。自增是「读—改—写」三步，处理函数的插入恰在主程序的读与写之间，主程序这次自增就被抹掉——丢失更新（lost update）。解法：计数器声明为 volatile sig_atomic_t 且只让一方写；更复杂的共享必须靠阻塞窗口保护。

所以课程作业的行规是：处理函数只做三件事——置 sig_atomic_t 标志、write 短消息、循环 waitpid 收孩子；其余一切回主循环。把这条纪律刻进肌肉记忆，信号 bug 少一半。

waitpid 为什么在白名单上？因为它的实现可重入——不依赖任何会被中断破坏的全局状态；write 同理，直通内核缓冲。而 printf 的缓冲区与锁是进程全局的。两相对比，白名单的入选标准就是可重入性。

### 经典竞态：fork 之后的登记窗口

把前面全部机制用上，来治本课程最著名的竞态。场景出自 Shell Lab：shell fork 出子进程后，要把它的 PID 登记进作业表（jobs，全局链表）；同时 shell 登记了 SIGCHLD 处理函数，子进程一死就把它从作业表里删除。朴素写法：

```c
pid_t pid = fork();          /* the race window opens here */
if (pid == 0)
    execve(cmd, argv, envp); /* the child may die instantly    */
addjob(jobs, pid);           /* SIGCHLD may have arrived already */
```

竞态在于：子进程可能在 fork 之后、父进程 addjob 之前就终止，SIGCHLD 立刻送达，处理函数先执行 deletejob——可此时作业还没登记，删除扑了个空；处理函数白跑一趟后，父进程才慢吞吞 addjob。结局有两个，都坏：作业表里留着一个永远不会被删除的僵尸条目；之后处理函数再收尸也对不上号。教科书的修法是「先堵门、再登记、后开门」：fork 之前阻塞 SIGCHLD，登记完再解除：

```c
sigprocmask(SIG_BLOCK, &mask, &prev);   /* block SIGCHLD first */
pid_t pid = fork();
if (pid == 0)
    execve(cmd, argv, envp);
addjob(jobs, pid);                      /* job listed before delivery */
sigprocmask(SIG_SETMASK, &prev, NULL);  /* now SIGCHLD can be handled */
```

为什么这就治好了：阻塞期间子进程哪怕立刻死掉，SIGCHLD 也只能挂起，处理函数不会插队；addjob 完成后解除阻塞，处理函数这才执行 deletejob，看到的作业表必然是完整的。配套习惯：处理函数里用 while 循环配 waitpid(-1, …, WNOHANG) 把所有已死子进程一次收干净——反正信号不排队，来一个信号要当来一批用。同样的「堵门」手法也保护直接用 waitpid 的场合：如果主程序与处理函数都可能去收割，先阻塞 SIGCHLD 再 waitpid，收完再解除，两边就不会互相扑空。

把修法提炼成通用模式：「fork 前阻塞 → fork → 登记/初始化 → 解除」。凡「fork 出来的东西会被异步处理函数引用」的场景都适用：作业表、定时器表、连接表无一例外。Shell Lab 的 addjob/deletejob 只是练手场，模式的适用面远超 shell。

同一个竞态还有个镜像版本：父进程想用 waitpid 同步收割，同时又装了 SIGCHLD 处理函数，处理函数抢先收走，父进程的 waitpid 返回 -1 扑空。修法同款——waitpid 前阻塞 SIGCHLD，收完再解除。两个版本一个病根：同步收割者与异步收割者必须互斥。

SIGCHLD 还有三个补充说明。第一，它的默认动作是忽略，但显式登记 SIG_IGN 语义不同：POSIX 规定此时子进程不再变僵尸，内核直接代为收割（Linux 遵循此语义）——「懒得管」居然是合法的甩手掌柜姿势。第二，子进程被停止或继续（Ctrl-Z、fg）时同样发 SIGCHLD，只有配合 WUNTRACED 检查才能分清「终止」与「暂停」。第三，这也是为什么 Shell Lab 的处理函数要把几种状态判全：一次 SIGCHLD 可能对应多种变化，循环 + 宏三件套是唯一稳妥的读法。

### 非本地跳转：setjmp/longjmp

常规的控制转移——跳转、调用、返回——都遵守「调用即返回」的契约。非本地跳转打破它：setjmp(env) 在当前位置做好标记并返回 0；之后程序任何位置调用 longjmp(env, 1)，控制直接飞回 setjmp 处——但 setjmp 这一次的返回值是 longjmp 的第二个参数（非零），像「setjmp 第二次返回」。一跳跨过中间所有栈帧，不需要层层返回：

```c
#include <setjmp.h>
#include <stdio.h>

jmp_buf env;

void deep(void) {
    printf("deep: before longjmp\n");
    longjmp(env, 1);       /* jump back to the setjmp point */
    printf("deep: never printed\n");
}

int main(void) {
    if (setjmp(env) == 0)  /* first pass: returns 0 */
        deep();
    else                   /* after longjmp: returns 1 */
        printf("main: back from deep\n");
    return 0;
}
```

两条使用纪律。其一，longjmp 只能跳向「还活着」的 setjmp：如果 setjmp 所在的函数已经返回、栈帧已经作废，跳回去的行为未定义。其二，跳转发生的瞬间，局部变量的值不保证同步——寄存器缓存的变量会恢复成 setjmp 时刻的旧值；那些在 setjmp 之后、longjmp 之前被改写、又必须在跳转后读到的变量，要声明 volatile，强迫编译器每次都从内存重读。

setjmp 到底保存了什么？jmp_buf 里是寄存器组、栈指针与程序计数器的快照——足够恢复「位置」，但不保存内存中变量的值。所以规则才是两半拼图：位置由 jmp_buf 保证，数值靠 volatile 保证。顺带一提，jmp_buf 是不透明结构，不可拷贝到别处使用，跨函数、跨进程传递它毫无意义；而且 setjmp 必须以 if (setjmp(...)) 这类直接调用形式出现，埋进复杂表达式深处是未定义行为——它是 C 标准里少数被特殊对待的「怪函数」。

setjmp/longjmp 还有一个信号版：sigsetjmp(env, savesigs) 与 siglongjmp(env, val)。差别在 sigsetjmp 多存一份当时的信号掩码、siglongjmp 跳转时恢复它——因为处理函数是「带着信号处理现场」在跑的，直接 longjmp 跳出会把掩码留在处理状态，此后某些信号可能被莫名阻塞。信号版的典型用法是「Ctrl-C 重新开始」：

```c
#include <signal.h>
#include <setjmp.h>

sigjmp_buf restart;
volatile sig_atomic_t nrestart = 0;

void int_handler(int sig) {
    nrestart++;
    siglongjmp(restart, 1);    /* jump out of the handler */
}

int main(void) {
    signal(SIGINT, int_handler);
    while (1) {
        if (sigsetjmp(restart, 1) == 0)
            do_work();          /* Ctrl-C jumps back to here */
        else
            printf("restarted %d times\n", nrestart);
    }
}
```

do_work 代表任意可被打断的长任务。两个应用正好对应 setjmp 家族的两半：其一，从深层错误中直接恢复——不必为每个调用层级写错误分支，一处 setjmp 兜住全部；其二，从信号处理函数里跳出——如上例，Ctrl-C 不再是「终止程序」而是「回到起点重来」。C++ 的异常、Java 的 try/catch，语义上都是 setjmp/longjmp 的后裔。

还有一道辨析题常考：longjmp 与 goto 有什么区别？goto 只能在同一函数体内跳转，编译器在编译期就能校验目标标签；longjmp 则跨函数跳转，跳过沿途所有栈帧的正常返回，目标还必须是「活着」的 setjmp。一句话：goto 是函数内的跳线，longjmp 是跨函数的空降——能力更强，纪律也相应更严。

用非本地跳转实现「重试」有个边界要提醒：重试要幂等。跳回的代码再跑一遍，外部世界不会自动回滚——已写的文件、已发的包都还在。教材的 Ctrl-C 重启例子安全，是因为假定 do_work 可重入；换成转账程序，得先设计好回滚，再谈跳转。

longjmp 这台「时间机器」还有最后一条纪律：跳走时，栈上被跳过的那些函数持有的资源——malloc 来的内存、打开的文件、加上的锁——不会自动清理，没有析构也没有 finally。所以深层清理要么在跳转前完成，要么换结构化错误处理。C++ 后来引入栈展开的异常机制，正是从这条血泪教训里长出来的。

### 小结

两讲拼出了 ECF 的全景：硬件层异常把处理器交给内核；进程给每个程序私有控制流与地址空间的假象；fork、execve、waitpid 让程序生、换、收；信号让内核把异步事件推进进程——处理函数要短、要安全、要用阻塞窗口保护共享状态；非本地跳转补上「一步跳出深层」的能力。单元收束于此，Shell Lab 是唯一考点：把这些机制组装成一个能并发跑作业、响应信号、没有竞态的迷你 shell。

备考与排错的口袋清单，每一条都是往届 Shell Lab 的真实扣分点：

- 在处理函数里调用 printf、malloc——它们不在异步信号安全白名单上；
- 忘了把处理函数与主程序共享的标志声明成 volatile sig_atomic_t；
- 处理函数里改了 errno 没恢复，主程序的错误判断随之漂移；
- fork 之后、登记作业之前不阻塞 SIGCHLD，撞上经典竞态；
- 处理函数里只 waitpid 一次——信号不排队，漏收孩子；
- 用 signal() 而不是 sigaction()，平台行为漂移、慢系统调用不重启；
- longjmp 跳向已经返回的函数栈帧——未定义行为。

把清单倒过来看，每一条都指向同一条原则：处理函数是随时空降的并发单元，要按最不可靠的线程来防。带着这个心态进 Shell Lab，竞态会自己浮出水面。写完处理函数再回头逐条对照，这份清单就是最好的自查表，也是助教批改时的第一站。

## 官方材料与本讲对应的章节

本讲覆盖教材第 8.5 节（信号）、第 8.6 节（非本地跳转）与第 8.7 节（操作进程的工具）；处理函数安全规则出自第 8.5.5 节与 signal-safety(7) 手册页。
