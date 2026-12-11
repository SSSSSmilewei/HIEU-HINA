> 本页由海纳协会依据 MIT 6.1810 2024 秋官方实验说明（pdos.csail.mit.edu/6.828/2024/labs/）编写，用于站内双语教学；实验内容版权归 MIT 课程组所有，仅限本校非商业学习交流使用。

## 实验 5：写时复制的 fork——共享页、缺页与引用计数

xv6 的 fork() 是个老实人：把父进程的用户内存整块复制给子进程。父进程一大，复制就慢；更糟的是 fork 后常常紧跟 exec，刚拷的内存整块扔掉，活儿白干。本实验实现写时复制（copy-on-write，COW）fork：fork 只给子进程建页表，父子双方的页表项（PTE）都指向父进程原来的物理页并标记只读；哪一方先写，硬件就触发一次缺页（page fault），内核在那一刻才分配新页、复制内容、改成可写。整条链要打通四个环节：uvmcopy 改共享映射、usertrap 分发写缺页、物理页引用计数、copyout 兼容 COW 页。本实验在站内不做自动判题，需要在本地用 QEMU 跑真实 xv6 内核完成。

### 实验目标与背景

虚拟内存的价值在于提供了一层间接：内核可以通过把 PTE 改成只读或无效来截获内存访问，再按需改变地址的含义——写时复制是这层间接最经典的应用。系统圈有句老话「任何问题都可以加一层间接来解决」，COW 就是证据。难点在释放：一个物理页可能同时被多个进程的页表引用着，必须等最后一个引用消失才能真正回收，这需要每页一份引用计数（reference count）。xv6 这种小内核里做对不难；生产内核里这事出了名的微妙——官方引用了论文《Patching until the COWs come home》讲 Linux 内核长期修补 COW 逻辑的往事，值得一读。

读完本实验你应当能回答：为什么 fork+exec 模式下 COW 收益最大？为什么缺页处理必须区分「原本可写的 COW 页」和「本来就只读的页」（后者被写就该杀进程，绝不能给复制一份）？以及为什么 copyout 这种内核直写路径绕不开 COW 处理？

### 前置

动代码之前先读材料，站内讲义与官方教材的对应关系如下：

- 教材第 4 章《陷入与系统调用》（站内 book-04）：usertrap 里 scause 的分发逻辑，写缺页的 scause 值是 15。
- 教材第 3 章《页表》（站内 book-03）与站内第 7 讲《缺页》：后者正好讲「用缺页实现惰性分配/复制」的思路。
- 源码：kernel/vm.c（uvmcopy、uvmunmap、walk、mappages、copyout）、kernel/trap.c（usertrap）、kernel/kalloc.c（kalloc、kfree、freerange、kinit）、kernel/riscv.h（PTE 标志位，文件末尾）、kernel/proc.c（fork、exit、freeproc）、kernel/sysproc.c、user/cowtest.c（本分支自带的测试）。
- 论文《Patching until the COWs come home》（选读，体会生产内核的坑）。

### 准备

官方九个实验共用一个仓库的九个分支，本实验切到 cow 分支：

```bash
git fetch
git checkout cow
make clean
make qemu
```

分支自带 user/cowtest.c。切好后先在 xv6 shell 里跑一次 cowtest——它连第一个测试都过不了：

```text
$ cowtest
simple: fork() failed
```

这不是 bug 而是「病床照片」：simple 测试故意先占掉超过一半的物理内存再 fork，老式全量复制的 xv6 自然内存不够。这张失败清单就是你接下来的任务书。工具链安装见站内《学习指南》的环境章节。

### 任务分解

#### 子任务 1：uvmcopy 改为共享映射（写保护）

fork 的复制发生在 kernel/vm.c 的 uvmcopy()。改成 COW 版本的思路，对父进程每一页：

