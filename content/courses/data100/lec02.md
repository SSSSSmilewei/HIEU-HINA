> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — Learning Outcomes**
> - 学习更多关键数据结构：`DataFrame` 和 `Index`。
> - 了解提取数据的常用方法：`.loc`、`.iloc` 和 `[]`。

我们继续学习表格数据抽象，讨论 `DataFrame` 和 `Index` 对象。

## `DataFrame`s and Indices

### `DataFrame`

```python
import pandas as pd
elections = pd.read_csv("data/elections.csv")
elections
```

```
     Year          Candidate                  Party  Popular vote Result  \
0    1824     Andrew Jackson  Democratic-Republican        151271   loss   
1    1824  John Quincy Adams  Democratic-Republican        113142    win   
2    1828     Andrew Jackson             Democratic        642806    win   
3    1828  John Quincy Adams    National Republican        500897   loss   
4    1832     Andrew Jackson             Democratic        702735    win   
..    ...                ...                    ...           ...    ...   
182  2024       Donald Trump             Republican      77303568    win   
183  2024      Kamala Harris             Democratic      75019230   loss   
184  2024         Jill Stein                  Green        861155   loss   
185  2024     Robert Kennedy            Independent        756383   loss   
186  2024       Chase Oliver      Libertarian Party        650130   loss   

             %  
0    57.210122  
1    42.789878  
2    56.203927  
3    43.796073  
4    54.574789  
..         ...  
182  49.808629  
183  48.336772  
184   0.554864  
185   0.487357  
186   0.418895  

[187 rows x 6 columns]
```

上面的代码将我们的 `DataFrame` 对象存储在变量 ````elections```` 中。经检查，我们的 ````elections```` `DataFrame` 有 182 行和 6 列（`Year`、`Candidate`、`Party`、`Popular Vote`、`Result`、 `%`）。每一行代表一个单一记录——在我们的示例中，是来自某一年份的总统候选人。每一列代表该记录的单一属性或特征。

#### Using a List and Column Name(s)

我们现在来探索创建包含我们自己数据的 `DataFrame`。

考虑以下示例。第一个代码单元格创建了一个具有单个列 `Numbers` 的 `DataFrame`。

```python
df_list = pd.DataFrame([1, 2, 3], columns=["Numbers"])
df_list
```

```
   Numbers
0        1
1        2
2        3
```

第二个创建了一个具有列 `Numbers` 和 `Description` 的 `DataFrame`。注意如何需要二维值的列表来初始化第二个 `DataFrame` —— 每个嵌套列表表示单行数据。

```python
df_list = pd.DataFrame([[1, "one"], [2, "two"]], columns = ["Number", "Description"])
df_list
```

```
   Number Description
0       1         one
1       2         two
```

#### From a Dictionary

创建 `DataFrame` 的第三种（也更常见）方式是使用字典。字典的键表示列名，字典的值表示列值。

下面是实现这种方法的两种方式。第一种基于指定 `DataFrame` 的列，第二种基于指定 `DataFrame` 的行。

```python
df_dict = pd.DataFrame({
    "Fruit": ["Strawberry", "Orange"], 
    "Price": [5.49, 3.99]
})
df_dict
```

```
        Fruit  Price
0  Strawberry   5.49
1      Orange   3.99
```

```python
df_dict = pd.DataFrame(
    [
        {"Fruit":"Strawberry", "Price":5.49}, 
        {"Fruit": "Orange", "Price":3.99}
    ]
)
df_dict
```

```
        Fruit  Price
0  Strawberry   5.49
1      Orange   3.99
```

#### From a `Series`

之前，我们解释了 `Series` 如何与 `DataFrame` 中的一列同义。因此，`DataFrame` 等同于一组 `Series`，它们共享相同的 `Index`。

事实上，我们可以通过合并两个或更多 `Series` 来初始化一个 `DataFrame`。考虑 `Series` `s_a` 和 `s_b`。

```python
# Notice how our indices, or row labels, are the same

s_a = pd.Series(["a1", "a2", "a3"], index = ["r1", "r2", "r3"])
s_b = pd.Series(["b1", "b2", "b3"], index = ["r1", "r2", "r3"])
```

我们可以使用以下两种常见方法（如下所示）将单个 `Series` 转换为 `DataFrame`：

```python
pd.DataFrame(s_a)
```

```
     0
r1  a1
r2  a2
r3  a3
```

```python
s_b.to_frame()
```

```
     0
r1  b1
r2  b2
r3  b3
```

要合并这两个 `Series` 并指定它们的列名，我们使用以下语法：

