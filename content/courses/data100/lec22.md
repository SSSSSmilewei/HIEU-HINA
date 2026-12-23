> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — Learning Outcomes**
> * 理解回归与分类之间的区别
> * 推导用于对数据进行分类的逻辑回归模型
> * 理解在所选阈值下的决策边界的含义

到目前为止，在本课程中，我们专注于**回归**任务——即从给定数据集中预测*无界数值量*。我们讨论了优化、特征工程和正则化，所有这些都发生在执行回归以预测某个量度的背景下。

现在我们对建模过程有了深入理解，让我们扩展我们对可能建模任务的认识。

## 分类（Classification）

在接下来的两节课中，我们将解决**分类**任务。分类问题的目标是将数据分类为*类别*。与回归不同，在回归中我们预测了数值输出，分类涉及预测某种**分类变量**，或**响应**，$y$。分类任务的示例包括：

* 根据失误率预测哪支球队获胜
* 根据总餐费预测一餐的星期几
* 根据汽车马力预测汽车型号

有几种不同的分类类型：

* **二元分类**：将数据分类为两个类别，响应$y$要么为0要么为1
* **多类分类**：将数据分类为多个类别（例如，图像标注、句子中的下一个词等）

我们可以通过进一步组合多个相关的分类预测（例如，翻译、语音识别等）来通过结构化预测任务来解决复杂问题。

在 Data 100 中，我们将主要处理**二元分类**，其中我们试图将数据分类为两个类别之一。

### 建模流程

为了构建分类模型，我们需要稍微修改建模工作流。回想一下，在回归中，我们：

1. 创建了一个数值特征的设计矩阵
2. 将我们的模型定义为这些数值特征的线性组合
3. 使用模型输出数值预测

然而，在分类中，我们不再希望输出数值预测；相反，我们希望预测数据点所属的类别。这意味着我们需要更新我们的工作流。为了构建分类模型，我们将：

1. 创建一个数值特征的设计矩阵。
2. 将我们的模型定义为这些数值特征的线性组合，经过非线性**sigmoid函数**变换。这会输出一个数值量。
3. 应用**决策规则**来解释输出量并决定分类。
4. 输出预测类别。

有两个关键区别：首先，如我们很快就会看到的，我们需要引入非线性变换来捕捉数据中隐藏的非线性关系。我们通过将sigmoid函数应用于特征的线性组合来实现这一点。其次，我们必须应用决策规则来将模型计算的数值量转换为实际的类别预测。这可以像说任何具有大于某个数$T$的预测概率的数据点属于类别1一样简单。

**回归：**

![Overview of regression: You start with an input of numeric features, apply a model (linear combination), and then get a numeric prediction as output.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_1/images/reg.png)

**分类：**

![Overview of classification: You start with an input of numeric features; apply a model (linear combination of the features, transformed by a non-linear sigmoid to obtain probabilities); apply a decision rule by comparing the probabilities with a threshold value; and then get a class as output.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_1/images/class.png)

这只是非常高层次的概述。我们将详细 walkthrough 这个过程，以澄清我们的意思。

> **提示 — 术语**
> 需要注意的重要一点：尽管名字里有“回归”，逻辑回归（logistic regression）实际上用于*分类*任务，而非回归任务。在 Data 100 中，我们始终将逻辑回归应用于数据分类。

## 逻辑回归模型

在整个讲座中，我们将使用 `games` 数据集，其中包含关于 NBA（National Basketball Association）比赛的信息。我们的目标将使用一支篮球队的 `"GOAL_DIFF"` 来预测给定球队是否赢得比赛（ `"WON"` ）。如果一支球队赢得比赛，我们会说它属于 Class 1。如果它输了，它属于 Class 0。

对于好奇的人来说，`"GOAL_DIFF"` 代表两个竞争球队之间成功投篮命中率的差异。

<details>
<summary>点击查看代码</summary>

```python
import warnings
warnings.filterwarnings("ignore")

import polars as pl
import numpy as np
np.seterr(divide='ignore')

games = pl.read_csv("data/games").drop_nulls()
games.head()
```

</details>

