> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — 学习成果**
>
> - 在 MSE 和 MAE 损失函数下推导常数模型的最优模型参数。
> - 评估 MSE 和 MAE 风险之间的差异。
> - 理解变量线性化变换的必要性。

上次，我们介绍了建模过程。我们建立了一个框架，按照一套工作流来预测目标变量作为我们特征的函数：

1. 选择模型——我们如何表示世界？
2. 选择损失函数——我们如何量化预测误差？
3. 拟合模型——给定我们的数据，我们如何选择模型的最佳参数？
4. 评估模型性能——我们如何评估这个过程是否产生了一个好的模型？

为了说明这一过程，我们在简单线性回归（SLR）中使用均方误差（MSE）作为损失函数推导出了最优模型参数。以下是简单线性回归建模过程的摘要：

> **image — images/slr_modeling.png**
> :alt: First, choose a model. Second, choose a loss function. Third, fit the model. And fourth, evaluate the model performance.
> :width: 600

在上一节课的末尾，我们深入探讨了步骤4——评估模型性能——，以简单线性回归（SLR）为例。在本节课中，我们还将使用新模型探索建模过程，继续通过在新的模型——常数模型——下寻找最佳模型参数来熟悉建模过程，并测试两种不同的损失函数来理解损失的选择如何影响模型设计。稍后，我们将讨论当线性模型无法最佳捕捉数据中的趋势时会出现什么情况，以及创建更好模型的解决方案。

在我们深入建模过程之前，让我们快速回顾一些重要的术语。

$x$ : 输入 / 特征 / 协变量 / 预测器 / 回归器（自变量）

$y$ ：输出 / 响应 / 结果（因变量）

$\hat{y}$ ：预测响应（$y$ 的估计值）

$\theta$ ：模型参数 / 权重 / 系数

$\hat{\theta}$ ：估计量，即已学习的（最优）参数值

## Constant Model + MSE

现在，我们从简单线性回归模型转向恒定模型，也称为汇总统计量。恒定模型与我们之前探讨过的简单线性回归模型略有不同。恒定模型不是根据输入的特征变量生成预测，而是总是*预测同一个常数*。这忽略了变量之间的任何关系。例如，假设我们想预测一家波霸店一天卖出的饮料数量。波霸茶销售很可能取决于一年中的时间、天气、顾客的感受、是否在学期内等，但恒定模型忽略了这些因素，而选择了更简单的模型。换句话说，恒定模型采用了**简化假设**。它经常作为基线，用于与其他更复杂的模型进行比较。如果一个复杂模型与非常简单的恒定模型相比具有可比性或更差的性能，它可能会质疑更复杂模型中其他特征的真正有用性。

它也是一个参数化统计模型：

$$\hat{y} = \theta_0$$

常数模型的 $\theta_0$ 是参数，就像 $\theta_0$ 和 $\theta_1$ 是 SLR 中的参数一样。
由于我们的参数 $\theta_0$ 是 1 维的（$\theta_0 \in \mathbb{R}$），我们现在没有输入到我们的模型中，并且将始终预测 $\hat{y} = \theta_0$。

### Deriving the optimal $\theta_0$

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

\begin{align}
\frac{d}{d\theta_0}\text{R}(\theta) & = \frac{d}{d\theta_0}(\frac{1}{n}\sum^{n}_{i=1} (y_i - \theta_0)^2)
\\ &= \frac{1}{n}\sum^{n}_{i=1} \frac{d}{d\theta_0}  (y_i - \theta_0)^2 \quad \quad \text{a derivative of sum is a sum of derivatives}
\\ &= \frac{1}{n}\sum^{n}_{i=1} 2 (y_i - \theta_0) (-1) \quad \quad \text{chain rule}
\\ &= {\frac{-2}{n}}\sum^{n}_{i=1} (y_i - \theta_0) \quad \quad \text{simplify constants}
\end{align}

2. 将导数方程设置为等于0：

   $$
   0 = {\frac{-2}{n}}\sum^{n}_{i=1} (y_i - \hat{\theta_0})
   $$

3. 解得$\hat{\theta_0}$

