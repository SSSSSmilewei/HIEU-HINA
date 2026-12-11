> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 数据竞争、临界区

### 学习目标

* 定义数据竞争。
* 在 OpenMP 中指定临界区以同步线程。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 35.1 讲 - 线程级并行 III：硬件同步》<https://www.youtube.com/embed/tJ9dqPYGb4E>

<!-- TODO: find timestamps and break up this section.
atomic operations
RISC-V critical section
openMP critical section
openMP locks
openMP for loop
deadlock
openMP timing
-->

正如[之前](#sec-thread-state)所讨论的，线程在共享内存模型下运行，其中不同线程可以读取和写入内存中的同一位置。

考虑下面的程序。使用 **四个** OpenMP 线程运行该程序后，`x` 的可能值是什么？

```c

#include <stdio.h>
#include <omp.h>
int main() {
  int x = 0;                        /* shared variable */
  #pragma omp parallel
  {
    x += 1;
  }
}
```

### 数据竞争

如果满足以下条件，两次内存访问就构成**数据竞争**：

* 它们来自不同线程，且访问同一位置；
* 至少有一次是写操作；并且
* 它们先后发生。

在我们的多线程执行模型中，来自不同线程的指令在时间上**交错**执行，从而导致数据竞争。[^data-hazard]

[^data-hazard]: 数据竞争**不是**一种[_数据冒险_](#block-def-hazard-data)。虽然_数据冒险_源于流水线处理器架构上的指令级并行，但**数据竞争**甚至可以在单周期处理器上发生。**数据竞争**源于没有确定线程_之间_的指令执行顺序——即哪个线程先访问内存。

让我们将[示例代码](#code-data-race)中的并行部分转换为下面三条 RISC-V 指令。使用四个 OpenMP 线程时，共有四组三条指令需要执行。每个线程都访问（共享）内存中的同一变量 `x`，但使用自己的寄存器 `t0` 副本进行算术运算，从而导致数据竞争。

```bash
lw t0 0(sp)   # x @ sp
addi t0 t0 1
sw t0 0(sp)
```

由于这十二条指令的执行交错方式有很多种可能，`x` 的最终值并不总是相同。[^correctness] 考虑下面的情况。

[^correctness]: 形式上，一个多线程程序只有在任意线程交错执行都产生相同结果时，才被认为是正确的。我们的 [example code](#code-data-race) 是一个不正确的程序。对于好奇的读者，load 和 store 指令对共有 $8!/(2!)^4 = 2520$ 种不同的可能顺序（或者，如果我们认为所有线程都相同，则有 105 种顺序）。

**【情况 1】**

情况 1：所有线程按顺序运行。

| 线程 | 指令 | `x` 内存访问 |
| :-- | :-- | :-- | 
| 1 | load | 读 `x`：0 |
| 1 | store | 写 `x`：1 |
| 2 | load | 读 `x`：1 |
| 2 | store | 写 `x`：2 |
| 3 | load | 读 `x`：2 |
| 3 | store | 写 `x`：3 |
| 4 | load | 读 `x`：3 |
| 4 | store | 写 `x`：4 |

`x` 的最终值：4

**【情况 2】**

情况 2：线程“完美”交错。

| 线程 | 指令 | `x` 内存访问 |
| :-- | :-- | :-- | 
| 1 | load | 读 `x`：0 |
| 2 | load | 读 `x`：0 |
| 3 | load | 读 `x`：0 |
| 4 | load | 读 `x`：0 |
| 1 | store | 写 `x`：1 |
| 2 | store | 写 `x`：1 |
| 3 | store | 写 `x`：1 |
| 4 | store | 写 `x`：1 |

`x` 的最终值：1

**【情况 3】**

情况 3：线程 1 的 store 最后执行。

| 线程 | 指令 | `x` 内存访问 |
| :-- | :-- | :-- | 
| 1 | load | 读 `x`：0 |
| 2 | load | 读 `x`：0 |
| 2 | store | 写 `x`：1 |
| 3 | load | 读 `x`：1 |
| 3 | store | 写 `x`：2 |
| 4 | load | 读 `x`：2 |
| 4 | store | 写 `x`：3 |
| 1 | store | 写 `x`：1 |

`x` 的最终值：1

### OpenMP 中的临界区

为了保证多线程程序的正确性，我们经常需要**同步**线程，即协调它们的执行。
最常见的是，我们必须确定一个线程何时完成写入，以便另一个线程可以安全地读取。

> **注意**：同步
>
> 多线程最难的部分是通过同步线程来理解和维护程序正确性[^correctness]。
>

同步可以在用户级例程中指定，即在更高层语言中指定。**临界区**是一段必须一次由单个线程执行的代码，从而强制实现同步。一旦一个线程进入临界区，它就可以安全地执行该临界区中的所有代码，因为它知道自己是当时_唯一_能够执行该区域的线程。

我们讨论两种 OpenMP 同步构造：

* `#pragma omp critical`：在并行代码段中创建临界区。[OpenMP 文档](https://www.openmp.org/spec-html/5.0/openmpsu89.html)
* `#pragma omp barrier`：强制所有线程等待，直到所有线程都到达屏障。[OpenMP 文档](https://www.openmp.org/spec-html/5.0/openmpsu90.html)

回到我们的[示例代码](#code-data-race)，我们可以指定一个临界区并防止任何数据竞争：

```c

#include <stdio.h>
#include <omp.h>
int main() {
  int x = 0;                        /* shared variable */
  #pragma omp parallel
  {
    #pragma omp critical    
    {
      x += 1;
    }
  }
}
```

> **注意**：阿姆达尔定律
>
> 注意，正确的程序是线程按顺序执行给定临界区的程序。然而，在我们的[修改后代码](#code-data-race-critical)中，整个程序现在变成了一个大临界区！我们实际上设计了一个串行程序。如果临界区太大，阿姆达尔定律会削减任何性能收益。
>
> 归根结底，OpenMP 最适合用于工作共享，例如与 `for` 循环一起使用。对于处理大量共享内存的程序，还有更好的选择。

### 数据竞争示例

#### OpenMP Hello World：加法

> **提示**：快速检查
>
> 假设我们将我们的[OpenMP Hello World](#code-hello-world-openmp)修改为[下面的代码](#code-hello-world-openmp-add)。当我们用 12 个 OpenMP 线程运行该程序时，`x` 的值会按顺序打印吗？为什么或为什么不？
>

```c

#include <stdio.h>
#include <omp.h>
int main() {
  int x = 0;                        /* shared variable */
  #pragma omp parallel
  {
    int tid = omp_get_thread_num(); /* private variable */
    #pragma omp critical    
    {
      x++;
    }
    printf("Hello World from thread = %d, x = %d\n", tid, x);

    #pragma omp barrier
    if (tid == 0) {
      printf("Number of threads = %d\n", omp_get_num_threads());
    }
  }
}
```

> **注**：显示答案
>
> 不会；它会变化。一次输出运行：
>

```bash
Hello World from thread = 11, x = 10
Hello World from thread = 01, x = 1
Hello World from thread = 06, x = 11
Hello World from thread = 07, x = 7
Hello World from thread = 09, x = 8
Hello World from thread = 03, x = 9
Hello World from thread = 04, x = 5
Hello World from thread = 10, x = 3
Hello World from thread = 08, x = 2
Hello World from thread = 00, x = 12
Number of threads = 12
Hello World from thread = 02, x = 6
Hello World from thread = 05, x = 4
Final value of x: 12
```

>
> 因为第 10 行位于临界区中，所以 `x` 的值会被正确更新。然而，第 12 行的 `printf` _不是_ 临界区的一部分，并且 `x` 值较大的线程可能比 `x` 值较小的线程先打印。  
>

> **提示**：快速检查
>
> 考虑在[前面的小节](#sec-dgemm-mimd)中讨论过的 DGEMM OpenMP 代码：

> 此处官方笔记嵌入了另一节的内容（#code-dgemm-openmp），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-tlp/>
>
> 为什么没有指定临界区，尽管每个（工作共享）线程都会更新 `C` 的元素？

> **注**：显示答案
>
> 首先，复习[数据竞争](#sec-data-race)的定义。 
>
> 考虑最内层循环中的所有内存访问（即对于 `j` 和 `k` 的所有取值），假设两个不同的线程分别运行 `i = 0` 和 `i = 1` 迭代。下面我们说明，这些内存访问都不会导致竞争：
>
> * 变量 `sum` 声明在并行区内；它不会跨线程共享。
> * 读取元素 $A_{ik}$：没有数据竞争，因为两个线程的访问都不是写。
> * 读取元素 $B_{kj}$：没有数据竞争，因为两个线程的访问都不是写。
> * 写入元素 $C_{ij}$：没有数据竞争。虽然两个线程的访问都是写，但元素 $C_{0j}$ 和 $C_{1j}$ 不同，因此写入的是不同位置。[^cache-coherency]
>
> [^cache-coherency]: 如果内存层次结构中包含缓存，那么两个线程很可能各自在各自的缓存中拥有同一 `C` 块的副本。因此，虽然没有数据竞争，但这些副本会“不同步”。要了解更多关于**缓存一致性**的内容，请参阅[后面的小节](#sec-cache-coherency)。
>
> 我们不失一般性地给出上述论证，这意味着它适用于 [DGEMM OpenMP 代码](#code-dgemm-openmp) 中所有可能的工作共享配置
>

## 缓存一致性

### 学习成果

* 说明带有缓存的共享内存多处理器架构。
* 定义缓存一致性缺失。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 35.2 讲 - 线程级并行 III：共享内存与缓存》<https://www.youtube.com/embed/zSONGMSsMgM>

>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 35.3 讲 - 线程级并行 III：缓存一致性》<https://www.youtube.com/embed/tf3rSHDsevM>

>

### 共享内存多处理器（SMP）

回想一下，在我们的[多核处理器架构](#sec-mimd)中，我们假设采用共享内存模型来支持多线程处理。这种模型称为**共享内存多处理器**（SMP），它假设所有处理器共享单一物理地址空间。[^sap]

[^sap]: 鉴于共享地址空间，对共享内存多处理器更准确的称呼可能是共享-_地址_多处理器。你可能还会看到对称多处理器这个术语，但我们跑题了。

基于我们对 [memory hierarchy](#fig-3-memory-hierarchy) 的理解以及 Jim Gray 对 [locality](#fig-3-locality) 的时空类比，即使只有一个处理器，内存也是性能瓶颈。共享内存多处理器使用缓存来降低主内存上的带宽需求，如图 fig-smp 所示。

![共享内存多处理器示意图：若干核心或插槽通过总线连接到统一的物理内存，并可选地连接共享末级缓存。所有处理器可见同一个物理地址空间。](https://notes.cs61c.org/content/parallel-tlp/images/smp.png)

*具有多个核心和单一一致内存的共享内存多处理器（SMP）。*

关于 fig-smp 的说明：

* 每个 CPU 都有自己的缓存，例如 L1 缓存。
* 所有 CPU 通过通信**总线**彼此通信并与内存通信。
* 所有 CPU 共享一个内存体（DRAM）。

### 缓存一致性问题

在[不同章节](#sec-locks)中，我们讨论了运行在多个处理器上的线程如何使用锁来同步跨处理器对共享数据的访问。在本节中，我们讨论引入缓存时出现的另一个问题：**缓存一致性**。

考虑双核系统上的三个示例内存访问。假设字 `20` 最初位于内存中地址 `0x5000` 处，并且我们执行三次内存访问：

1. CPU 1 **读取**地址 `0x5000` 处的字。
1. CPU 2 **读取**地址 `0x5000` 处的字。
1. CPU 1 **写入**字 `40` 到地址 `0x5000`

fig-cache-coherence-1 表明，访问 1 和访问 2 都是读操作，它们会在 CPU 1 和 CPU 2 的缓存中都触发强制性缓存缺失。两个缓存必须通过通信总线从内存请求相应的缓存块。每个处理器都会获得该块的一个副本（因此也获得地址 `0x5000` 处字的一个副本），并将该块存储到自己的缓存中。

![双核 SMP 系统的可视化描述。SMP 系统图展示了若干核心或插槽通过共享总线连接到统一的物理内存以及 I/O。每个 CPU 的缓存与共享内存单元之间有四个有向箭头，用于展示这两次内存访问的总线访问：（1）CPU 1 **读取**地址 `0x5000` 处的字，以及（2）CPU 2 **读取**地址 `0x5000` 处的字。一组箭头标记为 request（缓存经总线到内存）；另一组标记为 response（内存经总线到缓存）。每个 CPU 缓存都有一份位于内存地址 `0x5000` 处的字 `20` 的副本。](https://notes.cs61c.org/content/parallel-tlp/images/cache-coherence-1.png)

*CPU 1 和 CPU 2 都读取地址 `0x5000` 处的字。如果两个缓存都是冷的，这两次内存访问就是强制性缓存缺失，必须通过共享总线从共享内存中取回该值。*

这个问题在 fig-cache-coherence-2 中显现出来，它展示了访问 3，即一次写操作。当 CPU 1 执行写操作时，CPU 1 的缓存是最新的，但 CPU 2 的缓存现在已过时，而它并不知道。

![双核 SMP 系统（续）。接下来，CPU 1 对地址 `0x5000` 处的字 `40` 执行一次内存写。现在，CPU 1 的缓存中保存了内存地址 `0x5000` 处字 `40` 的副本，但 CPU 2 的缓存中仍然保存着内存地址 `0x5000` 处字 `20` 的副本。](https://notes.cs61c.org/content/parallel-tlp/images/cache-coherence-2.png)

*CPU 1 对地址 `0x5000` 处的字 `40` 执行一次内存写。在非缓存一致系统中，CPU 1 和 CPU 2 现在拥有同一内存区域的不同副本。*

我们示例中的最后一次访问表明，该系统**不是缓存一致的**。摘自 [Wikipedia](https://en.wikipedia.org/wiki/Cache_coherence)：

> 在缓存一致系统中，如果多个客户端拥有共享内存资源同一区域的缓存副本，那么所有副本都相同。

P&H 将缓存一致性定义为规定一次读可以返回_哪些值_的方面。必须有一种方法来强制执行短语“所有副本都相同”所隐含的“一致性”。我们通过使用一种额外类型的缓存缺失来做到这一点。

### 一致性缺失

> **注**：复习 [缓存缺失](#sec-cache-misses)
>
> 到目前为止，我们已经讨论了三种类型的缓存缺失：强制缺失、容量缺失和冲突缺失。

为了强制执行缓存一致性，我们引入_第四_种类型的缓存缺失：**一致性缺失**，例如，由其他处理器对共享数据的写操作引起的通信缺失。

这类缺失通常是**缓存一致性协议**的一部分，这些协议是为多个处理器维护一致性的手段。例如，协议可以通过在写操作时使其他缓存中的副本失效，来确保某个处理器对某个数据项拥有“独占访问权”。随后，读取（或写入）已失效副本的处理器就会在缓存中缺失；这种缺失被归类为一致性缺失。

### 监听协议

> **注意**：本节不在范围内
>
> 更多信息请阅读 P&H 5.10。
>

上述_写无效_缓存一致性协议的一个版本是**监听协议**。当任何处理器访问内存时，使用总线进行“监听”[^snoop]并通知其他处理器。

[^snoop]: 摘自 [Merriam-Webster](https://www.merriam-webster.com/dictionary/snoop)：以偷偷摸摸或爱管闲事的方式查看或窥探。

每个缓存控制器都会在公共总线上“监听”写事务。
当另一个处理器向总线发出块请求时，检查自己的缓存中是否有副本。

* 如果存在副本，且请求是读，则什么都不做。
* 如果存在副本且请求是写，则使自身缓存中的副本无效。
* 如果不存在副本，则什么都不做。

这种监听协议允许多个处理器拥有仅被读取的数据副本，并允许正在写入的处理器拥有该数据的独占副本（因为其他副本已被无效化）。

#### 细节

> **注意**：本节确实超出范围
>
> 如需了解更多信息，请选修高级计算机体系结构课程。
>

**MOESI** 是一种完整的缓存一致性协议，它描述了其他缓存协议中的状态：Modified Owned Exclusive Shared Invalid。

对于缓存中的每个块，跟踪状态：

* **Shared**：最新数据，其他缓存可能拥有副本
* **Modified**：最新数据，已更改（脏），没有其他缓存拥有副本，可以写入，内存已过时（即写回）
* **Invalid**：不在缓存中（之前：有效位）

两项增强：

* **Exclusive**：最新数据，没有其他缓存拥有副本，可以写入，内存是最新的。如果块被替换，避免写入内存，并在读取时提供数据而不是访问内存。

* **Owner**：最新数据，其他缓存可能拥有副本（它们必须处于 Shared 状态）。该缓存是拥有该缓存行有效副本的若干缓存之一，但拥有对其进行更改的独占权利。它必须将这些更改广播给共享该行的所有其他缓存。Owned 状态的引入允许数据的脏共享，即修改过的缓存块可以在各种缓存之间移动而无需更新主内存。在使所有共享副本无效后，该缓存行可以变为 Modified 状态，或者通过将修改写回主内存而变为 Shared 状态。Owned 缓存行必须用数据响应监听请求。

UC Berkeley 已经探索了各种监听[^snoopy]协议；如需了解更多信息，请参阅高级计算机体系结构课程。

[^snoopy]: 有时你会看到监听协议被称为 Snoopy Protocols，监听总线被称为 Snoopy Buses，就像 [Peanuts](https://en.wikipedia.org/wiki/Peanuts) 角色一样。[来源](https://people.eecs.berkeley.edu/~pattrsn/252F96/Lecture18.pdf)

## 锁、原子指令

### 学习成果

* 说明为什么需要锁来实现对共享内存/状态的访问同步。
* 使用哲学家就餐问题来说明死锁何时发生。
* 描述汇编中原子指令的行为，例如原子内存操作。

> **注**：🎥 Lecture Video
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 34.4 - Thread-Level Parallelism II: Synchronization》<https://www.youtube.com/embed/Eumrdr9Oqys>

>

> **注**：🎥 Lecture Video
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 35.1 - Thread-Level Parallelism III: Hardware Synchronization》<https://www.youtube.com/embed/tJ9dqPYGb4E>

<!-- TODO: find timestamps and break up this section.
atomic operations
RISC-V critical section
openMP critical section
openMP locks
openMP for loop
deadlock
openMP timing
-->

同步的核心挑战是对**共享资源**的争用，例如内存中的某个特定位置、一个 I/O 设备，或（一般而言）某种状态。临界区指定了在任意给定时刻最多只能由一个线程独占访问的代码段。在实践中，这种对一段汇编指令的独占访问从而实现了对共享状态的独占访问。但这些“独占访问”汇编指令可能是什么样子呢？

在本节中，我们首先介绍**锁**[^spinlocks]的概念，它是一种用于实现对共享状态独占访问的概念性机制。然后，我们描述 RISC-V 中的一些**原子**汇编指令。

[^spinlocks]: 具体来说，我们将描述一种[自旋锁](https://en.wikipedia.org/wiki/Spinlock)。其他同步原语（如信号量）请参见操作系统课程。

### 类比：买牛奶

你和你的室友想就如何买牛奶达成一致。你们两人将使用相同的流程。假设有一个共享冰箱。

**方法 1**：下面的方法行不通。例如，如果你在室友外出买牛奶时回到家，会怎样？一旦你买了牛奶，冰箱里就会有两盒牛奶！

```c
if milk not in fridge:
  buy milk at store
  put milk in fridge
```

**方法 2**：一个合理的下一步是，当我们出门买牛奶时，在冰箱上留一张便利贴。即使有了这种共享便条消息系统，我们仍然可能遇到冰箱里有两盒牛奶的情况。点击下面的标签页看看如何发生。

**【代码】**

```c

if note not on fridge:
  if milk not in fridge:
    put note on fridge
    buy milk at store
    put milk in fridge
    take note off fridge
```

**【访问模式】**

| 步骤 | 你 | 室友 |
| :--- | :--- | :--- |
| 1 | `if note not on fridge:` | |
| 2 | &nbsp;&nbsp;`if milk not in fridge:` | |
| 3 | | `if note not on fridge:`|
| 4 | | &nbsp;&nbsp;`if milk not in fridge:` |
| 5 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`put note on fridge` | |
| 6 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`put note on fridge` |
| 7 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`buy milk at store` | |
| 8 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`put milk in fridge` | |
| 9 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`take note off fridge` | |
| 10 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`buy milk at store` |
| 11 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`put milk in fridge` |
| 12 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`take note off fridge` |

我们可以继续沿着这条路走下去——添加更多消息和更多便条——但这些解决方案并没有解决关键问题：你的室友可以在你检查冰箱和你买牛奶之间插进来。

### 锁

一种解决方案是使用**锁**来授予线程（这里指你或你的室友）对共享资源的独占访问权。每个线程（好吧，你或你的室友）都可以尝试“获取”锁，但在任意给定时刻只有一个线程能持有该锁。

形式上，锁有两种操作：[^spinlock]

* **获取**：尝试获取锁。如果成功，就继续执行。否则，稍等一会儿再重试。
* **释放**：解锁并继续（仅当我们原本持有该锁时才有效）。

你以前在公共卫生间隔间里见过锁的概念。一个人进入隔间（共享资源）并锁上门（“获取”锁）。其他人则等到那个人打开门锁（“释放”锁），表示隔间可用。

**尝试 3**：使用锁，我们可以成功实现一个买牛奶流程，使得在任意给定时刻冰箱里最多只有一盒牛奶。点击下面的标签页查看具体做法。

**【代码】**

```c

acquire fridgelock
  if milk not in fridge:
    buy milk at store
    put milk in fridge
release fridgelock
```

**【访问模式】**

| 步骤 | 你 | 室友 |
| :--- | :--- | :--- |
| 1 | `acquire fridgelock` |
| 2 | | `acquire fridgelock // wait` |
| 3 | &nbsp;&nbsp;`if milk not in fridge:` | |
| 4 | &nbsp;&nbsp;&nbsp;&nbsp;`buy milk at store` | |
| 5 | &nbsp;&nbsp;&nbsp;&nbsp;`put milk in fridge` | |
| 6 | `release fridgelock` | |
| 7 | | &nbsp;&nbsp;`if milk not in fridge:` |
| 8 | | &nbsp;&nbsp;&nbsp;&nbsp;`buy milk at store` |
| 9 | | &nbsp;&nbsp;&nbsp;&nbsp;`put milk in fridge` |
| 10 | | `release fridgelock` |

#### 死锁

引入锁会带来一个新问题：**死锁**。**死锁**是一种系统状态，在这种状态下无法取得任何进展，因为所有事物都在锁定中等待其他事物。

![一张照片或风格化的航拍示意图，车辆在十字路口堵死，每条车道都在循环中等待另一条车道，因此没有车能前进——映射了加锁中的循环等待。图注将这一视觉隐喻与线程持有锁并等待同伴的情形联系起来。](https://notes.cs61c.org/content/parallel-tlp/images/traffic-jam.jpg)

*经典的死锁就像交通堵塞，没有车能移动，因为每辆车都被另一辆车挡住。图片来源：[Reddit](https://www.reddit.com/r/pics/comments/6qulze/traffic_deadlock/)*

一个经典的计算机科学例子——**哲学家就餐问题**——说明了死锁如何发生。[^djikstra] 假设有一种特殊意大利面，必须用两把叉子吃（一把左叉，一把右叉）。每位哲学家只能思考或就餐。
考虑一个方案，其中每位哲学家被指示按如下方式行动：

[^djikstra]: 哲学家就餐问题最早由 Edsger Dijkstra 于 1965 年提出。[Wikipedia](https://en.wikipedia.org/wiki/Dining_philosophers_problem)

* 除非左叉可用，否则思考；当左叉可用时，拿起它；
* 除非右叉可用，否则思考；当右叉可用时，拿起它；
* 当两把叉子都拿着时，吃一段固定时间；
* 放下左叉；
* 放下右叉；
* 从头重复。

![哲学家就餐问题的插图。](https://notes.cs61c.org/content/parallel-tlp/images/dining-philosophers.jpg)

*在该问题中，每位哲学家有一碗意大利面，并且能够拿到自己两侧的两把叉子。[Wikipedia](https://commons.wikimedia.org/wiki/File:Dining_philosophers_diagram.jpg)*

这个提出的算法可能导致死锁。假设所有哲学家“同时”拿起他们的左叉（也就是说，一个接一个地立刻拿起）。所有人都在等待右叉时卡住，并将永远卡在思考中。

为了避免多线程程序中的死锁，我们必须确保多个线程不能以“锁死”前进道路的方式交错执行多次共享内存访问，因为一个线程已经获得了一把锁并正在等待获取第二把锁，但第二把锁已经被第二个线程获得，而该线程正在等待获取第一把锁。

> **注意**：锁很棘手
>
> 锁是实现跨线程共享资源同步的一种**手段**。我们建议不要直接使用锁，而是在更高层语言中指定临界区。虽然临界区不能完全防止死锁，但它们是更高层的抽象，将共享状态的独占访问聚集在一起。
>
> 对于特别好奇的人，OpenMP 有一个 lock 指令。参见 [OpenMP 文档](https://www.openmp.org/spec-html/5.0/openmpse31.html)。或者去上操作系统课程！
>

#### 朴素实现：锁

使用我们当前的指令集，任何锁实现在线程交错执行时仍然可能导致数据竞争。

考虑共享内存 @ `0x55550000` 中的一个“锁”。令该地址处的值 `0` 表示锁未锁定（打开），而 `1` 表示锁已锁定（关闭）。假设我们使用寄存器 `t0` 检查锁状态，并使用 `t1` 临时存储要写入内存中锁的立即数。

假设我们使用 RISC-V 汇编指令编写 `acquire` 和 `release` 过程。点击下面的标签页，看看两个线程如何都可能认为自己已经获得了那把唯一的锁：

**【代码】**

```bash

# acquire
      li   t1 1
try:  lw   t0 0(s0)
      bnez t0 try
lock: sw   t1 0(s0)

...
# release
      sw   x0 0(s0)

```

**【访问模式】**

| 步骤 | 线程 1 | 线程 2 |
| :--- | :--- | :--- |
| 1 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`li t1, 1` | |
| 2 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`li t1, 1` |
| 3 | &nbsp;&nbsp;`try: lw t0, 0(s0)` | |
| 4 | | &nbsp;&nbsp;`try: lw t0, 0(s0)` |
| 5 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`bnez t0, try` | |
| 6 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`bnez t0, try` |
| 7 | `lock: sw t1, 0(s0)` | |
| 8 | | `lock: sw t1, 0(s0)` |

不幸的是，这个 `acquire` 实现实际上重新创造了我们牛奶类比中的“便利贴” [方法 2](#code-milk-2)！

> **注意**：交错的内存访问
>
> 问题源于**获取**锁所需的两次内存访问之间的“间隙”：
>
> * “Test”：使用 `lw` 检查锁状态的内存读
> * “Set”：使用 `sw` 更新锁状态的内存写
>
> 任何合理的锁实现都必须阻止这些内存访问之间的**任何交错访问**。这两次内存访问必须看起来是**原子地**发生的。

### 原子指令

为了实现锁和其他同步原语，我们需要汇编层面的更低层支持。这种硬件支持必须防止闯入者（例如另一个线程）在锁中必要的内存访问之间更改值。[^nb] RISC-V 和其他 ISA 支持用于内存读和内存写的**原子指令**。

[^nb]: 请注意，这种汇编级支持与系统是单处理器还是多核无关，因为操作系统中断会触发线程上下文切换。

**原子指令**是这样一类指令：所有其他指令都必须看起来严格发生在该原子指令的操作之前或之后。

从表面上看，原子指令是现有指令的组合，例如对单个内存位置的读和写。然而，为了_原子地_实现这种读-写，硬件必须被设计为不允许在该读和写之间对该内存位置有任何其他访问。

以下是实现锁的两种常见方法，[^spinlocks]二者都由 RISC-V 扩展支持：

* 单条原子指令：单条指令将寄存器与内存交换，例如 `amoswap` 或 compare-and-swap。[RISC-V Zaamo 扩展](https://github.com/riscv/riscv-zaamo-zalrsc)
* 一对指令实际上具有原子性，例如 load-reserved、store-conditional。[RISC-V Zalrsc 扩展](https://github.com/riscv/riscv-zaamo-zalrsc)

这些扩展指令的实现不在讨论范围内。

#### （Zaamo）使用原子交换的锁实现

Zaamo 扩展实现了**原子内存操作**（**AMOs**），这些操作原子地对内存中的一个操作数执行运算，并将目标寄存器设置为原始内存值。

RISC-V AMOs 是格式为 `amoinst rd rs2 (rs1)` 的 R-Type 指令，它们执行以下操作：

* 取出 `rs1` 所指向的值，并将其加载到 `rd`
* 用 `rs2` 中的内容对该值应用运算
* 将结果存回 `rs1` 所指向的位置

RISC-V 支持以下原子指令：swap、add、and/or/xor、min/max、min/max unsigned。

AMO 锁实现的工作方式如下。在 `acquire` 上，如果锁状态此前也是 1，则另一个线程持有该锁，因此我们“自旋”并重试，直到锁状态此前为 0。

```bash

# acquire
        li             t0 1
try:    amoswap.w.aq   t0 t0 (s0)
        bnez           t0 try
locked: # already locked now

# release
unlock: amoswap.w.rl  x0 x0 (s0)
```

上面的代码看起来与我们的[朴素实现](#code-lock-naive)非常相似，但现在我们使用 AMOs 代替 `lw` 和 `sw`。

单条原子内存交换操作很难实现，因为它需要在一条指令中同时进行内存读取和写入。
我们从构建数据通路中知道，这不仅困难而且低效，可能导致时钟系统变慢。

#### （Zalrsc）使用 Load-Reserved/Store-Conditional 的锁实现

原子指令的另一种方法是使用一对指令（一条读、一条写），它们实际上是原子的。为此，我们采用不同的成功定义。如果这_对_指令成功执行，那么在指令对之间没有其他任何东西改变该值。

我们讨论一种常见的原子指令对：

* `lr rd (rs1)`：Load reserved。取出 `rs1` 所指向的值，并将其加载到 `rd`。在某处添加一个保留。
* `sc rd rs2 (rs1)`：Store conditional。
  * 如果保留仍然有效，将 `rs2` 中的内容存储到 `rs1` 所指向的位置。然后将 `rd` 中的状态设置为 `0`（成功）。
  * 如果保留无效（即 `rs1` 所指向的值已改变），则不存储任何内容，并将 rd 中的状态设置为非零（失败）

Load-reserved/store-conditional 锁实现的工作方式如下：

```bash
# acquire
        li   t2  1
try:    lr   t1 (s1)
        bne  t1 x0 try
        sc   t0 t2 (s1)
        bnez t0 try
locked: # do nothing
...

# release
unlock: sw x0 0(s1)
```