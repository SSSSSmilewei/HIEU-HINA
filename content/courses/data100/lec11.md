> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — 学习目标**
> - 推导在 MSE 和 MAE 代价函数下常数模型的最优模型参数。
> - 评估 MSE 风险与 MAE 风险之间的差异。
> - 理解在进行变量变换时对变量进行线性化的必要性。

上次，我们介绍了建模过程。我们建立了一个框架，按照一套工作流来预测目标变量作为我们特征的函数：

1. 选择模型——我们如何表示世界？
2. 选择损失函数——我们如何量化预测误差？
3. 拟合模型——给定我们的数据，我们如何选择模型的最佳参数？
4. 评估模型性能——我们如何评估这个过程是否产生了一个好的模型？

为了说明这一过程，我们在简单线性回归（SLR）中使用均方误差（MSE）作为损失函数推导出了最优模型参数。以下是简单线性回归建模过程的摘要：

![First, choose a model. Second, choose a loss function. Third, fit the model. And fourth, evaluate the model performance.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/constant_model_loss_transformations/images/slr_modeling.png)

在上一节课的末尾，我们深入探讨了步骤4——评估模型性能——，以简单线性回归（SLR）为例。在本节课中，我们还将使用新模型探索建模过程，继续通过在新的模型——常数模型——下寻找最佳模型参数来熟悉建模过程，并测试两种不同的损失函数来理解损失的选择如何影响模型设计。稍后，我们将讨论当线性模型无法最佳捕捉数据中的趋势时会出现什么情况，以及创建更好模型的解决方案。

在我们深入建模过程之前，让我们快速回顾一些重要的术语。

$x$ : 输入 / 特征 / 协变量 / 预测器 / 回归器（自变量）

$y$ ：输出 / 响应 / 结果（因变量）

$\hat{y}$ ：预测响应（$y$ 的估计值）

$\theta$ ：模型参数 / 权重 / 系数

$\hat{\theta}$ ：估计量，即已学习的（最优）参数值

## 常数模型 + MSE

现在，我们从简单线性回归模型转向恒定模型，也称为汇总统计量。恒定模型与我们之前探讨过的简单线性回归模型略有不同。恒定模型不是根据输入的特征变量生成预测，而是总是*预测同一个常数*。这忽略了变量之间的任何关系。例如，假设我们想预测一家波霸店一天卖出的饮料数量。波霸茶销售很可能取决于一年中的时间、天气、顾客的感受、是否在学期内等，但恒定模型忽略了这些因素，而选择了更简单的模型。换句话说，恒定模型采用了**简化假设**。它经常作为基线，用于与其他更复杂的模型进行比较。如果一个复杂模型与非常简单的恒定模型相比具有可比性或更差的性能，它可能会质疑更复杂模型中其他特征的真正有用性。

它也是一个参数化统计模型：

$$\hat{y} = \theta_0$$

常数模型的 $\theta_0$ 是参数，就像 $\theta_0$ 和 $\theta_1$ 是 SLR 中的参数一样。
由于我们的参数 $\theta_0$ 是 1 维的（$\theta_0 \in \mathbb{R}$），我们现在没有输入到我们的模型中，并且将始终预测 $\hat{y} = \theta_0$。

### 推导最优的 $\theta_0$

我们现在的工作是确定 $\theta_0$ 的什么值能最好地表示最优模型——换句话说，我们每次应该猜测什么数字才能在我们的数据上获得尽可能低的**平均损失**？

像之前一样，我们将使用均方误差（MSE）。回想一下，MSE 是对数据 $D = \{y_1, y_2, ..., y_n\}$ 上的平均平方损失（L2 损失）。

$$\hat{R}(\theta) = \frac{1}{n}\sum^{n}_{i=1} (y_i - \hat{y_i})^2 $$

我们现在的建模过程如下所示：

1. 选择一个模型：常数模型
2. 选择一个损失函数：L2 损失
3. 拟合模型
4. 评估模型性能

给定 **常数模型** $\hat{y} = \theta_0$，我们可以将 MSE 方程重写为

$$\hat{R}(\theta) = \frac{1}{n}\sum^{n}_{i=1} (y_i - \theta_0)^2 $$

我们可以通过使用微积分方法找到最优的$\hat{\theta_0}$，从而最小化均方误差来拟合模型。

1. 求关于$\theta_0$的导数：

$$
\begin{aligned}
\frac{d}{d\theta_0}\text{R}(\theta) & = \frac{d}{d\theta_0}(\frac{1}{n}\sum^{n}_{i=1} (y_i - \theta_0)^2)
\\ &= \frac{1}{n}\sum^{n}_{i=1} \frac{d}{d\theta_0}  (y_i - \theta_0)^2 \quad \quad \text{a derivative of sum is a sum of derivatives}
\\ &= \frac{1}{n}\sum^{n}_{i=1} 2 (y_i - \theta_0) (-1) \quad \quad \text{chain rule}
\\ &= {\frac{-2}{n}}\sum^{n}_{i=1} (y_i - \theta_0) \quad \quad \text{simplify constants}
\end{aligned}
$$

2. 将导数方程设置为等于0：

$$
   0 = {\frac{-2}{n}}\sum^{n}_{i=1} (y_i - \hat{\theta_0})
$$

3. 解得$\hat{\theta_0}$