- 用 walk() 找到父进程该虚拟地址的 PTE，取出物理地址与权限位；walk() 返回的是 PTE 的指针，父进程这边的修改就地完成。
- mappages() 把同一个物理地址映射进子进程页表：权限位保留 PTE_U、PTE_V，去掉 PTE_W，加上你自定义的 COW 标志。
- 父进程同一个 PTE 同样要清 PTE_W、加 COW 标——只把子进程标成只读是不够的，父进程一写就穿帮。
- 原本就只读的页（如代码段）例外：本来就无 PTE_W，继续按只读共享即可，不要加 COW 标——往这种页里写是程序错误，处理见子任务 2，正确行为是杀进程而不是复制。
- 不再调用 kalloc/memmove 做整页复制——共享的物理页谁都不动。

COW 标志放在哪个位？RISC-V 的 PTE 里有 RSW（reserved for software）位，xv6 未占用，例如第 8 位；在 kernel/riscv.h 里定义一个 PTE_COW 宏。千万别用 PTE_A、PTE_D 这类硬件会自动改写的位。

验收：simple 测试不再因内存不足而 fork 失败（此时进程一写入会缺页，属于下一子任务）。

#### 子任务 2：usertrap 里处理写缺页

写只读页时硬件产生的陷入在 usertrap() 里表现为 scause == 15（store page fault），出错地址在 stval 寄存器。处理流程：

- 用 PGROUNDDOWN(stval) 得到出错页的虚拟地址；先用 walk() 查 PTE 并逐项验证：地址在进程用户内存范围内、PTE 有效（PTE_V）、PTE 里带 COW 标志——三条全中才是 COW 缺页。
- 是 COW 缺页：kalloc() 分配新页，memmove() 把旧页内容拷过来，然后把该虚拟地址的 PTE 改指到新页：权限位取旧 PTE 的标志、去掉 COW 标、补上 PTE_W。
- 物理页有主：旧页的引用计数减一（子任务 3），谁都不再拥有它才轮到回收。
- 任一验证不通过——比如写的是代码段、或越界地址——不要「好心修复」，走 xv6 原有的 unexpected scause 分支把进程杀掉，这是隔离性的底线。
- kalloc 失败（内存耗尽）也杀进程，官方对此有明确要求。

验收：cowtest 的 simple、three 测试通过（three 是三个进程共享同一批页、轮流写的场景）。

#### 子任务 3：物理页引用计数（kalloc.c）

COW 页有了多个主人，kfree 必须升级成「最后一个主人放手才回收」。官方建议在 kernel/kalloc.c 里维护一个按物理地址索引的引用计数数组：

- 数组索引：物理地址右移 12 位（按 4KB 页号），或 (pa - 起始地址) / PGSIZE；数组大小按 kinit() 中 freerange() 覆盖到的最高物理地址取整——每个可能进空闲表的页一个元素，固定大小即可。
- kalloc() 分配页时把计数置 1；uvmcopy 共享一页时加一；任何进程丢掉一页（exit 路径的 uvmunmap、COW 换页、munmap 等）时减一。
- kfree() 改为：计数减到 0 才把页挂回空闲链表；否则什么都不做。
- 想清楚 kinit/freerange 的初始语义：空闲页入表时计数是 0，一条常见做法是 freerange 直接挂链、kalloc 时置 1、kfree 只做「减到 0 回收」；另一种是让 kfree 对计数 0 的页特判。两种都行，但必须全局一致。
- 多核并发会同时碰计数数组，需要加锁；一把全局锁保护整个数组就够，不必为每页单独上锁。

验收：cowtest 全程不泄漏（usertests -q 里的内存压力测试也能暴露早回收/不回收两种错）。

#### 子任务 4：copyout 兼容 COW 页

