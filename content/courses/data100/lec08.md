> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — Learning Outcomes**
> - 使用变换分析两个变量之间的关系。
> - 根据可视化理论概念评估可视化的质量。

## 定量变量之间的关系

到目前为止，我们已经讨论了如何可视化单变量分布。超越这一点，我们想要了解变量之间的**关系**（即双变量或多变量分布）

下面的图表是单变量、双变量和多变量分布的高级概述。

![Illustration of what plots are appropriate based on the variables being used.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/distribution_summary.png)

#### 散点图

**散点图**是表示两个定量变量之间关系的最有用的工具之一。它们在评估变量之间关系的强度或相关性方面尤为重要。这些关系知识随后可以促使我们在建模过程中做出决策。

在 `matplotlib` 中，我们使用函数 `plt.scatter` 来生成散点图。请注意，在下面的示例（使用来自 World Bank 数据集 `wb` 的数据）中，与我们绘制单变量分布的示例不同，现在我们指定要沿 x 轴 *和* y 轴绘制的数值序列。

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
plt.scatter(wb["per capita: % growth: 2016"], \
            wb['Adult literacy rate: Female: % ages 15 and older: 2005-14'])

plt.xlabel("% growth per capita")
plt.ylabel("Female adult literacy rate")
plt.title("Female adult literacy against % growth");
```

在 `seaborn` 中，我们调用函数 `sns.scatterplot`。我们使用 `x` 和 `y` 参数分别指示沿 x 轴和 y 轴绘制的数值。通过使用 `hue` 参数，我们可以指定一个用于为每个散点着色的第三个变量。

```python
sns.scatterplot(data = wb, x = "per capita: % growth: 2016", \
               y = "Adult literacy rate: Female: % ages 15 and older: 2005-14", 
               hue = "Continent")

plt.title("Female adult literacy against % growth");
```

##### 过绘制（Overplotting）

虽然上面的图表传达了两个绘图变量之间的总体关系，但它们都存在一个主要局限——**过拟合**。过拟合发生在具有相似数值的散点相互堆叠在一起，使难以看到可视化中实际绘制的散点数量。注意在图表的右上角区域，我们很难轻易知道到底绘制了多少个点。这使得我们的可视化难以解释。

我们有几种方法来帮助减少过拟合：

* 通过减小散点标记的大小可以提高可读性。我们通过为 `plt.scatter` 或 `sns.scatterplot` 的 `s` 参数设置一个新值来实现这一点。
* **抖动** 是向所有 x 和 y 值添加少量随机噪声的小过程，以轻微偏移每个数据点的位置。通过对所有数据进行少量距离的随机偏移，我们可以更清晰地辨别各个点，而不会改变原始数据集的主要趋势。

在下面的单元格中，我们首先使用 `np.random.uniform` 抖动数据，然后用较小的标记重新绘制它。生成的图表更容易解释。

```python
# Setting a seed ensures that we produce the same plot each time
# This means that the course notes will not change each time you access them
np.random.seed(150)

# This call to np.random.uniform generates random numbers between -1 and 1
# We add these random numbers to the original x data to jitter it slightly
x_noise = np.random.uniform(-1, 1, len(wb))
jittered_x = wb["per capita: % growth: 2016"] + x_noise

# Repeat for y data
y_noise = np.random.uniform(-5, 5, len(wb))
jittered_y = wb["Adult literacy rate: Female: % ages 15 and older: 2005-14"] + y_noise

# Setting the size parameter `s` changes the size of each point
plt.scatter(jittered_x, jittered_y, s=15)

plt.xlabel("% growth per capita (jittered)")
plt.ylabel("Female adult literacy rate (jittered)")
plt.title("Female adult literacy against % growth");
```

#### `lmplot` 与 `jointplot`

`seaborn` 还包括几个内置函数来创建更复杂的散点图。两个最常用的例子是 `sns.lmplot` 和 `sns.jointplot`。

`sns.lmplot` 在一个函数调用中绘制散点图 *和* 线性回归线。我们将在几节课中讨论线性回归。

```python
sns.lmplot(data = wb, x = "per capita: % growth: 2016", \
           y = "Adult literacy rate: Female: % ages 15 and older: 2005-14")

