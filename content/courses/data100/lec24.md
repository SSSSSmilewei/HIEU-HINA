> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

重要提示：必须在发布此页面之前为图像添加 alt 文本。

> **note — ## 学习目标**
> - 讨论数据集的维度以及降维策略
> - 推导并执行主成分分析（PCA）的步骤

到目前为止，在本课程中，我们专注于**监督学习**技术，这些技术创建了一个函数来将输入（特征）映射到带标签的输出。回归和分类是两个主要例子，其中回归的输出值是*定量的*，而分类的输出值是*分类的*。

今天，我们将介绍一种称为 PCA 的**无监督学习**技术。与监督学习不同，无监督学习应用于*无标签*的数据。因为我们有特征但没有标签，我们的目标是识别这些特征中的模式。主成分分析（PCA）是一种用于降维的线性技术，PCA 依赖于一种称为奇异值分解的线性代数算法，我们将在下一讲中更详细地讨论它。

## 可视化（再探）

可视化可以帮助我们识别数据集中的集群或模式，并可以给我们提供关于数据及其如何为模型清洗的直觉。对于这个演示，我们将回到第 19 讲中的 MPG 数据集，看看我们能将多特征的可视化推进到多远。

```python
import pandas as pd
import numpy as np
import scipy as sp
import plotly.express as px
import seaborn as sns
```

<details>
<summary>点击查看代码</summary>

```
mpg = sns.load_dataset("mpg").dropna()
mpg.head()
```

</details>

```python
mpg = sns.load_dataset("mpg").dropna()
mpg.head()
```

```
    mpg  cylinders  displacement  horsepower  weight  acceleration  \
0  18.0          8         307.0       130.0    3504          12.0   
1  15.0          8         350.0       165.0    3693          11.5   
2  18.0          8         318.0       150.0    3436          11.0   
3  16.0          8         304.0       150.0    3433          12.0   
4  17.0          8         302.0       140.0    3449          10.5   

   model_year origin                       name  
0          70    usa  chevrolet chevelle malibu  
1          70    usa          buick skylark 320  
2          70    usa         plymouth satellite  
3          70    usa              amc rebel sst  
4          70    usa                ford torino  
```

我们可以将一个特征绘制成直方图，以查看其分布。由于我们只绘制一个特征，我们将此视为一维图表。

<details>
<summary>点击查看代码</summary>

```python
px.histogram(mpg, x="displacement")
```

</details>

```python
px.histogram(mpg, x="displacement")
```

我们也可以可视化两个特征（二维散点图）：

<details>
<summary>点击查看代码</summary>

```python
px.scatter(mpg, x="displacement", y="horsepower")
```

</details>

```python
px.scatter(mpg, x="displacement", y="horsepower")
```

三个特征（三维散点图）：

<details>
<summary>点击查看代码</summary>

```python
fig = px.scatter_3d(mpg, x="displacement", y="horsepower", z="weight",
                    width=800, height=800)
fig.update_traces(marker=dict(size=3))
```

</details>

```python
fig = px.scatter_3d(mpg, x="displacement", y="horsepower", z="weight",
                    width=800, height=800)
fig.update_traces(marker=dict(size=3))
```

我们甚至可以通过三维散点图和色条将特征扩展到 4 个：

<details>
<summary>点击查看代码</summary>

```python
fig = px.scatter_3d(mpg, x="displacement", 
                    y="horsepower", 
                    z="weight", 
                    color="model_year",
                    width=800, height=800, 
                    opacity=.7)
fig.update_traces(marker=dict(size=5))
```

</details>

```python
fig = px.scatter_3d(mpg, x="displacement", 
                    y="horsepower", 
                    z="weight", 
                    color="model_year",
                    width=800, height=800, 
                    opacity=.7)
fig.update_traces(marker=dict(size=5))
```

如果我们让散点代表数据点的来源，那么可视化 5 个特征也是可能的。

<details>
<summary>点击查看代码</summary>

```python
fig = px.scatter_3d(mpg, x="displacement", 
                    y="horsepower", 
                    z="weight", 
                    color="model_year",
                    size="mpg",
                    symbol="origin",
                    width=900, height=800, 
                    opacity=.7)
# hide color scale legend on the plotly fig
fig.update_layout(coloraxis_showscale=False)
```

</details>

```python
fig = px.scatter_3d(mpg, x="displacement", 
                    y="horsepower", 
                    z="weight", 
                    color="model_year",
                    size="mpg",
                    symbol="origin",
                    width=900, height=800, 
                    opacity=.7)
# hide color scale legend on the plotly fig
fig.update_layout(coloraxis_showscale=False)
```

然而，将更多特征添加到可视化中会使我们的图表看起来杂乱无章且缺乏信息性，如果我们有大量特征，甚至可能根本无法做到。问题在于许多数据集都包含超过 5 个特征——甚至上百个。我们仍然可以可视化所有这些特征吗？

