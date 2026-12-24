> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — Learning Outcomes**
> * 识别对验证集和测试集的需要，以预览模型在未见数据上的性能
> * 应用交叉验证来选择模型超参数
> * 理解 L1 和 L2 正则化的概念基础

在特征工程讲座结束时，我们遇到了微调模型复杂性的问题。我们发现，过于复杂的模型会导致过拟合，而过于简单的模型会导致欠拟合。这让我们自然地产生了一个问题：如何控制模型的复杂性以避免欠拟合和过拟合？

为了回答这个问题，我们需要解决两个问题：首先，我们需要通过评估模型在未见数据上的性能来理解 *何时* 我们的模型开始过拟合。我们可以通过 **交叉验证** 实现这一点。其次，我们需要引入一种技术来自己调整模型的复杂性——为此，我们将应用 **正则化**。

## 交叉验证

### 训练集、测试集与验证集

![Conceptual illustration of underfitting and overfitting](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/simple_under_overfit.png)

从上一讲中，我们了解到 *增加* 模型复杂性 *降低了* 模型的训练误差，但 *增加了* 其方差。这很直观：添加更多特征会导致模型更紧密地拟合训练期间遇到的数据，但它在新数据的泛化能力更差，因为新数据未被见过。因此，低训练误差并不总是代表模型的底层性能——我们还需要评估模型在未见数据上的表现，以确保它没有过拟合。

事实上，唯一知道模型何时过拟合的方式是通过在未见数据上评估模型。不幸的是，这意味着我们需要等待更多数据。这可能非常昂贵且耗时。

我们应该如何继续？在本节中，我们将建立一个解决此问题的可行方案。

#### 测试集

避免过拟合的最简单方法是将我们数据中的一部分“保密”。我们可以将完整数据集的随机一部分保留，仅用于测试目的。该测试集中的数据点将不用于拟合模型。相反，我们将：

* 使用数据集的剩余部分——现在称为训练集——来运行普通最小二乘、梯度下降或其他技术来训练模型，
* 采用拟合模型并在测试集的数据点上使用它进行预测。模型在测试集上的性能（表示为均方误差、均方根误差等）现在表明其在*未见*数据上进行预测的能力有多好

请注意，最优模型参数仅通过考虑训练集中的数据来找到。模型拟合训练数据后，在对测试集进行预测之前我们不会更改任何参数。重要的是，我们仅在所有模型设计完全确定后对测试集进行预测**一次**。我们将测试集性能视为模型表现如何的最终测试。为重复说明，测试集仅被触摸一次：计算所有微调完成后模型的性能。

将数据集划分为训练集和测试集的过程称为**训练-测试分割**。通常，将10%到20%的数据分配给测试集。

![Illustration of how a full dataset is transformed by a train/test split.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/train-test-split.png)

在 `sklearn` 中，`model_selection` 模块的 `train_test_split` 函数（[文档](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.train_test_split.html)）允许我们自动生成训练-测试分割。

我们将使用上节课中的 `vehicles` 数据集。和以前一样，我们将尝试从其 `hp` 的转换中预测一辆车的 `mpg`。在下面的单元格中，我们将整个数据集的 20% 分配给测试，其余 80% 分配给训练。

<details>
<summary>点击查看代码</summary>

```python
import pandas as pd
import numpy as np
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# Load the dataset and construct the design matrix
vehicles = sns.load_dataset("mpg").rename(columns={"horsepower":"hp"}).dropna()
X = vehicles[["hp"]]
X["hp^2"] = vehicles["hp"]**2
X["hp^3"] = vehicles["hp"]**3
X["hp^4"] = vehicles["hp"]**4

Y = vehicles["mpg"]
```

</details>

```python
import pandas as pd
import numpy as np
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# Load the dataset and construct the design matrix
vehicles = sns.load_dataset("mpg").rename(columns={"horsepower":"hp"}).dropna()
X = vehicles[["hp"]]
X["hp^2"] = vehicles["hp"]**2
X["hp^3"] = vehicles["hp"]**3
X["hp^4"] = vehicles["hp"]**4

Y = vehicles["mpg"]
```

