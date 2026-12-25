> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 支持加载和存储

### 学习成果

* 实现一个支持加载（I-Type）和存储（S-Type）的数据通路。
* 解释为什么某些控制信号可以标记为“无关项”（*）。
* 为课程项目实现部分加载和存储，并基本了解 DMEM 块的最低要求。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第19.1讲 - 单周期 CPU 数据通路 II：支持加载》<https://www.youtube.com/embed/TnDpXz75SGA>

>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第19.2讲 - 单周期 CPU 数据通路 II：存储的数据通路》<https://www.youtube.com/embed/Sra2m_9mgCU>

>

### 构建具有 DMEM 访问能力的处理器

加载和存储指令参与[五步过程](/courses/cs61c/learn/lec03#引言)的`MEM`阶段。因此，我们引入额外逻辑，将 DMEM 连接到 ALU 和 RegFile。fig-lw-new-blocks 描述了加载指令的 DMEM 访问。

![加载数据通路新增部分：DMEM 连接到由 ALU 计算出的地址，以及一个在 ALU 结果和内存数据之间进行选择的写回多路选择器。](/learn/cs61c/assets/datapath-lw-new-blocks.webp)

*对于加载指令的`MEM`阶段，将 DMEM 连接到 ALU，并在`WB`（写回）阶段之前使用一个多路选择器。*

**DMEM**：为了读取某个地址处的内存，我们使用 ALU 按`alu = R[rs1] + imm`计算该地址。这可以方便地复用算术和逻辑 I-Type 指令的电路。

**多路选择器**：我们现在在 ALU 和 DMEM 之后加入一个多路选择器，它使用控制信号`WBSel`在用于`wdata`的两个值之间进行选择（要写入`R[rd]`的数据）：

* 算术和逻辑 R-Type 或 I-Type 指令：ALU 的输出（`alu`），现在同时连接到`addr`和新的多路选择器。
* 加载指令：DMEM 的输出（`mem`）。

<!-- ::::{figure}
:label: anim-datapath-lw
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-load.pptx
:width: 100%
:title: "Slides tracing through the `lw` Datapath."
:::
The `lw` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file. 
:::: -->

### 追踪加载数据通路

回想一下，[load](/courses/cs61c/learn/lec10#加载字)指令是[I-Type](/courses/cs61c/learn/lec13#加载指令)，因为它们读取一个寄存器、具有一个立即数，并将从内存读取的 32 位值写入一个寄存器。

对于 `lw`，我们使用与 `addi` 类似的数据通路，但使用 ALU 计算要传入 DMEM 的地址。状态更新：

* RegFile：我们**读取** _一个_ 寄存器 `rs1`，并写入一个寄存器 `rd`。要写入的值是一个**字**（同样为 `lw`），它从内存中读取。
* PC：我们从 PC **读取**，并向 PC **写入**。要写入的值是 `pc + 4`。
* DMEM：我们**读取**地址 `R[rs1] + imm` 处的内存字。

> 🎥 官方讲座视频（YouTube）：《追踪 `lw` 数据通路的幻灯片。》<https://docs.google.com/presentation/d/e/2PACX-1vRxeC98vPTgADlY5t3P_seJfptV4jyHqG7xxR6X7tcr52EXVEiCtcOQBg_0cgacHA/pubembed?start=false&loop=false>

*`lw` 数据通路。使用菜单栏逐步浏览动画，或访问 [原始 Google 幻灯片](https://docs.google.com/presentation/d/1UahZFjwYvnpvTWXY9JrPKPvzLzPE00Jg/edit?usp=sharing)。*

1. **取指令**：将 PC 递增到下一条指令（见 [R-Type 数据通路](/courses/cs61c/learn/lec20#追踪-add-数据通路)）。从 IMEM 读取指令 `inst`。

1. **指令译码**：从 RegFile 读取 `R[rs1]`，为 [I-Type 指令](/courses/cs61c/learn/lec13#i-type-的设计决策) 构造立即数 `imm`（见 [I-Type 数据通路](/courses/cs61c/learn/lec20#学习目标-1)）。同时配置控制逻辑：
    * 将 `ImmSel` 配置为 `I` 类型立即数。
    * 将 `RegWEn` 设置为 `1`。
    * 将 `BSel` 设置为 `1`。
    * 将 `ALUSel` 设置为 `Add`。
    * 将 `MemRW` 设置为 `Read`。
    * 将 `WBSel` 设置为 `0`。

    经过一段延迟后，立即数生成器模块将其输出信号 `imm` 更新为相应的符号扩展 32 位立即数值，寄存器值 `R[rs1]` 被读取，并且控制信号被设置。

1. **执行**：由于控制线 `BSel=1` 为 ALU 输入 `B` 选择生成的立即数 `imm`，我们的 ALU 计算 `R[rs1] + imm`。

1. **访存**：读取地址 `alu = R[rs1] + imm` 处的内存。经过一段延迟后，输出信号 `mem` 的值为 `Mem[R[rs1] + imm]`。

1. **写回**：将 DMEM 输出写入目标寄存器，并将 `WBSel` 多路选择器的输出连接到 RegFile 的 `wdata` 输入。

    在下一个时钟上升沿前后，`wdata`、`RegWEn` 和 `rd` 应在 RegFile 的建立时间和保持时间内保持稳定。

### 追踪 Store 数据通路

相比之下，[store](/courses/cs61c/learn/lec10#store-word) 指令则属于 [S-Type](/courses/cs61c/learn/lec13#学习成果-3)，因为它们读取两个寄存器、带有一个立即数，并写入内存。store 不向寄存器写入数据。

我们**不需要**为 store 添加额外的块，但我们需要：

* 升级立即数生成器（Immediate Generator）以支持 S-Type 指令中的立即数；我们鼓励你之后阅读[该节](/courses/cs61c/learn/lec20#立即数生成器模块)。
* 将 `R[rs2]` 连接到 `wdata`（DMEM 输入信号）。

> 🎥 官方讲座视频（YouTube）：《逐步讲解 `sw` 数据通路的幻灯片。》<https://docs.google.com/presentation/d/e/2PACX-1vRiHxdtVBLJ-3cMkMSg7t09c_DM0b4oXInmUggpSThdg0P3Cp4O7gh4ojtZhFfd8g/pubembed?start=false&loop=false>

*`sw` 数据通路。使用菜单栏逐步浏览动画，或访问[原始 Google 幻灯片](https://docs.google.com/presentation/d/1QO1RMuVSP-5Y_18RVc8Oy_QMXSK0JYqN/edit?usp=sharing)。*

1. **取指**：将 PC 递增到下一条指令（见 [R-Type 数据通路](/courses/cs61c/learn/lec20#追踪-add-数据通路)）。

1. **指令译码**：从 RegFile 中取出 `R[rs1]` 和 `R[rs2]`，并为 S-Type 指令构造立即数 `imm`。同时配置控制逻辑（见下文）。

1. **执行**：因为控制线 `BSel=1` 为 ALU 输入 `B` 选择生成的立即数 `imm`，所以我们的 ALU 计算 `R[rs1] + imm`。

1. **访存**：通过保持 `addr` 和 `wdata`（DMEM 输入），在地址 `alu = R[rs1] + imm` 处写入内存。 

    在下一个上升时钟边沿前后，`wdata`（DMEM 输入）、`MemRW` 和 `addr` 应在 DMEM 的建立时间和保持时间期间保持稳定。

1. **写回**：（我们不写入 RegFile，因此跳过此步骤。）

> **注**：存储指令的控制信号
>
> * 将 `ImmSel` 配置为 `S` 型立即数。
> * 将 `RegWEn` 设为 `0`。这意味着**不**写回 RegFile。
> * 将 `BSel` 设为 `1`。
> * 将 `ALUSel` 设为 `Add`。
> * 将 `MemRW` 设为 `Write`。这意味着在下一个上升时钟边沿写入 `DMEM`。
> * 将 `WBSel` 设为 _任意值_。
>
> 我们**不关心**信号 `WBSel`，因为 `RegWEn` 被设为 `0`。我们将“don't care”写作 `*`，这意味着对于存储指令，`WBSel` 可以是 `0` 或 `1`。
>

### 部分加载与存储：课程项目细节

本节讨论如何实现部分加载和存储。本节中的细节特定于课程项目。我们首先介绍课程项目的 DMEM 块的附加功能。

> **注**：复习部分加载和存储
>
> 我们建议你在继续之前复习关于部分加载和存储的[上一节](/courses/cs61c/learn/lec10#部分加载与存储)。

回顾[前面的章节](/courses/cs61c/learn/lec10#字节序与对齐)，根据 RISC-V 标准，字的加载和存储应指定字对齐的地址。因此，本课程（以及课程项目）中的 DMEM 内存访问遵循以下约定：

* 所有 DMEM 内存访问都是**字**访问。地址必须为 32 位宽，并且是 **4 的倍数**。
* 加载一次读取一个字（4 字节）。
* 存储一次最多写入 4 字节，由[位掩码](/courses/cs61c/learn/lec06#c-位运算)指定。

考虑 fig-aligned-memory，它展示了内存中的每个字节，每个字节由其 32 位地址指代。

* 在一次访问中，DMEM 可以访问图中某个红框内的一组 4 个字节，例如内存地址 `0-1-2-3` 或 `12-13-14-15` 处的字节。
* 在一次访问中，DMEM 不能访问图中跨越两个红框的一组 4 个字节，例如内存地址 `13-14-15-16` 处的字节。这将需要两次访问。

![按字节寻址的内存按行绘制，每个对齐的 4 字节字边界周围都有红框，用以说明有效的字访问。](/learn/cs61c/assets/datapath-aligned-memory.svg)

*对齐内存示意图（每 4 个字节周围有红框）。*

> **注**：不要考虑字节序
> 当你试图将一组 4 个字节解释为一个字（例如整数、地址）并对其进行某些计算时，字节序才有意义。在这个抽象层次上，我们只需要关心加载和存储了哪些位，而不关心它们的含义。

#### 字对齐的 DMEM

* **DMEM 强制内存访问使用 4 bytes 的倍数地址。** DMEM 总是将你提供的任何地址的低 2 bits 清零（即向下舍入到最接近的 4 的倍数），然后从这个修改后的地址开始访问 4 bytes。

    例如，如果你给 DMEM 的地址为 `19` = `0b010011`，DMEM 会将低 2 bits 清零得到 `16` = `0b010000`，然后从这个修改后的地址开始访问 4 bytes（`16-17-18-19`）。

    你不需要自己将低 2 bits 清零——提供的 DMEM 实现会自动对你提供的任何地址执行此操作。

* **假设指令中的内存访问不跨越字边界**。所有指令都应遵循 RV32I 标准约定，并且不会在内存中跨越字边界（即，单次访问永远不会跨越 fig-aligned-memory 中的红线）。
  * 所有 `lw` 和 `sw` 指令将使用以 `0b00` 结尾的内存地址（即是 4 的倍数）。
  * 所有 `lh`、`lhu`、`sh` 指令将使用以 `0b00`、`0b01` 或 `0b10` 结尾的内存地址（绝不会是以 `0b11` 结尾的地址[^why]）。
  * 所有 `lb`、`lbu`、`sb` 指令使用任意内存地址。[^why]

* **DMEM 仅使用低 16 bits**。由于 Logisim 大小限制，内存单元仅使用所提供地址的低 16 bits，丢弃高 16 bits。这意味着内存最多只能存储 $2^{16}$ 字节的数据。

    提供的测试将始终将地址的高 16 bits 设置为 0，你编写的任何测试在与内存交互时都应避免使用高 16 bits。

* **部分存储**：有关部分存储的详细信息（例如单元测试），请参见下文。

[^why]: We leave it to you to determine why these cases would/would not cross 32-bit word boundaries.

#### 部分加载

课程项目中的 `partial_load.circ` 电路旨在接收从 DMEM 读取的 32 bits 数据，提取相关数据，然后处理这些数据以放入 32-bit 寄存器。该子电路的信号见 tab-partial-load。

| **名称** | **方向** | **位宽** | **描述** |
| :--- | :--- | :--- | :--- |
| `Instruction` | 输入 | 32 | 正在执行的加载指令。 |
| `MemAddress` | 输入 | 32 | 要读取的内存地址。[^addr-vs-access] |
| `DataFromMem` | 输入 | 32 | 从 DMEM 读取的数据。 |
| `DataToReg` | 输出 | 32 | 要放入寄存器的数据。 |

[^addr-vs-access]: 重要：`MemAddress` 地址（例如，由指令计算得出）的低两位不会被清零。但是，DMEM 会在访问内存之前将地址转换为 4 的倍数。

**行为**：对于加载，DMEM 将始终从 4 bytes 的倍数地址开始读取 32 bits 的内存。然后，部分加载子电路使用指令本身来确定要提取哪些字节。

**示例 1**。假设我们有一条位于地址 `6` = `0b000110` 的 `lb` 指令。

* DMEM 将读取地址 `4-5-6-7` 处的 4 个字节。
* 我们只需要地址 `6` 处的那个字节（同样，是一条 `lb` 指令）。
* 地址 `6` 的最低 2 位是 `0b10`，因此我们要的是从 DMEM 读取的数据中的第 2 个字节（从 0 开始计数，即第 16-23 位）。

**例 2**。假设我们有一条位于地址 `9` = `0b001001` 的 `lh` 指令。

* DMEM 将读取地址 `8-9-10-11` 处的 4 个字节。
* 我们需要地址 `9-10` 处的两个字节（同样，是一条 `lh` 指令）。
* 地址 `9` 的最低 2 位是 `0b01`，因此我们要从第 1 个字节（从 0 开始计数）开始提取，并提取两个字节，即从 DMEM 读取的数据中的第 8-23 位。

| 指令 | `MemAddress[1:0]`[^addr-vs-access] | 要放入 `DataToReg` 的值 |
| :--- | :--- | :--- |
| `lb` | `00` | `SignExt(DataFromMem[7:0])` |
| `lb` | `01` | `SignExt(DataFromMem[15:8])` |
| `lb` | `10` | `SignExt(DataFromMem[23:16])` |
| `lb` | `11` | `SignExt(DataFromMem[31:24])` |
| `lh` | `00` | `SignExt(DataFromMem[15:0])` |
| `lh` | `01` | `SignExt(DataFromMem[23:8])` |
| `lh` | `10` | `SignExt(DataFromMem[31:16])` |
| `lw` | `00` | `DataFromMem` |

#### 部分存储

课程项目中的 `partial_store.circ` 电路旨在从寄存器中取出数据，对其进行处理，并将相关字节存储到内存中。该子电路的信号见 tab-partial-store。

| **信号名称** | **方向** | **位宽** | **描述** |
| :--- | :--- | :--- | :--- |
| `Instruction` | 输入 | 32 | 正在执行的存储指令。 |
| `MemAddress` | 输入 | 32 | 要存储到的内存地址。[^addr-vs-access] |
| `DataFromReg` | 输入 | 32 | 来自寄存器的数据。 |
| `MemWEn` | 输入 | 1 | 控制信号，指示该指令是否允许写入内存。 |
| `DataToMem` | 输出 | 32 | 要存储到内存的数据。 |
| `MemWriteMask` | 输出 | 4 | 写掩码，指示 `DataToMem` 的每个字节是否将被写入内存。 |

**行为**：对于存储指令，DMEM 会将经过位掩码处理的数据写入地址为 4 字节倍数的内存。4 位**写掩码** `MemWriteMask` 中的每一位对应字中的 4 个字节；如果 `MemWriteMask` 中的某一位为 0，DMEM 将不会把 `DataToMem` 中对应的字节存储到内存。

**例 1**：假设我们在地址 `3` = `0b000011` 处有一条 `sb` 指令。

* 在该字的字节地址 `0-1-2-3` 中，我们实际上只想在地址 `3` 处写入一个字节，因为地址 `3` 的最低 2 位是 `0b11`（并且它是一条 `sb` 指令）。
* 构造一个 32 位值，其中第 24-31 位是我们要存入内存的 8 位。[^doesnt-matter]
* 构造一个 4 位写掩码 `0b1000`，它表示只将第三个字节写入内存，而保持内存字中的其他字节不变。

**例 2**：假设我们在地址 `2` = `0b000010` 处有一条 `sh` 指令。

* 在该字的字节地址 `0-1-2-3` 中，我们实际上想在地址 `2` 和 `3` 处写入两个字节，因为地址 `2` 的最低 2 位是 `0b10`（并且它是一条 `sh` 指令）。
* 构造一个 32 位值，其中第 16-31 位是我们要存入内存的 16 位。[^doesnt-matter]
* 构造一个 4 位写掩码 `0b1100`，它表示只将第二个和第三个字节写入内存，而保持内存字中的其他字节不变。

[^doesnt-matter]: 较低的第 0-23 位可以全为零，不过在实践中由于 `MemWriteMask`，这些位并不重要。

注意，`sh` 和 `sb` 指令将数据指定为 32 位值的低位，即分别为最低 16 位和最低 8 位。参见 tab-partial-store-details。

| 指令 | `MemAddress[1:0]`[^addr-vs-access]  | `DataToMem[31:24]` | `DataToMem[23:16]` | `DataToMem[15:8]` | `DataToMem[7:0]` | `MemWriteMask` |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `sb` | `00` | `0` | `0` | `0` | `DataFromReg[7:0]` | `0001` |
| `sb` | `01` | `0` | `0` | `DataFromReg[7:0]` | `0` | `0010` |
| `sb` | `10` | `0` | `DataFromReg[7:0]` | `0` | `0` | `0100` |
| `sb` | `11` | `DataFromReg[7:0]` | `0` | `0` | `0` | `1000` |
| `sh` | `00` | `0` | `0` | `DataFromReg[15:8]` | `DataFromReg[7:0]` | `0011` |
| `sh` | `10` | `DataFromReg[15:8]` | `DataFromReg[7:0]` | `0` | `0` | `1100` |
| `sw` | `0b00` | `DataFromReg[31:24]` | `DataFromReg[23:16]` | `DataFromReg[15:8]` | `DataFromReg[7:0]` | `1111` |

课程项目的提示/提醒：

* 回顾一下，**当我们的指令不是存储指令时，我们不应写入**。当 `MemWEn` 控制信号为 0 时，`MemWriteMask` 应被设置为 `0b0000`。
* `DataToMem` 中未被写入文件的字节（即 `MemWriteMask` 为 0 的位置）从技术上讲可以是任意值[^doesnt-matter]，但 tab-partial-store-details 在表中将它们列为 0。此部分的单元测试也假定这些字节将为 0。

## 支持分支

### 学习成果

* 实现一个支持条件分支（B-Type）的数据通路。
* 解释分支比较器的输入/输出信号如何帮助判断（对于所有 B-Type 指令）分支是否“跳转”。
* 解释 PCSel 控制信号如何决定下一个时钟周期要执行的指令。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 19.3 - Single-Cycle CPU Datapath II: Implementing Branches》<https://www.youtube.com/embed/XTgyEsFRvWg>

>

>为了支持像 `beq` 这样的[分支指令](/courses/cs61c/learn/lec14#学习成果)，我们必须考虑**状态元件更新**、**算术运算**和**数据选择器**。

_状态元件更新_：

* RegFile：我们**读取**两个寄存器 `rs1` 和 `rs2`，并比较值 `R[rs1]` 和 `R[rs2]`。我们不写入任何寄存器。
* PC：我们**读取** PC 并**写入** PC。现在要写入的值**有条件地**取决于两个寄存器比较的结果，该结果决定分支是否*跳转*：
  * **跳转**：`pc + imm`
  * **不跳转**：`pc + 4`
* DMEM：不读取也不写入。

和之前一样，我们**复用** R 型、I 型和 S 型数据通路中已经存在的内容。即便如此，我们仍需要添加三个新模块以及一些额外的控制逻辑。

#### 分支比较器

分支指令必须（主动）执行**三个**算术操作。

1. `pc + 4`。该硬件已经在我们的数据通路中。
1. `pc + imm`。
1. 比较 `R[rs1]` 和 `R[rs2]`。

在我们的单周期数据通路的 `EX` 阶段，我们只有一个通用 [ALU](/courses/cs61c/learn/lec20#算术逻辑单元alu) 可用。我们使用这个 ALU 来计算 `pc + imm`。我们将在[下文](#alu-输入的多路选择器)讨论细节。

由于这个 ALU 现在正忙，我们必须引入额外的组合逻辑，以便在同一个时钟周期内计算 `R[rs1]` 和 `R[rs2]` 的比较。我们将这个新的组合逻辑模块称为[**分支比较器**](#分支比较器模块)。

我们将在[本节末尾](#分支比较器模块)讨论分支比较器的细节。

#### PC 输入的多路选择器

为了有条件地更新 `PC` 元件的输入，我们引入一个新的 **多路选择器**，它在 `pc + imm` 和 `pc + 4` 之间选择，以送入 `PC` 元件。因此，我们还引入一个新的 **控制信号** `PCSel`，送入这个多路选择器。

这两个新模块如图 fig-branch-new-blocks 所示。分支比较器执行逻辑操作以比较 `R[rs1]` 和 `R[rs2]`，并将两个 1 位宽的信号 `BrEq` 和 `BrLT` 送入控制逻辑。新的多路选择器使用 `PCSel`，根据分支结果更新 `PC`。

![分支数据通路新增部分：分支比较器输出送入控制逻辑，以及一个 PCSel 多路选择器在 PC 加四和分支目标之间进行选择。](/learn/cs61c/assets/datapath-branch-new-blocks.webp)

*分支比较器模块和 `PCSel` 多路选择器，带有 `PCSel` 控制信号。*

#### ALU 输入的多路选择器

我们需要在数据通路中**再多一个多路选择器**，以便用现有的 ALU 计算 `PC + imm`。fig-branch-new-blocks-asel 中的新多路选择器根据新的控制信号 `ASel` 选择 ALU 输入 `A`。

* 将 `ASel` 设为 `1`，以传入程序计数器值 `pc`。
* 将 `ASel` 设为 `0`，以传入寄存器值 `R[rs1]`。

![数据通路，显示在 ALU 之前有一个额外的 ASel 多路选择器，它选择寄存器数据或 PC，以便分支指令能够计算 PC 加立即数。](/learn/cs61c/assets/datapath-branch-new-blocks-asel.webp)

*分支指令需要两个多路选择器和两个控制信号：`PCSel` 和 `ASel`。后者决定我们 ALU 的一个输入。*

#### 立即数生成器模块

我们还必须更新立即数生成器模块 `ImmGen`。B-Type 中的立即数[与 I-Type 和 S-Type 不同](/courses/cs61c/learn/lec14#b-型与-i-型s-型立即数格式)，并且有一个[隐式末尾零](/courses/cs61c/learn/lec14#risc-v-扩展16-位指令)。更多内容请参阅[立即数生成器部分](/courses/cs61c/learn/lec20#i-types-typeb-type)。

### 追踪分支数据通路

让我们逐步走一遍分支指令（B-Type）更新后的数据通路：

<!-- <iframe src='https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-branch.pptx' width='100%' height='600px' frameborder='0'> -->

<iframe src="https://docs.google.com/presentation/d/e/2PACX-1vTmG8BNrBej6JPZP0ojYqkOD7YGviC9zxdYq340Lr6970db52IUXk4_5-v8tt4Cpw/pubembed?start=false&loop=false" frameborder="0" width="100%" height="600px" title="Slide walkthrough of datapath for branch instructions."></iframe>

1. **取指**：在时钟周期开始时，读取 PC 并从 IMEM 中取出当前指令。

    在下一个上升时钟边沿之前，设置 `PCSel`，并确保 PC 的输入稳定。如果 `PCSel=taken`，则将 PC 更新为 ALU 的输出。否则，更新为下一条指令 `pc + 4`。

1. **指令译码**：从 RegFile 中取出 `R[rs1]` 和 `R[rs2]`，为 B-Type 指令构建立即数 `imm`。同时配置控制逻辑（见下文）。

1. **执行**：使用 ALU 计算 `pc + imm`。因为控制信号为 `ASel=1` 和 `BSel=1`，所以 ALU 前的两个多路选择器将分别选择 `pc` 和 `imm`。因为 `ALUSel=Add`，ALU 会将这两个值相加。

    分支比较器比较 `R[rs1]` 和 `R[rs2]`（如果 `BrUn=1`，则进行无符号比较），并向控制逻辑输出两个信号 `BrEq` 和 `BrLT`。

    经过一段延迟后，ALU 的输出在由 `PCSel` 控制的多路选择器处稳定。此外，在控制逻辑使用 `BrEq` 和 `BrLT` 信号判断是否采用分支之后，控制信号 `PCSel` 稳定（详见[下文](#设置-pcsel)）。

1. **访存**：（我们不访问 DMEM，因此跳过此步。）

1. **写回**：（我们不写入 RegFile，因此跳过此步。）

> **注**：分支的控制信号
>
> * 将 `ImmSel` 配置为 `UB` 类型的立即数。
> * 将 `RegWEn` 设置为 `0`。这意味着**不**写回 RegFile。
> * 如果分支比较器应执行无符号比较，则将 `BrUn` 设置为 `1`。如果分支比较器应执行有符号比较，则设置为 `0`。
> * 将 `ASel` 设置为 `1`。
> * 将 `BSel` 设置为 `1`。
> * 将 `ALUSel` 设置为 `Add`。
> * 将 `MemRW` 设置为 `Read`。这意味着**不**写入 `DMEM`。
> * 将 `WBSel` 设置为 _无关项_ (*)[^d

### 分支比较器模块

图 fig-element-branch-comparator 中的分支比较器模块接收两个数据输入和一个控制输入，然后输出对这两个输入进行比较的结果。

![分支比较器模块，输入 A 和 B，选择信号 BrUn，输出 BrEq 和 BrLT，用于有符号或无符号分支判断。](/learn/cs61c/assets/datapath-element-branch-comparator.webp)

*分支比较器模块*

| 名称 | 方向 | 位宽 | 描述 |
| :-- | :-- | :-- | :-- |
| `A` (`BrData1`) | 输入 | 32 | 要比较的第一个值 |
| `B` (`BrData2`) | 输入 | 32 | 要比较的第二个值 |
| `BrUn` | 输入 | 1 | 当需要**无符号**比较时为 `1`，当需要**有符号**比较时为 `0`。控制信号。 |
| `BrEq` | 输出 | 1 | 如果 `A == B`，即两个值相等，则置为 `1`。 |
| `BrLT` (`BrLt`) | 输出 | 1 | 如果 `A < B`，则置为 `1`。如果 `BrUn=1`，则执行无符号比较，否则执行有符号比较。 |

> **注**：这个分支比较器如何计算分支是否“taken”？
>
> 复习 [B-Type instructions](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-control)：`beq`、`bne`、`blt`、`bltu`、`bge`、`bgeu`。记住，所有其他分支比较都是伪指令。

该分支块用于在数据通路上实现分支，其逻辑如 fig-branch-branch-comparator 所示：

![带有分支比较器的数据通路图，该比较器从两个寄存器取值，使用 BrUn 标志作为选择输入，并向控制逻辑块输出 BrEq 和 BrLT 信号。控制逻辑块还确定用于判断分支是否发生的 PCSel，并接收 inst[31:0]。](/learn/cs61c/assets/datapath-branch-branch-comparator.webp)

控制逻辑设置两个控制信号：

1. 根据当前指令设置 `BrUn`，即如果指令是 `bltu` 或 `bgeu`，则设置 `BrUn=1`。
2. 根据分支标志 `BrLT` 和 `BrEq` 设置 `PCSel`。

换句话说，控制逻辑子电路向分支比较器提供输入，_并且_使用分支比较器的输出来计算额外的控制信号。[^control-logic]。

#### 设置 `PCSel`

注意，两个输出信号 `BrLT` 和 `BrEq` 足以确定所有分支比较的结果：

* `beq`、`bne`：检查 `BrEq` 并相应地设置 `PCSel`。
* `blt`（以及 `bltu`）：如果 `BrLT=1`，则 `PCSel=taken`。
* `bge`（以及 `bgeu`）：如果 `BrLT=0`，则 `PCSel=taken`。对于整数 $A$ 和 $B$，检查 $A \geq B$ 等价于检查 $A \nless B$。

[^control-logic]: 有关更多详细信息，请参见[后面的章节](/courses/cs61c/learn/lec22#学习目标)。

## 支持跳转

### 学习成果

* 实现一个支持无条件跳转（`jal` 和 `jalr`）的数据通路。
* 比较为 `jal` 和 `jalr` 设置的控制信号。
* 解释为什么无条件跳转不使用分支比较器。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 19.5 讲 - 单周期 CPU 数据通路 II：添加 JAL》<https://www.youtube.com/embed/op--CudioaA>

>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 19.4 讲 - 单周期 CPU 数据通路 II：向数据通路添加 JALR》<https://www.youtube.com/embed/l5ML8v9R8w8>

>

> **注**：复习跳转指令
>
> RISC-V 有两条无条件跳转指令。
> 关于无条件跳转的总体概述，请复习[本节](/courses/cs61c/learn/lec12#跳转指令)。
>
> * `jal`（Jump and link，跳转并链接）：唯一的 J-Type 指令；请复习 [J-Type 详细信息](/courses/cs61c/learn/lec14#学习成果-1)。
> * `jalr`（Jump and link register，跳转并链接寄存器）：一条 I-Type 指令；请复习 [`jalr` 指令格式详细信息](/courses/cs61c/learn/lec13#jalri-type)。
>

### 针对 `jal` 的数据通路更新

为了支持 `jal`：

* RegFile：我们不读取任何寄存器，但写入一个寄存器 `rd`。要写入的值是 `pc + 4`，即指向下一条指令的“链接”。
* PC：我们**读取** PC 并**写入** PC。要写入的值是 `pc + imm`。

我们可以复用 R 型、I 型、S 型和 B 型数据通路的许多组件。我们需要**更新**两个模块，如 fig-jal-new-blocks 所示。

![跳转数据通路更新示意图：立即数生成器扩展以支持 J 型，写回多路选择器加宽以包含 PC 加 4 的链接值。](/learn/cs61c/assets/datapath-jal-new-blocks.webp)

*更新立即数生成器模块和 `WBSel` 多路选择器。*

**立即数生成器**：升级 [立即数生成器](/courses/cs61c/learn/lec20#立即数生成器模块) 以支持 J 型指令中的立即数。

**多路选择器**：`WBSel` 多路选择器现在必须在**三个值**之间进行选择，以得到 `wdata`（要写入 `R[rd]` 的数据）：

* 算术与逻辑 R 型或 I 型指令：ALU 的输出（`alu`），现在同时连接到 `addr` 和新的多路选择器。
* 加载指令：DMEM 的输出（`mem`）。
* 跳转指令：`pc + 4`。

### 追踪 `jal` 数据通路

<!-- ::::{figure}
:label: anim-datapath-jal
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-jal.pptx
:width: 100%
:title: "Slides tracing through the `jal` Datapath."
:::
The `jal` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 官方讲座视频（YouTube）：《逐步追踪 `jal` 数据通路的幻灯片》<https://docs.google.com/presentation/d/e/2PACX-1vRG-3tt1Kr0wyvIhKtNd4_QUT38Kn7gL8ulf_jXpKi8sUlQJ4Vk9cRW0woMIXuXbQ/pubembed?start=false&loop=false>

*`jal` 数据通路。使用菜单栏逐步查看动画，或访问[原始 Google 幻灯片](https://docs.google.com/presentation/d/1NTWJNNbw4Pk-2SlUlo8JLNw8fOSHKXvQ/edit?usp=sharing)。*

1. **取指令**：在时钟周期开始时，读取 PC 并从 IMEM 取出当前指令。将 `pc` 和 `pc + 4` 送入各模块。

    在下一个时钟上升沿之前，将 ALU 的输出接到 PC 的输入。

1. **指令译码**：为 J-Type 指令构造立即数 `imm`。同时配置控制逻辑（见下文）。

1. **执行**：使用 ALU 计算 `pc + imm`。由于控制信号为 `ASel=1` 和 `BSel=1`，ALU 前的两个多路选择器将分别选择 `pc` 和 `imm`。由于 `ALUSel=Add`，这两个值将使用 ALU 相加，产生 `pc + imm`。

1. **访存**：（我们不访问 DMEM，因此跳过此阶段。）

1. **写回**：通过将 `WBSel` 多路选择器的输出连接到 RegFile 的 `wdata` 输入，将 `pc + 4` 的输出写入目标寄存器。

    在下一个时钟上升沿附近，`wdata`、`RegWEn` 和 `rd` 应在 RegFile 的建立时间和保持时间期间保持稳定。



### 针对 `jalr` 的数据通路更新

为了支持 `jalr`：

* RegFile：我们**读取**一个寄存器 `rs1`，并写入一个寄存器 `rd`。要写入的值是 `pc + 4`，即指向下一条指令的“链接”。
* PC：我们**读取** `PC` 并向其**写入**。要写入的值是 `R[rs1] + imm`。

我们**不需要对数据通路做任何更新**来支持 `jalr`！因为 `jalr` 是 I-Type，立即数生成器模块已经支持它。相反，对于 `jalr`，我们需要相应地设置控制信号。

### 追踪 `jalr` 数据通路

<!-- ::::{figure}
:label: anim-datapath-jalr
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-jalr.pptx
:width: 100%
:title: "Slides tracing through the `jalr` Datapath."
:::
The `jalr` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 官方讲座视频（YouTube）：《追踪 `jalr` 数据通路的幻灯片。》<https://docs.google.com/presentation/d/e/2PACX-1vTeMjM-GcVH1ueYM4pQwmgUPEBfKJ4xf3PgkGmcv3eYiSOGlLuUZ4ty02YeXq1gqw/pubembed?start=false&loop=false>

*`jalr` 数据通路。使用菜单栏来追踪动画，或访问[原始 Google 幻灯片](https://docs.google.com/presentation/d/1E4qsF1FVE6fhnl1wTnp824rWql7BIc6r/edit?usp=sharing)。*

1. **取指令**：在时钟周期开始时，读取 PC，并从 `IMEM` 取出当前指令。将 `pc + 4` 送入各模块。

    在下一个上升时钟沿之前，将 ALU 的输出接到 PC 的输入。

1. **指令译码**：从 RegFile 取出 `R[rs1]`，并为 I-Type 指令构建立即数 `imm`。同时配置控制逻辑（见下文）。

1. **执行**：使用 ALU 计算 `R[rs1] + imm`。因为控制信号为 `ASel=0` 和 `BSel=1`，所以 ALU 前的两个多路选择器将分别选择 `R[rs1]` 和 `imm`。因为 `ALUSel=Add`，ALU 会将这两个值相加。

1. **访存**：（我们不访问 DMEM，因此跳过此步。）

1. **写回**：将 `pc + 4` 的输出写入目标寄存器，并将 `WBSel` 多路选择器的输出连接到 RegFile 的 `wdata` 输入。

    在下一个上升时钟沿附近，`wdata`、`RegWEn` 和 `rd` 应在 RegFile 的建立时间和保持时间内保持稳定。

> **注**：`jalr` 的控制信号
>
> * 将 `ImmSel` 配置为 `I` 型立即数。
> * 将 `RegWEn` 设为 `1`，即写回 RegFile。
> * 将 `BrUn` 设为 _无关项_ (*)[^dont-care]。`jalr` 指令不使用分支比较器。
> * 将 `ASel` 设为 `0`。
> * 将 `BSel` 设为 `1`。
> * 将 `ALUSel` 设为 `Add`。
> * 将 `MemRW` 设为 `Read`。这意味着**不**写入 DMEM。
> * 将 `WBSel` 设为 `2`（以在 anim-datapath-jalr 中选择 `pc + 4`）。
> * 将 `PCSel` 设为 `taken`。
>

## 支持 U-Type

### 学习目标

* 实现一个支持 U-Type 指令的数据通路（`lui` 和 `auipc`）。
* 解释为什么 ALU（在本课程的数据通路中）需要支持将输入 `B` 直接连接到其输出。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 19.6 - Single-Cycle CPU Datapath II: Adding U-Types》<https://www.youtube.com/embed/8q8l0tXs_Lc>

>

至此，我们已经有了一个能够支持 R-Type、I-Type、S-Type、B-Type 和 J-Type 指令的数据通路。只剩下一种指令格式：**U-Type**（**高位立即数**）指令。继续之前，请复习 [U-Type 指令](/courses/cs61c/learn/lec14#学习目标-1)。

### 支持 U-Type 所需的更新

为了支持 U-Type：

* RegFile：我们不读取任何寄存器，但写入一个寄存器 `rd`。
* PC：我们**读取** PC 并向 PC **写入**。要写入的值是 `pc + 4`。

我们需要进行**两**项更新：

* [**立即数生成器**](/courses/cs61c/learn/lec20#立即数生成器模块) 现在必须支持 U-Type 指令中的立即数。
* ALU 必须支持将立即数直接传递过去（即仅选择 ALU 输入 `B` 并忽略输入 `A`）。`lui` 指令需要该操作。

### 追踪 `lui` 数据通路

<!-- ::::{figure}
:label: anim-datapath-lui
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-lui.pptx
:width: 100%
:title: "Slides tracing through the `lui` Datapath."
:::
The `lui` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 官方讲座视频（YouTube）：《追踪 `lui` 数据通路的幻灯片》<https://docs.google.com/presentation/d/e/2PACX-1vQaJ2vmNAHWYtsHOqepOlL_mOnOM3HPvfvhTAO_CLlNLoEo17GiOuslYVycWHUb_w/pubembed?start=false&loop=false>

*`lui` 数据通路。使用菜单栏逐步查看动画，或访问 [原始 Google 幻灯片](https://docs.google.com/presentation/d/11CKXsYN9z-0RRWkwVz-Ae6ZvZIcirluV/edit?usp=sharing)。*

1. **取指令**：在时钟周期开始时，读取 PC，并从 IMEM 中取出当前指令。

    在下一个时钟上升沿之前，将 `pc + 4` 设置为 PC 的输入。

1. **指令译码**：为 U-Type 指令构建立即数 `imm`。同时配置控制逻辑（见下文）。

1. **执行**：取得 `imm` 的值，并将其设置为 ALU 的输出。

1. **访存**：（我们不访问 DMEM，因此跳过此步。）

1. **写回**：将 ALU 的输出写入目标寄存器，并将 `WBSel` 多路选择器的输出连接到 RegFile 的 `wdata` 输入。

    在下一个时钟上升沿前后，`wdata`、`RegWEn` 和 `rd` 应在 RegFile 的建立时间和保持时间内保持稳定。

> **注**：`lui` 的控制信号
>
> * 将 `ImmSel` 配置为 `U` 类型的立即数。
> * 将 `RegWEn` 设为 `1`，即写回 RegFile。
> * 将 `BrUn` 设为 _无关项_ (*)[^dont-care]。
> * 将 `ASel` 设为 _无关项_ (*)[^dont-care]。
> * 将 `BSel` 设为 `1`。
> * 将 `ALUSel` 设置为把输入 `B` 直接连接到输出（项目名称：`bsel`）。
> * 将 `MemRW` 设为 `Read`。这意味着**不**写入 `DMEM`。
> * 将 `WBSel` 设为 `1`（以在 anim-datapath-lui 中选择 `alu` 输出）。
> * 将 `PCSel` 设为 `not taken`。
>
> [^dont-care]: 请查看 [存储指令的控制信号](#追踪-store-数据通路)，以了解“无关项”的解释。

### 追踪 `auipc` 数据通路

<!-- ::::{figure}
:label: anim-datapath-auipc
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-auipc.pptx
:width: 100%
:title: "Slides tracing through the `auipc` Datapath."
:::
The `auipc` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 官方讲座视频（YouTube）：《逐步追踪 `auipc` 数据通路的幻灯片》<https://docs.google.com/presentation/d/e/2PACX-1vQTNKmHKQSo2p_zRGfFjMYdnQ5QoIcEeFI57fdjlvmkOQJKbXAZ42_Y6x5iT8TNGw/pubembed?start=false&loop=false>

*`auipc` 数据通路。使用菜单栏逐步查看动画，或访问[原始 Google 幻灯片](https://docs.google.com/presentation/d/117GS6W-vKD25dAOlAd9ycbFZpMBSAgp1/edit?usp=sharing)。*

1. **取指**：在时钟周期开始时，读取 PC 并从 IMEM 取出当前指令。将 `pc` 送入 `EX` 阶段。

    在下一个时钟上升沿之前，将 `pc + 4` 设置为 PC 的输入。

1. **译码**：为 U-Type 指令构造立即数 `imm`。同时配置控制逻辑（见下文）。

1. **执行**：使用 ALU 计算 `pc + imm`。由于控制信号为 `ASel=1` 和 `BSel=1`，ALU 前的两个多路选择器将分别选择 `pc` 和 `imm`。由于 `ALUSel=Add`，ALU 会将这两个值相加。

1. **访存**：（我们不访问 DMEM，因此跳过此阶段。）

1. **写回**：将 ALU 的输出写入目标寄存器，并将 `WBSel` 多路选择器的输出连接到 RegFile 的 `wdata` 输入。

    在下一个时钟上升沿前后，`wdata`、`RegWEn` 和 `rd` 应在 RegFile 的建立时间和保持时间期间保持稳定。

> **注**：`auipc` 的控制信号
>
> * 将 `ImmSel` 配置为 `U` 型立即数。
> * 将 `RegWEn` 设为 `1`，即写回 RegFile
> * 将 `BrUn` 设为 _don't care_ (*)[^dont-care]。
> * 将 `ASel` 设为 `1`
> * 将 `BSel` 设为 `1`。
> * 将 `ALUSel` 设为 `Add`。
> * 将 `MemRW` 设为 `Read`。这意味着**不**写入 `DMEM`。
> * 将 `WBSel` 设为 `1`（以在 anim-datapath-auipc 中选择 `alu` 输出）。
> * 将 `PCSel` 设为 `not taken`。