还有一条写入路径不走用户态 CPU，因而不触发缺页：内核直接往用户页写数据，例如 write() 系统调用经 kernel/vm.c 的 copyout() 把数据拷进用户缓冲区。copyout 是软件走页表（walkaddr + memmove）后直写物理页的，写保护形同虚设——父进程 write 到自己的 COW 页会直接污染共享物理页，子进程跟着遭殃。改法：copyout 逐页复制前检查目标页 PTE，带 COW 标的页先做一遍与子任务 2 完全相同的「分配、复制、重映射」，再写入新页。cowtest 的 file 测试专查这条路径（fork 后父子各自写文件）。

全部通过时输出形如：

```text
$ cowtest
simple: ok
simple: ok
three: ok
three: ok
three: ok
file: ok
forkfork: ok
ALL COW TESTS PASSED
$ usertests -q
...
ALL TESTS PASSED
```

验收：cowtest 全部 ok、usertests -q 全绿；forkfork 连环 fork 对引用计数是场压力测试。

### 评分与提交

评分脚本 grade-lab-cow 依次检查下列内容（分数细则以 Gradescope 为准，MIT 学员最终成绩以线上评测为准）：

| 测试项 | 检查内容 |
| --- | --- |
| cowtest simple | 大内存下 fork 成功、写时复制触发 |
| cowtest three | 三个进程共享同批页的并发写 |
| cowtest file | 经 copyout 的写路径正确处理 COW |
| cowtest forkfork | 多层 fork/exit 下引用计数不出错 |
| usertests -q | 回归：隔离性、内存不泄漏 |
| time.txt | 一行整数：本实验花的小时数 |

提交流程与官方一致：改动先提交进 git（git add 具体文件，不要 add -A），写好 time.txt，然后：

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab cow"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

协会学员不用交 Gradescope，把 make grade 的完整输出留存即可。官方还留了挑战题：量一量你的 COW 让 xv6 少拷了多少字节、少分配多少页，再想办法继续压低。

### 常见坑与调试技巧

- 只把子进程 PTE 改只读、父进程忘了：父进程写入不缺页（PTE 还有 W），直接改掉共享页，子进程数据被污染；three 测试专抓这个。
- COW 标志用了 PTE_A 或 PTE_D：硬件访问页时会自动置这两个位，你的标志位会被硬件翻转，判断全乱；用 RSW 区（第 8/9 位）。
- 把所有写缺页都当 COW 修：越界写、写代码段也被「好心复制」，隔离性荡然无存；必须验证 COW 标志确实存在。
- 复制时权限位全盘照搬旧 PTE、忘了去掉 COW 标：下次写又当 COW，页越用越多，直到内存耗尽。
- 引用计数减错时机：uvmunmap 带 do_free 的每条路径、exit、COW 换页都要减；漏一处就提前回收（别的进程还在用就 kalloc 给别人）或多处永不回收（内存越跑越少）。
- kinit 初始化语义含糊：freerange 的页计数从 0 开始还是 1 开始，定一种写法贯穿到底；典型 bug 是 kfree 对 0 号计数页再减成负数。
- 计数数组没上锁：多核并发 kalloc/kfree 丢失更新；一把全局自旋锁就够，写法参照 kmem.lock。
- 先减旧页再分配新页：旧页计数瞬间归零被别人 kalloc 走，memmove 读到别的进程数据；先 kalloc、再复制、最后减。
- copyout 没处理 COW：file 测试失败；症状是父进程写文件后子进程映射的内容也变了。
- forkfork 连环测试：孙进程计数继承自父页，别在 fork 里重复加一（uvmcopy 里加过了）。
- 缺页处理不做范围检查：stval 可以是任意值，walk 可能返回 0（页表满），每一步都要判返回值再解引用。
- 别改 cowtest 来「通过」测试：它占用过半内存是设计使然，改内核而不是改考题。
- 切分支后 make clean；调试时在缺页入口 printk 出 stval、PTE 与计数，一个打印顶一小时瞎猜；上个实验给 panic 挂的 backtrace 在这里立刻派上用场。
