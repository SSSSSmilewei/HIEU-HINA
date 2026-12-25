> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 图书馆类比

### 学习成果

* 为内存缓存建立一个可用的图书馆类比。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第24.2讲 - 缓存 I：图书馆类比》<https://www.youtube.com/embed/Daj8eXa1mA0>

>

在本章中，我们聚焦于**内存**的概念，并讨论内存设计如何对计算机性能至关重要。在下图中，我们关注**缓存**和**内存**这两个部分如何交互。

> 此处官方笔记嵌入了另一节的内容（#fig-great-idea-new-school），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/caches-intro/>

为了唤起你的记忆（嘿嘿），我们重温来自[很早之前的一节](/courses/cs61c/learn/lec09#学习成果)的计算机组成部件图。我们将在本章中看到，实际情况比这张图更复杂；我们想在某个地方插入**缓存**。但怎么插入呢？

> 此处官方笔记嵌入了另一节的内容（#fig-von-neumann），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/caches-intro/>

### 图书馆：一个内存类比

为了理解缓存，有一个好的类比会很有帮助。[^ok-boomer] 让我们回顾一下在大型图书馆中找书的老派方法。

[^ok-boomer]: 我们知道如今大多数图书馆都有电子目录，而搜索不过是使用适当映射的键和表进行某种互联网搜索。我们的类比考虑的是电子目录出现之前的时代——卡片目录，你需要转动一个巨大的卡片轮来查找书的位置（以线性时间）。

假设你是一名 Cal 学生，你想在主图书馆，或者说[主书库](https://www.lib.berkeley.edu/visit/main-stacks)，找到一本书。你的查找分为两个阶段：

1. **查找大型卡片目录**。图书馆目录[^ok-boomer]是一个巨大的目录，它将书名/作者映射到索引号（例如，[杜威十进制分类法](https://en.wikipedia.org/wiki/Dewey_Decimal_Classification)）。
2. **借出这本书**。往返一趟，走到主书库，取出想要的书，向图书管理员办理借书手续，然后走回你的书桌。

#### 为什么大容量存储器很慢？

更大的图书馆会加剧两种延迟：大型图书馆会有庞大的目录，使查找时间更长。此外，大型图书馆在物理上拥有更多书籍，因此你在往返取书时不得不走得更远。

就像图书馆是校园中所有书籍的一个庞大“存储器”一样，电子存储器也有同样的问题。存储器的延迟还会因所采用的技术而加剧（例如 SRAM、DRAM 与磁盘，见[下方附加小节](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-storage)）。

> **提示**：存储器体系结构的目标。
> 我们想要的是一个**大**而**快**的存储器。虽然在理论上不可能，但在实践中，我们希望创造出这样一种**错觉**：我们可以像访问非常小的存储器一样快速地访问一个大容量存储器。从表面上看，我们必须显得是在访问一个真正很大的存储器——大到我们在物理上能达到的程度——但速度却像最小的元件——寄存器一样快。我们能实现吗？让我们来看看。

### 图书馆（续）：读书报告与书桌

你如何使用图书馆的书籍写一份报告？在实践中[^ok-boomer-2]，你会尝试按如下方式尽量减少前往主书库的往返次数：

[^ok-boomer-2]: 在今天的实践中，你很可能也不会去实体图书馆，而是利用可用的电子图书馆资源。但请配合我们这里的设定。假设你的第一步是去图书馆。

1. 搜索目录并查找一本书。
1. 从主书库借出这本书（即完成往返步行）
1. 把书放在书桌上。你找到一张位于图书馆内、靠近主书库的书桌。
1. 如果你需要更多书，重复这个过程并把一本新书加到你的书桌上。这就是**局部性**的过程：暂时不要归还先前的书，因为你可能很快就会需要它们。

假设你能在桌上摊开并打开的书本数量有一定限制——比如十本。[^librarian] 在少数情况下，你需要第 11 本或第 12 本书，你可以去取，但大多数时候，你的数据“工作集”非常高效。你伸手拿到桌上书所需的时间，远短于你去主书库并阅读那本书所需的时间。如果你的书桌更小（比如像 HP Auditorium 或 Wheeler auditorium 里的那些），你就无法在桌上本地保存那么多书，而且你将不得不更频繁地往返主书库。

[^librarian]: 假设图书管理员走过来说你不能把书堆起来，或者类似的话。

这个类比的关键部分是你的**书桌**，它位于图书馆内，靠近主书库但不在主书库。书桌就是你的**内存缓存**：它是对你立即要用的书籍的一种本地、快速且_更小_的访问方式。主书库是**主存**——它拥有所有可能的书，但从那里取书会产生更高的成本。你桌上的十本书集合足以合理地写完报告的大部分内容，尽管十本书仅占主书库（以及所有 UC Berkeley 图书馆）藏书的 0.00001%。

> **注意**：缓存包含来自主存的数据副本
>
> 这个图书馆类比有一个注意事项：与图书馆中的书籍不同，内存缓存操作的是来自主存的**副本**。我们将在正式定义内存缓存时重新讨论这个注意事项。

## 重新审视存储层次结构

### 学习成果

* 定义内存层次结构的关键组成部分：处理器、缓存、内存、磁盘。

> **注**：🎥 讲座视频：内存层次结构
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 24.3 - Caches I: Memory Hierarchy》<https://www.youtube.com/embed/7Lk5UacJeYA>

>

<!-- :::{figure} images/principle-of-locality-memory-hierarchy-pyramid.png
:label: fig-principle-of-locality-memory-hierarchy-pyramid-2
:width: 50%
:alt: "Pyramid-style memory hierarchy diagram from smallest fastest level near the CPU to largest slowest storage, illustrating temporal and spatial locality across registers, caches, DRAM, and disk."
The memory hierarchy.
::: -->

> **注意**：复习内存层次结构
>
> 复习我们当前对 [内存](/courses/cs61c/learn/lec09#内存层级) 的假设：假设有处理器、寄存器和内存。
>

> 理想情况下，人们会希望拥有无限大的内存容量，使得任何特定的……字都能立即可用。……我们……不得不承认，有可能构造一个存储器层次结构，其中每一层的容量都比前一层更大，但访问速度更慢。
> 
> ——《电子计算仪器的逻辑设计初步讨论》（1946）

### 内存墙

尽管硬件性能持续提升，但处理器硬件的改进与内存/设备互连的改进之间仍存在持续且不断扩大的差距（即 **处理器-DRAM 差距**，或简称为 **内存差距**）。[^att] “**内存墙**”[^wulf-mckee] 对许多现代工作负载的性能构成了显著限制，尤其是在 AI 领域。[^arxiv]

[^wulf-mckee]: Wm A. Wulf, Sally A. McKee. "Hitting the Memory Wall: Implications of the Obvious." ACM SIGARCH 1994. DOI: [10.1145/216585.216588](https://dl.acm.org/doi/10.1145/216585.216588)
[^att]:  Maurice Wilkes. "The memory gap and the future of high performance memories." ACM SIGARCH 2001. DOI: [10.1145/373574.373576](https://dl.acm.org/doi/abs/10.1145/373574.373576)
[^arxiv]: Amir Gholami 等. "AI and Memory Wall." IEEE Micro Journal 2024. 扩展版本见 arXiV。DOI: [10.1109/MM.2024.3373763](https://doi.org/10.1109/MM.2024.3373763), [arXiV:2403.14123](https://arxiv.org/abs/2403.14123)

![时间序列图，显示 1980 年至 2010 年的 30 年间处理器速度与 DRAM 访问速度之间不断扩大的性能差距。](/learn/cs61c/assets/caches-intro-graph-processor-dram-gap.webp)

*DRAM 与 CPU 之间的性能差距。*

通过设计 **内存层次结构**，我们可以利用少量高速硬件，而不会使架构成本大幅增加，也不会牺牲数据与存储容量。

### 再探内存层次结构

此前，我们假设内存层次结构只有 **两** 层：寄存器（位于 CPU 上）和内存（DRAM 距离较近，但在单独的芯片上）。现在我们接着进行之前关于内存层次结构的 [讨论](/courses/cs61c/learn/lec09#内存层级)。

此处官方笔记嵌入了另一节的内容（#fig-3-memory-hierarchy），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/caches-intro/>

处理器与内存速度之间的不匹配（即[前面](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-memory-hierarchy)描述的“谨慎探戈”）促使我们增加一个新层级：**内存缓存**，简称 cache。缓存通常与 CPU 位于同一芯片上，并按如下方式融入内存层次结构：

* **大小**：比内存小，但肯定比我们 RISC-V 处理器上的 32 个寄存器大。
* **速度**：使用比 DRAM（用于主存）快得多，但比寄存器慢的硬件。
* **成本**：使用比 DRAM 更昂贵的硬件。

主存之下还有额外的层级：**磁盘**就是一个巨大的层级（字面意义上的巨大）。

> **提示**：内存层次结构的各层包含较低层中数据的副本
> 正如 cache 包含主存中一部分数据的**副本**，主存包含磁盘上数据的**副本**。不同层使用不同方法“同步”这些副本。

+++ {"label": "block-hierarchy-management"}
数据在内存层次结构的不同层级之间以不同方式移动：

* **寄存器与内存**：由编译器管理。加载和存储指令将数据移入和移出。
* **Cache 与内存**：由 cache 控制器硬件管理。我们将描述高层操作，但把实现留到后续课程。
* **内存与磁盘**：由操作系统和特殊硬件通过[虚拟内存](/courses/cs61c/learn/lec36#学习目标)管理，我们稍后讨论这个概念。此外还由程序员/用户通过文件和文件流管理。
+++

总结一下，我们追求的是“非常大且快的内存”这一假象：

* 我们通过使用层次结构让内存变得**快**，其中较高层使用更快、更小且更昂贵的硬件，并且在物理上更靠近处理器。
* 我们通过利用**局部性**原理让内存变得**大**：将“正确的”数据“缓存”到较高层，并委托较低层存储更多数据。最低层包含所有可用数据（不过如今我们不会一直下到磁盘，而是止步于 SSD）。

如有需要，我们回顾 [Jim Gray 的类比](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-memory-hierarchy)，它涉及在寄存器、cache、主存和磁盘上访问数据的时间。

> 此处官方笔记嵌入了另一节的内容（#fig-3-locality），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/caches-intro/>

### 多级 Cache

你可能已经注意到，[内存层次结构图](/courses/cs61c/learn/lec09#内存层级)包含多个标记为 Level 1、Level 2 和 Level 3 的 cache。一台计算机可以有多个 cache，其中每个 cache 都是来自内存层次结构中较低层数据的**副本**。

考虑 Apple 的 A14 仿生芯片，我们在[前面](/courses/cs61c/learn/lec16#学习成果)介绍过它：

> 此处官方笔记嵌入了另一节的内容（#fig-apple-a14），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/caches-intro/>

L2 缓存位于集成电路上，通常与 CPU 相邻。图中标注的 System Level Cache 很可能是三级缓存，由多个 CPU 核心共享。[^system-level-cache]

[^system-level-cache]: 本课程中我们不太讨论 L3 缓存。参见 [Wikipedia](https://en.wikipedia.org/wiki/CPU_cache)。

> **提示**：IMEM 和 DMEM 就是缓存！
>
> L1 缓存通常被嵌入为两部分：**L1i**（指令存储器）和 **L1d**（数据存储器）。它们**正是**我们 [RISC-V 数据通路](/courses/cs61c/learn/lec20#学习成果) 上的 IMEM 和 DMEM 块！

1. **L1 缓存**（L1$[^cash-money]）：通常直接嵌入在 CPU 上，因此上图中未标注。  
    * 大小：数十或数百 [KiB](/courses/cs61c/learn/lec07#学习成果-1)。
    * 命中时间（见 [缓存术语](/courses/cs61c/learn/lec27#学习目标)）：在一个时钟周期或更短时间内完成。
    * 缺失率（见 [缓存术语](/courses/cs61c/learn/lec27#学习目标)）：1-5%
2. **L2 缓存**（L2$）：位于集成电路上，通常与 CPU 相邻。
    * 大小：数十或数百 MiB。
    * 命中时间：几个时钟周期
    * 缺失率：10-20%

[^cash-money]: 用 `$` 表示缓存的记法是伯克利的创新。不是我 :-)

#### 演示

要查看基于 Linux 的机器上存储层次结构中不同组件的大小，我们可以使用 `df` 和 `sysctl`。以下命令是在 Mac OS X 机器上运行的。

要确定**磁盘大小**，请使用 `df`。默认显示以块为单位（例如，行）；使用 `-h` 选项表示 IEC 前缀（二进制），使用 `-H` 选项表示十进制前缀。

```bash
$ df -h
Filesystem        Size    Used   Avail Capacity iused ifree %iused  Mounted on
/dev/disk3s1s1   460Gi    17Gi    38Gi    31%    427k  395M    0%   /
devfs            215Ki   215Ki     0Bi   100%     744     0  100%   /dev
...
$ df -H 
Filesystem        Size    Used   Avail Capacity iused ifree %iused  Mounted on
/dev/disk3s1s1    494G     18G     40G    31%    427k  395M    0%   /
devfs             220k    220k      0B   100%     744     0  100%   /dev
...
```

要确定**缓存大小**和**内存大小**，请使用 `sysctl`。由于此命令会列出系统内核的所有属性，我们将输出通过管道传给 `grep` 以获取所需内容。内存和缓存的默认单位是字节。

```bash
$ sysctl -a | grep hw.memsize
hw.memsize: 25769803776
hw.memsize_usable: 25143640064
$ sysctl -a | grep "hw.l.*size"
hw.l1icachesize: 131072
hw.l1dcachesize: 65536
hw.l2cachesize: 4194304
```

**官方练习（先自己想一想，再展开解答对照）**

在上面的演示中，L2 缓存大小是多少字节？

* **A.** 2 MB
* **B.** 2 MiB
* **C.** 4 MB
* **D.** 4 MiB
* **E.** 4 GB
* **F.** 4 GiB
* **G.** 其他

<details>
<summary>官方解答</summary>


**D**.

$$
\begin{aligned}
4194304 \text{ B} &= 2^{(\log_2{4194304})} \text{ B} = 2^{22} \text{ B} \\
&= 4 \cdot 2^{20} \text{ B} = 4 \text{ MiB}
\end{aligned}
$$

</details>

### 存储

> **注意**：本内容不在考试范围内，但……
>
> 理解本节内容有助于理解你的计算机。

> **注**：🎥 讲座视频：存储
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 28.1 讲 - 操作系统与虚拟内存入门：引言》<https://www.youtube.com/embed/wyIVDnsG8g0>

>

> **注**：🎥 讲座视频：实际 CPU
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 27.4 讲 - 缓存 IV：实际 CPU》<https://www.youtube.com/embed/isEHXkkPtE4>

>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 29.2 讲 - 虚拟内存 I：物理内存与存储》<https://www.youtube.com/embed/MJwBmN8L2Lo>

>

> 🎥 官方讲座视频（YouTube）：《逐步讲解存储与内存层次结构的幻灯片。访问 [原始 Google Slides](https://docs.google.com/presentation/d/1dzVr8fWAnCVh8wSvONkBmx_bPnelngBnay_Mark2vT0/edit?usp=sharing)》<https://docs.google.com/presentation/d/e/2PACX-1vR4TRAAB71WlQqQUetxcAhTBdq7QfT0xqjMlLU-qT0OH5GTiGZEUPqLNrroMw6Dg2ERrOyPfnJHIu2y/pubembed?start=false&loop=false>

文字版即将推出，但不会那么快。目前，请先了解以下技术：

* 缓存使用 SRAM（静态随机存取存储器）。
* 主存储是内存。所用技术是 DRAM（动态随机存取存储器），通常称为 RAM。
* 二级存储是磁盘。所用技术是 SSD（固态硬盘），不过过去磁性磁盘（硬盘）也很常见。

## 平均内存访问时间（AMAT）

### 学习成果

* 定义命中率、命中时间、缺失率和缺失代价。
* 使用平均内存访问时间（AMAT）公式比较多级缓存设计。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 27.3 讲 - 缓存 IV：平均内存访问时间（AMAT）》<https://www.youtube.com/embed/pCZUG0TzwjE>

>

由于性能是采用内存层次结构的主要原因，因此衡量处理命中或缺失所需的时间非常重要。因此，我们在 tab-cache-terminology 中定义以下术语：

| 请求结果 | 比率 | 时间 |
| :-- | :-- | :-- |
| **缓存命中** | **命中率**：在缓存中命中的访问比例。 | **命中时间**：访问缓存内存的时间（延迟），包括判断该访问是命中还是缺失所需的时间。 |
| **缓存缺失** | **缺失率**：1 - 命中率。 | **缺失代价**：用内存层次结构中较低层的对应行替换某一行所需的时间。|

由于缓存更小，并且使用更快的存储部件构建，因此命中时间将远小于缺失代价，而缺失代价包括访问层次结构中下一层所需的时间。

### 平均内存访问时间

命中与缺失时访问数据的时间都会影响性能。设计者有时使用**平均内存访问时间**（AMAT）来比较缓存设计。摘自 P&H 5.4：

> 平均内存访问时间是在同时考虑命中和缺失以及不同访问频率的情况下访问内存的平均时间。

$$

\text{AMAT} = \text{Hit Time} + \text{Miss Rate} \times \text{Miss Penalty}
$$

本课程将使用以下假设：

* 在**缓存缺失**时，取回数据的总时间是命中时间**加上**缺失代价。
* 较低层缓存（例如 L2）的缺失率，是较高层缓存（例如 L1）的缺失中_也_在该较低层缓存中缺失的比例。

**官方练习（先自己想一想，再展开解答对照）**

考虑 fig-amat-l1-only 中的内存层次结构设计：

![表示带有 L1 缓存和处理器的 CPU 的矩形。蓝色箭头显示处理器访问 L1 缓存，以及命中时从 L1 缓存返回。右侧第二个矩形表示 DRAM，当 L1 缓存缺失时，通过绿色访问箭头连接到 CPU 内部的 L1 缓存，其中包括因访问 CPU 框外而产生缺失代价的返回箭头。](/learn/cs61c/assets/caches-intro-amat-l1-only.webp)

*仅含一个 L1 缓存的存储层次结构。*

缓存性能属性：

* L1 命中时间 = 1 个时钟周期
* L1 缺失率 = 5%
* L1 缺失代价 = 200 个时钟周期

平均内存访问时间（AMAT）是多少个周期？

<details>
<summary>官方解答</summary>


使用公式 eq-amat：

$$
\begin{aligned}
\text{AMAT} &= \text{L1 Hit Time} + \text{L1 Miss Rate} \times \text{L1 Miss Penalty} \\
&= 1 + 0.05 \cdot 200 \\
&= 11 \text{ cycles} \\
\end{aligned}
$$

当产生缺失代价时，我们_仍然会产生往返命中时间_。fig-amat-l1-only-tree 说明了这两种情况。


![仅含 L1 缓存的概率树，包含命中和缺失两个分支的 AMAT 计算及其周期代价。](/learn/cs61c/assets/caches-intro-amat-l1-only-tree.webp)

*单层缓存性能分析。95% 的情况下，我们为访问 L1 缓存产生 1 cycle 延迟。5% 的情况下，我们产生 201 cycles 延迟（用于访问 L1 缓存和访问内存）。*



</details>

**官方练习（先自己想一想，再展开解答对照）**

现在，考虑在层次结构中插入一个 L2 缓存，如 fig-amat-l1-l2 所示：

![两级存储层次结构图，包含表示带有内部 L1 缓存的 CPU、L2 缓存和主存（DRAM）的矩形。访问箭头显示：处理器与 L1 缓存之间以 L1 命中时间访问 L1 缓存；L1 与 L2 缓存之间以 L2 命中时间访问 L2 缓存；DRAM 与 L2 缓存之间以缺失代价访问 DRAM。](/learn/cs61c/assets/caches-intro-amat-l1-l2.webp)

*带有 L1 缓存和 L2 缓存的存储层次结构。*

缓存性能属性：

* L1 命中时间 = 1 cycle
* L1 缺失率 = 5%
* L2 命中时间 = 5 cycles
* L2 缺失率 = 15%
* L2 缺失代价 = 200 cycles

平均内存访问时间（AMAT）是多少个周期？

<details>
<summary>官方解答</summary>


基于 [AMAT 假设](#平均内存访问时间)，L2 缓存的缺失率是 L1 缓存缺失中_也_在 L2 缓存中缺失的比例。

我们可以递归地使用公式 eq-amat：

$$
\begin{aligned}
\text{AMAT} &= \text{L1 Hit Time} + \text{L1 Miss Rate} \times \text{L1 Average Miss Penalty} \\
&= \text{L1 Hit Time} + \text{L1 Miss Rate} \times \bigl(\text{L2 Hit Time} + \text{L2 Miss Rate} \times \text{L2 Miss Penalty}\bigr) \\
&= \text{L1 Hit Time} + \text{L1 Miss Rate} \times \bigl(5 + 0.15 \cdot 200\bigr) \\
&= 1 + 0.05 \cdot 35 \\
&= 2.75 \text{ cycles} \\
\end{aligned}
$$

现在，L1 缺失代价包括 L2 命中和 L2 缺失两种情况，如 fig-amat-l1-l2-tree 所示。


![两级 AMAT 概率树，先按 L1 命中-缺失以 95% 命中率分支，再按 L2 命中-缺失以 85% 命中率分支。该树还计算访问缓存产生的延迟时间。](/learn/cs61c/assets/caches-intro-amat-l1-l2-tree.webp)

*两层缓存性能分析。95% 的情况下，我们为访问 L1 缓存产生 1 cycle 延迟。5% 的情况下，我们缺失 L1 缓存。在此 L1 缺失情形中，85% 的情况下我们产生 6 cycles 延迟（用于访问 L1 和 L2 缓存）。15% 的情况下我们产生 206 cycles 延迟（用于访问 L1 缓存、L2 缓存和内存）。*


</details>

L1 和 L2 缓存设计的速度是仅 L1 缓存设计的 **4 倍**！

> **提示**：为什么 L2\$ 的缺失率（通常）高于 L1\$ 的缺失率？
>
> L2 缓存往往只接收到“困难”的内存访问（即在 L1 缓存中缺失的访问）。[^mem-access-patterns] 换句话说，L1 缓存处理大多数具有时间局部性的数据的内存访问模式。L2 缓存提供更好的空间局部性以降低缺失率。然而，由于 L1 缓存数据是 L2 缓存数据的子集，如果内存访问模式在许多不同地址之间跳转，L2 缓存仍然会缺失。
>
> [^mem-access-patterns]: Hashemi et al. "Learning Memory Access Patterns." 2018 [arXiV:1803.02329](https://arxiv.org/abs/1803.02329)
>

### 预览：缓存优化

我们提到过，AMAT 用于比较缓存设计。对 AMAT 的关键性能影响因素是 **缺失率**。这可以在多个程序基准测试中测量，每个基准测试具有不同的内存访问模式。

在本节中，我们看到了一种通过引入 **多级缓存** 来降低缺失代价从而优化缓存性能的方法。

在本章中，我们将介绍缓存设计的关键原则。然后，在牢记这些设计原则的情况下，我们重新审视用于提高缓存性能的基本优化技术。

<!--

To optimize cache performance:

1. Introduce multilevel caches to reduce miss penalty. We just saw this.
1. Get a larger cache. This is limited by cost and physical technology capabilities. Furthermore, bigger caches are slower. We would love for higher caches (like L1 cache) to have a hit time of less than the cycle time.
1. Place lines of the cache in a way that maximizes temporal and spatial locality as needed for the average program.
    1. Larger cache line size to reduce miss rate, but can increase the miss penalty.
    1. Higher associativity to reduce miss rate, but can increase hit time.¡ 

The last group of techniques is the core of **cache design** and placement policies. Up next!
-->

## 总结

### 结论$\dots$

#### AMAT（平均内存访问时间）

回想一下，AMAT 代表平均内存访问时间。这是衡量缓存系统性能的一种方式。AMAT 的公式是：

$\text{AMAT} = (\text{Hit Time}) + (\text{Miss Rate}) * (\text{Miss Penalty})$

<!--
In a multi-level memory hierarchies (e.g. multi-level caches), we can separate miss rates into two types that we consider for each level.

* **Global**: Calculated as the number of accesses that missed at that level divided by the total number of accesses **to the memory system**.
* **Local**: Calculated as the number of accesses that missed at that level divided by the total number of accesses **to that memory level**.
-->

### 教材阅读

P&H 5.1-5.4, 5.8, 5.9, 5.13

### 其他参考资料

* [缓存流程图](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/caches.pdf)

Ketrina (Yim) Thompson 的精美插图：[CS Illustrated](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2009/EECS-2009-79.html) 缓存讲义

* [缓存基础](https://csillustrated.berkeley.edu/PDFs/posters/cache-1-basics-poster.pdf)
* [缓存相联度](https://csillustrated.berkeley.edu/PDFs/posters/cache-3-associativity-poster.pdf)
* [缓存缺失](https://csillustrated.berkeley.edu/PDFs/posters/cache-2-misses-poster.pdf)

### 练习

**官方练习（先自己想一想，再展开解答对照）**
**判断正误**：如果一份数据同时存在于缓存和内存中，从缓存读取它比从内存读取更快。

<details>
<summary>官方解答</summary>

**正确。** 缓存比内存更小、更快。

</details>