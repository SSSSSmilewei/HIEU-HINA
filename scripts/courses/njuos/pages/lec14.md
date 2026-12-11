> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 14 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 14 讲：并发控制：互斥

### 14.1 临界区与不变量

为什么操作系统课要讲并发？UNIX 的 fork-execve 模型里，进程之间并不共享内存；但系统调用是共享内存的：syscall 指令跳转到操作系统代码执行，内核是「同一个 C 程序」，所有进程的系统调用部分就成了共享同一份内核数据的多个线程——两个进程分别 read 与 write 同一个文件时，访问的是内核里同一个对象。操作系统是第一个真正「严肃」的大型并发程序。

上一讲的教训是：调度不受控，共享数据就会被写坏。互斥（mutual exclusion）是最直接的应对：把访问共享数据的代码标记为临界区，阻止它们并发或并行地执行——至少，1 + 1 又能算对了。用不变量的话说：程序依赖某些「永远成立」的性质（余额不为负、链表结构一致）；临界区允许这些性质被暂时打破，只要没有别的线程能在这时插进来观察到，出口处恢复成立即可。如果语言直接给你一个 make_it_work { ... } 的语法块——恭喜，你重新发明了事务内存（Transactional Memory；Intel TSX 的 xbegin/xend 是它的硬件实现）。

锁的 API 是临界区抽象的直接产物：

```text
lock();      // acquire: enter the critical section
             // ... any code touching shared state, e.g. sum++;
unlock();    // release: leave the critical section
```

拟人地说，锁就是宿舍厕所的包厢：lock 是把门闩上，别人进不来、我继续用；unlock 是开锁放行。也可以说桌上有一把钥匙：拿走钥匙就是 acquire，放回就是 release。没有人阻止我们多放几张桌子（多把钥匙），用不同的锁保护不同的数据：

```c
mutex_t lock_a = MUTEX_INIT();
mutex_t lock_b = MUTEX_INIT();

mutex_lock(&lock_a); x++; mutex_unlock(&lock_a);
mutex_lock(&lock_b); y++; mutex_unlock(&lock_b);
```

假设锁被正确使用，被保护代码的行为就与「全球暂停、串行执行」完全等价。但这个 API 是把双刃剑：lock 与 unlock 全由程序员负责，写代码时必须清楚什么数据在什么时候与谁共享。链表的例子：节点带锁，遍历要先锁 next 再解锁 current；插入删除要同时拿 prev、current、next 三把锁；删除后的内存必须由最后一个引用者回收——实验会教你。真实系统里几十把锁、十几个文件，没人能确信自己记得住所有配对；把 lock(&l) 写成 lock(&I)（小写 L 写成大写 i）这种失误，笑别人的时候自己多半也在犯。本课的建议：从一把大锁保平安开始，做好充足的压力测试；Premature optimization is the root of all evil。

单处理器时代还有个简单粗暴的办法——关中断：

```c
disable_interrupt();   // no interrupt can preempt us now
sum++;
enable_interrupt();
```

关中断让当前代码不可能被打断；但如果临界区是 while (1)，机器就真的「死」了。多处理器系统上，即便同时关掉所有处理器的中断，也挡不住别的处理器上运行的线程——纯软件这条路走不通。

### 14.2 串行化的代价：还要线程吗

都串行了，线程还有什么用？悲观的 Amdahl 定律提醒：若串行部分占比为 1/k，加速比至多 k 倍——锁粒度太粗，并行度就被亲手扼杀。乐观的 Gustafson 定律则说：可并行的工作量随处理器数量增长（T_p < T_∞ + T_1/p），串行一小段并不可怕。物理世界也站在并行一边：局部性原理说物体间的相互影响需要时间，任何物理模拟天然可大规模并行；「尴尬并行」（embarrassingly parallel）的任务比比皆是——图书馆之于分布式存储、大脑之于深度神经网络、NP-Hard 问题的 fork 式搜索。

### 14.3 Peterson：算法层面的互斥

只用 load/store，能不能纯靠算法实现互斥？1960 年代的探索几乎全军覆没，直到 Dekker 算法（1965）也只支持两个线程；Peterson 算法（1981）给出了简洁的两线程解。课堂把它翻译成宿舍厕所的包厢：三个变量——你的手、他的手、厕所门。想进厕所，按顺序做两件事：举起自己的旗子（写 want），把写有对方名字的字条贴到门上（写 turn）；然后持续观察：对方不举旗，或者门上的名字是自己，就进；否则继续等。出厕所后放下旗子，门上的字条不用管。

```c
// Peterson's algorithm: two threads with ids 0 and 1
int want[2] = { 0, 0 };
int turn;                        // the "name on the door"

void enter(int me) {
    int other = 1 - me;
    want[me] = 1;                // raise my flag
    turn = other;                // paste the other's name on the door
    while (want[other] && turn == other) ;   // watch and wait
}

void leave(int me) {
    want[me] = 0;                // lower my flag
}
```

