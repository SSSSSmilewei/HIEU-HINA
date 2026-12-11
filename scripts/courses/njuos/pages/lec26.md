> 本页讲义由海纳协会依据蒋炎岩老师 2026 春季学期第 26 讲的官方幻灯片（jyywiki.cn，CC BY-NC 4.0）与 B 站课堂录播整理编纂成文；幻灯片为提纲，本页补全了讲解与例子，并非官方逐字稿。课程与实验题目版权归南京大学《操作系统》课程组所有，仅限本校非商业学习交流使用。

## 第 26 讲：文件系统实现

### 26.1 在块设备上实现数据结构

文件系统就是数据结构：上一讲说过，任何实现了 readdir、mkdir、getattr、open…… 的东西都是文件系统——procfs、sysfs 乃至 Galgame 文件系统都算。这一讲要在块设备（按块访问的字节序列）上实现它。三个原语就够了：bread（load）、bwrite（store）、bsync（__sync_synchronize）——听起来又开始不妙：这难道不又是「魔鬼的盒子」？

真实的块设备本身就是一层套一层的数据结构：GPT 分区表（UEFI 的一部分）帮你分出 /dev/nvme0n1p1 这样的分区；LVM 把物理卷（PV）组成卷组（VG）、再从卷组切出逻辑卷（LV），一对多、多对一、多对多都行——vgdisplay、lvextend、resize2fs 这些用户态工具操作的就是它们，strace 一下可以看到全部动作；NVMe 的 namespace 则是「硬件级的 LVM」。

实现文件系统的第一个代价是读写放大：bread、bwrite 必须按块进行，更新一个字节（比如文件的修改时间）也要整块读改写；落到 SSD 上，FTL 更新映射表还会进一步放大。缓解办法依旧是缓存：在更快的存储器（内存）里留一份数据，bread、bwrite 总是先访问 cache，未命中才去设备取；写回是异步的，再借 locality 把相关的元数据放在一起。

### 26.2 需求分析与 Superblock

先做需求分析：要 persist 什么？三样——文件数据（bytes）、文件元数据（name、size、permissions、timestamps……）、目录结构（名字到文件的映射）。核心数据结构问题随之而来：元数据怎么存？文件的「虚拟块号到物理块号」用什么结构存？目录怎么实现？

对真实文件系统的统计测量给出几条规律：绝大多数文件很小（2 KB 量级），少数大文件占据大部分空间；目录通常很小（大约不超过二十项）；文件系统大约半满。设计要顺应这些规律。

任何数据结构都需要一个入口——链表的 head、树的 root、ELF 与 BMP 的文件头。文件系统把「根结构体」放在固定位置，称为 Superblock：magic number、块大小、总块数与空闲块数、inode 总数与空闲数、各区域的起始位置……mkfs 负责创建它，mount 按它识别文件系统的类型。这是最关键的一个块，损坏会非常麻烦，因此通常备份多份。

### 26.3 FAT：小文件系统的选择

FAT 的出发点是穷：5.25 英寸软盘单面 160 KiB，一共 320 个 512 字节的扇区，任何复杂的数据结构都显得过于奢侈。它的核心就是一张数组：磁盘按「簇」（cluster，扇区数的 2 的幂倍）分配，FAT 表里每一项记录「这个簇的下一个簇是谁」——0 表示空闲，链尾以特殊值标记。文件就是一个簇链表；目录则是一个「目录项」数组（所谓「目录文件」），DOS 的 8.3 短文件名连一个字节都省了；不支持硬链接，长文件名只能靠后来打的补丁（LFN）硬塞进去。

```c
// FAT: the whole allocation state is one flat array.
// fat[c] = the next cluster of the file containing c.
cluster_t fat[NUM_CLUSTERS];  // 0 = free, 0x0fffffff = end of file
```

簇链的代价是碎片：文件簇在盘上不连续时，大文件的 lseek 会产生显著的读放大。而「快速格式化」只清空 FAT 与根目录簇、不动数据簇——M8 实验的恢复正是钻了这个空子。

### 26.4 inode：UNIX 的分离

UNIX 的选择是分离：图 G(V, E) 的顶点与边分开存。inode（index node）存文件本体——mode、links、user/group、size、时间戳与索引指针；目录只是「名字 → inode」的目录项表。fstat 直接读 inode 即可（FAT 里求文件大小得沿链累加，麻烦得多）；数据块用 bitmap 分配，locality 更好；「一个文件多个名字」（硬链接）天然成立。索引结构上，ext2 用 12 个直接指针加一级、二级、三级间接指针：小文件一步直达，大文件也能索引，代价是 inode 本身体积变大；ext4 甚至把不超过 60 字节的符号链接直接存进 inode。

```c
// ext2-style inode index: direct blocks first, then indirections.
uint32_t i_block[12];   // 12 direct block pointers
uint32_t i_indir;       // single indirect
uint32_t i_2indir;      // double indirect
uint32_t i_3indir;      // triple indirect
```

