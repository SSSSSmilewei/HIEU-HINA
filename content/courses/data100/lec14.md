> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **注 — 学习成果**
> * 认识特征工程作为提高模型性能工具的价值
> * 实现多项式特征生成和独热编码
> * 理解模型复杂性、模型方差和训练误差之间的相互作用

到目前为止，我们已经对建模过程相当熟悉。我们引入了损失的概念，使用它拟合了多种类型的模型，并最近将分析扩展到多元回归。在此过程中，我们详细研究了推导所有模型最优参数的数学方法。该是让我们的生活稍微轻松一些的时候了——让我们用代码实现建模过程！

在本讲中，我们将探讨两种模型拟合技术：

1. 将我们推导的回归公式翻译成 `Python`
2. 使用 `Python` 的 `sklearn` 包

有了新的编程框架后，我们还将通过引入更复杂的特征来增强模型性能，从而使我们的模型更加复杂。

## 特征工程

> **提示 — 动机**
> 学到课程的这个阶段，我们已经掌握了一些构建和优化模型的强大技术。我们探讨了如何构建多变量模型，以及如何对变量进行变换以帮助**线性化**数据集，并拟合这些模型以最大化其性能。
>
> 然而，所有这些都有一个重要的前提：到目前为止，我们使用的回归模型对于**输入变量都是线性的**。我们一直假设预测结果应该是线性变量的某种组合。虽然这在某些情况下效果不错，但现实世界并不总是如此直截了当。我们将学习一种应对这一问题的重要方法——特征工程（feature engineering）——并探讨在应用该方法时可能出现的一些新问题。

特征工程是将原始特征*转换为*可用于建模或探索性数据分析任务的*更具信息量*的特征的过程，并提高模型性能。

特征工程允许您：

* 捕获领域知识 
* 使用线性模型表达非线性关系
* 在模型中使用非数值（定性）特征

### 特征函数

一个**特征函数**描述我们对数据集中的原始特征应用的变换，以创建转换特征的设计矩阵（通常表示为 $\Phi$）。当我们将特征函数应用于原始数据集 $\mathbb{X}$ 时，结果 $\Phi(\mathbb{X})$ 是一个转换后的设计矩阵，可用于建模。

例如，我们可以设计一个特征函数，该函数计算现有特征的平方并将其添加到设计矩阵中。在这种情况下，我们现有的矩阵 $[x]$ 被转换为 $[x, x^2]$。其*维度*从1增加到2。通常，*经过特征工程*的数据集的维度会增加，如下所示。

![In this example, applying a feature function adds a column to the dataset.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/phi.png)

特征函数引入的新特征可用于建模。通常，我们使用符号 $\phi_i$ 来表示特征工程后的转换特征。

$$
\begin{aligned}
\hat{y} &= \theta_0 + \theta_1 x + \theta_2 x^2 \\
\hat{y} &= \theta_0 + \theta_1 \phi_1 + \theta_2 \phi_2
\end{aligned}
$$

在矩阵表示中，符号 $\Phi$ 有时用于表示特征工程完成后设计矩阵。请注意，在下面的用法中，$\Phi$ 现在是一个经过特征工程的矩阵，而不是一个函数。

$$\hat{\mathbb{Y}} = \Phi \theta$$

