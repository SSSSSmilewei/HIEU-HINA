> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 控制冒险

### 学习成果

* 给定指令序列和处理器体系结构，识别潜在的控制冒险。
* 解释 RISC-V 五级流水线用于解决控制冒险的方法。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第23.2讲 - 流水线 III：控制冒险》<https://www.youtube.com/embed/CnDgqw-bsyQ>

>

来自[之前](/courses/cs61c/learn/lec24#学习成果)：

> 此处官方笔记嵌入了另一节的内容（#block-def-hazard-control），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/pipeline-hazards/>

控制冒险发生在取出的指令可能不是所需指令时。换句话说，一条指令_是否_执行取决于先前执行的结果。摘自 P&H 4.6：

> 假设我们的洗衣团队被分配了一项愉快的任务：清洗一支橄榄球队的队服。鉴于待洗衣物如此脏，我们需要确定所选的洗涤剂和水温设置是否足够强，能把队服洗干净……在我们的洗衣流水线中，我们必须等到第二阶段检查烘干后的队服，以判断是否需要更改洗衣机设置。

控制冒险会出现在**跳转和分支指令**中。我们必须在下一个时钟周期开始取出跳转/分支之后的指令。然而，流水线不可能知道下一条指令应该是什么——因为它才_刚刚从内存中读取_跳转/分支指令。

> 此处官方笔记嵌入了另一节的内容（#block-pcsel-mem），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/pipeline-hazards/>

> **注**：显示答案
>
> 这个快速检查已在前面一节中讲过：[流水线控制](/courses/cs61c/learn/lec23#流水线控制)。此外，请复习[五个阶段部分](/courses/cs61c/learn/lec23#risc-v-流水线处理器的五个阶段)中的`MEM`。
>

我们在 tab-waterfall-branch 中用 B 型指令演示控制冒险。我们在 `MEM` 阶段采取分支，_在_我们知道来自 `EX` 阶段的 `ALU` 和分支比较器的结果_之后_。否则，如果我们不采取分支，就继续选择下一条指令为 `PC + 4`。

对于 `beq` 指令，我们必须等到第 4 个时间周期（`beq` 的 `MEM` 阶段）才能确定分支是否被采取。到那时，接下来的三条指令已经开始执行，而分支结果尚不可知。

如果分支确实发生跳转，为了避免控制冒险，我们需要确保三条指令 `sub`、`or` 和 `xor` 不会执行完成。我们先讨论一种朴素的方法，然后讨论一种更巧妙的方法。

### 方法 1：遇到分支时停顿

一种可能是，每当我们检测到分支（或跳转）指令时，一旦检测到分支就停顿流水线，直到正确的 PC 已知。这种实现会涉及额外的连线，使得一旦在 `ID` 阶段译码出分支，其他指令就会停顿，直到在 `MEM` 阶段确定分支结果。

在 tab-waterfall-branch-simple 中，**每条分支指令都会造成三条指令的停顿**，无论分支是否跳转。

这种方法简单但缓慢。如果我们的程序有许多分支，代价就相当高。毕竟，如果我们_不_走该分支，我们终究还是应该继续执行 `sub` 指令。

### 方法 2：假设分支不跳转

另一种方法可以是_仅在需要时停顿_。换句话说，按顺序继续执行指令，一旦确定应该采用分支，就立即**冲刷流水线**。比较下面两种情况。

如果分支成立，我们会停顿**三个周期**。在 tab-waterfall-branch-taken 中，一旦在第 4 个周期确定分支成立，就冲刷流水线。这包括将 `IF`、`ID`、`EX` 阶段的指令转换为空操作。然后，在第 5 个周期，执行正确的指令（即分支跳转到的 `sw` 指令）。

如果分支不跳转，我们停顿 **零个周期**。在 tab-waterfall-branch-not-taken 中，如果在周期 4 确定分支 _不_ 跳转，则不需要做任何特殊处理。因为指令 `sub`、`or` 和 `xor` 已经在流水线中，所以我们不会因停顿浪费任何周期。

> **提示**：五级流水线通过假定分支不发生来解决控制冒险。
>
> 摘自 P&H 4.6：
>
> > 一种简单的方法是始终预测条件分支不发生。当预测正确时，流水线全速运行。只有当条件分支确实发生时，流水线才会停顿。

与目前为止我们见过的大多数情况一样，我们可以在程序基准测试上评估该设计的性能——也就是说，假设分支不跳转，若跳转则停顿。如果有一个会发生许多跳转分支的程序，这个设计将表现很差。如果有一个不经常跳转的程序（尽管存在许多分支指令），这个设计将表现得很好！

### 方法 3：分支预测

上一小节描述的、我们的五级流水线所采用的简单方法，是**分支预测**的一个示例。

如今的计算机使用更复杂的分支预测版本。一种固定版本可以在程序执行前预测某些条件分支会跳转，而某些不会跳转。这种方法可能依赖刻板行为或平均情况，甚至每个周期“抛硬币”来决定。

更复杂的分支预测版本是动态的，并且发生在硬件中，它们根据每一个条件分支的行为进行猜测。这些动态硬件预测器可能会在程序的生命周期内改变对某个条件分支的预测。

有关分支预测和控制冒险的更多方法，请参见 P&H 4.9。

<!--

### Visuals

:::{figure} images/control-hazard.png
:label: fig-control-hazard
:width: 100%
:alt: "Pipeline waterfall diagram table with five instructions in the first column, and then subsequent columns for 9 cycles. Each instruction steps through IF, ID, EX, M, and WB, staggered from the instruction before it, illustrating a control hazard where branch outcome uncertainty affects following instructions."

Waterfall diagram for control hazard with conditional branches.
:::

:::{figure} images/branch-pipeline-diagram.png
:label: fig-branch-pipeline
:width: 100%
:alt: "Branch pipeline diagram showing the full five-stage datapath with labeled stages. The branch comparator in the EX stage is highlighted, along with the PCSel control signal, showing when branch decision information becomes available in the pipeline."

Pipeline diagram showing branch results are ready during MEM.
:::

:::{figure} images/control-hazard-branch.png
:label: fig-control-hazard-branch
:width: 100%
:alt: "Control-hazard waterfall diagram table for the branch-taken case showing flushed or redirected subsequent instructions."

Waterfall diagram if conditional branch taken.
:::

:::{figure} images/control-hazard-no-branch.png
:label: fig-control-hazard-no-branch
:width: 100%
:alt: "Control-hazard waterfall diagram table for the branch-not-taken case showing normal fall-through instruction flow."

Waterfall diagram if conditional branch **not** taken.
:::
-->

## 总结

### 结论$\dots$

流水线的代价之一是它会引入流水线冒险。**冒险**通常是指 CPU 指令流水线中某些环节存在的问题，可能导致下一条指令执行不正确。

我们讨论三种类型的冒险：

* 结构冒险（硬件不足）
* 数据冒险（在计算中使用过时的值）
* 控制冒险（执行错误的
指令）。

### 教材阅读

P&H 4.8、4.10

### 补充参考资料

### 练习

#### 短练习

**官方练习（先自己想一想，再展开解答对照）**

1. **判断正误**：为寄存器堆设置两个“读”端口以及一个“写”端口，可以解决两条指令同时读写同一寄存器的冒险。

<details>
<summary>官方解答</summary>

**错误。** 为 RegFile 增加独立端口允许多条指令同时访问 RegFile（例如一条指令读取两个操作数的值，而另一条指令正在写入一个返回寄存器）。然而，如果两条指令同时读写同一个寄存器，这就不起作用。针对这种数据冒险，一些解决方案可以是停顿后一条指令，或者从前一条指令转发读取值，从而完全绕过 RegFile。

</details>

**官方练习（先自己想一想，再展开解答对照）**

2. **判断正误**：在没有前递或双泵的情况下，数据冒险通常会导致 3 个停顿。

<details>
<summary>官方解答</summary>

**正确。** 下一条指令必须等待前一条指令完成 EX、MEM 和 WB，才能开始自己的 EX。

</details>

**官方练习（先自己想一想，再展开解答对照）**

3. **判断正误**：所有数据冒险都可以通过转发解决。

<details>
<summary>官方解答</summary>

**错误。** lw 之后的冒险无法仅靠转发完全解决，因为在 MEM 阶段结束之前输出尚不可知。除了从 MEM/WB 流水线寄存器转发到 EX 阶段之外，我们仍然需要停顿。

</details>

**官方练习（先自己想一想，再展开解答对照）**

4. **判断正误**：停顿是解决控制冒险的唯一方法。

<details>
<summary>官方解答</summary>

**错误。** 还有其他更先进的技术，例如分支预测，它预测分支将走哪条路径，并在预测错误时冲刷流水线。

</details>