```python
from sklearn.model_selection import train_test_split

# `test_size` specifies the proportion of the full dataset that should be allocated to testing
# `random_state` makes our results reproducible for educational purposes
X_train, X_test, Y_train, Y_test = train_test_split(
        X, 
        Y, 
        test_size=0.2, 
        random_state=220
    )

print(f"Size of full dataset: {X.shape[0]} points")
print(f"Size of training set: {X_train.shape[0]} points")
print(f"Size of test set: {X_test.shape[0]} points")
```

```
Size of full dataset: 392 points
Size of training set: 313 points
Size of test set: 79 points
```

完成训练集-测试集划分后，我们在训练集上拟合模型，并在测试集上评估其性能。

```python
import sklearn.linear_model as lm
from sklearn.metrics import mean_squared_error

model = lm.LinearRegression()

# Fit to the training set
model.fit(X_train, Y_train)

# Calculate errors
train_error = mean_squared_error(Y_train, model.predict(X_train))
test_error = mean_squared_error(Y_test, model.predict(X_test))

print(f"Training error: {train_error}")
print(f"Test error: {test_error}")
```

```
Training error: 17.85851684101209
Test error: 23.192405630290637
```

#### 验证集

现在，如果我们对测试集上的表现不满意该怎么办？在目前的框架下，我们会陷入僵局。如前所述，在测试集上评估模型性能是模型设计流程的*最后*阶段；我们不能在发现模型过拟合后回头再去调整模型。如果这样做，我们就相当于*将来自测试集的信息纳入了*模型设计之中，测试误差也将不再能真实反映模型在*未见过的数据*上的表现！

我们的解决方案是引入**验证集（validation set）**。验证集是从*训练集*中随机划出的一部分，用于在模型*仍在开发阶段*时评估其性能。使用验证集的流程如下：

1. 执行训练集-测试集划分。
2. 将测试集单独搁置；在模型设计流程的最后阶段之前，绝不触碰它。
3. 从训练集中划出一部分用作验证集。
4. 使用训练集中剩余部分的数据点拟合模型参数。
5. 在验证集上评估模型性能。根据需要调整模型，在训练集剩余部分上重新拟合，然后再在验证集上重新评估。必要时重复此过程，直到满意为止。
6. 在*所有*模型开发工作完成后，在测试集上评估模型性能。这是检验模型在未见数据上表现的最终测试，之后不应再对模型做任何修改。

创建验证集的过程称为**验证集划分（validation split）**。

![Illustration of how after a train/test split, a validation split further splits the training set into a training set and a validation set.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/validation-split.png)

请注意，验证误差的表现与我们之前探讨的训练误差大相径庭。随着模型变得越来越复杂，它在训练数据上的预测会越来越好；同时，模型的方差通常会随模型复杂度的增加而增大。而另一方面，随着模型复杂度的增加，验证误差会先减小*然后增大*。这反映了从欠拟合到过拟合的转变：当模型复杂度较低时，模型不足以捕捉数据中的主要趋势，因而发生欠拟合；当模型复杂度过高时，模型会过度“记住”训练数据，从而发生过拟合。

我们可以据此更新对误差、复杂度和模型方差之间关系的理解：

![Illustration of the relationships between error, complexity, and model variance](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/training_validation_curve.png)

我们的目标是训练一个复杂度接近橙色虚线处的模型——此处正是模型使验证误差最小化的位置。请注意，这种关系是对现实世界的简化，但对于 Data 100 课程而言已经是一个足够好的近似。

### K 折交叉验证

引入验证集让我们多了一次在另一批未见数据上评估模型性能的“额外”机会。我们能够根据模型在*这一份*验证数据上的表现来微调模型设计。

但如果仅仅因为随机巧合，我们的验证集恰好包含了很多异常值怎么办？我们留出的验证数据点完全有可能无法真正代表模型将会遇到的其他未见数据。理想情况下，我们希望在几个不同的未见数据集上验证模型性能。这将使我们对模型在新数据上的表现拥有更大的把握。

让我们回顾一下验证集框架。此前，我们留出了训练数据的 $x$%（例如 20%）用于验证。