## 维度

假设我们有一个包含以下内容的样本集：

- $N$ 个观测值（数据点/行）
- $d$ 个属性（特征/列）

让我们用线性代数术语将此“重命名”，以便更清楚地表达我们的意思。使用线性代数，我们可以将我们的矩阵视为：

- $N$ 个 **点/行向量** 在 $d$-维空间中，
或者
- $d$ 个列向量 在 $N$-维空间中

样本集的**内在维度**是表示数据所需的最小维度集。在线性代数术语中，它是矩阵的**列空间的维度**，或者矩阵中线性无关列的数目；这也被称为矩阵的**秩**。

在下面的例子中，样本集1具有2个维度，因为它具有2个线性无关列。同样，样本集2具有3个维度，因为它具有3个线性无关列。

![Dataset dimensions.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/dataset_dims.png)

那么下面的数据集4呢？

![dataset4.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/dataset4.png)

它可能会让人想说它有4个维度，但`Weight (lbs)`列实际上只是`Weight (kg)`列的线性变换。因此，没有捕获到新的信息，我们的数据集矩阵的（列）秩为3！因此，尽管有4列，我们仍然说这个数据是3维的。

将重量列一起绘制可以揭示关键的视觉直觉。虽然两列列在视觉上以一条线跨越2D空间，但数据完全没有偏离那条单一的线。这意味着一个重量列是多余的！即使有选择覆盖整个2D空间，下面这些数据也没有。它就像没有这个维度一样，这就是为什么我们仍然不认为下面这些数据跨越超过1个维度。

![dataset3.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/dataset3.png)

当存在异常值时会发生什么？下面，我们在上面的数据集上添加了一个异常值点，只这一点就足以将矩阵的秩从1维改为2维。然而，数据仍然是*近似*1维的。

![dataset3_outlier.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/dataset3_outlier.png)

**降维** 通常是**原始数据的近似**，是通过**矩阵分解**通过**投影**数据到所需维度来实现的。在下面的例子中，我们的原始数据点（蓝色点）是2维的。如果我们想将它们投影到1维，有几种选择：投影到 $x$ 轴（左侧）、投影到 $y$ 轴（中间），或投影到一条 $mx + b$ 线（右侧）。投影后的数据点显示为红色。你认为哪种投影更好？我们如何计算呢？

![diff_reductions.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/diff_reductions.png)

一般来说，我们希望投影是原数据的*最佳近似*（右边的图）。换句话说，我们希望投影能*捕获原数据最多的方差*。在下一节，我们将看到这是如何计算的。

## 矩阵分解

一个用于降维的线性技术是**矩阵分解**，它与**矩阵乘法**密切相关。在本节中，我们将把我们的数据矩阵 $X$ 分解为一个低维矩阵 $Z$，当与 $W$ 相乘时，该低维矩阵*近似地恢复*原始数据。

![factorization.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/factorization.png)

首先，考虑下面的矩阵乘法示例：

![matmul.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/matmul.png)

* 对于表1，水果矩阵的每一行代表一碗水果；例如，第一碗/行有2个苹果、2个柠檬和2个蜜瓜。
* 对于表2，美元矩阵的每一列代表一家商店的水果价格；例如，第一家商店/列对苹果收费2美元，对柠檬收费1美元，对蜜瓜收费4美元。
* 输出是在每家商店的每碗水果的成本。

> **tip — 线性代数复习：矩阵乘法**
> 一般来说，有两种方式可以理解矩阵乘法：
>
> 1. 输出中的每个*数据点*是数据矩阵的一行与操作矩阵的一列之间的*点积*。在这个视角下，我们对数据执行了多个线性运算
>
> ![matmul2.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/matmul2.png)
>
> 2. 输出中的每一*列*都是基于变换矩阵中的某一列对原始列进行的*线性变换*
>
> ![matmul3.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/matmul3.png)
>
> 我们将使用第二种解释把矩阵乘法与矩阵分解联系起来，从而获得数据的低维表示以及一个变换矩阵。

**矩阵分解**（又称**矩阵因子分解**）是矩阵乘法的反面。我们不再是两个矩阵相乘，而是想将单个矩阵*分解*为两个单独的矩阵。就像实数一样，有无限种方式将矩阵分解为两个矩阵的乘积。例如，$9.9$可以分解为$1.1 * 9$、$3.3 * 3$、$1 * 9.9$等。此外，两个分解矩阵的大小可以相差很大。在下面的例子中，第一个因子分解（顶部）将一个$3\times2$矩阵与一个$2\times3$矩阵相乘，而第二个因子分解（底部）将一个$3\times3$矩阵与一个$3\times3$矩阵相乘；两者都将得到右侧的原始矩阵。

