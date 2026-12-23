> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **注意 — 学习成果**
> * 聚类的介绍
> * 评估聚类方法的分类法
> * K-Means 聚类
> * 没有显式损失函数的聚类：最小化惯性
> * 层次聚类
> * 选取 K：超参数

上一次，我们开始探索无监督学习，讨论了主成分分析（PCA）。

在本讲座中，我们将探索另一个非常流行的无监督学习概念：聚类。聚类允许我们将相似的样本点分组在一起，而无需给出每个样本点属于哪个“类”或其来源位置的信息。我们将讨论两种聚类算法：K-Means 聚类和层次聚类，并检查每种方法的假设、优势和缺点。

## 复习：机器学习的分类体系

### 监督学习

在监督学习中，我们的目标是创建一个将输入映射到输出的函数。每个模型都是从示例输入/输出对（训练集）中学习，使用输入/输出 **对** 进行验证，并最终在更多的输入/输出对上进行测试。每个对由以下组成：

* 输入向量（**特征**）
* 输出值（**标签**）

在**回归**中，输出值是定量的，在**分类**中，输出值是分类的。

![ML taxonomy](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/ml_taxonomy.png)

### 无监督学习

在无监督学习中，我们的目标是在**未标注**数据中识别模式。在这种学习类型中，我们没有输入/输出对。有时，我们可能有标签但选择忽略它们（例如在标记数据上进行 PCA）。相反，我们更感兴趣于我们拥有的数据的内在结构，而不是试图仅使用该数据结构简单预测标签。例如，如果我们感兴趣的是降维，我们可以使用 PCA 将数据降低到较低维度。

现在，让我们考虑一个新问题：聚类。

### 聚类示例

#### 示例 1 - 使用聚类进行图像压缩

聚类可用于图像压缩。为什么？数字图像消耗大量存储和带宽，因此减少颜色数量可以简化图像，同时保留其视觉吸引力。

* 聚类可以将图像中相似的颜色（像素）分组到聚类中。
* 每个聚类代表一个颜色质心（该组的平均颜色）。
* 将图像中的每个像素替换为其聚类质心的颜色，减少唯一颜色的数量。

在下面的例子中，注意使用更多的聚类将使压缩图像看起来更接近原始图像，而使用较少的聚类将看起来更像图像的轮廓。找到一个好的平衡可以帮助使图像看起来更接近原始图像，同时存储更少的信息。

![pishi compression gif where you can see as the number of clusters increases, the picture becomes clearer.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/pishi_compression.gif)

图像压缩还可以使用其他技术，包括基于变换、基于预测和基于深度学习的方法。

#### 示例 2 - 社交网络中的聚类

在社交网络聚类中，我们识别出相互之间互动更频繁的个人群体（聚类或社区）。这可以帮助*分析网络行为*、*预测关系*和*推荐连接*。一些应用包括：

* 在社交网络平台上检测社区。
* 了解组织内的协作。
* 优化针对性营销策略。

![social network](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/social_network.png) 

上面展示的是一个合成图，表示空手道俱乐部中的互动，其中每个节点代表俱乐部的成员，每个边是成员（或节点）之间的互动。成员可以根据他们最常互动的那些人进行聚类。

#### 示例 3 - 气候科学中的聚类

聚类在气候科学中帮助*识别*大型、复杂数据集中的*模式*，并*提供*对全球和区域气候趋势的洞察。一些例子包括：

* 气候区识别
* 天气模式分析
* 环境监测

在这个例子中，我们根据平均温度将区域分组，以了解气候区。

![A map of the world titled Global Average Temperature Clusters (Yearly)](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/climate_clusters.png)

## 聚类方法的分类体系

![In the taxonomy of clustering approaches, there are two main groups: one where you group data into nested clusters, and another where you identify a set of distinct clusters.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/taxonomy_new.png)

聚类算法有很多类型，每种算法都有自己的优点、固有弱点和不同的适用场景。我们将重点关注两种主要聚类算法组：聚类层次方法，以及聚类划分方法。

我们将首先专注于一种分割方法：K-Means 聚类。

## K-均值聚类（K-Means Clustering）

最流行的聚类方法是 K-Means。该算法本身包括以下步骤：

1. 任意选择 $k$，并随机放置 $k$ "中心"，每个中心为不同颜色。