两种实现的对比：

| | FAT | inode 家族 |
| --- | --- | --- |
| 元数据 | 藏在目录项与 FAT 链里 | 集中在 inode |
| 硬链接 | 不支持 | 目录项天然多处引用 |
| 大文件定位 | 沿 FAT 链逐簇跳 | 直接与间接指针直达 |
| 适合 | 小容量、实现简单 | 通用文件系统 |

### 26.5 崩溃一致性：fsck 与 journal

数据结构里暗藏杀机：一次 append 涉及多处写——分配数据块（写 bitmap）、写数据、更新元数据（size、time、索引），这就是 multi-location writes。更糟的是层次化存储本身就是乱序的：块缓存、请求队列（DMA）、存储设备上的计算机、又是队列；设备按它认为「最佳」的顺序写盘——HDD 规划磁头动作，SSD 把写入重排进 FTL——于是 bread、bwrite 活成了 relaxed memory model，魔鬼的盒子再次被打开。磁盘掉电时，写入请求的顺序没有任何保证；早期的 SSD 甚至会在 crash 后留下损坏的 FTL 数据结构。

旧时代的策略是「先挣钱、后还债」：崩溃导致数据丢失、目录损坏甚至文件系统无法挂载，然后送修——File System Checking（fsck）根据盘上幸存的 G(V, E) 恢复出「最可能」的数据结构。这是个算法题，但要小心 fsck 自己也会 crash；强行终止虚拟机可以观测到 Git 仓库的损坏（git fsck 可以修复）——Git 本身是 append-only 的，Linus 拒绝为它引入额外的性能负担。

现代答案是 journal（write-ahead log）。换个视角理解数据结构：与其只存「当前状态」，不如 append-only 地记录所有历史操作——有了历史，就能随时重构实际结构。流程是：写入 TXBegin 与 operations，flush 等待落盘；再写入 TxEnd（数据落盘 happens-before TxEnd 落盘）；之后把操作真正写进文件系统（checkpointing）并回收日志空间；崩溃恢复时 replay(operations)。追加写在现代存储上更容易高效实现——LSM 树与之同源：只有 MemTable 可写（自带 WAL），写满触发 flush，磁盘上全是不可变的 SSTable，结构不好就 merge，摊还 O(1)，小树 override 大树。

```text
1. append TXBegin; operations; flush them to the disk
2. append TxEnd; flush          -- ops "happen-before" TxEnd on disk
3. checkpoint: apply the ops to the real structures, reclaim log space
crash before step 3?  on mount, replay(operations) to recover
```

Journaling 还有几手：批处理——xv6 与 jbd 把多次系统调用合并成一个事务、定期 write back；校验和——ext4 不再写 TxBegin/TxEnd，直接记事务长度与 checksum，顺便验证了日志的完整性；metadata journaling——ext4 的默认选项：数据占磁盘写入的大头，只对 inode 与 bitmap 记日志，目录结构保证一致，但数据本身可能丢。

### 26.6 应用程序的崩溃一致性

即便文件系统有了 metadata journaling，应用程序的多个写入照样可能被乱序：写 a.txt.tmp、unlink a.txt、rename 替换的三连，若缺了 fsync，依然 crash unsafe——2016 年的 Node.js 甚至无法安全地保存一个文件。jyy 读博期间的工作就是一个 crash consistency checker：用 strace 追踪程序对数据文件的全部写入与 fsync 系列调用，判定崩溃时可能出现的不一致。今天借助 Coding Agent，读一遍论文再实现一个简易版本，半天就能得到一个好得多的复现。

sync() 系列是应用程序手里的工具：sync() 全局同步所有文件系统，属于关机与命令行，在程序里调用等于 performance bug；syncfs(fd) 同步 fd 所在的整个文件系统；fsync(fd) 同步文件数据与全部元数据；fdatasync(fd) 只同步数据与必要的元数据——最弱，但已足以控制数据丢失，也是应用程序实现自己 WAL 的基础。

### 26.7 Takeaways

- 把文件系统理解成数据结构，经典与现代设计就都能读懂：在合适的硬件上、为合适的读写负载、用合适的方式组织数据；
- FAT 用一张数组把文件降维成簇链表；inode 家族用分离与索引换来硬链接与大文件；
- 多位置写加上乱序落盘等于崩溃不一致：fsck 是事后补救，journal（WAL）是事前保险；
- 应用程序也要自己关心崩溃一致性：写临时文件、fsync、rename。

### 26.8 阅读材料

- OSTEP 第 40 章 File System Implementation；
- OSTEP 第 41 章 Locality and The Fast File System；
- OSTEP 第 42 章 Crash Consistency: FSCK and Journaling；
- OSTEP 第 43 章 Log-Structured File Systems。
