> 本页由海纳协会依据 MIT 6.1810 2024 秋官方实验说明（pdos.csail.mit.edu/6.828/2024/labs/）编写，用于站内双语教学；实验内容版权归 MIT 课程组所有，仅限本校非商业学习交流使用。

## 实验 9：内存映射文件——mmap 与 munmap

UNIX 的 mmap/munmap 让程序精确控制自己的地址空间：映射文件、共享内存、乃至用户级缺页方案（比如讲义里提到的垃圾回收）。本实验给 xv6 加上这两个系统调用，聚焦文件映射（memory-mapped file），并且要求「惰性」：mmap 时一个物理页都不给，等进程真的读写触发了缺页（page fault），内核才分配页面、把文件内容读进来——大文件 mmap 要快，比物理内存还大的文件也能映射，全靠这份惰性。本实验在站内不做自动判题，需要在本地用 QEMU 跑真实 xv6 内核完成。

### 实验目标与背景

本实验只实现 mmap 的一个子集：addr 恒为 0（内核自己挑映射地址，返回给用户），offset 恒为 0；prot 取 PROT_READ 或 PROT_WRITE 或两者；flags 取 MAP_SHARED（对映射内存的修改要写回文件）或 MAP_PRIVATE（不写回）；fd 是已打开的文件描述符；len 可以与文件长度不同。成功返回映射地址，失败返回 0xffffffffffffffff。munmap(addr, len) 解除该范围内的映射：先按需把 MAP_SHARED 的修改写回文件，再拆页；只要求支持「从头解除、从尾解除、整体解除」三种情形，不用支持中间挖洞。进程 exit 时，必须像调过 munmap 一样把 MAP_SHARED 的修改写回。两个 MAP_SHARED 同一文件的进程不要求共享物理页。

数据结构上，学第 16 讲「应用程序视角的虚拟内存」里的做法：为每次映射记一个 VMA（虚拟内存区域，virtual memory area）——地址、长度、权限、指向 struct file 的指针等；内核没有变长分配器，就用固定数组（16 个足够），放进 struct proc。整个实验的生命线是三份关系：VMA 表与页表的对应（页表按需填）、struct file 的引用计数（filedup/fileclose 配平）、以及缺页处理对权限的判定。

### 前置

动代码之前先读材料，站内讲义与官方教材的对应关系如下：

- 教材第 4 章《陷入与系统调用》（站内 book-04）：usertrap 处理缺页的入口；第 7 讲《缺页》里惰性分配的完整思路。
- 站内第 16 讲《应用程序视角的虚拟内存》：VMA 的概念与用户级缺页处理的用法，本实验的直接理论依据。
- 源码：kernel/proc.h（struct proc、struct trapframe）、kernel/trap.c（usertrap，缺页时 scause 为 13/15，地址在 stval）、kernel/vm.c（mappages、uvmunmap、walk）、kernel/file.c（filedup、fileclose、filewrite——回写时照它学）、kernel/fs.c（readi，带文件内偏移）、kernel/fcntl.h（PROT_*、MAP_* 常量，官方已定义）、kernel/sysfile.c、user/mmaptest.c（本分支自带）。
- Linux 的 man 2 mmap / man 2 munmap 对照读，理解完整接口与本实验子集的差距。

### 准备

官方九个实验共用一个仓库的九个分支，本实验切到 mmap 分支：

```bash
git fetch
git checkout mmap
make clean
make qemu
```

分支自带 user/mmaptest.c（记得把 _mmaptest 加进 Makefile 的 UPROGS），PROT_READ/PROT_WRITE/MAP_SHARED/MAP_PRIVATE 等常量官方已放进 kernel/fcntl.h。推进节奏建议照官方的路标：先让 mmaptest 编译过、跑到第一个 mmap 调用失败为止——那时你已经有系统调用的空壳；然后逐个测试点亮。进实验先跑 make grade 看清单。

### 任务分解

#### 子任务 1：系统调用骨架与 VMA