![matrix_decomp.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/matrix_decomp.png)

我们可以甚至将$3\times3$矩阵扩展到$3\times4$和$4\times3$（如下面的顶部因子分解所示），但这背离了降维的初衷，因为我们添加了更多“无用”的维度。

![factorization_constraints_1.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/factorization_constraints_1.png)

相反，我们也不能将维度降低到$3\times1$和$1\times3$（如下面的底部因子分解所示）；由于原始矩阵的秩大于1，这种分解将无法得到原始矩阵。

![factorization_constraints_2.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/factorization_constraints_2.png)

在实践中，我们通常处理包含许多特征的数据集，因此我们通常希望**构造维度低于原始矩阵秩的分解**。虽然这不会精确地恢复数据，但我们仍然可以提供矩阵的**近似重构**。

在下一节中，我们将讨论一种自动且近似地分解数据的方法。这避免了冗余特征，并使计算更容易，因为我们可以对较少的数据进行训练。由于一些近似比其他近似更好，我们还将讨论该方法如何帮助我们在少量维度中捕获大量信息。

## 主成分分析（PCA）

> **tip — 说明**
> 在监督学习中，我们常说**最小化方差**是一个目标。这是最小化**预测值 $\hat{\mathbb{Y}}$ 方差**的简写。我们希望在来自同一总体的不同随机样本上训练的模型能够给出相似的预测。
>
> 在本节中，我们讨论的是**最大化**从原始数据中捕获的**方差**。我们希望保留**特征（$\mathbb{X}$）的方差**。特征中的方差就是**信息**。例如，如果特征没有方差，我们就无法使用它们来进行预测。

在 PCA 中，我们的目标是将观察结果从高维数据通过线性变换转换为**低维度**（通常是 2，因为大多数可视化是二维的）。换句话说，我们希望找到一个线性变换，创建一个低维度表示，该表示尽可能多地捕获原始数据的**变异性**。

![PCA_1.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/PCA_1.png)

变换矩阵的每一列都是一个**主成分**，它描述了在低维空间中表示数据的基本方向。新低维度表示的列称为**潜因子**，我们经常使用这些来表示和可视化数据。我们稍后将更详细地讨论这两个术语。

我们在数据科学生命周期的探索性数据分析（EDA）阶段经常执行 PCA，当时我们不知道要使用哪个模型。它帮助我们：

* **在高维中直观识别相似观察结果的聚类**。
* 如果我们怀疑**数据集本质上是低秩**，则移除无关维度。例如，如果列是共线的，那么有很多属性，但只有少数主要通过线性关联来确定其余属性。
* 创建**去相关特征**的变换数据集。

![pca_example.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/pca_example.png)

PCA有两种等价的表达方式：

1. 寻找数据中**最大变异性**的方向。
2. 寻找低维（秩）矩阵分解，该分解能**最好地近似数据**。

要执行**方差最大化**框架的第一个方法（更常见），我们可以使用 `np.var` 计算每个属性的方差，然后保留具有最高方差的 $k$ 个属性。例如，如果我们处理的数据具有宽度、长度、面积和周长这些特征，我们可以计算总方差作为每个列的方差之和。总方差将是 402.56，我们希望找到一个表示，它尽可能捕捉原始数据的**总方差**。在这里，我们选择面积和周长，它们捕捉了原始 402.56 中的 389.52。

![total_variance_1.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/total_variance_1.png)

然而，这种方法限制我们只能单独处理属性；它无法解决共线性，并且我们不能组合特征。第二种方法使用 PCA 通过**特征的线性组合**来构造数据中具有最大方差的**潜在因素**（甚至高于第一种方法）。

![total_variance_2.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/total_variance_2.png)

我们将在下一节描述第二种方法的程序。

### PCA 步骤（概述）

要在矩阵上执行 PCA：

1. **通过减去每个属性列的均值来居中数据矩阵**。
2. 要找到第 $i$ 个**主成分**，第 $v_i$ 步：
    1. $v$ 是**单位向量**，线性组合属性。
    2. $v$ 给出数据的一维投影。
    3. $v$ 被选择以**最大化**沿 $v$ 投影的方差。这等效于**最小化每个点与其在 $v$ 上的投影之间的平方距离之和**。
    4. 选择 $v$，使其正交于所有先前的主成分。

