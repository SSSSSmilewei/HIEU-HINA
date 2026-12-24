> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — 学习目标**
> * 继续熟悉 `pandas` 语法。
> * 使用条件选择从 `DataFrame` 中提取数据。
> * 识别适合使用聚合（aggregation）的场景，并确定执行聚合的正确方法。

上次，我们介绍了 `pandas` 库作为处理数据的工具包。我们学习了 `DataFrame` 和 `Series` 数据结构，熟悉了操作表格数据的基本语法，并开始编写我们的第一行 `pandas` 代码。

在本讲中，我们将开始深入探讨一些高级的 `pandas` 语法。你们可能需要自己跟随笔记本来学习这些新的代码片段。

我们将从加载 `babynames` 数据集开始。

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

## 条件选择

条件选择允许我们从 `DataFrame` 中选择满足某些指定条件的行子集。

为了理解如何使用条件选择，我们必须查看 `.loc` 和 `[]` 方法的另一个可能的输入——布尔数组，它只是一个数组或 `Series`，其中每个元素要么是 `True`，要么是 `False`。这个布尔数组的长度必须等于 `DataFrame` 中的行数。它将返回所有在数组中对应 `True` 值的行。我们在上一讲中对 `Series` 进行条件提取时使用了非常相似的技术。

为了实际演示，让我们选择 `DataFrame` 前 10 行中所有偶数索引的行。

```python
# Ask yourself: why is :9 is the correct slice to select the first 10 rows?
babynames_first_10_rows = babynames.loc[:9, :]

# Notice how we have exactly 10 elements in our boolean array argument
babynames_first_10_rows[[True, False, True, False, True, False, True, False, True, False]]
```

```
  State Sex  Year      Name  Count
0    CA   F  1910      Mary    295
2    CA   F  1910   Dorothy    220
4    CA   F  1910   Frances    134
6    CA   F  1910    Evelyn    126
8    CA   F  1910  Virginia    101
```

我们可以使用 `.loc` 执行类似的操作：

```python
babynames_first_10_rows.loc[[True, False, True, False, True, False, True, False, True, False], :]
```

```
  State Sex  Year      Name  Count
0    CA   F  1910      Mary    295
2    CA   F  1910   Dorothy    220
4    CA   F  1910   Frances    134
6    CA   F  1910    Evelyn    126
8    CA   F  1910  Virginia    101
```

这些技术在本例中效果很好，但你能想象出列出 `True` 和 `False` 对于一个更大的 `DataFrame` 中的每一行是多么乏味吗。为了让事情变得更容易，我们可以改为将逻辑条件作为 `.loc` 或 `[]` 的输入，该输入将返回具有必要长度的布尔数组。

例如，要返回与 `F` 性别相关的所有姓名：

```python
# First, use a logical condition to generate a boolean array
logical_operator = (babynames["Sex"] == "F")

# Then, use this boolean array to filter the DataFrame
babynames[logical_operator].head()
```

```
  State Sex  Year      Name  Count
0    CA   F  1910      Mary    295
1    CA   F  1910     Helen    239
2    CA   F  1910   Dorothy    220
3    CA   F  1910  Margaret    163
4    CA   F  1910   Frances    134
```

回想一下上一讲中，`.head()` 只会返回 `DataFrame` 中的前几行。实际上，`babynames[logical operator]` 包含与性别为 `"F"` 的原始 `babynames` `DataFrame` 中等数量的行。

在这里，`logical_operator` 计算为长度为 407428 的布尔值 `Series`。

<details>
<summary>点击查看代码</summary>

```python
print("There are a total of {} values in 'logical_operator'".format(len(logical_operator)))
```

</details>

```python
print("There are a total of {} values in 'logical_operator'".format(len(logical_operator)))
```

```
There are a total of 407428 values in 'logical_operator'
```

从第 0 行开始到第 239536 行，评估为 `True` 并因此在 `DataFrame` 中返回。从第 239537 行及以后评估为 `False` 并从输出中省略。

<details>
<summary>点击查看代码</summary>

```python
print("The 0th item in this 'logical_operator' is: {}".format(logical_operator.iloc[0]))
print("The 239536th item in this 'logical_operator' is: {}".format(logical_operator.iloc[239536]))
print("The 239537th item in this 'logical_operator' is: {}".format(logical_operator.iloc[239537]))```
````

