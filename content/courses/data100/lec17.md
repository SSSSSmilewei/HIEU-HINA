> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **注记——学习成果**
> * 用随机变量的分布定义随机变量
> * 计算随机变量的期望和方差
> * 熟悉伯努利和二项分布随机变量

在过去几节课中，我们研究了复杂性在影响模型性能中的作用。我们在模型复杂性的背景下考虑了两者之间的权衡：模型方差和训练误差。具体来说，在上一节课中我们讨论了正则化后的最优θ是以下内容：

$$ \hat{\theta} = \text{arg}\underset{\theta}{\text{min}}\  \textbf{Loss}(\theta, \text{data}) + \lambda\ \textbf{Regularizer}(\theta)$$

在这里，**损失**项确保模型**拟合数据**，而**正则化**项确保模型**不过于复杂**。$\lambda$项是正则化**超参数**，通过**交叉验证**进行调整，以防止模型对我们的数据**过拟合**。我们还有两个正则化选择：

- $L_1$（绝对）惩罚 $\rightarrow$ **Lasso 回归**
    - 允许**稀疏性**，我们可以丢弃不太有用的特征
- $L_2$（平方）惩罚 $\rightarrow$ **Ridge 回归**
    - 允许**稳健性**，权重会分散到更多特征上

目标是在**偏差**（过高导致欠拟合）和**方差**（过高导致过拟合）之间找到平衡。目前，我们的分析主要是定性的。我们已经认识到我们的模型复杂性选择需要在两者之间取得平衡，但我们尚未讨论*为什么*这个权衡会存在。

为了更好地理解这个权衡的起源，我们需要深入研究**随机变量**。关于概率的下一两节课笔记将是对我们建模工作的简短旁注，这样我们就可以建立理解这个所谓的**偏差-方差权衡**所需的概念。具体来说，我们将涵盖：

1. 随机变量：介绍随机变量，考虑期望、方差和协方差的概念
2. 估计量、偏差和方差：用随机变量重新表述模型方差和训练误差的观点，并利用这个新视角来研究我们的模型复杂性选择

我们将只学习足够多的概率论来帮助你理解它对建模的影响，但如果你想更进一步，请考虑学习Data 140、CS 70和/或EECS 126。

> **提示——Data 8复习**
> 回顾以下来自Data 8的概念：
>
> 1. 样本均值：随机样本的均值
> 2. **中心极限定理**：如果你用替换法抽取一个大型随机样本，则，无论总体分布如何，样本均值的概率分布
>
>     a. 近似正态分布
>
>     b. 以总体均值为中心
>
>     c. 具有 $SD = \frac{\text{population SD}}{\sqrt{\text{sample size}}}$

在Data 100中，我们希望理解以下各要素之间的更广泛关系：

- **总体参数**：描述总体某事物的数字
- **样本统计量**：在样本上计算的数字的估计

## 随机变量与分布

假设我们生成一组随机数据，就像从某个总体抽取的随机样本。**随机变量**是随机事件结果到数字的*函数*。

它*随机*是因为我们的样本是随机抽取的；它*可变*是因为其精确值取决于这个随机样本的产生方式。因此，我们随机变量的定义域（或输入）是样本空间中某个随机事件的**所有可能结果**，其值域（或输出）是实数直线。我们通常用大写字母表示随机变量，例如 $X$ 或 $Y$。相比之下，请注意常规变量通常用小写字母表示。有时我们也用大写字母表示矩阵（例如你的设计矩阵 $\mathbb{X}$），但我们将尽力清晰地使用这种记法。

为了说明这个（相当抽象的）定义的含义，让我们考虑以下示例：

### 示例：抛硬币

让我们正式定义一个公平的硬币投掷。一个公平的硬币可以落在正面（$H$）或反面（$T$），每个都有0.5的概率。有了这些可能的结果，我们可以定义一个随机变量 $X$为：

$$
X = \begin{cases}
      1, \text{if the coin lands heads} \\
      0, \text{if the coin lands tails} 
   \end{cases}
$$

$X$是一个函数，其定义域（或输入）为 $\{H, T\}$，值域（或输出）为 $\{1, 0\}$。在实践中，虽然我们不使用以下函数表示法，你可以将上述内容写为

