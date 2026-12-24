> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — 学习目标**
> - 理解如何生成决策树
> - 使用 `sklearn` 实现决策树
> - 了解改进决策树的方法，包括随机森林

```python
import seaborn as sns
import pandas as pd
sns.set(font_scale=1.5)
import matplotlib.pyplot as plt
import numpy as np
from sklearn import linear_model
from sklearn.metrics import mean_squared_error
from sklearn.metrics import mean_absolute_error
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.preprocessing import StandardScaler

from sklearn.pipeline import Pipeline

import warnings
warnings.filterwarnings("ignore")
```

在数据科学生命周期的第二次传递中，我们介绍了数据处理和探索性数据分析的新工具。现在让我们把注意力转向建模。今天，我们将介绍一种称为决策树的新模型。

## 多分类

在关于逻辑回归的讨论中，我们主要关注的是“二分类”任务，我们试图区分两个类别的标签（例如，“垃圾邮件”或“非垃圾邮件”）。然而，在现实生活中，我们经常有多类标签。例如，上周我们处理过的 Fashion-MNIST 数据集具有多种服装物品类别。我们如何对这种类型的数据进行分类？

作为一个例子，让我们考虑一个关于鸢尾花的数据集。该数据集由来自 3 种不同物种的 150 个花朵测量值组成：山鸢尾、杂色鸢尾和维吉尼亚鸢尾。对于每个物种，我们有花朵的 `“petal length”`、`“petal width”`、`“sepal length”` 和 `“sepal width”` 的测量值。

```python
iris_data = pd.read_csv("data/iris.csv")
iris_data.sample(5)
```

```
     sepal_length  sepal_width  petal_length  petal_width     species
88            5.6          3.0           4.1          1.3  versicolor
41            4.5          2.3           1.3          0.3      setosa
119           6.0          2.2           5.0          1.5   virginica
25            5.0          3.0           1.6          0.2      setosa
18            5.7          3.8           1.7          0.3      setosa
```

今天的目的是使用这四个测量值来尝试预测鸢尾花的`species`。

让我们看看如何使用逻辑回归来分类这个具有三类的数据集。为此，我们将使用花瓣测量值：`petal_length` 和 `petal_width`：

```python
from sklearn.linear_model import LogisticRegression
logistic_regression_model = LogisticRegression(multi_class = 'ovr')
logistic_regression_model = logistic_regression_model.fit(iris_data[["petal_length", "petal_width"]], 
                                                          iris_data["species"])
```

注意在构造分类器时，我们指定了`multi_class = 'ovr'`。

`ovr` 意思是“one-vs.-rest”，意味着`sklearn`训练了三个逻辑回归二分类器：

- 分类器 1：Setosa 或否。
- 分类器 2：Versicolor 或否。
- 分类器 3：Virginica 或否。

然后`model.predict()`函数将输出返回最高概率的分类器：

```python
logistic_regression_model.predict([[1.4, 0.2]])
```

```
array(['setosa'], dtype=object)
```

我们还可以可视化这个分类器的决策边界。正如我们所看到的，这三个分类器中每个仍然具有线性决策边界，但现在有三条线而不是一条。

<details>
<summary>点击查看代码</summary>

```python
from matplotlib.colors import ListedColormap
sns_cmap = ListedColormap(np.array(sns.color_palette())[0:3, :])

xx, yy = np.meshgrid(np.arange(0, 7, 0.02),
                     np.arange(0, 2.8, 0.02))

Z_string = logistic_regression_model.predict(np.c_[xx.ravel(), yy.ravel()])
categories, Z_int = np.unique(Z_string, return_inverse=True)
Z_int = Z_int 
Z_int = Z_int.reshape(xx.shape)
cs = plt.contourf(xx, yy, Z_int, cmap=sns_cmap)
sns.scatterplot(data = iris_data, x = "petal_length", y="petal_width", hue="species")
plt.xlim(0, 7);
plt.ylim(0, 2.8);
```

</details>

