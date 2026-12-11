> 本页由海纳协会依据 MIT 6.1810 2024 秋官方实验说明（pdos.csail.mit.edu/6.828/2024/labs/）编写，用于站内双语教学；实验内容版权归 MIT 课程组所有，仅限本校非商业学习交流使用。

## 实验 7：并行与锁——kalloc 每 CPU 空闲表与 bcache 哈希桶

多核机器上并行度差的常见症状就是锁争用（lock contention）：一堆核排队等同一把锁，谁也跑不快。本实验通过给两个 xv6 热点结构「降争用」来练手：内存分配器 kalloc 的空闲链表按核拆分（每核一张表、空了去偷），磁盘块缓存 bcache 的全局链表改成哈希桶（每桶一把锁）。两部分互相独立，可以分开做、分开过测试。本实验在站内不做自动判题，需要在本地用 QEMU 跑真实 xv6 内核完成。

### 实验目标与背景

xv6 的自旋锁里维护着两个计数：acquire 自旋循环尝试置位却失败的次数（#test-and-set）和 acquire 被调用的总次数（#acquire()）。前者是争用的粗度量——核们空转在锁上打转的次数。kalloctest 与 bcachetest 分别制造 kmem、bcache 两把锁上的争用并打印这些计数；实验要求把它们降到接近零，同时不改变分配器与缓存的外部语义（该分配还得分配、该缓存命中还得命中、每块至多缓存一份、缓冲区总数仍是 NBUF）。

降争用的思路是「拆数据结构 + 拆锁」：kalloc 的病根是一张全局空闲链表配一把锁，那就每核一张表各配一把锁，核间互不干扰，表空了再去别家「偷」页——偷的时刻仍有争用，但希望很少发生。bcache 的病根类似，但缓冲区是真共享（不像内存页可以按核分家），所以要按块号哈希成若干桶，每桶一把锁；麻烦在于「查找命中」与「挑块替换」两步难以原子完成，以及换块时缓冲区要跨桶搬家，两把锁一起拿，死锁等着你。官方还要求：所有新锁的名字必须分别以 kmem、bcache 开头，测试按名字找锁。

再看度量本身：实验分支的 acquire()（kernel/spinlock.c）用一条原子交换指令循环抢锁——锁被别人持有时交换失败就再试，每失败一次计数器加一，官方把这个数叫 #test-and-set（对应 amoswap 指令的语义）；#acquire() 则是进门总次数。两个数的商（每次进门空转多少回）就是争用烈度。kalloctest/bcachetest 通过一个系统调用读取 kmem、bcache 以及争用前五名锁的这两列数字，kmem 与 bcache 的 #test-and-set 求和就是测试里的 tot——优化目标就是把 tot 打下去，而不是程序不出错就算完。

### 前置

动代码之前先读材料，站内讲义与官方教材的对应关系如下：

- 教材第 6 章《锁》（站内 book-07，第 10 讲）：自旋锁、死锁与加锁顺序、并行模式。
- 教材 3.5 节「物理内存分配器」与 8.1–8.3 节「缓冲区缓存层」及对应代码。
- 源码：kernel/kalloc.c（kmem、kinit、freerange、kalloc、kfree）、kernel/bio.c（bcache、bget、brelse、struct buf 的 LRU 链表）、kernel/spinlock.c（acquire、release、push_off/pop_off）、kernel/param.h（NCPU、NBUF）、kernel/proc.c（cpuid 的使用约束）。
- user/kalloctest.c 与 user/bcachetest.c（本分支自带，先读懂它们怎么测）。

### 准备

官方九个实验共用一个仓库的九个分支，本实验切到 lock 分支：

```bash
git fetch
git checkout lock
make clean
make qemu
```

先在 xv6 里分别跑一次 kalloctest 和 bcachetest 记下基线：kmem 一把锁 #test-and-set 动辄八万多，bcache 也上万。两点纪律：一、测争用必须在安静的多核机器上跑（独占笔记本、插上电、关掉后台编译和浏览器），否则计数全是噪声，官方对此有明确要求；二、每改一版就重跑两个测试对比 tot 数字，用数据说话。进实验先跑 make grade 看清单。

