> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 冒险简介

### 学习成果

* 识别 RISC-V 流水线中遇到的三种冒险。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 22.2 讲 - 流水线 II：流水线冒险》<https://www.youtube.com/embed/71Mb1OjKwbs>

>

流水线的代价之一是它会引入**流水线冒险**。流水线冒险，或简称**冒险**，是指计划中的指令无法在“正确的”时钟周期执行的情况。换句话说，冒险是指执行一组指令组合时不可能执行，或会导致程序执行不正确的情况。

冒险有三种类型：

+++ {"label": "block-def-hazard-structural"}
[**结构冒险**](#sec-structural-hazards)：处理器中的硬件无法支持我们希望在同一个时钟周期内执行的指令组合。
+++ {"label": "block-def-hazard-data"}
[**数据冒险**](#sec-data-hazards)：指令之间存在数据依赖，某些指令必须等待前面的指令完成——否则计算中会使用过时的值。
+++ {"label": "block-def-hazard-control"}
[**控制冒险**](#sec-control-hazards)：执行流取决于前面的指令。执行了错误的指令。

我们将讨论如何通过硬件、执行期间或程序代码中的各种方案来解决冒险：

* **停顿**是解决任何类型冒险的一种低效方案，我们会延迟指令，直到能够在不引发冒险的情况下执行它们。由于停顿会损害性能，我们将讨论尽可能避免停顿的方法（尽管它始终是很好的最后手段）。参见[本节](#sec-data-hazards-stall)。
* 指定**硬件需求**，即针对流水线内特定硬件单元的要求。
* **转发**，也称为旁路，是指在数据通路中连接更多连线，并在结果计算出来时直接使用结果。参见[本节](#sec-data-hazards-forward)。
* **代码调度**，即在编译时重新排列指令以避免冒险。

在实践中，计算机结合使用上述技术来最大化吞吐量，并保持流水线所提供的**指令级并行**带来的好处。

## 结构冒险

### 学习成果

* 解释为什么 RISC-V 流水线的硬件要求不会导致结构冒险。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 22.2 - Pipelining II: Pipeline Hazards》<https://www.youtube.com/embed/71Mb1OjKwbs>

>

前文提到：

> 此处官方笔记嵌入了另一节的内容（#block-def-hazard-structural），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/pipeline-hazards/>

摘自 P&H 4.6：

> 如果我们在洗衣房中使用洗烘一体机而不是分开的洗衣机和烘干机，就会发生结构冒险。我们精心安排的流水线计划就会被破坏。
> 
> RISC-V 指令集在设计时就考虑了流水线化，使设计者在设计流水线时能够相当容易地避免结构冒险。

换句话说，在我们当前的五级处理器中，**结构冒险不是问题**，除非对流水线进行更改。_可能_存在的结构冒险由 RV32I 的硬件要求所防止。

假设如下五条指令如 fig-structural-pipeline 所示，在我们的五级流水线中同时执行。

![流水线占用图，带有五个流水线阶段各自的符号。阶段下方的标签显示五条不同指令同时分别处于 IF、ID、EX、MEM 和 WB 阶段。指令 1 处于写回阶段，同时指令 2 处于 MEM 阶段，指令 3 处于 EX 阶段，指令 4 处于 ID 阶段，指令 5 处于 IF 阶段。](https://notes.cs61c.org/content/pipeline-hazards/images/structural-pipeline.png)

*五条指令 `inst1`、`inst2`、`inst3`、`inst4`、`inst5` 按顺序执行，并在同一时钟周期内占用我们流水线的全部五个阶段。*

如果我们改变流水线的主要硬件组件，这些改变可能如何导致结构冒险？

#### RegFile

我们处理器中使用的[寄存器堆](#sec-element-regfile)（RegFile）支持两条不同指令同时读写。

![寄存器堆矩形符号，显示 wdata、rd、rs1 和 rs2 输入，控制信号 RegWEn，以及输出 rdata1 和 rdata2。这描绘了分离的读写访问模式，避免了结构冲突。](https://notes.cs61c.org/content/pipeline-hazards/images/regfile-no-structural-hazard.png)

*RISC-V 寄存器堆设计*

![另一种寄存器堆块符号，只有 wdata 和 rs 输入、相同的 RegWEn 控制信号，以及一个 rdata 输出。如果在同一周期内尝试从 RegFile 读取和写入，这种组织方式会导致读写资源冲突。](https://notes.cs61c.org/content/pipeline-hazards/images/regfile-structural-hazard.png)

*另一种 RegFile 设计*

<!-- grid -->

在 fig-structural-pipeline 中，寄存器堆同时被 `inst4` 在 `ID` 阶段访问（以读取两个寄存器），并被 `inst1` 在 `WB` 阶段访问（以写入一个寄存器）。fig-regfile-no-hazard 中的 RV32I RegFile 设计意味着 `inst1` 和 `inst4` 可以分别同时对 RegFile 执行写和读，而不会导致结构冒险。

相比之下，fig-regfile-hazard 中的另一种 RegFile 设计可能导致结构冒险。`RegWEn` 指定该周期内 RegFile 将用于读还是写，而端口 `rs` 指定用于读或写的 5 位宽寄存器值。然而，这种 RegFile 设计不支持同时读/写，因此尝试在同一周期执行 `inst1` 和 `inst4` 将导致结构冒险。

#### 存储器

我们处理器中使用的[指令存储器](#sec-element-imem)（IMEM）和[数据存储器](#sec-element-dmem)（DMEM）是独立的硬件元件。

![左侧是 IMEM 的矩形符号，带有地址输入和指令输出。右侧是独立 DMEM 的矩形符号，带有地址和 wdata 输入、MemRW 控制信号以及 rdata 输出。这种分离式存储器设计避免了指令-数据存储器冒险。](https://notes.cs61c.org/content/pipeline-hazards/images/separate-mem.png)

*RV32I IMEM 和 DMEM 是两个独立的硬件单元。*

在 fig-structural-pipeline 中，存储器被 `inst5` 在 `IF` 阶段访问（以从 IMEM 读取指令），并被 `inst2` 在 `MEM` 阶段访问（以从 DMEM 读取数据）。fig-separate-mem 中独立的 IMEM 和 DMEM 不会导致结构冒险，因为 `inst5` 和 `inst2` 可以同时访问存储器。

相比之下，如果我们使用单个存储器块（例如，简单称为“MEM”），它一次只能支持一次读/写（对存储器的任何部分——指令或数据），那么 `inst5` 和 `inst2` 尝试在同一周期访问存储器将导致结构冒险。

我们稍后会讨论这一点，但在底层，IMEM 和 DMEM 实际上是主存的缓存，如 fig-separate-onchip-mem 所示。这种设计使它们能够更靠近处理器，从而保持存储器访问速度很快。

![处理器-存储器示意图，显示不同的片上指令存储器和数据存储器分别连接到处理器数据通路。](https://notes.cs61c.org/content/pipeline-hazards/images/separate-onchip-mem.png)

*处理器与存储器示意图，展示存储器中独立的 IMEM/DMEM。*

## 数据冒险

### 学习成果

* 给定指令序列和处理器体系结构，识别潜在的控制冒险。
* 解释为什么先写后读的寄存器堆能减少由潜在数据冒险引起的流水线停顿。
* 解释转发（即旁路）如何减少由潜在数据冒险引起的流水线停顿。
* 在五级流水线处理器中实现两条转发路径：一条从 `MEM` 到 `EX`，另一条从 `WB` 到 `EX`。
* 解释为什么给定指令序列中涉及加载指令的数据冒险会导致不可避免的流水线停顿。

> **注**：🎥 讲座视频：数据冒险
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 22.4 讲 - 流水线 II：数据冒险》<https://www.youtube.com/embed/iOKJ-oW1urY>

>

> **注**：🎥 讲座视频：加载数据冒险
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 23.1 讲 - 流水线 III：加载数据冒险》<https://www.youtube.com/embed/VWCAqieFkHI>

>

摘自[前文](#sec-pipeline-hazards)：

> 此处官方笔记嵌入了另一节的内容（#block-def-hazard-data），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/pipeline-hazards/>

数据冒险之所以发生，是因为指令会读写相同的寄存器和内存。摘自 P&H 4.6：

> 假设你在叠衣台发现一只袜子找不到配对的另一只。一种可能的策略是跑回你的房间，翻遍衣柜看看能否找到配对的那只。显然，在你进行查找时，已经完成烘干的衣物已经可以折叠，而那些已经完成的衣物也已经可以烘干。

本节讨论如何修改五级流水线处理器，以减轻数据冒险带来的性能损失。

#### 示例 1

考虑下面的[瀑布图](#sec-waterfall)。`add` 和 `sub` 指令存在数据冒险，因为前者写入、_并且_后者读取寄存器 `s0`。

`sub` 指令必须在 `add` 指令完成后读取 `s0` 的更新值。在第 5 个周期，`add` 指令写入寄存器 `s0`。然而，在第 3 个周期，`sub` 从寄存器 `s0` 读取，此时它得到的是 `s0` 的陈旧值，而 `add` 尚未更新该值。随后，`sub` 对这个陈旧值执行了错误的减法，然后写入了错误的结果。

### 停顿

为了解决 [示例 1](#data-hazard-1) 中的数据冒险，我们可以**停顿**流水线，直到资源“就绪”，即 `add` 已将正确的值写入寄存器 `s0`。流水线停顿，或称**气泡**，实际上就是“空操作”（nop），受影响的流水线在其中不做任何事情。

下图展示了一个三次停顿的解决方案。在 tab-data-hazard-1-stall 中，到第 6 个周期结束时，`sub` 必定会读取到寄存器 `s0` 正确更新后的值。

由于停顿会损害性能，我们将讨论在可能的情况下避免停顿的方法（尽管它始终是一个不错的最后手段）。

#### 实现停顿

本小节中的细节不在讨论范围内。
更多信息请阅读 P&H 4.8。

在硬件中实现停顿需要控制逻辑和额外的流水线状态，以防止停顿的流水级发生非预期的状态变化，例如对程序计数器、寄存器或内存的写入。

P&H 4.8 中描述的一种方法是冒险检测单元。对于数据冒险，该检测单元可以在 `ID` 级中实现，以判断该指令的源寄存器是否依赖于仍在流水线中的寄存器的目标寄存器。[^stall-pipeline-regs] 为了停顿一条指令，我们可以撤销所有控制信号（将它们设为 0[^control-note]），这样当该指令经过后续流水级时，这些流水级实际上不做任何事情。[^stall-instruction]

我们在 tab-data-hazard-1-stall 中说明了这一点：在第 2 个周期，冒险检测单元检测到 `ID` 级中的指令 `sub` 有一个源寄存器依赖于 `add` 指令。随后，冒险检测单元通过流水线注入空操作气泡，并保留 `sub` 指令，直到它可以安全完成。[^stall-stages]

[^stall-pipeline-regs]: 我们如何检查目标寄存器？冒险检测单元检查流水线寄存器。例如，如果 `ID/EX` 流水线寄存器中指定的寄存器 `rd` 是 `ID` 级中指令的源寄存器之一，则停顿 `ID` 级中的指令。

[^control-note]: 这有点言过其实；更多细节请阅读 P&H 4.9。

[^stall-instruction]: 如果 `ID` 级中的指令被停顿，那么 `IF` 级中的指令也必须被停顿，依此类推。我们可以通过以下方式实现：(1) 阻止 PC 寄存器递增，(2) 阻止 `IF/ID` 流水线寄存器发生变化。摘自 P&H 4.8：“这就像你用同样的衣服重新启动洗衣机，而让烘干机继续空转。当然，和烘干机一样，从 EX 级开始的流水线后半部分必须做点什么；它正在执行的是没有效果的指令：nop。”

[^stall-stages]: 我们注意到，在 tab-data-hazard-1-stall 中，`sub` 指令实际上在第 2 和第 3 个周期被取指和译码，但它的 `EX` 级被延迟到第 7 个周期。同样，`or` 指令在第 3 个时钟周期被取指，但它的 `ID` 级被延迟到第 7 个周期。

### RegFile：先写后读

#### 示例 2

考虑另一个示例，如 tab-data-hazard-2 中的瀑布图所示。`add` 与 `sw` 之间的依赖关系会导致数据冒险吗？

周期 5 发生了什么？如果我们假设采用[原始 RegFile 设计](#sec-element-regfile)，那么处于 `WB` 阶段的 `add` 指令只会设置 MUX，因此对 `t0` 的写入会在_下一个_上升时钟沿或周期 6 发生。这意味着在同一个周期 5 中，处于 `ID` 阶段的 `sw` 指令确实会读取到旧值，从而导致数据冒险。[^not-structural]

[^not-structural]: 我们注意到这种冒险**不是结构冒险**。毕竟，[RegFile 设计](#sec-element-regfile) _并不阻止_ `add` 和 `sw` 在同一个周期内读写同一个寄存器，因为有足够的输入端口。然而，令人担忧的是，`sw` 读取的_值_必须是 `add` 写入的正确值。

#### 硬件要求

因此，RISC-V 五级流水线“提高”了对寄存器堆的**硬件要求**。我们利用寄存器堆的高速特性（读/写各 100 ps）来假设该硬件单元支持**先写后读**：

* 处于 `WB` 阶段的指令在周期的前半段更新值，例如在_下降_沿。
* `ID` 阶段读取新值。

> **提示**：新的硬件假设：RegFile 采用先写后读
>
> 这一假设在[前面的小节](#sec-processor-hl) 所讨论的高级流水线处理器图中通过 `ID` 和 `WB` 阶段的阴影得到进一步说明：
>

![高级流水线处理器图的重印：WB 阶段左半部分加阴影，表示在前半周期进行寄存器堆写入；ID 阶段右半部分加阴影，表示在后半周期进行寄存器读取，用以说明先写后读时序。](https://notes.cs61c.org/content/pipeline-hazards/#fig-pipelined-processor-hl)

*`WB` 阶段的左半部分加阴影，表示 RegFile 在时钟周期的前半段被写入。类似地，`ID` 阶段的右半部分加阴影，表示 RegFile 在时钟周期的后半段被读取。转载自[前面的小节](#sec-processor-hl)。*

>
> 注意，支持具有先写后读能力的寄存器堆**可能并不总是可行**，尤其是在高频设计中。务必事先检查处理器设计假设，尤其是在回答作业问题时。

如果我们假设 RegFile 支持先写后读，那么在周期 5 中，处于 `ID` 阶段的 `sw` 指令的读取会得到处于 `WB` 阶段的 `add` 指令所写入的值，因此**不存在数据冒险**。

> **提示**：快速检查
> 让我们重新回顾[示例 1](#data-hazard-1)。
>

![简单加法后接依赖指令示例的流水线图表重印，展示应用停顿前每周期 IF 到 WB 阶段的占用情况。](https://notes.cs61c.org/content/pipeline-hazards/#tab-data-hazard-1)

>
> 如果我们假设 RegFile 支持先写后读，那么需要停顿多少个周期才能避免数据冒险？
>

> **注**：显示答案
> 我们只需停顿 _两_ 个周期，如 tab-data-hazard-1-stall-fast 所示。在第 5 个周期的前半段，`add` 指令写入寄存器 `s0`；在后半段，`sub` 指令读取 `s0`。
>

### 转发

到目前为止，我们已经讨论了一些针对某些冒险的解决方案：通过 (1) 指定适当的硬件要求，以及，如果其他所有方法都失败，(2) 停顿流水线直到没有冒险。

然而，我们观察到，对于数据冒险，我们不必等到指令完成后再尝试解决数据冒险。换句话说，所涉及的数据比前一条指令的 `WB` 阶段 _早得多_ 就已经就绪。

#### 示例 3

考虑 tab-data-hazard-3 中的示例，它有两个数据冒险，因为 `sub` 和 `or` 指令依赖于 `add` 指令写入寄存器 `s0` 的结果。 

*示例 3。*

|  |  |  |  |  |  |  |  |  |  |
|---|---|---|---|---|---|---|---|---|---|
| 指令 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| `add s0 t0 t1` | IF | ID | EX | MEM | WB |  |  |  |  |
| `sub t2 s0 t0` | IF | ID | EX | MEM | WB |  |  |  |  |
| `or  t6 s0 t3` | IF | ID | EX | MEM | WB |  |  |  |  |

将 `t0` 和 `t1` 相加的结果在第 4 个周期开始时就已经就绪，因为 `add` 指令在第 3 个周期完成了 `EX` 阶段。因此，我们可以增加额外硬件，将这个和作为 `sub` 指令 _和_ `or` 指令的输入。

#### 使用更多连接的旁路

在数据通路中连接更多线路，以便在结果计算出来时使用它，这一过程称为 **转发** 或 **旁路**。[^forwarding-bypassing] 与其等待值写入 RegFile，我们可以改为直接从 _下一个_ 流水线阶段取得操作数。

[^forwarding-bypassing]: 摘自 P&H 4.6：“_转发_ 这个名称来自这样的想法：结果从前一条指令向前传递给后一条指令。_旁路_ 则来自将结果绕过寄存器堆传递到所需单元。”

我们使用 fig-forwarding-hl 在高层次上描述转发哪些数据。

![高层五级流水线可视化，三条指令在途：ADD 写 s0，SUB 使用 s0，OR 也使用 s0。彩色旁路箭头显示 ADD 的 ALU 结果从 EX/MEM 边界直接转发到 SUB 的 EX 级操作数多路选择器，第二条旁路从 MEM/WB 进入 OR 的 EX 级多路选择器，因此两条相关指令都不必等待寄存器堆写回。IF 到 WB 的阶段标签括住每条指令行，使读者能看到周期对齐。](https://notes.cs61c.org/content/pipeline-hazards/images/forwarding-hl.png)

*转发在[流水线寄存器](#sec-pipeline-registers)与数据通路中的其他组件之间增加了额外连接。*

说明：

* 在周期 4 开始时，`add` 指令的 ALU 结果从其 `EX/MEM` 流水线寄存器直接转发到 ALU（供 `sub` 指令的 `EX` 阶段使用）。
* 在周期 5 开始时，`add` 指令的 ALU 结果从其 `MEM/WB` 流水线寄存器直接转发到 ALU（供 `or` 指令的 `EX` 阶段使用）。
* 寄存器 `s0` 的值仍在周期 5 更新，从旧值 5 更新为新值 9。`sub` 和 `or` 指令的 `ID` 阶段仍分别在周期 2 和周期 3 读取寄存器 `s0` 的旧值。重要的是，在这两条指令的 `EX` 阶段，正确的操作数被送入 ALU。
* 注意，使用硬件转发时，我们**不需要**更新[示例 3](#data-hazard-3) 中的瀑布图，因为不会发生停顿。

#### 转发路径

> **提示**：从流水线寄存器转发数据
>
> 在本课程中，我们讨论从流水线寄存器到两个 ALU 输入中的**每一个**的**两种**转发路径（即旁路），如 fig-forwarding-all-hl 所述。
>
> 1. **`MEM` 到 `EX` 转发**。从 `EX/MEM` 流水线寄存器转发数据到 ALU 输入（例如，在[示例 3](#data-hazard-3) 中，用于解决 `add`/`sub` 数据冒险）。
> 1. **`WB` 到 `EX` 转发**。从 `MEM/WB` 流水线寄存器转发数据到 ALU 输入（例如，在[示例 3](#data-hazard-3) 中，用于解决 `add`/`or` 数据冒险）。  
>

![展开的转发示意图，标出每个流水线阶段和两条高亮旁路网络。紫色路径：从 MEM/WB 之后的寄存器回到馈送操作数 B 的 ALU 多路选择器，标注为 WB 到 EX 转发。粉色路径：从 EX/MEM 之后的寄存器到同一个多路选择器，标注为 MEM 到 EX 转发。各阶段之间的流水线寄存器被明确画出，以便学生追踪转发值相对于寄存器堆读端口是从哪里抽出的。](https://notes.cs61c.org/content/pipeline-hazards/images/forwarding-all-hl.png)

*用于 ALU 的 B 输入信号的转发旁路。为简单起见，我们没有画出 A 输入信号的旁路，尽管它们确实需要。除 PC 外，各阶段之间的寄存器都是流水线寄存器。改编自 Spring 2026 CS 152。[^cs152-diagram]*

[^cs152-diagram]: [原始图](https://inst.eecs.berkeley.edu/~cs152/exams/pdfs/mt1/sp26-mt1-sols.pdf) 由 Wen Cao（Spring 2026 CS 152/252 助教）绘制。CS 152/252 的图用于不同的流水线数据通路，具有不同的转发路径（例如，参见进入 ID/EX 流水线寄存器的 MUX）。本课程请使用 fig-forwarding-all-hl。

> **提示**：快速检查
> 让我们回到之前的[示例 1](#data-hazard-1)。
>

![简单“先 add 后相关指令”示例的流水线图表格重印，显示应用停顿前每个周期的 IF 到 WB 阶段占用情况。](https://notes.cs61c.org/content/pipeline-hazards/#tab-data-hazard-1)

> 
> 假设 RegFile 支持先写后读，_并且_我们实现了所述的从 `MEM` 到 `EX` 以及从 `WB` 到 `EX` 的转发路径。为了避免数据冒险，我们需要停顿多少个周期？
>

> **注**：显示答案
>
> 我们**不需要停顿流水线**。`add` 指令的 ALU 结果在周期 4 开始时可用。我们可以利用 `MEM` 到 `EX` 转发路径，将 `add` 指令的 ALU 结果直接从 `EX/MEM` 流水线寄存器转发到 ALU，供 `sub` 指令的 `EX` 阶段使用，同样在周期 4。

#### 转发：实现

转发通过以下方式实现：在流水线寄存器与其他组件之间添加旁路连线、插入多路选择器，并加入额外的控制逻辑。

fig-forwarding-ex-mem 展示了 `MEM` 到 `EX` 转发路径的一种实现。该转发路径（例如 **旁路**）将 `EX/MEM` 流水线寄存器中 ALU 的输出连接到 ALU 输入多路选择器。这两个多路选择器现在更宽，以容纳额外的旁路选项。控制信号 `ASel` 和 `BSel` 现在还必须使用指令位来确定是否应对 ALU 的任一输入使用旁路。

![带有标注阶段、突出显示 EX-MEM 转发情形的完整五级流水线图。黄色路径表示从 EX 阶段流水线寄存器输出的值返回到执行（Execute）阶段内的多路选择器所经过的转发路径，供后续指令在其 EX 阶段使用，以解决写后读依赖。](https://notes.cs61c.org/content/pipeline-hazards/images/forwarding-ex-mem.png)

*实现：`MEM` 到 `EX` 转发路径。*

fig-forwarding-ex-mem 实现了 fig-forwarding-all-hl 中所述两条转发路径之一。我们省略了 `WB` 到 `EX` 路径的完整转发电路，留给你自行推导。

> **提示**：快速检查：示例 4
>
> 考虑下面的指令序列。插入所述的从 `MEM` 到 `EX` 以及从 `WB` 到 `EX` 的转发路径后，可以解决哪些潜在的数据冒险？
>
>
> * **A.** `add`-`lw` 冒险，涉及寄存器 `s0`
> * **B.** `lw`-`or` 冒险，涉及寄存器 `s1`
> * **C.** `lw`-`and` 冒险，涉及寄存器 `s1`
> * **D.** 以上都不是
>

> **注**：显示答案
>
> * **A.** `add`-`lw` 数据冒险由 `MEM` 到 `EX` 转发**解决**。`add` 指令的结果（将 `t1` 与 `t2` 相加）在第 4 个周期开始时可在 `EX/MEM` 流水线寄存器中获得。第 4 个周期也是 `lw` 指令的 `EX` 阶段。在这个周期中，正确的值从 `EX/MEM` 流水线寄存器转发到 ALU 的 A 输入，覆盖先前取出的寄存器 `s0` 的陈旧值（该值是在第 3 个周期中 `lw` 指令的 `ID` 阶段取出的）。
> * **C.** `lw` `and` 数据冒险由 `WB` 到 `EX` 转发**解决**。来自 `lw` 指令的内存读取结果在第 6 个周期开始时可从 `MEM/WB` 流水线寄存器中获得。第 6 个周期也是 `and` 指令的 `EX` 阶段。在这个周期中，正确的值从 `MEM/WB` 流水线寄存器转发到 ALU 的 A 输入，覆盖先前取出的寄存器 `s1` 的陈旧值（该值是在第 5 个周期中 `and` 指令的 `ID` 阶段取出的）。

> **注意**：转发并不能解决所有数据冒险！
>
> 选项 B 中的 `lw`-`or` 数据冒险**未解决**，所提出的转发逻辑无法解决它。第 5 个周期是 `or` 指令的 `EX` 阶段。然而，`lw` 指令直到第 5 个周期结束时才完成从 DMEM 读取值（该值将加载到寄存器 `s1`）。这次内存读取的结果直到_第 6 个周期_才在 `MEM/WB` 流水线寄存器中可用。

### 加载数据冒险

上文所述的 `lw`-`or` 数据冒险[上文](#data-hazard-4) 是 **加载-使用数据冒险** 的一个例子。该冒险源于：某条指令的 `EX` 阶段依赖于紧邻的前一条加载指令的 `MEM` 阶段中的内存读取，且这种依赖发生在**同一个时钟周期内**。

#### 方法 1：停顿

> **提示**：加载操作可能导致不可避免的流水线停顿。
>
> 如果紧跟在加载指令之后的指令（即位于 **加载延迟槽** 中）使用了该加载的结果，硬件必须**停顿一个周期**，_并且_利用 `WB` 到 `EX` 的转发。

考虑 [示例 4](#data-hazard-4)（上一个快速检查）中的指令序列。流水线必须停顿一个周期，以避免 `lw`-`or` 数据冒险：

*[例 4](#data-hazard-4)：在 ID 阶段设置冒险检测单元时，从周期 5 开始插入一个气泡，将 `or` 指令变为 nop。`or` 指令在第 3 和第 4 周期被取指并译码，但其 `EX` 阶段被延迟到时钟周期 6。*

|  |  |  |  |  |  |  |  |  |  |
|---|---|---|---|---|---|---|---|---|---|
| 指令 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| `add s0 t1 t2` | IF | ID | EX | MEM | WB |  |  |  |  |
| `lw  s1 8(s0)` | IF | ID | EX | MEM | WB |  |  |  |  |
| `or → nop` | IF | ID | — | — | — |  |  |  |  |
| `or  t3 s1 t5` | IF | ID | EX | MEM | WB |  |  |  |  |
| `and t4 s1  t2` | IF | ID | EX | MEM | WB |  |  |  |  |

#### 方法 2：代码调度

考虑上一个 Quick Check 中的[指令序列](#tab-data-hazard-4)。我们观察到，如果交换 `or` 和 `sll` 指令，就可以避免由于潜在的 `lw`-`or` 数据冒险而不可避免的停顿。

摘自 P&H 4.8：

> 尽管编译器通常依赖硬件来解决冒险，从而确保正确执行，但编译器必须理解流水线才能获得最佳性能。否则，意外的停顿会降低编译后代码的性能。

换句话说，如果编译器知道处理器如何解决数据冒险，它就可以设计指令序列来避免不可避免的停顿，例如由 `loads` 引起的停顿。这种方法称为**代码调度**。在了解底层处理器架构的情况下，编译器会重新排列代码以提高性能。

考虑下面的 C 代码。

```c
A[3] = A[0] + A[1];
A[4] = A[0] + A[2];
```

假设数组 `int A[]` 的地址在寄存器 `a0` 中，并且 `A` 的第 0 到第 4 个元素分别位于 `t0` 到 `t4` 中。

简单的编译会导致不可避免的停顿，因为加载延迟槽中的指令需要加载结果。如果流水线实现从 `WB` 到 `EX` 的前递，停顿会带来_两个额外周期_，如下所示。

```bash
lw  t0 0(a0)
lw  t1 4(a0)
add t2 t0 t1    # stalled one cycle
sw  t2 12(a0)
lw  t3 8(a0)    # stalled one cycle
add t4 t0 t3
sw  t4 16(a0)
```

编译器可以通过将与该加载结果无关的指令插入加载延迟槽来使用代码调度。采用前递后，下面新的七条指令序列_不会因停顿而产生任何性能损失_。

```bash
lw  t0 0(a0)
lw  t1 4(a0)
lw  t3 8(a0)
add t2 t0 t1
sw  t2 12(a0)
add t4 t0 t3
sw  t4 16(a0)
```

<!-- :::{figure} images/read-write-data-hazard.png
:label: fig-data-hazard
:width: 100%
:alt: "Pipeline waterfall diagram table with 5 instructions in the first column. The sequence of instructions illustrates a read-after-write data hazard between dependent instructions 1 and 4."

Waterfall diagram for read-write data hazard.
:::

:::{figure} images/alu-hazard-result.png
:label: fig-alu-hazard
:width: 100%
:alt: "ALU-result hazard waterfall diagram table showing three sequential instructions that rely on the ALU output of dependent combinations of registers. The second and third instructions need the updated value of register s0, which is the destination register of the add operation in instruction 1, before the normal write-back stage of instruction 1 is complete."

Waterfall diagram for ALU problem: WB in `inst1` must happen before EX in `inst2`.
:::

:::{figure} images/stalling.png
:label: fig-stalling
:width: 100%
:alt: "Waterfall diagram table illustrating stalling. This solution inserts two nop instructions between two dependent instructions to delay the second instruction until data from the first is ready."

Solution 1: Stalling pipeline with `nop`.
:::

:::{figure} images/forwarding-pipeline-table.png
:label: fig-forwarding-table
:width: 100%
:alt: "Forwarding pipeline table showing hazard resolution by bypassing values instead of stalling. The EX stages of both instructions in the table are highlighted, and the output of the EX stage of instruction 1 is connected to the input of the EX stage of instruction 2 via a vertical arrow."

Waterfall diagram for forwarding with EX hazard.
::: -->

### 总结：检测数据冒险并实现转发

同样，数据冒险发生在不同阶段之间，当一条指令读取某个寄存器时，前一条指令尚未完成对同一寄存器的写入。

假设对于两条指令（指令 *n* 和指令 *n + 1*）我们有 `rs1`、`rs2`、`RegWEn` 和 `rd` 信号，并且我们希望判断这两条指令之间是否存在数据冒险。我们可以检查指令 *n* 的寄存器 `rd` 是否与指令 *n + 1* 的寄存器 `rs1` 或 `rs2` 匹配，若匹配则表明存在数据冒险。

然后，我们可以利用冒险检测来确定需要采用哪些转发路径/多少次停顿（如果有的话），以确保指令正确执行。用伪代码表示，其中一部分可能如下所示：

```pseudo-code
if (rs1(n + 1) == rd(n) && RegWen(n) == 1) {
    set ASel for (n + 1) to forward ALU output from n
}
if (rs2(n + 1) == rd(n) && RegWen(n) == 1) {
    set BSel for (n + 1) to forward ALU output from n
}
```

更多信息请阅读 P&H 4.8。