```python
pd.DataFrame({
    "A-column": s_a, 
    "B-column": s_b
})
```

```
   A-column B-column
r1       a1       b1
r2       a2       b2
r3       a3       b3
```

### Indices

在更技术化的笔记中，索引不必是整数，也不必是唯一的。例如，我们可以将 `elections` `DataFrame` 的索引设置为总统候选人的姓名。

```python
# Creating a DataFrame from a CSV file and specifying the index column
elections = pd.read_csv("data/elections.csv", index_col = "Candidate")
elections
```

```
                   Year                  Party  Popular vote Result          %
Candidate                                                                     
Andrew Jackson     1824  Democratic-Republican        151271   loss  57.210122
John Quincy Adams  1824  Democratic-Republican        113142    win  42.789878
Andrew Jackson     1828             Democratic        642806    win  56.203927
John Quincy Adams  1828    National Republican        500897   loss  43.796073
Andrew Jackson     1832             Democratic        702735    win  54.574789
...                 ...                    ...           ...    ...        ...
Donald Trump       2024             Republican      77303568    win  49.808629
Kamala Harris      2024             Democratic      75019230   loss  48.336772
Jill Stein         2024                  Green        861155   loss   0.554864
Robert Kennedy     2024            Independent        756383   loss   0.487357
Chase Oliver       2024      Libertarian Party        650130   loss   0.418895

[187 rows x 5 columns]
```

我们还可以选择一个新列并将其设置为 `DataFrame` 的索引。例如，我们可以将 `elections` `DataFrame` 的索引设置为代表候选人政党的值。

```python
elections.reset_index(inplace = True) # Resetting the index so we can set it again
# This sets the index to the "Party" column
elections.set_index("Party")
```

```
                               Candidate  Year  Popular vote Result          %
Party                                                                         
Democratic-Republican     Andrew Jackson  1824        151271   loss  57.210122
Democratic-Republican  John Quincy Adams  1824        113142    win  42.789878
Democratic                Andrew Jackson  1828        642806    win  56.203927
National Republican    John Quincy Adams  1828        500897   loss  43.796073
Democratic                Andrew Jackson  1832        702735    win  54.574789
...                                  ...   ...           ...    ...        ...
Republican                  Donald Trump  2024      77303568    win  49.808629
Democratic                 Kamala Harris  2024      75019230   loss  48.336772
Green                         Jill Stein  2024        861155   loss   0.554864
Independent               Robert Kennedy  2024        756383   loss   0.487357
Libertarian Party           Chase Oliver  2024        650130   loss   0.418895

[187 rows x 5 columns]
```

并且，如果我们愿意，我们可以将索引恢复为默认的整数列表。

```python
# This resets the index to be the default list of integer
elections.reset_index(inplace=True) 
elections.index
```

```
RangeIndex(start=0, stop=187, step=1)
```

还应该注意的是，构成索引的行标签不必是唯一的。虽然索引值可以是唯一的且数值上可以作为行号，但它们也可以是命名的且非唯一的。

在这里我们看到的是唯一的数值索引值。

> **image — images/uniqueindex.png**
> :alt: A table is shown. The index is highlighted counting up from 0 to 5.
> :width: 400

然而，这里索引值是不唯一的。

> **image — images/non-uniqueindex.png**
> :alt: Another table is shown. This time the index is labeled 'Year' and has values 2008, 2008, 2012, 2012, 2016, 2016.
> :width: 400

## `DataFrame` Attributes: Index, Columns, and Shape

另一方面，`DataFrame` 中的列名称几乎总是唯一的。回顾 `elections` 数据集，将两个名为 `"Candidate"` 的列放在一起是不合理的。有时，你需要提取这些不同的值，特别是行和列标签的列表。

对于索引/行标签，使用 `DataFrame.index`：

```python
elections.set_index("Party", inplace = True)
elections.index
```

```
Index(['Democratic-Republican', 'Democratic-Republican', 'Democratic',
       'National Republican', 'Democratic', 'National Republican',
       'Anti-Masonic', 'Whig', 'Democratic', 'Whig',
       ...
       'Green', 'Democratic', 'Republican', 'Libertarian', 'Green',
       'Republican', 'Democratic', 'Green', 'Independent',
       'Libertarian Party'],
      dtype='object', name='Party', length=187)
```

对于列标签，使用 `DataFrame.columns`：

```python
elections.columns
```

```
Index(['index', 'Candidate', 'Year', 'Popular vote', 'Result', '%'], dtype='object')
```

