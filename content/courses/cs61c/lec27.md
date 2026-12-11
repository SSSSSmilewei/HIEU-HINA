> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 缓存术语

### 学习目标

* 解释缓存如何利用时间局部性和空间局部性。
* 跟踪带缓存的内存访问。
* 熟悉关键的缓存术语：缓存命中、缓存缺失、块（缓存行）、标记。

> **注**：🎥 讲座视频：局部性、设计与管理
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 24.4 讲 - 缓存 I：局部性、设计与管理》<https://www.youtube.com/embed/xrCp6DKazuk>

>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 25.3 讲 - 缓存 II：缓存术语》<https://www.youtube.com/embed/lGp8FK1NW_k>

>

### 局部性原理

我们如何营造出一种既能快速访问又容量很大的内存假象？摘自 P&H 5.1：

> 正如你不需要以相同概率一次性访问图书馆中的所有书籍一样，程序也不会以相同概率一次性访问它的所有代码或数据。否则，就不可能让大多数内存访问都很快，同时又在计算机中拥有大容量内存，就像你不可能把所有图书馆书籍都放在书桌上，同时还能快速找到想要的书一样。

缓存是存储层次结构的基础。它们包含来自主存的**一部分数据的副本**。[^earlier]

[^earlier]: This detail was discussed [earlier](#sec-library) but is always worth repeating.

> **提示**：局部性原理
>
> 缓存基于**时间局部性和空间局部性**的原理工作。
>
> * **时间局部性**：如果某个数据项被引用，它很可能很快会再次被引用。
> * **空间局部性**：如果某个数据项被引用，地址相近的数据项很可能很快会被引用。

| 属性 | 时间局部性 | 空间局部性 |
| :--- | :--- | :--- |
| 思想 | 如果我们现在使用它，很可能很快还会想再次使用它。 | 如果我们使用某块内存，很可能很快会使用相邻的块。 |
| 图书馆类比 | 我们借另一本书时，会把一本书放在书桌上。 | 如果我们借出一本参考书的第 1 卷，那么顺便也会借出第 2 卷。图书馆把同一主题的书放在同一书架上，以提高空间局部性。 |
| 内存 | 如果一个内存位置被引用，那么它很可能很快会再次被引用。因此，将最近访问过的数据项放在更靠近处理器的位置。 | 如果一个内存位置被引用，地址相近的位置很可能很快会被引用。将由连续字组成的**块**移到更靠近处理器的位置。 |

### 关键缓存术语

摘自 [Wikipedia](https://en.wikipedia.org/wiki/CPU_cache)：

> 数据在内存与缓存之间以固定大小的块传输，这些块称为缓存行或缓存块。当缓存行从内存复制到缓存中时，会创建一个缓存条目。缓存条目将包含复制的数据以及所请求的内存位置（称为标记）。

内存是**按字节寻址的**，这意味着内存中的每个字节都有一个内存**地址**。这与我们[之前](#sec-address-space)的内存概念相同。与内存一样，缓存需要按内存地址查找数据（见[下文](#sec-cache-memory-access)）。然而，由于存储容量有限，缓存现在不再能访问整个内存地址空间。

因此，缓存中的每个条目需要跟踪（至少）**两**条信息：

1. **缓存块**（也称为**块**或**缓存行**）[^block-vs-line] 是从内存复制到缓存的数据单位。块是可在主存与缓存之间传输的最小内存单位。复制 _一行_ 数据（而不是仅复制一个字或一个字节）有助于我们利用**空间局部性**。

    每个块在缓存中都有自己的条目。

1. **标记**：与块中数据相关联的地址。

    摘自 P&H 5.3：“**标记**是用于内存层次结构的表中的字段，包含识别该层次结构中关联的[行]是否对应于所请求的[字或字节]所需的地址信息。”

    每个缓存条目都有自己的标记。因此，每个块都与一个标记相关联。

[^block-vs-line]: 文献中对于将缓存与主存之间传输的数据单位称为“块”还是“行”并不一致。两种说法都会出现。除引用来源外，我们将尽量使用“块”。

与大小相关的术语：

* **块大小**（也称为**行大小**）是此块中存储的数据字节数。缓存中的每个块都具有相同的块大小。为了利用空间局部性，缓存通常具有大于一个字的块大小。
* **容量**是缓存的大小，以字节为单位。

> **注意**：缓存大小/容量
>
> 摘自 [Wikipedia](https://en.wikipedia.org/wiki/CPU_cache)：
> > 缓存的“大小”是它能够容纳的主存数据量。该大小可按每个数据块中存储的字节数乘以缓存中存储的块数来计算。（标记、[以及其他元数据]位不计入该大小[^practice]，尽管它们确实会影响缓存的物理面积。）
>
> 对于 Apple M1 芯片[^m1-line]：
>
> * L1 缓存为 128 KiB，8 路[组相联](#sec-set-associative)，块大小为 64 字节。
> * L2 缓存为 12 MiB，12 路[组相联](#sec-set-associative)，块大小为 128 字节。
>
> [^m1-line]: 来源：[GoFetch](https://gofetch.fail/)。
>
> [^practice]: 参见 Sadler 等人，ICCD 2006 中的大小比较。DOI：[10.1109/ICCD.2006.4380862](https://doi.org/10.1109/ICCD.2006.4380862)
>
> 在本课程中，当我们说 32B 缓存时，我们指的是能够存储来自内存的 32 字节**数据**的缓存，即 32 =（块数）x（行大小）。
>
> [^metadata]: 标记、有效位、脏位等。将在[下一章](#sec-fully-associative)中讨论。 
>

### 有缓存与无缓存时的内存访问

当访问 load 或 store 指令时，处理器会从内存层次结构中**请求**特定地址的数据。在本小节中，我们将对比有缓存和无缓存时这种内存访问的工作方式。请在下面两张卡片之间切换。

**【带缓存的计算机布局】**

![冯·诺依曼式计算机布局：处理器块通过读/写信号和地址连接到缓存，然后再连接到完整内存。内存块右侧还通过 I/O 内存接口连接到独立的输入和输出。](https://notes.cs61c.org/content/caches-ii/images/von-neumann-cache.jpg)

*插入到[前面小节](#sec-architecture-elements)的基本计算机布局中的缓存。*

**【不带缓存的计算机布局】**

> 此处官方笔记嵌入了另一节的内容（#fig-von-neumann），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/caches-ii/>

考虑 load word 指令 `lw t0 0(t1)`。假设寄存器 `t1` 保存 `0x12F0`，并且从内存地址 `0x12F0` 开始的那个字为 `1234`。

**【带缓存的访存】**

**带缓存**的访存：

1. 处理器将地址 `0x12F0` 发送到缓存
1. 缓存检查是否存在地址为 `0x12F0` 的数据副本

    1. (2a) 如果**缓存命中**（找到匹配）：缓存读取 `1234`
    2. (2b) 如果**缓存缺失**（没有匹配）：缓存将地址 `0x12F0` 发送到内存

        1. (2b(i)) 内存读取带有 `1234` 的块（即该块包含地址 `0x12F0` 处的数据）
        1. (2b(ii)) 内存将带有 `1234` 的块发送到缓存
        1. (2b(iii)) 缓存替换某个块，以存储带有 `1234` 的新块
        1. (2b(iv)) 缓存读取 `1234`
1. 缓存将 `1234` 发送到处理器
1. 处理器将 `1234` 加载到寄存器 `t0`

**【不带缓存的访存】**

**不带缓存**的访存：

1. 处理器将地址 `0x12F0` 发送到内存
1. 内存在地址 `0x12F0` 处读取 `1234`
1. 内存将 `1234` 发送到处理器
1. 处理器将 `1234` 加载到寄存器 `t0`

当存在缓存时，一次访存可能发生两种情况：

* **缓存命中**：你要查找的数据在缓存中。从缓存中取出该数据并将其送到处理器。
* **缓存缺失**：你要查找的数据不在缓存中。转到内存层次结构中更低的一层查找该数据，将该数据放入缓存。然后，将该数据送到处理器。

### 缓存温度

我们进行缓存设计的目标是在一系列工作负载下实现时间局部性和空间局部性。我们借用气候术语来描述缓存性能：

* **冷**：缓存是“空”的。[^empty-analogy]
* **升温**：缓存正在填入我们希望之后会再次访问的值。
* **暖**：缓存正在发挥作用，命中率相当不错。
* **热**：缓存运行得非常好，命中率很高。

[^empty-analogy]: 缓存永远不可能真正“空”。相反，相对于当前运行的程序，块有时可能包含垃圾数据。我们将在[下一节](#sec-valid-bit)中讨论这一点。

### 内存层次结构的四个问题

本节改编自 Patterson 和 Hennessy 的 _Computer Architecture: A Quantitative Approach_，第五版，2012 年，附录 B。

> **注**：缓存设计策略
>
> 缓存设计有四个高层次问题。我们将其中的三个称为**策略**：
>
> 1. **放置策略**：块（即行）可以放在缓存中的哪里？这个块（即行）可以与哪个缓存条目相关联？
> 1. **识别**：如果块（即行）在缓存中，如何找到它？识别与放置策略密切相关。
> 1. **替换策略**：发生缺失时应该替换哪个块（即行）？
> 1. **写策略**：写操作发生时会发生什么？

这些问题的答案有助于我们理解缓存的不同权衡（甚至内存层次结构其他层次的权衡，正如我们将在后续章节中看到的那样）。我们会在每个示例中提出这四个问题。我们首先介绍放置策略：

* [全相联缓存](#sec-fully-associative)
* [组相联缓存](#sec-set-associative)
* [直接映射缓存](#sec-direct-mapped)

## 全相联缓存

### 学习成果

* 使用术语描述如何在全相联缓存中查找一个块：地址、标记和偏移量。
* 解释为什么缓存设计需要有效位。
* 比较不同的块替换策略：LRU、FIFO 和随机。
* 比较两种写策略：直写和写回。用脏位优化后者。
* 对于给定的内存访问模式，判断每次内存访问是缓存命中还是缓存缺失。

> **注**：🎥 讲座视频：全相联
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 26.3 - Caches III: Fully Associative Caches》<https://www.youtube.com/embed/-7TxNYUeFng>

>

> **注**：🎥 讲座视频：块替换
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 25.3 - Caches IV: Block Replacement with Example》<https://www.youtube.com/embed/a-ejTer1Ijg>

>
> 到 7:00 为止。该示例假定你熟悉组相联缓存，这是一种放置策略，我们会在[后续章节](#sec-set-associative)中讨论。
>

> **注**：🎥 讲座视频：写操作
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 25.3 - Caches III: Writes, Block Sizes, Misses》<https://www.youtube.com/embed/DiH8xtQeCJA>

>
> 直到 13:00
>

> **注**：🎥 讲座视频：块大小
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 25.3 - Caches III: Writes, Block Sizes, Misses》<https://www.youtube.com/embed/DiH8xtQeCJA>

>
> 直到 22:45
>

我们如何设计缓存？[来自前面](#sec-cache-terminology)：

> 此处官方笔记嵌入了另一节的内容（#sec-cache-design-policy），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/caches-ii/>

在本节中，我们介绍**全相联缓存**，并借助它来讨论一个详细示例以及替换策略与写策略之间的权衡。

### 放置策略

> **注**：_全相联_ 放置策略
>
> 一个块可以放置在缓存的任意条目中。
>

**相联度** 指的是某个特定数据块可以关联到的可能条目。

### 识别

我们如何确定某个内存地址是否 **缓存命中**？换句话说，我们如何知道特定内存地址处的数据能否从缓存中的某个块访问到？摘自 _Computer Organization: A Quantitative Approach_ 附录 B.1：

> 缓存在每个块帧上都有一个地址标记，用于给出块地址。对每个可能包含所需信息的缓存块的标记进行检查，看它是否与来自处理器的块地址匹配。通常，所有可能的标记都会并行搜索，因为速度至关重要。

这段话里有很多内容。[^block-description] 我们首先探讨内存地址与缓存条目标记之间的关系。然后解释我们如何确定缓存命中。

[^block-description]: 这里，“block frame”指的是缓存条目本身，“block”是数据单元，而“block address”是表示该块最低有效字节的内存地址的内容。我们将在[下一节](#sec-block-address)中更正式地定义“block address”。

#### 标记与偏移量

我们希望将块连接到 fig-fa-intro 所示的缓存中，该缓存是一个具有 4B 块的 16B 全相联缓存，并将其连接到 fig-fa-address 中的 12-bit 内存地址。我们通过将地址分成两部分来做到这一点：**标记**和**偏移量**。

![显示 16-byte 全相联缓存的标记和数据的缓存表。四条缓存行中的每一条都有唯一的标记。第一条缓存行的字节 3 被高亮显示，展示以偏移量 3 访问该标记的结果。](https://notes.cs61c.org/content/caches-ii/images/fa-intro.png)

*16B 全相联缓存中用于 12-bit 内存地址的缓存标记和偏移量。第一个条目的块中的字节，其内存地址的最高 10 位相同：`0b0100001111`，即 `0x10F`，也就是标记。因此第一个块中最高有效字节的地址是 `0x43F`。*

![全相联缓存的内存地址字段划分，仅分为标记和块偏移量字段。标记占据第 11 位到第 2 位，偏移量占据第 1 位到第 0 位。](https://notes.cs61c.org/content/caches-ii/images/fa-address.png)

*对于全相联缓存，内存地址被分成两个字段：标记和偏移量。对于 fig-fa-intro 中的块，12-bit 内存地址被分成 10-bit 标记和 2-bit 偏移量。*

那么，什么是**标记**？回想一下，每个数据块中的所有字节都来自内存的同一区域。它们的地址会共享一组相同的高位。在像 fig-fa-intro 这样的**全相联缓存**中，所有这些高位都放入与每个块关联的**标记**中。

那么**偏移量**呢？内存按字节寻址，因此给定块中的每个字节都会有不同的内存地址。给定块中字节的内存地址不会在高位（标记）上变化，而是在最低位上变化。**偏移量**是描述这种变化所需的地址部分。

> **提示**：快速检查
>
> 重新回顾 fig-fa-address 中的地址部分与 fig-fa-intro 中的 16B 全相联缓存（具有 4B 块）之间的关系。
>
> 1. 块大小是多少字节？
> 1. 所有块的总数据容量是多少字节？
> 1. 如果我们的内存空间是 $2^{12}$ bytes，则我们有 12-bit 地址。这个地址应保留多少位用于偏移量？
> 1. 仍然假设是 12-bit 地址，这个地址应保留多少位用于标记？

> **注**：解答
>
> 1. **4 字节**。块大小（又称行大小）是每个块的字节数。在 fig-fa-intro 中，每个缓存条目的块中有一“行”4 字节的数据。
> 1. **16 字节。** 数据容量是所有块中的字节总数。fig-fa-intro 显示了 4 个块，每个块大小为 4 字节。
> 1. 偏移量标识从给定块中访问数据时的字节偏移量。要对给定块中的 4 个字节逐一“索引”，我们需要 $\log_2{(\text{block size})}$ = **2 位**。
> 1. 每个缓存条目的标记将该块中的数据与特定（一组）地址关联起来。这些地址集合的偏移量（低 2 位）可能不同，但会共享相同的标记。因为我们的玩具示例使用 12 位内存地址，对于这个全相联缓存，我们的标记为（\# 地址位数）-（\# 偏移量位数）= **10 位**。

> **注**：关于 fig-fa-intro 的更多解释
>
> 考虑第一个缓存块（标记为 `0x10F`）的四个字节各自的地址：
>
> * 最低有效字节（fig-fa-intro 缓存第一个块中最右侧的字节）的字节偏移量为 `0b00`。我们通过在偏移量前添加 10 位标记 `0x10F` 来重构内存地址，得到 `0b01 0000 1111 00`，即 `0x43C`。
> * 次低有效字节的偏移量为 `0b01`。在前面添加相同的 10 位标记 `0x10F`，得到 `0b01 0000 1111 01`，即 `0x43D`。
> * 次高有效字节的偏移量为 `0b10`。二进制地址为 `0b01 0000 1111 10`，即 `0x43E`。
> * 最高有效字节（fig-fa-intro 缓存第一个块中最左侧且高亮的字节）的偏移量为 `0b11`。二进制地址为 `0b01 0000 1111 11`，即 `0x43F`。
>

#### 有效位

必须有一种方法知道某个缓存块没有有效信息。例如，在启动程序时，缓存必然没有该程序的有效信息。最常见的做法是在标记中添加一个指示符（即 **标志**），用于说明缓存中的每个条目对于这个特定程序是否有效。

**有效位**指示该块的标记是否有效。如果有效位被置位（`1`），则该标记指向一个有效的内存地址。如果未置位（`0`），我们不应与该标记匹配（即使标记位碰巧匹配）。

![所有有效位均未置位且全部 16 字节数据为空的冷全相联缓存表。](https://notes.cs61c.org/content/caches-ii/images/fa-valid.png)

*fig-fa-intro 中全相联缓存的[冷](#sec-cache-temperatures)快照，其中所有块的有效位均未置位（即置为 `0`）。我们在表格可视化中将有效位展示为额外的一列元数据。[^valid-hardware]*

[^valid-hardware]: 摘自 _Computer Organization: A Quantitative Approach_，附录 B.1：“……在标记中添加一个 _有效位_，以说明该条目是否包含有效地址。”

### 演练：预热全相联缓存

下面的动画逐步展示了对 12-bit 地址空间的五次内存访问，这些访问发生在我们块大小为 4B 的 16B 全相联缓存上。假设缓存一开始处于 [cold](#sec-cache-temperatures) 状态，就像 fig-fa-valid 中那样。

> 🎥 官方讲座视频（YouTube）：《逐页讲解本节全相联缓存热身练习的幻灯片。访问[原始 Google Slides](https://docs.google.com/presentation/d/1NxTminubfgSHzH2S_N7SxTyquI5B4QidA8b6W4mnRlU/edit?usp=sharing)》<https://docs.google.com/presentation/d/e/2PACX-1vQU9l8AzNd5IkR1OUoqNtUygI4anobQJsrXgAXObfGH_eoSDy3iCIVqHMtZE8p-TvSI06dUoLIb8Y-z/pubembed?start=false&loop=false>

*预热全相联缓存。*

目前为简单起见，如果遇到缓存缺失，我们就从内存中将新块加载到一个无效缓存项中。我们将在[下一节](#sec-cache-replacement-policy)中讨论_块替换策略_。

> **注**：1. Load byte @ `0x43F`。缓存缺失。
>
> 地址 `0x43F` 的二进制表示：`0b0100 0011 1111`
>
> * 标记：`0b0100001111`，或 `0x10F`
> * 偏移量：`0b11`
>
> 1. **缓存缺失**。缓存中没有有效标记与 `0x10F` 匹配。
> 1. **访问存储层次结构的下一层**。将从内存中起始于 @ 地址  @ `0x43C` 的一个块大小的数据加载到选定的缓存条目中。写入标记 `0x10F`。标记有效位。
>
>     空间局部性：即使我们只读入一个字节，从内存加载时也会加载整个缓存块（此处为 4B），其中该块中的所有数据字节共享同一个标记，因为它们来自内存的同一区域：
>
>     * 块中最低有效字节（偏移量 `0b00`）位于内存地址 `0x43C`（`0b0100 0011 1100`）
>     * 块中最高有效字节（偏移量 `0b11`）位于内存地址 `0x43F`（`0b0100 0011 1111`）
>
> 1. **读取**。读取缓存块中偏移量为 `0b11` 处的字节（即块中的最高有效字节），并返回给处理器。

> **注**：Load byte @ `0x5E2`。缓存缺失。
>
> 地址 `0x5E2` 的二进制：`0b0101 1110 0010`
>
> * 标记：`0b0101111000`，或 `0x178`
> * 偏移量：`0b10`
>
> 1. **缓存缺失**。缓存中没有有效标记与 `0x178` 匹配。
> 1. **访问内存层次结构的较低层**。将从地址 `0x5E0`（`0b0101 1110 0000`）开始的一个缓存块大小的数据从内存加载到选定的缓存条目中。写入标记 `0x178`。置有效位。
> 1. **读取**。读取块中偏移量为 `0b10` 处的字节，并返回给处理器。

> **注**：3. Load word @ `0x824`。缓存缺失。
>
> 地址 `0x824` 的二进制表示：`0b1000 0010 0100`
>
> * 标记：`0b1000001001`，或 `0x209`
> * 偏移量：`0b00`
>
> 1. **缓存缺失**。缓存中没有有效标记与 `0x209` 匹配。
> 1. **访问内存层次结构的下一层**。将起始于 @ `0x824` 的四个字节数据（`0b1000 0010 0100`）加载到缓存条目中。写入标记 `0x209`。标记有效位。
> 1. **读取**。读取缓存块中偏移量为 `0b00` 处的**字**，并返回给处理器。

> **注**：4. Load byte @ `0x5E0`。缓存命中。
>
> 地址 `0x5E0` 的二进制表示：`0b0101 1110 0000`
>
> * 标记：`0b0101111000`，或 `0x178`
> * 偏移量：`0b00`
>
> 1. **缓存命中**。请求的标记 `0x178` 与一个**有效**缓存标记匹配。
> 1. **读取**。读取缓存块中偏移量 `0b00` 处的字节，并返回给处理器。

> **注**：5. Load byte @ `0x524`。缓存缺失。
>
> 地址 `0x524` 的二进制表示：`0b0101 0010 0100`
>
> * 标记：`0b0101001001`，或 `0x149`
> * 偏移量：`0b00`
>
> 1. **缓存缺失**。缓存中没有有效标记与 `0x149` 匹配。
> 1. **访问内存层次结构的下一层**。将从地址 `0x524`（`0b0101 0010 0100`）开始的一个缓存块大小的数据从内存加载到选中的缓存项中。写入标记 `0x149`。置有效位。
> 1. **读取**。读取缓存块中偏移量 `0b00` 处的字节，并返回给处理器。

在这些**五次内存访问**中：

* 前三次内存访问是缓存缺失，会带来主存访问的高昂延迟。
* 第四次内存访问是缓存命中，因此不会发生主存访问。
* 最后一次内存访问也是缓存缺失。

### 替换策略

在前五次内存访问之后，我们的全相联缓存已达到容量上限（即“满”，因为所有缓存项都有效），如图 fig-fa-full 所示。

![一系列访问后的全相联缓存状态，显示所有缓存项均已被占用。全部四行的有效位均为开启状态，并具有唯一标记。](https://notes.cs61c.org/content/caches-ii/images/fa-full.png)

*在[上文](#sec-fa-walkthrough)所描述的五次内存访问之后，我们的小型全相联缓存已满。*

**替换策略**定义了缓存控制器在缓存缺失时如何确定替换哪个缓存块。对于全相联缓存，替换策略有几种选择。

一种自然的替换策略称为**最近最少使用**，简称 **LRU**。摘自 _Computer Organization: A Quantitative Approach_ 附录 B.1：

> 为了降低丢弃不久后需要的信息的可能性，会记录对块的访问。依靠过去预测未来，被替换的块是未被使用时间最长的块。LRU 依赖于局部性的一个推论：如果最近使用过的块很可能再次被使用，那么一个很好的淘汰候选就是最近最少使用的块。

> **提示**：快速检查
>
> 根据[上文](#sec-fa-walkthrough)描述的五次内存访问，在 fig-fa-full 中哪个块是最近最少使用的？
>

> **注**：解答：可能的 LRU 实现
>
> 答案：标记为 `0x10F` 的块。
>
> 一种方法是盯着这些内存访问，直到你弄明白。另一种可能的算法是给每个块分配一个跟踪访问历史的编号。每次内存访问时，如果标记有效且匹配（或者在缓存缺失后，更新后的标记匹配），就把该编号重置为零；如果标记有效但不匹配，就把该编号加一。具有这种编号中 _最高_ 值的条目[^ties]就是**最近最少**使用的。
>
> [^ties]: 用某种合理方式打破平局，例如随机。
>
> 1. 加载字节 @ `0x43F`。标记 `0x10F` 为 0。
> 2. 加载字节 @ `0x5E2`。标记 `0x10F` 为 1，`0x178` 为 0。
> 3. 加载**字** @ `0x824`。标记 `0x10F` 为 2，`0x178` 为 1，`0x209` 为 0。
> 4. 加载字节 @ `0x5E0`。标记 `0x10F` 为 3，`0x178` 为 0，`0x209` 为 1。
> 5. 加载字节 @ `0x524`。标记 `0x10F` 为 4，`0x178` 为 1，`0x209` 为 2，`0x149` 为 0。
>
> 编号最高的标记是 `0x10F`。

> 🎥 官方讲座视频（YouTube）：《本节中逐步讲解全相联缓存替换策略的幻灯片。访问[原始 Google Slides](https://docs.google.com/presentation/d/1vHYBxCYjtFT8vSbVFioz_o1K4T2e0mNykhJ89-yactQ/edit?usp=sharing)》<https://docs.google.com/presentation/d/e/2PACX-1vQZlQhRUK7d3f5-2SHQnPPSsyHFmG2xZ5hgEr5p8PyNZLKBl7zVK8UojiqD6OipYsRVa5v7t-ChQjT7/pubembed?start=false&loop=false>

*采用最近最少使用（LRU）替换策略的全相联缓存。*

> **注**：6. 加载字节 @ `0x972`。缓存缺失。
>
> 地址 `0x972` 的二进制表示：`0b1001 0111 0010`
>
> * 标记：`0b1001011100`，或 `0x25C`
> * 偏移量：`0b10`
>
> 1. **缓存缺失**。缓存中没有有效标记与 `0x25C` 匹配。
> 1. **访问内存层次结构的下一层**。选择最近最少使用的条目（标记 `0x10F`）。用从地址 `0x970`（`0b1001 0111 0000`）开始的内存中一个块大小的数据替换其块。写入标记 `0x25C`。置有效位。
> 1. **读取**。读取缓存块中偏移量 `0b10` 处的字节并返回给处理器。

常见的替换策略：[^lifo]

1. **最近最少使用（LRU）**：选择最近最少使用的块进行替换。
1. **随机**：随机选择一个块进行替换。
1. **先进先出（FIFO）**：选择_最旧_的块进行替换（即使最旧的块最近刚被使用过）。一个队列（使用数据结构中的术语）。

虽然替换策略的实现超出了本课程的范围，但我们注意以下几点：

* LRU 会带来显著的硬件成本，因为 cache 必须跟踪访问历史。
* FIFO 是对 LRU 的合理近似，且不会增加太多额外硬件。[^fifo]
* 随机替换会将替换均匀分布到整个 cache 中，因此当工作负载具有较低的时间局部性时，该策略效果出奇地好。

[^lifo]: Some of you may be wondering: Why not Most Recently Used (MRU)? Why not last in, first out (LIFO)? While LIFO approximates MRU, both of these policies go entirely against the idea of temporal locality and are consequently a bit silly.

[^fifo]: Again, the implementation of a FIFO replacement policy is out of scope. Read _Computer Organization: A Quantitative Approach_ Appendix B.1 for more details.

| 特性 | LRU | FIFO | Random |
| :-- | :-- | :-- | :-- |
| **描述** | 替换最长时间未被使用的条目 | 替换组（队列）中最旧的块 | 替换随机块 |
| **实现** | 为每个 cache 块使用位计数器；参见 [快速检查](#sec-lru-implementation) | FIFO 队列或类似近似 | 抛一枚比喻意义上的硬件硬币 |
| **优点** | 时间局部性 | 对 LRU 的合理近似 | 易于实现 |
| **缺点** | 跟踪访问历史的复杂硬件 | – | 如果工作负载利用高时间局部性，则效果很差 |

### 写策略

到目前为止，我们只关注了使用 load 指令进行的内存**读取**。但 store 指令呢？它们会**写入**内存中的数据。

回想一下，缓存块是较低层级中数据的**副本**：

> 此处官方笔记嵌入了另一节的内容（#sec-memory-hierarchy-copy），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/caches-ii/>

使用缓存时，如果修改了数据，我们需要确保主存最终会与缓存保持同步。
写入缓存时有两种基本选择：

1. **直写**：信息既写入缓存中的块，_也_写入较低层级主存中的对应位置。
1. **写回**：信息只写入缓存块。被修改的缓存块**只有**在被替换时才会写回较低层级的主存。

为了实现写回，我们进一步注意到，在替换时只需要将_被修改的_块写回主存。这减少了缺失代价。为了降低替换时写回块的频率，为每个缓存项使用一个**脏位**。

* 如果脏位被置位（`1`），说明该块在缓存中已被修改。当发生缺失并替换该块时，将该块写回主存。
* 如果脏位未被置位（`0`），说明该块未被修改（“干净”）。当发生缺失并替换该块时，不需要写回，因为在较低层级的主存中可以找到与缓存相同的信息。

fig-fa-wb 动画演示了采用写回策略的全相联缓存，其中使用了脏位

> 🎥 官方讲座视频（YouTube）：《本节详细介绍全相联缓存写策略的幻灯片。访问[原始 Google Slides](https://docs.google.com/presentation/d/15Nz0bRbUMH1EW45UmeayDK5D_D8eLSKCBL-CvlEjvls/edit?usp=sharing)》<https://docs.google.com/presentation/d/e/2PACX-1vSBzBoel_J30XSTEfEQJDsk1OjVQ-Jnii6At7ZyqDKed1wADBar24FT5vhoT92bKNfIsKh5XVwz5rqc/pubembed?start=false&loop=false>

*写回，带脏位动画。*

> **注**：7. 存储字节 @ `0x524`。缓存命中。
>
> 地址 `0x524` 的二进制表示：`0b0101 0010 0100`
>
> * 标记：`0b0101001001`，或 `0x149`
> * 偏移量：`0b00`
>
> 1. **缓存命中**。请求的标记 `0x149` 与一个**有效**的缓存标记匹配。
> 1. **写**。在偏移量 `0b00` 处的缓存块中写入字节。设置脏位。
>
> 在这个写回缓存中，这次内存访问不会引起块替换（因为这是一次缓存命中）。因此不会写入内存。

| 特性 | 直写 | 写回 |
| :-- | :-- | :-- |
| **描述** | 同时写入缓存和内存 | 写入缓存。仅当块被替换时才写回内存。 |
| **实现** | 简单 | 更复杂 |
| **与内存“同步”？**[^coherency] | 是 | 否。有时缓存会拥有数据的最新副本。 |
| **优化** | – | 包含**脏位**，以便只写回已修改的块。 |
| **写操作的命中时间** | 每次对缓存块的写操作也需要写入内存。更长。 | 对同一缓存块内的多次写操作只需要一次写入内存（后者仅在替换时发生）。更快。 |
| **缺失代价** | “读”缺失很快，并且绝不会导致写入内存。更短。 | “读”缺失的时间可变，因为如果要替换的块是脏的，可能还需要写入内存。平均更长。 |
| **AMAT** | 更长 | 更短 |

[^coherency]: Also known as data coherency, or cache coherency.

我们应该使用哪种写策略？这取决于内存层次结构的层级。我们稍后在讨论虚拟内存时会进一步讨论这一点。

最后说明：幸运的是，大多数缓存访问是**读**，而不是**写**。读操作在缓存访问中占主导（所有指令访问都是读；此外，大多数指令写入寄存器，而不是内存）。可以在读取并比较标记的同时从缓存中读取一个块。不幸的是，对于写操作，在检查标记以确定该地址是否命中之前，不能开始修改块。尽管如此，处理器不必等待写操作完成，并且可以在这段时间内开始执行其他指令（考虑我们五级流水线的 `MEM` 阶段）。

### 演练总结

在本节中，我们逐步分析了一个针对 12 位地址空间的缓存设计，该设计具有以下特性：

* 块大小：4B
* 容量：16B
* 放置策略：全相联
* 替换策略：最近最少使用
* 写策略：写回

![完整设计表，展示了一个全相联缓存的示例。缓存中的四行每一行都有一个有效位、脏位、LRU 值、标记和四个数据字节。](https://notes.cs61c.org/content/caches-ii/images/fa-all.png)

*本节示例中所述全相联缓存的设计。*

缓存“元数据”：

* 标记：10 位
* 有效位
* LRU 硬件（例如，一个计数器）
* 脏位（用于优化写回）

#### 块大小与性能

在我们这个块大小为 4B 的小型缓存中，读取一个字等同于读取整个块，但在实际中，块由多个字组成（例如，每块 16 或 32 个字）。

来自 P&H 5.3：“使用更大的块可以利用空间局部性：它降低缺失率，并通过减少缓存中标记存储量相对于数据存储量的比例来提高缓存硬件的效率。尽管更大的块大小会降低缺失率，但它也可能增加缺失代价。如果缺失代价随块大小线性增加，那么更大的块很容易导致更低的性能。”

### 全相联：硬件与性能

全相联缓存采用最灵活的放置策略，这也是在硬件中实现成本最高的策略。来自 P&H 5.4：

> 为了使[在全相联缓存中查找一个块]变得可行，该查找通过与每个条目关联的比较器并行完成。这些比较器显著增加了硬件成本，实际上使得全相联放置仅对块数量较少的缓存可行。

如图 fig-fa-hardware 所示，硬件相当直接：从地址中获取标记（即为高位构建线束），然后为每个缓存条目使用一个比较器，将缓存条目的标记与给定的标记进行比较。将这些比较器的结果进行 OR 运算，以确定缓存命中。

![强调全相联放置所需的额外并行标记比较的硬件视图。矩形表示缓存标记、有效位和数据。](https://notes.cs61c.org/content/caches-ii/images/fa-hardware.png)

*全相联放置会增加硬件成本。*

全相联缓存在现代处理器中并不常见。由于需要额外的硬件，更高的相联度不仅会增加硬件，还会增加功耗。[^power] 我们将在下一节看到相联度较低的放置策略，这些策略减少了所需的比较器数量，_并且_通过减小缓存标记的宽度降低了每个比较器的复杂度。

[^power]: Read more in _Computer Organization: A Quantitative Appproach_, 5th edition, Section 2.1.

<!--

### Visuals

:::{figure} images/fully-associative-cache-lru.png
:label: fig-fully-associative-cache-lru
:width: 60%
:alt: "Fully associative cache table with least-recently-used replacement metadata."
A fully associative cache with LRU replacement policy.
:::

:::{figure} images/warmed-up-cache-can-still-miss.png
:label: fig-warmed-up-cache-can-still-miss
:width: 60%
:alt: "Example showing that a warmed-up cache can still miss due to replacement and access pattern."
Even a fully warmed-up cache can still produce a miss.
:::

:::{figure} images/fully-associative-lru-write-back.png
:label: fig-fully-associative-lru-write-back
:width: 60%
:alt: "Fully associative cache state using LRU replacement and write-back dirty tracking."
A fully associative cache using LRU replacement and a write-back policy.
:::

:::{figure} images/placement-policies.png
:label: fig-placement-policies
:width: 75%
:alt: "Placement-policy spectrum from fully associative through set-associative to direct-mapped."
The spectrum of cache placement policies from fully associative to direct mapped.
:::
1-->

## 直接映射缓存

### 学习目标

* 使用地址术语，描述如何在直接映射缓存中查找一个缓存块：标记、组索引和偏移量。
* 对于给定的对直接映射缓存的内存访问模式，判断每次内存访问是缓存命中还是缓存缺失。
* 对比直接映射缓存与全相联缓存。

> **注**：🎥 讲座视频：直接映射缓存
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 26.1 - Caches II: Direct Mapped》<https://www.youtube.com/embed/wF3Ekt-ZHdg>

>

> **注**：🎥 讲座视频：直接映射示例
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 26.2 - Caches II: Direct Mapped Example》<https://www.youtube.com/embed/-OtUM6j6_xE>

>

在[前面的小节](#sec-fully-associative)中，我们解释了为什么硬件成本使得全相联缓存在现代处理器中相当少见。现在介绍这一策略谱系的另一端：**直接映射缓存**。借助这种新缓存，我们再次考虑缓存设计策略，并通过一个示例进行演示。

> 此处官方笔记嵌入了另一节的内容（#sec-cache-design-policy），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/caches-ii/>

### 放置策略

> **注**：_直接映射_放置策略
>
> 一个块只能放置在缓存中恰好一个位置。
>

### 标识

考虑我们在 fig-dm-valid 中针对一个 16B、块大小为 4B 的直接映射缓存给出的可视化。

![冷直接映射缓存表，包含有效位、脏位和空的数据内容。](https://notes.cs61c.org/content/caches-ii/images/dm-valid.png)

*一张 16B 直接映射缓存的[冷](#sec-cache-temperatures)快照，块大小为 4B，并带有一个用于写回的脏位。*

从表面上看，直接映射缓存与我们的[全相联缓存](#fig-fa-valid)非常相似。我们将讨论直接映射放置策略如何缩短标记宽度，并影响用于判断缓存是否命中的识别过程。

<!-- ## TODO: gotta put in the crazy coloring with indices, etc.-->

#### 标记、组索引和偏移量

几乎所有直接映射缓存的映射都很简单：

$$
\text{(Block address) modulo (number of blocks in cache)}
$$

和之前一样，直接映射缓存以**块**为粒度从内存中复制数据。然后我们可以从**字节地址**转换到**块地址**。

> **注**：块地址与字节地址
>
> 根据定义，如果我们把内存划分成块而不是字节，那么**块地址**就是内存中某个块的“索引”。换句话说，一个缓存块的**块地址**是该块在内存中的_字节地址_的高位，不包括为字节偏移量保留的低位。
>
> 我们会在[后面的章节](#fig-tio-address)中进一步讨论这一点，届时我们已经介绍了[组相联缓存](#sec-set-associative)。

例如，我们可以将 fig-dm-valid 中的直接映射缓存与 fig-dm-address 中的 12 位内存地址连接起来。

![直接映射地址分解为字段：标记位于第 11 到第 4 位，组索引位于第 3 到第 2 位，块偏移量位于第 1 到第 0 位。](https://notes.cs61c.org/content/caches-ii/images/dm-address.png)

*对于直接映射缓存，内存地址被划分为**三个**字段：标记、组索引和偏移量。对于 fig-dm-valid 中的缓存，12-bit 内存地址被划分为 8-bit 标记、2-bit 组索引和 2-bit 偏移量。*

* 在直接映射缓存中，**组索引**用于选择缓存块。
* 在直接映射缓存中，**标记**是地址的高位，不包括组索引和偏移量的位。标记用于检查缓存块。
* 与所有缓存一样，**偏移量**是地址中用于描述块内字节偏移的部分。这些始终是内存字节地址的最低位。
* **块地址**是标记与组索引拼接而成。

> **提示**：快速检查
>
> 重新审视 fig-dm-address 中的地址各部分与 fig-dm-valid 中 16B 直接映射缓存（具有 4B 缓存块）之间的关系。
>
> 1. 缓存块大小是多少字节？
> 1. 所有缓存块的总数据容量是多少字节？
> 1. 如果我们的内存空间为 $2^{12}$ 字节，则我们有 12-bit 地址。这个地址应保留多少位用于偏移量？
> 1. 仍然假设地址为 12-bit，这个地址应保留多少位用于组索引？
> 1. 仍然假设地址为 12-bit，这个地址应保留多少位用于标记？

> **注**：解答
>
> 1. **4 bytes**.
> 1. **16 bytes.** 记住，是数据容量。
> 1. 偏移量仍然是相对于缓存块大小而言的。$\log_2{(\text{block size})}$ = **2 bits**.
> 1. 组索引选择缓存中的条目。要索引到这个缓存的 4 个条目中的每一个，我们需要 $\log_2{(\text{number of blocks})} = **2 bits**.
> 1. 标记和之前一样，是地址的高位——但现在，它是_未_被组索引和偏移量捕获的高位。因为在这个玩具示例中我们使用 12-bit 内存地址，所以对于这个直接映射缓存，我们的标记为 (\# address bits) - (\# index bits) - (\# offset bits) = **8 bits**.

> **注意**：直接映射：标记、组索引、偏移量
>
> 直接映射缓存使用地址来确定可与该内存地址关联的_唯一缓存条目_的**组索引**。全相联缓存_不会_将地址划分为组索引部分，因为缓存块可以放在任何位置。

### 替换策略

> **提示**：快速检查
>
> 对于直接映射缓存，可以实现哪些替换策略？选择所有适用项。
>
> * **A.** 最近最少使用
> * **B.** 最近最常使用
> * **C.** FIFO
> * **D.** 随机
> * **E.** 以上都不是

> **注**：显示答案
>
> **E.** 以上都不是。
>
> 在直接映射缓存中，永远只有一个要替换的缓存块——即具有匹配组索引的现有缓存块。LRU、最近最常使用、FIFO 和随机替换都会违反直接映射缓存的放置策略。

### 写策略

> **提示**：快速检查
>
> 对于直接映射缓存，可以实现哪些写策略？
>
> * **A.** 直写
> * **B.** 写回
> * **C.** A 和 B 都可以
> * **D.** 以上都不是

> **注**：显示答案
>
> **C**。A 和 B 都可以。
>
> 直接映射的_放置_策略不会影响我们选择_何时_发生对内存的写入。直写和写回策略都是可行的。

### 逐步演示

下面的动画演示了在我们的 16B 直接映射缓存（块大小为 4B）上，对 12-bit 地址空间的四次内存访问。假设采用写回策略。假设缓存初始为 [cold](#sec-cache-temperatures)，如同 fig-dm-valid 中那样。

> 🎥 官方讲座视频（YouTube）：《逐步讲解本节直接映射缓存写策略的幻灯片。访问 [原始 Google Slides](https://docs.google.com/presentation/d/1SIM8fNAVuRooMmNGsFzuiB2MwlKYi_ZPWQrQYEh0dmE/edit?usp=sharing)》<https://docs.google.com/presentation/d/e/2PACX-1vSfQ89lj8_qzjh6yX5lGIOVEzC3909wUDUGC5FRbyT060KMbeTBKLFvUIlPyHIkna968TML6yoBnGbe/pubembed?start=false&loop=false>

*预热直接映射缓存。*

> **注**：1. 在 `0xFE2` 处加载字节。缓存缺失。
>
> 地址 `0xFE2` 的二进制表示：`0b1111 1110 0010`
>
> * 标记：`0b11111110`，或 `0xFE`
> * 组索引：`0b00`，或 `0`
> * 偏移量：`0b10`
>
> 1. **缓存缺失**。组索引 `0` 处的条目具有无效标记。
> 1. **访问内存层次结构的下一层**。将从地址 `0xFE0`（`0b1111 1110 0000`）开始的一个块大小的数据从内存加载到缓存条目 `0`。写入标记 `0xFE`。置有效位。清除脏位。
> 1. **读取**。读取缓存块中偏移量 `0b10` 处的字节，并返回给处理器。
>

> **注**：2. 存储字节 @ `0x61C`。缓存缺失。
>
> 地址 `0x61C` 的二进制表示：`0b0110 0001 1100`
>
> * 标记：`0b01100001`，或 `0x61`
> * 组索引：`0b11`，或 `3`
> * 偏移量：`0b00`
>
> 1. **缓存缺失**。组索引 `3` 处的条目的标记无效。
> 1. **访问内存层次结构的下一层**。将从地址 `0x61C`（`0b0110 0001 1100`）开始的一个缓存块大小的数据从内存加载到缓存条目 `3` 中。写入标记 `0x61`。置有效位。清除脏位。
> 1. **写入**。在偏移量 `0b00` 处的缓存块中写入字节。置脏位。

> **注**：3. 加载字节 @ `0x61B`。缓存缺失。
>
> 地址 `0x61B` 的二进制表示：`0b0110 0001 1011`
>
> * 标记：`0b01100001`，或 `0x61`
> * 组索引：`0b10`，或 `2`
> * 偏移量：`0b11`
>
> 1. **缓存缺失**。组索引 `2` 处的条目的标记无效。
> 1. **访问内存层次结构的下一层**。将从地址 `0x618`（`0b0110 0001 1000`）开始的一个缓存块大小的数据从内存加载到缓存条目 `2` 中。写入标记 `0x61`。置有效位。清除脏位。
> 1. **读取**。读取偏移量 `0b11` 处的缓存块中的字节，并返回给处理器。

> **注**：4. 加载字节 @ `0xCAD`。缓存缺失。
>
> 地址 `0xCAD` 的二进制表示：`0b1100 1010 1101`
>
> * 标记：`0b11001010`，或 `0xCA`
> * 组索引：`0b11`，或 `3`
> * 偏移量：`0b01`
>
> 1. **缓存缺失**。虽然组索引 `3` 处的条目有效，但其标记 `0x61` **不**匹配所提供的标记 `0xCA`。
> 1. **访问内存层次结构的下一层**。缓存条目 `3` 处现有的有效块必须被替换。其脏位已置位，因此将此块写入内存，并用从地址 `0xCAC`（`0b1100 1010 1100`）开始的一个缓存块大小的内存数据替换它。写入标记 `0xCA`。置有效位。清除脏位。
> 1. **读取**。读取偏移量 `0b01` 处的缓存块中的字节，并返回给处理器。

将本直接映射缓存演练与[全相联缓存](#sec-fa-walkthrough)的演练进行对比：

* 缓存命中的判定通过检查**恰好一个标记**来完成：即被索引的缓存条目处的标记。
* 内存访问 2 和 3 分别在缓存条目 `3` 和 `2` 中创建缓存条目；这些缓存条目共享相同的标记。然而，这些条目中的块具有不同的**块地址**。
* 内存访问 4 仍然导致了块替换（以及一次缓存写回），即使缓存尚未填满。组索引 `3` 处的缓存条目被一个具有不同标记的块占用。

### 直接映射：硬件与性能

在硬件中实现直接映射缓存比全相联缓存简单得多。

* 因为块只能位于一个位置，所以在缓存命中时，我们只需要一个比较器来检查目标行中的标记（以及一个多路选择器来获取该标记）。我们不再需要为每个缓存块/条目配备一个比较器。
* 因为现在使用组索引来选择块在缓存中的位置，所以它不会被编码到标记的位中。这减小了每个标记的宽度，从而减少了每个缓存条目的开销。

![直接映射缓存的硬件框图。32 位地址被划分为标记、组索引和偏移量。箭头将地址的三个字段连接到内存空间图中使用它们的位置，以描绘组索引选择、标记检查和数据输出路径。](https://notes.cs61c.org/content/caches-ii/images/hardware-direct-mapped-cache.png)

*直接映射缓存的硬件实现。*

## 组相联缓存

### 学习成果

* 使用地址术语，描述如何在组相联缓存中查找一个块：标记、组索引和偏移量。
* 对于给定的组相联缓存内存访问模式，判断每次内存访问是缓存命中还是缓存缺失。
* 将组相联缓存与直接映射缓存和全相联缓存进行对比。

> **注**：🎥 讲座视频：组相联缓存
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 27.1 - Caches IV: Set-Associative Caches》<https://www.youtube.com/embed/B4XiuH0kdEk>

>

> **注**：🎥 讲座视频：组相联、行替换
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 25.3 - Caches IV: Block Replacement with Example》<https://www.youtube.com/embed/a-ejTer1Ijg>

>
> 7:00 起
>

### 放置策略

> **注**：_组相联_放置策略
>
> 一个块可以放置在缓存中受限的一组位置中。
>

**组**是缓存中的一组块。一个块首先映射到一个组，然后该块可以放置在该组内的任意位置。

如果由 N 个缓存块组成的组被分配唯一索引，则该缓存是 **N 路组相联** 缓存。因此，缓存的**相联度**就是分配给每个带索引组的槽位数（即**路数**）。fig-sa-2way-small 是一个具有 4B 块的 16-byte、2 路组相联缓存。

![小型 2 路组相联缓存表，显示组 0 为前两条缓存行，组 1 为后两条缓存行。](https://notes.cs61c.org/content/caches-ii/images/sa-2way-small.png)

*一个具有 4B 块的 16-byte、2 路组相联缓存。*

> **提示**：快速检查
>
> 在 fig-sa-2way-choice 中，哪个映射表示一个具有 4B 块的 32B **2 路** SA 缓存？
>

![组相联缓存表，包含 8 个缓存行和 2 个组（标记为 A）。该示例突出显示了一个索引组内用于放置选择的两个候选路（标记为 B）。](https://notes.cs61c.org/content/caches-ii/images/sa-2way-choice.png)

*一个 16-byte、2 路组相联缓存，缓存块为 4B。*

>
> * **A.** 两个组，每组四个缓存块
> * **B.** 四个组，每组两个缓存块
>

> **注**：显示答案
>
> **B.** 四个组，每组两个缓存块。
>
> * “2 路”意味着每组有**两个缓存块**。
> * 如果缓存容量为 32B，缓存块大小为 4B，那么总共有八个缓存块。
> * 如果每组有两个缓存块，那么总共有**四个组**。

> **提示**：快速检查
> 组相联缓存中的缓存块需要有效位吗？组相联缓存中的组需要有效位吗？

> **注**：显示答案
>
> 在所有缓存类型中，有效位用于检查缓存块的**标记**是否有效（因此该缓存块包含此程序的有效数据）。由于每个缓存块有一个标记，所有**缓存块**都需要有效位。在组级别设置有效位无法告诉我们组内的各个缓存块（路）是否有效。

### 识别

在组相联缓存中判断缓存命中与直接映射缓存中的过程类似，因为数据只能存储在一个**组索引**处。然而，现在该组索引有多个槽位（即**路**）。

例如，我们可以将 fig-sa-2way-address 中的 12 位内存地址连接到 fig-sa-2way-valid（下方）中的组相联缓存。

![2 路组相联缓存的内存地址划分为字段：标记位于第 11 位到第 4 位，组索引位于第 3 位到第 2 位，块偏移量位于第 1 位到第 0 位。](https://notes.cs61c.org/content/caches-ii/images/sa-2way-address.png)

*对于组相联缓存，内存地址被划分为 **三个** 字段：标记、组索引和偏移量。对于 fig-sa-2way-valid 中的缓存，12 位内存地址被划分为 8 位标记、2 位组索引和 2 位偏移量。*

说明：

* 在组相联缓存中，**组索引**用于选择**组**。
* 在组相联缓存中，**标记**是地址的高位，不包括组索引和偏移量对应的位。标记用于检查缓存块。
* 与所有缓存一样，**偏移量**是描述块内字节偏移所需的地址部分。这些始终是内存字节地址的最低有效位。
* **块地址**是标记与组索引拼接而成。
* 虽然这个内存地址可能看起来与[地址图](#fig-dm-address)相同，而该图在我们[直接映射缓存部分](#sec-direct-mapped)中讨论过，但我们注意到 fig-sa-2way-valid 中的缓存是[直接映射缓存图](#fig-dm-valid)的**两倍**大。

### 替换策略

> **提示**：快速检查
>
> 对于组相联缓存，可以实现哪些替换策略？选择所有适用项。
>
> * **A.** 最近最少使用
> * **B.** 最近最多使用
> * **C.** FIFO
> * **D.** 随机
> * **E.** 以上都不是

> **注**：显示答案
>
> **A、B、C、D**。
>
> 在缓存缺失时，组相联缓存必须确定**在组内**替换哪个块。现在所有替换策略都发生在每组块内。
>
> 与全相联缓存一样，大多数组相联缓存实现 LRU、FIFO 或随机替换（在组内）。“最近最多使用”是可能的，但由于它与时间局部性相矛盾，这种策略在实践中没有用。

### 写策略

> **提示**：快速检查
>
> 对于组相联缓存，可以实现哪些写策略？
>
> * **A.** 直写
> * **B.** 写回
> * **C.** A 和 B 两者
> * **D.** 以上都不是

> **注**：显示答案
>
> **C**。A 和 B 两者。
>
> 所有缓存相联方式都可以支持直写或写回策略。再次强调，_放置_策略不会影响我们对_何时_发生内存写入的选择。

### 逐步演示

以下动画追踪了对 12 位地址空间的四次内存访问，访问发生在我们具有 4B 块的 32B、2 路组相联缓存上。假设采用写回策略。假设缓存初始为 [冷](#sec-cache-temperatures)，如同 fig-sa-2way-valid 中那样。

![显示具有 4 个组的冷 2 路组相联缓存的表格。每条缓存行都有一个有效位和脏位。](https://notes.cs61c.org/content/caches-ii/images/sa-2way-valid.png)

*一个 [冷](#sec-cache-temperatures) 快照，展示具有 4B 块和用于写回的脏位的 32B、2 路组相联缓存。*

> 🎥 官方讲座视频（YouTube）：《本节中逐步演示使用 2 路组相联缓存进行四次内存访问的幻灯片。访问 [原始 Google Slides](https://docs.google.com/presentation/d/1Wi_d703PYdJgahH0bjxTKVvwT6KQ0dCFLZF7q6O0e9o/edit?usp=sharing)》<https://docs.google.com/presentation/d/e/2PACX-1vQwW0AI7yiWfn0L5EVQQOVNbs6ke7nQDHkKwM7CHQ-IRMSnOn-88QXC9LCTtORDQmWLXp9wK_Vd_U0b/pubembed?start=false&loop=false>

> **注**：1. Load byte @ `0xFE2`。缓存缺失。
>
> 地址 `0xFE2` 的二进制表示：`0b1111 1110 0010`
>
> * 标记：`0b11111110`，或 `0xFE`
> * 组索引：`0b00`，或 `0`
> * 偏移量：`0b10`
>
> 1. **缓存缺失**。组索引为 `0` 的组中没有有效标记与 `0xFE` 匹配。
> 1. **访问存储层次中的下一层**。替换组索引为 `0` 的组中最近最少使用的块（此处由于缓存是冷的，两个块中的任意一个都可以）。从起始地址 `0xFE0`（`0b1111 1110 0000`）开始，从内存中加载一个块大小的数据。写入标记 `0xFE`。置有效位。清除脏位。
> 1. **读取**。读取缓存块中偏移量为 `0b10` 处的字节，并返回给处理器。

> **注**：2. Store byte @ `0x61C`。缓存缺失。
>
> 地址 `0x61C` 的二进制表示：`0b0110 0001 1100`
>
> * 标记：`0b01100001`，或 `0x61`
> * 组索引：`0b11`，或 `3`
> * 偏移量：`0b00`
>
> 1. **缓存缺失**。组索引为 `3` 的组中没有有效标记与 `0x61` 匹配。
> 1. **访问存储层次中的下一层**。替换组索引为 `3` 的组中最近最少使用的块（此处由于缓存是冷的，两个块中的任意一个都可以）。将起始地址为 `0x61C`（`0b0110 0001 1100`）的一个块大小的数据从内存加载到缓存项 `3` 中。写入标记 `0x61`。置有效位。清除脏位。
> 1. **写入**。写入缓存块中偏移量为 `0b00` 处的字节。置脏位。

> **注**：3. Load byte @ `0x61B`。缓存缺失。
>
> 地址 `0x61B` 的二进制表示：`0b0110 0001 1011`
>
> * 标记：`0b01100001`，或 `0x61`
> * 组索引：`0b10`，或 `2`
> * 偏移量：`0b11`
>
> 1. **缓存缺失**。组索引为 `2` 的组中没有有效标记与 `0x61` 匹配。
> 1. **访问存储层次中的下一层**。替换组索引为 `2` 的组中最近最少使用的块（此处由于缓存是冷的，两个块中的任意一个都可以）。将起始地址为 `0x618`（`0b0110 0001 1000`）的一个块大小的数据从内存加载到缓存项 `2` 中。写入标记 `0x61`。置有效位。清除脏位。
> 1. **读取**。读取缓存块中偏移量为 `0b11` 处的字节，并返回给处理器。

> **注**：4. Load byte @ `0xCAD`。缓存缺失。
>
> 地址 `0xCAD` 的二进制表示：`0b1100 1010 1101`
>
> * 标记：`0b11001010`，或 `0xCA`
> * 组索引：`0b11`，或 `3`
> * 偏移量：`0b01`
>
> 1. **缓存缺失**。组索引为 `3` 的组中没有有效标记与 `0xCA` 匹配。
> 1. **访问存储层次中的下一层**。替换组索引为 `3` 的组中最近最少使用的块；此处它是**无效**块。用从起始地址 `0xCAC`（`0b1100 1010 1100`）开始的内存中一个块大小的数据替换该无效块。写入标记 `0xCA`。置有效位。清除脏位。
> 1. **读取**。读取缓存块中偏移量为 `0b01` 处的字节，并返回给处理器。

将本组相联缓存的逐步讲解与[直接映射缓存](#sec-dm-walkthrough)的逐步讲解进行对比：

* 缓存命中的判定通过检查 M 路组相联缓存中的 **M 个标记** 来完成：即该组中 M 个块各自的标记。
* 内存访问 2 和 3 分别在缓存项 `3` 和 `2` 中创建缓存项；这些缓存项共享相同的标记。然而，这些项中的块具有不同的**块地址**。
* 内存访问 4 **没有**引起块替换/内存写入。因为一个组中有两路，组索引为 `3` 的组中现有块未被替换。在内存访问 4 结束时，组索引为 `3` 的组已满。

### 相联度：讨论

我们在 fig-tio-address 中说明了块地址、标记、组索引和偏移量之间的关系。

![地址分解表，显示以字节为单位的内存地址。块地址被分为标记和组索引，地址的剩余部分是块偏移量。标记用于将缓存连接到内存，组索引用于选择要放入缓存的缓存块，字节偏移量指定缓存块内的字节。](https://notes.cs61c.org/content/caches-ii/images/tio-address.png)

*一个（按字节寻址的）内存地址可以分解为一个**块地址**和一个**块偏移量**。对于直接映射缓存和组相联缓存，块地址可以进一步分为标记和组索引。全相联缓存没有组索引字段。*

说明：

* 全相联缓存没有组索引字段；块地址_就是_标记。
* 在直接映射缓存和组相联缓存中，**组索引**是块地址中用于选择组的低位。
* 标记会与组中每个块的标记进行比较。
* **偏移量**是所需数据在块内的地址。

> **提示**：快速检查
>
> 用组相联的术语来说，具有 M 个块的全相联缓存是什么？

> **注**：显示答案
>
> 全相联缓存中的块可以放在缓存中的任意位置。换句话说，一个具有 M 个块的全相联缓存是一个 **M 路**组相联缓存，其中 M 是缓存中的块数。

> **提示**：快速检查
>
> 用组相联的术语来说，具有 M 个块的直接映射缓存是什么？

> **注**：显示答案
>
> 直接映射缓存中的每个块只能恰好放在缓存中的一个位置。换句话说，一个具有 M 个块的直接映射缓存是一个 **一路**组相联缓存，其中 M 是缓存中的组数，并且每组有一个块。

![缓存放置策略谱系图，从全相联缓存到直接映射缓存，组相联缓存位于两者之间。全相联缓存标注为可将新块放入缓存中的任意位置。组相联缓存标注为可将新块放入 N 个位置之一，这些位置称为组。直接映射缓存标注为可将新块放入一个特定位置。](https://notes.cs61c.org/content/caches-ii/images/placement-policies.png)

*缓存放置策略的谱系，组相联作为中间方案。*

现在终于可以重新审视设计选择中的权衡了。下文中的放置策略由相联度的选择决定。

> 此处官方笔记嵌入了另一节的内容（#sec-cache-design-policy），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/caches-ii/>

> **提示**：组相联缓存
>
> 组相联缓存是放置策略的良好折中方案。
>
> * 较小的相联度平衡了全相联缓存的优点（即通过减少[冲突缺失](#sec-cache-misses)获得更好的性能）与直接映射缓存的优点（更简单的硬件）。现代硬件的一级缓存使用 8 路组相联缓存。
> * 更高的相联度会降低[缺失率](#sec-cache-misses)；测量结果见[后文](#sec-higher-associativity)。
>

## 总结

### 结论$\dots$

**替换策略**：

* 对于直接映射缓存，内存中的每个块都映射到我们缓存中的一个特定块。发生缓存缺失时，如果该缓存块中存在数据，那么我们必须驱逐该块，以便为新数据腾出空间。
* 对于非直接映射缓存，我们可以从多个缓存块中选择一个来放置新数据。当缓存已满时，我们必须决定驱逐哪个块来为新数据腾出空间。块替换策略决定应替换哪个块。
    * 最近最少使用（LRU）
    * 先进先出（FIFO）
    * 随机

> 此处官方笔记嵌入了另一节的内容（#tab-cache-replacement），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/caches-ii/>

**写策略**：

> 此处官方笔记嵌入了另一节的内容（#tab-cache-write），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/caches-ii/>

<!--

### And in Conclusion$\dots$

We use caches to make our access to data faster. When working with main memory (RAM), the
main problem faced is the fact that access to the main memory is very slow. In fact, modern
processors take about 100 instruction cycles or more to access the main memory, meaning
memory accesses become the bottleneck of our programs. Caches help fix this problem for us–
they hold a portion of the data in main memory that we might access again later on. They are
closer to the processor in the memory hierarchy, and thus accessing a cache is much faster than
accessing the main memory.

:::{embed} #fig-von-neumann-cache
:::

As seen above, the access to cache is the middle step between the CPU asking for a memory bit,
and the actual main memory access - if the data is not found in the cache, only then is main
memory accessed. This way unnecessary trips to main memory are avoided. One important detail
is that caches are much smaller in size than main memory - this is why we have to be efficient in
what we hold in caches.

When we are saving data in caches, we need to be as efficient as possible. In order to do this, we
make use of locality. We have two different kinds of locality to consider.

* **Temporal Locality**: If we have accessed a piece of information recently, it is possible that we
will access it again. So, we hold this data in the cache.
* **Spatial Locality**: If we have accessed a memory location recently, it is probable that we will
access the neighboring addresses as well. So, we also keep the neighboring addresses within
the cache. An example is array accesses - if we access the 0th element of an array, it is probable
we will also access the 1st one.

#### Understanding T/I/O

Note that caches hold the data in blocks that have a size equal to the block size of the cache. When
working with caches, we have to be able to break down the memory addresses we work with to
understand where they fit into our caches. There are three fields:

* **Tag**: Used to distinguish different blocks that use the same index.

Number of Tag Bits = (# bits in memory address) - Index Bits - Offset Bits

* **Index**: The set that this piece of memory will be placed in.
Number of Index Bits = log2
(# of Indices)
* **Offset**: The location of the byte in the block.
Number of Offset Bits = log2
(Block Size)

Given these definitions, the following is true:
log2
(memory size) = # memory address bits = # tag bits + # index bits + # offset bits
Another useful equality to remember is:
cache size = block size ∗ num b

#TAG INDEX OFFSET LAYOUT

As seen above, the tag bits are to the left (most significant), the index bits are in the middle, and
the offset bits are to the right (least significant).
-->

### 教材阅读

P&H 5.1-5.4, 5.8, 5.9, 5.13

### 补充参考

* [缓存流程图](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/caches.pdf)

Ketrina (Yim) Thompson 的精美插图：[CS Illustrated](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2009/EECS-2009-79.html) 缓存讲义

* [缓存基础](https://csillustrated.berkeley.edu/PDFs/posters/cache-1-basics-poster.pdf)
* [缓存相联性](https://csillustrated.berkeley.edu/PDFs/posters/cache-3-associativity-poster.pdf)
* [缓存缺失](https://csillustrated.berkeley.edu/PDFs/posters/cache-2-misses-poster.pdf)

### 练习

检验一下你的知识！

#### 简短练习

**官方练习（先自己想一想，再展开解答对照）**
**判断题**：我们不能在 32-bit 系统中使用 1KB 的缓存，因为它太小，无法容纳所有可能的地址。

<details>
<summary>官方解答</summary>

**错误。**

</details>

**官方练习（先自己想一想，再展开解答对照）**

1. **判断题**：在缓存大小和缓存块大小相同的情况下，4 路组相联缓存比直接映射缓存具有更少的组索引位。

<details>
<summary>官方解答</summary>

**正确。** 直接映射缓存需要为缓存中的每个块建立索引，而 4 路组相联缓存需要为每 4 个块组成的每个组建立索引。4 路组相联缓存将比直接映射缓存少 2 个组索引位。

</details>

**官方练习（先自己想一想，再展开解答对照）**

2. **判断题**：减小缓存块大小以增加缓存所能容纳的块数，会提高所有程序的运行速度。

<details>
<summary>官方解答</summary>

**错误。** 与上一题类似，影响取决于程序。如果程序遍历连续内存（例如数组），那么使用较大的缓存块和较少的块数可能是有益的，因为每个块包含更多连续数据。例如，如果缓存 A 有 10 个块且块大小为 8 字节，而缓存 B 有 20 个块且块大小为 4 字节，并且我们遍历一个包含 80 个字符的数组，那么缓存 A 将经历 10 次缓存缺失和 70 次命中，而缓存 B 将有 20 次缺失和 60 次命中。

</details>