$$
\begin{aligned}
0 &= {\frac{-2}{n}}\sum^{n}_{i=1} (y_i - \hat{\theta_0})
\\ &= \sum^{n}_{i=1} (y_i - \hat{\theta_0}) \quad \quad \text{divide both sides by} \frac{-2}{n}
\\ &= \left(\sum^{n}_{i=1} y_i\right) - \left(\sum^{n}_{i=1} \hat{\theta_0}\right) \quad \quad \text{separate sums}
\\ &= \left(\sum^{n}_{i=1} y_i\right) - (n \cdot \hat{\theta_0}) \quad \quad  \text{c + c + … + c = nc}
\\ n \cdot \hat{\theta_0} &= \sum^{n}_{i=1} y_i
\\ \hat{\theta_0} &= \frac{1}{n} \sum^{n}_{i=1} y_i
\\ \hat{\theta_0} &= \bar{y}
\end{aligned}
$$

> **note**
> 结果变量的**均值**使常数模型达到最小 MSE。最小 MSE 即为 $y$ 的**样本方差**
>
> $$
> \begin{aligned}
> R(\hat{\theta_0}) & = R(\bar{y}) \\
> & = \frac{1}{n}\sum_{i=1}^{n}(y_i-\bar{y})^2\\
> &= \sigma_y^2
> \end{aligned}
> $$
>
> $R^2$ 可解释为由线性模型所“解释”的 **$y$ 的方差**比例。
>
> $$
> \begin{aligned}
> R^2 &= \frac{\Delta \text{ in area}}{\text{Constant model area}}\\
> &= \frac{\text{MSE}_\text{constant model} - \text{MSE}_\text{linear model}}{\text{MSE}_\text{constant model}}
> \end{aligned}
> $$

让我们花点时间解释这个结果。$\hat{\theta_0} = \bar{y}$是恒定模型 + MSE的最优参数。
无论你有什么数据样本，它都是成立的，并为均值作为常见汇总统计量提供了一些正式理由。

我们的最优模型参数是使损失函数取最小值的参数值。该损失函数的最小值可以表示为：

$$R(\hat{\theta_0}) = \min_{\theta_0} R(\theta_0)$$

用平实的英语重新陈述以上内容：我们关注的成本函数在输入最佳参数时的取值。此最优模型参数 $\hat{\theta_0}$ 是使成本 $\theta_0$ 取最小值的 $R$ 的值。

出于建模目的，我们对成本的最小值 $R(\hat{\theta_0})$ 关心较少，更关心产生这种最低平均损失的 $\theta_0$ 的值。换句话说，我们关心的是找到最佳参数值，使得：

$$\hat{\theta_0} = \underset{\theta_0}{\operatorname{\arg\min}}\:R(\theta_0)$$

也就是说，我们要找到使成本函数取最小值的 **arg**ument $\theta_0$。

### 比较两种均使用 MSE 拟合的不同模型

现在我们已经探讨了带有 L2 损失的常数模型，我们可以将其与上一讲学习的简单线性回归模型进行比较。考虑下面的数据集，其中包含海牛的年龄和长度的信息。假设我们要预测海牛的年龄：