对于 `DataFrame` 的形状，我们可以使用 `DataFrame.shape` 来获取行数和列数：

```python
elections.shape
```

```
(187, 6)
```

## Slicing in `DataFrame`s

现在我们已经更深入地了解了 `DataFrame`，让我们进一步探讨其功能。

`DataFrame` 类的 API（应用编程接口）非常庞大。在本节中，我们将讨论几个 `DataFrame` API 的方法，以便我们提取数据的子集。

操作 `DataFrame` 最简单的方法是提取行和列的子集，称为**切片**。

我们可能希望提取数据的最常见方式是抓取：

- `DataFrame` 中的第一行或最后 `n` 行。
- 带有特定标签的数据。
- 特定位置的数据。

我们将使用 `DataFrame` 类 的四种主要方法来实现这一点：

1. `.head` and `.tail`
2. `.loc`
3. `.iloc`
4. `[]`

### Extracting data with `.head` and `.tail`

我们想要提取数据的最简单场景是我们只想选择 `DataFrame` 的前几行或后几行。

要提取 `DataFrame` `df` 的前 `n` 行，我们使用语法 `df.head(n)`。

```python
elections = pd.read_csv("data/elections.csv")
```

```python
# Extract the first 5 rows of the DataFrame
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

同样，调用 `df.tail(n)` 允许我们提取 `DataFrame` 的最后 `n` 行。

```python
# Extract the last 5 rows of the DataFrame
elections.tail(5)
```

```
     Year       Candidate              Party  Popular vote Result          %
182  2024    Donald Trump         Republican      77303568    win  49.808629
183  2024   Kamala Harris         Democratic      75019230   loss  48.336772
184  2024      Jill Stein              Green        861155   loss   0.554864
185  2024  Robert Kennedy        Independent        756383   loss   0.487357
186  2024    Chase Oliver  Libertarian Party        650130   loss   0.418895
```

### Label-based Extraction: Indexing with `.loc`

对于提取带有特定列或索引标签的数据的更复杂任务，我们可以使用 `.loc`。`.loc` 访问器允许我们指定我们希望提取的行和列的***标签***。**标签**（通常称为**索引**）是 `DataFrame` 最左侧的粗体文本，而**列标签**是 `DataFrame` 最顶端的列名。

> **image — images/locgraphic.png**
> :alt: A dataframe is shown with the column labels and row labels annotated.
> :width: 800

要使用 `.loc` 抓取数据，我们必须指定数据所在的位置行和列的标签。行标签是 `.loc` 函数的第一个参数；列标签是第二个参数。

`.loc` 的参数可以是：

- 一个单一值。
- 一个切片。
- 一个列表。

例如，要选择单个值，我们可以从 `elections` `DataFrame` 中选择标号为 `0` 的行和标号为 `Candidate` 的列。

```python
elections.loc[0, 'Candidate']
```

```
'Andrew Jackson'
```

请记住，如果只传入一个单一值作为参数，将产生一个 `Series`。下面，我们从 `"Popular vote"` 列中提取了一个 `Series` 作为子集。

```python
elections.loc[[87, 25, 179], "Popular vote"]
```

```
87     15761254
25       848019
179    74216154
Name: Popular vote, dtype: int64
```

注意，如果我们将 `"Popular vote"` 作为列表传递，输出将是一个 `DataFrame`。

```python
elections.loc[[87, 25, 179], ["Popular vote"]]
```

```
     Popular vote
87       15761254
25         848019
179      74216154
```

要选择 *多个* 行和列，我们可以使用 Python 的切片记法。这里，我们选择标签为 `0` 到 `3` 的行，以及标签为 `"Year"` 到 `"Popular vote"` 的列。请注意，与 Python 的切片不同，`.loc` 是 *包含* 右上边界的。

```python
elections.loc[0:3, 'Year':'Popular vote']
```

```
   Year          Candidate                  Party  Popular vote
0  1824     Andrew Jackson  Democratic-Republican        151271
1  1824  John Quincy Adams  Democratic-Republican        113142
2  1828     Andrew Jackson             Democratic        642806
3  1828  John Quincy Adams    National Republican        500897
```

假设我们想要提取 `elections` `DataFrame` 中前四行 *所有* 列的值。使用简写 `:` 可以方便实现这一点。

```python
elections.loc[0:3, :]
```

```
   Year          Candidate                  Party  Popular vote Result  \
0  1824     Andrew Jackson  Democratic-Republican        151271   loss   
1  1824  John Quincy Adams  Democratic-Republican        113142    win   
2  1828     Andrew Jackson             Democratic        642806    win   
3  1828  John Quincy Adams    National Republican        500897   loss   

           %  
