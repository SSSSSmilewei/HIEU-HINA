> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 同步数字系统

### 学习成果

* 定义同步数字系统。
* 指出晶体管和导线是数字电路的关键。
* 指出两类数字电路：组合逻辑电路和存储电路。

> **注**：🎥 讲座视频：引言
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 14.1 - Intro to Synchronous Digital Systems: Switches》<https://www.youtube.com/embed/fbtUreUJxR4>

>
> 直到 5:35
>

现在，我们来到伟大思想 #1 橙色线的**下方**。**我们如何设计执行机器码所需的硬件？** 在本课程的下一部分，我们将把 RISC-V 处理器实现为一个**同步数字系统**，它应具备执行 RISC-V 指令的能力。

![分层抽象图：编译器、汇编器，然后是位于 ISA 分界线上方的机器码，下方是硬件架构和逻辑电路。右侧展示了从 C 和 RISC-V 汇编到二进制、处理器框图以及 NAND 门逻辑的对应示例。](https://notes.cs61c.org/content/sds-intro/#fig-great-idea-1)

*伟大思想 #1：抽象。*

> **提示**：为什么要学习硬件设计？
>
> 要真正理解计算机如何工作，我们需要理解完整的栈，包括物理层。本单元将帮助你直观理解一些常见问题：
>
> * 为什么我的计算机这么慢？
> * 为什么我的电池会耗尽？
>
> 使用标准处理器能做的事情只有这么多！我们希望本单元能帮助你理解硬件总体上——尤其是处理器——的能力和局限，从而让你判断何时需要转向定制硬件。
>
> 我们在 CS 61C 中讲授的原理很可能在 30 年后仍然适用，即使基础技术发生变化。要学习先进的现代硬件，请选修深入的高年级课程，如 EECS 151：数字逻辑设计和 CS 152：计算机体系结构。

现代计算机的核心（呵）是许多类型的**集成电路**，它们本身由许多互连的同步数字系统（以及其他组件）组成。例如，[Apple A14 Bionic 芯片](#fig-apple-a14) 被用于 2020 年代初的许多 Apple iPad 和 iPhone 设备中。

![带有标注的片上系统裸片照片：用轮廓标出了 GPU、系统缓存、带 L2 缓存的 CPU 集群、神经引擎等主要区域，以及沿裸片边缘的 DDR 内存接口。](https://notes.cs61c.org/content/sds-intro/images/apple-a14.jpg)

*Apple A14 Bionic 芯片（来源：[Wikipedia](https://en.wikipedia.org/wiki/Apple_A14)、[TechInsights](https://www.techinsights.com/blog/two-new-apple-socs-two-market-events-apple-a14-and-m1)）*

注意照片上标注的各个模块。我们将在本学期稍后讨论这些内容。以下是这个特定处理器的规格：

* 118 亿个晶体管
* 5W 功耗
* 六个核心（ARM v8.5a），最高 3.0 GHz：
* 两个高性能核心，四个高能效核心
* CPU 支持 64 位数据
* 用于处理图形数据的 GPU
* NPU“神经引擎”专用神经网络硬件
* AMX 矩阵标量乘法加速器
* L2 缓存：4-8MB

在本课程中，我们关注**中央处理器**（CPU），即处理器（我们的[计算机布局图](#fig-von-neumann)的左侧）。为了理解现代处理器是如何构建的，我们从基本构建模块的定义开始。

### 导线与晶体管

所有电路都由**导线**和**晶体管**构成。[^others]

[^others]: 电路还可以包含**模拟**“寄生”电阻、电容、电感等。然而，导线和晶体管是**数字**电路设计的核心。

* **导线**（即电节点）提供电信号，并用于表示变量。
* **晶体管**是用于放大或**切换**信号的半导体器件。

#### 导线

在数字电路中，每根导线可以通过电压电平的二进制表示取两个值之一，以表示 `0` 或 `1`。从高层来看，有充足电流通过的导线会被拉至“高”电压并表示 `1`；被拉至“低”电压的导线表示 `0`。

![电压轴示意图：0 范围和 1 范围分别有阴影带并带有理想电平线，中间间隙标为有效二进制电平之间的中间未定义区域。](https://notes.cs61c.org/content/sds-intro/images/bin-wire.jpg)

*低电压为 `0`；高电压为 `1`。*

对于数字电路，我们让信号保持**简单**（即仅使用二进制值），并把复杂性推迟到如何组合信号上。导线的**束**表示多位变量（fig-bin-rep-signals）。

![八根并行导线标记为 x7 到 x0，被展示为等价于一根标有 X 并带斜杠的粗导线，表示一条 8 位总线作为八根单比特导线的简写。](https://notes.cs61c.org/content/sds-intro/images/binary-rep-signals.png)

*（左）八根导线，每根表示二进制变量 $x_0$ 到 $x_7$；（右）一束导线表示一个 8 位变量 $X$。*

> **注**：为什么不采用超出二进制信号表示的方式？
>
> 早期计算机将信号表示为十进制——而不是二进制。然而，所有导线都会受到干扰/非理想因素的影响，而这种影响在更小尺寸下会变得更糟。
>
> 随着芯片变得越来越复杂，导线也变得越来越小。用于区分 _两种_ 可能输入的电路实现简单，并且随着摩尔定律发展良好。因此，信号的**二进制表示**通过良好的抗噪性带来可靠性。
>

一根导线在不同时间点可以取不同的（二进制）值。导线由**晶体管**拉至低电压和高电压。

#### 晶体管简述

晶体管存在于所有现代电子设备中：**集成电路**和**微处理器**。
晶体管的演进与设计在[伟大思想 #2：摩尔定律](#fig-great-idea-2) 中讨论，其中展示了（微）处理器晶体管密度随时间的增长。

![1960 年至 2010 年每裸片晶体管数的对数坐标折线图，比较摩尔 1965 年数据、存储芯片和 Intel 微处理器，并附有 1990 年代初和中期处理器的内嵌裸片照片。](https://notes.cs61c.org/content/sds-intro/../great-ideas/images/2-moores-law.png)

*摩尔定律随时间的可视化。*

Intel 联合创始人戈登·摩尔[^go-bears]：

> “成本降低是集成电子技术的一大吸引力，而且随着技术朝着在单个半导体衬底上生产越来越大的电路功能演进，成本优势还会继续增大。”
> 
> -- _Electronics_，第 38 卷，第 8 期，1965 年 4 月 19 日

[^go-bears]: 1950 年加州大学伯克利分校理学学士！

理解晶体管超出了本课程的范围。对于好奇的读者，我们附上了一节关于晶体管和开关的[附加章节](#sec-transistors)，不过我们建议你选修像 EE 105：微电子器件与电路这样的高级课程。

我们将重点记住，晶体管对于构成用于设计处理器逻辑的_构建模块_至关重要。由于它们具有开关和放大行为，可以将它们组合在一起，设计出对二进制变量（同样是指导线）执行**逻辑**运算并存储特定二进制值**状态**的电路。

#### 示例数字电路：NAND

考虑 NAND，它接收两个二进制输入，并产生一个二进制输出；仅当两个输入均为高（`1`）时，该输出才为 `0`（低）。

![一行五种等价的 NAND 表示：CMOS 晶体管原理图、NAND 模块、逻辑定义 y 等于 a 和 b 的 NAND、标准 NAND 门符号，以及二输入真值表。](https://notes.cs61c.org/content/sds-intro/images/equivalence-nand.png)

*NAND 门。我们将主要使用右侧的表示形式。*

fig-equivalence-nand 中展示了五种 NAND 表示形式。在本课程中，我们重点关注最右侧的四种表示形式。

* （最左侧）：NAND 门的晶体管电路图，输入为 `a` 和 `b`，输出为 `c`
* （箭头左侧紧邻）：NAND 的框图，同样输入为 `a` 和 `b`，输出为 `c`
* （箭头右侧紧邻）：NAND 的功能描述，其中 `y = NAND(a, b)`
* （右起第二个）：NAND 逻辑门，输入为 `a` 和 `b`，输出为 `y`
* （最右侧）：NAND 的真值表，输入为 `a` 和 `b`，输出为 `y`

> **提示**：电路延迟
>
> 数字电路的一个重要特性是它们不能瞬时产生结果。
> 如果我们观察任何数字电路的输入和输出波形，就会注意到从输入变化到输出具有新结果之间存在一个小延迟。
> 存在延迟是因为电荷通过导线和晶体管需要时间。
>
> 从输入到输出的延迟度量通常称为**传播延迟**。阅读 [SDS 讲义](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/sds.pdf) 了解更多信息。

### 同步数字系统

几乎所有处理器的底层硬件都是一个**同步数字系统**。

> **注**：同步数字系统
>
> * **同步**：所有操作由中央时钟协调。处理器时钟是系统的“心跳”。一个**周期**是心跳之间的持续时间。
> * **数字**：用离散值表示所有值，即二进制位 `1` 和 `0`。
>
> 同步数字系统将**电路**组合在一起，以创建复杂的数字逻辑系统。在其核心，这些电路本身由**导线**和**晶体管**组成，我们将在下面简要讨论。
>

我们稍后讨论时钟。现在只需知道，时钟也可以用数字“方波”信号表示，周期性地在 `1` 和 `0` 之间振荡。如今，时钟工作在 3-4GHz 范围内，这意味着每秒有四十亿个这种方波的周期。我们稍后将看到时钟如何支持**状态**。

> **注**：点击显示 SDS 的替代方案
>
> * **异步系统**必须在本地协调各组件之间的动作和通信；设计和调试要困难得多。
> * **模拟电路**使用电压/电流表示连续的值范围。如今，甚至许多模拟电路也通过使用模数转换器采用同步数字设计，反之亦然。选修 EE 105 了解更多信息！
>

### 数字电路的类型

同步数字系统由两种基本类型的电路组成：组合逻辑电路和有状态电路。

**组合逻辑电路**接收输入并将它们组合，在经过一小段延迟后产生新的输出。组合逻辑电路的核心组件是**逻辑门**。

组合逻辑电路对其先前的输入或输出**没有记忆**。输出仅仅是输入的函数——就像数学函数，例如 $y = f(x)$。组合逻辑电路无法在一次调用到下一次调用之间存储信息，也不会产生任何副作用。

组合逻辑电路贯穿于处理器实现中。它们提供执行指令所需的所有必要功能，包括所有算术和逻辑运算、
递增程序计数器值、确定何时分支、计算新的 PC 目标值等。不计缓存消耗的面积，_微处理器芯片上的大部分面积_都用于组合逻辑块。

**状态元件**，或称存储电路，是存储信息的电路。与组合逻辑电路不同，这些电路会记住它们的输入（在 CL 中，输入仅用于生成输出，但从不被记住）。有状态电路的核心组件是**状态元件**。我们将在后面的章节中详细讨论其中一种状态元件——**寄存器**。

## 晶体管和开关

### 学习目标

* 对晶体管和开关建立直观认识。
* 想进一步学习，可选修 EE 105：微电子器件与电路！

> **注**：🎥 讲座视频：开关
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 14.1 - Intro to Synchronous Digital Systems: Switches》<https://www.youtube.com/embed/fbtUreUJxR4>

>
> 从 5:35 开始
>

> **注**：🎥 讲座视频：晶体管
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 14.2 - Intro to Synchronous Digital Systems: Transistors》<https://www.youtube.com/embed/7-zqW5WM4os>

>

> **注**：🎥 补充直觉：水类比
>
> 🎥 官方讲座视频（YouTube）：《详细讲解电气系统水类比的教学视频。》<https://www.youtube.com/embed/BoRlclML3tE?>

>

> **注**：🎥 补充直觉：晶体管
> 🎥 官方讲座视频（YouTube）：《详细讲解双极晶体管模型 - Blender 动画的视频。》<https://www.youtube.com/embed/8f3l8KaVcBg?>

>

相关幻灯片：

> 🎥 官方讲座视频（YouTube）：《逐步讲解本节视频中所示开关和晶体管背景与细节的动画。访问[原始 Google Slides](https://docs.google.com/presentation/d/1qe4xrtkAFFO6dUE7RPB5main2ESWy51Q-_-6_RjboqQ/edit?usp=sharing)》<https://docs.google.com/presentation/d/e/2PACX-1vRnOm001_KVT3IhaHdSJ_6GxXhB5wQAtLrV0c60tdlgD35vtewNsprWXJ9sX-TurxiyCmlE-QHuF7Aj/pubembed?start=false&loop=false>

<!--
:::{figure} images/n-channel-mos.png
:label: fig-n-mos
:width: 100%
:alt: "n-channel MOSFET schematic with terminals labeled drain, gate, and source and the channel type indicated for NMOS."

Diagram of drain, gate, source for n-channel CMOS.
:::

:::{figure} images/p-channel-mos.png
:label: fig-p-mos
:width: 100%
:alt: "p-channel MOSFET schematic with terminals labeled drain, gate, and source and the channel type indicated for PMOS."

Diagram of drain, gate, source for p-channel CMOS.
:::

:::{figure} images/mos-network.png
:label: fig-mos-network
:width: 100%
:alt: "Flowchart-style diagram relating MOS transistor networks to logic gates and higher-level digital building blocks."

Flow chart of MOS Network and gates.
:::

:::{figure} images/switch-open.png
:label: fig-switch-open
:width: 100%
:alt: "Simple circuit with a voltage source, load, and an open switch so the path is broken and current does not flow."

Diagram of circuit with open switch.
:::

:::{figure} images/switch-closed.png
:label: fig-switch-closed
:width: 100%
:alt: "Same style of circuit with the switch closed so the conducting path completes and current can flow."

Diagram of circuit with closed switch.
:::

:::{figure} images/switch-series.png
:label: fig-switch-series
:width: 100%
:alt: "Two switches wired in series between source and output so the output is energized only when both switches are on."

Diagram of circuit with two switches in series.
:::

:::{figure} images/switch-parallel.png
:label: fig-switch-parallel
:width: 100%
:alt: "Two switches wired in parallel so the output is energized when either switch provides a conducting path."

Diagram of circuit with two switches in parallel.
:::
-->

## 总结

### 结论$\dots$

<!-- ## Textbook Readings -->

### 补充参考资料

如果没有 John Wawrzynek 教授的 CS 61C 讲义，就不会有这些笔记：

* [SDS 讲义](../resources/sds.pdf)
* [布尔讲义](../resources/boolean.pdf)