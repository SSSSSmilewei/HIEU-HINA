> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 程序计数器

### 学习目标

* 理解程序计数器（PC）寄存器如何在指令之间更新。
* 理解处理器如何使用 PC 来确定要加载和执行哪条指令。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 09.2 - RISC-V Decisions II: A Bit About Machine Program》<https://www.youtube.com/embed/X6SbnHmeN6w>

>

到目前为止，我们已经看到，在执行过程中，值存储在**寄存器**中。**汇编指令**对寄存器进行操作，并在寄存器与内存之间加载/存储值。

我们将在接下来的两章中讨论 RISC-V 内存模型的基础知识。

### 存储程序再探

在[前面的章节](#sec-stored-program)中，我们讨论了**存储程序**计算机的概念，如今所有通用计算机实际上都在使用这一概念：

> 数据不必只表示数字；它也可以表示程序本身。

回想一下，汇编语言通常由编译器生成。[^call] 然后由汇编器生成机器可读代码。通常，它被存储为可执行文件，随后被加载到内存的 **text** 段中：

![C 地址空间示意图：text 位于最低地址，data 位于 text 之上，堆位于 data 之上并向上增长，栈从最高地址向下增长，堆与栈之间是未使用空间。](https://notes.cs61c.org/content/rv-decision-making/#fig-c-mem-layout)

*(C 内存布局（重印自[本节](#sec-mem-layout)的 fig-c-mem-layout）。)*

[^call]: We expand on the compiler-assembler-linker-loader process in a [later section](#sec-call).

RISC-V 有类似的内存模型。每条 RISC-V 汇编指令都存储为**机器码**，即位。每条汇编指令转换为一条 32 位机器指令（在 RV32I 中，我们的字长为 32 位）。例如，指令 `slli x12 x10 0x10` 转换为位 `0x01051613`。[^instruction-formats]。这些 32 位机器指令随后组成机器码可执行文件。

机器码可执行文件太大，无法放入寄存器，因此它驻留在**内存**中（在 C 中，这将是 text 段）。程序本身本质上是一系列 RISC-V 指令，每条指令宽 32 位，这些指令通常按顺序执行，直到处理器遇到[分支或跳转](#sec-branches)。

[^instruction-formats]: 我们稍后会看到如何进行这种转换。

### 程序计数器（PC）

计算机如何知道要执行哪条指令？处理器也会在一个**寄存器**中跟踪这个值！摘自 [RV32I Specification](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-2-programmers-model-for-base-integer-isa)：

> 还有一个额外的非特权寄存器：程序计数器 `PC` 保存当前指令的地址。

**程序计数器**（PC[^pc]）实际上是一个指向内存的指针，并且是一个名为 `pc` 的寄存器。[^pc-name] `pc` 寄存器**不是**编号为 `x0` 到 `x31` 的 32 个寄存器之一。它是一个_单独的_寄存器，通常不会被指令显式指定为读/写目标。

[^pc]: Program Counter, not Personal Computer. 

[^pc-name]: Intel 将程序计数器称为指令指针（IP）。Verilog 语法中是 PC，不过 [RISC-V Unprivileged Manual](https://docs.riscv.org/reference/isa/unpriv/rv32.html) 将其称为 `pc`。

我们重新审视[之前](#sec-architecture-elements)的[概念计算机布局](#fig-von-neumann)，并重点关注 fig-program-counter 中的程序计数器。

![处理器与内存框图：数据通路包含程序计数器、寄存器和 ALU；一条标有“指令地址”的橙色箭头从 PC 指向内存中的程序区域，而“读取指令”返回控制单元。](https://notes.cs61c.org/content/rv-decision-making/images/program-counter.png)

*程序计数器保存当前指令的地址。*

左侧的处理器由控制单元和数据通路组成。内存位于右侧。在数据通路内部，有 32 个寄存器和 PC，PC 是处理器内部的寄存器，保存下一条要执行指令的**字节地址**。

控制单元[^control]按如下方式使用 PC：

1. 读取 PC，
1. 从内存中取一条指令，
1. 使用数据通路执行该指令，并且
1. 更新 PC，使其指向下一条指令。

> **注意**：指令为字长
> 每条 RV32I 指令都是一个字宽，因此相邻指令彼此相隔 4 字节。这一设计选择遵循 RISC-V 的简洁性，几乎将所有内容都保持为字宽（例如，寄存器宽度以及使用 `lw` 和 `sw` 的内存访问）。
>
> 默认情况下，PC 增加 4 字节，对应下一条顺序指令。

[^control]: We discuss the control unit later when we design our processor. For now, we introduce the program counter to explain the full set of assembly instructions.

#### 示例：算术指令

下面的动画通过一个简单示例演示了执行算术指令如何**同时**更新目标寄存器**和**程序计数器寄存器。

> 🎥 官方讲座视频（YouTube）：《逐步演示执行算术指令如何同时更新目标寄存器和程序计数器寄存器的示例动画，详见本节。访问 [原始 Google Slides](https://docs.google.com/presentation/d/1nt1Qum-w_TcAtcdsT9iVIBhmDbTvjEuiFnK4bv7NeRE/edit?usp=sharing)》<https://docs.google.com/presentation/d/e/2PACX-1vRzEG3hI-o7XL7oL1njxPvQq0jr7uR3pVlBTtBX6KM82YUC1wROduPqaLwCiS7iU_y9p0hbTTiooPYn/pubembed?start=false&loop=false>

在上面的示例中，处理器按如下方式执行一条指令：

1. 处理器读取 `pc`，其中当前保存着 `0x00000008`。
1. 处理器读取内存中地址为 `0x00000008` 的指令，该指令为 `slli x12 x10 0x10`。
1. 处理器通过读写寄存器来执行这条指令。如果 `x10` 保存着 `0x0000 34FF`，那么 `x12` 会被更新为 `0x34FF0000`。
1. 处理器更新 `pc`，使其保存 `0x00000008 + 4`，即 `0x0000000c`。

某些指令会要求以不同方式更新 PC。这些指令称为**分支**，并会导致一个全新的地址被加载到 PC 中。这是接下来两章的主题。

## 条件分支

### 学习成果

* 在 RISC-V 中编写条件语句。
* 对基于相等性比较的 if 条件使用 `bne` 指令。
* 区分条件分支指令和无条件跳转指令。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 08.3 - RISC-V lw, sw, Decisions I: Decision Making》<https://www.youtube.com/embed/OWxcAqFNkpo>

>
> 直到 8:50

在过去的几章中，我们学习了如何将 RISC-V 用作计算器。我们学习了用于访问内存的[算术](#sec-rv-arithmetic)和[按位](#sec-rv-bitwise)操作以及[数据传输指令](#sec-data-transfer)。
然而，为了支持现代编程语言，我们需要支持**决策**——也就是说，计算机应该能够根据其他指令的结果来_有条件地_执行某些指令。

### 回顾：控制流

在 C 和更高级语言中，我们用**控制流**语法来指定决策。回想一下，在 C 中，我们通常按顺序执行语句。控制流语法会创建“跳转”到其他代码行的结构：

* `if` 语句（以及 `if-else`、`if-else-elif` 等）
* `for` 和 `while` 循环
* 函数调用[^fn-call]

[^fn-call]: 稍后详述！

如果我们把处理器视为核心组件，我们就会将控制**转移**到后续语句以执行它们。控制流可以指定**有条件**或**无条件**转移到非顺序语句。考虑 fig-c-control-flow 中的 C 代码：

![带行号的 C 代码片段，包含 foo 和 main：从 if 出发的绿色和黑色箭头显示了通往 then 分支体或在否则情况下越过该分支体的条件路径，而蓝色箭头显示无条件调用 foo 并返回到调用之后的代码行。](https://notes.cs61c.org/content/rv-decision-making/images/c-control-flow.png)

*无条件与条件控制流转移示意图。*

条件语句 `if` 仅在 `n > 5` 时条件执行第 4 行；否则，它执行下一条语句，即第 6 行。相比之下，第 11 行对 `foo` 的调用无条件将控制转移到第 2 行 `foo` 中的第一条语句；然后，当 `foo` 在第 6 行返回时，控制无条件转移回第 12 行。

### 分支与跳转

RISC-V 通过改变代码中的执行顺序来实现控制流。具体来说，这类指令通过将[程序计数器](#sec-program-counter)更新为 _另一条_ 指令而不是默认的下一条指令来**转移控制**。RV32I 中这类指令有两类[^philosophy]：**无条件跳转**和**条件分支**。

[^philosophy]: If jumps are defined as unconditional, are there _conditional_ jumps? What about _unconditional_ branches? Both of these can probably be defined using the other, and you will see this overlap in terminology in lecture, in conversation, and in the literature. The [RISC-V ISA](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-6-control-transfer-instructions) is careful to refer to both "control transfer instructions" and, in almost all cases, associates the adjectives "unconditional" and "conditional" solely with "jump" and "branch," respectively.

**无条件跳转**。总是将 PC 设置为另一条指令。这里介绍主要的跳转指令：

```bash
j Label
```

执行时，这条指令将无条件**跳**转到标记为 `Label` 的指令。

**条件分支**。以两个寄存器值的比较为条件。如果满足条件，将 PC 设置为另一条指令。否则，条件不满足，因此将 PC 设置为下一条指令。分支指令的一般格式为 `bxx rs1 rs2 Label`，其中“`xx`”指定要进行的比较类型。

> **提示**：什么是标签？
> 标签是指向特定代码行（在 C 中）或汇编指令（在 RISC-V 中）的标识符。标签本身并不定义一行代码，但它们必须具有**唯一名称**。在汇编中，标签与特定的指令地址相关联。随后，汇编器使用它们将分支和跳转指令转换为对应的机器码。[^labels] 
> [^labels]: 稍后详述。

#### 分支示例

我们如何使用分支指令？让我们看看 tab-rv-beq-bne 中的 `beq` 和 `bne`：

| 指令 | `beq rs1 rs2 Label` | `bne rs1 rs2 Label` |
| :--: | :--- | :--- |
| 助记符 | 若**相**等则**分**支 | 若**不**相等则**分**支 |
| 比较条件 | 寄存器值相等：<br/>`R[rs1] == R[rs2]` | 寄存器值不相等：<br/>`R[rs1] != R[rs2]` |
| 条件满足 | `PC = <addr of Label>` |  `PC = <addr of Label>` |
| 条件不满足 | `PC = PC + 4` | `PC = PC + 4` |

> **提示**
> 对于可读、高效的 RISC-V 程序，你可能需要**对分支条件取反**。

考虑下面两个示例，它们假设以下 C 整型变量到寄存器的映射：

```bash
x    y    z    i    j
x10  x11  x12  x13  x14
```

> **提示**：示例 1
>

```c
if (i == j) {
  x = y + z;
} else {
  x = y - z;
}
// …
```

>
> 下面给出了这段代码到 RISC-V 汇编的两种合理翻译，它们使用了两个指令标签 `If` 和 `End`。
>

```bash
# Choice A
       beq x13 x14 If
       sub x10 x11 x12
       j End
If:    add x10 x11 x12
End:   # …
```

>
> 选择 A 使用 `beq`。如果 `i` 和 `j` 相等，就跳转到 `If` 标签以执行条件 `add` 指令。否则，处理器会自然进入“else”条件，即 `sub` 指令，随后用 `j End` 无条件跳转，以跳过带 `If` 标签的指令。
>

```bash
# Choice B
       bne x13 x14 Else
       add x10 x11 x12
       j End
Else:  sub x10 x11 x12
End:   # …
```

>
> 选择 B 使用 `bne` 来 _反转_ C 代码第 1 行中的不等条件。如果 `i` 和 `j` 不相等，就 _跳过_ 条件 `add` 指令，并转到 `Else` 标签以执行 `sub` 指令。如果分支 _不_ 被采用（`i` 和 `j` 相等），那么处理器会自然进入下一条指令——`add`，这正是我们想要的——并用 `j End` 无条件跳转，以跳过带 `Else` 标签的指令。

> **提示**：示例 2
>

```c
if (i == j)	{
	x = y + z;
}
// …
```

>

```bash
# Choice A
       beq x13 x14 If
       j End
If:    add x10 x11 x12
End:   # …
```

>

```bash
# Choice B
       bne x13 x14 End
       add x10 x11 x12
End:   # …
```

>
> 同样，两种选择都有效。选择 B 使用了 `bne`，并且更贴近原始 C 结构。选择 B 产生的指令也更少，从长远来看性能会更好。

### 分支指令总结

tab-rv-branch 列出了来自 [RISC-V green card Control table](#tab-rv32i-control) 的条件分支指令：

| 指令 | 名称/描述 |
|:--- |:---|
| `beq rs1 rs2 Label` | 相等时分支 |
| `bne rs1 rs2 Label` | 不相等时分支 |
| `blt rs1 rs2 Label` | 小于时分支（有符号）（rs1 < rs2） |
| `bge rs1 rs2 Label` | 大于或等于时分支（有符号）（rs1 >= rs2） |
| `bltu rs1 rs2 Label` | 小于时分支（无符号） |
| `bgeu rs1 rs2 Label` | 大于或等于时分支（无符号） |

这个集合[^mnemonic]足以描述 C 比较运算符：`==`、`!=`、`>`、`<`、`>=`、`<=`，适用于有符号和无符号整数。摘自 [RV32I Specification](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-6-2-conditional-branches)：

[^mnemonic]: Here is Professor Bora Nikolic's tip for remembering which branch instructions are supported: "There exists a BLT sandwich (Bacon, Lettuce, Tomato), but I have never seen a BGT sandwich."

> 注意，BGT、BGTU、BLE 和 BLEU 可以分别通过反转操作数来合成 BLT、BLTU、BGE 和 BGEU。

换句话说，`bgt`、`bgtu`、`ble`、`bleu` 是伪指令！我们把它们的翻译作为练习留给你 :-)

我们还在 tab-rv-jump 中讨论了一条跳转**伪**指令。我们将在[未来的章节](#sec-jumps)中更详细地解释这条伪指令。

| 指令 | 名称/描述 |
|:--- |:---|
| `j Label` | 无条件跳转 |

<!--

| Instruction | Name/Description |
|:--- |:---|
| <pre># Choice B<br/>bne x13 x14 End<br/>add x10 x11 x12<br/>End:   # …</pre> | asdf | -->

## 循环

### 学习目标

* 将 C 循环翻译为 RISC-V 汇编指令。
* 查看汇编中的一个 `for` 循环。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 08.3 - RISC-V lw, sw, Decisions I: Decision Making》<https://www.youtube.com/embed/OWxcAqFNkpo>

>
>

> **提示**：学会一个循环，就学会所有循环
>
>
> C 中有几种类型的循环：`while`、`for`、`do-while`。
>
> 你可能还记得在 CS 61A 之类的先修课程中学过，每种循环结构都可以改写成其他循环之一（可以试着用 for 循环和 while 循环来改写）。一旦我们学会如何用一种循环编写条件分支，就可以把同样的分支方法应用到所有循环上。
>

>
> 下面我们将详细讲解 `for` 循环的实现，其他循环则留给你以后参考。
>
> ## C 代码
>
> 下面的 C 循环将数组 `arr` 中的 20 个整数相加，并将结果存入 `sum`。
>

```c

>
> int arr[20];
> ... // fill arr with data
> int sum = 0;
> for (int i=0; i<20; i++) {
>     sum += arr[i];
> }
> // ...

```

>
> 在汇编中实现循环类似于用 `goto` [语法](#sec-goto-warning) 编写循环。点击显示如何用 `goto` 和 [标签](#sec-labels) 重写上面的循环。
>

> **注**：点击显示 `goto` 循环
>

```c

>       int arr[20];
>       …
>       int sum = 0;
>       int i = 0;
> Loop: if(i >= 20) goto End
>       sum += arr[i];
>       i++;
>       goto Loop
> End:  // …

```

>

> **注意**：`goto` 不是好的 C 编程实践
> 不要在实际 C 代码中写 `goto`！原因我们在本页的 [附录](#sec-appendix-goto) 中讨论。

>

>
>
> ## RISC-V 翻译
>
> 以下是 [原始 C 代码](#code-c-for-loop) 的完整汇编翻译。
>

```bash
    add   x9  x8  x0
    add  x10  x0  x0
    add  x11  x0  x0
    addi x13  x0  20
Loop:
    bge  x11 x13 End
    lw   x12  0(x9)
    add  x10 x10 x12
    addi  x9  x9   4
    addi x11 x11   1
    j Loop
End:
    ...
```

>
> ### 寄存器分配
>

> **提示**：快速检查
>
> 在跟踪代码时，尝试理解所用寄存器编号如何映射到[原始 C 代码](#code-c-for-loop)中的局部变量。
>
> 阅读[上面的汇编](#code-for-loop-rv)，将左侧的寄存器与右侧的 C 表达式之一匹配。
>
> | 寄存器 | C 表达式 |
> | :--: | :-- |
> | **1.**   `x8` | **A.** `sum` |
> | **2.**  `x11` | **B.** `i` |
> | **3.**   `x9` | **C.** `20` |
> | **4.**  `x12` | **D.** `arr[0]` |
> | **5.**  `x10` | **E.** `&arr[0]` |
> | **6.**  `x13` | **F.** `arr[i]` |
> | | **G.** `&arr[i]` |
>
> **提示**：寄存器 `x8` 保存 `arr` 的地址。
>

>

> **注**：显示答案
>
> 在查看答案时，请参考[上面的汇编](#code-for-loop-rv)。
>
> 1. 寄存器 `x8` 保存 `&arr[0]`，即 `arr` 第一个元素的地址（等价地，是 `arr` 的地址）。
> 1. 寄存器 `x11` 保存 `i`，即循环变量。提示来自紧挨着 `Loop` 之前的 `add x11 x0 x0` 指令，以及跳回 `Loop` 开头之前的 `addi x11 x11 1` 指令。
> 1. 寄存器 `x9` 保存 `&arr[i]`，即 `arr` 当前元素的地址。提示来自第一条指令 `add x9 x8 x0`，以及跳回 `Loop` 开头之前的 **整数指针运算** 指令 `add x9 x9 4`。
> 1. 寄存器 `x12` 保存 `arr[i]`，即 `arr` 的当前元素（是值，不是地址）。提示来自它用 `lw x12 0(x9)` 进行的“初始化”[^wording]，以及它在循环内的使用 `add x10 x10 x12`。
> 1. 寄存器 `x10` 保存 `sum`，即 `sum` 的当前值。提示是 `Loop` 中唯一的那条 `add x10 x10 x12` 指令。
> 1. 寄存器 `x13` 的值为立即数 `20`，它是在 `addi x13 x0 20` 中设置的。该值用于 `bge` 分支指令，而该指令必须比较 **寄存器**。
>
> [^wording]: 注意，物理寄存器始终存在，因此寄存器不能被初始化。在 `lw` 指令之前，`x12` 中只是其他一些数据；在 `lw` 指令之后，`x12` 保存该指令序列所需的位。

>
>
> ### 逐行分析
>
> 再次给出汇编，现在带有注释。悬停可参考[原始 C 代码](#code-c-for-loop)。
>

```bash
    add   x9  x8  x0 # &arr[0]
    add  x10  x0  x0 # sum = 0
    add  x11  x0  x0 # i=0
    addi x13  x0  20
Loop:
    bge  x11 x13 End # if i >= 20, then branch
    lw   x12  0(x9)
    add  x10 x10 x12 # sum += arr[i]
    addi  x9  x9   4 # &arr[i+1]
    addi x11 x11   1 # i++
    j Loop
End:
    ...
```

>
> **第 1 行**。`add x9 x8 x0`。将第一个（第零个）元素放入寄存器 `x9`。
>
> **第 2 行**。`add x10 x0 x0`。将 `sum` 在寄存器 `x10` 中初始化为零[^wording-2]。
>
> [^wording-2]: 寄存器 `x10` 并不是被初始化；它是用于存储位的物理存储位置。我们用“初始化”来指代 C 变量。这里，寄存器 `x10` 用于保存 `sum` 变量的值；`sum` 变量被初始化为零。
>
> **第 3 行**：`add x11 x0 x0`。在寄存器 `x11` 中将循环变量 `i` 初始化为零。
>
> **第 4 行**：`addi x13 x0 20`（`li x13 20`）。将值 `20` 放入寄存器 `x13`，以供分支指令使用。
>
> **第 5-6 行**：`bge x11 x13 End`。如果当前循环变量大于或等于 20，则分支到第 13 行的 End 指令。
>
> * 如果 `R[x11] >= R[x13]` 为真，则 `bge` 退出循环。
> * 否则，如果为假，则 `i < 20`，因此继续循环。
> * 注意，标签 `Loop` 和 `End` 不是指令；它们绑定到指令地址（即 `Loop` 是 `bge` 指令的地址）。
>
> **第 7 行**：`lw   x12  0(x9)`。获取 `arr[i]` 的值并将其放入寄存器 `x12`。
>
> **第 8 行**：`add  x10 x10 x12`。将 `arr[i]` 加到寄存器 `x10` 中的当前和上；将结果写回寄存器 `x10`。
>
> **第 9 行**：`addi  x9  x9   4`。获取下一个元素的地址 `&arr[i+1]`。通过加 4 来更新寄存器 `x9` 中的字节地址（`sizeof(int)` 为 4）。
>
> **第 10 行**：`addi x11 x11 1`。将 `i` 加一。这是分支指令比较所需要的。
>
> **第 11 行**：`j Loop` 跳转到分支指令。
>
> **第 12 行**：如果执行到这条指令，说明我们已经退出循环。
>
> ### 运行演示
>
> 你可以在像 Venus 这样的 RISC-V 模拟器中运行下面的演示。
>

> **注**：`arr20.s`
>

```bash
.data
output: .word   1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20

.text
    # `output` is a pointer to an int array
    # set x8 to `output`
    la    x8 output

    add   x9  x8  x0
    add  x10  x0  x0
    add  x11  x0  x0
    addi x13  x0  20
Loop:
    bge  x11 x13 End
    lw   x12  0(x9)
    add  x10 x10 x12
    addi  x9  x9   4
    addi x11 x11   1
    j Loop
End:
    mv a0 x10
    jal print_int

    # passing 10 to ecall will terminate the program
    li a0 10
    ecall

# prints out one integer
# input values: a0: the integer to print
# does not return anything
print_int:
    # to print an integer, we need to make an ecall with a0 set to 1
    # the thing that will be printed is stored in register a1
    # this line copies the integer to be printed into a1
    mv a1 a0
    # set register a0 to 1 so that the ecall will print
    li a0 1
    # print the integer
    ecall
    # return to the calling function
    jr ra
```

>

>
> ## 控制结构归约
>
> 我们描述将常见循环归约为更可直接翻译成汇编的结构的“go-to”（嘿嘿）方法。
>
> ### `if` 条件语句
>
> 考虑下面的 C 代码。该代码归约利用 [示例 1](#sec-branch-ex1) 和 [示例 2](#sec-branch-ex2) 中所用的思路，通过 `goto` 语句翻转条件。


```c
if(cond) {
    line1;
    line2;
}
line3;
```

>

> **注**：显示归约


```c
if(!cond) goto AfterIf;
line1;
line2;

AfterIf:
    line3;
```

>
>
> ### `while` 循环


```c
while(cond) {
    line1;
    line2;
} 
line3;
```

>

> **注**：显示归约
>

```c
Loop:
    if(!cond) goto AfterLoop;
    line1;
    line2;
    goto Loop;

AfterLoop:
    line3;
```

>
> ### 带 `break` 的 `while` 循环
>
> 在下面的代码中，`break` 归约为一条 `goto` 语句：
>

```c
while(true) {
    line;
    break;
}
line;
```

>

> **注**：显示翻译
>

```c
while(true) {
    line;
    goto AfterWhile;
}
AfterWhile:
    line;
```

>

>
> ### `for` 循环
>

```c
for(startline;cond;incline) {
    line1;
    line2;
} 
line3;
```

>
> 我们建议先将 `for` 循环转换为等价的 `while` 循环：
>

```c
startline;
while(cond) {
    line1;
    line2;
    incline;
} 
line3;
```

>
> 最后，用 `goto` 进行归约。
>

> **注**：显示归约
>

```c
startline;

Loop:
    if(!cond) goto AfterLoop
    line1;
    line2;
    incline;
    goto Loop

AfterLoop:
    line3;
```

>
> ### `do-while` 循环
>
> C 代码：
>

```c
do {
    line1;
    line2;
} while(cond)
line3;
```

>

> **注**：显示归约
>

```c
Loop:
    line1;
    line2;
    if(cond) goto Loop;
 
line3;
```

>
>
> ## 附录：`goto`
>
> 在 C 中，`goto Label;` 语句会把下一条要执行的行设置为带有 `Label` 的、标号为(#sec-labels) 的那一行。这个带标号的行可以位于程序中的任何其他位置。
>
>

> **注意**：`goto` 不是良好的 C 编程实践
> 不要在实际的 C 代码中写 `goto`！
>
> 使用 [goto](https://en.wikipedia.org/wiki/Goto) 在早期编程语言中曾很流行，可能是因为它反映了汇编语言执行指令的方式。如今，现代 C 和更高级的语言提倡通过 `if-else`、`for` 和 `while` 循环等使用结构化控制流语句。

>
> fig-goto-xkcd 给出了一个幽默（尽管是虚构的）理由，说明为什么我们不应在 C 编程中使用 `goto`。
>

![四格 xkcd 漫画：一名程序员选择 goto main_sub3 而不是重构，编译后，一只迅猛龙发动攻击；这个笑话警告不要粗心使用 goto。](https://notes.cs61c.org/content/rv-decision-making/images/goto-xkcd.png)

*使用 `goto` 可能导致迅猛龙攻击。（[xkcd](https://xkcd.com/292/)，[explainxkcd](https://www.explainxkcd.com/wiki/index.php/292:_goto)）*

>
> 尽管如此，我们还是在 C 中分享几个 `goto` 示例，供那些希望更多练习编写更易于直接汇编翻译的代码的人参考。我们鼓励你对这些示例持保留态度。
>
> ### `malloc` 示例
>
> 考虑下面的代码。我们希望重写这段代码，以防任何 `malloc` 调用失败并返回 `NULL`。
>

```c
int* a = malloc(sizeof(int)*1000);
int* b = malloc(sizeof(int)*1000000);
int* c = malloc(sizeof(int)*1000000000);
FILE* d = fopen(filename);
```

>
> 下面的代码是一种尝试，不过它未能释放先前的 `malloc` 块。
>

```c
int* a = malloc(sizeof(int)*1000);
if(a == NULL) allocation_failed();
int* b = malloc(sizeof(int)*1000000);
if(b == NULL) allocation_failed();
int* c = malloc(sizeof(int)*1000000000);
if(c == NULL) allocation_failed();
FILE* d = fopen(filename);
if(d == NULL) allocation_failed();
```

>
> 最终代码使用 `goto` 在发生任何单次失败时释放先前分配的块。
>

```c
int* a = malloc(sizeof(int)*1000);
if(a == NULL) goto ErrorA;
int* b = malloc(sizeof(int)*1000000);
if(b == NULL) goto ErrorB;
int* c = malloc(sizeof(int)*1000000000);
if(c == NULL) goto ErrorC;
FILE* d = fopen(filename);
if(d == NULL) {
           free(c);
ErrorC:    free(b);
ErrorB:    free(a);
ErrorA:    allocation_failed();
}
```

>

## 总结

### 总之$\dots$

供参考，下面的表格展示了条件分支指令，这些指令也可以在 [61C 参考卡片](https://cs61c.org/sp26/pdfs/resources/reference-card.pdf) 中找到。

以下是表格中将使用的缩写：

* `rs1`：参数寄存器 1
* `rs2`：参数寄存器 2
* `rd`：目标寄存器
* `imm`：立即数值（整数字面量常量）
* `R[register]`：寄存器中包含的值
* `inst`：表中的一条指令

![RV32I 分支指令参考表的重印，包含 B 型操作码、funct3 比较以及来自分支章节的 PC 相对分支语义。](https://notes.cs61c.org/content/rv-decision-making/#tab-rv-branch)

*分支指令（转载自[本节](#sec-branches)的 tab-rv-branch）。*

### 教材阅读

P&H 2.6、2.7、3.2

### 补充参考资料

请参阅我们的[RISC-V 绿卡页面](#sec-green-card)上的 RISC-V 手册链接。