0  57.210122  
1  42.789878  
2  56.203927  
3  43.796073  
```

我们可以使用相同的简写来提取所有行。

```python
elections.loc[:, ["Year", "Candidate", "Result"]]
```

```
     Year          Candidate Result
0    1824     Andrew Jackson   loss
1    1824  John Quincy Adams    win
2    1828     Andrew Jackson    win
3    1828  John Quincy Adams   loss
4    1832     Andrew Jackson    win
..    ...                ...    ...
182  2024       Donald Trump    win
183  2024      Kamala Harris   loss
184  2024         Jill Stein   loss
185  2024     Robert Kennedy   loss
186  2024       Chase Oliver   loss

[187 rows x 3 columns]
```

有几件事我们应该注意。首先，与传统的 Python 不同，`pandas` 允许我们切片字符串值（在本例中为列标签）。其次，使用 `.loc` 进行切片是*包含性的*。请注意，我们得到的 `DataFrame` 包含我们指定的切片标签之间（包括两者）的所有行和列。

同样地，我们可以使用一个列表在我们的 `elections` `DataFrame` 中获取多行和多列。

```python
elections.loc[[0, 1, 2, 3], ['Year', 'Candidate', 'Party', 'Popular vote']]
```

```
   Year          Candidate                  Party  Popular vote
0  1824     Andrew Jackson  Democratic-Republican        151271
1  1824  John Quincy Adams  Democratic-Republican        113142
2  1828     Andrew Jackson             Democratic        642806
3  1828  John Quincy Adams    National Republican        500897
```

最后，我们可以互换列表和切片符号。

```python
elections.loc[[0, 1, 2, 3], :]
```

```
   Year          Candidate                  Party  Popular vote Result  \
0  1824     Andrew Jackson  Democratic-Republican        151271   loss   
1  1824  John Quincy Adams  Democratic-Republican        113142    win   
2  1828     Andrew Jackson             Democratic        642806    win   
3  1828  John Quincy Adams    National Republican        500897   loss   

           %  
0  57.210122  
1  42.789878  
2  56.203927  
3  43.796073  
```

### Integer-based Extraction: Indexing with `.iloc`

使用 `.iloc` 的切片与 `.loc` 类似。然而，`.iloc` 使用行和列的 *索引位置* 而不是标签（想想：**l**oc 使用标签；**i**loc 使用索引）。`.iloc` 函数的参数也类似——允许单个值、列表、索引以及它们的任何组合。

让我们开始复现我们上面的结果。我们将从选择 `elections` `DataFrame` 中的第一个总统候选人开始：

```python
# elections.loc[0, "Candidate"] - Previous approach
elections.iloc[0, 1]
```

注意，`.loc` 和 `.iloc` 的第一个参数是相同的。这是因为带有标签 `0` 的行在 `elections` `DataFrame` 的 $0^{\text{th}}$（等效于第一位置）位置上方便地存在。总的来说，任何行标签从 0 开始升序递增的 `DataFrame` 都是如此。

并且，和之前一样，如果我们只传入一个单一的值参数，结果将是一个 `Series`。

```python
elections.iloc[[1,2,3],1]
```

```
1    John Quincy Adams
2       Andrew Jackson
3    John Quincy Adams
Name: Candidate, dtype: object
```

然而，当我们使用 `.iloc` 选择前四行和前四列时，我们注意到了一些东西。

```python
# elections.loc[0:3, 'Year':'Popular vote'] - Previous approach
elections.iloc[0:4, 0:4]
```

```
   Year          Candidate                  Party  Popular vote
0  1824     Andrew Jackson  Democratic-Republican        151271
1  1824  John Quincy Adams  Democratic-Republican        113142
2  1828     Andrew Jackson             Democratic        642806
3  1828  John Quincy Adams    National Republican        500897
```

`.iloc` 中的切片不再包含右端点——它是*排他的*。换句话说，使用 `.iloc` 时切片的右端点不包含在内。这是 `pandas` 语法的一个细微之处；你会通过实践习惯它。

列表行为正如预期的那样工作。

```python
#elections.loc[[0, 1, 2, 3], ['Year', 'Candidate', 'Party', 'Popular vote']] - Previous Approach
elections.iloc[[0, 1, 2, 3], [0, 1, 2, 3]]
```

```
   Year          Candidate                  Party  Popular vote
