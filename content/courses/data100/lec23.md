> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **注意 — 学习成果**
> * 应用决策规则进行分类
> * 学习逻辑回归何时表现良好，何时不佳
> * 介绍用于模型性能的新度量标准

今天，我们将继续学习逻辑回归模型，讨论有助于指导特定预测分类的决策边界，并学习线性可分性。从交叉熵损失开始，我们将研究其几个缺点，并学习潜在的补救措施。我们还将提供 `sklearn` 逻辑回归模型的实现。最后，我们将回到决策规则并讨论允许我们在不同场景中确定模型性能的度量标准。

这将介绍阈值化——一种用于从模型预测概率或 $P(Y=1|x)$ 对数据进行分类的技术。在这样做时，我们将重点关注这些阈值化决策如何影响模型的行为，并学习各种对二分类有用的评估度量标准，并将其应用于对逻辑回归的研究。

## 交叉熵损失

为了量化逻辑回归模型的误差，我们需要定义一个新的损失函数。

### 为什么不用 MSE？

您可能会想：为什么不使用我们熟悉的均方误差呢？事实证明，均方误差不太适合逻辑回归。为了说明原因，让我们考虑一个简单的、人工生成的 `toy` 数据集，只有一个特征（与更复杂的 `games` 数据相比，这更容易处理）。

<details>
<summary>点击查看代码</summary>

```python
import warnings
warnings.filterwarnings("ignore")

import polars as pl
import numpy as np
import matplotlib.pyplot as plt
np.seterr(divide='ignore')

toy_df = pl.DataFrame({
        "x": [-4.0, -2.0, -0.5, 1.0, 3.0, 5.0],
        "y": [0, 0, 1, 0, 1, 1]})
toy_df.head()
```

</details>

```python
import warnings
warnings.filterwarnings("ignore")

import polars as pl
import numpy as np
import matplotlib.pyplot as plt
np.seterr(divide='ignore')
toy_df = pl.DataFrame({
        "x": [-4.0, -2.0, -0.5, 1.0, 3.0, 5.0],
        "y": [0, 0, 1, 0, 1, 1]})
toy_df.head()
```

```
     x  y
0 -4.0  0
1 -2.0  0
2 -0.5  1
3  1.0  0
4  3.0  1
```

我们先构建一个只含单个特征且不含截距项的基础逻辑回归模型。我们的预测概率形式如下：

$$p=\hat{P}_\theta(Y=1|x)= \sigma({x^{T}\theta}) = \frac{1}{1+e^{-\theta_1 x}}$$

在下面的代码单元中，我们绘制了模型在该数据上的 MSE 曲线。

<details>
<summary>点击查看代码</summary>

```python
def sigmoid(z):
    return 1/(1+np.e**(-z))
    
def mse_on_toy_data(theta):
    p_hat = sigmoid(toy_df['x'] * theta)
    return np.mean((toy_df['y'] - p_hat)**2)

thetas = np.linspace(-15, 5, 100)
plt.plot(thetas, [mse_on_toy_data(theta) for theta in thetas])
plt.title("MSE on toy classification data")
plt.xlabel(r'$\theta_1$')
plt.ylabel('MSE');
```

</details>

```python
def sigmoid(z):
    return 1/(1+np.e**(-z))
    
def mse_on_toy_data(theta):
    p_hat = sigmoid(toy_df['x'] * theta)
    return np.mean((toy_df['y'] - p_hat)**2)

thetas = np.linspace(-15, 5, 100)
plt.plot(thetas, [mse_on_toy_data(theta) for theta in thetas])
plt.title("MSE on toy classification data")
plt.xlabel(r'$\theta_1$')
plt.ylabel('MSE');
```

我们绘制线性回归模型的均方误差时，看上去完全不像抛物线！特别是，我们可以识别出使用均方误差进行逻辑回归的两个缺陷：

1. 均方误差损失曲面是非凸的。损失曲面上方有一个全局最小值和一个（几乎不明显的）局部最小值。这意味着存在梯度下降收敛到损失曲面的局部最小值，而错过真实最优参数 $\theta_1$ 的风险。

![MSE on toy classification data showing two possible minima](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/global_local_min.png)

2. 平方损失在分类任务中是*有界的*。MSE 永远不会变得很大，因为真实响应和预测概率都以 1 为上界。回忆一下，每个真实的 $y$ 取值非 0 即 1。这意味着即使我们的模型做出了最糟糕的预测（例如对 $y=1$ 的样本预测 $p=0$），单个观测样本的平方损失也不会超过 1：$(y-p)^2=(1-0)^2=1$。MSE 并不会对错误预测施加足够严厉的惩罚。

![Graph of squared loss for one individual showing a downward sloping curve](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/squared_loss.png)

### 引入交叉熵损失的动机

毋庸置疑，当处理逻辑回归时，我们不希望使用均方误差。相反，我们将考虑在损失函数中希望看到的行为。

设 $y$ 为二元标签（它可以是 0 或 1），设 $p$ 为模型预测标签 $y$ 为 1 的概率。

* 当真实 $y$ 为 1 时，模型预测 *较大* $p$ 时，我们应承担 *低损失*
* 当真实 $y$ 为 0 时，模型预测 *较大* $p$ 时，我们应承担 *高损失*

换句话说，我们的损失函数的行为应根据真实类别 $y$ 的值而不同。

交叉熵损失体现了这种变化的行为。我们将在整个逻辑回归工作中使用它。下面，我们为 *单个* 数据点（暂不平均）写出交叉熵损失。再次设 $y$ 为二元标签 {0, 1}，设 $p$ 为标签为 1 的概率。

$$
\text{Cross-Entropy Loss} = \begin{cases}
  -\log{(p)}  & \text{if } y=1 \\
  -\log{(1-p)} & \text{if } y=0
\end{cases}
$$

这个（看似复杂的）损失函数为什么“有效”？我们来分解它。

