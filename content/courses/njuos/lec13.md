> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 13 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 13 讲：多处理器编程

### 13.1 多核时代的并发

从 CPU 复位开始回顾：固件加载操作系统，操作系统加载 initramfs 中的 init 程序，再切换到真正的根文件系统；此后操作系统持续提供系统调用——fork、execve、mmap、open……整个应用生态都长在这组 API 上：有 ISO 标准的 libc，有 curses、readline 这类底层库，有 Python、JavaScript 的运行时供应链，直到海量应用程序。系统调用还把应用与指令集隔离开：x86、Aarch64、RISC-V 共享同一份应用生态，体系结构相关的代码只占很小一部分。

为什么需要并发？动机一：系统调用可能执行很久——磁盘与网络都很慢，单线程服务器只能在一旁干等；同时处理多个请求，硬件才不必闲着。动机二：现代计算机都是共享内存的多处理器系统，不用白不用。fork 出的进程从此「形同陌路」，无法直接用内存通信；而共享内存的多线程在体系结构设计之初（对称多处理 SMP）就已定下，即便后来发展到非一致内存访问（NUMA），也必须维持共享内存的编程模型。

```c
void http_server(int fd) {
    while (1) {
        buf = alloc_buf();
        nread = read(fd, buf, 1024);  // syscall: may block for a long time
        handle_request(buf, nread);
    }
}
```

### 13.2 线程：状态机模型的扩展

给状态机模型打一个补丁，就能描述共享内存的多线程：增加一个 spawn 系统调用，创建一个新的状态机（线程）；每个线程有独立的栈，但共享全部全局变量；状态迁移改为「任选一个线程，执行一条语句」。课堂配套的迷你线程库 thread.h 是对 POSIX 线程库做减法的结果：spawn(fn) 创建入口为 fn 的线程并立即开始执行；join() 等待全部线程结束（main 返回默认会 join）。

```c
// thread.h -- a minimal thread library (a subset of pthreads)
void spawn(void (*fn)(int tid));   // create a thread; it starts running
void join(void);                   // wait until all spawned threads finish
```

下面的程序「证明」了全局变量确实是共享的：两个线程分别让 x、y 自增，主线程不断打印，两个计数器同时在涨。同理可以验证每个线程拥有独立的栈——把「访问过」的栈地址做上标记，就能量出每个线程栈的大致范围。

```c
#include <thread.h>

int x = 0, y = 0;

void inc_x() { while (1) { x++; sleep(1); } }
void inc_y() { while (1) { y++; sleep(2); } }

int main() {
    spawn(inc_x);
    spawn(inc_y);
    while (1) {
        printf("x = %d, y = %d\n", x, y);
        fflush(stdout);
    }
}
```

并发与并行是两个概念，对应到状态机模型恰好各有一句话：

| 维度 | 并发（concurrency） | 并行（parallelism） |
| --- | --- | --- |
| 含义 | 逻辑上的「同时执行」 | 物理上的同时执行 |
| 载体 | 单处理器即可模拟 | 必须有多个处理器 |
| 状态机视角 | 每步选一个线程执行一条语句 | 每个线程同时各执行一条语句 |

### 13.3 确定性的丧失：x++ 不是原子的

数学珍视确定性：同样的输入产生唯一的输出。程序也是确定性的状态机：给定相同的初始状态，程序总是执行相同的指令序列——Everything is a state machine。严格地说，程序「自身」完全确定，真正不确定的是系统调用（getpid、read……）与初始环境；而共享内存的并发把这份确定性彻底打破了：线程执行的速度没有任何保证，一次 load 可能读到、也可能读不到其他线程刚写入的值。

```c
#define N 100000000
long sum = 0;

void T_sum() {
    for (int i = 0; i < N; i++) {
        sum++;
    }
}

int main() {
    create(T_sum);
    create(T_sum);
    join();
    printf("sum = %ld\n", sum);
}
```

问题在于 sum++ 不是一条指令，而是 load、add、store 三步。两个线程各自「读到 0、加一、写回 1」，两次自增就只得到 1。假设每次读写都原子，三个线程各循环三次，sum 的最小值是多少？这个课堂问题反直觉得让人怀疑人生——而判断某个「不该到达的状态」究竟可不可达，本质上是很难的组合问题（课堂的说法：trace recovery 是 NP-Complete 的）。

