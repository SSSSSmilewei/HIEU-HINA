> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **注意 — 学习目标**
> * 使用 `.groupby()` 进行高级聚合
> * 使用 `pd.pivot_table` 方法构建透视表
> * 使用 `pd.merge()` 在 DataFrame 之间进行简单合并

我们将介绍聚合数据的概念——我们将熟悉 `GroupBy` 对象，并使用它们作为工具来整合和汇总 `DataFrame`。在本讲座中，我们将探讨使用不同的聚合函数，并深入研究一些高级的 `.groupby` 方法，以展示它们作为理解我们数据的强大资源。我们还将介绍其他数据聚合技术，以提供在操作表格时的灵活性。

首先，让我们加载 `babynames` 数据集。

<details>
<summary>点击查看代码</summary>

```python
# This code pulls census data and loads it into a DataFrame
# We won't cover it explicitly in this class, but you are welcome to explore it on your own
import pandas as pd
import numpy as np
import urllib.request
import os.path
import zipfile

data_url = "https://www.ssa.gov/oact/babynames/state/namesbystate.zip"
local_filename = "data/babynamesbystate.zip"
if not os.path.exists(local_filename): # If the data exists don't download again
    with urllib.request.urlopen(data_url) as resp, open(local_filename, 'wb') as f:
        f.write(resp.read())

zf = zipfile.ZipFile(local_filename, 'r')

ca_name = 'STATE.CA.TXT'
field_names = ['State', 'Sex', 'Year', 'Name', 'Count']
with zf.open(ca_name) as fh:
    babynames = pd.read_csv(fh, header=None, names=field_names)

babynames.head()
```

</details>

```python
# This code pulls census data and loads it into a DataFrame
# We won't cover it explicitly in this class, but you are welcome to explore it on your own
import pandas as pd
import numpy as np
import urllib.request
import os.path
import zipfile

data_url = "https://www.ssa.gov/oact/babynames/state/namesbystate.zip"
local_filename = "data/babynamesbystate.zip"
if not os.path.exists(local_filename): # If the data exists don't download again
    with urllib.request.urlopen(data_url) as resp, open(local_filename, 'wb') as f:
        f.write(resp.read())

zf = zipfile.ZipFile(local_filename, 'r')

ca_name = 'STATE.CA.TXT'
field_names = ['State', 'Sex', 'Year', 'Name', 'Count']
with zf.open(ca_name) as fh:
    babynames = pd.read_csv(fh, header=None, names=field_names)

babynames.head()
```

```
  State Sex  Year      Name  Count
0    CA   F  1910      Mary    295
1    CA   F  1910     Helen    239
2    CA   F  1910   Dorothy    220
3    CA   F  1910  Margaret    163
4    CA   F  1910   Frances    134
```

## 使用 `.groupby` 聚合数据

到目前为止，我们一直在处理 `DataFrame` 的单个行。作为数据科学家，我们经常希望调查我们数据中更大*子集*的趋势。例如，我们可能想要计算 `DataFrame` 中一组行的一些汇总统计量（均值、中位数、和等）。要做到这一点，我们将使用 `pandas` 的 `GroupBy` 对象。我们的目标是将符合同一类别的行分组在一起，并对该类别中的所有行进行聚合操作。

假设我们想对 `babynames` 中的所有行按给定的年份进行聚合。

```python
babynames.groupby("Year")
```

```
<pandas.core.groupby.generic.DataFrameGroupBy object at 0x12fc94290>
```

这个奇怪的输出是什么意思？调用 `.groupby` ⟨[文档]⟩(https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.groupby.html) 生成一个 `GroupBy` 对象。你可以把它想象为一组“迷你”分组的子-`DataFrame`，其中每个组/子-`DataFrame` 包含 `babynames` 中对应特定年份的所有行。

下图显示了 `babynames` 的简化视图，以帮助说明这个想法。

![Example of how a dataframe is conceptually transformed by group by.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/pandas_3/images/gb.png)

我们不能直接使用 `GroupBy` 对象——这就是为什么你之前看到的是奇怪的输出，而不是 `DataFrame` 的标准视图。要实际操作这些组/子-`DataFrame` 中的值，我们需要调用一个*聚合方法*。这是一个告诉 `pandas` 如何聚合 `GroupBy` 对象中值的方法。一旦应用了聚合，`pandas` 将返回一个正常的（现在分组的）`DataFrame`。

我们将考虑的第一个聚合方法是 `.agg`。`.agg` 方法接受一个函数作为其参数；然后该函数应用于组/ `DataFrame` 的每一列。我们最终得到一个新的 `DataFrame`，其中每个子框架都有一个聚合行。让我们通过在 `babynames` 中为每个年份找到所有计数的 `sum` 来亲身体会这一点——这相当于找出每个年份出生的婴儿数量。

```python
babynames[["Year", "Count"]].groupby("Year").agg("sum").head(5)
```

```
      Count
Year       
1910   9163
1911   9983
1912  17946
1913  22094
1914  26926
```

我们可以将这与我们上面使用的图表联系起来。记住，该图表使用了 `babynames` 的简化版本，这就是为什么我们看到求和计数的值较小。

![Example of how a dataframe is conceptually transformed by group by and an aggregation.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/pandas_3/images/agg.png)

调用 `.agg` 把每个子帧（也就是每个分组 / 子 `DataFrame`）压缩回了一行。于是我们得到最终输出：一个以 `\"Year\"` 为索引的 `DataFrame`，原始 `babynames` DataFrame 里每个不同的年份各占一行。

我们可以使用许多不同的聚合函数，所有这些函数在不同的应用中都很有用。