```python
from matplotlib.colors import ListedColormap
sns_cmap = ListedColormap(np.array(sns.color_palette())[0:3, :])

xx, yy = np.meshgrid(np.arange(0, 7, 0.02),
                     np.arange(0, 2.8, 0.02))

Z_string = logistic_regression_model.predict(np.c_[xx.ravel(), yy.ravel()])
categories, Z_int = np.unique(Z_string, return_inverse=True)
Z_int = Z_int 
Z_int = Z_int.reshape(xx.shape)
cs = plt.contourf(xx, yy, Z_int, cmap=sns_cmap)
sns.scatterplot(data = iris_data, x = "petal_length", y="petal_width", hue="species")
plt.xlim(0, 7);
plt.ylim(0, 2.8);
```

事实证明，在进行多分类时，还有其他（可以说更好的）模型可供使用。

在 Data 100 迄今为止的内容中，我们一直在讨论线性模型。在线性回归中，输出是特征的加权和；在逻辑回归中，输出是 $\sigma$(特征的加权和)。

今天，我们将进入非线性模型的领域。非线性模型有很多种，决策树就是其中之一。

## 决策树的概念

决策树本质上就是一棵由按顺序回答的问题组成的树，最终得出预测的分类结果。例如，下面是一个动物分类器。它首先询问这种动物有几条腿。如果答案是没有，我们立即判断它是蛇。如果答案是四条，模型还不够确定，因此必须再问一个问题：它会发出呼噜声吗？如果答案是肯定的，这种动物就是猫；如果是否定的，就是狗。另一种可能是腿的数量为两条，在这种情况下，我们最多还需要再问两个问题，才能最终判断它是袋鼠、人类还是鹦鹉。显然，这棵决策树并没有涵盖所有动物。原则上，只要有合适的问题序列，我们就能构建一棵庞大的决策树来区分各种各样的动物。

![Example of a decision tree](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_decision_tree/images/animal_tree.png)

对于我们的鸢尾花（iris）数据集，我们仅通过观察数据点就能构造出一棵决策树。需要注意的是，在下面的决策树中，我们在单个节点中使用了多个特征以使树更简洁，但在实际中，决策树每次只会基于一个特征进行划分。我们将在下一节看到实际决策树的示例。

![Example of a decision tree on the iris data](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_decision_tree/images/manual_tree.png)

单从这棵树来看，我们似乎在这个数据集上达到了 100% 的准确率。然而，这也应该引起我们对潜在过拟合问题的担忧。

### 在 `sklearn` 中使用决策树

我们可以使用 `sklearn` 轻松实现决策树。与我们在这门课中至今使用过的其他模型一样，我们会先创建一个模型实例，在训练数据上拟合它，然后用它进行预测。

```python
from sklearn import tree
decision_tree_model = tree.DecisionTreeClassifier(criterion='entropy')
decision_tree_model = decision_tree_model.fit(iris_data[["petal_length", "petal_width"]], iris_data["species"])
```

你可能注意到了，我们在实例化模型时指定了 `criterion = 'entropy'`。我们将在后面的章节中详细介绍“熵”（entropy）。

我们可以使用拟合好的决策树模型来预测原始数据中的四个随机数据点：

```python
four_random_rows = iris_data.sample(4)
four_random_rows
```

```
     sepal_length  sepal_width  petal_length  petal_width     species
15            5.7          4.4           1.5          0.4      setosa
0             5.1          3.5           1.4          0.2      setosa
112           6.8          3.0           5.5          2.1   virginica
86            6.7          3.1           4.7          1.5  versicolor
```

```python
decision_tree_model.predict(four_random_rows[["petal_length", "petal_width"]])
```

```
array(['setosa', 'setosa', 'virginica', 'versicolor'], dtype=object)
```

我们还可以使用一个名为 `GraphViz` 的包来可视化决策树的构建过程。

```python
import graphviz
dot_data = tree.export_graphviz(decision_tree_model, out_file=None, 
                      feature_names=["petal_length", "petal_width"],  
                      class_names=["setosa", "versicolor", "virginica"],  
                      filled=True, rounded=True)  
graph = graphviz.Source(dot_data)
graph
```

在每个方框/节点中，我们可以看到：