plt.title("Female adult literacy against % growth");
```

`sns.jointplot` 创建一个具有三个组件的可视化：散点图、x 值的分布直方图和 y 值的分布直方图。

```python
sns.jointplot(data = wb, x = "per capita: % growth: 2016", \
           y = "Adult literacy rate: Female: % ages 15 and older: 2005-14")

# plt.suptitle allows us to shift the title up so it does not overlap with the histogram
plt.suptitle("Female adult literacy against % growth")
plt.subplots_adjust(top=0.9);
```

#### 六边形分箱图（Hex plots）

对于具有非常大量数据点的数据集，抖动不太可能完全解决过度绘图的问题。在这些情况下，我们可以通过数据的*密度*来尝试可视化数据，而不是显示每个单独的数据点。

**六边形图** 可以被认为是显示两个变量联合分布的二维直方图。这在处理非常密集的数据时特别有用。在六边形图中，x-y 平面被分成六边形。颜色较深的六边形表示更高的数据密度——也就是说，更多数据点位于六边形所包围的区域内。

我们可以使用带有 `kind` 参数的修改版 `sns.jointplot` 来生成六边形图。

```python
sns.jointplot(data = wb, x = "per capita: % growth: 2016", \
              y = "Adult literacy rate: Female: % ages 15 and older: 2005-14", \
              kind = "hex")

# plt.suptitle allows us to shift the title up so it does not overlap with the histogram
plt.suptitle("Female adult literacy against % growth")
plt.subplots_adjust(top=0.9);
```

#### 等高线图

**等高线图** 是绘制两个变量联合分布的另一种方式。等高线图的解读方式类似于 [等高线地图](https://gisgeography.com/contour-lines-topographic-map/)。每条等高线代表该区域内数据点密度相同的区域。标记为较深颜色的等高线代表该区域内数据点更多（更高的密度）。

`sns.kdeplot` 将会在我们指定了 x 和 y 数据后生成等高线图。

```python
sns.kdeplot(data = wb, x = "per capita: % growth: 2016", \
            y = "Adult literacy rate: Female: % ages 15 and older: 2005-14", \
            fill = True)

plt.title("Female adult literacy against % growth");
```

## 变换

我们现在已经深入地介绍了可视化，深入研究了各种形式的可视化、绘图库以及高层理论。

我们做了很多这些工作是为了从数据中找出见解，这在课程后期我们开始构建数据模型时将是必要的。两个变量之间的强图形相关性暗示了一个潜在的关系，我们可能想要更详细地研究它。然而，仅依赖视觉关系是有限的——并非所有图表都显示关联。异常值和其他统计异常的存在使得数据解释变得困难。

**变换** 是操纵数据以在变量之间找到显著关系的过程。这些变换通常是通过对变量应用数学函数来完成的，这些函数会“变换”其可能值的范围并突出一些之前隐藏在数据中的关联。

为了理解为什么我们可能想要变换数据，考虑下面这张人口密度与国民人均收入的图表。

```python

# Some data cleaning to help with the next example
df = wb.select(
    pl.col("Population density: people per sq. km: 2016").alias("density"),
    pl.col("gni"),
).drop_nulls().filter(
    (pl.col("density") > 0) & (pl.col("gni") > 0)
)

plt.scatter(df["density"], df["gni"])