```python
print("The 0th item in this 'logical_operator' is: {}".format(logical_operator.iloc[0]))
print("The 239536th item in this 'logical_operator' is: {}".format(logical_operator.iloc[239536]))
print("The 239537th item in this 'logical_operator' is: {}".format(logical_operator.iloc[239537]))
```

```
The 0th item in this 'logical_operator' is: True
The 239536th item in this 'logical_operator' is: True
The 239537th item in this 'logical_operator' is: False
```

将 `Series` 作为参数传给 `babynames[]`，其效果与使用布尔数组相同。事实上，`[]` 选择运算符可以接收布尔 `Series`、数组和列表作为参数。这三者在本课程中经常互换使用。

我们也可以使用 `.loc` 实现类似的结果。

```python
babynames.loc[babynames["Sex"] == "F"].head()
```

```
  State Sex  Year      Name  Count
0    CA   F  1910      Mary    295
1    CA   F  1910     Helen    239
2    CA   F  1910   Dorothy    220
3    CA   F  1910  Margaret    163
4    CA   F  1910   Frances    134
```

可以使用各种按位运算符组合布尔条件，从而按多个条件过滤结果。在下表中，p 和 q 为布尔数组或 `Series`。

符号 | 用法      | 含义 
------ | ---------- | -------------------------------------
~    | ~p       | 返回 p 的逻辑非
&#124; | p &#124; q | p 或 q（OR）
&    | p & q    | p 与 q（AND）
^  | p ^ q | p 异或 q（XOR）

当使用逻辑运算符组合多个条件时，我们用一对圆括号 `()` 将每个单独的条件括起来。这会为 `pandas` 求值逻辑规定运算顺序，从而避免代码报错。

例如，如果我们想返回所有性别为 `"F"` 且出生于 2000 年之前的姓名数据，可以这样写：

```python
babynames[(babynames["Sex"] == "F") & (babynames["Year"] < 2000)].head()
```

```
  State Sex  Year      Name  Count
0    CA   F  1910      Mary    295
1    CA   F  1910     Helen    239
2    CA   F  1910   Dorothy    220
3    CA   F  1910  Margaret    163
4    CA   F  1910   Frances    134
```

注意，我们处理的是 `Series`，因此用 `and` 代替 `&`，或用 `or` 代替 `|` 都会报错。

```python
# This line of code will raise a ValueError
babynames[(babynames["Sex"] == "F") and (babynames["Year"] < 2000)].head()
```

如果我们想返回所有性别为 `"F"` *或*出生于 2000 年之前的姓名数据，可以这样写：

```python
babynames[(babynames["Sex"] == "F") | (babynames["Year"] < 2000)].head()
```

```
  State Sex  Year      Name  Count
0    CA   F  1910      Mary    295
1    CA   F  1910     Helen    239
2    CA   F  1910   Dorothy    220
3    CA   F  1910  Margaret    163
4    CA   F  1910   Frances    134
```

布尔数组选择是一个很有用的工具，但对于复杂条件会导致代码过于冗长。在下面的例子中，我们的布尔条件长到需要跨越多行代码。

```python
# Note: The parentheses surrounding the code make it possible to break the code on to multiple lines for readability
(
    babynames[(babynames["Name"] == "Bella") | 
              (babynames["Name"] == "Alex") |
              (babynames["Name"] == "Ani") |
              (babynames["Name"] == "Lisa")]
).head()
```

```
      State Sex  Year   Name  Count
6289     CA   F  1923  Bella      5
7512     CA   F  1925  Bella      8
12368    CA   F  1932   Lisa      5
14741    CA   F  1936   Lisa      8
17084    CA   F  1939   Lisa      5
```

幸运的是，`pandas` 提供了许多替代方法来构建布尔过滤器。
 
`.isin` 函数就是其中之一。该方法评估 `Series` 中的值是否包含在另一个序列（列表、数组或 `Series`）中。在下面的单元格中，我们用简洁得多的代码实现了与上面 `DataFrame` 相同的结果。

```python
names = ["Bella", "Alex", "Narges", "Lisa"]
babynames["Name"].isin(names).head()
```

