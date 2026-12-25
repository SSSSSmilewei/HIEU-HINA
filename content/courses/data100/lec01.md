> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **注意 — 学习目标**
> - 熟悉 Data 100 的总体目标。
> - 理解数据科学生命周期的各个阶段。
> - 熟悉 `pandas` 和 `pandas` 语法。
> - 学习一个关键的数据结构：`Series`。

数据科学是一个跨学科领域，具有各种应用，并具有解决具有挑战性的社会问题的巨大潜力。通过培养数据科学技能，你可以 empowering 自己参与和推动塑造你的生活和社会的对话，无论这是反对气候变化、发起多样性倡议，还是其他方面。

数据科学领域正在迅速发展；现代数据科学中的许多关键技术基础是在21世纪早期普及的，你将在整个课程中学习它们。它在从科学和医学到体育等多个领域具有广泛的应用。

虽然数据科学具有巨大的潜力通过增强我们的批判性思维来解决社会面临的问题，但它也可以被用于模糊复杂的决策并强化历史趋势和偏差。本课程将敦促你考虑数据科学在其应用中的伦理。

数据科学本质上是人本中心的，并通过定量平衡权衡来促进决策。要可靠地量化事物，我们必须在每一步都适当使用和分析数据，在每一步都应用批判性思维和怀疑，并考虑我们的决策如何影响他人。

最终，数据科学是将以数据为中心、计算性和推断性思维应用于：

- 了解世界（科学）。
- 解决问题（工程）。

![Venn Diagram illustrating that Data Science is the combination of hacking skills, math and statistics knowledgw, and substantive expertise.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/intro_lec/images/venn.png)

掌握数据科学需要对理论有深入的理解，并牢固掌握领域专业知识。这门课程将帮助你建立前者——具体来说，是你技术知识的基础，让你能够将数据转化为对世界上最具挑战性和模糊性问题的有用见解。

> **note — 课程目标**
> - 为你修读伯克利高阶课程（**数据管理、机器学习和统计学**）打下基础。
> - 通过处理**真实世界的数据、工具与技术**的实践经验，助力你开启数据科学家职业生涯。
> - 赋予你运用计算思维和推断思维解决**真实世界问题**的能力。

> **note — 我们将涵盖的部分主题**
> - `pandas` 与 `NumPy`
> - 探索性数据分析（Exploratory Data Analysis）
> - 正则表达式
> - 数据可视化
> - 抽样
> - 模型设计与损失函数构建
> - 线性回归
> - 梯度下降
> - 逻辑回归
> - 聚类
> - 主成分分析（PCA）

> **note — 先修要求**
> 为了确保你能充分掌握课程内容，请确保你已经熟悉以下内容：
>
> - 使用 Python。
> - 使用 Jupyter Notebook。
> - Data 8 中的统计推断内容。
> - 线性代数

为了让你成功，我们围绕**数据科学生命周期**组织了 Data 100 中的概念：一个包含数据科学各种统计和计算构建模块的*迭代*过程。

## 数据科学生命周期

数据科学生命周期是数据科学工作流程的*高层概述*。它是数据科学家在进行彻底的数据驱动问题分析时应探索的阶段周期。

数据科学生命周期有许多变体，但核心思想都是一样的。在 Data 100 中，我们使用流程图可视化了生命周期的阶段。请注意有两个入口。