plt.xlabel("Population density: people per sq. km")
plt.ylabel("Gross national income per capita")
plt.title("Gross national income per capita against population density");
```

这个图难以解释有两个原因：

* 可视化中显示的数据几乎被“压扁”了——它严重集中在图的左下角区域。少数非常大的值拉伸了水平和垂直轴。
* 很难概括两个绘图变量之间的清晰关系。我们无法详细描述这个趋势的具体情况。

通过转换，我们可以更清晰地可视化这些数据，这反过来将使我们能够描述我们感兴趣的变量之间的底层关系。

我们最常用的一种方法是将关系**线性化**。如果我们找到一种转换，使两个变量的散点图线性化，我们就可以“回溯”找到变量之间的精确关系。这在两个主要方面帮助我们。首先，线性关系特别简单易于解释——我们对线性趋势的斜率和截距代表什么，以及它们如何帮助我们理解两个变量之间的关系有直观的认识。其次，线性关系是线性模型的基础。我们将在下周详细探讨线性建模。正如我们很快就会看到的，当我们处理线性化数据时，线性模型会变得更加有效。

### 线性化与应用变换

要线性化关系，首先要问自己：什么让数据是非线性的？对于可视化中的每个变量重复这个问题是有帮助的。

让我们从考虑我们上面图中的人均毛国民收入变量开始。它位于*垂直*轴上，沿着它看去，我们可以看到大多数国家被挤在底部，而少数非常大的收入将轴向上拉伸。垂直轴的尺度也被少数大的异常y值扭曲了。

如果我们将这些异常值相对于数据的主体减小，我们就可以减少垂直轴的扭曲。我们如何做到这一点？我们需要一种转换，它会：

* 显著减少大 y 值的数量。
* 不要对小 y 值进行大幅度数量的改变。

产生这一结果的一种函数是**对数变换**。当我们取大数值的对数时，原数值在数量上会大幅减少。相反，当我们取小数值的对数时，原数值在数量上不会改变得那么显著（为了说明这一点，请考虑 $\log{(100)} = 4.61$ 与 $\log{(10)} = 2.3$ 的区别）。

在 Data 100（以及大多数高等 STEM 课程）中，$\log$ 用于指代以 $e$ 为底的自然对数。

```python

# np.log takes the logarithm of an array or Series
plt.scatter(df["density"], np.log(df["gni"]))

plt.xlabel("Population density: people per sq. km")
plt.ylabel("Log(gross national income per capita)")
plt.title("Log(GNI per capita) against population density");
```

在对我们的 y 值取对数之后，我们的绘图在垂直尺度上看起来更加平衡。我们不再有许多数据点聚集在一端，而只有几个极端值的异常值。

让我们对 x 值重复这个推理。仅考虑绘图的水平轴，可以注意到许多数据点集中在小 x 值。只有少数数据点位于 x 的更大值。

如果我们将这些大的 x 值进一步“压缩”，我们就不会在 x 轴的一个区域看到密集的聚集。我们需要一个变换，它将：

* 减少大 x 值的数量，以便这些数据点在水平尺度上更广泛地分布，
* 不要实质性地改变小 x 值的尺度。

我们可以再次应用**对数变换**。大值在比例上会以比小值大得多的幅度减小。

```python

# Apply a log transformation to both the x and y values
plt.scatter(np.log(df["density"]), np.log(df["gni"]))

plt.xlabel("Log(population density: people per sq. km)")
plt.ylabel("Log(gross national income per capita)")
plt.suptitle("Log(GNI per capita) against Log(population density)")
plt.subplots_adjust(top=0.9);
```

我们的散点图看起来好多了！现在，我们在横轴上绘制原始x值的对数，在纵轴上绘制原始y值的对数。变换已减少了先前扭曲我们坐标轴的大值的影响。

现在让我们考虑另一个例子，其中变换揭示了近似的*线性*关系。考虑15岁以下数学水平最低的百分比与人均国民生产总值之间的关系。

从这个例子中我们可以得到什么？在人均国民生产总值的对数之后，这两个变量大致呈线性关系。如果我们将原始数学水平值表示为 $x$，将原始未变换的人均国民生产总值表示为 $y$，我们可以使用线性拟合的标准形式来表达这种关系：

$$\log(y) = mx + b$$

其中 $m$ 表示线性拟合的斜率，而 $b$ 表示截距。

下面的单元格计算了我们变换数据的 $m$ 和 $b$。我们将在未来的讲座中讨论如何生成此代码。

```python

# The code below fits a linear regression model. We'll discuss it at length in a future lecture
from sklearn.linear_model import LinearRegression

model_df = wb.select(
    pl.col(
        "Students at lowest proficiency on PISA: Mathematics: % of 15 year-olds: 2015"
    ).alias("math"),
    pl.col("gni"),
).drop_nulls().filter(pl.col("gni") > 0)

model = LinearRegression()
model.fit(model_df[["math"]], np.log(model_df["gni"]))
m, b = model.coef_[0], model.intercept_