- 应用于该节点的决策规则。
- 该节点的熵（稍后详述）。
- 应用该节点以上所有规则后剩余的样本数量。
- 各个类别中剩余的样本数量。
- 最可能的类别。如果出现平局，则取排在最前面的类别。

这种可视化让我们可以清楚地看到决策树是如何对每个点进行分类的。例如，如果一朵鸢尾花的 `petal_length` 小于或等于 1.75，我们就会将其分类为 `setosa`。

与之前的逻辑回归模型一样，我们可以可视化这棵树的决策边界。

<details>
<summary>点击查看代码</summary>

```python
sns_cmap = ListedColormap(np.array(sns.color_palette())[0:3, :])

xx, yy = np.meshgrid(np.arange(0, 7, 0.02),
                     np.arange(0, 2.8, 0.02))

Z_string = decision_tree_model.predict(np.c_[xx.ravel(), yy.ravel()])
categories, Z_int = np.unique(Z_string, return_inverse=True)
Z_int = Z_int 
Z_int = Z_int.reshape(xx.shape)
cs = plt.contourf(xx, yy, Z_int, cmap=sns_cmap)
sns.scatterplot(data = iris_data, x = "petal_length", y="petal_width", hue="species");
```

</details>

```python
from matplotlib.colors import ListedColormap
sns_cmap = ListedColormap(np.array(sns.color_palette())[0:3, :])

xx, yy = np.meshgrid(np.arange(0, 7, 0.02),
                     np.arange(0, 2.8, 0.02))

Z_string = decision_tree_model.predict(np.c_[xx.ravel(), yy.ravel()])
categories, Z_int = np.unique(Z_string, return_inverse=True)
Z_int = Z_int 
Z_int = Z_int.reshape(xx.shape)
cs = plt.contourf(xx, yy, Z_int, cmap=sns_cmap)
sns.scatterplot(data = iris_data, x = "petal_length", y="petal_width", hue="species");
```

决策树具有非线性边界，并显示出100%准确率。但我们实际上获得了100%准确率吗？让我们检查一下！

### 评估树的准确率

要获得决策树的准确率，我们使用`sklearn`中实现的`accuracy_score`方法。

```python
from sklearn.metrics import accuracy_score
predictions = decision_tree_model.predict(iris_data[["petal_length", "petal_width"]])
accuracy_score(predictions, iris_data["species"])
```

```
0.9933333333333333
```

嗯，看起来我们没有在数据集上获得完美的准确率。发生了什么？

要理解原因，让我们回顾一下早期的决策树。特别是，让我们看一个特定的节点，放大了右侧。

![A node where decision tree failed](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_decision_tree/images/problematic_node.png)

看起来这个节点还有三个样本尚未分类，1个是山鸢尾，2个是维吉尼亚，但决策树在此停止，没有进一步分裂。这导致我们错误地将一个山鸢尾分类了。

为什么决策树停止了？让我们通过决策树来检查这三个点。

```python
iris_data[(iris_data["petal_length"]> 2.45)&(iris_data["petal_width"]> 1.75)&(iris_data["petal_length"]<=4.85)]
```

```
     sepal_length  sepal_width  petal_length  petal_width     species
70            5.9          3.2           4.8          1.8  versicolor
126           6.2          2.8           4.8          1.8   virginica
138           6.0          3.0           4.8          1.8   virginica
```

事实证明，因为我们只用`petal_length`和`petal_width`拟合了决策树，而这三个点在`petal_length`和`petal_width`上的测量值完全相同，决策树无法给出区分这些数据点的决策规则！

一般来说，决策树（在无限制的情况下）在训练数据上的准确率总是100%，**除了**存在来自不同类别的样本且特征完全相同的情况。例如，如果上面的维吉尼卡的`petal_length`是4.8001，那么训练准确率将达到100%。

再一次，这种追求完美准确率的倾向应该让我们担忧过拟合。由于试图完美拟合训练数据，决策树模型对新数据点极其敏感，因此具有高方差。

### 决策树过拟合示例

让我们看一个决策树明显过拟合的例子。

不使用`petal`测量值，让我们用`sepal`测量值来训练决策树。下面是数据集的散点图，显示了`sepal`测量值。我们可以看到，维吉尼卡与维吉尼卡相比，维吉尼卡与维吉尼卡的纠缠更严重，这与使用`petal`测量值的图相比。