```python
import warnings
warnings.filterwarnings("ignore")

import polars as pl
import numpy as np
np.seterr(divide='ignore')

games = pl.read_csv("data/games").drop_nulls()
games.head()
```

```
shape: (5, 6)
┌──────────┬───────────────────┬─────────────┬─────┬───────────┬─────┐
│ GAME_ID  ┆ TEAM_NAME         ┆ MATCHUP     ┆ WON ┆ GOAL_DIFF ┆ AST │
│ ---      ┆ ---               ┆ ---         ┆ --- ┆ ---       ┆ --- │
│ i64      ┆ str               ┆ str         ┆ i64 ┆ f64       ┆ i64 │
╞══════════╪═══════════════════╪═════════════╪═════╪═══════════╪═════╡
│ 21701216 ┆ Dallas Mavericks  ┆ DAL vs. PHX ┆ 0   ┆ -0.251    ┆ 20  │
│ 21700846 ┆ Phoenix Suns      ┆ PHX @ GSW   ┆ 0   ┆ -0.237    ┆ 13  │
│ 21700071 ┆ San Antonio Spurs ┆ SAS @ ORL   ┆ 0   ┆ -0.234    ┆ 19  │
│ 21700221 ┆ New York Knicks   ┆ NYK @ TOR   ┆ 0   ┆ -0.234    ┆ 17  │
│ 21700306 ┆ Miami Heat        ┆ MIA @ NYK   ┆ 0   ┆ -0.222    ┆ 21  │
└──────────┴───────────────────┴─────────────┴─────┴───────────┴─────┘
```

让我们使用 seaborn 函数 `sns.stripplot` 来可视化 `"GOAL_DIFF"` 与 `"WON"` 之间的关系。条带图（strip plot）会自动引入少量随机噪声来对数据进行**抖动（jitter）**处理。回想一下，`"WON"` 列中的所有值不是 1（赢）就是 0（输）——如果我们不加抖动直接绘制它们，就会出现严重的点重叠（overplotting）问题。

<details>
<summary>点击查看代码</summary>

```python
import seaborn as sns
import matplotlib.pyplot as plt

sns.stripplot(data=games, x="GOAL_DIFF", y="WON", orient="h", hue='WON', alpha=0.7)
# By default, sns.stripplot plots 0, then 1. We invert the y axis to reverse this behavior
plt.gca().invert_yaxis();
```

</details>

```python
import seaborn as sns
import matplotlib.pyplot as plt

sns.stripplot(data=games, x="GOAL_DIFF", y="WON", orient="h", hue='WON', alpha=0.7)
# By default, sns.stripplot plots 0, then 1. We invert the y axis to reverse this behavior
plt.gca().invert_yaxis();
```

这个数据集与我们之前见过的任何数据集都不一样——我们的目标变量只包含两个唯一值！（请记住，每个 y 值要么是 0，要么是 1；上面的图表为了便于阅读，将 $y$ 数据稍微抖动了一些。）

我们之前使用的回归模型总是假设我们试图预测一个连续的目标变量。如果我们将线性回归模型应用于这个数据集，就会发生一些奇怪的事情。

<details>
<summary>点击查看代码</summary>

```python
import sklearn.linear_model as lm

X, Y = games[["GOAL_DIFF"]], games["WON"]
regression_model = lm.LinearRegression()
regression_model.fit(X, Y);

plt.plot(X.squeeze(), regression_model.predict(X), "k")
sns.stripplot(data=games, x="GOAL_DIFF", y="WON", orient="h", hue='WON', alpha=0.7)
plt.gca().invert_yaxis();
```

</details>

```python
import sklearn.linear_model as lm

X, Y = games[["GOAL_DIFF"]], games["WON"]
regression_model = lm.LinearRegression()
regression_model.fit(X, Y)

plt.plot(X.to_series(), regression_model.predict(X), "k")
sns.stripplot(data=games, x="GOAL_DIFF", y="WON", orient="h", hue='WON', alpha=0.7)
plt.gca().invert_yaxis();
```

线性回归拟合会尽可能贴近数据。然而，这种方法有一个关键缺陷——预测输出 $\hat{y}$ 可能会超出可能类别的取值范围（存在大于 1 和小于 0 的预测值）。这意味着输出并不总是具有可解释性——例如，预测出类别为 -2.3 究竟是什么意思呢？

