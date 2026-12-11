> 本页由海纳协会依据 MIT 6.1810 2024 秋官方实验说明（pdos.csail.mit.edu/6.828/2024/labs/）编写，用于站内双语教学；实验内容版权归 MIT 课程组所有，仅限本校非商业学习交流使用。

## 实验 3：页表——观察用户页表、USYSCALL 共享页、vmprint 与巨型页

上一个实验你顺着系统调用进了内核；本实验把镜头对准内核里最核心的数据结构之一：页表（page table）。2024 版实验分四个部分：先用课程新加的观察接口逐项解释一个用户进程的页表；再仿照 Linux 的 vDSO，用一块用户态只读共享页给 getpid() 提速；然后实现 vmprint() 把整个内核页表打印成树；最后给 xv6 加上 2MB 巨型页（superpage，RISC-V 术语里叫 megapage），让 sbrk() 大块扩容时少占页表内存、少抖 TLB。本实验在站内不做自动判题，需要在本地用 QEMU 跑真实 xv6 内核完成。

### 实验目标与背景

RISC-V 的 Sv39 分页方案把 39 位虚拟地址拆成三级索引（每级 9 位）加 12 位页内偏移；每个页表项（PTE）存 44 位物理页号加 10 位标志。xv6 里内核用一张独立的内核页表（kpgtbl），每个进程另有自己的用户页表，trampoline 与 trapframe 各占一页。内核操作页表靠三个原语：walk() 手动逐级查 PTE、mappages() 建映射、uvmunmap() 拆映射，全部在 kernel/vm.c。本实验让你用这些原语做三件真实操作系统都在做的事：用户态与内核共享一块只读数据（Linux 的 vDSO 就是这么省掉 gettimeofday 的内核切换的）、把页表变成人能读的调试输出、以及用大页降低页表自身开销与 TLB 缺失。

巨型页部分是本实验分量最重的一块。硬件允许第一级 PTE 直接指向一个 2MB 对齐的物理区域（置 PTE_V 与 PTE_R，物理页号对齐 2MB），这样一个 PTE 就顶原来 512 个。你需要在分配器里划出几块完整的 2MB 物理区，让 sbrk() 在合适的时候走大页路径，并让 fork、exit 这些既有路径认识大页。

### 前置

动代码之前先读材料，站内讲义与官方教材的对应关系如下：

- 教材第 3 章《页表》（站内 book-03）：Sv39 页表结构、图 3-3（页表项格式）、图 3-4（进程地址空间布局），以及 kernel/vm.c 代码走读。
- 站内第 4 讲《页表》。
- 源码：kernel/memlayout.h（地址空间布局与 USYSCALL 定义）、kernel/vm.c（walk、mappages、uvmcreate、uvmunmap、uvmcopy、freewalk）、kernel/kalloc.c（kinit、freerange、kalloc、kfree）、kernel/riscv.h（文件末尾的 PX/PXSHIFT/PTE2PA 等宏）、kernel/proc.c（allocproc、freeproc、proc_pagetable，注意 trapframe 页的分配与回收方式）。
- RISC-V 特权架构手册可当字典用：讲到巨型页时按 megapage、superpage 检索（第 112 页附近）。

### 准备

官方九个实验共用一个仓库的九个分支，本实验切到 pgtbl 分支。该分支自带测试程序 user/pgtbltest.c 与评分脚本（conf/lab.mk 记录 LAB=pgtbl）：

```bash
git fetch
git checkout pgtbl
make clean
make qemu
```

课程还在内核里加好了两个观察接口：系统调用 pgpte() 给定虚拟地址返回 PTE 原始值，kpgtbl() 用来触发你要实现的 vmprint()。工具链（riscv64 交叉编译器、qemu-system-riscv64）的安装见站内《学习指南》的环境章节。进入实验后先在 xv6 shell 里跑 pgtbltest 看初始输出，再跑一次 make grade：ugetpid、print_kpgtbl、superpg 三项会报错，这份清单就是本实验的待办事项。

### 任务分解

#### 子任务 1：观察用户进程页表（pgtbltest 的 print_pgtbl）

先建立直觉。pgtbltest 的 print_pgtbl 会用 pgpte() 打印本进程页表的前 10 页与最后 10 页，每行输出「虚拟地址、PTE 原始值、物理地址、权限位」，形如：

```text
va 0 pte 0x21FCF45B pa 0x87F3D000 perm 0x5B
va 1000 pte 0x21FCE85B pa 0x87F3A000 perm 0x5B
...
va 0xFFFFD000 pte 0x0 pa 0x0 perm 0x0
va 0xFFFFE000 pte 0x21FD80C7 pa 0x87F60000 perm 0xC7
va 0xFFFFF000 pte 0x20001C4B pa 0x80007000 perm 0x4B
```