- 四件套照旧：kernel/syscall.h 顺延取两个新号（mmap、munmap）、kernel/syscall.c 表与原型、user/usys.pl 两个 entry、user/user.h 两个原型；实现先返回错误，让 user/mmaptest.c 能编译。
- kernel/proc.h：定义 struct vma（地址、长度、prot、flags、struct file 指针、offset 字段），struct proc 里放 vma[16] 与使用计数。
- sys_mmap()：在进程地址空间里找一段未用的页对齐区域（策略自定，避开 trampoline、trapframe 与已有内存，从高往低找一整段是常见做法）；登记 VMA；用 filedup() 把文件引用计数加一——fd 关了 file 结构体也不能消失；返回映射起始地址。
- 此时 mmaptest 第一个 mmap 能返回地址，但一碰映射内存就缺页被杀——这是官方预言的阶段成果，别慌。

验收：mmaptest 跑到 test basic mmap 的第一次访存前不崩；make grade 的 mmaptest 项从「无法编译」推进到「第一条 mmap 失败」。

#### 子任务 2：缺页处理——惰性填充

- kernel/trap.c 的 usertrap() 里，scause 为 13（读缺页）或 15（写缺页）时先别杀进程：PGROUNDDOWN(stval) 后查 VMA 表，有 VMA 覆盖该地址才算 mmap 的缺页。
- 权限先审：写缺页要求 VMA 的 prot 含 PROT_WRITE，读缺页要求 PROT_READ；不满足就按老路杀进程（test writes to read-only mapped memory 靠这个）。
- 审过了再分配：kalloc 一页（kalloc 出来的页本身是清零的——文件比 len 短时，读不满的尾部保持零即可）；用 readi() 从文件相应偏移读 4096 字节进这页，readi 前后要 ilock/iunlock 包住 inode；该页对应的文件偏移 = 页地址 − VMA 地址 + VMA 的 offset。
- 用 mappages() 把页挂进用户页表，权限位由 VMA 的 prot 翻译成 PTE_R/PTE_W，再加 PTE_U 与 PTE_V。
- walk/mappages 的返回值要检查：页表满（512 项用尽）时它们会失败，失败就得杀进程，别解引用空指针。

验收：mmaptest 的 test basic mmap、test lazy access 等走到 munmap 一步；usertests -q 尚未要求全绿。

#### 子任务 3：munmap 与回写

- sys_munmap()：按地址找到对应 VMA，判定本次解除是头、尾还是整体；用 uvmunmap() 拆掉范围内的页（do_free 释放物理页）。
- 头/尾部分解除时收缩 VMA 的地址与长度（官方明说不支持中间挖洞，遇到就返回错误）。
- MAP_SHARED 的页要回写：参照 kernel/file.c 的 filewrite() 写法学，用 writei()（同样 ilock/iunlock）把整页写回文件对应偏移。理想做法是只回写脏页——RISC-V PTE 的 D 位可查；官方说明确 mmaptest 不查这一点，全量回写也能过，但查 D 位是更好的实现。
- 整个 VMA 解除干净后 fileclose() 对应文件，归还 VMA 槽位；fileclose 内部会走引用计数，别手动再减一遍。

验收：test mmap read/write、test mmap dirty、test not-mapped unmap（对未映射地址 munmap 应安静成功）通过。

#### 子任务 4：exit 与 fork 的收尾

- kernel/proc.c 的 exit()：把进程所有 VMA 按 munmap 的语义收尾——MAP_SHARED 的修改写回、拆页、fileclose。忘了这步，test mmap dirty 与 test fork 都会丢数据。
- fork()：子进程复制父进程的 VMA 表，每个 VMA 的 struct file 再 filedup 一次；子进程缺页时自己分配新物理页即可，不要求与父进程共享（官方明说）。参考 exec/fork 现有的 dup 处理。
- 全部通过时输出形如（其中 usertrap(): unexpected scause 两行是测试预期行为，不是 bug）：

