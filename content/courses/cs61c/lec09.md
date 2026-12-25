> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 引言

### 学习目标

* 了解术语：RISC、CISC、ISA。
* 从高层理解，RISC 架构支持简单指令集并配有快速硬件。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 07.1 - RISC-V Intro: RISC-V Assembly Language》<https://www.youtube.com/embed/w7efr8-MRPQ>

>

我们将深入到下一个抽象层次，介绍 RISC-V 指令集架构和 RISC-V 汇编语言。在课程早期，我们讨论了抽象的伟大思想（fig-great-idea-1）：将不同层次的抽象分层，以表示复杂的计算系统。

![分层抽象示意图：编译器、汇编器，然后是位于 ISA 线之上的机器码，下方是硬件架构和逻辑电路。右侧展示了从 C 和 RISC-V 汇编到二进制的对应示例、处理器框图以及 NAND 门逻辑。](/learn/cs61c/assets/great-ideas-1-abstraction.webp)

*伟大思想 #1：抽象。*

最上方是高级语言（如 C）。其下是汇编语言；再往下是机器码（机器可读的版本）；再往下是诸如框图之类的实现。更往下，我们会看到逻辑门，而逻辑门又由晶体管构建而成。

#### 指令集架构

这些层之间始终存在_定义良好的接口_。在本单元中，我们重点关注**指令集架构（ISA）**，它定义了软件如何与硬件对接。

![从应用程序和操作系统，经过编译器和汇编器，向下到指令集架构横条的软件栈，下方硬件层涵盖处理器、内存、I/O、数据通路、数字与电路设计、晶体管以及制造。中心区域从数字设计到操作系统被高亮为本课程的重点。](/learn/cs61c/assets/great-ideas-old-school-machine-structures.webp)

*伟大思想 #1：抽象。*

