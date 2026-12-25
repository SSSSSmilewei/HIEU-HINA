> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **笔记 — 学习成果**
> * 将向量参数与 $\theta$ 之间的线性性进行定义。
> * 理解使用矩阵记法来表示多元线性回归。
> * 将普通最小二乘解释为残差向量的范数的最小化。
> * 计算多元线性回归的性能指标。
> * 使用 `scikit-learn` 来拟合模型和做出预测。

我们已经花了多节讲座探索了如何构建有效的模型——我们引入了简单线性回归和常数模型，选择了适合建模任务的损失函数，并应用了变换来改善线性拟合。

在此过程中，我们考虑了单特征（$\hat{y}_i = \theta_0 + \theta_1 x_i$）或零特征（$\hat{y}_i = \theta_0$）的模型。作为数据科学家，我们通常能够访问包含*很多*特征的数据集。为了构建尽可能最佳的模型，将我们所有的变量都作为模型的输入会很有帮助，而不仅仅是一个。在今天的讲座中，我们将引入**多元线性回归**作为将多个特征纳入模型的框架。我们还将学习如何加速建模过程——具体来说，我们将看到线性代数如何为我们提供一组强大的工具来理解模型性能。

## OLS 问题的形式化表述

### 多元线性回归

多元线性回归是简单线性回归的扩展，它为模型添加了额外特征。多元线性回归模型的形式为：

$$
\hat{y} = \theta_0\:+\:\theta_1x_{1}\:+\:\theta_2 x_{2}\:+\:...\:+\:\theta_p x_{p}
$$

我们对 $y$、$\hat{y}$ 的预测值是单个**观测值**（特征）$x_i$ 和参数 $\theta_i$ 的线性组合。

$$
\vec{x} = \begin{bmatrix} x_1 \\ \vdots \\ x_p \end{bmatrix} \quad\rightarrow\quad \begin{bmatrix} \theta_0 \\ \theta_1 \\ \vdots \\ \theta_p \end{bmatrix} \quad\rightarrow\quad \hat{y}
$$

作为例子，你可以预测猫的年龄$\hat{y}$为两个特征的线性模型：长度$x_1$和体重$x_2$。这将为我们提供以下方程

$$
\hat{y} = \theta_0 + \theta_1x_1 + \theta_2x_2
$$

其中$\theta_0$是截距，$\theta_1$是长度的参数，$\theta_2$是重量的参数。

