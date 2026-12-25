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

    对于当今的技术，我们已经达到了实际最大值——通用计算机约为 5GHz。由于功耗和**功耗墙**，我们基本上已经停在那里，也就是说，我们根本无法让这些芯片保持足够低的温度以大幅提升速度。见图 fig-moores-multicore。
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

1. 每个处理器（核心）都独立于其他处理器（核心）执行一个**指令流**，即**线程**。我们将在[后面的章节](#learning-outcomes)中讨论线程。

    * 每个核心都有自己的数据通路：PC、寄存器、ALU 等。
    * 每个核心都有自己的一组更高层级的缓存：L1 缓存和 L2 缓存。
1. **共享内存模型**：所有处理器（核心）都访问同一块共享内存。我们将在[后面的章节](/courses/cs61c/learn/lec33#学习成果)中讨论缓存一致性。

    * 所有核心共享主存（DRAM），有时也共享 L3 缓存。
    * 优点：处理器（核心）可以通过向共享内存中的公共位置存储/从其中加载来进行协调和通信。芯片上也可以只有一个 DRAM 单元。
    * 缺点：处理器之间的通信必须使用较慢的 DRAM 介质；回想我们的[延迟类比](/courses/cs61c/learn/lec09#寄存器)，这个瓶颈就像每次核心间通信都要“去萨克拉门托”。核心之间的同步[^synchronization]会强制某种执行串行化，而[阿姆达尔定律](/courses/cs61c/learn/lec30#学习成果)最终会成为任何多核性能提升的绊脚石。

[^synchronization]: 同步是指多个执行线程（通常位于不同核心上）尝试协调如何在同一时间读写同一位置。正如我们将在[后面的章节](/courses/cs61c/learn/lec33#数据竞争)中看到的，同步会强制某种执行串行化。

[^multicore-terminology]:（学究式脚注）微处理器是单个集成电路上的处理器。多处理器就是[上面](#多核执行模型)描述的执行模型。因此，**多核处理器**实际上应该被称为“多处理器微处理器”，但如今大多数人使用前者，因为后者存在命名冗余。为什么多处理器术语如此令人困惑？因为许多相关的并行处理思想是同时被探索的，而且它们现在都在使用。

该模型如 fig-multicore-model 所示。处理器 0 和处理器 1 是这个双核多核处理器中的两个核心。

![多核处理器平面图的近视图：两个或更多带标签的核心、私有的 L1 缓存、共享的末级缓存或系统代理，以及作为简化方框的时钟域或电源域。核心间通信路径展示了共享硅片的硬件线程与独立芯片的对比。](/learn/cs61c/assets/parallel-tlp-multicore-model.webp)

*多核处理器执行模型强制采用共享内存模型。*

> **注**：显示 fig-multicore-model 的说明
>
> * 每个核心都有自己的数据通路，以及自己的控制单元、自己的程序计数器和自己的寄存器堆。因此，每个核心都可以完全自主运行；一个核心可以执行 `add`，而另一个核心使用完全独立的寄存器执行 `sub` 指令。
> * 两个核心访问同一内存（即，我们不会将内存硬件需求翻倍）。[^vm] 这就是**共享内存模型。**
> * 两个核心还访问相同的 I/O 接口。
>
> [^vm]:  我们在 fig-multicore-model 中没有展示缓存，但每个核心都会有自己的 L1 和 L2 缓存。我们将在后续章节讨论 [虚拟内存](/courses/cs61c/learn/lec36#学习目标)。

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

1. How do different processors (cores) share data? Via a shared-memory multiprocessor, as discussed [above](#多核执行模型).

1. How do different processors coordinate/communicate? We will discuss this more when we cover [synchronization](/courses/cs61c/learn/lec33#学习成果-1). At a high-level:

    * Shared variables in memory and load/store instructions
    * Coordinated access to shared data through synchronization primitives (e.g., locks) that restrict access to one processor at a time

[^apple-m4]: Read more about Apple's performance and efficiency cores on [Wikipedia](https://en.wikipedia.org/wiki/Apple_M4) and the 2024 Apple press release, ["Apple introduces M4 Pro and M4 Max"](https://www.apple.com/newsroom/2024/10/apple-introduces-m4-pro-and-m4-max/).

### More Parallel Computing Systems

Parallelism exists at different scales—beyond the multicore systems we discuss in this course.

Historically, **parallel computing systems** primarily referred to **distributed computing systems** where multiple machines were wired via Ethernet to work on pieces of a pre-divided job. Nowadays, distributed computing systems refer to **supercomputers** and **datacenters**. The former are massive server racks found in national labs and crunch through floating-point data for climate simulations, neural networks and more.[^savio] The latter are the systems that power our cloud computing frameworks today.

[^savio]: Read about the [Savio supercomputer](https://research-it.berkeley.edu/services-projects/high-performance-computing-savio) at UC Berkeley.


![Wide interior photograph of a Google data center aisle with rows of server racks, cable trays, and overhead lighting in Council Bluffs, Iowa.](/learn/cs61c/assets/parallel-tlp-datacenter-google.webp)

*Google Datacenter, in Council Bluffs, Iowa. [Google Europe Blog 2012](https://europe.googleblog.com/2012/10/googles-data-centres-inside-look.html), [Data Center Photo Gallery](https://datacenters.google/discover-more/photo-gallery/).*


To learn more about **warehouse-scale computing**, check out the bonus lectures in this course.

## Threads

### Learning Outcomes

* Define thread, program, and process.
* Differentiate between software thread and hardware threads.
* Explain how (and why!) the OS performs context switches.
* Explain at a high-level how single-core processors can run multithreaded programs, and how multicore processors can speed up execution of such programs.


> **注**：🎥 Lecture Video
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 33.3 - Thread-Level Parallelism I: Threads》<https://www.youtube.com/embed/86m2GDIlcxA>

>


A **thread** (short for a **thread of execution**) is a single stream of instructions. A **process** is an instance of a currently running program. A process is composed of a single thread's execution, or multiple threads, which execute **concurrently**.

Threads are an easy way to describe/think about parallelism, but their implementation is quite complicated and out of the scope of this course. Nevertheless, we describe some details that will help you understand the **thread model of execution**.

### Thread model of execution

#### Thread state

Each thread maintains state as shown in fig-single-multi-thread:

* Values of its own registers (including stack pointer)
* Value of its own program counter (PC)
* Shared memory (heap, global variables) with other threads


![Side-by-side process diagrams: left process box encloses one thread of execution with a single stack and register context; right process box encloses several threads each with its own stack pointer region but shared code and heap segments. Annotations highlight what is duplicated versus shared.](/learn/cs61c/assets/parallel-tlp-single-v-multi-thread.webp)

*Single-threaded process vs. multi-threaded process.*


#### Fork-Join Model

We assume that multi-threaded processes run using the **fork-join model** in fig-fork-join:


![Fork-join timeline: a main thread proceeds serially, then a fork point fans out into several parallel child segments that execute concurrently, each with its own labeled interval, before a join barrier resynchronizes all paths back to a single continuation on the main thread. Vertical synchronization lines mark fork and join events.](/learn/cs61c/assets/parallel-tlp-fork-join-model.webp)

*Fork-join model over time with multiple parallel tasks off the main thread. **Top**: Parallel Task I is composed of concurrent threads A, B, C; Task II is composed of A, B, C, and D; Task III is composed of A, B. **Bottom**: Main Thread forks into the three threads for Parallel Task I, then joins, then forks into the four threads for Parallel Task II, then joins, then forks into the two threads for Parallel Task III, then joins and finishes execution.*


* The "main thread" executes sequentially until the first parallel task region.
* **Fork**: When the first parallel task region is encountered, the main thread then creates a team of parallel subthreads, which execute to completion.
* **Join**: When subthreads complete their parallel task region, they synchronize and terminate, leaving only the main thread. The main thread then executes sequentially until it needs to fork another parallel task region.


> **注意**：Multi-threaded programs can run on single-core _and_ multi-core systems!
>
> A thread is simply a single stream of instructions that must be executed sequentially to perform some task. Up until now, we have effectively called this a "program" or "process." Given the above definition, it is therefore possible to execute a multi-threaded program on **both multi-core and single-core architectures.**
>
> Revisiting our terminology from an [earlier section](/courses/cs61c/learn/lec31#学习成果):
>

> 此处官方笔记嵌入了另一节的内容（#tab-hw-sw-parallelism），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>
>
> Threads enable **concurrent** execution of different parts of a process. Multicore systems enable **parallel** execution of multiple threads.
>


### A Warning about Threads

From UC Berkeley Professor Emeritus Edward Lee:

> Although threads seem to be a small step from sequential
computation, in fact, they represent a huge step. They discard the most essential and appealing properties of sequential computation: understandability, predictability, and determinism. Threads, as a model of computation, are wildly nondeterministic, and the job of the programmer becomes one of pruning that nondeterminism.
>
> -- "The Problem with Threads." Edward Lee[^lee]

[^lee]: Edward A. Lee. "The Problem with Threads."
[Technical Report No. UCB/EECS-2006-1](http://www.eecs.berkeley.edu/Pubs/TechRpts/2006/EECS-2006-1.html). January 2006.
See also: _Computer_ 39, 5 (May 2006), 33–42. [DOI](https://doi.org/10.1109/MC.2006.180)

As we will see over the next few sections, thread-level programming is **hard**.

### Executing Threads on Hardware

We are so sorry,[^note-terminology] but we will introduce one more set of terms to describe how threading works in hardware:

* A **software thread** is one of the threads that composes a multi-thread process. When we colloquially say "thread," we are usually referring to a software thread.
* Each core provides one (or more) **hardware threads** that actively execute instructions.
* An **active thread** is a software thread that is currently mapped to a hardware thread and executing. All software threads that are not active wait until they are able to execute.

[^note-terminology]: From an [earlier section](/courses/cs61c/learn/lec31#学习成果): "Because of the abrupt shift in processor design towards parallelism, there are a LOT of closely related terms when it comes to parallelism."

A special program called the **Operating System** "multiplexes"[^multiplex] multiple software threads onto the available hardware threads. With the OS's help, a single-core CPU can "concurrently" execute many threads by time-sharing the processor between the threads, as shown in fig-process-v-time-threads.

[^multiplex]: To **multiplex** means to combine multiple channels into one shared channel (e.g., [MUX](/courses/cs61c/learn/lec19#学习成果)). In this case, think of multiplexing as a way that multiple software threads can "time share" the same hardware thread.


![Stacked timeline comparing one process containing a single thread against another process expanded into multiple threads of control. Vertical time lines show program counters advancing; the multithreaded version duplicates instruction pointer tracks or shows concurrent bursts inside one address space.](/learn/cs61c/assets/parallel-tlp-process-v-time-threads.webp)

*Process over time when executing multiple threads on a single-core CPU.*


### The OS: Thread Context Switch


> 此处官方笔记嵌入了另一节的内容（#sec-os-overview），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>

On most modern computers, the number of active threads is much larger than the number of available cores, so most (software) threads are idle at any given time. The OS is responsible for (among other tasks) managing which threads get run on which CPU via a process called **context switching**.

The OS performs a **thread context switch** for two main reasons:

* Switch out blocked threads (e.g., cache miss, user input, network access, disk access). The OS switches to another thread to avoid stalling the CPU for an extended amount of time.
* Timer (e.g., switch active thread every 1 ms). The OS switches to another thread to allow multiple threads to execute concurrently, even when hardware threads are limited.


> **注**：The OS enables thread concurrency
> The OS uses context switching to give the illusion of many active, concurrently executing threads.


To switch to a different thread in the process, the OS does the following:

1. Removes the old software thread from the hardware thread by interrupting its execution. Save the old software thread's state, e.g., register values (including PC value) and stack pointer to memory. Because threads in the same process share memory, we keep any memory tables.[^vm]
1. Start executing a different software thread. Load its state into the hardware thread's registers (including the thread's PC value). Then, run the hardware thread by reading the value of the PC (which is the address of the next instruction of the newly active thread).

[^vm]: We use the term "memory tables" colloquially here to refer to all extra information to speed up memory access needed for this particular process. We mean caches and [virtual memory page tables](/courses/cs61c/learn/lec36#学习目标).

The OS can also perform context switches to multiplex different processes. We leave the description of process context switches to a [later section](/courses/cs61c/learn/lec36#进程上下文切换)

### Hardware Multithreading

Up until now we have maintained that **one core** has **one hardware thread** running on it. Some architectures can support **hardware multithreading**—when we run *m*ultiple hardware threads* on the same core.

* **Logical CPUs**: Effectively, the number of hardware threads.
* **Physical CPUs** are the true number of hardware cores, where each core could potentially have multiple logical CPUs due to multithreading.

Intel chips use hardware multithreading[^intel], whereas many modern Apple chips do not. The below `lscpu` command[^hive-lscpu] run on our course hive machines tells us that we have six physical cores and two threads per core for a total of 12 logical CPUs.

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

简而言之——硬件多线程模型见图 fig-hardware-multithreading。在这里，每个核心可以同时运行多个线程。这两个硬件线程共享诸如 cache、ALU 单元等资源，但拥有各自独立的状态（PC、寄存器等）。这种设计利用了“摩尔定律”，因为晶体管数量充足。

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

要指定线程数，请在并行区域外使用 `omp_set_num_threads(x);`。否则，默认情况下，OpenMP 线程数会被设置为该机器上硬件线程的最大数量。我们[之前](#hardware-multithreading)看到，课程 hive 机器有 12 个硬件线程。

| OpenMP 内建函数 | 描述 |
| :--- | :--- |
| `omp_set_num_threads(x);` | 将线程数设置为 x。 |
| `num_th = omp_get_num_threads();` | 获取线程数。 |
| `tid = omp_get_thread_num();` | 获取线程 ID 号。 |

完全可能指定比硬件线程更多的 OpenMP 线程。同一台机器上很可能还运行着其他并发任务。如果你的 OpenMP 并行区域有大量 I/O 或内存访问，多路复用在一定程度上不可避免。要警惕共享机器上过多的上下文切换：在高峰时段，对 OpenMP 程序进行计时可能会无意中测量共享机器的工作负载，而不是基准测试目标。当我们构建 [OpenMP DGEMM 基准测试](#学习成果-1) 时，可进一步阅读有关 OpenMP 计时的内容。

#### 共享变量与私有变量

OpenMP 既有共享变量，也有私有变量。

* **共享变量**，即所有线程读/写同一个变量。共享变量是在并行区域之外声明的变量、堆分配的变量以及静态变量。
* **私有变量**，即每个线程都有自己的变量副本。私有变量是在并行区域内部声明的变量；它们将被分配到该线程自己的栈帧中（复习 [本节](#thread-state) 中的线程状态）。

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

并行编程没有通用的解决方案。OpenMP 假设采用 fork-join 模型，不过不同应用需要不同的模型。tab-tlp-pros-cons 列出了 OpenMP 并行编程模型的优点。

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

同样，让我们在 tab-dgemm-gcc-mimd 中使用不同的 `gcc` 优化标志进行编译。在某些优化标志下，SIMD 的运行速度大致相当。但总体而言，OpenMP 多线程版本运行得很快；这种只需极少代码修改就能获得的性能提升格外有吸引力。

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

扩大规模：`num_steps` = 10{sup}`6`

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

<!-- tab-set -->

本示例改编自 SC08 的 OpenMP “Hands On Tutorial”。[^openmp-sc08] 查看原始[幻灯片 PDF](https://www.openmp.org/wp-content/uploads/omp-hands-on-SC08.pdf)。
[^openmp-sc08]: Tim Mattson and Larry Meadows, SC08 OpenMP “Hands On Tutorial.” 2008. [访问 OpenMP 网站](https://www.openmp.org/uncategorized/sc08-openmp-hands-on-tutorial-available/)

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

<!-- tab-set-->





<!-- GOT TO HERE

make two different tab sets, which are synced-->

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

<!-- tab-set-->