print(f"The slope, m, of the transformed data is: {m}")
print(f"The intercept, b, of the transformed data is: {b}")

model_df = model_df.sort("math")

plt.scatter(
    model_df["math"],
    np.log(model_df["gni"]),
    label="Transformed data"
)
plt.plot(
    model_df["math"],
    m * model_df["math"] + b,
    c="red",
    label="Linear regression"
)
plt.xlabel("% of 15-year-olds at lowest math proficiency")
plt.ylabel("Log(gross national income per capita)")
plt.legend();
```

```
The slope, m, of the transformed data is: -0.04080981365001037
The intercept, b, of the transformed data is: 10.416008267765228
```

如果我们想要了解原始变量之间在被转换之前的底层关系，我们可以简单地重新排列上面的线性表达式！

回想我们原始 x 值和变换后的 y 值之间的线性关系。

$$\log(y) = mx + b$$

通过重新排列方程，我们找到了未转换变量 $x$ 和 $y$ 之间的关系。

$$y = e^{mx+b} = e^{mx}e^b$$

当我们插入上面计算出的 $m$ 和 $b$ 的值时，就会发生一些有趣的事情。

<details>
<summary>点击查看代码</summary>

```python

# Now, plug the values for m and b into the relationship between the untransformed x and y
plt.scatter(
    model_df["math"],
    model_df["gni"],
    label="Untransformed data"
)
plt.plot(
    model_df["math"],
    np.exp(m * model_df["math"] + b),
    c="red",
    label="Modeled relationship"
)
plt.xlabel("% of 15-year-olds at lowest math proficiency")
plt.ylabel("Gross national income per capita")
plt.legend();
```

</details>

```python

