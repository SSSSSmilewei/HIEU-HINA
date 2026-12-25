> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 控制逻辑设计

### 学习目标

* 给定一条指令，识别控制信号。
* 解释如何将 ROM 用于控制逻辑，以把指令位（“地址输入”）转换为控制信号（“字输出”）。
* 用 ROM 和组合逻辑模块实现控制逻辑。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 20.4 - Single-Cycle CPU Control: Control Logic Design》<https://www.youtube.com/embed/VZHbfvhIEq8>

>

本节讨论如何实现**控制器**，即控制逻辑模块。下面是来自[本章引言](/courses/cs61c/learn/lec03#学习目标)的 fig-five-step-single-cycle-control，以帮助你回忆。

> 此处官方笔记嵌入了另一节的内容（#fig-five-step-single-cycle-control），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/datapath/>

### 复习控制信号

继续之前，请复习以下视频，该视频练习识别并设置用于为两条不同指令设定数据通路操作的控制信号：`sw` 和 `beq`。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 20.2 - Single-Cycle CPU Control: Datapath Control》<https://www.youtube.com/embed/wM85LGWD54U>

然后，确认 tab-control-truth-table 中所示指令子集的控制信号。

| 指令 | PCSel | ImmSel | BrUn | ASel | BSel | ALUSel | MemRW | RegWEn | WBSel |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `add` | +4 | * | * | Reg | Reg | Add | Read | 1 | ALU |
| `sub` | +4 | * | * | Reg | Reg | Sub | Read | 1 | ALU |
| `addi` | +4 | I | * | Reg | Imm | Add | Read | 1 | ALU |
| `lw` | +4 | I | * | Reg | Imm | Add | Read | 1 | Mem |
| `sw` | +4 | S | * | Reg | Imm | Add | Write | 0 | * |
| `beq` | (tab-branch-truth-table) | B | * | PC | Imm | Add | Read | 0 | * |
| `bne` | (tab-branch-truth-table) | B | * | PC | Imm | Add | Read | 0 | * |
| `blt` | (tab-branch-truth-table) | B | 0 | PC | Imm | Add | Read | 0 | * |
| `bltu` | (tab-branch-truth-table) | B | 1 | PC | Imm | Add | Read | 0 | * |
| `jalr` | ALU | I | * | Reg | Imm | Add | Read | 1 | PC+4 |
| `jal` | ALU | J | * | PC | Imm | Add | Read | 1 | PC+4 |
| `auipc` | +4 | U | * | PC | Imm | Add | Read | 1 | ALU |

请记住，分支会根据[分支比较器模块](/courses/cs61c/learn/lec21#分支比较器模块)的输出有条件地更新 PC。该模块的输出信号 `BrEq` 和 `BrLT` 会送入控制逻辑，控制逻辑随后设置接入 `PCSel` 多路选择器的 `PCSel` 选择信号。见下面的部分真值表（tab-branch-truth-table）。

| 指令 | 分支？ | BrEq | BrLT | PCSel |
| :--- | :--: | :--: | :--: | :--: |
| `beq` | 不跳转 | 0 | * | +4 |
| `beq` | 跳转 | 1 | * | ALU |
| `bne` | 不跳转 | 1 | * | +4 |
| `bne` | 跳转 | 0 | * | ALU |
| `blt` | 跳转 | * | 1 | ALU |
| `bltu` | 跳转 | * | 1 | ALU |

### 控制逻辑 / 控制器

**控制逻辑子电路**（即**控制器**）接收指令位（以及 `BrEq`、`BrLT`），并输出执行该指令所需的所有控制信号。这些控制信号列于 tab-controller-signals 中。

| 名称 | 位宽 | 用途 |
| :--- | :--- | :--- |
| `PCSel` | 1 | 对于所有分支被采用（根据分支比较器输出）的 B 型指令以及所有跳转指令，选择 ALU 输入。对于所有其他指令，选择 PC+4 输入。 |
| `ImmSel` | 3 | 选择指令格式，以便立即数生成器能够正确提取立即数。参见[立即数生成器一节](/courses/cs61c/learn/lec20#立即数生成器模块)中的 tab-immgen-operations |
| `RegWEn` | 1 | 如果指令写入寄存器则为 1，否则为 0。 |
| `BrUn` | 1 | 如果分支指令是无符号的则为 1，如果分支指令是有符号的则为 0。对于所有其他指令，无关紧要。 |
| `ASel` | 1 | 选择是将 `rdata1`（`RegReadData1`）中的数据还是 PC 发送到 ALU。 |
| `BSel` | 1 | 选择是将 `rdata2`（`RegReadData2`）中的数据还是立即数发送到 ALU。 |
| `ALUSel` | 4 | 选择 ALU 的正确操作。参见[ALU 一节](/courses/cs61c/learn/lec20#算术逻辑单元alu)中的 tab-alu-operations。 |
| `MemRW` | 1 | 如果指令写入内存则为 1，否则为 0。 |
| `WBSel` | 2 | 选择将来自 DMEM 的内存读取数据、ALU 输出还是 PC+4 写入 `rd`。 |

一般来说，实现控制逻辑有两种方法：

1. **只读存储器（ROM）**：ROM 在给定输入地址处读出字。由于 ROM 是只读的，它在设计时就被填入所需的 1 和 0。

    ROM 的规则结构意味着它可以很容易地被设计和重新编程，以修复错误（例如在原型设计期间）或添加指令（例如压缩指令的扩展）。在手动设计控制逻辑时，ROM 也很受欢迎，就像本课程中那样。

1. **组合逻辑**，使用 AND、OR 和 NOT 逻辑门。在实际芯片设计中，控制通常用逻辑门设计，因为它比 ROM 方案更紧凑且快得多。如今，芯片设计者使用逻辑综合工具将真值表转换为逻辑门网络。参见[下文](#组合逻辑方法)中的这种方法。

### ROM 方法

在本课程中，我们实现 fig-control-design 中的控制器设计，它有两个子电路：

1. **只读存储器（ROM）**：ROM 接收由指令位构成的 9 位地址，然后输出一个 14 位“字”，该字可被译码为所需的控制信号。

2. **是否采用分支？** 组合逻辑块接收分支比较器的输出，并输出 `PCSel` 控制信号。

![控制器设计，包含 ROM 块和译码器符号，从指令位生成大多数控制信号，以及一个根据 BrEq 和 BrLT 生成 PCSel 的采用分支逻辑块。](/learn/cs61c/assets/datapath-control-design.webp)

*建议的控制设计包含两个部分。*

> **提示**：指令位
>
> 为什么我们只需要 9 个指令位 `inst[30, 14:12, 6:2]`？
>

> **注**：显示答案
>
> 通过减少地址输入，我们可以减小 ROM 的大小。
>
> 在 RV32I 中，指令类型由字段 `opcode`、`funct3` 和 `funct7` 定义，其中后两个字段是否存在取决于指令格式类型。这将意味着我们的 ROM 需要 17 位宽的地址。
>
> 然而，进一步检查后，我们意识到其中几个位字段是冗余的，从而为 RV32I 得到一个“9 位 ISA”：
>
> * `inst[6:2]`：7 位宽的 `opcode` 字段中的五个不同位。在 RV32I 中，只有 `opcode` 的高五位是不同的。低两位 `inst[1:0]` 在 RV32I 中是固定的，因为它们保留给扩展（例如压缩指令）。
> * `inst[14:12]` `funct3` 字段中的三个不同位。
> * `inst[30]`：7 位宽的 `funct7` 字段中唯一不同的位。这个单独的位区分 `add` 与 `sub`，以及 `sll` 与 `srl`（更多细节参见[本节](/courses/cs61c/learn/lec13#r-型的设计决策)）。
>
> 换句话说，在 RV32I 中，指令类型仅使用 **9 位** 进行编码。

> **提示**：译码器
>
> 译码器做什么？
>

> **注**：显示答案
>
> 译码器接收来自 ROM 的 14 位输出字，并将其拆分为 tab-controller-signals 中的控制信号，*除了* `PCSel` 之外。

> **提示**：`PCSel` 控制信号
>
> 为什么我们需要“第 2 部分”？为什么 `PCSel` 不直接在 ROM 中编码？

> **注**：显示答案
>
> `PCSel` 控制信号无法在 ROM 中编码，因为对于 B-Type/分支指令，它依赖于 `BrEq` 和 `BrLT`。这些信号由分支比较器（来自数据通路）计算，而分支比较器依赖于由 ROM 单元的控制信号驱动的数据通路元件的输出。
> 为完成控制逻辑，将“Take branch?”块实现为组合逻辑，以驱动 `PCSel` 输出。

> **提示**：稳定的波形
>
> 我们如何确保 `PCSel` 是稳定的？

> **注**：显示答案
>
> 由于控制逻辑的两个“部分”使用不同的数据信号，而这些信号在时钟周期的不同部分才稳定，因此在周期早期，`PCSel` 可能在 `BrEq` 和 `BrLT` 使用 [分支比较器](/courses/cs61c/learn/lec21#分支比较器模块) 的稳定输入 `R[rs1]` 和 `R[rs2]` 计算出来之前就持有不正确的值。接近周期结束时，`BrEq` 和 `BrLT` 将稳定，从而将 `PCSel` 设置为正确的值。
>
> 时钟周期必须（至少）足够长，以容纳：
>
> * `ID`：读取寄存器值 `R[rs1]` 和 `R[rs2]`
> * `EX`：用 ALU 计算 `PC + imm`
> * 控制：设置 `BrUn`（以及所有其他基于 `inst` 的信号）
> * `EX`：使用分支比较器进行比较
> * 控制：基于 `BrEq` 和 `BrLT` 设置 `PCSel`
>

### 组合逻辑方法

由于 ROM 实际上是在一个巨大的 [真值表](#复习控制信号) 上执行查找，我们也可以完全使用 AND、OR 和 NOT 门来实现我们的控制逻辑子电路。我们可以使用可靠的 [乘积之和](/courses/cs61c/learn/lec17#规范形式) 方法来写出规范形式，然后使用布尔代数定律化简表达式。

**示例 1**：假设我们想要实现一个信号，当存在 R-Type 指令时该信号为高。所有 R-Type 指令的操作码都是 `0110011`（指令位 `inst[7:0]`），因此我们对应的布尔表达式是：

$$
\text{R-Type} = (\overline{\texttt{inst}[6]} \cdot \texttt{inst}[5] \cdot \texttt{inst}[4] \cdot \overline{\texttt{inst}[3]} \cdot \overline{\texttt{inst}[2]})
$$

**示例 2**：假设我们想要实现 `BrUn` 信号。当存在 B-Type 指令并且该指令的 `funct3` 表示无符号比较时，`BrUn` 信号为高。

| `Instruction` | 操作码 <br/>(`inst[6:0]`) | Funct3<br/>(`inst[14:12]`) |
| :--- | :--- | :--- |
| `beq rs1 rs2 label` | `110 0011` | `000` |
| `bne rs1 rs2 label` | `110 0011` | `001` |
| `blt rs1 rs2 label` | `110 0011` | `100` |
| `bltu rs1 rs2 label` | `110 0011` | `110` |
| `bge rs1 rs2 label` | `110 0011` | `101` |
| `bgeu rs1 rs2 label` | `110 0011` | `111` |

考虑上述相关指令的字段，我们可以为 `BrUn` 写出一个表达式：

$$
\begin{aligned}
\texttt{BrUn} &= (\text{B-Type}) \cdot (\text{Unsigned Compare}) \\
&= (\texttt{inst}[6] \cdot \texttt{inst}[5] \cdot \overline{\texttt{inst}[4]} \cdot \overline{\texttt{inst}[3]} \cdot \overline{\texttt{inst}[2]}) \cdot (\texttt{inst}[13])
\end{aligned}
$$

## 指令时序

### 学习成果

* 练习解读时序图中的波形。
* 给定一条指令，识别通过单周期数据通路的关键路径。
* 基于指令执行的五个阶段近似估算指令时序。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 20.3 - Single-Cycle CPU Control: Instruction Timing》<https://www.youtube.com/embed/eLT0FOLdtn8>

>

我们应该如何为单周期数据通路定时？应该如何设置时钟频率？在本节中，我们使用[RISC-V 指令的五个步骤](/courses/cs61c/learn/lec03#引言)来建立指令时序的近似。

> 此处官方笔记嵌入了另一节的内容（#sec-five-steps），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/datapath/>

### `add` 的时序图

首先，让我们考虑我们钟爱的 `add` 指令中的延迟。回顾 anim-datapath-add-full 中的 `add` 数据通路。

<!-- ::::{figure}
:label: anim-datapath-add-full
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-add-full.pptx
:width: 100%
:title: "Slides tracing through the `add` Datapath (Full)."
:::
The `add` datapath, updated from an [earlier section](/courses/cs61c/learn/lec20#学习成果-1)'s simple `add`-only datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 官方讲座视频（YouTube）：《追踪 `add` 数据通路的幻灯片（完整版）》<https://docs.google.com/presentation/d/e/2PACX-1vTNTZZVVOA6hREQLorL6y7AEwzfidYgLpsBBc9YEAda0Dxih_yFBL3ykPOPSysa7w/pubembed?start=false&loop=false>

*`add` 数据通路，由[较早一节](/courses/cs61c/learn/lec20#学习成果-1)中仅含 `add` 的简单数据通路更新而来。使用菜单栏逐步查看动画，或访问[原始 Google 幻灯片](https://docs.google.com/presentation/d/10ORU8oWu4rSY7J6uSWl_6OxrJLVLt9EQ/edit?usp=sharing)。*

fig-timing-add 展示了在地址 `0x100` 处执行 `add x1 x2 x3` 指令，随后在地址 `0x104` 处执行 `add x6 x7 x9` 的波形。

![两条连续 add 指令的时序波形，展示在一个时钟周期内 PC、指令、寄存器读取、ALU 和写回稳定的过程。](/learn/cs61c/assets/datapath-timing-add.webp)

*`add` 的时序图。仅显示相关信号波形。*

> **注**：fig-timing-add 的说明
>
> 1. **取指**（`IF`）。
>
>     * 在时钟上升沿，用其输入信号更新程序计数器寄存器。经过一定延迟 $t_{clk-to-q}$ 后，程序计数器的值 `0x100` 出现在输出信号 `pc` 上。
>
>     * 同时执行以下操作：[^concurrent]
>
>         * 用简单加法器将 PC 递增到下一条指令。经过一定延迟，信号 `pc + 4` 就绪，其值为 `0x104`，位于 PCSel 多路选择器的输入端。[^bundle-delay]。
>
>         * 从 `IMEM` 取一条指令。经过一定延迟，`inst[31:0]` 更新为 `add x1 x2 x3` 的机器码。
>
> 1. **指令译码**（`ID`）。同时执行以下操作：[^concurrent-2]
>     * 从 RegFile 中读取源寄存器 `rs1` 和 `rs2` 的值。经过一定延迟，输出信号 `R[rs1]` 和 `R[rs2]` 就绪，其值为寄存器 `x2` 和 `x3` 的值。
>     * 对指令进行译码，以确定[控制逻辑信号](#复习控制信号)。
> 1. **执行**（`EX`）。
>     * 使用两个多路选择器选择送入 ALU 的合适输入信号。经过一定延迟，这些输入信号携带两个源寄存器的值。[^mux-delay]
>     * 再经过一定延迟，ALU 的输出信号 `alu` 被设置为两个源寄存器 `x2` 和 `x3` 之和。
> 1. **访存**（`MEM`）。（我们不访问内存，因此分析中不计入内存延迟。）
> 1. **写回**（`WB`）。使用 `WBSel` 多路选择器选择 `alu` 输出信号，作为送入 RegFile 的 `wdata` 输入的 `wb` 信号。经过一定延迟，该信号被设置为两个源寄存器之和。
>
>     此外，还要考虑在时钟上升沿之前保持 `wb` 信号稳定所需的建立时间。
>
> [^concurrent]: 这些过程花费的时间相当，但哪个更长取决于具体技术。在 fig-timing-add 中，加法器恰好比 `IMEM` 内存取指完成得更快。
>
> [^concurrent-2]: 在 fig-timing-add 中，指令的控制逻辑译码恰好比 `RegFile` 寄存器读取完成得更快。在后续分析中，我们将假定这种先后顺序。
>
> [^bundle-delay]: 注意，波形表示的是具有十六进制值的线束（可与时钟的二进制高低信号相对照）。PC 输出 `pc` 线束同时更新，因为[触发器](/courses/cs61c/learn/lec18#寄存器内部是什么触发器)是并行连接的。相比之下，`pc+4` 输出不会同时稳定。由于[加法器](/courses/cs61c/learn/lec19#学习目标)将单比特加法器串联级联，最低有效位比更高有效位更早稳定。在时序图中，我们总是显示向正确值的转变。对于 `pc+4`，这发生在最高有效位的传播延迟之后。
>
> [^mux-delay]: 有两个多路选择器，分别由 ASel 和 BSel 控制。两个传播延迟同时发生，因此我们只计入一个多路选择器的传播延迟。

### 各指令的关键路径延迟

不同指令使用数据通路的不同组件。我们现在更新[关键路径](/courses/cs61c/learn/lec18#计算最大时钟频率)的定义，以考虑对于给定指令而言_重要_的、时钟控制元件输入与输出之间的路径。例如，访问 DMEM 对 `add` 不重要，而准备要写回的 RegFile 数据对 `sw` 不重要。

| 延迟 | 描述 |
| :-- | :-- |
| $t_{\texttt{clk-to-q}}$ | 将寄存器输入值传输到输出的 clk-to-q 延迟。 |
| $t_{\texttt{setup}}$ | 在时钟上升沿之前保持寄存器输入稳定的建立时间。 |
| $t_{\texttt{mux}}$ | 通过多路选择器的传播延迟；假设所有多路选择器具有相同延迟。 |
| $t_{\texttt{add}}$ | 通过简单加法器将 PC 递增到下一条指令的传播延迟。 |
| $t_{\texttt{RegFile}}$ | 从 RegFile 读取寄存器值的延迟。 |
| $t_{\texttt{IMEM}}$ | 从 IMEM 读取指令的延迟。 |
| $t_{\texttt{DMEM}}$ | 从 DMEM 读取一个字的延迟。 |
| $t_{\texttt{ALU}}$ | 通过 ALU 的传播延迟。 |
| $t_{\texttt{Imm}}$ | 通过立即数生成器的传播延迟。 |
| $t_{\texttt{BrComp}}$ | 通过分支比较器的传播延迟。 |

> **提示**：计算每条指令沿关键路径的延迟。
>
> 1. `add`
> 1. `lw`
> 1. `beq`
>
> 选项：
> * **A.** $t_{\texttt{clk-to-q}} + t_{\texttt{Add}} + t_{\texttt{IMEM}} + t_{\texttt{RegFile}} + t_{\texttt{BrComp}} + t_{\texttt{ALU}} + t_{\texttt{DMEM}} + t_{\texttt{mux}} + t_{\texttt{Setup}}$
> * **B.** $t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + t_{\texttt{RegFile}} + 2 \cdot t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{Setup}}$
> * **C.** $t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + \max\{t_{\texttt{RegFile}}, t_{\texttt{Imm}}\} + t_{\texttt{ALU}} + 2 \cdot t_{\texttt{mux}} + t_{\texttt{DMEM}} + t_{\texttt{Setup}}$
> * **D.** $t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + \max\{t_{\texttt{RegFile}}, t_{\texttt{Imm}}\} + t_{\texttt{ALU}} + 3 \cdot t_{\texttt{mux}} + t_{\texttt{Setup}}$
> * **E.** 其他
>

> **注**：显示 `add` 的答案
>
> **B**。我们考虑两个“循环”[^concurrent-2]：
>
> * PC 更新循环，从 PC 输出测量到 PC 输入：$t_{\texttt{clk-to-q}} + t_{\texttt{Add}} + t_{\texttt{mux}} + t_{\texttt{setup}}$
> * 经过 ALU 的循环，从 PC 输出测量到 RegFile 输入：$t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + t_{\texttt{Reg}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{mux}} + t_{\texttt{setup}}$
>
$$
\begin{aligned}
\text{Critical path delay}
  =& t_{\texttt{clk-to-q}} \\
    & + \max \{ t_{\texttt{Add}} + t_{\texttt{mux}}, t_{\texttt{IMEM}} + t_{\texttt{Reg}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{mux}} \} \\
    & + t_{\texttt{setup}} \\
  =& t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + t_{\texttt{Reg}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{mux}} + t_{\texttt{setup}} \\
  =&t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + t_{\texttt{RegFile}} + 2 \cdot t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{Setup}}
\end{aligned}
$$
>
> 关键路径使用经过 ALU 的较长循环。

<!-- ::::{figure}
:label: anim-datapath-beq-full
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-beq-full.pptx
:width: 100%
:title: "Slides tracing through the `beq` Datapath (Full)."
:::
The `beq` datapath, updated from an [earlier section](/courses/cs61c/learn/lec21#学习成果-1)'s simpler datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 官方讲座视频（YouTube）：《逐步讲解 `beq` 数据通路的幻灯片（完整版）。》<https://docs.google.com/presentation/d/e/2PACX-1vRFDNojlD-1rvzMR9dQTJ8JZ2CllIZwaS6yYCdE1CumfoKjRXqeOekErcrTywda-w/pubembed?start=false&loop=false>

*`beq` 数据通路，更新自[前面的小节](/courses/cs61c/learn/lec21#学习成果-1)中更简单的数据通路。使用菜单栏逐步查看动画，或访问[原始 Google 幻灯片](https://docs.google.com/presentation/d/1iI-seGm2A7lSpHoGKM81b67utfyINT1H/edit?usp=sharing)。*

> **注**：显示 `beq` 的答案
>
> **E**。其他。
>
> 我们将这个推导留给你。注意，你可能需要为控制逻辑设置新的占位延迟……！

<!-- ::::{figure}
:label: anim-datapath-lw-full
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-lw-full.pptx
:width: 100%
:alt: "Full lw datapath trace slide including IMEM fetch, ALU address generation, DMEM read, and writeback mux path to RegFile."
:title: "Slides tracing through the `lw` Datapath (Full)."
:::
The `lw` datapath, updated from an [earlier section](/courses/cs61c/learn/lec21#学习成果)'s simpler datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 官方讲座视频（YouTube）：《逐步讲解 `lw` 数据通路的幻灯片（完整版）。》<https://docs.google.com/presentation/d/e/2PACX-1vQqpuC67HJ6YsCXhnQ5YA1zqtUPBy-KRSnwjJzHgYdry8wwPkA6fm5pvToseVpxhQ/pubembed?start=false&loop=false>

*`lw` 数据通路，更新自[前面的小节](/courses/cs61c/learn/lec21#学习成果)中更简单的数据通路。使用菜单栏逐步查看动画，或访问[原始 Google 幻灯片](https://docs.google.com/presentation/d/1QV6naVOhLr3PVoKszzY-ipUCigknXs3D/edit?usp=sharing)。*

> **注**：显示 `lw` 的答案
>
> **C**。Load 在数据通路的全部五个阶段都使用硬件。我们仍然考虑经过数据通路的两个“循环”[^concurrent-2]：
>
> * PC 更新循环，仍然从 PC 输出测量到 PC 输入。
> * 长得多的循环，从 PC 输出经过 ALU _和_ DMEM，测量到 RegFile 输入。我们现在考虑 Load 的额外硬件：
>   * **指令译码**：立即数生成块设置 `imm`，同时 RegFile 读取源寄存器值 `R[rs1]`。我们将此延迟表示为两者中较大者，$\max\{t_{\texttt{RegFile}}, t_{\texttt{Imm}}\}$。
>   * **执行**：ALU 输出计算内存地址，因此产生 $t_{\texttt{ALU}}$。
>   * **内存**：DMEM 读取现在很重要，因此产生 DMEM 读取时间，$t_{\texttt{DMEM}}$。
>
$$
\begin{aligned}
\text{Critical path delay}
  =& t_{\texttt{clk-to-q}} \\
   & + \max \{ t_{\texttt{add}} + t_{\texttt{mux}}, \\
   & t_{\texttt{IMEM}} + t_{\texttt{Imm}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{DMEM}} + t_{\texttt{mux}}, \\
   & t_{\texttt{IMEM}} + t_{\texttt{RegFile}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{DMEM}} + t_{\texttt{mux}} \} \\
   & + t_{\texttt{setup}} \\
  =& t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + \max\{t_{\texttt{RegFile}}, t_{\texttt{Imm}}\} + t_{\texttt{ALU}} + 2 \cdot t_{\texttt{mux}} + t_{\texttt{DMEM}} + t_{\texttt{setup}}
\end{aligned}
$$

> **注意**：Load 使用全部[五个步骤](/courses/cs61c/learn/lec03#引言)！
>
> 虽然几乎所有指令都使用五个步骤中的三个或四个，但 Load 是唯一既必须从 DMEM（内存）读取、_又_必须写回 RegFile 的指令。

### 单周期数据通路的时钟很慢

为了确定单周期数据通路的**时钟频率**，我们计算每条指令关键路径的延迟，然后将时钟周期设为所有指令中产生的**最坏情况**延迟。

为了给我们之前的分析提供一些具体数值，我们将用 tab-timing-steps _简化_ 我们的时间估计，它假设 [RISC-V 指令的五个步骤](/courses/cs61c/learn/lec03#引言) 中每一步的时序都由主要功能硬件单元主导。

| 步骤 | 操作时间 | 主要硬件单元 |
| :--- | :--- | :--- |
| 指令取指 (`IF`) | 200 ps | 从 IMEM 读取一个指令字。 |
| 指令译码 (`ID`) | 100 ps | 从 RegFile 读取寄存器值。 |
| 执行 (`EX`) | 200 ps | 在 ALU 中执行算术/逻辑运算。 |
| 访存 (`MEM`) | 200 ps | 从 DMEM 读取或向 DMEM 写入数据。 |
| 写回 (`WB`) | 100 ps | 写回 RegFile。对于单周期，我们假设这是 WBSel 多路选择器的延迟加上建立时间。 |

然后，我们可以为一条使用所有阶段的指令——比如我们之前的 `lw` 指令——生成 fig-timing-phases 中的简化时序图。
我们还可以构造
tab-timing-instructions，它展示了各种指令格式所需的时间。

![基于阶段的时序图，标注了用于近似单周期指令延迟的 IF、ID、EX、MEM 和 WB 区间。](/learn/cs61c/assets/datapath-timing-phases.webp)

*单周期数据通路中 [RISC-V 指令的五个步骤](/courses/cs61c/learn/lec03#引言) 的近似时序图。*

| 指令 | IF (200ps) | ID (100ps) | EX (200ps) | MEM (200ps) | WB (100ps) | 总计 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `add` | X | X | X | | X | 600ps |
| `beq` | X | X | X | | | 500ps |
| `jal` | X | X | X | | X | 600ps |
| `lw` | X | X | X | X | X | 800ps |
| `sw` | X | X | X | X | | 700ps |

虽然上面的 tab-timing-instructions 展示了完成每条指令的最短时间，但我们注意到，单周期数据通路与所有同步数字系统一样，共享同一个时钟。

> **注意**：单周期数据通路按最慢的指令来定时
>
> 尽管有些指令可以快到 500 ps，但我们的单周期数据通路设计要求每条指令的时间都为 **800 ps**，因为我们必须将时钟周期设置为能容纳最慢的指令：**loads**。
>
> 在我们的单周期数据通路中，这意味着**最大时钟频率为 1.25 GHz**——尽管每个单独阶段最多只花费 200 ps。

我们进一步注意到，每条指令的关键路径通常涉及按_顺序_访问主要硬件单元。换句话说，在每个时钟周期的大部分时间里，我们的大部分硬件都处于空闲状态，并没有在计算额外的数据！

我们将在接下来的_流水线_数据通路设计中解决这些性能问题以及更多问题。敬请期待！

## 控制与状态寄存器

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 20.1 讲 - 单周期 CPU 控制：控制与状态寄存器》<https://www.youtube.com/embed/WgV4h7NTp5U>

>

到目前为止，我们已经设计了数据通路和控制逻辑，以支持 RV32I 基础 ISA 中的指令，从而运行任何编译后的 C 程序。我们仍然缺少每台计算机都必需的一些组件。

### 控制与状态寄存器（CSRs）

**控制和状态寄存器**（CSR）与寄存器堆（`x0`-`x31`）是分开的。CSR 不在基础 ISA 中，但几乎对每个实现都是必需的。由于 ISA 是模块化的，CSR 对于计数器和定时器，以及与外围设备的通信是必要的。换言之，CSR 监视状态和性能，例如统计已执行的周期数，以及与外围设备（如打印机）或同一芯片上的其他单元（如浮点协处理器）通信。

RISC-V ISA 为寻址最多 4096 个 CSR 留出了空间。通信通常通过将控制字放入寄存器供外围设备读取来完成；完成后，外围设备将其状态（就绪、等待或完成）放回该寄存器。有时这种通信只是一个位，类似于邮政服务的邮箱，竖起旗标表示邮件已准备好被取走。这就是为什么处理器中的单比特信息被称为标志，我们“设置”和“清除”它们。

在 [RISC-V 特权 ISA 规范，第 II 卷 第 2 章](https://docs.riscv.org/reference/isa/priv/priv-csrs.html) 中阅读更多关于 CSR 的内容。

#### CSR 指令格式

CSR 指令在它们自己的标准扩展模块中，与基础 ISA 分开。CSR 指令格式类似于 [I-Type](/courses/cs61c/learn/lec13#学习成果-2)，不同之处在于高 12 位字段保留给 CSR 地址 `csr`（而不是立即数 `imm`）。

tab-csr-types 展示了 CSR 指令的两种指令格式类型：

<table style="border: 1px solid black; border-collapse: collapse; font-family: monospace; width: 100%;">
  <thead>
    <tr style="background-color: #f2f2f2;">
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>31</span><span>25</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>24</span><span>20</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>19</span><span>15</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>14</span><span>12</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>11</span><span>7</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>6</span><span>0</span></div></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td colspan="2" style="border: 1px solid black; text-align: center;">csr</td>
      <td style="border: 1px solid black; text-align: center;">rs</td>
      <td style="border: 1px solid black; text-align: center;">funct3</td>
      <td style="border: 1px solid black; text-align: center;">rd</td>
      <td style="border: 1px solid black; text-align: center;">opcode</td>
    </tr>
    <tr>
      <td colspan="2" style="border: 1px solid black; text-align: center;">csr</td>
      <td style="border: 1px solid black; text-align: center;">uimm</td>
      <td style="border: 1px solid black; text-align: center;">funct3</td>
      <td style="border: 1px solid black; text-align: center;">rd</td>
      <td style="border: 1px solid black; text-align: center;">opcode</td>
    </tr>
  </tbody>
</table>

* **寄存器操作数** `rs`：使用源寄存器。
* **立即数操作数**，`uimm`：使用一个 5 位立即数值，该值总是零扩展到 32 位。（不对状态位执行算术运算）。

所有 CSR 指令的 `opcode` 字段均为 `1110011`（SYSTEM）。

#### CSR 指令

> **注**：本节来自 RISC-V ISA
>
> 在 [RISC-V 非特权规范，第 I 卷 第 6 章](https://docs.riscv.org/reference/isa/unpriv/zicsr.html) 的 Zicsr 扩展中阅读更多关于 CSR 指令的内容。

tab-csr-instructions-reg 中的指令通常通过在 CSR 和通用寄存器之间交换值来工作。

| 指令 | `rd` 为 `x0` | `rs1` 为 `x0` | 读取 CSR | 写入 CSR |
| :--- | :--- | :--- | :--- | :--- |
| CSRRW | 是 | - | 否 | 是 |
| CSRRW | 否 | - | 是 | 是 |
| CSRRS/CSRRC | - | 是 | 是 | 否 |
| CSRRS/CSRRC | - | 否 | 是 | 是 |

* **CSRRW（原子读/写 CSR）** 指令将特定 CSR 的值复制到目标寄存器（`rd`），同时将源寄存器（`rs1`）的值复制[^atomic]到该 CSR 中。
* **CSRRS（原子读取并设置 CSR 中的位）** 指令读取 CSR 的值并将其写入目标 `rd`，同时设置[^atomic] CSR 中与最初位于 `rs1` 中的高位相对应的位（如果该 CSR 位可写）。
* **CSRRC（原子读取并清除 CSR 中的位）** 指令的工作方式与 CSRRS 类似，不同之处在于现在 `rs` 的高位将导致 CSR 中相应的位被同时清除[^atomic]（如果该 CSR 位可写）。
* 在所有指令中，如果 `rd` 为 `x0`，则该指令不得读取 CSR，也不得引起任何可能在读取 CSR 时发生的副作用。

[^atomic]: 这些成对的并发操作被称为**原子**操作；我们稍后讨论这一概念。

tab-csr-instructions-imm 中的立即数操作数指令与对应的寄存器操作数指令工作方式类似。这些指令根据一个 5 位无符号立即数 `uimm` 字段更新 CSR，该字段会零扩展至 32 位。

| 指令 | `rd` 为 `x0` | `uimm` 为 `0` | 读取 CSR | 写入 CSR |
| :--- | :--- | :--- | :--- | :--- |
| CSRRWI | 是 | - | 否 | 是 |
| CSRRWI | 否 | - | 是 | 是 |
| CSRRSI/CSRRCI | - | 是 | 是 | 否 |
| CSRRSI/CSRRCI | - | 否 | 是 | 是 |

有些伪指令不读取 CSR，而是选择设置 `rd=x0`：

* `csrw csr rs1` 为 `csrrw x0 csr rs1`。这条伪指令只是将 `rs1` 写入指定的 CSR。
* `csrwi csr uimm` 为 `csrrwi x0 csr uimm`。这条伪指令只是将 `uimm` 写入指定的 CSR。

#### 实现

实现 CSR 和 CSR 指令并不是“魔法”；与 RegFile 一样，CSR 也只是一组寄存器。不过，时钟和写使能信号仍然必不可少，以避免意外“涂写”任何 CSR。

### 系统指令

基础指令集中还有几条指令共享相同的 SYSTEM 操作码 `1110011`，你不可避免地会遇到它们：

* `ecall`（I-Type）向支持执行环境（OS）发出请求，例如系统调用（又称 **syscalls**）
* `ebreak` –（I-Type）用于（例如由调试器）将控制权转移到调试环境。
* `fence` – 按其他线程或协处理器所观察到的顺序，对内存（和 I/O）访问进行排序。

> **注**：阅读 RV32I 基础 ISA
>
> * [第 2.1.8 节：环境调用与断点](https://docs.riscv.org/reference/isa/unpriv/rv32.html#ecall-ebreak)：`ecall`，`ebreak`
> * [第 2.1.7 节：内存排序指令](https://docs.riscv.org/reference/isa/unpriv/rv32.html#fence)：`fence`
>

## 总结

### 结论$\dots$

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 19.7 - Single-Cycle CPU Datapath II: Summary》<https://www.youtube.com/embed/1WTP44UAtp4>

>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 20.5 讲 - 单周期 CPU 控制：总结》<https://www.youtube.com/embed/qgGy_Ra9hr0>

>

我们的**单周期数据通路**是一个同步数字系统，能够以**每条指令一个周期**的方式执行 RISC-V 指令。它被划分为多个执行阶段，每个阶段负责完成某项特定任务。

1. **IF** 取指令：
    * 将地址发送到指令存储器（IMEM），并在该地址处读取 IMEM。
    * 硬件单元：PC 寄存器、+4 加法器、PCSel 多路选择器、IMEM
1. **ID** 指令译码：
    * 根据指令位生成控制信号，生成立即数，并从 RegFile 读取寄存器。
    * 硬件单元：RegFile、ImmGen
1. **EX** 执行：
    * 执行 ALU 操作，并进行分支比较。
    * 硬件单元：ASel 多路选择器、BSel 多路选择器、分支比较器、ALU
1. **MEM** 访存：
    * 从数据存储器（DMEM）读取或向其写入。
    * 硬件单元：DMEM
1. **WB** 写回：
    * 将 PC + 4、ALU 操作的结果或来自存储器的数据写回 RegFile。
    * 硬件单元：WBSel 多路选择器、RegFile

**关键路径**会随指令而变化。并非所有指令都会使用所有硬件单元，因此并非所有指令都会在全部五个执行阶段中活跃（“阶段”是我们在流水线处理器中使用的术语）。

**控制器**（例如控制逻辑子电路）规定如何执行指令，它被实现为 ROM（只读存储器）或逻辑门。

### 教材阅读

P&H 4.1, 4.3, 4.4, 4.5

### 练习

**官方练习（先自己想一想，再展开解答对照）**

1. **判断题**：如果从 IMEM 读取的逻辑延迟降低，那么任何使用单周期数据通路的（非空）程序都会加速。

<details>
<summary>官方解答</summary>

**正确** 因为每条指令都必须在取指令阶段从 IMEM 读取，所以让 IMEM 更快会加速每一条指令。

</details>

**官方练习（先自己想一想，再展开解答对照）**

2. **判断正误**：在单条指令中，是否可能将立即数生成器的输出和 rs2 中的值同时送入 ALU。

<details>
<summary>官方解答</summary>

**错误** 你只能使用立即数生成器或寄存器 rs2 中的值之一。注意在我们的数据通路中，有一个带信号（BSel）的多路选择器，它决定我们使用立即数生成器的输出还是 rs2 中的值。

</details>

**官方练习（先自己想一想，再展开解答对照）**

3. **判断正误**：单周期数据通路对每条指令都会使用所有硬件单元的输出。

<details>
<summary>官方解答</summary>

**错误** 所有单元在每个周期都处于活动状态，但它们的输出可能会被控制信号忽略（门控）。

</details>

**官方练习（先自己想一想，再展开解答对照）**

4. **判断正误**：是否可能并行执行单周期数据通路的各个阶段，以加速单条指令的执行。

<details>
<summary>官方解答</summary>

**错误** 每个阶段都依赖于前一个阶段产生的值（例如，指令译码依赖于取到的指令）。

</details>

5. **判断正误**：存储和加载是唯一需要与 DMEM 进行输入/输出的指令。

<details>
<summary>官方解答</summary>

**正确** 对于所有其他指令，我们不需要读取从 DMEM 读出的数据，因此不需要等待 MEM 阶段的输出。

</details>