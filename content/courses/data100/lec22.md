> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — Learning Outcomes**
> * 理解回归与分类之间的区别
> * 推导用于对数据进行分类的逻辑回归模型
> * 理解在所选阈值下的决策边界的含义

到目前为止，在本课程中，我们专注于**回归**任务——即从给定数据集中预测*无界数值量*。我们讨论了优化、特征工程和正则化，所有这些都发生在执行回归以预测某个量度的背景下。

现在我们对建模过程有了深入理解，让我们扩展我们对可能建模任务的认识。

## 分类

在接下来的两节课中，我们将解决**分类**任务。分类问题的目标是将数据分类为*类别*。与回归不同，在回归中我们预测了数值输出，分类涉及预测某种**分类变量**，或**响应**，$y$。分类任务的示例包括：

* 根据失误率预测哪支球队获胜
* 根据总餐费预测一餐的星期几
* 根据汽车马力预测汽车型号

有几种不同的分类类型：

* **二元分类**：将数据分类为两个类别，响应$y$要么为0要么为1
* **多类分类**：将数据分类为多个类别（例如，图像标注、句子中的下一个词等）

我们可以通过进一步组合多个相关的分类预测（例如，翻译、语音识别等）来通过结构化预测任务来解决复杂问题。

在 Data 100 中，我们将主要处理**二元分类**，其中我们试图将数据分类为两个类别之一。

### 建模过程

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

> **image — images/reg.png**
> :alt: Overview of regression: You start with an input of numeric features, apply a model (linear combination), and then get a numeric prediction as output.
> :width: 750

**分类：**

> **image — images/class.png**
> :alt: Overview of classification: You start with an input of numeric features; apply a model (linear combination of the features, transformed by a non-linear sigmoid to obtain probabilities); apply a decision rule by comparing the probabilities with a threshold value; and then get a class as output.
> :width:750

这只是非常高层次的概述。我们将详细 walkthrough 这个过程，以澄清我们的意思。

> **提示 — 术语**
>
> 重要说明：尽管名称如此，逻辑回归用于*分类*任务，而不是回归任务。在 Data 100 中，我们始终将逻辑回归应用于分类数据的目标。

## 逻辑回归模型

在整个讲座中，我们将使用 `games` 数据集，其中包含关于 NBA（National Basketball Association）比赛的信息。我们的目标将使用一支篮球队的 `"GOAL_DIFF"` 来预测给定球队是否赢得比赛（ `"WON"` ）。如果一支球队赢得比赛，我们会说它属于 Class 1。如果它输了，它属于 Class 0。

对于好奇的人来说，`"GOAL_DIFF"` 代表两个竞争球队之间成功投篮命中率的差异。

`> **dropdown — Click to see the code**

> ```python
> import warnings
> warnings.filterwarnings("ignore")
>
> import polars as pl
> import numpy as np
> np.seterr(divide='ignore')
>
> games = pl.read_csv("data/games").drop_nulls()
> games.head()

````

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

Let's visualize the relationship between `"GOAL_DIFF"` and `"WON"` using the seaborn function `sns.stripplot`. A strip plot automatically introduces a small amount of random noise to **jitter** the data. Recall that all values in the `"WON"` column are either 1 (won) or 0 (lost) – if we were to directly plot them without jittering, we would see severe overplotting.

`> **dropdown — Click to see the code**
> ```python
> #| fig-alt: In the plot, the blob of blue datapoints is centered to the left of the blob of orange datapoints. There is a significant amount of overlap in x values between the two blobs.
> import seaborn as sns
> import matplotlib.pyplot as plt
>
> sns.stripplot(data=games, x="GOAL_DIFF", y="WON", orient="h", hue='WON', alpha=0.7)
> # By default, sns.stripplot plots 0, then 1. We invert the y axis to reverse this behavior
> plt.gca().invert_yaxis();
````

```python
import seaborn as sns
import matplotlib.pyplot as plt

sns.stripplot(data=games, x="GOAL_DIFF", y="WON", orient="h", hue='WON', alpha=0.7)
# By default, sns.stripplot plots 0, then 1. We invert the y axis to reverse this behavior
plt.gca().invert_yaxis();
```