前 $k$ 个主成分捕获了数据矩阵的任何 $k$-维缩减的**最大方差**。在以下来自 [Stack Exchange](https://stats.stackexchange.com/questions/2691/making-sense-of-principal-component-analysis-eigenvectors-eigenvalues/140579#140579) 的示例中，最大化方差意味着**分散红色点**，最小化误差（投影）意味着**使红色线短**。

![pc_rotation.gif](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/pc_rotation.gif)

### 将 PCA 推导为误差最小化

在本节中，我们将推导 PCA，保持以下目标：最小化**重构损失**，以便我们的**矩阵分解模型**。您不需要能够重新推导这个推导过程，但理解这个推导过程可能有助于未来的作业。

给定一个具有 $n$ 行和 $d$ 列的矩阵 $X$，我们的目标是找到它的最佳分解，使得 $X \approx Z W$
Z 有 $n$ 行和 $k$ 列；W 有 $k$ 行和 $d$ 列。为了衡量重构的准确度，我们在下方定义**重构损失**，其中 $X_i$ 是 $X$ 的行向量，$Z_i$ 是 $Z$ 的行向量：

![factorization.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/factorization.png)

我们然后可以将范数的平方重写为行向量和列向量的矩阵乘积。

![reconstruction_loss.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/reconstruction_loss.png)

上述有很多解，所以让我们约束我们的模型，使得**$W$是一个行正交矩阵**（即 $WW^T=I$），其中$W$的行是我们主成分。

在我们的推导中，让我们首先处理 $k=1$ 的情况。这里 Z 将是一个 $n \times 1$ 向量，W 将是一个 $1 \times d$ 向量。

$$
\begin{aligned}
L(z,w) &= \frac{1}{n}\sum_{i=1}^{n}(X_i - z_{i}w)(X_i - z_{i}w)^T \\
&= \frac{1}{n}\sum_{i=1}^{n}(X_{i}X_{i}^T - 2z_{i}X_{i}w^T + z_{i}^{2}ww^T) \ \ \ \text{(expand the loss)} \\
&= \frac{1}{n}\sum_{i=1}^{n}(-2z_{i}X_{i}w^T + z_{i}^{2}) \ \ \ \text{(First term is constant and }ww^T=1\text{ by orthonormality)} \\
\end{aligned}
$$

现在，我们可以对 $z_i$ 求导，将导数设为 0，并求解 $z_i$。

$$
\begin{aligned}
\frac{\partial{L(z,w)}}{\partial{z_i}} &= \frac{1}{n}(-2X_{i}w^T + 2z_{i}) \\
z_i &= X_iw^T  
\end{aligned}
$$

这告诉我们，我们可以通过将 $z$ 投影到 $w$ 上来计算它。现在，我们可以将 $z_i$ 在我们的损失函数中的解代入：

$$
\begin{aligned}
L(z,w) &= \frac{1}{n}\sum_{i=1}^{n}(-2z_{i}X_{i}w^T + z_{i}^{2}) \\
L(z=Xw^T,w) &= \frac{1}{n}\sum_{i=1}^{n}(-2X_iw^TX_{i}w^T + (X_iw^T)^{2}) \\
&= \frac{1}{n}\sum_{i=1}^{n}(-X_iw^TX_{i}w^T) \\
&= \frac{1}{n}\sum_{i=1}^{n}(-wX_{i}^TX_{i}w^T)  \hspace{1cm} \textcolor{green}{\text{Algebra}}\\
&= -w\frac{1}{n}\sum_{i=1}^{n}(X_i^TX_{i})w^T \\
&= -w\Sigma w^T \hspace{2cm}   \textcolor{green}{\text{Definition of Covariance ($\Sigma$)}}
\end{aligned}
$$

现在，我们需要将我们的损失最小化到 $w$。由于我们有一个负号，一种方法是我们可以使 $w$ 变得非常大。然而，我们还有 **正交规范约束 $ww^T=1$**。为了将此约束纳入方程中，我们可以添加一个 **拉格朗日乘数 $\lambda$**。注意，拉格朗日乘数不在 Data 100 的范围之内。

$$
L(w,\lambda) = -w\Sigma w^T + \lambda(ww^T-1) 
$$

对 $w$ 求导并设置为零，

$$
\begin{aligned}
\frac{\partial{L(w,\lambda)}}{\partial{w}} &= -2\Sigma w^T + 2\lambda w^T \\
-2\Sigma w^T + 2\lambda w^T &= 0 \\
\Sigma w^T &= \lambda w^T \\
\end{aligned}
$$

这个结果意味着：

1. $w$ 是 **协方差矩阵** 的 **单位特征向量**。这意味着 $||w||^2 = ww^T = 1$
2. 当 $w$ 是 **最大特征值 $\lambda$** 的特征向量时，**误差被最小化**。

该推导可以归纳用于下一个（第二个）主成分（未显示）。

该推导的最终要点是，主成分是协方差矩阵中具有最大特征值的特征向量。这些是数据的最大方差的方向。我们可以通过将中心化数据 X 投影到主成分向量上，构建潜在因子（Z 矩阵）：

![optimization_takeaways.png](https://raw.githubusercontent.com/DS-100/course-notes/main/content/_pca_1/images/optimization_takeaways.png)