2. 重复直到收敛：

    a. 按照距离最近的中心（也称为 **质心**）对点进行着色。
    
    b. 将每个颜色的中心移动到具有该颜色的点的中心。

考虑以下数据，使用任意 $k = 2$ 和不同颜色（蓝色、橙色）标注的 **随机** "中心"：

![Scatterplot showing two main clusters, one in the lower left corner and one towards the upper right. A yellow star is placed towards the right and in the middle of the y-axis. A blue star is placed towards the left and the top of the y-axis.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/init_cluster.png)

现在，我们将遵循算法的其余部分。首先，让我们按照 **最近** 的中心对每个点进行着色：

![Now the datapoints are colored according to the closest center.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/cluster_class.png)

接下来，我们将为每个颜色移动中心到具有该颜色的点的中心。注意中心在共享其颜色的数据中通常是很好地居中的。

![The orange star has moved to the center of the upper right cluster. The blue star has moved towards the lower left cluster.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/cluster_iter1.png)

假设这个过程（重新着色和重新设置中心）再重复几次迭代。我们最终达到了这种状态。

![Now the two stars are both in the center of the two different clusters.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/cluster_iter5.png)

经过这一迭代后，中心保持静止且完全不移动。因此，我们**收敛**了，聚类也完成了！

> **note**
> **K-均值（K-Means）**是与 **K-近邻（K-Nearest Neighbors）**完全不同的算法。K-均值用于*聚类*，即将每个点分配到 $K$ 个簇中的一个。另一方面，K-近邻用于*分类*（较少情况下用于回归），其预测值通常是训练集中距离最近的 $K$ 个数据点中最常见的类别。
>
> 这两者之间的一个主要区别在于：K-近邻用于**监督**学习，我们拥有带标签的输入和输出对；而 K-均值用于**无监督**学习，我们只有特征，没有试图预测的标签。
>
> 它们的名字或许相似，但实际上并没有什么共同之处。

## 最小化惯量（Inertia）

考虑以下 $K = 4$ 示例：

![Illustration of four clusters. The red cluster is in the bottom left corner. The green cluster is in the center of the graph. Right next to the green cluster is the blue cluster, just to its right and up a little. To the up and right of the blue cluster is the orange cluster.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/four_cluster.png)

由于 $K$ 中心初始化的随机性，每次运行 K-Means 时你都会得到不同的输出/聚类。考虑三种可能的 K-Means 输出；算法已收敛，颜色表示它们最终被聚类的簇。

![In the left two clusters, the ordering of the colors is different, but the clusters are roughly similar. On the right, one of the clusters is split between the lower left cluster and the upper right larger clustering.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/random_outputs.png)

哪种聚类输出最好？为了评估不同的聚类结果，我们需要一个损失函数。

两个常见的损失函数是：

* **Inertia**：每个数据点到其中心的平方距离之和。
* **Distortion**：每个数据点到其中心的平方距离的加权和。

![Graph showing inertia and distortion.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/inertia_distortion.png)

在上面的示例中：

* 计算的惯性：$0.47^2 + 0.19^2 + 0.34^2 + 0.25^2 + 0.58^2 + 0.36^2 + 0.44^2 \approx 1.095$ 
* 计算的失真：$\frac{0.47^2 + 0.19^2 + 0.34^2}{3} + \frac{0.25^2 + 0.58^2 + 0.36^2 + 0.44^2}{4} \approx 0.305$

回到本节开头的四簇示例，`random.seed(25)` 的惯性为 `44.88`，`random.seed(29)` 的惯性为 `45.87`，`random.seed(40)` 的惯性为 `54.27`。看起来最佳的聚类输出是 `random.seed(25)`，惯性为 `44.88`！

### K-均值中的过拟合

> **note — 作为练习，思考一下：当 k = 数据点数量时，K-均值的惯量是多少？**
> 零！在这种情况下，k 个中心点中的每一个都会恰好落在其中一个数据点上。于是，我们在第一次迭代时就会达到收敛。
>
> 请注意，选择 k = n 总是能使惯量最小化，但每个点自成一簇的聚类并没有太大用处。这相当于无监督学习中在 OLS 里用极高次多项式拟合数据的类比。我们正在过拟合！在本讲义的后面部分，我们将讨论如何选择 K 以避免这个问题。目前，我们先聚焦于一个更受约束的问题：对于**固定**的 K 值，我们如何才能找到**全局**最优的簇？

### K-均值的计算难度