我们常规的线性回归框架在这里行不通了。相反，我们需要更有创意的做法。

### 均值图（Graph of Averages）

回到 [Data 8](https://inferentialthinking.com/chapters/08/1/Applying_a_Function_to_a_Column.html#example-prediction)，当时你是通过**均值图（graph of averages）**逐步引出线性回归概念的。在了解回归直线的数学原理之前，你采用了一种更直观的方法：将 $x$ 数据按相近的值分箱，然后计算同一箱内所有数据点的 $y$ 均值。由此得到的结果为你推导回归拟合提供了关键思路。

在面对新的分类任务时，我们也采用同样的方法。在下面的代码单元中，我们（1）将 `"GOAL_DIFF"` 数据按相近的值分箱，（2）计算每个箱中所有数据点的 `"WON"` 均值。

```python
# bucket the GOAL_DIFF data into 20 bins of equal width
n_bins = 20
lo, hi = games["GOAL_DIFF"].min(), games["GOAL_DIFF"].max()
width = (hi - lo) / n_bins

# label each game with the center of the bin its GOAL_DIFF falls into
# clip keeps the largest value in the last bin instead of in a bin of its own
bin_number = ((pl.col("GOAL_DIFF") - lo) / width).floor().clip(0, n_bins - 1)
games = games.with_columns((lo + (bin_number + 0.5) * width).alias("bin"))

# compute the average WON value in each bin, ordered by bin so the curve plots left to right
win_rates_by_bin = games.group_by("bin").agg(pl.col("WON").mean()).sort("bin")

# plot the graph of averages
sns.stripplot(data=games, x="GOAL_DIFF", y="WON", orient="h", alpha=0.5, hue='WON') # alpha makes the points transparent
plt.plot(win_rates_by_bin["bin"], win_rates_by_bin["WON"], c="tab:red")
plt.gca().invert_yaxis();
```

有意思的是，这里得到的结果显然不像线性关系均值图那样是一条直线。我们可以观察到两点：

* 曲线上的所有预测值都在 0 和 1 之间
* 预测结果是**非线性的**，大致呈“S”形

让我们进一步思考一下刚才做了什么。

为了求得每个箱的 $y$ 均值，我们计算的是：

$$\frac{1 \text{(\# Y = 1 in bin)} + 0 \text{(\# Y = 0 in bin)}}{\text{\# datapoints in bin}} = \frac{\text{\# Y = 1 in bin}}{\text{\# datapoints in bin}} = P(\text{Y = 1} | \text{bin})$$

这其实就是该箱中某个数据点属于第 1 类的概率！这也与我们前面的观察一致：所有预测值都落在 0 和 1 之间，正如我们对概率的预期。

我们的均值图实际上是在对数据点属于第 1 类的概率 $p$ 进行建模，也就是在给定某个 $\text{x}$ 值时 $\text{Y = 1}$ 的概率。

$$ p = P(Y = 1 | \text{ x} )$$

在逻辑回归中，我们有了一个新的建模目标：通过逼近上面画出的 S 形曲线，来对**特定数据点属于第 1 类的概率**进行建模。不过，此前我们只学过线性回归和 OLS（普通最小二乘法）等线性建模技术。

### Sigmoid 函数

我们先来找一个能将 ($-\infty$, $\infty$) 区间内的输入映射到 (0,1) 区间输出的 S 形函数——**sigmoid（$\sigma$）函数**。它也被称为逻辑函数（logistic function）或逆 logit 函数（inverse logit function）。

$$\sigma(x) = \frac{1}{1+e^{-x}}$$

![The signmoid curve](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_1/images/sigmoid.png)

事实证明，逻辑回归模型正是将数据拟合到一个 sigmoid 函数上。我们也可以像对其他函数进行变换来拟合数据那样，对 sigmoid 函数进行平移和缩放：

$$\sigma(\theta_0+\theta x) = \frac{1}{1+e^{-(\theta_0+\theta_1x)}}$$

请注意，这里传入 sigmoid 函数的输入看起来和简单线性回归一模一样！而且就像在普通最小二乘法中一样，我们也不局限于单个输入：

$$P(Y=1 \mid x) = \sigma(\theta_0 + \theta_1 x_1 + \theta_2 x_2 ) = \frac{1}{1+e^{-(\theta_0 + \theta_1 x_1 + \theta_2 x_2)}}$$

<details>
<summary>点击查看代码</summary>

```python
import plotly.graph_objects as go

# Plot a 3D sigmoid surface
x1 = np.linspace(-10, 10, 100)
x2 = np.linspace(-10, 10, 100)
X1, X2 = np.meshgrid(x1, x2)
y_values = 1/(1 + np.exp(-(X1 + X2)))

# Create a 3D surface plot for the sigmoid function
fig = go.Figure(data=[go.Surface(z=y_values, x=X1[0], y=X2[:, 0])])

# Update layout for better visualization
fig.update_layout(
  title="Sigmoid with two inputs",
  scene=dict(
    xaxis_title="X1",
    yaxis_title="X2",
    zaxis_title="\u03C3(X1, X2)"
  ),
  width=800,
  height=600
)

# Reduce tick label size
fig.update_layout(
    scene=dict(
        xaxis=dict(tickfont=dict(size=14)),
        yaxis=dict(tickfont=dict(size=14)),
        zaxis=dict(tickfont=dict(size=14))
    )
)

fig.show()
```

</details>

```python
import plotly.graph_objects as go

# Plot a 3D sigmoid surface
x1 = np.linspace(-10, 10, 100)
x2 = np.linspace(-10, 10, 100)
X1, X2 = np.meshgrid(x1, x2)
y_values = 1/(1 + np.exp(-(X1 + X2)))

# Create a 3D surface plot for the sigmoid function
fig = go.Figure(data=[go.Surface(z=y_values, x=X1[0], y=X2[:, 0])])

# Update layout for better visualization
fig.update_layout(
  title="Sigmoid with two inputs",
  scene=dict(
    xaxis_title="X1",
    yaxis_title="X2",
    zaxis_title="\u03C3(X1, X2)"
  ),
  width=800,
  height=600
)

# Reduce tick label size
fig.update_layout(
    scene=dict(
        xaxis=dict(tickfont=dict(size=14)),
        yaxis=dict(tickfont=dict(size=14)),
        zaxis=dict(tickfont=dict(size=14))
    )
)

fig.show()
```

下面，我们对我们的数据拟合了一个逻辑回归模型。现在您不需要担心“幕后”发生了什么。只需注意逻辑回归模型与我们平均值图的相似性。

<details>
<summary>点击查看代码</summary>

```python
# We'll discuss the `LogisticRegression` class next time
xs = np.linspace(-0.3, 0.3)

logistic_model = lm.LogisticRegression(C=20)
logistic_model.fit(X, Y);
predicted_prob = logistic_model.predict_proba(xs[:, np.newaxis])[:, 1]

sns.stripplot(data=games, x="GOAL_DIFF", y="WON", orient="h", alpha=0.5, hue="WON", legend=False)
plt.plot(xs, predicted_prob, c="k", lw=3, label="Logistic regression model")
plt.plot(win_rates_by_bin.index, win_rates_by_bin, lw=2, c="tab:red", label="Graph of averages")
plt.legend(loc="upper left")
plt.gca().invert_yaxis();
```

</details>

```python
# We'll discuss the `LogisticRegression` class next time
xs = np.linspace(-0.3, 0.3)

logistic_model = lm.LogisticRegression(C=20)
logistic_model.fit(X, Y);
predicted_prob = logistic_model.predict_proba(xs[:, np.newaxis])[:, 1]

sns.stripplot(data=games, x="GOAL_DIFF", y="WON", orient="h", alpha=0.5, hue="WON", legend=False)
plt.plot(xs, predicted_prob, c="k", lw=3, label="Logistic regression model")
plt.plot(win_rates_by_bin["bin"], win_rates_by_bin["WON"], lw=2, c="tab:red", label="Graph of averages")
plt.legend(loc="upper left")
plt.gca().invert_yaxis();
```

### 逻辑回归模型的形式化定义

现在我们将模型推广到多个输入，而不仅仅是一个或两个输入。一个数据点属于第 1 类的概率为：

$$
P(Y=1|X) = \frac{1}{1+e^{-x^T \theta}}  = \frac{1}{1+e^{-(\theta_0 + \theta_1 x_1 + \theta_2 x_2 + \ldots + \theta_p x_p)}}
$$

为了使用逻辑回归模型预测概率，我们需要：

1. 计算特征的线性组合 $x^{\top}\theta$
2. 应用 sigmoid 激活函数 $\sigma(x^{\top} \theta)$。

本节的核心要点是，我们可以：

* 使用**线性模型**的 **sigmoid 变换**来对**概率 $P(Y = 1 | x)$** 进行建模

事实上，在给定特征 $x$ 的条件下响应变量为 1 的估计概率，等于逻辑函数 $\sigma()$ 在 $x^{\top}\theta$ 处的取值：

$$
\begin{aligned}
\hat{P}_{\theta}(Y = 1 | x) = \frac{1}{1 + e^{-x^{\top}\theta}}
\end{aligned}
$$

更常见地，逻辑回归模型写作：

$$
\begin{aligned}
\hat{P}_{\theta}(Y = 1 | x) = \sigma(x^{\top}\theta)
\end{aligned}
$$

> **提示 — 计算示例**
> 假设我们想根据 `"GOAL_DIFF"`（第一个特征）和**罚球次数**（第二个特征）来预测某支球队赢得比赛的概率。假设我们已经使用训练数据拟合了一个（不含截距项的）逻辑回归模型，并估计出了最优参数。现在，我们想预测一支场均 `"GOAL_DIFF"` 为 15、罚球次数为 1 的新球队获胜的概率。
>
> $$
> \begin{aligned}
> \hat{\theta}^{\top} &= \begin{matrix}[0.1 & -0.5]\end{matrix}
> \\x^{\top} &= \begin{matrix}[15 & 1]\end{matrix}
> \end{aligned}
> $$
>
> $$
> \begin{aligned}
> \hat{P}_{\hat{\theta}}(Y = 1 | x) = \sigma(x^{\top}\hat{\theta}) = \sigma(0.1 \cdot 15 + (-0.5) \cdot 1) = \sigma(1) = \frac{1}{1+e^{-1}} \approx 0.7311
> \end{aligned}
> $$
>
> 可以看到，响应变量取 1 的可能性大于取 0 的可能性，这表明合理的预测类别是 $\hat{y} = 1$。我们将在后面深入探讨这一点。

> **提示 — 逻辑回归模型的性质**
> 考虑一个含有一个特征和截距项的逻辑回归模型：
>
> $$
> \begin{aligned}
> p = P(Y = 1 | x) = \frac{1}{1+e^{-(\theta_0 + \theta_1 x)}}
> \end{aligned}
> $$
>
> 性质：
>
> * $\theta_0$ 控制曲线沿水平轴的位置
> * $\theta_1$ 的大小控制 sigmoid 曲线的“陡峭程度”
> * $\theta_1$ 的符号控制曲线的朝向

形式化定义了逻辑回归模型之后，关于参数自然会引出两个问题：

1. 我们如何**解释** $\theta$？
2. 我们如何**估计** $\theta$？

我们将在下一节深入回答第一个问题，并在下一讲回答第二个问题。

## 对数几率与线性性

### 解释逻辑回归系数

让我们先专注于只有一个输入的简单逻辑回归模型：

$$
P(Y=1|x) = \frac{1}{1+e^{-(\theta_0+\theta_1x)}}
$$

回忆一下，在简单线性回归（$y = \theta_0 + \theta_1 x$）中，我们将 $\theta_1$ 解释为 $x$ 每增加一个单位时 $y$ 的变化量。
然而，在逻辑回归中，由于 sigmoid 函数是非线性的（不是一条直线），$x$ 每增加一个单位所引起的预测结果变化并不是恒定的。为了让解释稍微容易一些，我们可以通过代数变形把线性组合 $\theta_0 + \theta_1$ 分离出来：

$$
\begin{aligned}
P(Y=1 \mid x) \quad &= \quad \frac{1}{1+e^{-(\theta_0 + \theta_1 x)}} \\
\\
1+e^{-(\theta_0 + \theta_1 x)} \quad &= \quad \frac{1}{P(Y=1 \mid x)} \\
\\
e^{-(\theta_0 + \theta_1 x)} \quad &= \quad \frac{1}{P(Y=1 \mid x)} - 1 \\
\\
e^{-(\theta_0 + \theta_1 x)} \quad &= \quad \frac{1 - P(Y=1 \mid x)}{P(Y=1 \mid x)} \\
\\
e^{\theta_0 + \theta_1 x} \quad &= \quad \frac{P(Y=1 \mid x)}{1 - P(Y=1 \mid x)} \\
\\
\theta_0 + \theta_1 x \quad &= \quad \log \left( \frac{P(Y=1 \mid x)}{1 - P(Y=1 \mid x)} \right) 
\end{aligned}
$$

我们刚刚推导出，当 $x$ 增加 1 时，$\log \left( \frac{P(Y=1 \mid x)}{1 - P(Y=1 \mid x)} \right)$ 会增加 $\theta_1$。这真的具有实际可解释的意义吗？

为了帮助理解，请看这样一种表达：“加州大学伯克利分校（Cal）赢得这场比赛的赔率（odds）是 10 比 1。”这里的 $10:1$ 赔率意味着 $P(\text{Cal wins}) = 10 \cdot P(\text{Cal loses})$。**几率（odds）**定义为数据点 Y 属于第 1 类的概率除以它属于第 0 类的概率。

$$
\text{odds} = \frac{P(Y=1|x)}{P(Y=0|x)} = \frac{P(Y=1 \mid x)}{1 - P(Y=1 \mid x)}
$$

太好了！现在我们对逻辑回归系数有了一个更有意义的解释——**对数几率（log-odds）**：

- $x$ 每增加一个单位，$\text{log}(\text{Odds}(Y=1|x))$ 增加 $\theta_1$。

### 线性性

总结一下，概率是特征的**非线性**函数，因为 $P(Y=1|x) =\sigma(x^{\top}\theta)$ 对 $x^{\top}\theta$ 施加了非线性的 sigmoid 变换。然而，我们刚刚发现，对数几率关于参数 $\theta$ 是一个**线性**函数，即 $\text{log}(\text{Odds}(Y=1|x)) = x^{\top}\theta$。确实，这意味着逻辑回归模型中存在线性性！对数几率中的这种线性性带来了第 0 类和第 1 类之间的线性决策边界，我们将在下一节对此展开更多探讨。

## 决策边界

在逻辑回归中，我们对数据点属于第 1 类的*概率*进行建模。

![Overview of classification which takes in numeric features and ultimately outputs a class.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_1/images/log_reg_summary.png)

在本讲中，我们构建了逻辑回归模型来预测该概率，但模型本身并不会判定预测结果究竟归属于第 0 类还是第 1 类。

$$
p = \hat{P}_\theta(Y=1 | x) = \frac{1}{1 + e^{-x^{\top}\theta}}
$$

**决策规则（decision rule）**告诉我们如何将模型输出转化为分类结果。我们通常通过指定一个**阈值（threshold）** $T$ 来制定决策规则：如果预测概率大于或等于 $T$，则预测为第 1 类；否则，预测为第 0 类。

$$
\hat y = \text{classify}(x) = \begin{cases}
        1, & p \ge T\\
        0, & p < T
    \end{cases}
$$

阈值通常设为 $T = 0.5$，但*并不总是如此*。我们将在本讲后面和下一讲讨论为什么有时需要使用其他阈值 $T \neq 0.5$。

利用决策规则，我们可以将**决策边界（decision boundary）**定义为根据特征将数据划分为不同类别的“分界线”。对于逻辑回归，由于我们是在 $p$ 维空间中工作，决策边界是一个**超平面（hyperplane）**——即 $p$ 维空间中特征的线性组合——并且我们可以从对数几率中恢复出这个超平面。

例如，假设我们决定将所有满足 $P(Y=1|x) \geq 0.5$ 的新数据点分类为第 1 类，将所有满足 $P(Y=1|x) < 0.5$ 的点分类为第 0 类。换句话说，我们选择 0.5 作为概率阈值。我们可以按如下方式计算对数几率：

$$
\text{log}(\text{Odds}(Y=1|x))=\log \left( \frac{P(Y=1 \mid x)}{1 - P(Y=1 \mid x)} \right) = \log\left(\frac{0.5}{1 - 0.5}\right) = \log(1) = 0
$$

这等价于将所有满足 $\text{log}(\text{Odds}(Y=1|x)) \geq 0$ 的点标记为第 1 类，将所有满足 $\text{log}(\text{Odds}(Y=1|x)) < 0$ 的点标记为第 0 类。由于 $\text{log}(\text{Odds}(Y=1|x)) = x^{\top}\theta$，我们刚刚发现

$$
\theta_0 + \theta_1 x_1 + \theta_2 x_2 + \ldots + \theta_p x_p = 0
$$

就是我们在阈值为 0.5 时用于分类的**线性决策边界**。

对于只有 2 个特征的模型，决策边界就是特征空间中的一条直线。为了便于直观理解，我们在下面给出了一个 1 维和一个 2 维决策边界的示例。注意观察逻辑回归模型预测出的决策边界是如何将点完美划分成两类的。这里的颜色表示的是*预测*类别，而不是真实类别。

![Illustration of how to use the decision boundary in 1D and 2D.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_1/images/decision_boundary.png)

然而，在现实生活中往往并非如此，我们经常会看到不同类别的点在决策边界两侧出现重叠。2D 数据的*真实*类别如下所示：

![A decision boundary is shown in addition to all the true values of the datapoints. Some datapoints are not correctly classified by the decision boundary.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_1/images/decision_boundary_true.png)

可以看到，我们的逻辑回归预测出的决策边界并不能完美分开这两类。在决策边界附近存在一个“混杂”区域，分类器在那里会预测出错误的类别。数据需要满足什么条件，分类器才能做出完全准确的预测呢？

## 总结：使用逻辑回归进行预测

现在，我们可以把以上所有内容整合成逻辑回归的完整预测流程：

![Pipeline diagram for Logistic Regression. You start with a feature vector and a coefficient vector; then, you take their inner product, which corresponds to log-odds; then, you apply the sigmoid function to the inner product, in order to obtain a predicted probability; and finally, you apply your decision rule. Full explanation below.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_1/images/log_reg_pipeline.png)

1. 我们首先有一个包含特征 $x_1, \cdots, x_p$ 的向量 $x$ 和一个包含系数 $\theta_0, \theta_1, \cdots, \theta_p$ 的向量 $\theta$
 
2. 接着，我们计算这两个向量的内积 $x^T\theta$（在 $x$ 的开头插入一个 $1$ 以对应偏置项）。
 
    * 该内积对应“对数几率”，即 log$\left(\frac{P(Y = 1 \mid X)}{P(Y = 0 \mid X)}\right)$。对数几率关于 $X$ 是线性的。
 
    * 对数几率的取值范围是 $(-\infty, \infty)$。
 
    * **系数与模型的解释正是在这一步进行的。** 例如，“如果 $x_3$ 增加 $7$，那么预测的对数几率将增加 $7\theta_3$。”
 
3. 我们将 sigmoid 函数 $\sigma(z) = \frac{1}{1 + e^{-z}}$ 应用于内积 $x^T\theta$。
 
    * 该函数输出在给定数据 $X$ 的条件下类别为 $1$ 的预测概率。
    
    * 上述概率可以写作 $P(Y=1 \mid X)$。
 
    * 该函数将 $(-\infty, \infty)$ 范围内的对数几率输入转换为 $(0, 1)$ 范围内的概率输出。
 
4. 然后，我们对预测概率应用决策规则，将其与某个阈值进行比较。
 
    * 这会给出二元输出（0 或 1），即观测样本的预测类别。

这一流程带领我们从输入数据（特征值）和模型权重（系数）出发，一路得到最终的二分类结果（预测的 0 或 1 标签）。