```
0    False
1    False
2    False
3    False
4    False
Name: Name, dtype: bool
```

```python
babynames[babynames["Name"].isin(names)].head()
```

```
      State Sex  Year   Name  Count
6289     CA   F  1923  Bella      5
7512     CA   F  1925  Bella      8
12368    CA   F  1932   Lisa      5
14741    CA   F  1936   Lisa      8
17084    CA   F  1939   Lisa      5
```

函数 `str.startswith` 可用于基于 `Series` 对象中的字符串值定义过滤器。它检查 `Series` 中的字符串值是否以特定字符开头。

```python
# Identify whether names begin with the letter "N"
babynames["Name"].str.startswith("N").head()
```

```
0    False
1    False
2    False
3    False
4    False
Name: Name, dtype: bool
```

```python
# Extracting names that begin with the letter "N"
babynames[babynames["Name"].str.startswith("N")].head()
```

```
    State Sex  Year    Name  Count
76     CA   F  1910   Norma     23
83     CA   F  1910  Nellie     20
127    CA   F  1910    Nina     11
198    CA   F  1910    Nora      6
310    CA   F  1911  Nellie     23
```

## 添加、删除和修改列

在许多数据科学任务中，我们可能需要以某种方式更改 `DataFrame` 中包含的列。幸运的是，实现这一点的语法相当直观。

要向 `DataFrame` 添加新列，我们使用的语法与访问现有列时类似。通过编写 `df["column"]` 指定新列的名称，然后将其赋值为包含该列填充值的 `Series` 或数组。

```python
# Create a Series of the length of each name. 
babyname_lengths = babynames["Name"].str.len()

# Add a column named "name_lengths" that includes the length of each name
babynames["name_lengths"] = babyname_lengths
babynames.head(5)
```

```
  State Sex  Year      Name  Count  name_lengths
0    CA   F  1910      Mary    295             4
1    CA   F  1910     Helen    239             5
2    CA   F  1910   Dorothy    220             7
3    CA   F  1910  Margaret    163             8
4    CA   F  1910   Frances    134             7
```

如果之后需要修改现有列，我们可以再次使用 `df["column"]` 语法引用该列，然后将其重新赋值为长度匹配的新 `Series` 或数组。

```python
# Modify the “name_lengths” column to be one less than its original value
babynames["name_lengths"] = babynames["name_lengths"] - 1
babynames.head()
```

```
  State Sex  Year      Name  Count  name_lengths
0    CA   F  1910      Mary    295             3
1    CA   F  1910     Helen    239             4
2    CA   F  1910   Dorothy    220             6
3    CA   F  1910  Margaret    163             7
4    CA   F  1910   Frances    134             6
```

我们可以使用 `.rename()` 方法重命名列。它接收一个将旧列名映射到新列名的字典。

```python
# Rename “name_lengths” to “Length”
babynames = babynames.rename(columns={"name_lengths":"Length"})
babynames.head()
```

```
  State Sex  Year      Name  Count  Length
0    CA   F  1910      Mary    295       3
1    CA   F  1910     Helen    239       4
2    CA   F  1910   Dorothy    220       6
3    CA   F  1910  Margaret    163       7
4    CA   F  1910   Frances    134       6
```

如果我们想从 `DataFrame` 中删除一列或一行，可以调用 `.drop` [(文档)](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.drop.html) 方法。使用 `axis` 参数指定要删除的是列还是行。除非另有说明，`pandas` 默认假设我们要删除的是行。

```python
# Drop our new "Length" column from the DataFrame
babynames = babynames.drop("Length", axis="columns")
babynames.head(5)
```

```
  State Sex  Year      Name  Count
0    CA   F  1910      Mary    295
1    CA   F  1910     Helen    239
2    CA   F  1910   Dorothy    220
3    CA   F  1910  Margaret    163
4    CA   F  1910   Frances    134
```

注意，我们将 `babynames` *重新赋值*为了 `babynames.drop(...)` 的结果。这是一个微妙但重要的细节：`pandas` 的表操作**不会原地（in-place）发生**。调用 `df.drop(...)` 会输出一个移除了目标行/列的 `df` *副本*，而不会修改原始的 `df` 表。 