$$
\begin{align}
0 &= {\frac{-2}{n}}\sum^{n}_{i=1} (y_i - \hat{\theta_0})
\\ &= \sum^{n}_{i=1} (y_i - \hat{\theta_0}) \quad \quad \text{divide both sides by} \frac{-2}{n}
\\ &= \left(\sum^{n}_{i=1} y_i\right) - \left(\sum^{n}_{i=1} \hat{\theta_0}\right) \quad \quad \text{separate sums}
\\ &= \left(\sum^{n}_{i=1} y_i\right) - (n \cdot \hat{\theta_0}) \quad \quad  \text{c + c + … + c = nc}
\\ n \cdot \hat{\theta_0} &= \sum^{n}_{i=1} y_i
\\ \hat{\theta_0} &= \frac{1}{n} \sum^{n}_{i=1} y_i
\\ \hat{\theta_0} &= \bar{y}
\end{align}
$$

> **注意**
> 结果的**均值**实现了恒定模型的MSE最小值。MSE最小值是$y$的**样本方差**。
>
> $$
> \begin{align}
> R(\hat{\theta_0}) & = R(\bar{y}) \\
> & = \frac{1}{n}\sum_{i=1}^{n}(y_i-\bar{y})^2\\
> &= \sigma_y^2
> \end{align}
> $$
>
> $R^2$被解释为“由线性模型解释”的$y$方差的**部分**。
>
> \begin{align}
> R^2 &= \frac{\Delta \text{ in area}}{\text{Constant model area}}\\\\
> &= \frac{\text{MSE}_\text{constant model} - \text{MSE}_\text{linear model}}{\text{MSE}_\text{constant model}}
> \end{align}

让我们花点时间解释这个结果。$\hat{\theta_0} = \bar{y}$是恒定模型 + MSE的最优参数。
无论你有什么数据样本，它都是成立的，并为均值作为常见汇总统计量提供了一些正式理由。

我们的最优模型参数是使损失函数取最小值的参数值。该损失函数的最小值可以表示为：

$$R(\hat{\theta_0}) = \min_{\theta_0} R(\theta_0)$$

用平实的英语重新陈述以上内容：我们关注的成本函数在输入最佳参数时的取值。此最优模型参数 $\hat{\theta_0}$ 是使成本 $\theta_0$ 取最小值的 $R$ 的值。

出于建模目的，我们对成本的最小值 $R(\hat{\theta_0})$ 关心较少，更关心产生这种最低平均损失的 $\theta_0$ 的值。换句话说，我们关心的是找到最佳参数值，使得：

$$\hat{\theta_0} = \underset{\theta_0}{\operatorname{\arg\min}}\:R(\theta_0)$$

也就是说，我们要找到使成本函数取最小值的 **arg**ument $\theta_0$。

### Comparing Two Different Models, Both Fit with MSE

现在我们已经探讨了带有 L2 损失的常数模型，我们可以将其与上一讲学习的简单线性回归模型进行比较。考虑下面的数据集，其中包含海牛的年龄和长度的信息。假设我们要预测海牛的年龄：

