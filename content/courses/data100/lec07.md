> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — Learning Outcomes**
> - 理解有效可视化的理论基础，并开始使用 `matplotlib` 和 `seaborn` 生成自己的绘图。
> - 分析直方图并识别偏度、潜在异常值以及众数。
> - 使用 `boxplot` 和 `violinplot` 来比较两个分布。

在数据科学生命周期的旅程中，我们已经开始探索探索性数据分析的广阔世界。最近，我们学习了如何使用各种数据整理技术对数据进行预处理。在我们努力理解数据时，我们的武器库中缺少一个关键组成部分——能够可视化和识别现有数据中关系的的能力。

接下来的两节课将向你介绍数据可视化的各种示例及其背后的理论。通过这样做，我们将使用绘图库在真实世界示例中激发它们的重要性。

## Data 8 与 Data 100 中的可视化（截至目前）

你很可能在学习过程中已经遇到过几种形式的数据可视化。你可能还记得来自 Data 8 的某些示例：折线图、散点图和直方图。每种都服务于独特的目的。例如，折线图显示了数值数量随时间的变化，而直方图则在理解变量的分布方面很有用。

**折线图：**

![Example of a line chart](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/line_chart_viz.png)

**散点图：**

![Example of a scatterplot](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/scatter.png)

**直方图：**

![Example of a histogram](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/histogram_viz.png)

## 可视化的目标

可视化在多个方面很有用。在 Data 100 中，我们特别考虑两个方面：

1. 拓宽您对数据的理解。在进行深入分析之前，以视觉形式总结趋势是探索性数据分析的关键部分。创建这些图表是一个轻量、迭代和灵活的过程，有助于我们调查变量之间的关系。
2. 向他人传达结果/结论。这些可视化高度具有编辑性、选择性和针对性调整，以实现交流目标，因此在清晰度、易读性和必要背景方面要深思熟虑并小心。

总的来说，这些目标强调了这样一个事实：可视化并不是制作“漂亮”图片的问题；我们需要对哪些风格选择最有效地传达想法进行大量思考。

本课程笔记将重点关注 Data 100 中可视化主题的前半部分。这里的目标是了解如何根据不同的变量类型选择“正确”的图表，以及其次如何使用代码生成这些图表。

## 分布概览

分布描述了一个变量可取的值集以及一个变量中唯一值的频率。例如，如果我们对 Data 100 讨论班学生分布感兴趣， 可能值的集合是讨论班列表（10-11am，11-12pm 等），以及每个值出现的频率是每个班级的学生人数。换句话说，我们感兴趣的是变量如何在其可能值中分布。因此，分布必须满足两个属性：

1. 所有类别的总频率必须总和为 100%
   2. 如果使用原始计数，总计数应总和为数据点的总数。

**无效分布：**

![Example of a non-valid distribution](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/example_on_an_invalid_distribution.png)

这不是有效的分布，因为个人可以与多个类别相关联。

**有效分布：**

![Example of a good distribution where the sum of categories totals 100.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/good_distro.png)

这个示例满足分布的两个性质，因此它是一个有效的分布。

## 应根据变量类型选择图表

不同的绘图或多或少适合显示特定类型的变量，如下图所示：

![Variables can either be qualitative or quantitative. If a variable is qualitative, it can be either ordinal or nominal](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/variables.png)

任何可视化的第一步是识别我们正在处理的不同类型的变量。从这里开始，我们可以选择合适的绘图类型：

## 定性变量：柱状图

**条形图** 是显示**分布**的**定性**（分类）变量的一种最常见方式。条形图的长度编码类别频率；宽度不编码任何有用的信息。颜色*可以*表示子类别，但这不一定是情况。

开始之前，查看条形图的一些最佳实践是有帮助的。

- 始终确保你的柱状图能回答数据中与相关问题相关的问题。
- 如果数据有自然分组（如国家到州等），则 sparingly 使用颜色。
- 按计数（从高到低）或按数据分组进行排序，或者两者都进行：避免按字母顺序排序。

让我们用一个例子来上下文化它。我们将在我们的分析中使用世界银行数据集（`wb`）。

```python
import polars as pl
import numpy as np

# The file's first column is an unnamed row label, which we drop
wb = pl.read_csv("data/world_bank.csv").drop("")
wb.head()
```

```
shape: (5, 47)
┌───────────┬──────────┬───────────┬───────────┬───┬───────────┬───────────┬───────────┬───────────┐
│ Continent ┆ Country  ┆ Primary   ┆ Primary   ┆ … ┆ Children  ┆ Children  ┆ Tuberculo ┆ Tuberculo │
│ ---       ┆ ---      ┆ completio ┆ completio ┆   ┆ sleeping  ┆ with      ┆ sis:      ┆ sis:      │
│ str       ┆ str      ┆ n rate:   ┆ n rate:   ┆   ┆ under     ┆ fever     ┆ Treatment ┆ Cases     │
│           ┆          ┆ Male:…    ┆ Femal…    ┆   ┆ treate…   ┆ receiving ┆ succes…   ┆ detection │
│           ┆          ┆ ---       ┆ ---       ┆   ┆ ---       ┆ …         ┆ ---       ┆ …         │
│           ┆          ┆ f64       ┆ f64       ┆   ┆ f64       ┆ ---       ┆ f64       ┆ ---       │
│           ┆          ┆           ┆           ┆   ┆           ┆ f64       ┆           ┆ f64       │
╞═══════════╪══════════╪═══════════╪═══════════╪═══╪═══════════╪═══════════╪═══════════╪═══════════╡
│ Africa    ┆ Algeria  ┆ 106.0     ┆ 105.0     ┆ … ┆ null      ┆ null      ┆ 88.0      ┆ 80.0      │
│ Africa    ┆ Angola   ┆ null      ┆ null      ┆ … ┆ 25.9      ┆ 28.3      ┆ 34.0      ┆ 64.0      │
│ Africa    ┆ Benin    ┆ 83.0      ┆ 73.0      ┆ … ┆ 72.7      ┆ 25.9      ┆ 89.0      ┆ 61.0      │
│ Africa    ┆ Botswana ┆ 98.0      ┆ 101.0     ┆ … ┆ null      ┆ null      ┆ 77.0      ┆ 62.0      │
│ Africa    ┆ Burundi  ┆ 58.0      ┆ 66.0      ┆ … ┆ 53.8      ┆ 25.4      ┆ 91.0      ┆ 51.0      │
└───────────┴──────────┴───────────┴───────────┴───┴───────────┴───────────┴───────────┴───────────┘
```

