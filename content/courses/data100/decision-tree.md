> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — Learning Outcomes**
> :class: dropdown
> - 理解如何生成决策树
> - 使用 `sklearn` 实现决策树
> - 理解改进决策树的方法，包括随机森林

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

## Multi-class Classification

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

`> **dropdown — Click to see the code**

> ```python
> from matplotlib.colors import ListedColormap
> sns_cmap = ListedColormap(np.array(sns.color_palette())[0:3, :])
>
> xx, yy = np.meshgrid(np.arange(0, 7, 0.02),
>                      np.arange(0, 2.8, 0.02))
>
> Z_string = logistic_regression_model.predict(np.c_[xx.ravel(), yy.ravel()])
> categories, Z_int = np.unique(Z_string, return_inverse=True)
> Z_int = Z_int 
> Z_int = Z_int.reshape(xx.shape)
> cs = plt.contourf(xx, yy, Z_int, cmap=sns_cmap)
> sns.scatterplot(data = iris_data, x = "petal_length", y="petal_width", hue="species")
> plt.xlim(0, 7);
> plt.ylim(0, 2.8);

````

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

It turns out there are other (arguably) better models to use when it comes to multi-class classification.

In Data 100 so far, we've been talking about linear models. In Linear regression, the output is the weighted sum of the features. In logistic regression, the output is $\sigma$(the weighted sum of the features). 

Today, we are going into the territory of non-linear models. There are many non-linear models, decision tree is one of them.

## Decision Trees, conceptually

A decision tree is simply a tree of questions that must be answered in a sequence to yield a predicted classification. For example, below is a classifier for animals. It starts by asking how many legs the animal has. If the answer is no, we immediately say snake. If the answer is four, the model is not quite sure, so we must ask an additional question: does it purr?  If the answer is yes, the animal is a cat; and if the answer is no, the animal is a dog. The other possibility is that the number of legs was two, in that case we have up to two additional questions we may need to ask before eventually deciding if it is a kangaroo, human, or parrot. Obviously this decision tree does not cover all animals. In principle, with the right sequence of questions, we could build a giant decision tree that could differentiate a vast number of animals.

> **image — images/animal_tree.png**
> :alt: Example of a decision tree
> :width: 600

For our iris dataset, we can come up with a decision tree just by looking at the points. It's important to note in the following decision tree we use multiple features in a single node to make the tree simpler, but in reality decision tree will only make a split based on one feature at a time. We will see an example of an actual decision tree in the next section.

> **image — images/manual_tree.png**
> :alt: Example of a decision tree on the iris data
> :width: 600

Just by looking at the tree, it seems we reached 100% accuracy on this dataset. However, this should call for some concerns about potential overfitting.

### Decision Trees in `sklearn`

We can implement a decision tree easily using `sklearn`. Like other models we've been working with in this class so far, we would create an instance of the model, fit it on our training data, and use it to make predictions.

```python
from sklearn import tree
decision_tree_model = tree.DecisionTreeClassifier(criterion='entropy')
decision_tree_model = decision_tree_model.fit(iris_data[["petal_length", "petal_width"]], iris_data["species"])
```

You might noticed that we specified `criterion = 'entropy'` when instantiating the model. We will talk more about "entropy" in a later section.

We can use the fitted decision tree model to predict four random points in our original data:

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

We can also visualize how the decision tree is constructed using a package called `GraphViz`.

```python
import graphviz
dot_data = tree.export_graphviz(decision_tree_model, out_file=None, 
                      feature_names=["petal_length", "petal_width"],  
                      class_names=["setosa", "versicolor", "virginica"],  
                      filled=True, rounded=True)  
graph = graphviz.Source(dot_data)
graph
```

In each box/node, we see:

- The decision rule applied to that node.
- The entropy at that node (more later).
- The number of samples that remain after applying all of the rules above this node.
- The number of samples that remain in each class.
- The most likely class. If there is a tie, this is the class that comes first.

This visualization allows us to see exactly how the decision tree classifies each point. For example, if the `petal_length` of an iris flower is less than or equal to 1.75, we would classify it as `setosa`.

Like with the logistic regression model earlier, we can visualize the decision boundary of this tree.