事实证明，K-Means 试图最小化的函数是 **惯性**，但经常无法找到全局最优。为什么会这样？我们可以将 K-means 视为一对交替优化的优化器。第一个优化器保持 *中心位置* 恒定并优化 *数据颜色*。第二个优化器保持 *数据颜色* 恒定并优化 *中心位置*。没有一个优化器获得完全控制权！

这是一个困难的问题：给出为给定 $K$ 优化惯性的算法； $K$ 提前被挑选。您的算法应返回 **精确** 的最佳中心和颜色，但您不需要担心运行时。

*注意：这是一个 CS61B/CS70/CS170 问题，所以无需过多担心我们所处的棘手困境！

请注意，有 $k^n$ 种可能的着色方法，因为每个点可以有 $k$ 种颜色，所以对于 $n$ 个点，这就产生了 $k^n$ 种可能的情况。

一个潜在的算法：

* 对于所有可能的 $k^n$ **着色**：
    * 为该着色计算 $k$ 个中心。
    * 计算 $k$ 个中心处的惯性。
        * 如果当前惯性比已知最佳更好，请写下当前中心和着色，并将该着色视为新的最佳已知。

目前还没有找到任何更好的算法来精确解决最小化惯性的问题。

考虑以下两个 K-Means 聚类输出的结果：

![Two clustering results are shown. On the left, each blob is completely separated by color. On the right, one datapoint in the otherwise orange blob is colored blue.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/clustering_comparison.png)

你更喜欢哪个聚类结果？K-Means 更喜欢右边的结果，因为它的惯性更低（每个数据点到其中心的平方距离之和），但这引发了一些问题：

* 为什么右边的惯性更低？K-Means 优化的是距离，而不是“团状性”。
* 右边的聚类“错了吗”？好问题！

## 层次凝聚聚类

现在，让我们考虑层次聚类（层次聚类）。

![Taxonomy of clustering.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/hierarchical_approach.png)

现在，让我们介绍**层次聚类**！我们从每个数据点自成一簇开始，并将不断合并最相似的成对数据点/簇，直到只剩下一个大簇。这被称为**自下而上**或**聚合方法**。

有多种方法决定簇的合并顺序，称为**链接准则**（Linkage Criterion）：

* **单链接**（相似度最大）：两个簇的距离定义为两个簇中各取一个点的**最小**距离。
* **平均链接**：两个簇的距离定义为两个簇中所有点对之间的距离的**平均值**。
* **完全链接**（相似度最小）：两个簇的距离定义为两个簇中各取一个点的**最大**距离。

链接准则决定了我们如何衡量两个簇之间的“距离”。无论我们选择哪种准则，目标都是合并“距离”最小的两个簇，距离按该准则计算。例如，对于完全链接，这意味着选择两个簇以最小化两个簇中各取一个点的最大距离。

![Two illustrations. On the left is a single link example and on the right is a complete link example.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/linkage.png)

当算法开始时，每个数据点都被分配到一个单独的聚类中。在下面的图表中有12个数据点，因此算法从开始时有12个聚类。随着聚类过程的进行，它会评估哪些聚类相互距离最近。

![Each datapoint is labeled as its own cluster.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/agg1.png)

距离最近的聚类是10和11，因此它们被合并在一起。

![The distance between the three sets of two datapoints that are clearly the closest together are measured and annotated. Points 10 and 11 are closest together.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/hier_cluster1.png)

接下来，因为点0和4最接近，所以将它们合并在一起。

![Again, the distance bteween the three sets of two datapoints that are clearly the closest together are measured and annotated. This time, 0 and 4 are closest together and merged.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/hier_cluster2.png)

此时，我们有10个聚类：8个只有一个点的聚类（聚类1、2、3、4、5、6、7、8和9）和2个有2个点的聚类（聚类0和10）。接下来最接近的两点是1和5，因此我们将它们合并。

![At iteration 3, points 1 and 5 are merged.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/hier_cluster3.png)

尽管簇0和簇3并非最接近，但让我们考虑一下如果我们正在尝试合并它们，会出现一个棘手的问题：簇0和簇3之间的“距离”是什么？我们可以采用**完全链接**方法，该方法使用分组间所有点对之间的最大距离来决定哪个组的“距离”更小。在这种情况下，簇0和簇3之间的距离将是底部0点到3点的距离。

![Hierarchical clustering shown at iteration 4.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/hier_cluster4.png)