官方要求你对输出里的每一个 PTE 解释两件事：它逻辑上装着什么（代码、数据、栈、trapframe、trampoline……），以及它的权限位（V/R/W/X/U/A/D）逐位是什么含义。对照教材图 3-4；注意官方样例的页集合和你这次运行的未必相同，而且 xv6 不把虚拟页连续摆放在物理内存里，物理地址看起来「乱」是正常的。把逐项解释写进 answers-pgtbl.txt。

验收：answers-pgtbl.txt 对样例输出逐项给出解释；能向同学讲清 0xFFFFE000（trapframe）与 0xFFFFF000（trampoline）这两页为什么权限不同。

#### 子任务 2：加速 getpid（USYSCALL 共享页）

思路与 Linux 的 vDSO 同源：进程创建时，内核在固定虚拟地址 USYSCALL（定义在 kernel/memlayout.h）映射一个用户态只读页，页首放一个 struct usyscall（同样已定义好），里面填好本进程的 pid。之后用户态封装 ugetpid()（课程已提供，会自动读这个映射）不再走 ecall，直接读内存拿 pid，省一次陷入与返回。你只做内核侧：

- kernel/proc.c：allocproc() 里分配物理页、把 pid 写进 struct usyscall、在 proc_pagetable() 里映射到 USYSCALL；freeproc() 里解除映射并归还物理页。整套写法对照 trapframe 页的处理——它同样是「进程私有、随进程生灭」的一页。
- 权限位只能给 PTE_R|PTE_U|PTE_V，绝不能带 PTE_W：用户态能改自己的 pid 就破坏了唯一性。
- 映射后可像 trapframe 一样用 uvmclear() 兜底，确保该页在用户态绝不可写。

官方还留了一道思考题：还有哪些系统调用可以用这种共享页提速？各怎么提法？答案也写进 answers-pgtbl.txt。

验收：pgtbltest 的 ugetpid 项通过（打印 ugetpid OK）。

#### 子任务 3：打印页表（vmprint）

kpgtbl() 系统调用会调用 kernel/vm.c 里你要实现的 vmprint(pagetable_t)，把整张内核页表打印成树。目标输出形如：

```text
page table 0x0000000087f22000
 ..0x0000000000000000: pte 0x0000000021fc7801 pa 0x0000000087f1e000
 .. ..0x0000000000000000: pte 0x0000000021fc7401 pa 0x0000000087f1d000
 .. .. ..0x0000000000000000: pte 0x0000000021fc7c5b pa 0x0000000087f1f000
 .. .. ..0x0000000000001000: pte 0x0000000021fc70d7 pa 0x0000000087f1c000
 .. .. ..0x0000000000002000: pte 0x0000000021fc6c07 pa 0x0000000087f1b000
 .. .. ..0x0000000000003000: pte 0x0000000021fc68d7 pa 0x0000000087f1a000
 ..0xffffffffc0000000: pte 0x0000000021fc8401 pa 0x0000000087f21000
 .. ..0xffffffffffe00000: pte 0x0000000021fc8001 pa 0x0000000087f20000
 .. .. ..0xffffffffffffd000: pte 0x0000000021fd4c13 pa 0x0000000087f53000
 .. .. ..0xffffffffffffe000: pte 0x0000000021fd00c7 pa 0x0000000087f40000
 .. .. ..0xfffffffffffff000: pte 0x000000002000184b pa 0x0000000080006000
```

第一行打印 vmprint 的参数（页表根的物理地址）；其后每个有效 PTE 一行，行首「 ..」的个数代表它处于第几级，每行依次是：到该层为止的索引所对应的部分虚拟地址、PTE 原始值、用 PTE2PA 抽出来的物理地址。思路提示：

- 递归三层，每层扫 512 个 PTE，只有 PTE_V 置位的项才打印；
- 某项是叶（带 R/W/X 任一可访问位）就到此为止，不再下钻；非叶才继续递归——这张内核页表里全是 4KB 小页，第一层两个有效项分别是索引 0 与 255；
- 部分虚拟地址按 PX(level, va) 宏拼出来，别手写移位；
- printf 用 %p 打满 64 位十六进制（含前导零），照抄样例的 0x0000000087f1e000 样式；
- freewalk() 的递归写法可作参考，但它遇到叶会 panic，vmprint 要打印而不是报错。

官方还要求：对 vmprint 输出里每个叶 PTE 写出它逻辑上装着什么、权限位如何，并说明它与子任务 1 里 print_pgtbl 输出的对应关系（同进程视角：一张看用户页表节选、一张看内核页表全树，内核页表里那几个用户相关项是进程内核栈等映射）。一并写进 answers-pgtbl.txt。

验收：pgtbltest 的 print_kpgtbl 项输出与样例行数、行文一致（物理地址因机器而异）；vmprint 以后留作你自己的调试利器。