```python
sns.scatterplot(data = iris_data, x = "sepal_length", y="sepal_width", hue="species", legend=True);
```

使用这两个特征拟合的决策树非常复杂，如下所示的可视化图表。我们可以看到，该树采用了一些极端具体的决策规则，试图完美地捕捉数据集中每个细节。

<details>
<summary>点击查看代码</summary>

```python
sepal_decision_tree_model = tree.DecisionTreeClassifier(criterion="entropy")
sepal_decision_tree_model = decision_tree_model.fit(iris_data[["sepal_length", "sepal_width"]], iris_data["species"])
sns_cmap = ListedColormap(np.array(sns.color_palette())[0:3, :])

xx, yy = np.meshgrid(np.arange(4, 8, 0.02),
                     np.arange(1.9, 4.5, 0.02))

Z_string = sepal_decision_tree_model.predict(np.c_[xx.ravel(), yy.ravel()])
categories, Z_int = np.unique(Z_string, return_inverse=True)
Z_int = Z_int 
Z_int = Z_int.reshape(xx.shape)
cs = plt.contourf(xx, yy, Z_int, cmap=sns_cmap)
sns.scatterplot(data = iris_data, x = "sepal_length", y="sepal_width", hue="species", legend=False);
```

</details>

```python
sepal_decision_tree_model = tree.DecisionTreeClassifier(criterion="entropy")
sepal_decision_tree_model = decision_tree_model.fit(iris_data[["sepal_length", "sepal_width"]], iris_data["species"])
sns_cmap = ListedColormap(np.array(sns.color_palette())[0:3, :])

xx, yy = np.meshgrid(np.arange(4, 8, 0.02),
                     np.arange(1.9, 4.5, 0.02))

Z_string = sepal_decision_tree_model.predict(np.c_[xx.ravel(), yy.ravel()])
categories, Z_int = np.unique(Z_string, return_inverse=True)
Z_int = Z_int 
Z_int = Z_int.reshape(xx.shape)
cs = plt.contourf(xx, yy, Z_int, cmap=sns_cmap)
sns.scatterplot(data = iris_data, x = "sepal_length", y="sepal_width", hue="species", legend=False);
```

我们可以看到实际的树看起来非常复杂。

<details>
<summary>点击查看代码</summary>

```python
dot_data = tree.export_graphviz(sepal_decision_tree_model, out_file=None, 
                      feature_names=["sepal_length", "sepal_width"],  
                      class_names=["setosa", "versicolor", "virginica"],  
                      filled=True, rounded=True)  
graph2 = graphviz.Source(dot_data)
graph2
```

</details>

```python
dot_data = tree.export_graphviz(sepal_decision_tree_model, out_file=None, 
                      feature_names=["sepal_length", "sepal_width"],  
                      class_names=["setosa", "versicolor", "virginica"],  
                      filled=True, rounded=True)  
graph2 = graphviz.Source(dot_data)
from IPython.display import HTML
HTML(graph2._repr_image_svg_xml())
```

```
<IPython.core.display.HTML object>
```

如果我们留出验证集并检查此决策树在验证集上的准确率，我们将获得大约0.65。这表明我们正在过拟合。

这是怎么发生的？有没有办法减少过拟合？为了理解这一点，我们首先需要了解决策树是如何算法上生成的。

## 决策树生成算法

要了解决策树是如何工作的，我们首先需要定义一些新的度量指标。

### 熵

设 $p_C$ 是节点中属于类 $C$ 的数据点的比例。例如，在我们之前看到的决策树顶部的那个节点，有 38 个山鸢尾、37 个杂色鸢尾和 35 个维吉尼亚鸢尾。所以

$$
\begin{aligned}
&p_0 = 38/110 \approx 0.35\\
&p_1 = 37/110 \approx 0.34\\
&p_2 = 35/110 \approx 0.32.
\end{aligned}
$$

有了这个，节点的 **熵** $S$ 定义为

$$
\Large
S = -\sum_{C}p_C \log_{2}(p_C).
$$

