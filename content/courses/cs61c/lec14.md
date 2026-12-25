> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## RISC-V 寻址模式

### 学习目标

* 对比 PC 相对寻址与绝对寻址。
* 给定带标签的汇编代码，计算条件分支和无条件跳转的 PC 相对偏移量。

我们建议在继续之前复习 RISC-V 控制流。

* [某一节](/courses/cs61c/learn/lec11#学习目标) 描述了默认情况下，**程序计数器（PC）**会增加 4 字节，对应下一条顺序指令。
* [另一节](/courses/cs61c/learn/lec11#分支与跳转) 描述了无条件跳转（例如 `j Label`）和条件分支（例如 `beq rs1 rs2 Label`）。

### 寻址模式

存在不同的**寻址模式**——也就是使用指令中编码的操作数和/或地址的方式。

我们已经通过[加载和存储](/courses/cs61c/learn/lec10#学习成果-1)见过一种寻址模式。这些指令使用基址或位移寻址，它将地址计算为寄存器文件中的寄存器（`x0-31`）与指令中编码的立即数常量之和。

RISC-V 使用两种寻址模式来计算 _指令_ 地址以更新 PC：

* **PC 相对寻址**，它通过将 PC 与一个有符号常量偏移量相加来计算地址，例如 `PC = PC + offset`
* **绝对寻址**，它从寄存器计算地址，例如 `PC = R[rs1] + imm`。

#### PC 相对寻址

在几乎所有情况下，指令使用 **PC 相对寻址** 来更新 PC。

* 算术指令、加载和存储：`offset` 是 $+4$
* 分支指令
* J 型指令（参见[后面的章节](#学习成果-1)）
* （实际上，除 `jalr` 之外的所有指令）

为什么？**位置无关代码**。如果整个代码块被移动，指令内的相对偏移量不会改变！

> **提示**：从标签到 PC 相对偏移量
>
> 回想一下，在汇编中，无条件跳转和条件分支使用标签，例如 `j Label` 和 `beq rs1 rs2 Label`。[标签](/courses/cs61c/learn/lec11#分支与跳转) 不是指令，并且**实际上并不“存在”**于机器码中。
>
> 因此，构建机器指令需要将标签转换为可用于寻址的数值常量。所有使用标签的分支和跳转指令都使用 **PC 相对寻址**。
>
> 要将分支和跳转指令转换为机器码，我们必须计算 **PC 相对偏移量**，它们是数值常量。
>

> **注**：示例
>

```bash
Loop:
    beq  x19 x10 End
    add  x18 x18 x10
    addi x19 x19  -1
    j    Loop
End:
    # target instr
```

>
> 考虑上面的汇编代码。在以下每种情况下，PC 相对偏移量是多少？
>
> 1. `beq x19 x10 End`，如果分支不跳转
> 1. `beq x19 x10 End`，如果分支跳转
> 1. `j Loop`

**1.** `beq x19 x10 End`，**如果分支不跳转。** 在这种情况下，PC 更新为下一条顺序指令。PC 相对偏移量为 **$+4$**。

**2.** `beq x19 x10 End`，**如果分支跳转**。在这种情况下，PC 更新为带有 `End` 标签的指令。考虑 fig-offsets，它为上述汇编中的每条指令分配了示例地址。这里，`pc` 从 `beq`（地址为 `0x0C`）更新为 `End` 的指令（地址为 `0x1C`）。这个差值为 `0x10`，即 **+16**。这对应于 `beq` _之后_ 的第四条指令。

![内存地址 0x0c–0x1c 处的汇编：Loop beq x19 x10 End，然后是 add 和 addi 指令、一条无条件 j Loop 指令，以及用于目标指令的 End 标签；弯曲箭头显示从 beq 到 End 的前向分支，以及从 j Loop 到 Loop 的后向跳转。](/learn/cs61c/assets/rv-isa-formats-ii-offsets.webp)

*带有跳转操作的代码示例。*

**3.** `j Loop`。在这种情况下，PC 更新为带有 `Loop` 标签的指令（这里是 `beq`）。仍然考虑 fig-offsets，`pc` 从 `j`（地址为 `0x18`）更新为 `Loop` 的指令（地址为 `0x0C`）。这个差值为 **$-12$**。这对应于 `j` _之前_ 的三条指令。

#### 绝对寻址

相比之下，**绝对寻址**会提供一个新地址来覆盖 PC。这种寻址模式是**位置相关**的，并且对代码移动很脆弱（我们将在后面看到）。

只有 `jalr`（一条 [I-Type 指令](/courses/cs61c/learn/lec13#jalri-type)）通过设置 `PC = R[rs1] + imm` 来使用绝对寻址。这样做通常涉及构造一个 32 位立即数，这可以使用我们在本章讨论的 [U-Type](#学习目标-1) 指令格式来实现。

## B-Type

### 学习成果

* 在 B-Type 汇编指令和机器指令之间进行转换。
* 识别哪些指令使用 PC 相对寻址，哪些使用绝对寻址。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 12.1 - RISC-V Instruction Formats II: B-Format》<https://www.youtube.com/embed/cH5MqwqX_Kg>

>

> **注意**：这些笔记尚不完整，但讲座内容仍属于课程范围
>
> 请参考 [2026 年春季讲座幻灯片](https://docs.google.com/presentation/d/18YSyN37XjHEjfkWigPHJWXNJB17AsSiAKW8f9XebE-8/edit?usp=sharing)。
>
> 更多内容即将推出！
>

#### RISC-V 扩展：16 位指令

RV32、RV64、RV128 的 RISC-V 基础 ISA 都具有 32 位宽的指令。“基础”ISA 由指令**扩展**进行**扩展**，这些扩展完成一系列功能：通用乘法、不同架构支持等。

其中一种扩展是 **16 位压缩扩展**扩展，它支持长度为 16 位倍数的_可变长度_指令。为了主动适应这种扩展和其他扩展，RISC-V 基础 ISA 会编码**半字分支偏移量**，即使基础指令集中没有 16 位指令。

在本课程中，我们只关注具有 32 位指令的 RISC-V 处理器。这种半字分支偏移量的影响：

* 一半的可能分支目标将是错误的
* RISC-V 条件分支只能分支到距 PC $\pm 2^{10}$ 条指令的位置。

> **提示**：快速检查
>
> **判断题**：如果一个程序只有 32 位指令，那么所有 B 型指令的第 8 位将始终为 `0`。

> **注**：显示答案
> **正确**。在 B 型指令中，分支偏移量被编码为半字偏移量，这意味着 `imm[0]` 为 `0`。如果一个程序只有 32 位指令，那么条件分支将只会是字的倍数，例如 4 字节，并且我们只会按两个半字跳转。在这种情况下，将 `imm[1]` 和 `imm[0]` 约束为 `0`。

### B 型与 I 型、S 型：立即数格式

回顾 RISC-V 设计的一个核心组成部分是尽可能保持各指令格式中的字段一致。我们已经看到源/目标寄存器字段 `rs1`、`rs2` 和 `rd` 在各格式中如何保持一致，从而更清晰地统一哪些寄存器要**读取**、哪些要**写入**。

RISC-V 还试图保持立即数的位位置一致。fig-ISB-type-comparison 中立即数位的“**旋转**”实际上简化了硬件设计！

![I-type、S-type 和 B-type 指令格式的并排比较，展示相同的立即数位如何打包进每种格式，以及 B-type 指令相对于 I-type 和 S-type 如何重新排列第 11 位和第 12 位，同时保持 rs1、rs2、funct3 和 opcode 字段的位位置对齐。](/learn/cs61c/assets/rv-isa-formats-ii-ISB-type-comparison.webp)

*I-Type、S-Type 和 B-Type 指令格式比较。*

观察：

* 在 I-Type、S-Type、B-Type 中，指令位 `inst[31]` 始终是 `imm` 的符号位。
* B-Type 的 13 位立即数有一个 `imm[0] = 0`，因此 B-Type 试图将 `imm[10:5]`、`imm[4:1]` 保持在 I-Type 和 S-Type 中的相同位置，例如指令位 `inst[30:25]` 和 `inst[11:8]`。
* S-Type、B-Type 指令格式**只有两位的含义会改变**：
  * 指令位 `inst[31]` 在 S-Type 中是立即数位 `imm[11]`，在 B-Type 中是 `imm[12]`。
  * 指令位 `inst[7]` 在 S-Type 中是立即数位 `imm[0]`，在 B-Type 中是 `imm[11]`。

<!--

:::{tip} Quick Check

RV32I: For 32-bit instructions, imm[1] = imm[0] = 0.

:::

### Visuals

:::{figure} images/branch-isa-register.png
:label: fig-branch-isa-register
:width: 100%
:alt: "B-type instruction format layout: branchop rs1 rs2 Label with fields imm[12|10:5], rs2, rs1, funct3, imm[4:1|11], and opcode; brackets label rs1 and rs2 as the two source registers compared by the branch."

Branch operation instruction format with registers.
:::

:::{figure} images/branch-isa-offset.png
:label: fig-branch-isa-offset
:width: 100%
:alt: "B-type encoding plus a second bar reconstructing the 13-bit signed branch offset: instruction bits map to offset bits 12:1, with an implied 0 in the least significant bit 0 position for instruction alignment."

Branch operation instruction format with labeled offset.
:::

:::{figure} images/practice-beq.png
:label: fig-practice-beq
:width: 100%
:alt: "Compact B-type field table with binary values: imm[12|10:5] as 0b0000000, rs2 as 0b01010, rs1 as 0b10011, funct3 as 0b000, imm[4:1|11] as 0b10000, and opcode as 0b1100011, consistent with the instruction beq."

Branch operation instruction example.
:::

:::{figure} images/branch-example.png
:label: fig-branch-example
:width: 100%
:alt: "Annotated encoding of beq x19 x10 End: brackets map rs1 to x19 and rs2 to x10, an arrow ties beq to funct3 000, the opcode field is labeled B-type, and the branch offset is split across imm[12|10:5] and imm[4:1|11] with an implicit bit zero for imm[0]."

Branch operation instruction example.
:::

:::{figure} images/branch-example-sol.png
:label: fig-branch-example-sol
:width: 100%
:alt: "Same beq machine word as above with a second diagram assembling the immediate into a 13-bit signed byte offset 16 (four instructions), matching a forward branch to the End label."

Branch operation instruction example solution.
:::

|   |   |   | funct3 |   | opcode |   |
| :-- | -- | -- | -- | -- | -- | --: |
| `imm[12\|10:5]` | `rs2` | `rs1` | `000` | `imm[4:1\|11]` | `1100011` | `beq` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `001` | `imm[4:1\|11]` | `1100011` | `bne` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `100` | `imm[4:1\|11]` | `1100011` | `blt` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `110` | `imm[4:1\|11]` | `1100011` | `bltu` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `101` | `imm[4:1\|11]` | `1100011` | `bge` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `111` | `imm[4:1\|11]` | `1100011` | `bgeu` |

-->

## J-Type

### 学习成果

* 在 J-Type 汇编指令与机器指令之间进行转换。
* 识别不同无条件跳转指令和伪指令的用例：`j`、`jr`、`jal`、`jalr`、`ret`。
* 将 J-Type 指令用于条件分支。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 12.3 - RISC-V Instruction Formats II: J-Format》<https://www.youtube.com/embed/hkVUmw460Kw>

>

### 跳转指令

> **注意**：这部分笔记尚未编写，但内容仍在考查范围内。
>
> 对于本小节，请参考 [2026 年春季讲座幻灯片](https://docs.google.com/presentation/d/18YSyN37XjHEjfkWigPHJWXNJB17AsSiAKW8f9XebE-8/edit?usp=sharing) 中的“跳转指令”部分。
>
> 此外，请参阅 [I-Type](/courses/cs61c/learn/lec13#jalri-type) 中涵盖的 `jalr`。

本页其余部分涵盖讲座中未涉及但在考查范围内的内容。

### 远距离条件分支

条件分支通常用于 if-else 语句、for/while 循环。一般来说，由于这些控制结构通常 _相当小_（<50 lines of C code），我们可以使用 **B-Type 指令**。然而，正如我们之前所见，B-Type 指令的范围有限：距当前指令（PC）$\pm 2^{10}$ 条指令。

为了跳转得更远，我们可以将 **J-Type 无条件跳转** 与 B-Type 指令结合使用。

> **注**：`beq x10 x10 far`
>
> 要分支到较远的位置，例如 `beq x10 x10 far`，我们可以等价地用多一条指令来指定汇编：
>

```bash
    bne  x10 x0 next
    j far
next:
    # next instr
```

诚然，J-Type 指令也有有限的范围：距当前指令（PC）$\pm 2^{18}$ 条指令。

如果我们想跳转到 **任意** 地址，RISC-V 选择使用 [绝对寻址](#绝对寻址) 和 `jalr` 进行跳转。正如在 [上一节](/courses/cs61c/learn/lec13#jalri-type) 中讨论的，`jalr` 是一条 I-Type 指令，它将 PC 设置为 `PC = R[rs1] + imm`，其中 `imm` 指定一个 12-bit 立即数 `imm`。

* 要使用绝对寻址调用函数，而不是 `jal ra Label`[^simultaneous]：

```bash
lui  ra <hi20bits*>
jalr ra ra <lo12bits>
```

[^simultaneous]: The `jalr` instruction will save the jump address to the PC and save the current `PC + 4` to the `ra` in the same cycle (effectively, "simultaneously")

* To break out of loops using absolute addressing, instead of `j Label` (e.g., `jal x0 Label`):

```bash
auipc ra <hi20bits*>
jalr  x0 ra <lo12bits>
```

See the discussion of [U-Type instructions](#学习目标-1) `lui` and `auipc`. Just like with resolving [`li` pseudoinstructions](#load-immediate-伪指令), `jalr` sign-extends immediates. So if `lo12bits` has sign bit set, increment `hi20bits` by 1.



<!--

### Visuals



:::{figure} images/jal-isa.png
:label: fig-jal-isa
:width: 100%
:alt: "J-type jal instruction format: syntax jal rd Label with bits 31–12 holding the scrambled 20-bit immediate, rd in bits 11–7 holding the destination register, and opcode as 0b1101111 in bits 6–0 for jal instruction; text explains a 21-bit signed PC-relative byte offset with implicit lsb zero and destination register rd loaded with PC plus four."

jal instruction format.
:::

|   |   | opcode |   |
| :-- | -- | -- | --: |
| `imm[20\|10:1\|11\|19:12]` | `rd` | `1101111` | `jal` |

---
title: "A Bit About Machine Program"
subtitle: TODO
---

### Learning Outcomes

* TODO
* TODO


TODO: unconditional branch "definition" -- include this later when we discuss instruction formats

You might wonder if you can just make an unconditional branch using a conditional one, like beq x0, x0, label. While that would always jump, there is a catch: the range of a branch is shorter. Because RISC-V uses 32-bit instructions, we have to fit the instruction type, the registers being compared, and the label (an immediate value) into those 32 bits. A dedicated jump instruction doesn't need to specify registers to compare, so its immediate value can be larger, allowing it to reach farther in the program.

-->

## U-Type

### 学习目标

* 解释为什么构建宽立即数需要 U-Type。
* 将伪指令 `li`（Load Immediate）翻译成机器码。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 12.2 讲 - RISC-V 指令格式 II：高位立即数》<https://www.youtube.com/embed/e6WlS-QsNZc>

>

回顾一下，[I-Type](/courses/cs61c/learn/lec13#学习成果-2) 算术指令将 12 位立即数编码为补码整数（即有符号）；然后，在执行操作（例如与寄存器相加）之前，将该立即数符号扩展为 32 位值。虽然常量通常较短并能放入 12 位 I-Type 字段中，但我们不可避免地需要编码**宽立即数**，以构建大于 I-type 的 12 位 `imm` 的数值常量。

RISC-V 按如下方式实现宽立即数：

* 使用**两条指令**来指定 32 位常量：一条用于 12 位**低位立即数**（即第 0 到 11 位）的 I-Type 算术指令；以及另一条用于 20 位**高位立即数**（即第 12 到 31 位）的不同指令。（再次强调，**精简**指令集！）
* 定义一种指令格式 **U-Type**（其中的“U”代表 Upper immediate），可用于指定高位立即数的指令。

有两条 U-Type 指令：`lui` 和 `auipc`。它们位于 [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-other) 的“Other”部分。

### Load Upper Immediate (`lui`)

在 P&H 教材（第 2.10 章）中，其中一条这样的指令 `lui` 是 **L**oad **U**pper **I**mmediate：

> ……将一个 20 位常量加载到寄存器的第 12 位到第 31 位。最右边的 12 位用零填充。

在 tab-lui 中，我们将这个高位立即数称为 `immu`，将 32 位立即数称为 `imm`。

| 指令 | 名称 | 描述 |
| :--- | :--- | :--- |
| `lui rd immu` | Load Upper Immediate | `imm = immu << 12`<br/>`R[rd] = imm` |

如 fig-u-type-immu 所示，`imm = immu << 12`；随后将这个 32 位数值常量 `imm` 写入寄存器 `rd`。

![32 位 U-Type 指令格式：20 位字段 immu 位于第 31–12 位，第 11–0 位为零，完整立即数 imm 由 immu 与最低有效位位置上的十二个零拼接而成。](/learn/cs61c/assets/rv-isa-formats-ii-u-type-immu.webp)

*对于 U-Type 指令，`immu` 是 32 位宽数值常量 `imm` 的高 20 位 `imm`。*

#### Load Immediate 伪指令

有了这条新指令，我们现在可以回到翻译 `li` 伪指令 Load Immediate 的工作。当我们[引入](/courses/cs61c/learn/lec09#伪指令) load immediate 时，你可能已经注意到 tab-mv-li 中有一个脚注：

> 考虑到 `imm` 在 `addi` 中的范围，这个描述并不完整。参见 [green-card](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-pseudoinstructions) 和[后面的章节](#load-immediate-伪指令)，以了解 load immediate 的完整翻译。

换句话说，当 `li` 必须使用比 I-Type `addi` 的 `imm` 字段所能容纳的 12 bits 更宽的数字常量时，它会翻译成 **两条** 指令：`lui` 和 `addi`。

| 伪指令 | 名称 | 描述 | 翻译 |
| :--- | :--- | :--- | :--- |
| `li rd imm` | Load Immediate | `R[rd] = imm` | `lui`（如果需要），`addi` |

换句话说，当立即数介于 -2048 和 2047 之间时，`li` 会翻译成 `addi`。对于更大的值，`li` 会翻译成 **两条** 指令：`lui` 和 `addi`。

一般来说，编译器或汇编器会根据需要将大常量拆分到 `lui` 和 `addi` 指令中。毕竟，这个过程有一些重要的 **注意事项**。继续之前，请将鼠标悬停在下面两个脚注上。

* `lui` 用于设置高 20 bits[^lui-caveat]
* `addi` 用于“设置”低 12 bits[^addi-caveat]

[^lui-caveat]: 并将低 12 位清零
[^addi-caveat]: “Set” 指的是加上一个**符号扩展**的 12 位立即数

> **注意**：将 `li` 翻译为真实指令
>
> `addi` 会对其 12 位立即数进行符号扩展。参见下面的例 2。要小心！

> **提示**：例 1
> 将 `li x10 0x87654321` 翻译为真实指令。
>
> 解答：
>

```bash
lui  x10 0x87654
addi x10 x10 0x321
```

>

> **注**：显示解释
>
> 1. `lui` 将 `x10` 设置为 `0x87654000`。注意 `0x87654` 是 20 位。
> 2. `addi` 将 `x10` 设置为 `0x87654321 = 0x87654000 + 0x00000321`，其中后一个操作数是 12 位立即数 `0x321` 的符号扩展版本。
>

> **提示**：例 2：边界情况
> 将 `li x10 0xB0BACAFE` 翻译为真实指令。
>
> 不可行：
>

```bash
lui  x10 0xB0BAC
addi x10 x10 0xAFE
```

>
> 解答：
>

```bash
lui  x10 0xB0BAD
addi x10 x10 0xAFE
```

> **注**：显示解释
>
> 我们先考虑稻草人论证[^strawman]，它**行不通**：
>
> [^strawman]: 维基百科：[稻草人](https://en.wikipedia.org/wiki/Straw_man)

```bash
lui  x10 0xB0BAC
addi x10 x10 0xAFE
```

> 记住，`addi` 指令会对 12 位立即数 `imm` 进行**符号扩展**。如果 `imm` 的符号位被置位，那么 `imm` 为负数，会从先前 `lui` 指令设置的高 20 位中**减去 1**。
>
> 1. `lui` 将 `x10` 设置为 `0xB0BAC000`。
> 2. `addi` 将 `x10` 设置为 `0xB0BAC000 + 0xFFFFFAFE`，因为 12 位立即数 `0xAFE` 是一个补码负数。随后 `x10` 被设置为 `0xB0BABAFE`。
>
> fig-li-lui-strawman “可爱地”[^pain] 用十六进制运算和代数性质说明了这种“减一”。
>
> [^pain]: 对“可爱”的某种定义而言；这里指“酷炫数学”

![算术示例：将十六进制值 0xB0BAC000 与 0xFFFFFAFE 相加，得到结果字 0xB0BABAFE。该运算被拆分为：最低的三个半字节与三个 0 相加，最高的五个半字节与 -1 相加，其中 -1 用五个十六进制 F 表示。](/learn/cs61c/assets/rv-isa-formats-ii-li-lui-strawman.webp)

*当 `addi` 的立即数 `imm` 是有符号的时，朴素的 `lui` 立即数 `immu` 将产生错误的数值常量。*

> 要解决这个问题，需要知道：在解析 `li` 伪指令时，`addi` 总是紧随 `lui`，而 `addi` 总是对其立即数 `imm` 进行符号扩展。因此，如果 `addi` 的 12 位 `imm` 字段为负，就**主动加 1**到 `lui` 的 20 位 `immu` 字段：

```bash
lui  x10 0xB0BAD
addi x10 x10 0xAFE
```

> 1. `lui` 将 `x10` 设置为 `0xB0BAD000`。
> 2. `addi` 将 `x10` 设置为 `0xB0BAD000 + 0xFFFFFAFE`，因为 12 位立即数 `0xAFE` 是补码负数。随后 `x10` 被设置为 `0xB0BACAFE`。

### 将高位立即数加到 PC

即将推出。用于 [J-Type 指令](#学习成果-1)。

| 指令 | 名称 | 描述 |
| :--- | :--- | :--- |
| `auipc rd immu` | Add Upper Imm to PC | `imm = immu << 12`<br/>`R[rd] = PC + imm` |

### U-Type：字段

为了将 `lui` 和 `auipc` 转换为机器码，我们需要一种支持 20-bit 立即数的指令格式。
U-Type 指令格式仅被 `lui` 和 `auipc` 使用，并且它是 [RISC-V 绿卡](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card) 的 [指令格式表](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types) 中最后几行之一。

![U 型指令格式布局，语法为 opname rd immu，字段包括 imm[31:12]（位 31–12）、rd（位 11–7）和 opcode（位 6–0）；附加说明指出，immu 是 32 位立即数的高 20 位，由该字段左移 12 位得到。](/learn/cs61c/assets/rv-isa-formats-ii-u-type.webp)

*U 型指令格式。*

U 型指令只有三个字段（fig-u-type）：

* **寄存器操作数**：U 型字段 `rd` 是用于存放立即数的目标寄存器。

* **操作码**：U 型字段 `opcode` 指定操作：`auipc` 或 `lui`（tab-u-type）。

* **常量操作数**：**高位立即数字段**（我们称之为 `immu`）指定一个 20 位立即数值。`immu` 被**左移** 12 位，以构成 32 位数值常量的高 20 位 `imm`（fig-u-type-immu）。

| 指令 | imm[31:12] ("immu") | rd | opcode |
| :-- | :-- | :-- | :-- |
| `auipc` | `imm[31:12]` | `rd` | `0010111` |
| `lui` | `imm[31:12]` | `rd` | `0110111` |

## 总结

### 结论$\dots$

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 12.4 - RISC-V Instruction Formats II: Summary》<https://www.youtube.com/embed/Ntp8UOhJleU>

>

#### 指令转换

回顾一下，RISC-V 中的每条指令都可以表示为一个 32 位二进制值，该值编码了指令类型以及指令中包含的任何寄存器/立即数。要将 RISC-V 指令转换为二进制，反之亦然，可以使用下面的步骤。61C 参考表对转换非常有用！

**RISC-V ⇒ 二进制**

1. 确定指令类型（R、I、I*、S、B、U 或 J）
2. 找到对应的指令格式
3. 如果适用，将寄存器和立即数值转换为二进制
4. 按照指令格式排列二进制位，包括操作码位（可能还有 funct3/funct7 位）

**二进制 ⇒ RISC-V**

1. 使用操作码（可能还有 funct3/funct7）位确定指令
2. 根据指令格式将二进制表示划分为若干段
3. 转换寄存器和立即数值
4. 根据指令类型/格式组合出最终指令

下面是一个示例，展示了一系列 RISC-V 指令及其对应的二进制转换。

| `example.S` | `example.bin` |
| :--- | :--- |
| `main:`| （不适用） |
| `addi sp,sp,-4` | `11111111110000010000000100010011` |
| `sw   ra 0(sp)` | `00000000000100010010000000100011` |
| `addi s0 sp 4`  | `00000000010000010000010000010011` |
| `mv   a0 a5`    | `00000000000001111000010100010011` |
| `call printf`   | `00000000010001000000000011101111` |
| `...` | （省略）

### 教材阅读

P&H 2.5, 2.10

<!-- ## Additional References -->

### 练习

检验你的知识！

#### 概念复习

**官方练习（先自己想一想，再展开解答对照）**

1. **判断正误**：在 RISC-V 中，指令的操作码字段决定其类型（R-Type、S-Type 等）。

<details>
<summary>官方解答</summary>


**正确。** 指令的操作码字段唯一标识指令类型，并使我们能够识别正在处理的指令格式。操作码位于机器指令的最低 7 位（第 0-6 位）。

</details>

**官方练习（先自己想一想，再展开解答对照）**

2. **判断正误**：在 RISC-V 中，指令 li x5 0x44331416 在转换为二进制时是否总是编码为 32 bits。

<details>
<summary>官方解答</summary>


**错误。** 这有点像一个陷阱题。确实，RISC-V 中的每条常规指令总是会被编码为 32-bits。然而，`li` 实际上是一条伪指令！回想一下，伪指令可以转换为一条或多条 RISC-V 指令。在这种情况下，li 会被转换为一条 `addi` 指令和一条 `lui` 指令。因此，`li x5 0x44331416` 实际上会被编码为 64-bits，因为它表示两条 RISC-V 指令。

</details>

**官方练习（先自己想一想，再展开解答对照）**

3. **判断正误**：我们可以使用分支指令将 PC 移动一个字节。

<details>
<summary>官方解答</summary>


**错误。** 分支指令的偏移量以隐含的零作为最低有效位，因此我们只能按能被 2 整除的偏移量移动 PC（关于为什么会这样，请回看[本节](#学习成果-1)中的解释！）。分支指令的完整偏移量将是 13-bit 偏移量 `{imm[12:1], 0}`，其中我们从指令的二进制编码中取出立即数位，并加上隐含的零。

</details>

#### 短练习

**官方练习（先自己想一想，再展开解答对照）**

1. 将以下 RISC-V 寄存器转换为它们的二进制表示：
* `s0`
* `sp`
* `x9`
* `t4`

<details>
<summary>官方解答</summary>

注意，由于 RISC-V 中有 32 个不同的寄存器，我们需要 5 位来编码它们。
查看 61C 参考表，我们可以看到 `s0` 指的是 `x8` 寄存器。为了得到最终答案，我们将 8 转换为二进制：`0b01000`。按照与上面相同的过程，我们得到其余答案……
* `s0`：`x8` = `0b01000`
* `sp`：`x2` = `0b00010`
* `x9`：`x9` = `0b01001`
* `t4`：`x29` = `0b11101`

</details>