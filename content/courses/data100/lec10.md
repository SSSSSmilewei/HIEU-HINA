> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — Learning Outcomes**
> * 理解什么是模型以及如何执行四步建模过程。
> * 定义损失的概念，并熟悉 $L_1$ 和 $L_2$ 损失。
> * 使用最小化技术拟合简单线性回归模型。

到目前为止在本学期中，我们一直专注于分析数据集。我们已经研究了数据科学生命周期的早期阶段，专注于数据分析所需编程工具、可视化技术和数据清洗方法。

本讲座标志着重点的转变。我们将从研究数据集转向实际*使用*我们的数据更好地理解世界。具体来说，接下来的几节讲座将探讨预测建模：生成模型来对我们周围的世界做出一些预测。在本讲座中，我们将介绍设置建模任务的概念框架。在接下来的几节讲座中，我们将通过实施各种类型的模型来将这个框架付诸实践。

## 什么是模型？

模型是对系统的**理想化表示**。系统是一组原则或程序，根据这些原则或程序某事物运行。我们生活在充满系统的世界中：打开灯的过程根据一组特定的规则运行，这些规则决定了电力的流动。任何事件发生的真相通常是复杂的，而且很多时候具体细节是未知的。世界的运作可以被视为它自己的一套巨型程序。模型旨在简化世界，并将其提炼成可操作的部分。

示例：
我们将地球上物体的下落建模为由于重力作用而承受恒定加速度$9.81 m/s^2$。

- 这是一种系统的**近似**描述
- 它不考虑空气阻力、地形等
- 但在实践中，它**足够准确**，足以有用！

### 构建模型的原因

我们为什么要建立模型？就数据科学家和统计学家而言，有三个原因，每个原因对建模的关注点不同。

1. **推断**：理解现象。例如，
    - 父母的身高<ins>与</ins>孩子的身高有何关系？
    - 收入和教育的<ins>相关</ins>性是多少？
    
    我们经常想要简单且可解释的模型来帮助我们理解关系

2. **预测**：对未见数据做出准确预测。一些示例包括：

    - 电子邮件是垃圾邮件还是不是？
    - 生成一篇10页长文章的摘要

    在进行预测时，我们更注重做出极其准确的预测，以牺牲模型的*可解释性较低*或*黑箱*为代价。在深度学习等领域，不可解释的模型很常见。

3. **因果关系**：评估一个事物是否*导致*另一个事物。例如，
   
    - 吸烟<ins>导致</ins>肺癌吗？
    - 工作培训项目<ins>增加</ins>就业和工资？

    这是一个非常困难的问题！大多数统计工具旨在推断关联而非因果。我们不会在Data 100中专注于此任务，但如果你对此感兴趣，可以参加其他关于因果推断的高级课程（如Stat 156、Data 102）！

大多数情况下，我们的目标是在构建**可解释**模型和构建**准确**模型之间取得平衡。

请注意，这三个原因可能会重叠！区别并不总是那么明显。

### [不在范围内] 常见模型类型 

一般来说，模型可以分为两大类：