0  1824     Andrew Jackson  Democratic-Republican        151271
1  1824  John Quincy Adams  Democratic-Republican        113142
2  1828     Andrew Jackson             Democratic        642806
3  1828  John Quincy Adams    National Republican        500897
```

就像`.loc`一样，我们可以用冒号与`.iloc`一起提取所有行或所有列。

```python
elections.iloc[:, 0:3]
```

```
     Year          Candidate                  Party
0    1824     Andrew Jackson  Democratic-Republican
1    1824  John Quincy Adams  Democratic-Republican
2    1828     Andrew Jackson             Democratic
3    1828  John Quincy Adams    National Republican
4    1832     Andrew Jackson             Democratic
..    ...                ...                    ...
182  2024       Donald Trump             Republican
183  2024      Kamala Harris             Democratic
184  2024         Jill Stein                  Green
185  2024     Robert Kennedy            Independent
186  2024       Chase Oliver      Libertarian Party

[187 rows x 3 columns]
```

这个讨论提出了这样的问题：什么时候应该使用`.loc`还是`.iloc`？在大多数情况下，`.loc`通常更安全。您可以想象`.iloc`在应用于数据排序可能会变化的数据集时可能会返回不正确的值。但是，`.iloc`仍然可以很有用——例如，如果您正在查看一个按电影票房排序的`DataFrame`并想获取某一年份的中位数收益，那么您可以使用`.iloc`来索引中间的行。

总体而言，记住以下几点很重要：

- `.loc` 执行基于**标签**的提取。
- `.iloc` 执行基于整数的提取。

### Context-dependent Extraction: Indexing with `[]`

`[]` 选择运算符是最令人困惑的，但也是最常用的。它只接受一个参数，可以是以下之一：

1. 一组行号的切片。
2. 一列标签的列表。
3. 单个列标签。

也就是说，`[]` 是*上下文相关的*。让我们看一些例子。

#### A slice of row numbers

假设我们想要 `elections` `DataFrame` 的前四行。

```python
elections[0:4]
```

```
   Year          Candidate                  Party  Popular vote Result  \
0  1824     Andrew Jackson  Democratic-Republican        151271   loss   
1  1824  John Quincy Adams  Democratic-Republican        113142    win   
2  1828     Andrew Jackson             Democratic        642806    win   
3  1828  John Quincy Adams    National Republican        500897   loss   

           %  
0  57.210122  
1  42.789878  
2  56.203927  
3  43.796073  
```

#### A list of column labels

现在我们想要前四个列。

```python
elections[["Year", "Candidate", "Party", "Popular vote"]]
```

```
     Year          Candidate                  Party  Popular vote
0    1824     Andrew Jackson  Democratic-Republican        151271
1    1824  John Quincy Adams  Democratic-Republican        113142
2    1828     Andrew Jackson             Democratic        642806
3    1828  John Quincy Adams    National Republican        500897
4    1832     Andrew Jackson             Democratic        702735
..    ...                ...                    ...           ...
182  2024       Donald Trump             Republican      77303568
183  2024      Kamala Harris             Democratic      75019230
184  2024         Jill Stein                  Green        861155
185  2024     Robert Kennedy            Independent        756383
186  2024       Chase Oliver      Libertarian Party        650130

[187 rows x 4 columns]
```

#### A single-column label

最后，`[]` 允许我们只提取 `"Candidate"` 列。

```python
elections["Candidate"]
```

```
0         Andrew Jackson
1      John Quincy Adams
2         Andrew Jackson
3      John Quincy Adams
4         Andrew Jackson
             ...        
182         Donald Trump
183        Kamala Harris
184           Jill Stein
185       Robert Kennedy
186         Chase Oliver
Name: Candidate, Length: 187, dtype: object
```

输出是一个 `Series`！在这一课程中，我们将非常熟悉 `[]`，特别是用于选择列。在实践中，`[]` 远比 `.loc` 更常用，尤其是因为它简洁得多。

## Parting Note

`pandas` 库非常庞大，包含许多有用的函数。这是一个指向其[文档](https://pandas.pydata.org/docs/)的链接。我们当然不期望你记住库的每一个方法，我们会为考试提供一个参考表。

Data 100 介绍性的 `pandas` 讲座将提供关键数据结构和方法的总体视图，这些将成为你 `pandas` 知识的基础。这门课程的目标是帮助你熟悉真实世界编程实践……搜索！你的问题答案可以在文档、Stack Overflow 等地方找到。能够搜索、阅读和实现文档是任何数据科学家的重要生活技能。

有了这一点，我们将进入 Pandas II！