换句话说，如果我们仅仅调用：

```python
# This creates a copy of `babynames` and removes the column "Name"...
babynames.drop("Name", axis="columns")

# ...but the original `babynames` is unchanged! 
# Notice that the "Name" column is still present
babynames.head(5)
```

```
  State Sex  Year      Name  Count
0    CA   F  1910      Mary    295
1    CA   F  1910     Helen    239
2    CA   F  1910   Dorothy    220
3    CA   F  1910  Margaret    163
4    CA   F  1910   Frances    134
```

## 常用工具函数

`pandas` 包含一个庞大的函数库，有助于简化从其数据结构中设置和获取信息的过程。在接下来的部分中，我们将概述对 Data 100 最有帮助的主要工具函数。

要讲完 `pandas` 提供的所有功能可能需要整整一个学期！我们将带你了解最常用的函数，并鼓励你自己去探索和尝试。 

- `NumPy` 和内置函数支持
- `.shape`
- `.size`
- `.describe() `
- `.sample()`
- `.value_counts()`
- `.unique()`
- `.sort_values()`

`pandas` [文档](https://pandas.pydata.org/docs/reference/index.html)将是 Data 100 及今后学习中的宝贵资源。

### `NumPy`

`pandas` 专为与 `NumPy` 良好协同工作而设计，它是你在 [Data 8](https://www.data8.org/su23/reference/#array-functions-and-methods) 中接触过的数组计算框架。几乎任何 `NumPy` 函数都可以应用于 `pandas` 的 `DataFrame` 和 `Series`。

```python
# Pull out the number of babies named Yash each year
yash_count = babynames[babynames["Name"] == "Yash"]["Count"]
yash_count.head()
```

```
331824     8
334114     9
336390    11
338773    12
341387    10
Name: Count, dtype: int64
```

```python
# Average number of babies named Yash each year
np.mean(yash_count)
```

```
17.142857142857142
```

```python
# Max number of babies named Yash born in any one year
np.max(yash_count)
```

```
29
```

### `.shape` 与 `.size`

`.shape` 和 `.size` 是 `Series` 和 `DataFrame` 的属性，用于衡量结构中存储的数据“体量”。调用 `.shape` 返回一个包含 `DataFrame` 或 `Series` 中行数和列数的元组。`.size` 用于查找结构中的元素总数，等于行数乘以列数。 

许多函数严格要求参数沿某些轴的维度相互匹配。调用这些查找维度的函数比手动逐个计数快得多。

```python
# Return the shape of the DataFrame, in the format (num_rows, num_columns)
babynames.shape
```

```
(407428, 5)
```

```python
# Return the size of the DataFrame, equal to num_rows * num_columns
babynames.size
```

```
2037140
```

### `.describe()`

如果需要从 `DataFrame` 中获取多项统计指标（最小值、最大值、均值等），可以使用 `.describe()` [(文档)](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.describe.html) 一次性计算出所有指标。

```python
babynames.describe()
```

```
                Year          Count
count  407428.000000  407428.000000
mean     1985.733609      79.543456
std        27.007660     293.698654
min      1910.000000       5.000000
25%      1969.000000       7.000000
50%      1992.000000      13.000000
75%      2008.000000      38.000000
max      2022.000000    8260.000000
```

如果对分类数据调用 `.describe()`，则会报告一组不同的统计指标。

```python
babynames["Sex"].describe()
```

```
count     407428
unique         2
top            F
freq      239537
Name: Sex, dtype: object
```

### `.sample()`

正如我们将在本学期后面看到的，随机过程是许多数据科学技术的核心（例如训练集-测试集划分、自助法（bootstrapping）和交叉验证）。`.sample()` [(文档)](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sample.html) 让我们可以快速随机选取条目（从 `DataFrame` 调用时为一行，从 `Series` 调用时为一个值）。

默认情况下，`.sample()` 进行*无放回*抽样。传入参数 `replace=True` 即可进行有放回抽样。

```python
# Sample a single row
babynames.sample()
```

自然，这可以与其他方法和运算符（如 `iloc` 等）链式调用。

```python
# Sample 5 random rows, and select all columns after column 2
babynames.sample(5).iloc[:, 2:]
```

```
        Year      Name  Count
206424  2014      Vida     43
19230   1942   Nanette     12
362321  2007   Coleman     14
208140  2014  Angelika      8
263843  1952     Wally      8
```

```python
# Randomly sample 4 names from the year 2000, with replacement, and select all columns after column 2
babynames[babynames["Year"] == 2000].sample(4, replace = True).iloc[:, 2:]
```

### `.value_counts()`

`Series.value_counts()` [(文档)](https://pandas.pydata.org/docs/reference/api/pandas.Series.value_counts.html) 方法统计 `Series` 中每个唯一值出现的次数。换句话说，它*计算*每个唯一*值*出现的次数。这通常用于确定 `Series` 中最常见或最不常见的条目。

在下面的例子中，我们可以通过统计每个名字在 `babynames` 的 `"Name"` 列中出现的次数，来找出拥有最多“至少有一人使用该名字的年份”的名字。注意，返回值也是一个 `Series`。

```python
babynames["Name"].value_counts().head()
```

```
Name
Jean         223
Francis      221
Guadalupe    218
Jessie       217
Marion       214
Name: count, dtype: int64
```

### `.unique()`

如果我们有一个包含许多重复值的 `Series`，可以使用 `.unique()` [(文档)](https://pandas.pydata.org/docs/reference/api/pandas.unique.html) 仅识别出其中的*唯一*值。在这里，我们返回包含 `babynames` 中所有名字的数组。

```python
babynames["Name"].unique()
```

```
array(['Mary', 'Helen', 'Dorothy', ..., 'Zae', 'Zai', 'Zayvier'],
      dtype=object)
```

### `.sort_values()`

对 `DataFrame` 进行排序有助于分离出极值。例如，按降序（即从高到低）排列的行中的前 5 项就是最大的 5 个值。`.sort_values` [(文档)](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html) 允许我们按指定列对 `DataFrame` 或 `Series` 进行排序。我们可以选择按 `ascending`（升序，默认）或 `descending`（降序）接收行。

```python
# Sort the "Count" column from highest to lowest
babynames.sort_values(by="Count", ascending=False).head()
```

```
       State Sex  Year     Name  Count
268041    CA   M  1957  Michael   8260
267017    CA   M  1956  Michael   8258
317387    CA   M  1990  Michael   8246
281850    CA   M  1969  Michael   8245
283146    CA   M  1970  Michael   8196
```

与在 `DataFrame` 上调用 `.value_counts()` 时不同，在 `Series` 上调用 `.value_counts()` 时，我们不需要显式指定用于排序的列。我们仍然可以指定排序方式——即值是按升序还是降序排列。

```python
# Sort the "Name" Series alphabetically
babynames["Name"].sort_values(ascending=True).head()
```

```
366001      Aadan
384005      Aadan
369120      Aadan
398211    Aadarsh
370306      Aaden
Name: Name, dtype: object
```

## 自定义排序

现在，让我们尝试用不同的方法解决一个排序问题。假设我们想找出最长的婴儿名字，并据此对数据进行排序。

我们将从加载 `babynames` 数据集开始。请注意，该数据集已过滤为仅包含加利福尼亚州的数据。

<details>
<summary>点击查看代码</summary>

```python
# This code pulls census data and loads it into a DataFrame
# We won't cover it explicitly in this class, but you are welcome to explore it on your own
import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)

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

babynames.tail(10)
```

</details>

```python
# This code pulls census data and loads it into a DataFrame
# We won't cover it explicitly in this class, but you are welcome to explore it on your own
import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)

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

babynames.tail(10)
```

```
       State Sex  Year     Name  Count
407418    CA   M  2022     Zach      5
407419    CA   M  2022  Zadkiel      5
407420    CA   M  2022      Zae      5
407421    CA   M  2022      Zai      5
407422    CA   M  2022      Zay      5
407423    CA   M  2022  Zayvier      5
407424    CA   M  2022      Zia      5
407425    CA   M  2022     Zora      5
407426    CA   M  2022   Zuriel      5
407427    CA   M  2022     Zylo      5
```

### 方法 1：创建临时列

一种实现此目的的方法是先创建一个包含名称长度的列。

```python
# Create a Series of the length of each name
babyname_lengths = babynames["Name"].str.len()

# Add a column named "name_lengths" that includes the length of each name
babynames["name_lengths"] = babyname_lengths
babynames.head(5)
```

```
  State Sex  Year      Name  Count  name_lengths
0    CA   F  1910      Mary    295             4
1    CA   F  1910     Helen    239             5
2    CA   F  1910   Dorothy    220             7
3    CA   F  1910  Margaret    163             8
4    CA   F  1910   Frances    134             7
```

然后我们可以使用 `.sort_values()` 根据该列对 `DataFrame` 进行排序：

```python
# Sort by the temporary column
babynames = babynames.sort_values(by="name_lengths", ascending=False)
babynames.head(5)
```

```
       State Sex  Year             Name  Count  name_lengths
334166    CA   M  1996  Franciscojavier      8            15
337301    CA   M  1997  Franciscojavier      5            15
339472    CA   M  1998  Franciscojavier      6            15
321792    CA   M  1991  Ryanchristopher      7            15
327358    CA   M  1993  Johnchristopher      5            15
```

最后，我们可以从 `babynames` 中删除 `name_length` 列，以防止我们的表格变得杂乱。

```python
# Drop the 'name_length' column
babynames = babynames.drop("name_lengths", axis='columns')
babynames.head(5)
```

```
       State Sex  Year             Name  Count
334166    CA   M  1996  Franciscojavier      8
337301    CA   M  1997  Franciscojavier      5
339472    CA   M  1998  Franciscojavier      6
321792    CA   M  1991  Ryanchristopher      7
327358    CA   M  1993  Johnchristopher      5
```

### 方法 2：使用 `key` 参数排序

另一种方法是使用 `.sort_values()` 的 `key` 参数。在这里，我们可以指定按 `"Name"` 值的长度进行排序。

```python
babynames.sort_values("Name", key=lambda x: x.str.len(), ascending=False).head()
```

```
       State Sex  Year             Name  Count
334166    CA   M  1996  Franciscojavier      8
327472    CA   M  1993  Ryanchristopher      5
337301    CA   M  1997  Franciscojavier      5
337477    CA   M  1997  Ryanchristopher      5
312543    CA   M  1987  Franciscojavier      5
```

### 方法 3：使用 `map` 函数排序

我们还可以对 `Series` 使用 `map` 函数来解决这个问题。假设我们想按每个 `"Name"` 中的 `"dr"` 和 `"ea"` 数量对 `babynames` 表进行排序。我们将定义函数 `dr_ea_count` 来帮助我们。

```python
# First, define a function to count the number of times "dr" or "ea" appear in each name
def dr_ea_count(string):
    return string.count('dr') + string.count('ea')

# Then, use `map` to apply `dr_ea_count` to each name in the "Name" column
babynames["dr_ea_count"] = babynames["Name"].map(dr_ea_count)

# Sort the DataFrame by the new "dr_ea_count" column so we can see our handiwork
babynames = babynames.sort_values(by="dr_ea_count", ascending=False)
babynames.head()
```

```
       State Sex  Year      Name  Count  dr_ea_count
115957    CA   F  1990  Deandrea      5            3
101976    CA   F  1986  Deandrea      6            3
131029    CA   F  1994  Leandrea      5            3
108731    CA   F  1988  Deandrea      5            3
308131    CA   M  1985  Deandrea      6            3
```

一旦使用完毕，我们可以删除 `dr_ea_count` 以保持表格整洁。

```python
# Drop the `dr_ea_count` column
babynames = babynames.drop("dr_ea_count", axis = 'columns')
babynames.head(5)
```

```
       State Sex  Year      Name  Count
115957    CA   F  1990  Deandrea      5
101976    CA   F  1986  Deandrea      6
131029    CA   F  1994  Leandrea      5
108731    CA   F  1988  Deandrea      5
308131    CA   M  1985  Deandrea      6
```

## 结语

Manipulating `DataFrames` 不是一天就能掌握的技能。由于 `pandas` 的灵活性，从点 A 到点 B 有许多不同的方法。我们建议尝试多种不同的方法来解决同一问题，以获得更多练习并更快地达到精通水平。

接下来，我们将开始深入挖掘分组数据的机制。

</details>