```python
babynames[["Year", "Count"]].groupby("Year").agg("min").head(5)
```

```
      Count
Year       
1910      5
1911      5
1912      5
1913      5
1914      5
```

```python
babynames[["Year", "Count"]].groupby("Year").agg("max").head(5)
```

```
      Count
Year       
1910    295
1911    390
1912    534
1913    614
1914    773
```

```python
# Same result, but now we explicitly tell pandas to only consider the "Count" column when summing
babynames.groupby("Year")[["Count"]].agg("sum").head(5)
```

```
      Count
Year       
1910   9163
1911   9983
1912  17946
1913  22094
1914  26926
```

分组数据可以应用多种不同的聚合操作。主要要求是聚合函数必须：

* 接受一个 `Series` 的数据（分组子框架的单个列）。
* 返回一个聚合该 `Series` 的单个值。

### 聚合函数

由于这个相当宽泛的要求，`pandas`提供了许多计算聚合的方式。

内置的Python操作——例如`sum`、`max`和`min`——自动被`pandas`识别。

```python
# What is the minimum count for each name in any year?
babynames.groupby("Name")[["Count"]].agg("min").head()
```

```
         Count
Name          
Aadan        5
Aadarsh      6
Aaden       10
Aadhav       6
Aadhini      6
```

```python
# What is the largest single-year count of each name?
babynames.groupby("Name")[["Count"]].agg("max").head()
```

```
         Count
Name          
Aadan        7
Aadarsh      6
Aaden      158
Aadhav       8
Aadhini      6
```

如前所述，`NumPy`库中的函数，例如`np.mean`、`np.max`、`np.min`和`np.sum`，在`pandas`中也是可用的。

```python
# What is the average count for each name across all years?
babynames.groupby("Name")[["Count"]].agg("mean").head()
```

```
             Count
Name              
Aadan     6.000000
Aadarsh   6.000000
Aaden    46.214286
Aadhav    6.750000
Aadhini   6.000000
```

此外，`pandas` 还提供了一些内置函数。在对 `.agg` 进行调用时，可以使用其字符串名称来引用原生于 `pandas` 的函数。以下是一些示例：

* `.agg("sum")`
* `.agg("max")`
* `.agg("min")`
* `.agg("mean")`
* `.agg("first")`
* `.agg("last")`

这个列表中的后两项——`"first"` 和 `"last"`——是 `pandas` 独有的。它们返回子框架列中的第一个或最后一个条目。为什么这可能有用？考虑一种情况，其中*多个*列在组中共享相同的信息。为了在分组输出中表示此信息，我们可以简单地获取第一个或最后一个条目，我们知道它将与所有其他条目相同。

让我们用一个例子来说明这一点。假设我们向 `babynames` 添加一列新数据，其中包含每个名字的首字母。

```python
# Imagine we had an additional column, "First Letter". We'll explain this code next week
babynames["First Letter"] = babynames["Name"].str[0]

# We construct a simplified DataFrame containing just a subset of columns
babynames_new = babynames[["Name", "First Letter", "Year"]]
babynames_new.head()
```

```
       Name First Letter  Year
0      Mary            M  1910
1     Helen            H  1910
2   Dorothy            D  1910
3  Margaret            M  1910
4   Frances            F  1910
```

如果我们按数据集中的每个名字来分组，`\"First Letter\"` 对组内所有成员来说都是相同的。这意味着只要选取组内 `\"First Letter\"` 的第一个条目，就能代表该组的全部数据。

我们可以使用字典对每个列在分组时应用不同的聚合函数。