让我们假设算法运行稍长时间，我们已经达到了以下状态。簇0和簇7即将合并，但为什么？0和6的任意成员之间的**最大连线**比0和7的任意成员之间的**最大连线**更长。

![Hierarchical clustering shown at iteration 8.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/hier_cluster8.png)

因此，在完全链接准则下，0和7由于更接近而被合并为0。

经过更多迭代，我们最终收敛到左侧的图表。有两个簇（0, 1），并且聚类算法已收敛。

![Result of hierarchical aggregation.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/agg6.png) 

请注意，在完整数据集上，我们的聚类算法实现了更“正确”的输出。

### 聚类、树状图（Dendrogram）与直觉

凝聚聚类（Agglomerative clustering）是“层次聚类”（hierarchical clustering）的一种形式。它可解释，因为我们可以跟踪两个集群何时合并（每个集群都是一个树），并且我们可以可视化合并层次结构，从而得到“树状图”（dendrogram）。本课程不会对此进行详细讨论，但你在野外可能会看到这些示例：

![Hierarchical clustering dendrogram example 1.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/dendro_1.png)

![Hierarchical clustering dendrogram example 2](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/dendro_2.png)

## 选择聚类算法

一个自然的问题是：如果层次聚类可以更好地恢复集群结构，那么我们为什么还要使用K-means？

在实践中，K-means在计算上要高效得多，尤其是在大数据集上。它在添加新数据点时扩展性良好，因为可以轻松将它们分配到现有集群，而无需重新计算整个模型。

另一方面，层次聚类可以揭示数据中更复杂且潜在有洞见结构，使其在探索性分析中很有用。

下面展示了不同聚类算法在各种数据集上的示例，以及它们的运行时间。

![A grid comparing five clustering algorithms (K-means, three agglomerative methods, and DBSCAN) on six datasets. Each panel shows colored points for clusters, with a small label indicating runtime in seconds. K-means is fastest but struggles with curved shapes. Agglomerative methods are slower and vary in performance. DBSCAN is fast, handles curved shapes well, and marks some points as noise.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/Clustering_Algorithm_Comparison.png)

## 选择 K

我们讨论过的算法要求我们在开始之前选择一个 $K$。但是如何选择 $K$？通常，最好的 $K$是主观的。例如，考虑下方的状态图。

![Scatterplot of the states with pc1 on the x-axis and pc2 on the y-axis](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/states.png)

### 肘部法则（Elbow Method）

这里有多少个集群？对于K-Means，确定这个数量的一种方法是将惯性值与多个不同的 $K$值进行绘制。我们在**肘部**选择那个 $K$，之后会获得递减的回报。请注意，数据往往缺乏肘部，因此这种方法并不万无一失。在这里，我们很可能选择 $K = 2$ 或 $K = 3$。

![Plot titled the Elbow Method using Inertia with values of K on the x-axis and the inertia on the y-axis. A line graph is shown quickly decreasing and plateauing around x = 3 or 4.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/elbow.png)

### 使用树状图选择 K

对于凝聚层次聚类，我们选择 K 的一个方法是使用树状图。

凝聚层次聚类算法从底部的数据点开始。当两个聚类合并时，它们在树状图中被连接。y 轴报告所选链接准则下合并点/聚类时的距离。

![This dendrogram shows diminishing returns beyond four clusters.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/dendrogram_picking_k.png)

为了选择 K，我们可以在水平线之间第一个“大”差距之前切割树状图。这个差距表示距离的*显著跳跃*，并表明在此点之后合并聚类会结合不相似的群体。

水平切线相交的垂直线的数量表示所选的 K 值，基于我们认为的“大差距”。

在本例中，水平线穿过四条垂直线，因此最优 K 为 4 个聚类（[9,41]、[5,20]、[17,12]、[17,8,7,14]）。如果选择不同的切割，可能得到不同的最优 K。

### 轮廓系数（Silhouette Scores）

为了评估特定数据点“聚类得好不好”，我们可以使用 **轮廓分数**，也称为 **轮廓宽度**。
高轮廓分数表明点*靠近*其簇中的其他点*远离*非其簇中的点；低分数意味着它*远离*其簇中的其他点*靠近*其他簇中的点。

![The samme clustering scatterplot is shown again with a high score point and a low score point annotated.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/high_low.png) 

对于数据点 $X$，分数 $S$ 是：

$$S =\frac{B - A}{\max(A, B)}$$