来自[维基百科](https://en.wikipedia.org/wiki/Instruction_set_architecture)：

> 一般来说，ISA 定义了指令、数据类型、寄存器，以及用于管理主存的编程接口，例如寻址模式、虚拟内存和内存一致性机制。ISA 还包括可编程接口的输入/输出模型。

> **注**：现代 ISA
>
> 现代计算机遵循 ISA 规范——也就是说，ISA 定义了一台特定计算机支持的操作，以及它如何实现这些操作。它规定了若干组成部分：
>
> * **汇编语言**：低层计算机指令。
> * **机器语言**：指令如何用位表示。
> * 基本架构特征与设计。

一方面，ISA 被用作我们规划和编写计算机指令的标准。另一方面，ISA 被用作我们设计_计算机和硬件_（例如 CPU）的标准。然后，按照某一 ISA 编写的指令可以由按照同一 ISA 设计的计算机执行。

#### 为什么要学习汇编？

在实践中，我们很少会自己编写汇编语言代码。最常见的情况是，汇编语言由编译器生成。随后，汇编器会生成机器可读的代码。

那么，为什么要学习汇编呢？

请看以下摘自论坛网站 [slashdot.org](https://developers.slashdot.org/story/04/02/05/228200/learning-computer-science-via-assembly-language) 的 2004 年帖子摘录：

> 一本[新书](https://archive.org/details/programming-from-the-ground-up)刚刚出版，它基于一个新概念——通过汇编语言（确切地说是 Linux x86 汇编语言）来教授计算机科学。这本书讲授机器本身如何运行，而不仅仅是语言。我发现，平庸程序员和优秀程序员之间的关键区别在于他们是否懂汇编语言。懂汇编语言的人往往能在深得多的层次上理解计算机本身。尽管如今闻所未闻，这个概念其实并不算那么新——在过去，并没有太多选择。Apple 电脑只附带 BASIC 和汇编语言，而且还有面向儿童的汇编语言书籍。这就是为什么老手常被视为“巫师”：他们必须懂汇编语言编程。也许当前这种痴迷于用“简单”语言来学习的做法是错误的。……

理解汇编意味着理解计算机如何执行指令。通过这样做，我们可以用高级语言编写高性能、资源高效且成本效益高的程序。

### RISC 与 CISC

不同的 CPU 实现不同的 ISA：

* [x86](https://en.wikipedia.org/wiki/X86)：Intel i9、i7、i5、i3 以及许多 AMD 处理器
* [ARM](https://en.wikipedia.org/wiki/ARM_architecture_family)：用于许多手机；也是 [Apple silicon 系列](https://en.wikipedia.org/wiki/Apple_M1) 的基础
* [MIPS](https://en.wikipedia.org/wiki/MIPS_architecture)，截至 2020 年已弃用，转而采用
* [RISC-V](https://en.wikipedia.org/wiki/RISC-V)：本课程的重点。

在 20 世纪 70 年代初和 80 年代，有一种趋势是为计算机构建越来越复杂的指令。毕竟，世界就是软件！每条指令都会完成多个任务，比如同时访问内存和执行算术运算。这些复杂指令集可以减小程序的大小，甚至减少每个程序的内存访问次数。然而，实现这些指令集所需的硬件通常设计起来更复杂，实现成本也更高。后来，这些架构被追溯称为复杂指令集计算机（CISC）。

20 世纪 80 年代初，[John Cocke](https://en.wikipedia.org/wiki/John_Cocke_(computer_scientist)) 提出了一个不同的想法，他设计了 IBM 801。这是第一台**精简指令集计算机**（RISC）：保持指令集小而简单。复杂性被推入软件和编译器，以便用这些简单指令组合出复杂操作。这个更简单的层次使构建更快的硬件变得_容易得多_！

RISC[^turing] 的想法迅速流行起来：现在一个给定的程序会需要更多汇编指令，但如果相应硬件能够被设计成每秒执行多得多的指令，它仍然会比以前执行得更快。

随后，加州大学伯克利分校的 Dave Patterson 教授和斯坦福大学的 John Hennessy 教授将这一想法发挥到了极致。这两个实验室同时开发了两个非常相似的项目：RISC 项目（在加州大学伯克利分校）和 MIPS 项目（在斯坦福大学）。RISC 处理器被用于众多微处理器架构。

最终，RISC 和 CISC（即“非 RISC”架构）都仍然相对流行。这两种架构范式都在快速发展，业界设计仍在竞相提升性能。在市场上，许多微软平台的计算机采用 Intel 架构；最近，Apple 开发了自己的基于 ARM 的芯片。

[^turing]: 这三位早期 RISC 先驱最终因其对计算机体系结构的贡献获得了 ACM 图灵奖：[Cocke](https://amturing.acm.org/award_winners/cocke_2083115.cfm) 于 1987 年，以及 [Patterson](https://amturing.acm.org/award_winners/patterson_2316693.cfm) 和 [Hennessy](https://amturing.acm.org/award_winners/hennessy_1426931.cfm) 于 2017 年。

### 为什么选择 RISC-V？

在教学时，我们必须选择一种 ISA。x86 非常复杂，而较旧的或“虚构的”ISA 往往缺乏真正的软件栈或编译器。

RISC-V[^isa] ISA 于 2010 年在加州大学伯克利分校开发。自大约 10 年前问世以来，它已被用于开发各个层次的计算机系统，从嵌入式系统中的微控制器到仓库级超级计算机。它支持许多处理器变体——最常见的是 32 位、64 位和 128 位。

RISC-V 极其流行有两个主要原因：它是**开源**且**免许可**的。任何人都可以在不支付权利费用的情况下使用它，这使其在教学[^teaching]、研究_和_商业用途中广受欢迎。RISC-V 的发展得到了一个不断壮大的、由学术界和产业界领袖组成的共享国际生态系统[^rv-international]的支持。RISC-V 架构的完整定义可以放在一张名为“Green Card”[^green-card] 的页面上，该名称源自 20 世纪 60 年代著名的 IBM 360 green card。

我们在课堂上教授 RISC-V，因为它简单而优雅——无论是理解汇编语言_还是_设计计算机体系结构都是如此。Go Bears :-)

[^isa]: [RISC-V 非特权指令集架构规范](https://docs.riscv.org/reference/isa/unpriv/unpriv-index.html)

[^rv-international]: [RISC-V International](https://riscv.org/)

[^teaching]: Patterson 教授和 Krste Asanović 于 2010 年作为 Par Lab 的一部分启动了 RISC-V 项目，以在加州大学伯克利分校发展开放研究和教学。该项目的一个成果是为本科生和研究生开设的四门课程系列，最终发展为我们今天在加州大学伯克利分校的计算机体系结构课程。更多信息请参阅 [RISC-V 关于页面](https://riscv.org/about/) 和 [RISC-V 谱系报告](https://riscv.org/about/genealogy/)。

[^green-card]: 这些课程笔记中的“RISC-V green card”(#sec-green-card) 由于采用便于访问的网页格式，长度超过一页。若需要包含相同信息的双面参考卡，请查看我们课程网站上的 PDF 参考卡。

## 架构要素：处理器、寄存器与内存

### 学习成果

* 理解寄存器是位于处理器内部的极其微小、快速的存储。在计算机的概念布局中，处理器和内存是分开位于不同位置的。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 07.2 - RISC-V Intro: Elements of Architecture: Registers》<https://www.youtube.com/embed/mIDxHr5_sxo>

>

> **注**：🎥 讲座视频 - 内存层次结构
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 08.2 - RISC-V lw, sw, Decisions I: Data Transfer Instructions》<https://www.youtube.com/embed/Vo2WL9acC5M>

> 直到 5:00

### 计算机的概念布局

为了学习 ISA，我们必须首先理解 fig-von-neumann，它展示了计算机的概念布局：

* 一个**处理器**（例如，**中央处理器**，或 CPU），负责计算。处理器内部有一个**控制单元**和一个**数据通路**。数据通路的主要元素是**寄存器**和执行单元，通常称为**算术逻辑单元**（ALU）。我们将[很快](#学习目标)讨论所有这些细节。
* **主存**，负责长期数据存储。
* **I/O 设备**，即输入/输出设备，如键盘、显示器等。

![冯·诺依曼式机器的框图：一个处理器框包含控制与数据通路，其中有 PC、寄存器和 ALU；主存存储字节；标有地址、读数据、写数据和读写控制的箭头连接处理器与内存，并有独立的输入和输出路径通向内存。](/learn/cs61c/assets/great-ideas-von-neumann.webp)

*基本计算机布局（参见：[冯·诺依曼架构](https://en.wikipedia.org/wiki/Von_Neumann_architecture)）。*

### 寄存器

重要的是，处理器被设计为_快速_。例如，如果一个处理器以 4 GHz 运行，那么它每个周期可以针对某些数据执行一次指令，或者说每 0.25 ns（纳秒）一次。这些数据在物理上也必须位于处理器附近！

考虑光速（约为 $3.0 \times 10^8$ m/s），它在物理上定义了从某个物理位置访问数据的最快速度。换句话说，访问大约 10 cm 远的东西已经需要 0.3 ns（幸好我们大多数集成电路芯片都比这个距离小得多）。尽管如此，在所有现代体系结构中，我们至少有用于数据的两种硬件：

* **寄存器**，位于处理器内部。这些硬件对象空间有限[^register-rv32]，但快如闪电；处理器使用算术逻辑单元对这些数据执行操作。
* **内存**，容量大得多[^memory-laptop]，且位于处理器外部。内存访问通常假定耗时约 100 ns（fig-3-locality）。处理器通过发出地址来读取或写入数据，从而与内存通信。此外，“enable”信号确保当我们只想读取时不会意外修改内存值；我们稍后会进一步讨论这一点。

[^register-rv32]: 在 RV32 架构上，寄存器数据为 32 x 4B = 128 B。

[^memory-laptop]: 现代笔记本电脑有 2-64 GB 内存。

![延迟类比图，将内存层级从寄存器、缓存、RAM、磁盘到磁带映射为逐渐增加的纳秒延迟，并配以人类尺度的时间和距离隐喻，例如头部与校园、萨克拉门托、冥王星和仙女座星系。](/learn/cs61c/assets/great-ideas-3-locality.webp)

*伟大思想 3：局部性原理 / 内存层级*

### 内存层级

每个 ISA 都规定预定数量的硬件寄存器，并定义每个寄存器应如何用于指令执行。RISC-V 定义了 32 个寄存器；更多内容请阅读[下一节](#rv32i-寄存器)。

请记住 (fig-3-memory-hierarchy) 中主要内存层级的图：

![存储层次结构金字塔：狭窄的顶部从 CPU 核心、寄存器和 L1 到 L3 缓存，中部是 DRAM 主存，底部较宽处是 SSD、闪存、磁盘和虚拟内存，每一层都标注了速度、成本和容量。](/learn/cs61c/assets/great-ideas-3-memory-hierarchy.webp)

*伟大思想 3：局部性原理 / 存储层次结构*

在最顶层，我们有带寄存器的处理器核心。在另一块芯片上，我们通常有主存，它使用 DRAM（Dynamic Random Access Memory，动态随机存取存储器）实现。你可能听说过 DDR3、4 或 5，或者高带宽内存（HBM）等类型。虽然 DRAM 很快，但远不如寄存器快。以合理的价格，你可以花几十美元获得许多 gigabytes，从而提供中等容量。

物理规律决定了**越小越快**。寄存器和内存之间的差距到底 _有_ 多大？虽然一个处理器总共只有大约 128 bytes 的寄存器存储，但一台笔记本电脑可能有 2 to 64 gigabytes 的 DRAM，而一台服务器可能有一 terabyte。另一方面，如果从延迟的角度考虑，寄存器比 DRAM 快大约 50 to 500 times。

让我们回到 fig-3-locality 中 Jim Gray 的存储延迟类比[^great-ideas]。换句话说——如果从你脑中的寄存器取回数据需要一分钟，那么从内存取回数据（慢 100x）就像**开车去萨克拉门托**去取一张你忘掉的纸。如果差距是 500x，那就像开车去洛杉矶再回来。仅仅为了取回一个孤立的数据项，这就是巨大的代价！

[^great-ideas]: 在某个时候，我们会回头把它补写进《伟大思想》（我们的导论课）。

<!-- TODO -->

我们只有少量寄存器——它们极快，并与处理器核心共享宝贵的空间，这使得它们极其昂贵。因此，设计一个 ISA（以及相关的体系结构）涉及一场谨慎（？）的探戈（？）：尽可能在寄存器中对数据执行操作，并间隔开有限但代价高昂的内存和磁盘访问。我们会在[后面的章节](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-memory-hierarchy-revisited)中重新审视这场谨慎的探戈。

## RISC-V ISA

### 学习目标

* 知道 RISC-V 32I ISA 规定了 32 个 32 位宽的寄存器。其中，零寄存器 `x0` 硬连线为 0。
* 比较和对比汇编语言与高级语言。
* 知道 RISC-V 32I ISA 规定了汇编指令，以及它们如何转换为机器指令。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 07.2 - RISC-V Intro: Elements of Architecture: Registers》<https://www.youtube.com/embed/mIDxHr5_sxo>

>

回顾[之前](#指令集架构)的内容可知，ISA 规定了汇编语言指令、机器指令和基本架构特性。

### 定义 RISC-V 指令集

给定的架构（例如 RISC-V）支持给定的**指令集**，即我们可以用于该架构的指令集合。

#### 汇编语言

计算机指令可以用**汇编语言**精确地指定。执行一行汇编代码意味着在计算机上执行一条指令。

在 RISC-V 中，一条**汇编指令**包含一个**操作名**（**opname**）以及**操作数**，操作数用于指定源寄存器和目标寄存器、值、内存位置、其他指令等。

```
add x1 x2 x3
```

这条指令是 `add` 操作。执行时，处理器会将寄存器 `x2` 和 `x3` 的值相加，并将结果存入寄存器 `x1`。我们将在接下来几讲中讨论这一约定以及_更多指令_！

> **提示**：为你的汇编代码添加注释！
>
> 添加注释以使代码可读始终很重要。可以说，汇编中的注释比高级语言中的注释更重要。毕竟，在 C 和 Java 中，我们可以指定变量名来创建语法上有意义的代码。相比之下，汇编中没有变量名，因此未加注释的 RISC-V 代码**实际上不可能**被正确调试。
>
> 在 RISC-V 中写注释时，使用井号（`#`）[^apollo]。井号右侧的所有内容都会被汇编器忽略。与 C 不同，RISC-V 中没有多行注释（例如 C 中的 `/* ... */`）；你必须为每一行注释使用井号风格。
>

[^apollo]: `#` 注释风格有着悠久的历史。例如，1966 年的阿波罗制导计算机代码（由首席程序员 [Margaret Hamilton](https://www.smithsonianmag.com/smithsonian-institution/margaret-hamilton-led-nasa-software-team-landed-astronauts-moon-180971575/) 编写）使用了类似的注释约定。登月舱代码的打印稿以比 Hamilton 本人还高而闻名。你实际上可以在 GitHub 上找到阿波罗着陆代码。正如 [ABC News](https://abcnews.go.com/Technology/apollo-11s-source-code-tons-easter-eggs-including/story?id=40515222) 所报道的，[代码](https://github.com/chrislgarry/Apollo-11/blob/247dd7d0d1b0e7f9f270750ec08983e0a72e73e1/Luminary099/THE_LUNAR_LANDING.agc#L245) 中有[大量](https://github.com/chrislgarry/Apollo-11/blob/247dd7d0d1b0e7f9f270750ec08983e0a72e73e1/Luminary099/LUNAR_LANDING_GUIDANCE_EQUATIONS.agc#L179) [彩蛋](https://github.com/chrislgarry/Apollo-11/blob/247dd7d0d1b0e7f9f270750ec08983e0a72e73e1/Luminary099/BURN_BABY_BURN--MASTER_IGNITION_ROUTINE.agc#L61)，这些彩蛋与早期计算机科学家的本性并不相符。

#### 机器语言

请记住，计算机只理解 `1` 和 `0`；像 `add x1 x2 x3` 这样的文本对硬件来说多少有些无意义。因此，ISA 实际上将计算机指令定义到_位级_；它同时指定汇编语言_和_**机器语言**。

**机器指令**是汇编指令的位表示。RISC-V ISA 规定，指令 `add x1 x2 x3` 会转换为以下 32 bits 的机器码：

```
00000000001100010000000010110011
```

这些机器码位规定了计算机架构应如何执行算术运算、读/写寄存器、访问内存、转移控制等。我们在[后续章节](/courses/cs61c/learn/lec13#学习成果)中讨论机器指令规范。

### RV32I 寄存器

什么定义了“基本架构特性”？目前，我们介绍 **寄存器**；我们将[内存访问](/courses/cs61c/learn/lec10#学习成果)和[指令执行](/courses/cs61c/learn/lec11#学习目标)留到后续章节。

RISC-V ISA 规定了 **32 个寄存器**。

> **注**：为什么是 32 个寄存器？
>
> 这个选择看似随意，但遵循“Goldilocks”原则。[^goldilocks] 寄存器过多会使机器变慢，并且代价极其高昂。然而，寄存器过少则会（除其他事项外）要求极其复杂的编译器逻辑。至少对 RISC-V 架构师而言，32 个寄存器被认为“刚刚好”。

#### 寄存器大小

回忆一下我们在课程前面讨论过的一个概念：[硬件字](/courses/cs61c/learn/lec06#字字节序)。字长也决定了**寄存器大小**。在 RV32I ISA 中，字长是 32 位，这意味着每个 RV32I 寄存器都是 **32 位宽**。

[^goldilocks]: 出自[英国童话](https://en.wikipedia.org/wiki/Goldilocks_and_the_Three_Bears)：“这碗粥太烫了；这碗粥太冷了；这碗粥刚刚好。”

#### 寄存器名称和编号

与 C 或 Java 等高级语言不同，汇编中没有变量。相反，为了对数据进行操作，汇编指令使用**寄存器名称**或**寄存器编号**。

在 RV32I 中，寄存器编号从 0 到 31。要按编号引用寄存器，汇编指令可以指定 `x0`、`x1`、...、`x31`。寄存器也可以通过名称来引用。这些寄存器名称由 ISA 指定，并有助于在编写汇编时遵循约定。我们稍后会进一步讨论。

##### 零寄存器

目前，我们定义一个非常重要的寄存器：寄存器 `x0`，其寄存器名称为 `zero`。这个特殊的[零寄存器](https://en.wikipedia.org/wiki/Zero_register) 被硬连线为零，并且你不能改变它的值。与直觉相反，手头有一个寄存器大小的零表示对于大量操作极为有用。RISC-V 架构师们也这么认为，并且愿意牺牲一个数据寄存器，以便直接在处理器上指定零。

### 汇编语言与高级语言

在看过一些汇编示例之后，你可能会觉得本节更有帮助[在下一节中](#学习目标-2)。

编译器将 C 和 Java 等高级语言向下翻译成汇编，因此 RISC-V 指令通常与常见的高级语言操作**密切相关**。然而，高级语言会抽象掉体系结构的组成部分。tab-hll-vs-assembly 列出了关键区别。

| 要点 |C, Java | RISC-V |
|:-: | :--- | :--- |
| 1 | 变量必须声明并指定类型。 | 寄存器内容只是位。 |
| 2 | 变量类型决定操作。 | 操作决定如何使用寄存器内容。 |
| 3 | 每个运算符可以表示多种操作。 | 操作名与操作一一对应。 |
| 4 | 每条语句可以包含多个操作。 | 每一行是一条指令。 |

**第 1 点**。在 C（以及大多数高级语言）中，我们声明具有特定类型的变量；这些名称只能表示其声明类型对应的值。相比之下，寄存器没有类型，也不需要声明。它们只是存储容器——一组直接内建于处理器硬件中的小型特殊数据位置。在 RV32 中，寄存器存储 32 位。

**第 2 点和第 3 点**。在高级语言中，变量类型决定操作。在下面的 C 代码中，第 1 行将 `+` 运算符用于指针运算，而第 4 行将 `+` 用于整数运算。第 4 行还两次使用了 `*` 运算符，分别用于整数乘法和指针解引用。

```c
int *p = …; 
p = p + 2;
int x = 42;
x = 3 * x + *p + 4;
```

相比之下，在汇编中，操作由操作名精确决定。例如，RV32I 中只有一条 `add` 指令，而 `add` 始终表示有符号整数加法。操作名进一步决定寄存器内容如何被处理。例如，在 RV32I 中，`add` 表示寄存器操作数的内容是有符号整数。其他指令将寄存器操作数视为无符号整数，甚至视为内存地址。

**第 4 点**。C 的每一行（更准确地说，每条 _语句_）可以包含多个操作，例如 `a = b * 2 - (arr[2] + *p);`。相比之下，汇编中的每一行恰好是一条计算机指令。编译器会把上面复杂的 C 代码翻译成六行左右的汇编。等你学习了更多 RISC-V 之后，我们将其留作练习。

## RISC-V 算术指令 I：算术运算

### 学习目标

* 编写汇编以执行算术运算。
* 编写涉及立即数的算术指令。
* 理解伪指令和零寄存器如何帮助在精简指令集与操作灵活性之间取得平衡。

> **注**：🎥 讲座视频：`add`/`sub`
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 07.3 - RISC-V Intro: RISC-V add/sub Instructions》<https://www.youtube.com/embed/-Vv4UaG9o9k>

>

> **注**：🎥 讲座视频：立即数
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 07.4 - RISC-V Intro: RISC-V Immediates》<https://www.youtube.com/embed/vGIEgP2ZZP8>

>

### `add` 与 `sub` 指令

通常，汇编指令具有非常固定的格式。考虑**算术和逻辑指令**，例如加法（`add`）、按位与（`and`）等，它们对两个寄存器进行运算，并将结果存入第三个寄存器。这些指令始终遵循 fig-r-type-arithmetic 中所示的相同固定语法：

![R 型指令的语法模板：opname rd rs1 rs2，花括号标注操作、目标寄存器、第一个源寄存器和第二个源寄存器。](/learn/cs61c/assets/rv-intro-r-type-arithmetic.webp)

*R 型指令（涉及两个源寄存器的算术和逻辑指令）。*

各字段按顺序用空格分隔[^commas]：

* `opname`：操作名称
* `rd`：目标寄存器，即我们存储运算结果的操作数。
* `rs1`：“source1”寄存器，即该运算的第一个源操作数。
* `rs2`：“source2”寄存器，即该运算的第二个操作数。

> **注**：为什么语法要固定？
>
> 汇编指令的固定语法是有意为之。每条 RV32I 汇编指令都直接映射到一条 32-bit 机器指令，该机器指令反映指令字段的顺序。这有助于硬件快速**译码**指令，因为无论是什么指令，它都能可靠地在相同的位字段中找到源寄存器和目标寄存器。更多内容见后！

[^commas]: 从风格上讲，汇编指令可以包含逗号。在 RISC-V 中，逗号并非必需。本课程坚持只使用空格的约定。

遵循 fig-r-type 中格式的完整指令集位于 [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card-arithmetic) 上。目前，我们重点关注 tab-add-sub 中的两条指令：

| 指令 | 名称 | 描述[^verilog] |
| :-- | :-- | :-- |
| `add  rd rs1 rs2` | ADD | `R[rd] = R[rs1] + R[rs2]` |
| `sub rd rs1 rs2` | SUBtract | `R[rd] = R[rs1] - R[rs2]` |

[^verilog]: 本课程不要求你了解 Verilog，但这种语法很有用。`R[rs1]` 表示寄存器 `rs1` 中的数据。

汇编中的加法指令就是 `add`，很容易记住。RV32I 指令

```
add x1, x2, x3
```

等价于 C 语句 `a = b + c;`（对于 32 位整数[^signed-unsigned] `a`、`b` 和 `c`），其中每个变量对应一个存储在寄存器中的值。在 fig-rv32i-add 中，变量 `a` 在寄存器 `x1` 中，变量 `b` 在寄存器 `x2` 中，变量 `c` 在 `x3` 中。

[^signed-unsigned]: 你之后会看到，有符号和无符号的加法和减法都是用相同的硬件电路实现的。

![将 RISC-V 的 add x1 x2 x3 与 C 的 a = b + c 配对的加法示例，箭头从 x1 指向 a、x2 指向 b、x3 指向 c。](/learn/cs61c/assets/rv-intro-rv32i-add.webp)

*RISC-V 和 C 中的加法指令 `add`。*

减法的工作方式_几乎_相同，使用 sub 操作。如果你想将 `x5` 和 `x6` 中的值相减，并将结果存入 `x4`，你会写成下面这样，它等价于 C 整数算术语句 `d = e - f;`（fig-rv32i-sub）。

```
sub x4 x5 x6
```

![减法示例，将 RISC-V sub x4 x5 x6 与 C d = e - f 配对，箭头将目标寄存器和源寄存器与变量关联，并注明操作数顺序很重要。](/learn/cs61c/assets/rv-intro-rv32i-sub.webp)

*RISC-V 和 C 中的减法指令 `sub`。*

> **提示**：操作数顺序很重要
>
> 需要记住的一个关键区别是，加法是可交换的，因此对于 `add`，源操作数的放置顺序无关紧要。然而，减法不可交换，所以顺序很重要。`sub` 指令总是用第一个源操作数减去第二个源操作数的值。
>

#### RISC 算术：示例

正如[前面](#汇编语言与高级语言)所提到的，一行 C 代码可能会翻译成多行 RISC-V。考虑下面这条 C 整数算术语句：

```c
a = b + c + d - e;
```

假设变量 `a`、`b`、`c`、`d` 和 `e` 分别映射到寄存器 `x10`、`x1`、`x2`、`x3` 和 `x4`。我们可以使用 `x10` 作为累加和，在三条指令之后计算出 `a` 的正确值：

```
add x10  x1 x2   # a_temp = b + c
add x10 x10 x3   # a_temp = a_temp + d
sub x10 x10 x4   # a = a_temp - e
```

> **提示**：快速检查
>
> 轮到你了！假设对于下面的 C 整数算术语句，fig-example-2 中 C 变量到 RISC-V 寄存器的映射如下：
>

```c
f = (g + h) - (i + j);
```

>

![C 代码行 f = (g + h) - (i + j)，每个变量下方标有寄存器名：f 对应 x19，g 到 j 对应 x20 到 x23。](/learn/cs61c/assets/rv-intro-example-2.webp)

*C 变量到 RISC-V 寄存器的映射。*

>
> 下面哪些翻译可行？为什么？
>

```
# Approach A
add  x5 x20 x21
add  x6 x22 x23
sub x19  x5  x6
```

>

```
# Approach B
add x19 x20 x21
sub x19 x19 x22
sub x19 x19 x23
```

>

> **注**：显示答案
>
> 两种解法都有效。权衡如下：
>
> * 方法 A 使用**临时寄存器** `x5` 和 `x6`，并且更直接地遵循 C 的运算顺序。但是，寄存器 `x5` 和 `x6` 中任何现有数据现在都会被覆盖。
>
> * 方法 B 利用**代数**来避免使用任何临时寄存器。对于更复杂的代数（例如，分配乘法），我们可能需要更巧妙的编译器。

### 立即数

**立即数**是 RISC-V 中的数值常量。立即数之所以这样称呼，是因为它们的位模式被直接编码到机器指令中——因此它们的值可以“立即”供计算机使用。

立即数在代码中经常出现；因此，它们有单独的指令（fig-i-type-arithmetic）。

![I 型算术或逻辑指令的语法模板：opname rd rs1 imm，花括号标注操作、目的寄存器、第一个源寄存器和立即数操作数。](/learn/cs61c/assets/rv-intro-i-type-arithmetic.webp)

*涉及一个源寄存器和一个立即数的算术与逻辑 I 型指令。*

与[之前](/courses/cs61c/learn/lec13#r-type字段)一样，各字段按顺序用空格分隔[^commas]：

* `opname`：操作名称
* `rd`：目的寄存器，即我们存储操作结果的操作数。
* `rs1`：“source1”寄存器，即该操作的第一个源操作数。
* `imm`：立即数（数值常量）。

遵循 fig-i-type-arithmetic 中格式的完整指令集位于 [RISC-V 绿卡](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card-arithmetic) 上。

#### `addi` 指令

我们来讨论 **Add Immediate** 指令（tab-addi）。

| 指令 | 名称 | 描述[^verilog] |
| :-- | :-- | :-- |
| `addi rd rs1 imm` | ADD Immediate | `R[rd] = R[rs1] + imm` |

RV32I 指令

```
addi x3, x4, 10
```

等价于 C 语句 `f = g + 10;`，其中 `f` 和 `g` 是 32 位整数（fig-rv32i-addi）。

![加立即数示例：将 RISC-V addi x3 x4 10 与 C f = g + 10 配对，箭头从 x3 指向 f、从 x4 指向 g，并同样强调常量 10。](/learn/cs61c/assets/rv-intro-rv32i-addi.webp)

*RISC-V 和 C 中的立即数加法指令。*

> **注**：相似的格式
>
> `addi` 和 `add` 的格式非常相似，仅在最后一个操作数上有所不同（寄存器 vs. 立即数）。
> [^signed-unsigned] 这种相似性是有意为之的；当我们实现这两条指令时，我们希望尽可能多地复用硬件。

> **注意**：没有 `subi` 指令！
>
> 回想一下，RISC 中的“R”是 **Reduced**。如果某个操作可以分解为等价或更简单的操作，就不要将其包含在 ISA 中。
>
> RISC-V 立即数是**有符号的**。因此**没有“subtract immediate”指令**——只有 `addi`。该指令

```
addi x3 x4 -10
```

>
> 等价于 C 语句 `f = g - 10;`，其中 `f` 和 `g` 是 32 位整数（fig-rv32i-subi）。
>

![通过加立即数进行减法的示例，将 RISC-V addi x3 x4 -10 与 C f = g - 10 配对，展示负立即数作为被减去的常量。](/learn/cs61c/assets/rv-intro-rv32i-subi.webp)

*RISC-V 和 C 中带负值的加立即数指令。*

>

### 使用 `x0` 缩减我们的指令集

我们[之前讨论过](#零寄存器)零寄存器 `x0`。将寄存器 `x0` 硬连线为零值，对于复用 `add` 和 `addi` 来完成非常常见的 C 操作极为有用。
两个简单示例展示在 fig-rv32i-x0-mv 和 fig-rv32i-x0-li 中：

![寄存器移动惯用法，展示 RISC-V add x3 x4 x0 等价于 C f = g，其中 x0 被突出显示为零，并有从 x3 和 x4 指向 f 和 g 的箭头。](/learn/cs61c/assets/rv-intro-rv32i-x0-mv.webp)

*要将 C 整型变量 `f` 赋值为另一个整型变量 `g` 的值，我们 _可以_ 使用 `add`，并以 `x0` 作为源操作数（尽管实践中我们并不这样做[^mv]）。*

![展示 RISC-V addi x3 x0 0xff 等价于 C 语言 f = 0xff 的加载立即数惯用法，箭头从目标寄存器 x3 指向变量 f，x0 作为值为零的源寄存器。](/learn/cs61c/assets/rv-intro-rv32i-x0-li.webp)

*要将变量 `f` 赋值为数值常量，请使用 `addi`，并将 `x0` 作为源寄存器操作数。*

### 伪指令

我们刚刚看到了几种常见 C 语句在我们的精简指令集架构中转换为其他指令的情况。虽然这对于设计架构来说很不错，但编译器（以及作为人类汇编指令编写者的你）会发现使用**伪指令**很有用。 

**伪指令**是 RISC-V 中方便的指令。伪指令帮助编译器更直接地将高级语言代码转换为汇编指令（真的！），但它们本身并不是真正的指令。

考虑下面的两个示例（完整集合见 [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-pseudoinstructions)）。

| 伪指令 | 名称 | 描述 | 翻译 |
| :--- | :--- | :--- | :--- |
| `mv rd rs1` | MoVe | `R[rd] = R[rs1]` | `addi rd rs1 0`[^mv] |
| `li rd imm` | Load Immediate | `R[rd] = imm` | `addi rd x0 imm`[^lui] |
| `nop` | No OPeration | 什么都不做[^nop] | `addi x0 x0 0` |

[^mv]: 为什么使用带立即数 `0` 的 `addi`，而不是使用带 `x0` 的 `add`（如 fig-rv32i-x0-mv 中那样）？参见 [GitHub 上的 ASM 手册](https://github.com/riscv-non-isa/riscv-asm-manual/blob/main/src/asm-manual.adoc#pseudoinstructions)。
[^lui]: 鉴于 `addi` 中 `imm` 的范围，这个描述并不完整。有关加载立即数的完整转换，请参见 [green-card](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-pseudoinstructions) 和[后面的章节](/courses/cs61c/learn/lec14#load-immediate-伪指令)。
[^nop]: 我们稍后会看到“no-op”指令如何提高硬件性能（真的）。

在汇编为机器指令时，汇编器会用其对应的真实指令替换伪指令。

## RISC-V 算术指令 II：按位运算

### 学习目标

* 编写汇编以执行按位运算。
* 理解为什么 RISC-V 只有三种位移操作：`sll`、`srl` 和 `sra`（以及它们对应的立即数版本 `slli`、`srli`、`srai`）。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 09.1 - RISC-V Decisions II: Logical Instructions》<https://www.youtube.com/embed/WQQlcC3btmM>

>

我们建议在继续之前先复习 [C 按位运算](/courses/cs61c/learn/lec06#学习成果)。

我们[之前讨论过](#汇编语言与高级语言)，在 RISC-V 中，操作决定“类型”，即寄存器内容如何被处理（见[此表](#汇编语言与高级语言)）。接下来，我们将看到这一概念如何应用于 RISC-V 的按位运算指令集。

### 按位运算

正如[之前](/courses/cs61c/learn/lec06#c-位运算)所述，**按位运算**是对 n 位操作数**逐位**执行的。

RV32I ISA 为常见的按位运算提供了指令。[^green-card] tab-bitwise 表明，大多数按位运算对应两条指令：

* **RISC-V：寄存器**。对两个寄存器操作数 `rs1` 和 `rs2` 执行按位运算，并将结果存入目标寄存器 `rd`。
* **RISC-V：立即数**。对一个寄存器操作数 `rs1` 和一个立即数 `imm` 执行按位运算，并将结果存入目标寄存器 `rd`。

[^green-card]: 在 [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card) 上查看完整的算术指令集。

在下面的 tab-rv-bitwise 中，将鼠标悬停在每个脚注上，可跳转到本页对应章节。

| 按位运算 | RISC-V：寄存器 | RISC-V：立即数 |
| :--- | :--- | :--- |
| **AND** | `and rd rs1 rs2` | `andi rd rs1 imm` |
| **OR** | `or rd rs1 rs2` | `ori rd rs1 imm` |
| **XOR** | `xor rd rs1 rs2` | `xori rd rs1 imm` |
| **NOT**[^not] | `not rd rs1`（伪指令） | |
| **左移**[^sll] | `sll rd rs1 rs2` | `slli rd rs1 imm` |
| **右移**[^srl-sra] | `srl rd rs1 rs2` <br> `sra rd rs1 rs2` | `srli rd rs1 imm` <br> `srai rd rs1 imm` |

[^not]: 参见 [`not` 伪指令](#not-伪指令)。

[^sll]: 参见[左移](#左移)。

[^srl-sra]: 参见[右移](#右移)。

#### `not` 伪指令

在 RISC-V 中，按位 NOT 是一种[伪指令](#伪指令)，对应于与立即数 `-1` 进行按位 XOR：

| 伪指令 | 名称 | 描述 | 转换 |
| :--- | :--- | :--- | :--- |
| `not rd rs1` | 按位 NOT | `R[rd] = ~(R[rs1])` | `xori rd rs1 -1` |

说明：

* 值 `R[rs1]` 的按位 NOT 定义为对寄存器 `rs1` 的全部 32 位进行按位取反。
* 回顾我们在 [XOR 性质](/courses/cs61c/learn/lec06#按位运算的性质) 中的讨论：对于单个位 `x`，表达式 `x XOR 1`（`x ^ 1`）会**取反** `x`。
* 立即数 `-1` 的 32 位补码有符号整数表示为 `0b 1111 1111 1111 1111 1111 1111 1111 1111`。

这三条说明共同解释了下面的 fig-rv32i-not。

![三个对齐的 32 位模式，分别标记为 rs1、负一和 rd，展示与全 1 立即数进行 XOR 运算如何翻转 rs1 的每一位，将末尾为 0111 的值在目标寄存器 rd 中变为末尾为 1000 的结果。](/learn/cs61c/assets/rv-intro-rv32i-not.webp)

*按位 NOT 等价于与全 1 立即数进行 XOR。*

> **注**：显示解释
>
> * 源寄存器 `rs1` 的值为 `0b 1111 1111 1111 1111 1111 1111 1111 0111`。
> * 目标寄存器 `rd` 的值为 `0b 0000 0000 0000 0000 0000 0000 0000 1000`。
> * 根据定义，该操作既是对 `-1` 的 32 位补码表示执行 NOT（按位取反），也是与其执行 XOR。

> **注意**：为什么没有 `noti` 指令？
>
> 假设存在一条 `noti` 指令，它会将立即数的各位取反并存入寄存器。这等价于一开始就直接指定取反后的立即数，因此 RISC-V 不会为这一操作“花费”一条指令。

#### 左移

与所有 RISC-V 算术指令一样，左移操作 `sll` 必须写入目标寄存器的全部 32 位。回想我们对左移操作(#sec-left-shift)的讨论：表达式 `x << n` 将 `x` 的位左移 `n` 位，并用零填充低 `n` 位。因此，`sll` 操作会用 `0` 填充这些新位。

> **注意**：为什么没有 `sla` 指令？
>
> `sll` 代表 **S**hift **L**eft **L**ogical。关于逻辑左移与算术左移为何等价，参见[此说明](/courses/cs61c/learn/lec06#c-位运算)。

#### 右移

回顾我们关于[右移操作](/courses/cs61c/learn/lec06#c-位运算)的讨论：表达式 `x >> n` 将 `x` 的位向右移动 `n` 位，并用 0 或 1 填充 `n` 个低位。在 C 中，这由 `x` 的**类型**决定。在 RISC-V 中，由**指令**决定低位填充什么。

* `srl`，即 **S**hift **R**ight **L**ogical（立即数形式为 `srli`）。进行“零扩展”，并用 `0` 填充高位。该指令实际上将寄存器 `rs1` 的内容解释为无符号整数。更多内容请参阅[前面的章节](/courses/cs61c/learn/lec06#c-位运算)。
* `sra`，即 **S**hift **R**ight **A**rithmetic（立即数形式为 `srai`）。用寄存器 `rs1` 的符号位填充高位。该指令实际上将寄存器 `rs1` 的内容解释为有符号整数。更多内容请参阅[前面的章节](/courses/cs61c/learn/lec06#c-位运算)。

### 其他 RISC-V 算术指令

通用乘法未包含在基础 RISC-V ISA 中，而是作为常见 RISC-V 扩展的一部分进行规定。请参阅 [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-extension) 上的 `mul` 指令。

通用乘法的电路比上面讨论的按位左移和右移操作要复杂得多。出于类似原因，我们不讨论除法、取模和浮点运算。[^curious]

[^curious]: 我们鼓励你阅读 RISC-V 非特权 ISA 中关于 [M Extension](https://docs.riscv.org/reference/isa/unpriv/m-st-ext.html) 和 [F extension](https://docs.riscv.org/reference/isa/unpriv/f-st-ext.html) 的内容。

### 练习

> **提示**：练习
> 执行下面的指令后，寄存器 `x12` 中是什么？
>

```bash
li    x10 0x34FF
slli  x12 x10 0x10
srli  x12 x12 0x08
and   x12 x12 x10
```

>
> * **A.** `0x0`
> * **B.** `0x3400`
> * **C.** `0x4F0`
> * **D.** `0xFF00`
> * **E.** `0x34FF`
> * **F.** 其他
>

> **注**：显示答案
>
> **B.** `0x3400`。
>
> 这些指令是我们在讨论 C 位运算时给出的 [C 练习示例](/courses/cs61c/learn/lec06#c-位运算) 的 RISC-V 翻译。建议先复习该示例。
>
> 逐行解释：
>
> 1. 将值 `0x000034FF` 写入寄存器 `x10`。
>
> 2. `R[x10] << 0x10` 是 `0x34FF0000`。将此值写入寄存器 `x12`。
>
> 3. `R[x12] >> 0x8` 是 `0x0034FF00`，因为 `R[x12]` 的符号位最初是 `0`。
>
> 4. `R[x12] & R[x10]` 是 `0x000034FF & 0x0034FF00` 是 `0x00003400`。参见 [C 练习示例](/courses/cs61c/learn/lec06#c-位运算) 中的 fig-bit-shift。
>

## 总结

### 结论$\dots$

#### RISC-V 指令

RISC-V 是一种汇编语言，由简单指令组成，每条指令执行单一任务，例如两个数相加或将数据存储到内存。下面是 RISCV 代码与其等价 C 代码的对比：

```
//x in s0, &y in s1

addi s0, x0, 5  // int x = 5;
sw s0, 0(s1)    // y[0] = x;
mul t0, s0, s0
sw t0, 4(s1)    // y[1] = x * x;
```

供你参考，下面的表格展示了一些基本的算术/按位指令，这些指令也可以在 [61C 参考卡](https://cs61c.org/sp26/pdfs/resources/reference-card.pdf) 上找到。

以下是表格中将使用的缩写：

* `rs1`：参数寄存器 1
* `rs2`：参数寄存器 2
* `rd`：目标寄存器
* `imm`：立即数值（整数字面量常量）
* `R[register]`：寄存器中包含的值
* `inst`：表中的一条指令

[图表见：转载自 RISC-V 算术部分的 RV32I 基本算术 R 型和 I 型指令表，包括 add、sub 及立即数变体。](#add-与-sub-指令)

*基本算术指令（转载自[本节](#学习目标-2)的 tab-add-sub）。*

[图表见：转载自按位部分的 RV32I 按位逻辑和移位指令表，包含寄存器形式和立即数形式。](#按位运算)

*基本按位指令（转载自[本节](#学习目标-3)的 tab-rv-bitwise）。*

RISC-V 的“立即数”是任意数值常量。例如，`addi t0, t0, 20`、`sw a4, -8(sp)` 和 `lw a1, 0x44(t2)` 的立即数分别是 `20`、`-8` 和 `0x44`。注意，任何给定指令中立即数的大小（位数）都是有限制的（取决于指令类型，稍后会详细说明！）。你可能还会看到某些指令末尾有一个“i”，例如 `addi`、`slli` 等。这意味着 `rs2` 变成了“立即数”或整数，而不是寄存器。在使用偏移量的指令中也有立即数，例如 `sw` 和 `lw`。在编写 RISC-V 代码时，务必使用 [61C 参考卡](https://cs61c.org/sp26/pdfs/resources/reference-card.pdf) 查看每条指令的详细信息（参考卡是你的朋友）！

### 教材阅读

P&H 2.1-2.3

### 补充参考资料

请参阅我们的 [RISC-V 绿卡页面](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card) 上的 RISC-V 手册链接。

### 练习

检验一下你的知识！

#### 概念复习

**官方练习（先自己想一想，再展开解答对照）**

1. **判断题**：在 C 中（通常）类型与声明相关联，但在 RISC-V 中类型与指令（运算符）相关联。

<details>
<summary>官方解答</summary>


正确。参见 tab-hll-vs-assembly。


</details>

**官方练习（先自己想一想，再展开解答对照）**

2. **判断题**：由于只有 32 个寄存器，我们无法为包含 > 32 个变量的 C 表达式编写 RISC-V。

<details>
<summary>官方解答</summary>


错误。我们已经见过[几个示例](#risc-算术示例)，关于如何将更长的等式拆分成更小的等式。

</details>

**官方练习（先自己想一想，再展开解答对照）**

3. **判断题**：如果 `p`（存储在 `x9` 中）是指向由 `int` 组成的数组的指针，那么 `p++;` 将被翻译为 `addi x9,x9, 1`。

<details>
<summary>官方解答</summary>


错误。不要忘记在 RV32I 上 `int` 是 `4` 字节宽，因此指令应为 `addi x9, x9, 4`。

</details>