注意我们在这里使用的是以 2 为底的 $\log$。这是我们在课程中唯一使用这种特定 $\log$ 的地方；其他地方 $\log$ 的底数都是 $e$。

“熵”这个术语来源于信息理论，它衡量了一个系统“不可预测”或“混乱”的程度。熵越大，节点就越不可预测。具体而言，

- 所有数据都属于同一类别的节点，其熵为零。
    - $−1 \log_2 1 = 0$ 比特。
- 数据在两个类别之间均匀分布的节点，其熵为 1。
    - $−0.5 \log_2 0.5 − 0.5 \log_2 0.5 = 1$ 比特。
- 数据在 3 个类别之间均匀分布的节点，其熵为 1.58。
    - $3 × (−0.33 \log_2 0.33) = 1.58$ 比特。
- 数据均匀分布到 C 个类别中的节点，其熵为 $\log_2 C$。
    - $C × (−1/C \log_2 1/C) = −\log_2 1/C = \log_2 C$ 比特。

### 使用熵生成决策树

我们如何使用熵来生成决策树？

决策树由许多不同的*分裂*组成，因此要生成一棵树，我们需要能够根据一个节点生成最优分裂。为了衡量分裂的好坏，我们使用**加权熵**。

假设给定的分裂产生了两个节点 $X$ 和 $Y$，分别包含 $N_1$ 和 $N_2$ 个样本。该分裂的损失（或**加权熵**）为：

$$
\Large
L = \frac{N_{1} S(X) + N_{2} S(Y)}{N_{1} + N_{2}}
$$

其中 $S(X)$ 和 $S(Y)$ 分别是节点 $X$ 和 $Y$ 的熵。

直观上，拆分的加权熵衡量拆分结果的不确定性。我们希望生成节点尽可能可预测，因此需要最小化加权熵。在决策树中，我们通过尝试不同的特征组合和拆分值来最小化拆分的加权熵。

现在我们具备生成决策树算法所需的一切。

> **warning — 决策树生成算法**
> - 所有数据最初都位于根节点中
> - 重复以下步骤，直到每个节点要么是*纯的*（pure），要么是*不可再分的*（unsplittable）：
>     - 选择*最佳特征* $x$ 和*最佳划分值* $\beta$，使得划分后得到的**加权熵**最小化，例如 $x$ = `petal_width`、$\beta = 0.8$ 时的损失为 $0.66$
>     - 将数据划分为两个节点，一个满足 $x \leq \beta$，另一个满足 $x > \beta$。

我们如何理解“纯”或“不可拆分”？

- 仅包含一个类别的样本的节点称为“**纯**”节点。
- 具有来自不同类别的重叠数据点且因此无法拆分的节点称为“**不可拆分**”。我们在第一个决策树示例中看到了这一点，该决策树使用 `petal_length` 和 `petal_width` 拟合。

## 避免过拟合

现在我们了解了决策树的工作原理，让我们关注过拟合问题，并讨论使用决策树避免或减少过拟合的方法。

### 限制树的复杂度

使用我们的算法构建的“完全成熟”决策树有过拟合的风险。在线性模型中，我们引入了“正则化”的概念。然而，正则化在决策树上下文中没有意义，因为决策树没有起权重作用的参数，所以我们无法使用 L1 或 L2 正则化。我们必须想出新的想法。

第一个类别想法是不允许完全成熟的树。

#### 限制生长

由于决策树倾向于提出极端具体的规则以完美拟合训练数据，我们可以设置一个或多个特殊规则来防止树完全生长。

这种做法的例子包括：

- 不要对样本小于 1% 的节点进行拆分。
    - 在 `sklearn` 中，这个超参数名为“`min_samples_split`”
- 不要允许树中节点深度超过 7 层。
    - 在 `sklearn` 中，这个超参数名为“`max_depth`”

#### 剪枝

另一种方法是允许树在拟合时完全生长，然后剪掉树上不那么有用的分支。在剪枝树的过程中，我们通常寻找仅影响小部分数据点的规则。