$$X = \begin{cases}  X(H) = 1 \\ X(T) = 0 \end{cases}$$

### 示例：对 Data 100 学生抽样

假设我们从所有注册Data 100的学生中抽取一个大小为3的随机样本 $s$。

我们可以将随机变量 $Y$定义为样本中数据科学学生的数量。其定义域是所有可能的3个样本，值域是 $\{0, 1, 2, 3\}$。

![Illustration of the population (all Data 100 students) with data science students in blue. Different random samples can be taken where the number of data science students in the sample differs.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/probability_1/images/rv.png)

请注意，我们可以在数学表达式中使用随机变量来创建新的随机变量。

例如，让我们随机从讲座中抽取 3 名学生，并查看他们的期中考试成绩。设 $X_1$、$X_2$ 和 $X_3$ 分别代表每位学生的期中考试成绩。

我们可以利用这些随机变量创建一个新的随机变量 $Y$，它代表 3 个成绩的平均值： $Y = (X_1 + X_2 + X_3)/3$。

在创建这个随机变量的过程中，会产生几个问题：

- 我们能对 $Y$ 的分布说什么？
- 它如何依赖于 $X_1$、$X_2$ 和 $X_3$ 的分布？

但是，分布究竟是什么？让我们深入探讨！

### 分布

要定义任何随机变量 $X$，我们需要能够指定2个东西：

1. **可能的值**：随机变量所能取的值的集合。

    * **离散**：有限可列出的可能结果数量。例如，硬币投掷（正面或反面）可以描述为随机变量 $X_i \in \{0, 1\}$，其中 $X_i$ 是第 $i$ 次投掷。
    * **连续**：无限可列出的可能结果数量。例如，让 $Y_i$ 是一个随机变量，表示第 $i$ 次投掷中硬币在空中停留的秒数。

2. **概率**：随机变量取每个可能值的概率。
    - 每个概率应为 0 到 1（含）之间的实数 
    - 所有可能值的总概率应为 1。

如果 $X$ 是离散的（具有有限数量的可能值），则随机变量 $X$ 取值 $x$ 的概率由 $P(X=x)$ 给出，并且概率必须总和为 1： $\underset{\text{all } x}{\sum} P(X=x) = 1$，

我们经常使用 **概率分布表** 来展示这个。在硬币投掷示例中， $X$ 的概率分布表由下表给出。

| $x$ | $P(X=x)$ | 
| --- | -------- |
| 0 | $\frac{1}{2}$ | 
| 1 | $\frac{1}{2}$ |

如果 $X$ 是连续的，单个结果的概率为 0。这使得思考连续随机变量的结果范围而不是单个事件变得有意义——这正是分布类型变得重要的地方。

随机变量 $X$ 的分布完全定义了一个 RV（即描述了 100% 的总概率如何在 $X$ 的所有可能值之间分配）。有了 RV 的分布，你可以：

* 计算 RV 和其他派生变量的 *属性*（例如，均值、中位数、方差，…）
* *模拟* RV 的随机抽样（例如，投掷 100 个硬币，会发生什么？）
    * 使用 `np.random.choice()` 或 `df.sample()` 根据其分布随机选择 $X$ 的值

离散随机变量的理论分布也可以用直方图来表示，因为可能的取值有有限个。如果一个变量是连续的，也就是说它可以取无限多个值，我们可以用密度曲线来展示它的分布。

![Two plots are shown, one histogram and one a density curve.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/probability_1/images/discrete_continuous.png)

我们通常不知道（真实）分布，而是计算经验分布。如果我们掷硬币三次得到{H, H, T}，我们可能会问——硬币落地为正面的概率是多少？我们可以提出一个$\frac{2}{3}$的**经验估计**，尽管真实概率可能是$\frac{1}{2}$。

概率是面积。对于离散随机变量，*红色条形的面积* 表示离散随机变量 $X$ 落在这些值范围内的概率。对于连续随机变量，*曲线下的面积* 表示连续随机变量 $Y$ 落在这些值范围内的概率。

![Two plots are shown. On the left, the plot is titled Distribution of discrete random variable X and shows a histogram. On the right is the plot titled Distribution of continuous random variable Y and shows a density curve.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/probability_1/images/probability_areas.png)