更正式地说，我们将特征函数描述为将原始的 $\mathbb{R}^{n \times p}$ 数据集 $\mathbb{X}$ 转换为特征化的 $\mathbb{R}^{n \times p'}$ 数据集 $\mathbb{\Phi}$，其中 $p'$ 通常大于 $p$。

$$\mathbb{X} \in \mathbb{R}^{n \times p} \longrightarrow \Phi \in \mathbb{R}^{n \times p'}$$

### 独热编码

特征工程特别强大的一个应用是允许我们对非数值特征执行回归。**独热编码** 是一种特征工程技术，它从分类数据生成数值特征，使我们能够使用常规方法拟合回归模型。

为了说明这一过程如何工作，我们将参考之前讲座中的 `tips` 数据集。考虑数据集的 `"day"` 列：

<details>
<summary>点击查看代码</summary>

```python
import numpy as np
import seaborn as sns
import polars as pl
import sklearn.linear_model as lm
tips = pl.from_pandas(sns.load_dataset("tips"))
tips.head()
```

</details>

```python
import numpy as np
import seaborn as sns
import polars as pl
import sklearn.linear_model as lm
tips = pl.from_pandas(sns.load_dataset("tips"))
tips.head()
```

```
   total_bill   tip     sex smoker  day    time  size
0       16.99  1.01  Female     No  Sun  Dinner     2
1       10.34  1.66    Male     No  Sun  Dinner     3
2       21.01  3.50    Male     No  Sun  Dinner     3
3       23.68  3.31    Male     No  Sun  Dinner     2
4       24.59  3.61  Female     No  Sun  Dinner     4
```

乍一看，似乎无法将回归模型拟合到这种非数值数据上——我们不能直接对条目“Sun”进行任何数学运算。

为了解决这个问题，我们改为创建一个新表，为原 `"day"` 列中的每个唯一值建立一个特征。然后我们遍历 `"day"` 列：对于 `"day"` 中的每一条记录，我们在新表中将其对应的特征填为 1，其余所有特征均设为 0。

![Illustration of one hot encoding.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/ohe.png)

<br> 

简而言之，分类变量的每个类别都会拥有自己的特征
<ul>
   <li>
      如果某行属于该类别，则值 = 1
   </li>
   <li>
      否则值 = 0
   </li>
</ul>

`sklearn` 中的 `OneHotEncoder` 类（[文档](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.OneHotEncoder.html#sklearn.preprocessing.OneHotEncoder.get_feature_names_out)）提供了一种快速执行独热编码的方式。你将在实验课中详细探索它的用法。目前只需了解，我们遵循与使用 `LinearRegression` 类非常相似的工作流程：初始化一个 `OneHotEncoder` 对象，用数据拟合它，最后使用 `.transform()` 应用已拟合的编码器。

```python
from sklearn.preprocessing import OneHotEncoder

# Initialize a OneHotEncoder object
ohe = OneHotEncoder()

# Fit the encoder
ohe.fit(tips[["day"]])

# Use the encoder to transform the raw "day" feature
encoded_day = ohe.transform(tips[["day"]]).toarray()
encoded_day_df = pl.DataFrame(encoded_day, schema=list(ohe.get_feature_names_out()))

encoded_day_df.head()
```

```
   day_Fri  day_Sat  day_Sun  day_Thur
0      0.0      0.0      1.0       0.0
1      0.0      0.0      1.0       0.0
2      0.0      0.0      1.0       0.0
3      0.0      0.0      1.0       0.0
4      0.0      0.0      1.0       0.0
```

随后，这些经过独热编码的特征就可以放入设计矩阵中用于训练模型：

![Design matrix showing raw features highlighted separately from one-hot encoded features.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/ohemodel.png)

$$\hat{y} = \theta_1 (\text{total}\_\text{bill}) + \theta_2 (\text{size}) + \theta_3 (\text{day}\_\text{Fri}) + \theta_4 (\text{day}\_\text{Sat}) + \theta_5 (\text{day}\_\text{Sun}) + \theta_6 (\text{day}\_\text{Thur})$$

或者简写为：

$$\hat{y} = \theta_{1}\phi_{1} + \theta_{2}\phi_{2} + \theta_{3}\phi_{3} + \theta_{4}\phi_{4} + \theta_{5}\phi_{5} + \theta_{6}\phi_{6}$$

现在，`day` 特征（或者更准确地说，代表星期几的这四个新布尔特征）就可以用来拟合模型了。

使用 `sklearn` 拟合新模型后，我们可以确定模型系数，从而理解每个特征是如何影响小费预测值的。

```python
from sklearn.linear_model import LinearRegression
data_w_ohe = tips.select(["total_bill", "size"]).hstack(encoded_day_df)
ohe_model = lm.LinearRegression(fit_intercept=False) #Tell sklearn to not add an additional bias column. Why?
ohe_model.fit(data_w_ohe, tips["tip"])

pl.DataFrame({"Feature":data_w_ohe.columns, "Model Coefficient":ohe_model.coef_})
```

```
      Feature  Model Coefficient
0  total_bill           0.092994
1        size           0.187132
2     day_Fri           0.745787
3     day_Sat           0.621129
4     day_Sun           0.732289
5    day_Thur           0.668294
```

例如，在查看 `day_Fri` 的系数时，我们可以将其解释为：周五账单金额为 0 美元且顾客数为 0 时的预测小费。这并不是一个很有用的解释！

在进行独热编码时请记住，任何一组独热编码列相加总能得到一列全为 1 的列，即代表偏置列（bias column）。更正式地说，偏置列是这些独热编码（OHE）列的线性组合。

![Illustration of how the original data is transformed with one hot encoding and a bias column.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/bias.png)

我们必须注意不要在设计矩阵中包含这一偏置列。否则模型中就会存在线性相关，这意味着 $\mathbb{X}^{\top}\mathbb{X}$ 将不再可逆，从而导致我们的 OLS 估计 $\hat{\theta} = (\mathbb{X}^{\top}\mathbb{X})^{-1}\mathbb{X}^{\top}\mathbb{Y}$ 失效。

为了解决这一问题，我们只需省略其中一列独热编码列，*或者*不包含截距项。调整后的设计矩阵如下所示。

![Illustration of removing one of the columns from one hot encoding or the bias column.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/remove.png)

这两种方法都可行——我们仍然保留了相同的信息，因为被省略的那一列是其余列的线性组合。不过，省略某一个独热编码列（例如 `day_Fri`）并保留偏置列，可以让我们以更直观的方式解释模型系数。

此时，截距表示在基准日（周五）账单为 0 美元且就餐人数为 0 时的预测小费。其他日期的系数（例如 `day_Sat`）则表示在相同账单金额和就餐人数下，周六与周五相比的预测小费差值。

### 多项式特征

到目前为止，我们已经遇到过一些情况：具有线性特征的模型在呈现明显*非线性*弯曲趋势的数据集上表现不佳。

举例来说，考虑包含汽车信息的 `vehicles` 数据集。假设我们想用汽车的 `hp`（马力）来预测其 `"mpg"`（每加仑英里数的燃油里程）。如果我们将这两个变量之间的关系可视化，会看到一种非线性的弯曲趋势。用线性模型去拟合这些变量会导致较高（较差）的 MSE 值。

$$\hat{y} = \theta_0 + \theta_1 (\text{hp})$$

<details>
<summary>点击查看代码</summary>

```python
vehicles = pl.from_pandas(sns.load_dataset("mpg")).drop_nulls().rename({"horsepower": "hp"}).sort("hp")

X = vehicles[["hp"]]
Y = vehicles["mpg"]

hp_model = lm.LinearRegression()
hp_model.fit(X, Y)
hp_model_predictions = hp_model.predict(X)

import matplotlib.pyplot as plt

sns.scatterplot(data=vehicles, x="hp", y="mpg")
plt.plot(vehicles["hp"], hp_model_predictions, c="tab:red");

print(f"MSE of model with (hp) feature: {((Y - hp_model_predictions)**2).mean()}")
```

</details>

```python
vehicles = pl.from_pandas(sns.load_dataset("mpg")).drop_nulls().rename({"horsepower": "hp"}).sort("hp")

X = vehicles[["hp"]]
Y = vehicles["mpg"]

hp_model = lm.LinearRegression()
hp_model.fit(X, Y)
hp_model_predictions = hp_model.predict(X)

import matplotlib.pyplot as plt

sns.scatterplot(data=vehicles, x="hp", y="mpg")
plt.plot(vehicles["hp"], hp_model_predictions, c="tab:red");

print(f"MSE of model with (hp) feature: {((Y - hp_model_predictions)**2).mean()}")
```

```
MSE of model with (hp) feature: 23.943662938603104
```

正如我们从图中可以看到，数据遵循一条曲线而不是一条直线。为了捕捉这种非线性，我们可以引入非线性特征。我们在回归模型中引入一个多项式项$\text{hp}^2$。模型现在采用以下形式：

$$\hat{y} = \theta_0 + \theta_1 (\text{hp}) + \theta_2 (\text{hp}^2)$$

$$\hat{y} = \theta_0 + \theta_1 \phi_1 + \theta_2 \phi_2$$

我们如何拟合具有非线性特征的模型？我们可以直接使用与之前完全相同的技巧：普通最小二乘、梯度下降或`sklearn`。这是因为我们的新模型仍然是一个线性模型。尽管它包含非线性特征，但相对于模型参数来说，它仍是线性的。我们之前关于拟合模型的所有工作都是在假设我们正在处理线性模型的情况下完成的。由于我们的新模型仍然是线性的，我们可以应用现有的方法来确定最优参数。

```python
# Add a hp^2 feature to the design matrix
X = vehicles[["hp"]].with_columns((pl.col("hp") ** 2).alias("hp^2"))

# Use sklearn to fit the model
hp2_model = lm.LinearRegression()
hp2_model.fit(X, Y)
hp2_model_predictions = hp2_model.predict(X)

sns.scatterplot(data=vehicles, x="hp", y="mpg")
plt.plot(vehicles["hp"], hp2_model_predictions, c="tab:red");

print(f"MSE of model with (hp^2) feature: {((Y - hp2_model_predictions)**2).mean()}")
```

```
MSE of model with (hp^2) feature: 18.98476890761722
```

看起来好多了！通过加入平方特征，我们能够捕捉到数据集的曲率。我们的模型现在是一个以数据为中心的抛物线。请注意，我们新模型的误差相比使用线性特征的原始模型已经减小了。

### 复杂度与过拟合

我们现在已经看到，特征工程让我们能够构建各种不同的特征来提升模型的性能。特别是，我们看到设计一个更复杂的特征（例如之前在 `vehicles` 数据中对 `hp` 进行平方）显著提高了模型捕捉非线性关系的能力。为了充分利用这一点，我们可能倾向于设计越来越复杂的特征。考虑以下三个模型，每个模型都是不同阶次（每个模型的最大指数幂）：

* 阶次为 2 的模型：$\hat{y} = \theta_0 + \theta_1 (\text{hp}) + \theta_2 (\text{hp}^2)$
* 阶次为 3 的模型：$\hat{y} = \theta_0 + \theta_1 (\text{hp}) + \theta_2 (\text{hp}^2) + \theta_3 (\text{hp}^3)$
* 阶次为 4 的模型：$\hat{y} = \theta_0 + \theta_1 (\text{hp}) + \theta_2 (\text{hp}^2) + \theta_3 (\text{hp}^3) + \theta_4 (\text{hp}^4)$

![Three different plots with different numbers of polynomial terms.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/degree_comparison.png)

正如我们在上面的图表中可以看到，随着每个额外的多项式项的添加，均方误差（MSE）持续下降。为了进一步可视化，让我们绘制从复杂度 0 到 7 的模型变化：

![Comparison of plots with different numbers of polynomial terms.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/degree_comparison2.png)

当我们使用模型对用于拟合模型的相同数据进行预测时，我们发现均方误差（MSE）随着每个附加的多项式项而减少（随着模型变得更加复杂）。**训练误差**是模型在从用于训练目的的相同数据生成预测时的误差。我们可以得出结论，随着模型复杂度的增加，训练误差会下降。

![Conceptual plotting of training error. As model complexity increases, training error decreases.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/train_error.png)

这看起来像是好消息——当在**训练数据**上工作时，我们可以通过设计越来越复杂的模型来提高模型性能。

> **提示 — 数学事实：多项式次数**
> 给定 $N$ 个具有不同 x 值的数据点，我们总能找到一个 $N-1$ 次多项式穿过所有这些点。
>
> 例如，对于包含 5 个数据点的数据集，总是存在一条 4 次多项式曲线可以完美拟合它：
>
> ![三个各包含五个数据点的不同数据集，每个数据集都被一条 4 次多项式曲线完美拟合。](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/perfect_poly_fits.png)

然而，高模型复杂性会带来自身的问题。当构建上述 `vehicles` 模型时，我们在*整个*数据集上训练模型，然后对同一数据集评估其性能。在现实中，我们很可能训练模型从总体中抽取的*样本*，然后使用它对训练期间未遇到过的数据进行预测。

让我们通过一个更现实的例子来解释。假设我们给出一个只有 6 个数据点的训练数据集，并希望训练一个模型来对*不同*的一组点进行预测。我们可能会被诱惑制作一个高度复杂的模型（例如次数为 5），特别是因为它在训练数据上做出完美预测，如左侧所示。然而，如右侧图所示，该模型在总体余下的部分上表现*糟糕*！

![On the left is the six datapoints with a perfectly fit curve. On the right, the rest of the population is shown and it is clear that the curve does not fit the population.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/complex.png)

这种现象被称为**过拟合**。该模型实际上只是记住了拟合时遇到的训练数据，进而无法很好地对训练期间未遇到的数据进行**泛化**。这是一个问题：我们想要能泛化到“未见”数据的模型。

此外，由于复杂模型对用于训练的特定数据集敏感，它们具有较高的**方差**。具有高方差的模型在不同数据集上训练时会更剧烈地变化。回到上面的例子中，我们可以发现我们的五次多项式模型在对来自 `vehicles` 的不同 6 个点的样本进行拟合时会不稳定。

![Three different resamples from the above population.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/resamples.png)

我们现在面临一个困境：我们知道通过增加模型复杂度可以**降低训练误差**，但过于复杂的模型泛化效果不好。这是由于这些过于复杂的模型由于**高方差**无法应用于新数据集。

![Illustration of underfitting and overfitting.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/bvt2.png)

我们可以看到模型复杂度存在明显的权衡。随着模型复杂度的增加，模型在训练数据上的误差会减小。同时，模型的方差往往会增加。

我们的启示是：我们需要在模型复杂度中取得平衡；我们想要能泛化到“未见”数据的模型。过于简单的模型无法捕捉我们感兴趣变量之间的关键关系；过于复杂的模型有**过拟合**的风险。

这就提出了一个问题：我们如何控制模型的复杂度？敬请期待第 18 讲关于交叉验证和正则化的内容！