# Now, plug the values for m and b into the relationship between the untransformed x and y
plt.scatter(
    model_df["math"],
    model_df["gni"],
    label="Untransformed data"
)
plt.plot(
    model_df["math"],
    np.exp(m * model_df["math"] + b),
    c="red",
    label="Modeled relationship"
)
plt.xlabel("% of 15-year-olds at lowest math proficiency")
plt.ylabel("Gross national income per capita")
plt.legend();
```

我们找到了我们原始变量之间——数学能力与人均国民总收入——之间的关系！

变换是强大的工具，可以更详细地了解我们的数据。为了总结我们刚刚完成的工作：

* 我们识别出适当的变换，以**线性化**原始数据。
* 我们利用线性曲线的知识，计算变换后数据的斜率和截距。
* 我们使用此斜率和截距信息，从未变换数据中推导关系。

线性化将成为我们下周开始线性建模工作的重要工具。

### 补充说明

可视化需要大量的思考！

- 有许多用于可视化分布的工具。
    - 单个变量的分布：
        1. 地毯图
        2. 直方图
        3. 密度图
        4. 箱线图
        5. 小提琴图
    - 两个定量变量的联合分布：
        1. 散点图
        2. 六边形图
        3. 等高线图

本课程主要使用 `seaborn` 和 `matplotlib`。存在许多其他可视化库，其中 `plotly` 就是其中之一。

- `plotly` 可以非常容易地创建交互式图表。
- `plotly` 将偶尔出现在课堂代码、实验和作业中！

接下来，我们将深入探讨可视化背后的理论。

## 可视化理论

本节标志着转向本讲座第二大主题 - 可视化理论。我们将讨论可视化的抽象性质，并分析它们如何传达信息。

请记住，我们在可视化数据时有两个目标。本节在以下方面尤为重要：

1. 帮助我们理解数据和结果，
2. 与他人交流我们的结果和结论。

### 信息通道

可视化能够通过各种编码传达信息。在本讲座的剩余部分中，我们将研究颜色、标度、深度等的使用。

#### 地毯图中的编码

在之前对地毯图的讨论中，我们可能忽略的一个细节是编码的重要性。地毯图之所以有效，是因为它们利用线条粗细来编码频率。考虑以下图示：

![A dataframe is shown with an arrow pointing to lines, one per row labeled Mark (represents a datum). From there, another arrow points to values like 10x, 15px, and NONE labeled Encoding (Maps datum to visual position). Finally, a last arrow points to a rug plot.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/rugplot_encoding.png)

#### 多维编码

编码也适用于表示多维数据。注意以下可视化如何突出显示数据的四个不同“维度”：

- X 轴
- Y 轴
- 面积
- 颜色

![Example plot using four dimensions of the data.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/mutli_dim_encodings.png)

人类的视觉感知系统只能在三维平面上可视化数据，但如您所见，我们可以编码更多信息通道。

### 善用 X|Y 轴

#### 考虑数据的尺度

然而，我们应该小心不要通过操纵尺度或轴来误导数据中的关系。下图错误地描绘了同一个图上两个看起来是独立的关系。作者显然改变了y轴的尺度来误导观众。

![Two lines representing two differnt things, cancer screenings and abortions are shown overlapping with each other.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/wrong_scale_viz.png)

注意向下倾斜的线段包含数百万的值，而向上倾斜的线段只包含接近三十万的值。这些线不应该相交。

当数据的大小差异很大时，建议分析百分比而不是计数。以下图表正确显示了癌症筛查率和流产率的趋势。

![Now you can see that the cancer screen line is way above the line for abortions](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/good_viz_scale_1.png)

![Another way to visualize the percent change in the number of procedures, this time with a bar chart.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/good_viz_scale_2.png)

#### 揭示数据

优秀的可视化不仅要考虑数据的尺度，还要在轴的使用方式上最佳地传达信息。例如，数据科学家通常会设置特定的轴限来突出他们最感兴趣的可视化部分。

![Line plot showing COVID-19 cases from March 2020 to April 2021.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/unrevealed_viz.png)

![The same data is shown, this time zoomed in on March 2020 to May 2020.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/revealed_viz.png)

右侧的可视化捕捉了2020年3月冠状病毒病例的趋势。从仅看左侧的可视化，一个观众可能会错误地认为冠状病毒在2020年3月4日开始飙升。然而，第二个插图讲述了不同的故事——病例在接近2020年3月21日时上升。

### 善用颜色

颜色是可视化中另一个重要的特征，它所做的不仅仅是肉眼所见。

我们已经在散点图中探索了使用颜色来编码分类变量。现在让我们讨论颜色在新型可视化中，如色谱图和热图的使用。

世界上5-8%的红绿色盲患者，所以我们必须非常注意我们的配色方案。我们希望尽可能使这些方案易于访问。选择一组协同工作的颜色显然是一项具有挑战性的任务！

#### 色彩映射（Colormaps）

色彩映射是将像素数据映射到颜色值的函数，它们通常用于突出图像的不同部分。让我们研究一些色彩映射的属性。

**Jet 色彩映射：**

![Jet Colormap with vivid colors](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/jet_colormap.png)

**Viridis 色彩映射**

![Viridis Colormap with less bright colors.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/viridis_colormap.png)

Jet 色彩映射因容易误导而臭名昭著。虽然它看起来比 viridis 更鲜艳，但激进的颜色无法很好地编码数值数据。为了理解原因，让我们分析以下图像。

![Four different color palettes are used to show the same four sets of data.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/jet_four_by_four.png)

![Comparison of black and white with Jet.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/jet_3_images.png)

第一个图表比较了多种色图如何表示像素数据从高强度到低强度的转换。这些包括 jet 色图（第 a 行）和灰度（第 b 行）。请注意，灰度图像在平滑转换像素数据方面做得最好。jet 色图在这方面是最差的——第（a）行中的四个图像看起来像是由单个颜色组成的混合。

第一个图表中标记为（a）和（b）的图像中的差异也很明显。灰度图像在保留垂直线笔画的细微细节方面更好。此外，灰度在X射线扫描中更中性，因此更受欢迎。jet 色图中暗红色调的强度令人惊恐，表明出了问题。

为什么 jet 色图这么差？答案在于它的颜色组成对人眼的感觉如何。

**jet 色图感知**

![Jet colormap is perceived as a piecewise linear function.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/jet_perceptually_uniform.png)

**Viridis 色图感知**

![Viridis colormap is perceived as a straight line.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/viridis_perceptually_uniform.png)

jet 色图在很大程度上具有误导性，因为它不是感知均匀的。**感知均匀色图**具有这样的属性：如果像素数据从 0.1 变化到 0.2，感知变化与数据从 0.8 变化到 0.9 的感知变化相同。

请注意，所述的这种均匀性在 viridis 色图中显示的线性趋势中存在。另一方面，jet 色图在很大程度上是非线性的——这正是它被认为是一个更差的色图的原因。

#### 顺序型与发散型色彩映射

我们可以使用不同类型的彩色映射（colormaps），具体取决于我们想要用定量数据传达什么。

一个**顺序色图**在我们的数据从低到高进展时非常有用。颜色方案也应该从浅到深或从深到浅依次渐进。例如，定量值在月份和年份上的热力图可以使用越来越强烈的颜色来表示越来越大的值。

**发散色图** 在低值和高值都值得同等强调时非常有用。这些色图通常对中间值使用较浅的颜色，并在两端向极端值逐渐过渡更鲜明的颜色。例如，一张显示围绕有意义中间值的变化的地图可以对相反方向的变化使用对比色，并在中间值附近的值使用较浅颜色。

我们始终选择的色图应反映我们希望可视化传达的信息。

### 善用标记

在我们早期的多维编码讨论中，我们分析了一个具有四个伪维度的散点图：两个坐标轴、面积和颜色。这些是否适合使用？下面的图分析了人类眼睛能否很好地区分这些“标记”。

![Examples of markings.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/markings_viz.png)

本图表有一些关键要点

- 长度很容易区分。不要使用基线抖动的图表——保持一切轴对齐。
- 避免饼图！角度判断不准确。
- 面积和体积难以区分（面积图、词云等）。

### 善用条件分面（Conditioning）

Conditioning 是比较属于不同组别的数据的过程。我们以前在叠加分布、并排箱线图和带分类编码的散点图中见过这种情况。在这里，我们将介绍形式化这些例子的术语。

考虑这样一个例子，我们想要分析不同教育水平下男性和女性的收入收益。有多种方法来比较这些数据。

![Bar plot of earnings separated by gender.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/male_female_earnings_barplot.png)

![Scatterplot of earnings separated by gender.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/male_female_earnings_scatterplot.png)

柱状图是**并置**的例子：在同一刻度上并排放置多个图。散点图是**叠加**的例子：在其他密度曲线和散点图上方叠加多个图。

哪种更好取决于具体问题。这里，叠加使精确工资差从快速一瞥中非常明显。然而，许多复杂图表传达的信息有利于使用并置。下面是一个例子。

![Plot example with the geographic representation of the United States repeated multiple times.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/small_multiples.png)

### 善用上下文

伟大可视化的最后一个组成部分也许是最关键的——上下文的使用。在Data 8中，我们反复听到的最佳实践包括添加信息标题、轴标签和描述性说明。

一个可供发表的图（以及每张Data 100图）都需要：

- **信息标题（要点，而非描述）**，
- **轴标签**，
- 参考线、标记等，
- 图例（如适用），
- 描述数据的说明。

说明应该：

- 全面且自成一体，
- 描述已绘制的图表内容，
- 注意重要的特征，
- 描述从图表中得出的结论。

### 不良可视化示例

经过对众多良好可视化实践的审查，检查可视化元素的不当使用如何对解读产生负面影响也会很有帮助。

![Bad visualization showing candidates with party support.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/bad_vis1.png)

在本例中，颜色使用不当，导致难以区分和比较“Yes”类别与其他“No”类别。此外，类别顺序没有明确对齐，这使得观众更难快速理解结果。

![Bad visualization number of month since the start of 2017 and the highway vehicle miles traveled for all systems.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/bad_vis2.png)

在本例中，“自2017年初以来经过的月份”使读者难以解释时间线。此外，y轴上使用的科学记数法难以阅读，并且对于一般观众来说可能令人困惑。

![Bad visualization showing density of Mother's single years of age.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/visualization_2/images/bad_vis3.png)

在本例中，由于直方图的箱设置不当，数据看起来似乎缺失，这给人一种值缺失的印象，但实际上这种情况不太可能发生。
