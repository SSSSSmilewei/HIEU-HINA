> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## Flynn 分类法

### 学习成果

* 解释“并行化程序”的含义。
* 识别 Flynn 分类法的四个不同类别：SISD、SIMD、MISD 和 MIMD。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 32.3 - Flynn Taxonomy, SIMD Instructions: Flynn's Taxonomy》<https://www.youtube.com/embed/sbXviUwXRxA>

>

我们能否在串行处理器上更高效地编写顺序 C 代码？我们在[前面的章节](#sec-dgemm-sequential)中讨论了一些优化。我们可以编写汇编代码，并通过循环展开之类的“微观”优化做得更好——但总的来说，如今的编译器已经相当不错，并不那么容易超越它们。我们可以重写程序，以更好地利用存储层次结构，就像我们之前用缓存分块练习所探索的那样。

但是，我们如何利用 **硬件** 改进？这就是本节的主题。

### 并行：软件 vs. 硬件

由于处理器设计突然转向并行，涉及并行时会出现非常多密切相关的术语。tab-hw-sw-parallelism 改编自 P&H 6.1，用于澄清软件与硬件中所用术语的区别。最大的困惑通常是 **并发** 与 **并行** 之间的区别。[^stackoverflow]

[^stackoverflow]: For more about concurrency and parallelism, see [StackOverflow](https://stackoverflow.com/questions/1050222/what-is-the-difference-between-concurrency-and-parallelism).

<style>
    .hwsw-table {
        width: 100%;
        border-collapse: collapse;
        text-align: center;
        font-family: sans-serif;
    }
    .hwsw-table th, .hwsw-table td {
        border: 1px solid #ddd;
        padding: 12px;
    }
    .hwsw-table thead tr, .hwsw-table .label-cell {
        background-color: #f2f2f2;
        font-weight: bold;
    }
</style>

<table class="hwsw-table">
    <thead>
        <tr>
            <th></th>
            <th colspan="2">Software</th>
        </tr>
        <tr>
            <th class="label-cell">Hardware</th>
            <th>Sequential</th>
            <th>Concurrent</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td class="label-cell"><b>Serial</b></td>
            <td>Basic matrix multiply running on single-core system</td>
            <td>Operating System running on single-core system</td>
        </tr>
        <tr>
            <td class="label-cell"><b>Parallel</b></td>
            <td>Basic matrix multiply running on modern laptop</td>
            <td>Operating System running on modern laptop</td>
        </tr>
    </tbody>
</table>

说明：

* 软件本质上是顺序的或并发的。
* 硬件是串行的或并行的。
* 并发软件可以运行在串行和并行硬件上；类似地，顺序软件也可以运行在串行和并行硬件上。
* **“并行化”程序** 通俗地说是指弄清楚如何编写一个软件程序，使其在并行硬件上高效运行。这可能涉及让天然顺序的软件在并行硬件上具有高性能，或者随着核心（处理器）数量增加，让并发处理器在多核系统上具有高性能。

这些要点中的最后一点最重要。

### Flynn 分类法

现在让我们转向使用 **Flynn's Taxonomy** 对串行和并行 **硬件** 进行分类。[^flynn] tab-flynn-taxonomy 中有四个条目，它们基于 **数据流** 和 **指令流** 对不同级别的并行性进行分类。

[^flynn]: Professor Michael J. Flynn was Professor Emeritus at Stanford University. In 1962, he proposed a taxonomy of computer architectures. Flynn's taxonomy is still used today to describe modern processors. [Wikipedia](https://en.wikipedia.org/wiki/Flynn%27s_taxonomy)

<style>
    .flynn-table {
        width: 100%;
        border-collapse: collapse;
        text-align: center;
        font-family: sans-serif;
    }
    .flynn-table th, .flynn-table td {
        border: 1px solid #ddd;
        padding: 12px;
    }
    .flynn-table thead tr, .flynn-table .label-cell {
        background-color: #f2f2f2;
        font-weight: bold;
    }
</style>

<table class="flynn-table">
    <thead>
        <tr>
            <th></th>
            <th colspan="2">Data Streams</th>
        </tr>
        <tr>
            <th class="label-cell">Instruction Streams</th>
            <th>Single</th>
            <th>Multiple</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td class="label-cell"><b>Single</b></td>
            <td>SISD</td>
            <td>SIMD</td>
        </tr>
        <tr>
            <td class="label-cell"><b>Multiple</b></td>
            <td>MISD</td>
            <td>MIMD</td>
        </tr>
    </tbody>
</table>

* [SISD](#fig-sisd)（**Single Instruction, Single Data**，读作“SIS-dee”）：一种串行计算机，在指令流和数据流中均不利用并行性。
* [SIMD](#fig-simd)（**Single Instruction, Multiple Data**，读作“SIM-dee”）：将单一指令流应用于多个数据流，以执行可自然并行化的操作的计算机。
* [MISD](#fig-misd)（**Multiple Instruction, Single Data**，读作“MIZ-dee”）：针对可自然并行化的数据操作，利用多条指令流作用于单个数据流。
* [MIMD](#fig-mimd)（**Multiple Instruction, Multiple Data**，读作“MIM-dee”）：多个自主处理器同时在不同数据上执行不同指令。

切换下面的标签页，以查看每种体系结构的示例。

<!-- start grid -->

**【SISD】**

![Flynn 分类法 SISD 示意图：左侧为数据池，顶部为指令池，二者均输入到中央的处理器单元框。](https://notes.cs61c.org/content/parallel-dlp/images/sisd.png)

*SISD：单指令/单数据流*

**【SISD 的用途】**

顺序处理器逐个遍历指令池，将其与内存中的数据匹配，并一次处理一个指令-数据对。

* 我们的 RISC-V 处理器（单周期或五级流水线）
* （不在讨论范围内）超标量处理器，因为编程模型是顺序的

**【SIMD】**

![Flynn 分类法 SIMD 图：左侧的数据池馈入中央四个并行处理器单元框。顶部单个指令池同样馈入这四个并行处理器单元。](https://notes.cs61c.org/content/parallel-dlp/images/simd.png)

*SIMD：单指令/多数据流*

**【SIMD 的用途】**

发出一条指令（例如 “add”），同时操作多对数据。适用于神经网络、成像和科学应用。

* Intel SIMD 指令扩展（参见后面关于 [Intel intrinsics](#sec-intrinsics) 的章节）
* NVIDIA 图形处理器（GPU）[^nvidia]

[^nvidia]: See [NVIDIA Graphics Cards](https://www.nvidia.com/en-us/geforce/graphics-cards/).

**【MISD】**

![Flynn 分类法 MISD 图，其中单个流数据池馈入一个处理器单元，然后再馈入另一个处理器单元，而指令池并行馈入两个处理器单元。](https://notes.cs61c.org/content/parallel-dlp/images/misd.png)

*MISD：多指令/单数据流*

**【MISD 用途】**

如今没有。

* 历史意义，例如某些类型的阵列处理器
* Nikolic 教授：“这就像问你喜欢炒蛋还是单面煎蛋，然后说‘都要’。”

**【MIMD】**

![Flynn 分类法 MIMD 示意图：一个数据池将四路数据流送入四个并行处理器单元，然后再送入另外四个并行处理器单元；一个指令池并行地向第一组处理器单元提供指令，并以第二条指令流并行地向第二组四个处理器单元提供指令。](https://notes.cs61c.org/content/parallel-dlp/images/mimd.png)

*MIMD：多指令/多数据流*

**【MIMD 用途】**

任何涉及多个处理器并发运行的系统。

* 多核处理器（例如现代笔记本电脑）
* 仓库级计算机（例如数据中心）

<!-- end grid -->

(#sec-spmd)=

> **注**：最常见的是什么？
>
> SISD 是我们在 CS 61C 中到目前为止所做的内容。然而，在现代体系结构中，**SIMD 和 MIMD** 是当今最常见的——通常二者同时存在于同一系统中。[^spmd]

[^spmd]: For what it's worth, most programs written today assume a SPMD (single program, multiple data) model. With SPMD, we write a single program that uses multiple degrees of parallelism across processors of a MIMD computer with some cross-processor coordination.

在接下来的几讲中，我们将探索这些体系结构，并编写利用可用硬件并行的程序。敬请期待！！！

## SIMD 体系结构

### 学习成果

* 解释逐元素向量加法和逐元素向量乘法如何是 SIMD 操作。
* 理解 SIMD ISA 是基础整数/浮点 ISA 的扩展。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 32.4 - Flynn Taxonomy, SIMD Instructions: SIMD Architectures》<https://www.youtube.com/embed/pSkO2Fi9Q0o>

>

在本节中，我们讨论 **SIMD 指令**（单指令多数据，Single-Instruction, Multiple Data），有时也称为**向量指令**。虽然我们不会构建 SIMD 架构，但我们将了解程序员如何使用 SIMD 架构来提高性能。

### 数据级并行

SIMD 架构利用**数据级并行**（Data-Level Parallelism，DLP），同时操作多个数据流。SIMD 指令不是一次对一个数进行运算，而是一次在单个时钟周期内对多个数进行运算。

**SIMD 加法**：fig-simd-add 将 SIMD 加法与标量加法进行比较。在标量一侧，我们取一条 `add` 指令，并将其应用于一对操作数 `A` 和 `B`。在 SIMD 一侧，我们执行**向量加法**：我们仍然取一条 `add` 指令，但现在我们对向量 `A` 和 `B` 逐元素执行向量加法。对于 fig-simd-add 中的八元素**向量**，向量加法因此对*八*对操作数（“多数据”）执行*一次*加法（“单指令”）。

![SIMD 与标量加法的并排比较。左侧：八条并行通道绘制为成对分段，因此一条加法指令可同时更新八个独立和。右侧：单次加法对一个 A 操作数和一个 B 操作数进行运算，产生一个结果。标签和通道分组清楚表明，SIMD 在许多数据元素上分摊译码和发射成本，而标量每条指令只发出一个结果。](https://notes.cs61c.org/content/parallel-dlp/images/simd-add.png)

*(左) SIMD 加法；(右) 标量加法。*

**SIMD 乘法**：一种常见的向量操作是将某个系数向量 `c` 与某个数据向量 `x` 逐元素相乘。虽然这可以在标量模式下用循环完成（fig-simd-mul），但向量乘法同样会加载一条乘法指令并将其应用于向量内的多对操作数。

![上半部分：Python、C 和 Snap! 中的简短代码片段，展示向量化乘法惯用法。下半部分：示意图，其中四条并排的操作数通道送入逐元素乘法，这些乘法合并为一个四宽结果寄存器块。这种并置突出表明，一次向量化乘法映射为多个一起执行的标量乘积。](https://notes.cs61c.org/content/parallel-dlp/images/simd-mul.png)

*（左）SIMD 乘法；（右）标量乘法。*

> **注**：SIMD 性能提升
>
> * 我们不再多次取指并译码同一条指令，而是只取指并译码该指令一次。
> * 向量操作（例如逐元素加法、逐元素乘法）在不同数据流之间是相互独立的。在 fig-simd-mul 中，一对操作数相乘的结果不会影响同一向量中另一对操作数相乘的结果。
> * 由于空间局部性，内存访问可以流水线化/并发进行。我们可以从内存层次结构中加载一块数据，并行地对这块数据进行操作，然后一次性将这块数据存回内存层次结构。
>

### SIMD 体系结构历史

向量体系结构和 SIMD 体系结构[^vector-vs-simd]已经存在很长时间。第一台有记载的 SIMD 机器是 1957 年 MIT Lincoln Lab 的 TX-2。TX-2 能够运行完整的 36 位宽数据，将其拆分为两个 17 位操作数，或将其拆分为四个 9 位操作数。[^bits]

[^vector-vs-simd]: SIMD 体系结构和向量体系结构不同，但这种区别超出了本课程的范围。对于好奇的读者，大多数现代向量体系结构支持“reduce-add”操作，该操作将向量的元素求和为一个标量结果。SIMD 体系结构不支持这种标量结果操作。来自 [Wikipedia](https://en.wikipedia.org/wiki/Vector_processor)：“纯（固定宽度、无谓词执行）SIMD 常被错误地称为‘vector’（因为 SIMD 处理的数据恰好是向量）。”

[^bits]: Remember, standardized bytes/words wasn't around back then.

![合成幻灯片，其中包含早期 SIMD 相关系统的水平时间线（包括 MIT Lincoln Lab TX-2 里程碑），旁边是一个小表格，概述了与这些系统共存的寄存器宽度或内建寄存器系列。时间线刻度和表头足够清晰，可在硬件能力旁传达时间顺序进展。](https://notes.cs61c.org/content/parallel-dlp/images/simd-ext.png)

*最早的 SIMD 扩展：MIT Lincoln Labs TX-2，1957 年。*

![MIT Lincoln Laboratory 的 TX-2 存储体硬件的黑白照片：一排排机柜框架、线束以及 20 世纪 50 年代末机器典型的指示器硬件。该图像将早期分区算术的历史讨论置于真实物理设备之中。](https://notes.cs61c.org/content/parallel-dlp/images/simd-tx2.png)

*TX-2 计算机的存储体。MIT Lincoln Lab。[来源](https://www.billbuxton.com/Lincoln.html)*

### Intel SIMD 架构

SIMD 架构在 20 世纪 90 年代末被引入 Intel 计算机时获得了广泛的商业应用。[^intel] 当时，越来越多的消费者在 PC 上运行越来越多的多媒体应用。[^pc] 这些音频和视频应用需要媒体应用，而媒体应用通常涉及一维向量或二维矩阵。

因此，实现了执行如图 fig-simd-ops 所示操作的 SIMD 架构。这些操作会在宽寄存器中有两个源操作数，对这些宽寄存器应用该操作，然后将结果写入目标宽寄存器。

[^pc]: Personal Computers, not program counters.

[^intel]: See: Intel [Advanced Digtal Media Boost](https://intelmicrotech.blogspot.com/2009/11/intel-advanced-digital-media-boost.html) from 2009.

![SIMD 算术指令的框图，具有四个并行通道。两个源 SIMD 寄存器分别标记为 X3 到 X0 和 Y3 到 Y0；每个通道馈入一个专用运算符气泡（加法、乘法或其他 OP），绘制在源下方。右侧的目标 SIMD 寄存器收集通道输出 X3 OP Y3 到 X0 OP Y0，强调各通道具有相同的操作码语义。](https://notes.cs61c.org/content/parallel-dlp/images/simd-ops.png)

*SIMD 操作数：两个源 SIMD 寄存器操作数，一个目标 SIMD 寄存器。如果源寄存器打包四个等宽的值，那么目标寄存器同样打包四个相同宽度的值。*

#### Intel SIMD 指令集架构（ISA）

Intel SIMD 指令集架构（ISA）是基础 Intel x86/x87 架构的**扩展**。Intel SIMD 扩展的命名随着功能变化而变化。每隔几年，就会出现新指令、更宽的寄存器和更多并行性。

fig-intel-evolution 展示了不同 Intel SIMD ISA 随时间的变化。

* MMX（Multimedia Extension）是 Intel Pentium 2 处理器（1997）中首个基于 64 位寄存器的 SIMD 扩展。
* SSE（Streaming SIMD Extension）使用 128 位寄存器，首次出现在 Pentium 3 和 4（1999-2000）。
* AVX（Advanced Vector Extension）使用 256 位寄存器，首次出现在 2011 年。
* AVX-512 使用 512 位寄存器，见于最新的 Intel 处理器中。

![从 MMX（1997，64 位多媒体寄存器）经 SSE 系列（128 位 XMM）、AVX 和 AVX2（256 位 YMM），到近期核心上的 AVX-512（512 位 ZMM）的 Intel SIMD ISA 各代水平时间线。刻度标记或标注指出了更宽的向量和新增的指令组，同时强调较新的 CPU 仍保留对较旧 SIMD 操作码的解码，以保持向后兼容。](https://notes.cs61c.org/content/parallel-dlp/images/intel-evolution.png)

*Intel x86 SIMD 演进：x86 和 x87 之上的 SIMD 扩展（[浮点数](https://en.wikipedia.org/wiki/X87)）。*

所有 Intel 处理器都向后兼容，因此即使是像 MMX 这样的较旧 SIMD 扩展也仍然存在。我们将看到这如何使 [Intel intrinsics](#sec-intrinsics) 的文档变得复杂。

## DGEMM：使用 Intel Intrinsics 的 SIMD

### 学习成果

* 比较使用 SIMD 扩展的矩阵乘法与串行程序。
* 比较使用不同 `gcc` 优化标志时的性能：`-O0`、`-O2`、`-O3`。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 32.2 - Flynn Taxonomy, SIMD Instructions: Matrix Multiplication》<https://www.youtube.com/embed/_z_0l6FmnbU>

>

在继续之前，我们建议复习：

* [DGEMM 基准测试](#sec-dgemm-benchmark)
* 串行程序上的[性能优化](#sec-dgemm-sisd)

> 此处官方笔记嵌入了另一节的内容（#fig-dgemm），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-dlp/>

> **提示**：使用 SIMD 的 DGEMM 基准测试
>
> 更新后的基准测试：
>
> * GCC：除非另有说明，否则不优化（标志 `-O0`）
> * 矩阵维度：512 × 512（具体矩阵可能因程序而异）
> * 计时库：`<time.h>`（OpenMP 除外）
> * 机器：课程 hive 机器
> * Intel SIMD 扩展：AVX（256 位宽的寄存器打包 **四个** 双精度浮点值）
>
> 示例基准测试代码见课堂讲义。该基准测试将在未来学期托管在课程笔记上。

### DGEMM 7：朴素 SIMD DGEMM

有了执行 SIMD 乘法的能力，我们很容易想用新的 256 位宽寄存器加载 A 的行块和 B 的列块，以进行点积所需的逐元素乘法，如图 fig-dgemm-simd-naive 所示。

![使用三个分别标记为 A、B 和 C 的矩阵面板展示朴素 SIMD DGEMM 的示意图。A 的第 0 行和 B 的若干列被勾勒或加阴影，以显示在一步点积中哪些操作数会加载到宽 SIMD 寄存器中；元素 C[0,0] 被强调为累加器槽位。该图展示了将同一点积中的若干独立乘法打包到一个 SIMD 指令流中，然后再求和到 C 中。](https://notes.cs61c.org/content/parallel-dlp/images/dgemm-simd-naive.png)

*“朴素”SIMD DGEMM 利用 SIMD 架构寄存器在单个点积_内部_并行化乘法。勾勒出的方框表示哪些值被加载到 256 位宽寄存器中。[^block-assumption] [^block-assumption]: 在 fig-dgemm-simd-naive 中，我们假设缓存具有 256 位块。这延续了我们[缓存分块讨论](#sec-cache-blocking)中的缓存假设。*

这种朴素 SIMD 实现比我们的朴素 DGEMM 表现更好，但比在 C 中使用 `register` 关键字指定窄寄存器更差：

```bash
C               0.768672 seconds
registers:      0.277462 seconds
simd,naive:     0.416584 seconds
```

非强制性缓存缺失在我们的朴素 SIMD 实现中仍然存在——我们仍在加载 B 的多行而不是 B 的多列。

### DGEMM 8：转置 SIMD DGEMM

我们接下来应用 cache 分块：先转置 B，再利用 256 位宽（四个 double）的寄存器进行逐元素乘法：

![与朴素 SIMD 情形相同的三矩阵布局，但 B 显示为转置后的形式，因此连续内存访问与 SIMD 加载对齐。A 的第 0 行以及沿转置后 B 布局的连续条带被高亮，以表示 256 位宽寄存器的填充；C[0,0] 仍是高亮的输出单元。该图强调，转置 B 将按列遍历转换为适合行主序的块，以供 SIMD 内核使用。](https://notes.cs61c.org/content/parallel-dlp/images/dgemm-simd-transpose.png)

*“转置”SIMD DGEMM 使用转置后的 B 来加载 B 的列，以简化内存访问。带轮廓的方框表示哪些值被加载到 256 位宽的寄存器中。*

```bash
C               0.768672 seconds
registers:      0.277462 seconds
simd,naive:     0.416584 seconds
simd,transpose: 0.275622 seconds
```

这个版本当然更快，但它并未证明相较于我们的 `register` 关键字方法有巨大收益。

### DGEMM 9：分块 SIMD DGEMM

回想一下，cache 分块是对我们的算法进行任何重新设计以调整内存访问。[之前](#sec-cache-blocking-tiling)，我们讨论了矩阵乘法的子矩阵分块方法——其中我们用当前的一组 A 的行和一组 B 的列来计算 C 的多个元素。

在图 fig-dgemm-simd-block 中，我们假设标量与向量的乘积可以作为一个向量运算来计算，前提是将该标量复制到长度相同的向量的每个元素中。

![分块 SIMD 矩阵乘法示意图，分为左右两个区域。左：C 的一行，从 C[i,j] 开始并行累加四个相邻元素。右：云状分组，其中 B 第 k 行的四个元素由标量 A[i,k] 缩放，并在各次 k 迭代中求和；箭头或索引表示内层 k 循环。两个面板共同展示了一个分块如何在每一步更新 C 条目的短向量时复用 A 和 B 数据。](https://notes.cs61c.org/content/parallel-dlp/images/dgemm-simd-block.png)

*通过迭代地将 B 的第 $k$ 行中四个元素（从 $B_{kj}$ 开始）用 $A_{ik}$ 缩放后的结果相加，计算 C 的四个元素（从 $C_{ij}$ 开始）。*

我们可以将这一思路扩展为图 fig-simd-dgemm-animate 所示的分块 SIMD 方法。

> 🎥 官方讲座视频（YouTube）：《逐步讲解分块 SIMD `dgemm` 矩阵乘法的幻灯片，如本节所述。》<https://docs.google.com/presentation/d/e/2PACX-1vQmMcdwMl4VdgEpOtv6WFcddT58fZmS6APz_ZPHzDX4LasA6KPpDdgOZGdtShY4J4cdS3htIpi4wSZz/pubembed?start=false&loop=false>

*SIMD `dgemm` 分块矩阵乘法。带轮廓的方框表示哪些值被加载到 256 位宽的寄存器中。使用菜单栏逐步浏览动画，或访问[原始 Google Slides](https://docs.google.com/presentation/d/1luqaX7cXBd158mvN9ZJDBcNa5O2MK4aWIZcrm1wsXeo/edit?usp=sharing)。*



“分块（tiled）”缓存分块 SIMD 方法的性能略差于转置 SIMD 方法。

```bash
C               0.768672 seconds
registers:      0.277462 seconds
simd,naive:     0.416584 seconds
simd,transpose: 0.275622 seconds
simd,tiled:     0.356344 seconds
```

### DGEMM 10：GCC 优化

最后，让我们使用不同的 `gcc` 优化标志进行编译。在 tab-dgemm-gcc-simd 中可以看到，即使使用像 `-O1` 这样温和的 `gcc` 优化，SIMD 也远远优于任何 SISD 方法。

*不同优化标志下的 DGEMM SIMD 运行时间（秒）。*

|  |  |  |  |  |
|---|---|---|---|---|
| 程序 | `-O0` | `-O1` | `-O2` | `-O3` |
| [DGEMM](#code-dgemm)（原始） | 0.768672 | 0.197168 | 0.197538 | 0.193889 |
| [使用寄存器的 DGEMM](#code-dgemm-reg) | 0.277462 | 0.191474 | 0.191921 | 0.126439 |
| [DGEMM，朴素 SIMD](#code-dgemm-simd-naive) | 0.416584 | 0.048405 | 0.049970 | 0.049045 |
| [DGEMM 转置 SIMD](#code-dgemm-simd-transpose) | 0.275622 | 0.031824 | 0.032188 | 0.031978 |
| [DGEMM 分块 SIMD](#code-dgemm-simd-tile) | 0.356344 | 0.033386 | 0.035177 | 0.037030 |

一般来说，大部分加速效果并非来自一次执行多个数学运算，而是来自一次进行**大规模内存加载/存储**。

### DGEMM SIMD 代码

本节讨论的三种算法利用了 Intel SIMD 扩展。你会在下面的代码中看到，SIMD 指令以 [Intel Intrinsics](#sec-intrinsics) 的形式用 C 编写。更多内容即将呈现！

**【DGEMM，SIMD 朴素版】**

```c

matrix_d_t *dgemm_simd(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL; 
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j+=4) { // 4 doubles at a time
            avx256_t v_C = avx_load(C->data + i*C->ncols +j);
            for (int k = 0; k < A->ncols; k++) {
                avx256_t s_A = avx_set_num(A->data[(i*A->ncols)+k]);
                avx256_t v_B = avx_load(B->data+k*B->ncols+j);
                // C_ij += a_ik * B_jk (for j = 0...3)
                v_C = avx_mul_add(s_A, v_B, v_C);
            }
            avx_store(C->data+i*C->ncols+j, v_C);
    }
  }
  return C;
}
```

**【DGEMM，SIMD 转置版】**

```c

matrix_d_t *dgemm_simd_transpose(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  matrix_d_t *B_T = transpose_mat_d(B);
  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j++) {
      double *ptr_A = A->data+(i*A->ncols);
      double *ptr_B_T = B_T->data+(j*B_T->ncols);
      int k = 0;
  
            // 4 doubles at a time
            avx256_t v_C = avx_set_num(0);
            for (; k < A->ncols/4*4; k+= 4) {
                avx256_t v_A = avx_load(ptr_A+k);
                avx256_t v_B = avx_load(ptr_B_T+k);
                v_C = avx_mul_add(v_A, v_B, v_C);
            }
  
      double mem[4] __attribute__ ((aligned (64)));
            avx_store(mem, v_C);
            double sum = mem[0] + mem[1] + mem[2] + mem[3];

            // tail case
            for(; k < A->ncols; k++) {
                sum += ptr_A[k]*ptr_B_T[k];
            }
            C->data[i*C->ncols+j] = sum;
    }
  }
  free_mat_d(B_T);
  return C;
}
```

**【DGEMM，SIMD 分块版】**

```c

static inline void matmul_simd_tile(int si, int sj, int sk,
                 matrix_d_t *A, matrix_d_t *B, matrix_d_t *C) {
    for (int i = si; i < si + BLOCKSIZE; i++) {
        for (int j = sj; j < sj + BLOCKSIZE; j+=4) { // 4 doubles at a time
            avx256_t v_C = avx_load(C->data+i*C->ncols+j);

            for (int k = sk; k < sk + BLOCKSIZE; k++) {
                avx256_t s_A = avx_set_num(A->data[(i*A->ncols)+k]);
                avx256_t v_B = avx_load(B->data+k*B->ncols+j);
                v_C = avx_mul_add(s_A, v_B, v_C);
            }
            avx_store(C->data+i*C->ncols+j, v_C);
        }
    }
}
matrix_d_t *dgemm_simd_block(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  for (int si = 0; si < A->nrows; si += BLOCKSIZE) {
    for (int sj = 0; sj < B->ncols; sj += BLOCKSIZE) {
            for (int sk = 0; sk < A->ncols; sk+= BLOCKSIZE) {
                matmul_simd_tile(si, sj, sk, A, B, C);
            }
    }
  }
  return C;
}
```

**【DGEMM（原始版）】**

> 此处官方笔记嵌入了另一节的内容（#code-dgemm），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-dlp/>

**【AVX intrinsics】**

```c

typedef __m256d avx256_t;

// Loads 8 doubles at memory address A into a avx256_t
static inline avx256_t avx_load(double *A) {
  return _mm256_load_pd(A);
}

// Stores the avx256_t at SRC to DST. Each avx256_t element gets stored in a 
// different index of the array passed into DST.
static inline void avx_store(double *dst, avx256_t src) {
  _mm256_store_pd(dst, src);
}

// Creates a avx256_t where every element is equal to num
static inline avx256_t avx_set_num(double num) {
  return _mm256_set1_pd(num);
}

// A * B + C
static inline avx256_t avx_mul_add(avx256_t A, avx256_t B, avx256_t C) {
  return _mm256_fmadd_pd(A, B, C);
}
```

<!-- 

:::{figure} images/simd-col-major.png
:label: fig-simd-col-major
:width: 100%
:alt: "On the left: cloud symbol encompassing a 4-element column vector times a single element. On the right, two column vectors multiplied together, the first identical to the original column vector, and the second is a new 4-element column vector set with four copies of the original single element. A right-pointing arrow connects the two sides and is labeled vec_setnum."

SIMD Scalar `dgemm` Matrix Multiplication - result stored in column major order.
:::

:::{table} SIMD Pseudo Functions and their Descriptions
:label: tab-simd-funcs

| SIMD Pseudo Functions | Description |
| :--- | :--- |
| `vector vec_load(double *A);` | Loads four doubles at memory address A into a vector. | 
| `void vec_store(double *dst, vector src);` | Stores `src` to `dst`. |
| `vector vec_setnum(double num);` | Creates a vector where every element is equal to `num`. |
| `vector vec_add(vector A, vector B);` | Returns the result of adding A and B element-wise. |

::: -->

## Intel Intrinsics

### 学习成果

* 理解 Intel Intrinsics 如何在高级 C 语言中暴露 Intel SIMD ISA。
* 编写利用 Intel Intrinsics 的 C 代码。
* 给定一个 Intel intrinsic，解释寄存器宽度以及（如果适用）打包数据类型。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 32.5 - Flynn Taxonomy, SIMD Instructions: SIMD Array Processing》<https://www.youtube.com/embed/MHIrM4VFzBk>

>

我们[之前](#sec-simd-intel-isa)已经讨论过，Intel SIMD 指令集架构（ISA）是基础 Intel x86/x87 架构的**扩展**。ISA 指定**汇编指令**。在本节中，我们从高层次讨论汇编指令格式，然后更侧重于如何使用 **Intel Intrinsics** 从我们的高级 C 程序中调用这些汇编指令。

### Intel ISA（续）

SIMD 指令作为基础指令集的扩展，不同系统支持不同的 SIMD 指令。

#### Intel SIMD 寄存器

Intel SIMD 架构使用的“宽”寄存器与 x86/x87 中使用的通用寄存器和浮点寄存器是分开的。例如，SSE2 扩展具有 128-bit 寄存器。如图 fig-intel-simd-regs 所示，这些 128-bit 宽的寄存器可以按不同方式解释为**打包**的值：两个 64-bit 字、四个 32-bit 字，等等。

![图：比较相同的物理寄存器位在 SSE 与 AVX 下如何被解释。上方图示：128 位 XMM 通道以堆叠矩形展示，列举了诸如四个单精度浮点数、两个双精度浮点数、十六个字节、八个 16 位字、四个 32 位双字、两个 64 位四字或一个 128 位块的打包方式。下方图示：256 位 YMM 通道展示了并排打包的八个浮点数或四个双精度浮点数。标签标明每个通道的位宽，以便读者将内建类型映射到寄存器图示。](https://notes.cs61c.org/content/parallel-dlp/images/intel-simd-regs.png)

*Intel SSE/AVX-128 的 128-bit-wide 寄存器和 AVX 的 256-bit-wide 寄存器可打包不同数量的数据类型。在 Intel 架构中，字是 16-bits，因此单精度浮点数是双字（32bit），双精度浮点数是四字（64-bit）。*

作为附注，来自旧扩展的寄存器作用于现代扩展的低位，如图 fig-intel-simd-regs-compatible 所示。

![AVX YMM 与旧版 XMM 寄存器的兼容性示意图。前景：三个宽 YMM 寄存器块（圆点暗示更大的物理寄存器堆），每个跨越 256 bits。背景：淡淡的半宽 XMM 覆盖层仅占据每个 YMM 的低 128 bits，表明 SSE 指令仍针对较低通道，而 AVX 指令可使用完整宽度。箭头或阴影阐明 XMM 与 YMM 名称之间的别名关系。](https://notes.cs61c.org/content/parallel-dlp/images/intel-simd-regs-compatible.png)

*AVX 256 位宽的 YMM 寄存器。旧版 SSE 指令（使用 XMM 寄存器）仍可用于操作 YMM 寄存器的低 128 位。*

#### Intel SIMD 汇编指令

汇编指令，例如 SSE 中的指令，作用于 SSE 寄存器。展开下方代码可查看 SSE 扩展汇编指令的示例。

> **注**：SSE：单精度浮点值相加
>
> 要执行的计算：
>

```c
// pseudocode
vec_res.x = v1.x + v2.x;
vec_res.y = v1.y + v2.y;
vec_res.z = v1.z + v2.z;
vec_res.w = v1.w + v2.w;
```

>
> SSE 指令序列：
>

```bash
# v1.w | v1.z | v1.y | v1.x -> xmm0
movaps  address-of-v1, %xmm0 

# v1.w+v2.w | v1.z+v2.z | v1.y+v2.y | v1.x+v2.x -> xmm0
addps   address-of-v2, %xmm0  

movaps  %xmm0, address-of-vec_res
```

本课程中我们不会过多讨论 Intel 汇编指令。相反，由于我们利用像 `gcc` 这样的编译器将 C 翻译为汇编，我们将使用 **Intel intrinsics** 直接将此类指令写入我们的高级 C 程序中。

#### 最后说明

RISC-V 没有标准的向量库，所以我们在课程 hive 机器上使用 x86 的 SIMD 扩展运算符。
实际上，这影响不大，因为算术语法与 RISC-V 类似。

一些说明：

* 仍然只有一个 PC，因此我们无法向量化分支或跳转指令。
* 由于可用指令有限，我们无法对向量分量执行不同的数学运算。
* SIMD 架构最大的优势来自高效的加载和存储（当然，并行执行算术运算也会带来一些小的效率提升）。然而，使用 SIMD 寄存器时，我们只能轻松地对内存中**连续的数据块**进行加载/存储。[^vector-vs-simd]
* 每条指令都需要自己的电路，因此我们受限于 CPU 自带的指令集。大型寄存器需要大量电路，因此实现成本很高，并且通常比标准指令有更高的每指令周期数。

[^vector-vs-simd]: 再次说明，向量架构不是 SIMD 架构，尽管 SIMD 架构实现了一些向量操作。再次强调，一个很大的区别是 SIMD 操作仅限于连续内存访问，而向量架构操作则不是。

### Intel Intrinsics

**Intel Intrinsics** 是提供对汇编语言访问的 C 函数和过程。
借助 intrinsics，我们可以间接地使用汇编指令进行编程。给定的 Intel intrinsic 与一条 Intel SIMD 扩展汇编指令（例如 SSE、AVX）之间存在一一对应关系。

#### 变量声明

C 具有带类型的变量（与汇编不同，汇编只有存储位的硬件寄存器）。要使用 Intel intrinsics，我们必须将寄存器声明为特定 Intel intrinsic 变量类型的 C 变量。

![用于已声明的 Intel intrinsic 变量（如 __m256d）的带注释寄存器条。一条水平条被划分为四个等宽槽位，从左到右标记为 X3 到 X0，每个槽位表示 256 位 AVX 寄存器中的一个双精度通道。图注将图示与 C intrinsic 类型联系起来，该类型为向量化算术打包四个 double。](https://notes.cs61c.org/content/parallel-dlp/images/intrinsic-reg.png)

*在 Intel AVX 扩展家族中，寄存器宽度为 256 位。相应的 Intel intrinsic `__m256d reg;` 声明表明，`reg` 是一个 256 位宽的 AVX 寄存器，其中打包了四个双精度浮点值。*

| 类型 | Intel Intrinsic 家族 | 描述 |
| :--- | :--- | :-- |
| `__m256` | AVX | 用于存储 float 的 256 位寄存器 |
| `__m256d` | AVX |  用于存储 double 的 256 位寄存器 |
| `__m256i` | AVX |  用于存储 32 位整数的 256 位寄存器 |
| `__m128`, `__m128d`, `__m128i` | SSE | 128 位寄存器 |

一旦声明，我们就可以像使用 C 变量一样使用 Intel intrinsic 名称。重要的是，该名称与可用寄存器相关联，因此我们不能只是初始化，比如说，一个 `__mm256d` 数组。

#### 过程

声明 Intel intrinsic 变量后，我们就可以调用 Intel intrinsics。虽然它们看起来像函数和过程，但每一次函数调用都直接映射到 SIMD 硬件的一条汇编指令。

| Intel Intrinsic | 汇编指令 | 注释 |
| :-- | :-- | :-- |
| `_mm_load_ps`	| `movaps` | 加载/存储操作。对齐、打包的单精度浮点数 |
| `_mm_store_ps` | `movaps` | 加载/存储操作。对齐、打包的单精度浮点数 |
| `_mm_add_pd` | `addpd` | 打包 double 加法 |
| `_mm_mul_pd` | `mulpd` | 乘法，打包 double |

### 理解 Intel Intrinsics 格式

幸运的是，大多数 Intel intrinsic 过程和数据类型都采用类似的格式。fig-intrinsics-format 提供了一个指南。

![关于 Intel intrinsic 命名约定的教学海报，包含三个堆叠面板。顶部：通用模板字符串 _mm<width>_<operation>_<element type>，并解释每个以下划线分隔的字段。中部：示例 _mm256_add_epi32，展示 256 位向量内的八个 32 位有符号整数通道，以及该助记符如何编码宽度、add 和打包的 32 位整数。底部：加载示例，目标是一个包含四个 32 位浮点数的 128 位寄存器，包括由 intrinsic 后缀隐含的内存对齐提示。](https://notes.cs61c.org/content/parallel-dlp/images/intrinsics-format.png)

*Intel 指令与格式。*

> **注**：显示解释
>
> 在 fig-intrinsics-format 中，我们看到 intrinsic 签名遵循以下形式：`_mm<register_width>_<instruction>_<datatype>`。[^epi]
>
> [^epi]: `p` 在 `epi32` 和 `ps` 中表示“packed”。`e` 在 `epi32` 中很可能表示“extended”（例如，从 MMX 到 SSE），而 `s` 在 `si64` 中很可能表示“scalar”。[Stack Overflow](https://stackoverflow.com/questions/70911872/what-are-the-names-and-meanings-of-the-intrinsic-vector-element-types-like-epi6)
>
> `__m256i _mm256_add_epi32 (__m256i a, __m256i b);` 两个 256 位宽、打包了 32 位整数的参数，返回一个 256 位宽、打包了 32 位整数的结果。来自 [Intel Intrinsics Guide](https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html#ig_expand=4760,4769,986,305,3107,4022,4016,6546,4648,218,476,92&techs=SSE_ALL,AVX_ALL&text=_mm256_add_epi32)：
>
>   > 将 a 和 b 中打包的 32 位整数相加，并将结果存储到 dst。
>
> `__m128 _mm_load_ps (float const* mem_addr);` 参数是指向单精度 `float` 的指针。返回一个 128 位宽、打包了四个 `float` 的结果。来自 [Intel Intrinsics Guide]：
>
>   > 从内存加载 128 位（由 4 个打包的单精度（32 位）浮点元素组成）到 dst。mem_addr 必须按 16 字节边界对齐，否则可能产生通用保护异常。

> **提示**：阅读 Intel Intrinsics 文档
>
> 熟悉 Intel Intrinsics 的最佳方式是理解 fig-intrinsics-format，并随时备好文档：[Intel Intrinsics Guide](https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html)
>

### 示例

> **提示**：快速检查
>
> [下面的伪代码](#code-simd-ex-pseudo) 做什么？我们暂时抽象掉了 Intel Intrinsics，以便你可以专注于代码的向量流程。
>

```c

void simd_example_pseudo() {
    int arr[8] = {3, 1, 4, 1, 5, 9, 2, 6};
    // 1. 
    sse128_t sum_sse = sse_set_zero();
    // sum_sse: {0, 0, 0, 0}

    // 2. P
    sse128_t tmp = sse_load(arr);
    sum_sse = sse_add(sum_sse, tmp);
    // sum_sse: {3, 1, 4, 1}

    // 3. 
    tmp = sse_load(arr + 4);
    // tmp: {5, 9, 2, 6}
    sum_sse = sse_add(sum_sse, tmp);
    // sum_sse: {3 + 5, 1 + 9, 4 + 2, 1 + 6}
    // sum_sse: {8, 10, 6, 7}

    // 4. 
    int tmp_arr[4];
    sse_store(tmp_arr, sum_sse);
    int sum = tmp_arr[0] + tmp_arr[1] + tmp_arr[2] + tmp_arr[3];
    printf("sum: %d\n", sum);
}
```

> **注**：显示答案
>
> 1. 创建一个包含 4 个元素的小计数组 `sum_sse`。
> 1. 通过将数组 `arr` 的元素 0-3 放入 `sum_sse` 来处理这些元素。
> 1. 通过将数组 `arr` 的元素 4-7 加到 `sum_sse` 来处理这些元素。
> 1. 计算 `sum_sse` 中元素的和。具体做法是将 `sum_sse` 打包后的值存储到 C 的 `int` 数组 `tmp_arr` 中，然后使用常规 C 对 `tmp_arr` 的值求和。

让我们用 Intel Intrinsics 重写这段伪代码，你能解释[下面的代码](#code-simd-ex-sse)如何实现前面的向量伪代码吗？

**【Intel Intrinsics】**

```c
int simd_example_sse() {
    int arr[8] = {3, 1, 4, 1, 5, 9, 2, 6};

    // 1.
    __m128i sum_sse = _mm_setzero_si128();
    // sum_sse: {0, 0, 0, 0}

    // 2.
    __m128i tmp = _mm_loadu_si128((__m128i *) arr);
    sum_sse = _mm_add_epi32(sum_sse, tmp);
    // sum_sse: {3, 1, 4, 1}

    // 3.
    tmp = _mm_loadu_si128((__m128i *) (arr + 4));
    sum_sse = _mm_add_epi32(sum_sse, tmp);
    // sum_sse: {3 + 5, 1 + 9, 4 + 2, 1 + 6}

    // 4.
    int tmp_arr[4];
    _mm_storeu_si128((__m128i *) tmp_arr, sum_sse);
    int sum = tmp_arr[0] + tmp_arr[1] + tmp_arr[2] + tmp_arr[3];

    printf("sum: %d\n", sum);
    return sum;
}
```

**【向量伪代码】**

> 此处官方笔记嵌入了另一节的内容（#code-simd-ex-pseudo），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-dlp/>

> **提示**：快速检查
>
> 考虑 [SSE 代码](#code-simd-ex-sse) 第 21 行中的 `sum` 变量。为什么我们不能将 `sum` 计算为 Intel intrinsic 过程调用的结果？

> **注**：显示答案
> 这不是“单指令多数据”操作，因为数据通道并不独立。相反，对数组元素求和（“累积和”）意味着后续加法依赖于先前的加法。

> **提示**：快速检查
>
> 考虑 [SSE 代码](#code-simd-ex-sse) 第 14 行和第 20 行中使用的加载和存储指令：
>
> * `tmp = _mm_loadu_si128((__m128i *) (arr + 4));`
> * `_mm_storeu_si128((__m128i *) tmp_arr, sum_sse);`
>
> `loadu` 和 `storeu` 中的 `u` 是什么意思？为什么这对 SIMD 架构很重要？
>

> **注**：显示答案
>
> 来自针对 `_mm_loadu_si128` 的 [Intel Intrinsics Guide](https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html#ig_expand=4760,4769,986,305,3107,4022,4016,6546,4648,218,476,92,4013,4106&techs=SSE_ALL,AVX_ALL&text=_mm_loadu_si128)：
>
> > 从内存加载 128-bits 的整数数据到 dst。mem_addr 不需要对齐到任何特定边界。
>
> 浏览 [Intel Intrinsics Guide](https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html#ig_expand=4760,4769,986,305,3107,4022,4016,6546,4648,218,476,92,4013,4106,4029,4029&techs=SSE_ALL,AVX_ALL&text=load_si128)，我们发现非常相似的函数签名 `_mm_load_si128`：
>
> > 从内存加载 128-bits 的整数数据到 dst。mem_addr 必须对齐到 16-byte 边界，否则可能产生通用保护异常。
>
> 换句话说，`_mm_loadu_si128` 更灵活，允许加载未在内存中对齐到（Intel 字）边界的打包值。`_mm_loadu_si128` 比 `_mm_load_si128` 慢。

tab-simd-intel 描述了一些更常见的操作。注意，我们这里使用 `vector` 伪代码；这与许多期末考试示例一致。

| SIMD 伪代码 | Intel Intrinsic（SSE 或 AVX） | 描述 |
| :--- | :--- | :--- |
| `vector vec_load(int32_t *A);` | `__m128i _mm_loadu_si128(__m128i *p)` | 将内存地址 A 处的四个整数加载到向量中。 |
| `void vec_store(int32_t *dst, vector src);` | `void _mm_storeu_si128(__m128i *p, __m128i a)` | 将 `src` 存储到 `dst`。 |
| `vector vec_setnum(int32_t num);` | 不适用 | 创建一个每个元素都等于 `num` 的向量。 |
| `vec_setnum(0);` | `__m128i _mm_setzero_si128()` | 创建一个所有元素都设为零的向量。 |
| `vec_setnum(*p);` | `__m256d _mm256_broadcast_sd(double const *p)` | 创建一个所有元素都设为 double（来自内存）的向量。 |
| `vector vec_add(vector A, vector B);` | `__m128i _mm_add_epi32(__m128i a, __m128i b)` | 返回将 A 和 B 逐元素相加的结果。 |

### SIMD 指令的常见错误

* 尝试直接访问 SIMD 寄存器的 32-bit 块（例如通过类型转换）
  * 需要执行显式的加载/存储，因为寄存器不同于内存
* 尝试对未对齐地址使用 `_mm_load` 或 `_mm_store`
  * 如果必须这样做，请使用 `loadu` 或 `storeu`，或者尝试让你的地址对齐。
  * 对于 `malloc`s，`aligned_alloc`（来自 C `<stdlib.h>`，C11 或更高版本）会给你一个对齐的地址。

<!-- * For local variables, you can set an attribute. -->

* 忘记“尾部”情况
  * 如果你的数据不是长度为你 SIMD 寄存器大小（例如 4）的倍数的数组，你需要逐个处理数据集的最后几次迭代，而不是例如一次处理 4 个。
* 使用过多 SIMD 寄存器（或创建大型寄存器数组）
  * 最终会拖慢你的代码，因为编译器最终会多次尝试将 SIMD 寄存器加载/存储到栈上。

## 总结

### 结论$\dots$

### 教材阅读

P&H 1.7, 1.8, 2.11, 4.10, 4.11, 5.10, 6.1-6.3, 6.5, 6.7

### 补充参考

### 练习

检验你的知识！

#### 概念复习

#### 短练习