我们可以使用柱状图来可视化`Continent`列的分布。我们将构建它两次：一次使用`matplotlib`，它要求我们自己进行计数和标记，另一次使用`seaborn`，它直接从原始`DataFrame`中完成两者。

### 使用 Matplotlib 绘图

```python
import matplotlib.pyplot as plt # matplotlib is typically given the alias plt

continent = wb['Continent'].value_counts(sort=True)
plt.bar(continent['Continent'], continent['count']);
```

`.value_counts(sort=True)` 返回一个`DataFrame`，其中一行对应一个唯一值：一个包含类别的`Continent`列，和一个包含每个值出现次数的`count`列。`sort=True` 将行从最常见的洲到最不常见的洲排序，因此最高的柱子排在第一位。然后我们将这两列分别交给`plt.bar`作为标签和柱形高度。

`matplotlib` 绘制我们给它的内容，仅此而已，所以上面的图表没有轴标签。我们自己添加轴标签，使用 `plt.xlabel` 和 `plt.ylabel`。

```python
plt.bar(continent['Continent'], continent['count'])
plt.xlabel('Continent')
plt.ylabel('Count');
```

`matplotlib` 让我们控制每个图表元素，这正是它在不久后讨论的更复杂可视化中成为正确工具的原因。代价是冗长：每个标签都是独立的调用。为了克服这些不便，我们可以使用更有效的绘图库：`seaborn`。

### 使用 `Seaborn` 绘图

```python
import seaborn as sns # seaborn is typically given the alias sns
sns.countplot(data = wb, x = 'Continent', hue='Continent');
```

与 `matplotlib` 不同，`seaborn` 调用的通用结构涉及传递整个 `DataFrame`，然后指定要绘制的列。`seaborn.countplot` 既计数又可视化给定列中唯一值的数量。该列由 `sns.countplot` 的 `x` 参数指定，而 `DataFrame` 由 `data` 参数指定。

> `seaborn` 建立在 `matplotlib` 之上！在使用 `seaborn` 时，你实际上是在 `matplotlib` 的底层上使用，但它为处理 `DataFrame` 和创建某些类型的图表提供了更易于使用的接口。

对于绝大多数可视化，`seaborn` 比 `matplotlib` 更简洁且更美观。然而，这个特定条形图的配色方案是任意的——它没有编码任何关于类别本身的其他信息。这并不总是这样；在其他可视化中，颜色可能表示有意义的具体细节。我们将在下一次讲座中更深入地探索这一点。

到目前为止，你会注意到这些绘图库的语法非常不同。与 `polars` 一样，我们将教你 `matplotlib` 和 `seaborn` 中的重要方法，但你将通过文档学到更多。