这个数据集与我们之前见过的任何数据集都不一样——我们的目标变量只包含两个唯一值！（请记住，每个 y 值要么是 0，要么是 1；上面的图表为了便于阅读，将 $y$ 数据稍微抖动了一些。）

我们之前使用的回归模型总是假设我们试图预测一个连续的目标变量。如果我们将线性回归模型应用于这个数据集，就会发生一些奇怪的事情。

`> **dropdown — Click to see the code**

> ```python
> #| fig-alt: Now a linear regression has been overlaid on the plot.
> import sklearn.linear_model as lm
>
> X, Y = games[["GOAL_DIFF"]], games["WON"]
> regression_model = lm.LinearRegression()
> regression_model.fit(X, Y);
>
> plt.plot(X.squeeze(), regression_model.predict(X), "k")
> sns.stripplot(data=games, x="GOAL_DIFF", y="WON", orient="h", hue='WON', alpha=0.7)
> plt.gca().invert_yaxis();

````

```python
import sklearn.linear_model as lm

X, Y = games[["GOAL_DIFF"]], games["WON"]
regression_model = lm.LinearRegression()
regression_model.fit(X, Y)

plt.plot(X.to_series(), regression_model.predict(X), "k")
sns.stripplot(data=games, x="GOAL_DIFF", y="WON", orient="h", hue='WON', alpha=0.7)
plt.gca().invert_yaxis();
```

The linear regression fit follows the data as closely as it can. However, this approach has a key flaw - the predicted output, $\hat{y}$, can be outside the range of possible classes (there are predictions above 1 and below 0). This means that the output can't always be interpreted — e.g., what does it mean to predict a class of -2.3?

Our usual linear regression framework won't work here. Instead, we'll need to get more creative.

### Graph of Averages