`> **dropdown — Click to see the code**
> :open: falsepython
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

````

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

### Evaluating Tree Accuracy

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

> **figure — images/problematic_node.png**
> ---
> width: 300px
> name: problematic-node
> alt: 决策树失败的节点
> ---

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

### Overfitting Tree Example

让我们看一个决策树明显过拟合的例子。

不使用`petal`测量值，让我们用`sepal`测量值来训练决策树。下面是数据集的散点图，显示了`sepal`测量值。我们可以看到，维吉尼卡与维吉尼卡相比，维吉尼卡与维吉尼卡的纠缠更严重，这与使用`petal`测量值的图相比。

```python
sns.scatterplot(data = iris_data, x = "sepal_length", y="sepal_width", hue="species", legend=True);
```

使用这两个特征拟合的决策树非常复杂，如下所示的可视化图表。我们可以看到，该树采用了一些极端具体的决策规则，试图完美地捕捉数据集中每个细节。

`> **dropdown — Click to see the code**

> :open: falsepython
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

````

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

`> **dropdown — Click to see the code**

> :open: falsepython
dot_data = tree.export_graphviz(sepal_decision_tree_model, out_file=None, 
                      feature_names=["sepal_length", "sepal_width"],  
                      class_names=["setosa", "versicolor", "virginica"],  
                      filled=True, rounded=True)  
graph2 = graphviz.Source(dot_data)
graph2

```

````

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

## Decision Tree Generation Algorithm

要了解决策树是如何工作的，我们首先需要定义一些新的度量指标。

### Entropy

设 $p_C$ 是节点中属于类 $C$ 的数据点的比例。例如，在我们之前看到的决策树顶部的那个节点，有 38 个山鸢尾、37 个杂色鸢尾和 35 个维吉尼亚鸢尾。所以 

$$
\begin{align*}
&p_0 = 38/110 \approx 0.35\\
&p_1 = 37/110 \approx 0.34\\
&p_2 = 35/110 \approx 0.32.
\end{align*}
$$

有了这个，节点的 **熵** $S$ 定义为

$$
\Large
S = -\sum_{C}p_C \log_{2}(p_C).
$$

注意我们在这里使用的是以 2 为底的 $\log$。这是我们在课程中唯一使用这种特定 $\log$ 的地方；其他地方 $\log$ 的底数都是 $e$。

“熵”这个术语来源于信息理论，它衡量了一个系统“不可预测”或“混乱”的程度。熵越大，节点就越不可预测。具体而言，

- 一个所有数据都属于同一类的节点具有零熵。
    - $−1 \log_2⁡ 1 = 0$ bits。
- 一个数据在两个类别之间均匀分布的节点具有熵 1。
    - $−0.5 \log_2⁡ 0.5 − 0.5 \log_2⁡ 0.5 = 1$ bit。
- 一个数据在三个类别之间均匀分布的节点具有熵 1.58。
    - $3 × (−0.33 \log_2⁡ 0.33) = 1.58$ bits。
- 一个数据均匀分布在 C 个类别中的节点具有熵 $\log_2 C$。
    - $C × (−1/C \log_2⁡ 1/C) = −\log_2⁡ 1/C = \log_2⁡ C$ bits。

### Generating Trees with Entropy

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

> **警告 — 决策树生成算法**
>
> - 所有数据都始于根节点
> - 重复以下操作直到每个节点都是“纯”或“不可拆分”的：
>     - 选择最佳特征 $x$ 和最佳拆分值 $\beta$，使得拆分结果的加权熵最小，例如 $x$ = `petal_width`， $\beta = 0.8$ 的损失为 $0.66$
>     - 将数据拆分为两个节点，一个是 $x \leq \beta$，另一个是 $x > \beta$。
>

我们如何理解“纯”或“不可拆分”？

- 仅包含一个类别的样本的节点称为“**纯**”节点。
- 具有来自不同类别的重叠数据点且因此无法拆分的节点称为“**不可拆分**”。我们在第一个决策树示例中看到了这一点，该决策树使用 `petal_length` 和 `petal_width` 拟合。

## Avoiding Overfitting