修剪树木有多种方法。其中一种方法是使用验证集来判断保留给定分支是否有价值。具体而言，我们在验证集上运行模型两次：一次保留分支，另一次用分支最常见的预测替代分支。如果验证误差没有显著变化或几乎没有影响，我们就删除该分裂。这一想法在于，该分裂在未见数据上并没有多大用处。

回想一下，当节点中包含来自不同类别的多个样本时，`predict` 方法会简单地返回最常见的类，而 `predict_proba` 方法会返回属于每个类的样本比例。

### 随机森林

正如我们之前所见，一个完全生长的决策树几乎总是会过度拟合数据。它具有低模型偏差，但高模型方差。换句话说，数据集中的小变化会导致非常不同的决策树。例如，以下两个模型是在同一数据的不同子集上训练的。我们可以看到它们的结果非常不同。

![Two trees fitted on different subset of the same dataset](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_decision_tree/images/two_trees.png)

随机森林的思想是利用这种方差：构建许多决策树，并取多数投票。

要使用训练数据构建多个决策树，我们使用老朋友自助法。具体来说，这种方法被称为“**bagging**”，代表 Bootstrap Aggregating。在 bagging 中，我们

- 生成训练数据的自助重采样。
- 为每个重采样拟合一个模型。
- 使用每个小模型的平均预测构建最终模型。

然而，bagging 通常不足以减少模型的方差。在许多情况下，不同的决策树最终看起来非常相似，因此会做出相似的预测。所得的模型仍然具有低偏差和高方差。

为了改进 bagging，我们通过在每次拆分时仅使用 $m$ 特征的 **随机子集** 再增加一层随机性。通常我们使用 $m = \sqrt{p}$ 用于决策树分类器，其中 $p$ 是特征的总数。

算法将创建独立的树木，每个树木都以不同的方式过拟合。然后希望通过聚合，总体森林具有低方差。

让我们通过以下方式总结上述内容，即随机森林算法：

> **warning — 随机森林算法**
> - 对训练数据进行 $T$ 次自助重采样（Bootstrap）。对于每次重采样，按以下步骤拟合一棵决策树：
>     - 从所有数据都在同一个节点开始。重复以下步骤，直到所有节点都是*纯的*或*不可再分的*：
>         - 选择一个不纯的节点
>         - 随机选取包含 $m$ 个特征的子集。选择最佳特征 $x$ 和最佳划分值 $\beta$，使划分后得到的加权熵最小化
>         - 将数据划分为两个节点，一个满足 $x \leq \beta$，另一个满足 $x > \beta$
> - 在预测时，获取这 $T$ 棵决策树的预测结果，并采用多数投票（majority vote）决定最终预测。

请注意，算法中有两个超参数：$T$ 和 $m$。要选取最佳值，我们可以使用验证或交叉验证。

在本节中，我们讨论了三种解决决策树过拟合问题的方法：阻止增长、剪枝和随机森林。这些想法通常是“启发式”的，这意味着它们无法证明是最优的或数学上最优的。相反，它们是某些人认为听起来不错、实施后在实践中令人满意地工作的想法。

## 总结与背景

为了总结我们在本讲座中讨论的内容，决策树提供了一种替代逻辑回归的哲学：不是特征的加权和，我们使用一系列是/否问题。

决策树的一些优势包括：

- 它能够捕捉非线性关系（以过拟合为风险）。
- 其输出更具可解释性：我们确切知道树是如何做出决策的。然而，这对于随机森林来说并不成立。

决策树的一些缺点包括：

- 需要注意避免过拟合。
- 它不如某些线性模型那么数学上优雅（例如 OLS 和岭回归有简单的闭式解）。

在实践中，人们通常比决策树更频繁地使用随机森林，因为它们在一般情况下对未见数据表现得更好。随机森林还有以下优势：

- 通用性：既能进行回归也能进行分类。
- 对特征缩放和平移不变。
- 它可以执行自动特征选择。
- 它具有非线性的决策边界，而无需复杂的特征工程。
- 与其他非线性模型（例如多项式特征、决策树）相比，它较少过拟合。

随机森林是**集成方法**的例子，其中我们结合了许多简单模型的知识来构建一个复杂的模型。它也是使用引导法来降低模型方差的一个例子。