1. [Matplotlib 文档](https://matplotlib.org/stable/index.html)
2. [Seaborn 文档](https://seaborn.pydata.org/)

## 定量变量的分布

重新审视我们的 `wb` DataFrame 示例，让我们绘制 `Gross national income per capita` 的分布。

<details>
<summary>点击查看代码</summary>

```python
wb.head(5)
```

</details>

```python
wb.head(5)
```

```
shape: (5, 47)
┌───────────┬──────────┬───────────┬───────────┬───┬───────────┬───────────┬───────────┬───────────┐
│ Continent ┆ Country  ┆ Primary   ┆ Primary   ┆ … ┆ Children  ┆ Children  ┆ Tuberculo ┆ Tuberculo │
│ ---       ┆ ---      ┆ completio ┆ completio ┆   ┆ sleeping  ┆ with      ┆ sis:      ┆ sis:      │
│ str       ┆ str      ┆ n rate:   ┆ n rate:   ┆   ┆ under     ┆ fever     ┆ Treatment ┆ Cases     │
│           ┆          ┆ Male:…    ┆ Femal…    ┆   ┆ treate…   ┆ receiving ┆ succes…   ┆ detection │
│           ┆          ┆ ---       ┆ ---       ┆   ┆ ---       ┆ …         ┆ ---       ┆ …         │
│           ┆          ┆ f64       ┆ f64       ┆   ┆ f64       ┆ ---       ┆ f64       ┆ ---       │
│           ┆          ┆           ┆           ┆   ┆           ┆ f64       ┆           ┆ f64       │
╞═══════════╪══════════╪═══════════╪═══════════╪═══╪═══════════╪═══════════╪═══════════╪═══════════╡
│ Africa    ┆ Algeria  ┆ 106.0     ┆ 105.0     ┆ … ┆ null      ┆ null      ┆ 88.0      ┆ 80.0      │
│ Africa    ┆ Angola   ┆ null      ┆ null      ┆ … ┆ 25.9      ┆ 28.3      ┆ 34.0      ┆ 64.0      │
│ Africa    ┆ Benin    ┆ 83.0      ┆ 73.0      ┆ … ┆ 72.7      ┆ 25.9      ┆ 89.0      ┆ 61.0      │
│ Africa    ┆ Botswana ┆ 98.0      ┆ 101.0     ┆ … ┆ null      ┆ null      ┆ 77.0      ┆ 62.0      │
│ Africa    ┆ Burundi  ┆ 58.0      ┆ 66.0      ┆ … ┆ 53.8      ┆ 25.4      ┆ 91.0      ┆ 51.0      │
└───────────┴──────────┴───────────┴───────────┴───┴───────────┴───────────┴───────────┴───────────┘
```

我们应该如何为这个变量定义类别？在上一个例子中，这些是 `Continent` 列的几个独特值。如果我们在这里使用类似的逻辑，我们的类别就是 `Gross national income per capita` 列中包含的不同数值。

在这种假设下，让我们使用 `seaborn.countplot` 函数绘制这个分布。

```python
sns.countplot(data = wb, x = 'Gross national income per capita, Atlas method: $: 2016');
```

发生了什么？条形图（无论是 `plt.bar` 还是 `sns.countplot`）会为变量的每个独特值创建一个单独的条形。随着定量变量，我们可能没有有限数量的可能值，这会导致像上面那样我们需要很多很多条形来显示每个独特值的情况。

具体来说，我们可以说这个直方图遭受了**过绘制**，因为我们无法解释该图并获得任何有意义的洞见。

与条形图不同，为了可视化定量变量的分布，我们使用以下类型的图：

- 直方图
- 箱线图
- 小提琴图

### 直方图

你在 Data 8 里应该已经见过直方图。直方图把定量数据收集到各个区间（箱）里，再把这些分箱数据画出来。每个箱反映的是取值落在该箱左右端点之间的数据点的密度；换句话说，每个箱的**面积**（不是高度！）正比于它所包含数据点的**百分比**。

#### 绘制直方图

下面，我们使用 matplotlib 和 seaborn 绘制直方图。你更喜欢哪个图？

```python
# The `edgecolor` argument controls the color of the bin edges
gni = wb["Gross national income per capita, Atlas method: $: 2016"]
plt.hist(gni, density=True, edgecolor="white")

# Add labels
plt.xlabel("Gross national income per capita")
plt.ylabel("Density")
plt.title("Distribution of gross national income per capita");
```

```python
sns.histplot(data=wb, x="Gross national income per capita, Atlas method: $: 2016", stat="density")
plt.title("Distribution of gross national income per capita");
```

#### 叠加直方图

我们可以叠加直方图（或密度曲线）来比较**定量**分布在**定性**类别中的情况。

`sns.histplot` 的 `hue` 参数指定应使用哪一列来确定每个类别的颜色。`hue` 可以在许多 `seaborn` 绘图函数中使用。

请注意，结果图包含一个图例，描述每个半球对应哪种颜色——如果在可视化中使用颜色来编码信息，图例应始终包含在内！

```python
# Create a new variable to store the hemisphere in which each country is located
north = ["Asia", "Europe", "N. America"]
south = ["Africa", "Oceania", "S. America"]
wb = wb.with_columns(
    pl.when(pl.col("Continent").is_in(north)).then(pl.lit("Northern"))
      .when(pl.col("Continent").is_in(south)).then(pl.lit("Southern"))
      .alias("Hemisphere")
)
```

```python
sns.histplot(data=wb, x="Gross national income per capita, Atlas method: $: 2016", hue="Hemisphere", stat="density")
plt.title("Distribution of gross national income per capita");
```

再次强调，直方图的每个箱的尺度使得其**面积**与包含的所有数据点的**百分比**成正比。

```python
densities, bins, _ = plt.hist(gni, density=True, edgecolor="white", bins=5)
plt.xlabel("Gross national income per capita")
plt.ylabel("Density")

print(f"First bin has width {bins[1]-bins[0]} and height {densities[0]}")
print(f"This corresponds to {bins[1]-bins[0]} * {densities[0]} = {(bins[1]-bins[0])*densities[0]*100}% of the data")
```

```
First bin has width 16410.0 and height 4.7741589911386953e-05
This corresponds to 16410.0 * 4.7741589911386953e-05 = 78.343949044586% of the data
```

#### 解读直方图

直方图允许我们通过其形状来评估分布。我们可以分析直方图的几个性质：

1. 偏度与尾部
    - 左偏（负偏度）与右偏（正偏度）
    - 左尾与右尾
2. 众数
    - 最常见的数据
3. 异常值
    - 使用四分位数/百分位数

##### 偏度与尾部

直方图的偏度描述了其“尾部”延伸的方向。

- 具有长右尾的分布是**右偏**的，或具有**正偏度**（如`Gross national income per capita`）。在右偏分布中，少数大异常值“拉动”了**均值**使其位于**中位数**的**右侧**。
- 记住这一点的一个好方法是，它看起来像一个侧立的“**P**”——表示**P**ositive skew！

```python
sns.histplot(data = wb, x = 'Gross national income per capita, Atlas method: $: 2016', stat = 'density');
plt.title('Distribution with a long right tail');
```

- 具有长左尾的分布是**左偏**的（具有**负偏度**）（如`Access to an improved water source`）。在左偏分布中，少数小异常值“拉动”了**均值**使其位于**中位数**的**左侧**。

```python
sns.histplot(data = wb, x = 'Access to an improved water source: % of population: 2015', stat = 'density');
plt.title('Distribution with a long left tail');
```

在分布的左右尾部大小相等的情况下，它是**对称的**。均值近似**等于**中位数。考虑均值是分布的平衡点。

##### 模态（峰）

**众数**是分布中**出现频率最高的**值。在 Data 100 中，我们将直方图的“众数”描述为分布中的峰值。由于分布中可能存在多个“峰值”，我们可以谈论多个众数。然而，通常很难确定什么才算它自己的“峰值”。例如，在不同国家HIV率分布中，峰值的数量取决于我们绘制的直方图箱的个数。

如果我们将箱的数量设置为5，分布看起来是**单峰的**（有一个明显的峰值/众数）。

```python
# Rename the very long column name for convenience
wb = wb.rename({'Antiretroviral therapy coverage: % of people living with HIV: 2015':"HIV rate"})
# With 5 bins, it seems that there is only one peak
sns.histplot(data=wb, x="HIV rate", stat="density", bins=5)
plt.title("5 histogram bins");
```

```python
# With 10 bins, there seem to be two peaks

sns.histplot(data=wb, x="HIV rate", stat="density", bins=10)
plt.title("10 histogram bins");
```

如果分布有两个峰值/众数，它被称为**双峰的**。如果分布有更多个峰值，我们说它是**多峰的**。

```python
# And with 20 bins, it becomes hard to say what counts as a "peak"!

sns.histplot(data=wb, x ="HIV rate", stat="density", bins=20)
plt.title("20 histogram bins");
```

部分地讲，正是这些歧义促使我们考虑使用核密度估计（KDE），我们将在本笔记后面更多地探索这一点。

##### 异常值

在宽松的意义上，**异常值**是一个数据点，它与其它值相距异常大距离。然而，为了使这更具体，我们使用四分位数来定义异常值。

###### 四分位数

四分位数是将数据点划分为四个大致相等大小的四分之一的方法。四个四分位数中的每一个都由其百分位数来定义。

对于一个定量变量：

- **第一四分位数**（**Q1**）是分布的第 25 百分位数；25% 的数据小于等于 Q1。
- **第二四分位数**（**Q2**）是分布的第 50 百分位数，或者等价于分布的**中位数**。50% 的数据小于等于 Q2。
- **第三四分位数**（**Q3**）是分布的第 75 百分位数；75% 的数据小于等于 Q3。

区间 **[Q1, Q3]** 包含数据的“中间 50%”。

下方的直方图展示了这一概念，其中三个四分位数用红色竖线标记。

<details>
<summary>点击查看代码</summary>

```python
gdp = wb['Gross domestic product: % growth : 2016'].drop_nulls()

q1, q2, q3 = np.percentile(gdp, [25, 50, 75])

growth = pl.col('Gross domestic product: % growth : 2016')
wb_quartiles = wb.with_columns(
    pl.when((growth < q1) | (growth > q3)).then(pl.lit('Outside of the middle 50%'))
      .when((growth > q1) & (growth < q3)).then(pl.lit('In the middle 50%'))
      .alias('category')
)

sns.histplot(wb_quartiles, x="Gross domestic product: % growth : 2016", hue="category")
sns.rugplot([q1, q2, q3], c="firebrick", lw=6, height=0.1);
```

</details>

```python
gdp = wb['Gross domestic product: % growth : 2016'].drop_nulls()

q1, q2, q3 = np.percentile(gdp, [25, 50, 75])

growth = pl.col('Gross domestic product: % growth : 2016')
wb_quartiles = wb.with_columns(
    pl.when((growth < q1) | (growth > q3)).then(pl.lit('Outside of the middle 50%'))
      .when((growth > q1) & (growth < q3)).then(pl.lit('In the middle 50%'))
      .alias('category')
)

sns.histplot(wb_quartiles, x="Gross domestic product: % growth : 2016", hue="category")
sns.rugplot([q1, q2, q3], c="firebrick", lw=6, height=0.1);
```

**四分位距（IQR）** 是分布散布程度的度量。您可以使用下面的公式计算分布的 IQR。

- 四分位距（IQR）= Q3 - Q1

我们通过以下公式定义 **离群点**：

- 大于 Q3 $+$（$1.5\times$ IQR）的值
- 小于 Q1 $-$（$1.5\times$ IQR）的值

### 箱线图

箱线图使用四分位数的信息展示变量的分布。

在箱线图中，箱体的下限位于 Q1，上限位于 Q3。箱体中间的水平线对应 Q2（等同于中位数）。这在下面的箱线图中可以看到。

```python
sns.boxplot(data=wb, y='Gross domestic product: % growth : 2016');
```

[第 $1^{st}$ 四分位数 $-$（$1.5\times$ IQR）] 与 [第 $3^{rd}$ 四分位数 $+$（$1.5\times$ IQR）] 称为**围栏（fences）**。**须线（whiskers）**会延伸到仍落在围栏内部的最极端数据点，因此它们落*在实际观测值上*，而不是落在围栏本身的位置——对于上面的图来说，须线末端位于 $-3.1$ 和 $8.5$，而不是 $-3.125$ 和 $9.075$。它们代表“正常”数据（即排除异常值后的数据点）的上下范围。

箱形图包含的各种信息形式可以总结如下：

![An annotated box plot showing outliers, whiskers, and quartiles.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/box_plot_diagram_updated_2.png)

### 并排箱线图

并排绘制箱形图可以让我们比较不同类别中的分布。换句话说，它们使我们能够在一次可视化中同时绘制一个定性变量和一个定量变量。

在`seaborn`中，我们可以通过指定一个x列和一个y列轻松创建并排图表。

在下面的例子中，我们绘制了定量变量GDP %增长在不同类别（在本例中为不同大陆）中的分布。

```python
sns.boxplot(data=wb, x="Continent", y='Gross domestic product: % growth : 2016');
```

### 小提琴图

小提琴图只是带有平滑密度曲线的箱型图。宽度表示点的密度。Q1、中位数、Q3 和须线仍然存在，只是最初难以看到。

```python
sns.violinplot(data=wb, y="Gross national income per capita, Atlas method: $: 2016");
```

仔细观察上面小提琴图的中心垂直条；三个四分位数和“须线”仍然存在！

> **note — 小提琴图或箱线图能展示模态吗？**
> 小提琴图**可以**展示模态（modality），而箱线图**不能**！上方小提琴图中的分布（可以说）是多峰的。我们在中位数附近看到一个峰值/模态，在更高数值处还有另外两个。仅凭同一数据的箱线图你是无法看出这一点的（我们在前面的笔记中也曾将同一分布绘制成箱线图）。
>
> ![同一组数据被绘制了两次，左侧为箱线图，右侧为小提琴图。](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/box_vs_violin_width.png)
>
> 注意，箱线图中箱体的宽度没有任何含义，但小提琴图的宽度是有意义的，它能告诉我们数据点在特定取值范围内的密度！
>
> 既然小提琴图包含了箱线图的全部信息，还额外提供了关于模态/数据点密度的信息，你可能会好奇为什么我们仍然使用箱线图。选择箱线图还是小提琴图，取决于数据点密度对你想要可视化的分布而言是否为有用信息。如果数据点密度并不重要，它反而可能分散读者对你想要突出的分布特征的注意力。

## 核密度估计（2026 年秋季学期选修）

通常，我们希望识别分布中的总体趋势，而不是专注于细节。平滑分布有助于概括数据的结构并消除噪声。

### KDE 理论

一种**核密度估计（KDE）**是一种光滑的、连续的函数，用于逼近一条曲线。它允许我们表示分布中的一般趋势，而不专注于细节，这对于分析数据集的整体结构非常有用。

更正式地说，KDE 尝试逼近我们的数据集所从中抽取的底层**概率分布**。你可能在其他课程中遇到过概率分布的概念；如果没有，我们将在下一讲中详细讨论它。目前，你可以将概率分布视为我们采样我们数据集中的特定值的可能性的描述。

KDE 曲线估计随机变量的概率密度函数。考虑下面的例子，我们使用 `sns.displot` 同时绘制了一个直方图（包含我们实际收集的数据点）和一个 KDE 曲线（表示从中抽取数据的*近似*概率分布），使用世界银行数据集 (`wb`) 中的数据。

<details>
<summary>点击查看代码</summary>

```python
import polars as pl
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# The file's first column is an unnamed row label, which we drop
wb = pl.read_csv("data/world_bank.csv").drop("")
wb = wb.rename({'Antiretroviral therapy coverage: % of people living with HIV: 2015':"HIV rate",
                'Gross national income per capita, Atlas method: $: 2016':'gni'})
wb.head()
```

</details>

```python
import polars as pl
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# The file's first column is an unnamed row label, which we drop
wb = pl.read_csv("data/world_bank.csv").drop("")
wb = wb.rename({'Antiretroviral therapy coverage: % of people living with HIV: 2015':"HIV rate",
                'Gross national income per capita, Atlas method: $: 2016':'gni'})
wb.head()
```

```
shape: (5, 47)
┌───────────┬──────────┬───────────┬───────────┬───┬───────────┬───────────┬───────────┬───────────┐
│ Continent ┆ Country  ┆ Primary   ┆ Primary   ┆ … ┆ Children  ┆ Children  ┆ Tuberculo ┆ Tuberculo │
│ ---       ┆ ---      ┆ completio ┆ completio ┆   ┆ sleeping  ┆ with      ┆ sis:      ┆ sis:      │
│ str       ┆ str      ┆ n rate:   ┆ n rate:   ┆   ┆ under     ┆ fever     ┆ Treatment ┆ Cases     │
│           ┆          ┆ Male:…    ┆ Femal…    ┆   ┆ treate…   ┆ receiving ┆ succes…   ┆ detection │
│           ┆          ┆ ---       ┆ ---       ┆   ┆ ---       ┆ …         ┆ ---       ┆ …         │
│           ┆          ┆ f64       ┆ f64       ┆   ┆ f64       ┆ ---       ┆ f64       ┆ ---       │
│           ┆          ┆           ┆           ┆   ┆           ┆ f64       ┆           ┆ f64       │
╞═══════════╪══════════╪═══════════╪═══════════╪═══╪═══════════╪═══════════╪═══════════╪═══════════╡
│ Africa    ┆ Algeria  ┆ 106.0     ┆ 105.0     ┆ … ┆ null      ┆ null      ┆ 88.0      ┆ 80.0      │
│ Africa    ┆ Angola   ┆ null      ┆ null      ┆ … ┆ 25.9      ┆ 28.3      ┆ 34.0      ┆ 64.0      │
│ Africa    ┆ Benin    ┆ 83.0      ┆ 73.0      ┆ … ┆ 72.7      ┆ 25.9      ┆ 89.0      ┆ 61.0      │
│ Africa    ┆ Botswana ┆ 98.0      ┆ 101.0     ┆ … ┆ null      ┆ null      ┆ 77.0      ┆ 62.0      │
│ Africa    ┆ Burundi  ┆ 58.0      ┆ 66.0      ┆ … ┆ 53.8      ┆ 25.4      ┆ 91.0      ┆ 51.0      │
└───────────┴──────────┴───────────┴───────────┴───┴───────────┴───────────┴───────────┴───────────┘
```

```python
import seaborn as sns
import matplotlib.pyplot as plt

sns.displot(data = wb, x = 'HIV rate', \
                       kde = True, stat = "density")

plt.title("Distribution of HIV rates");
```

请注意，当直方图的箱子较高时，平滑的核密度估计曲线也较高。你可以认为核密度估计曲线的条高度代表了我们随机抽取对应值的数据点的“概率”。这直觉上很合理——如果我们已经收集了更多具有特定值的数据点（导致高直方图箱），那么如果我们随机抽取另一个数据点，我们更有可能抽取一个具有类似值的数据点（导致高核密度估计曲线）。

![Stacked histograms of the same dataset with increasing sample sizes (10 to 50,000), showing that larger samples produce a smoother and more clearly bimodal distribution.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/example_dataset_with_increasing_sample_size.png)

上面的可视化还可以提供另一种理解核密度估计的方式。当样本量非常少（N=10）时，直方图看起来不规则，无法清晰揭示底层分布。随着样本量增加（N=100、N=500、N=50,000），整体形状变得更加稳定和平滑，使得真实分布更容易被看到。核密度估计旨在在样本量不大时仍捕捉这种底层形状。

概率密度函数下的面积应始终积分等于1，代表分布的总概率始终应总和为100%。因此，核密度估计曲线下的面积始终为1。

### 构建 KDE

我们使用三个步骤进行核密度估计。

1. 在每个数据点处放置一个核。
2. 将核归一化，使总面积为1（所有核的和）。
3. 求和归一化的核。

我们稍后会解释“核”的含义。

为了简化操作，让我们为一个小的人工生成的数据集构造核密度估计，包含5个数据点：$[2.2, 2.8, 3.7, 5.3, 5.7]$。在下面的图中，每个竖直的条表示一个数据点。

<details>
<summary>点击查看代码</summary>

```python
data = [2.2, 2.8, 3.7, 5.3, 5.7]

sns.rugplot(data, height=0.3)

plt.xlabel("Data")
plt.ylabel("Density")
plt.xlim(-3, 10)
plt.ylim(0, 0.5);
```

</details>

```python
data = [2.2, 2.8, 3.7, 5.3, 5.7]

sns.rugplot(data, height=0.3)

plt.xlabel("Data")
plt.ylabel("Density")
plt.xlim(-3, 10)
plt.ylim(0, 0.5);
```

我们的目标是创建以下KDE曲线，它是由`sns.kdeplot`自动生成的。

<details>
<summary>点击查看代码</summary>

```python

plt.xlabel("Data")
plt.xlim(-3, 10)
plt.ylim(0, 0.5)

sns.kdeplot(data, bw_method=0.65) 
sns.histplot(data, stat='density', bins=2);
```

</details>

```python

plt.xlabel("Data")
plt.xlim(-3, 10)
plt.ylim(0, 0.5)

sns.kdeplot(data, bw_method=0.65) 
sns.histplot(data, stat='density', bins=2);
```

或者，我们也可以使用 `sns.histplot`。通过请求在直方图上添加 KDE，只需一次调用并使用 `kde=True` 以及一些额外的关键词，即可得到非常相似的结果：

<details>
<summary>点击查看代码</summary>

```python

plt.xlabel("Data")
plt.xlim(-3, 10)
plt.ylim(0, 0.5)

sns.histplot(data, bins=2, kde=True, stat="density", kde_kws=dict(cut=3, bw_method=0.65));
```

</details>

```python

plt.xlabel("Data")
plt.xlim(-3, 10)
plt.ylim(0, 0.5)

sns.histplot(data, bins=2, kde=True, stat="density", kde_kws=dict(cut=3, bw_method=0.65));
```

#### 第 1 步：在每个数据点处放置一个核函数

为了开始生成密度曲线，我们需要选择一个 **内核** 和 **带宽值 ($\alpha$)**。这两种是什么确切的意思？

**内核** 是一种密度曲线。它是尝试捕捉我们在抽样数据中每个数据点随机性的数学函数。为了解释这意味着什么，考虑我们数据集中的 *一个* 数据点：$2.2$。我们通过在现实世界中随机抽样一些信息来获得这个数据点（你可以想象 $2.2$ 表示实验中取的单个测量值）。如果我们抽取一个新的数据点，我们可能会得到一个略有不同的值。它可能高于 $2.2$，也可能低于 $2.2$。我们假设未来的任何抽样数据点在值上很可能与我们已经抽取的数据相似。这意味着我们的 *内核* ——我们对随机抽取任何新值的概率的描述——将在我们已经抽取但仍有非零概率在其上下方的数据点处达到最大值。任何内核下的面积都应积分到 1，表示抽取新数据点的总概率。

**带宽值**，通常表示为 $\alpha$，代表内核的宽度。一个大的 $\alpha$ 值将导致一个宽的、短的内核函数，而一个小值将导致一个窄的、高的内核。

下面，我们在数据点 $2.2$ 上放置一个 **高斯内核**，用橙色绘制。高斯内核只是正态分布，你在 Data 8 中可能称之为钟形曲线。

<details>
<summary>点击查看代码</summary>

```python

def gaussian_kernel(x, z, a):
    # We'll discuss where this mathematical formulation came from later
    return (1/np.sqrt(2*np.pi*a**2)) * np.exp((-(x - z)**2 / (2 * a**2)))

# Plot our datapoint
sns.rugplot([2.2], height=0.3)

# Plot the kernel
x = np.linspace(-3, 10, 1000)
plt.plot(x, gaussian_kernel(x, 2.2, 1))

plt.xlabel("Data")
plt.ylabel("Density")
plt.xlim(-3, 10)
plt.ylim(0, 0.5);
```

</details>

```python

def gaussian_kernel(x, z, a):
    # We'll discuss where this mathematical formulation came from later
    return (1/np.sqrt(2*np.pi*a**2)) * np.exp((-(x - z)**2 / (2 * a**2)))

# Plot our datapoint
sns.rugplot([2.2], height=0.3)

# Plot the kernel
x = np.linspace(-3, 10, 1000)
plt.plot(x, gaussian_kernel(x, 2.2, 1))

plt.xlabel("Data")
plt.ylabel("Density")
plt.xlim(-3, 10)
plt.ylim(0, 0.5);
```

为了开始创建我们的核密度估计，我们在数据集中的*每个*数据点上放置一个核。对于包含5个数据点的我们的数据集，我们将有5个核。

<details>
<summary>点击查看代码</summary>

```python

# You will work with the functions below in Lab 4
def create_kde(kernel, pts, a):
    # Takes in a kernel, set of points, and alpha
    # Returns the KDE as a function
    def f(x):
        output = 0
        for pt in pts:
            output += kernel(x, pt, a)
        return output / len(pts) # Normalization factor
    return f

def plot_kde(kernel, pts, a):
    # Calls create_kde and plots the corresponding KDE
    f = create_kde(kernel, pts, a)
    x = np.linspace(min(pts) - 5, max(pts) + 5, 1000)
    y = [f(xi) for xi in x]
    plt.plot(x, y);
    
def plot_separate_kernels(kernel, pts, a, norm=False):
    # Plots individual kernels, which are then summed to create the KDE
    x = np.linspace(min(pts) - 5, max(pts) + 5, 1000)
    for pt in pts:
        y = kernel(x, pt, a)
        if norm:
            y /= len(pts)
        plt.plot(x, y)
    
    plt.show();
    
plt.xlim(-3, 10)
plt.ylim(0, 0.5)
plt.xlabel("Data")
plt.ylabel("Density")

plot_separate_kernels(gaussian_kernel, data, a = 1)
```

</details>

```python

# You will work with the functions below in Lab 4
def create_kde(kernel, pts, a):
    # Takes in a kernel, set of points, and alpha
    # Returns the KDE as a function
    def f(x):
        output = 0
        for pt in pts:
            output += kernel(x, pt, a)
        return output / len(pts) # Normalization factor
    return f

def plot_kde(kernel, pts, a):
    # Calls create_kde and plots the corresponding KDE
    f = create_kde(kernel, pts, a)
    x = np.linspace(min(pts) - 5, max(pts) + 5, 1000)
    y = [f(xi) for xi in x]
    plt.plot(x, y);
    
def plot_separate_kernels(kernel, pts, a, norm=False):
    # Plots individual kernels, which are then summed to create the KDE
    x = np.linspace(min(pts) - 5, max(pts) + 5, 1000)
    for pt in pts:
        y = kernel(x, pt, a)
        if norm:
            y /= len(pts)
        plt.plot(x, y)
    
    plt.show();
    
plt.xlim(-3, 10)
plt.ylim(0, 0.5)
plt.xlabel("Data")
plt.ylabel("Density")

plot_separate_kernels(gaussian_kernel, data, a = 1)
```

#### 第 2 步：将核函数归一化，使总面积为 1

在前面，我们说过 *每个* 核的面积为1。在此之前，我们也说过我们的目标是使用这些核构造一条KDE曲线，其*总*面积为1。如果我们直接按原样对这些核求和，我们将生成一条KDE曲线，其积分面积为(5个核) $\times$ （每个核的面积为1）= 5。为了避免这种情况，我们将对每个核进行**归一化**。这涉及将每个核乘以 $\frac{1}{\#\:\text{datapoints}}$。

在下面的单元格中，我们将我们的5个核中的每一个乘以 $\frac{1}{5}$ 来应用归一化。

<details>
<summary>点击查看代码</summary>

```python
plt.xlim(-3, 10)
plt.ylim(0, 0.5)
plt.xlabel("Data")
plt.ylabel("Density")

# The `norm` argument specifies whether or not to normalize the kernels
plot_separate_kernels(gaussian_kernel, data, a = 1, norm = True)
```

</details>

```python
plt.xlim(-3, 10)
plt.ylim(0, 0.5)
plt.xlabel("Data")
plt.ylabel("Density")

# The `norm` argument specifies whether or not to normalize the kernels
plot_separate_kernels(gaussian_kernel, data, a = 1, norm = True)
```

#### 第 3 步：对归一化后的核函数求和

我们的 KDE 曲线是归一化核的总和。注意到最终曲线与我们之前看到的 `sns.kdeplot` 生成的图完全相同！

<details>
<summary>点击查看代码</summary>

```python
plt.xlim(-3, 10)
plt.ylim(0, 0.5)
plt.xlabel("Data")
plt.ylabel("Density")

plot_kde(gaussian_kernel, data, a=1)
```

</details>

```python
plt.xlim(-3, 10)
plt.ylim(0, 0.5)
plt.xlabel("Data")
plt.ylabel("Density")

plot_kde(gaussian_kernel, data, a=1)
```

请注意，将核函数相加然后进行归一化等价于此操作。

### KDE 的数学记号

![KDE formula](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/kde_function.png)

上述给出了一个通用的“核密度估计公式”函数。

1. $f_{\alpha}(x)$是最终结果。$\rightarrow$为任意x值处最终核密度估计曲线的**高度**。

2. $K_{\alpha}(x, x_i)$是以观察值`i`为中心的核。
    - 每个核单独的面积为1。
    - x表示数轴上的任意数。它是我们函数的输入。
3. $n$是我们拥有的观察数据点的数量。
    - 我们将其乘以$\frac{1}{n}$，以确保核密度估计的总面积仍为1。
4. 每个$x_i \in \{x_1, x_2, \dots, x_n\}$代表一个观察数据点。
    - 这些就是我们通过在这些点上求和多个中心化的核来创建核密度估计的依据。

* $\alpha$（alpha）是带宽或平滑参数。

对于我们的目的来说，**核函数**是一个有效的密度函数。这意味着它：

- 对所有输入必须是非负的。
- 必须积分等于1。

#### 高斯核

最常见的核函数是**高斯核函数**。高斯核函数等同于高斯概率密度函数（正态分布），以观测到的值为中心，标准差为 $\alpha$（这被称为**带宽**超参数）。

$$K_a(x, x_i) = \frac{1}{\sqrt{2\pi\alpha^{2}}}e^{-\frac{(x-x_i)^{2}}{2\alpha^{2}}}$$

在这个公式中：

* $x$（无下标）表示我们的图中 x 轴上的任意值
* $x_i$ 表示我们数据集的第 $i$ 个数据点。它是我们数据抽样过程中实际收集的那些值之一。在我们之前的例子中，$x_i=2.2$。那些上过概率课的同学可能会认出 $x_i$ 为正态分布的**均值**。
* 每个核函数都以我们的观测值为中心，因此其分布均值为 $x_i$。
* $\alpha$ 是带宽超参数，代表核函数的宽度。更正式地，$\alpha$ 是高斯曲线的**标准差**。
    * 较大的 $\alpha$ 值会生成更宽更矮的核函数——当内核相加时，这会导致更平滑的核密度估计。
    * 较小的 $\alpha$ 值会生成更窄更高的核函数，以及更嘈杂的核密度估计。

这个（坦白说有些吓人）的公式的细节不如理解其在核密度估计中的作用重要——这个方程给了我们每个核函数的形状。

**高斯核，$\alpha$ = 0.1:**

![Gaussian kernel with alpha=0.1](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/gaussian_0.1.png)

**高斯核，$\alpha$ = 1：**

![Gaussian kernel with alpha=1](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/gaussian_1.png)

**高斯核，$\alpha$ = 2：**

![Gaussian kernel with alpha=2](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/gaussian_2.png)

**高斯核， $\alpha$ = 5:**

![Gaussian kernel with alpha=5](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/gaussian_5.png)

#### 矩形核（Boxcar Kernel）

内核的另一个例子是 **Boxcar 核**。Boxcar 核对观测窗口内的点赋予均匀密度，而其他地方的密度为 0。下面是中心在 $x_i$、带宽为 $\alpha$的 Boxcar 核的方程。

$$
K_a(x, x_i) = \begin{cases}
        \frac{1}{\alpha}, & |x - x_i| \le \frac{\alpha}{2}\\
        0, & \text{else }
    \end{cases}
$$

Boxcar 核在实践中很少使用——我们在这里包括它是为了演示核函数可以采用你想要的任何形式，前提是它积分等于 1 且不会输出负值。

<details>
<summary>点击查看代码</summary>

```python

def boxcar_kernel(alpha, x, z):
    return (((x-z)>=-alpha/2)&((x-z)<=alpha/2))/alpha

xs = np.linspace(-5, 5, 200)
alpha=1
kde_curve = [boxcar_kernel(alpha, x, 0) for x in xs]
plt.plot(xs, kde_curve);
```

</details>

```python

def boxcar_kernel(alpha, x, z):
    return (((x-z)>=-alpha/2)&((x-z)<=alpha/2))/alpha

xs = np.linspace(-5, 5, 200)
alpha=1
kde_curve = [boxcar_kernel(alpha, x, 0) for x in xs]
plt.plot(xs, kde_curve);
```

右边的图表展示了如果我们使用带有带宽 $\alpha$ = 1 的 Boxcar 核，5 点数据集的密度曲线原本会是什么样子。

**KDE：**

![KDE of toy data with Gaussian kernel and alpha=1.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/gaussian_kernel.png)

**矩形核：**

![KDE of toy data with Boxcar kernel and alpha=1.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_1/images/boxcar_kernel.png)

在完成本节关于 KDE 的内容之前，有必要注意其用于可视化分布的一些缺点：

- 它们会制造信息：KDE 图可以让分布看起来比实际更宽、更高或更短。

- 它们会隐藏有趣的模式：一个小峰可能是一个值得调查的有趣模式，但KDE会将其模糊。

- 它们会给人一种虚假的自信感：基于n=10的KDE曲线可以看起来与基于n=10,000的曲线一样平滑，有可能掩盖我们数据量非常少的实际情况。

我们将在下一讲继续讨论可视化！