#### 子任务 4：巨型页（superpage / megapage）

Sv39 允许第一级 PTE 直接映射 2MB：置 PTE_V 与 PTE_R，物理页号指向一个 2MB 对齐的物理区域，这一 PTE 就等于 512 张小页。巨型页省页表内存、降 TLB 缺失。任务要求：用户程序调用 sbrk() 且扩容量达 2MB、新范围里含 2MB 对齐且不小于 2MB 的区间时，内核应当用一张大页（而不是几百张小页）完成映射。

动手路线：

- 从 sys_sbrk()（kernel/sysproc.c）→ growproc()（kernel/proc.c）→ kernel/vm.c 里实际扩用户内存的函数这条链读起，弄清分配发生在哪一步；
- kernel/kalloc.c 里新增 superalloc()/superfree()：从物理内存里留出若干块完整的 2MB 区。划区必须发生在 kinit() 把空闲页打散进 4KB 链表之前——一旦打散就再也凑不出连续 512 页；每块只需记一个起始地址与占用状态，几块就够测试用；
- 大页 PTE 的物理地址必须 2MB 对齐；权限位带上 PTE_U 及读写权限；映射后用户程序对这片区域的访问与普通页无异；
- uvmcopy() 与 uvmunmap() 要认识大页：fork 时子进程同样按大页共享/复制，exit 时整块归还；扩容时不足 2MB 的零头仍走普通小页路径；
- 官方推荐阅读：Navarro 等人的《Practical, transparent operating system support for superpages》（SOSP 2002 经典），讲清了真实系统里「动态把连续小页晋升成大页」为什么值得做、难在哪。

验收：pgtbltest 的 superpg 项通过；usertests -q 全绿。想更进一步，可做官方挑战：让大页分配更接近论文里的做法；或加一个用 PTE_D 报告脏页的系统调用。

### 评分与提交

评分脚本 grade-lab-pgtbl 依次检查下列内容（分数细则以 Gradescope 为准，MIT 学员最终成绩以线上评测为准）：

| 测试项 | 检查内容 |
| --- | --- |
| ugetpid | USYSCALL 只读共享页生效，pgtbltest 对应项通过 |
| print_kpgtbl | vmprint 输出与官方样例格式一致 |
| superpg | sbrk 大块扩容走 2MB 巨型页，pgtbltest 对应项通过 |
| usertests -q | 改动不破坏内核其余部分 |
| answers-pgtbl.txt | 两份观察报告（子任务 1、3 的解释题） |
| time.txt | 一行整数：本实验花的小时数 |

提交流程与官方一致：改动先提交进 git（git add 具体文件，不要 add -A），写好 time.txt 与 answers-pgtbl.txt，然后：

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab pgtbl"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

协会学员不用交 Gradescope，把 make grade 的完整输出留存即可。建议每完成一个子任务就提交一次检查点，改崩时能回滚。

### 常见坑与调试技巧

- USYSCALL 页多给了 PTE_W：ugetpid 照样能过，但用户进程能改自己的 pid，这在安全上不可接受；只给 R|U|V。
- 只在 proc_pagetable() 映射、忘了在 freeproc() 解映射回收：进程退出时页表释放流程碰上残留的叶映射，freewalk() 会 panic（leaf 检查），或者物理页悄悄泄漏、多跑几轮就 kalloc 失败。
- vmprint 打印了 PTE_V 为 0 的项，或把叶 PTE 当非叶继续递归：行数对不上，先数有效项。
- 缩进不符：样例每级恰好一个「 ..」，diff 比对按字符算，多个空格都算错。
- 自己拼 0x%lx 少打前导零：用 %p，输出宽度自动对齐 16 个十六进制位。
- 巨型页物理地址没对齐 2MB：硬件按 PTE 的物理页号直接解释，映射成功但一访问就缺页异常。
- 先 freerange() 再想取 2MB 连续区：内存已被拆散；划区逻辑放 kinit() 最前面。
- uvmcopy/uvmunmap 沿用「每页 walk 到底」的老写法：walk() 遇到大页在第一层就返回叶 PTE，后续按小页处理会错拆；两条路径都要逐级判断是不是叶。
- sbrk 的零头处理：不足 2MB 的尾部若仍按大页算，会把不该映射的地址也圈进来，usertests 里 sbrkmuch 一类用例会炸。
- 切分支后没 make clean：新旧目标文件混编，症状千奇百怪。
- 改了 memlayout.h 之后用户态程序没重编：ugetpid 读的还是旧地址，莫名缺页。
- 观察题别背答案：解释「逻辑上是什么页、权限位为何这样设」才有分；物理地址每次运行都和样例不同，抄样例数字反而露馅。
- vmprint 打不出来先怀疑递归边界：printk 一个计数器数 512 项循环有没有跑满，再数层级。