![Basic illustration of how the training data can be split into training and validation](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/validation_set.png)

在上面的例子中，我们留出了前 20% 的训练数据点作为验证集。这是一个任意的选择——我们本可以留出训练数据的*任意* 20% 部分用于验证。事实上，共有 5 个互不重叠的训练数据点“分块”可以被指定为验证集。

![Four different basic illustrations of how the training data can be split into training and validation; validation data can be taken from any section of the training data.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/possible_validation_sets.png)

这些分块通常被称为**折（fold）**。在上面的例子中，我们有 5 折，每折包含 20% 的训练数据。这为我们提供了一个新的视角：训练集中其实“隐藏”着 *5* 个验证集。

在**交叉验证（cross-validation）**中，我们对训练集中的每一折都执行验证集划分。对于包含 $K$ 折的数据集，我们：

1. 选取一折作为验证折
2. 使用*除*验证折之外的所有折的数据训练模型
3. 计算模型在验证折上的误差并记录
4. 对全部 $K$ 折重复上述过程

随后，**交叉验证误差（cross-validation error）**就是全部 $K$ 个验证折上误差的*平均值*。在下面的例子中，交叉验证误差是第 1 到第 5 个验证误差的均值。

![Illustration of cross validation](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/cross_validation.png)

### 模型选择工作流程

至此，我们已经完善了模型选择的工作流程。首先执行训练集-测试集划分，留出测试集用于模型性能的最终评估；然后交替进行调整设计矩阵和计算交叉验证误差的步骤，以微调模型设计。在下面的例子中，我们演示了如何使用 4 折交叉验证来辅助指导模型设计。

![Illustration of cross validation with model selection.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/model_selection.png)

### 超参数

交叉验证的一个重要用途是**超参数（hyperparameter）**选择。超参数是指在模型拟合任何数据*之前*就已经选定的某些数值。这意味着它与*模型参数* $\theta_i$ 不同，因为它的值是在训练过程开始*之前*确定的。我们不能使用微积分、普通最小二乘法或梯度下降等常规方法来选择它的值，而必须由我们自己来决定。

Data 100 中的一些超参数示例包括：

* 多项式模型的次数（回想一下，我们在创建设计矩阵和调用 `.fit` 之前就先选定了次数）
* 梯度下降中的学习率 $\alpha$
* 正则化惩罚系数 $\lambda$（将在本讲稍后介绍）

要通过交叉验证来选择超参数的值，我们首先列出几个关于最佳超参数的“候选猜测值”。随后，针对每一个候选值运行交叉验证，计算模型采用该超参数值时产生的交叉验证误差。最后，我们选择使交叉验证误差最低的那个超参数值。

例如，我们可能希望使用交叉验证来决定 $\alpha$ 的取值，它控制着每次梯度下降更新的步长。为此，我们列出一些可能的最佳 $\alpha$ 候选值，比如 0.1、1 和 10。对于每个候选值，我们采用 3 折交叉验证，观察使用该 $\alpha$ 值训练模型时所得到的误差。

![Illustration of hyperparameter tuning. Annotation says Choose the hyperparameter with lowest CV error. Select alpha = 0.1](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/hyperparameter_tuning.png)

### 交叉验证中的常见陷阱

如果数据集是经过排序的，简单的划分可能会产生无法代表整体数据的验证集。例如，它可能只包含来自某一特定区间或模式的数据。为避免这种情况，应在划分前将数据打乱，使训练集和验证集都能反映完整的分布。

如果数据点之间存在关联（例如配对样本或分组观测数据），打乱数据可能会引入数据泄露（data leakage）。当相关联的数据项同时出现在训练集和验证集中时，就会发生这种情况，从而导致对模型性能的评估过于乐观。为防止此类问题，应采用基于分组的划分方法，将相关数据保留在同一组中。

当上述两个问题同时存在时（例如在时间序列数据中），打乱数据并不合适，因为这会破坏数据的自然顺序与时间依赖关系。相反，应当采用顺序划分的方法：用较早的数据训练模型，并用较晚的数据进行验证。这一过程可以沿时间轴向前推进并重复进行，从而更贴近真实世界的使用场景。