如果我们把长条的总面积或密度曲线下的总面积加起来，应该得到100%，即1。连续随机变量更复杂（需要概率密度函数），所以请选Data 140这样的概率课学习更多内容。

一种常见的概率分布是伯努利分布，它是一个二元变量，取两个值：0或1。例如，

$$
X = \begin{cases}
      1, \text{if the coin lands heads} \\
      0, \text{if the coin lands tails} 
   \end{cases}
$$

伯努利分布**由p参数化**，即P(X=1)的概率，在下面的**概率表**中可以看到结果。请注意，我们使用记号**X ~ Bernoulli(p)** 表示随机变量**X**具有参数为p的伯努利分布。

| 结果 | 概率 |
| ------- | ----------- |
| 1 | p |
| 0 | 1-p |

为了完整地写出概率分布或显示直方图，当进行数据科学时会经常遇到一些常见的分布。这些分布由一些**参数**（括号内的数字）指定，它们是指定分布形状的常量。在记号方面， '~' 再次表示“具有…的概率分布”。

以下列出了这些常见分布：

**离散型：**

1. **伯努利**($p$)：如果 $X$ ~ Bernoulli($p$)，那么 $X$ 以概率 $p$ 取值1，以概率 $1 - p$ 取值0。伯努利随机变量也称为**“指示器”随机变量**。
2. **二项**($n$, $p$)：如果 $X$ ~ Binomial($n$, $p$)，那么 $X$ 计算 $n$ 个独立伯努利($p$)试验中1的个数。
3. **分类**($p_1, ..., p_k$)：$k$ 个类别，其中每个类别 $i$ 的概率为 $p_{i}$。

**连续型：**

1. **单位区间(0, 1)上的均匀**：在(0, 1)上密度为1，在其他地方为0。我们不会在这里过多讨论密度的含义，但直观上，这意味着在区间(0, 1)上取任何值的可能性是相等的。
2. **正态**($\mu$, $\sigma^2$)：概率密度由 $\frac{1}{\sqrt{2\pi\sigma^2}}e^{-\frac{(x-\mu)^2}{2\sigma^2}}$ 指定。这种钟形分布在数据中比较常见，部分原因是你在Data 8中看到的中心极限定理。

## 期望与方差

随机变量有几种描述方法。上面展示的方法——所有样本表 $s, X(s)$、分布表 $P(X=x)$ 和直方图——都是完整描述随机变量的定义。通常，使用一些数值摘要来描述随机变量比完全定义其分布更容易。这些数值摘要是刻画随机变量某些属性的数字。因为它们给出了变量如何倾向于行为的“摘要”，所以它们不是随机的。相反，将它们视为描述随机变量某个属性的静态数字。在 Data 100 中，我们将关注随机变量的期望和方差。

### 期望

**离散**随机变量 $X$ 的**期望**是 $X$ 中各值乘以相应概率的**加权平均**。计算期望有两种等价的方法：

1. 每次对一个*样本*应用权重：$\mathbb{E}[X] = \sum_{\text{all possible } s} X(s) P(s)$。
2. 每次对一个可能*取值*应用权重：$\mathbb{E}[X] = \sum_{x \in X} x \cdot P(X = x)$

后一种方法更常用，因为我们通常只给定分布，而非所有可能的样本。

连续随机变量 $X$ 的期望可以通过其概率密度函数 $f(x)$ 的积分得出：

$$\mathbb{E}[X] = \int_{-\infty}^{\infty} x \cdot f(x) dx$$

对于数据100课程，精确计算不在讨论范围之外。

我们想强调的是，**期望是一个数字，而不是一个随机变量**。期望是平均值的推广，并且它与随机变量具有相同的单位。它也是**概率分布直方图的重心**，这意味着如果我们多次模拟该变量，它就是**模拟值的长期平均值**。

#### 示例 1：抛硬币

回到我们的硬币投掷例子中，我们定义一个随机变量 $X$ 为：

$$
X = \begin{cases}
      1, \text{if the coin lands heads} \\
      0, \text{if the coin lands tails} 
   \end{cases}
$$