### 任务分解

#### 子任务 1：kalloc——每 CPU 一张空闲表

改造 kernel/kalloc.c，要点：

- 把全局唯一的 struct kmem 换成 kmems[NCPU] 数组（NCPU 在 kernel/param.h），每核一份 freelist 与一把锁；锁名全部以 kmem 开头（initlock 时传名，全叫 kmem 也行）。
- kinit() 里照官方提示：freerange() 把全部空闲页交给「此刻正在跑 kinit 的那个核」，其余核的表初始为空。
- kalloc() 用 push_off()/pop_off() 关中断后调 cpuid() 取核号——cpuid() 只在关中断时可信，进程随时可能被迁走；然后在自家表上摘页；自家空了就从别的核表里偷：拿对方锁，摘一串（偷多偷少自己定：偷得少则偷得频繁、偷得多则一次争用大），加进自家表再分配。
- kfree() 同理关中断找对核，先挂自家表。偷页时若持有多把锁，按核号固定顺序拿锁（或偷失败就试下一家），避免两个核对偷形成死锁。
- kalloctest 的三个测试各有分工：test1 三个进程反复扩缩地址空间，要求 kmem/bcache 的 #test-and-set 总和为 0；test2 核对空闲页总数守恒（全部内存仍然可分配）；test3 长跑后统计 kmem/bcache 争用，必须低于阈值（改前的基线是 FAIL m 11720 n 28002 这类数字）。改造前的基线输出节选：

```text
$ kalloctest
start test1
test1 results:
--- lock kmem/bcache stats
lock: kmem: #test-and-set 83375 #acquire() 433015
lock: bcache: #test-and-set 0 #acquire() 1260
--- top 5 contended locks:
lock: kmem: #test-and-set 83375 #acquire() 433015
...
tot= 83375
test1 FAIL
```

验收：kalloctest 三个测试 OK；usertests sbrkmuch 仍能分配全部内存（usertests -q 也要求全绿）；make grade 的 kalloctest 项通过。想自查数据竞争，可以 make KCSAN=1 qemu 跑一遍 kalloctest——xv6 自带的竞争检测器会打出两份回溯，用 addr2line 翻译；它让系统慢很多，别用它跑 usertests。

#### 子任务 2：bcache——哈希桶，每桶一把锁

改造 kernel/bio.c，官方思路与边界：

- 按块号哈希分桶（桶数取质数，13 很顺手），每桶一把锁、桶内一条链表；删掉全局 bcache 链表（bcache.head 那套）与 LRU——官方明说换下的块挑任意 refcnt==0 的都行，不必最少最近使用。brelse() 因此不必再碰全局锁。
- 桶数固定即可，不要求动态调整；哈希直接用块号对桶数取模。
- 「在缓存里找到这块」和「没找到时挑一个空闲 buf 用」这两步难以原子完成：官方允许你先放锁、从头再来，也允许把「挑空闲 buf」这一段用一把锁整体串行化；关键是守住不变量——任何时刻每个块至多缓存一份、缓冲区总数仍是 NBUF（30），不许加缓冲区。
- 换块时 struct buf 要从旧桶摘下挂到新桶：两把桶锁同时在手，必须按桶序（如按哈希值大小）固定次序拿锁防死锁；尤其当新旧块哈希到同一个桶时，别把同一把锁拿两次。
- 有些争用是官方豁免的：两进程同时用同一块号、同时 miss 找替换块、或哈希撞桶——撞桶可以靠调桶数缓解。bcachetest 的 test0 考无争用查找，test1 用的块数超过缓冲区数并踩遍文件系统路径，test2/test3 继续加压。改造后 test0 的输出节选（tot 必须为 0，官方口径：所有 bcache 锁的 #test-and-set 总和理想为 0，低于 500 也算过）：

```text
$ bcachetest
start test0
test0 results:
--- lock kmem/bcache stats
lock: bcache.bucket: #test-and-set 0 #acquire() 6229
...
--- top 5 contended locks:
...
tot= 0
test0: OK
```

验收：bcachetest 四个测试 OK；usertests -q 全绿；make grade 的 bcachetest 项通过。