| 当 $y=1$ 时 | 当 $y=0$ 时 | 
| -- | -- | 
| ![Y=1 时的交叉熵损失](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/y=1.png) | ![Y=0 时的交叉熵损失](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/y=0.png) |
| 当 $p \rightarrow 0$ 时，损失趋近于 $\infty$ | 当 $p \rightarrow 0$ 时，损失趋近于 0 | 
| 当 $p \rightarrow 1$ 时，损失趋近于 0 | 当 $p \rightarrow 1$ 时，损失趋近于 $\infty$ |

一切正常——我们看到了逻辑回归模型所期望的行为。

我们上面概述的分段函数难以优化：在选择最优模型参数的每一步，我们不想不断地“检查”我们应该使用哪种损失函数形式。我们可以以更方便的方式重新表达交叉熵损失：

$$\text{Cross-Entropy Loss} = -\left(y\log{(p)}+(1-y)\log{(1-p)}\right)$$

通过将 $y$ 设置为 0 或 1，我们看到这种新的交叉熵损失形式与原始公式具有相同的行为。另一种思考方式是，在这两种情况（y 等于 0 或 1）中，只有其中一种交叉熵损失项被激活，这为我们结合两个独立损失函数提供了一种便捷方式。

| 当 $y=1$ 时 | | 当 $y=0$ 时 |
| :--- | :---: | :--- |
| $\begin{aligned} \text{CE} &= -\left((1)\log{(p)}+(1-1)\log{(1-p)}\right) \\ &= -\log{(p)} \end{aligned}$ | | $\begin{aligned} \text{CE} &= -\left((0)\log{(p)}+(1-0)\log{(1-p)}\right) \\ &= -\log{(1-p)} \end{aligned}$ |

逻辑回归模型的经验风险是数据集内所有数据点的平均交叉熵损失。当拟合模型时，我们希望确定导致最低可能平均交叉熵损失的模型参数 $\theta$。对于逻辑回归，样本量为 n 的样本的经验风险为：

$$
\begin{aligned}
R(\theta) &= - \frac{1}{n} \sum_{i=1}^n \left(y_i\log{(p_i)}+(1-y_i)\log{(1-p_i)}\right) \\
&= - \frac{1}{n} \sum_{i=1}^n \left(y_i\log(\sigma(\mathbb{X}_i^{\top}\theta))+(1-y_i)\log{(1-\sigma(\mathbb{X}_i^{\top}\theta))}\right)
\end{aligned}
$$

因此，优化问题是找到最小化 $R(\theta)$ 的估计量 $\hat{\theta}$：

$$
\hat{\theta} = \underset{\theta}{\arg\min} - \frac{1}{n} \sum_{i=1}^n \left(y_i\log{(\sigma(\mathbb{X}_i^{\top}\theta))}+(1-y_i)\log{(1-\sigma(\mathbb{X}_i^{\top}\theta))}\right) 
$$

对于我们的 `toy` 数据集绘制交叉熵损失曲面给了我们一个更鼓舞人心的结果——我们的损失函数现在是凸的。这意味着我们可以利用梯度下降来优化它。计算逻辑模型的梯度相当具有挑战性，因此我们会让 `sklearn` 来为我们处理这一问题。你在 Data 100 中不需要计算逻辑模型的梯度。

<details>
<summary>点击查看代码</summary>

```python
def cross_entropy(y, p_hat):
    return - y * np.log(p_hat) - (1 - y) * np.log(1 - p_hat)

def mean_cross_entropy_on_toy_data(theta):
    p_hat = sigmoid(toy_df['x'] * theta)
    return np.mean(cross_entropy(toy_df['y'], p_hat))

plt.plot(thetas, [mean_cross_entropy_on_toy_data(theta) for theta in thetas], color = 'green')
plt.ylabel(r'Mean Cross-Entropy Loss($\theta$)')
plt.xlabel(r'$\theta$');
```

</details>

```python
def cross_entropy(y, p_hat):
    return - y * np.log(p_hat) - (1 - y) * np.log(1 - p_hat)

def mean_cross_entropy_on_toy_data(theta):
    p_hat = sigmoid(toy_df['x'] * theta)
    return np.mean(cross_entropy(toy_df['y'], p_hat))

plt.plot(thetas, [mean_cross_entropy_on_toy_data(theta) for theta in thetas], color = 'green')
plt.ylabel(r'Mean Cross-Entropy Loss($\theta$)')
plt.xlabel(r'$\theta$');
```

## 回顾：决策边界

让我们先回顾一下上一讲结尾介绍的决策边界。在逻辑回归中，我们对数据点属于第 1 类的*概率*进行建模。

![The input is numeric features, the model is a linear combination transformed by a sigmoid, then comes a decision rule followed by an output class.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/log_reg_summary.png)

在上一讲中，我们构建了逻辑回归模型来预测该概率，但并未真正对预测值 $y$ 属于第 0 类还是第 1 类做出*分类*判断。

$$ p = \hat{P}_\theta(Y=1 | x) = \frac{1}{1 + e^{-x^{\top}\theta}}$$

**决策规则**告诉我们如何解读模型输出，从而决定如何对数据点进行分类。我们通常通过指定一个**阈值** $T$ 来制定决策规则：如果预测概率大于或等于 $T$，则预测为第 1 类；否则，预测为第 0 类。

$$
\hat y = \text{classify}(x) = \begin{cases}
        \text{Class 1}, & p \ge T\\
        \text{Class 0}, & p < T
    \end{cases}
$$

阈值通常设为 $T = 0.5$，但*并不总是如此*。我们将在本讲后面讨论为什么有时需要使用其他阈值 $T \neq 0.5$。

利用决策规则，我们可以将**决策边界**定义为根据特征将数据划分为不同类别的“分界线”。对于逻辑回归，由于我们是在 $p$ 维空间中工作，决策边界是一个**超平面**——即 $p$ 维空间中特征的线性组合——并且我们可以从最终的逻辑回归模型中恢复出它。例如，如果我们有一个包含 2 个特征（2D）的模型，包含截距项在内我们有 $\theta = [\theta_0, \theta_1, \theta_2]$，此时可以像这样解出决策边界：