我们可以使用应用权重一次一个可能值的方法来计算其期望 $\mathbb{E}[X]$：

$$
\begin{aligned}
 \mathbb{E}[X] &= \sum_{x} x P(X=x) \\
 &= 1 * 0.5 + 0 * 0.5 \\
 &= 0.5
\end{aligned}
$$

请注意，$\mathbb{E}[X] = 0.5$不是 $X$的可能值；它是一个平均值。**X的期望不需要是X的可能值**。

#### 示例 2

考虑随机变量 $X$：

| $x$ | $P(X=x)$ | 
| --- | -------- |
| 3 | 0.1 | 
| 4 | 0.2 |
| 6 | 0.4 | 
| 8 | 0.3 |

为了计算它的期望值，

$$
\begin{aligned}
 \mathbb{E}[X] &= \sum_{x} x P(X=x) \\
 &= 3 * 0.1 + 4 * 0.2 + 6 * 0.4 + 8 * 0.3 \\
 &= 0.3 + 0.8 + 2.4 + 2.4 \\
 &= 5.9
\end{aligned}
$$

再次注意，$\mathbb{E}[X] = 5.9$不是 $X$ 的可能取值；它是平均值。**X 的期望值不需要是 X 的可能取值**。

### 方差

随机变量的**方差**是衡量其偶然误差的量度。它被定义为 $X$ 的期望值的**期望平方偏离量**。更简单地说，方差问的是：$X$ 通常比其平均值有多大变动，只是由于偶然？ $X$ 的分布的离散程度如何？

$$\text{Var}(X) = \mathbb{E}[(X-\mathbb{E}[X])^2]$$

方差的单位是 $X$ 的单位的平方。为了将其还原回正确的尺度，可以使用 $X$ 的标准差：$\text{SD}(X) = \sqrt{\text{Var}(X)}$

与期望类似，**方差和标准差是数字，不是随机变量**！方差帮助我们描述随机变量的**变异性**。它是**随机变量**与其**期望值**之间的**期望平方误差**。正如您很快会看到的，我们可以使用方差来帮助我们量化在使用样本 $X$ 估计**总体均值**时产生的**偶然误差**。

