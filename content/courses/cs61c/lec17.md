> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 逻辑门

### 学习成果

* 使用真值表枚举基本逻辑门和组合逻辑电路的输入-输出关系。
* 描述 N 输入逻辑门（特别是 3 输入 XOR 门）的功能。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 16.1 - Combinational Logic: Truth Tables》<https://www.youtube.com/embed/KOXgVikIYi4>

>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 16.2 - Combinational Logic: Logic Gates》<https://www.youtube.com/embed/vX8BhDk3qhc>

>

为了设计对二进制信号执行复杂操作的电路，我们必须首先定义称为**逻辑门**的原始运算符。逻辑门是
简单电路（每个电路仅包含少量晶体管），它们可以连接在一起以实现任意组合逻辑功能。在 CS 61C 中，我们将逻辑门视为原始元件；它们是电路的基本构建模块。

最简单的逻辑门是**二元**或**一元**运算符，它们以一个/两个二进制变量作为输入，并输出一个二进制值。

> **注**：AND 逻辑门
>
>

*y = AND(a,b) = a & b 1. 函数定义*

>

![二输入 AND 的真值表，列出输入 a 和 b 的所有组合及输出 y，转载自组合逻辑参考资料。](https://notes.cs61c.org/content/sds-combinational-logic/#tab-and)

*2. 真值表*

>

![卡通 AND 门符号，形状像 AND 中的字母 D，用作将门轮廓与单词 AND 联系起来的助记符。](https://notes.cs61c.org/content/sds-combinational-logic/images/and-gate-mnemonic.png)

*3. 图形表示[^mnemonic] [^mnemonic]: 助记法：AND 门的形状像 AN**D** 中的“D”。*

>

![二输入 AND 门的 CMOS 晶体管级原理图，展示实现 AND 真值函数的互补上拉和下拉网络。](https://notes.cs61c.org/content/sds-combinational-logic/images/and-transistor.png)

*4. 晶体管电路*

>
>
> 四种不同的表示：
>
> 1. 函数定义 `y = AND(a, b)`。第二行使用 C 按位运算 `&`。
> 1. `y = AND(a, b)` 的真值表。每一行列出一个输入组合及对应的输出值。
> 1. AND 的逻辑门符号，在数字电路图中用作图形表示。 
> 1. AND 逻辑门的 CMOS 晶体管电路。[^and-cmos]
>
> [^and-cmos]: 超出本课程范围，但感兴趣者可[阅读更多](https://electronics.stackexchange.com/a/226028)关于 AND 的内容。
>

### 常见逻辑门

这里列出一些常见逻辑门，其中许多你已经见过，形式为 [C 按位运算](#sec-c-bitwise-ops)。对于每个逻辑门，我们定义其名称、图形表示，以及定义其功能的真值表。

<!-- begin grid -->

**【门】**

![二输入与门符号：左侧为平直边缘，输入为 a 和 b；右侧为圆润边缘，输出为 y。](https://notes.cs61c.org/content/sds-combinational-logic/images/and-gate.png)

**【真值表】**

![二输入与门的真值表，包含 a 和 b 的每种二进制组合对应的行以及所得输出 y。](https://notes.cs61c.org/content/sds-combinational-logic/#tab-and)

**【门】**

![二输入或门符号：输入侧边缘呈弧形，输入为 a 和 b；输出侧边缘呈尖角，输出为 y。](https://notes.cs61c.org/content/sds-combinational-logic/images/or-gate.png)

**【真值表】**

![二输入或门的真值表，包含 a 和 b 的每种二进制组合对应的行以及所得输出 y。](https://notes.cs61c.org/content/sds-combinational-logic/#tab-or)

**【门】**

![NOT 门符号：指向右侧的三角形，尖端带反相气泡，输入 a，输出 y。](https://notes.cs61c.org/content/sds-combinational-logic/images/not-gate.png)

**【真值表】**

![一元 NOT 的真值表，显示输入 a 和两种逻辑电平下反相后的输出 y。](https://notes.cs61c.org/content/sds-combinational-logic/#tab-not)

**【逻辑门】**

![二输入 NAND 门符号：AND 形状，输出侧带反相气泡，输入 a 和 b，输出 y。](https://notes.cs61c.org/content/sds-combinational-logic/images/nand-gate.png)

**【真值表】**

| a | b | y |
| :--: | :--- | :--- |
| 0 | 0 | 1 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

**【逻辑门】**

![二输入 NOR 门符号：OR 形状，输出侧带反相气泡，输入为 a 和 b，输出为 y。](https://notes.cs61c.org/content/sds-combinational-logic/images/nor-gate.png)

**【真值表】**

| a | b | y |
| :--: | :--- | :--- |
| 0 | 0 | 1 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 0 |

**【逻辑门】**

![二输入 XOR 门符号：OR 轮廓，输入侧带额外弧线，输入为 a 和 b，输出为 y。](https://notes.cs61c.org/content/sds-combinational-logic/images/xor-gate.png)

**【真值表】**

![二输入 XOR 的真值表，包含 a 和 b 的每种二进制组合对应的行以及结果输出 y。](https://notes.cs61c.org/content/sds-combinational-logic/#tab-xor)

<!-- end grid -->

> **注意**：查看真值表
>
> 点击上方标签页，可显示每个逻辑门的图形表示及其**真值表**。
>
> 对于每一种由 1 和 0 组成的输入模式，都存在唯一的输出模式。真值表列举了这种输入/输出关系。对于下面的二输入逻辑门，共有四行。

注：

* [AND](#fig-and-gate)、[OR](#fig-or-gate)、[NOT](#fig-not-gate) 和 [XOR](#fig-xor-gate) 可由你之前学过的 C 位运算推出。
  * NOT 门通常称为**反相器**。注意“气泡”（圆圈）。
* [NAND](#fig-nand-gate) 是“NOT” AND。注意其输出端的气泡。
* [NOR](#fig-nor-gate) 是“NOT” OR。同样，注意气泡。

> **提示**：组合逻辑门以构建电路
>
> 一般来说，并不需要上面展示的完整逻辑门集合。
> 选择其中一些子集就足够了，不过为简单起见，通常会使用更大的子集。
>
> 任何组合逻辑函数都可以用以下方式实现：
>
> * 仅使用 AND 和 NOT 这一组
> * 仅使用 OR 和 NOT 这一组
> * 仅使用 NAND 门（NAND 被称为**通用门**）
> * 仅使用 NOR 门（同样，也是通用门）
> * **AND、OR 和 NOT** 特别有用；我们将在[后面的章节](#sec-boolean-algebra)讨论布尔代数时看到原因。

### N 输入逻辑门

除了 NOT（它是一元运算符）之外，我们展示的是这些常见门的 2 输入版本。也存在输入多于两个的这些门版本。出于性能原因，逻辑门的输入数量通常限制在最多四个左右。

![四输入 AND 门符号：左侧为堆叠的输入 a、b、c 和 d，右侧曲边为单个输出 y。](https://notes.cs61c.org/content/sds-combinational-logic/images/and-gate-n.png)

*4 输入 AND 门。输出 `y` 为 `1` 当且仅当 `a`、`b`、`c` 和 `d` 全为 `1`。*

这些输入多于两个的门的功能通常不言自明，并且可以通过反复组合等效的 2 输入门来确定。例如，`AND(a, b, c, d) = AND(a, AND(b, AND(c, d))) = AND(AND(a, b), AND(c, d))` 等。也有少数例外，例如异或门；让我们通过一些快速检查来检验你的推理。

> **提示**：什么是 N 输入 [NAND](#fig-nand-gate)？
>
> 一个 N 输入 NAND 就是（N 输入 AND）的 NOT。

> **提示**：什么是 N 输入 [NOR](#fig-nor-gate)？
>
> 一个 N 输入 NOR 就是（N 输入 OR）的 NOT。

> **提示**：[重要] 什么是 N 输入 [XOR](#fig-xor-gate)？
>
> 一个 N 输入 XOR 在所有输入中 1 的个数为**奇数**时输出 1。
>
> 考虑 3 输入 XOR 门，其中 `y = XOR(a, b, c) = XOR(a, XOR(b, c))`，等等。用真值表验证：
>
>
> | a | b | c | y |
> | :---: | :---: | :---: | :---: |
> | 0 | 0 | 0 | 0 |
> | 0 | 0 | 1 | 1 |
> | 0 | 1 | 0 | 1 |
> | 0 | 1 | 1 | 0 |
> | 1 | 0 | 0 | 1 |
> | 1 | 0 | 1 | 0 |
> | 1 | 1 | 0 | 0 |
> | 1 | 1 | 1 | 1 |

### 设计组合逻辑电路

简单的逻辑门可以连接在一起，构建出有用的电路。事实上，任何组合逻辑块都可以仅用 AND、OR 和 NOT 逻辑门来实现。

然而，要理解电路实际做什么，我们需要的不仅仅是它的电路图：还需要对其操作的简洁描述。

## 布尔代数

### 学习成果

* 识别布尔代数中的 AND、OR 和 NOT 运算。
* 使用布尔代数定律化简布尔代数表达式。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第16.3讲 - 组合逻辑：布尔代数》<https://www.youtube.com/embed/W_WJXNfXBJU>

>

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第16.4讲 - 组合逻辑：布尔代数定律》<https://www.youtube.com/embed/8ORLlBY2E7Q>

>

在[上一节](#sec-logic-gates)中，我们解释了如何根据给定电路生成真值表（只需针对输入组合对其求值）。关键问题是：我们如何_反向_进行？如何从真值表推导出由逻辑门组成的电路？

> **提示**：由 AND、OR、NOT 逻辑门组成的电路与布尔代数方程之间存在一一对应关系。
>
> **布尔代数**的基本运算（即原始函数）同样是 AND、OR 和 NOT——其定义采用我们在[逻辑门部分](#sec-common-logic-gates)中看到的完全相同的真值表。布尔代数是一个包含定理和方程的数学系统（即代数）。借助布尔代数，我们可以运用数学为硬件设计、最小化等提供理论。

> **注**：历史：George Boole 与 Claude Shannon
>
> 19 世纪，数学家 George Boole（1815-1864）发展了一套涉及逻辑的数学系统（代数），后来被称为**布尔代数**。他的变量取值为 TRUE 和 FALSE。后来，Claude Shannon（信息论之父，1916–2001）撰写了硕士论文，论述如何将布尔代数映射到数字电路。

### 布尔代数运算

| 运算 | 布尔代数记号 | 说明 |
| :-- | :--: | :-- |
| AND(a, b) | $a \cdot b$, $ab$ | 基本运算。$\cdot$ 常被省略，如第二种记号所示。 |
| OR(a, b) | $a + b$ | 基本运算。 |
| NOT(a) | $\overline{a}$ | 基本运算。 |

> **注意**：布尔代数既没有乘法也没有加法！
>
> 在布尔代数中，运算 $\cdot$ 和 $+$ **并不表示整数值的乘法或加法**！相反，这些运算符符号分别表示对 **布尔** 变量 $a$ 和 $b$ 的 AND 和 OR。

我们也可以为 NAND、NOR 和 XOR 定义运算（尽管它们不被视为基本运算）。

| 运算 | 布尔代数记号 | 说明 |
| :-- | :--: | :-- |
| NAND(a, b) | $\overline{a \cdot b}$ </br>$\overline{ab}$ | “非 AND” |
| NOR(a, b) | $\overline{a + b}$ | “非 OR” |
| XOR(a, b) | $a \oplus b$ | 不是基本运算，但常见 <br/>足以拥有自己的符号。[^xor-bool] |

[^xor-bool]: $a \oplus b = (a + b)\overline{ab} = a\overline{b}+\overline{a}b$

### 为什么使用布尔代数

布尔代数对电路设计的价值在于，布尔表达式可以通过数学方式进行操作。一般来说，操作方程比直接操作电路要 _容易得多_。

1. **简化电路。** 布尔代数表达式可以被简化。这种简化会直接带来电路的简化。使用更少的逻辑门意味着使用更少的晶体管——成本更低、能效更高！

2. **验证电路。** 布尔代数的另一个用途是电路验证。给定一个电路和一个布尔方程，我们可以问：“这两种不同的表示是否表示同一个函数？”第一步将根据电路推导出一个新的布尔表达式。然后通过代数运算，我们可以对这些表达式进行变换，直到它们匹配，从而“证明”两者的等价性。

#### 示例

我们可以使用布尔代数来验证下面的简化。[第一个电路](#fig-equivalent-circuit)（$y = ab + a + c$）使用三个逻辑门，它**等价**于[第二个电路](#fig-equivalent-circuit-or)（$y = a + c$），后者仅使用一个 OR 门。我们在[本节末尾](#sec-or-simplify-proof)描述这种方法。

![将 b 和 a 的 AND 级联到与 a 的 OR，然后再与 c 进行 OR 以输出 y，等价于简化后的 y 等于 a OR c。](https://notes.cs61c.org/content/sds-combinational-logic/images/equivalent-circuit.png)

*第一个电路：$y = ab + a + c$。*

![等效的单个双输入 OR 门，输入为 a 和 c，输出为 y。](https://notes.cs61c.org/content/sds-combinational-logic/images/equivalent-circuit-or.png)

*第二个等效电路：$y = a + c$。*

 我们将重新讨论这个示例。

### 布尔代数定律

布尔代数伴随有一组适用于布尔表达式的定律。这些是已知为真的简单代数等式。我们可以通过连续应用这些定律来变换其他布尔表达式。

tab-boolean-laws 列出了常见布尔定律中最重要的部分。

| 与形式 | 或形式 | |
| :---: | :---: | :--- |
| $x \cdot y = y \cdot x$ | $x + y = y + x$ | 交换律 |
| $(xy)z = x(yz)$ | $(x + y) + z = x + (y + z)$ | 结合律 |
| $x \cdot 1 = x$ | $x + 0 = x$ | 恒等律 |
| $x \cdot 0 = 0$ | $x + 1 = 1$ | 0 和 1 的定律 |
| $xy + x = x$ | $(x + y)x = x$ | 合并定理 |
| $x(y + z) = xy + xz$ | $x + yz = (x + y)(x + z)$ | 分配律 |
| $x \cdot x = x$ | $x + x = x$ | 幂等律 |
| $x \cdot \overline{x} = 0$ | $x + \overline{x} = 1$ | 反演（补） |
| $\overline{xy} = \overline{x} + \overline{y}$ | $\overline{x + y} = \overline{x} \cdot \overline{y}$ | 德摩根定律 |

有些定律类似于普通（非布尔）代数，但许多定律是布尔代数特有的，并且依赖于变量恰好取 **两** 个真值：1（真）和 0（假）。

由于布尔代数的对称性，所有这些定律都有两个版本（上面的两列），其中一个被称为另一个的对偶版本。实际来说，这意味着你只需要记住定律的一个版本，另一个版本可以自然推导出来。

> **提示**：使用参考卡
>
> 要知道如何使用这些公式来简化和验证电路，但无需记忆。参见 CS 61C 参考卡！
>

#### 证明

分析下面的证明，它们分为两类：

* 穷举证明，即制作真值表（这里再次说明，真值表枚举所有可能输入值对应的输入/输出关系），然后找出表示等式左侧和/或右侧的列。
* 利用其他定律进行代数变换。

> **注**：0 律、1 律
> | $x$ | $x \cdot 0$ |
> | :---: | :---: |
> | 0 | 0 |
> | 1 | 0 |
> | $x$ | $x + 1$ |
> | :---: | :---: |
> | 0 | 1 |
> | 1 | 1 |
> 

<!-- note -->

>

> **注**：分配律
>
> 即将推出……
>
$$
\begin{aligned}
    (x + y)(x + z) &= x \cdot x + xz + xy + yz && \text{分配律} \\
    &= x + xy + xz + yz && \text{幂等律（AND）} \\
    &= x + x(y + z) + yz && \text{分配律（命题 1）} \\
    &= x + yz && \text{合并定理（AND）}
\end{aligned}
$$

> 

<!-- note -->

>

> **注**：幂等律
> | $x$ | $x \cdot x$ |
> | :---: | :---: |
> | 0 | 0 |
> | 1 | 1 |
> | $x$ | $x + x$ |
> | :---: | :---: |
> | 0 | 0 |
> | 1 | 1 |
> 

<!-- note -->

>

> **注**：德摩根定律
>
> 从高层次看：将取反（例如对偶）在 x、y 和运算符上“分配”。
>
> | $x$ | $y$ | $xy$ | $\overline{xy}$ | $\overline{x}$ | $\overline{y}$ | $\overline{x} + \overline{y}$ |
> | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
> | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
> | 0 | 1 | 0 | 1 | 1 | 0 | 1 |
> | 1 | 0 | 0 | 1 | 0 | 1 | 1 |
> | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
> | $x$ | $y$ | $x + y$ | $\overline{x + y}$ | $\overline{x}$ | $\overline{y}$ | $\overline{x} \cdot \overline{y}$ |
> | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
> | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
> | 0 | 1 | 1 | 0 | 1 | 0 | 0 |
> | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
> | 1 | 1 | 1 | 0 | 0 | 0 | 0 |

<!-- note -->

>
> ### 示例回顾
>
> 让我们回到[上文](#sec-or-simplify-setup)描述的示例，并证明[第一个电路](#fig-equivalent-circuit)与[第二个电路](#fig-equivalent-circuit-or)等价。
>
$$
\begin{aligned}
    y &= ab + a + c  && \text{Equation derived from original circuit} \\
      &= a(b + 1) + c && \text{Distributivity} \\
      &= a(1) + c     && \text{Law of 1's} \\
      &= a + c        && \text{Identity (AND)}
\end{aligned}
$$
>

## 规范形式，组合逻辑设计

### 学习成果

* 练习在组合逻辑块的三种表示形式之间进行转换：真值表、布尔表达式和逻辑门图。
* 练习使用布尔代数定律。
* 练习模块化设计：用较小的电路组合出复杂电路。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 16.5 - Combinational Logic: Canonical Forms》<https://www.youtube.com/embed/aZ6o8dDwgmM>

>

本节课的目标是构建组合逻辑块。我们可以用下图总结这一方法：

![描述组合逻辑三种表示形式的三个气泡图：真值表、布尔表达式和门级图。这些表示形式之间用弯曲箭头连接，表示它们之间的转换。](https://notes.cs61c.org/content/sds-combinational-logic/images/cl-block-representation.png)

*组合逻辑块的三种表示形式：真值表、布尔表达式和门级图。我们可以在不同表示形式之间进行转换。*

图 fig-cl-block-representation 展示了组合逻辑块的三种可能表示形式。

* **真值表**形式是唯一的——对于每个组合逻辑块，只有一个真值表。真值表的唯一性使其成为清晰定义组合逻辑块功能的有用方式。
* 对于任何组合逻辑块，都可能存在多个**布尔表达式**。布尔表达式可用于代数运算，尤其是化简。
* 对于任何组合逻辑块，都有多种**门级**表示形式。门级图给出了转换为实际晶体管电路的方法；图中的每个逻辑门都可以替换为实现其相应门级功能的小型晶体管电路。

> **注意**：真值表是唯一的
> 对于给定的组合逻辑块，只有一个真值表。相比之下，一个组合逻辑块可以有多个布尔表达式和多个电路图。

本节讨论如何在组合逻辑块的不同表示形式之间进行转换。本节最后介绍如何用较小的块来_组合_电路。

#### 示例：多数电路

考虑下面的等式。它描述了一个**三输入多数电路**，因为输出 y 取的值与大多数
输入值相匹配。

$$
y = ab + bc + ac
$$

等式 eq-majority-circuit 具有对应的真值表

| a | b | c | y |
| :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 0 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 1 |
| 1 | 0 | 0 | 0 |
| 1 | 0 | 1 | 1 |
| 1 | 1 | 0 | 1 |
| 1 | 1 | 1 | 1 |

并且有对应的门电路

![三个二输入 AND 门分别作用于 a、b 和 c 的两两组合，馈入一个三输入 OR 门以输出 y，实现多数函数，并附有关于导线连接点的说明。](https://notes.cs61c.org/content/sds-combinational-logic/images/majority-circuit.png)

*对应于 $y = ab + bc + ac$ 的电路。*

该等式说明，输出 y 是三个项的 OR（$+$），其中每个项是两个输入变量的 AND（$\cdot$ 或拼接）。eq-majority-circuit 与 fig-majority-circuit 中的电路之间的对应关系应当很明确。三个乘积项使用 AND 门实现，最终的和由三输入 OR 门实现。

### 规范形式

让我们回到真值表，将其作为所需函数的定义。从真值表出发，通过观察，可以写出一个与其行为相匹配的布尔表达式。我们将要写的这种布尔表达式称为**“积之和”规范形式**。

规范形式之所以得名，是因为它由一组项求和（OR）构成，其中每一项是输入变量或其反变量的乘积（AND）。

* 在输出中出现 1 的每个位置（行），我们都会在布尔表达式中使用一个乘积（AND）项。
* 每个 AND 项都包含所有输入变量，形式为反变量或原变量。
* 如果某个变量在真值表的该行中为 0，则它以反变量形式出现；如果在该行中为 1，则它以原变量形式出现。

> **注意**：为什么积之和有效？
>
> 在规范形式中，乘积项是输入的所有不同枚举。只要至少有一个[^input]乘积项为 1，输出就为 1。如果没有任何乘积项为 1，输出就为零。从逻辑上讲，这与真值表定义的功能相同！
>
> [^input]:  事实上，是“恰好”一个，因为输入组合是唯一的。在积之和中，我们选择 OR（而不是“XOR”），以便用布尔代数定律简化表达式。
>
> 若不考虑项的结合律和交换律，积之和规范形式是唯一的。

### 示例：真值表 $\rightarrow$ 布尔表达式 $\rightarrow$ 逻辑门图

任何能够实际用真值表指定的 CL 电路，都可以通过写出其**规范形式**，用布尔表达式表示。随后，通过代数运算，可以将其简化，再转换为逻辑门电路。

> **提示**：示例
> 设计一个电路，实现下表所描述的三输入函数。
>
> | $a$ | $b$ | $c$ | $y$ |
> | :---: | :---: | :---: | :---: |
> | 0 | 0 | 0 | 1 |
> | 0 | 0 | 1 | 1 |
> | 0 | 1 | 0 | 0 |
> | 0 | 1 | 1 | 0 |
> | 1 | 0 | 0 | 1 |
> | 1 | 0 | 1 | 0 |
> | 1 | 1 | 0 | 1 |
> | 1 | 1 | 1 | 0 |

**1. 使用真值表构建规范形式。** 规范形式方程有四个乘积项，输出 $y$ 中每个 1 对应一个乘积项。

$$y = \overline{a} \overline{b} \overline{c} + \overline{a} \overline{b} c + a \overline{b} \overline{c} + a b \overline{c}$$

> **注**：点击显示带注释的真值表
>
> | $a$ | $b$ | $c$ | $y$ | 乘积项 |
> | :---: | :---: | :---: | :---: | :--- |
> | 0 | 0 | 0 | 1 | $\overline{a} \cdot \overline{b} \cdot \overline{c}$ |
> | 0 | 0 | 1 | 1 | $\overline{a} \cdot \overline{b} \cdot c$ |
> | 0 | 1 | 0 | 0 | |
> | 0 | 1 | 1 | 0 | |
> | 1 | 0 | 0 | 1 | $a \cdot \overline{b} \cdot \overline{c}$ |
> | 1 | 0 | 1 | 0 | |
> | 1 | 1 | 0 | 1 | $a \cdot b \cdot \overline{c}$ |
> | 1 | 1 | 1 | 0 | |
>

**2. 如有需要，使用布尔代数定律进行化简。**

$$
\begin{aligned}
    y &= \overline{a} \overline{b} \overline{c} + \overline{a} \overline{b} c + a \overline{b} \overline{c} + a b \overline{c} && \text{Sum of Products} \\
      &= \overline{a} \overline{b} (\overline{c} + c) + a \overline{c} (\overline{b} + b) && \text{Distributivity} \\
      &= \overline{a} \overline{b} (1) + a \overline{c} (1) && \text{Inverse (OR) } x + \overline{x} = 1 \\
      &= \overline{a} \overline{b} + a \overline{c} && \text{Identity (AND) } x \cdot 1 = x
\end{aligned}
$$

**3. 画出逻辑门图。** 由规范形式指定的电路是实现原始三输入函数的众多电路之一。

![乘积项之和式电路：a、b 和 c 上各有 NOT 门；一个 AND 门将 NOT a 与 NOT b 组合，另一个 AND 门将 a 与 NOT c 组合；两个输出驱动一个 OR 门以输出 y。](https://notes.cs61c.org/content/sds-combinational-logic/images/sum-product-example.png)

*由 [示例](#sec-sum-product-example) 中的规范形式指定的电路。*

> **提示**：后续
> 尝试仅用 NOR 门设计该电路。

### 示例：化简电路

化简电路的过程是：取一个门电路图，写出其布尔表达式，化简该表达式，然后再转换回门电路图。

> **提示**：参见[上一节](#sec-boolean-algebra)中的电路化简。
>
> * [设置](#sec-or-simplify-setup)
> * [证明](#sec-or-simplify-proof)

### 示例：验证电路（多数电路，重温）

在我们的[三输入多数电路](#sec-majority-circuit)中，我们可以使用真值表来构建规范形式：

$$y = \overline{a}bc + a\overline{b}c + ab\overline{c} + abc$$

> **注**：点击显示带注释的真值表
>
>
> | $a$ | $b$ | $c$ | $y$ | 乘积项 |
> | :---: | :---: | :---: | :---: | :--- |
> | 0 | 0 | 0 | 0 | |
> | 0 | 0 | 1 | 0 | |
> | 0 | 1 | 0 | 0 | |
> | 0 | 1 | 1 | 1 | $\overline{a} \cdot b \cdot c$ |
> | 1 | 0 | 0 | 0 | |
> | 1 | 0 | 1 | 1 | $a \cdot \overline{b} \cdot c$ |
> | 1 | 1 | 0 | 1 | $a \cdot b \cdot \overline{c}$ |
> | 1 | 1 | 1 | 1 | $a \cdot b \cdot c$ |
>

然后我们可以使用布尔代数验证规范形式等价于直观的[多数电路方程](#eq-majority-circuit)：

$$
\begin{aligned}
    y &= \overline{a}bc + a\overline{b}c + ab\overline{c} + abc \\
      &= (\overline{a}bc + abc) + a\overline{b}c + ab\overline{c} + abc && \text{Idempotence: } x = x + x \\
      &= (\overline{a} + a)bc + a\overline{b}c + ab\overline{c} + abc && \text{Distributivity} \\
      &= (1)bc + a\overline{b}c + ab\overline{c} + abc && \text{Inverse (OR)} \\
      &= bc + (a\overline{b}c + abc) + ab\overline{c} + abc && \text{Idempotence (again)} \\
      &= bc + a(\overline{b} + b)c + ab\overline{c} + abc && \text{Distributivity} \\
      &= bc + ac + ab(\overline{c} + c) && \text{Distributivity} \\
      &= bc + ac + ab(1) && \text{Inverse (OR)} \\
      &= bc + ac + ab && \text{Simplified Expression}
\end{aligned}
$$

### 示例：逻辑门图 $\rightarrow$ 真值表

要从给定电路生成真值表，我们只需对所有可能的输入组合求输出。

> **提示**：下面电路的真值表是什么？
>

![一位相等电路：a 和 b 的 AND 与 NOT a 和 NOT b 的 AND 并联，两个输出都送入一个 OR 门以输出 y，表示当两位匹配时 y 为高的逻辑。](https://notes.cs61c.org/content/sds-combinational-logic/images/compare-2-circuit.png)

*2 位比较模块的电路。*

>

真值表：

| a | b | y |
| :--: | :--- | :--- |
| 0 | 0 | 1 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 1 |

> **注**：显示解释
>
> * 上方 AND 门：仅当 `a` 和 `b` 都为 `1` 时，该门输出才为 `1`。
> * 下方 AND 门。由于输入前紧挨着两个 NOT 门，仅当 NOT `a` 和 NOT `b` 都为 `1`，即 `a` 和 `b` 都为 `0` 时，该门输出才为 `1`。[^not-nand]
> * OR 门。只要至少一个 AND 门为 `1`，输出 `y` 就为 `1`。
>
> [^not-nand]: 值得注意的是，该电路不是 NAND 门；证明留给你。我们建议用真值表写出来。

#### 2 位比较

经过一番思考，你可能已经意识到，这个组合逻辑电路可以描述为一个**比较**：接收两个输入，如果两个输入相等则返回 `1`，否则返回 `0`。我们在[后面的示例](#sec-compose-circuits)中使用了这一功能。[^compare-xor]

[^compare-xor]: 我们注意到，两个 AND 门的输出永远不会 _同时_ 为 `1`，因此我们本可以把 OR 门替换为 XOR 门。

### 组合电路：32 位比较器

我们想要一个**比较两个 32 位值**的电路；这个 32 位比较电路可用于我们的处理器中，为 RV32I 指令 `beq rs1 rs2 Label` 实现相等比较。

![块符号，A 和 B 的 32 位斜线总线从块顶部进入。该块产生单个输出 Z；块内部显示带下标 32 的等号和问号，表示组合逻辑检查是否相等。](https://notes.cs61c.org/content/sds-combinational-logic/images/compare-32-block.png)

*32 位比较电路。*

> **提示**：**模块化设计**的力量
>
> 32 位比较器的真值表太大，我们无法手工写出（它有 $2^{64}$ 行，对应 `A` 和 `B` 各位的每一种组合）。这意味着写出规范形式，更不用说据此构建电路，都是难以处理的。
>
> 如果真值表太大而无法构建，可以先定义较小的电路进行分解，然后用这些较小的电路块组合成较大的电路。这就是**模块化设计**的力量。

因此，我们希望使用在[之前的示例](#sec-compare-2)中构建的 2 位比较电路。我们将该电路表示为一个**组合逻辑块**，如下所示。这个块有助于抽象；每当你看到 fig-compare-2-block 中的块时，要知道它是用 fig-compare-2-circuit 中的电路实现的。

![矩形块，顶部有单比特输入 a 和 b，下方有输出 y。块内部有一个带下标 1 的等号和一个问号，表示检查是否相等的 1 位比较。](https://notes.cs61c.org/content/sds-combinational-logic/images/compare-2-block.png)

*按位比较电路；fig-compare-2-circuit 中神秘电路的块表示。*

作为对比，对于 32 位比较电路（fig-compare-32-block）：

* 值 `A` 是 32 位值，因为存在**线束**（导线用缺口标记）。类似地，值 `B` 是 32 位。
* 值 `z` 是 1 位值。

从功能上讲，仅当 `A` 的所有位都等于 `B` 的所有位时，`z` 才为 `1`。换句话说，我们可以执行 32 次按位比较，然后将它们进行与运算。因此，我们的比较块的底层电路如下：

![三十二个并行的一位相等块，成对输入为 a31 b31 到 a0 b0，全部送入一个输出为 z 的 32 输入与门。当每一对位都匹配时，输出 z 为高电平。](https://notes.cs61c.org/content/sds-combinational-logic/images/compare-32-circuit.png)

*32 位比较电路图，假设我们已经实现了按位比较电路。32 输入与门可以用 2 输入或 4 输入与门递归实现。*

## 总结

### 结论$\dots$

本讲的目标是构建组合逻辑块。我们可以用下图总结这种方法：

![包含三个气泡的图，描述组合逻辑的三种表示：真值表、布尔表达式和逻辑门图。这些表示之间用弯曲箭头连接，表示它们之间的转换。](https://notes.cs61c.org/content/sds-combinational-logic/#fig-cl-block-representation)

*fig-cl-block-representation 在[上一节](#sec-cl-practice)中。*

我们讨论了如何在这三种表示之间进行转换，正如示意图中的弧线所示。下面是一个总结：

* **真值表到布尔表达式。** 写出规范形式（积之和），然后按需进行代数化简。
* **布尔表达式到真值表。** 对所有输入组合求值表达式并记录输出值。
* **布尔表达式到逻辑门。** 使用 AND 门表示 AND 运算符，使用 OR 门表示 OR 运算符，使用非门表示 NOT 运算符。按照表达式的结构连接这些门。
* **逻辑门到布尔表达式。** 反转上述过程。
* **逻辑门到真值表。** 遍历所有输入组合并求输出。
* **真值表到逻辑门。** 先映射为布尔表达式，再映射为逻辑门。

在数字电子学中，通常需要根据输入得到某些输出，正如真值表所规定的那样。真值表直接映射为布尔表达式，而布尔表达式直接映射为逻辑门。然而，为了最小化实现电路所需的逻辑门数量，通常有必要化简冗长的布尔表达式。

我们可以使用布尔代数的九条关键定律来化简表达式：

![九条基本布尔代数定律表的转载，包含同一律、零律、幂等律、反演律、交换律、结合律、分配律、吸收律和德摩根性质的表达式。](https://notes.cs61c.org/content/sds-combinational-logic/#tab-boolean-laws)

*布尔代数定律（转载自[本节](#sec-boolean-algebra)的 tab-boolean-laws）。*

此外，我们有许多布尔函数，它们以布尔信号（0 或 1）为输入并输出布尔结果（0 或 1）。在设计数字系统时，布尔函数表示为逻辑门。常见逻辑门可在[本节](#sec-common-logic-gates)中找到

电路有两种基本类型：**组合逻辑**电路和状态元件。
组合逻辑电路只是在其相关的传播延迟之后根据输入发生变化。例如，如果一个 AND 门（如下图所示）的相关传播延迟为 2ps，其输出将根据其输入变化如下：

![左图描绘了一个二输入 AND 门，输入为 INPUT_A 和 INPUT_B，输出为低电平；右图显示了 a、b 和 output 的相关时序波形，展示 AND 行为，并在输入边沿后可见传播延迟。](https://notes.cs61c.org/content/sds-combinational-logic/images/SDS_Precheck_Disc8.png)

你应该注意到，这个 AND 门的输出总是在其输入变化后 2ps 才变化。
另一方面，**状态元件**即使在输入变化后也能记住其输入。状态元件根据时钟信号改变值。例如，上升沿触发的寄存器在时钟的上升沿（当时钟信号从 0 变为 1 时）采样其输入。

### 教材阅读

P&H A.3-A.6

### 补充参考

如果没有 John Wawrzynek 教授的 CS 61C 讲义，这些笔记将无法完成：

* [布尔讲义](../resources/boolean.pdf)

### 练习

检查你的知识！

#### 概念复习

**官方练习（先自己想一想，再展开解答对照）**

1. **判断正误**：简化布尔逻辑表达式不会影响硬件实现的性能。

<details>
<summary>官方解答</summary>

**错误**。实现相同逻辑的不同逻辑门排列可能具有不同的传播延迟，这会影响允许的时钟速度。

</details>

**官方练习（先自己想一想，再展开解答对照）**

2. **判断正误**：逻辑门越少，电路越快（假设每个逻辑门具有相同的传播延迟）。

<details>
<summary>官方解答</summary>

**错误**。一个具有更多并行逻辑门的宽电路，其延迟可能比只有少量逻辑门按顺序排列的电路更小。

</details>

**官方练习（先自己想一想，再展开解答对照）**

3. **判断题**：clock-to-q 和寄存器建立时间之和可能大于一个时钟周期。

<details>
<summary>官方解答</summary>

**错误**。如果寄存器彼此相连，这可能导致不稳定，因为寄存器输出在下一个上升沿之前可能尚未正确传播。

</details>

**官方练习（先自己想一想，再展开解答对照）**

4. **判断题**：每一种可能的组合逻辑电路都可以用 NOR 门的某种组合来表示。

<details>
<summary>官方解答</summary>

**正确**。NOR 可用于表示 AND、OR 和 NOT 门。因此，NOR 在功能上是完备的，可用于表示任何可能的布尔表达式，从而表示任何组合逻辑电路。

</details>

**官方练习（先自己想一想，再展开解答对照）**

5. **判断题**：两个状态元件之间最短的组合逻辑路径有助于确定电路频率和最小时钟周期。

<details>
<summary>官方解答</summary>

**错误**。最小时钟周期必须为每个组合逻辑延迟留出足够时间以在输出上稳定，因此频率取决于状态元件之间可能的最长组合逻辑延迟。

</details>

#### 短练习

**官方练习（先自己想一想，再展开解答对照）**

1. 为下列每个逻辑门标注其对应的布尔函数，并画出表示其输出的真值表：

![七个标准门符号排成一行：NOT、AND、OR、XOR、NAND、NOR 和 XNOR。](https://notes.cs61c.org/content/sds-combinational-logic/images/exercises-1-gates.png)

<details>
<summary>官方解答</summary>

**NOT、AND、OR、XOR、NAND、NOR、XNOR**

下面将每个布尔函数的输出合并到一张真值表中。左侧显示了输入 ${x}$ 和 ${y}$ 的所有可能组合，右侧显示了基于当前输入的布尔函数输出
| 输入 | NOT | AND | OR | XOR | NAND | NOR | XNOR |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| ${x}$ ${y}$ | $\bar{x}$ | ${x}\cdot{y}$ | ${x}+{y}$ | ${x}\oplus{y}$| $\overline{{x}\cdot{y}}$ | $\overline{{x}+{y}}$ | $\overline{{x}\oplus{y}}$ |
| 0  0 | 1 | 0 | 0 | 0 | 1 | 1 | 1 |
| 0  1 | 1 | 0 | 1 | 1 | 1 | 0 | 0 |
| 1  0 | 0 | 0 | 1 | 1 | 1 | 0 | 0 |
| 1  1 | 0 | 1 | 1 | 0 | 0 | 0 | 1 |

</details>