其中 $A$ 是到同一**簇**中点的平均距离，$B$ 是到**最近**簇中点的平均距离。

考虑 $S$ 的最高可能值是多少以及该值如何出现。$S$ 的最高可能值是 1，如果 $X$ 的簇中每一点都在 $X$ 正上方；$X$ 的簇中其他点的平均距离为 $0$，因此 $A = 0$。因此，$S = \frac{B}{\max(0, B)} = \frac{B}{B} = 1$。另一种 $S = 1$ 可能发生的情况是 $B$ *远大于* $A$（我们将其表示为 $B >> A$）。

$S$ 可以是负的吗？答案是可以。如果到 X 的 clustermates 的平均距离大于到最近簇的距离，则可能发生。例如，上面图像右侧的“低分数”点具有 $S = -0.13$。

如果我们有一个大的 S，B 很大且 A 很小。如果一个点有很大的 B，则该点簇的最近簇很远。如果我们有一个小的 A，则该点所在的簇非常紧凑。

### 评估聚类效果

要评估不同的聚类结果，我们讨论了两个损失函数：

* **惯性**：每个数据点到其中心点的平方距离之和。
    * *较低的惯性* 表明 *更紧凑的聚类*。
    * 惯性总是随着 k 的增加而减小，因此它不惩罚过拟合。
    * 惯性不考虑聚类是否分离良好或非球形。
    * 使用肘部法找到最优聚类数量。

* **轮廓分数**：轮廓分数评估一个点在其聚类内拟合得有多好与它不那么好地拟合到相邻聚类相比。
    * *较高的轮廓分数* 表明 *定义良好且分离良好的聚类*。
    * 在比较不同 k 值的聚类结果时很有用。
    * 负的轮廓分数可以突出显示分类错误的点或重叠的聚类。
    * 假设凸聚类并且计算量大。

我们讨论了使用肘部法通过惯性来选择一个 k，但让我们也讨论另一种用于可视化轮廓分数的方法。

### 轮廓图（Silhouette Plot）

我们可以绘制我们所有数据点的 **轮廓分数**。x 轴表示轮廓系数值或轮廓分数。y 轴告诉我们点属于哪个聚类标签，以及特定聚类内的点数。具有大轮廓分数的点深深嵌入其聚类中；红色虚线显示平均值。下面，我们为我们的带有 $K=2$ 的图绘制轮廓分数。

![The same clustering scatterplot with two clusters is shown again with a high score point and a low score point annotated.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/high_low.png)

![The silhouette plot for the two clusters.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/silhouette_1.png)

类似地，我们可以用 $K=3$ 对同一个数据集绘制轮廓分数：

<p float="left">

![The same scatterplot is shown with three clusters colored in.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/cluster_3.png)

![The silhouette plot for the three clusters.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/clustering/images/silhouette_2.png)

平均轮廓分数在3个聚类时更低，因此 $K=2$ 是更好的选择。这与我们的视觉直觉也一致。

### 选择 K：现实世界中的指标

有时你可以通过现实世界的度量来指导对 $K$ 的选择。假设你有一条T恤生产线，想要决定需要生产哪种不同T恤尺码。我们可以选择：

* 使用 $K = 3$ 对顾客的身高和体重进行聚类，以设计 Small、Medium 和 Large 衬衫
* 使用 $K = 5$ 对顾客的身高和体重进行聚类，以设计 XS、S、M、L 和 XL 衬衫

要选择 $K$，考虑两个不同 $K$s 的投影成本和销售额，并选择利润最大化的一个。

## 总结

我们现在讨论了一个新的机器学习目标——聚类——并探索了两个解决方案：

* **K-Means Clustering** 尝试优化一个称为 inertia 的损失函数（没有已知的有效算法找到最优解）
* **Hierarchical Agglomerative Clustering** 通过自下而上合并彼此“接近”的聚类来构建聚类，具体取决于 linkage 的选择。

我们版本的这些算法需要一个超参数 $K$。有 4 种方法来选择 $K$：直观地、肘部方法、轮廓分数，或者利用真实世界的度量。

有许多机器学习问题。每种问题都可以用许多不同的解决方案技术解决。每种问题都有许多评估成功 / 损失的度量。许多技术可用于解决不同类型的问题。例如，线性模型可用于回归和分类。

我们只触及了表面，还没有讨论许多重要想法，比如神经网络和深度学习。
