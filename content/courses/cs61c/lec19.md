> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 数据多路选择器

### 学习成果

* 画出 n 位宽、k 选 1 的 mux 电路。
* 解释 mux 如何使用其控制信号从一组数据输入中选择输出。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第17.1讲 - 组合逻辑块：数据多路选择器》<https://www.youtube.com/embed/iaJVhHQN0ys>

>

上次我们学习了如何表示和设计**组合逻辑块**。在本节中，我们将研究几个特殊的逻辑块：数据多路选择器、加法器/减法器电路，以及算术/逻辑单元。

### 多路选择器

数据**多路选择器**，通常称为 **mux** 或**选择器**，是一种从一组输入值中选择其输出值的电路。下面是两个 mux 电路。

![1 位 2 选 1 多路选择器符号，数据输入为 a 和 b，选择输入为 s，输出为 y。](https://notes.cs61c.org/content/sds-blocks/images/mux-2.png)

*一个 1 位宽的 2 选 1 MUX。*

![n 位 2 选 1 多路选择器符号，n 位输入为 A 和 B，1 位选择输入为 s，n 位输出为 Y。](https://notes.cs61c.org/content/sds-blocks/images/mux-n.png)

*一个 n 位宽的 2 选 1 MUX。*

这两个 MUX 都有两个**数据**输入和一个输出。此外，每个 MUX 都有一个特殊的**控制信号**，标记为 s，表示**选择**。s 信号也是输入，但它用于控制将两个输入值中的哪一个导向输出。

fig-mux-2 展示了一个 **1 位宽**、**2 选 1** 的 MUX 电路：

* 2 选 1，因为它接收两个数据输入 `a` 和 `b`，并输出其中一个。
* 它是 1 位宽的，因为所有数据信号（`a` 和 `b`）的宽度都是 1 位。
* 然而请注意，`s` 信号是单比特宽的。这是因为它必须在 2 个输入之间进行选择。

fig-mux-n 展示了一个 **n 位宽**、**2 选 1** 的 MUX 电路：

* 之所以是 2 选 1，是因为它接收两个数据输入 `A` 和 `B`，并输出其中之一。
* 它的位宽为 n 位，因为所有数据信号（`A` 和 `B`）的宽度都是 n 位。
* `s` 信号仍然是 1 位宽，因为它必须在 2 个输入之间进行选择。

例如，[1 位宽的 2 选 1 多路选择器](#fig-mux-2) 的功能可以用两条规则来描述：

$$
\texttt{y} = 
\begin{cases}
\texttt{a} & \text{when } \texttt{s} = 0 \\
\texttt{b} & \text{when } \texttt{s} = 1 \\
\end{cases}
$$

为了提醒我们哪个 s 值对应哪个输入，在多路选择器符号内部，我们通常用相应的 s 值标记每个输入。

> **提示**：使用多路选择器来选择数据！
> 每当电路必须从多个来源中选择数据时，就会使用多路选择器。
>
> 一个 n 位宽的 N 选 1 MUX 具有 N 个数据输入、1 个控制输入和 1 个输出。控制输入 S 在其他 N 个输入之间进行选择。
>

> **提示**：快速检查：填空
>
> > 一个 32 位宽的 4 选 1 MUX 在 `__(1)__` 个输入信号之间进行选择，每个输入信号的宽度为 `__(2)__` 位。这个 mux 电路有 `__(3)__` 个选择器位。
>

> **注**：显示答案
>

![32 位 4 选 1 多路选择器模块，具有四个 32 位数据输入 A、B、C、D，一个 2 位选择信号 S，以及单个 n 位输出 Y。](https://notes.cs61c.org/content/sds-blocks/images/mux-4.png)

*32 位 4 选 1 多路选择器电路。*

>
> 1. 4 个输入信号
> 2. 32 位宽
> 3. 2 个选择位
>

多路选择器在微处理器（例如实现 RISC-V 的微处理器）的设计中很常用。

### MUX：实现

在大多数应用中，你可以直接使用现成的多路选择器；不需要从头构建自己的多路选择器。尽管如此，最好记住：与所有组合逻辑块一样，多路选择器的功能可以用真值表描述，并由此实现为逻辑门电路。

#### 1 位宽、2 选 1 多路选择器

我们如何实现上面讨论的 fig-mux-2 中的多路选择器？

该电路可以用布尔代数表示：

$$ y = \overline{s} a + s b $$

展开下方的下拉项，以显示门电路并推导上述表达式。

> **注**：显示逻辑门图
>
> fig-mux-2-circuit 展示了 1 位宽、2 选 1 多路选择器的逻辑门图，其输入为 `a` 和 `b`，输出为 `c`。下方，$c = \overline{s} a + s b$。

![门级 1 位 2 选 1 多路选择器，实现 c 等于（非 s 与 a）或（s 与 b）。](https://notes.cs61c.org/content/sds-blocks/images/mux-2-circuit.png)

*1 位宽、2 选 1 多路选择器的门级图。*

> **注**：显示真值表
>
>
> | s | ab | y |
> | :--: | :--: | :--: |
> | 0 | 00 | 0 |
> | 0 | 01 | 0 |
> | 0 | 10 | 1 |
> | 0 | 11 | 1 |
> | 1 | 00 | 0 |
> | 1 | 01 | 1 |
> | 1 | 10 | 0 |
> | 1 | 11 | 1 |
>
>

> **注**：显示布尔代数解释
>
> 为了得到逻辑方程以及相关的门级电路图，我们可以应用[上一章](#sec-boolean-algebra)中学习过的技术。我们写出乘积之和规范形式，并通过代数运算进行化简：
>
$$
\begin{aligned}
     c 
     &= \overline{s} a \overline{b} + \overline{s} a b + s \overline{a} b + sab && \text{Sum of Products} \\
     &= \overline{s} (a \overline{b} + ab) + s (\overline{a} b + ab) && \text{Distributive Property} \\
     &= \overline{s} (a (\overline{b} + b)) + s ((\overline{a} + a) b) && \text{Distributive Property} \\
     &= \overline{s} (a \cdot 1) + s (1 \cdot b) && \text{Inverse (OR)} \\
     &= \overline{s} a + sb && \text{Identity (AND)} \\
\end{aligned}
$$
>
> 直观上，这个结果是合理的；当控制输入 `s` 为 `0` 时，表达式右侧的表达式化简为 `a`；当它为 `1` 时，表达式化简为 `b`。

#### 1 位宽 4 选 1 多路选择器

我们常常需要扩展多路选择器的数据输入数量。例如，考虑 fig-mux-4-bits 中的 4 选 1 多路选择器：

![1 位宽 4 选 1 多路选择器符号，输入为 a 到 d，选择位为 s1 s0，输出为 1 位 e。](https://notes.cs61c.org/content/sds-blocks/images/mux-4-bits.png)

*一个 1 位宽的 4 选 1 MUX。*

fig-mux-4-block 展示了如何通过将较小的 MUX 连接起来构成这个更大的 MUX。

![由三个 2 选 1 MUX 构成的 4 选 1 MUX。最初，两个 2 选 1 MUX 由选择位 s0 选择，其输出送入第三个 2 选 1 MUX，该 MUX 使用选择位 s1 得到最终结果输出 e。](https://notes.cs61c.org/content/sds-blocks/images/mux-4-block.png)

*4 选 1 多路选择器（MUX）电路图。*

这种电路设计利用了多路选择的分层特性。第一层 MUX 使用 $s_0$ 输入将四个输入缩减为两个，然后第二层使用 $s_1$ 来选择最终输出。

> **注**：展示布尔代数方法
>
$$
\texttt{e} = 
\begin{cases}
\texttt{a} & \text{when } \texttt{S} = 00 \\
\texttt{b} & \text{when } \texttt{S} = 01 \\
\texttt{c} & \text{when } \texttt{S} = 10 \\
\texttt{d} & \text{when } \texttt{S} = 11 \\
\end{cases}
$$
>
> 另一种方法可以从枚举真值表开始——在这种情况下，该函数有 4 个单比特数据输入和一个 2 位宽的控制输入，总共 6 个单比特输入。真值表将有 $2^6 = 64$ 行。当然，这是一种可行的方法。如果这样做，最终会得到以下逻辑方程：
>
> $$e = \overline{s_1 s_0} a
>      + \overline{s_1} s_0 b
>      + s_1 \overline{s_0} c
>      + s_1 s_0 d$$

## 加法器/减法器

### 学习目标

* 将 n 位加法器实现为 1 位加法器的级联。
* 回忆 XOR 是条件反相器，可与 SUB 一起使用，将加法器模块扩展为加法器/减法器模块。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 17.3 讲 - 组合逻辑模块：加法器/减法器》<https://www.youtube.com/embed/NkgFywLV65U>

>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 17.4 讲 - 组合逻辑模块：减法器设计》<https://www.youtube.com/embed/QFPvVUKTCFk>

>

fig-add-sub-block 展示了我们[基本 ALU](#sec-alu)中使用的加法/减法模块：

![带有 32 位输入 A 和 B、控制信号 SUB、32 位输出 Y 以及溢出标志的加法器-减法器模块。](https://notes.cs61c.org/content/sds-blocks/images/adder-sub-block.png)

*加法器/减法器模块。*

这个单一电路能够执行加法和减法：

* 两个 32 位宽的数据输入 `A` 和 `B`
* 一个 1 位宽的控制输入 `SUB`。
* 一个 32 位宽的数据输出 `Y`
* 一个 1 位宽的输出 `overflow`。

当 SUB=1 时，该电路执行减法 `A - B`。当 SUB=0 时，该电路执行加法 `A + B`。

标记为 **overflow** 的“特殊”输出用于指示[整数溢出](#sec-integer-overflow)。在执行加法或减法时，如果结果太大而无法放入 32 位，则该输出将为 1。我们[稍后](#sec-adder-overflow)会回到这一事实。

为了设计我们的加法器/减法器电路，我们将首先研究加法器电路的设计，然后再扩展它，使其也能执行减法。

### 级联的直观理解

一种用于得到加法器详细门级电路的稻草人[^strawman]方法是遵循我们在上一章[^cl-practice]学到的过程。不幸的是，该技术只对非常窄的加法器（例如，1 位或 2 位宽）有效，因为对于更宽的加法器，真值表的大小太大。

因此，我们转向**模块化设计**：找到一种将设计拆分成更小、更易管理的部分的方法。我们将分别设计这些较小的
部分，然后将它们连接在一起，构成整个宽加法器。

[^strawman]: 维基百科：[稻草人](https://en.wikipedia.org/wiki/Straw_man)
[^cl-practice]: 如[上一章](#sec-cl-practice)所讨论的：从真值表开始，写出规范布尔方程，然后化简。

> **注意**：级联 1 位加法器
> 与其为真值表计算规范形式，不如将 n 位加法器分解为 1 位加法器的**级联**。
>
> **竖式加法**为我们如何将加法器拆分成多个部分提供了很好的指导。

考虑将两个 4 位数 `A`= a<sub>3</sub>a<sub>2</sub>a<sub>1</sub>a<sub>0</sub> 和 `B`= b<sub>3</sub>b<sub>2</sub>b<sub>1</sub>b<sub>0</sub> 相加：

$$
\begin{array}{c c c c c}
    & \texttt{c}_{\texttt{3}} & \texttt{c}_{\texttt{2}} & \texttt{c}_{\texttt{1}} & \\
    & \texttt{a}_{\texttt{3}} & \texttt{a}_{\texttt{2}} & \texttt{a}_{\texttt{1}} & \texttt{a}_{\texttt{0}} \\
    + & \texttt{b}_{\texttt{3}} & \texttt{b}_{\texttt{2}} & \texttt{b}_{\texttt{1}} & \texttt{b}_{\texttt{0}} \\
    \hline
    & \texttt{y}_{\texttt{3}} & \texttt{y}_{\texttt{2}} & \texttt{y}_{\texttt{1}} & \texttt{y}_{\texttt{0}}
\end{array}
$$

示例，其中 `A` 为 `1011`，`B` 为 `0001`：

$$
\begin{array}{c c c c c}
    & \texttt{0} & \texttt{1} & \texttt{1} & \\
    & \texttt{1} & \texttt{0} & \texttt{1} & \texttt{1} \\
    + & \texttt{0} & \texttt{0} & \texttt{0} & \texttt{1} \\
    \hline
    & \texttt{1} & \texttt{1} & \texttt{0} & \texttt{0}
\end{array}
$$

> **注**：解释
>
> 当我们手工相加时：
>
> * 首先将 A 和 B 的两个最低有效位分别相加，即 a<sub>0</sub> 和 b<sub>0</sub>（称其为第零位）。由该加法，我们生成一个**结果位** y<sub>0</sub>，并可能生成一个**进位输出**位 c<sub>1</sub>。
> * 然后我们移到下一个更高有效位列（第一位），将来自前一级的**进位输入**位 c<sub>1</sub> 与 `A` 和 `B` 的下两个位分别相加，即 a<sub>1</sub> 和 b<sub>1</sub>。
> * 然后我们继续该过程，每次向左移动一列，直到完成所有 n 列。在等式 eq-add-4 中，n 为 4。

### 1 位加法器

在 i<sup>th</sup> 位置进行的加法产生两个输出：

* **结果位**，即 y<sub>i</sub>
* **进位位**（例如 c<sub>i+1</sub>，它会馈入 (i+1)<sup>th</sup> 位置处的加法。我们根据进位位作为输入所进入的级来命名它。

#### 第零个位置

我们通过考虑第零个位置（最低有效级）的加法器，来建立实现 1 位加法器的直觉。它计算最低有效结果位 $\texttt{y}_{\texttt{0}}$，以及最低有效级的**进位输出**位 $\texttt{c}_{\texttt{1}}$。

![1 位加法器模块，展示 a0 与 b0 之间的一次按位加法，产生输出 y0 和进位位 c1，后者将包含在下一次单个位加法中。左侧描绘了完整写出的 4 位 a 与 4 位 b 之间的 4 位加法，结果为 4 位 y。在 a0 与 b0 之间的第一次单个位加法中没有进位输入位。](https://notes.cs61c.org/content/sds-blocks/images/adder-1-zero.png)

*第零个位置中的 1 位加法器，_没有_进位输入位。*

通过观察 tab-adder-1-zero 中的真值表，我们可以直接写出该级的逻辑方程[^xor-and]。

[^xor-and]: `^`：XOR，`&`：AND

| $\texttt{a}_{\texttt{0}}$ | $\texttt{b}_{\texttt{0}}$ | $\texttt{y}_{\texttt{0}}$ | $\texttt{c}_{\texttt{1}}$ |
| :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |

$$
\begin{aligned}
\\ \\ \\
    \texttt{s}_{\texttt{0}} &= \texttt{a}_{\texttt{0}} \texttt{ \^ \ } \texttt{b}_{\texttt{0}} \\
    \texttt{c}_{\texttt{1}} &= \texttt{a}_{\texttt{0}} \texttt{ \& } \texttt{b}_{\texttt{0}}
\end{aligned}
$$

#### 第一个位置

接下来，考虑下一个更高有效位阶段（以及所有后续阶段）的逻辑：

![位 a1 与 b1 之间的单比特加法，带有来自前一次加法的进位位 c1，并产生和位 y1 以及第二个进位输出位 c2。](https://notes.cs61c.org/content/sds-blocks/images/adder-1-one.png)

*第一个位置中的 1 位加法器，_带有_进位输入位。*

尽管真值表更大，逻辑方程仍然很容易写出——至少，如果我们还记得前面几节所学的内容。

| $\texttt{a}_{\texttt{1}}$ | $\texttt{b}_{\texttt{1}}$ | $\texttt{c}_{\texttt{1}}$ | $\texttt{y}_{\texttt{1}}$ | $\texttt{c}_{\texttt{2}}$ |
| :---: | :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 | 0 |
| 0 | 1 | 0 | 1 | 0 |
| 0 | 1 | 1 | 0 | 1 |
| 1 | 0 | 0 | 1 | 0 |
| 1 | 0 | 1 | 0 | 1 |
| 1 | 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 1 | 1 |

$$
\begin{aligned}
\\ \\ \\ \\ \\ 
\begin{aligned}
    \texttt{y}_{\texttt{1}} &= \texttt{XOR}(\texttt{a}_{\texttt{1}}, \texttt{b}_{\texttt{1}}, \texttt{c}_{\texttt{1}}) \\
    \texttt{c}_{\texttt{2}} &= \texttt{MAJ}(\texttt{a}_{\texttt{1}}, \texttt{b}_{\texttt{1}}, \texttt{c}_{\texttt{1}}) \\
    &= \texttt{a}_{\texttt{1}}\texttt{b}_{\texttt{1}} + \texttt{a}_{\texttt{1}}\texttt{c}_{\texttt{1}} + \texttt{b}_{\texttt{1}}\texttt{c}_{\texttt{1}}
\end{aligned}
\end{aligned}
$$

> **提示**：为什么真值表有 8 行？
>
> 现在真值表有
> 8 行，因为这个阶段有三个输入：
>
> * 来自 A 和 B 各自的 1 位，以及
> * 当前阶段的**进位输入**位，它同时也是上一阶段的进位输出。

> **提示**：为什么结果位用 XOR，而进位位用 MAJ（多数）？
>
> 仔细检查真值表，你会注意到：
>
> * **结果位** $\texttt{y}_{\texttt{1}}$：和输出是**三个输入的 XOR**。回想一下，[N 位 XOR](#sec-n-xor) 在输入中 1 的个数为奇数时为 1。
> * **进位输出位** $\texttt{c}_{\texttt{2}}$：进位输出函数是**多数函数**。回想一下，[三输入多数电路](#sec-majority-circuit) 在其输入中 1 的个数大于 0 的个数时为 1。

#### 一般情况

最后让我们考虑第 i<sup>th</sup> 位的逻辑，其中 $i = 0, ..., n-1$ 用于 $n$ 位宽加法。我们将把加法运算的一个阶段（或一列）的操作封装成一个小块，如图 fig-adder-1-i 所示：

![第 i 个全加器块的通用图示，输入为 ai、bi 和进位位 ci，输出为 yi 和 c_i+1。这展示了 n 位乘 n 位求和中的一个中间单比特加法步骤。](https://notes.cs61c.org/content/sds-blocks/images/adder-1-i.png)

*第 i<sup>th</sup> 个位置上的 1 位加法器，_带_进位输入位。*

你可以把这个模块看作一个 **1 位加法器**。它的正式名称是全加器单元，但大多数人会把它与 n 位加法器混淆，而它显然不是。

1 位加法器内部的门级电路图见 fig-adder-1-i-circuit。逻辑方程可以通过我们之前的讨论进行模式匹配得到，即 Equation eq-adder-1-i。

![使用 XOR 计算求和位、并使用由 3 个 AND 门和一个 OR 门组成的组合逻辑计算进位输出位的门级全加器实现。](https://notes.cs61c.org/content/sds-blocks/images/adder-1-i-circuit.png)

*1 位加法器电路。*

$$

\begin{aligned}
\\ \\ \\
\begin{aligned}
    \texttt{y}_{\texttt{i}} &= \texttt{XOR}(\texttt{a}_{\texttt{i}}, \texttt{b}_{\texttt{i}}, \texttt{c}_{\texttt{i}}) \\
    \texttt{c}_{\texttt{i+1}} &= \texttt{MAJ}(\texttt{a}_{\texttt{i}}, \texttt{b}_{\texttt{i}}, \texttt{c}_{\texttt{i}}) \\
    &= \texttt{a}_{\texttt{i}}\texttt{b}_{\texttt{i}} + \texttt{a}_{\texttt{i}}\texttt{c}_{\texttt{i}} + \texttt{b}_{\texttt{i}}\texttt{c}_{\texttt{i}}
\end{aligned}
\\ \\ \\
\end{aligned}
$$

> **注意**：第零个位置怎么办？
> 我们不会费心为加法器的第一列创建特殊模块，因为它能做的任何事情，1 位加法器模块也都能做。我们只需要弄清楚把进位输入（即 $\texttt{c}_{\texttt{0}}$）接到哪里。稍后会详细说明。

### N 位加法器

我们加法器电路设计的下一步，是把一组 1 位加法器连接起来，构成一个 **n 位加法器**。我们只需要把一级的进位输出接到下一级的进位输入，从最低有效位到最高有效位，如图 fig-cascade-add 所示：

![由 1 位加法器从第 0 位到第 n-1 位级联而成的行波进位 n 位加法器，初始进位输入位 c0 接低电平。](https://notes.cs61c.org/content/sds-blocks/images/cascade-add.png)

*(不完整) 级联 n 位加法器。进位输入位 c<sub>0</sub> 被置为 GND，但进位输出位 c<sub>n</sub> 目前未使用。*

输入施加在顶部，并且在 _经过一定延迟后_——该延迟与各块逻辑门的延迟以及进位从一级到下一级的延迟有关——最终结果出现在底部。

**进位输入位 c<sub>0</sub> 该怎么处理？** 为了使加法器产生正确结果，请自己确认 c<sub>0</sub> 必须连接到逻辑 0 的源（在电路中为 GND）。但当我们下面讨论[减法器](#sec-subtractor)时，会发现对 c<sub>0</sub> 可以做更有趣的事情。

**进位输出位 c<sub>n</sub> 该怎么处理？** 最高有效级产生的进位输出 c<sub>n</sub> 可以用作结果的第 (n+1)<sup>th</sup> 位（记住，两个 n 位数相加可能得到 (n+1) 位的结果）。然而，在加法器的大多数用途中，我们必须生成 n 位结果。例如，RV32I 寄存器只能存储 32 位，因此 add 指令的结果必须是 32 位数。在这种情况下，我们必须发出 **溢出** 信号，我们接下来讨论这一点。

#### 溢出

正如我们在最初的[加法器/减法器设计](#fig-add-sub-block)中讨论的那样，必须生成溢出输出，以指示结果何时无法放入 n 位。回想[前面的章节](#sec-integer-overflow)，两个负数相加或两个正数相加时可能发生溢出。

关于此电路中的加法，我们可以做出以下观察。记住，最高有效级是与符号位相关联的那一级，即第 n-1 级。

* 如果最高位阶段有**进位输入**，但该阶段**没有进位输出**，那么 A 和 B 都是_正数_，加法的结果**溢出**，错误地在符号位位置生成了 1。
* 如果最高位阶段有**进位输出**，但该阶段**没有进位输入**，那么 A 和 B 都是_负数_，加法的结果**溢出**。
* 在所有其他情况下，最高位阶段的进位输入值与进位输出值相同，并且**没有溢出**。

我们在 fig-2bit-add-overflow-table 中用 2 位加法器演示这一直觉。

![展示 2 位加法在不同进位位和有符号解释下产生不同输出的表格图，突出用于推理溢出的情况。](https://notes.cs61c.org/content/sds-blocks/images/2bit-add-overflow-table.png)

*2 位加法器溢出表图。三个高亮的加法发生溢出并产生错误结果。*

> **注**：显示 fig-2bit-add-overflow-table 的解释
>
> fig-2bit-add-overflow-overview 提供了使用 2 位数 `A` 和 `B` 进行加法的高层概念。在相加整数时，请记住左侧的整数轮。
>

![左侧在数值轮上展示 2 位有符号加法的结果，包括回绕行为。右侧展示类似的 2 位有符号加法表，显示各种输出可能性及其十进制解释。](https://notes.cs61c.org/content/sds-blocks/images/2bit-add-overflow-overview.png)

*高层 2 位加法器溢出表图。*

>
> 在 fig-2bit-add-overflow-table 中，三个溢出结果被框出：
>
> * $1 + 1 = -2$，不是 $2$
> * $-2 + (-2) = 0$，不是 $-4$
> * $-1 + (-2) = 1$，不是 $-3$
>
> 原始的 fig-2bit-add-overflow-table 展示了这三个加法（以及其他加法）的位模式，从而得出本节中的三个观察。
>
> 注意，仍然允许相加符号不同的操作数。例如，$1 + (-2) = -1$ 和 $0 + 1 = 1$ 不会产生溢出。
>

基于这些观察，我们可以设计一个简单电路，通过**比较**第 n-1 级的进位输入和进位输出来生成溢出输出信号。一个用于指示两个信号值不同的简单
电路是**XOR 门**。

$$ \texttt{overflow} = \texttt{c}_{\texttt{n}} XOR \texttt{c}_{\texttt{n-1}} $$

fig-cascade-add-overflow 展示了我们完整的 n 位加法器：

![完整的行波进位加法器，由针对位 a0 和 b0 直到 a_n-1 和 b_n-1 的顺序单比特加法器块表示。溢出检测在针对位 a_n-1 和 b_n-1 的加法器逻辑之后计算，使用一个 XOR 门，其输入为来自最终加法器块之前的 c_n 和 c_n-1。](https://notes.cs61c.org/content/sds-blocks/images/cascade-add-overflow.png)

*带溢出的级联 n 位加法器。*

### 减法器

我们之前提到，加法和减法密切相关，因此我们会预期它们各自的电路相似。因此，我们可以在加法电路的基础上集成减法，从而同时服务于这两个目的。

正如我们在最初的[加法器/减法器设计](#fig-add-sub-block)中讨论的，控制位 SUB 指示加/减块是否应执行减法。我们注意到，由于补码，以下关系成立：

* 当 SUB=0 时，电路执行加法 `A + B`。
* 当 SUB=1 时，电路执行减法 `A - B`。以下陈述等价：
  * 计算 `A + (-B)`，其中 `B` 是补码。
  * 计算 `A + ~B + 1`。这就是补码的定义：按位取反再加 1。

最后这个观察为我们提供了一种非常简洁的方法，可将加法器电路扩展为加法器与减法器的组合：

1. 将结果加 1。
1. 将 `B` 的各位取反。

> **提示**：将 SUB 连接到 c<sub>0</sub>
>
> 我们其实不需要第二个加法器来执行 +1，因为我们有未使用的输入 c<sub>0</sub>（第 0 位的进位输入位）。
>
>   * 当 SUB=0 时，将 c<sub>0</sub> 连接到 0。
>   * 当 SUB=1 时，将 c<sub>0</sub> 连接到 1，以便在最低有效列中额外加 1，从而实现额外的 +1。
>
> 换句话说，将 SUB 连接到 c<sub>0</sub>。
>

> **提示**：将 SUB 与 B 的各位进行 XOR
> 减法所需的另一项扩展是，在将 B 的所有位送入加法器顶部之前先将其全部取反。当然，我们希望取反操作是**有条件的**，取决于我们希望电路执行哪种操作：ADD 或 SUB。
>
> 再一次，我们求助于老朋友 XOR 门。如果以正确的方式来看，XOR 门就是一个条件反相器（复习你的[按位运算的性质](#sec-bitwise-props)！）。
>
> * 如果 XOR 门的一个输入为 0，则输出取另一个输入的值。
> * 另一方面，如果 XOR 门的一个输入为 1，则另一个输入会**取反**后通过。
>
> 因此，我们可以让 B 的每一位在送往加法器输入的过程中经过一个以 SUB 为另一输入的 XOR 门，从而有条件地对 B 取反！

扩展后的加法器设计如下所示。当输入 SUB 为 1 时，该模块执行减法；当 SUB=0 时，该模块执行加法。

![同样的带溢出检测的 n 位加法器电路，但现在采用减法器设计，使用 XOR 门根据控制输入 SUB 有条件地对 B 取反，而 SUB 决定初始进位输入位 c0。](https://notes.cs61c.org/content/sds-blocks/images/nbit-add-sub.png)

*N 位加法器/减法器设计电路图。*

## 算术逻辑单元

### 学习目标

* 设计一个基本的算术逻辑单元（ALU）。
* 在 ALU 中使用多路选择器电路。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 17.2 讲 - 组合逻辑块：ALU》<https://www.youtube.com/embed/oVc3yo3cZj8>

>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 17.4 讲 - 组合逻辑块：减法器设计》<https://www.youtube.com/embed/QFPvVUKTCFk>

>

大多数处理器实现都包含一个称为算术逻辑单元（ALU）的特殊组合逻辑块。在 RISC-V 中，ALU 用于计算 R 型指令中的结果，例如 `add`、`sub`、`and`，或 `addi`、`ori` 等。

### ALU 模块

我们将考虑一种比 RISC-V 处理器中的 ALU 更简单的 ALU 设计。我们的设计将只包含四个基本功能：

* ADD
* SUB
* （按位）AND
* （按位）OR

这个 ALU 在 fig-alu 中实现为一个组合逻辑块：

* 两个宽度为 32-bit 的数据输入，`A` 和 `B`；
* 一个宽度为 32-bit 的数据输出，`R`；以及
* 一个宽度为 2-bit 的控制输入，`S`

![基本 ALU 模块符号，具有 32-bit 输入 A 和 B、2-bit 控制 S 以及 32-bit 结果 R。黑盒 ALU 符号可以由加法、减法、AND、OR 等操作组成。](https://notes.cs61c.org/content/sds-blocks/images/alu.png)

*基本 ALU：ADD、SUB、AND 和 OR*

> **提示**：ALU 的输入 S 是什么？
>
> S 是一个选择器，用于指示 ALU 要执行四种可能操作中的哪一种（参见[前面的章节](#sec-mux) 中关于多路选择器的内容）。通常，S 输入将由处理器根据当前正在处理器上执行的指令的操作来控制（对于 RISC-V R 型指令，是 `func7` 和 `func3` 字段）。
>

在我们的基本 ALU 中，S 用于选择 R 作为四种运算之一：

$$

\texttt{R} = 
\begin{cases}
\texttt{A + B} & \text{when } \texttt{S} = 00 \\
\texttt{A - B} & \text{when } \texttt{S} = 01 \\
\texttt{A \& B} & \text{when } \texttt{S} = 10 \\
\texttt{A | B} & \text{when } \texttt{S} = 11 \\
\end{cases}
$$

### ALU 电路

我们简单 ALU 的内部设计如图 fig-alu-circuit 所示：

![内部 ALU 数据通路，显示并行的 AND、OR 和加/减法模块。一个 4 选 1 多路选择器从并行逻辑模块的输出中选择最终的 32-bit 结果。](https://notes.cs61c.org/content/sds-blocks/images/simple-alu.png)

*包含三个模块（AND、OR、加/减法）和一个 4 选 1 多路选择器的基本 ALU 电路。*

对于我们的简单 ALU，我们将需要一个加/减法模块、一个 AND 模块和一个 OR 模块。这些模块中的每一个都将接收两个 32-bit 输入并产生一个 32-bit 输出。关于实现这些模块的更多内容，请参阅[下文](#sec-alu-internal)。

> **注**：更多解释
>
> `S` 的高位（$s_1$）和 `S` 的低位（$s_0$）用于实现公式 eq-alu：
>
> * $s_1=0$：加/减法模块
>   * $s_0=0$：指定加法；注意，因此 $s_0$ 同时用于 MUX 和加/减法模块。
>   * $s_0=1$：指定减法
> * $s_1=1$：AND 或 OR 模块之一
>   * $s_0=0$：指定 AND
>   * $s_0=1$：指定 OR

> **注意**：在 ALU 中，所有结果都会被计算出来，但恰好只有一个会被选中。
>
> 实现 ALU 的一种常见方法是，为每一种可能的 ALU 功能提供一个组合逻辑块的实例。输入 A 和 B 会分发到所有块，而相应块的输出通过一个多路选择器来选择。
>
> 在这种配置下，ALU 的每个功能都会在每个周期在 ALU 内部计算，但只有一个结果会被送到输出。

#### 实现内部模块

由 RISC-V ISA 定义的逻辑运算是按位运算。

* AND：$r_i$，为 $a_i$ `&` $b_i$，分别对应输出 `R`、`A` 和 `B` 的第 $i$ 位。将此按位运算实现为 32 个 AND 门的集合，其中每个 AND 门负责 32 个结果位中的一个。
* OR：类似地，OR 块是 32 个 OR 门的集合。
* 加/减块是比 AND 块或 OR 块复杂得多的块；其设计是[下一节](#sec-adder-subtractor)的主题。目前我们注意到，减法器电路与加法器非常相似，因此我们提供一个能够执行任一操作的单一电路。

## 总结

### 总结$\dots$

* 使用多路选择器在输入之间进行选择
  * S 输入位选择 2<sup>S</sup> 个输入
  * 每个输入可以是 n 位宽，与 S 无关
  * 可以分层实现多路选择器
* ALU 可以使用一个多路选择器实现
  * 与基本模块元件结合
* N 位加减法器使用 N 个 1 位加法器并在输入端使用 XOR 门实现
  * XOR 用作条件反相器

### 补充参考资料

没有 John Wawrzynek 教授的 CS 61C 讲义，就不会有这些笔记：

* [Blocks 讲义](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/blocks.pdf)