```text
void T_sum() {                 // assume each load/store is atomic
    for (int i = 0; i < 3; i++) {
        int t = load(sum);     // may read a stale value
        t += 1;
        store(sum, t);         // may overwrite the other thread's store
    }
}
```

再看「山寨支付宝」：余额 100 元，提现先检查余额再扣款；两个线程并发提现 100 元，可能都通过检查，余额被扣成负数。线程调度可能随时随地发生，人类并不擅长理解这种行为；与 C/C++ 的未定义行为叠加，就成了安全漏洞的温床——课堂上举了交易所盗币、经典游戏「物品复制」这样的真实事故。早在 1960 年代，人们就争先在共享内存上实现互斥，但几乎所有的实现都是错的；直到 Dekker 算法，也只支持两个线程。

### 13.4 顺序执行的幻灭：编译器与内存序

第一重幻灭来自编译器。优化建立在「程序是确定性的」这一假设之上：语义等价的重写（内联、常量传播、死代码消除……）对顺序程序成立，对共享内存程序则不然。while (!flag); 本想等另一个线程「举旗」，编译器却可能把重复读优化掉；给求和程序加优化选项，-O1 输出 100000000、-O2 输出 200000000——让 AI 读一遍汇编，就能看清循环被改写成了什么。

```text
while (!flag);                         // the compiler may drop the load
while (!flag) {
    asm volatile ("" ::: "memory");    // compiler barrier: force the load
}
int volatile flag;                     // or mark the variable as volatile
```

第二重幻灭来自处理器：它自己也在「编译」指令——乱序执行、动态调度。宽松内存模型一切为了性能：store 先写入本地缓存，再慢慢同步给其他处理器；load 允许读到本地的旧值。用 litmus 测试可以观测到这种「无序」：

```c
int x = 0, y = 0;

void T_1() {
    x = 1;          // Store(x)
    int t = y;      // Load(y): may read 0 even after T_2 ran
}

void T_2() {
    y = 1;          // Store(y)
    int t = x;      // Load(x): may read 0 even after T_1 ran
}
```

若两个线程都读到 0，说明写与读被重排了。Intel 当年给 x86 选了一条「强」内存模型——x86-TSO：写延迟可见，但所有写保持全序——既没有强到让并发程序好写，又给性能拖了后腿，还让 ARM 设备模拟 x86 时平添不少麻烦（Rosetta 2 为此做了特殊处理）。这类 litmus 测试正是「逆向」处理器内存模型的实验手段；Russ Cox 的 Memory Models 系列是系统学习它的好材料。

### 13.5 用工具观察竞态

本讲的姿态是：不必「直接接受」任何结论，亲手把它跑出来。全局变量是否共享？上面的程序就是证据。每个线程的栈在哪里？用「标记访问过的地址」去测量。编译器把循环改成了什么？objdump 或在线编译器看汇编，AI 读汇编也读得很好。gdb 如何单步调试多线程？读手册（set scheduler-locking、thread apply all 这些命令手册里都有）。处理器的内存序什么样？反复跑 litmus 实验。把这些工具用起来，并发就不再是无法观察的迷雾，而是一条条看得见、可复现、或可证明不可达的状态迁移轨迹。

### 13.6 Takeaways

- 状态机模型加上 spawn/join 即得多线程模型；并发是逻辑上的同时，并行是物理上的同时；
- 共享内存打破了确定性：x++ 是 load/add/store 三步，两次自增可能只得 1；并发缺陷有真实的安全代价；
- 编译器与处理器都是「重写器」，它们的优化以确定性为前提；宽松内存模型让「顺序执行」彻底沦为幻想；
- 本课的建议是 Don't play with shared memory——接下来两讲给出互斥与同步的工程化工具。

### 13.7 阅读材料

- OSTEP 第 25 章（Dialogue on Concurrency）、第 26 章（Concurrency and Threads）、第 27 章（Thread API）；
- Russ Cox, Memory Models 系列文章（延伸阅读）；
- 手册：pthreads(7)、gdb(1)——观察线程与竞态的工具。