直观解释：只有一个人举旗，直接进；两人都举旗，由门上的名字裁决——后贴的字条覆盖先贴的，门上写着谁谁就进：看似谦让，实则手快有、手慢无。它对不对？状态空间有限（want、turn、两个线程的程序计数器），完全可以穷举验证，也可以用归纳法证明——2007 年图灵奖表彰的模型检验，就是把「在黑板上穷举状态空间」这件事交给计算机。课堂还追问了一串变体：先贴名字再举旗还对吗？放下旗子前把字条撕掉还对吗？两次观察的顺序交换还对吗？会不会两个人谁也进不去、或者对某一方永远不公平？把变体逐一交给模型检验器，答案立等可取。

但模型不等于现实：Peterson 假设 load/store 瞬间完成且生效、指令按程序书写顺序执行——在没有高性能编译器与多核机器的年代情有可原。在真实的宽松内存模型上，朴素的 Peterson 既低效又难以写对：得用编译器屏障（asm volatile("" ::: "memory") 或 volatile 变量）挡住优化重排，还得用内存屏障（__sync_synchronize()；x86 是 mfence，ARM 是 dmb ish，RISC-V 是 fence rw, rw）保证写的可见顺序。在 load/store 上实现互斥，方向本身就错了。

### 14.4 自旋锁：test-and-set 与原子指令

计算机系统是我们自己造的，规则可以改：软件解决不了的，硬件帮忙。互斥需要的不是别的，正是「一小段时间的 stop-the-world」——一条不可打断的「读 + 改 + 写」。x86 用总线锁（lock 前缀指令）；RISC-V 有 A 扩展与 LR/SC；ARM 有 ldxr/stxr 及更新的原子指令；思想都可追溯到 MIPS 的 LL/SC。GCC 提供 __atomic_compare_exchange_n 等 built-in 屏蔽体系结构差异——ARMv8.1 加入新的原子指令后，用对编译选项就能拿到最佳性能。

先看不正确的尝试：

```c
void lock() {
retry:
    if (can_go == 1) {
        can_go = 0;     // want: test, then set -- but NOT atomic
    } else {
        goto retry;     // spin: busy waiting
    }
}

void unlock() {
    can_go = 1;
}
```

test 与 set 之间可能插入其他线程的执行——与山寨支付宝是同一个错误。换成一条原子指令就正确了：x86 上比较并交换是一条带 lock 前缀的指令，compare-and-set 一气呵成；甚至一条 lock addq $1, (sum) 就能完成原子自增——1 + 1 终于算对了。线程库据此提供 spin_lock/spin_unlock。这类指令统称原子指令，test-and-set 与 compare-and-swap 是其中最有名的两位。

```text
// movl $1, %eax              expected: can_go == 1 (free)
// movl $0, %edx              new value: taken
// lock cmpxchgl %edx, (can_go)
```

### 14.5 互斥锁：操作系统来帮忙

自旋锁有两个严重的性能问题。其一：除持锁者外，其他处理器上的线程都在空转，「一核有难，八核围观」——临界区越长越亏，不如把处理器让给别的线程。其二：持自旋锁的线程若被切换走，空转的线程会把处理器白白烧满；而应用程序不能关中断——「告诉」操作系统只能靠系统调用：acquire 失败就把当前线程标为不可执行并切换走，release 时唤醒等待者。复杂工作都交给内核：内核里关中断加自旋，自旋锁只用来保护内核中非常短的代码块。Linux 把这套「用户态快路径 + 内核慢路径」做成了 futex（man 7 futex）：无竞争时用户态原子指令直接解决，有竞争才陷入内核睡眠与唤醒。

| 维度 | 自旋锁（spin lock） | 互斥锁（mutex） |
| --- | --- | --- |
| 等待方式 | 空转（busy waiting） | 睡眠，让出处理器 |
| 持锁者被切换 | 灾难：等待者烧满处理器 | 无碍：等待者在睡眠 |
| 典型场景 | 内核里极短的临界区 | 应用程序的一般临界区 |
| 实现基础 | 原子指令 | 原子指令 + 系统调用 |

课堂还示范了定量研究的姿势：固定总的自增次数，分摊到 1、2、4、8、16 个线程，每种实现重复 5 次取平均值；原始数据存成 CSV，在 Notebook 里画带误差棒的图——「到底有没有变快」要用控制变量实验来回答。写 benchmark 之前，不妨先读一读 Systems Benchmarking Crimes。

### 14.6 Takeaways

- 互斥把临界区串行化，保住共享数据上的不变量，代价是这一段代码失去并发；
- 使用层面：从一把大锁开始，想清楚共享范围与锁的配对，再谈拆锁优化；
- 纯算法路线（Dekker、Peterson）在宽松内存模型上不是出路；硬件原子指令（test-and-set/cmpxchg）加上内核帮忙（futex）才是工程答案；
- 串行一小段并不可怕：可并行的部分足够多，Amdahl 定律就不会杀死性能。

### 14.7 阅读材料

- OSTEP 第 29 章（Locked Data Structures）；
- man 7 futex；Ulrich Drepper, Futexes Are Tricky；LWN: A futex overview and update；
- 站内判题：并发模型检验 interleave（挂在第 17 讲）——亲手实现课堂演示的模型检验工具。