### 评分与提交

评分脚本 grade-lab-lock 依次检查下列内容（分数细则以 Gradescope 为准，MIT 学员最终成绩以线上评测为准）：

| 测试项 | 检查内容 |
| --- | --- |
| kalloctest test1 | kmem 系列锁的 #test-and-set 总和为 0 |
| kalloctest test2 | 空闲页总数守恒，全部内存可分配 |
| kalloctest test3 | 长跑后 kmem/bcache 争用低于阈值 |
| bcachetest test0 | bcache 系列锁争用总和为 0（低于 500 可接受）|
| bcachetest test1–test3 | 换块、超量块数与文件系统路径下的正确性 |
| usertests sbrkmuch 与 usertests -q | 回归：分配与缓存语义未变 |
| time.txt | 一行整数：本实验花的小时数 |

提交流程与官方一致：改动先提交进 git（git add 具体文件，不要 add -A），写好 time.txt，然后：

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab lock"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

协会学员不用交 Gradescope，把 make grade 的完整输出留存即可。官方挑战题：把真 LRU 维护回来；用 gcc 的 __sync_* 原语把缓存查找做成无锁。

### 常见坑与调试技巧

- 锁名不以 kmem/bcache 开头：测试按名字前缀过滤统计，你的锁根本没被数进去——tot 恒为 0 的「假通过」要警惕，也有的写法直接让测试找不到锁而失败。
- cpuid() 没关中断就调：进程被迁到别的核，拿着 A 核表的操作落在 B 核头上，数据结构当场错乱；push_off/pop_off 必须成对包住「取核号并操作」的整段。
- 偷页拿锁无固定顺序：两核互偷死锁；按核号升序拿锁，或 trylock 失败换一家。
- freerange 后只有启动核有页：其余核第一次 kalloc 就走偷页路径，这条路径没打磨好之前先别慌，单核 make CPUS=1 qemu 排查。
- 偷页粒度拿捏：一次偷一页则频繁抢别人锁，一次偷一半则自家空得快；官方只要求「偷的部分不常发生」，跑 test3 用数据定夺。
- kalloc/kfree 忘了关中断路径：中断处理也会碰分配器，计数与链表都会坏。
- 哈希桶数不取质数：块号成规律时分布失衡，某一把桶锁争用爆表；13 这种小质数就够。
- 查找与挑替换块没做原子：两个进程同时 miss 同一块号，缓存里出现两份——违反不变量，后续读盘数据对不上；官方允许把「挑空闲块」串行化，或放锁重查。
- 新旧块同桶的换块死锁：先拿旧桶锁再拿「新桶」锁，而新桶就是旧桶时同一把锁拿两次，acquire 直接 panic；特判同桶。
- brelse 还在抢全局锁：白送争用；删掉全局链表后 brelse 最多碰桶锁。
- 手痒加了 LRU：官方明说不需要，任何 refcnt==0 的都合法；复杂度上去了 bug 也上去了。
- 加大 NBUF 绕测试：规则明说缓冲区必须恰好 NBUF 个。
- KCSAN 报的两份回溯要用 addr2line -e kernel/kernel 翻译；KCSAN 极慢，只跑 kalloctest/bcachetest。
- 机器不安静数字全是噪声：关后台任务、插电、独占机器再测，否则调了半天锁其实在调噪声。
- bcache 建议的推进路线：先实现桶锁但暂时保留 bget 开头的全局锁串行化，确认正确后再拆全局锁处理并发——一次只动一类风险。
- test2 的页数核对要看仔细：total free number of pages: 32497 (out of 32768) 是官方样例；页如果偷丢在别的核表里，总数会缩水，test2 直接 FAIL——每核拆表最容易弄丢页。
- push_off/pop_off 不配对：kalloc 里各种提前 return 的分支都得把关中断的账平掉，否则中断关死、整机假死；逐个数一遍每个 return 路径。
- bcachetest test1 用的不同块数超过缓冲区数：专逼你走 miss 换块路径，桶锁次序与「找空闲块」串行化的漏洞通常到这一步才现形——别 test0 过了就收工。