根据[切比雪夫不等式](https://www.inferentialthinking.com/chapters/14/2/Variability.html#Chebychev's-Bounds)（您在 Data 8 中看到的），无论 $X$ 的分布形状如何，绝大部分概率都落在“期望加上或减去几个标准差”的区间内。

如果我们展开平方并使用期望的性质，我们可以将方差重新表示为**方差的计算公式**。

$$\text{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2$$

当手工计算变量的方差时，这种形式通常更方便使用，在均方误差计算中也很有用，因为 $\mathbb{E}[X^2] = \text{Var}(X)$ 如果 $X$ 中心化且 $E(X)=0$。

> **tip — 证明**
> $$
> \begin{aligned}
>    \text{Var}(X) &= \mathbb{E}[(X-\mathbb{E}[X])^2] \\
>    &= \mathbb{E}[X^2 - 2\mathbb{E}[X]X + \mathbb{E}[X]^2] \\
>    &= \mathbb{E}[X^2] - 2 \mathbb{E}[X]\mathbb{E}[X] + \mathbb{E}(X)^2\\
>    &= \mathbb{E}[X^2] - (\mathbb{E}[X])^2
> \end{aligned}
> $$

我们如何计算 $\mathbb{E}[X^2]$？任何随机变量的函数也是随机变量。这意味着通过对 $X$ 取平方，我们创建了一个新的随机变量。要计算 $\mathbb{E}[X^2]$，我们可以简单地将我们的期望定义应用到随机变量 $X^2$ 上。

$$\mathbb{E}[X^2] = \sum_{x} x^2 P(X = x)$$ 

### 示例：掷骰子

设 $X$ 为单次公平骰子投掷的结果。 $X$ 是一个随机变量，定义为

$$
X = \begin{cases}
      \frac{1}{6}, \text{if } x \in \{1,2,3,4,5,6\} \\
      0, \text{otherwise} 
   \end{cases}
$$

> **caution — 期望 $\mathbb{E}[X]$ 是多少？**
> $$
> \begin{aligned}
>          \mathbb{E}[X] &= 1\big(\frac{1}{6}\big) + 2\big(\frac{1}{6}\big) + 3\big(\frac{1}{6}\big) + 4\big(\frac{1}{6}\big) + 5\big(\frac{1}{6}\big) + 6\big(\frac{1}{6}\big) \\
>          &= \big(\frac{1}{6}\big)( 1 + 2 + 3 + 4 + 5 + 6) \\
>          &= \frac{7}{2}
>       \end{aligned}
>       $$

> **caution — 方差 $\text{Var}(X)$ 是多少？**
> 使用方法 1（定义）：
>    $$
>    \begin{aligned}
>       \text{Var}(X) &= \big(\frac{1}{6}\big)((1 - \frac{7}{2})^2 + (2 - \frac{7}{2})^2 + (3 - \frac{7}{2})^2 + (4 - \frac{7}{2})^2 + (5 - \frac{7}{2})^2 + (6 - \frac{7}{2})^2) \\
>       &= \frac{35}{12}
>    \end{aligned}
>    $$
>
> 使用方法 2（性质）：
> $$\mathbb{E}[X^2] = \sum_{x} x^2 P(X = x) = \frac{91}{6}$$
> $$\text{Var}(X) = \frac{91}{6} - (\frac{7}{2})^2 = \frac{35}{12}$$

我们可以将到目前为止的讨论总结为下图。以下是描述随机变量的不同方式。

![A variable can be summarized by descriptions like a probability distribution or a histogram of sampled samples. It can also be summarized by properities like expectation, variance, skewness, kurtosis, and more.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/probability_1/images/exp_var_new2.png)

## 随机变量之和

通常，我们将同时处理多个随机变量。**随机变量的函数也是随机变量。** 如果你根据样本创建多个随机变量，那么这些随机变量的函数也是随机变量。

例如，如果 $X_1, X_2, ..., X_n$ 是随机变量，那么以下这些也是：

* $X_n^2$
* $\#\{i : X_i > 10\}$
* $\text{max}(X_1, X_2, ..., X_n)$
* $\frac{1}{n} \sum_{i=1}^n (X_i - c)^2$
* $\frac{1}{n} \sum_{i=1}^n X_i$

我们感兴趣的许多随机变量的函数（例如计数、均值）都涉及随机变量的和，所以让我们深入探讨随机变量和的性质。

### 期望的性质

我们通常不直接模拟完整的分布，而是直接计算期望和方差。回想期望的定义：$\mathbb{E}[X] = \sum_{\text{all possible}\ x} x P(X=x)$

从它可以推导出一些有用的性质：

1. **期望的线性性**。对于线性变换$aX+b$，其中$a$和$b$为常数，其期望是：

$$\mathbb{E}[aX+b] = aE[\mathbb{X}] + b$$

> **tip — 证明**
> $$
> \begin{aligned}
>         \mathbb{E}[aX+b] &= \sum_{x} (ax + b) P(X=x) \\
>         &= \sum_{x} (ax P(X=x) + bP(X=x)) \\
>         &= a\sum_{x}xP(X=x) + b\sum_{x}P(X=x)\\
>         &= a\mathbb{E}(X) + b * 1
> \end{aligned}
> $$

2. 期望在随机变量的和上也具有线性性。

$$\mathbb{E}[X+Y] = \mathbb{E}[X] + \mathbb{E}[Y]$$

> **tip — 证明**
> $$
> \begin{aligned}
>     \mathbb{E}[X+Y] &= \sum_{s} (X+Y)(s) P(s) \\
>     &= \sum_{s} (X(s)P(s) + Y(s)P(s)) \\
>     &= \sum_{s} X(s)P(s) + \sum_{s} Y(s)P(s)\\
>     &= \mathbb{E}[X] + \mathbb{E}[Y]
> \end{aligned}
> $$

3. 如果$g$是非线性函数，那么一般来说，
$$\mathbb{E}[g(X)] \neq g(\mathbb{E}[X])$$

例如，如果 $X$ 是 -1 或 1，概率相等，那么 $\mathbb{E}[X] = 0$，但是 $\mathbb{E}[X^2] = 1 \neq 0$。

利用这些性质，我们可以更好地理解从方差的原始定义到计算定义是如何得到的。

> **tip — 证明**
> $$
> \begin{aligned}
>    \text{Var}(X) &= \mathbb{E}[(X-\textcolor{blue}{\mathbb{E}[X]})^2] \hspace{2em} \text{Constants inside expectations are colored \textcolor{blue}{blue}} \\
>    &= \mathbb{E}[X^2 - \textcolor{blue}{2\mathbb{E}[X]}X + \textcolor{blue}{\mathbb{E}[X]}^2] \hspace{2em} \text{Expanding the square}\\
>    &= \mathbb{E}[X^2] - \mathbb{E}[\textcolor{blue}{2\mathbb{E}[X]}X] +\mathbb{E}[\textcolor{blue}{\mathbb{E}[X]}^2] \hspace{2em} \text{by Property 2}\\
>    &= \mathbb{E}[X^2] - 2 \mathbb{E}[X]\mathbb{E}[X] +\mathbb{E}[X]^2 \hspace{2em} \text{by Property 1}\\
>    &= \mathbb{E}[X^2] - 2 \mathbb{E}[X]^2 +\mathbb{E}[X]^2 \hspace{2em} \text{Algebra}\\
>    &= \mathbb{E}[X^2] - (\mathbb{E}[X])^2
> \end{aligned}
> $$

### 方差的性质

现在让我们来了解方差的性质。回想方差的定义：$\text{Var}(X) = \mathbb{E}[(X-\mathbb{E}[X])^2]$

结合期望的性质，我们可以推导出一些有用的性质：

1. 与期望不同，方差是*非线性*的。线性变换 $aX+b$ 的方差为：
$$\text{Var}(aX+b) = a^2 \text{Var}(X)$$

* 随之可得，$\text{SD}(aX+b) = |a| \text{SD}(X)$
* 这一性质的完整证明可以通过方差的定义得出。从直观上理解，$aX+b$ 先将变量 $X$ 缩放 $a$ 倍，再将 $X$ 的分布平移 $b$ 个单位。

> **tip — 证明**
> 我们知道 $\mathbb{E}[aX+b] = aE[\mathbb{X}] + b$
>
> 为了计算 $\text{Var}(aX+b)$，考虑到平移 $b$ 个单位不会改变离散程度，因此 $\text{Var}(aX+b) = \text{Var}(aX)$。
>
> 于是，
> $$
> \begin{aligned}
>     \text{Var}(aX+b) &= \text{Var}(aX) \\
>     &= \mathbb{E}[(aX)^2] - (\mathbb{E}[aX])^2 \\
>     &= \mathbb{E}[a^2 X^2] - (a\mathbb{E}[X])^2\\
>     &= a^2 (\mathbb{E}[X^2] - (\mathbb{E}[X])^2) \\
>     &= a^2 \text{Var}(X)
> \end{aligned}
> $$

* 将分布通过 $b$ 进行平移 *不会* 影响分布的 *扩散度*。因此，$\text{Var}(aX+b) = \text{Var}(aX)$。
* 将分布通过 $a$ 进行缩放 *会* 影响分布的扩散度。

![Three illustrations. First, the distribution of X. Then the distribution of 3X that is 3 times wider than the first. And then the distribution of 3X+5 that is now shifted to the right of the other two distributions.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/probability_1/images/transformation.png)

2. 随机变量之和的方差受随机变量间的（不）相关性影响。
$$\text{Var}(X + Y) = \text{Var}(X) + \text{Var}(Y) + 2\text{Cov}(X,Y)$$
$$\text{Var}(X + Y) = \text{Var}(X) + \text{Var}(Y) \qquad \text{if } X, Y \text{ independent}$$

> **tip — 证明**
> 和的方差会受到两个相加随机变量之间相依性的影响。让我们展开 $\text{Var}(X + Y)$ 的定义来一探究竟。
>
> 为简化数学推导，设 $\mu_x = \mathbb{E}[X]$ 且 $\mu_y = \mathbb{E}[Y]$。
>
> $$
> \begin{aligned}
> \text{Var}(X + Y) &= \mathbb{E}[(X+Y- \mathbb{E}(X+Y))^2] \\
> &= \mathbb{E}[((X - \mu_x) + (Y - \mu_y))^2] \\
> &= \mathbb{E}[(X - \mu_x)^2 + 2(X - \mu_x)(Y - \mu_y) + (Y - \mu_y)^2] \\
> &= \mathbb{E}[(X - \mu_x)^2] + \mathbb{E}[(Y - \mu_y)^2] + 2\mathbb{E}[(X - \mu_x)(Y - \mu_y)] \\
> &= \text{Var}(X) + \text{Var}(Y) + 2\mathbb{E}[(X - \mu_x)(Y - \mu_y)] \\
> &= \text{Var}(X) + \text{Var}(Y) + 2\text{Cov}(X,Y)
> \end{aligned}
> $$

### 示例：两个骰子

设 $X_1$ 和 $X_2$ 为两个骰子掷出的数字。假设 $X_1, X_2$ 是独立同分布的。

> **note — $2X_1$ 和 $X_1 + X_2$ 的期望相同吗？**
> 是的。
> $$\mathbb{E}(2X_1) = 2\mathbb{E}(X_1) = 2*3.5 = 7$$
>
> $$\mathbb{E}(X_1 + X_2) = \mathbb{E}(X_1) + \mathbb{E}(X_2) = 3.5 + 3.5 = 7$$

> **note — $2X_1$ 和 $X_1 + X_2$ 的方差相同吗？**
> 不同。请注意，$2X_1$ 是第一个骰子点数的两倍，这与将两个骰子的点数相加是*不同*的。
>
> $$ \text{Var}(2X_1) = 2^2\text{Var}(X) = 4\text{Var}(X_1)$$
>
> $$ \text{Var}(X_1 + X_2) = \text{Var}(X_1) + \text{Var}(X_2) + \text{Cov}(X_1, X_2) = 2\text{Var}(X_1)$$
>
> 请注意 $\text{Var}(X_1) = \text{Var}(X_2)$，并且由于 $X_1, X_2$ 相互独立，所以 $\text{Cov}(X_1, X_2) = 0$。

### 示例：伯努利分布（Bernoulli Distribution）

令 $X \sim \mathrm{Bernoulli}(p)$，其中 $X$ 以概率 $p$ 取值为 $1$，以概率 $1-p$ 取值为 $0$。

$X$ 的期望为

$$
\mathbb{E}[X] = 1 \cdot p + 0 \cdot (1-p) = p.
$$

这意味着，在多次重复试验中，伯努利随机变量的平均值接近 $p$。

要找出方差，首先要注意

$$
\mathbb{E}[X^2] = 1^2 \cdot p + 0^2 \cdot (1-p) = p.
$$

因此，

$$
\mathrm{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2 = p - p^2 = p(1-p).
$$

因此，伯努利随机变量的期望为 $p$，方差为 $p(1-p)$。当 $p$ 接近 $0$ 或 $1$ 时，方差最小，当 $p=0.5$ 时，方差最大。

### 示例：二项分布（Binomial Distribution）

令 $Y \sim \mathrm{Binomial}(n,p)$ 为 1。伯努利随机变量可以表示为独立 $n$ 个伯努利随机变量的和：

$$
Y=\sum_{i=1}^n X_i,
$$

其中每个 $X_i \sim \mathrm{Bernoulli}(p)$ 为 1。

利用期望的线性性质和 $\mathbb{E}[X_i]=p$ 为 0 的条件，我们得到

$$
\mathbb{E}[Y]
=\mathbb{E}\!\left[\sum_{i=1}^n X_i\right]
=\sum_{i=1}^n \mathbb{E}[X_i]
=np.
$$

由于 $X_i$ 是独立的，它们的方差相加，因此 $\mathrm{Var}(X_i)=p(1-p)$，从而有

$$
\mathrm{Var}(Y)
=\mathrm{Var}\!\left(\sum_{i=1}^n X_i\right)
=\sum_{i=1}^n \mathrm{Var}(X_i)
=np(1-p).
$$

因此，如果 $Y$ 是参数为 $n$ 和 $p$ 的二项随机变量，那么其期望是 $np$，其方差是 $np(1-p)$。

### 协方差与相关系数

我们将两个随机变量的 **协方差** 定义为期望的偏差乘积的期望。简而言之，协方差是方差对两个变量的推广：

$$\text{Cov}(X, X) = \mathbb{E}[(X - \mathbb{E}[X])^2] = \text{Var}(X)$$

$$\text{Cov}(X, Y) = \mathbb{E}[(X - \mathbb{E}[X])(Y - \mathbb{E}[Y])]$$

我们可以将协方差视为关联的度量。记住我们首次建立 SLR 时给出的相关性定义？

$$r(X, Y) = \mathbb{E}\left[\left(\frac{X-\mathbb{E}[X]}{\text{SD}(X)}\right)\left(\frac{Y-\mathbb{E}[Y]}{\text{SD}(Y)}\right)\right] = \frac{\text{Cov}(X, Y)}{\text{SD}(X)\text{SD}(Y)}$$

原来我们一直悄无声息地使用协方差！相关性（因此协方差）衡量$X$和$Y$之间的线性关系。

- 如果$X$和$Y$相关，那么知道$X$就能告诉你一些关于$Y$的信息。
- “$X$和$Y$不相关”等于“相关性和协方差等于0”
- **$X$和$Y$是独立的**，或者换句话说$\text{Cov}(X, Y) =0$和$r(X, Y) = 0$，因为知道$X$就不知道$Y$的任何信息
- 然而需要注意的是，对立面并不总是成立：**$X$和$Y$可能不相关**（有$\text{Cov}(X, Y) = r(X, Y) = 0$）**但不独立**。

### 相等 vs. 同分布 vs. 独立同分布（i.i.d）

假设我们有两个随机变量$X$和$Y$：

* $X$和$Y$**相等**，当且仅当对于每个样本$X(s) = Y(s)$，$s$都成立。不管抽取的样本是什么，$X$总是等于$Y$。
* $X$和$Y$**同分布**，当且仅当$X$的分布等于$Y$的分布。我们说“$X$和$Y$在分布上相等。”也就是说，$X$和$Y$取相同的可能值集合，每个可能值出现的概率相同。在任意特定样本$s$上，同分布的变量不一定取相同的值。如果$X = Y$，那么$X$和$Y$同分布；但对立面不成立（例如：$Y = 7 - X$，$X$是骰子）
* $X$和$Y$是**独立同分布（i.i.d）**，当且仅当
    1. 变量同分布。
    2. 知道一个变量的结果不影响我们对另一个变量结果的信念。

注意，在Data 100课程中，你永远不需要证明随机变量是i.i.d。

现在让我们来看一个例子。设$X_1$和$X_2$是两个公平骰子点数。$X_1$和$X_2$是i.i.d，所以$X_1$和$X_2$有相同的分布。但是和$Y = X_1 + X_1 = 2X_1$和$Z=X_1+X_2$有不同的分布，但期望相同（7）。

![Distributions of Y and Z.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/probability_1/images/yz_distribution.png)

然而，查看图表并通过模拟运行，我们可以看到左侧分布（$Y = 2X_1$）具有更大的方差。

![Y and Z have the same expectation, but Y has a greater variance and standard deviation.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/probability_1/images/yz.png)

### 总结

* 设 $X$ 为具有分布 $P(X=x)$ 的随机变量。
    * $\mathbb{E}[X] = \sum_{x} x P(X=x)$
    * $\text{Var}(X) = \mathbb{E}[(X-\mathbb{E}[X])^2] = \mathbb{E}[X^2] - (\mathbb{E}[X])^2$
* 设 $a$ 和 $b$ 为标量值。
    * $\mathbb{E}[aX+b] = aE[\mathbb{X}] + b$
    * $\text{Var}(aX+b) = a^2 \text{Var}(X)$
* 设 $Y$ 为另一个随机变量。
    * $\mathbb{E}[X+Y] = \mathbb{E}[X] + \mathbb{E}[Y]$
    * $\text{Var}(X + Y) = \text{Var}(X) + \text{Var}(Y) + 2\text{Cov}(X,Y)$

请注意，如果 $X$ 和 $Y$ 独立，则 $\text{Cov}(X,Y)$ 将等于 0。