我们可以进一步探索这个想法，通过查看一个包含2018-19 NBA赛季每个球员的聚合数据的样本，该数据集从[Kaggle](https://www.kaggle.com/schmadam97/nba-regular-season-stats-20182019)下载。

```python
import polars as pl
import seaborn as sns
import numpy as np

nba = pl.read_csv('data/nba18-19.csv')
```

```python
nba.head(5)
```

```
shape: (5, 30)
┌─────┬────────────────────────┬─────┬─────┬───┬─────┬─────┬─────┬──────┐
│ Rk  ┆ Player                 ┆ Pos ┆ Age ┆ … ┆ BLK ┆ TOV ┆ PF  ┆ PTS  │
│ --- ┆ ---                    ┆ --- ┆ --- ┆   ┆ --- ┆ --- ┆ --- ┆ ---  │
│ i64 ┆ str                    ┆ str ┆ i64 ┆   ┆ f64 ┆ f64 ┆ f64 ┆ f64  │
╞═════╪════════════════════════╪═════╪═════╪═══╪═════╪═════╪═════╪══════╡
│ 1   ┆ Álex Abrines\abrinal01 ┆ SG  ┆ 25  ┆ … ┆ 0.2 ┆ 0.5 ┆ 1.7 ┆ 5.3  │
│ 2   ┆ Quincy Acy\acyqu01     ┆ PF  ┆ 28  ┆ … ┆ 0.4 ┆ 0.4 ┆ 2.4 ┆ 1.7  │
│ 3   ┆ Jaylen Adams\adamsja01 ┆ PG  ┆ 22  ┆ … ┆ 0.1 ┆ 0.8 ┆ 1.3 ┆ 3.2  │
│ 4   ┆ Steven Adams\adamsst01 ┆ C   ┆ 25  ┆ … ┆ 1.0 ┆ 1.7 ┆ 2.6 ┆ 13.9 │
│ 5   ┆ Bam Adebayo\adebaba01  ┆ C   ┆ 21  ┆ … ┆ 0.8 ┆ 1.5 ┆ 2.5 ┆ 8.9  │
└─────┴────────────────────────┴─────┴─────┴───┴─────┴─────┴─────┴──────┘
```

假设我们有兴趣预测一名运动员在本赛季篮球比赛中得分的数量（`PTS`）。

假设我们想通过使用球员的一些特征或**特征**来拟合线性模型。具体来说，我们将专注于投篮命中、助攻和三分球出手次数。

* `FG`，平均每场比赛投中的（2分）球数
* `AST`，平均每场比赛助攻数
* `3PA`，平均每场比赛三分球出手数

```python
nba.select(pl.col('FG'), pl.col('AST'), pl.col('3PA'), pl.col('PTS')).head()
```

```
shape: (5, 4)
┌─────┬─────┬─────┬──────┐
│ FG  ┆ AST ┆ 3PA ┆ PTS  │
│ --- ┆ --- ┆ --- ┆ ---  │
│ f64 ┆ f64 ┆ f64 ┆ f64  │
╞═════╪═════╪═════╪══════╡
│ 1.8 ┆ 0.6 ┆ 4.1 ┆ 5.3  │
│ 0.4 ┆ 0.8 ┆ 1.5 ┆ 1.7  │
│ 1.1 ┆ 1.9 ┆ 2.2 ┆ 3.2  │
│ 6.0 ┆ 1.6 ┆ 0.0 ┆ 13.9 │
│ 3.4 ┆ 2.2 ┆ 0.2 ┆ 8.9  │
└─────┴─────┴─────┴──────┘
```

因为我们现在处理的是许多参数值，我们已经将它们全部收集到一个**参数向量**中，维度为 $(p+1) \times 1$，以保持整洁。记住 $p$ 表示我们拥有的特征数量（在本例中为3）。

$$
\theta = \begin{bmatrix}
           \theta_{0} \\
           \theta_{1} \\
           \vdots \\
           \theta_{p}
         \end{bmatrix}
$$

我们在这里使用两个向量：表示观测数据的行向量，以及包含模型参数的列向量。多元线性回归模型等价于观测向量和参数向量的点（标量）积。

$$
\begin{aligned}
[1,\:x_{1},\:x_{2},\:x_{3},\:...,\:x_{p}] \theta \quad&=\quad [1,\:x_{1},\:x_{2},\:x_{3},\:...,\:x_{p}] \begin{bmatrix}
           \theta_{0} \\
           \theta_{1} \\
           \vdots \\
           \theta_{p}
         \end{bmatrix} \\
\\
&=\quad \theta_0\:+\:\theta_1x_{1}\:+\:\theta_2 x_{2}\:+\:...\:+\:\theta_p x_{p}
\end{aligned}
$$

注意我们已经在观测向量中插入了1作为第一个值。在计算点积时，这个1将与$\theta_0$相乘，得到回归模型的截距。我们将这个1条目称为**截距**或**偏置**项。

既然这里有三个特征，我们可以将这个模型表示为：

$$\hat{y} = \theta_0\:+\:\theta_1x_{1}\:+\:\theta_2 x_{2}\:+\:\theta_3 x_{3}$$

我们的特征由$x_1$（`FG`）、$x_2$（`AST`）和$x_3$（`3PA`）表示，每个特征都有相应的参数$\theta_1$、$\theta_2$和$\theta_3$。

在统计学中，这个模型+损失被称为**普通最小二乘（OLS）**。OLS的解是参数$\hat{\theta}$的最小化损失，也称为**最小二乘估计量**。

### 从单个特征到多个特征

在前一章节中，我们处理了简单线性回归（SLR）模型$\hat{y} = \theta_0 + \theta_1x$和实际观测$y$。我们可以将对应这个模型的数据集表示如下：

$$
\begin{array}{c}
\begin{array}{cc} \,x  & \quad  \!\!\!y \end{array} \\
\boxed{
\begin{array}{c|c}
x_1 & y_1 \\
\hline
x_2 & y_2 \\
\hline
\vdots & \vdots \\
\hline
x_n & y_n
\end{array}
}
\end{array}
\quad\rightarrow\quad
\begin{array}{c}
\begin{array}{cc} \mathbf{FG}  &  \mathbf{PTS} \end{array} \\
\boxed{
\begin{array}{c|c}
1.8\,\, & \enspace5.3 \\
\hline
0.4\,\, & \enspace1.7 \\
\hline
1.1\,\, & \enspace3.2 \\
\hline
6.0\,\, & 13.9 \\
\hline
3.4\,\, & \enspace8.9 \\
\hline
\vdots & \vdots \\
\end{array}
}
\end{array}
$$

我们还与常数模型 $\hat{y} = \theta$ 以及实际观测值 $y$ 合作过。对于这个模型对应的数据集，我们甚至可以更简单地表示它，因为没有要考虑的特征数据：

$$
\begin{array}{c}
y \\
\boxed{
\begin{array}{c}
y_1 \\
\hline
y_2 \\
\hline
\vdots \\
\hline
y_n
\end{array}
}
\end{array}
\quad\rightarrow\quad
\begin{array}{c}
\mathbf{PTS} \\
\boxed{
\begin{array}{c}
\,\,5.3 \\
\hline
\,\,1.7 \\
\hline
\,\,3.2 \\
\hline
\!13.9 \\
\hline
\,\,8.9 \\
\hline
\vdots \\
\end{array}
}
\end{array}
$$

因此，我们可以对我们的新多元回归模型使用类似的表示：

$$
\begin{array}{c}
\begin{array}{ccccc} 
x_{:,1} & \enspace\!\!\! x_{:,2} & \quad & \,\, x_{:,p} & \,\, y
\end{array} \\
\boxed{
\begin{array}{c|c|c|c|c}
x_{11} & x_{12} & \cdots & x_{1p} & y_1 \\
\hline
x_{21} & x_{22} & \cdots & x_{2p} & y_2 \\
\hline
\vdots & \vdots & \ddots & \vdots & \vdots \\
\hline
x_{n1} & x_{n2} & \cdots & x_{np} & y_n
\end{array}
}
\end{array}
\quad\rightarrow\quad
\begin{array}{c}
\begin{array}{cccc} \,\,\mathbf{FG}  &  \mathbf{AST} & \!\!\mathbf{3PA} & \!\!\mathbf{PTS} \end{array} \\
\boxed{
\begin{array}{c|c|c|c}
1.8\,\, & \enspace0.6 \,\, & \,4.1 \, & \enspace5.3 \\
\hline
0.4\,\, & \enspace0.8 \,\, & \,1.5 \, & \enspace1.7 \\
\hline
1.1\,\, & \enspace1.9 \,\, & \,2.2 \, & \enspace3.2 \\
\hline
6.0\,\, & \enspace1.6 \,\, & \,0.0 \, & 13.9 \\
\hline
3.4\,\, & \enspace2.2 \,\, & \,0.2 \, & \enspace8.9 \\
\hline
\vdots & \vdots & \vdots & \vdots \\
\end{array}
}
\end{array}
$$

从这里，我们可以只提取第一行，以获得第一个观测值 $\{x_{11}, x_{12}, \cdots, x_{1p}, y_1\}$。同样，我们可以只提取第二列 $\{x_{12}, x_{22}, \cdots, x_{n2}\}$，以获得第二个特征。

回想一下，这是我们用于多元线性回归的模型：

$$
\hat{y} = \theta_0\:+\:\theta_1x_{1}\:+\:\theta_2 x_{2}\:+\:...\:+\:\theta_p x_{p}
$$

我们可以将我们所有的预测$\hat{y}_i$写成这样：

$$
\begin{cases}
\hat{y}_1 = \theta_0 + \theta_1 x_{11} + \theta_2 x_{12} + \cdots + \theta_p x_{1p} \\
\hat{y}_2 = \theta_0 + \theta_1 x_{21} + \theta_2 x_{22} + \cdots + \theta_p x_{2p} \\
\vdots \\
\hat{y}_n = \theta_0 + \theta_1 x_{n1} + \theta_2 x_{n2} + \cdots + \theta_p x_{np}
\end{cases}
$$

### 线性代数方法

> **tip — 线性代数回顾：线性性**
> 如果一个表达式是参数集合 $\theta$ 中各元素的线性组合，则称该表达式**关于 $\theta$ 呈线性（linear in $\theta$）**。检验线性性的一个好方法，是看表达式能否拆分为两项的矩阵乘积——一项是**包含 $\theta$ 的向量**，另一项是**不涉及 $\theta$ 的矩阵或向量**。
>
> 例如，考虑向量 $\theta = [\theta_0, \theta_1, \theta_2]$
>
> * $\hat{y} = \theta_0 + 2\theta_1 + 3\theta_2$ 关于 $\theta$ 呈线性，我们可以将其拆分为两项的矩阵乘积：
>
> $$\hat{y} = \begin{bmatrix} 1 \space 2 \space 3 \end{bmatrix} \begin{bmatrix} \theta_0 \\ \theta_1 \\ \theta_2 \end{bmatrix}$$
>
> * $\hat{y} = \theta_0\theta_1 + 2\theta_1^2 + 3log(\theta_2)$ 关于 $\theta$ *不是*线性的，因为 $\theta_1$ 项带有平方，且 $\theta_2$ 项取了对数。我们无法将其拆分为两项的矩阵乘积。

> **tip — 线性代数回顾：向量点积**
> **点积（dot product，又称内积）**是一种向量运算，它：
>
> * 只能对两个**长度相同**的向量执行
> * 将两个向量对应位置元素的乘积相加
> * 返回单个数值
>
> 例如，设
>
> $$
> \begin{aligned}
> \vec{u} = \begin{bmatrix}1 \\ 2 \\ 3\end{bmatrix}, \vec{v} = \begin{bmatrix}1 \\ 1 \\ 1\end{bmatrix}
> \end{aligned}
> $$
>
> $\vec{u}$ 与 $\vec{v}$ 之间的点积为
>
> $$
> \begin{aligned}
> \vec{u} \cdot \vec{v} &= \vec{u}^T \vec{v} = \vec{v}^T \vec{u} \\
>   &= 1 \cdot 1 + 2 \cdot 1 + 3 \cdot 1 \\ 
>   &= 6
> \end{aligned}
> $$
>
> 虽然不在本课程考核范围内，但请注意我们也可以从几何角度理解点积：
>
> * 它是三个量的乘积：两个向量各自的**模长（大小）**，以及它们之间夹角的**余弦值**：$\vec{u} \cdot \vec{v} = ||\vec{u}|| \cdot ||\vec{v}|| \cdot {cos \theta}$

我们现在知道如何从多个观测特征生成单个预测。数据科学家通常要处理大规模问题 —— 也就是说，他们希望构建能够一次性生成许多预测的模型。我们之前引入的向量符号给了我们一个提示，说明如何用线性代数的工具来加快多元线性回归的速度。

让我们想想如何应用我们上面所做的事情。为了适应我们考虑多个特征变量，我们的符号将略有调整。每个观测现在可以被视为一个带有每个$p$特征条目的行向量。

![Explanation for notation: x_i_j is the ith observation with the jth feature.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/ols/images/observation.png)

为了从数据中的*第一个*观测预测，我们取参数向量与*第一个*观测向量的点积。为了从*第二个*观测预测，我们会重复这个过程来找到参数向量与*第二个*观测向量的点积。如果我们想要为数据集中的每个观测找到模型预测，我们会为数据中的所有 $n$ 观测重复这个过程。

$$
\begin{cases}
\hat{y}_1 = x_1^T\theta \enspace \text{,} \quad \text{where} \enspace x_1^T = \begin{bmatrix} 1 & x_{11} & x_{12} & \cdots & x_{1p} \end{bmatrix} \text{ is datapoint/observation 1}\\
\hat{y}_2 = x_2^T\theta \enspace \text{,} \quad \text{where} \enspace x_2^T = \begin{bmatrix} 1 & x_{21} & x_{22} & \cdots & x_{2p} \end{bmatrix} \text{ is datapoint/observation 2}\\
\vdots \\
\hat{y}_n = x_n^T\theta \enspace \text{,} \quad \text{where} \enspace x_n^T = \begin{bmatrix} 1 & x_{n1} & x_{n2} & \cdots & x_{np} \end{bmatrix} \text{ is datapoint/observation n}\\
\end{cases}
$$

展开我们的转置向量，我们得到以下内容：

$$
\hat{y}_1 = [1,\:x_{11},\:x_{12},\:x_{13},\:...,\:x_{1p}] \theta \\
\hat{y}_2 = [1,\:x_{21},\:x_{22},\:x_{23},\:...,\:x_{2p}] \theta \\
\vdots \\
\hat{y}_n = [1,\:x_{n1},\:x_{n2},\:x_{n3},\:...,\:x_{np}] \theta
$$

我们然后可以对我们的 $\hat{y}$ 预测值 $\theta$ 和参数值进行向量化。我们会保留 $n$ 行向量，每个向量的维度为 $p + 1$。

$$
\begin{bmatrix}
\hat{y}_1 \\
\\
\hat{y}_2 \\
\\
\vdots \\
\\
\hat{y}_n
\end{bmatrix}
{\Huge =} \enspace
\begin{matrix}
\begin{bmatrix} 1 & x_{11} & x_{12} & \dots & x_{1p} \end{bmatrix} \\
\\
\begin{bmatrix} 1 & x_{21} & x_{22} & \dots & x_{2p} \end{bmatrix} \\
\\
\vdots \\
\\
\begin{bmatrix} 1 & x_{n1} & x_{n2} & \dots & x_{np} \end{bmatrix}
\end{matrix}
\enspace {\Huge \theta}
$$

我们可以将所有我们的 $x_i^T$ 行向量收集到一个单一矩阵中。

$$
\begin{bmatrix}
\hat{y}_1 \\
\\
\hat{y}_2 \\
\\
\vdots \\
\\
\hat{y}_n
\end{bmatrix}
{\Huge =} \enspace
\begin{bmatrix}
1 & x_{11} & x_{12} & \cdots & x_{1p} \\
\\
1 & x_{21} & x_{22} & \cdots & x_{2p} \\
\vdots & \vdots & \ddots & \vdots \\
\\
1 & x_{n1} & x_{n2} & \cdots & x_{np}
\end{bmatrix}
\enspace {\Huge \theta}
$$

简要扩展我们的参数向量$\theta$，我们可以看出我们的预测采取以下形式：

$$
\begin{bmatrix}
\hat{y}_1 \\
\\
\hat{y}_2 \\
\\
\vdots \\
\\
\hat{y}_n
\end{bmatrix}
{\Huge =} \enspace
\begin{bmatrix}
1 & x_{11} & x_{12} & \cdots & x_{1p} \\
\\
1 & x_{21} & x_{22} & \cdots & x_{2p} \\
\\
\vdots & \vdots & \ddots & \vdots \\
\\
1 & x_{n1} & x_{n2} & \cdots & x_{np}
\end{bmatrix}
\enspace
\begin{bmatrix}
\theta_0 \\
\\
\theta_1 \\
\\
\theta_2 \\
\\
\vdots \\
\\
\theta_p
\end{bmatrix}
$$

让我们将我们的参数向量折叠回$\theta$并将我们的观测矩阵称为$\mathbb{X}$。

$$
\begin{bmatrix}
\hat{y}_1 \\
\\
\hat{y}_2 \\
\\
\vdots \\
\\
\hat{y}_n
\end{bmatrix}
{\Huge =} \enspace
{\Huge \mathbb{X}}
\enspace {\Huge \theta}
$$

最后，我们可以称我们的预测向量为$\hat{\mathbb{Y}}$。我们现在可以完全用矩阵的形式表示我们在许多观测下的多元线性回归模型。

$$
{\Huge \hat{\mathbb{Y}}}
{\Huge =} \enspace
{\Huge \mathbb{X}}
\enspace {\Huge \theta}
$$

矩阵$\mathbb{X}$被称为**设计矩阵**。它包含我们每个$p$特征的所有观测数据，其中每**行**对应一个**观测值**，每**列**对应一个**特征**。它通常（但不总是）包含一个额外的全为1的列来表示**截距**或**偏置列**。

我们的**真实输出**也可以表示为一个向量，我们称之为$\mathbb{R}^{p + 1}$。例如，在篮球示例中，我们的真实输出是实际记录的PTS（5.1，1.7等）。这与我们根据特征（FG，AST，3PA）为$PTS$所做的模型预测不同。

> **admonition — 维度检查**
> 牢记我们在这里讨论的各个向量和矩阵的维度非常重要。
>
> * 任意给定观测样本 $x_i$ 的维度为 $\mathbb{R}^{p + 1}$，即 $x_i \in \mathbb{R}^{p + 1}$。
> * 参数向量 $\theta$ 的维度同样为 $\mathbb{R}^{p + 1}$，即 $\theta \in \mathbb{R}^{p + 1}$。
> * 设计矩阵 $\mathbb{X}$ 的维度为 $\mathbb{R}^{n \times (p + 1)}$，即 $\mathbb{X} \in \mathbb{R}^{n \times (p + 1)}$。
> * 预测向量 $\hat{\mathbb{Y}}$ 的维度为 $\mathbb{R}^n$，即 $\hat{\mathbb{Y}} \in \mathbb{R}^n$。
> * 真实输出向量 $\mathbb{Y}$ 的维度同样为 $\mathbb{R}^n$，即 $\mathbb{Y} \in \mathbb{R}^n$。

回顾设计矩阵中正在发生的事情：每一行代表一个单一观测。例如，Data 100 中的一个学生。每列代表一个特征。例如，Data 100 中学生的年龄。这种约定允许我们轻松将我们在 DataFrame 中的先前工作转移到这个新的线性代数视角。

![Illustration of how to view a DataFrame within the linear algebra framework.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/ols/images/row_col.png)

为了总结我们目前的进展，我们的模型现在采用以下形式 $\mathbb{\hat{Y}} = \mathbb{X} \theta$。 $\mathbb{\hat{Y}}$ 是 **预测向量**，包含 $n$ 个元素（$\mathbb{\hat{Y}} \in \mathbb{R}^{n}$）；它包含模型为每个 $n$ 个输入观测做出的预测。 $\mathbb{X}$ 是 **设计矩阵**，具有维度 $\mathbb{X} \in \mathbb{R}^{n \times (p + 1)}$，而 $\theta$ 是 **参数向量**，具有维度 $\theta \in \mathbb{R}^{(p + 1)}$。我们的 **真实输出** $\mathbb{Y}$ 包含 $n$ 个元素（$\mathbb{Y} \in \mathbb{R}^{n}$）。

### 均方误差（MSE）

我们现在有了一种通过向量和矩阵理解模型的新方法。为了适应这种新约定，我们应该更新对风险函数和模型拟合的理解。

回想我们对均方误差（MSE）的定义：

$$
R(\theta) = \frac{1}{n} \sum_{i=1}^n (y_i - \hat{y}_i)^2
$$

在MSE的核心，MSE是一种距离的衡量——它平均地表明预测值与真实值之间有多远。

> **tip — 线性代数：L2 范数**
> 在处理向量时，“距离”或向量的**大小/长度**这一概念由**范数（norm）**来表示。更确切地说，两个向量 $\vec{a}$ 和 $\vec{b}$ 之间的距离可以表示为：
> $$
> ||\vec{a} - \vec{b}||_2 = \sqrt{(a_1 - b_1)^2 + (a_2 - b_2)^2 + \ldots + (a_n - b_n)^2} = \sqrt{\sum_{i=1}^n (a_i - b_i)^2}
> $$
>
> 双竖线是范数的数学记号。下标 2 表示我们计算的是 L2 范数（平方范数）。
>
> 在 Data 100 中我们需要掌握的两种范数是 L1 范数和 L2 范数（听起来很熟悉吧？）。在本节笔记中，我们将重点介绍 L2 范数，而将在后续课程中深入探讨 L1 范数。
>
> 对于 $n$ 维向量 $\vec{x} = \begin{bmatrix} x_1 \\ x_2 \\ \vdots \\ x_n \end{bmatrix}$，其 **L2 向量范数**为
>
> $$
> ||\vec{x}||_2 = \sqrt{(x_1)^2 + (x_2)^2 + \ldots + (x_n)^2} = \sqrt{\sum_{i=1}^n (x_i)^2}
> $$
>
> L2 向量范数是勾股定理在 $n$ 维空间中的推广。因此，它可以用来度量向量的**长度**，甚至用来度量两个向量之间的**距离**。

我们可以将MSE表示为预测向量 $\hat{\mathbb{Y}}$ 和真实目标向量 $\mathbb{Y}$ 的平方L2范数，如果我们用向量形式重写它：

$$
R(\theta) = \frac{1}{n} \sum_{i=1}^n (y_i - \hat{y}_i)^2 = \frac{1}{n} (||\mathbb{Y} - \hat{\mathbb{Y}}||_2)^2
$$

在这里，圆括号外面的上标2表示我们正在*平方*范数。如果我们插入我们的线性模型 $\hat{\mathbb{Y}} = \mathbb{X} \theta$，我们就找到了向量表示下的MSE成本函数：

$$
R(\theta) = \frac{1}{n} (||\mathbb{Y} - \mathbb{X} \theta||_2)^2
$$

从线性代数的视角来看，我们的新任务是拟合出最优的参数向量 $\theta$，使代价函数最小化。等价地，我们希望最小化范数 $||\mathbb{Y} - \mathbb{X} \theta||_2 = ||\mathbb{Y} - \hat{\mathbb{Y}}||_2.$

我们可以将这个目标用三种方式重述：

* 最小化线性模型 $\mathbb{\hat{Y}} = \mathbb{X} \theta$ 的均方误差
* 最小化真实值向量 $\mathbb{Y}$ 与预测值向量 $\mathbb{\hat{Y}}$ 之间的**距离**
* 最小化**残差向量（residual vector）**的**长度**，残差向量定义为：

$$
e = \mathbb{Y} - \mathbb{\hat{Y}} = \begin{bmatrix}
           y_1 - \hat{y}_1 \\
           y_2 - \hat{y}_2 \\
           \vdots \\
           y_n - \hat{y}_n
         \end{bmatrix}
$$

### 关于多元线性回归术语的说明

回归的上下文中有几个等效术语。我们在此课程中最常使用的就是加粗的那些。

* $x$ 可以被称为
  - **特征（特征）**
  - 协变量
  - **自变量**
  - 解释变量
  - 预测器
  - 输入
  - 回归器
* $y$ 可以被称为
  - **输出**
  - 结果
  - **响应**
  - 因变量
* $\hat{y}$ 可以被称为
  - **预测**
  - 预测响应
  - 估计值
* $\theta$ 可以被称为
  - **权重**
  - **参数**
  - 系数
* $\hat{\theta}$ 可以被称为
  - **估计量**
  - **最优参数**
* 数据点 $(x, y)$ 也称为观测值。

## 几何推导

> **提示 — 线性代数：张成**
> 回想一下，矩阵 $\mathbb{X}$ 的**张成**或**列空间**（表示为 $span(\mathbb{X})$）是矩阵列的所有可能线性组合的集合。换句话说，张成代表空间中所有可能通过添加和缩放矩阵列的某种组合而到达的点。此外，如果 $\mathbb{X}$ 的每一列的长度为 $n$，则 $span(\mathbb{X})$ 是 $\mathbb{R}^{n}$ 的子空间。

### 重新理解矩阵-向量乘法

我们对矩阵-向量乘法有两种思考方式

1. 迄今为止，我们已经将模型视为每个数据点的水平堆叠预测：

![The prediction column vector Y_hat equals the product of X, made up of vertically stacked row vectors representing observations, and theta.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/ols/images/matmul1.png)

2. 请注意，我们可以以下列方式表示我们的预测 $\mathbb{\hat{Y}}$：

$$
\begin{bmatrix}
\hat{y}_1 \\
\\
\hat{y}_2 \\
\\
\vdots \\
\\
\hat{y}_n
\end{bmatrix}
{\Huge =} \enspace
\begin{bmatrix}
\theta_0 + \theta_1 x_{11} + \theta_2 x_{12} + \cdots + \theta_p x_{1p} \\
\\
\theta_0 + \theta_1 x_{21} + \theta_2 x_{22} + \cdots + \theta_p x_{2p} \\
\\
\vdots \\
\\
\theta_0 + \theta_1 x_{n1} + \theta_2 x_{n2} + \cdots + \theta_p x_{np}
\end{bmatrix}
$$

注意，向量右侧每个求和式的第 $j$ 个元素（从 0 开始编号）都包含 $\theta_j$。因此，每个求和式的第 0 个元素都包含 $\theta_0$，第 2 个元素（同样从 0 开始编号）都包含 $\theta_2$，依此类推。将这些具有共享$\theta$值的元素分组在一起会很方便！

因为长度相同的向量相加会生成一个元素和的新的向量，我们可以将已经求和的向量分割成向量的和：

$$
\begin{bmatrix}
\hat{y}_1 \\
\\
\hat{y}_2 \\
\\
\vdots \\
\\
\hat{y}_n
\end{bmatrix}
{\Large =} \enspace
\begin{bmatrix}
\theta_0 \\
\\
\theta_0 \\
\\
\vdots \\
\\
\theta_0
\end{bmatrix}
{\Large +} \enspace
\begin{bmatrix}
\theta_1 x_{11} \\
\\
\theta_1 x_{21} \\
\\
\vdots \\
\\
\theta_2 x_{n1}
\end{bmatrix}
{\Large +} \enspace
\begin{bmatrix}
\theta_2 x_{12} \\
\\
\theta_2 x_{22} \\
\\
\vdots \\
\\
\theta_2 x_{n2}
\end{bmatrix}
{\Large +} \enspace
{\Large \cdots} \enspace
{\Large +} \enspace
\begin{bmatrix}
\theta_p x_{1p} \\
\\
\theta_p x_{2p} \\
\\
\vdots \\
\\
\theta_p x_{np}
\end{bmatrix}
$$

注意，任何第 $j$ 个求和列向量都只包含$\theta_j x_{ij}$形式的元素（第一个除外，它只包含$\theta_0 = \theta_0 \times 1$形式的元素）。因此，你可以从每个$j$-th求和列向量中提取出$\theta_j$：

$$
\begin{bmatrix}
\hat{y}_1 \\
\\
\hat{y}_2 \\
\\
\vdots \\
\\
\hat{y}_n
\end{bmatrix}
{\Large =} \enspace
{\Large \theta_0}
\begin{bmatrix}
1 \\
\\
1 \\
\\
\vdots \\
\\
1
\end{bmatrix}
{\Large +} \enspace
{\Large \theta_1}
\begin{bmatrix}
x_{11} \\
\\
x_{21} \\
\\
\vdots \\
\\
x_{n1}
\end{bmatrix}
{\Large +} \enspace
{\Large \theta_2}
\begin{bmatrix}
x_{12} \\
\\
x_{22} \\
\\
\vdots \\
\\
x_{n2}
\end{bmatrix}
{\Large +} \enspace
{\Large \cdots} \enspace
{\Large +} \enspace
{\Large \theta_p}
\begin{bmatrix}
x_{1p} \\
\\
x_{2p} \\
\\
\vdots \\
\\
x_{np}
\end{bmatrix}
$$

3. 有时将矩阵-向量乘法视为由列执行是非常有帮助的。我们也可以将$\mathbb{Y}$视为*特征向量的线性组合*，由*参数*缩放。

![The prediction column vector Y_hat is the product of X and theta. This can be rewritten as the columns of X multiplied by the parameters within theta.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/ols/images/matmul2.png)

到目前为止，我们主要将我们的模型视为水平堆叠的观测值与参数向量之间的标量积。我们还可以将 $\hat{\mathbb{Y}}$ 视为特征向量的 **线性组合**，由 **参数** 缩放。我们使用 $\mathbb{X}_{:, i}$ 表示设计矩阵的第 $i$ 列。

![The prediction column vector Y_hat is the product of X and theta.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/ols/images/columns.png)

$$
\hat{\mathbb{Y}} = 
\theta_0 \begin{bmatrix}
           1 \\
           1 \\
           \vdots \\
           1
         \end{bmatrix} + \theta_1 \begin{bmatrix}
           x_{11} \\
           x_{21} \\
           \vdots \\
           x_{n1}
         \end{bmatrix} + \ldots + \theta_p \begin{bmatrix}
           x_{1p} \\
           x_{2p} \\
           \vdots \\
           x_{np}
         \end{bmatrix}
         = \theta_0 \mathbb{X}_{:,\:1} + \theta_1 \mathbb{X}_{:,\:2} + \ldots + \theta_p \mathbb{X}_{:,\:p+1}
$$

这种新方法很有用，因为它允许我们利用线性组合的性质。

因为预测向量 $\hat{\mathbb{Y}} = \mathbb{X} \theta$ 是 $\mathbb{X}$ 列的 **线性组合**，我们知道 **预测包含在 $\mathbb{X}$ 的张成中**。也就是说，我们知道 $\mathbb{\hat{Y}} \in \text{Span}(\mathbb{X})$。

### 列空间与正规方程

下面的示意图是 $\text{Span}(\mathbb{X})$ 的简化视图，假设 $\mathbb{X}$ 的每一列的长度为 $n$。请注意，$\mathbb{X}$ 的列定义了 $\mathbb{R}^n$ 的一个子空间，其中子空间中的每个点都可以通过 $\mathbb{X}$ 的列的线性组合到达。预测向量 $\mathbb{\hat{Y}}$ 位于该子空间中的某个位置。

![Illustration of the span of X](https://raw.githubusercontent.com/DS-100/course-notes/main/content/ols/images/span.png)

通过查看这个图表，我们发现了一个问题。真实值的向量$\mathbb{Y}$理论上可以位于$\mathbb{R}^n$空间的任何位置——它的确切位置取决于我们在现实世界中收集的数据。然而，我们的多元线性回归模型只能在$\mathbb{R}^n$由$\mathbb{X}$张成的子空间中进行预测。回想我们在上一节建立的模型拟合目标：我们希望生成这样的预测，使得真实值向量$\mathbb{Y}$与预测值向量$\mathbb{\hat{Y}}$之间的距离最小。这意味着**我们希望$\mathbb{\hat{Y}}$是$\text{Span}(\mathbb{X})$中距离$\mathbb{Y}$最近的向量**。

另一种重新表述这个目标的方式是，我们希望通过$L_2$范数来最小化残差向量$e$的长度。

![The residual is now drawn on the previous graph.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/ols/images/residual.png)

始终距离$\text{Span}(\mathbb{X})$最近的$\mathbb{Y}$向量是$\mathbb{Y}$在$\text{Span}(\mathbb{X}).$上的**正交投影**。因此，我们应该选择参数向量$\theta$，使得**残差向量垂直于$\text{Span}(\mathbb{X})$中的任何向量**。你可以用从$\mathbb{Y}$垂直下垂到$\mathbb{X}$的跨度上的一条垂线的方式来可视化这一点。

> **提示 — 线性代数：正交性**
> 回想一下，两个向量 $\vec{a}$ 和 $\vec{b}$ 是正交的，如果它们的点积为零： $\vec{a}^{T}\vec{b} = 0$。 
>
> 向量 $v$ 与矩阵 $M$ 的跨度正交当且仅当 $v$ 与 $M$ 中的**每一列**正交。综合起来， $v$ 与 $\text{Span}(M)$ 正交当且仅当：
>
> $$M^Tv = \vec{0}$$
>
> 注意 $\vec{0}$ 表示**零向量**，一个 $d$ 长度向量，充满 0s。

回想一下我们的目标是找到$\hat{\theta}$，使得我们最小化目标函数$R(\theta)$。等价地，这是在$\hat{\theta}$中使得残差向量$e = \mathbb{Y} - \mathbb{X} \hat{\theta}$垂直于$\text{Span}(\mathbb{X})$。

观察$\mathbb{Y} - \mathbb{X}\hat{\theta}$与$span(\mathbb{X})$的正交性的定义，我们可以写出：

$$
\mathbb{X}^T (\mathbb{Y} - \mathbb{X}\hat{\theta}) = \vec{0}
$$

然后我们重新排列这些项：

$$
\mathbb{X}^T \mathbb{Y} - \mathbb{X}^T \mathbb{X} \hat{\theta} = \vec{0}
$$

最后，我们得到了**法方程**：

$$
\mathbb{X}^T \mathbb{X} \hat{\theta} = \mathbb{X}^T \mathbb{Y}
$$

任何向量 $\theta$ 在数据集上最小化 MSE 必须满足此方程。

如果 $\mathbb{X}^T \mathbb{X}$ 可逆，我们可以得出结论：

$$
\hat{\theta} = (\mathbb{X}^T \mathbb{X})^{-1} \mathbb{X}^T \mathbb{Y}
$$

这被称为$\theta$的最小二乘估计量：它是指使平方损失最小化的$\theta$的值。

请注意，最小二乘估计量是在假设$\mathbb{X}^T \mathbb{X}$可逆的条件下推导得到的。此条件在$\mathbb{X}^T \mathbb{X}$列满秩时成立，而这又发生在$\mathbb{X}$列满秩时。我们将在OLS性质部分说明为什么$\mathbb{X}$需要列满秩的证明。

## OLS 的性质

### 残差

当使用最优参数向量时，我们的残差$e = \mathbb{Y} - \hat{\mathbb{Y}}$与$span(\mathbb{X})$正交。

$$\mathbb{X}^Te = 0 $$

> **hint — 证明**
> * 最优参数向量 $\hat{\theta}$ 是正规方程的解 $\implies \hat{\theta} = (\mathbb{X}^T\mathbb{X})^{-1}\mathbb{X}^T\mathbb{Y}$
>
> $$\mathbb{X}^Te = \mathbb{X}^T (\mathbb{Y} - \mathbb{\hat{Y}}) $$
>
> $$\mathbb{X}^T (\mathbb{Y} - \mathbb{X}\hat{\theta}) = \mathbb{X}^T\mathbb{Y} - \mathbb{X}^T\mathbb{X}\hat{\theta}$$
>
> * 任何矩阵与其自身的逆矩阵相乘都等于单位矩阵 $\mathbb{I}$
>
> $$\mathbb{X}^T\mathbb{Y} - (\mathbb{X}^T\mathbb{X})(\mathbb{X}^T\mathbb{X})^{-1}\mathbb{X}^T\mathbb{Y} = \mathbb{X}^T\mathbb{Y} - \mathbb{X}^T\mathbb{Y} = 0$$

### 偏置项/截距项

对于所有带有**截距项**的线性模型，**残差之和为零**。

$$\sum_i^n e_i = 0$$

> **提示 — 证明**
> * 对于所有带有**截距项**的线性模型，预测 $y$ 值的平均值等于真实 $y$ 值的平均值。
> $$\bar{y} = \bar{\hat{y}}$$
> * 将残差之和重写为两个独立的和，
> $$\sum_i^n e_i = \sum_i^n y_i - \sum_i^n\hat{y}_i$$
> * 每个相应和是和的平均值的倍数。
> $$\sum_i^n e_i = n\bar{y} - n\bar{y} = n(\bar{y} - \bar{y}) = 0$$

### 唯一解的存在性

总结：

|   | 模型 | 估计量 | 是否唯一 |
| -- | -- | -- | -- | 
| 常数模型 + 均方误差 | $\hat{y} = \theta_0$| $\hat{\theta}_0 = mean(y) = \bar{y}$ | **是**。任何一组值都有唯一的均值。
| 常数模型 + 平均绝对误差 | $\hat{y} = \theta_0$  | $\hat{\theta}_0 = median(y)$ | **是**，如果为奇数。**不是**，如果为偶数。返回中间两个值的平均值。
| 简单线性回归 + 均方误差 | $\hat{y} = \theta_0 + \theta_1x$| $\hat{\theta}_0 = \bar{y} - \hat{\theta}_1\bar{x}$ $\hat{\theta}_1 = r\frac{\sigma_y}{\sigma_x}$| **是**。任何一组非常数值的均值、标准差和相关系数都有唯一值。
| **OLS**（线性模型 + 均方误差） | $\mathbb{\hat{Y}} = \mathbb{X}\mathbb{\theta}$| $\hat{\theta} = (\mathbb{X}^T\mathbb{X})^{-1}\mathbb{X}^T\mathbb{Y}$  | **是**，如果 $\mathbb{X}$ 是满列秩（所有列线性无关，数据点数量远大于特征数量）。

### OLS 解的唯一性

在大多数设置中，观测值数 (n) 远大于特征数 (p)。

![Conceptual illustration of the normal equation with matrices.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/ols/images/solution_matrices.png)

在实践中，我们不直接对矩阵进行求逆操作，而是可以使用更高效的数值求解器，直接使用下面的正态方程来求解线性方程组。请注意，至少总有一个解存在，因为直观上，对于给定的一组数据，我们总是能画出一条最佳拟合线，但可能有多条线是“同样好”的。（正式证明超出本课程范围。）

![Conceptual illustration of the normal equation with matrices.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/ols/images/normal_equation.png)

当且仅当$\mathbb{X}$是**满列秩**时，最小二乘估计量$\hat{\theta}$是**唯一**的。

> **hint — 证明**
> * 我们知道，正规方程 $\mathbb{X}^T\mathbb{X}\hat{\theta} = \mathbb{X}^T\mathbb{Y}$ 的解就是使平方损失最小化的最小二乘估计。
> * $\hat{\theta}$ 存在**唯一**解 $\iff$ 方阵 $\mathbb{X}^T\mathbb{X}$ **可逆** $\iff$ $\mathbb{X}^T\mathbb{X}$ 满秩。
>   * 方阵的**列秩（column rank）**是其所包含的线性无关列向量的最大数目。
>   * 当一个 $n$ × $n$ 方阵的所有列都线性无关时，就称其为满列秩（full column rank）。也就是说，它的秩等于 $n$。
>   * $\mathbb{X}^T\mathbb{X}$ 的形状为 $(p + 1) \times (p + 1)$，因此其最大秩为 $p + 1$。
> * $rank(\mathbb{X}^T\mathbb{X})$ = $rank(\mathbb{X})$（证明超出本课程范围）。
> * 因此，$\mathbb{X}^T\mathbb{X}$ 的秩为 $p + 1$ $\iff$ $\mathbb{X}$ 的秩为 $p + 1$ $\iff \mathbb{X}$ 为满列秩。

因此，如果$\mathbb{X}$不是满列秩，我们将不会有唯一的估计量。这可能出于两个主要原因。

1. 如果我们的设计矩阵$\mathbb{X}$是“**宽**”：
    * 如果n < p，则我们有比观测值（行）多得多的特征（列）。
    * 然后$rank(\mathbb{X}) = min(n, p+1) < p+1$，所以$\hat{\theta}$不是唯一的。
    * <u>直观</u>
      * 对于一个数据点（$n=1$），有$\infty$个简单线性回归模型（$p = 1$）最小化均方误差。尝试画一张图！
    * <u>更多直观</u>
      * 在二维空间（$n = 2$）中，给出两个不重叠的向量（$p = 1$），存在一个且只有一个线性组合可以到达二维空间中的每个点。
      * 如果你有三个这样的向量（$p = 2$），则有$\infty$种可能的组合。
    * 通常我们有$n$ >> $p$，所以这不是一个大问题。

2. 如果我们的设计矩阵$\mathbb{X}$具有线性组合的其他特征：
    * 根据定义，$\mathbb{X}$的秩是$\mathbb{X}$中线性无关列的数量。
    * 例如：如果“宽度”、“高度”和“周长”都是列，
      * 周长 = 2 * 宽度 + 2 * 高度 $\rightarrow$ $\mathbb{X}$不是满秩。
    * 具有一个热编码时很重要（稍后讨论）。

## 评估模型性能

我们对多元线性回归的几何视图已经带我们走得很远了！我们已经确定了使多特征模型中的均方误差（MSE）最小化的最优参数值集。现在，我们想要了解拟合模型的表现如何。

### 均方根误差（RMSE）

衡量模型性能的一个指标是**均方根误差**，即RMSE。RMSE只是MSE的平方根。开方会将值转换回原始的非平方单位$y_i$，这有助于理解模型的表现。低RMSE表示更“准确”的预测——数据集上的平均损失较低。

$$\text{RMSE} = \sqrt{\frac{1}{n} \sum_{i=1}^n (y_i - \hat{y}_i)^2}$$

> **note**
> 请注意，RMSE 具有更好的可解释性，因为它与原始数据的单位相同。另一方面，MSE 处处可微，因此非常适合用于运行梯度下降等优化算法。

### 多元 $R^2$

对于 SLR，我们使用相关系数来捕捉目标变量与单个特征变量之间的关联。在多元线性模型设置中，我们需要一个性能度量指标来同时考虑多个特征。**Multiple $R^2$**，也称为**决定系数**，是我们的**拟合值**（预测）$\hat{y}_i$ 与**真实值**$y_i$ 的**方差比例**。它范围从 0 到 1，有效地是**模型所解释**的观测值方差的*比例*。

$$R^2 = \frac{\text{variance of } \hat{y}_i}{\text{variance of } y_i} = \frac{\sigma^2_{\hat{y}}}{\sigma^2_y}$$

对于带有截距项的 OLS，例如$\hat{y} = \theta_0 + \theta_1x_1 + \theta_2x_2 + \cdots + \theta_px_p$，$R^2$等于$y$和$\hat{y}$之间的相关系数的平方。另一方面，对于 SLR，$R^2$等于$r^2$，即$x$和$y$之间的相关系数。这些最后两个属性的证明超出了本课程的范围。

随着我们添加更多特征，我们的拟合值会越来越接近实际值。因此，$R^2$增加。

回到我们的篮球示例：

* SLR 模型（仅 AST）解释了真实$y$方差的 **45.7%**。
* AST & 3PA 模型解释了真实$y$方差的 **60.9%**。

不过，添加更多特征并不总是意味着我们的模型更好！我们将在课程后面了解原因。

## 演示：预测企鹅喙深

我们可以根据翻趾长度和身体质量预测喙深度吗？我们现在可以应用关于多元线性回归模型和普通最小二乘的所学内容来实现这一点。我们将通过介绍 `scikit-learn` 库来完成简单的机器学习任务，并使用它来重新创建相同的喙深度预测。

考虑 `penguins` 数据集。

```python
# Load in the penguins dataset provided by seaborn package
df = pl.from_pandas(sns.load_dataset("penguins"))

# Filter to only include Adelie species and remove any rows with missing values.
# Remember that dropping rows with missing values should be done CAREFULLY.
# Here, we drop rows just so the demo modeling code runs without error.
df = df.filter(pl.col("species") == "Adelie").drop_nulls()

df
```

```
shape: (146, 7)
┌─────────┬───────────┬────────────────┬───────────────┬───────────────────┬─────────────┬────────┐
│ species ┆ island    ┆ bill_length_mm ┆ bill_depth_mm ┆ flipper_length_mm ┆ body_mass_g ┆ sex    │
│ ---     ┆ ---       ┆ ---            ┆ ---           ┆ ---               ┆ ---         ┆ ---    │
│ str     ┆ str       ┆ f64            ┆ f64           ┆ f64               ┆ f64         ┆ str    │
╞═════════╪═══════════╪════════════════╪═══════════════╪═══════════════════╪═════════════╪════════╡
│ Adelie  ┆ Torgersen ┆ 39.1           ┆ 18.7          ┆ 181.0             ┆ 3750.0      ┆ Male   │
│ Adelie  ┆ Torgersen ┆ 39.5           ┆ 17.4          ┆ 186.0             ┆ 3800.0      ┆ Female │
│ Adelie  ┆ Torgersen ┆ 40.3           ┆ 18.0          ┆ 195.0             ┆ 3250.0      ┆ Female │
│ Adelie  ┆ Torgersen ┆ 36.7           ┆ 19.3          ┆ 193.0             ┆ 3450.0      ┆ Female │
│ Adelie  ┆ Torgersen ┆ 39.3           ┆ 20.6          ┆ 190.0             ┆ 3650.0      ┆ Male   │
│ …       ┆ …         ┆ …              ┆ …             ┆ …                 ┆ …           ┆ …      │
│ Adelie  ┆ Dream     ┆ 36.6           ┆ 18.4          ┆ 184.0             ┆ 3475.0      ┆ Female │
│ Adelie  ┆ Dream     ┆ 36.0           ┆ 17.8          ┆ 195.0             ┆ 3450.0      ┆ Female │
│ Adelie  ┆ Dream     ┆ 37.8           ┆ 18.1          ┆ 193.0             ┆ 3750.0      ┆ Male   │
│ Adelie  ┆ Dream     ┆ 36.0           ┆ 17.1          ┆ 187.0             ┆ 3700.0      ┆ Female │
│ Adelie  ┆ Dream     ┆ 41.5           ┆ 18.5          ┆ 201.0             ┆ 4000.0      ┆ Male   │
└─────────┴───────────┴────────────────┴───────────────┴───────────────────┴─────────────┴────────┘
```

假设我们可以轻松测量脚蹼和体重，但无法轻易测量喙的尺寸。
我们如何根据脚蹼长度和/或身体质量预测**喙深**？

![Profile illustration of a penguin. The vertical depth of the penguin's bill, measured at its base, is labeled as bill depth.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/ols/images/penguin.png)

为了演示目的，我们会删除除我们感兴趣建模变量关系以外的所有列。

```python
df = df.select("bill_depth_mm", "flipper_length_mm", "body_mass_g")

df
```

```
shape: (146, 3)
┌───────────────┬───────────────────┬─────────────┐
│ bill_depth_mm ┆ flipper_length_mm ┆ body_mass_g │
│ ---           ┆ ---               ┆ ---         │
│ f64           ┆ f64               ┆ f64         │
╞═══════════════╪═══════════════════╪═════════════╡
│ 18.7          ┆ 181.0             ┆ 3750.0      │
│ 17.4          ┆ 186.0             ┆ 3800.0      │
│ 18.0          ┆ 195.0             ┆ 3250.0      │
│ 19.3          ┆ 193.0             ┆ 3450.0      │
│ 20.6          ┆ 190.0             ┆ 3650.0      │
│ …             ┆ …                 ┆ …           │
│ 18.4          ┆ 184.0             ┆ 3475.0      │
│ 17.8          ┆ 195.0             ┆ 3450.0      │
│ 18.1          ┆ 193.0             ┆ 3750.0      │
│ 17.1          ┆ 187.0             ┆ 3700.0      │
│ 18.5          ┆ 201.0             ┆ 4000.0      │
└───────────────┴───────────────────┴─────────────┘
```

假设我们想要创建一个线性回归模型，该模型使用他们的**脚蹼长度** $x_1$ 和 **身体质量** $x_2$ 加上截距项来预测企鹅的**喙深** $y$。

$$
\Large \hat{y} = \theta_0 + \theta_1 x_1 + \theta_2 x_2
$$

另一种写法是：

$$
\widehat{\texttt{bill\_depth\_mm}} = \theta_0 + \theta_1 * \texttt{flipper\_length\_mm} + \theta_2 * \texttt{body\_mass\_g}
$$

### 使用正规方程的解

我们在上节课中看到，我们可以使用矩阵乘法来建模上述多元线性回归方程：

$$
\large \hat{\mathbb{Y}} = \mathbb{X} \theta
$$

使均方误差最小的最优 $\hat{\theta}$ 也解决了 **正规方程**：

$$
\left( \mathbb{X}^T \mathbb{X} \right) \hat{\theta} = \mathbb{X}^T \mathbb{Y}
$$

如果 $\mathbb{X}$ 是满列秩的，那么 $\hat{\theta}$ 存在唯一解：

$$
\large \hat{\theta} = \left( \mathbb{X}^T \mathbb{X} \right)^{-1} \mathbb{X}^T \mathbb{Y}
$$

> 注意：本推导是课程中最具挑战性的内容之一，特别是那些与本学期一起学习线性代数的同学。请善待自己！

让我们用代码试试。我们必须在设计矩阵中添加一个偏置列，如果要在模型中包含截距：

```python
# Construct the design matrix X as a DataFrame and add a bias column
X = df.select("flipper_length_mm", "body_mass_g")

# Notice how using 1 (or pl.lit(1)) broadcasts a single value to all rows.
X = X.with_columns(bias=1)

# Let's put the bias column in front.
X = X.select("bias", "flipper_length_mm", "body_mass_g")

X
```

```
shape: (146, 3)
┌──────┬───────────────────┬─────────────┐
│ bias ┆ flipper_length_mm ┆ body_mass_g │
│ ---  ┆ ---               ┆ ---         │
│ i32  ┆ f64               ┆ f64         │
╞══════╪═══════════════════╪═════════════╡
│ 1    ┆ 181.0             ┆ 3750.0      │
│ 1    ┆ 186.0             ┆ 3800.0      │
│ 1    ┆ 195.0             ┆ 3250.0      │
│ 1    ┆ 193.0             ┆ 3450.0      │
│ 1    ┆ 190.0             ┆ 3650.0      │
│ …    ┆ …                 ┆ …           │
│ 1    ┆ 184.0             ┆ 3475.0      │
│ 1    ┆ 195.0             ┆ 3450.0      │
│ 1    ┆ 193.0             ┆ 3750.0      │
│ 1    ┆ 187.0             ┆ 3700.0      │
│ 1    ┆ 201.0             ┆ 4000.0      │
└──────┴───────────────────┴─────────────┘
```

```python
# Construct the outcome vector y
y = df["bill_depth_mm"]

y
```

```
shape: (146,)
Series: 'bill_depth_mm' [f64]
[
	18.7
	17.4
	18.0
	19.3
	20.6
	…
	18.4
	17.8
	18.1
	17.1
	18.5
]
```

如果 $\mathbb{X}$ 具有满列秩，则回忆普通方程的解：

$$
\hat{\theta} = \left( \mathbb{X}^T \mathbb{X} \right)^{-1} \mathbb{X}^T \mathbb{Y}
$$

```python
# .to_numpy() hands the DataFrame and the outcome vector to NumPy as matrices
# M.T transposes a matrix M
# X @ Y multiplies matrices X and Y
# np.linalg.inv(M) finds the inverse of a matrix M
X_mat, y_vec = X.to_numpy(), y.to_numpy()
theta_using_normal_equation = np.linalg.inv(X_mat.T @ X_mat) @ X_mat.T @ y_vec

theta_using_normal_equation
```

```
array([1.10029953e+01, 9.82848689e-03, 1.47749591e-03])
```

因此，我们的拟合模型如下所示：

$$ \widehat{\texttt{bill\_depth\_mm}} = 11 + 0.0098 * \texttt{flipper\_length\_mm} + 0.0015 * \texttt{body\_mass\_g} $$

注意：上面的代码是低效的。我们不会在 Data 100 中深入讨论这一点，但最好使用 `np.linalg.solve` 而不是计算显式矩阵逆：

```python
# Solves for θ in (XTX)θ = XTy (i.e., the normal equation) using a system of linear equations
np.linalg.solve(X_mat.T @ X_mat, X_mat.T @ y_vec)
```

```
array([1.10029953e+01, 9.82848689e-03, 1.47749591e-03])
```

#### 进行预测

我们将在一个列中保存预测值，以便在下一节中将其与`sklearn`的预测进行比较。

```python
# Convert the DataFrame representation of the design matrix to a numpy array, 
# and then multiply it by the theta vector to get the predicted outcomes.
# Yhat = Xθ
df = df.with_columns(
    pred_bill_depth_mm=pl.Series(X.to_numpy() @ theta_using_normal_equation)
)

df
```

```
shape: (146, 4)
┌───────────────┬───────────────────┬─────────────┬────────────────────┐
│ bill_depth_mm ┆ flipper_length_mm ┆ body_mass_g ┆ pred_bill_depth_mm │
│ ---           ┆ ---               ┆ ---         ┆ ---                │
│ f64           ┆ f64               ┆ f64         ┆ f64                │
╞═══════════════╪═══════════════════╪═════════════╪════════════════════╡
│ 18.7          ┆ 181.0             ┆ 3750.0      ┆ 18.322561          │
│ 17.4          ┆ 186.0             ┆ 3800.0      ┆ 18.445578          │
│ 18.0          ┆ 195.0             ┆ 3250.0      ┆ 17.721412          │
│ 19.3          ┆ 193.0             ┆ 3450.0      ┆ 17.997254          │
│ 20.6          ┆ 190.0             ┆ 3650.0      ┆ 18.263268          │
│ …             ┆ …                 ┆ …           ┆ …                  │
│ 18.4          ┆ 184.0             ┆ 3475.0      ┆ 17.945735          │
│ 17.8          ┆ 195.0             ┆ 3450.0      ┆ 18.016911          │
│ 18.1          ┆ 193.0             ┆ 3750.0      ┆ 18.440503          │
│ 17.1          ┆ 187.0             ┆ 3700.0      ┆ 18.307657          │
│ 18.5          ┆ 201.0             ┆ 4000.0      ┆ 18.888505          │
└───────────────┴───────────────────┴─────────────┴────────────────────┘
```

### 机器学习框架

我们已经介绍了多元线性回归模型 $\hat{\mathbb{Y}} = \mathbb{X}\theta$。我们已用向量表示法表达了均方误差损失函数：

$$
R(\theta) = \frac{1}{n} (||\mathbb{Y} - \mathbb{X} \theta||_2)^2
$$

然后我们利用几何方法，通过**拟合**我们的模型获得最优参数值 $\hat{\theta}$ 来最小化平均损失。我们提到了使用矩阵微积分来拟合模型（超出本课程范围），并在之前的章节中使用微积分来找到简单线性回归的最优参数值。

在研究和行业中，创建和训练模型时通常会使用库。在 Data 100 中，我们将使用 `scikit-learn`，通常称为 `sklearn`。

![Home page for the scikit-learn website. Three sections are featured: Classification, Regression, and Clustering.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/ols/images/sklearn.png)

> **tip — 其他机器学习库**
> `scikit-learn` 提供了许多优秀的教程，是完成简单机器学习任务的标准库。
>
> 其他一些机器学习库包括：
>
> * XGBoost
> * PyTorch
> * TensorFlow
> * Hugging Face

#### `sklearn` 工作流

在高层次上，创建 `sklearn` 模型有三个步骤：

1. **初始化** 一个新的模型实例。
  * *制作模型模板的“副本”*

```python
my_model = lm.LinearRegression()
```

2. **拟合** 训练数据中的模型。
  * *保存最优模型参数*

```python
my_model.fit(X, y)
```

3. 使用拟合的模型进行 **预测**。

```python
my_model.predict(X_new)
```

要提取拟合模型的 **参数**，可以使用 `my_model.coef_`（提取所有特征的参数，不包括截距 $\theta_1, \theta_2, \cdots, \theta_p$）和 `my_model.intercept_`（提取截距 $\theta_0$ 的参数）。

让我们试试这个。

### 使用 `sklearn` 拟合我们的多元线性回归模型

我们是否会得到使用 `sklearn` 的普通最小二乘法提供的相同拟合 OLS 参数？我们可以利用我们刚刚描述的 `sklearn` 工作流来验证这一点。

优化模型的另一种方法是使用 `sklearn.linear_model.LinearRegression` 类。[(Documentation)](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html)

```python
# Import the LinearRegression class
from sklearn.linear_model import LinearRegression
```

1. **创建 `sklearn` 对象。**

    首先，我们创建一个模型。在此阶段，模型尚未拟合，因此没有参数。

```python
# Construct a blank LinearRegression model object
model = LinearRegression()
```

2. **用数据对模型对象进行 `fit`（拟合）。**

然后，我们“拟合”该模型，这意味着计算最小化损失函数的参数。

`.fit` 方法的第一个参数应为矩阵或 `DataFrame`，维度为 $n \times p$，包含您的特征数据（维度不是 $n \times p + 1$，因为 `LinearRegression` 对象默认添加截距）。第二个参数应为维度为 $n$ 的向量或 `Series`，包含我们试图预测的观测值。

注意：`LinearRegression` 类硬编码使用 **MSE** 作为其损失函数。

```python
# Fit the linear regression model to the data
model.fit(
    X=df.select("flipper_length_mm", "body_mass_g"),
    y=df["bill_depth_mm"]
  );
```

3. **分析拟合或调用 `predict`**。

现在我们的模型已经训练好了，我们可以问它问题了。

下面的代码要求模型估计三个不同企鹅的不同蹼长和体重对应的喙深度（单位：毫米）。

```python
# Suppose we collected data from three new penguins:
new_penguins = pl.DataFrame({
    'flipper_length_mm': [185, 175, 145],
    'body_mass_g': [3750.0, 3550.0, 3250.0],
})
# Generate a prediction (yhat) by providing the X values to the model.

model.predict(new_penguins)
```

```
array([18.36187501, 17.96809096, 17.22998758])
```

以下是我们数据集中的所有企鹅的预测结果：

```python
model.predict(df.select("flipper_length_mm", "body_mass_g"))
```

```
array([18.32256106, 18.44557829, 17.72141192, 17.99725413, 18.26326785,
       18.13787407, 19.82684359, 17.5197668 , 18.49472072, 19.45001768,
       18.28800021, 18.0169111 , 19.58793878, 17.72411076, 19.11520455,
       17.73663808, 18.09110819, 18.47506375, 18.65737419, 18.38660737,
       18.45540678, 18.04671885, 17.56890923, 17.34760713, 18.60823175,
       17.55432765, 18.51469999, 17.72648731, 18.57367091, 17.83222412,
       19.06098673, 18.70651662, 18.01723339, 17.6576879 , 19.68179284,
       17.445892  , 18.68178426, 17.41133115, 19.4303607 , 17.25375308,
       19.66688896, 17.85220338, 17.96776867, 19.01184429, 18.00232952,
       19.20398322, 17.96776867, 18.95255108, 17.12566046, 18.34697113,
       18.07620431, 18.5143777 , 16.99281474, 18.45033139, 17.47537746,
       19.42053222, 18.14025062, 18.87392319, 17.0223002 , 18.7261736 ,
       17.86916151, 18.90848404, 17.37677031, 19.52389247, 18.18939306,
       18.63264183, 18.17448918, 19.07081521, 18.33714265, 19.19890783,
       18.34697113, 18.57367091, 18.0860328 , 18.82953385, 17.58856621,
       19.87360948, 18.45540678, 19.10537606, 17.82984757, 18.15483221,
       18.48489224, 18.03181498, 18.69668814, 18.18939306, 18.2334601 ,
       19.37106749, 17.84475144, 19.40595063, 17.71665882, 19.40055296,
       18.33714265, 19.35648591, 17.03720408, 18.94779798, 18.39373702,
       19.97934628, 17.3449083 , 19.1497654 , 17.22156878, 18.05654734,
       18.49947382, 18.63264183, 17.47300091, 19.99425016, 18.60045753,
       19.67671745, 17.62788015, 19.2555022 , 18.64247031, 18.95017453,
       17.13548895, 18.53641122, 17.81019059, 17.77325319, 17.49503444,
       18.12027136, 17.83016985, 18.71364627, 17.33745636, 18.8688478 ,
       17.71903537, 19.27278263, 17.38659879, 18.97696116, 17.78308168,
       18.11044287, 18.07112893, 19.57065836, 17.90134581, 18.63264183,
       17.57128578, 18.84173889, 17.84475144, 19.17925086, 17.92337933,
       17.97522061, 17.35711333, 18.37408004, 17.32255248, 18.21412542,
       19.1497654 , 17.94573515, 18.0169111 , 18.4405029 , 18.30765719,
       18.88850477])
```

让我们将 `scikit-learn` 模型的预测保存为 DataFrame 中的一列:

```python
# Can also provide a design matrix or DataFrame to .predict()
df = df.with_columns(
    sklearn_preds=pl.Series(model.predict(df[["flipper_length_mm", "body_mass_g"]]))
)

df
```

```
shape: (146, 5)
┌───────────────┬───────────────────┬─────────────┬────────────────────┬───────────────┐
│ bill_depth_mm ┆ flipper_length_mm ┆ body_mass_g ┆ pred_bill_depth_mm ┆ sklearn_preds │
│ ---           ┆ ---               ┆ ---         ┆ ---                ┆ ---           │
│ f64           ┆ f64               ┆ f64         ┆ f64                ┆ f64           │
╞═══════════════╪═══════════════════╪═════════════╪════════════════════╪═══════════════╡
│ 18.7          ┆ 181.0             ┆ 3750.0      ┆ 18.322561          ┆ 18.322561     │
│ 17.4          ┆ 186.0             ┆ 3800.0      ┆ 18.445578          ┆ 18.445578     │
│ 18.0          ┆ 195.0             ┆ 3250.0      ┆ 17.721412          ┆ 17.721412     │
│ 19.3          ┆ 193.0             ┆ 3450.0      ┆ 17.997254          ┆ 17.997254     │
│ 20.6          ┆ 190.0             ┆ 3650.0      ┆ 18.263268          ┆ 18.263268     │
│ …             ┆ …                 ┆ …           ┆ …                  ┆ …             │
│ 18.4          ┆ 184.0             ┆ 3475.0      ┆ 17.945735          ┆ 17.945735     │
│ 17.8          ┆ 195.0             ┆ 3450.0      ┆ 18.016911          ┆ 18.016911     │
│ 18.1          ┆ 193.0             ┆ 3750.0      ┆ 18.440503          ┆ 18.440503     │
│ 17.1          ┆ 187.0             ┆ 3700.0      ┆ 18.307657          ┆ 18.307657     │
│ 18.5          ┆ 201.0             ┆ 4000.0      ┆ 18.888505          ┆ 18.888505     │
└───────────────┴───────────────────┴─────────────┴────────────────────┴───────────────┘
```

从上面的预测来看，它们与我们用解析公式计算的结果完全相同！

**分析参数。**

我们可以使用 `.intercept_` 和 `.coef_` 分别向模型询问其截距和斜率。

```python
# There is one intercept term in the model
# Why is this a scalar?
model.intercept_
```

```
np.float64(11.002995277447068)
```

```python
# There are two slope terms in the model
# Why is this an array?
model.coef_
```

```
array([0.00982849, 0.0014775 ])
```

因此，我们的拟合模型如下所示：

$$
\widehat{\texttt{bill\_depth\_mm}} = 11 + 0.0098 * \texttt{flipper\_length\_mm} + 0.0015 * \texttt{body\_mass\_g}
$$

这些参数与我们使用分析公式时的参数相同。

```python
# vs. analytical solutions
theta_using_normal_equation
```

```
array([1.10029953e+01, 9.82848689e-03, 1.47749591e-03])
```

它们看起来是一样的！

## 拟合一般模型

我们为正态方程找到的解只能帮助我们 *拟合* 我们的模型，或者在将多元线性回归作为我们的模型并将均方误差作为损失函数时找到最优参数 $\hat{\theta}$。如何这些软件包，例如 `scikit-learn`，拟合一般模型？

我们在基于微积分和几何的技术来最小化损失时做出了一些重大假设：

* **微积分：**
  * 我们并不总是能代数地求解导数的零点。
* **几何：**
  * 我们并不总是使用均方误差损失的线性模型。

为了设计具有不同损失函数的更复杂模型，我们需要一种新的优化技术：**梯度下降**。

在下一章中，我们将使用这个**迭代算法**来数值计算参数 $\hat{\theta}$ 以**最小化损失**。

## [拓展] 正规方程的时间复杂度

假设封闭形式的解总是最快的方法可能很容易，但对大型数据集评估正规方程在计算上可能极其繁重，并可能需要大量资源来计算。这里我们将探讨这是为什么。

我们知道正规方程的解是 $\hat{\theta} = (\mathbb{X}^T\mathbb{X})^{-1}\mathbb{X}^T\mathbb{Y}$。让我们将其分解并确定此解的计算复杂度。

![Illustration of the normal equation with matrices.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/ols/images/complexity_normal_solution.png)

令 $n$ 为样本数（行数）， $d$ 为特征数（列数）。

* 计算 $(\mathbb{X}^{\top}\mathbb{X})$ 需要 $O(nd^2)$ 时间，反转它再需要 $O(d^3)$ 时间来计算；总体而言， $(\mathbb{X}^{\top}\mathbb{X})^{-1}$ 需要 $O(nd^2) + O(d^3)$ 时间。
 * $\mathbb{X}^{\top}\mathbb{Y}$ 需要 $O(nd)$ 时间。
 * 乘以 $(\mathbb{X}^{\top}\mathbb{X})^{-1}$ 和 $\mathbb{X}^{\top}\mathbb{Y}$ 需要 $O(d^2)$ 时间。

总计，计算正规方程解需要 $O(nd^2) + O(d^3) + O(nd) + O(d^2)$ 时间。我们可以看到 $O(nd^2) + O(d^3)$ 主导了复杂度——这对高维模型和非常大的数据集可能是有问题的。