虽然这听起来实现起来很复杂，但幸运的是，`scikit-learn` 等库提供了内置工具来处理这些场景，例如 [`TimeSeriesSplit`](https://scikit-learn.org/stable/modules/cross_validation.html#time-series-split) 函数。

## 正则化

现在我们已经完成了今天两个目标中的第一个：建立一套用于评估模型在未见数据上表现的框架。接下来，我们将讨论第二个目标：开发一种调整模型复杂度的技术。这将使我们能够直接应对欠拟合与过拟合问题。

此前，我们通过调节一个超参数——多项式的次数——来调整多项式模型的复杂度。我们测试了几个不同的多项式次数，计算各自对应的验证误差，并选择了使验证误差最小的那个值。当时调整“复杂度”非常简单，只需要改动多项式次数即可。

在大多数机器学习问题中，复杂度的定义与我们目前所见的有所不同。今天，我们将探讨复杂度的两种不同定义：系数 $\theta_i$ 的*平方*大小与*绝对值*大小。

### 约束模型参数

回想一下我们之前使用梯度下降沿损失曲面下降的过程。参考《梯度下降》讲义来温习一下可能会有所帮助。我们的目标是找到使损失最小的模型参数组合。我们将可能的参数取值分别绘制在横轴和纵轴上，用等高线图将其可视化，从而能够从上方俯瞰损失曲面。在下图中，我们正从上方观察一个三维抛物面。注意，为了便于可视化，等高线图中有 $p=2$ 个参数。我们希望找到与损失曲面最低点相对应的模型参数。

![Loss surface.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/unconstrained.png)

让我们回顾一下当前的建模框架。

$$
\hat{\mathbb{Y}} = \theta_0 + \theta_1 x_1 + \theta_2 x_2 + \ldots + \theta_p x_p
$$

此前，我们通过限制模型中特征的总数来约束模型复杂度。每次我们只纳入有限数量的多项式特征，所有其他多项式项都被排除在模型之外。

如果不将特定特征完全剔除，而是保留所有特征，但每个特征只使用“一点点”，会怎样呢？如果我们限制每个特征对预测结果的贡献*程度*，那么无需手动决定要剔除多少个特征，同样可以控制模型的复杂度。

这里的“一点点”是什么意思呢？考虑某个参数 $\theta_i$ 接近或等于 0 的情况。此时，特征 $x_i$ 几乎不影响预测结果——该特征被赋予了极小的权重，因此它的存在并不会显著改变 $\hat{\mathbb{Y}}$ 的值。如果我们限制每个参数 $\theta_i$ 的大小，就限制了特征 $x_i$ 对模型的贡献程度，这起到了*降低*模型复杂度的效果。

在**正则化（regularization）**中，我们通过*对模型参数 $\theta_i$ 的大小施加限制*来约束模型复杂度。

这些限制是什么样的呢？假设我们规定所有参数绝对值之和不能超过某个数 $Q$。换句话说：

$$
\sum_{i=1}^p |\theta_i| \leq Q
$$

其中 $p$ 是模型中的参数总数。你可以将其理解为给模型分配了一个“预算”，用来决定如何分配各个参数的大小。如果模型为某个 $\theta_i$ 分配了较大的值，它就可能不得不为另一个 $\theta_j$ 分配较小的值。这会增大特征 $x_i$ 对预测的影响，同时减小特征 $x_j$ 的影响。模型需要有策略地分配参数权重——理想情况下，更“重要”的特征将获得更大的权重。

> **说明**
> 注意，截距项 $\theta_0$ 被排除在该约束之外。**我们通常不对截距项进行正则化**。

现在，让我们回到梯度下降，将损失曲面可视化为等高线图。复习一下，损失曲面意味着图上的每个点都代表模型在特定 $\theta_1$、$\theta_2$ 组合下的损失。假设我们的目标是找到能带来最小损失的参数组合。

![Loss surface](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/constrained_gd.png)

在没有约束的情况下，最优的 $\hat{\theta}$ 位于中心。我们将其记为 $\hat{\theta}_\text{No Reg}$。

施加这一约束限制了哪些模型参数组合是有效的。现在我们只能考虑绝对值总和小于或等于数值 $Q$ 的参数组合。对于我们的二维示例，约束 $\sum_{i=1}^p |\theta_i| \leq Q$ 可以改写为 $|\theta_1| + |\theta_2| \leq Q$。这意味着我们只能将*正则化后的*参数向量 $\hat{\theta}_{\text{Reg}}$ 取在下方绿色菱形区域内的位置。

![Loss surface with a green diamond overlaid.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/diamondreg.png)

我们不能再选择*真正*使损失曲面最小化的参数向量 $\hat{\theta}_{\text{No Reg}}$，因为该参数组合并不在允许的区域内。相反，我们选择允许区域内能使我们*最接近*真实最小损失的组合，如下方红点所示。

![Loss surface with a green diamond overlaid and a red point chosen within the green diamond.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/diamond.png)

注意，在正则化下，优化后的 $\theta_1$ 和 $\theta_2$ 值比没有正则化时小得多（事实上，$\theta_1$ 已经减小到了 0）。由于我们限制了特征对模型的贡献程度，模型的*复杂度降低了*。实际上，通过将参数设为 0，我们已经有效地将特征 $x_1$ 的影响从模型中完全移除了。

如果我们改变 $Q$ 的值，就会改变允许的参数组合区域。模型仍然会选择在约束区域内产生最低损失的参数组合——即距离真实最小值点 $\hat{\theta}_{\text{No Reg}}$ 最近的那个点。

当 $Q$ 较小时，我们会严格限制参数的大小。$\theta_i$ 的取值很小，特征 $x_i$ 对模型的贡献也微乎其微。模型参数的允许区域收缩，模型变得简单得多：

![Loss surface with a green diamond overlaid and a red point chosen within the green diamond.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/diamondpoint.png)

当 $Q$ 较大时，我们对参数大小的限制并不严格。$\theta_i$ 可以取较大的值，特征 $x_i$ 对模型的贡献也更大。模型参数的允许区域扩大，模型变得更复杂：

![Loss surface with a larger green diamond overlaid and a red point chosen within the green diamond. The point is now closer to the global minimum.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/largerq.png)

考虑 $Q$ 极大时的极端情况。在这种情况下，我们的限制几乎不起任何作用，允许区域已经包含了 OLS 解！

![Loss surface with a very large green diamond overlaid.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/verylarge.png)

那么如果 $Q$ 极小呢？此时大多数参数都会被设为（本质上等于）0。

* 如果模型没有截距项：$\hat{\mathbb{Y}} = (0)x_1 + (0)x_2 + \ldots = 0$。
* 如果模型有截距项：$\hat{\mathbb{Y}} = \theta_0 + (0)x_1 + (0)x_2 + \ldots = \theta_0$。请记住，截距项被排除在约束之外——这样做是为了避免模型永远只预测 0。

让我们总结一下目前看到的内容。

![Conceptual understanding of model complexity, variance, training error, validation error, and under/overfitting.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/summary.png)

### L1（LASSO）正则化

我们究竟该如何施加约束 $\sum_{i=1}^p |\theta_i| \leq Q$ 呢？我们将通过修改拟合模型时试图最小化的*目标函数*来实现。

回顾我们的普通最小二乘法目标函数：我们的目标是找到使模型均方误差最小化的参数：

$$
\frac{1}{n} \sum_{i=1}^n (y_i - \hat{y}_i)^2 = \frac{1}{n} \sum_{i=1}^n (y_i - (\theta_0 + \theta_1 x_{i, 1} + \theta_2 x_{i, 2} + \ldots + \theta_p x_{i, p}))^2
$$

为了施加上述约束，我们需要将最小化目标重新表述为：

$$
\frac{1}{n} \sum_{i=1}^n (y_i - (\theta_0 + \theta_1 x_{i, 1} + \theta_2 x_{i, 2} + \ldots + \theta_p x_{i, p}))^2\:\text{such that} \sum_{i=1}^p |\theta_i| \leq Q
$$

遗憾的是，我们无法直接将这一形式用作目标函数——在数学上对带约束条件的问题进行优化并不容易。相反，我们将借助[拉格朗日对偶（Lagrangian Duality）](https://en.wikipedia.org/wiki/Duality_(optimization))的魔力。其具体细节超出了本课程范围（如有兴趣了解更多，可以选修 EECS 127），但最终结果非常有用。事实证明，最小化下面这个*增广*目标函数与上述最小化目标是*等价的*。

$$
\frac{1}{n} \sum_{i=1}^n (y_i - (\theta_0 + \theta_1 x_{i, 1} + \theta_2 x_{i, 2} + \ldots + \theta_p x_{i, p}))^2 + \lambda \sum_{i=1}^p \vert \theta_i \vert
$$

$$
= \frac{1}{n}||\mathbb{Y} - \mathbb{X}\theta||_2^2 + \lambda \sum_{i=1}^p |\theta_i|
$$

$$
= \frac{1}{n}||\mathbb{Y} - \mathbb{X}\theta||_2^2 + \lambda || \theta ||_1
$$

最后两个表达式包含了用向量记法表示的 MSE，并且最后一个表达式将 $\sum_{i=1}^p |\theta_i|$ 写成了其等价的 **L1 范数**形式 $|| \theta ||_1$。

请注意，我们用目标函数中的第二项替代了原先的约束条件。现在我们要最小化的函数多了一个正则化项，用于*惩罚较大的系数*。为了最小化这个新的目标函数，我们最终需要在两个部分之间取得平衡：

1. 使模型在训练数据上的误差保持较低水平，由 $\frac{1}{n} \sum_{i=1}^n (y_i - (\theta_0 + \theta_1 x_{i, 1} + \theta_2 x_{i, 2} + \ldots + \theta_p x_{i, p}))^2$ 这一项表示
2. 使模型参数的大小保持较低水平，由 $\lambda \sum_{i=1}^p |\theta_i|$ 这一项表示

$\lambda$ 控制着正则化的程度。粗略地说，$\lambda$ 与之前的约束 $Q$ 满足关系 $\lambda \approx \frac{1}{Q}$。为了理解原因，让我们考虑两个极端例子。回想一下，我们的目标是最小化代价函数：$\frac{1}{n}||\mathbb{Y} - \mathbb{X}\theta||_2^2 + \lambda || \theta ||_1$。

- 假设 $\lambda \rightarrow \infty$。此时 $\lambda || \theta ||_1$ 在代价函数中占据主导地位。为了抵消 $\infty$ 并最小化该项，我们对所有 $j \ge 1$ 令 $\theta_j = 0$。这是一个受限极强的模型，在数学上等价于常数模型 <!--, which also arises when $Q$ approaches $0$. -->

- 假设 $\lambda \rightarrow 0$。此时 $\lambda || \theta ||_1=0$。最小化代价函数等价于最小化我们常用的 MSE 损失函数 $\frac{1}{n} || Y - X\theta ||_2^2$。最小化 MSE 损失正是我们熟悉的 OLS，其最优解就是全局最小值 $\hat{\theta} = \hat\theta_{No Reg.}$。<!-- We showed that the global optimum is achieved when the L2 norm ball radius $Q \rightarrow \infty$. -->

我们将 $\lambda$ 称为**正则化惩罚超参数**；它需要在训练模型*之前*确定，因此我们必须通过交叉验证来寻找最佳取值。

寻找最优 $\hat{\theta}$ 以最小化这一新目标函数的过程称为**L1 正则化**。它有时也以首字母缩写“LASSO”闻名，全称为“Least Absolute Shrinkage and Selection Operator”（最小绝对收缩与选择算子）。

与可以通过闭式解 $\hat{\theta}_{OLS} = (\mathbb{X}^{\top}\mathbb{X})^{-1}\mathbb{X}^{\top}\mathbb{Y}$ 求解的普通最小二乘法不同，**L1 正则化下的最优参数向量没有闭式解**。因此，我们使用 `sklearn` 中的 `Lasso` 模型类。

```python
import sklearn.linear_model as lm

# The alpha parameter represents our lambda term
lasso_model = lm.Lasso(alpha=2)
lasso_model.fit(X_train, Y_train)

lasso_model.coef_
```

```
array([-2.54932056e-01, -9.48597165e-04,  8.91976284e-06, -1.22872290e-08])
```

请注意，所有模型系数的绝对值都非常小。事实上，其中一些已经小到几乎等于 0。L1 正则化的一个重要特点是许多模型参数会被置为 0。换言之，LASSO 实际上**只选择了特征的一个子集**。其原因可以追溯到我们之前的损失曲面与允许的“菱形”区域——相比于沿边接触，我们往往能在菱形的顶点处更接近最低损失等高线。

当某个模型参数被设为 0 或接近 0 时，其对应的特征实质上就从模型中被移除了。我们说 L1 正则化执行了**特征选择（feature selection）**，因为通过将不重要特征的参数设为 0，LASSO“挑选”出了对建模更有用的特征。L1 正则化表明，拥有非零参数的特征比参数被置零的特征对建模提供了更多的信息。

### 为正则化缩放特征

我们刚刚执行的正则化过程存在一个微妙的问题。为了看清问题所在，让我们先看看 `lasso_model` 的设计矩阵。

```python
X_train.head()
```

```
        hp     hp^2       hp^3         hp^4
259   85.0   7225.0   614125.0   52200625.0
129   67.0   4489.0   300763.0   20151121.0
207  102.0  10404.0  1061208.0  108243216.0
302   70.0   4900.0   343000.0   24010000.0
71    97.0   9409.0   912673.0   88529281.0
```

我们的特征——`hp`、`hp^2`、`hp^3` 和 `hp^4`——处于截然不同的数值尺度上！`hp^4` 中包含的值比 `hp` 中的值大好几个数量级。这可能会带来问题，因为 `hp^4` 的值由于远大于其他特征，会自然地对每个预测值 $\hat{y}$ 产生更大的贡献。为了让 `hp` 对预测产生足够的影响，它必须乘以一个较大的模型参数。

通过检查模型拟合出的参数，我们发现事实确实如此——`hp` 对应的参数在数值大小上远大于 `hp^4` 对应的参数。

```python
pd.DataFrame({"Feature":X_train.columns, "Parameter":lasso_model.coef_})
```

```
  Feature     Parameter
0      hp -2.549321e-01
1    hp^2 -9.485972e-04
2    hp^3  8.919763e-06
3    hp^4 -1.228723e-08
```

回想一下，应用正则化时，我们相当于给了模型一个用于分配参数值的“预算”。为了让 `hp` 对每次预测产生足够的影响，LASSO 被迫将更多的“预算”花在 `hp` 的参数上。

我们可以在正则化之前通过**缩放（scaling）**数据来避免这个问题。这一过程会将所有特征转换到相同的数值尺度上。一种常见的数据缩放方式是执行**标准化（standardization）**，使所有特征的均值为 0、标准差为 1；本质上，就是将每个特征替换为其 Z 分数（Z-score）。

$$
z_k = \frac{x_k - \mu_k}{\sigma_k}
$$

### L2（岭，Ridge）正则化

在上面的所有工作中，我们都使用约束 $\sum_{i=1}^p |\theta_i| \leq Q$ 来限制模型复杂度。如果我们改用另一种约束会怎样呢？

在 **L2 正则化**（也称为**岭回归**，ridge regression）中，我们约束模型使参数*平方*之和必须小于某个数 $Q$。该约束的形式为：

$$
\sum_{i=1}^p \theta_i^2 \leq Q
$$

与之前一样，**我们通常不对截距项进行正则化**。

在我们的二维示例中，该约束变为 $\theta_1^2 + \theta_2^2 \leq Q$。你能看出这与圆的方程 $x^2 + y^2 = r^2$ 有多么相似吗？对于给定的 $Q$ 值，参数所允许的区域现在呈球形（在二维中为圆盘）。

![Loss surface](https://raw.githubusercontent.com/DS-100/course-notes/main/content/cv_regularization/images/green_constrained_gd_sol.png)

如果我们像之前那样修改目标函数，就会发现我们的新目标是最小化以下函数：

$$
\frac{1}{n} \sum_{i=1}^n (y_i - (\theta_0 + \theta_1 x_{i, 1} + \theta_2 x_{i, 2} + \ldots + \theta_p x_{i, p}))^2\:\text{such that} \sum_{i=1}^p \theta_i^2 \leq Q
$$

请注意，我们所做的只是改变了对模型参数的约束。表达式中的第一项，即均方误差（MSE），并没有改变。

利用拉格朗日对偶性（Lagrangian Duality，同样超出 Data 100 的课程范围），我们可以将目标函数重新表述为：

$$
\frac{1}{n} \sum_{i=1}^n (y_i - (\theta_0 + \theta_1 x_{i, 1} + \theta_2 x_{i, 2} + \ldots + \theta_p x_{i, p}))^2 + \lambda \sum_{i=1}^p \theta_i^2
$$

$$
= \frac{1}{n}||\mathbb{Y} - \mathbb{X}\theta||_2^2 + \lambda \sum_{i=1}^p \theta_i^2
$$

$$
= \frac{1}{n}||\mathbb{Y} - \mathbb{X}\theta||_2^2 + \lambda || \theta ||_2^2
$$

最后两个表达式包含了用向量表示的 MSE，而最后一个表达式将 $\sum_{i=1}^p \theta_i^2$ 写成了等价的 **L2 范数**形式 $|| \theta ||_2^2$。

在应用 L2 正则化时，我们的目标就是最小化这个更新后的目标函数。

与 L1 正则化不同，L2 正则化在施加正则化后*确实*存在最优参数向量的闭式解（closed-form solution）：

$$\hat\theta_{\text{ridge}} = (\mathbb{X}^{\top}\mathbb{X} + n\lambda I)^{-1}\mathbb{X}^{\top}\mathbb{Y}$$

**即使 $\mathbb{X}$ 不是列满秩的**，这个解依然存在。这也是 L2 正则化被广泛使用的一个主要原因——即使特征之间存在共线性（collinearity），它也能求得一个解。我们将在后续课程中讨论共线性的概念，但不会在 Data 100 中推导这一结果，因为它涉及相当多的矩阵微积分。

在 `sklearn` 中，我们使用 `Ridge` 类来执行 L2 正则化。它通过运行梯度下降来最小化 L2 目标函数。请注意，我们在正则化之前对数据进行了缩放。

```python
ridge_model = lm.Ridge(alpha=1) # alpha represents the hyperparameter lambda
ridge_model.fit(X_train, Y_train)

ridge_model.coef_
```

```
array([ 5.89130560e-02, -6.42445916e-03,  4.44468157e-05, -8.83981945e-08])
```

## 回归模型总结

我们的回归模型总结如下。请注意，目标函数正是梯度下降优化器所最小化的对象。

| 类型 | 模型                                  | 损失 | 正则化 | 目标函数                                                                        | 解                                                                                             |
|-----------------|----------------------------------------|---------------|----------------|-------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------|
| OLS             | $\hat{\mathbb{Y}} = \mathbb{X}\theta$  | MSE           | 无           | $\frac{1}{n} \|\mathbb{Y}-\mathbb{X} \theta\|^2_2$                                     | 若 $\mathbb{X}$ 为列满秩，则 $\hat{\theta}_{OLS} = (\mathbb{X}^{\top}\mathbb{X})^{-1}\mathbb{X}^{\top}\mathbb{Y}$ |
| Ridge           | $\hat{\mathbb{Y}} = \mathbb{X} \theta$ | MSE           | L2             | $\frac{1}{n} \|\mathbb{Y}-\mathbb{X}\theta\|^2_2 + \lambda \sum_{i=1}^p \theta_i^2$   | $\hat{\theta}_{ridge} = (\mathbb{X}^{\top}\mathbb{X} + n \lambda I)^{-1}\mathbb{X}^{\top}\mathbb{Y}$ |
| LASSO           | $\hat{\mathbb{Y}} = \mathbb{X} \theta$ | MSE           | L1             | $\frac{1}{n} \|\mathbb{Y}-\mathbb{X}\theta\|^2_2 + \lambda \sum_{i=1}^p \vert \theta_i \vert$ | 无闭式解                                                                                     |                                                                                   |
