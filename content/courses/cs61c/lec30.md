> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 阿姆达尔定律

### 学习成果

* 使用阿姆达尔定律量化在给定特定优化时程序执行时间的加速比。
* 使用阿姆达尔定律解释无限并行的局限性以及非并行组件的固有瓶颈。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第36.1讲 - 阿姆达尔定律》<https://www.youtube.com/embed/QS9b7UDSXr4>

>

### 为什么需要并行？

为了制造更好的计算机并让我们的应用程序运行得更快，我们花了相当大一部分时间试图理解构建更好计算机背后的原理。我们已经看到，流水线是一种通过在流水线中同时处理多条指令来提高性能的方法。

从20世纪90年代到21世纪初，流水线是人们试图提高处理器性能的主要方式；在此期间，我们不断构建越来越深的流水线，并同时利用这一点来提高时钟频率。然而，随着每一代处理器的推出，功耗需求不断飙升——真的不可持续（fig-power-density-pred）。最终，摩尔定律也逐渐放缓。

![多核时代分析中跨越 1970 年至 2010 年的预计功率密度随时间变化趋势图。图中包含与其他热参考的标注比较，包括热板、核反应堆火箭喷嘴和太阳表面。](https://notes.cs61c.org/content/parallel-performance/images/power-density-prediction.png)

*功率密度预测图。来源：S. Borkar，Intel，约 2000 年。*

> 此处官方笔记嵌入了另一节的内容（#fig-great-idea-2），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-performance/>

为了将功耗控制在合理范围内，人们探索利用**软件和硬件中的并行性。** 如今，几乎所有高性能程序都会以某种方式利用并行性。

> **注意**：Amdahl 的“令人心碎”定律
>
> 在进一步讨论之前，我们注意到，**并行处理程序**的开发一直比顺序程序_困难得多_。**顺序程序**更简单、更易于开发，因此我们_必须_通过采用并行方案来获得更好的性能或更好的能效。
>
> 在本节中，我们介绍 Amdahl 的“令人心碎”定律，它再次评估程序执行时间——这一次，是在给定某种优化（即程序“改进”或“增强”）的情况下执行时间的_改进量_。

### Amdahl 定律

程序员刚开始追求性能时常见的一个陷阱（P&H 1.11）：

> 陷阱：期望计算机某一方面的改进能按改进幅度的大小成比例地提升整体性能。

它提醒我们，改进的机会受改进事件所消耗的_时间比例_影响。

**Amdahl 定律**是下面这个简单的公式 eq-amdahl-01：

$$

\text{Exec. time with improvement} = \frac{\text{Exec. time affected by improvement}}{\text{Amount of improvement}} + \text{Exec. time not affected}
$$

我们将 Amdahl 定律改写为公式 eq-amdahl-02，以体现给定程序改进、增强或优化所带来的**加速比**：

$$

\text{Speedup with enhancement} &= \frac{\text{Exec. time before enhancement}}{\text{Exec. time after enhancement}} \\
$$

最后，我们根据程序中因改进而被优化/影响的比例 $\text{frac}_{\text{optimized}}$ 以及该程序组成部分的加速因子 $\text{factor}_{\text{improvement}}$ 进行改写，得到公式 eq-amdahl-03：

$$

\text{Speedup with enhancement} &= \dfrac{1}{\left(1 - \text{frac}_{\text{optimized}}\right) + \dfrac{\text{frac}_{\text{optimized}}}{\text{factor}_{\text{improvement}}}}
$$

Amdahl 定律告诉我们，程序执行时间的整体改进并不是线性的。

### Amdahl 定律：示例

程序中三分之一部分的执行时间可以因某种增强（例如多线程和多核）而加速 2 倍。

![两个矩形使用 Amdahl 定律比较有增强和无增强时的程序执行时间。在上面的矩形中，原始程序的三分之一被突出显示为可通过并行编程优化的部分。在下面的矩形中，该部分显示为 2 倍加速，从而使总执行时间更短。](https://notes.cs61c.org/content/parallel-performance/images/amdahl-ex01.png)

*程序中三分之一部分的执行时间可以因某种增强而加速 2 倍。*

由于这种增强带来的整体程序加速比可以使用 Amdahl 定律（公式 eq-amdahl-03）计算。这里，$\text{frac}_{\text{optimized}} = 1/3$ 和 $\text{factor}_{\text{improvement}} = 2$。

$$
\text{speedup} &= \dfrac{1}{2/3 + \frac{1/3}{2}} \\
&= 1.2
$$

由于并行是另一种程序优化，_由_并行带来的性能提升受限于必须顺序执行的软件处理所占比例。我们在下面说明这一限制。

> **提示**：快速检查
>
> 假设我们有 128 个处理器，可以将任何程序中可并行部分提升 128 倍。
> 如果我们希望编写一个能从这种并行体系结构中获得 **10 倍加速比** 的程序，那么程序中可以顺序执行的比例 S 是多少？

![阿姆达尔定律公式，显示带增强后的加速比等于串行比例与并行比例除以改进因子之和的倒数。该公式表达了给定可并行比例和指定并行加速比时的程序总加速比。](https://notes.cs61c.org/content/parallel-performance/images/amdahl-ex02.png)

*假设一个程序可以通过并行优化，程序的串行部分为 $s = (1 - \text{fract}_{\text{optimized}})$。*

>
> * **A.** 50%
> * **B.** 15%
> * **C.** 10%
> * **D.** 9%
> * **E.** 其他

> **注**：显示答案
>
> **D.** 9%。
>
> 一种方法是代入各个选项，直到使用增强后的加速比超过所需的 10x 加速比。我们在[下文](#sec-amdahl-quick-check-sol-02)进一步讨论。
>

### 并行性：理论限制

应用程序几乎**永远无法**被完全并行化；总会有一些代码必须串行执行。

作为类比，考虑 fig-parallel-analogy，其中我们与无限多的同学合作撰写项目报告。借助云技术，每位同学可以并行地开展研究并更新共享文档。然而，即使同学数量趋于无穷，项目仍有一部分不可避免地需要在大量并行工作之前和之后串行执行，例如协调并行工作本身，或检查一致性并打印报告。这些串行部分也可能增加，并最终超过并行化带来的任何性能收益。

![阿姆达尔定律限制的流程类比：一个单独的串行前序框通向三条并行泳道，不同工作者在其中同时获取或更新文件，每条泳道标有不同员工姓名；弯曲箭头表示并发进展。三条泳道重新汇合到一个最终串行框，表示无法重叠的报告或集成工作，强调并行片段仍然会留下串行首尾部分。](https://notes.cs61c.org/content/parallel-performance/images/parallel-analogy.png)

*合理的假设：即使采用并行化，程序的某一部分仍然需要串行执行，例如用于协调并行工作本身。*

在最简单的情况下，假设由 $P$ 个处理器带来的并行加速比为 $\text{factor}_{\text{improvement}} = P$。若令 $s$ 表示程序中串行部分所占比例，那么最终加速比受限于 $s$：

$$
\text{Speedup}(P) &= \frac{\text{Original program time}}{\text{Parallelized program time}} \\
&= \frac{1}{s + \dfrac{1 - s}{P}} \\
&\rightarrow \dfrac{1}{s} \text{ as } P \rightarrow \infty 
$$

在理想情况下，当加速比因子 $P$ 趋于无穷大时——如果你有一百万甚至一万亿个处理器——加速比仍然不会大于 1/s，这由串行部分决定。[^energy]
这一理论极限如 fig-amdahl-plot 所示。

[^energy]: 能耗在这里也会是一个巨大的限制……！

![Amdahl 定律图：不同串行比例下可达到的加速比与处理器数量的关系。图中展示了并行部分为 50%、75%、90% 和 95% 的程序的趋势线。](https://notes.cs61c.org/content/parallel-performance/images/amdahl-plot.png)

*Amdahl 定律图：加速比与处理器数量。*

> **注**：显示 [Quick Check](#sec-amdahl-quick-check) 的答案（续）
>
> 如果在 128 个处理器处画一条垂直线，我们会看到，一个 90% 可并行化的程序（例如 10% 串行）获得的加速比不到 10 倍，而一个 95% 可并行化的程序（例如 5% 串行）获得的加速比超过 16 倍。
>

![带注释的 Amdahl 加速比与处理器数量关系图，突出显示所有趋势线在达到 128 个处理器后，都会因程序中不可并行化的部分而开始达到加速比的稳态渐近极限。](https://notes.cs61c.org/content/parallel-performance/images/amdahl-plot-annotated.png)

*考虑 [快速检查](#sec-amdahl-quick-check) 中描述的加速比。*

>
> 选项 **D**（9% 串行，或 91% 并行）介于两者之间。
>

归根结底，硬件中的并行并不能解决所有问题。我们需要选择、设计并编写真正能够利用我们架构中可用并行性的软件任务。进入下一节！

<!-- Other exercises

Consider an enhancement which runs 20 times faster but which is only usable
25% of the time
Speedup w/ E = 1/(.75 + .25/20) = 1.31
What if its usable only 15% of the time?
Speedup w/ E = 1/(.85 + .15/20) = 1.17

Amdahl’s Law tells us that to achieve linear speedup with 100 processors, none of the original computation can be scalar!
To get a speedup of 90 from 100 processors, the percentage of the original program that could be scalar would have to be 0.1% or less
Speedup w/ E = 1/(.001 + .999/100) = 90.99 -->

## 循环展开，GCC

### 学习成果

* 解释循环展开为什么能通过减少循环产生的分支来缩短程序执行时间。
* 解释 C 语言中的 `register` 和 `inline` 关键字。
* 使用 `gcc` 标志来指定程序优化。`gcc` 在本课程中不会明确测试，但应该有用。

人们很容易直接跳到并行化。我们首先讨论几种针对串行程序的简单优化[^sequential-parallel]，这些优化运行得足够快。

[^sequential-parallel]: 我们将这些优化（可对在单核处理器上运行的程序进行）与需要特殊硬件的并行优化区分开来。更多内容见后。

### 操作开销

一般来说，顺序程序中操作的运行时开销可以分为以下几类：

1. **I/O 操作**：极其缓慢。从磁盘进行文件操作需要很长时间！`print`s 和其他 I/O 操作也很昂贵。在测试程序执行时间时，作为一般编程规则，应避免打印大量数据。还要避免反复读取相同的文件。
2. **内存操作**：需要大约 3-100 clock cycles。RAM 比磁盘快，因此这一类操作大约比文件操作快 100x。架构中内存操作的基础速度可以通过**缓存**来提高。我们将在下面讨论编程技巧。
3. **分支和跳转**由于控制冒险等原因，比我们上一类操作（算术操作）更慢。我们将在下面讨论编程技巧。
4. **算术操作**是最快的操作，理想情况下需要 1 cycle（不过某些操作，尤其是在 CISC 架构上，需要更长时间）。

> **注意**：最重要的是，优化内存访问
>
> 在大多数程序中，内存操作很可能占据运行时的大部分时间。因此，减少内存操作的“足迹”通常会对我们的运行时产生最大影响——即使这会增加我们的指令数。

### `register` 关键字

我们可以将常用值保存在寄存器中。可以使用 `register` 关键字来请求将 C 变量放入寄存器，而不是放在栈上。

使用时，`register` 通常用于循环计数器和其他**常用变量。** 在下面两个代码片段之间切换。`register` 关键字必须用于循环外部的变量声明。

**【register 关键字】**

```c
register int limit = max/4;
register int i;
for (i = 0; i < limit; i++) {
    f(i);
}
```

**【原始代码】**

```c
for (int i = 0; i < max/4; i++) {
    f(i);
}
```

我们注意到，`register` 关键字就像一种“建议”，这意味着编译器可以选择忽略该关键字。[^cplusplus] 尽管如此，这种优化在嵌入式系统甚至 x86 架构上可能特别有价值，因为这些地方的寄存器堆很小。[^x86-architecture] 由于不同 CPU 可以有不同的寄存器堆，这种优化依赖于架构。

[^cplusplus]: 事实上，`register` 关键字在 C++ 中实际上已被弃用。更多内容请阅读 [Wikipedia](https://en.wikipedia.org/wiki/Register_(keyword))

[^x86-architecture]: x86-64 中有 16 个寄存器名。在 x86 中，大多数变量存储在栈上（不同于有 32 个寄存器的 RISC-V）。

当指定优化标志时，寄存器的使用通常由 `gcc` 隐式处理，因此这种优化的结果可能不一致。后文详述。

### 循环展开

我们可以如何尝试减少程序中的跳转和分支数量？在矩阵乘法的例子中，我们可以尝试**循环展开**，它增加循环每次迭代执行的步骤数，以减少分支的总数。

**【循环展开】**

```c
int i = 0;
for (; i < max/4*4; i+=4) {
    arr[i] = f(i);
    arr[i+1] = f(i+1);
    arr[i+2] = f(i+2);
    arr[i+3] = f(i+3);
}

for (; i < max; i++) {
    arr[i] = i * i;
}
```

**【结合函数内联的循环展开】**

```c
int i = 0;
for (; i < max/4*4; i+=4) {
    arr[i] = i * i;
    arr[i+1] = (i+1) * (i+1);
    arr[i+2] = (i+2) * (i+2);
    arr[i+3] = (i+3) * (i+3);
}

for (; i < max; i++) {
    arr[i] = i * i;
}
```

**【原始代码】**

```c
int f(int i) {return i*i;}
for (int i = 0; i < max; i++) {
    arr[i] = f(i);
}

```

循环展开已经由一些编译器完成（包括在优化级别 `-O3` 下的 `gcc`，因此加速比可能很小且难以预测）。由于汇编指令更多，生成的可执行文件也可能更大；如果循环过大，我们可能超出分支立即数的范围，并给运行时带来更长的惩罚。

最终，循环展开会使代码更难阅读和修改。因此只需在最后展开代码（例如，在编译时）。

#### 函数内联

另一个相关的优化是**函数内联**，即用函数体替换函数调用。函数调用需要一些栈设置（例如，为了调用约定），因此内联函数调用可能非常有用。

我们可以使用 `inline` 关键字来显式请求编译器进行函数内联（不过和之前一样，编译器可以选择忽略这个关键字）。如果一个函数是为了抽象目的而声明的但很少使用，这会很有用。在汇编层面复制指令代码会增加汇编指令的数量，但不会使更高层代码复杂化。

### 缓存分块

回想我们在讨论 [缓存](#sec-cache-terminology) 时提到的**空间局部性和时间局部性**概念：访问相邻或最近的存储器平均而言会比访问不相邻的存储器更快。一般来说，我们希望尽量减少缓存缺失，并尽可能多地对空间和时间上局部的数据进行计算——_在_缓存块需要被主存替换之前。

为此，我们利用**缓存分块**的思想。缓存分块是一种对程序员来说至关重要的程序优化，因为编译器（`gcc`）并不知道我们程序的意图——只知道指令本身。

> **注**：复习缓存分块
>
> 复习 [缓存分块](#sec-cache-blocking)。

### `gcc` 优化标志

到目前为止，我们一直通过向 `gcc` 指定 `-O0` 选项来避免任何编译器优化：

```bash
gcc -g3 -std=c11 -Wall -O0 matmul.c run_matmul.c -o run_matmul
```

我们可以为 `gcc` 指定不同的优化级别。摘自 [GNU gcc 文档](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)：

* `-O0`：减少编译时间，并使调试产生预期的结果。这是默认选项（不过请参见下面推荐的 `-Og`）。
* `-O1`：优化。优化编译会花费稍多的时间，对于大型函数还会占用多得多的内存。使用 `-O1` 时，编译器会尝试减少代码大小和执行时间，而不执行任何会耗费大量编译时间的优化。
* `-O2`：进一步优化。GCC 会执行几乎所有受支持且不涉及空间与速度之间权衡的优化。此选项会开启 `-O1` 指定的所有优化标志，并同时增加编译时间、提高生成代码的性能。
* `-O3`：再进一步优化。`-O3` 会开启 `-O2` 指定的所有优化。这些优化可能会以牺牲指令数量或空间为代价来进行优化。

> **注意**：`gcc` 还不够！
>
> GCC 只能基于所提供的高级程序进行优化。它不知道如何改变“算法”，并纳入像缓存分块、多线程等优化。
>
> 因此，作为程序员，你的任务仍然包括编写良好的代码：（1）尽量减少缓存缺失，（2）在可能的情况下进行并行化。

我们鼓励你浏览链接的 [GNU gcc 文档](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)。下面我们摘选了几个有趣的选项。

> **注**：一些 `-O1` 优化
>
> * `-fdelayed-branch`（在 `-O1` 启用，在 `-Og` 不启用）：如果目标机器支持，尝试重排指令，以利用延迟分支指令之后可用的指令槽。
> * `-fcombine-stack-adjustments`：跟踪栈调整（压栈和出栈）以及栈内存引用，然后尝试找到将它们合并的方法。
> * `-freorder-blocks`：重排已编译函数中的基本块，以减少发生跳转的分支数量并改善代码局部性。
> * `-finline-functions-called-once`：希望不言自明。

> **注**：一些 `-O2` 优化
>
> * `-falign-functions`：将函数起始位置对齐到大于或等于 n 的下一个 2 的幂，最多跳过 m-1 个字节。这确保 CPU 至少能取回函数的前 m 个字节，而不会跨越 n 字节对齐边界。 
> * `-finline-functions`：考虑对所有函数进行内联，即使它们未声明为内联。编译器会启发式地决定哪些函数值得以这种方式集成。
> * `-foptimize-strlen`：将各种标准 C 字符串函数（例如 `strlen`、`strchr` 或 `strcpy`）……优化为更快的替代实现。
> * `-foptimize-crc`：检测计算 CRC（执行多项式长除法）的循环，并用更快的实现替换它们。


> **注**：一些 `-O3` 优化
>
> * `-floop-interchange`：在 graphite 之外执行循环交换。此标志可以改善循环嵌套上的缓存性能，并允许进行进一步的循环优化，例如向量化。
> * `-floop-unroll-and-jam`：对可行的循环应用展开并合并（unroll and jam）变换。在循环嵌套中，这会按某个因子展开外层循环，并融合得到的多个内层循环。我们的展开版本（[阅读更多](https://dl.acm.org/doi/10.1145/3721145.3725778)）。

有一个名为 `-Og` 的很棒的调试选项，你应尽可能使用它。摘自文档：

* `-Og`：在优化时兼顾调试体验。对于标准的编辑—编译—调试循环，`-Og` 应是首选的优化级别，它在优化、快速编译和调试体验之间提供了合理的平衡，尤其是对于抽象惩罚较高的代码。…… `-Og` 启用所有 `-O1` 优化标志，但已知会严重干扰调试的标志除外。

### 过早优化

本节讨论的优化很有用，但并不总能产生好的代码。

图灵奖得主 [Don Knuth](https://en.wikipedia.org/wiki/Donald_Knuth) 有一句关于高效、良好编程的陷阱（以及好处！）的名言：[^knuth]

[^knuth]: Donald E. Knuth. 1974. Structured Programming with go to Statements. ACM Comput. Surv. 6, 4 (Dec. 1974), 261–301. https://doi.org/10.1145/356635.356640

> 当今许多软件工程师所共享的常规智慧主张忽略小处的效率；但我认为，这不过是对他们所见到的、由因小失大的程序员所造成的滥用的一种过度反应——这些程序员无法调试或维护他们“优化过的”程序。
> ...
> 
> 毫无疑问，对效率的圣杯式追求会导致滥用。程序员浪费大量时间去思考或担忧程序中非关键部分的速度，而当考虑调试和维护时，这些追求效率的尝试实际上会产生强烈的负面影响。我们 _应该_ 忘记小处的效率，比如说，大约 97% 的情况下：过早优化是万恶之源。
> 
> 然而，我们不应放弃那关键 3% 中的机会。优秀的程序员不会被这种推理哄得自满，他会明智地查看关键代码；但只有在这些代码被识别出来 _之后_。

因此，我们鼓励以下最佳实践：

* 调试程序时，使用 `-Og` 编译，以便调试代码。优化越多，高级代码与汇编代码之间的映射就越混乱，单步执行代码也越晦涩。
* 将循环展开和寄存器声明留给编译器。
* 对于 `gcc`，使用 `-O2`。`-O3` 常常做得太多。
*  `inline` 关键字仍然有用。函数内联需要知道相关函数会被调用的频率。
* 内存访问显然是最值得优化的方面之一，因此设计算法时要充分理解缓存访问，并在需要时利用缓存分块。

## DGEMM：矩阵乘法

### 学习成果

* 解释 DGEMM 基准测试：行主序矩阵乘法。
* 解释为什么 C DGEMM 比 Python DGEMM 运行得更快。
* 理解在实践中，像 NumPy DGEMM 这样的库实现已经足够快，因为它们使用了本章描述的优化。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 32.2 - Flynn Taxonomy, SIMD Instructions: Matrix Multiplication》<https://www.youtube.com/embed/_z_0l6FmnbU>

>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 32.6 讲 - Flynn 分类法、SIMD 指令：矩阵乘法示例》<https://www.youtube.com/embed/V-uBL49SFK0>

>

我们该如何开始评估性能？回想我们在讨论[处理器性能铁律](#sec-iron-law)时提到的：为了评估性能，我们必须确定一个**程序基准测试。** 在接下来的几讲中，我们将针对当今许多工程、数据和图像处理任务，评估对一个核心基准测试的不同优化：**矩阵乘法。**

![机器学习风格的矩阵乘法示意图，展示神经网络从输入到输出的顺序层，其中每一层都有输入权重，并且进行矩阵-矩阵或矩阵-向量乘法。](https://notes.cs61c.org/content/parallel-performance/images/matmul-ml.png)

*图中展示了一个机器学习应用。其中有许多矩阵-矩阵和矩阵-向量乘法，例如在多层的神经网络的每一层中。矩阵乘法也是其他领域任务的核心，例如图像滤波和降噪。*

### 矩阵乘法

矩阵乘法定义为 $C = AB$，其中矩阵为 $A$、$B$ 和 $C$。如果 $\mathbb{R}$ 是所有实数的集合，那么这三个矩阵的维度为：$A \in \mathbb{R}^{n \times d}, B \in \mathbb{R}^{d \times m}, C \in \mathbb{R}^{n \times m}$。

为了计算结果矩阵 $C$ 的每个元素，我们取 $A$ 的一行与 $B$ 的一列的点积。两个向量的**点积**是这两个向量逐元素乘积之和。fig-matmul-00 展示了如何计算 $C$ 的第 0 行、第 0 列元素 $C_{00}$：将 $A$ 的（从 0 开始索引的）第 0 行与 $B$ 的第 0 列逐元素相乘，然后把所有结果相加。

![可视化图包含三个矩阵矩形，由表示各个元素的较小方块组成。第一个矩形显示一个宽矩阵 A，其中第 0 行被高亮显示。中间的矩阵显示一个高矩阵 B，其中第 0 列被高亮显示。右侧的结果矩阵是一个方阵，其中 0,0 元素被高亮显示，展示 A 的第 0 行与 B 的第 0 列的点积如何得到 C 的 0,0 元素。](https://notes.cs61c.org/content/parallel-performance/images/matmul-00.png)

*通过取 $A$ 的第 $0$ 行与 $B$ 的第 $0$ 列的点积来计算 $C_{00}$。*

类似地，为了计算 $C_{01}$，我们可以将 $A$ 的第 0 行与 $B$ 的第 1 列逐元素相乘，然后把所有结果相加，如 fig-matmul-ij 所示。

![计算结果矩阵中 Cij 的一般可视化：将矩阵 A 的第 i 行与矩阵 B 的第 j 列做点积。该图再次显示三个矩形，并高亮显示行、列以及结果元素，以展示矩阵乘法。](https://notes.cs61c.org/content/parallel-performance/images/matmul-ij.png)

*通过取 $A$ 的第 $i$ 行与 $B$ 的第 $j$ 列的点积来计算 $C_{ij}$。*

```c
// basic matrix multiplication
void dgemm(int N, double **A, double **B, double **C) {
  for (int i = 0; i < N; i++) {
    for (int j = 0; j < N; j++) {
        // for row i, col j of C
        double sum = 0;
        for (int k = 0; k < size; k++) {
        sum += A[i][k] * B[k][j];
        }
        C[i][j] = sum;
    }
  }
}
```

上面的代码假设矩阵存储为二维数组，但这会使我们对内存的分析变得复杂——尤其是当涉及缓存的空间局部性和内存层次结构时。因此，我们在下面描述行主序实现，并将其作为我们的基准任务。

### DGEMM 代码基准测试

上述矩阵乘法任务通常称为 DGEMM，它代表 **D**ouble-precision **GE**neral **M**atrix **M**ultiply。

以下代码将矩阵 $A$、$B$ 和 $C$ 分别表示为变量 `A`、`B` 和 `C`。进一步假设：

* 在堆上分配；
* 维度为 $n \times n$ 的**方阵**；以及
* 元素存储在 `double` 数组中，采用**行主序**。

DGEMM：双精度通用矩阵乘法

```c
matrix_d_t *dgemm(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols != B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
    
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

fig-dgemm 展示了 [DGEMM 代码](#code-dgemm) 的最内层循环，用于计算 $C_{ij}$，其中 $i = j = 0$。

![展示 DGEMM 嵌套循环结构以及 i、j 和 k 维度上索引映射的三矩阵示意图。矩阵 A 的第 0 行与矩阵 B 的第 0 列相乘得到矩阵 C 中的元素 0,0。](https://notes.cs61c.org/content/parallel-performance/images/dgemm.png)

*用于 $8 \times 8$ 方阵 A 和 B 的 DGEMM。$C_{00}$ 计算为 A 的第 `i = 0` 行与 B 的第 `j = 0` 列的点积。*

#### 矩阵维度

P&H 教材假设所有矩阵都是方阵，其中 `N` 同时指定行维度和列维度。对于不太熟悉矩阵乘法的人来说，缩减为这一个值可能会让人难以想象矩阵乘法，即使它使我们的代码更简单。

出于本课程演示的目的，我们将假设 DGEMM 作用于一个结构体，该结构体存储行和列维度以及矩阵数据，如[下方](#card-dgemm-helper) 所示。所有矩阵都是指向**堆分配**结构体的**指针**；这些结构体通过 `init_mat_d` 和 `free_mat_d` 分配和释放。

DGEMM 辅助函数

```c
typedef struct {
    int nrows; 
    int ncols;
  double* data;
} matrix_d_t;
            
matrix_d_t *init_mat_d(int nrows, int ncols);
matrix_d_t *load_mat_d(FILE* f);
void print_mat_d(matrix_d_t *mat);
void free_mat_d(matrix_d_t *mat);
```

| 矩阵 | C 声明 | 行 | 列 |
| :-- | :-- | :-- | :-- |
| $A$ | `matrix_d_t *A;` | `A->nrows` 或 $n$ | `A->ncols` 或 $d$ |
| $B$ | `matrix_d_t *B;` | `B->nrows` 或 $d$ | `B->ncols` 或 $m$|
| $C$ | `matrix_d_t *C;` | `C->nrows` 或 $n$ | `C->ncols` 或 $m$|

往后，我们将使用这种语法，但我们所有的计时基准测试和后续优化都将假设所有矩阵都是方阵，即 $n = d = m$。我们还将进一步假设 $n$ 为 **2 的幂**（或至少为 4 的倍数）。我们将测试：

* $512 \times 512$
* $1024 \times 1024$
* $2048 \times 2048$
* 等等

在实践中，矩阵维度作为参数传入，以避免 `struct`s 并将间接访问降到最低。我们可能会在未来学期重新审视并重写这个基准测试，以更清晰地测量性能。

#### 行主序

假设矩阵 $A$、$B$ 和 $C$ 分别存储为 `A`、`B` 和 `C`。在代码中，这些矩阵存储为由 `double` 个数组组成的数组。按照惯例，这些数组以**行主序**存储矩阵元素。[^col-major]

[^col-major]: C 和 Python（例如 NumPy）使用**行主序**约定，不过其他语言（例如 FORTRAN）中存在**列主序**约定。一种理由是，在 C 中，`A[i][j]` 几乎不可避免地意味着行主序，因为它可以重写为 `(A[i])[j]`，其中 `A[i]` 是一行。更多内容请见 [Wikipedia](https://en.wikipedia.org/wiki/Row-_and_column-major_order)。

在 fig-matmul-row-major 中，`A[i]` 的每个元素都是矩阵 $A$ 的第 $i$ 行；此外，第 $i+1$ 行的第 0 个元素紧接在第 $i$ 行的最后一个元素之后，如 fig-matmul-row-major 所示。

![矩阵内存布局示意图，展示内存中 A、B、C 矩阵的行主序存储顺序。上方矩形展示了宽 Nx8 矩阵，其元素标号为 1 到 16。下方矩形展示了矩阵的 Nx8 个元素在存储该矩阵的内存连续空间中的布局。](https://notes.cs61c.org/content/parallel-performance/images/matmul-row-major.png)

*假设所有矩阵都以**行主序**存储。*

我们重新审视 [DGEMM 基准代码](#code-dgemm) 的内层循环。在两个标签页之间切换，看看在假设所有矩阵均按行主序存储时，如何计算 $C_{ij}$，即 $C$ 中第 `i` 行、第 `j` 列的元素。

**【行主序】**

```c
double sum = 0; 
for (int k = 0; k < A->ncols; k++) {
  sum += A->data[i*A->ncols+k]*B->data[k*B->ncols+j];
}
C->data[i*C->ncols+j] = sum;
```

**【2-D】**

```c
double sum = 0;
for (int k = 0; k < size; k++) {
sum += A[i][k] * B[k][j];
}
C[i][j] = sum;
```

> **注**：显示解释
>
> * $A$ 的第 `i` 行、第 `k` 列：首先在 `A->data + i*A->ncols` 处找到第 `i` 行的地址。然后，递增 `k` 个元素，以得到该行中第 `k` 个元素的地址。
> * $B$ 的第 `k` 行、第 `j` 列：首先在 `B->data + k*B->ncols` 处找到第 `k` 行的地址。然后，递增 `j` 个元素，以得到该行中第 `j` 个元素的地址。
> * $C$ 的第 `i` 行、第 `j` 列：首先在 `C->data + i*C->ncols` 处找到第 `i` 行的地址。然后，递增 `j` 个元素，以得到该行中第 `j` 个元素的地址。

## DGEMM：性能基准测试

### 学习成果

* 解释为什么 C DGEMM 比 Python DGEMM 运行得更快。
* 理解在实践中，像 NumPy DGEMM 这样的库实现已经足够快，因为它们使用了本单元描述的优化。
* 比较矩阵乘法上的串行优化：循环展开、`register` 关键字以及矩阵转置。
* 比较使用不同 `gcc` 优化标志时的性能：`-O0`、`-O2`、`-O3`。

复习 [前面的章节](#sec-dgemm) 中的 DGEMM（Double GEneral Matrix Multiplication）算法。

> 此处官方笔记嵌入了另一节的内容（#card-dgemm），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-performance/>

### 演示信息

> **提示**：DGEMM 基准测试
>
> 对于本章描述的每一项优化，我们在同一台机器上使用同一个 DGEMM 基准测试来评估性能，以衡量特定性能改进带来的加速比。
>
> * GCC：除非另有说明，否则不进行优化（标志 `-O0`）
> * 矩阵维度：512 × 512（具体矩阵可能因程序而异）
> * 计时库：`<time.h>`（OpenMP 除外）
> * 机器：课程 hive 机器
>
> 示例基准测试代码见讲座。该基准测试将在未来学期托管在课程笔记中。
>
> 

<!-- TODO put benchmark here, not in Drive -->

>

**GCC 选项**：目前，除非另有说明，所有 C 基准测试都在 `gcc` 中通过传入选项 `O0` 编译，且**不开启任何优化标志**。 
我们在 [后面的章节](#sec-dgemm-sequential) 中讨论 `gcc` 优化标志。

```bash
gcc -g3 -std=c11 -Wall -O0 matmul.c run_matmul.c -o run_matmul
```

**计时**：对于非线程程序（不使用 [OpenMP](#sec-openmp)[^openmp-timing]），我们使用 C 标准库 `<time.h>` 中的 clock。`CLOCKS_PER_SEC` 名称[^time-h]用于将 clock() 函数返回的值转换为秒。

[^time-h]: 有关 `CLOCKS_PER_SEC` 和 `clock()` 的更多信息，请参阅 `<time.h>` 的 [UNIX 规范](https://pubs.opengroup.org/onlinepubs/7908799/xsh/time.h.html)。

```c
#include <time.h>
int main() {
  ...

  clock_t start = clock();
  matrix_d_t* C = dgemm(A, B);
  clock_t end = clock();

  // execution time in seconds
  double delta_time = (double) (end - start)/CLOCKS_PER_SEC;
  ...
}
```

[^openmp-timing]: 关于多线程程序的计时，请参阅[后面的章节](#sec-dgemm-mimd)。

**机器**：**本节**中的演示运行在**共享的**课程 hive 机器上。  Intel(R) Core(TM) [i7-8700T](https://www.intel.com/content/www/us/en/products/sku/129948/intel-core-i78700t-processor-12m-cache-up-to-4-00-ghz/specifications.html) 处理器。6 核（每核 2 线程），缓存大小为 12MiB。

无论好坏，hive 机器都是共享的。我们的计时是从程序开始到程序结束测量的，而且我们可能与其他用户共享该机器。因此，由这些时间得到的改进肯定是一个上界 :-)

> **注意**：报告的时间
>
> 我们报告每个程序单次运行的运行时间。就我们的目的而言，我们只关心优化之间的**数量级**。
>
> 在实践中，应当报告（1）例如 3-5 次运行的平均运行时间，以及（2）最小运行时间，或某种运行时间离散程度的指标。这些指标能更好地刻画基于服务器负载和矩阵复杂度的方差。
>

如需更准确的数字，我们建议阅读 Leiserson 等，2020。[^leiserson]

[^leiserson]: Charles E. Leiserson et al. "There’s plenty of room at the Top: What will drive computer performance after Moore’s law?" _Science_ 第 368 卷，第 6495 期（2020）。[DOI:10.1126/science.aam9744](https://doi.org/10.1126/science.aam9744) 代码位于 [GitHub](https://github.com/neboat/Moore/tree/v1.0.1)，如 [Zenodo](https://zenodo.org/records/3715525) 所述。

### DGEMM 1：`int` vs. `double`，FLOPs

DGEMM 的**双精度**部分具有挑战性，因为它需要大量浮点运算。整数乘法和加法比对应的浮点运算更快：

```bash
dgemm:  0.770195 seconds
igemm:  0.734030 seconds
```

> **注**：点击显示“IGEMM”（Integer GEneral Matrix Multiplication）
>

```c
typedef struct {
  int nrows; 
  int ncols; 
  int* data;
} matrix_t;
        
matrix_t *init_mat(int nrows, int ncols);
matrix_t *load_mat(FILE* f);
void print_mat(matrix_t *mat);
void free_mat(matrix_t *mat);

matrix_t *igemm(matrix_t *mat_A, matrix_t *mat_B) {
  if (mat_A->ncols != mat_B->nrows) return NULL;
    matrix_t *mat_C = init_mat(mat_A->nrows, mat_B->ncols);
    
  for (int i = 0; i < mat_A->nrows; i++) {
    for (int j = 0; j < mat_B->ncols; j++) {
      int sum = 0; 
      for (int k = 0; k < mat_A->ncols; k++) {
        sum += mat_A->data[i*mat_A->ncols+k]*mat_B->data[k*mat_B->ncols+j];
      }
      mat_C->data[i*mat_C->ncols+j] = sum;
    } 
  } 
  return mat_C;
} 
```

>

为了测量**指令数**，使用一个显式测量瓶颈操作执行时间的辅助指标可能会很有用。

**FLOPS**（每秒浮点运算次数）统计浮点运算（例如浮点加法、浮点乘法等）的数量，并按测得的程序执行时间进行折算。

tab-flops 展示了标准 Python 或 C 实现的 DGEMM 的 FLOPS（以及 megaflops 和 gigaflops）。

| N | Python (MFLOPS) | Python (GFLOPS) | C (GFLOPS) |
| :--- | :--- | :--- | :--- |
| 32 | 5.4 | 0.0054 | 1.30 |
| 160 | 5.5 | 0.0055 | 1.30 |
| 480 | 5.4 | 0.0054 | 1.32 |
| 960 | 5.3 | 0.0053 | 0.91 |

### DGEMM 2：C 与 Python

与 [C DGEMM 基准测试](#code-dgemm) 对应的 Python 代码：

DGEMM：Python

```python
def matmul(A, B, N): 
    C = [0 for _ in A]
    for i in range(N):
        for j in range(N):
            for k in range(N):
                C[i*N + j] += A[i+k*N] * B[k+j*N]
```

在 512 $\times$ 512 矩阵乘法上运行并计时 C 与 Python：

```bash
C:      0.770195 seconds
Python: 32.67397 seconds
```

用 C 实现 DGEMM 比用 Python 实现 DGEMM 带来超过 40x 的提升！这种性能提升来自减少了程序执行的操作数量。摘自 P&H 2.21：

> 加速的根本原因在于使用编译器而不是解释器，并且 C 的类型声明使编译器能够生成效率高得多的代码。

### DGEMM 3：C 与 Python NumPy 对比

我们是否应该将所有数学和科学计算都转回 C？在实践中，不需要。现代科学计算库利用了我们将在接下来几节中讨论的许多性能优化。

NumPy 是一个 Python 库，专门设计用于增加对大型多维数组和矩阵的支持。NumPy 中的矩阵乘法假定矩阵 `A` 和 `B` 是 `numpy.ndarray`s：

DGEMM：Python NumPy

```python

import numpy as np

...
A = np.array(A).reshape((N, N))
B = np.array(B).reshape((N, N))
C = A * B
```

现在使用 NumPy：

```bash
C:      0.770195 seconds
NumPy:  0.000964 seconds
```

没错——使用 NumPy 相比我们的 C 基准测试带来了接近 800x 的提升！与其重复造轮子，出于你未来工作中的实际考虑，**我们建议直接使用像 Python 的 NumPy 所提供的那些科学计算库**。

NumPy 通过利用并行和缓存分块来加速矩阵乘法，这些内容将在本单元后面讨论。

### DGEMM 4：`register` 关键字

我们更新[之前的 C dgemm 基准测试](#card-dgemm)，让最内层循环变量 `k`、指向矩阵 `A` 和 `B` 中元素的指针，以及最终会写入矩阵 `C` 对应元素的 `sum` 值都使用寄存器。

**【使用寄存器的 DGEMM】**

```c

matrix_d_t *dgemm(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols != B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);

  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j++) {
      register double sum = 0;
      register double *ptr_A = (A->data) + (i*A->ncols);
      register double *ptr_B = (B->data) + j;
      register int k = 0;
      for(; k < C->ncols; ){
          sum += (*ptr_A) * (*ptr_B);
          ptr_A++;
          ptr_B += B->ncols;
          k++;
      }
      C->data[i*C->ncols+j] = sum;
    }
  }
  return C;
}
```

**【DGEMM（原始）】**

> 此处官方笔记嵌入了另一节的内容（#code-dgemm），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-performance/>

> **注**：显示解释
>
> 第 11 行使用了非常规的循环语法，最接近以下写法：
>

```
for(k = 0; k < C->ncols; ) {...}
```

>
> 请注意，`sum` 的初始值已在第 7 行声明；如果我们有零寄存器（例如 `x0`），这可能减少指令数。最终，如果我们更常规地指定第 11 行，并将额外优化交给编译器，代码会更具可读性。
>

在 512 $\times$ 512 矩阵乘法中：

```bash
C          0.768672 seconds
registers: 0.277462 seconds
```

通过将频繁访问的值移到寄存器中，我们获得了 2.8x 的提升！

### DGEMM 5：带矩阵转置的缓存分块

在本节中，我们首先转置 $B$ 矩阵，将其按列主序存储（作为变量 `B_T`）。我们还加入了之前的 `register` 优化。

**【转置 + 寄存器】**

```c

matrix_d_t *dgemm(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  matrix_d_t *B_T = transpose_mat_d(B);
  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j++) {
      register double sum = 0;
      register double *ptr_A = A->data+(i*A->ncols);
      register double *ptr_B_T = B_T->data+(j*B_T->ncols);
      register int k = 0;
      for (; k < A->ncols;) {
        sum+=(*ptr_A) * (*ptr_B_T);
        ptr_A++;
        ptr_B_T++;
        k++;
      }
      C->data[i*C->ncols+j] = sum;
    }
  }
  free_mat_d(B_T);
  return C;
}
```

**【寄存器】**

> 此处官方笔记嵌入了另一节的内容（#code-dgemm-reg），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/parallel-performance/>

> **注**：显示解释
>
> * 第 4 行转置 `B` 以生成 `B_T`。`B_T` 按列主序存储矩阵 $B$ 的元素。
> * 第 9 行访问 $B$ 的第 `j` 列（通过指向 `B_T` 的第 `j` 行）
> * 第 14 行递增指针，使其指向 $B$ 第 `j` 列中的下一个元素（通过递增 `ptr_B_T` 指针）。
>
> 顺便说一句：我们使用一种直接的转置实现。没什么花哨的。
>

```c
matrix_d_t *transpose_mat_d(matrix_d_t *mat) {
    // new data array is "transpose", ncols x nrows
    // data_ij = orig_data_ji
    matrix_d_t *transpose = init_mat_d(mat->ncols, mat->nrows);
    for (int i = 0; i < transpose->nrows; i++) {
        for (int j = 0; j < transpose->ncols; j++) {
            transpose->data[i*transpose->ncols+j] = mat->data[j*mat->ncols+i];
        }
    } 
    return transpose;
}
```

在 512 $\times$ 512 的矩阵乘法中：

```bash
C          0.768672 seconds
registers: 0.277462 seconds
transpose: 0.204523 seconds
```

这种性能加速比可能低于你的预期。可以理解的是，第 4 行的矩阵转置会增加缓慢的内存访问，尽管它会加速矩阵乘法核心三重 for 循环中的访问。转置优化对于大型矩阵应该更快，但对于小型矩阵会更慢。[^numpy-transpose]

[^numpy-transpose]: 在实践中（如果你查看 NumPy 代码），转置和矩阵都用于矩阵乘法；很自然地可以假设转置是提前计算好的，并在需要时更新。如果你好奇，可以在本节末尾查看 NumPy 的参考开源代码。

### DGEMM 6：GCC 优化

我们使用不同的 `gcc` 优化标志运行 [原始 DGEMM](#code-dgemm)、[`register` DGEMM](#code-dgemm-reg)、[转置 DGEMM](#code-dgemm-reg-transpose)，并在 tab-dgemm-gcc 中报告结果。

*使用不同优化标志时 DGEMM/矩阵乘法的运行时间（秒）。*

|  |  |  |  |  |
|---|---|---|---|---|
| 程序 | `-O0` | `-O1` | `-O2` | `-O3` |
| [DGEMM](#code-dgemm)（原始） | 0.768672 | 0.193948 | 0.197389 | 0.193935 |
| [使用寄存器的 DGEMM](#code-dgemm-reg) | 0.277462 | 0.191474 | 0.191921 | 0.126439 |
| [DGEMM 转置](#code-dgemm-reg-transpose)（以及寄存器） | 0.204523 | 0.132441 | 0.132383 | 0.126460 |

为什么循环展开（`-O3`）没有产生快得多的代码？在我们当前的代码中，完全有可能循环展开受到限制，因为我们的外层循环**太大**（大小为 N）。为了改进循环展开的代码，我们可以引入第四层嵌套循环（迭代 `UNROLL` 次），然后让 `gcc` 对其进行优化。[^dgemm-unroll]

[^dgemm-unroll]: 我们可能会在本课程的未来版本中实现 DGEMM 展开。目前，我们将此实现留给那些真正受到启发的各位。:-)

## 总结

### 结论$\dots$

### 教材阅读

P&H 1.7, 1.8, 2.11, 4.10, 4.11, 5.10, 6.1-6.3, 6.5, 6.7

### 补充参考资料

`dgemm` 矩阵乘法参考资料（P&H 第 2 版）：

* 第 1.10 节：二维 Python 代码（无图；嵌入正文）
* 图 2.43：朴素 C 代码
* 图 3.19：Intel intrinsics，AVX512（实际为图 3.22）
* 图 3.22：（不存在，但被多个图引用）
* 图 4.78：（不存在，但被多个图引用）
* 图 4.82：循环展开（实际为图 4.78）
* 图 5.21：缓存分块
* 图 5.48：缓存分块 + 循环展开
* 图 6.31：OpenMP

如果你对 numpy 感兴趣：

* [clBLAS 中的 xgemm](https://github.com/clMathLibraries/clBLAS/blob/cf9113982fdfc994297d372785ce76eb80911af2/src/library/blas/xgemm.cc#L606)
* [clBLAS 中的 group__GEMM](http://clmathlibraries.github.io/clBLAS/group__GEMM.html#ga15b5b2ba7a28915e41f63342c108949%E2%80%A6)
* [pyclBLAS](
https://github.com/jroose/pyclblas/blob/a6267bd518d4a59536b896b87be674ebcf428b3a/src/pyclblas.py#L4477)
* [NumPy matmul](https://github.com/numpy/numpy/blob/240732d6993bba2ef673f1d1995c4b2b4bef1b2e/numpy/core/src/umath/matmul.c.src#L113-L191)

### 练习

检验你的知识！

#### 概念复习

#### 简短练习