$$
\begin{aligned}
T &= \frac{1}{1 + e^{-(\theta_0 + \theta_1 * \text{feature1} +  \theta_2 * \text{feature2})}} \\
1 + e^{-(\theta_0 + \theta_1 \cdot \text{feature1} +  \theta_2  \cdot  \text{feature2})} &= \frac{1}{T} \\
e^{-(\theta_0 + \theta_1  \cdot  \text{feature1} +  \theta_2  \cdot  \text{feature2})} &= \frac{1}{T} - 1 \\
\theta_0 + \theta_1  \cdot  \text{feature1} +  \theta_2  \cdot  \text{feature2} &= -\log(\frac{1}{T} - 1)
\end{aligned} 
$$

对于有 2 个特征的模型，决策边界就是特征平面上的一条直线。让我们再次借用上一讲的篮球比赛示例来证明这一点，其中两个特征分别是 `GOAL_DIFF` 和 `AST`。把前面的方程改写为这两个特征的形式，我们得到：

$$\theta_0 + \theta_1  \cdot  \text{GOAL\_DIFF} +  \theta_2  \cdot  \text{AST} = -\log(\frac{1}{T} - 1)$$

现在假设阈值为 T = 0.5，那么 $\log(\frac{1}{0.5} - 1) = \log(1) = 0$，将其代入并移项整理，我们得到：

$$
\begin{aligned}
0 &= \theta_0 + \theta_1  \cdot  \text{GOAL\_DIFF} +  \theta_2  \cdot  \text{AST} \\
\text{AST} &= \frac{\theta_0 + \theta_1  \cdot  \text{GOAL\_DIFF}}{-\theta_2}
\end{aligned}
$$

这就是形式为 $y=mx+b$、将 `AST` 与 `GOAL_DIFF` 联系起来的直线方程，从而我们刚刚证明了决策边界是一个能够将点划分为两类的**超平面**！为了方便可视化，我们在下面附上了 1 维和 2 维决策边界的示例。注意逻辑回归模型预测出的决策边界是如何完美分开这两类点的。这里的颜色表示*预测*类别，而非真实类别。

![With one feature, the decision boundary is a single 1-dimensional point. With two features, the decision boundary is a 2-dimensional line.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/decision_boundary.png)

然而，在现实生活中往往并非如此，我们经常会看到不同类别的点在决策边界两侧出现重叠。2D 数据的*真实*类别如下所示：