现在我们了解了决策树的工作原理，让我们关注过拟合问题，并讨论使用决策树避免或减少过拟合的方法。

### Restricting Tree Complexity

使用我们的算法构建的“完全成熟”决策树有过拟合的风险。在线性模型中，我们引入了“正则化”的概念。然而，正则化在决策树上下文中没有意义，因为决策树没有起权重作用的参数，所以我们无法使用 L1 或 L2 正则化。我们必须想出新的想法。

第一个类别想法是不允许完全成熟的树。

#### Preventing Growth

由于决策树倾向于提出极端具体的规则以完美拟合训练数据，我们可以设置一个或多个特殊规则来防止树完全生长。

这种做法的例子包括：

- 不要对样本小于 1% 的节点进行拆分。
    - 在 `sklearn` 中，这个超参数名为“`min_samples_split`”
- 不要允许树中节点深度超过 7 层。
    - 在 `sklearn` 中，这个超参数名为“`max_depth`”

#### Pruning

另一种方法是允许树在拟合时完全生长，然后剪掉树上不那么有用的分支。在剪枝树的过程中，我们通常寻找仅影响小部分数据点的规则。

修剪树木有多种方法。其中一种方法是使用验证集来判断保留给定分支是否有价值。具体而言，我们在验证集上运行模型两次：一次保留分支，另一次用分支最常见的预测替代分支。如果验证误差没有显著变化或几乎没有影响，我们就删除该分裂。这一想法在于，该分裂在未见数据上并没有多大用处。

回想一下，当节点中包含来自不同类别的多个样本时，`predict` 方法会简单地返回最常见的类，而 `predict_proba` 方法会返回属于每个类的样本比例。

### Random Forest

正如我们之前所见，一个完全生长的决策树几乎总是会过度拟合数据。它具有低模型偏差，但高模型方差。换句话说，数据集中的小变化会导致非常不同的决策树。例如，以下两个模型是在同一数据的不同子集上训练的。我们可以看到它们的结果非常不同。

> **image — images/two_trees.png**
> :alt: Two trees fitted on different subset of the same dataset
> :width: 400

随机森林的思想是利用这种方差：构建许多决策树，并取多数投票。

要使用训练数据构建多个决策树，我们使用老朋友自助法。具体来说，这种方法被称为“**bagging**”，代表 Bootstrap Aggregating。在 bagging 中，我们

- 生成训练数据的自助重采样。
- 为每个重采样拟合一个模型。
- 使用每个小模型的平均预测构建最终模型。

然而，bagging 通常不足以减少模型的方差。在许多情况下，不同的决策树最终看起来非常相似，因此会做出相似的预测。所得的模型仍然具有低偏差和高方差。

为了改进 bagging，我们通过在每次拆分时仅使用 $m$ 特征的 **随机子集** 再增加一层随机性。通常我们使用 $m = \sqrt{p}$ 用于决策树分类器，其中 $p$ 是特征的总数。

算法将创建独立的树木，每个树木都以不同的方式过拟合。然后希望通过聚合，总体森林具有低方差。

让我们通过以下方式总结上述内容，即随机森林算法：

> **警告 — 随机森林算法**
>
> - 引导训练数据 $T$ 次。对于每次重采样，通过执行以下操作拟合决策树：
>     - 从一个节点中的数据开始。重复以下操作直到所有节点都是*纯净*或*不可分割*的：
>         - 选择一个不纯净的节点
>         - 选择 $m$ 特征的随机子集。选择最佳特征 $x$ 和最佳拆分值 $\beta$，使得结果拆分的加权熵最小化
>         - 将数据拆分为两个节点，一个是 $x \leq \beta$，另一个是 $x > \beta$
> - 进行预测时，让 $T$ 个决策树给出其预测并进行多数投票。

请注意，算法中有两个超参数：$T$ 和 $m$。要选取最佳值，我们可以使用验证或交叉验证。

在本节中，我们讨论了三种解决决策树过拟合问题的方法：阻止增长、剪枝和随机森林。这些想法通常是“启发式”的，这意味着它们无法证明是最优的或数学上最优的。相反，它们是某些人认为听起来不错、实施后在实践中令人满意地工作的想法。

## Summary and Context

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