Back in [Data 8](https://inferentialthinking.com/chapters/08/1/Applying_a_Function_to_a_Column.html#example-prediction), you gradually built up to the concept of linear regression by using the **graph of averages**. Before you knew the mathematical underpinnings of the regression line, you took a more intuitive approach: you bucketed the $x$ data into bins of similar values, and then computed the average $y$ for all datapoints in the same bin. The result gave you the insight needed to derive the regression fit.

Let's take the same approach as we grapple with our new classification task. In the cell below, we (1) bucket the `"GOAL_DIFF"` data into bins of similar values and (2) compute the average `"WON"` value of all datapoints in each bin.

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

Interesting: our result is certainly not like the straight line produced by finding the graph of averages for a linear relationship. We can make two observations:

* All predictions on our line are between 0 and 1
* The predictions are **non-linear**, following a rough "S" shape

Let's think more about what we've just done.

To find the average $y$ value for each bin, we computed:

$$\frac{1 \text{(\# Y = 1 in bin)} + 0 \text{(\# Y = 0 in bin)}}{\text{\# datapoints in bin}} = \frac{\text{\# Y = 1 in bin}}{\text{\# datapoints in bin}} = P(\text{Y = 1} | \text{bin})$$

This is simply the probability of a datapoint in that bin belonging to Class 1! This aligns with our observation from earlier: all of our predictions lie between 0 and 1, just as we would expect for a probability.

Our graph of averages was really modeling the probability, $p$, that a datapoint belongs to Class 1, or essentially that $\text{Y = 1}$ for a particular value of $\text{x}$.

$$ p = P(Y = 1 | \text{ x} )$$

In logistic regression, we have a new modeling goal. We want to model the **probability that a particular datapoint belongs to Class 1** by approximating the S-shaped curve we plotted above. However, we've only learned about linear modeling techniques like Linear Regression and OLS.

### The Sigmoid Function

Let's start by identifying an S-shaped function that maps ($-\infty$, $\infty$) inputs to (0,1) outputs—the **sigmoid ($\sigma$) function**. It is also known as the logistic function or the inverse logit function.

$$\sigma(x) = \frac{1}{1+e^{-x}}$$

> **image — images/sigmoid.png**
> :alt: The signmoid curve
> :width:400

As it turns out, the logistic regression model fits a sigmoid function to the data. We can also shift and scale the sigmoid function just as if we were transforming any other function to fit our data:
$$\sigma(\theta_0+\theta x) = \frac{1}{1+e^{-(\theta_0+\theta_1x)}}$$

Note that our input to the sigmoid function here looks exactly like simple linear regression! And just like in ordinary least squares, we're not limited to one input:
$$P(Y=1 \mid x) = \sigma(\theta_0 + \theta_1 x_1 + \theta_2 x_2 ) = \frac{1}{1+e^{-(\theta_0 + \theta_1 x_1 + \theta_2 x_2)}}$$

`> **dropdown — Click to see the code**
> ```python
> import plotly.graph_objects as go
>
> # Plot a 3D sigmoid surface
> x1 = np.linspace(-10, 10, 100)
> x2 = np.linspace(-10, 10, 100)
> X1, X2 = np.meshgrid(x1, x2)
> y_values = 1/(1 + np.exp(-(X1 + X2)))
>
> # Create a 3D surface plot for the sigmoid function
> fig = go.Figure(data=[go.Surface(z=y_values, x=X1[0], y=X2[:, 0])])
>
> # Update layout for better visualization
> fig.update_layout(
>   title="Sigmoid with two inputs",
>   scene=dict(
>     xaxis_title="X1",
>     yaxis_title="X2",
>     zaxis_title="\u03C3(X1, X2)"
>   ),
>   width=800,
>   height=600
> )
>
> # Reduce tick label size
> fig.update_layout(
>     scene=dict(
>         xaxis=dict(tickfont=dict(size=14)),
>         yaxis=dict(tickfont=dict(size=14)),
>         zaxis=dict(tickfont=dict(size=14))
>     )
> )
>
> fig.show()
````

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

`> **dropdown — Click to see the code**

> ```python
> #| fig-alt: The graph of averages curve is extremely similar to the logistic regression model.
> # We'll discuss the `LogisticRegression` class next time
> xs = np.linspace(-0.3, 0.3)
>
> logistic_model = lm.LogisticRegression(C=20)
> logistic_model.fit(X, Y);
> predicted_prob = logistic_model.predict_proba(xs[:, np.newaxis])[:, 1]
>
> sns.stripplot(data=games, x="GOAL_DIFF", y="WON", orient="h", alpha=0.5, hue="WON", legend=False)
> plt.plot(xs, predicted_prob, c="k", lw=3, label="Logistic regression model")
> plt.plot(win_rates_by_bin.index, win_rates_by_bin, lw=2, c="tab:red", label="Graph of averages")
> plt.legend(loc="upper left")
> plt.gca().invert_yaxis();

````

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

### Formalizing the Logistic Regression Model
Let's now generalize our model to multiple inputs rather than just one or two inputs. The probability of a datapoint belonging to Class 1 is:

$$
P(Y=1|X) = \frac{1}{1+e^{-x^T \theta}}  = \frac{1}{1+e^{-(\theta_0 + \theta_1 x_1 + \theta_2 x_2 + \ldots + \theta_p x_p)}}
$$

To predict a probability using the logistic regression model, we:

1. Compute a linear combination of the features, $x^{\top}\theta$
2. Apply the sigmoid activation function, $\sigma(x^{\top} \theta)$.

Our main takeaway from this section is that we can:

* Model the **probability $P(Y = 1 | x)$** using a **sigmoid transformation** of a **linear model**

Indeed, the estimated probability that the response is 1 given the features $x$, is equal to the logistic function $\sigma()$ at the value $x^{\top}\theta$:

\begin{align}
\hat{P}_{\theta}(Y = 1 | x) = \frac{1}{1 + e^{-x^{\top}\theta}}
\end{align}

More commonly, the logistic regression model is written as:

\begin{align}
\hat{P}_{\theta}(Y = 1 | x) = \sigma(x^{\top}\theta)
\end{align}


> **tip — Example Calculation**
> Suppose we want to predict the probability that a team wins a game, given `"GOAL_DIFF"` (first feature) and the **number of free throws** (second feature). Let's say we fit a logistic regression model (with no intercept) using the training data and estimate the optimal parameters. Now we want to predict the probability that a new team with a `"GOAL_DIFF"` of 15 and 1 free throw per game will win their game.
>
> \begin{align}
> \hat{\theta}^{\top} &= \begin{matrix}[0.1 & -0.5]\end{matrix}
> \\x^{\top} &= \begin{matrix}[15 & 1]\end{matrix}
> \end{align}
>
> \begin{align}
> \hat{P}_{\hat{\theta}}(Y = 1 | x) = \sigma(x^{\top}\hat{\theta}) = \sigma(0.1 \cdot 15 + (-0.5) \cdot 1) = \sigma(1) = \frac{1}{1+e^{-1}} \approx 0.7311
> \end{align}
>
> We see that the response is more likely to be 1 than 0, indicating that a reasonable prediction is $\hat{y} = 1$. We'll dive deeper into this later.

> **tip — Properties of the Logistic Model**
> Consider a logistic regression model with one feature and an intercept term:
>
> \begin{align}
> p = P(Y = 1 | x) = \frac{1}{1+e^{-(\theta_0 + \theta_1 x)}}
> \end{align}
>
> Properties:
>
> * $\theta_0$ controls the position of the curve along the horizontal axis
> * The magnitude of $\theta_1$ controls the "steepness" of the sigmoid
> * The sign of $\theta_1$ controls the orientation of the curve

With our logistic regression model formalized, we have 2 natural questions about the parameters that follow:

1. How do we **interpret** the $\theta$'s?
2. How do we **estimate** the $\theta$'s?

We'll dive deep into answering the first question in the next section, and answer the second question in the next lecture.

## Log-Odds and Linearity

### Interpreting Logistic Regression Coefficients

Let's focus on the simple logistic regression model with just one input:

$$
P(Y=1|x) = \frac{1}{1+e^{-(\theta_0+\theta_1x)}}
$$

Recall that in simple linear regression ($y = \theta_0 + \theta_1 x$), we interpret $\theta_1$ as the change in $y$ for a one-unit increase in $x$.
However, in logistic regression, the change in the predicted outcome is not constant for every one-unit increase in $x$ since the sigmoid function is non-linear (not a straight line). To make interpretation a little easier, we can isolate the linear combination $\theta_0 + \theta_1$ using some algebra:

$$
\begin{align*}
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
\end{align*}
$$

We have just derived that as $x$ increases by one, $\log \left( \frac{P(Y=1 \mid x)}{1 - P(Y=1 \mid x)} \right)$ increases by $\theta_1$. Does this really have a meaningful interpretation?

To help with our interpretation, consider the expression: "Cal has 10 to 1 odds of winning the game." These $10:1$ odds means that $P(\text{Cal wins}) = 10 \cdot P(\text{Cal loses})$. The **odds** is defined as the probability of a datapoint Y belonging to Class 1 divided by the probability of it belonging to Class 0. 

$$
\text{odds} = \frac{P(Y=1|x)}{P(Y=0|x)} = \frac{P(Y=1 \mid x)}{1 - P(Y=1 \mid x)}
$$

Great! Now we have a much more meaningful interpretation of the logistic regression coefficients as **log-odds**:

- For every one-unit increase in $x$, $\text{log}(\text{Odds}(Y=1|x))$ increases by $\theta_1$.

### Linearity

To summarize, probability is a **non-linear** function of the features because $P(Y=1|x) =\sigma(x^{\top}\theta)$ applies a non-linear sigmoid transformation to $x^{\top}\theta$. However, we have just found that the log-odds are a **linear** function with respect to the $\theta$'s. Namely, $\text{log}(\text{Odds}(Y=1|x)) = x^{\top}\theta$. Indeed, this means there is linearity in the logistic regression model! This linearity in the log-odds leads to a linear decision boundary between Class 0 and Class 1, which we will explore more in the next section.

## Decision Boundaries
In logistic regression, we model the *probability* that a datapoint belongs to Class 1. 

> **image — images/log_reg_summary.png**
> :alt: Overview of classification which takes in numeric features and ultimately outputs a class.
> :width: 800

In this lecture, we developed the logistic regression model to predict that probability, but the model itself does not classify whether a prediction is Class 0 or Class 1.


$$
p = \hat{P}_\theta(Y=1 | x) = \frac{1}{1 + e^{-x^{\top}\theta}}
$$

A **decision rule** tells us how to convert model outputs into classifications. We commonly make decision rules by specifying a **threshold**, $T$. If the predicted probability is greater than or equal to $T$, predict Class 1. Otherwise, predict Class 0. 

$$
\hat y = \text{classify}(x) = \begin{cases}
        1, & p \ge T\\
        0, & p < T
    \end{cases}
$$
    
The threshold is often set to $T = 0.5$, but *not always*. We'll discuss why we might want to use other thresholds  $T \neq 0.5$ later in this lecture and the next.

Using our decision rule, we can define a **decision boundary** as the “line” that splits the data into classes based on its features. For logistic regression, since we are working in $p$ dimensions, the decision boundary is a **hyperplane**—a linear combination of the features in $p$-dimensions—and we can recover it from the log-odds. 

For instance, suppose we decide to classify all new data points with $P(Y=1|x) \geq 0.5$ as Class 1, and all points with $P(Y=1|x) < 0.5$ as Class 0. In other words, we choose 0.5 as our chosen probability threshold. We can calculate our log-odds as follows:

$$
\text{log}(\text{Odds}(Y=1|x))=\log \left( \frac{P(Y=1 \mid x)}{1 - P(Y=1 \mid x)} \right) = \log\left(\frac{0.5}{1 - 0.5}\right) = \log(1) = 0
$$

This is the same as labeling all points with $\text{log}(\text{Odds}(Y=1|x)) \geq 0$  as Class 1, and all points with $\text{log}(\text{Odds}(Y=1|x)) < 0$ as Class 0. Since $\text{log}(\text{Odds}(Y=1|x)) = x^{\top}\theta$, we have just found that

$$
\theta_0 + \theta_1 x_1 + \theta_2 x_2 + \ldots + \theta_p x_p = 0
$$

is our **linear decision boundary** for classification given a threshold of 0.5.

For a model with 2 features, the decision boundary is a line in terms of its features. To make it easier to visualize, we've included an example of a 1-dimensional and a 2-dimensional decision boundary below. Notice how the decision boundary predicted by our logistic regression model perfectly separates the points into two classes. Here the color is the *predicted* class, rather than the true class.

> **image — images/decision_boundary.png**
> :alt: Illustration of how to use the decision boundary in 1D and 2D.
> :width: 800

In real life, however, that is often not the case, and we often see some overlap between points of different classes across the decision boundary. The *true* classes of the 2D data are shown below: 

> **image — images/decision_boundary_true.png**
> :alt: A decision boundary is shown in addition to all the true values of the datapoints. Some datapoints are not correctly classified by the decision boundary.
> :width: 400

As you can see, the decision boundary predicted by our logistic regression does not perfectly separate the two classes. There's a “muddled” region near the decision boundary where our classifier predicts the wrong class. What would the data have to look like for the classifier to make perfect predictions?


## Summary: Making Predictions With Logistic Regression

Now, we can put this all together into a prediction pipeline for logistic regression:

> **image — images/log_reg_pipeline.png**
> :alt: Pipeline diagram for Logistic Regression. You start with a feature vector and a coefficient vector; then, you take their inner product, which corresponds to log-odds; then, you apply the sigmoid function to the inner product, in order to obtain a predicted probability; and finally, you apply your decision rule. Full explanation below.
> :width: 800
 
1. We start with a vector $x$ containing our features $x_1, \cdots, x_p$ and a vector $\theta$ containing our coefficients $\theta_0, \theta_1, \cdots, \theta_p$
 
2. We then take the inner product of these two vectors, $x^T\theta$ (inserting a $1$ into the beginning of $x$ for the bias term).
 
    * This inner product corresponds to the "log-odds", log$\left(\frac{P(Y = 1 \mid X)}{P(Y = 0 \mid X)}\right)$. The log-odds are linear in $X$.
 
    * The range for the log-odds is $(-\infty, \infty)$.
 
    * **This is where coefficient/model interpretation happens.** E.g., "If $x_3$ increases by $7$, then the predicted log-odds increases by $7\theta_3$."
 
3. We apply the sigmoid function, $\sigma(z) = \frac{1}{1 + e^{-z}}$, to the inner product $x^T\theta$.
 
    * This function outputs predicted probabilities that the class is $1$, given the data $X$.
    
    * The above probability can be written as $P(Y=1 \mid X)$.
 
    * This function converts log-odds inputs in $(-\infty, \infty)$ to probability outputs in $(0, 1)$.
 
4. We then apply a decision rule to our predicted probabilities, comparing them against some threshold.
 
    * This gives us binary outputs (0 or 1), representing predicted classes for the observations.

This process takes us all the way from our input data (feature values) and model weights (coefficients), to output binary classifications (predicted 0 or 1 labels).