![A scatterplot where datapoints' true classification is shown by two different colors. The decision boundary is drawn and datapoints of both colors are shown on both sides of the boundary](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/decision_boundary_true.png)

可以看到，我们的逻辑回归预测出的决策边界并不能完美分开这两类。在决策边界附近存在一个“混杂”区域，分类器在那里会预测出错误的类别。数据需要满足什么条件，分类器才能做出完全准确的预测呢？

## 线性可分性与正则化

如果**在输入特征 $x$ 构成的空间中**存在一个超平面，能够将两个类别 $y$ 完全分开，那么这个分类数据集就被称为**线性可分（linearly separable）**的。

1 维情况下的线性可分性可以通过单个特征的须图（rugplot）来观察，此时只需要一个点就能完美分开两个类别（请记住，在 1 维空间中，决策边界就是一个点）。例如，注意左下方的图沿竖线 $x=0$ 是线性可分的。然而，在右下方的图中，没有任何这样的直线能完美分开两个类别。

![''](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/linear_separability_1D.png)

同样的定义也适用于更高维度。如果存在两个特征，则分离超平面必须存在于二维空间中（即任意形如 $y=mx+b$ 的直线）。我们可以用散点图来将其可视化。

![Linear separability is possible for the plot on the left because you can draw a line that completely separates the blue datapoints from the orange datapoints. However, on the right no such line can be drawn to separate the orange datapoint from the green datapoints.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/linear_separability_2D.png)

这听起来很棒！当数据集线性可分时，**逻辑回归分类器能够完美地将数据点分配到各个类别中**。那么它能实现 **0 交叉熵损失**吗？

$$-(y \log(p) + (1 - y) \log(1 - p))$$

当 $y = 1$ 时 $p = 1$，且当 $y = 0$ 时 $p = 0$，交叉熵损失才为 0。考虑一个只有一个特征且没有截距的简单模型。

$$P_{\theta}(Y = 1|x) = \sigma(\theta x) = \frac{1}{1 + e^{-\theta x}}$$

如果我们在数据点 $x = 1, y = 1$ 上训练，什么样的 $\theta$ 才能达到 0 损失呢？我们需要 $p = 1$，而这只有在 $\theta \rightarrow \infty$ 时才会发生。

然而，意想不到的复杂情况可能会随之出现。当数据线性可分时，**最优模型参数会发散到 $\pm \infty$**。*Sigmoid 函数永远无法输出精确的 0 或 1*，因此不存在有限的最优 $\theta$。在使用梯度下降拟合模型时，这会带来问题。下面我们考虑一个包含两个数据点的简单线性可分“玩具”数据集。

![A scatterplot where a single blue datapoint is shown in the lower left corner and a single orange datapoint is shown in the upper right corner.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/toy_linear_separable_dataset.png)

让我们同时把平均交叉熵损失以及梯度的方向可视化出来（这个损失曲面的具体计算方式超出了本课程范围）。

![Mean cross entropy plot. The direction of the gradient is down and to the right.'](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/mean_cross_entropy_loss_plot.png)

肉眼几乎看不出来，但右侧的平坦区域其实是略微向右下方倾斜的。由于梯度下降会沿着倾斜的损失曲面一直向下走，它永远不会收敛。随着 $\theta$ 不断增大，损失会一直逼近 0。

发散的权重会导致模型变得**过度自信（overconfident）**。假设我们新增一个点 $(x, y) = (-0.5, 1)$。按照上述行为，我们的模型会错误地预测 $p=0$，进而预测 $\hat y = 0$。

![A third datapoint has been added to the toy dataset that is incorrectly classified.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/toy_linear_separable_dataset_2.png)

这个被误分类的点所产生的损失是无穷大。

$$-(y\text{ log}(p) + (1-y)\text{ log}(1-p))=1 * \text{log}(0)$$

因此，在**线性可分**的数据上会出现权重发散（$|\theta| \rightarrow \infty$）的现象。这里展示的“过度自信”是一种尤为危险的过拟合形式。

### 正则化逻辑回归

为了避免过大的权重和无穷大的损失（尤其是在线性可分的数据上），我们使用**正则化（regularization）**。其原则与线性回归相同——请务必先对特征进行标准化。

例如，$L2$（岭）逻辑回归的形式如下：

$$\underset{\theta}{\arg\min} -\frac{1}{n} \sum_{i=1}^{n} (y_i \text{log}(\sigma(X_i^T\theta)) + (1-y_i)\text{log}(1-\sigma(X_i^T\theta))) + \lambda \sum_{j=1}^{d} \theta_j^2$$

现在，让我们比较无正则化与有正则化的逻辑回归损失函数。

![Mean cross entropy plot. The direction of the gradient is down and to the right, and there is an infinite argmin](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/unreg_loss_infinite_argmin.png)

![Mean loss + L2 regularization (lambda = 0.1) which shows a finite argmin](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/reg_loss_finite_argmin.png)

正如我们所见，$L2$ 正则化能帮助我们防止权重发散，并抑制“过度自信”。

`sklearn` 中的逻辑回归默认使用 $L2$ 正则化且 `C=1.0`；其中 `C` 是 $\lambda$ 的倒数：

$$C = \frac{1}{\lambda}$$ 

将 `C` 设为较大的值（例如 `C=300.0`）会使正则化强度变得极小。

    # sklearn defaults
    model = LogisticRegression(penalty = 'l2', C = 1.0, ...)
    model.fit()

请注意，在 Data 100 中，我们只使用 `sklearn` 来拟合逻辑回归模型。最优 theta 向量没有闭式解（closed-form solution），而且其梯度也比较繁琐（细节请参阅下方的补充部分）。

在此基础上，`.predict` 函数会返回该点的预测类别 $\hat y$。在阈值为 0.5 的简单二分类情形中，

$$
\hat y = \begin{cases}
        1, & P(Y=1|x) \ge 0.5\\
        0, & \text{otherwise }
    \end{cases}
$$

## 性能评估指标

你可能会想：既然我们已经引入了交叉熵损失，为什么还需要其他方式来评估模型表现呢？在线性回归中，我们做的是数值预测，并使用损失函数来衡量这些预测有多“好”。而在逻辑回归中，我们的最终目标是对数据进行***分类***——我们更关心的是根据决策规则，每个数据点是否被分到了正确的类别。因此，我们关注的是在给定**阈值**选择下分类决策的质量，而不是预测概率本身。

最基础的评估指标是**准确率（accuracy）**，即被正确分类的样本所占的比例。

$$\text{accuracy} = \frac{\# \text{ of points classified correctly}}{\# \text{ of total points}}$$

转化为代码如下：

def accuracy(X, Y):
        return np.mean(model.predict(X) == Y)

model.score(X, y) # built-in accuracy function

你可以在[这里](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html#sklearn.linear_model.LogisticRegression.score)查看 `sklearn` 文档。

不过，准确率并不总是衡量分类效果的好指标。为了理解原因，我们来看一个包含 100 封邮件的分类问题：其中只有 5 封是真正的垃圾邮件（spam），其余 95 封都是正常邮件（ham）。我们将考察两个把准确率作为指标会显得很糟糕的模型。

- **模型 1**：第一个模型把每封邮件都分类为非垃圾邮件。该模型的准确率很高（$\frac{95}{100} = 0.95$），但它没有检测出任何一封垃圾邮件。尽管准确率很高，这依然是一个很差的模型。
- **模型 2**：第二个模型把每封邮件都分类为垃圾邮件。它的准确率很低（$\frac{5}{100} = 0.05$），但它正确标出了每一封垃圾邮件。遗憾的是，它也把每一封正常邮件都误判了。

正如这个例子所说明的，准确率并不总是分类任务的好指标，尤其是在你的数据可能存在**类别不平衡（class imbalance）**（例如，1 的数量远少于 0 的数量）时。

### 分类结果的四种类型

我们的模型可能会做出 4 种不同的分类结果：

1. **真阳性（True positive）**：将正类点正确分类为正类（$y=1$ 且 $\hat{y}=1$）
2. **真阴性（True negative）**：将负类点正确分类为负类（$y=0$ 且 $\hat{y}=0$）
3. **假阳性（False positive）**：将负类点错误分类为正类（$y=0$ 且 $\hat{y}=1$）
4. **假阴性（False negative）**：将正类点错误分类为负类（$y=1$ 且 $\hat{y}=0$）

这些分类结果可以简明地汇总在一张**混淆矩阵（confusion matrix）**中。

![Confusion matrix definition is shown. When the predicted y is 0 and the actual y is 0, that is a true negative. When the predicted y is 0 and the actual y is 1, that is a false negative. When the predicted y is 1 and the actual y is 0, that is a false positive. When the predicted y is 1 and the actual y is 1, that is a true positive.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/confusion_matrix.png)

记住这些术语的一个简单方法如下：

1. 看词组的后半部分：*阳性（Positive）*表示预测值为 1，*阴性（Negative）*表示预测值为 0。
2. 看词组的前半部分：*真（True）*表示预测正确，*假（False）*表示预测错误。

现在我们可以将准确率的计算写作

$$\text{accuracy} = \frac{TP + TN}{n}$$

在 `sklearn` 中，我们使用以下语法来计算（并绘制）混淆矩阵：

from sklearn.metrics import confusion_matrix
    cm = confusion_matrix(Y_true, Y_pred)

![Confusion matrix produced by sklearn](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/confusion_matrix_sklearn.png)

需要注意的是，我们的 0/1 预测结果取决于对概率阈值的选择，因此混淆矩阵也会随着阈值的改变而变化。

### 准确率、精确率与召回率

我们讨论混淆矩阵的目的，是为了引出针对类别不平衡分类问题的更好性能指标——即精确率（precision）和召回率（recall）。

**精确率（Precision）**定义为

$$\text{precision} = \frac{\text{TP}}{\text{TP + FP}}$$

精确率回答了这样一个问题：“在所有被预测为 $1$ 的观测样本中，实际上确实为 $1$ 的比例是多少？”它衡量了分类器*在预测为正例时*有多**精确**，并对假阳性施加惩罚。

**召回率（Recall）**（又称**灵敏度（sensitivity）**、**真正例率（True Positive Rate）**）定义为

$$\text{recall} = \frac{\text{TP}}{\text{TP + FN}}$$

召回率旨在回答：“在所有实际为 $1$ 的观测样本中，被预测为 $1$ 的比例是多少？”它衡量了分类器对*实际正例*的**敏感**程度，并对假阴性施加惩罚。

下面这张图表很有帮助，总结了我们上面的讨论。

![A visual representation of the datapoints represented in a confusion matrix is shown as well as a visual representation of how to calculate precision and recall.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/precision_recall_graphic.png)

### 计算示例

在本节中，我们将为前面的垃圾邮件分类示例计算准确率、精确率和召回率这三个性能指标。回顾一下，我们共有 100 封邮件，其中 5 封是真正的垃圾邮件，95 封是正常邮件。我们设计了两个模型：

- 模型 1：预测每封邮件都是*非垃圾邮件*
- 模型 2：预测每封邮件都是*垃圾邮件*

#### 模型 1

首先，让我们构建混淆矩阵。

| | 预测值：0 | 预测值：1 |
| :--- | :--- | :--- |
| **真实值：0** | 真阴性：95 | 假阳性：0 |
| **真实值：1** | 假阴性：5 | 真阳性：0 |

$$\text{accuracy} = \frac{95}{100} = 0.95$$

$$\text{precision} = \frac{0}{0 + 0} = \text{undefined}$$

$$\text{recall} = \frac{0}{0 + 5} = 0$$

注意，由于我们从未预测过第 $1$ 类，精确率是未定义的（分母为 0）。出于同样原因，召回率为 0——因为分子为 0（我们没有任何阳性预测）。

#### 模型 2

模型 2 的混淆矩阵为：

| | 预测值：0 | 预测值：1 |
| :--- | :--- | :--- |
| **真实值：0** | 真阴性：0 | 假阳性：95 |
| **真实值：1** | 假阴性：0 | 真阳性：5 |

$$\text{accuracy} = \frac{5}{100} = 0.05$$

$$\text{precision} = \frac{5}{5 + 95} = 0.05$$

$$\text{recall} = \frac{5}{5 + 0} = 1$$

我们的精确率很低，因为存在大量假阳性；而召回率则是完美的——我们正确找出了所有垃圾邮件（因为我们从未预测过第 $0$ 类）。

### 精确率 vs. 召回率

精确率（$\frac{\text{TP}}{\text{TP} + \textbf{ FP}}$）惩罚假阳性，而召回率（$\frac{\text{TP}}{\text{TP} + \textbf{ FN}}$）惩罚假阴性。事实上，精确率和召回率通常是*此消彼长（inversely related）*的。这一点在我们的第二个模型中体现得很明显——我们观察到了高召回率与低精确率。通常，这两者之间存在权衡（大多数模型要么尽量减少 FP，要么尽量减少 FN；极少数情况下才能同时减少两者）。

具体优先考虑哪个（或哪些）性能指标取决于应用场景。在许多医疗场景中，漏掉阳性病例的代价可能要高得多。例如，在乳腺癌检测的例子中，把恶性肿瘤误判为良性（假阴性）的代价，要远高于把良性肿瘤误判为恶性（假阳性）。对于后者，病理学家还可以进一步做检查来确认是否为恶性肿瘤。因此，我们应当尽量减少假阴性的数量，这等价于最大化召回率。

### 另外三个指标

**真正例率（True Positive Rate, TPR）**定义为

$$\text{true positive rate} = \frac{\text{TP}}{\text{TP + FN}}$$

你会发现这与*召回率*是等价的。在我们的垃圾邮件分类器情境中，它回答的问题是：“我正确标记出的垃圾邮件占全部垃圾邮件的多大比例？”。我们希望这个值接近于 $1$。

**真负例率（True Negative Rate, TNR）**定义为

$$\text{true negative rate} = \frac{\text{TN}}{\text{TN + FP}}$$

TNR 的另一个名称是*特异度（specificity）*。它回答的问题是：“我正确标记出的正常邮件占全部正常邮件的多大比例？”。我们希望这个值接近于 $1$。

**假正例率（False Positive Rate, FPR）**定义为

$$\text{false positive rate} = \frac{\text{FP}}{\text{FP + TN}}$$

FPR 等于 *1 - TNR*。它回答的问题是：“我把多少比例的正常邮件误判成了垃圾邮件？”。我们希望这个值接近于 $0$。

随着阈值 $T$ 的增大，TPR 和 FPR 都会减小。我们在下面针对一个 `toy` 数据集上的某个模型绘制了这种关系。

![FPR decreases much faster than TPR.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/tpr_fpr.png)

## 调整分类阈值

减少 FP 与 FN 数量（等价于提高精确率或召回率）的一种方法，就是调整分类阈值 $T$。

$$
\hat y = \begin{cases}
        \text{Class 1}, & p \ge T\\
        \text{Class 0}, & p < T
    \end{cases}
$$

`sklearn` 中的默认阈值是 $T = 0.5$。随着阈值 $T$ 增大，我们实际上是“提高了标准”，要求分类器必须更有把握才预测为 1（即“正类”）。

![Three plots showing how classification changes from T=0.25, T=0.5, and T=0.75](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/varying_threshold.png)

正如你可能已经注意到的，阈值 $T$ 的选择会影响分类器的性能。

- 高 $T$：大多数预测结果为 $0$。
    - 大量假阴性
    - 较少假阳性
- 低 $T$：大多数预测结果为 $1$。
    - 大量假阳性
    - 较少假阴性

事实上，我们可以根据期望的假阳性和假阴性数量（或比例）来选择阈值 $T$。为此，我们可以借助几种不同的工具。在 Data 100 中，我们将重点介绍其中最重要的三种。

1. 精确率-召回率曲线（Precision-Recall Curve, PR Curve）
2. F1 分数（F1 Score）
2. “受试者工作特征”曲线（Receiver Operating Characteristic Curve, ROC Curve）

### 精确率-召回率曲线

**精确率-召回率曲线（Precision-Recall Curve，简称 PR 曲线）**是一条展示不同阈值下精确率与召回率之间关系的曲线。在这条曲线中，我们会测试许多不同的可能阈值，并针对每个阈值计算分类器的精确率和召回率。

首先，让我们考虑精确率和召回率如何随阈值 $T$ 变化。根据前文我们对此已经非常清楚——精确率通常会上升，而召回率会下降。

![Graph showing how precision and recall change as the threshold varies](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/precision-recall-thresh.png)

下方展示的是同一份 `toy` 数据集的 PR 曲线。注意，随着我们向左移动，阈值不断增大。

![The precision recall curve](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/pr_curve_thresholds.png)

同样地，完美分类器的曲线将类似于橙色曲线，只是这次朝向相反的方向。

![The actual precision recall curve is shown along with a perfect predictor where prevcsion and recall are both 1.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/pr_curve_perfect.png)

我们希望 PR 曲线尽可能靠近该图的“右上角”。我们可以使用**曲线下面积（AUC）**来衡量这种“接近程度”，其中完美分类器的 AUC = 1（而最差分类器的 AUC = 0.5）。

### F1 分数

另一种**<u>平衡</u>精确率与召回率**的方法是最大化 **$F_1$ 分数**：

$$ F_1\ \text{Score} = \frac{2}{\frac{1}{\text{Precision}} + \frac{1}{\text{Recall}}} = \frac{2 \times \text{Precision} \times \text{Recall}}{\text{Precision}+\text{Recall}}$$

$F_1$ 分数是**精确率和召回率的调和平均数**，常用于存在**严重类别不平衡**的情况。该指标针对**真正例（true-positive）情况**进行优化并**平衡精确率与召回率**，因此如果我们希望针对**真负例（true-negative）**进行优化，或者更偏重精确率或召回率中的某一项，选择其他指标可能会更好。

我们可以先计算不同阈值下的 $F_1$ 分数，并将结果绘制在下方：

![Plot showing the F1 score with the maximum marked.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/f1_score.png)

由此，我们希望选取能**最大化 $F_1$ 分数**的阈值，并将该 **$F_1$ 分数**作为描述分类器性能的指标。我们还可以将该点绘制在 PR 曲线上，以观察 $F_1$ 分数是如何确定精确率与召回率之间平衡点的。

![The max F1 score is marked on the precision recall curve](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/f1_score_plot.png)

### ROC 曲线

“受试者工作特征”曲线（**ROC 曲线**）是另一种绘制 FPR 与 TPR 之间权衡关系的方法。注意，曲线最左侧对应较大的阈值 $T$。在较低的阈值下，由于正类预测较多，FPR 和 TPR 都很高；而在较高的阈值下，由于正类预测较少，FPR 和 TPR 都很低。

![Plot showing the true positive rate is plotted against the false positive rate with different values of T plotted.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/roc_curve.png)

“完美”分类器具有 TPR = 1 且 FPR = 0，这在下图的左上角达到。更一般地，其 ROC 曲线类似于橙色曲线。

![A perfect predictor is shown overlaid on the plot from directly above.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/roc_curve_perfect.png)

我们希望模型尽可能接近这条橙色曲线。我们如何量化这种“接近程度”呢？

我们可以计算 ROC 曲线的**曲线下面积（AUC）**。注意，完美分类器的 AUC = 1。模型的 AUC 越接近 1，性能就越好。

另一方面，表现极差的模型其 AUC 会更接近 0.5。**随机预测**的预测器其 AUC 为 0.5。这表明分类器无法区分正类和负类，因此只能随机预测其中之一。该结论的证明超出课程范围，放在拓展（Bonus）部分。

![Area under the curve of a random predictor is 0.5 whereas area under the curve of a perfect predictor is 1. Typically AOC will be between the two numbers for the predictors we can create and use.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/roc_curve_worst_predictor.png)

真实世界中的分类器其 AUC 通常介于 0.5 和 1 之间。

### 小结

1. 当类别**相对平衡**或**两个类别的性能同等重要**时：
    * 选择能够**最大化准确率**的阈值（通常接近 0.5）
    * **准确率**或 **ROC 曲线下面积**是适合报告的指标。
2. 当类别**不平衡**且**正类的性能更为重要**时：
    * 选择能够**最大化 $F_1$ 分数**的阈值
    * **$F_1$ 分数或精确率-召回率曲线下面积**是适合报告的指标

注意，准确率和 $F_1$ 分数都**依赖于阈值**，而曲线下面积指标则不依赖于阈值。

总的来说，需要注意处理类别不平衡问题*可能颇具挑战性*，因为

- 许多**建模技术在高度不平衡的数据上表现不佳**。
- **结果可能具有误导性**（例如，总是猜测“非垃圾邮件”就能获得 95% 的准确率）

## [拓展] 最大似然估计

我们之前似乎是凭空提出了交叉熵损失。我们怎么知道对概率取负对数会如此有效呢？事实证明，交叉熵损失有着概率论上的依据。

以下部分超出课程考核范围，但无疑是一段很有意思的阅读内容！

### 建立直觉：抛硬币

为了对逻辑回归建立一些直觉，我们来看一个分类问题的入门示例：抛硬币。假设我们观察到若干次抛硬币的结果（1 = 正面，0 = 反面）。

```python
flips = [0, 0, 1, 1, 1, 1, 0, 0, 0, 0]
flips
```

```
[0, 0, 1, 1, 1, 1, 0, 0, 0, 0]
```

一个合理的模型是假设所有抛掷都是独立同分布（IID）的。换句话说，每次抛掷得到 1（即正面）的概率相同。让我们定义一个参数 $\theta$，表示下一次抛掷为正面的概率。我们将使用该参数来决定对下一次抛掷的预测 $\hat y$（预测为 0 或 1）。如果 $\theta \ge 0.5, \hat y = 1, \text{else } \hat y = 0$。

你可能会倾向于认为 $0.5$ 是 $\theta$ 的最佳选择。然而，请注意我们并没有对硬币本身做任何假设。这枚硬币可能是有偏的，因此我们应该仅根据数据做出判断。我们知道恰好有 $\frac{4}{10}$ 的抛掷是正面，所以我们可以猜测 $\hat \theta = 0.4$。在下一节中，我们将从数学上证明为什么这是最优的估计。

### 数据的似然

我们将抛硬币的结果称为随机变量 $Y$。这是一个具有两种结果的伯努利随机变量。$Y$ 具有如下分布：

$$
P(Y = y) = \begin{cases}
        p, \text{if }  y=1\\
        1 - p, \text{if }  y=0
    \end{cases}
$$

$p$ 对我们来说是未知的。但我们可以找到使我们观察到的数据最*可能*（likely）出现的 $p$。

观察到 4 次正面和 6 次反面的概率服从二项分布。

$$\binom{10}{4} (p)^4 (1-p)^6$$ 

我们将获得观测数据的**似然（likelihood）**定义为与上述概率*成正比*的量。要计算它，只需将每次抛硬币对应的概率相乘即可。

$$(p)^{4} (1-p)^6$$ 

称为**最大似然估计**的技术旨在寻找最大化上述似然的 $p$。你可以通过对似然求导来找到该最大值，但我们将提供一个更直观的图形化解答。

```python
thetas = np.linspace(0, 1)
plt.plot(thetas, (thetas**4)*(1-thetas)**6)
plt.xlabel(r"$\theta$")
plt.ylabel("Likelihood");
```

更一般地，某个 Bernoulli($p$) 随机变量 $Y$ 的似然为：

$$
P(Y = y) = \begin{cases}
        1, \text{with probability }  p\\
        0, \text{with probability }  1 - p
    \end{cases} 
$$

等价地，这可以写成如下紧凑的形式：

$$P(Y=y) = p^y(1-p)^{1-y}$$

- 当 $y = 1$ 时，上式为 $P(Y=y) = p$
- 当 $y = 0$ 时，上式为 $P(Y=y) = (1-p)$

在我们的例子中，一个伯努利随机变量类似于单个数据点（例如，一支篮球队在一场比赛中获胜或失利的一次观测）。总体而言，我们的 `games` 数据由许多独立同分布的 Bernoulli($p$) 随机变量组成。要计算连续独立事件的似然，只需将它们各自的似然相乘。

$$\prod_{i=1}^{n} p^{y_i} (1-p)^{1-y_i}$$

与抛硬币的例子一样，我们希望找到最大化该似然的参数 $p$。前面我们给出了一个直观的图形化解答，现在让我们通过对似然求导来求这个最大值。

乍一看，这个导数会非常复杂！我们必须先使用乘积法则，再使用链式法则。不过，我们可以利用一个观察来简化这个问题。

寻找最大化 $\prod_{i=1}^{n} p^{y_i} (1-p)^{1-y_i}$ 的 $p$，等价于寻找最大化 $\text{log}(\prod_{i=1}^{n} p^{y_i} (1-p)^{1-y_i})$ 的 $p$

这是因为 $\text{log}$ 是一个严格*单调递增*函数。它不会改变所作用函数的最大值或最小值位置。根据 $\text{log}$ 的性质，$\text{log}(a*b)$ = $\text{log}(a) + \text{log}(b)$。我们可以将此性质应用到上面的等式中，得到：

$$\underset{p}{\text{argmax}} \sum_{i=1}^{n} \text{log}(p^{y_i} (1-p)^{1-y_i})$$

$$= \underset{p}{\text{argmax}} \sum_{i=1}^{n} (\text{log}(p^{y_i}) + \text{log}((1-p)^{1-y_i}))$$

$$= \underset{p}{\text{argmax}} \sum_{i=1}^{n} (y_i\text{log}(p) + (1-y_i)\text{log}(1-p))$$

我们可以在前面乘上一个常数因子 $\frac{1}{n}$。它不会影响使似然最大化的 $p$。

$$=\underset{p}{\text{argmax}}  \frac{1}{n} \sum_{i=1}^{n} y_i\text{log}(p) + (1-y_i)\text{log}(1-p)$$

我们可以做的最后一个“技巧”是对结果取负号，将其转化为最小化问题。之所以可行，是因为我们处理的是一个*凹*函数，取负后可以转化为*凸*函数。

$$= \underset{p}{\text{argmin}} -\frac{1}{n} \sum_{i=1}^{n} y_i\text{log}(p) + (1-y_i)\text{log}(1-p)$$

现在假设我们的数据相互独立，但具有不同的概率 $p_i$。那么，我们希望找到最大化 $\prod_{i=1}^{n} p_i^{y_i} (1-p_i)^{1-y_i}$ 的 $p_1, p_2, \dots, p_n$

按照上面同样的方式建立并化简优化问题，我们最终希望求解：

$$= \underset{p_1,...,p_n}{\text{argmin}} -\frac{1}{n} \sum_{i=1}^{n} y_i\text{log}(p_i) + (1-y_i)\text{log}(1-p_i)$$

对于逻辑回归，$p_i = \sigma(x^{\top}\theta)$。将其代入，我们得到：

$$= \underset{\theta}{\text{argmin}} -\frac{1}{n} \sum_{i=1}^{n} y_i\text{log}(\sigma(x_i^{\top}\theta)) + (1-y_i)\text{log}(1-\sigma(x_i^{\top}\theta))$$

这正是我们之前的平均交叉熵损失最小化问题！

我们为什么要做这么多复杂的数学推导？我们已经证明了*最小化*交叉熵损失等价于*最大化*训练数据的似然。

- 通过最小化交叉熵损失，我们正在选择对于所观测数据而言“最有可能”的模型参数。

注意，这是假设所有数据都独立地抽取自同一个参数为 $\theta$ 的逻辑回归模型。事实上，我们见过的许多“模型 + 损失函数”组合都可以用最大似然估计（MLE）来解释（例如 OLS、岭回归等）。在概率论和机器学习课程中，你将有机会进一步探索 MLE。

## [拓展] 逻辑回归的梯度下降

让我们定义以下各项：

$$
\begin{aligned}
t_i &= \phi(x_i)^T \theta \\
p_i &= \sigma(t_i) \\
t_i &= \log(\frac{p_i}{1 - p_i}) \\
1 - \sigma(t_i) &= \sigma(-t_i) \\
\frac{d}{dt}  \sigma(t) &=  \sigma(t) \sigma(-t)
\end{aligned}
$$

现在，我们可以化简交叉熵损失

$$
\begin{aligned}
y_i \log(p_i) + (1 - y_i) \log(1 - p_i) &= y_i \log(\frac{p_i}{1 - p_i}) + \log(1 - p_i) \\
&= y_i \phi(x_i)^T \theta + \log(\sigma(-\phi(x_i)^T \theta))
\end{aligned}
$$

因此，最优的 $\hat{\theta}$ 为

$$\text{argmin}_{\theta} - \frac{1}{n} \sum_{i=1}^n (y_i \phi(x_i)^T \theta + \log(\sigma(-\phi(x_i)^T \theta)))$$ 

我们希望最小化 $L(\theta) = - \frac{1}{n} \sum_{i=1}^n (y_i \phi(x_i)^T \theta + \log(\sigma(-\phi(x_i)^T \theta)))$

于是我们求导

$$
\begin{aligned}
\triangledown_{\theta} L(\theta) &= - \frac{1}{n} \sum_{i=1}^n \left(\triangledown_{\theta} y_i \phi(x_i)^T \theta + \triangledown_{\theta} \log(\sigma(-\phi(x_i)^T \theta))\right) \\
&= - \frac{1}{n} \sum_{i=1}^n \left(y_i \phi(x_i) + \triangledown_{\theta} \log(\sigma(-\phi(x_i)^T \theta))\right) \\
&= - \frac{1}{n} \sum_{i=1}^n \left(y_i \phi(x_i) + \frac{1}{\sigma(-\phi(x_i)^T \theta)} \triangledown_{\theta} \sigma(-\phi(x_i)^T \theta)\right) \\
&= - \frac{1}{n} \sum_{i=1}^n \left(y_i \phi(x_i) - \frac{\sigma(-\phi(x_i)^T \theta)}{\sigma(-\phi(x_i)^T \theta)} \sigma(\phi(x_i)^T \theta)\phi(x_i)\right) \\
&= - \frac{1}{n} \sum_{i=1}^n (y_i - \sigma(\phi(x_i)^T \theta))\phi(x_i)
\end{aligned}
$$

令导数等于 0 并求解 $\hat{\theta}$，我们发现没有通用的解析解。因此，我们必须使用数值方法进行求解。

### 梯度下降更新规则

$$\theta^{(0)} \leftarrow \text{initial vector (random, zeros, ...)} $$

对于 $\tau$ 从 0 到收敛：

$$ \theta^{(\tau + 1)} \leftarrow \theta^{(\tau)} - \rho(\tau)\left( \frac{1}{n} \sum_{i=1}^n \triangledown_{\theta} L_i(\theta) \mid_{\theta = \theta^{(\tau)}}\right) $$

### 随机梯度下降更新规则

$$\theta^{(0)} \leftarrow \text{initial vector (random, zeros, ...)} $$

对于 $\tau$ 从 0 到收敛，令 $B$ ~ $\text{Random subset of indices}$。

$$ \theta^{(\tau + 1)} \leftarrow \theta^{(\tau)} - \rho(\tau)\left( \frac{1}{|B|} \sum_{i \in B} \triangledown_{\theta} L_i(\theta) \mid_{\theta = \theta^{(\tau)}}\right) $$

## [拓展] 随机预测器的 AUC

回想一下，最佳可能的 AUC = 1。另一方面，糟糕的模型其 AUC 会接近 0.5。**随机预测器**会在 0 和 1 之间均匀随机地预测 $P(Y = 1 | x)$。这表明分类器无法区分正类和负类，因此只能随机预测其中之一。

![''](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/roc_curve_worst_predictor.png)

我们可以通过比较不同的阈值并观察它们在 ROC 曲线上的对应点来说明这一点。

![On average, if your dataset is size n (wuth n_1 true class 1's and n_0's true class 0's)... if T=0.5, the point on the ROC curve is (0.5, 0.5)... if T=0.8, the point on the ROC curve is (0.2, 0.2)... if T-0.3, the point on the ROC curve is (0.7, 0.7)](https://raw.githubusercontent.com/DS-100/course-notes/main/content/logistic_regression_2/images/roc_curve_worse_predictor_differing_T.png)