|                        | 常数模型                                                   | 简单线性回归                                                        |
| ---------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| model                  | $\hat{y} = \theta_0$                                             | $\hat{y} = \theta_0 + \theta_1 x$                                                |
| data                   | 年龄样本 $D = \{y_1, y_2, ..., y_n\}$                      | 年龄样本 $D = \{(x_1, y_1), (x_2, y_2), ..., (x_n, y_n)\}$                |
| dimensions             | $\hat{\theta_0}$ 是 1-D                                          | $\hat{\theta} = [\hat{\theta_0}, \hat{\theta_1}]$ 是 2-D                        |
| loss surface           | 2-D ![常数模型损失面的二维图，最小值位于单个点](https://ds100.org/course-notes/constant_model_loss_transformations/images/constant_loss_surface.png)                        | 3-D ![简单线性回归损失面的三维图，标记最小值](https://ds100.org/course-notes/constant_model_loss_transformations/images/slr_loss_surface.png)                                            |
| loss model             | $\hat{R}(\theta) = \frac{1}{n}\sum^{n}_{i=1} (y_i - \theta_0)^2$ | $\hat{R}(\theta_0, \theta_1) = \frac{1}{n}\sum^{n}_{i=1} (y_i - (\theta_0 + \theta_1 x))^2$ |
| RMSE                   | 7.72                                                             | 4.31                                                                            |
| predictions visualized | 毛边图 ![毛边图，标记 θ̂₀](https://ds100.org/course-notes/constant_model_loss_transformations/images/dugong_rug.png) | 散点图 ![散点图显示数据点及表示预测的线](https://ds100.org/course-notes/constant_model_loss_transformations/images/dugong_scatter.png) |

（请注意，我们的简单线性回归散点图中的点视觉上不是很好的线性拟合。我们会回来讨论这一点）。

下面包含生成图表和模型的代码，但我们不会深入讲解它。

`> **dropdown — Click to see the code**

> ```python
> import numpy as np
> import polars as pl
> import matplotlib.pyplot as plt
> %matplotlib inline
> import seaborn as sns
> import itertools
> from mpl_toolkits.mplot3d import Axes3D
> dugongs = pl.read_csv("data/dugongs.csv")
> data_constant = dugongs["Age"]
> data_linear = dugongs[["Length", "Age"]]

````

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

`> **dropdown — Click to see the code**
> ```python
> # Big font helper
> def adjust_fontsize(size=None):
>     SMALL_SIZE = 8
>     MEDIUM_SIZE = 10
>     BIGGER_SIZE = 12
>     if size != None:
>         SMALL_SIZE = MEDIUM_SIZE = BIGGER_SIZE = size
>
>     plt.rc("font", size=SMALL_SIZE)  # controls default text sizes
>     plt.rc("axes", titlesize=SMALL_SIZE)  # fontsize of the axes title
>     plt.rc("axes", labelsize=MEDIUM_SIZE)  # fontsize of the x and y labels
>     plt.rc("xtick", labelsize=SMALL_SIZE)  # fontsize of the tick labels
>     plt.rc("ytick", labelsize=SMALL_SIZE)  # fontsize of the tick labels
>     plt.rc("legend", fontsize=SMALL_SIZE)  # legend fontsize
>     plt.rc("figure", titlesize=BIGGER_SIZE)  # fontsize of the figure title
>
> plt.style.use("default")  # Revert style to default mpl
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

plt.style.use("default")  # Revert style to default mpl
```

`> **dropdown — Click to see the code**

> ```python
> #| fig-alt: The loss surface for the constant model is plotted with the global minimum marked.
> # Constant Model + MSE
> plt.style.use('default') # Revert style to default mpl
> adjust_fontsize(size=16)
> %matplotlib inline
>
> def mse_constant(theta, data):
>     return np.mean(np.array([(y_obs - theta) ** 2 for y_obs in data]), axis=0)
>
> thetas = np.linspace(-20, 42, 1000)
> l2_loss_thetas = mse_constant(thetas, data_constant)
>
> # Plotting the loss surface
> plt.plot(thetas, l2_loss_thetas)
> plt.xlabel(r'$\theta_0$')
> plt.ylabel(r'MSE')
>
> # Optimal point
> thetahat = data_constant.mean()
> plt.scatter([thetahat], [mse_constant(thetahat, data_constant)], s=50, label = r"$\hat{\theta}_0$")
> plt.legend();
> plt.show()

````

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

`> **dropdown — Click to see the code**
> ```python
> #| fig-alt: 3D loss surface with varying values of theta_0 and theta_1. The minimum point on the loss surface is marked
> # SLR + MSE
> def mse_linear(theta_0, theta_1, data_linear):
>     data_x, data_y = (
>         data_linear.to_series(0).to_numpy(),
>         data_linear.to_series(1).to_numpy(),
>     )
>     return np.mean(
>         np.array([(y - (theta_0 + theta_1 * x)) ** 2 for x, y in zip(data_x, data_y)]),
>         axis=0,
>     )
>
>
> # plotting the loss surface
> theta_0_values = np.linspace(-80, 20, 80)
> theta_1_values = np.linspace(-10, 30, 80)
> mse_values = np.array(
>     [[mse_linear(x, y, data_linear) for x in theta_0_values] for y in theta_1_values]
> )
>
> # Optimal point
> data_x, data_y = data_linear.to_series(0).to_numpy(), data_linear.to_series(1).to_numpy()
> theta_1_hat = np.corrcoef(data_x, data_y)[0, 1] * np.std(data_y) / np.std(data_x)
> theta_0_hat = np.mean(data_y) - theta_1_hat * np.mean(data_x)
>
> # Create the 3D plot
> fig = plt.figure(figsize=(7, 5))
> ax = fig.add_subplot(111, projection="3d")
>
> X, Y = np.meshgrid(theta_0_values, theta_1_values)
> surf = ax.plot_surface(
>     X, Y, mse_values, cmap="viridis", alpha=0.6
> )  # Use alpha to make it slightly transparent
>
> # Scatter point using matplotlib
> sc = ax.scatter(
>     [theta_0_hat],
>     [theta_1_hat],
>     [mse_linear(theta_0_hat, theta_1_hat, data_linear)],
>     marker="o",
>     color="red",
>     s=100,
>     label="theta hat",
> )
>
> # Create a colorbar
> cbar = fig.colorbar(surf, ax=ax, shrink=0.5, aspect=10)
> cbar.set_label("Cost Value")
>
> ax.set_title("MSE for different $\\theta_0, \\theta_1$")
> ax.set_xlabel("$\\theta_0$")
> ax.set_ylabel("$\\theta_1$")
> ax.set_zlabel("MSE");
>
> # plt.show()
````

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

`> **dropdown — Click to see the code**

> ```python
> # Predictions
> yobs = data_linear["Age"]  # The true observations y
> xs = data_linear["Length"]  # Needed for linear predictions
> n = len(yobs)  # Predictions
>
> yhats_constant = [thetahat for i in range(n)]  # Not used, but food for thought
> yhats_linear = [theta_0_hat + theta_1_hat * x for x in xs]

````

```python
# Predictions
yobs = data_linear["Age"]  # The true observations y
xs = data_linear["Length"]  # Needed for linear predictions
n = len(yobs)  # Predictions

yhats_constant = [thetahat for i in range(n)]  # Not used, but food for thought
yhats_linear = [theta_0_hat + theta_1_hat * x for x in xs]
```

`> **dropdown — Click to see the code**
> ```python
> #| fig-alt: Constant Model Rug Plot
> # In case we're in a weird style state
> sns.set_theme()
> adjust_fontsize(size=16)
> %matplotlib inline
>
> fig = plt.figure(figsize=(8, 1.5))
> sns.rugplot(x=yobs, height=0.25, lw=2) ;
> plt.axvline(thetahat, color='red', lw=4, label=r"$\hat{\theta}_0$");
> plt.legend()
> plt.yticks([]);
> # plt.show()
````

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

`> **dropdown — Click to see the code**

> ```python
> #| fig-alt: SLR model scatter plot 
> # In case we're in a weird style state
> sns.set_theme()
> adjust_fontsize(size=16)
> %matplotlib inline
>
> sns.scatterplot(x=xs, y=yobs)
> plt.plot(xs, yhats_linear, color='red', lw=4);
> # plt.savefig('dugong_line.png', bbox_inches = 'tight');
> # plt.show()

````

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

Interpreting the RMSE (Root Mean Squared Error):

- Because the constant error is **HIGHER** than the linear error,
- The constant model is **WORSE** than the linear model (at least for this metric).

## Constant Model + MAE

We see now that changing the model used for prediction leads to a wildly different result for the optimal model parameter. What happens if we instead change the loss function used in model evaluation?

This time, we will consider the constant model with L1 (absolute loss) as the loss function. This means that the average loss will be expressed as the **Mean Absolute Error (MAE)**.

1. Choose a model: constant model
2. Choose a loss function: L1 loss
3. Fit the model
4. Evaluate model performance

### Deriving the optimal $\theta_0$

Recall that the MAE is average **absolute** loss (L1 loss) over the data $D = \{y_1, y_2, ..., y_n\}$.

$$\hat{R}(\theta_0) = \frac{1}{n}\sum^{n}_{i=1} |y_i - \hat{y_i}| $$

Given the constant model $\hat{y} = \theta_0$, we can write the MAE as:

$$\hat{R}(\theta_0) = \frac{1}{n}\sum^{n}_{i=1} |y_i - \theta_0| $$

To fit the model, we find the optimal parameter value $\hat{\theta_0}$ that minimizes the MAE by differentiating using a calculus approach:

1. Differentiate with respect to $\hat{\theta_0}$:

\begin{align}
\hat{R}(\theta_0) &= \frac{1}{n}\sum^{n}_{i=1} |y_i - \theta_0| \\
\frac{d}{d\theta_0} R(\theta_0) &= \frac{d}{d\theta_0} \left(\frac{1}{n} \sum^{n}_{i=1} |y_i - \theta_0| \right) \\
&= \frac{1}{n} \sum^{n}_{i=1} \frac{d}{d\theta_0} |y_i - \theta_0|
\end{align}

- Here, we seem to have run into a problem: the derivative of an absolute value is undefined when the argument is 0 (i.e. when $y_i = \theta_0$). For now, we'll ignore this issue. It turns out that disregarding this case doesn't influence our final result.
- To perform the derivative, consider two cases. When $\theta_0$ is *less than or equal to* $y_i$, the term $y_i - \theta_0$ will be positive and the absolute value has no impact. When $\theta_0$ is *greater than* $y_i$, the term $y_i - \theta_0$ will be negative. Applying the absolute value will convert this to a positive value, which we can express by saying $-(y_i - \theta_0) = \theta_0 - y_i$.

$$|y_i - \theta_0| = \begin{cases} y_i - \theta_0 \quad \text{ if } \theta_0 \le y_i \\ \theta_0 - y_i \quad \text{if }\theta_0 > y_i \end{cases}$$

- Taking derivatives:

$$\frac{d}{d\theta_0} |y_i - \theta_0| = \begin{cases} \frac{d}{d\theta_0} (y_i - \theta_0) = -1 \quad \text{if }\theta_0 < y_i \\ \frac{d}{d\theta_0} (\theta_0 - y_i) = 1 \quad \text{if }\theta_0 > y_i \end{cases}$$

- This means that we obtain a different value for the derivative for data points where $\theta_0 < y_i$ and where $\theta_0 > y_i$. We can summarize this by saying:

$$
\frac{d}{d\theta_0} R(\theta_0) = \frac{1}{n} \sum^{n}_{i=1} \frac{d}{d\theta_0} |y_i - \theta_0| \\
= \frac{1}{n} \left[\sum_{\theta_0 < y_i} (-1) + \sum_{\theta_0 > y_i} (+1) \right]
$$

- In other words, we take the sum of values for $i = 1, 2, ..., n$:
  - $-1$ if our observation $y_i$ is *greater than* our prediction $\hat{\theta_0}$
  - $+1$ if our observation $y_i$ is *smaller than* our prediction $\hat{\theta_0}$

2. Set the derivative equation equal to 0:
   $$ 0 = \frac{1}{n}\sum_{\hat{\theta_0} < y_i} (-1) + \frac{1}{n}\sum_{\hat{\theta_0} > y_i} (+1) $$

3. Solve for $\hat{\theta_0}$:
   $$ 0 = -\frac{1}{n}\sum_{\hat{\theta_0} < y_i} (1) + \frac{1}{n}\sum_{\hat{\theta_0} > y_i} (1)$$

$$\sum_{\hat{\theta_0} < y_i} (1) = \sum_{\hat{\theta_0} > y_i} (1) $$

Thus, the constant model parameter $\theta = \hat{\theta_0}$ that minimizes MAE must satisfy:

$$ \sum_{\hat{\theta_0} < y_i} (1) = \sum_{\hat{\theta_0} > y_i} (1) $$

In other words, the number of observations greater than $\theta_0$ must be equal to the number of observations less than $\theta_0$; there must be an equal number of points on the left and right sides of the equation. This is the definition of median, so our optimal value is
$$ \hat{\theta}_0 = median(y) $$

## Summary: Loss Optimization, Calculus, and Critical Points

First, define the **objective function** as average loss.

- Plug in L1 or L2 loss.
- Plug in the model so that the resulting expression is a function of $\theta$.

Then, find the minimum of the objective function:

1. Differentiate with respect to $\theta$.
2. Set equal to 0.
3. Solve for $\hat{\theta}$.
4. (If we have multiple parameters) repeat steps 1-3 with partial derivatives.

Recall critical points from calculus: $R(\hat{\theta})$ could be a minimum, maximum, or saddle point!

- We should technically also perform the second derivative test, i.e., show $R''(\hat{\theta}) > 0$.
- MSE has a property—**convexity**—that guarantees that $R(\hat{\theta})$ is a global minimum.
- The proof of convexity for MAE is beyond this course.

## Comparing Loss Functions

We've now tried our hand at fitting a model under both MSE and MAE cost functions. How do the two results compare?

Let's consider a dataset where each entry represents the number of drinks sold at a bubble tea store each day. We'll fit a constant model to predict the number of drinks that will be sold tomorrow.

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

If we plot each empirical risk function across several possible values of $\theta$, we find that each $\hat{\theta}$ does indeed correspond to the lowest value of error:

> **image — images/error.png**
> :alt: The graph on the left is the constant model loss with MSE error. The lowest point on the curve is annotated as theta = 25.0. The graph on the right is the constant model with MAE error. The lowest point on the curve is annotated as theta = 22.0.

Notice that the MSE above is a **smooth** function – it is differentiable at all points, making it easy to minimize using numerical methods. The MAE, in contrast, is not differentiable at each of its "kinks." We'll explore how the smoothness of the cost function can impact our ability to apply numerical optimization in a few weeks.

How do outliers affect each cost function? Imagine we add a sixth, wildly out-of-scale value of 1033 to the dataset. The mean of the data increases substantially — from 25 to 193 — while the median barely moves, from 22 to 25.5.

```python
drinks_with_outlier = np.append(drinks, 1033)
display(drinks_with_outlier)
np.mean(drinks_with_outlier), np.median(drinks_with_outlier)
```

```
array([  20,   21,   22,   29,   33, 1033])
(193.0, 25.5)
```

> **image — images/outliers.png**
> :alt: On the left, MSE curve is shown with theta=193. On the right, MAE is shown with theata=25.5."

This means that under the MSE, the optimal model parameter $\hat{\theta}$ is strongly affected by the presence of outliers. Under the MAE, the optimal parameter is not as influenced by outlying data. We can generalize this by saying that the MSE is **sensitive** to outliers, while the MAE is **robust** to outliers.

Let's try another experiment. This time, we'll add an additional, non-outlying datapoint to the data.

```python
drinks_with_additional_observation = np.append(drinks, 35)
drinks_with_additional_observation
```

```
array([20, 21, 22, 29, 33, 35])
```

When we again visualize the cost functions, we find that the MAE now plots a horizontal line between 22 and 29. This means that there are _infinitely_ many optimal values for the model parameter: any value $\hat{\theta} \in [22, 29]$ will minimize the MAE. In contrast, the MSE still has a single best value for $\hat{\theta}$. In other words, the MSE has a **unique** solution for $\hat{\theta}$; the MAE is not guaranteed to have a single unique solution.

> **image — images/mse_loss_26.png**
> :width: 350
> :alt: MSE is shown with theta=26.7

> **image — images/mae_loss_infinite.png**
> :width: 350 
> :alt: MAE plotted against theta-nought from 0 to 40. The curve falls steeply, flattens into a horizontal segment between about 22 and 29 at an MAE of roughly 5.7, then rises again. A dot marks a minimising theta of about 25.5 in the middle of that flat segment.

To summarize our example,

|                        | MSE (Mean Squared Loss)                                                   | MAE (Mean Absolute Loss)                                                        |
| ---------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| Loss Function                  | $\hat{R}(\theta) = \frac{1}{n}\sum^{n}_{i=1} (y_i - \theta_0)^2$                                            | $\hat{R}(\theta) = \frac{1}{n}\sum^{n}_{i=1} \lvert y_i - \theta_0 \rvert$                                               |
| Optimal $\hat{\theta_0}$                   | $\hat{\theta_0} = mean(y) = \bar{y}$                      | $\hat{\theta_0} = median(y)$                 |
| Loss Surface           | ![MSE is shown with theta=26.7](https://ds100.org/course-notes/constant_model_loss_transformations/images/mse_loss_26.png)  | ![MAE plotted against theta-nought, with a flat minimum between about 22 and 29 at an MAE of roughly 5.7.](https://ds100.org/course-notes/constant_model_loss_transformations/images/mae_loss_infinite.png)    |
| Shape            | **Smooth** - easy to minimize using numerical methods (in a few weeks)  | **Piecewise** - at each of the “kinks,” it’s not differentiable. Harder to minimize. |
| Outliers                   | **Sensitive** to outliers (since they change mean substantially). Sensitivity also depends on the dataset size.                                                            | **More robust** to outliers.                                                                           |
| $\hat{\theta_0}$ Uniqueness | **Unique** $\hat{\theta_0}$                              | **Not always unique** — a single $\hat{\theta_0}$ when $n$ is odd, an interval of them when $n$ is even                                    |

## Transformations of Linear Models

At this point, we have an effective method of fitting models to predict linear relationships. Given a feature variable and target, we can apply our four-step process to find the optimal model parameters.

A key word above is _linear_. When we computed parameter estimates earlier, we assumed that $x_i$ and $y_i$ shared a roughly linear relationship. Data in the real world isn't always so straightforward, but we can transform the data to try and obtain linearity.

Other goals in addition to linearity are possible, for example, making data appear more symmetric.
Linearity allows us to fit lines to the transformed data.

Let's revisit our dugongs example. The lengths and ages are plotted below:

`> **dropdown — Click to see the code**
> ```python
> #| fig-alt: Two scatterplots are shown. On the left, length is plotted against age with the datapoints in blue and showing a positive correlation, although there is some curvature. On the right is the same plot with the addition of a red line that appears centered in the data. Some of the data points are very far from the line.
> # `corrcoef` computes the correlation coefficient between two variables
> # `std` finds the standard deviation
> x = dugongs["Length"].to_numpy()
> y = dugongs["Age"].to_numpy()
> r = np.corrcoef(x, y)[0, 1]
> theta_1 = r * np.std(y) / np.std(x)
> theta_0 = np.mean(y) - theta_1 * np.mean(x)
>
> fig, ax = plt.subplots(1, 2, dpi=200, figsize=(8, 3))
> ax[0].scatter(x, y)
> ax[0].set_xlabel("Length")
> ax[0].set_ylabel("Age")
>
> ax[1].scatter(x, y)
> ax[1].plot(x, theta_0 + theta_1 * x, "tab:red")
> ax[1].set_xlabel("Length")
> ax[1].set_ylabel("Age");
````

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

`> **dropdown — Click to see the code**

> ```python
> #| fig-alt: Two scatterplots are shown. On the left, length is plotted against log(Age) with the datapoints in blue and showing a positive correlation. On the right is the same plot with the addition of a red line that appears centered in the data. This time all datapoints appear close to the line.
> z = np.log(y)
>
> r = np.corrcoef(x, z)[0, 1]
> theta_1 = r * np.std(z) / np.std(x)
> theta_0 = np.mean(z) - theta_1 * np.mean(x)
>
> fig, ax = plt.subplots(1, 2, dpi=200, figsize=(8, 3))
> ax[0].scatter(x, z)
> ax[0].set_xlabel("Length")
> ax[0].set_ylabel(r"$\log{(Age)}$")
>
> ax[1].scatter(x, z)
> ax[1].plot(x, theta_0 + theta_1 * x, "tab:red")
> ax[1].set_xlabel("Length")
> ax[1].set_ylabel(r"$\log{(Age)}$")
>
> plt.subplots_adjust(wspace=0.3)

````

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

Our SLR fit looks a lot better! We now have a new target variable: the SLR model is now trying to predict the _log_ of `"Age"`, rather than the untransformed `"Age"`. In other words, we are applying the transformation $z_i = \log{(y_i)}$. Notice that the resulting model is still **linear in the parameters** $\theta = [\theta_0, \theta_1]$. The SLR model becomes:

$$\hat{\log{y}} = \theta_0 + \theta_1 x$$
$$\hat{z} = \theta_0 + \theta_1 x$$

It turns out that this linearized relationship can help us understand the underlying relationship between $x$ and $y$. If we rearrange the relationship above, we find:

$$\log{(y)} = \theta_0 + \theta_1 x$$
$$y = e^{\theta_0 + \theta_1 x}$$
$$y = (e^{\theta_0})e^{\theta_1 x}$$
$$y_i = C e^{k x}$$

For some constants $C$ and $k$.

$y$ is an *exponential* function of $x$. Applying an exponential fit to the untransformed variables corroborates this finding.

`> **dropdown — Click to see the code**
> ```python
> #| fig-alt: The untransformed variables length and age are plotted against each other along with the prediction curve. The curve follows the points.
> plt.figure(dpi=120, figsize=(4, 3))
>
> plt.scatter(x, y)
> plt.plot(x, np.exp(theta_0) * np.exp(theta_1 * x), "tab:red")
> plt.xlabel("Length")
> plt.ylabel("Age");
````

```python
plt.figure(dpi=120, figsize=(4, 3))

plt.scatter(x, y)
plt.plot(x, np.exp(theta_0) * np.exp(theta_1 * x), "tab:red")
plt.xlabel("Length")
plt.ylabel("Age");
```

您可能会想：为什么我们选择应用对数变换呢？为什么不选择其他某个函数来使数据线性化呢？

实际上，很多能改变 `\"Age\"` 与 `\"Length\"` 相对尺度的数学运算在这里都可行。例如，除了取 log(`\"Age\"`) 来「压缩」年龄值之间的差异，我们也可以取 (`\"Length\"`)$^2$ 来「放大」长度值之间的差异。

## Multiple Linear Regression

多元线性回归是简单线性回归的扩展，它在模型中添加了其他特征。多元线性回归模型的形式为：

$$\hat{y} = \theta_0\:+\:\theta_1x_{1}\:+\:\theta_2 x_{2}\:+\:...\:+\:\theta_p x_{p}$$

我们对 $y$、$\hat{y}$ 的预测值是单个**观察值**（特征）$x_i$和参数$\theta_i$的线性组合。

我们将在下一次讲座中深入探讨多元线性回归。

## Bonus: Calculating Constant Model MSE Using an Algebraic Trick

此前，我们使用微积分计算了常数模型的均方误差。结果表明，有一种更优雅的方法可以代数上执行相同的极小化，而完全不使用微积分。

在这一计算中，我们利用了**偏离均值的偏差和为0**或$\sum_{i=1}^{n} (y_i - \bar{y}) = 0$的事实。

让我们快速 walkthrough 这一证明：

\begin{align}
\sum_{i=1}^{n} (y_i - \bar{y}) &= \sum_{i=1}^{n} y_i - \sum_{i=1}^{n} \bar{y} \\
 &= \sum_{i=1}^{n} y_i - n\bar{y} \\
 &= \sum_{i=1}^{n} y_i - n\frac{1}{n}\sum_{i=1}^{n}y_i \\
 &= \sum_{i=1}^{n} y_i - \sum_{i=1}^{n}y_i \\
 & = 0
\end{align}

在我们的计算中，我们还将使用方差作为样本的定义。作为复习：

$$\sigma_y^2 = \frac{1}{n}\sum_{i=1}^{n} (y_i - \bar{y})^2$$

进入我们的均方误差最小化计算：

\begin{align}
R(\theta) &= {\frac{1}{n}}\sum^{n}_{i=1} (y_i - \theta)^2
\\ &= \frac{1}{n}\sum^{n}_{i=1} [(y_i - \bar{y}) + (\bar{y} - \theta)]^2\quad \quad \text{using trick that a-b can be written as (a-c) + (c-b) } \\
&\quad \quad \quad \quad \quad \quad \quad \quad \quad \quad \quad \quad \quad \quad \space \space \text{where a, b, and c are any numbers}
\\ &= \frac{1}{n}\sum^{n}_{i=1} [(y_i - \bar{y})^2 + 2(y_i - \bar{y})(\bar{y} - \theta) + (\bar{y} - \theta)^2]
\\ &= \frac{1}{n}[\sum^{n}_{i=1}(y_i - \bar{y})^2 + 2(\bar{y} - \theta)\sum^{n}_{i=1}(y_i - \bar{y}) + n(\bar{y} - \theta)^2] \quad \quad  \text{distribute sum to individual terms}
\\ &= \frac{1}{n}\sum^{n}_{i=1}(y_i - \bar{y})^2 + \frac{2}{n}(\bar{y} - \theta)\cdot0 + (\bar{y} - \theta)^2 \quad \quad  \text{sum of deviations from mean is 0}
\\ &= \sigma_y^2 + (\bar{y} - \theta)^2
\end{align}

由于方差不能为负，我们知道我们的第一项$\sigma_y^2$至少为0。此外，请注意，**第一项根本不涉及$\theta$**，这意味着改变我们的模型不会改变这个值。为了确定$\hat{\theta}$，我们实际上可以忽略这个项。

查看第二项$(\bar{y} - \theta)^2$，因为它被平方，我们知道它至少为0。由于这个项确实涉及$\theta$，选择能最小化此项的$\theta$值将使我们能够最小化平均损失。当第二项等于0时，即$\theta = \bar{y}$，或者更准确地说，$\hat{\theta} = \bar{y} = mean(y)$。

> **注意**
>
> 在上面的推导中，我们将期望损失$R(\theta)$分解为两个关键成分：数据的方差$\sigma_y^2$和偏差的平方$(\bar{y} - \theta)^2$。这种分解对于理解统计模型中估计量的行为非常有洞察力。

- **方差$\sigma_y^2$**：该项表示数据点围绕其均值$\bar{y}$的分布，是数据固有可变性的度量。重要的是，它不依赖于$\theta$的选择，这意味着它是数据的固定属性。方差是数据离散度的指标，对于理解数据集的结构至关重要，但无论我们如何调整模型参数$\theta$，它保持不变。

- **偏差平方$(\bar{y} - \theta)^2$**：该项捕捉估计量的偏差，定义为数据点均值$\bar{y}$与参数$\theta$差值的平方。偏差量化了估计$\theta$时引入的系统误差。最小化此项对于提高估计量的准确性至关重要。当$\theta = \bar{y}$时，偏差为0，表明该估计量对于其估计的参数无偏差。这突显了统计估计中的一个关键原则：选择$\theta$为样本均值$\bar{y}$可最小化平均损失，使估计量对于总体均值无偏差。（无偏差，但不一定是*高效*：对于重尾分布，样本中位数在方差方面可能更低。）