| | 常数模型 | 简单线性回归 |
| ---------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| 模型 | $\hat{y} = \theta_0$ | $\hat{y} = \theta_0 + \theta_1 x$ |
| 数据 | 年龄样本 $D = \{y_1, y_2, ..., y_n\}$ | 年龄样本 $D = \{(x_1, y_1), (x_2, y_2), ..., (x_n, y_n)\}$ |
| 维度 | $\hat{\theta_0}$ 是一维的 | $\hat{\theta} = [\hat{\theta_0}, \hat{\theta_1}]$ 是二维的 |
| 损失曲面 | 二维 ![常数模型损失曲面的二维图，标出了唯一最小值点](https://raw.githubusercontent.com/DS-100/course-notes/main/content/constant_model_loss_transformations/images/constant_loss_surface.png) | 三维 ![简单线性回归损失曲面的三维图，标出了最小值点](https://raw.githubusercontent.com/DS-100/course-notes/main/content/constant_model_loss_transformations/images/slr_loss_surface.png) |
| 损失模型 | $\hat{R}(\theta) = \frac{1}{n}\sum^{n}_{i=1} (y_i - \theta_0)^2$ | $\hat{R}(\theta_0, \theta_1) = \frac{1}{n}\sum^{n}_{i=1} (y_i - (\theta_0 + \theta_1 x))^2$ |
| RMSE | 7.72 | 4.31 |
| 预测结果可视化 | 地毯图 ![标有 theta_0_hat 的地毯图](https://raw.githubusercontent.com/DS-100/course-notes/main/content/constant_model_loss_transformations/images/dugong_rug.png) | 散点图 ![展示数据点及预测直线的散点图。](https://raw.githubusercontent.com/DS-100/course-notes/main/content/constant_model_loss_transformations/images/dugong_scatter.png) |

（请注意，我们的简单线性回归散点图中的点视觉上不是很好的线性拟合。我们会回来讨论这一点）。

下面包含生成图表和模型的代码，但我们不会深入讲解它。

<details>
<summary>点击查看代码</summary>

```python
import numpy as np
import polars as pl
import matplotlib.pyplot as plt
%matplotlib inline
import seaborn as sns
import itertools
from mpl_toolkits.mplot3d import Axes3D
dugongs = pl.read_csv("data/dugongs.csv")
data_constant = dugongs["Age"]
data_linear = dugongs[["Length", "Age"]]
```

</details>

```python
import numpy as np
import polars as pl
import matplotlib.pyplot as plt
%matplotlib inline
import seaborn as sns
import itertools
from mpl_toolkits.mplot3d import Axes3D
dugongs = pl.read_csv("data/dugongs.csv")
data_constant = dugongs["Age"]
data_linear = dugongs[["Length", "Age"]]
```

<details>
<summary>点击查看代码</summary>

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

plt.style.use("default")  # Revert style to default mpl
```

</details>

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

plt.style.use("default")  # Revert style to default mpl
```

<details>
<summary>点击查看代码</summary>

```python
# Constant Model + MSE
plt.style.use('default') # Revert style to default mpl
adjust_fontsize(size=16)
%matplotlib inline

def mse_constant(theta, data):
    return np.mean(np.array([(y_obs - theta) ** 2 for y_obs in data]), axis=0)

thetas = np.linspace(-20, 42, 1000)
l2_loss_thetas = mse_constant(thetas, data_constant)

# Plotting the loss surface
plt.plot(thetas, l2_loss_thetas)
plt.xlabel(r'$\theta_0$')
plt.ylabel(r'MSE')

# Optimal point
thetahat = data_constant.mean()
plt.scatter([thetahat], [mse_constant(thetahat, data_constant)], s=50, label = r"$\hat{\theta}_0$")
plt.legend();
plt.show()
```

</details>

```python
# Constant Model + MSE
plt.style.use('default') # Revert style to default mpl
adjust_fontsize(size=16)
%matplotlib inline

def mse_constant(theta, data):
    return np.mean(np.array([(y_obs - theta) ** 2 for y_obs in data]), axis=0)

thetas = np.linspace(-20, 42, 1000)
l2_loss_thetas = mse_constant(thetas, data_constant)

# Plotting the loss surface
plt.plot(thetas, l2_loss_thetas)
plt.xlabel(r'$\theta_0$')
plt.ylabel(r'MSE')

# Optimal point
thetahat = data_constant.mean()
plt.scatter([thetahat], [mse_constant(thetahat, data_constant)], s=50, label = r"$\hat{\theta}_0$")
plt.legend();
plt.show()
```

<details>
<summary>点击查看代码</summary>

```python
# SLR + MSE
def mse_linear(theta_0, theta_1, data_linear):
    data_x, data_y = (
        data_linear.to_series(0).to_numpy(),
        data_linear.to_series(1).to_numpy(),
    )
    return np.mean(
        np.array([(y - (theta_0 + theta_1 * x)) ** 2 for x, y in zip(data_x, data_y)]),
        axis=0,
    )

# plotting the loss surface
theta_0_values = np.linspace(-80, 20, 80)
theta_1_values = np.linspace(-10, 30, 80)
mse_values = np.array(
    [[mse_linear(x, y, data_linear) for x in theta_0_values] for y in theta_1_values]
)

# Optimal point
data_x, data_y = data_linear.to_series(0).to_numpy(), data_linear.to_series(1).to_numpy()
theta_1_hat = np.corrcoef(data_x, data_y)[0, 1] * np.std(data_y) / np.std(data_x)
theta_0_hat = np.mean(data_y) - theta_1_hat * np.mean(data_x)

# Create the 3D plot
fig = plt.figure(figsize=(7, 5))
ax = fig.add_subplot(111, projection="3d")

X, Y = np.meshgrid(theta_0_values, theta_1_values)
surf = ax.plot_surface(
    X, Y, mse_values, cmap="viridis", alpha=0.6
)  # Use alpha to make it slightly transparent

# Scatter point using matplotlib
sc = ax.scatter(
    [theta_0_hat],
    [theta_1_hat],
    [mse_linear(theta_0_hat, theta_1_hat, data_linear)],
    marker="o",
    color="red",
    s=100,
    label="theta hat",
)

# Create a colorbar
cbar = fig.colorbar(surf, ax=ax, shrink=0.5, aspect=10)
cbar.set_label("Cost Value")

ax.set_title("MSE for different $\\theta_0, \\theta_1$")
ax.set_xlabel("$\\theta_0$")
ax.set_ylabel("$\\theta_1$")
ax.set_zlabel("MSE");

# plt.show()
```

</details>

```python
# SLR + MSE
def mse_linear(theta_0, theta_1, data_linear):
    data_x, data_y = (
        data_linear.to_series(0).to_numpy(),
        data_linear.to_series(1).to_numpy(),
    )
    return np.mean(
        np.array([(y - (theta_0 + theta_1 * x)) ** 2 for x, y in zip(data_x, data_y)]),
        axis=0,
    )

# plotting the loss surface
theta_0_values = np.linspace(-80, 20, 80)
theta_1_values = np.linspace(-10, 30, 80)
mse_values = np.array(
    [[mse_linear(x, y, data_linear) for x in theta_0_values] for y in theta_1_values]
)

# Optimal point
data_x, data_y = data_linear.to_series(0).to_numpy(), data_linear.to_series(1).to_numpy()
theta_1_hat = np.corrcoef(data_x, data_y)[0, 1] * np.std(data_y) / np.std(data_x)
theta_0_hat = np.mean(data_y) - theta_1_hat * np.mean(data_x)

# Create the 3D plot
fig = plt.figure(figsize=(7, 5))
ax = fig.add_subplot(111, projection="3d")

X, Y = np.meshgrid(theta_0_values, theta_1_values)
surf = ax.plot_surface(
    X, Y, mse_values, cmap="viridis", alpha=0.6
)  # Use alpha to make it slightly transparent

# Scatter point using matplotlib
sc = ax.scatter(
    [theta_0_hat],
    [theta_1_hat],
    [mse_linear(theta_0_hat, theta_1_hat, data_linear)],
    marker="o",
    color="red",
    s=100,
    label="theta hat",
)

# Create a colorbar
cbar = fig.colorbar(surf, ax=ax, shrink=0.5, aspect=10)
cbar.set_label("Cost Value")

ax.set_title("MSE for different $\\theta_0, \\theta_1$")
ax.set_xlabel("$\\theta_0$")
ax.set_ylabel("$\\theta_1$")
ax.set_zlabel("MSE");

# plt.show()
```

<details>
<summary>点击查看代码</summary>

```python
# Predictions
yobs = data_linear["Age"]  # The true observations y
xs = data_linear["Length"]  # Needed for linear predictions
n = len(yobs)  # Predictions

yhats_constant = [thetahat for i in range(n)]  # Not used, but food for thought
yhats_linear = [theta_0_hat + theta_1_hat * x for x in xs]
```

</details>

```python
# Predictions
yobs = data_linear["Age"]  # The true observations y
xs = data_linear["Length"]  # Needed for linear predictions
n = len(yobs)  # Predictions

yhats_constant = [thetahat for i in range(n)]  # Not used, but food for thought
yhats_linear = [theta_0_hat + theta_1_hat * x for x in xs]
```

<details>
<summary>点击查看代码</summary>

```python
# In case we're in a weird style state
sns.set_theme()
adjust_fontsize(size=16)
%matplotlib inline

fig = plt.figure(figsize=(8, 1.5))
sns.rugplot(x=yobs, height=0.25, lw=2) ;
plt.axvline(thetahat, color='red', lw=4, label=r"$\hat{\theta}_0$");
plt.legend()
plt.yticks([]);
# plt.show()
```

</details>

```python
# In case we're in a weird style state
sns.set_theme()
adjust_fontsize(size=16)
%matplotlib inline

fig = plt.figure(figsize=(8, 1.5))
sns.rugplot(x=yobs, height=0.25, lw=2) ;
plt.axvline(thetahat, color='red', lw=4, label=r"$\hat{\theta}_0$");
plt.legend()
plt.yticks([]);
# plt.show()
```

<details>
<summary>点击查看代码</summary>

```python
# In case we're in a weird style state
sns.set_theme()
adjust_fontsize(size=16)
%matplotlib inline

sns.scatterplot(x=xs, y=yobs)
plt.plot(xs, yhats_linear, color='red', lw=4);
# plt.savefig('dugong_line.png', bbox_inches = 'tight');
# plt.show()
```

</details>

```python
# In case we're in a weird style state
sns.set_theme()
adjust_fontsize(size=16)
%matplotlib inline

sns.scatterplot(x=xs, y=yobs)
plt.plot(xs, yhats_linear, color='red', lw=4);
# plt.savefig('dugong_line.png', bbox_inches = 'tight');
# plt.show()
```

解释 RMSE（均方根误差）：

- 因为常数模型的误差**高于**线性模型的误差，
- 所以常数模型**不如**线性模型（至少在这个指标上是这样）。

## 常数模型 + MAE

现在我们可以看到，改变用于预测的模型会得出截然不同的最优模型参数。那么，如果我们转而改变模型评估中使用的损失函数，会发生什么呢？

这一次，我们将考虑以 L1 损失（绝对值损失）作为损失函数的常数模型。这意味着平均损失将表示为**平均绝对误差（Mean Absolute Error，MAE）**。

1. 选择模型：常数模型
2. 选择损失函数：L1 损失
3. 拟合模型
4. 评估模型性能

### 推导最优的 $\theta_0$

回顾一下，MAE 是数据 $D = \{y_1, y_2, ..., y_n\}$ 上的平均**绝对**损失（L1 损失）。

$$\hat{R}(\theta_0) = \frac{1}{n}\sum^{n}_{i=1} |y_i - \hat{y_i}| $$

给定常数模型 $\hat{y} = \theta_0$，我们可以将 MAE 写作：

$$\hat{R}(\theta_0) = \frac{1}{n}\sum^{n}_{i=1} |y_i - \theta_0| $$

为了拟合模型，我们利用微积分求导的方法找到使 MAE 最小的最优参数值 $\hat{\theta_0}$：

1. 对 $\hat{\theta_0}$ 求导：

$$
\begin{aligned}
\hat{R}(\theta_0) &= \frac{1}{n}\sum^{n}_{i=1} |y_i - \theta_0| \\
\frac{d}{d\theta_0} R(\theta_0) &= \frac{d}{d\theta_0} \left(\frac{1}{n} \sum^{n}_{i=1} |y_i - \theta_0| \right) \\
&= \frac{1}{n} \sum^{n}_{i=1} \frac{d}{d\theta_0} |y_i - \theta_0|
\end{aligned}
$$

- 在这里，我们似乎遇到了一个问题：当绝对值内的表达式为 0（即 $y_i = \theta_0$）时，绝对值的导数是没有定义的。目前我们先忽略这个问题。事实证明，忽略这一情况并不会影响我们的最终结果。
- 为了求导，我们分两种情况讨论。当 $\theta_0$ *小于或等于* $y_i$ 时，$y_i - \theta_0$ 一项为正值，绝对值不起作用。当 $\theta_0$ *大于* $y_i$ 时，$y_i - \theta_0$ 一项为负值。取绝对值会将其转换为正值，即 $-(y_i - \theta_0) = \theta_0 - y_i$。

$$|y_i - \theta_0| = \begin{cases} y_i - \theta_0 \quad \text{ if } \theta_0 \le y_i \\ \theta_0 - y_i \quad \text{if }\theta_0 > y_i \end{cases}$$

- 求导可得：

$$\frac{d}{d\theta_0} |y_i - \theta_0| = \begin{cases} \frac{d}{d\theta_0} (y_i - \theta_0) = -1 \quad \text{if }\theta_0 < y_i \\ \frac{d}{d\theta_0} (\theta_0 - y_i) = 1 \quad \text{if }\theta_0 > y_i \end{cases}$$

- 这意味着对于满足 $\theta_0 < y_i$ 和满足 $\theta_0 > y_i$ 的数据点，我们会得到不同的导数值。我们可以将其总结为：

$$
\frac{d}{d\theta_0} R(\theta_0) = \frac{1}{n} \sum^{n}_{i=1} \frac{d}{d\theta_0} |y_i - \theta_0| \\
= \frac{1}{n} \left[\sum_{\theta_0 < y_i} (-1) + \sum_{\theta_0 > y_i} (+1) \right]
$$

- 换句话说，我们对 $i = 1, 2, ..., n$ 各项求和：
  - 如果观测值 $y_i$ *大于*预测值 $\hat{\theta_0}$，则取 $-1$
  - 如果观测值 $y_i$ *小于*预测值 $\hat{\theta_0}$，则取 $+1$

2. 令导数方程等于 0：
   $$ 0 = \frac{1}{n}\sum_{\hat{\theta_0} < y_i} (-1) + \frac{1}{n}\sum_{\hat{\theta_0} > y_i} (+1) $$

3. 求解 $\hat{\theta_0}$：
   $$ 0 = -\frac{1}{n}\sum_{\hat{\theta_0} < y_i} (1) + \frac{1}{n}\sum_{\hat{\theta_0} > y_i} (1)$$

$$\sum_{\hat{\theta_0} < y_i} (1) = \sum_{\hat{\theta_0} > y_i} (1) $$

因此，使 MAE 最小化的常数模型参数 $\theta = \hat{\theta_0}$ 必须满足：

$$ \sum_{\hat{\theta_0} < y_i} (1) = \sum_{\hat{\theta_0} > y_i} (1) $$

换句话说，大于 $\theta_0$ 的观测值数量必须等于小于 $\theta_0$ 的观测值数量；方程左右两侧必须有相同数量的数据点。这正是中位数的定义，因此我们的最优值为

$$ \hat{\theta}_0 = median(y) $$

## 小结：损失优化、微积分与驻点

首先，将**目标函数（objective function）**定义为平均损失。

- 代入 L1 或 L2 损失。
- 代入模型，使得到的表达式成为关于 $\theta$ 的函数。

然后，求出目标函数的最小值：

1. 对 $\theta$ 求导。
2. 令导数等于 0。
3. 求解 $\hat{\theta}$。
4. （如果有多个参数）使用偏导数重复步骤 1–3。

回顾微积分中的驻点（critical points）：$R(\hat{\theta})$ 可能是极小值点、极大值点或鞍点！

- 从严谨角度来说，我们还应该进行二阶导数检验，即证明 $R''(\hat{\theta}) > 0$。
- MSE 具有**凸性（convexity）**这一性质，能够保证 $R(\hat{\theta})$ 是全局最小值。
- MAE 凸性的证明超出了本课程的范围。

## 损失函数的比较

我们现在已经尝试在 MSE 和 MAE 两种代价函数下拟合模型。这两种结果相比如何？

让我们考虑一个数据集，其中每条记录表示某家奶茶店每天售出的饮品数量。我们将拟合一个常数模型来预测明天会售出的饮品数量。

```python
drinks = np.array([20, 21, 22, 29, 33])
drinks
```

```
array([20, 21, 22, 29, 33])
```

```python
np.mean(drinks), np.median(drinks)
```

```
(25.0, 22.0)
```

如果我们在多个可能的 $\theta$ 取值上绘制各自的经验风险函数，我们会发现每个 $\hat{\theta}$ 确实都对应着最小的误差值：

![The graph on the left is the constant model loss with MSE error. The lowest point on the curve is annotated as theta = 25.0. The graph on the right is the constant model with MAE error. The lowest point on the curve is annotated as theta = 22.0.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/constant_model_loss_transformations/images/error.png)

注意，上面的 MSE 是一个**光滑（smooth）**函数——它在所有点处都可微，这使得使用数值方法对其进行最小化变得很容易。相比之下，MAE 在其每个“折点（kinks）”处都不可微。我们将在几周后探讨代价函数的光滑性如何影响我们应用数值优化的能力。

异常值（outliers）如何影响各自的代价函数？假设我们向数据集中添加第六个严重偏离常规尺度的值 1033。数据的均值大幅上升——从 25 飙升至 193——而中位数几乎没有变化，仅从 22 变为 25.5。

```python
drinks_with_outlier = np.append(drinks, 1033)
display(drinks_with_outlier)
np.mean(drinks_with_outlier), np.median(drinks_with_outlier)
```

```
array([  20,   21,   22,   29,   33, 1033])
(193.0, 25.5)
```

![On the left, MSE curve is shown with theta=193. On the right, MAE is shown with theata=25.5."](https://raw.githubusercontent.com/DS-100/course-notes/main/content/constant_model_loss_transformations/images/outliers.png)

这意味着在 MSE 下，最优模型参数 $\hat{\theta}$ 会受到异常值的强烈影响；而在 MAE 下，最优参数则不那么容易受异常数据的影响。我们可以将其概括为：MSE 对异常值**敏感（sensitive）**，而 MAE 对异常值**鲁棒（robust）**。

让我们再做另一个实验。这一次，我们向数据中额外添加一个非异常的数据点。

```python
drinks_with_additional_observation = np.append(drinks, 35)
drinks_with_additional_observation
```

```
array([20, 21, 22, 29, 33, 35])
```

当我们再次可视化代价函数时，会发现 MAE 现在在 22 到 29 之间绘制出一条水平线段。这意味着模型参数存在_无穷_多个最优值：任何 $\hat{\theta} \in [22, 29]$ 都能使 MAE 最小化。相比之下，MSE 仍然只有一个最佳的 $\hat{\theta}$ 值。换句话说，MSE 对 $\hat{\theta}$ 具有**唯一（unique）**解；而 MAE 不保证存在单一的唯一解。

![MSE is shown with theta=26.7](https://raw.githubusercontent.com/DS-100/course-notes/main/content/constant_model_loss_transformations/images/mse_loss_26.png)

![MAE plotted against theta-nought from 0 to 40. The curve falls steeply, flattens into a horizontal segment between about 22 and 29 at an MAE of roughly 5.7, then rises again. A dot marks a minimising theta of about 25.5 in the middle of that flat segment.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/constant_model_loss_transformations/images/mae_loss_infinite.png)

为了总结我们的例子，

|                        | MSE（均方损失）                                                   | MAE（平均绝对损失）                                                        |
| ---------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| 损失函数                  | $\hat{R}(\theta) = \frac{1}{n}\sum^{n}_{i=1} (y_i - \theta_0)^2$                                            | $\hat{R}(\theta) = \frac{1}{n}\sum^{n}_{i=1} \lvert y_i - \theta_0 \rvert$                                               |
| 最优 $\hat{\theta_0}$                   | $\hat{\theta_0} = mean(y) = \bar{y}$                      | $\hat{\theta_0} = median(y)$                 |
| 损失曲面           | ![显示 theta=26.7 的 MSE](https://raw.githubusercontent.com/DS-100/course-notes/main/content/constant_model_loss_transformations/images/mse_loss_26.png)  | ![以 theta_0 为横轴绘制的 MAE，在约 22 到 29 之间出现平坦最小值，MAE 约为 5.7。](https://raw.githubusercontent.com/DS-100/course-notes/main/content/constant_model_loss_transformations/images/mae_loss_infinite.png)    |
| 形状            | **光滑**——易于在几周后学习的数值方法中进行最小化  | **分段**——在每个“折点”处不可微，更难最小化。 |
| 异常值                   | 对异常值**敏感**（因为异常值会显著改变均值）。敏感程度也取决于数据集大小。                                                            | 对异常值**更鲁棒**。                                                                           |
| $\hat{\theta_0}$ 唯一性 | **唯一**的 $\hat{\theta_0}$                              | **并不总是唯一**——当 $n$ 为奇数时存在单个 $\hat{\theta_0}$，当 $n$ 为偶数时存在一个最优区间                                    |

## 线性模型的变换

至此，我们已经有了一种有效的方法来拟合模型以预测线性关系。给定特征变量和目标变量，我们可以应用四步流程来找到最优的模型参数。

上面的一个关键词是_线性_（linear）。在之前计算参数估计时，我们假设 $x_i$ 和 $y_i$ 之间大致呈线性关系。现实世界中的数据并不总是这么直截了当，但我们可以对数据进行变换，以尝试获得线性关系。

除了线性化之外，还可以有其他目标，例如使数据看起来更对称。
线性化使我们能够对变换后的数据拟合直线。

让我们重新回到儒艮（dugongs）的例子。它们的体长与年龄绘制如下：

<details>
<summary>点击查看代码</summary>

```python
# `corrcoef` computes the correlation coefficient between two variables
# `std` finds the standard deviation
x = dugongs["Length"].to_numpy()
y = dugongs["Age"].to_numpy()
r = np.corrcoef(x, y)[0, 1]
theta_1 = r * np.std(y) / np.std(x)
theta_0 = np.mean(y) - theta_1 * np.mean(x)

fig, ax = plt.subplots(1, 2, dpi=200, figsize=(8, 3))
ax[0].scatter(x, y)
ax[0].set_xlabel("Length")
ax[0].set_ylabel("Age")

ax[1].scatter(x, y)
ax[1].plot(x, theta_0 + theta_1 * x, "tab:red")
ax[1].set_xlabel("Length")
ax[1].set_ylabel("Age");
```

</details>

```python
# `corrcoef` computes the correlation coefficient between two variables
# `std` finds the standard deviation
x = dugongs["Length"].to_numpy()
y = dugongs["Age"].to_numpy()
r = np.corrcoef(x, y)[0, 1]
theta_1 = r * np.std(y) / np.std(x)
theta_0 = np.mean(y) - theta_1 * np.mean(x)

fig, ax = plt.subplots(1, 2, dpi=200, figsize=(8, 3))
ax[0].scatter(x, y)
ax[0].set_xlabel("Length")
ax[0].set_ylabel("Age")

ax[1].scatter(x, y)
ax[1].plot(x, theta_0 + theta_1 * x, "tab:red")
ax[1].set_xlabel("Length")
ax[1].set_ylabel("Age");
```

从左边的图表中，我们可以看到数据点有轻微的弯曲。右侧绘制SLR曲线导致拟合效果较差。

要让简单线性回归表现良好，我们希望 `\"Age\"` 与 `\"Length\"` 之间大致呈线性趋势。是什么让原始数据偏离了线性关系？注意 `\"Length\"` 大于 2.6 的那些数据点，它们的 `\"Age\"` 值相对其余数据明显偏高。如果能把这些点的 `\"Age\"` 值变得低一些，就相当于把这些点向下「平移」，从而减弱数据中的弯曲。对 $y_i$ 做对数变换（即取 $\log($ `\"Age\"` $)$）正好能做到这一点。

关于$\log$需要注意的重要一点：在Data 100（以及大多数高等STEM课程）中，$\log$表示以$e$为底的自然对数。基数为10的对数在相关情况下用$\log_{10}$表示。

<details>
<summary>点击查看代码</summary>

```python
z = np.log(y)

r = np.corrcoef(x, z)[0, 1]
theta_1 = r * np.std(z) / np.std(x)
theta_0 = np.mean(z) - theta_1 * np.mean(x)

fig, ax = plt.subplots(1, 2, dpi=200, figsize=(8, 3))
ax[0].scatter(x, z)
ax[0].set_xlabel("Length")
ax[0].set_ylabel(r"$\log{(Age)}$")

ax[1].scatter(x, z)
ax[1].plot(x, theta_0 + theta_1 * x, "tab:red")
ax[1].set_xlabel("Length")
ax[1].set_ylabel(r"$\log{(Age)}$")

plt.subplots_adjust(wspace=0.3)
```

</details>

```python
z = np.log(y)

r = np.corrcoef(x, z)[0, 1]
theta_1 = r * np.std(z) / np.std(x)
theta_0 = np.mean(z) - theta_1 * np.mean(x)

fig, ax = plt.subplots(1, 2, dpi=200, figsize=(8, 3))
ax[0].scatter(x, z)
ax[0].set_xlabel("Length")
ax[0].set_ylabel(r"$\log{(Age)}$")

ax[1].scatter(x, z)
ax[1].plot(x, theta_0 + theta_1 * x, "tab:red")
ax[1].set_xlabel("Length")
ax[1].set_ylabel(r"$\log{(Age)}$")

plt.subplots_adjust(wspace=0.3)
```

我们的 SLR 拟合效果看起来好多了！现在我们有了一个新的目标变量：SLR 模型现在试图预测 `"Age"` 的_对数_，而不是未经变换的 `"Age"`。换句话说，我们应用了变换 $z_i = \log{(y_i)}$。请注意，得到的模型在**参数上仍然是线性的**（linear in the parameters），参数为 $\theta = [\theta_0, \theta_1]$。该 SLR 模型变为：

$$\hat{\log{y}} = \theta_0 + \theta_1 x$$

$$\hat{z} = \theta_0 + \theta_1 x$$

事实证明，这种线性化的关系可以帮助我们理解 $x$ 和 $y$ 之间的潜在关系。如果我们重新整理上面的关系式，就会发现：

$$\log{(y)} = \theta_0 + \theta_1 x$$

$$y = e^{\theta_0 + \theta_1 x}$$

$$y = (e^{\theta_0})e^{\theta_1 x}$$

$$y_i = C e^{k x}$$

其中 $C$ 和 $k$ 为某些常数。

$y$ 是 $x$ 的*指数*函数。对未变换的变量进行指数拟合也证实了这一发现。

<details>
<summary>点击查看代码</summary>

```python
plt.figure(dpi=120, figsize=(4, 3))

plt.scatter(x, y)
plt.plot(x, np.exp(theta_0) * np.exp(theta_1 * x), "tab:red")
plt.xlabel("Length")
plt.ylabel("Age");
```

</details>

```python
plt.figure(dpi=120, figsize=(4, 3))

plt.scatter(x, y)
plt.plot(x, np.exp(theta_0) * np.exp(theta_1 * x), "tab:red")
plt.xlabel("Length")
plt.ylabel("Age");
```

您可能会想：为什么我们选择应用对数变换呢？为什么不选择其他某个函数来使数据线性化呢？

实际上，很多能改变 `\"Age\"` 与 `\"Length\"` 相对尺度的数学运算在这里都可行。例如，除了取 log(`\"Age\"`) 来「压缩」年龄值之间的差异，我们也可以取 (`\"Length\"`)$^2$ 来「放大」长度值之间的差异。

## 多元线性回归

多元线性回归是简单线性回归的扩展，它在模型中添加了其他特征。多元线性回归模型的形式为：

$$\hat{y} = \theta_0\:+\:\theta_1x_{1}\:+\:\theta_2 x_{2}\:+\:...\:+\:\theta_p x_{p}$$

我们对 $y$、$\hat{y}$ 的预测值是单个**观察值**（特征）$x_i$和参数$\theta_i$的线性组合。

我们将在下一次讲座中深入探讨多元线性回归。

## 拓展：使用代数技巧计算常数模型的 MSE

此前，我们使用微积分计算了常数模型的均方误差。结果表明，有一种更优雅的方法可以代数上执行相同的极小化，而完全不使用微积分。

在这一计算中，我们利用了**偏离均值的偏差和为0**或$\sum_{i=1}^{n} (y_i - \bar{y}) = 0$的事实。

让我们快速 walkthrough 这一证明：

$$
\begin{aligned}
\sum_{i=1}^{n} (y_i - \bar{y}) &= \sum_{i=1}^{n} y_i - \sum_{i=1}^{n} \bar{y} \\
 &= \sum_{i=1}^{n} y_i - n\bar{y} \\
 &= \sum_{i=1}^{n} y_i - n\frac{1}{n}\sum_{i=1}^{n}y_i \\
 &= \sum_{i=1}^{n} y_i - \sum_{i=1}^{n}y_i \\
 & = 0
\end{aligned}
$$

在我们的计算中，我们还将使用方差作为样本的定义。作为复习：

$$\sigma_y^2 = \frac{1}{n}\sum_{i=1}^{n} (y_i - \bar{y})^2$$

进入我们的均方误差最小化计算：

$$
\begin{aligned}
R(\theta) &= {\frac{1}{n}}\sum^{n}_{i=1} (y_i - \theta)^2
\\ &= \frac{1}{n}\sum^{n}_{i=1} [(y_i - \bar{y}) + (\bar{y} - \theta)]^2\quad \quad \text{using trick that a-b can be written as (a-c) + (c-b) } \\
&\quad \quad \quad \quad \quad \quad \quad \quad \quad \quad \quad \quad \quad \quad \space \space \text{where a, b, and c are any numbers}
\\ &= \frac{1}{n}\sum^{n}_{i=1} [(y_i - \bar{y})^2 + 2(y_i - \bar{y})(\bar{y} - \theta) + (\bar{y} - \theta)^2]
\\ &= \frac{1}{n}[\sum^{n}_{i=1}(y_i - \bar{y})^2 + 2(\bar{y} - \theta)\sum^{n}_{i=1}(y_i - \bar{y}) + n(\bar{y} - \theta)^2] \quad \quad  \text{distribute sum to individual terms}
\\ &= \frac{1}{n}\sum^{n}_{i=1}(y_i - \bar{y})^2 + \frac{2}{n}(\bar{y} - \theta)\cdot0 + (\bar{y} - \theta)^2 \quad \quad  \text{sum of deviations from mean is 0}
\\ &= \sigma_y^2 + (\bar{y} - \theta)^2
\end{aligned}
$$

由于方差不能为负，我们知道我们的第一项$\sigma_y^2$至少为0。此外，请注意，**第一项根本不涉及$\theta$**，这意味着改变我们的模型不会改变这个值。为了确定$\hat{\theta}$，我们实际上可以忽略这个项。

查看第二项$(\bar{y} - \theta)^2$，因为它被平方，我们知道它至少为0。由于这个项确实涉及$\theta$，选择能最小化此项的$\theta$值将使我们能够最小化平均损失。当第二项等于0时，即$\theta = \bar{y}$，或者更准确地说，$\hat{\theta} = \bar{y} = mean(y)$。

> **note**
> 在上述推导中，我们将期望损失 $R(\theta)$ 分解为两个关键部分：数据的方差 $\sigma_y^2$ 以及偏差的平方 $(\bar{y} - \theta)^2$。这一分解对于理解统计模型中估计量的行为很有启发意义。

- **方差$\sigma_y^2$**：该项表示数据点围绕其均值$\bar{y}$的分布，是数据固有可变性的度量。重要的是，它不依赖于$\theta$的选择，这意味着它是数据的固定属性。方差是数据离散度的指标，对于理解数据集的结构至关重要，但无论我们如何调整模型参数$\theta$，它保持不变。

- **偏差平方$(\bar{y} - \theta)^2$**：该项捕捉估计量的偏差，定义为数据点均值$\bar{y}$与参数$\theta$差值的平方。偏差量化了估计$\theta$时引入的系统误差。最小化此项对于提高估计量的准确性至关重要。当$\theta = \bar{y}$时，偏差为0，表明该估计量对于其估计的参数无偏差。这突显了统计估计中的一个关键原则：选择$\theta$为样本均值$\bar{y}$可最小化平均损失，使估计量对于总体均值无偏差。（无偏差，但不一定是*高效*：对于重尾分布，样本中位数在方差方面可能更低。）