![Data Science Lifecycle](https://raw.githubusercontent.com/DS-100/course-notes/main/content/intro_lec/images/data_life_cycle.PNG)

### 提出问题

无论出于好奇心还是必要性，数据科学家不断地提出问题。例如，在商界中，数据科学家可能对预测某种投资产生的利润感兴趣。在医学领域，他们可能想知道某些病人是否比其他人更有可能从治疗中受益。

提出问题是一开始启动数据科学生命周期的主要方式之一。它有助于全面界定问题。这是一些你应该在构思问题之前问自己的问题。

- 我们正在尝试解决什么问题？
    - 提出问题的目的是要向利益相关者明确展示你的努力价值。
- 我们想测试哪些假设？
    - 这提供了一个清晰的分析最终结果的视角。
- 我们成功的指标是什么？
    - 这确立了一个明确的终点，以知道何时结束项目。

![Data Science Lifecycle: ask a question](https://raw.githubusercontent.com/DS-100/course-notes/main/content/intro_lec/images/ask_question.PNG)

### 获取数据

数据科学生命周期的第二个入口是通过获取数据。任何问题的仔细分析都需要使用数据。数据可能已经可供我们使用，或者我们可能需要开始一个收集数据的过程。在这样做时，至关重要的是提出以下问题：

- 我们有什么数据，以及我们需要什么数据？
    - 定义数据的单位（人、城市、时间点等）以及要测量的特征。
- 如何抽取更多数据？
    - 抓取网页、人工收集、运行实验等。
- 我们的数据是否代表我们要研究的总体？
    - 如果我们的数据不代表我们感兴趣的总体，那么我们可能会得出错误的结论。

关键步骤：*数据获取*、*数据清洗*

![Data science lifecycle: obtain data](https://raw.githubusercontent.com/DS-100/course-notes/main/content/intro_lec/images/data_acquisition.PNG)

### 理解数据

原始数据本身并不 inherently 实用。在不仔细调查的情况下，不可能辨别出变量之间的所有模式和关系。因此，将纯数据转化为可行洞察是数据科学家的关键工作。例如，我们可能选择询问：

- 我们的数据是如何组织的，以及它包含什么内容？
    - 知道数据如何描述世界可以帮助我们更好地理解世界。
- 我们有相关数据吗？
    - 如果我们收集的数据对当前问题没有用处，那么我们必须收集更多数据。
- 数据存在哪些偏差、异常或其他问题？
    - 如果忽略这些问题，它们可能会导致许多错误结论，所以数据科学家必须始终意识到这些问题。
- 我们如何转换数据以便进行有效分析？
    - 初看之下数据并不总是容易解读，因此数据科学家应努力揭示隐藏的洞察。

关键步骤：*探索性数据分析*、*数据可视化*。

![Data science lifecycle: understand the data](https://raw.githubusercontent.com/DS-100/course-notes/main/content/intro_lec/images/understand_data.PNG)

### 理解世界

在观察了数据的模式后，我们可以开始回答我们的问题。这可能需要我们预测一个数量（机器学习）或测量某种处理的效应（推理）。

在此之后，我们可以选择报告我们的结果，或者可能进行更多分析。我们可能对我们的发现不满意，或者我们初始的探索可能引发了新的问题，这些问题需要新的数据。

- 数据对世界说了什么？
    - 基于我们的模型，数据将引导我们得出关于现实世界的某些结论。   
- 它是否回答了我们的问题或准确地解决了问题？
    - 如果我们的模型和数据无法实现我们的目标，那么我们必须改革我们的问题、模型，或两者。
    - 我们对结论的稳健性如何，我们是否可以信任预测？
    - 不准确的模型可能导致错误的结论。

关键程序：*模型创建*、*预测*、*推理*。

![Data science lifecycle: understand the world](https://raw.githubusercontent.com/DS-100/course-notes/main/content/intro_lec/images/understand_world.PNG)

数据科学生命周期被设计为一系列通用指导方针，而不是硬性的要求集。在我们探索生命周期的旅程中，我们将涵盖数据科学中使用的底层理论和技术。在课程结束时，我们希望你开始将自己视为一名数据科学家。

在此之后，我们将从介绍探索性数据分析中最重要工具之一开始：`pandas`。

---

在本系列讲座中，我们将直接深入研究，通过让您探索和操作真实世界的数据。我们首先介绍`pandas`，一个流行的Python库，用于与**表格数据**交互。

## 表格数据与 `pandas`

数据科学家处理存储在多种格式中的数据。本课程主要关注*表格数据*——存储在表格中的数据。

表格数据是数据科学家用来组织数据的最常见系统之一。这在很大程度上得益于表格的简单性和灵活性。表格允许我们将收集数据的每个**观察值**，或来自单个实例的收集，作为其自己的*行*。我们可以将每个观察值的独特特征，或**特征**，记录在单独的*列*中。

为了实际操作，我们将探索`elections`数据集，该数据集存储了有关在过去几年中竞选美国总统的政治候选人的信息。

在`elections`数据集的每一行（蓝色框）代表在特定年份竞选总统的一个候选人实例。例如，第一行代表安德鲁·杰克逊在1824年竞选总统。每一列（黄色框）代表有关每个总统候选人的一个特征信息。例如，名为“Result”的列存储候选人是否赢得选举。

![Dataframe with a row and a column highlighted](https://raw.githubusercontent.com/DS-100/course-notes/main/content/intro_lec/images/row_col.png)

您的 Data 8 学习帮助您非常熟悉使用和解释以表格格式存储的数据。那时，您使用了 `datascience` 库的 `Table` 类，这是专门为 Data 8 学生创建的特殊编程库。

在 Data 100 中，我们将使用编程库 `pandas`，它被数据科学社区普遍认为是操作表格数据的行业与学术界标准工具（同时也是我们的熊猫吉祥物 Petey 的灵感来源）。

使用 `pandas` ，我们可以

- 将数据整理成表格格式。
- 通过特定条件过滤提取有用信息。
- 对数据进行操作以获得新洞见。
- 将 `NumPy` 函数应用于我们的数据（Data 8 的朋友们）。
- 执行向量化计算以加速我们的分析（Lab 1）。

要在 `pandas` 中开始我们的工作，我们必须首先将该库导入到我们的 Python 环境中。这将允许我们在代码中使用 `pandas` 数据结构和方法。

```python
# `pd` is the conventional alias for Pandas, as `np` is for NumPy
import pandas as pd
```

`pandas` 中有三种基本数据结构：

1. **`Series`**：1D 带标签的数组数据；最好将其视为列式数据。
2. **`DataFrame`**：带行和列的 2D 表格数据。
3. **`Index`**：行/列标签的序列。

`DataFrame`s、`Series` 和索引可以在下图中直观地表示，这幅图考虑了 `elections` 数据集的前几行。

![Illustration of how a series can be extracted from a dataframe. The index remains the same.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/intro_lec/images/df_elections.png)

请注意 **DataFrame** 是一个二维对象——它包含行和列。上面这个 **Series** 是此 `DataFrame` 中的单个列，即 `Result` 列。两者都包含一个 **Index**，即共享的行标签列表（整数 0 到 4，包括 4）。

今天，我们将从 `Series` 对象开始。

## `Series`

一个 `Series` 表示 `DataFrame` 的一列；更一般地说，它可以是任何一维类数组对象。它包含以下内容：

- 相同类型的**值**序列。
- 称为**索引**的数据标签序列。

在下面的单元格中，我们创建名为 `s` 的 `Series`。

```python
s = pd.Series(["welcome", "to", "data 100"])
s
```

```
0     welcome
1          to
2    data 100
dtype: object
```

```python
# Accessing data values within the Series
s.values
```

```
array(['welcome', 'to', 'data 100'], dtype=object)
```

```python
# Accessing the Index of the Series
s.index
```

```
RangeIndex(start=0, stop=3, step=1)
```

默认情况下，`Series` 的 `index` 是一个从 0 开始的连续整数列表。可选地，可以向 `index` 参数传递一个手动指定的所需索引列表。

```python
s = pd.Series([-1, 10, 2], index = ["a", "b", "c"])
s
```

```
a    -1
b    10
c     2
dtype: int64
```

```python
s.index
```

```
Index(['a', 'b', 'c'], dtype='object')
```

初始化后还可以更改索引。

```python
s.index = ["first", "second", "third"]
s
```

```
first     -1
second    10
third      2
dtype: int64
```

```python
s.index
```

```
Index(['first', 'second', 'third'], dtype='object')
```

#### `Series` 中的数据选择

就像处理 `NumPy` 数组时，我们可以从 `Series` 中选择单个值或一组值。为此，有三种主要方法：

1. 单个标签。
2. 标签列表。
3. 过滤条件。

为了演示这一点，让我们定义一个新的 Series `s`。

```python
s = pd.Series([4, -2, 0, 6], index = ["a", "b", "c", "d"])
s
```

```
a    4
b   -2
c    0
d    6
dtype: int64
```

##### 单个标签

```python
# We return the value stored at the index label "a"
s["a"]
```

```
4
```

##### 标签列表

```python
# We return a Series of the values stored at the index labels "a" and "c"
s[["a", "c"]]
```

```
a    4
c    0
dtype: int64
```

##### 过滤条件

从 `Series` 中选择数据的或许是最有趣（也是最有用）的方法是通过使用一个过滤条件。

首先，我们对 `Series` 应用一个布尔操作。这会创建一个 **布尔值的新 `Series`**。

```python
# Filter condition: select all elements greater than 0
s > 0
```

```
a     True
b    False
c    False
d     True
dtype: bool
```

我们然后使用这个布尔条件来索引我们原来的 `Series`。`pandas` 将只选择满足条件的原始 `Series` 中的条目。

```python
s[s > 0]
```

```
a    4
d    6
dtype: int64
```