1. 确定性物理（机械）模型：描述世界如何运作的定律。

    - [行星运动第三定律（1619）](https://en.wikipedia.org/wiki/Kepler%27s_laws_of_planetary_motion#Third_law)：轨道周期的平方与轨道半长轴立方的比值，对于绕相同中心天体运行的所有物体都是相同的。
        - $T^2 \propto R^3$

    - [牛顿运动定律与万有引力定律（1687）](https://en.wikipedia.org/wiki/Newton%27s_laws_of_motion)：牛顿第二运动定律将物体的质量与其加速所需的力之间的关系建模。
        - $F = ma$
        - $F_g = G \frac{m_1 m_2}{r^2}$<br>

2. 概率模型：尝试理解随机过程演化过程的模型。这些模型更通用，可用于描述现实世界中的许多现象。这些模型通常对世界的本质做出简化的假设。

    - [泊松过程模型](https://en.wikipedia.org/wiki/Poisson_point_process)：用于建模在任何时间点以某种概率发生的随机事件，并且在数量上严格递增，例如商店顾客的到访。

注意：这些具体模型不在Data 100的范围内，仅作为动机。

## 简单线性回归

**回归线** 是所有直线中最小化估计均方误差的唯一直线。就像任何一条直线一样，它可以用斜率和y轴截距定义：

- $r = \text{\textbf{correlation}} \text{ between }x \text{ and } y$

- $\text{slope} = r \cdot \frac{\text{Standard Deviation of } y}{\text{Standard Deviation of }x}$

- $y\text{-intercept} = \text{average of }y - \text{slope}\cdot\text{average of }x$

- $\text{regression estimate} = y\text{-intercept} + \text{slope}\cdot\text{}x$

- $\text{residual} =\text{observed }y - \text{regression estimate}$

> **下拉框 — 点击查看代码**

> ```python
> import polars as pl
> import numpy as np
> import matplotlib.pyplot as plt
> import seaborn as sns
> # 设置随机种子以保持一致性 
> np.random.seed(43)
> plt.style.use('default') 
>
> # 生成绘图用的随机噪声
> x = np.linspace(-3, 3, 100)
> y = x * 0.5 - 1 + np.random.randn(100) * 0.3
>
> # 绘制回归线
> sns.regplot(x=x,y=y);```

````

```python
import polars as pl
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
# Set random seed for consistency 
np.random.seed(43)
plt.style.use('default') 

# Generate random noise for plotting
x = np.linspace(-3, 3, 100)
y = x * 0.5 - 1 + np.random.randn(100) * 0.3

# Plot regression line
sns.regplot(x=x,y=y);
```

### Notations and Definitions

For a pair of variables $x$ and $y$ representing our data $\mathcal{D} = \{(x_1, y_1), (x_2, y_2), \dots, (x_n, y_n)\}$, we denote their means/averages as $\bar x$ and $\bar y$ and standard deviations as $\sigma_x$ and $\sigma_y$.

#### Standard Units
A variable is represented in standard units if the following are true:

1. 0 in standard units is equal to the mean ($\bar{x}$) in the original variable's units.
2. An increase of 1 standard unit is an increase of 1 standard deviation ($\sigma_x$) in the original variable's units.

To convert a variable $x_i$ into standard units, we subtract its mean from it and divide it by its standard deviation. For example, $x_i$ in standard units is $\frac{x_i - \bar x}{\sigma_x}$.

#### Correlation

The correlation ($r$) is the average of the product of $x$ and $y$, both measured in *standard units*.

In general,

$$r = \frac{1}{n} \sum_{i=1}^n (\frac{x_i - \bar{x}}{\sigma_x})(\frac{y_i - \bar{y}}{\sigma_y})$$

However, when $\bar{x} = 0$, $\bar{y} = 0$, $\sigma_x = 1$ **and** $\sigma_y = 1$ — that is, when $x$ and $y$ are both in standard units, which is when all four hold together —

$$r = \frac{1}{n} \sum_{i=1}^{n} x_i y_i$$

This simpler formula is convenient to work with when possible.

1. Correlation measures the strength of a **linear association** between two variables.
2. Correlations range between -1 and 1: $|r| \leq 1$, with $r=1$ indicating perfect positive linear association, and $r=-1$ indicating perfect negative association. The closer $r$ is to $0$, the weaker the linear association is.
3. Correlation says nothing about causation and non-linear association. Correlation does **not** imply causation. When $r = 0$, the two variables are uncorrelated. However, they could still be related through some non-linear relationship.

For an intuitive understanding of correlation, when $x_i$ and $y_i$ have the same sign (in standard units), the ($x_i$, $y_i$) pair contributes <ins>positively</ins> to correlation. *Opposite* signs contribute <ins>negatively</ins>.

`> **dropdown — Click to see the code**
> :open: false
def plot_and_get_corr(ax, x, y, title):
    ax.set_xlim(-3, 3)
    ax.set_ylim(-3, 3)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.scatter(x, y, alpha = 0.73)
    r = np.corrcoef(x, y)[0, 1]
    ax.set_title(title + " (corr: {})".format(r.round(2)))
    return r

fig, axs = plt.subplots(2, 2, figsize = (10, 10))

# Just noise
x1, y1 = np.random.randn(2, 100)
corr1 = plot_and_get_corr(axs[0, 0], x1, y1, title = "noise")

# Strong linear
x2 = np.linspace(-3, 3, 100)
y2 = x2 * 0.5 - 1 + np.random.randn(100) * 0.3
corr2 = plot_and_get_corr(axs[0, 1], x2, y2, title = "strong linear")

# Unequal spread
x3 = np.linspace(-3, 3, 100)
y3 = - x3/3 + np.random.randn(100)*(x3)/2.5
corr3 = plot_and_get_corr(axs[1, 0], x3, y3, title = "strong linear")
extent = axs[1, 0].get_window_extent().transformed(fig.dpi_scale_trans.inverted())

# Strong non-linear
x4 = np.linspace(-3, 3, 100)
y4 = 2*np.sin(x3 - 1.5) + np.random.randn(100) * 0.3
corr4 = plot_and_get_corr(axs[1, 1], x4, y4, title = "strong non-linear")

plt.show()
```
````

```python
def plot_and_get_corr(ax, x, y, title):
    ax.set_xlim(-3, 3)
    ax.set_ylim(-3, 3)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.scatter(x, y, alpha = 0.73)
    r = np.corrcoef(x, y)[0, 1]
    ax.set_title(title + " (corr: {})".format(r.round(2)))
    return r

fig, axs = plt.subplots(2, 2, figsize = (10, 10))

# Just noise
x1, y1 = np.random.randn(2, 100)
corr1 = plot_and_get_corr(axs[0, 0], x1, y1, title = "noise")

# Strong linear
x2 = np.linspace(-3, 3, 100)
y2 = x2 * 0.5 - 1 + np.random.randn(100) * 0.3
corr2 = plot_and_get_corr(axs[0, 1], x2, y2, title = "strong linear")

# Unequal spread
x3 = np.linspace(-3, 3, 100)
y3 = - x3/3 + np.random.randn(100)*(x3)/2.5
corr3 = plot_and_get_corr(axs[1, 0], x3, y3, title = "strong linear")
extent = axs[1, 0].get_window_extent().transformed(fig.dpi_scale_trans.inverted())

# Strong non-linear
x4 = np.linspace(-3, 3, 100)
y4 = 2*np.sin(x3 - 1.5) + np.random.randn(100) * 0.3
corr4 = plot_and_get_corr(axs[1, 1], x4, y4, title = "strong non-linear")

plt.show()
```

### 替代形式

当变量$y$和$x$用*标准单位*衡量时，用于基于$x$预测$y$的回归线斜率为$r$，并经过原点。

 $$\hat{y}_{su} = r \cdot x_{su}$$

请注意，当r = 1时，我们可以获得完美的预测！

![标准单位下的回归线](https://ds100.org/course-notes/modeling_slr/images/reg_line_1.png)

- 在原始单位中，这将变为

$$\frac{\hat{y} - \bar{y}}{\sigma_y} = r \cdot \frac{x - \bar{x}}{\sigma_x}$$

![原始单位下的回归线](https://ds100.org/course-notes/modeling_slr/images/reg_line_2.png)

### 推导过程

从上往下，我们有回归线的声明形式，我们想要证明它等价于最优线性回归线： $\hat{y} = \hat{a} + \hat{b}x$。

回顾：

- $\hat{b} = r \cdot \frac{\text{Standard Deviation of }y}{\text{Standard Deviation of }x}$
- $\hat{a} = \text{average of }y - \text{slope}\cdot\text{average of }x$

> **提示 —— 证明**
>
> $$\frac{\hat{y} - \bar{y}}{\sigma_y} = r \cdot \frac{x - \bar{x}}{\sigma_x}$$
>
> 乘以 $\sigma_y$，并在两边加上 $\bar{y}$。
>
> $$\hat{y} = \sigma_y \cdot r \cdot \frac{x - \bar{x}}{\sigma_x} + \bar{y}$$
>
> 将系数 $\sigma_{y}\cdot r$ 分发到 $\frac{x - \bar{x}}{\sigma_x}$ 项
>
> $$\hat{y} = (\frac{r\sigma_y}{\sigma_x} ) \cdot x + (\bar{y} - (\frac{r\sigma_y}{\sigma_x} ) \bar{x})$$
>
> 我们现在看到我们有一条与声明匹配的线：
>
> - 斜率： $r\cdot\frac{\text{SD of y}}{\text{SD of x}} = r\cdot\frac{\sigma_y}{\sigma_x}$
> - 截距： $\bar{y} - \text{slope}\cdot \bar{x}$
>
> 注意第 i 个数据点的误差是： $e_i = y_i - \hat{y_i}$

## 建模过程

在高层次上，模型是对系统的一种表示。在 Data 100 中，我们将模型视为描述变量之间关系的某种数学规则。

我们建模的是哪些变量？通常，我们使用收集数据的样本中的变量子集来建模此数据中的另一个变量。为了更正式地说明这一点，假设我们有以下数据集 $\mathcal{D}$：

$$\mathcal{D} = \{(x_1, y_1), (x_2, y_2), ..., (x_n, y_n)\}$$

每个数值对$(x_i, y_i)$表示一个数据点。在建模设置中，我们称这些为**观测值**。$y_i$是我们试图建模的因变量，也称为**输出**或**响应**。$x_i$是输入到模型中以进行预测的自变量，也称为**特征**。

我们在建模中的目标是使用观测数据$\mathcal{D}$来预测因变量$y_i$。我们将每个预测表示为$\hat{y}_i$（读作：“y hat sub i”）。

我们如何生成这些预测？我们将在接下来的几节课中遇到的模型的一些示例如下所示：

$$\hat{y}_i = \theta$$

$$\hat{y}_i = \theta_0 + \theta_1 x_i$$

上面的示例称为**参数模型**。它们将收集的数据$x_i$与我们做出的预测$\hat{y}_i$联系起来。使用几个参数（$\theta$，$\theta_0$，$\theta_1$）来描述$x_i$和$\hat{y}_i$之间的关系。

请注意，我们并不立即知道这些参数的值。虽然特征$x_i$取自我们观察到的数据，但我们需要自己决定要给予$\theta$，$\theta_0$和$\theta_1$什么值。这是参数建模的核心：*我们应该选择什么参数值，才能让我们的模型做出尽可能最好的预测？*

$\hat{\theta}$是基于样本的参数$\theta$的估计值。“帽子”表示估计量或预测量。例如，$\hat{y}$是一个预测。$\hat{\theta}$是从数据中估计出来的。

在我们继续之前，请注意，并非所有统计模型都有参数！k-Nearest Neighbor 分类器（来自 Data 8）和 KDE 是**非参数**模型。

为了选择我们的模型参数，我们将遵循**建模过程**。

1. **选择模型**：我们应该如何<ins>表示</ins>这个世界？
2. **选择损失函数**：我们如何量化预测<ins>误差</ins>？
3. **拟合模型**：给定我们的数据，我们应该如何<ins>选择</ins>模型的最佳参数？
4. **评估模型性能**：我们应该如何<ins>评估</ins>这个过程是否产生了一个好的模型？

## 选择模型

我们第一步是选择模型：定义描述特征之间、$x_i$和预测$\hat{y}_i$之间关系的数学规则。

在 [Data 8](https://inferentialthinking.com/chapters/15/4/Least_Squares_Regression.html)，你学习了**简单线性回归（SLR）模型**。你学到模型的形式为：

$$\hat{y}_i = a + bx_i$$

在 Data 100 中，我们将使用略有不同的符号：我们将$a$替换为$\theta_0$，$b$替换为$\theta_1$。这将使我们能在课程后期探索更复杂的模型时使用相同的符号。

$$\hat{y}_i = \theta_0 + \theta_1 x_i$$

简单线性回归模型的参数是 $\theta_0$，也称为截距项，以及 $\theta_1$，也称为斜率项。为了创建一个有效的模型，我们希望为 $\theta_0$ 和 $\theta_1$ 选择最准确预测输出变量的值。“最佳”拟合模型参数有专门的名字： $\hat{\theta}_0$ 和 $\hat{\theta}_1$；它们是允许我们的模型生成最佳可能预测的特定参数值。

在 Data 8 中，你学到了最佳简单线性回归模型参数是：

$$\hat{\theta}_0 = \bar{y} - \hat{\theta}_1\bar{x} \qquad \qquad \hat{\theta}_1 = r \frac{\sigma_y}{\sigma_x}$$

符号注释快速提醒：

* $\bar{y}$ 和 $\bar{x}$ 分别表示 $y$ 和 $x$ 的均值
* $\sigma_y$ 和 $\sigma_x$ 表示 $y$ 和 $x$ 的标准差
* $r$ 是 [相关系数](https://inferentialthinking.com/chapters/15/1/Correlation.html#the-correlation-coefficient)，定义为 $x$ 和 $y$ 的乘积的平均值，以标准单位衡量： $\frac{1}{n} \sum_{i=1}^n (\frac{x_i-\bar{x}}{\sigma_x})(\frac{y_i-\bar{y}}{\sigma_y})$

在 Data 100 中，我们想要理解*如何*推导这些最佳模型系数。为此，我们将引入损失函数的概念。

## 选择损失函数

我们已经讨论了创建“最佳”可能预测的想法。这就提出了一个问题：我们如何判断模型的预测是“好”还是“坏”？

**损失函数**描述了特定模型或模型参数选择所产生的成本、误差或拟合程度。这个函数 $L(y, \hat{y})$量化了我们模型对收集数据中的真实观察值的一个单独预测有多“差”或“偏离”。 

特定模型的损失函数选择将影响估计的准确性和计算成本，它还取决于手头的估计任务。例如，

* 输出是定量还是定性？
* 异常值重要吗？
* 所有误差是否代价相同？（例如，癌症检测的假阴性可能比假阳性更危险） 

无论使用哪种特定函数，损失函数应遵循两个基本原则：

* 如果预测 $\hat{y}_i$ 接近实际值 $y_i$，损失应低。
* 如果预测 $\hat{y}_i$ 远离实际值 $y_i$，损失应高。

为什么我们不直接将残差 $y_i - \hat{y}_i$ 本身用作损失函数？
残差可以是正的或负的，所以大的负误差可能抵消大的正误差。
相反，像平方损失和绝对损失这样的损失函数度量预测误差的大小，而没有这种抵消。

**平方损失**，也称为**L2损失**，计算损失为观测值 $y_i$ 与预测值 $\hat{y}_i$ 之差的平方：

$$L(y_i, \hat{y}_i) = (y_i - \hat{y}_i)^2$$

**绝对损失**，也称为 **L1 损失**，将损失计算为观测 $y_i$ 与预测 $\hat{y}_i$ 之间的绝对差：

$$L(y_i, \hat{y}_i) = |y_i - \hat{y}_i|$$

L1 和 L2 损失为我们提供了量化模型在单个数据点上表现的工具。这是一个良好的开端，但理想情况下，我们希望了解我们的模型在*整个*数据集上的表现。一种自然的方法是计算数据集中所有数据点的平均损失。这被称为 **代价函数**，$\hat{R}(\theta)$：

$$\hat{R}(\theta) = \frac{1}{n} \sum^n_{i=1} L(y_i, \hat{y}_i)$$

代价函数在统计学文献中有许多名称。你可能还会遇到以下术语：

* 经验风险（这就是我们给代价函数命名为 $R$ 的原因）
* 误差函数
* 平均损失

我们可以将我们的 L1 和 L2 损失代入代价函数的定义中。**均方误差（MSE）** 是数据集上的平均平方损失：

$$\text{MSE} = \frac{1}{n} \sum_{i=1}^n (y_i - \hat{y}_i)^2$$

**平均绝对误差（MAE）** 是数据集上的平均绝对损失：

$$\text{MAE}= \frac{1}{n} \sum_{i=1}^n |y_i - \hat{y}_i|$$

## 拟合模型

现在我们已经明确了损失函数的概念，可以回到最初的目标——选择模型参数。具体来说，我们希望选择一组最佳的模型参数，使模型在数据集上的成本最小化。这个过程称为拟合模型。

根据微积分知识，当（1）函数的一阶导数等于零且（2）其二阶导数为正时，该函数被最小化。我们通常将要被最小化的函数称为**目标函数**（我们的目标是找到其最小值）。

要找到最优模型参数，我们：

1. 对成本函数关于该参数求导
2. 将导数设置为0
3. 求解该参数

我们对模型中的每个参数重复这个过程。目前，我们将忽略二阶导数条件。

为了帮助我们理解这个过程，让我们通过使用均方误差作为我们的损失函数来推导简单线性回归的最优模型参数来实际应用它。记住：虽然符号看起来可能很棘手，但我们所做的只是遵循上面的三个步骤！简单线性回归模型与平方损失的结合被称为**最小二乘回归**。

步骤1：对损失函数关于每个模型参数求导。我们将SLR模型$\hat{y}_i = \theta_0+\theta_1 x_i$代入上述均方误差的定义，并分别对$\theta_0$和$\theta_1$求导。

$$\text{MSE} = \frac{1}{n} \sum_{i=1}^{n} (y_i - \hat{y}_i)^2 = \frac{1}{n} \sum_{i=1}^{n} (y_i - \theta_0 - \theta_1 x_i)^2$$

$$\frac{\partial}{\partial \theta_0} \text{MSE} = \frac{-2}{n} \sum_{i=1}^{n} (y_i - \theta_0 - \theta_1 x_i)$$

$$\frac{\partial}{\partial \theta_1} \text{MSE} = \frac{-2}{n} \sum_{i=1}^{n} (y_i - \theta_0 - \theta_1 x_i)x_i$$

让我们更深入地详细推导这些过程，从均方误差关于$\theta_0$的导数开始。

根据我们上面的均方误差，我们知道：

$$\frac{\partial}{\partial \theta_0} \text{MSE} = \frac{\partial}{\partial \theta_0} \frac{1}{n} \sum_{i=1}^{n} {(y_i - \theta_0 - \theta_1 x_i)}^{2}$$

注意到求和的导数等同于导数的和，这就变成了：

$$ = \frac{1}{n} \sum_{i=1}^{n} \frac{\partial}{\partial \theta_0} {(y_i - \theta_0 - \theta_1 x_i)}^{2}$$

然后我们可以应用链式法则。

$$ = \frac{1}{n} \sum_{i=1}^{n} 2 (y_i - \theta_0 - \theta_1 x_i)(-1)$$

最后，我们可以简化常数，留下我们的答案。

$$\frac{\partial}{\partial \theta_0} \text{MSE} = \frac{-2}{n} \sum_{i=1}^{n}{(y_i - \theta_0 - \theta_1 x_i)}$$

按照相同的步骤，我们可以求MSE对 $\theta_1$ 的导数。

$$\frac{\partial}{\partial \theta_1} \text{MSE} = \frac{\partial}{\partial \theta_1} \frac{1}{n} \sum_{i=1}^{n} {(y_i - \theta_0 - \theta_1 x_i)}^{2}$$

$$ = \frac{1}{n} \sum_{i=1}^{n} \frac{\partial}{\partial \theta_1} {(y_i - \theta_0 - \theta_1 x_i)}^{2}$$

$$ = \frac{1}{n} \sum_{i=1}^{n} 2 \dot{(y_i - \theta_0 - \theta_1 x_i)}\dot(-x_i)$$

$$= \frac{-2}{n} \sum_{i=1}^{n} {(y_i - \theta_0 - \theta_1 x_i)}x_i$$

步骤 2：将导数设置为 0。简化各项后，这产生了两个**估计方程**。模型参数的最佳集合 $(\hat{\theta}_0, \hat{\theta}_1)$ *必须* 满足这两个最优条件。

$$0 = \frac{-2}{n} \sum_{i=1}^{n} (y_i - \hat{\theta}_0 - \hat{\theta}_1 x_i) \Longleftrightarrow \frac{1}{n}\sum_{i=1}^{n} (y_i - \hat{y}_i) = 0$$

$$0 = \frac{-2}{n} \sum_{i=1}^{n} (y_i - \hat{\theta}_0 - \hat{\theta}_1 x_i)x_i \Longleftrightarrow \frac{1}{n}\sum_{i=1}^{n} (y_i - \hat{y}_i)x_i = 0$$

这些估计方程还为我们提供了关于拟合的简单线性回归模型的有用直觉：

- 残差和为零：$\sum_{i=1}^n (y_i - \hat{y}_i) = 0$。
- 残差与预测变量正交：$\sum_{i=1}^n (y_i - \hat{y}_i)x_i = 0$。

换句话说，这些方程不仅帮助我们推导出参数估计值；它们还告诉我们拟合模型必须满足的性质。

第三步：求解估计方程以计算$\hat{\theta}_0$和$\hat{\theta}_1$的估计值。

取第一个方程给出$\hat{\theta}_0$的估计值：

$$\frac{1}{n} \sum_{i=1}^n (y_i - \hat{\theta}_0 - \hat{\theta}_1 x_i) = 0 $$ 

$$\left(\frac{1}{n} \sum_{i=1}^n y_i \right) - \hat{\theta}_0 - \hat{\theta}_1\left(\frac{1}{n} \sum_{i=1}^n x_i \right) = 0$$

$$ \hat{\theta}_0 = \bar{y} - \hat{\theta}_1 \bar{x}$$

稍作调整，第二个方程给出$\hat{\theta}_1$的估计值。从第一个估计方程中乘以$\bar{x}$开始，然后从第二个估计方程中减去结果。

$$\frac{1}{n} \sum_{i=1}^n (y_i - \hat{y}_i)x_i - \frac{1}{n} \sum_{i=1}^n (y_i - \hat{y}_i)\bar{x} = 0 $$

$$\frac{1}{n} \sum_{i=1}^n (y_i - \hat{y}_i)(x_i - \bar{x}) = 0 $$

接下来，插入 $\hat{y}_i = \hat{\theta}_0 + \hat{\theta}_1 x_i = \bar{y} + \hat{\theta}_1(x_i - \bar{x})$：

$$\frac{1}{n} \sum_{i=1}^n (y_i - \bar{y} - \hat{\theta}_1(x_i - \bar{x}))(x_i - \bar{x}) = 0 $$

$$\frac{1}{n} \sum_{i=1}^n (y_i - \bar{y})(x_i - \bar{x}) = \hat{\theta}_1 \times \frac{1}{n} \sum_{i=1}^n (x_i - \bar{x})^2
$$

通过使用相关性 $\left(r = \frac{1}{n} \sum_{i=1}^n (\frac{x_i-\bar{x}}{\sigma_x})(\frac{y_i-\bar{y}}{\sigma_y}) \right)$ 的定义和标准差 $\left(\sigma_x = \sqrt{\frac{1}{n} \sum_{i=1}^n (x_i - \bar{x})^2} \right)$，我们可以得出以下结论：

$$r \sigma_x \sigma_y = \hat{\theta}_1 \times \sigma_x^2$$

$$\hat{\theta}_1 = r \frac{\sigma_y}{\sigma_x}$$

就像在Data 8中给出的那样！

记住，这个推导使用MSE成本函数找到了SLR的最佳模型参数。如果我们使用了不同的模型或不同的损失函数，我们很可能找到最佳模型参数的不同值。但是，无论使用什么模型和损失函数，我们都可以*总是*遵循这三个步骤来拟合模型。

## 评估SLR模型

现在我们已经探索了（1）选择模型、（2）选择损失函数和（3）拟合模型背后的数学，我们还有一个最后的问题——这个“最佳”拟合模型的预测有多“好”？要确定这一点，我们可以：

1. 可视化数据并计算统计量：
   - 绘制原始数据。
   - 计算每个列的均值和标准差。如果我们的预测的均值和标准差与原始观测$y_i$的接近，我们可能倾向于说我们的模型做得不错。
   - （如果我们正在拟合线性模型）计算相关系数$r$。特征变量和响应变量之间的相关系数的较大绝对值也可能表明我们的模型做得不错。    

2. 性能指标：

   - 我们可以采用**均方根误差（RMSE）**。
     - 它是均方误差（MSE）的平方根，MSE是我们为了确定最佳模型参数而一直在最小化的平均损失。
     - RMSE的单位与$y$相同。
     - 较低的RMSE表示更“准确”的预测，因为我们对数据的“平均损失”较低。
   $$\text{RMSE} = \sqrt{\frac{1}{n} \sum_{i=1}^n (y_i - \hat{y}_i)^2}$$

3. 可视化：
   - 查看$e_i = y_i - \hat{y_i}$的残差图，以可视化实际值和预测值之间的差异。一个好的残差图不应在输入/特征$x_i$和残差值$e_i$之间显示任何模式。

为了说明这个过程，让我们看看**安斯库姆四重奏**。

### 四个神秘数据集（安斯库姆的四重奏）

让我们看看四个不同的数据集。

```python
import numpy as np
import polars as pl
import matplotlib.pyplot as plt
%matplotlib inline
import seaborn as sns
import itertools
from mpl_toolkits.mplot3d import Axes3D
```

> **下拉菜单 — 点击查看代码**

> :open: false
> # 字体大小辅助
> def adjust_fontsize(size=None):
>     SMALL_SIZE = 8
>     MEDIUM_SIZE = 10
>     BIGGER_SIZE = 12
>     if size != None:
>         SMALL_SIZE = MEDIUM_SIZE = BIGGER_SIZE = size
>
>     plt.rc("font", size=SMALL_SIZE)  # 控制默认文本大小
>     plt.rc("axes", titlesize=SMALL_SIZE)  # 坐标轴标题的字体大小
>     plt.rc("axes", labelsize=MEDIUM_SIZE)  # x 和 y 标签的字体大小
>     plt.rc("xtick", labelsize=SMALL_SIZE)  # 刻度标签的字体大小
>     plt.rc("ytick", labelsize=SMALL_SIZE)  # 刻度标签的字体大小
>     plt.rc("legend", fontsize=SMALL_SIZE)  # 图例字体大小
>     plt.rc("figure", titlesize=BIGGER_SIZE)  # 图标题的字体大小
>
>
> # 辅助函数
> def standard_units(x):
>     return (x - np.mean(x)) / np.std(x)
>
>
> def correlation(x, y):
>     return np.mean(standard_units(x) * standard_units(y))
>
>
> def slope(x, y):
>     return correlation(x, y) * np.std(y) / np.std(x)
>
>
> def intercept(x, y):
>     return np.mean(y) - slope(x, y) * np.mean(x)
>
>
> def fit_least_squares(x, y):
>     theta_0 = intercept(x, y)
>     theta_1 = slope(x, y)
>     return theta_0, theta_1
>
>
> def predict(x, theta_0, theta_1):
>     return theta_0 + theta_1 * x
>
>
> def compute_mse(y, yhat):
>     return np.mean((y - yhat) ** 2)
>
>
> plt.style.use("default")  # 恢复默认 matplotlib 样式

````

```python
# Big font helper
def adjust_fontsize(size=None):
    SMALL_SIZE = 8
    MEDIUM_SIZE = 10
    BIGGER_SIZE = 12
    if size != None:
        SMALL_SIZE = MEDIUM_SIZE = BIGGER_SIZE = size

    plt.rc("font", size=SMALL_SIZE)  # controls default text sizes
    plt.rc("axes", titlesize=SMALL_SIZE)  # fontsize of the axes title
    plt.rc("axes", labelsize=MEDIUM_SIZE)  # fontsize of the x and y labels
    plt.rc("xtick", labelsize=SMALL_SIZE)  # fontsize of the tick labels
    plt.rc("ytick", labelsize=SMALL_SIZE)  # fontsize of the tick labels
    plt.rc("legend", fontsize=SMALL_SIZE)  # legend fontsize
    plt.rc("figure", titlesize=BIGGER_SIZE)  # fontsize of the figure title


# Helper functions
def standard_units(x):
    return (x - np.mean(x)) / np.std(x)


def correlation(x, y):
    return np.mean(standard_units(x) * standard_units(y))


def slope(x, y):
    return correlation(x, y) * np.std(y) / np.std(x)


def intercept(x, y):
    return np.mean(y) - slope(x, y) * np.mean(x)


def fit_least_squares(x, y):
    theta_0 = intercept(x, y)
    theta_1 = slope(x, y)
    return theta_0, theta_1


def predict(x, theta_0, theta_1):
    return theta_0 + theta_1 * x


def compute_mse(y, yhat):
    return np.mean((y - yhat) ** 2)


plt.style.use("default")  # Revert style to default mpl
```

`> **dropdown — Click to see the code**
> ```
> plt.style.use("default")  # Revert style to default mpl
> NO_VIZ, RESID, RESID_SCATTER = range(3)
>
>
> def least_squares_evaluation(x, y, visualize=NO_VIZ):
>     # statistics
>     print(f"x_mean : {np.mean(x):.2f}, y_mean : {np.mean(y):.2f}")
>     print(f"x_stdev: {np.std(x):.2f}, y_stdev: {np.std(y):.2f}")
>     print(f"r = Correlation(x, y): {correlation(x, y):.3f}")
>
>     # Performance metrics
>     ahat, bhat = fit_least_squares(x, y)
>     yhat = predict(x, ahat, bhat)
>     print(f"theta_0: {ahat:.2f}, theta_1: {bhat:.2f}")
>     print(f"RMSE: {np.sqrt(compute_mse(y, yhat)):.3f}")
>
>     # visualization
>     fig, ax_resid = None, None
>     if visualize == RESID_SCATTER:
>         fig, axs = plt.subplots(1, 2, figsize=(8, 3))
>         axs[0].scatter(x, y)
>         axs[0].plot(x, yhat)
>         axs[0].set_title("LS fit")
>         ax_resid = axs[1]
>     elif visualize == RESID:
>         fig = plt.figure(figsize=(4, 3))
>         ax_resid = plt.gca()
>
>     if ax_resid is not None:
>         ax_resid.scatter(x, y - yhat, color="red")
>         ax_resid.plot([4, 14], [0, 0], color="black")
>         ax_resid.set_title("Residuals")
>
>     return fig
````

```python
plt.style.use("default")  # Revert style to default mpl
NO_VIZ, RESID, RESID_SCATTER = range(3)


def least_squares_evaluation(x, y, visualize=NO_VIZ):
    # statistics
    print(f"x_mean : {np.mean(x):.2f}, y_mean : {np.mean(y):.2f}")
    print(f"x_stdev: {np.std(x):.2f}, y_stdev: {np.std(y):.2f}")
    print(f"r = Correlation(x, y): {correlation(x, y):.3f}")

    # Performance metrics
    ahat, bhat = fit_least_squares(x, y)
    yhat = predict(x, ahat, bhat)
    print(f"theta_0: {ahat:.2f}, theta_1: {bhat:.2f}")
    print(f"RMSE: {np.sqrt(compute_mse(y, yhat)):.3f}")

    # visualization
    fig, ax_resid = None, None
    if visualize == RESID_SCATTER:
        fig, axs = plt.subplots(1, 2, figsize=(8, 3))
        axs[0].scatter(x, y)
        axs[0].plot(x, yhat)
        axs[0].set_title("LS fit")
        ax_resid = axs[1]
    elif visualize == RESID:
        fig = plt.figure(figsize=(4, 3))
        ax_resid = plt.gca()

    if ax_resid is not None:
        ax_resid.scatter(x, y - yhat, color="red")
        ax_resid.plot([4, 14], [0, 0], color="black")
        ax_resid.set_title("Residuals")

    return fig
```

> **下拉菜单 — 点击查看代码**

> ```
> # 加载四个不同的数据集：I、II、III、IV
> x = [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5]
> y1 = [8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68]
> y2 = [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74]
> y3 = [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73]
> x4 = [8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8]
> y4 = [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89]
>
> anscombe = {
>     "I": pl.DataFrame({"x": x, "y": y1}),
>     "II": pl.DataFrame({"x": x, "y": y2}),
>     "III": pl.DataFrame({"x": x, "y": y3}),
>     "IV": pl.DataFrame({"x": x4, "y": y4}),
> }
>
> # 绘制散点图和最佳拟合线
> fig, axs = plt.subplots(2, 2, figsize=(10, 10))
>
> for i, dataset in enumerate(["I", "II", "III", "IV"]):
>     ans = anscombe[dataset]
>     x, y = ans["x"].to_numpy(), ans["y"].to_numpy()
>     ahat, bhat = fit_least_squares(x, y)
>     yhat = predict(x, ahat, bhat)
>     axs[i // 2, i % 2].scatter(x, y, alpha=0.6, color="red")  # 绘制x、y点
>     axs[i // 2, i % 2].plot(x, yhat)  # 绘制最佳拟合线
>     axs[i // 2, i % 2].set_xlabel(f"$x_{i+1}$")
>     axs[i // 2, i % 2].set_ylabel(f"$y_{i+1}$")
>     axs[i // 2, i % 2].set_title(f"Dataset {dataset}")
>
> plt.show()
> ```

````

```python
# Load in four different datasets: I, II, III, IV
x = [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5]
y1 = [8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68]
y2 = [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74]
y3 = [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73]
x4 = [8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8]
y4 = [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89]

anscombe = {
    "I": pl.DataFrame({"x": x, "y": y1}),
    "II": pl.DataFrame({"x": x, "y": y2}),
    "III": pl.DataFrame({"x": x, "y": y3}),
    "IV": pl.DataFrame({"x": x4, "y": y4}),
}

# Plot the scatter plot and line of best fit
fig, axs = plt.subplots(2, 2, figsize=(10, 10))

for i, dataset in enumerate(["I", "II", "III", "IV"]):
    ans = anscombe[dataset]
    x, y = ans["x"].to_numpy(), ans["y"].to_numpy()
    ahat, bhat = fit_least_squares(x, y)
    yhat = predict(x, ahat, bhat)
    axs[i // 2, i % 2].scatter(x, y, alpha=0.6, color="red")  # plot the x, y points
    axs[i // 2, i % 2].plot(x, yhat)  # plot the line of best fit
    axs[i // 2, i % 2].set_xlabel(f"$x_{i+1}$")
    axs[i // 2, i % 2].set_ylabel(f"$y_{i+1}$")
    axs[i // 2, i % 2].set_title(f"Dataset {dataset}")

plt.show()
```

While these four sets of datapoints look very different, they have the *same* mean $\bar x$ and standard deviation $\sigma_x$ exactly, and they agree so closely on $\bar y$, $\sigma_y$, correlation $r$ and RMSE that no summary statistic tells them apart. Watch the printout below carefully: $r$ reads 0.816 for three of them and 0.817 for the fourth, which is as much difference as four wildly different datasets manage to show. If we only look at these statistics, we would probably be inclined to say that these datasets are similar.

```python
for dataset in ["I", "II", "III", "IV"]:
    print(f">>> Dataset {dataset}:")
    ans = anscombe[dataset]
    fig = least_squares_evaluation(ans["x"].to_numpy(), ans["y"].to_numpy(), visualize=NO_VIZ)
    print()
    print()
```

```
>>> Dataset I:
x_mean : 9.00, y_mean : 7.50
x_stdev: 3.16, y_stdev: 1.94
r = Correlation(x, y): 0.816
theta_0: 3.00, theta_1: 0.50
RMSE: 1.119


>>> Dataset II:
x_mean : 9.00, y_mean : 7.50
x_stdev: 3.16, y_stdev: 1.94
r = Correlation(x, y): 0.816
theta_0: 3.00, theta_1: 0.50
RMSE: 1.119


>>> Dataset III:
x_mean : 9.00, y_mean : 7.50
x_stdev: 3.16, y_stdev: 1.94
r = Correlation(x, y): 0.816
theta_0: 3.00, theta_1: 0.50
RMSE: 1.118


>>> Dataset IV:
x_mean : 9.00, y_mean : 7.50
x_stdev: 3.16, y_stdev: 1.94
r = Correlation(x, y): 0.817
theta_0: 3.00, theta_1: 0.50
RMSE: 1.118


```

We may also wish to visualize the model's **residuals**, defined as the difference between the observed and predicted $y_i$ value ($e_i = y_i - \hat{y}_i$). This gives a high-level view of how "off" each prediction is from the true observed value. Recall that you explored this concept in [Data 8](https://inferentialthinking.com/chapters/15/5/Visual_Diagnostics.html?highlight=heteroscedasticity#detecting-heteroscedasticity): a good regression fit should display no clear pattern in its plot of residuals. The residual plots for Anscombe's quartet are displayed below. Note how only the first plot shows no clear pattern to the magnitude of residuals. This is an indication that SLR is not the best choice of model for the remaining three sets of points.

`> **dropdown — Click to see the code**
> ```
> # Residual visualization
> fig, axs = plt.subplots(2, 2, figsize=(10, 10))
>
> for i, dataset in enumerate(["I", "II", "III", "IV"]):
>     ans = anscombe[dataset]
>     x, y = ans["x"].to_numpy(), ans["y"].to_numpy()
>     ahat, bhat = fit_least_squares(x, y)
>     yhat = predict(x, ahat, bhat)
>     axs[i // 2, i % 2].scatter(
>         x, y - yhat, alpha=0.6, color="red"
>     )  # plot the x, y points
>     axs[i // 2, i % 2].plot(
>         x, np.zeros_like(x), color="black"
>     )  # plot the residual line
>     axs[i // 2, i % 2].set_xlabel(f"$x_{i+1}$")
>     axs[i // 2, i % 2].set_ylabel(f"$e_{i+1}$")
>     axs[i // 2, i % 2].set_title(f"Dataset {dataset} Residuals")
>
> plt.show()
````

```python
# Residual visualization
fig, axs = plt.subplots(2, 2, figsize=(10, 10))

for i, dataset in enumerate(["I", "II", "III", "IV"]):
    ans = anscombe[dataset]
    x, y = ans["x"].to_numpy(), ans["y"].to_numpy()
    ahat, bhat = fit_least_squares(x, y)
    yhat = predict(x, ahat, bhat)
    axs[i // 2, i % 2].scatter(
        x, y - yhat, alpha=0.6, color="red"
    )  # plot the x, y points
    axs[i // 2, i % 2].plot(
        x, np.zeros_like(x), color="black"
    )  # plot the residual line
    axs[i // 2, i % 2].set_xlabel(f"$x_{i+1}$")
    axs[i // 2, i % 2].set_ylabel(f"$e_{i+1}$")
    axs[i // 2, i % 2].set_title(f"Dataset {dataset} Residuals")

plt.show()
```
