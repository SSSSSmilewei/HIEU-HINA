> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## MIMD 架构

### 学习目标

* 识别多核处理器的关键组成部分：独立执行指令流但共享内存的核。
* 了解在多核处理器中，各核具有独立的 L1/L2 缓存，但通常共享 L3 缓存。
* 举例说明不同的并行计算系统，例如多核、数据中心、超级计算机。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 33.1 - Thread-Level Parallelism I: Parallel Computer Architectures》<https://www.youtube.com/embed/iPRzpX4MKj8>

>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 33.2 - Thread-Level Parallelism I: Multicore》<https://www.youtube.com/embed/Fern5BEcdlg>

>

本课程的目标之一是教你如何编写计算机程序以提升性能。我们建议复习[处理器性能铁律](/courses/cs61c/learn/lec23#学习成果-2)，它指出了缩短程序执行时间的各个组成部分：

> 此处官方笔记嵌入了另一节的内容（#eq-iron-law），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>

为了提高性能，我们可以按如下方式设计我们的体系结构：

1. **提高时钟频率**，$f_s$，从而减少每周期时间。如果你是一名构建系统的计算机工程师，为了提高性能，你首先可能做的就是通过转动时钟速度的曲柄来改变“心率”。

    对于当今的技术，我们已经达到了实际最大值——通用计算机约为 5GHz。由于功耗和**功耗墙**，我们基本上已经停在那里，也就是说，我们根本无法让这些芯片保持足够低的温度以大幅提升速度。见下图。
1. **降低 CPI**，即每条指令的周期数。由于我们无法提高完成单条指令的速度，我们转而关注在同一周期内完成多条指令。我们已经简要讨论了**指令级并行**[^ilp]；在本单元中，我们还介绍了 [SIMD 架构](/courses/cs61c/learn/lec31#学习成果-1)，其中一条指令操作多个数据流。SIMD 可以看作在一个周期内完成多条指令的一种方式。

1. **同时执行多个任务**。在铁律之外，我们还可以利用**多个 CPU** 来执行相关或不相关的任务（见[下文](#多核处理器的使用场景)）。

1. **完成上述所有措施**：高时钟频率、SIMD 和多个并行任务。

[^ilp]: ILP 架构：[超标量处理器](/courses/cs61c/learn/lec23#学习成果-3) 的 CPI < 1。流水线不会提高 CPI，但会大幅提高时钟频率。

![标题为 50 Years of Microprocessor Data 的多线时间序列图，比较数十年间的晶体管数量、单线程性能、时钟频率和核心数量，数据来源于 Karl Rupp 微处理器趋势数据。](/learn/cs61c/assets/parallel-tlp-moores-multicore.webp)

*50 Years of Microprocessor Data。来源：[Karl Rupp: 42 Years of Microprocessor Trend Data](https://www.karlrupp.net/2018/02/42-years-of-microprocessor-trend-data/)，2018。[GitHub 源码](https://github.com/karlrupp/microprocessor-trend-data/tree/master/50yrs)。*

在本节中，我们讨论如何将单个程序及其数据划分到并行空间中。我们介绍两个密切相关的概念：

* （本节）**多核**系统，即一个系统具有多个可同时运行的处理器（即**核心**）；以及
* （下一节）**多线程**，即一个程序具有多个可同时运行的指令流。

我们不要操之过急。现在先只关注**硬件**：多核。

> 此处官方笔记嵌入了另一节的内容（#fig-great-idea-new-school），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>

### 多核处理器

在本课程中，我们将重点关注位于手机、手表和计算机中的**多核机器**。**多核处理器**在单个集成电路中包含多个处理器（“**核心**”）。21 世纪 20 年代初用于 iPad 和 iPhone 的 Apple A14 芯片就是这样一个多核系统。在下图中，我们看到每个核心都标记为 CPU（中央处理器）。

> 此处官方笔记嵌入了另一节的内容（#fig-apple-a14），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>

#### 多核处理器的使用场景

多核处理器有两种常见用途：

* **将单个任务的工作划分**到多个核心之间。例如，每个核心执行大型矩阵乘法的一部分。本课程重点关注这种应用。
* **作业级并行**，其中各核心处理互不相关的问题，运行在不同核心上的进程之间几乎没有通信。例如，HTTP Web 请求被分配到不同核心上，一个核心运行 Google Slides，而另一个核心运行 Twitch。[^cs162]

[^cs162]: 要探索作业级并行（也称为**进程级并行**），请查看我们的高年级操作系统课程。

#### 多核执行模型

**多核执行模型**（有时称为多处理器执行模型）有两个组成部分：

1. 每个处理器（核心）都独立于其他处理器（核心）执行一个**指令流**，即**线程**。我们将在[后面的章节](#学习成果)中讨论线程。

    * 每个核心都有自己的数据通路：PC、寄存器、ALU 等。
    * 每个核心都有自己的一组更高层级的缓存：L1 缓存和 L2 缓存。
1. **共享内存模型**：所有处理器（核心）都访问同一块共享内存。我们将在[后面的章节](/courses/cs61c/learn/lec33#学习成果)中讨论缓存一致性。

    * 所有核心共享主存（DRAM），有时也共享 L3 缓存。
    * 优点：处理器（核心）可以通过向共享内存中的公共位置存储/从其中加载来进行协调和通信。芯片上也可以只有一个 DRAM 单元。
    * 缺点：处理器之间的通信必须使用较慢的 DRAM 介质；回想我们的[延迟类比](/courses/cs61c/learn/lec09#寄存器)，这个瓶颈就像每次核心间通信都要“去萨克拉门托”。核心之间的同步[^synchronization]会强制某种执行串行化，而[阿姆达尔定律](/courses/cs61c/learn/lec30#学习成果)最终会成为任何多核性能提升的绊脚石。

[^synchronization]: 同步是指多个执行线程（通常位于不同核心上）尝试协调如何在同一时间读写同一位置。正如我们将在[后面的章节](/courses/cs61c/learn/lec33#数据竞争)中看到的，同步会强制某种执行串行化。

[^multicore-terminology]:（学究式脚注）微处理器是单个集成电路上的处理器。多处理器就是[上面](#多核执行模型)描述的执行模型。因此，**多核处理器**实际上应该被称为“多处理器微处理器”，但如今大多数人使用前者，因为后者存在命名冗余。为什么多处理器术语如此令人困惑？因为许多相关的并行处理思想是同时被探索的，而且它们现在都在使用。

该模型如下图所示。处理器 0 和处理器 1 是这个双核多核处理器中的两个核心。

![多核处理器平面图的近视图：两个或更多带标签的核心、私有的 L1 缓存、共享的末级缓存或系统代理，以及作为简化方框的时钟域或电源域。核心间通信路径展示了共享硅片的硬件线程与独立芯片的对比。](/learn/cs61c/assets/parallel-tlp-multicore-model.webp)

*多核处理器执行模型强制采用共享内存模型。*

> **注**：下图的说明
>
> * 每个核心都有自己的数据通路，以及自己的控制单元、自己的程序计数器和自己的寄存器堆。因此，每个核心都可以完全自主运行；一个核心可以执行 `add`，而另一个核心使用完全独立的寄存器执行 `sub` 指令。
> * 两个核心访问同一内存（即，我们不会将内存硬件需求翻倍）。[^vm] 这就是**共享内存模型。**
> * 两个核心还访问相同的 I/O 接口。
>
> [^vm]:  我们在图中没有展示缓存，但每个核心都会有自己的 L1 和 L2 缓存。我们将在后续章节讨论 [虚拟内存](/courses/cs61c/learn/lec36#学习目标)。

本章探讨多核系统的设计：

1. 这个多处理器应支持多少个处理器（核心）？

    * 取决于目标工作负载。
    * 大多数系统：多个“在约束条件下可用的最佳单核”
    * 功耗关键型系统（例如手机）：在同一芯片上同时使用“一些可用的最佳单核”和“一些能效最高的单核”。2026 年 MacBook 的 Apple M4 芯片就是这样设计的：[^apple-m4]

```bash
$ sysctl -a | grep "physicalcpu:"
hw.perflevel0.physicalcpu: 4
hw.perflevel1.physicalcpu: 6
hw.physicalcpu: 10
```

1. 不同的处理器（核心）如何共享数据？通过[上文](#多核执行模型)讨论过的共享内存多处理器。

1. 不同的处理器如何协调和通信？我们将在讲到[同步](/courses/cs61c/learn/lec33#学习成果-1)时进一步讨论。从高层来看：

    * 内存中的共享变量以及 load/store 指令
    * 通过同步原语（例如锁）协调对共享数据的访问，这些原语限制同一时刻只有一个处理器能够访问

[^apple-m4]: 关于 Apple 的性能核与能效核，可阅读 [Wikipedia](https://en.wikipedia.org/wiki/Apple_M4) 以及 Apple 2024 年的新闻稿 [“Apple introduces M4 Pro and M4 Max”](https://www.apple.com/newsroom/2024/10/apple-introduces-m4-pro-and-m4-max/)。

### 更多并行计算系统

并行性存在于不同的尺度上，并不限于本课程讨论的多核系统。

历史上，**并行计算系统**主要指**分布式计算系统**，即多台机器通过以太网连接，各自处理一项预先划分好的作业中的一部分。如今，分布式计算系统指的是**超级计算机**和**数据中心**。前者是国家实验室中的大型服务器机架，为气候模拟、神经网络等任务处理海量浮点数据。[^savio] 后者则是支撑当今云计算框架的系统。

[^savio]: 可阅读有关加州大学伯克利分校 [Savio 超级计算机](https://research-it.berkeley.edu/services-projects/high-performance-computing-savio)的介绍。

![Google 位于艾奥瓦州康瑟尔布拉夫斯的数据中心走道广角内景照片，可见成排的服务器机架、线缆桥架和顶部照明。](/learn/cs61c/assets/parallel-tlp-datacenter-google.webp)

*位于艾奥瓦州康瑟尔布拉夫斯的 Google 数据中心。[Google Europe Blog 2012](https://europe.googleblog.com/2012/10/googles-data-centres-inside-look.html)，[Data Center Photo Gallery](https://datacenters.google/discover-more/photo-gallery/)。*

想进一步了解**仓库级计算**（warehouse-scale computing），请查看本课程的附加讲座。

## 线程

### 学习成果

* 定义线程、程序和进程。
* 区分软件线程与硬件线程。
* 解释操作系统如何（以及为什么！）执行上下文切换。
* 从高层解释单核处理器如何运行多线程程序，以及多核处理器如何加快此类程序的执行。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 33.3 - Thread-Level Parallelism I: Threads》<https://www.youtube.com/embed/86m2GDIlcxA>

>

**线程**（thread，即 **thread of execution**“执行线程”的简称）是单一的指令流。**进程**（process）是当前正在运行的程序的一个实例。一个进程可以只由一个线程的执行构成，也可以由多个**并发**执行的线程构成。

线程是描述和思考并行性的一种简便方式，但它的实现相当复杂，超出了本课程的范围。尽管如此，我们仍会介绍一些细节，帮助你理解**线程执行模型**。

### 线程执行模型

#### 线程状态

每个线程都维护如下图所示的状态：

* 自己的寄存器值（包括栈指针）
* 自己的程序计数器（PC）值
* 与其他线程共享的内存（堆、全局变量）

![并排的两幅进程示意图：左侧进程框内是一个执行线程，只有一个栈和一套寄存器上下文；右侧进程框内是多个线程，各自有独立的栈指针区域，但共享代码段和堆段。标注突出了哪些内容是每个线程各有一份、哪些是共享的。](/learn/cs61c/assets/parallel-tlp-single-v-multi-thread.webp)

*单线程进程与多线程进程。*

#### Fork-Join 模型

我们假设多线程进程按下图所示的 **fork-join 模型**运行：

![Fork-join 时间线：主线程先串行执行，随后在 fork 点分出若干并发执行的子线程段，每段都标有各自的时间区间；在 join 屏障处所有路径重新同步，汇合回主线程上的单一后续执行流。竖直的同步线标出了 fork 和 join 事件。](/learn/cs61c/assets/parallel-tlp-fork-join-model.webp)

*随时间推移的 fork-join 模型，主线程上分出多个并行任务。**上图**：并行任务 I 由并发线程 A、B、C 组成；任务 II 由 A、B、C、D 组成；任务 III 由 A、B 组成。**下图**：主线程 fork 出并行任务 I 的三个线程，然后 join；再 fork 出并行任务 II 的四个线程，然后 join；再 fork 出并行任务 III 的两个线程，然后 join 并结束执行。*

* “主线程”顺序执行，直到遇到第一个并行任务区域。
* **Fork（派生）**：遇到第一个并行任务区域时，主线程创建一组并行子线程，它们各自执行到结束。
* **Join（汇合）**：子线程完成各自的并行任务区域后，进行同步并终止，只剩下主线程。之后主线程顺序执行，直到需要 fork 出另一个并行任务区域。

> **注意**：多线程程序既可以在单核系统上运行，_也可以_在多核系统上运行！
>
> 线程不过是为完成某项任务而必须顺序执行的单一指令流。到目前为止，我们实际上一直把它称作“程序”或“进程”。根据上述定义，多线程程序**在多核和单核架构上都可以**执行。
>
> 回顾[前面章节](/courses/cs61c/learn/lec31#学习成果)中的术语：
>

> 此处官方笔记嵌入了另一节的内容（#tab-hw-sw-parallelism），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>
>
> 线程使同一进程的不同部分能够**并发**执行。多核系统使多个线程能够**并行**执行。
>

### 关于线程的警告

来自加州大学伯克利分校荣休教授 Edward Lee：

> 线程看起来只是从顺序计算迈出的一小步，实际上却是巨大的一步。它们丢掉了顺序计算最本质、最吸引人的性质：可理解性、可预测性和确定性。作为一种计算模型，线程具有极强的不确定性，程序员的工作就变成了修剪这种不确定性。
>
> —— “The Problem with Threads.” Edward Lee[^lee]

[^lee]: Edward A. Lee，“The Problem with Threads”，
[技术报告编号 UCB/EECS-2006-1](http://www.eecs.berkeley.edu/Pubs/TechRpts/2006/EECS-2006-1.html)，2006 年 1 月。
另见：_Computer_ 39, 5（2006 年 5 月），33–42。[DOI](https://doi.org/10.1109/MC.2006.180)

在接下来的几节中我们将看到，线程级编程是很**难**的。

### 在硬件上执行线程

非常抱歉，[^note-terminology] 我们还要再引入一组术语，用来描述线程在硬件中是如何工作的：

* **软件线程**是组成多线程进程的某一个线程。日常口头所说的“线程”通常指软件线程。
* 每个核心提供一个（或多个）实际执行指令的**硬件线程**。
* **活动线程**是当前被映射到某个硬件线程上并正在执行的软件线程。所有非活动的软件线程都要等待，直到能够执行。

[^note-terminology]: 引自[前面的章节](/courses/cs61c/learn/lec31#学习成果)：“由于处理器设计突然转向并行，与并行性相关的术语有**很多**，而且彼此关系密切。”

一个称为**操作系统**的特殊程序会把多个软件线程“多路复用”（multiplex）[^multiplex] 到可用的硬件线程上。在操作系统的帮助下，单核 CPU 可以让多个线程分时使用处理器，从而“并发”地执行许多线程，如下图所示。

[^multiplex]: **多路复用**（multiplex）指把多个通道合并到一个共享通道上（例如 [MUX](/courses/cs61c/learn/lec19#学习成果)）。在这里，可以把多路复用理解为让多个软件线程“分时共享”同一个硬件线程的一种方式。

![堆叠时间线，对比只含一个线程的进程与展开为多个控制线程的进程。竖直的时间线表示程序计数器在前进；多线程版本复制了指令指针轨迹，或表现出同一地址空间内的并发执行片段。](/learn/cs61c/assets/parallel-tlp-process-v-time-threads.webp)

*单核 CPU 上执行多个线程时，进程随时间推移的情况。*

### 操作系统：线程上下文切换

> 此处官方笔记嵌入了另一节的内容（#sec-os-overview），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>

在大多数现代计算机上，活动线程的数量远大于可用核心的数量，因此在任一时刻，大多数（软件）线程都处于空闲状态。操作系统通过称为**上下文切换**（context switching）的过程来管理哪些线程在哪个 CPU 上运行（这是它的众多任务之一）。

操作系统执行**线程上下文切换**主要有两个原因：

* 换出被阻塞的线程（例如缓存缺失、用户输入、网络访问、磁盘访问）。操作系统切换到另一个线程，避免 CPU 长时间停顿。
* 定时器（例如每 1 ms 切换一次活动线程）。即使硬件线程有限，操作系统也会切换到另一个线程，使多个线程能够并发执行。

> **注**：操作系统使线程并发成为可能
> 操作系统利用上下文切换，营造出许多活动线程在并发执行的假象。

要切换到进程中的另一个线程，操作系统会执行以下步骤：

1. 中断旧软件线程的执行，将它从硬件线程上移下来。把旧软件线程的状态（例如寄存器值（包括 PC 值）和栈指针）保存到内存中。由于同一进程中的线程共享内存，内存相关的各种表可以保留。[^vm]
1. 开始执行另一个软件线程。把它的状态（包括该线程的 PC 值）装入硬件线程的寄存器。然后读取 PC 的值（即新的活动线程下一条指令的地址），让硬件线程开始运行。

[^vm]: 这里的“内存相关的各种表”是口语化的说法，指为加快该进程的内存访问所需的全部附加信息，也就是缓存和[虚拟内存页表](/courses/cs61c/learn/lec36#学习目标)。

操作系统也可以通过上下文切换来多路复用不同的进程。进程上下文切换的内容留到[后面的章节](/courses/cs61c/learn/lec36#进程上下文切换)介绍。

### 硬件多线程

到目前为止，我们一直认为**一个核心**上运行**一个硬件线程**。有些架构支持**硬件多线程**（hardware multithreading），即在同一个核心上运行*多个硬件线程*。

* **逻辑 CPU**：实际上就是硬件线程的数量。
* **物理 CPU** 是硬件核心的真实数量；由于多线程，每个核心都可能对应多个逻辑 CPU。

Intel 芯片使用硬件多线程[^intel]，而许多现代 Apple 芯片则不使用。下面是在课程 hive 机器上运行 `lscpu` 命令[^hive-lscpu]的结果，它告诉我们这台机器有 6 个物理核心，每个核心 2 个线程，共 12 个逻辑 CPU。

```bash

$ lscpu
CPU(s):                   12
  On-line CPU(s) list:    0-11
Vendor ID:                GenuineIntel
  Model name:             Intel(R) Core(TM) 
                          i7-8700T CPU @ 2.40GHz
    CPU family:           6
    Model:                158
    Thread(s) per core:   2
    Core(s) per socket:   6
    Socket(s):            1
```

[^intel]: Intel 使用另一个术语来描述硬件多线程：超线程。术语真多！！

[^hive-lscpu]: `lscpu` 还会列出此机器上可用的扩展：`pu vme de pse tsc msr pae mce cx8 apic sep mtrr pge mca cmov pat pse36 clflush dts acpi mmx fxsr sse sse2 ss ht tm pbe syscall nx pdpe1gb rdtscp lm constant_tsc art arch_perfmon pebs bts rep_good nopl xtopology nonstop_tsc cpuid aperfmperf pni pclmulqdq dtes64 monitor ds_cpl vmx smx est tm2 ssse3 sdbg fma cx16 xtpr pdcm pcid sse4_1 sse4_2 x2a pic movbe popcnt tsc_deadline_timer aes xsave avx f16c rdrand lahf_lm abm 3dnowprefetch cpuid_fault epb pti ssbd ibrs ibpb stibp tpr_shadow flexpriority ept vpid ept_ad fsgsbase tsc_adjust bmi1 avx2 smep bmi2 erms invpcid mpx rdseed adx smap clflushopt intel_pt xsaveopt xsavec xgetbv1 xsaves dtherm ida arat pln pts hwp hwp_notify hwp_act_window hwp_epp vnmimd_clear flush_l1d arch_capabilities ibpb_exit_to_user`

> **注意**：硬件多线程不在范围内
>
> 硬件多线程不在本课程范围内。只需知道它存在，以便你能理解你计算机的规格。观看讲座视频以获取更多信息。
>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 33.4 - Thread-Level Parallelism I: Multithreading》<https://www.youtube.com/embed/_ZL8Z81yI5w>

>

硬件多线程的模型简要地画在下图中。在这里，每个核心可以同时运行多个线程。这两个硬件线程共享缓存、ALU 单元等资源，但拥有各自独立的状态（PC、寄存器等）。这种设计利用了“摩尔定律”带来的充裕晶体管数量。

![一个核心对外呈现多个硬件线程上下文的框图，各线程上下文拥有独立的 PC 和寄存器堆，同时共享执行单元与缓存，用以说明同时多线程或超线程式的重叠执行。](/learn/cs61c/assets/parallel-tlp-hardware-multithreading.webp)

*硬件多线程：多个线程在同一处理器中同时处于 *活跃* 状态。*

硬件多线程降低了上下文切换的开销。当活动硬件线程遇到缓存缺失时，可以快速换入另一个硬件线程并运行，直到原硬件线程所需的数据可用。

## OpenMP

### 学习成果

* 定义 OpenMP 线程。
* 编写使用 pragma `#pragma omp parallel` 利用 OpenMP 并行化的 C 代码。
* 编写使用 pragma `#pragma omp parallel for` 利用 OpenMP for 循环工作共享的 C 代码。解释工作共享的含义。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第34.2讲 - 线程级并行 II：OpenMP》<https://www.youtube.com/embed/--GhW3gvalE>

>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第34.1讲 - 线程级并行 II：并行编程语言》<https://www.youtube.com/embed/vyTwKNWKpLw>

>

**OpenMP** 代表“Open Multi-Processing”，是一个 API[^api]，为 C、C++ 和 Fortran 提供语言扩展。OpenMP 通过 [fork-join 模型](https://notes.cs61c.org/content/parallel-I/parallel-I-multithreading#fig-fork-join) 实现**多线程、共享内存并行**。

[^api]: 应用程序编程接口

OpenMP 是一个可移植、标准化的 API，受许多编译器支持，包括 GCC。我们可以用高级代码编写并行程序，然后轻松编译：

* 在你的 C 代码中包含 `<omp.h>` 库：`#include <omp.h>`
* 向你的 `gcc` 编译器提供一个额外标志：`gcc -fopenmp foo.c`

在 C 中，OpenMP 使用称为 **pragmas** 的编译器指令。Pragmas 是一种为语言扩展而提供的 [C 预处理器机制](/courses/cs61c/learn/lec03#c-预处理器宏define)。[^pragmas] OpenMP 使用这种机制，因为不认识某个 pragma 的编译器应当忽略它们，这意味着带有内嵌 OpenMP pragmas 的 C 代码仍然可以在顺序计算机上可行地编译和运行。

[^pragmas]: 本课程未涵盖的常见已实现 pragmas：结构体打包、符号别名、浮点异常模式。

### OpenMP Hello World

OpenMP C 程序：`hello_world.c`

```c

#include <stdio.h>
#include <omp.h>
int main() {
  /* Fork team of threads with private variable tid */
  #pragma omp parallel
  {
    int tid = omp_get_thread_num(); /* get thread id */
    printf("Hello World from thread = %d\n", tid);
    /* Only main thread does this */
    if (tid == 0) {
      printf("Number of threads = %d\n",
             omp_get_num_threads());
    }
  } /* All threads join main and terminate */
  return 0;
}
```

输出：

```bash
$ ./hello_world
Hello World from thread = 0
Number of threads = 12
Hello World from thread = 2
Hello World from thread = 7
Hello World from thread = 1
Hello World from thread = 9
Hello World from thread = 5
Hello World from thread = 8
Hello World from thread = 3
Hello World from thread = 11
Hello World from thread = 10
Hello World from thread = 4
Hello World from thread = 6
```

在上面的代码中，主线程派生出一组并行子线程。每个子线程并发执行并行区域（由 `parallel` 指令划定），随后控制权返回主线程。

### OpenMP 构造

#### 并行区域

**并行区域**是一段并行执行的代码段，由 `parallel` 构造划定。在[上面的代码](#openmp-hello-world)中，并行区域跨越第 6 行至第 14 行。

#### OpenMP 线程

OpenMP 会创建与环境变量 `OMP_NUM_THREADS` 中指定数量相同的**软件线程**。在执行期间，每个 OpenMP（软件）线程会被多路复用到可用的硬件线程上。

要指定线程数，请在并行区域外使用 `omp_set_num_threads(x);`。否则，默认情况下，OpenMP 线程数会被设置为该机器上硬件线程的最大数量。我们[之前](#硬件多线程)看到，课程 hive 机器有 12 个硬件线程。

| OpenMP 内建函数 | 描述 |
| :--- | :--- |
| `omp_set_num_threads(x);` | 将线程数设置为 x。 |
| `num_th = omp_get_num_threads();` | 获取线程数。 |
| `tid = omp_get_thread_num();` | 获取线程 ID 号。 |

完全可能指定比硬件线程更多的 OpenMP 线程。同一台机器上很可能还运行着其他并发任务。如果你的 OpenMP 并行区域有大量 I/O 或内存访问，多路复用在一定程度上不可避免。要警惕共享机器上过多的上下文切换：在高峰时段，对 OpenMP 程序进行计时可能会无意中测量共享机器的工作负载，而不是基准测试目标。当我们构建 [OpenMP DGEMM 基准测试](#学习成果-2) 时，可进一步阅读有关 OpenMP 计时的内容。

#### 共享变量与私有变量

OpenMP 既有共享变量，也有私有变量。

* **共享变量**，即所有线程读/写同一个变量。共享变量是在并行区域之外声明的变量、堆分配的变量以及静态变量。
* **私有变量**，即每个线程都有自己的变量副本。私有变量是在并行区域内部声明的变量；它们将被分配到该线程自己的栈帧中（复习 [本节](#线程状态) 中的线程状态）。

```c
  int var1, var2;
  char *var3 = malloc(…);
  #pragma omp parallel private(var2)
  {
    int var4;
    // var1 shared (default)
    // var2 private
    // var3 shared (heap)
    // var4 private (thread’s stack)
    …
  }
```

### 使用 `for` 的 OpenMP 工作共享

在我们的 [hello world 示例](#openmp-hello-world) 中，并行区域的工作被复制到所有 OpenMP 线程上。在实践中，我们可能希望编写用于**工作共享**的多线程程序，其中我们将工作 _拆分/划分_ 并 _分发_ 到各个 OpenMP 线程上。

OpenMP `for` 构造可以与并行区域中的 `for` 循环相关联。给定该构造，运行时系统决定将哪一块循环迭代分配给每个线程。从高层来看，代码

```c
#include <omp.h>

omp_set_num_threads(4);
#pragma omp parallel for
for (int i=0; i<100; i++) { 
    ...
}
```

将生成四个子线程：

1. `for (int i=0; i<25; i++) { … }`
1. `for (int i=25; i<50; i++) { … }`
1. `for (int i=50; i<75; i++) { … }`
1. `for (int i=75; i<100; i++) { … }`

上面这个 `#pragma omp parallel for` 指令的示例对于本课程中的大多数工作负载来说已经足够。有兴趣的话，这里涉及两个指令：

* `#pragma omp parallel` 声明一个并行区域
* `#pragma omp for` 在并行区域内声明一个工作共享 for 循环

如果一个并行区域就是一个巨大的 `for` 循环，我们可以用 `#pragma omp parallel for` 将这两个声明合并起来。有兴趣的话，可以查看[相关示例](#示例-3进一步了解-for-指令)。

### OpenMP 之外

并行编程没有通用的解决方案。OpenMP 假设采用 fork-join 模型，不过不同应用需要不同的模型。下表列出了 OpenMP 并行编程模型的优缺点。

| 假设 | 优点 | 缺点 |
| :-- | :-- | :-- |
| 线程是一种显式编程模型，程序员可以完全控制并行化 | - 编译器指令简单易用 <br/> - 遗留串行代码无需重写 | - 编译器必须支持 OpenMP（例如 gcc 4.2）<br/> -Amdahl 定律会在核数不太多之后就限制你 |
| 多个线程在共享内存环境中运行。 | - 降低内存需求<br/>- 程序员不必（那么）担心数据放置 | - 代码只能在共享内存环境中运行<br/> -同步共享资源的使用很困难 |

并行编程需求可能非常因具体问题而异——科学计算、机器学习、Web 服务器、I/O 密集型应用等。因此，可能需要其他模型——例如，用于进程级并行、具有并发独立任务的消息传递。

> **注**：展示一些并行编程语言
>
> * ActorScript
> * Ada
> * Afnix
> * Alef
> * Alice
> * APL
> * Axum
> * Chapel
> * Cilk
> * Clean
> * Clojure
> * Concurrent C
> * Concurrent Haskell
> * Concurrent ML
> * Concurrent Pascal
> * CUDA
> * Curry
> * E
> * Eiffel
> * Erlang
> * Fortran 90
> * Go
> * Io
> * Janus
> * Java
> * JoCaml
> * Join
> * Joule
> * Joyce
> * LabVIEW
> * Limbo
> * Linda
> * Modula-3
> * MultiLisp
> * Occam
> * occam-π
> * Orc
> * Oz
> * Pict
> * Reia
> * SALSA
> * Scala
> * SISAL
> * SR
> * Stackless Python
> * SuperPascal
> * VHDL
> * XC

## DGEMM：使用 OpenMP 的 MIMD

### 学习成果

* 将多线程矩阵乘法与串行程序进行比较。
* 使用不同的 `gcc` 优化标志比较性能：`-O0`、`-O2`、`-O3`。

本节是我们将 DGEMM 适配到本课程 hive 机器底层硬件的渐进式性能优化之旅中最后也是最大的一步。我们使用 OpenMP 编写能够利用多核的多线程代码。

在继续之前，我们建议复习：

* [DGEMM 基准测试](/courses/cs61c/learn/lec30#演示信息)
* 串行程序上的[性能优化](/courses/cs61c/learn/lec30#学习成果-3)
* [SIMD 架构上的 DGEMM](/courses/cs61c/learn/lec31#学习成果-2)

> 此处官方笔记嵌入了另一节的内容（#fig-dgemm），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>

> **提示**：使用 MIMD 的 DGEMM 基准测试
>
> 更新后的基准测试：
>
> * GCC：除非另有说明，否则不优化（标志 `-O0`）
> * 矩阵维度：512 × 512（具体矩阵可能因程序而异）
> * 计时库：`<openmp.h>`（不是 `<time.h>`）
> * 机器：课程 hive 机器（6 核、12 个硬件线程）
> * Intel SIMD 扩展：AVX（256 位宽的寄存器打包 **四个** 双精度浮点值）
>
> 示例基准测试代码见讲座。该基准测试将在未来学期托管在课程笔记上。

**计时** 对于非线程程序，我们使用 C 标准库 `<time.h>` 来测量程序时间。然而，在 Linux 上，`clock()` 会测量所有线程的 CPU 时间，这将导致整体**高**估。在下面的程序中，我们将使用 `omp_get_wtime()` 从主线程获取**挂钟时间**；该时间在主线程内是一致的，但在不同线程之间不一致。更多内容请参阅 [OpenMP 文档。](https://www.openmp.org/spec-html/5.0/openmpsu160.html)

**【OpenMP 计时】**

```c
#include <omp.h>
int main() {
  ...

  double start = omp_get_wtime();
  matrix_d_t* C = dgemm(A, B); // threaded
  double end = omp_get_wtime();

  // execution time in seconds
  double delta_time = end - start;
  ...
}
```

**【<time.h> 计时】**

> 此处官方笔记嵌入了另一节的内容（#code-time-h），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>

### DGEMM 11：OpenMP DGEMM

在[下方代码](#dgemm-11openmp-dgemm)中，第 5 行是使这段代码能在多个处理器上运行的唯一插入内容。第 5 行 `#pragma omp parallel for` 是一个 OpenMP pragma，告诉编译器在最外层循环中使用多个线程。编译得到的程序将最外层循环的工作分配到课程 hive 机器上的 12 个线程上。对于 512 x 512 的矩阵乘法，每个线程随后处理该循环的大约 42 次迭代。

**【DGEMM，MIMD】**

```c

matrix_d_t *dgemm_openmp(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols != B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);

  #pragma omp parallel for
  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j++) {
      double sum = 0;
      for (int k = 0; k < A->ncols; k++) {
        sum += A->data[i*A->ncols+k]*B->data[k*B->ncols+j];
      }
      C->data[i*C->ncols+j] = sum;
    }
  }
  return C;
}

```

**【DGEMM（原始）】**

> 此处官方笔记嵌入了另一节的内容（#code-dgemm），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>

即使没有 `gcc` 编译器优化，我们的多线程 OpenMP DGEMM 现在相比我们之前尝试过的所有优化都 _极其_ 快，_甚至与 NumPy 相比也是如此_：

```bash
C                  0.768672 seconds
python NumPy:      0.000964 seconds
registers:         0.277462 seconds
simd,naive:        0.416584 seconds
openmp:            0.131526 seconds
```

### DGEMM 12：OpenMP 分块 SIMD DGEMM

这是我们的最终程序优化。回想一下我们[之前](/courses/cs61c/learn/lec31#学习成果)说过的话：

> 此处官方笔记嵌入了另一节的内容（#sec-spmd），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>

[下面的代码](#dgemm-12openmp-分块-simd-dgemm)结合了我们的核心优化：

* 使用 Intel Intrinsics 利用 SIMD 进行浮点运算。
* 使用缓存分块，将 C 的多个元素的计算分块并同时进行。
* 使用 OpenMP 将最外层循环分摊到所有线程上。

**【DGEMM，OpenMP 分块 SIMD】**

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
matrix_d_t *dgemm_openmp_simd_block(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  #pragma omp parallel for
  for (int sj = 0; sj < B->ncols; sj += BLOCKSIZE) {
      for (int si = 0; si < A->nrows; si += BLOCKSIZE) {
            for (int sk = 0; sk < A->ncols; sk+= BLOCKSIZE) {
                matmul_simd_tile(si, sj, sk, A, B, C);
            }
    }
  }
  return C;
}

```

**【DGEMM 分块 SIMD】**

> 此处官方笔记嵌入了另一节的内容（#code-dgemm-simd-tile），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>

**【AVX 内建函数】**

> 此处官方笔记嵌入了另一节的内容（#code-dgemm-avx），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>

将 Intel SIMD 内建函数与 OpenMP 结合，得到了我们迄今为止最快的矩阵乘法：

```bash
C                  0.768672 seconds
python NumPy:      0.000964 seconds
registers:         0.277462 seconds
simd,naive:        0.416584 seconds
openmp:            0.131526 seconds
openmp,simd,tiled: 0.069595 seconds
```

### DGEMM 13：GCC 优化

同样，让我们使用不同的 `gcc` 优化标志进行编译，结果见下表。在某些优化标志下，SIMD 的运行速度大致相当。但总体而言，OpenMP 多线程版本运行得很快；这种只需极少代码修改就能获得的性能提升格外有吸引力。

*不同优化标志下多线程 DGEMM 的运行时间（单位：秒）。*

|  |  |  |  |  |
|---|---|---|---|---|
| 程序 | `-O0` | `-O1` | `-O2` | `-O3` |
| [DGEMM](/courses/cs61c/learn/lec30#dgemm-代码基准测试)（原始） | 0.768672 | 0.197168 | 0.197538 | 0.193889 |
| [DGEMM，朴素 SIMD](/courses/cs61c/learn/lec31#dgemm-simd-代码) | 0.416584 | 0.048405 | 0.049970 | 0.049045 |
| [DGEMM 分块 SIMD](/courses/cs61c/learn/lec31#dgemm-simd-代码) | 0.356344 | 0.033386 | 0.035177 | 0.037030 |
| [DGEMM，多线程](#dgemm-11openmp-dgemm) | 0.131526 | 0.050824 | 0.039006 | 0.046711 |
| [DGEMM，多线程，分块 SIMD](#dgemm-12openmp-分块-simd-dgemm) | 0.069595 | 0.012494 | 0.012640 | 0.013847 |

## OpenMP 示例

### 示例 1：数组

OpenMP C 程序：`for.c`

```c
#include <stdio.h>
#include <omp.h>
int main() {
  omp_set_num_threads(4);
  int a[] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9};
  const int N = sizeof(a)/sizeof(int);

  #pragma omp parallel for
  for (int i = 0; i < N; i++) {
    printf("thread %d, i = %2d\n", omp_get_thread_num(), i);
    a[i] = a[i] + 10 * omp_get_thread_num();
  }

  for (int i = 0; i < N; i++) {
    printf("%02d ", a[i]);
  }
  printf("\n");
  return 0;
}
```

输出：

```bash
$ gcc -fopenmp -o for for.c
$ ./for
thread 0, i =  0
thread 1, i =  3
thread 2, i =  6
thread 3, i =  8
thread 0, i =  1
thread 1, i =  4
thread 2, i =  7
thread 3, i =  9
thread 0, i =  2
thread 1, i =  5
00 01 02 13 14 15 26 27 38 39 
```

### 示例 2：计算 $\pi$

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 34.3 - 线程级并行 II：计算 Pi》<https://www.youtube.com/embed/bqdaOK9mHeU>

>

我们可以用数值积分[^compute-pi]计算 $\pi$：

$$\pi = \int_0^1 \frac{4.0}{1+x^2} dx$$

[^compute-pi]: 复习微积分（例如，[wikipedia](https://en.wikipedia.org/wiki/Pi)），或者相信我。简要地说：单位圆满足笛卡尔坐标方程 $x^2 + y^2 = 1$。圆上半部分的弧长是 $\pi = \int_{-1}^1 \frac{dx}{\sqrt{1 - x^2}}$。使用微积分法则得到 $\pi = \int_0^1 \frac{4}{1+x^2} dx$。

我们可以用黎曼和将积分近似为 $N$ 个矩形之和：

$$\pi \approx \sum_{i=0}^N F(x_i) \Delta x,$$

其中第 $i$ 个矩形的宽度为 $\Delta x$，高度为区间 $i$ 中点处的 $F(x_i) = \frac{4}{1+x^2}$。

> 🎥 官方讲座视频（YouTube）：《本节代码相关的幻灯片。访问[原始 Google Slides](https://docs.google.com/presentation/d/1XyhToa61fNXXBWOOerjT5AgiJs_-iLQI/edit?usp=sharing&ouid=113745915748997113650&rtpof=true&sd=true)》<https://docs.google.com/presentation/d/e/2PACX-1vQj4u8ExC2O8m288BGtkBQzM8SE0bj8TQDCTo9a06ZGIZ-fFBP2y4CDS9Ih_3U0hw/pubembed?start=false&loop=false>

*下方代码的幻灯片版本，附有一些额外图表。*

**【串行 Pi】**

```c
#include <stdio.h>

int main(void) {
  const long num_steps = 10;
  double step = 1.0/((double) num_steps);
  double sum = 0.0;
  for (int i = 0; i < num_steps; i++) {
    double x = (i + 0.5) * step;
    sum += 4.0 * step/(1.0 + x*x);
  }
  printf("pi = %6.12f\n", sum);

  return 0;
}
```

输出：

```bash
pi = 3.142425985001
```

类似于 $\pi$，但不太准确。让我们增加 `num_steps` 并并行化。

**【并行化 1】**

```c
#include <stdio.h>
#include <omp.h>

int main(void) {
  const long num_steps = 10;
  double step = 1.0/((double) num_steps);
  double sum = 0.0;
  #pragma omp parallel for
  for (int i = 0; i < num_steps; i++) {
    double x = (i + 0.5) * step;
    sum += 4.0 * step/(1.0 + x*x);
  }
  printf("pi = %6.12f\n", sum);

  return 0;
}
```

问题：每个线程都需要访问共享变量 `sum`。但多个线程并发更新 `sum` 会导致 [数据竞争](/courses/cs61c/learn/lec33#学习目标)！

**【并行化 2】**

计算一个 `sum` 数组，将其分块为黎曼和的各个分量。然后，将 `sum` 数组的元素相加。

```c
#include <stdio.h>
#include <omp.h>

int main(void) {
  const int NUM_THREADS = 4;
  omp_set_num_threads(NUM_THREADS);

  double sum[NUM_THREADS];
  for (int tid = 0; tid < NUM_THREADS; tid++) {
    sum[tid] = 0;
  }

  const long num_steps = 10;
  double step = 1.0/((double) num_steps);
  #pragma omp parallel
  {
    int tid = omp_get_thread_num();
    for (int i = tid; i < num_steps; i+= NUM_THREADS) {
      double x = (i + 0.5) * step;
      sum[tid] += 4.0 * step/(1.0 + x*x);
      printf("i = %3d, tid = %3d\n", i, tid);
    }
  }

  double pi = 0;
  for (int tid = 0; tid < NUM_THREADS; tid++) {
    pi += sum[tid];
  }
  printf("pi = %6.12f\n", pi);

  return 0;
}
```

输出：

```bash
$ ./pi
i =  1,  tid =  1
i =  0,  tid =  0
i =  2,  tid =  2
i =  3,  tid =  3
i =  5,  tid =  1
i =  4,  tid =  0
i =  6,  tid =  2
i =  7,  tid =  3
i =  9,  tid =  1
i =  8,  tid =  0
pi = 3.142425985001
```

**【并行化 3：扩大规模】**

扩大规模：`num_steps` = 10<sup>6</sup>

```c
#include <stdio.h>
#include <omp.h>

int main(void) {
  const int NUM_THREADS = 4;
  omp_set_num_threads(NUM_THREADS);

  double sum[NUM_THREADS];
  for (int tid = 0; tid < NUM_THREADS; tid++) {
    sum[tid] = 0;
  }

  const long num_steps = 1000000;
  double step = 1.0/((double) num_steps);
  #pragma omp parallel
  {
    int tid = omp_get_thread_num();
    for (int i = tid; i < num_steps; i+= NUM_THREADS) {
      double x = (i + 0.5) * step;
      sum[tid] += 4.0 * step/(1.0 + x*x);
      // printf("i = %3d, tid = %3d\n", i, tid);
    }
  }

  double pi = 0;
  for (int tid = 0; tid < NUM_THREADS; tid++) {
    pi += sum[tid];
  }
  printf("pi = %6.12f\n", pi);

  return 0;
}
```

输出：

```bash
$ ./pi
pi = 3.141592653590
```

验证有多少位数字是正确的！

本示例改编自 SC08 的 OpenMP “Hands On Tutorial”。[^openmp-sc08] 查看原始[幻灯片 PDF](https://www.openmp.org/wp-content/uploads/omp-hands-on-SC08.pdf)。
[^openmp-sc08]: Tim Mattson 与 Larry Meadows，SC08 OpenMP “Hands On Tutorial”，2008 年。 [访问 OpenMP 网站](https://www.openmp.org/uncategorized/sc08-openmp-hands-on-tutorial-available/)

### 示例 3：进一步了解 `for` 指令

本节进一步阐述在[前面的小节](#使用-for-的-openmp-工作共享)中描述的 OpenMP 指令 `for`。请考虑下面的程序，它使用一个循环来为巨大的堆分配数组的各元素赋值：

```c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  for (int i = 0; i < LENGTH; i++) {
      arr[i] = ...;
  }
}
```

在下方卡片之间切换，以比较该程序的不同并行化方案。假设此机器上的 `OMP_NUM_THREADS` 为 12。

**【代码 1】**

```c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel
  {
    for(int i = 0; i < LENGTH; i++) {
      arr[i] = ...;
    }
  }
}
```

**【代码 2】**

```c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel
  {
    int tid = omp_get_thread_num();
    int num_threads = omp_get_num_threads();
    for(int i = tid; i < LENGTH; i+= num_threads) {
      arr[i] = ...;
    }
  }
}
```

**【代码 3】**

```c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel
  {
    int tid = omp_get_thread_num();
    int num_threads = omp_get_num_threads();
    int thread_start = tid * LENGTH / num_threads;
    int thread_end = (tid+1)*LENGTH / num_threads;
    for(int i = thread_start; i < thread_end; i++) {
      arr[i] = ...;
    }
  }
}
```

**【代码 4】**

```c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel
  {
    #pragma omp for
    for(int i = 0; i < LENGTH; i++) {
      arr[i] = ...;
    }
  }
}
```

**【代码 5】**

```c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel for
  for(int i = 0; i < LENGTH; i++) {
    arr[i] = ...;
  }
}
```

**【解释 1】**

重复工作。for 循环重复 12 次，因此每个数组元素被赋值 12 次。

**【解释 2】**

在线程之间“交错”数组访问。如果有 12 个 OpenMP 线程，那么线程 0 访问元素 0、12、24 等；线程 1 访问元素 1、13、25 等。可能造成浪费的内存访问模式。

**【解释 3】**

“Chunks”数组按线程分段。如果有 12 个 OpenMP 线程，那么线程 0 访问元素 0 到 `LENGTH/12 - 1`；线程 1 访问元素 `LENGTH/12` 到元素 `2*LENGTH/12`，依此类推。与代码 4 和代码 5 相同。

**【解释 4】**

与代码 3 和代码 5 相同。这里，`#pragma omp for` 指令指定循环工作共享，随后通过 OpenMP 进行规划。

**【解释 5】**

与代码 3 和代码 4 相同。与代码 4 一样，循环工作共享由 OpenMP 进行规划，不过由于组合指令 `#pragma omp parallel for`，代码更具可读性。

