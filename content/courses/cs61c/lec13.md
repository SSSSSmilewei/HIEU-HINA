> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 机器语言

### 学习成果

* 了解机器指令遵循指令格式。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 11.1 讲 - RISC-V 指令格式 I：简介》<https://www.youtube.com/embed/DsDnNqL4gCo>

>

回顾[之前](/courses/cs61c/learn/lec03#引言)的内容，ISA 规定了[汇编指令](/courses/cs61c/learn/lec09#汇编语言)、机器指令，以及诸如[寄存器](/courses/cs61c/learn/lec09#rv32i-寄存器)、[内存访问](/courses/cs61c/learn/lec10#学习成果)和[指令执行](/courses/cs61c/learn/lec11#学习目标)等基本体系结构特性。

为了充分利用 ISA，我们必须编写[机器指令](/courses/cs61c/learn/lec09#机器语言)，它们是汇编指令的位表示。

> **注意**：程序二进制文件依赖于 ISA
>
> 程序以二进制形式分发，即作为汇编后的机器码。每个程序都绑定到特定的指令集，而不同体系结构（例如手机与 PC）有不同的指令集。RISC-V 程序可执行文件无法在 Intel 机器上运行！[^backwards-compatible]
>
> [^backwards-compatible]: 话虽如此，许多指令集是向后兼容的，并会随时间演进。例如，如今采用 x86 ISA 的最新 PC 仍可运行 Intel 8088（1981）的程序！
>

### 指令格式

在讨论[指令执行](/courses/cs61c/learn/lec11#学习目标)和程序计数器时，我们了解到所有 RV32I 指令都是[字大小](/courses/cs61c/learn/lec11#程序计数器pc)。[^instruction-word] 这种简化适用于 RISC-V：指令与数据字大小相同（32 位），因此它们可以利用相同的硬件进行内存访问。

我们如何将 `add x1 x2 x3` 转换为 32 位字 `00000000001100010000000010110011`？

[^instruction-word]: 我们涵盖 RV32I（32 位整数指令）。相同的 32 位指令用于 RV32、RV64、RV128。

RISC-V 定义了六种基本**指令格式**，其中相似的指令使用相同的格式。每种指令格式将指令字划分为多个**字段**；每个字段告诉处理器有关该指令的某些信息。

我们希望你将这两章当作一次解谜寻宝，在其中学习如何解读 [RISC-V 绿卡](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card) 和 [指令类型](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types) 表最右侧的列。

* 本章：R-Type、I-Type、S-Type
* 下一章：B-Type、U-Type、J-Type

## R-type 指令格式

### 学习成果

* 通过 `opcode` 字段识别指令格式类型。
* 在 R-type 汇编指令和机器指令之间进行转换。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 11.2 - RISC-V Instruction Formats I: R-Format Layout》<https://www.youtube.com/embed/MpFv2_nuXv4>

>

与 [IEEE 754 浮点数](/courses/cs61c/learn/lec08#ieee-754-单精度浮点数) 类似，一条机器指令的 32 位被划分为多个字段。与浮点数类似，每个字段都有一个**名称**，并占据给定的位位置集合（因此具有固定宽度）。与浮点数不同，字段名称和位置本身取决于**指令类型**。

例如，图 fig-opcode-field 展示了一条 R-type 指令。名为 `opcode` 的字段占据最低有效位（位位置 0 到 6）；`opcode` 字段宽 7 位。还要注意，汇编指令 `opname rd rs1 rs2` 与指令字段共享_部分_命名，_但并非全部_。例如，`rs1`、`rs2` 和 `rd` 是字段名，但 `opname` 不是。

![用于读取 32 位 RISC-V 指令字的模板：注释显示位位置、字段名（例如 opcode）和字段宽度；该横条从第 31 位到第 0 位依次划分为 funct7、rs2、rs1、funct3、rd 和 opcode。](/learn/cs61c/assets/rv-isa-formats-i-opcode-field.webp)

*字段名称和位置取决于指令格式。*

> **注意**：指令格式规定了哪些字段位于何处！
> 不同的指令格式可能具有不同的字段。有时，不同格式可能为同一字段名指定_不同的位置_！

> **提示**：使用 `opcode` 确定指令格式！
>
> 幸运的是，所有 RISC-V [指令格式](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types) 都将最低的 7 位保留给 `opcode` 字段。每种指令格式都被分配一组**不同**的操作码值。
>
> 在将机器指令转换为汇编时，硬件会**首先**查看 7 位的 `opcode`，以识别指令格式类型。**一旦识别出格式类型**，硬件就知道如何处理指令的其余部分。

### R-Type：字段

R-Type 指令格式是 [指令格式表](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types) 的第一行，该表来自 [RISC-V 绿卡](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card)。所有**寄存器-寄存器算术指令都使用 R-Type**（“R”代表 Register）。现在我们用“算术”来涵盖算术和按位运算：`add`、`xor`、`sll` 等。
我们建议你在探索下面的 R-Type 指令格式时参考 [算术指令表](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-arithmetic)。

fig-r-type（fig-opcode-field，注释较少）展示了 R-Type 格式。注意，所有寄存器-寄存器算术指令都遵循相同的汇编指令语法 `opname rd rs1 rs2`。

![RISC-V R-type 布局，描绘汇编格式：opname rd rs1 rs2 位于一个 32 位条上方，字段包括 funct7（第 31–25 位）、rs2（第 24–20 位）、rs1（第 19–15 位）、funct3（第 14–12 位）、rd（第 11–7 位）和 opcode（第 6–0 位），其中 rs1 和 rs2 是源寄存器，rd 是目标寄存器。](/learn/cs61c/assets/rv-isa-formats-i-r-type.webp)

*R-Type 指令格式。*

**寄存器操作数**：名为 `rs1`、`rs2`、`rd` 的三个 R-Type 字段映射到它们对应的汇编指令操作数。每个字段是一个 5 位无符号整数（$0$ 到 $31$），对应一个寄存器编号（`x0-x31`）。寄存器名称（例如 `a0`）首先被转换为它们的寄存器编号（例如 `x10`），然后转换为它们的位模式（例如 `01010`）。

* `rs1`：“源”寄存器，第一个操作数
* `rs2`：“源”寄存器，第二个操作数
* `rd`：“目标”寄存器获得算术计算的结果。

**其他字段**：汇编指令操作 `opname` 映射到三个字段中：

* `opcode`：所有 R-type 指令都有相同的 7 位操作码：`0110011`。
* `funct3`、`funct7`：要执行的算术操作。`funct3` 字段宽 3 位；`funct7` 宽 7 位。

> **注意**：为什么我们使用 17 位来指定操作/操作码？
> 在整个基础 RV32I 指令集中，指令数量当然少于 32 位字中 $2^{32}$ 个可能表示的事物，因此一些冗余不可避免。好的设计需要好的前提。
>
> 不同的指令格式**尽可能为相同字段复用相同的位位置**。保持指令格式尽可能相似可降低硬件复杂度。因此，寄存器字段 `rs1`、`rs2` 和 `rd` 被优先考虑，而像 `funct3` 和 `funct7` 这样的操作码字段占据剩余位。
>

### 汇编指令 $\rightarrow$ 机器指令

考虑 fig-rtype-add-example，它将 `add x18 x19 x10` 转换为一条机器指令。

![add x18 x19 x10 的编码：funct7 为 0b0000000，rs2 为 0b01010（对应寄存器 x10），rs1 为 0b10011（对应寄存器 x19），funct3 为 0b000，rd 为 0b10010（对应寄存器 x18），opcode 为 0b0110011，箭头将 add 连接到 funct7 和 funct3，并将寄存器名称连接到它们的 5 位字段。](/learn/cs61c/assets/rv-isa-formats-i-rtype-add-example.webp)

*R-Type 指令 `add x18 x19 x10`。*

> **注**：将指令从汇编转换为机器码
>
> 1. **确定指令格式类型**。使用 [RISC-V 绿卡](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card)。
>
> 1. **确定操作字段编码**。使用 [RISC-V 绿卡](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card) 来确定 `opcode` 以及（如适用）`funct3` 和 `funct7`。
>
> 1. **转换寄存器、立即数等。**
>
> 1. （如需要以便人类阅读）**转换为十六进制**。
>

1. **确定指令格式类型**。`add` 是 R-type，因为它对两个寄存器操作数执行算术运算。我们使用 RISC-V 绿卡上的[算术指令表](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-arithmetic)。

1. **确定操作字段编码**。

    * `opcode`：`0110011`（对于所有 R-Type 指令）。
    * `funct3`：`000`，用于 `add`
    * `funct7`：`0000000`，用于 `add`

1. **转换寄存器、立即数等。**

    * `rs1`：寄存器 `x19`。将 $19$ 转换为 5 位无符号整数表示 `10011`。
    * `rs2`：寄存器 `x10`。将 $10$ 转换为 5 位无符号整数表示 `01010`。
    * `rd`：寄存器 `x18`。将 $18$ 转换为 5 位无符号整数表示 `10010`。

1. （如需要）转换为十六进制。

    * 我们把它留作你的练习！

### 机器指令 $\rightarrow$ 汇编指令

将机器码翻译为汇编的步骤：

1. 如有需要，转换为二进制。然后，找到操作码，并用它确定指令格式类型。
1. 根据指令格式类型拆分为字段。
1. 对于 R-Type，根据 `funct3`、`funct7` 字段确定汇编指令 `opname`。
1. 对于 R-Type，确定寄存器操作数以及（如有需要）寄存器名称。

最后两步是 **R-Type** 特有的。一般来说，无论指令格式类型如何，都应始终执行前两步。然后，执行特定于该类型的转换，以重建原始汇编指令。

> **提示**：快速检查
>
> 将这个字翻译为 RISC-V 指令：
> `0x01B342B3`。
>
> 二进制为：`0b0000 0001 1011 0011 0100 0010 1011 0011`。
>
> * **A.** `slt  x5  x6 x27`
> * **B.** `slt x27  x5  x6`
> * **C.** `slt  x5 x27  x6`
> * **D.** `xor s11  t0  t1`
> * **E.** `xor  t0  t1 s11`
> * **F.** `xor  t0 s11  t1`
> * **G.** 其他

> **注**：显示答案
>
> **E.** `xor  t0  t1 s11`
>

解释：

1. 我们已经将 `0x01B342B3` 转换为二进制：`0b0000 0001 1011 0011 0100 0010 1011 0011`。

    **然后，找到操作码，并用它确定指令格式类型。** `opcode` 字段始终是指令的最低 7 位，无论格式如何。`0110011` 是 R-Type 指令的操作码。

2. **根据指令格式类型拆分为字段。**。对于翻译而言，像上面那样在视觉上把半字节分隔开并不是特别有用。在 fig-practice-hex-xor 中，上面的 32 位模式在视觉上被拆分为 R-Type 指令格式的六个字段。

![R 型示例：funct7 为 0b0000000，rs2 为 0b11011，rs1 为 0b00110，funct3 为 0b100，rd 为 0b00101，opcode 为 0b0110011，在字段翻译后对应于 xor x5 x6 x27。](/learn/cs61c/assets/rv-isa-formats-i-practice-hex-xor.webp)

*一旦已知指令的类型，就可以将指令位映射到字段。*

3. **确定汇编指令 `opname`**。`funct3` 字段为 `100`；`funct7` 字段为 `0000000`。我们在 [绿色卡片](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-arithmetic) 上查找这些字段，发现该指令为 `xor`。

4. **确定寄存器**。使用 [寄存器约定表](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-calling-convention) 获取寄存器名称。

    * `rd`：`00101` 为 $5$，因此寄存器 `x5`，即 `t0`。
    * `rs1`：`00110` 为 $6$，因此寄存器 `x6`，即 `t1`
    * `rs2`：`11011` 为 $27$，因此寄存器 `x27`，即 `s11`。

综上所述，该指令为 **E.** `xor  t0  t1 s11`。

### R 型的设计决策

考虑 tab-r-type 中所示的所有 10 条 R 型指令，它是对 RISC-V 绿色卡片上 [等价表](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-arithmetic) 最右侧列的重排。

分析这张表。你注意到了什么？你想知道什么？下面的讨论问题练习以下内容：

1. 阅读并解释指令字段
1. 培养你对体系结构的设计直觉。

| 指令 | funct7 | rs2 | rs1 | funct3 | rd | opcode |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `add` | `0000000` | `rs2` | `rs1` | `000` | `rd` | `0110011` |
| `sub` | `0100000` | `rs2` | `rs1` | `000` | `rd` | `0110011` |
| `and` | `0000000` | `rs2` | `rs1` | `111` | `rd` | `0110011` |
| `or` | `0000000` | `rs2` | `rs1` | `110` | `rd` | `0110011` |
| `xor` | `0000000` | `rs2` | `rs1` | `100` | `rd` | `0110011` |
| `sll` | `0000000` | `rs2` | `rs1` | `001` | `rd` | `0110011` |
| `srl` | `0000000` | `rs2` | `rs1` | `101` | `rd` | `0110011` |
| `sra` | `0100000` | `rs2` | `rs1` | `101` | `rd` | `0110011` |
| `slt` | `0000000` | `rs2` | `rs1` | `010` | `rd` | `0110011` |
| `sltu` | `0000000` | `rs2` | `rs1` | `011` | `rd` | `0110011` |

> **提示**：讨论问题 1
> R-Type：有多少个不同的 `opcode`？

> **注**：显示解释
> 所有 R-Type 共用一个 `opcode`：`0110011`。

> **提示**：讨论问题 2
> R-Type：有多少个不同的 `funct3`？有多少个不同的 `funct7`？

> **注**：显示解释
>
> * `funct3`：有 8 个不同值，尽管共有 10 条指令。
> * `funct7`：有 2 个不同值。其余两条指令在 `funct7` 字段上不同。

> **提示**：讨论问题 3
> 哪些指令共享 `funct3` 字段？它们对应的 `funct7` 字段是什么？

> **注**：显示解释
>
> * `funct3` 字段 `000`：`add` 和 `sub`。要区分它们，请看 `funct7` 字段。
>     * `sub` 在 bit 30 处有一个 `1`，而 `add` 没有。
> * `funct3` 字段 `101`：`srl`、`sra`。要区分它们，请看 `funct7` 字段。
>     * `sra` 在 bit 30 处有一个 `1`，而 `srl` 没有。
>

> **提示**：讨论问题 4
> 对于你在上一部分找到的指令，它们还有哪些 _其他_ 相似之处？为什么这可能有用？

> **注**：显示解释
>
> 我们已经预先展开了这个框，因为它非常重要。
>
> * `add` 和 `sub` 可以共享硬件。要用 `add` 执行 `sub rd rs1 rs2`，硬件应对寄存器 `rs2` 的值取反。因此 Bit 30 是一个**标志**，即布尔指示符，用来指示何时需要在相加之前对 `rs2` 的位执行补码**取反**（用于 `sub`）。如果 Bit 30 为 0，就照常 `add` 即可。
> * `srl` 和 `sra` 都是右移，并且可以共享硬件。区别在于**符号扩展**。因此 Bit 30 是一个标志，用来指示何时需要进行符号扩展并插入前导 `1`（用于 `sra`）。如果 Bit 30 为 0，就为 `srl` 做零扩展即可。

## I 型

### 学习成果

* 在 I-type 汇编指令和机器指令之间进行转换。
* 思考为什么 load 和 `jalr` 是 I-Type 指令。
* 将 `jr` 和 `ret` 伪指令转换为机器指令。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 讲座 11.3 - RISC-V 指令格式 I：I 型格式布局》<https://www.youtube.com/embed/EtLGVuSFwkU>

>

现在我们转向下一种指令格式：I-Type。虽然“I”代表 Immediate（立即数），但 I-Type 指令格式用于多种指令：

* **寄存器-立即数**算术指令
* 加载指令
* `jalr` 指令
* （超出范围）环境调用和断点

I-Type 指令格式是[指令格式表](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types)中的第二行和第三行。

### I-Type：字段

我们首先讨论形如 `opname rd rs1 imm` 的算术指令，例如 `addi`、`xori` 等。该格式如图 fig-i-type 所示：

![RISC-V I-type 布局：汇编 opname rd rs1 imm 位于一个 32 位条上方，其中 imm[11:0]（第 31–20 位）、rs1（第 19–15 位）、funct3（第 14–12 位）、rd（第 11–7 位）和 opcode（第 6–0 位），标注了 12 位立即数、源寄存器和目标寄存器字段。](/learn/cs61c/assets/rv-isa-formats-i-i-type.webp)

*I-Type 指令格式。*

I-Type 字段：

* **寄存器操作数**：注意，寄存器字段  `rs1` 和 `rd` 在 I-Type 和 [R-type](#r-type字段) 中位于相同位置；这种有意设计降低了硬件复杂度。
* **常量操作数**：**立即数字段**[^imm-reminder] `imm` 指定一个 12 位宽的数字常量。I-Type 没有第二个源寄存器 `rs2`，因此 `imm` 复用这些位位置，在第 15 到 31 位之间编码一个更大的数字常量。

    12 位立即数是一个补码整数，范围为 $-2^{11} = -2048$ 到 $2^{11} - 1 = 2047$。在运算中使用这个 12 位宽的值之前，硬件会将其**符号扩展**为 32 位宽的值。
* **操作字段**：`opcode`、`funct3`

[^imm-reminder]: 再次说明，立即数之所以这样称呼，是因为它们的位模式被直接编码到机器指令中。

### 汇编指令 $\rightarrow$ 机器指令

考虑 fig-itype-addi-example，它将 `addi x15 x1 -50` 转换为一条机器指令。

![addi x15 x1 -50 的编码：imm[11:0] 保存 -50 的补码 0b111111001110，rs1 为 x1 的 0b00001，funct3 为 add 的 0b000，rd 为 x15 的 0b01111，opcode 为 I 型算术指令的 0b0010011。](/learn/cs61c/assets/rv-isa-formats-i-itype-addi-example.webp)

*I 型指令 `addi x15 x1 -50`。*

我们按照前面[将汇编翻译为机器码的步骤](#汇编指令-机器指令)：

1. **确定指令格式类型**。`addi` 是 I 型，因为它在寄存器操作数和常量操作数之间执行算术运算。我们使用 RISC-V 绿卡上的[算术指令表](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-arithmetic)。

1. **确定操作字段编码**。

    * `opcode`：`0010011`，适用于所有寄存器-立即数算术指令
    * `funct3`：`000`，适用于 `add`

1. **转换寄存器、立即数等**。

    * `rs1`：寄存器 `x1`。将 $1$ 转换为 5 位无符号整数表示 `00001`。
    * `rd`：寄存器 `x15`。将 $15$ 转换为 5 位无符号整数表示 `01111`。
    * `imm`：$-50$ 作为 12 位补码：
        * $+50$ 是 `0000 0011 0010`。
        * 翻转各位：`1111 1100 1101`。
        * 加一得到 $-50$：`1111 1100 1110`。

1. （如有需要）转换为十六进制。

    * 我们把它留作你的练习！

### I 型与 R 型

fig-comparison-itype-rtype 比较了我们目前见过的两种指令格式：

![R 型和 I 型指令格式并排比较：两种格式在 opcode、rd、funct3 和 rs1 的位位置上相同；R 型使用第 31–20 位表示 funct7 以及 rs2，而 I 型将该区域替换为 12 位立即数 imm[11:0]。](/learn/cs61c/assets/rv-isa-formats-i-comparison-itype-rtype.webp)

*I 型指令集与 R 型指令集的比较。*

同样，好的设计需要好的折中。如果我们只有单一的 R 型格式，并将 `imm` 指定为替换 `rs2` 的 5 位字段，那么我们将只能表示 32 个立即数值。因此，I 型字段将 `imm` 字段扩展到 R 型的 `rs2` 和 `funct7` 字段上，至少保证我们能表示更宽范围的 $2^{12}$ 个立即数值。

I 型设计与 R 型的一致性简化了硬件处理这两种指令格式的方式。常量通常很短，可以放入 12 位的 `imm` 字段中。对于更大的常量，我们必须使用像 `lui`（加载高位立即数）这样的额外指令，我们稍后讨论。

注意，3 位的 `funct3` 字段不足以指定 9 条寄存器-立即数算术指令，更不用说任何加载指令了。因此 I 型仍然有一些细节。继续！

### 算术移位（“I* 型”）

虽然没有官方的“I* 型”指令，但 [RV32I 非特权手册](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-5-1-integer-register-immediate-instructions) 说：

> 常量移位被编码为 I 型格式的一种特化。

在本课程中，我们将这些称为“I*-Type”（其中星号表示“大部分是 I-Type，除了一些细节”）。考虑 tab-istar-type 以及手册中的以下摘录：

> 要移位的操作数位于 rs1 中，移位量编码在 I-immediate 字段的低 5 位中。右移类型编码在第 30 位中。

| 指令 | imm[11:5] | imm[4:0] | rs1 | funct3 | rd | 操作码 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `slli` | `0000000` | `imm[4:0]` | `rs1` | `001` | `rd` | `0010011` |
| `srli` | `0000000` | `imm[4:0]` | `rs1` | `101` | `rd` | `0010011` |
| `srai` | `0100000` | `imm[4:0]` | `rs1` | `101` | `rd` | `0010011` |

观察：

* 算术位移操作只需要一个 5 位 **无符号** 立即数，位于 `imm[4:0]` 中。最大位移量为 31；任何更大的值都会将所有数据移出寄存器，而寄存器宽度为 32 位。

* 高七位[^itype-funct7] **不是** 立即数的一部分，其用法与 R-Type 指令 `sll`、`srl` 和 `sra` 中的 `funct7` 字段非常相似。

    * 与 R-Type 一样，第 30 位是一个标志，指示何时需要进行符号扩展。
    * 如果第 30 位为 1，则插入前导 `1`（用于 `srai`）。
    * 如果第 30 位为 0，则仅对 `srli` 进行零扩展（以及 `slli`，其中左移始终是逻辑左移）。

[^itype-funct7]: 课程 [RISC-V 绿卡](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card) 将这高 7 位标记为“funct7”——这是一个误称，因为 I 型没有 `funct7` 字段。根据 [RISC-V 非特权手册](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-5-1-integer-register-immediate-instructions)，这高 7 位实际上应重新标记为 `imm[11:5]`——属于 `imm[11:0]` 字段的一部分，但不被视为数值常量的一部分。

### 加载指令

请记住，指令格式只是格式而已。操作指定了硬件实际做什么。然而，保持相同的指令格式使我们能够简化和复用某些硬件。

**加载指令** 就是这样一个例子。
回想一下 [前面的章节](/courses/cs61c/learn/lec10#加载字) 中的内容：

> **加载字** 指令：
> 
> * **计算内存地址** `R[rs1]+imm`
> * 从内存中的这个地址**加载一个字**，`M[R[rs1] + imm][31:0]` 到**目标寄存器** `rd`。

因此，加载指令可以使用 I-Type 指令格式（fig-load-operation-isa）：

* `imm`、`rs1`、`rd` 字段
* `opcode`（所有指令都如此）。加载指令使用操作码 `000 0011`。
* `funct3` 指定部分加载和有符号/无符号加载。

![加载指令的 I-type 布局：语法 loadop rd imm(rs1)，其中立即数 imm[11:0] 作为字节偏移量加到基址 rs1 上，funct3，rd 作为加载值的目标，以及加载操作码字段；颜色编码区分立即数、源寄存器和目标寄存器。](/learn/cs61c/assets/rv-isa-formats-i-load-operation-isa.webp)

*加载指令使用 I-Type 指令格式。*

观察：

* 加载指令会执行内存访问这一事实与如何规定该指令无关。指令位只是提供足够的信息，让硬件能够译码并执行正确的指令。
* 加载指令*确实*与其他 I-Type 指令有一些相似之处。值得注意的是，加载指令也会执行**寄存器-立即数加法**，以按 `R[rs1] + imm` 计算内存地址。因此，加载指令可以复用寄存器-立即数算术指令所需的任何硬件。

我们建议复习[前面的章节](/courses/cs61c/learn/lec10#学习成果-1)，以了解 tab-i-type-loads 中每条加载指令的说明。

| 指令 | imm[11:0] | rs1 | funct3 | rd | opcode |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `lb` | `imm[11:0]` | `rs1` | `000` | `rd` | `0000011` |
| `lbu` | `imm[11:0]` | `rs1` | `100` | `rd` | `0000011` |
| `lh` | `imm[11:0]` | `rs1` | `001` | `rd` | `0000011` |
| `lhu` | `imm[11:0]` | `rs1` | `101` | `rd` | `0000011` |
| `lw` | `imm[11:0]` | `rs1` | `010` | `rd` | `0000011` |

#### 加载示例

> **提示**：快速检查
>
> 将 `lw x14 8(x2)` 翻译为机器指令。
>

> **注**：显示解释
>

![lw x14 8(x2) 的编码：偏移量 8 的 imm[11:0] 为 0b000000001000，rs1 为寄存器 x2 的 0b00010，funct3 为 0b010，rd 为 x14 的 0b01110，opcode 为加载指令的 0b0000011。](/learn/cs61c/assets/rv-isa-formats-i-practice-lw.webp)

*I-Type 指令 `lw x14 8(x2)`。*

>
> 我们遵循前面[将汇编翻译为机器码的步骤](#汇编指令-机器指令)：
>
> 1. **确定指令格式类型**。`lw` 是 I-Type。我们使用 RISC-V 绿卡上的[内存表](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-memory)。
>
> 1. **确定操作字段编码**。
>
>     * `opcode`：`0000011`，用于加载指令
>     * `funct3`：`010`，用于加载**字**
>
> 1. **翻译寄存器、立即数等**。
>
>     * `rs1`：基址寄存器 `x2`。将 $2$ 转换为 5 位无符号整数表示 `00010`。
>     * `rd`：寄存器 `x14`。将 $14$ 转换为 5 位无符号整数表示 `01110`。
>     * `imm`：地址偏移量 $+8$，作为 12 位补码：`0000 0000 1000`。

### `jalr`：I-Type

我们建议在继续之前复习[跳转指令](/courses/cs61c/learn/lec12#跳转指令)：

> **J**ump **a**nd **L**ink **R**egister（`jalr rd rs1 imm`）。将“返回地址”（`PC + 4`）链接到寄存器 `rd`。然后通过将 `PC` 设置为 `R[rs1] + imm` 来执行无条件跳转。

`jalr` 指令也可以由 I-Type 格式支持（fig-jalr-isa）：

* `imm`、`rs1`、`rd` 字段
* `opcode`（所有指令都如此）。`jalr` 使用操作码 `110 0111`。
* `funct3` 并非特别需要，因为只有一条 `jalr` 指令。然而，由于 I-Type 格式要求它，`jalr` 使用 `000`。

![I-type jalr 布局，包括立即数字段 imm[11:0] 作为加到源寄存器 rs1 上以形成跳转目标的偏移量，funct3，rd 接收链接值 PC 加四，以及操作码；注释区分偏移量、基址寄存器和链接目标。](/learn/cs61c/assets/rv-isa-formats-i-jalr-isa.webp)

*jalr 指令格式。程序计数器更新为基址寄存器加上一个数值常量，例如 `PC = R[rs1] + imm`。*

观察：

* 与加载指令类似，`jalr` 访问 PC 这一事实与我们如何指定该指令无关。 
* 与加载指令类似，`jalr` 也执行**寄存器-立即数加法**，因此 `jalr` 可以复用寄存器-立即数算术硬件来计算跳转地址 `R[rs1] + imm`。

> **注意**：`jr` 和 `ret` 呢？
>
> 伪指令不会被分配额外的 `opcode` 或 `funct3` 规范，因为它们不是真正的 RISC-V 指令。
>
> 伪指令 `jr rs1` 和 `ret` 分别是 `jalr x0 rs1 0` 和 `jalr x0 ra 0`。

### I-Type 的设计决策

本节旨在让你利用在本节学到的内容，培养对 I-Type 指令的直觉。

考虑 tab-i-type 中展示的 I-Type 指令[^ebreak-ecall]，它是对 RISC-V 绿卡上相关表格最右侧列的重排。

[^ebreak-ecall]: `ecall`、`ebreak` 不在我们的讨论范围内，但更多细节见 [RISC-V Green Card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card) 和 [RISC-V Unprivileged Manual](https://docs.riscv.org/reference/isa/unpriv/rv32.html#ecall-ebreak)。

| 指令 | imm[11:0] | rs1 | funct3 | rd | 操作码 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `addi` | `imm[11:0]` | `rs1` | `000` | `rd` | `0010011` |
| `andi` | `imm[11:0]` | `rs1` | `111` | `rd` | `0010011` |
| `ori` | `imm[11:0]` | `rs1` | `110` | `rd` | `0010011` |
| `xori` | `imm[11:0]` | `rs1` | `100` | `rd` | `0010011` |
| `slti` | `imm[11:0]` | `rs1` | `010` | `rd` | `0010011` |
| `sltiu` | `imm[11:0]` | `rs1` | `011` | `rd` | `0010011` |
| `lb` | `imm[11:0]` | `rs1` | `000` | `rd` | `0000011` |
| `lbu` | `imm[11:0]` | `rs1` | `100` | `rd` | `0000011` |
| `lh` | `imm[11:0]` | `rs1` | `001` | `rd` | `0000011` |
| `lhu` | `imm[11:0]` | `rs1` | `101` | `rd` | `0000011` |
| `lw` | `imm[11:0]` | `rs1` | `010` | `rd` | `0000011` |
| `jalr` | `imm[11:0]` | `rs1` | `000` | `rd` | `1100111` |
| `ecall` | `000000000000` | `00000` | `000` | `00000` | `1110011` |
| `ebreak` | `000000000001` | `00000` | `000` | `00000` | `1110011` |

| 指令 | imm[11:5] | imm[4:0] | rs1 | funct3 | rd | 操作码 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `slli` | `0000000` | `imm[4:0]` | `rs1` | `001` | `rd` | `0010011` |
| `srli` | `0000000` | `imm[4:0]` | `rs1` | `101` | `rd` | `0010011` |
| `srai` | `0100000` | `imm[4:0]` | `rs1` | `101` | `rd` | `0010011` |

> **提示**：讨论问题 1
> I-Type：有多少个不同的 `opcode`？

> **注**：显示解释
> 1. 算术：`0010011`
> 1. 加载：`0000011`
> 1. jalr：`1100111`
> 1. 其他（`ecall`、`ebreak`）：`1110011`

> **提示**：讨论问题 2
> 将 I-Type `funct3` 字段与 R-Type `funct3` 字段进行比较（来自上一节的 R-Type [表格](#r-型的设计决策)）。

> **注**：显示解释
>
> 与对应的 R-format 操作相同的八个唯一 `funct3` 字段（记住，没有 `subi`）
>
> | funct3 | R-Type  | I-Type |
> | :--: | :--: | :--: |
> | `000` | `add` | `addi` |
> | `000` | `sub` | |
> | `111` | `and` | `andi` |
> | `110` | `or` | `ori` |
> | `100` | `xor` | `xori` |
> | `001` | `sll` | `slli` |
> | `101` | `srl` | `srli` |
> | `101` | `sra` | `srai` |
> | `010` | `slt` | `slti` |
> | `011` | `sltu` | `sltiu` |
>

> **提示**：讨论问题 3
> 在 [tab-i-type(b)](#算术移位i-型) 中，“I*-Type”指令是什么，即指定了哪种算术运算？为什么 `imm` 只需要 5 位？高 7 位用于什么？与 R-type 有哪些相似之处？

见[上文]解释。

> **提示**：讨论问题 4
> 为什么 load 也使用 I-Type 指令格式？
> 那 `jalr` 呢？

第一个问题：见[上文]解释。第二个问题：见后面的章节。

## S 型

### 学习成果

* 在 S-type 汇编指令与机器指令之间进行转换。
* 推理为什么 store 指令 `sb`、`sh` 和 `sw` 有它们自己的指令格式。
* 推理为什么在 S-Type 格式中 `imm` 立即数字段被拆分成两个位范围。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 11.5 讲 - RISC-V 指令格式 I：S 格式》<https://www.youtube.com/embed/JmxA8jF-LME>

>

我们的下一个指令格式是 S-Type，即用于 **S**tore 指令 `sb`、`sh` 和 `sw` 的格式。虽然 load 指令很适合放入 [I-Type](#学习成果-2) 格式，但 store 指令使用寄存器的方式与我们目前见过的指令不同。我们需要一种特殊的指令格式来将 store 指令转换为机器码。

回顾[前面的章节](/courses/cs61c/learn/lec10#store-word)：

> **store word** 指令：
>
> * **计算内存地址** `R[rs1]+imm`
> * **将一个字**从寄存器 `rs2`、`R[rs2][31:0]` 存储到内存中的这个地址，`M[R[rs1] + imm][31:0]`。

[存储指令](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-memory) 因此需要以下字段：

* `rs1`：“base”寄存器，存储基址内存地址
* `rs2`：“source”寄存器，存储要存入内存的数据
* `imm`：补码“offset”，加到“base”寄存器上以形成存储时要使用的内存地址（存储地址 = R\[base register\]）+（立即数偏移量）
* `opcode`（正如所有指令一样）。存储指令使用操作码 `0100011`。
* `funct3` 指定部分存储。

存储指令有两个操作数寄存器，就像 [R-type](#学习成果-1) 指令一样，但没有目标寄存器 `rd`。相反，S-type 指令有一个立即数值，就像 [I-type](#学习成果-2) 指令一样。因此，我们使用一种新的指令格式：用于“Store”类型的 S-type。

### S-Type：字段

S-Type 指令格式是 [指令格式表](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types) 的第四行，该表来自 [RISC-V 绿卡](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card)。

这些 `storeop rs2 imm(rs1)` 指令的格式如图 fig-s-type 所示：

![RISC-V 存储指令的 S-type：语法为 storeop rs2 imm(rs1)，其中 imm 拆分为 imm[11:5] 和 imm[4:0]。rs2 是数据源寄存器，rs1 是基地址源寄存器，funct3 和 opcode 指定存储类型；一个括号表示两个立即数片段拼接形成 imm[11:0]，并与基址寄存器的内容相加，得到目标内存地址。](/learn/cs61c/assets/rv-isa-formats-i-s-type.webp)

*S-Type 指令格式。*

**寄存器操作数**：注意，寄存器字段 `rs1` 和 `rs2` 在 S-Type 和 R-type 中处于相同位置；这种有意设计降低了硬件复杂度。

**常量操作数**：与 I-Type 类似，**立即数字段** `imm` 指定一个 12 位宽的立即数值。然而，在 S-type 中，立即数字段被拆分为两个不同的位位置。立即数的低 5 位 `imm[4:0]` 位于机器码指令的位 `[11:7]` 中，高 7 位 `imm[11:5]` 位于位 `[31:25]` 中。

12 位立即数仍然是一个补码整数，范围为 $-2^{11} = -2048$ 到 $2^{11} - 1 = 2047$，就像在 I-type 中一样。不同之处在于，我们现在必须根据是要翻译成机器码还是汇编代码，来拆分这些位或将它们组合起来以恢复立即数。

### 汇编指令 $\rightarrow$ 机器指令

考虑将 `sw x14 36(x2)` 翻译为图 fig-practice-sw 所示的机器指令。

![sw x14 36(x2) 的编码：imm[11:5] 为 0b0000001，rs2 为 0b01110（对应寄存器 x14），rs1 为 0b00010（对应寄存器 x2），funct3 为 0b010，imm[4:0] 为 0b00100，opcode 为 0b0100011，拼接拆分后的立即数，并翻译字存储的存储字段。](/learn/cs61c/assets/rv-isa-formats-i-practice-sw.webp)

*S 型指令 `sw x14 36(x2)`。*

我们沿用之前介绍的[将汇编翻译为机器码的步骤](#汇编指令-机器指令)：

1. **确定操作字段编码**。

    * `opcode`：所有 S 型指令的 `0100011`
    * `funct3`：对于 `sw`，`010`

1. **翻译寄存器和立即数。**

    * `rs1`：寄存器 `x2`。将 $2$ 转换为 5 位无符号整数表示 `0b00010`。
    * `rs2`：寄存器 `x14`。将 $14$ 转换为 5 位无符号整数表示 `0b01110`。
    * `imm`：将 $36$ 表示为 12 位补码，拆分为 7 个高位和 5 个低位：
        * $+36$ 为 `0b0000 0010 0100`。
        * 将偏移量位拆分为高位和低位位置，如 fig-practice-sw-imm 所示：高位 `imm[11:5] = 0b0000001`，低位 `imm[4:0] = 0b00100`

1. （如需要）转换为十六进制。

    * 我们将其留作你的练习！

![两单元格表格，展示偏移量 36 如何打包到 S 型立即数字段中：imm[11:5] 为 0b0000001，imm[4:0] 为 0b00100，它们拼接成 12 位偏移量。](/learn/cs61c/assets/rv-isa-formats-i-practice-sw-imm.webp)

*S 型指令 `sw x14 36(x2)` 的立即数（偏移量）值。*

### S 型 vs. I 型 vs. R 型

fig-R-I-S-type-comparison 比较了我们目前见过的三种指令格式：

![三种 32 位指令格式对比：R 型（funct7、rs2、rs1、funct3、rd、opcode）、I 型（imm[11:0]、rs1、funct3、rd、opcode）和 S 型（imm[11:5]、rs2、rs1、funct3、imm[4:0]、opcode），其中 opcode、funct3 和 rs1 的位置共享，并用颜色编码表示不同的寄存器和立即数字段。](/learn/cs61c/assets/rv-isa-formats-i-R-I-S-type-comparison.webp)

*S 型指令集与 I 型和 R 型指令集的比较。*

同样，与 I 型类似，S 型指令将 `imm` 字段扩展到 R 型的 `funct7` 字段上。然而，与 I 型不同，存储指令使用第二个源操作数寄存器 `rs2`，并且需要使用位 `[24:20]` 来编码使用哪个寄存器访问要存储到内存的数据。

然而，如果我们只有替换 `funct7` 的 7 位字段，那么只能表示 128 个立即数值。由于 S 型指令不写入目标寄存器 `rd`，我们还有另一个 5 位字段可用于表示 12 位的 `imm` 字段。存储指令中的立即数表示要加到基地址上的偏移量。这些偏移常量通常很短，可以放入 12 位的 `imm` 字段中。

> **注**：为什么在 S 型中拆分立即数字段？
>
> RISC-V ISA 设计优先将 **寄存器**字段保持在机器码中的同一位置，以便在处理指令时容易找到这些值。我们将用于源寄存器 `rs1` 和 `rs2`（我们从中读取的寄存器）以及目标寄存器 `rd`（我们写入的寄存器）的位位置保持不变。
>
> 处理器知道：
>
> * 如果我们正在读取某个寄存器的值，源寄存器 `rs1` 将位于位 `[19:15]`。
> * 如果我们有第二个要读取的源寄存器，`rs2` 将位于指令中的位 `[24:20]`。
> * 如果我们正在向目标寄存器写入值，`rd` 将位于位 `[11:7]`。
>
> 立即数值不太关键，可以在机器码中移动。由于 S 型指令不使用 `rd` 字段，我们可以用这些位来扩展表示 `imm` 的空间，但拆分为两个位位置 `[31:25]` 和 `[11:7]`。
>

三种指令类型格式之间的一致性使得硬件设计变得简单！

### S 型指令参考

本节旨在基于你在本节学到的内容，作为 S-Type 指令的参考。

考虑 RISC-V green card 中 tab-s-type 所示的 S-Type 指令。

| 指令 | imm[11:5] | rs2 | rs1 | funct3 | imm[4:0] | opcode |
| :-- | -- | -- | -- | -- | -- | --: |
| `sb` | `imm[11:5]` | `rs2` | `rs1` | `000` | `imm[4:0]` | `0100011` |
| `sh` | `imm[11:5]` | `rs2` | `rs1` | `001` | `imm[4:0]` | `0100011` |
| `sw` | `imm[11:5]` | `rs2` | `rs1` | `010` | `imm[4:0]` | `0100011` |

回想一下，store 指令只将指定的字节写入内存。我们不需要符号扩展/逻辑扩展。

> **注**：`funct3` 字段
>
> 注意，S-Type 指令中的 `funct3` 字段与使用 I-Type 格式的加载指令中的对应字段完全一致。
>
> * 存储/加载 **字节**（8-bits）：`sb` 和 `lb` 的 `funct3` 字段均为 `000`。
> * 存储/加载 **半字**（16-bits）：`sh` 和 `lh` 的 `funct3` 字段均为 `001`。
> * 存储/加载 **字**（32-bits）：`sw` 和 `lw` 的 `funct3` 字段均为 `010`

<!--

#### TODO: put this somewhere

:::{warning} Why do we use 17 bits to specify the operation?

Remember there are only 10 R-Type, 17 I/I*-Type, and 3 S-Type instructions! Across the entire base RV32I instruction set, there are certainly fewer instructions than the $2^32$ possible representable things in a 32-bit word, so some redundancy is unavoidable.

More importantly, we will see that to simplify architecture design, different instruction formats **reuse the same bit positions for the same fields wherever possible**. The register fields `rs1`, `rs2`, and `rd` are therefore prioritized, and fields like `funct3` and `funct7` occupy the remaining bits.

:::

-->

## 总结

### 结论$\dots$

简化适用于 RISC-V：指令与数据字大小相同（32 bits），因此它们可以利用相同的硬件进行内存访问。

本章涵盖三种（六种中的）机器语言指令格式：

* R-Type
* I-Type
* S-Type

### 教材阅读

P&H 2.5, 2.10

### 补充参考