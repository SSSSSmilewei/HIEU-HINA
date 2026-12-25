> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 引言

### 学习目标

* 识别执行一条 RISC-V 指令的五个步骤。
* 解释处理器数据通路描述了处理器各状态元素之间的数据流动。
* 解释处理器控制描述了确保数据通路操作正确执行指令所需的信号。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 18.1 - Single-Cycle CPU Datapath I: RISC-V Processor Design》<https://www.youtube.com/embed/YAMqWaTZy8k>

>

在本章中，我们将设计一个 RISC-V 处理器，并将 CS 61C 故事中的软件和硬件部分连接起来。在[下图](#学习目标)中，本章设计的是能够实际执行 RISC-V 代码的硬件。

![分层抽象示意图：编译器、汇编器，然后是位于 ISA 线之上的机器码，下方是硬件架构和逻辑电路。右侧展示了从 C 和 RISC-V 汇编到二进制的对应示例、一个处理器框图，以及 NAND 门逻辑。](/learn/cs61c/assets/great-ideas-1-abstraction.webp)

*伟大思想 #1：抽象。*

RISC-V 处理器硬件有**许多**这样的变体；本章我们将讨论其中一种处理器，不久还会讨论第二种。市场上还有许多其他 RISC-V 芯片设计[^sifive]。归根结底，_所有 RISC-V 处理器都必须正确执行 RISC-V 指令_。让我们看看这是如何做到的！

[^sifive]：参见 [SiFive](https://www.sifive.com/boards/hifive-premier-p550) 了解一些额外的示例。

> **提示**：硬件描述本质上是并行的
>
> 在我们继续之前，请记住本课程强调并行。即使在硬件层面，所有逻辑门也是并行工作的，而所有状态元件都同步到同一个时钟。这意味着这些功能单元全都在并行运行！

![现代机器结构栈，突出并行性：软件层位于 ISA 之上，硬件组织位于其下，并包含显式的多核、向量和加速器式并行组件。](/learn/cs61c/assets/great-ideas-new-school-machine-structures.webp)

*“新派”机器结构在软件和硬件两方面都利用了并行性。*

如果我们在单个时钟周期内执行一条指令，组合逻辑块可能会在从状态元件获得正确值之前一直处理垃圾数据，并且我们通常需要等到时钟周期结束，才能保证下一条指令的值稳定。在下一章中，我们将讨论流水线，它让我们能够并行执行多条指令。

### 数据通路 vs. 控制

要构建一个处理器，请回顾下面基本的计算机布局（来自[上一章](/courses/cs61c/learn/lec09#学习成果)）。图中左侧的处理器是计算机中完成所有工作的活跃部分。它访问内存以读/写数据，执行指令，并决定接下来执行哪条指令。

> 此处官方笔记嵌入了另一节的内容（#fig-von-neumann），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/datapath/>

处理器内部有两个主要组成部分：

* **数据通路**（“肌肉”）：处理器中负责包含执行处理器所需操作的必要硬件的部分。RISC-V 数据通路描述了 RISC-V 处理器核心元件之间的数据流动。
* **控制**（“大脑”）：处理器中（同样由硬件实现）告诉数据通路需要做什么的部分。控制描述了确保数据通路各元件正确执行 RISC-V 指令所需的信号。

> **注意**：数据通路 vs. 控制
>
> 控制与数据通路是共同构成 CPU 的两种_抽象_。在底层，二者都由组合逻辑和状态元件设计而成。

一个类比来自[国际空间站](https://en.wikipedia.org/wiki/International_Space_Station)（ISS）的运行。空间站就像数据通路，拥有在太空中执行操作所需的全部硬件。任务控制中心位于地球，根据来自空间站的一些数据，向 ISS 发送指示。空间站和任务控制中心都有计算机（例如组合逻辑）和状态，二者都是确保国际空间站作为一个系统正确运行所必需的。

![国际空间站的照片，用作类比：处理器数据通路是执行操作的硬件。](/learn/cs61c/assets/datapath-space-iss.webp)

*RISC-V 数据通路就像一座空间站。*

![任务控制中心操作员的照片，用作类比：控制逻辑指导数据通路的动作。](/learn/cs61c/assets/datapath-space-mission-control.webp)

*RISC-V 控制逻辑就像任务控制中心。*

### 单周期处理器

CPU 是一个复杂的数字逻辑系统，它使用组合逻辑更新状态。它有两类元件（在[下一节](#学习成果)中讨论）：

* 包含状态的[状态元件](#学习成果)，例如寄存器、内存等。
* 对数据值进行操作的组合逻辑块，例如 [ALU](/courses/cs61c/learn/lec19#学习目标-1)、[多路选择器](/courses/cs61c/learn/lec19#学习成果)、组合逻辑等。

本章的目标是设计一个**单周期处理器**，它**每个周期执行一条指令**，从取指令一直到为下一条指令更新 PC。

* 在每个时钟周期中，状态元件的当前输出_驱动_组合逻辑的输入，而组合逻辑的输出在下一个上升时钟沿之前稳定在状态元件的输入端。
* 然后，在**上升时钟沿**，所有状态元件都用组合逻辑的输出_更新_，执行进入下一个时钟周期。

#### 处理器作为状态机？

理论上，为了设计我们的 CPU，我们可以实现类似 fig-monolithic-datapath 的东西。我们可以构造一个“有限”状态机，把每条指令视为一个单独的状态，然后指定用于转换到其他所有可能指令的组合逻辑。

![一个稻草人式的单体 CPU 数据通路，被画成一个笨重的逻辑块并连接到状态元件，用以说明为何按指令复制硬件不切实际。](/learn/cs61c/assets/datapath-monolithic-datapath.webp)

*一种用于实现我们数据通路的稻草人式、笨重的方法。我们将在[下一节](#学习成果)中讨论图中列出的状态元件。*

> **注意**：问题：单个“单体式”块会笨重且低效
>
> 虽然理论上我们可以为每条指令构建一个单独的组合逻辑“气泡”，并使用多路选择器在它们之间进行选择，但这并不实际，因为许多指令共享同一条数据通路。

### RISC-V 指令的 5 个步骤

我们将不再采用上面复杂的 FSM 方法，而是把该过程拆分为**五个步骤**，然后连接这些步骤以构建整个处理器电路。对于每条指令，我们将确定是否需要将额外的逻辑并入每个阶段。

这种方法的好处有两方面：

1. 更小的步骤更容易设计
1. 模块化意味着我们可以优化一个步骤而不影响其他步骤。

> **注**：RISC-V 指令的五个步骤
>
> 1. **取指令（`IF`）**：从[内存](#imem指令存储器)中取出指令，并递增[程序计数器](#程序计数器)。
> 1. **指令译码（`ID`）**：根据指令的各个位确定操作，并从[寄存器堆](#寄存器堆regfile)中读取寄存器。
> 1. **执行（`EX`）**：使用[算术逻辑单元（ALU）](/courses/cs61c/learn/lec19#学习目标-1)执行该操作。
> 1. **访存（`MEM`）**：从[内存](#dmem数据内存)加载数据，或将数据[^mem-phase]存储到内存。
> 1. **写回（`WB`）**：写回[^wb-phase]到[寄存器堆](#寄存器堆regfile)。

在单周期数据通路中，一条 RV32I 指令的所有阶段都将在同一个周期内执行[^mem-phase][^wb-phase]：指令取指（Instruction Fetch，`IF`）在时钟的第一个上升沿开始，而写回（Write Back，`WB`）在下一个上升沿完成[^wb-phase]最终结果。

> **注意**：并非每条指令都需要所有步骤！
>
> 例如，我们的 [R 型指令](#学习成果-1) 不需要访问内存，而 [存储指令](/courses/cs61c/learn/lec21#学习成果) 不需要写回寄存器堆。尽管如此，在不同的 RISC-V 指令格式之间，无论具体是哪条指令，这些操作大体相同。摘自 P&H 4.1：
>
> > RISC-V 指令集的简洁性和规整性通过使许多指令类的执行方式相似，简化了实现。

[^mem-phase]: 更准确地说，在 `MEM` 期间，我们通过确保 `DMEM` 的输入在时钟下一个上升沿之前保持稳定，来准备好要存回 `DMEM` 的数据。然后，在上升沿时，`MEM` 将正确的值存储到内存。更多内容见：[DMEM](#dmem数据内存)

[^wb-phase]: 对于我们的单周期数据通路，更准确地说，在 `WB` 期间，我们通过确保寄存器 `rd` 的输入 D 在时钟下一个上升沿之前的建立时间保持稳定，来设置要写回寄存器堆的值。然后，在上升沿时，寄存器 `rd` 接收该值，随后经过 clk-to-q 延迟，在其输出 Q 上得到正确的值。更多内容见：[RegFile](#寄存器堆regfile)

在下一节中，我们将介绍 RISC-V **数据通路** 的关键要素。现在，我们先给出 fig-five-step-single-cycle-datapath，并让你猜猜每个硬件模块的含义。

![单周期数据通路概览，标注了 IF、ID、EX、MEM 和 WB，展示了一个指令周期内的状态元件、ALU 和多路选择器路径。](/learn/cs61c/assets/datapath-five-step-single-cycle-datapath.webp)

*单周期数据通路的五个步骤。有关每个硬件模块的说明，请参见[本节](#学习成果)。*

下面我们用 fig-five-step-single-cycle-control 来强调数据通路与控制之间的抽象层。控制逻辑根据指令选择“需要的”数据通路线路。控制逻辑指定是否需要将数据写入内存或寄存器、执行哪种算术或逻辑运算、MUX 的选择信号等。

![标注了控制影响的同一五步数据通路，突出显示控制信号如何为每条指令选择活动的数据路径。](/learn/cs61c/assets/datapath-five-step-single-cycle-control.webp)

*当数据通路计算值时，控制逻辑选择执行指令所需的值。*

摘自 P&H 第 4.7 节：

> **引文**
> 指令和数据在执行完成的过程中通常从左向右经过五个[步骤]。
>
> 然而，这种指令从左到右的流动有两个例外：
>
> * 写回[步骤]，它把结果放回数据通路中部的寄存器堆
> * 选择 PC 的下一个值，在递增后的 PC 和分支地址之间进行选择……
>
> 从右向左流动的数据不影响当前指令；这些反向数据移动只影响流水线中后续的指令。

> **注意**：5 个 Phase？5 个 Stage？
>
> 目前，对于我们当前的单周期数据通路方法，我们将使用术语 **phase** 来指代在单个时钟周期内执行一条指令的五个步骤中的每一步。
>
> 你会看到文献中提到“5-stage RISC-V pipeline”。在本课程中，我们保留术语 **stage** 来指代**流水线架构**中的一个步骤，其中一条指令最多需要五个时钟周期来执行，每个步骤一个周期。我们稍后讨论这一点。
>

最后，我们指出这种单周期方法并不实用，因为时钟周期必须拉长以容纳需要全部五个步骤的最慢指令。在设计单周期数据通路之后，我们将研究利用**流水线**的更快的实现。

## 数据通路中的状态元素

### 学习成果

* 描述单周期 RISC-V 数据通路上的主要状态元件。
* 识别在 RISC-V 数据通路上同步状态元件何时写入数据。
* 比较并对比 RISC-V 状态元件的读行为和写行为。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 18.2 - Single-Cycle CPU Datapath I: Building a RISC-V Processor》<https://www.youtube.com/embed/8Dv725H2-Os>

>

正如上一节所述，CPU 有两类元件，这反映了许多数字逻辑系统的设计。

* 包含状态的[状态元件](#学习成果)：寄存器和内存
* 对数据值进行操作的组合逻辑块：[ALU](/courses/cs61c/learn/lec19#学习目标-1)、其他组合逻辑等。

在本节中，我们讨论 RISC-V 处理器所需的**状态元件**。在构建完整数据通路的过程中，我们将讨论并介绍组合逻辑块。

#### 程序计数器

程序计数器（PC）是 fig-element-pc 中的 32 位寄存器，保存**当前指令**的值，即在当前时钟周期要执行的指令。

![程序计数器模块：一个 N 位寄存器，带有数据输入、写使能、时钟输入和 N 位数据输出。](/learn/cs61c/assets/datapath-element-pc.webp)

*程序计数器（Program Counter，PC）是 CPU 中的单个 32 位寄存器。*

> **注**：PC 信号
>
> **输入**：
>
> * _数据_：N 位数据输入总线
> * _控制_：写使能位。1：有效/高电平，0：无效/低电平。
> * 时钟信号。
>
> **输出**：
>
> * _数据_：N 位数据输出总线

**行为**：

* _读_：在所有其他时间，Data Out 不会改变；它将输出其当前值。
* _写_：**上升沿触发**。在时钟上升沿，如果 Write Enable 为 1，则将 Data Out 设置为 Data In（clk-to-q 延迟）。

#### 寄存器堆（Regfile）

**寄存器堆**（或 RegFile）有 32 个寄存器：寄存器编号 `x0` 到 `x31`。

![寄存器堆模块接收 32-bit wdata、5-bit rd、5-bit rs1 寄存器值和 5-bit rs2 寄存器值输入。该寄存器堆模块输出两个 32-bit rdata1 和 rdata2 输出值，并由 RegWEn 和 clk 信号控制。](/learn/cs61c/assets/datapath-element-regfile.webp)

*RegFile 在符号上写作 RegFile，由寄存器 `x0` 到 `x31` 组成。*

| 名称 | 方向 | 位宽 | 描述 |
| :-- | :-- | :-- | :-- |
| `rs1` (`ReadIndex1`) | 输入 | 5 | 决定将哪个寄存器的值发送到 `rdata1` (`ReadData1`) 输出 |
| `rs2` (`ReadIndex2`) | 输入 | 5 | 决定将哪个寄存器的值发送到 `rdata2` (`ReadData2`) 输出 |
| `rd` (`WriteIndex`) | 输入 | 5 | 在时钟下一个上升沿要写入的寄存器（如果 `RegWEn` 为 1） |
| `wdata` (`WriteData`) | 输入 | 32 | 在时钟下一个上升沿要写入 `rd` 的数据（如果 `RegWEn` 为 1） |
| `RegWEn` | 输入 | 1 | 决定是否在时钟下一个上升沿向寄存器堆写入数据 |
| `clk` | 输入 | 1 | 时钟输入 |
| `rdata1` (`ReadData1`) | 输出 | 32 | 由 `rs1` (`ReadIndex1`) 标识的寄存器的值 |
| `rdata2` (`ReadData2`) | 输出 | 32 | 由 `rs2`(`ReadIndex2`) 标识的寄存器的值 |

**行为**：

* 寄存器通过其 5 位寄存器编号访问：
  * `R[rs1]`：`rs1` 选择要放到 `rdata1` 总线输出上的寄存器。
  * `R[rs2]`：`rs2` 选择要放到 `rdata2` 总线输出上的寄存器。
  * `R[rd]`：当 `RegWEn` 置为 1 时，`rd` 选择要通过 `wdata` 写入的寄存器。
* _读_：只要 `rs1` 和 `rs2` 有效，那么在访问时间之后 `rdata1` 和 `rdata2` 就有效，_无论 `RegWEn` 被置为何值_。
* _写_：**上升沿触发写入**。在时钟上升沿，如果 `RegWEn` 置为 1，则将 `wdata` 写入 `R[rd]`。

> **注**：时钟信号只在写操作时起作用！
>
> 对于_读_操作，RegFile 的行为类似于**组合逻辑块**。换句话说，读操作_不_与时钟上升沿同步，而是持续发生，根据输入更新数据输出（经过一定的访问时间延迟后）。这是一个必要假设，以确保我们的单周期数据通路在一个周期内执行一条指令的所有阶段。

#### DMEM：数据内存

在本课程中，内存是“魔法”。假设有一个 32 位按字节寻址的内存空间，并且内存访问以 32 位字进行。我们会在课程项目中更详细地讨论。

对于我们的单周期数据通路，我们必须**两次**访问内存：一次在 `IF`（Instruction Fetch，取指令）期间从内存读取指令，另一次在 `MEM`（Memory Access，访存）期间，如果我们从内存加载数据或向内存存储数据。因此我们需要两个内存块：分别用于指令内存和数据内存的 IMEM 和 DMEM。[^imem-dmem-cache]

[^imem-dmem-cache]: 在底层，IMEM 和 DMEM 是 L1 缓存的占位符：`L1i`、`L1d`。参见[后面的章节](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-multi-level-caches)。

数据内存块 DMEM 具有边沿触发的写操作，就像 RegFile 一样。

![具有 32-bit 地址和 32-bit 写数据输入、MemRW 和 clk 控制信号以及 32-bit rdata 输出的数据内存块。](/learn/cs61c/assets/datapath-element-dmem.webp)

*数据内存块 DMEM。读操作的行为类似于组合逻辑，而写操作发生在时钟上升沿。*

| 名称 | 方向 | 位宽 | 描述 |
| :-- | :-- | :-- | :-- |
| `addr`  | 输入 | 32 | 要从其读取或向其写入的内存地址 |
| `wdata` | 输入 | 32 | 要写入内存的数据 |
| `MemRW` | 输入 | 1 | 决定是否在下一个时钟上升沿将数据写入内存 |
| `clk` | 输入 | 1 | 时钟输入 |
| `rdata`（`MemReadData`） | 输出 | 32 | 来自内存中 `addr`（`MemAddress`）处的数据 |

**行为**：DMEM 的读/写行为与 Regfile 类似，不过现在我们提供的是内存地址作为输入，而不是寄存器编号。

* 读：地址 `addr` 选择要放到 `rdata` 总线上的字。如果 `MemRW` 为 0 且 `addr` 有效，那么在访问时间之后 `rdata` 有效。
* 写：**上升沿触发的写**。在时钟上升沿，如果 `MemRW` 被置为 1，则将 `wdata` 写入地址 `addr`。

> **注意**：部分加载和存储
>
> 我们在项目中实现了一个更复杂的 DMEM 块；参见[部分加载和存储章节](/courses/cs61c/learn/lec21#部分加载与存储课程项目细节)。

#### IMEM：指令存储器

指令存储器模块 IMEM 是一个**只读存储器**，用于取指令。[^imem-foot]

[^imem-foot]: 在加载程序时我们需要写入指令存储器，为简单起见我们忽略这一点。

![具有 32 位地址输入和 32 位指令输出、建模为只读组合取指逻辑的指令存储器模块。右侧为 IMEM 模块信号。](/learn/cs61c/assets/datapath-element-imem.webp)

*在我们的 CPU 中，指令存储器模块 IMEM 是只读的，并且表现得像组合逻辑。*

| 名称 | 方向 | 位宽 | 描述 |
| :-- | :-- | :-- | :-- |
| `addr`（N/A） | 输入 | 32 | 要从内存中读取的地址 |
| `inst`（`Instruction`） | 输出 | 32 | 内存地址 `addr`（`ProgramCounter`）处的指令 |

**行为**：

* 读取：地址 `addr` 选择要放到 `inst` 总线上的字。如果 `addr` 有效，则 `inst` 在访问时间后有效。

> **注意**：IMEM 不接时钟！
>
> 在我们的 CPU 中，我们假设 IMEM 是只读状态元件，并且**不接时钟**。因此它_始终_表现得像组合逻辑块。
>

## R 型数据通路、ALU

### 学习成果

* 实现一个支持 R 型指令的数据通路。
* 比较支持 `add` 和 `sub` 指令所需的数据通路元件和逻辑。
* 思考支持 RV32I 指令的 ALU 元件的高层设计。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 18.3 - Single-Cycle CPU Datapath I: R-Type Add Datapath》<https://www.youtube.com/embed/f1cZGi4mZqo>

>
> 到 7:40 为止。7:40 之后的 add 时序将在[后续章节](/courses/cs61c/learn/lec22#学习成果) 中讨论。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 18.4 - Single-Cycle CPU Datapath I: Sub Datapath》<https://www.youtube.com/embed/fVjZzX46SU4>

>

### 构建一个能够`add`s的处理器

首先，让我们构建所能构建的最简单处理器：一个只能处理一条指令的处理器：`add`。程序将只是一系列`add`：

```bash
add x18 x18 x10
add x18 x18 x18
add ...
```

> **提示**：复习 `add` 指令
>
> * [`add` 指令](/courses/cs61c/learn/lec09#学习目标-2)
> * [R-Type 指令格式](/courses/cs61c/learn/lec13#学习成果-1)
> * [程序计数器](/courses/cs61c/learn/lec11#学习目标)

为了在我们的数据通路中支持 `add`，我们考虑该指令的操作所改变的两个状态元件：

* RegFile：我们**读取**两个寄存器 `rs1` 和 `rs2`，并**写入**一个寄存器 `rd`。要写入的值是两个读取寄存器值的**和**，`R[rs1] + R[rs2]`。
* PC：我们从 PC 寄存器**读取**并向 PC 寄存器**写入**。要写入的值是 `PC + 4`。

其他状态元件：

* IMEM：处理器必须在 `IF`（取指令）阶段从只读 IMEM 中**读取** RV32I 指令。
* DMEM：处理器不会通过 load 或 store 额外访问内存。`add` 指令不参与[五步流程](#risc-v-指令的-5-个步骤)的 `MEM` 阶段。

> **注意**：目标：迭代构建处理器
> 在本讲义中，我们将迭代构建处理器，这意味着随着处理器支持更多指令，我们会引入重要的组合逻辑块。因此，一些动画不会包含完整的数据通路。涉及完整数据通路的练习，请参见本章末尾。

![仅执行 add 的数据通路变体，其中 IMEM、PC、RegFile 和 ALU 处于活动状态，而 DMEM 断开且未使用。](/learn/cs61c/assets/datapath-add-no-dmem.webp)

*目前，我们断开 DMEM，因为它在 `add` 中未使用（fig-add-no-dmem）。当我们讨论[加载和存储](/courses/cs61c/learn/lec21#学习成果)时，会将其重新加入。*

### 追踪 `add` 数据通路

基于上述分析，我们现在可以在处理器的关键元件之间连接导线。

<!-- ::::{figure}
:label: anim-datapath-add
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-add.pptx
:width: 100%
:title: "Slides tracing through the `add` Datapath."
:::
The `add` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 官方讲座视频（YouTube）：《追踪 `add` 数据通路的幻灯片。》<https://docs.google.com/presentation/d/e/2PACX-1vTjoG1_5TXfFBOQnHyRBwkrcRobHXJH4WCXyt57uABZuIpE3eBShew6e1ma0qVJ3A/pubembed?start=false&loop=false>

*`add` 数据通路。使用菜单栏逐步追踪动画，或访问[原始 Google 幻灯片](https://docs.google.com/presentation/d/1Md-1g2Cme3ScuGS4jPW23wFhUi8ysedu/edit?usp=sharing)。*

1. **取指**：
    * 在时钟上升沿，`pc` 导线更新为本周期要执行的指令。它馈入 IMEM，经过一段延迟后，IMEM 更新 `inst` 输出信号。
    * 将 PC 递增到下一条指令。`pc` 导线也馈入一个小加法器，该加法器加上 `4`。这个小加法器的输出连接到 `PC` 寄存器的输入，已设置好并准备在下一个时钟上升沿更新。

1. **译码**：我们只有一条指令，因此译码只是译出特定比特以识别寄存器。我们使用绿色卡片和我们的 [R-Type 格式](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types)，在 `inst` 信号上引入一个拆分器，以如下方式“索引”到 RegFile：
    * 将 `inst[7:11]`（第 7 位到第 11 位，含）连接到 RegFile 的 `rd` 输入。
    * 将 `inst[15:19]` 连接到 RegFile 的 `rs1` 输入。
    * 将 `inst[20:24]` 连接到 RegFile 的 `rs2` 输入。

    经过一段延迟后，RegFile 将 `rdata1` 和 `rdata2` 信号更新为 `R[rs1]` 和 `R[rs2]` 的值，其中 `rs1` 和 `rs2` 由指令 `inst` 确定。

1. **执行**：我们的 ALU（见[下文](#算术逻辑单元alu)）应执行 *加法* 操作。目前，我们只需将此块标记为加法器。将两个 RegFile 输出信号馈入“ALU”的 `A` 和 `B` 输入（在 anim-datapath-add 中标记为 Add 块）。经过一段延迟后，该块的输出信号更新为两个输入值的 *和*。

1. **访存**：（我们不访问内存，因此跳过此步。）

1. **写回**：将 ALU 的输出信号连接到 RegFile 的 `wdata` 输入信号。将 RegFile 控制信号 `RegWEn` 设置为 `1`，以指示应在下一个时钟上升沿将 `wdata` 写入 `R[rd]`。

    在下一个时钟上升沿前后，`wdata`、`RegWEn` 和 `rd` 应在 RegFile 的建立时间和保持时间内保持稳定。

### 构建一个支持 `add` 和 `sub` 的处理器

接下来，我们通过支持两条指令来改进处理器：`add` 和 `sub`。示例程序：

```bash
add x18 x18 x10
sub x18 x18 x18
sub ...
add ...
```

让我们再次考虑该指令的操作所改变的状态元素：

* RegFile：我们仍然**读取**两个寄存器 `rs1` 和 `rs2`，并写入一个寄存器 `rd`。但现在要写入的值是两个被读取寄存器值的**差**，`R[rs1] - R[rs2]`。
* PC：我们**读取** PC 寄存器并向其**写入**。要写入的值是 `pc + 4`。

`sub` 与 `add` 几乎相同，只是现在 ALU 执行减法。我们通过假定控制逻辑“块”具有更高复杂度（fig-sub-datapath）来实现对 `add` 和 `sub` 两者的支持。

![用于 add 和 sub 的数据通路，其中控制逻辑对指令位进行译码并驱动 ALUSel，而寄存器与 PC 路径保持不变。](/learn/cs61c/assets/datapath-sub-datapath.webp)

*为实现 `sub` 和 `add`，我们更新控制逻辑。*

> **注**：显示解释
>
> * 控制逻辑将指令 `inst` 的全部 32 位作为输入。
> * 输出 `RegWEn` 信号，连接到 RegFile。将其设为 `1`，以确保我们将 `wdata` 写入 `R[rd]`。
> * 输出 `ALUSel` 控制信号，连接到 ALU，用于选择 ALU 要输出的操作。根据指令输出 "add" 或 "sub" 信号。

我们如何确定 `add` 还是 `sub`？回想我们关于 [R-Type 的设计决策](/courses/cs61c/learn/lec13#r-型的设计决策) 的讨论：`add` 和 `sub` 具有相同的 `opcode` 和 `funct3` 字段，但 `funct7` 字段不同。重要的是，对于 `sub`，`inst[30]` 位是 `1`；对于 `add`，则是 `0`。

### 构建 R-Type 处理器

我们可以扩展上述推理，构建一个实现所有 [R-Type 指令](/courses/cs61c/learn/lec13#r-型的设计决策) 的处理器：

* 构建一个 ALU，支持对操作数 `R[rs1]` 和 `R[rs2]` 执行所有 R-Type 算术和逻辑运算。
* 构建一个控制逻辑块，使用指令位 `inst` 来选择适当的 ALU 操作，并相应地设置 `ALUSel`。

### 算术逻辑单元（ALU）

我们鼓励你在阅读更多示例数据通路轨迹后再回顾本节。

在[上一章](/courses/cs61c/learn/lec19#学习目标-1)中，我们实现了一个基本的四运算 ALU。如 fig-element-alu 和 tab-alu-signals 所示，RISC-V ALU 采用相同的输入和输出，但控制信号 `ALUSel` 要宽得多，以适应完整 RISC-V 数据通路所需的功能。

![ALU 模块符号，输入为 A、B 和 ALUSel，输出为 ALUResult，表示跨指令类型使用的算术和逻辑运算。](/learn/cs61c/assets/datapath-element-alu.webp)

*ALU 模块。*

| 名称 | 方向 | 位宽 | 描述 |
| :-- | :-- | :-- | :-- |
| `A` | 输入 | 32  | 用于 ALU 运算中输入 A 的数据 |
| `B` | 输入 | 32  | 用于 ALU 运算中输入 B 的数据 |
| `ALUSel` | 输入 | 4 | 选择 ALU 应执行的操作（见 tab-alu-operations） |
| `ALUResult` | 输出 | 32 | ALU 运算的结果 |

在完整的 RISC-V 实现中，我们的 ALU（fig-element-alu）必须为许多信号执行算术运算：

* 针对 R-Type 指令的寄存器-寄存器算术和逻辑运算
* 针对 [I-Type](#学习目标-1) 指令的寄存器-立即数算术和逻辑运算
* 针对 [加载和存储](/courses/cs61c/learn/lec21#学习成果) 的基址 + 立即数地址计算
* PC 相对地址计算（参见 [分支](/courses/cs61c/learn/lec21#学习成果-1) 和 [跳转](/courses/cs61c/learn/lec21#学习成果-2) 的数据通路）
* 高位立即数计算（参见 [U-Type](/courses/cs61c/learn/lec21#学习目标) 的数据通路）

#### 课程项目详情

下面，我们详细说明必须为**课程项目**的数据通路实现的 ALU 操作。

> **注意**：课程项目 vs. RISC-V ISA
>
> 请注意，像 ALU 这样的功能单元的实现**有意未在 ISA 中规定**。一般来说，你不能/不应期望所有 RISC-V 架构都遵循 tab-alu-signals 中的任何规范，包括但不限于：
>
> * 指定的 `ALUSel` 值（例如，add 具有 `ALUSel=0`）
> * 对通用乘法的支持（不在基础 RV32I ISA 中）
> * `bsel`，这是我们的数据通路支持 [U-Type](/courses/cs61c/learn/lec21#学习目标) 所需要的。

| `ALUSel` 值 <br/>（用于 Project） | 操作 | ALU 功能 |
| :-- | :-- | :-- |
| 0  |  add   | `ALUResult = A + B` |
| 1  | sll    | `ALUResult = A << B[4:0]`|
| 2  | slt    | `ALUResult = (A < B (signed)) ? 1 : 0` |
| 3  | 未使用 | - |
| 4  | xor    | `ALUResult = A ^ B` |
| 5  | srl    | `ALUResult = (unsigned) A >> B[4:0]` |
| 6  | or     | `ALUResult = A \| B` |
| 7  | and    | `ALUResult = A & B` |
| 8  | mul    | `ALUResult = (signed) (A * B)[31:0]` |
| 9  | mulh   | `ALUResult = (signed) (A * B)[63:32]` |
| 10 | 未使用 | - |
| 11 | mulhu  | `ALUResult = (A * B)[63:32]` |
| 12 | sub    | `ALUResult = A - B` |
| 13 | sra    | `ALUResult = (signed) A >> B[4:0]` |
| 14 | 未使用 | - |
| 15 | bsel   | `ALUResult = B` |

观察/提醒：

* 执行移位时，只需要 `B` 的低 5 位，因为只支持最多 32 的移位量。
* 比较器组件可能有助于实现涉及比较输入的指令。参见本章后面的[分支实现](/courses/cs61c/learn/lec21#学习成果-1)。
* 多路选择器（MUX）在决定输出哪个操作结果时可能有用（回想我们的[基本 4 操作 ALU](/courses/cs61c/learn/lec19#学习目标-1)）。考虑先为 **所有** 操作处理输入，然后输出你选择的那一个。
* 参见下面的通用乘法说明。

#### 通用乘法

实现 `mul`、`mulh` 和 `mulhu` 指令的 ALU 可以支持 [RISC-V “M” 扩展](https://docs.riscv.org/reference/isa/unpriv/m-st-ext.html) 的部分内容。

| 指令 | 名称 | 描述 | 类型 | 操作码 | Funct3 | Funct7 |
| :--- | :--- | :--- | :---: | :------ | :--- | :--- |
| `mul rd rs1 rs2` | 乘法 | `R[rd] = (R[rs1] * R[rs2])[31:0]` | R | `011 0011` | `000` | `000 0001` |
| `mulh rd rs1 rs2` | 乘法高位 | `R[rd] = (R[rs1] * R[rs2])[63:32]`（有符号） | R | `011 0011` | `001` | `000 0001` |
| `mulhu rd rs1 rs2` | 乘法高位（无符号） |  `R[rd] = (R[rs1] * R[rs2])[63:32]`（无符号）  | R | `011 0011` | `011` | `000 0001` |

两个 32 位数相乘的结果最多可包含 64 位信息，但我们受限于 32 位数据线，因此使用 `mulh` 和 `mulhu` 来获取乘积的高 32 位。`Multiplier` 组件有一个 `Carry Out` 输出（描述为“乘积的高位”），这可能对某些乘法操作特别有用。

## 支持立即数

### 学习目标

* 实现一个数据通路，通过复用 ALU 并添加立即数生成器模块，支持 R-Type 和 I-Type 算术/逻辑指令。
* 解释为什么 ALU 的 `B` 输入端需要一个 MUX。
* 设计一个立即数生成器模块，从 32 位指令中输出 32 位立即数值。
* 扩展立即数生成器模块，根据指令格式支持多种立即数格式：I-、S-、B-、J- 和 U-Type。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 18.5 - Single-Cycle CPU Datapath I: Datapath with Immediates》<https://www.youtube.com/embed/vtZ6UAboFRk>

>

### 构建 R-Type + `addi` 处理器

让我们扩展 R-Type 数据通路，以支持 I-Type 算术和逻辑指令，先从 `addi` 开始。为了支持 `addi`：

* RegFile：我们**读取** _一个_ 寄存器 `rs1`，并写入一个寄存器 `rd`。要写入的值是 `R[rs1] + imm`，即所读取寄存器值与一个立即数的**和**。
* PC：我们从 PC **读取**，并向 PC **写入**。要写入的值是 `pc + 4`。

`addi` 指令更新与 R-Type 指令相同的两个状态。但我们现在需要构建一个立即数 `imm`！

为此，我们**复用** R-Type 数据通路中已经存在的内容，然后考虑需要添加哪些额外模块。在 fig-addi-cloud 中，我们注意到：

* 我们可以保持数据通路的 `PC = PC + 4` 部分不变。
* 我们可以复用数据通路中 RegFile 部分的大部分读取/写入逻辑。我们仍然希望读取 `R[rs1]` 并写入 `R[rd]`。
* 我们想要将两个 32-bit 值相加，因此我们可能应该复用 `ALU` 来“相加”。
  * 我们可以保持连接到 ALU 输入信号 `A` 的导线不变。
  * 我们希望将输入信号 `B` 改为设置为立即数 `imm`，以便 ALU 计算 `alu = R[rs1] + imm`。

![addi 的数据通路叠加图，显示复用的 R-type 路径，并突出显示对立即数生成和 ALU 输入选择的需求。](/learn/cs61c/assets/datapath-addi-cloud.webp)

*`addi`：复用 `PC = PC + 4` 循环，并且理想情况下复用 ALU 中的“add”操作。*

因此，我们需要**额外的逻辑**，对于 I-Type 指令，将立即数 `imm` 送入 ALU 输入 `B`（而不是用于 R-Type 的 `R[rs2]`）。fig-addi-new-blocks 引入了两个新模块，并将它们连接到我们现有的数据通路：

1. 一个新的 **mux** 根据新的控制信号 `BSel` 选择 ALU 输入 `B`。在[上一节](/courses/cs61c/learn/lec19#学习成果)中阅读有关 mux/多路选择器的内容。
    * 将 `BSel` 设置为 `1`，以传入立即数 `imm`。
    * 将 `Bsel` 设置为 `0`，以传入寄存器值 `R[rs2]`。
1. 一个新模块，即 **立即数生成器**，根据指令位 `inst` 生成 32-bit 值 `imm`。

![更新后的数据通路，引入 ImmGen 模块和 BSel mux，将寄存器数据或立即数送入 ALU 的 B 输入。](/learn/cs61c/assets/datapath-addi-new-blocks.webp)

*`addi`：添加 `BSel` mux 和 `ImmGen` 模块。*

### 追踪 `addi` 数据通路

让我们利用这些新知识来逐步梳理 `addi` 数据通路。

<!-- ::::{figure}
:label: anim-datapath-addi
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-addi.pptx
:width: 100%
:alt: "Addi datapath trace slide showing control choices and data flow from IMEM and RegFile through ALU to writeback."
:title: "Slides walking through the `addi` Datapath."
:::
The `addi` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file. 
:::: -->

> 🎥 官方讲座视频（YouTube）：《追踪 `addi` 数据通路的幻灯片。》<https://docs.google.com/presentation/d/e/2PACX-1vTd4As46cq50NW45y6rUi3eNLajyd-yaaiO2hky-fUgX5G5i5vQCgvdo0hQ78c2Bg/pubembed?start=false&loop=false>

*`addi` 数据通路。使用菜单栏逐步查看动画，或访问[原始 Google 幻灯片](https://docs.google.com/presentation/d/1P6cAJaZCHFy5jj-MFHh4L2hy7XHpCH47/edit?usp=sharing)。*

1. **取指**：将 PC 递增到下一条指令（参见 [R-Type 数据通路](#追踪-add-数据通路)）。从 IMEM 读取指令 `inst`。

1. **译码**：
    * 从 RegFile 读取 `R[rs1]`（参见 [R-Type](#追踪-add-数据通路)）。
    * 设置目标寄存器 `rd` 以供写入。
    * 构造立即数 `imm`。对于 [I-Type 指令](/courses/cs61c/learn/lec13#i-type-的设计决策)，将指令 `inst[31:20]` 的高 12 位连接到立即数生成器模块的输入端。
    * 配置控制逻辑。
        * 将 `ImmSel` 配置为 `I` 型立即数（目前我们只有一种立即数类型）。
        * 将 `RegWEn` 设为 `1`。
        * 将 `BSel` 设为 `1`。
        * 将 `ALUSel` 设为 `Add`。

    经过一段延迟后，立即数生成器模块的输出信号 `imm` 更新为相应的符号扩展 32 位立即数值，寄存器值 `R[rs1]` 被读出，并且控制信号被设置。

1. **执行**：由于控制线 `BSel=1` 为 ALU 输入 `B` 选择生成的立即数 `imm`，我们的 ALU 计算 `R[rs1] + imm`。

1. **访存**：（我们不访问 DMEM，因此跳过此阶段。）

1. **写回**：通过将 `alu` 连接到 RegFile 的 `wdata` 输入，将 ALU 输出写入目标寄存器（参见 [R-Type](#追踪-add-数据通路)）。

    在下一个上升时钟边沿附近，`wdata`、`RegWEn` 和 `rd` 应在 RegFile 的建立时间和保持时间期间保持稳定。

> **注**：RegFile 仍然输出两个信号！
>
> 在我们的数据通路中，读操作类似于组合逻辑，这意味着 RegFile、IMEM 和 DMEM 根据输入信号执行读取。无法“关闭”读操作。
>
> 数据 `inst[24:20]` 仍然输入到 RegFile，而 RegFile 仍然输出 `R[rs2]`。
> 然而，控制信号 `Bsel=1` 意味着 `R[rs2]` 数据线被忽略。
>
> 一般来说，我们的图示不会点亮未选中的数据线。

### 立即数生成器模块

我们鼓励你在阅读更多数据通路追踪示例后重新回顾本节。

> **注**：立即数生成器是组合逻辑
>
> 在完整的 RISC-V 实现中，我们的立即数生成器（fig-element-immgen）会为所有带立即数的指令格式生成 32 位值。精确的 32 位输出 `imm` 取决于指令 `inst`，它指定了：
>
> * 立即数的“类型”，基于指令格式类型：I 型、S 型、B 型、J 型和 U 型。
> * 指令中的立即数字段，这取决于指令类型。
>
> 我们建议复习[上一节](/courses/cs61c/learn/lec14#b-型与-i-型s-型立即数格式)中关于立即数的“bit swirling”。

![I 型立即数的 ImmGen 模块：输入为 inst[31:20]，输出为使用符号扩展得到的 imm[31:0]。该模块由 ImmSel 控制信号控制。](/learn/cs61c/assets/datapath-element-immgen.webp)

*立即数生成器模块*

| 名称 | 方向 | 位宽 | 描述 |
| :-- | :-- | :-- | :-- |
| 输入 | `inst` (`Instruction`) | 32 | 正在执行的指令 |
| 输入 | `ImmSel` | 3  | 决定如何重建立即数的值 |
| 输出 | `imm` (`Immediate`) | 32 | 指令中立即数的值 |

回想一下，立即数的各位存储在指令的不同位中，具体取决于指令类型。`ImmSel` 信号在控制逻辑中实现，它将决定该子电路应生成哪种类型的立即数。

立即数的存储格式列于下方 tab-immgen-types 中。

<table style="border: 1px solid black; border-collapse: collapse; font-family: monospace; width: 100%;">
  <thead>
    <tr style="background-color: #f2f2f2;">
      <th style="border: 1px solid black; padding: 5px; text-align: left;">类型</th>
      <th style="border: 1px solid black; padding: 5px; text-align: left;">ImmSel（默认）</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">第 31-20 位</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">第 19-12 位</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">第 11 位</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">第 10-5 位</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">第 4-1 位</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">第 0 位</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">I</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b000</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="3"><code>inst[31]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="3"><code>inst[30:20]</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">S</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b001</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="3"><code>inst[31]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[30:25]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="2"><code>inst[11:7]</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">B</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b010</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="2"><code>inst[31]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[7]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[30:25]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[11:8]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>0</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">U</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b011</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="2"><code>inst[31:12]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="4"><code>0</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">J</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b100</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[31]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[19:12]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[20]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="2"><code>inst[30:21]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>0</code></td>
    </tr>
  </tbody>
</table>

观察/提醒：

* 应将 I* 型立即数当作 I 型立即数处理，因为 ALU 在计算移位时只应使用 B 输入的最低 5 位。
* 回想一下，所有立即数都是 32 位并且是**符号扩展**的。符号扩展在 tab-immgen-types 中表示为 `inst[31]` 在高位重复。
* U 型指令需要将立即数左移 12 位（例如，在参考卡上 `lui` 写作 `rd = imm << 12`）。这应该在立即数生成器中完成，这样数据通路就不需要执行任何额外的移位。

在以下小节中，我们“迭代地”构建立即数生成器，以支持 I 型，然后支持 S 型，再支持 B 型。我们将 J 型和 U 型立即数的实现留给你和课程项目。

#### I 型

首先，假设我们的数据通路只支持来自 I 型指令的立即数。在这种情况下，立即数生成器将执行两个操作，如 fig-immgen-i-type 所示。

![使用多路选择器选择立即数低位、同时共享符号扩展和中间位连线的 I 型和 S 型 ImmGen 示意图。](/learn/cs61c/assets/datapath-immgen-i-type.webp)

*立即数生成器块：I 型*

> **注**：显示解释
>
> 1. `imm[31:12]`：**符号扩展**。将**符号位** `inst[31]` 复制到立即数的高 20 位，`imm[31:12]`。
> 1. `imm[11:0]`：**连线**。将指令的高 12 位 `inst[31:20]` 直接连接到输出的低 12 位 `imm[11:0]`。
>

#### I-Type、S-Type

接下来，假设我们的数据通路支持来自 I-Type 和 S-Type 指令的立即数。立即数生成器必须根据立即数类型设置低位 `imm[4:0]`。在 fig-immgen-i-s-type 中，我们用一个多路选择器实现这种选择。

![用于 I-type 和 S-type 的 ImmGen，带有一个多路选择器，用于路由分散的指令位并共享符号扩展。](/learn/cs61c/assets/datapath-immgen-i-s-type.webp)

*立即数生成器模块：I-Type、S-Type*

> **注**：显示解释
>
> 1. `imm[31:12]`：**符号扩展**。在两种指令格式中，`inst[31]` 都是立即数的符号位。将**符号位** `inst[31]` 复制到立即数的高 20 位，即 `imm[31:12]`。
> 1. `imm[11:5]`：**连线**。将指令位 `inst[31:25]` 直接连接到输出 `imm[11:5]`。
> 1. `imm[4:0]`：**选择**。选择用于填充 `imm[4:0]` 的五个位：如果是 I-Type，则为 `inst[24:20]`；如果是 S-Type，则为 `inst[11:7]`。

#### I-Type、S-Type、B-Type

最后，假设我们的数据通路支持 I-Type、S-Type 和 B-Type 指令。立即数生成器的设计如 fig-immgen-i-s-b-type 所示，现在使用了更多的多路选择器。

![用于 I-type、S-type 和 B-type 的 ImmGen，带有多个多路选择器，用于路由分散的指令位、符号扩展和隐式零放置。](/learn/cs61c/assets/datapath-immgen-i-s-b-type.webp)

*立即数生成器模块：I-Type、S-Type、B-Type*

> **注**：显示解释
>
> 1. `imm[31:12]`：**符号扩展**。在所有三种指令格式中，`inst[31]` 是立即数的符号位。将符号位 `inst[31]` 复制到立即数的高 20 位，`imm[31:12]`。
> 1. `imm[11]`：**选择** `inst[31]`，如果是 I-Type 或 S-Type；如果是 B-Type，则选择 `inst[7]`。
> 1. `imm[10:5]`：**连线**。将指令位 `inst[30:25]` 直接连接到输出 `imm[10:5]`。
> 1. `imm[4:1]`：**选择**。如果是 I-Type，则选择 `inst[24:21]`；如果是 S- 或 B-Type，则选择 `inst[11:8]`。
> 1. `imm[0]`：**选择**。如果是 I-Type，则选择 `inst[20]`；如果是 S-Type，则选择 `inst[7]`；如果是 B-Type，则选择 `0`（[隐式](/courses/cs61c/learn/lec14#risc-v-扩展16-位指令)）。
>

#### 课程项目详情

| `ImmGen` 值 <br/>（用于项目） | 立即数类型 |
| :-- | :-- |
| `0b000` | I |
| `0b001` | S |
| `0b010` | B |
| `0b011` | U |
| `0b100` | J |