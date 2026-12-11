> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

# Probability Review

数据科学中的许多基本方面，包括数据设计，依赖于不确定现象。概率定律允许我们量化这种不确定性。在本节中，我们将为本课程快速回顾重要的概率概念。

假设我们掷两枚硬币，一面标有“正面”（$H$），另一面标有“反面”（$T$）。我们将掷硬币并观察结果的动作称为**实验**。**样本空间**$\Omega$由实验的所有可能结果组成。在这个实验中，我们的样本空间包含以下结果：$\Omega = \{HH, HT, TH, TT\}$。

**事件**是样本空间的任意子集。例如，对于掷硬币实验，“一个反面和一个正面”是一个事件。该事件由$\{HT, TH\}$结果组成。我们使用记号$P(\text{event})$来表示事件发生的概率，在这种情况下为$P(\text{one heads and one tails})$。

## Probability of Events

在本课程中，我们通常处理每个结果发生概率相等的样本空间。这些空间具有简单的概率计算。事件发生的概率等于事件中结果的比例，或者事件中结果的数量除以样本空间中结果的总数量：

$$
\begin{aligned}
P(\text{event})
&= \frac{\text{# of outcomes in event}}{\text{# of all possible outcomes}} \\
&= \text{proportion of outcomes in event} \\
\end{aligned}
$$

在掷硬币实验中，事件$\{HH, HT, TH, TT\}$发生概率均等。要计算$P(\text{one heads and one tails})$，我们看到事件中有两个结果，总共有四个结果：

$$
\begin{aligned}
P(\text{one heads and one tails}) = \frac{2}{4} = \frac{1}{2}
\end{aligned}
$$

概率有三个基本公理：

1. 一个事件的概率是一个介于0和1之间的实数：$0 \leq P(\text{event}) \leq 1$。
2. 整个样本空间的概率是1：$P(\Omega) = 1$。

第三个公理涉及互斥事件。

## A or B

我们经常想计算事件 $A$ *或* 事件 $B$ 发生的概率。例如，民调机构可能想知道随机选择的美国公民是17岁或18岁的概率。

我们声明，事件是**互斥**的，当且仅当其中至多一个能发生。如果 $A$ 是我们选择一个 17 岁的这件事，并且 $B$ 是我们选择一个 18 岁的这件事，那么 $A$ 和 $B$ 是互斥的，因为一个人不可能同时既是 17 岁又是 18 岁。

概率 $P(A \cup B)$ 发生于 $A$ 或 $B$ 在 $A$ 和 $B$ 互斥时可简单计算：

$$
\begin{aligned}
P(A \cup B) = P(A) + P(B)
\end{aligned}
$$

这是概率的第三个公理，加法法则。

在[2010年人口普查][census]中，美国公民中有1.4%为17岁，1.5%为18岁。因此，对于2010年随机选择的美国公民，A 和 B 是互斥事件， $P(A) = 0.014$ 和 $P(B) = 0.015$，由此 P(A \cup B) = P(A) + P(B) = 0.029 。

[census]: https://factfinder.census.gov/faces/tableservices/jsf/pages/productview.xhtml?pid=DEC_10_SF1_QTP2&prodType=table

为了理解这个法则，考虑以下来自[Prob 140教材][prob140]的文氏图：

![addition_venn](http://prob140.org/textbook/_images/01_Addition_7_0.png)

[prob140]: http://prob140.org/textbook/content/Chapter_02/01_Addition.html

当事件 $A$ 和 $B$ 是互斥的时，没有结果同时出现在 $A$ 和 $B$ 中。因此，如果 $A$ 有5种可能的结果而 $B$ 有4种可能的结果，我们就知道事件 $A \cup B$ 有9种可能的结果。

不幸的是，当$A$和$B$不是互斥事件时，简单加法法则不适用。假设我们想计算在两次硬币投掷中，正好一次为正面或正好一次为反面的概率。

如果 $A$ 是恰好出现一个正面的事件，$P(A) = \frac{2}{4}$ 由于 $A$ 包含的结局为 $\{ HT, TH \}$，总共有四种结局。如果 $B$ 是恰好出现一个反面的事件，$P(B) = \frac{2}{4}$ 由于 $B$ 包含的结局为 $\{ HT, TH \}$。然而，事件 $A \cup B$ 只包含两个结局，因为在 $A$ 和 $B$ 中结局是相同的： $P(A \cup B) = \frac{1}{2} $。盲目应用加法规则会得到不正确的结论。有在 $A$ 和 $B$ 中都出现的结局；将 $A$ 和 $B$ 的结局数相加会将它们重复计算。在下面的图片中，我们说明了 Venn 图的重叠区域被两次着色的事实，一次由 $A$ 着色，一次由 $B$ 着色。

![AB_overlap](http://prob140.org/textbook/_images/01_Bounding_the_Chance_of_a_Union_4_0.png)

为了补偿这种重叠，我们需要减去同时发生$P(A \cap B)$和$A$的概率$B$。要计算两个非互斥事件中任一事件发生的概率，我们使用以下公式：

$$
\begin{aligned}
P(A \cup B) = P(A) + P(B) - P(A \cap B)
\end{aligned}
$$

注意，当$A$和$B$是互斥事件时，$ P(A \cap B) = 0 $，该方程简化为上面的加法规则。

## A and B

我们还经常希望计算事件$A$和$B$同时发生的确切概率。假设我们有一个只有三个学生的班级，我们将其标记为$X$、$Y$和$Z$。从不放回地抽取样本大小为2的概率是什么，结果为$Y$，然后$X$？

计算这个概率的一个简单方法是枚举整个结果空间：

$$
\begin{aligned}
\Omega = \{ XY, XZ, YX, YZ, ZX, ZY \}
\end{aligned}
$$

因为我们的这个事件只包含一个结果：

$$
\begin{aligned}
P(YX) = \frac{1}{6}
\end{aligned}
$$

我们也可以通过注意到这个事件可以分解为两个连续发生的事件来计算这个概率：即抽取$Y$作为第一个学生的事件，然后抽取$X$的事件（在抽取了$Y$之后）。

由于结果空间中包含三个结果（$X$、$Y$和$Z$），我们的这个事件只包含一个，所以抽取$Y$作为第一个学生的概率是 $ \frac{1}{3} $ 。

在抽取了$Y$之后，第二个事件的可能结果空间只包含 $ \{ X, Z \} $ 。因此，抽取$X$作为第二个学生的概率是 $ \frac{1}{2} $ 。这个概率被称为在抽取了$Y$作为第一个学生之后抽取$X$作为第二个学生的条件概率。我们使用$P(B | A)$这个记号来描述在事件$A$发生的情况下，事件$B$发生的条件概率。

现在观察到：

$$
\begin{aligned}
P(YX) &= \frac{1}{6} \\
&= \frac{1}{3} \cdot \frac{1}{2} \\
&= P(\text{Y first}) * P(\text{X second} | \text{Y first})
\end{aligned}
$$

对于任意事件 $A$ 和 $B$，两个事件 $A$ 和 $B$ 同时发生的概率为：

$$
\begin{aligned}
P(AB) = P(A) P(B | A)
\end{aligned}
$$

在某些情况下，两个事件可能是独立的。也就是说，$B$发生的概率在$A$发生后不会改变。例如，掷骰子出现6的概率不会影响下一次骰子掷出5的概率。如果$A$和$B$是独立的，$ P(B | A) = P(B) $。这简化了我们的乘法规则：

$$
\begin{aligned}
P(AB) = P(A)P(B) \qquad \text{For independent $A$ and $B$}
\end{aligned}
$$

尽管这个简化对于计算来说极其方便，但许多现实世界的事件即使在初看时关系不明显，也不是独立的。例如，随机选择的美国公民年龄超过90岁的事件与公民为男性的事件不独立——已知某人年龄超过90岁，他成为女性的可能性几乎是成为男性的两倍。

作为数据科学家，我们必须非常仔细地检查独立性的假设！2008年美国的住房崩盘本可以避免，如果银行家不假设不同城市住房市场彼此独立移动的话（[链接到经济学家文章][housing]）。

[housing]: https://www.economist.com/schools-brief/2013/09/07/crash-course