![Example of how a dataframe is conceptually transformed by group by and the function first().](https://raw.githubusercontent.com/DS-100/course-notes/main/content/pandas_3/images/first.png)

```python
babynames_new.groupby("Name").agg({"First Letter":"first", "Year":"max"}).head()
```

```
        First Letter  Year
Name                      
Aadan              A  2014
Aadarsh            A  2019
Aaden              A  2020
Aadhav             A  2019
Aadhini            A  2022
```

### 绘制出生人数图

我们可以使用 `.agg` 来查找每个年份出生的婴儿总数。回想一下，使用 `.agg` 与 `.groupby()` 遵循的格式为：`df.groupby(column_name).agg(aggregation_function)`。下面的代码行给了我们每个年份出生的婴儿总数。

<details>
<summary>点击查看代码</summary>

```python
babynames.groupby("Year")[["Count"]].agg(sum).head(5)
# Alternative 1
# babynames.groupby("Year")[["Count"]].sum()
# Alternative 2
# babynames.groupby("Year").sum(numeric_only=True)
```

</details>

```python
babynames.groupby("Year")[["Count"]].agg("sum").head(5)
# Alternative 1
# babynames.groupby("Year")[["Count"]].sum()
# Alternative 2
# babynames.groupby("Year").sum(numeric_only=True)
```

```
      Count
Year       
1910   9163
1911   9983
1912  17946
1913  22094
1914  26926
```

以下是该过程的示意图：

![Conceptual illustration of how a dataframe is transformed by groupby and aggregation.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/pandas_3/images/aggregation.png)

我们绘制的 `DataFrame` 图表讲述了一个有趣的故事。

<details>
<summary>点击查看代码</summary>

```python
import plotly.express as px
puzzle2 = babynames.groupby("Year")[["Count"]].agg("sum")
px.line(puzzle2, y = "Count")
```

</details>

```python
import plotly.express as px
puzzle2 = babynames.groupby("Year")[["Count"]].agg("sum")
px.line(puzzle2, y = "Count")
```

**警告**：当我们决定使用这个数据集来估计出生率时，我们做出了一个巨大的假设。根据[立法分析办公室的文章](https://lao.ca.gov/LAOEconTax/Article/Detail/691)，2020年加利福尼亚州真正出生的婴儿数量为421,275人。然而，我们的图表显示的是362,882个婴儿——发生了什么？

### `.groupby()` 函数总结

一个 `groupby` 操作涉及 **将 `DataFrame` 拆分为分组子帧**、**应用一个函数** 和 **合并结果** 的某种组合。

对于下面的任意 `DataFrame` `df`，代码 `df.groupby("year").agg(sum)` 执行以下操作：

- **将** `DataFrame` **分割**成子 `DataFrame`，其中每行的年份相同。
- **对** 每个子 `DataFrame` 的每列 **应用** `sum` 函数。
- **将** `sum` 的结果 **组合** 成单个 `DataFrame`，索引为 `year`。

![Demonstration of what happens when groupby and aggregation is applied to a dataframe.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/pandas_3/images/groupby_demo.png)

### 重温 `.agg()` 函数

`.agg()` 可以接受任何将多个值聚合为一个汇总值的函数。一些常用的聚合函数甚至可以直接调用，而无需显式使用 `.agg()`。例如，我们可以在 `.groupby()` 上调用 `.mean()`：

babynames.groupby("Year").mean().head()

现在我们可以将所有这些付诸实践。假设我们想要找到性别的“F”且在加利福尼亚州最不流行的婴儿名字。为此，我们可以先创建一个指标：“峰值比率”（RTP）。RTP 是 2022 年使用某名字的婴儿数量与该名字在*任何*年份的最大婴儿数量之比。

让我们从为一个婴儿"Jennifer"计算这个开始。

```python
# We filter by babies with sex "F" and sort by "Year"
f_babynames = babynames[babynames["Sex"] == "F"]
f_babynames = f_babynames.sort_values(["Year"])

# Determine how many Jennifers were born in CA per year
jenn_counts_series = f_babynames[f_babynames["Name"] == "Jennifer"]["Count"]

# Determine the max number of Jennifers born in a year and the number born in 2022 
# to calculate RTP
max_jenn = max(f_babynames[f_babynames["Name"] == "Jennifer"]["Count"])
curr_jenn = f_babynames[f_babynames["Name"] == "Jennifer"]["Count"].iloc[-1]
rtp = curr_jenn / max_jenn
rtp
```

```
0.018796372629843364
```

通过创建一个计算RTP的函数并使用`.groupby()`将其应用于我们的`DataFrame`上，我们可以一次性轻松计算所有名字的RTP！

```python
def ratio_to_peak(series):
    return series.iloc[-1] / max(series)

#Using .groupby() to apply the function
rtp_table = f_babynames.groupby("Name")[["Year", "Count"]].agg(ratio_to_peak)
rtp_table.head()
```

```
         Year     Count
Name                   
Aadhini   1.0  1.000000
Aadhira   1.0  0.500000
Aadhya    1.0  0.660000
Aadya     1.0  0.586207
Aahana    1.0  0.269231
```

在上面显示的行中，我们可以看到每个显示的行都有`Year`值为`1.0`。

这就是你在Data 8中看到的逻辑的"**`pandas`**-ification**。你在Data 8学到的很多逻辑在Data 100中都会对你很有帮助。

### 干扰列（Nuisance Columns）

请注意，我们必须小心应用 `.agg()` 函数的列名。如果我们对整个表格应用函数，将 `f_babynames.groupby("Name").agg(ratio_to_peak)` 作为整体执行，执行 `.agg()` 调用将导致 `TypeError`。

![Screenshot of what a TypeError message looks like.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/pandas_3/images/error.png)

我们可以通过在调用 `.agg()` 之前显式选择我们想要应用聚合函数的列（或多列）来避免此问题（并防止无意中丢失数据），

### 分组后重命名列

默认情况下，`.groupby` 不会重命名任何聚合列。正如上表所示，即使聚合列现在代表 RTP，它仍然命名为 `Count`。为了提高可读性，我们可以将 `Count` 重命名为 `Count RTP`。

```python
rtp_table = rtp_table.rename(columns = {"Count": "Count RTP"})
rtp_table
```

```
         Year  Count RTP
Name                    
Aadhini   1.0   1.000000
Aadhira   1.0   0.500000
Aadhya    1.0   0.660000
Aadya     1.0   0.586207
Aahana    1.0   0.269231
...       ...        ...
Zyanya    1.0   0.466667
Zyla      1.0   1.000000
Zylah     1.0   1.000000
Zyra      1.0   1.000000
Zyrah     1.0   0.833333

[13782 rows x 2 columns]
```

### 数据科学的实际收益

通过对 `rtp_table` 进行排序，我们可以看到受欢迎度下降最多的那些名字。

```python
rtp_table = rtp_table.rename(columns = {"Count": "Count RTP"})
rtp_table.sort_values("Count RTP").head()
```

```
        Year  Count RTP
Name                   
Debra    1.0   0.001260
Debbie   1.0   0.002815
Carol    1.0   0.003180
Tammy    1.0   0.003249
Susan    1.0   0.003305
```

要可视化上面的 `DataFrame`，我们来看看下面的折线图：

<details>
<summary>点击查看代码</summary>

```python
import plotly.express as px
px.line(f_babynames[f_babynames["Name"] == "Debra"], x = "Year", y = "Count")
```

</details>

```python
import plotly.express as px
px.line(f_babynames[f_babynames["Name"] == "Debra"], x = "Year", y = "Count")
```

我们可以使用以下代码获取前10个名称的列表，然后绘制受欢迎程度：

```python
top10 = rtp_table.sort_values("Count RTP").head(10).index
px.line(
    f_babynames[f_babynames["Name"].isin(top10)], 
    x = "Year", 
    y = "Count", 
    color = "Name"
)
```

作为快速练习，请考虑计算每个名称的婴儿总数所需的代码是什么。

<details>
<summary>点击查看代码</summary>

```python
babynames.groupby("Name")[["Count"]].agg("sum").head()
# alternative solution: 
# babynames.groupby("Name")[["Count"]].sum()
```

</details>

```python
babynames.groupby("Name")[["Count"]].agg("sum").head()
# alternative solution: 
# babynames.groupby("Name")[["Count"]].sum()
```

```
         Count
Name          
Aadan       18
Aadarsh      6
Aaden      647
Aadhav      27
Aadhini      6
```

## `.groupby()` 续讲

我们将再次使用`elections` `DataFrame`。

<details>
<summary>点击查看代码</summary>

```python
import pandas as pd
import numpy as np

elections = pd.read_csv("data/elections.csv")
elections.head(5)
```

</details>

```python
import pandas as pd
import numpy as np

elections = pd.read_csv("data/elections.csv")
elections.head(5)
```

```
   Year          Candidate                  Party  Popular vote Result  \
0  1824     Andrew Jackson  Democratic-Republican        151271   loss   
1  1824  John Quincy Adams  Democratic-Republican        113142    win   
2  1828     Andrew Jackson             Democratic        642806    win   
3  1828  John Quincy Adams    National Republican        500897   loss   
4  1832     Andrew Jackson             Democratic        702735    win   

           %  
0  57.210122  
1  42.789878  
2  56.203927  
3  43.796073  
4  54.574789  
```

### 原始 `GroupBy` 对象

将`DataFrame`应用`groupby`的结果是一个`DataFrameGroupBy`对象，**不是**一个`DataFrame`。

```python
grouped_by_year = elections.groupby("Year")
type(grouped_by_year)
```

```
pandas.core.groupby.generic.DataFrameGroupBy
```

查看`DataFrameGroupBy`对象的方法有几种：

```python
grouped_by_party = elections.groupby("Party")
grouped_by_party.groups
```

```
{'American': [22, 126], 'American Independent': [115, 119, 124], 'Anti-Masonic': [6], 'Anti-Monopoly': [38], 'Citizens': [127], 'Communist': [89], 'Constitution': [160, 164, 172], 'Constitutional Union': [24], 'Democratic': [2, 4, 8, 10, 13, 14, 17, 20, 28, 29, 34, 37, 39, 45, 47, 52, 55, 57, 64, 70, 74, 77, 81, 83, 86, 91, 94, 97, 100, 105, 108, 111, 114, 116, 118, 123, 129, 134, 137, 140, 144, 151, 158, 162, 168, 176, 178, 183], 'Democratic-Republican': [0, 1], 'Dixiecrat': [103], 'Farmer–Labor': [78], 'Free Soil': [15, 18], 'Green': [149, 155, 156, 165, 170, 177, 181, 184], 'Greenback': [35], 'Independent': [121, 130, 143, 161, 167, 174, 185], 'Liberal Republican': [31], 'Libertarian': [125, 128, 132, 138, 139, 146, 153, 159, 163, 169, 175, 180], 'Libertarian Party': [186], 'National Democratic': [50], 'National Republican': [3, 5], 'National Union': [27], 'Natural Law': [148], 'New Alliance': [136], 'Northern Democratic': [26], 'Populist': [48, 61, 141], 'Progressive': [68, 82, 101, 107], 'Prohibition': [41, 44, 49, 51, 54, 59, 63, 67, 73, 75, 99], 'Reform': [150, 154], 'Republican': [21, 23, 30, 32, 33, 36, 40, 43, 46, 53, 56, 60, 65, 69, 72, 79, 80, 84, 87, 90, 96, 98, 104, 106, 109, 112, 113, 117, 120, 122, 131, 133, 135, 142, 145, 152, 157, 166, 171, 173, 179, 182], 'Socialist': [58, 62, 66, 71, 76, 85, 88, 92, 95, 102], 'Southern Democratic': [25], 'States' Rights': [110], 'Taxpayers': [147], 'Union': [93], 'Union Labor': [42], 'Whig': [7, 9, 11, 12, 16, 19]}
```

```python
grouped_by_party.get_group("Socialist")
```

```
     Year        Candidate      Party  Popular vote Result         %
58   1904   Eugene V. Debs  Socialist        402810   loss  2.985897
62   1908   Eugene V. Debs  Socialist        420852   loss  2.850866
66   1912   Eugene V. Debs  Socialist        901551   loss  6.004354
71   1916  Allan L. Benson  Socialist        590524   loss  3.194193
76   1920   Eugene V. Debs  Socialist        913693   loss  3.428282
85   1928    Norman Thomas  Socialist        267478   loss  0.728623
88   1932    Norman Thomas  Socialist        884885   loss  2.236211
92   1936    Norman Thomas  Socialist        187910   loss  0.412876
95   1940    Norman Thomas  Socialist        116599   loss  0.234237
102  1948    Norman Thomas  Socialist        139569   loss  0.286312
```

### 其他 `GroupBy` 方法

我们可以使用 `.agg` 进行许多聚合方法。一些有用的选项如下：

* `.mean()` [文档](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.mean.html#pandas.core.groupby.DataFrameGroupBy.mean)：创建一个新的 `DataFrame`，内容是每个分组的均值
* `.sum()` [文档](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.sum.html#pandas.core.groupby.DataFrameGroupBy.sum)：创建一个新的 `DataFrame`，内容是每个分组的总和
* `.max()` [文档](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.max.html#pandas.core.groupby.DataFrameGroupBy.max) 与 `.min()` [文档](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.min.html#pandas.core.groupby.DataFrameGroupBy.min)：创建一个新的 `DataFrame`，内容是每个分组的最大 / 最小值
* `.first()` [文档](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.first.html#pandas.core.groupby.DataFrameGroupBy.first) 与 `.last()` [文档](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.last.html#pandas.core.groupby.DataFrameGroupBy.last)：创建一个新的 `DataFrame`，内容是每个分组的第一行 / 最后一行
* `.head(n)` [文档](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.head.html) 与 `.tail(n)` [文档](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.tail.html)：创建一个新的 `DataFrame`，内容是每个分组的前 / 后 `n` 行
* `.size()` [文档](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.size.html#pandas.core.groupby.DataFrameGroupBy.size)：创建一个新的 **`Series`**，内容是每个分组的条目数
* `.count()` [文档](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.count.html#pandas.core.groupby.DataFrameGroupBy.count)：创建一个新的 **`DataFrame`**，内容是每个分组剔除缺失值之后的条目数。

让我们通过创建一个名为 `df` 的 `DataFrame` 来说明一些示例。

```python
df = pd.DataFrame({'letter':['A','A','B','C','C','C'], 
                   'num':[1,2,3,4,np.nan,4], 
                   'state':[np.nan, 'tx', 'fl', 'hi', np.nan, 'ak']})
df
```

```
  letter  num state
0      A  1.0   NaN
1      A  2.0    tx
2      B  3.0    fl
3      C  4.0    hi
4      C  NaN   NaN
5      C  4.0    ak
```

请注意，`.size()` 和 `.count()` 之间的细微差异：`.size()` 返回一个 `Series` 并计算包括缺失值在内的条目数量，而 `.count()` 返回一个 `DataFrame` 并计算每一列中不包括缺失值的条目数量。

```python
df.groupby("letter").size()
```

```
letter
A    2
B    1
C    3
dtype: int64
```

```python
df.groupby("letter").count()
```

```
        num  state
letter            
A         2      1
B         1      1
C         2      2
```

你可能还记得上一条笔记中的 `value_counts()` 函数做了类似的事情。结果发现 `value_counts()` 和 `groupby.size()` 相同，只是 `value_counts()` 会自动对生成的 `Series` 按降序排序。

```python
df["letter"].value_counts()
```

```
letter
C    3
A    2
B    1
Name: count, dtype: int64
```

这些（及其他）聚合函数非常常见，以至于`pandas`允许使用简写形式。不必明确声明使用`.agg`，我们可以在`GroupBy`对象上直接调用函数。

例如，以下两种写法等价：

- `elections.groupby("Candidate").agg(mean)` 
- `elections.groupby("Candidate").mean()`

`pandas`支持很多其他方法。你可以在`pandas`[文档](https://pandas.pydata.org/docs/reference/groupby.html)中查看它们。

### 按组过滤

`GroupBy`对象的另一个常见用途是对数据进行分组筛选。

`groupby.filter` 接受一个参数 `func`，其中 `func` 是一个函数：

- 将 `DataFrame` 对象作为输入
- 返回单个 `True` 或 `False`。

`groupby.filter` 将 `func` 应用于每个组/子 `DataFrame`：

- 如果 `func` 对某个组返回 `True`，则保留属于该组的所有行。
- 如果 `func` 对某个组返回 `False`，则过滤掉该组的所有行。

换句话说，与 `True` 对应的子 `DataFrame` 将在最终结果中返回，而 `False` 值的则不返回。重要的是，`groupby.filter` 与 `groupby.agg` 不同，因为最终 `DataFrame` 中返回的是 *整个* 子 `DataFrame`，而不仅仅是一行。因此，`groupby.filter` 保留了原始索引，并且分组的列 **不会** 成为索引！

![Groupby demonstration that shows the original indices are preserved.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/pandas_3/images/filter_demo.png)

`sf` 指的是子帧或子 `DataFrame`，它们是“迷你”的分组子 `DataFrame`。

为了说明发生了什么，让我们回到 `elections` 数据集。假设我们想识别“紧缩”选举年——也就是说，我们要找到对应于选举年所有行的所有行，在该年中所有候选人的总票数份额相似。具体来说，找到所有对应于这样的年份的行，其中没有候选人赢得超过总票数 45%。

换句话说，我们希望做到：

- 找出当年最大 `%` 小于 45% 的年份
- 返回与这些年份对应的所有 `DataFrame` 行

对于每个年份，我们需要在该年份的所有行中找出最大 `%` 值。如果这个最大 `%` 小于 45%，我们将告诉 `pandas` 保留对应该年份的所有行。

```python
elections.groupby("Year").filter(lambda sf: sf["%"].max() < 45).head(9)
```

```
    Year             Candidate                 Party  Popular vote Result  \
23  1860       Abraham Lincoln            Republican       1855993    win   
24  1860             John Bell  Constitutional Union        590901   loss   
25  1860  John C. Breckinridge   Southern Democratic        848019   loss   
26  1860    Stephen A. Douglas   Northern Democratic       1380202   loss   
66  1912        Eugene V. Debs             Socialist        901551   loss   
67  1912      Eugene W. Chafin           Prohibition        208156   loss   
68  1912    Theodore Roosevelt           Progressive       4122721   loss   
69  1912          William Taft            Republican       3486242   loss   
70  1912        Woodrow Wilson            Democratic       6296284    win   

            %  
23  39.699408  
24  12.639283  
25  18.138998  
26  29.522311  
66   6.004354  
67   1.386325  
68  27.457433  
69  23.218466  
70  41.933422  
```

这里发生了什么？在这个例子中，我们将筛选函数 `func` 定义为 `lambda sf: sf["%"].max() < 45`。此筛选函数将在我们称为 `sf` 的分组子 `DataFrame` 中的所有条目中找到最大 `"%"` 值。如果最大值小于 45，则筛选函数将返回 `True`，则该分组子 `DataFrame` 中的所有行都将在最终输出的 `DataFrame` 中出现。

查看上方的 `DataFrame`。注意，在这第一个 9 行的预览中，来自 1860 年和 1912 年的所有条目都出现了。这意味着在 1860 年和 1912 年，该年份的任何候选人都没有赢得超过总选票的 45%。

您可能会问：`groupby.filter` 过程与我们之前看到的布尔筛选有什么不同？布尔筛选在应用布尔条件时考虑 *单个* 行。例如，代码 `elections[elections["%"] < 45]` 将检查 `elections` 中每一行 的 `"%"` 值；如果它小于 45，则该行将被保留在输出中。相比之下，`groupby.filter` 在一个组中的 *所有* 行上应用布尔条件。如果该组中的所有行均未满足筛选器指定的条件，则该整个组将在输出中被丢弃。

### 使用 `lambda` 函数进行聚合

如果我们希望使用非标准函数（例如我们自己设计的函数）来聚合 `DataFrame`，我们可以通过将 `.agg` 与 `lambda` 表达式结合来实现。

首先让我们考虑一个能唤醒记忆的谜题。我们将尝试从每个 `Party` 中找出获得最高 `%` 得票率的 `Candidate`。

一个天真的方法可能是按 `Party` 列分组并按最大值聚合。

```python
elections.groupby("Party").agg("max").head(10)
```

```
                       Year           Candidate  Popular vote Result  \
Party                                                                  
American               1976  Thomas J. Anderson        873053   loss   
American Independent   1976       Lester Maddox       9901118   loss   
Anti-Masonic           1832        William Wirt        100715   loss   
Anti-Monopoly          1884     Benjamin Butler        134294   loss   
Citizens               1980      Barry Commoner        233052   loss   
Communist              1932   William Z. Foster        103307   loss   
Constitution           2016    Michael Peroutka        203091   loss   
Constitutional Union   1860           John Bell        590901   loss   
Democratic             2024      Woodrow Wilson      81268924    win   
Democratic-Republican  1824   John Quincy Adams        151271    win   

                               % First Name  
Party                                        
American               21.554001     Thomas  
American Independent   13.571218     Lester  
Anti-Masonic            7.821583    William  
Anti-Monopoly           1.335838   Benjamin  
Citizens                0.270182      Barry  
Communist               0.261069    William  
Constitution            0.152398    Michael  
Constitutional Union   12.639283       John  
Democratic             61.344703    Woodrow  
Democratic-Republican  57.210122       John  
```

这种方法显然是错误的—— `DataFrame` 宣称伍德罗·威尔逊在2024年赢得总统职位。

这是怎么回事？在这里，`max` 聚合函数是独立地在每一列上计算的。在民主党中，`max` 计算的是：

- 最近的 `Year` 是一位民主党候选人参加总统竞选的年份（2024）
- `Candidate` 是按字母顺序“最大”的姓名（“Woodrow Wilson”）
- `Result` 是按字母顺序“最大”的结果（“win”）

相反，让我们尝试不同的方法。我们将：

1. 将 `DataFrame` 按 `%` 降序排序
2. 按 `Party` 分组并选择每个子 `DataFrame` 的第一行

虽然这可能看起来不直观，但按 `%` 降序对 `elections` 进行排序非常有帮助。然后，如果我们按 `Party` 分组，每个 `GroupBy` 对象的第一行将包含具有最高选民 `%` 的 `Candidate` 的信息。

```python
elections_sorted_by_percent = elections.sort_values("%", ascending=False)
elections_sorted_by_percent.head(5)
```

```
     Year           Candidate       Party  Popular vote Result          %
114  1964      Lyndon Johnson  Democratic      43127041    win  61.344703
91   1936  Franklin Roosevelt  Democratic      27752648    win  60.978107
120  1972       Richard Nixon  Republican      47168710    win  60.907806
79   1920      Warren Harding  Republican      16144093    win  60.574501
133  1984       Ronald Reagan  Republican      54455472    win  59.023326
```

```python
elections_sorted_by_percent.groupby("Party").agg(lambda x : x.iloc[0]).head(10)

# Equivalent to the below code
# elections_sorted_by_percent.groupby("Party").agg('first').head(10)
```

```
                       Year          Candidate  Popular vote Result          %
Party                                                                         
American               1856   Millard Fillmore        873053   loss  21.554001
American Independent   1968     George Wallace       9901118   loss  13.571218
Anti-Masonic           1832       William Wirt        100715   loss   7.821583
Anti-Monopoly          1884    Benjamin Butler        134294   loss   1.335838
Citizens               1980     Barry Commoner        233052   loss   0.270182
Communist              1932  William Z. Foster        103307   loss   0.261069
Constitution           2008      Chuck Baldwin        199750   loss   0.152398
Constitutional Union   1860          John Bell        590901   loss  12.639283
Democratic             1964     Lyndon Johnson      43127041    win  61.344703
Democratic-Republican  1824     Andrew Jackson        151271   loss  57.210122
```

以下是该过程的示意图：

![In this demo, a dataframe first is sorted, then grouped, and the first item of each group is chosen (ultimately yielding the largest values per group).](https://raw.githubusercontent.com/DS-100/course-notes/main/content/pandas_3/images/puzzle_demo.png)

注意我们的代码正确地判断出民主党的林登·约翰逊（Lyndon Johnson）拥有最高的得票率 `%`。

更一般地说，`lambda` 函数用于设计 Python 预先未定义的自定义聚合函数。`lambda` 函数的输入参数 `x` 是一个 `GroupBy` 对象。因此，为什么 `lambda x : x.iloc[0]` 选择每个 groupby 对象的第一行，应该会让人理解。

实际上，有几种不同的方法可以解决这个问题。每个方法在可读性、性能、内存消耗、复杂性等方面都有不同的权衡。我们在下面给出了一些例子。

**注**：不要求掌握这些替代方案。这里给出它们是为了展示 `pandas` 中解决问题的丰富方式。

```python
# Using the idxmax function
best_per_party = elections.loc[elections.groupby('Party')['%'].idxmax()]
best_per_party.head(5)
```

```
     Year         Candidate                 Party  Popular vote Result  \
22   1856  Millard Fillmore              American        873053   loss   
115  1968    George Wallace  American Independent       9901118   loss   
6    1832      William Wirt          Anti-Masonic        100715   loss   
38   1884   Benjamin Butler         Anti-Monopoly        134294   loss   
127  1980    Barry Commoner              Citizens        233052   loss   

             %  
22   21.554001  
115  13.571218  
6     7.821583  
38    1.335838  
127   0.270182  
```

```python
# Using the .drop_duplicates function
best_per_party2 = elections.sort_values('%').drop_duplicates(['Party'], keep='last')
best_per_party2.head(5)
```

```
     Year           Candidate           Party  Popular vote Result         %
148  1996        John Hagelin     Natural Law        113670   loss  0.118219
164  2008       Chuck Baldwin    Constitution        199750   loss  0.152398
110  1956  T. Coleman Andrews  States' Rights        107929   loss  0.174883
147  1996     Howard Phillips       Taxpayers        184656   loss  0.192045
136  1988       Lenora Fulani    New Alliance        217221   loss  0.237804
```

## 使用透视表（Pivot Tables）聚合数据

我们现在知道，`.groupby` 给了我们将 `DataFrame` 上的数据分组和聚合的能力。上面的例子只使用了 `DataFrame` 中的一个列形成了组。可以通过向 `.groupby` 传递一列列名的列表，一次分组多个列。

让我们再次考虑 `babynames` 数据集。在这个问题中，我们将找到每个年份每个性别关联的婴儿名字总数。为此，我们将按 `"Year"` 和 `"Sex"` 列**两者**进行分组。

```python
babynames.head()
```

```
  State Sex  Year      Name  Count
0    CA   F  1910      Mary    295
1    CA   F  1910     Helen    239
2    CA   F  1910   Dorothy    220
3    CA   F  1910  Margaret    163
4    CA   F  1910   Frances    134
```

```python
# Find the total number of baby names associated with each sex for each 
# year in the data
babynames.groupby(["Year", "Sex"])[["Count"]].agg("sum").head(6)
```

```
          Count
Year Sex       
1910 F     5950
     M     3213
1911 F     6602
     M     3381
1912 F     9804
     M     8142
```

请注意，`"Year"` 和 `"Sex"` 均为 `DataFrame` 的**索引**（均以粗体显示）。我们创建了一个 *multi-index* `DataFrame`，其中两个不同的索引值（年份和性别）用于唯一标识每一行。

这并不是最直观的表示此数据的方式——由于多索引 DataFrame 在其索引中有多个维度，因此它们通常很难使用。

另一种聚合两个列的策略是创建透视表。你在[Data 8](https://inferentialthinking.com/chapters/08/3/Cross-Classifying_by_More_than_One_Variable.html#pivot-tables-rearranging-the-output-of-group)中见过这些。使用一组值来创建透视表的索引；另一组值用于定义列名。表中每个单元格包含的值对应于每个索引-列对的聚合数据。

以下是该过程的示意图：

![Another illustration of how group by works.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/pandas_3/images/pivot.png)

理解透视表的最佳方式是亲眼看看它是如何工作的。我们回到最初的目标，求和与年份和性别每种组合相关的名字总数。我们将调用`pandas`的`.pivot_table`[文档](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.pivot_table.html)方法来创建一个新表。

```python
# The `pivot_table` method is used to generate a Pandas pivot table
import numpy as np
babynames.pivot_table(
    index = "Year",
    columns = "Sex",    
    values = "Count", 
    aggfunc = "sum", 
).head(5)
```

```
Sex       F      M
Year              
1910   5950   3213
1911   6602   3381
1912   9804   8142
1913  11860  10234
1914  13815  13111
```

看起来好多了！现在，我们的 `DataFrame` 以清晰的索引-列组合结构。pivot table 中的每个条目表示给定 `"Year"` 和 `"Sex"` 组合的名称计数总和。

让我们仔细看看上面实现的代码。

* `index = "Year"` 指定在原始 `DataFrame` 中应作为 pivot table 索引的列名
* `columns = "Sex"` 指定在原始 `DataFrame` 中应用于生成 pivot table 列的列名
* `values = "Count"` 表示应使用原始 `DataFrame` 中的哪些值来填充每个索引-列组合的条目
* `aggfunc = np.sum` 告诉 `pandas` 在聚合由 `values` 指定的数据时使用哪个函数。这里我们对每个 `"Year"` 和 `"Sex"` 对求和名称计数

我们甚至可以在 pivot table 的 index 或 columns 中包含多个值。

```python
babynames_pivot = babynames.pivot_table(
    index="Year",     # the rows (turned into index)
    columns="Sex",    # the column values
    values=["Count", "Name"], 
    aggfunc="max",      # group operation
)
babynames_pivot.head(6)
```

```
     Count          Name         
Sex      F     M       F        M
Year                             
1910   295   237  Yvonne  William
1911   390   214   Zelma   Willis
1912   534   501  Yvonne  Woodrow
1913   584   614   Zelma   Yoshio
1914   773   769   Zelma   Yoshio
1915   998  1033    Zita    Yukio
```

请注意，每一行都提供了该年女孩和男孩拥有最常见名称的数量，并列出了字母顺序最大的女孩名和男孩名。结果 `DataFrame` 中的女孩/男孩数量计数与列出的名称不对应。例如，在 1910 年，给定给 295 名女孩的最受欢迎的女孩名可能不是 Yvonne。

## 连接表（Joining Tables）

在进行数据科学项目时，我们不太可能拥有包含在单个 `DataFrame` 中的全部所需数据——一名现实世界的数据科学家需要处理来自多个来源的数据。如果我们能够访问具有相关信息的多个数据集，则可以将两个或多个表连接成单个 `DataFrame`。

为了实际操作，我们将重新审视 `elections` 数据集。

```python
elections.head(5)
```

```
   Year          Candidate                  Party  Popular vote Result  \
0  1824     Andrew Jackson  Democratic-Republican        151271   loss   
1  1824  John Quincy Adams  Democratic-Republican        113142    win   
2  1828     Andrew Jackson             Democratic        642806    win   
3  1828  John Quincy Adams    National Republican        500897   loss   
4  1832     Andrew Jackson             Democratic        702735    win   

           %  
0  57.210122  
1  42.789878  
2  56.203927  
3  43.796073  
4  54.574789  
```

假设我们想了解 2022 年每位总统候选人姓名的受欢迎程度。要做到这一点，我们需要 `babynames` *和* `elections` 的组合数据。

我们将首先创建一个包含每位总统候选人名字首字母的新列。这将帮助我们将 `elections` 中的每个名字与 `babynames` 中的相应名字数据连接起来。

```python
# This `str` operation splits each candidate's full name at each 
# blank space, then takes just the candidate's first name
elections["First Name"] = elections["Candidate"].str.split().str[0]
elections.head(5)
```

```
   Year          Candidate                  Party  Popular vote Result  \
0  1824     Andrew Jackson  Democratic-Republican        151271   loss   
1  1824  John Quincy Adams  Democratic-Republican        113142    win   
2  1828     Andrew Jackson             Democratic        642806    win   
3  1828  John Quincy Adams    National Republican        500897   loss   
4  1832     Andrew Jackson             Democratic        702735    win   

           % First Name  
0  57.210122     Andrew  
1  42.789878       John  
2  56.203927     Andrew  
3  43.796073       John  
4  54.574789     Andrew  
```

```python
# Here, we'll only consider `babynames` data from 2022
babynames_2022 = babynames[babynames["Year"]==2022]
babynames_2022.head()
```

```
       State Sex  Year    Name  Count
235835    CA   F  2022  Olivia   2178
235836    CA   F  2022    Emma   2080
235837    CA   F  2022  Camila   2046
235838    CA   F  2022     Mia   1882
235839    CA   F  2022  Sophia   1762
```

现在，我们准备好连接这两个表格了。`pd.merge` ([documentation](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html)) 是用于将 `DataFrame` 连接在一起的 `pandas` 方法。

```python
merged = pd.merge(left = elections, right = babynames_2022, \
                  left_on = "First Name", right_on = "Name")
merged.head()
# Notice that pandas automatically specifies `Year_x` and `Year_y` 
# when both merged DataFrames have the same column name to avoid confusion

# Second option
# merged = elections.merge(right = babynames_2022, \
    # left_on = "First Name", right_on = "Name")
```

```
   Year_x          Candidate                  Party  Popular vote Result  \
0    1824     Andrew Jackson  Democratic-Republican        151271   loss   
1    1824  John Quincy Adams  Democratic-Republican        113142    win   
2    1828     Andrew Jackson             Democratic        642806    win   
3    1828  John Quincy Adams    National Republican        500897   loss   
4    1832     Andrew Jackson             Democratic        702735    win   

           % First Name State Sex  Year_y    Name  Count  
0  57.210122     Andrew    CA   M    2022  Andrew    741  
1  42.789878       John    CA   M    2022    John    490  
2  56.203927     Andrew    CA   M    2022  Andrew    741  
3  43.796073       John    CA   M    2022    John    490  
4  54.574789     Andrew    CA   M    2022  Andrew    741  
```

让我们仔细看看这些参数：

* `left` 和 `right` 参数用于指定要连接的 `DataFrame`。
* `left_on` 和 `right_on` 参数被分配给要用于进行连接的列的字符串名称。这两个 `on` 参数告诉 `pandas` 哪些值应该充当配对键，以确定要跨 `DataFrame` 合并哪些行。我们将在下一讲中更详细地讨论这个配对键的概念。

## 结语

恭喜！我们终于攻克了 `pandas`。不用担心如果你现在感觉还不太舒服——接下来几周你会有很多机会练习。

接下来，我们将用一些真实世界的数据集来弄脏我们的手，并使用我们的 `pandas` 知识来进行一些探索性数据分析。