```text
$ mmaptest
test basic mmap
test basic mmap: OK
...
test fork
test fork: OK
test munmap prevents access
usertrap(): unexpected scause 0xd pid=7
test munmap prevents access: OK
test writes to read-only mapped memory
usertrap(): unexpected scause 0xf pid=9
test writes to read-only mapped memory: OK
mmaptest: all tests succeeded
$ usertests -q
usertests starting
...
ALL TESTS PASSED
```

验收：mmaptest 打印 all tests succeeded；usertests -q 全绿；make grade 的 mmaptest 项通过。

### 评分与提交

评分脚本 grade-lab-mmap 依次检查下列内容（分数细则以 Gradescope 为准，MIT 学员最终成绩以线上评测为准）：

| 测试项 | 检查内容 |
| --- | --- |
| mmaptest 基础组 | 基本映射、私有/只读映射、读写的正确性 |
| mmaptest 惰性与解除组 | 惰性缺页、两文件并存、dirty 回写、未映射解除、解除后防访问、只读写入被杀 |
| mmaptest fork | 子进程继承映射且 exit 时回写 |
| usertests -q | 回归：sbrk 等既有路径未破坏 |
| time.txt | 一行整数：本实验花的小时数 |

提交流程与官方一致：改动先提交进 git（git add 具体文件，不要 add -A），写好 time.txt，然后：

```bash
make grade      # full local self-check until every test is OK
git commit -am "my solution for lab mmap"
make zipball    # produces lab.zip (MIT students upload to Gradescope)
```

协会学员不用交 Gradescope，把 make grade 的完整输出留存即可。官方挑战题一长串：同文件多进程共享物理页（页引用计数）、用缓冲区缓存的内存免掉重复 kalloc（BSIZE 改 4096 并钉住块）、惰性 sbrk 与 mmap 用 VMA 统一、exec 按需调页、乃至完整的换页到磁盘。

### 常见坑与调试技巧

- sys_mmap 忘了 filedup：进程 close(fd) 后 struct file 被回收，缺页处理里 readi 拿着野指针跑；对应地 munmap/exit 全解除时必须 fileclose，两边配平。
- 缺页处理不查 VMA 权限：PROT_READ 的页写缺页也给它可写页，「只读写入被杀」的测试就过了假——权限必须按 VMA 的 prot 来。
- stval 不按页对齐：硬件给的出错地址是精确字节地址，先 PGROUNDDOWN 再查 VMA。
- walk()/mappages() 返回值不查：页表项满时返回 0，解引用直接内核 panic；查失败就杀进程。
- readi 没包 ilock/iunlock：并发访问 inode 数据炸；官方明说 readi 前后要锁 inode，且 readi 的 offset 参数就是文件内偏移。
- 回写偏移算错：页对应的文件偏移是「页地址 − VMA 起址 + VMA offset」，照抄 readi 的算法用同一个变量；写错位置时 dirty 测试的数据对不上。
- munmap 支持了中间挖洞：官方明说不用——遇到洞状请求直接按错误处理反而对；支持了也别忘记收缩 VMA。
- exit 忘了回写与 fileclose：子进程 fork 测试里父进程先退，数据丢失才显形；exit 的 VMA 收尾要和 munmap 走同一段代码。
- fork 忘了复制 VMA 或忘了 filedup：子进程第一次访存就缺页被杀；两边都要做。
- VMA 槽位不回收：16 个槽很快用光，之后 mmap 永远失败；解除时记得释放槽。
- 映射区域选得撞车：撞上 trampoline/trapframe 或 sbrk 的堆区，usertests 里各种灵异；挑区域时对齐到页并检查与 p->sz 的关系。
- 把 usertrap(): unexpected scause 0xd/0xf 当 bug 修：那是 test munmap prevents access 与只读写入测试的预期输出——解除映射后再访问、对只读映射写入，本来就该被杀。
- dirty 位可省但别乱省：全量回写能过 mmaptest，可如果哪天文件比内存大很多，性能差异就出来了；有余力查 PTE_D 只回写脏页。
- 调试缺页时打印 stval、VMA 命中与否、分配页号，一次跑通 test lazy access 顶十次盲改。
