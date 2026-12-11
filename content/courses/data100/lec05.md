> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **笔记 — 学习目标**
> * 识别常见的文件格式
> * 根据变量类型对数据进行分类
> * 提高对数据保真度问题的认识，并培养针对性解决方案

在前几节课中，我们学习了`pandas`是一个工具包，用于重新构建、修改和探索数据集。我们尚未涉及的是*如何*做出这些数据转换决策。当我们从“现实世界”接收到一组新数据时，我们如何知道应该对这些数据进行什么处理，才能将其转换为可用形式？

**数据清洗**，也称为**数据整理**，是将原始数据转换为便于后续分析的过程。它通常用于解决以下问题：

* 结构或格式不清晰
* 缺失或损坏的值
* 单位换算
* ……等等

**探索性数据分析（EDA）**是理解新数据集的过程。这是一种开放性、非正式的分析，涉及熟悉数据中存在的变量、发现潜在假设，以及识别数据可能存在的问题。这最后一点通常会促使进一步的数据清洗，以解决数据集格式中的任何问题；因此，EDA与数据清洗往往被视为一个“无限循环”，每个过程都会推动另一个过程。

在本节课中，我们将考虑在进行数据清洗和EDA时要考虑的关键数据属性。做这些时，我们将为你开发一份“清单”，以便你在处理新数据集时参考。在整个过程中，我们将对数据科学生命周期中的这一早期（但非常重要！）阶段有更深入的理解。

```python
import numpy as np
import pandas as pd

import matplotlib.pyplot as plt
import seaborn as sns
#%matplotlib inline
plt.rcParams['figure.figsize'] = (12, 9)

sns.set()
sns.set_context('talk')
np.set_printoptions(threshold=20, precision=2, suppress=True)
pd.set_option('display.max_rows', 30)
pd.set_option('display.max_columns', None)
pd.set_option('display.precision', 2)
# This option stops scientific notation for pandas
pd.set_option('display.float_format', '{:.2f}'.format)

# Silence some spurious seaborn warnings
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)
```

## Structure

我们通常喜欢矩形数据用于数据分析。矩形结构易于操作和分析。数据清洗的一个关键要素是关于将数据转换为更矩形。

有两种类型的矩形数据：表格和矩阵。表格具有命名的列和不同数据类型，并使用数据转换语言进行操作。矩阵包含相同类型的数据，并使用线性代数进行操作。

### File Formats

有许多用于存储结构化数据的文件类型：TSV、JSON、XML、ASCII、SAS 等。我们只会在讲座中讨论 CSV、TSV 和 JSON，但你很可能在处理不同数据集时遇到其他格式。阅读文档是你理解如何处理众多不同文件类型的最高效方法。

#### CSV

**逗号分隔值（CSV）** 是常见的表格数据格式。
在过去的两个 `pandas` 讲座中，我们简要涉及了文件格式的概念：数据在文件中存储时的编码方式。具体而言，我们的 `elections` 和 `babynames` 数据集存储并加载为 CSV：

```python
pd.read_csv("data/elections.csv").head(5)
```

```
   Year          Candidate                  Party  Popular vote Result     %
0  1824     Andrew Jackson  Democratic-Republican        151271   loss 57.21
1  1824  John Quincy Adams  Democratic-Republican        113142    win 42.79
2  1828     Andrew Jackson             Democratic        642806    win 56.20
3  1828  John Quincy Adams    National Republican        500897   loss 43.80
4  1832     Andrew Jackson             Democratic        702735    win 54.57
```

为了更好地理解 CSV 的属性，让我们先看一下原始数据文件的头几行，看看它在被加载到 `DataFrame` 之前是什么样子的。我们将使用 `repr()` 函数返回带有特殊字符的原始字符串：

```python
with open("data/elections.csv", "r") as table:
    i = 0
    for row in table:
        print(repr(row))
        i += 1
        if i > 3:
            break
```

```
'Year,Candidate,Party,Popular vote,Result,%\n'
'1824,Andrew Jackson,Democratic-Republican,151271,loss,57.21012204\n'
'1824,John Quincy Adams,Democratic-Republican,113142,win,42.78987796\n'
'1828,Andrew Jackson,Democratic,642806,win,56.20392707\n'
```

数据中的每一行或**记录**，都由换行符 `\n` 分隔。数据中的每一列或**字段**，都由逗号 `,` 分隔（因此，是逗号分隔的！）

#### TSV

另一种常见的文件类型是**TSV（制表符分隔值）**。在 TSV 中，记录仍然由换行符 `\n` 分隔，而字段由制表符 `\t` 分隔。

让我们看看原始 TSV 文件的头几行。同样，我们将使用 `repr()` 函数，以便 `print` 显示特殊字符。

```python
with open("data/elections.txt", "r") as table:
    i = 0
    for row in table:
        print(repr(row))
        i += 1
        if i > 3:
            break
```

```
'\ufeffYear\tCandidate\tParty\tPopular vote\tResult\t%\n'
'1824\tAndrew Jackson\tDemocratic-Republican\t151271\tloss\t57.21012204\n'
'1824\tJohn Quincy Adams\tDemocratic-Republican\t113142\twin\t42.78987796\n'
'1828\tAndrew Jackson\tDemocratic\t642806\twin\t56.20392707\n'
```

TSVs 可以使用 `pandas` 中的 `pd.read_csv` 加载。我们需要用 `sep='\t'` 参数来指定 **分隔符** [(文档)](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html)。

```python
pd.read_csv("data/elections.txt", sep='\t').head(3)
```

```
   Year          Candidate                  Party  Popular vote Result     %
0  1824     Andrew Jackson  Democratic-Republican        151271   loss 57.21
1  1824  John Quincy Adams  Democratic-Republican        113142    win 42.79
2  1828     Andrew Jackson             Democratic        642806    win 56.20
```

CSV 和 TSV 的一个问题在于记录中如果有逗号或制表符，就会出现问题。`pandas` 如何区分分隔符逗号与字段内的逗号，例如 `8,900`？为解决此问题，请查看 `quotechar` [参数](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html)。

#### JSON

**JSON (JavaScript Object Notation)** 文件的行为类似于 Python 字典。以下是一个原始 JSON。

```python
with open("data/elections.json", "r") as table:
    i = 0
    for row in table:
        print(row)
        i += 1
        if i > 8:
            break
```

```
[

 {

   "Year": 1824,

   "Candidate": "Andrew Jackson",

   "Party": "Democratic-Republican",

   "Popular vote": 151271,

   "Result": "loss",

   "%": 57.21012204

 },

```

可以使用 `pandas` 中的 `pd.read_json` 函数加载 JSON 文件。

```python
pd.read_json('data/elections.json').head(3)
```

```
   Year          Candidate                  Party  Popular vote Result     %
0  1824     Andrew Jackson  Democratic-Republican        151271   loss 57.21
1  1824  John Quincy Adams  Democratic-Republican        113142    win 42.79
2  1828     Andrew Jackson             Democratic        642806    win 56.20
```

##### EDA with JSON: United States Congress Data

congress.gov API（应用程序编程接口）提供了有关美国国会活动和成员的数据（即众议院和参议院）。

要获取包含加利福尼亚州国会当前成员信息的 JSON 文件，可以使用以下 **API 调用**：

- `https://api.congress.gov/v3/member/CA?api_key=[INSERT_KEY]&limit=250&format=json&currentMember=True`

- 您可以[此处](https://gpo.congress.gov/sign-up/)立即注册一个 congress.gov API 密钥。一旦拥有密钥，请将上面的 `[INSERT_KEY]` 替换为您的密钥，并将 API 调用作为 URL 输入到浏览器中。会发生什么？

- 一旦 API 调用返回的 JSON 文件在浏览器中可见，您可以点击 `File` --> `Save Page As` 将 JSON 文件保存到计算机中。

- 粗略而言，API 密钥用于跟踪给定用户与 API 的交互程度。API 调用可能存在限制（例如，congress.gov API 每小时限制 5,000 次调用），或者 API 调用可能产生费用（例如，使用 OpenAI API 进行 ChatGPT 的程序化使用）。

在遵循这些步骤之后，我们将此 JSON 文件保存为 `data/ca-congress-members.json`。

###### File Contents

让我们使用 Python 检查这个文件。我们可以使用与 CSV 相同的函数，以编程方式查看文件的前几行：

```python
congress_file = "data/ca-congress-members.json"

# Inspect the first five lines of the file
with open(congress_file, "r") as f:
    for i, row in enumerate(f):
        print(row)
        if i >= 4: break
```

```
{

    "members": [

        {

            "bioguideId": "T000491",

            "depiction": {

```

###### EDA: Digging into JSON with Python

JSON 数据非常符合内部 Python 对象模型。

- 在下面的单元格中，我们使用 `json` 包将整个 JSON 数据文件导入到 Python 字典中。

```python
import json

# Import the JSON file into Python as a dictionary
with open(congress_file, "rb") as f:
    congress_json = json.load(f)

type(congress_json)
```

```
dict
```

变量 `congress_json` 是一个字典，它对 JSON 文件中的数据进行编码。

下面，我们访问 `congress_json` 字典的 `members` 元素中的第一个元素。

- 这个第一个元素也是一个字典（而且里面还有更多字典！）

```python
# Grab the list corresponding to the `members` key in the JSON dictionary, 
# and then grab the first element of this list.
# In a moment, we'll see how we knew to use the key `members`, and that
# the resulting object is a list.
congress_json['members'][0]
```

```
{'bioguideId': 'T000491',
 'depiction': {'attribution': 'Image courtesy of the Member',
  'imageUrl': 'https://www.congress.gov/img/member/6774606d0b34857ecc9091a9_200.jpg'},
 'district': 45,
 'name': 'Tran, Derek',
 'partyName': 'Democratic',
 'state': 'California',
 'terms': {'item': [{'chamber': 'House of Representatives',
    'startYear': 2025}]},
 'updateDate': '2025-01-21T18:00:52Z',
 'url': 'https://api.congress.gov/v3/member/T000491?format=json'}
```

我们应该如何探查这样的嵌套字典 `congress_json` 呢？

我们可以从识别字典的顶级**键**开始：

```python
# Grab the top-level keys of the JSON dictionary
congress_json.keys()
```

```
dict_keys(['members', 'pagination', 'request'])
```

看起来我们有三个顶级键：`members`、`pagination` 和 `request`。

> 你经常会在 JSON 文件中看到顶级的 `meta` 键。这并不指 Meta（前身为 Facebook）。相反，它通常指元数据（data about the data）。元数据通常与数据一起维护。

让我们检查 `members` 元素的类型：

```python
type(congress_json['members'])
```

```
list
```

看起来像一个列表！第一个两个元素是什么？

```python
congress_json['members'][:2]
```

```
[{'bioguideId': 'T000491',
  'depiction': {'attribution': 'Image courtesy of the Member',
   'imageUrl': 'https://www.congress.gov/img/member/6774606d0b34857ecc9091a9_200.jpg'},
  'district': 45,
  'name': 'Tran, Derek',
  'partyName': 'Democratic',
  'state': 'California',
  'terms': {'item': [{'chamber': 'House of Representatives',
     'startYear': 2025}]},
  'updateDate': '2025-01-21T18:00:52Z',
  'url': 'https://api.congress.gov/v3/member/T000491?format=json'},
 {'bioguideId': 'M001241',
  'depiction': {'attribution': 'Image courtesy of the Member',
   'imageUrl': 'https://www.congress.gov/img/member/67744ed90b34857ecc909155_200.jpg'},
  'district': 47,
  'name': 'Min, Dave',
  'partyName': 'Democratic',
  'state': 'California',
  'terms': {'item': [{'chamber': 'House of Representatives',
     'startYear': 2025}]},
  'updateDate': '2025-01-21T18:00:52Z',
  'url': 'https://api.congress.gov/v3/member/M001241?format=json'}]
```

更多字典！你可以重复上面的过程来遍历嵌套的字典。

你会注意到，`congress_json['members']`的每个记录看起来都可能是一个DataFrame的列。

- 这些键看起来很像列名，而值则可能是每行中的条目。

但，`congress_json`的另外两个元素与`congress_json['members']`的结构不同。

- 所以，它们可能不属于包含来自加州的国会成员的DataFrame。

- 我们将在下一节中看到这种不一致的影响。

```python
print(congress_json['pagination'])
print(congress_json['request'])
```

```
{'count': 54}
{'contentType': 'application/json', 'format': 'json'}
```

###### JSON with pandas

`pandas` 内置了一个名为 `pd.read_json` 的函数，用于读取 JSON 文件。为了读取这个 JSON 文件，您可能想尝试使用下面单元格中的代码。然而，如果我们尝试运行这段代码，它会出错。

```python
# This line intentionally produces an error
pd.read_json(congress_file)
```

- 上面代码尝试导入位于 `congress_file`（`congress_json`）的整个 JSON 文件，包括 `congress_json['pagination']` 和 `congress_json['request']`。

- 我们只希望从 `congress_json['members']` 中创建一个 DataFrame。

相反，让我们尝试将 `congress_json` 的 `members` 元素转换为 DataFrame，使用 `pd.DataFrame`：

```python
# Convert dictionary to DataFrame
congress_df = pd.DataFrame(congress_json['members'])
congress_df.head()
```

```
  bioguideId                                          depiction  district  \
0    T000491  {'attribution': 'Image courtesy of the Member'...     45.00   
1    M001241  {'attribution': 'Image courtesy of the Member'...     47.00   
2    K000400  {'attribution': 'Image courtesy of the Member'...     37.00   
3    G000598  {'attribution': 'Image courtesy of the Member'...     42.00   
4    K000397  {'attribution': 'Image courtesy of the Member'...     40.00   

                    name   partyName       state  \
0            Tran, Derek  Democratic  California   
1              Min, Dave  Democratic  California   
2  Kamlager-Dove, Sydney  Democratic  California   
3         Garcia, Robert  Democratic  California   
4             Kim, Young  Republican  California   

                                               terms            updateDate  \
0  {'item': [{'chamber': 'House of Representative...  2025-01-21T18:00:52Z   
1  {'item': [{'chamber': 'House of Representative...  2025-01-21T18:00:52Z   
2  {'item': [{'chamber': 'House of Representative...  2025-01-21T18:00:52Z   
3  {'item': [{'chamber': 'House of Representative...  2025-01-21T18:00:52Z   
4  {'item': [{'chamber': 'House of Representative...  2025-01-21T18:00:52Z   

                                                 url  
0  https://api.congress.gov/v3/member/T000491?for...  
1  https://api.congress.gov/v3/member/M001241?for...  
2  https://api.congress.gov/v3/member/K000400?for...  
3  https://api.congress.gov/v3/member/G000598?for...  
4  https://api.congress.gov/v3/member/K000397?for...  
```

我们已经成功地开始将我们的JSON数据矩形化了！

### Other Data Formats

到目前为止，我们已经了解了以相当好的格式呈现的文本数据。尽管可能需要一些数据清洗，但它仍然拥有矩形数据集的所有组件。然而，并非所有数据都是以这种方式呈现的，我们还可以使用其他类型的数据。以下是一些示例：

* **Image Data**：用于医学诊断
* **Audio Data**：用于语音识别、情感分析
* **Video Data**：用于物体跟踪、人脸识别
* **Text**：用于大语言模型、文档审阅

即使最初看起来这可能不是表格形式，所有这些格式都可以用表格/矩阵形式表示！因此，通过学习如何处理表格数据，你将具备处理其他类型数据的能力。

### Variable Types

变量是列。一个变量是对特定概念的度量。变量具有两个常见的属性：数据类型/存储类型和变量类型/特征类型。变量的数据类型表明每个变量值在内存中是如何存储的（整数、浮点数、布尔值等），并影响使用哪些`pandas`函数。变量类型是对信息的概念化度量（因此表明变量可以取什么值）。变量类型是通过专业知识、探索数据本身或参考数据代码簿来确定的。变量类型影响如何可视化和解释数据。在本课程中，“变量类型”是概念性的。

在将数据加载到文件后，了解数据集中所编码的各种信息是一项很好的做法。特别是，我们希望识别数据中存在的变量类型。广义上，我们可以将变量分为两种主要的类型。

**定量变量**描述某些数值数量或金额。例如，体重、GPA、CO<sub>2</sub>浓度、某人的年龄或他们拥有的兄弟姐妹数量。

**定性变量**，也称为**分类变量**，描述不衡量任何数量或金额的数据。分类数据的子类别包括：

* **有序定性变量**：具有有序级别的类别。具体而言，有序变量是指级别之间的差异没有一致的可量化含义。例如，教育水平（高中、本科、研究生等）、收入等级（低、中、高）或Yelp评级。
* **无序定性变量**：没有特定顺序的类别。例如，某人的政治派别或Cal ID号码。

> **image — images/variable_types.png**
> :alt: Classification of variable types
> :width: 500

请注意，许多变量并不完全属于上述任何一个类别。定性变量可能具有数值级别，反之亦然，定量变量也可能以字符串形式存储。

## Granularity and Temporality

理解数据集的结构后，下一个任务是确定数据到底代表什么。我们将通过考虑数据的粒度和时间性来实现。

### Granularity

数据集的**粒度**指的是单行代表什么内容。你也可以将其理解为数据中包含的详细程度。为了确定数据的粒度，可以问：数据集中的每一行代表什么？细粒度数据包含高度详细的信息，每一行代表一个小的个体单元。例如，每条记录可能代表一个人。粗粒度数据编码方式使得单行代表一个大的个体单元——例如，每条记录可能代表一群人。

### Temporality

数据集的**时间性**描述了数据收集的周期性以及数据最近收集或更新的时间。

数据集的时间和日期字段可能代表以下几点：

1. “事件”发生的时间
2. 数据收集时间，或者数据输入系统的时间
3. 数据被复制到数据库的时间

为了完全理解数据的时态，可能还需将时区标准化，或者检查数据中的重复时间趋势（模式是否在24小时周期内重复？一个月内重复？按季节性重复？）。标准化的惯例是协调世界时（UTC），这是一个国际时间标准，在0度纬度测量，全年保持一致（无夏令时）。我们可以将伯克利的时区太平洋标准时（PST）表示为UTC-7（含夏令时）。

#### Temporality with `pandas`' `dt` accessors 

让我们简要看看我们如何使用 `pandas` 的 `dt` 访问器在数据集中处理日期/时间，使用您将在 Lab 3 中看到的数据集：伯克利警务署服务请求数据集。

`> **dropdown — Click to see the code**

> :open: false
calls = pd.read_csv("data/Berkeley_PD_-_Calls_for_Service.csv")
calls.head()

```
````

```python
calls = pd.read_csv("data/Berkeley_PD_-_Calls_for_Service.csv")
calls.head()
```

```
     CASENO                   OFFENSE                 EVENTDT EVENTTM  \
0  21014296  THEFT MISD. (UNDER $950)  04/01/2021 12:00:00 AM   10:58   
1  21014391  THEFT MISD. (UNDER $950)  04/01/2021 12:00:00 AM   10:38   
2  21090494  THEFT MISD. (UNDER $950)  04/19/2021 12:00:00 AM   12:15   
3  21090204  THEFT FELONY (OVER $950)  02/13/2021 12:00:00 AM   17:00   
4  21090179             BURGLARY AUTO  02/08/2021 12:00:00 AM    6:20   

             CVLEGEND  CVDOW                InDbDate  \
0             LARCENY      4  06/15/2021 12:00:00 AM   
1             LARCENY      4  06/15/2021 12:00:00 AM   
2             LARCENY      1  06/15/2021 12:00:00 AM   
3             LARCENY      6  06/15/2021 12:00:00 AM   
4  BURGLARY - VEHICLE      1  06/15/2021 12:00:00 AM   

                                      Block_Location                BLKADDR  \
0           Berkeley, CA\r\n(37.869058, -122.270455)                    NaN   
1           Berkeley, CA\r\n(37.869058, -122.270455)                    NaN   
2  2100 BLOCK HASTE ST\r\nBerkeley, CA\r\n(37.864...    2100 BLOCK HASTE ST   
3  2600 BLOCK WARRING ST\r\nBerkeley, CA\r\n(37.8...  2600 BLOCK WARRING ST   
4  2700 BLOCK GARBER ST\r\nBerkeley, CA\r\n(37.86...   2700 BLOCK GARBER ST   

       City State  
0  Berkeley    CA  
1  Berkeley    CA  
2  Berkeley    CA  
3  Berkeley    CA  
4  Berkeley    CA  
```

看起来有三列包含日期/时间：`EVENTDT`、`EVENTTM` 和 `InDbDate`。

最可能的是，`EVENTDT` 表示事件发生的日期，`EVENTTM` 表示事件发生的时间（24 小时制格式），而 `InDbDate` 是此呼叫记录到数据库的日期。

如果我们检查这些列的数据类型，我们会发现它们被存储为字符串。我们可以使用 pandas 的 `to_datetime` 函数将它们转换为 `datetime` 对象。

```python
calls["EVENTDT"] = pd.to_datetime(calls["EVENTDT"])
calls.head()
```

```
     CASENO                   OFFENSE    EVENTDT EVENTTM            CVLEGEND  \
0  21014296  THEFT MISD. (UNDER $950) 2021-04-01   10:58             LARCENY   
1  21014391  THEFT MISD. (UNDER $950) 2021-04-01   10:38             LARCENY   
2  21090494  THEFT MISD. (UNDER $950) 2021-04-19   12:15             LARCENY   
3  21090204  THEFT FELONY (OVER $950) 2021-02-13   17:00             LARCENY   
4  21090179             BURGLARY AUTO 2021-02-08    6:20  BURGLARY - VEHICLE   

   CVDOW                InDbDate  \
0      4  06/15/2021 12:00:00 AM   
1      4  06/15/2021 12:00:00 AM   
2      1  06/15/2021 12:00:00 AM   
3      6  06/15/2021 12:00:00 AM   
4      1  06/15/2021 12:00:00 AM   

                                      Block_Location                BLKADDR  \
0           Berkeley, CA\r\n(37.869058, -122.270455)                    NaN   
1           Berkeley, CA\r\n(37.869058, -122.270455)                    NaN   
2  2100 BLOCK HASTE ST\r\nBerkeley, CA\r\n(37.864...    2100 BLOCK HASTE ST   
3  2600 BLOCK WARRING ST\r\nBerkeley, CA\r\n(37.8...  2600 BLOCK WARRING ST   
4  2700 BLOCK GARBER ST\r\nBerkeley, CA\r\n(37.86...   2700 BLOCK GARBER ST   

       City State  
0  Berkeley    CA  
1  Berkeley    CA  
2  Berkeley    CA  
3  Berkeley    CA  
4  Berkeley    CA  
```

现在，我们可以使用此列上的 `dt` 访问器。

我们可以获取月份：

```python
calls["EVENTDT"].dt.month.head()
```

```
0    4
1    4
2    4
3    2
4    2
Name: EVENTDT, dtype: int32
```

日期是星期几：

```python
calls["EVENTDT"].dt.dayofweek.head()
```

```
0    3
1    3
2    0
3    5
4    0
Name: EVENTDT, dtype: int32
```

检查最小值以查看是否存在可疑的 70 年代日期：

```python
calls.sort_values("EVENTDT").head()
```

```
        CASENO                   OFFENSE    EVENTDT EVENTTM  \
2513  20057398       BURGLARY COMMERCIAL 2020-12-17   16:05   
624   20057207     ASSAULT/BATTERY MISD. 2020-12-17   16:50   
154   20092214           THEFT FROM AUTO 2020-12-17   18:30   
659   20057324  THEFT MISD. (UNDER $950) 2020-12-17   15:44   
993   20057573      BURGLARY RESIDENTIAL 2020-12-17   22:15   

                    CVLEGEND  CVDOW                InDbDate  \
2513   BURGLARY - COMMERCIAL      4  06/15/2021 12:00:00 AM   
624                  ASSAULT      4  06/15/2021 12:00:00 AM   
154   LARCENY - FROM VEHICLE      4  06/15/2021 12:00:00 AM   
659                  LARCENY      4  06/15/2021 12:00:00 AM   
993   BURGLARY - RESIDENTIAL      4  06/15/2021 12:00:00 AM   

                                         Block_Location  \
2513  600 BLOCK GILMAN ST\r\nBerkeley, CA\r\n(37.878...   
624   2100 BLOCK SHATTUCK AVE\r\nBerkeley, CA\r\n(37...   
154   800 BLOCK SHATTUCK AVE\r\nBerkeley, CA\r\n(37....   
659   1800 BLOCK 4TH ST\r\nBerkeley, CA\r\n(37.86988...   
993   1700 BLOCK STUART ST\r\nBerkeley, CA\r\n(37.85...   

                      BLKADDR      City State  
2513      600 BLOCK GILMAN ST  Berkeley    CA  
624   2100 BLOCK SHATTUCK AVE  Berkeley    CA  
154    800 BLOCK SHATTUCK AVE  Berkeley    CA  
659         1800 BLOCK 4TH ST  Berkeley    CA  
993      1700 BLOCK STUART ST  Berkeley    CA  
```

看起来不像！我们一切正常！

我们还可以使用 `dt` 访问器做许多事情，比如切换时区和将时间转换回 UNIX/POSIX 时间。请查看 `.dt` [访问器](https://pandas.pydata.org/docs/user_guide/basics.html#basics-dt-accessors)和[时间序列/日期功能](https://pandas.pydata.org/docs/user_guide/timeseries.html#)的文档。

## Faithfulness

在我们的数据清洗和探索性数据分析工作流中，我们已经取得了很多进展：我们已经确定了数据的结构，明白了它编码的信息，并获得了它是如何生成的洞察。在整个过程中，我们应该始终记住数据科学的最初目标——使用数据更好地理解和建模现实世界。为了实现这一目标，我们需要确保我们使用的数据忠实于现实；也就是说，我们的数据准确捕捉了“现实世界”。

研究或工业中使用的数据通常是“混乱的”——数据集中可能存在影响数据集忠实度的错误或不准确。数据可能不忠实的迹象包括：

* 不现实的或“错误”的值，例如负数计数、不存在的地点或未来的日期
* 违反明显依赖关系的例子，例如年龄与生日不匹配
* 数据由人工输入的明显迹象，这会导致拼写错误或字段错误偏移
* 数据伪造的迹象，例如假电子邮件地址或重复使用相同的名字
* 重复记录或包含相同信息的字段
* 截断数据，例如 Microsoft Excel 会将行数限制为 655536，列数限制为 255

我们经常以以下方式解决这些更常见的问题： 

* 拼写错误：应用修正或删除不属于字典的记录
* 时区不一致：转换为通用时区（例如 UTC） 
* 重复记录或字段：识别并消除重复项（使用主键）
* 未指定的或不一致的单位：推断单位并检查数据中的值是否在合理范围内

### Missing Values

另一个常见问题是在真实世界的数据集中遇到的缺失数据。解决此问题的一种策略是简单地删除数据集中的任何缺失值记录。然而，这确实会引入引入偏差的风险——缺失或损坏的记录可能系统性地与数据中的某个感兴趣特征相关。这就是为什么通常良好的做法是保留缺失数据，或者至少只删除你确信缺失数据不会引入某种偏差。另一个解决方案是保留数据作为 `NaN` 值。

解决缺失数据的第三个方法是执行**插补**：使用数据集中的其他可用数据推断缺失值。有各种插补技术可以实现；下面列出了其中一些最常见的方法。

* 平均插补：将缺失值替换为该字段的平均值
* 热卡插补：将缺失值替换为某个随机值
* 回归插补：开发一个模型来预测缺失值，并使用模型的预测值替换
* 多重插补：用多个随机值替换缺失值

无论使用何种处理缺失数据的策略，我们都应该仔细思考*为什么*特定记录或字段可能缺失——这有助于判断这些缺失值是否存在显著性或意义。

**Note: In Spring 2026, interpolation is out of scope for Data 100.**

## EDA Demo 1: Flu in the United States

现在，让我们通过数据清洗和探索性数据分析工作流来了解美国流感存在的状况！

我们将检查 2026 年下载的 [原始 CDC 数据库](https://gis.cdc.gov/grasp/fluview/fluportaldashboard.html) 中的数据。

### CSVs and Field Names

假设此数据集保存为位于 `data/flu/` 中的 CSV 文件。

然后，我们可以用多种方式探索CSV（这是一个文本文件，不包含二进制编码数据）：

1. 使用像VSCode、emacs、vim等文本编辑器
2. 在DataHub中直接打开CSV（只读）、Excel、Google Sheets等
3. `Python`文件对象
4. `pandas`，使用`pd.read_csv()`

要尝试选项1和2，你可以从左侧菜单中`data`文件夹下的[lecture demo notebook](https://data100.datahub.berkeley.edu/hub/user-redirect/git-pull?repo=https%3A%2F%2Fgithub.com%2FDS-100%2Fsp26-student&branch=main&urlpath=lab%2Ftree%2Fsp26-student%2Flec%2Flec05%2Flec05-part-1-eda-tuberculosis.ipynb)查看或下载流感数据。注意CSV文件是**以逗号分隔值存储的矩形数据（即表格数据）**的一种类型。

接下来，让我们尝试使用`Python`文件对象来尝试选项3。我们来看前四行：

`> **dropdown — Click to see the code**

> :open: false
with open("data/flu/ILINet.csv", "r") as f:
    i = 0
    for row in f:
        print(row)
        i += 1
        if i > 3:
            break

```
````

```python
with open("data/flu/ILINet.csv", "r") as f:
    i = 0
    for row in f:
        print(row)
        i += 1
        if i > 3:
            break
```

```
PERCENTAGE OF VISITS FOR INFLUENZA-LIKE-ILLNESS REPORTED BY SENTINEL PROVIDERS

REGION TYPE,REGION,YEAR,WEEK,% WEIGHTED ILI,%UNWEIGHTED ILI,AGE 0-4,AGE 25-49,AGE 25-64,AGE 5-24,AGE 50-64,AGE 65,ILITOTAL,NUM. OF PROVIDERS,TOTAL PATIENTS

HHS Regions,Region 1,2015,40,0.743302,0.684364,103,50,,133,23,13,322,134,47051

HHS Regions,Region 2,2015,40,1.03278,1.22475,547,294,,528,123,95,1587,199,129577

```

哇，为什么CSV文件中行间会有空行？

你可能还记得，所有文本文件中的换行都是用特殊的换行字符 `\n` 编码的。Python 的 `print()` 会打印每个字符串（包括换行符），并且会在其上再加一个换行符。

如果你想知道，我们可以使用 `repr()` 函数来返回包含所有特殊字符的原始字符串：

`> **dropdown — Click to see the code**

> :open: false
with open("data/flu/ILINet.csv", "r") as f:
    i = 0
    for row in f:
        print(repr(row)) # print raw strings
        i += 1
        if i > 3:
            break

```
````

```python
with open("data/flu/ILINet.csv", "r") as f:
    i = 0
    for row in f:
        print(repr(row)) # print raw strings
        i += 1
        if i > 3:
            break
```

```
'PERCENTAGE OF VISITS FOR INFLUENZA-LIKE-ILLNESS REPORTED BY SENTINEL PROVIDERS\n'
'REGION TYPE,REGION,YEAR,WEEK,% WEIGHTED ILI,%UNWEIGHTED ILI,AGE 0-4,AGE 25-49,AGE 25-64,AGE 5-24,AGE 50-64,AGE 65,ILITOTAL,NUM. OF PROVIDERS,TOTAL PATIENTS\n'
'HHS Regions,Region 1,2015,40,0.743302,0.684364,103,50,,133,23,13,322,134,47051\n'
'HHS Regions,Region 2,2015,40,1.03278,1.22475,547,294,,528,123,95,1587,199,129577\n'
```

最后，让我们尝试选项4，并使用经过验证的Data 100方法：`pandas`。

```python
ili = pd.read_csv("data/flu/ILINet.csv")
ili
```

```
                                                                                                                                                PERCENTAGE OF VISITS FOR INFLUENZA-LIKE-ILLNESS REPORTED BY SENTINEL PROVIDERS
REGION TYPE REGION    YEAR WEEK % WEIGHTED ILI %UNWEIGHTED ILI AGE 0-4 AGE 25-49 AGE 25-64 AGE 5-24 AGE 50-64 AGE 65 ILITOTAL NUM. OF PROVIDERS                                     TOTAL PATIENTS                            
HHS Regions Region 1  2015 40   0.743302       0.684364        103     50        NaN       133      23        13     322      134                                                            47051                            
            Region 2  2015 40   1.03278        1.22475         547     294       NaN       528      123       95     1587     199                                                           129577                            
            Region 3  2015 40   1.2178         1.24313         401     419       NaN       625      144       81     1670     280                                                           134338                            
            Region 4  2015 40   1.01464        1.15781         486     231       NaN       613      99        75     1504     299                                                           129900                            
...                                                                                                                                                                                            ...                            
            Region 6  2026 3    6.71907        6.40685         1189    1313      NaN       2393     451       375    5721     205                                                            89295                            
            Region 7  2026 3    5.70345        5.79518         518     722       NaN       1174     228       338    2980     164                                                            51422                            
            Region 8  2026 3    3.03915        3.08624         684     670       NaN       1000     246       289    2889     228                                                            93609                            
            Region 9  2026 3    4.85718        4.62364         2045    5863      NaN       4914     2552      3004   18378    402                                                           397479                            
            Region 10 2026 3    5.06699        4.91184         1462    1946      NaN       3526     700       793    8427     332                                                           171565                            

[5381 rows x 1 columns]
```

您可能会注意到这个表格的一些奇怪之处：为什么只有一列，以及列标签发生了什么？

恭喜您——您已经准备好整理数据了！由于数据存储的方式，我们需要稍微清理数据，以便更好地为列命名。

一个合理的第一步是识别带有正确标题的行。`pd.read_csv()`函数（[文档](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html)）有一个方便的`header`参数，我们可以将它设置为使用第1行中的元素作为适当的列：

```python
ili = pd.read_csv("data/flu/ILINet.csv", header=1) # row index
ili.head(5)
```

```
   REGION TYPE    REGION  YEAR  WEEK  % WEIGHTED ILI  %UNWEIGHTED ILI  \
0  HHS Regions  Region 1  2015    40            0.74             0.68   
1  HHS Regions  Region 2  2015    40            1.03             1.22   
2  HHS Regions  Region 3  2015    40            1.22             1.24   
3  HHS Regions  Region 4  2015    40            1.01             1.16   
4  HHS Regions  Region 5  2015    40            1.04             1.18   

   AGE 0-4  AGE 25-49  AGE 25-64  AGE 5-24  AGE 50-64  AGE 65  ILITOTAL  \
0      103         50        NaN       133         23      13       322   
1      547        294        NaN       528        123      95      1587   
2      401        419        NaN       625        144      81      1670   
3      486        231        NaN       613         99      75      1504   
4      384        238        NaN       444        159     103      1328   

   NUM. OF PROVIDERS  TOTAL PATIENTS  
0                134           47051  
1                199          129577  
2                280          134338  
3                299          129900  
4                284          112807  
```

### Granularity of the records

成功打开CSV文件后，我们可以检查我们流感数据集中每个记录的粒度。通过检查数据，我们看到每行代表**week**、**year**和**region**的唯一组合。

现在我们已经有DataFrame格式的数据，并且了解每一行代表什么，我们可以开始思考**可视化**：一张图片总是值千言。

### Visualization

#### Preprocessing and column manipulation

我们知道我们的数据记录一段时间内的观测结果，并按地区划分，所以折线图是一个合理的选择，因为它能够有效地展示随时间变化的趋势，并允许轻松地跨地区进行比较。

然而，`YEAR`和`WEEK`在两列中分开，所以我们需要将它们合并为一个单日期时间列作为x轴。这里，前面提到的`pd.to_datetime()`函数可以帮助我们。这里构造格式的细节不如最终结果重要。这是一个很好的使用案例，可以用Google搜索或询问LLM。

```python
ili['week_start'] = pd.to_datetime(
    (ili['YEAR'] * 100 + ili['WEEK']).astype(str) + '0', 
    format='%Y%W%w'
)
ili.sample(3)
```

```
      REGION TYPE     REGION  YEAR  WEEK  % WEIGHTED ILI  %UNWEIGHTED ILI  \
1856  HHS Regions   Region 7  2019    17            0.99             1.08   
4421  HHS Regions   Region 2  2024    13            3.51             4.61   
169   HHS Regions  Region 10  2016     4            1.41             1.50   

      AGE 0-4  AGE 25-49  AGE 25-64  AGE 5-24  AGE 50-64  AGE 65  ILITOTAL  \
1856      136         43        NaN       106         25      33       343   
4421     1573       2948        NaN      3310        731     517      9079   
169        55         37        NaN        92         23       4       211   

      NUM. OF PROVIDERS  TOTAL PATIENTS week_start  
1856                109           31807 2019-05-05  
4421                245          196943 2024-03-31  
169                  76           14029 2016-01-31  
```

我们可以使用 .dt 访问器访问日期时间组件，例如 .dt.year 和 .dt.month。

```python
ili['week_start'].dt.year.head()
```

```
0    2015
1    2015
2    2015
3    2015
4    2015
Name: week_start, dtype: int32
```

在这里，我们可以花一些时间看看新列的数据类型是什么。

```python
ili['week_start'].dtype
```

```
dtype('<M8[ns]')
```

`ns` 表示纳秒。

- `<M8` 指 Numpy 类型 `datetime64`

在 Pandas 底层表示时间的 datetime 是表示自 1970 年 1 月 1 日 UTC 起以 **纳秒** 为单位的整数。

#### Plotting

我们稍后会更深入地讨论数据可视化的细节，但现在这是对我们未来能做的事情的一个预览！

```python
# Visualize number of cases for babies and small children

f, ax = plt.subplots(1, 1, figsize=(12, 7))
sns.lineplot(ili, x='week_start', y='AGE 0-4', hue='REGION', ax=ax);
```

```python
# Visualize overall prevalence of flu
f, ax = plt.subplots(1, 1, figsize=(12, 7))
sns.lineplot(ili, x='week_start', y='% WEIGHTED ILI', hue='REGION', ax=ax);
```

请花点时间仔细检查它，并考虑数据中产生的任何有趣观察或问题。我们将在后面的讲座中更深入地探讨数据可视化。

### Load vaccination data

这个 DataFrame 包含了每个流感季的每月流感接种人数（从 7 月开始，到次年 6 月结束）。

请仔细查看输出，并确保你理解 2023-06-01 和 2023-07-01 之间发生了什么！

```python
vax = pd.read_csv('data/flu/monthly_child_flu_vaccination.csv')
vax['month_dt'] = pd.to_datetime(vax['month_dt'])
vax['rate'] = vax['Numerator'] / vax['Population']
vax.head(14)
```

```
   HHS Region   month_dt  Numerator  Population  rate
0    Region 1 2022-07-01   17110.00  1328581.00  0.01
1    Region 1 2022-08-01   42110.00  1328581.00  0.03
2    Region 1 2022-09-01  129698.00  1328581.00  0.10
3    Region 1 2022-10-01  297855.00  1328581.00  0.22
4    Region 1 2022-11-01  430376.00  1328581.00  0.32
5    Region 1 2022-12-01  508781.00  1328581.00  0.38
6    Region 1 2023-01-01  545783.00  1328581.00  0.41
7    Region 1 2023-02-01  563456.00  1328581.00  0.42
8    Region 1 2023-03-01  575885.00  1328581.00  0.43
9    Region 1 2023-04-01  581451.00  1328581.00  0.44
10   Region 1 2023-05-01  586289.00  1328581.00  0.44
11   Region 1 2023-06-01  590354.00  1328581.00  0.44
12   Region 1 2023-07-01   10473.00  1319459.00  0.01
13   Region 1 2023-08-01   32037.00  1319459.00  0.02
```

### Joining Data (Merging different `DataFrame`)

首先，让我们检查一下我们正在合并的两个 `DataFrame`。

```python
display(ili.tail(2))
display(vax.tail(2))
```

```
      REGION TYPE     REGION  YEAR  WEEK  % WEIGHTED ILI  %UNWEIGHTED ILI  \
5378  HHS Regions   Region 9  2026     3            4.86             4.62   
5379  HHS Regions  Region 10  2026     3            5.07             4.91   

      AGE 0-4  AGE 25-49  AGE 25-64  AGE 5-24  AGE 50-64  AGE 65  ILITOTAL  \
5378     2045       5863        NaN      4914       2552    3004     18378   
5379     1462       1946        NaN      3526        700     793      8427   

      NUM. OF PROVIDERS  TOTAL PATIENTS week_start  
5378                402          397479 2026-01-25  
5379                332          171565 2026-01-25  
    HHS Region   month_dt  Numerator  Population  rate
418   Region 9 2025-11-01 1416002.00  8216613.00  0.17
419   Region 9 2025-12-01 1686327.00  8216613.00  0.21
```

这是一个暂停并考虑如何将每周时间戳聚合以匹配疫苗数据的月度粒度的自然点。在这个例子中，我们选择将每个周与其中起始日期所属的月份相关联。这不是唯一的方法，我们也可以这样做，但它也不完美：可能有被分成两个月的周，其中的数字不会完全匹配。

```python
ili["month"] = ili["week_start"].dt.to_period("M").dt.to_timestamp()
```

是时候`merge`了！这里我们使用`DataFrame`方法 `df1.merge(right=df2, ...)` 在 `DataFrame df1` 上（[文档](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html)）。对比 `pd.merge(left=df1,right=df2, ...)` 函数（[文档](https://pandas.pydata.org/docs/reference/api/pandas.merge.html#pandas.merge)）。随时使用其中任何一个。

```python
ili_vax = ili.merge(
    vax, 
    left_on=['month', 'REGION'], 
    right_on=['month_dt', 'HHS Region']
)
ili_vax.head()
```

```
   REGION TYPE    REGION  YEAR  WEEK  % WEIGHTED ILI  %UNWEIGHTED ILI  \
0  HHS Regions  Region 1  2022    26            0.93             1.02   
1  HHS Regions  Region 2  2022    26            2.80             2.50   
2  HHS Regions  Region 3  2022    26            1.39             1.63   
3  HHS Regions  Region 4  2022    26            2.29             2.47   
4  HHS Regions  Region 5  2022    26            1.15             1.06   

   AGE 0-4  AGE 25-49  AGE 25-64  AGE 5-24  AGE 50-64  AGE 65  ILITOTAL  \
0      440        356        NaN       346        166     211      1519   
1     1756        630        NaN      1124        278     297      4085   
2     1347        883        NaN       929        397     360      3916   
3     4320       3555        NaN      3430       1469    1370     14144   
4     1001        678        NaN       817        331     349      3176   

   NUM. OF PROVIDERS  TOTAL PATIENTS week_start      month HHS Region  \
0                232          148833 2022-07-03 2022-07-01   Region 1   
1                161          163656 2022-07-03 2022-07-01   Region 2   
2                371          240707 2022-07-03 2022-07-01   Region 3   
3                928          572466 2022-07-03 2022-07-01   Region 4   
4                610          300270 2022-07-03 2022-07-01   Region 5   

    month_dt  Numerator  Population  rate  
0 2022-07-01   17110.00  1328581.00  0.01  
1 2022-07-01     699.00  1982009.00  0.00  
2 2022-07-01     284.00  4301556.00  0.00  
3 2022-07-01    2268.00 13203279.00  0.00  
4 2022-07-01     662.00 11492529.00  0.00  
```

我们经常合并数据集以获得数据中真正发生的事情的更全面图景——展示这一更全面图景的最佳方式之一是通过更大的可视化！

```python
f, ax = plt.subplots(1, 1, figsize=(10, 7))
sns.scatterplot(ili_vax, x='ILITOTAL', y='rate', alpha=0.3, hue='HHS Region', ax=ax);
```

Hmm，这张图似乎显示了比我们之前检查的折线图更多的信息，但似乎有些不对劲。图的一些限制是什么？我们将在后面更详细地探讨什么才是有效的可视化。

## Summary

这一讲我们讲了很多内容；让我们总结最重要的几点：

### Dealing with Missing Values

我们可以采取以下几种方式来处理缺失数据：

* 删除缺失记录
* 保留 `NaN` 缺失值
* 使用插补列进行插补

### EDA and Data Wrangling

处理探索性数据分析和数据整理有以下几种方式：

* 检查**数据和元数据**：数据的日期、大小、组织和结构是什么？
* 单独检查每个**字段/属性/维度**。
* 检查成对相关的维度（例如按专业分解成绩）。
* 在此过程中，我们可以：
    * **可视化**或汇总数据。
    * **验证**数据及其收集过程的假设。特别注意数据的收集时间。
    * 识别和**处理异常值**。
    * 应用数据变换和修正（我们将在即将到来的讲座中介绍）。
    * **记录你所做的每一件事！** 在Jupyter Notebook中进行开发有助于自己工作的*可复现性*！

## [BONUS] EDA Demo 2: Mauna Loa CO<sub>2</sub> Data – A Lesson in Data Faithfulness

我们不再在讲座中演示以下内容，但我们为有兴趣的学生在本课程笔记中提供了以下部分。

[毛纳罗亚天文台](https://gml.noaa.gov/ccgg/trends/data.html)自1958年以来一直在监测CO<sub>2</sub>浓度。

```python
co2_file = "data/co2_mm_mlo.txt"
```

Let's do some **EDA**!!

### Reading this file into `Pandas`?

我们来检查这个`.txt`文件吧。一些需要注意的问题：我们是否信任这个文件扩展名？它是什么结构？

以下是第 71 至第 78 行（含第 78 行）：

    line number |                            file contents

    71          |   #            decimal     average   interpolated    trend    #days
    72          |   #             date                             (season corr)
    73          |   1958   3    1958.208      315.71      315.71      314.62     -1
    74          |   1958   4    1958.292      317.45      317.45      315.29     -1
    75          |   1958   5    1958.375      317.50      317.50      314.71     -1
    76          |   1958   6    1958.458      -99.99      317.10      314.85     -1
    77          |   1958   7    1958.542      315.86      315.86      314.98     -1
    78          |   1958   8    1958.625      314.93      314.93      315.94     -1

注意：

- 数据值之间用空格（可能还有制表符）分隔。
- 数据在行内对齐。例如，每个数据行中，月份出现在第 7 至第 8 列。
- 文件的第 71 行和第 72 行包含分行显示的列标题。

我们可以使用 `read_csv` 将数据读入 `pandas` 的 `DataFrame`，并提供几个参数来指定分隔符为空格，无表头（我们将自己设置列名），以及跳过文件的前 72 行。

```python
co2 = pd.read_csv(
    co2_file, header = None, skiprows = 72,
    sep = r'\s+'       #delimiter for continuous whitespace (stay tuned for regex next lecture))
)
co2.head()
```

```
      0  1       2      3      4      5  6
0  1958  3 1958.21 315.71 315.71 314.62 -1
1  1958  4 1958.29 317.45 317.45 315.29 -1
2  1958  5 1958.38 317.50 317.50 314.71 -1
3  1958  6 1958.46 -99.99 317.10 314.85 -1
4  1958  7 1958.54 315.86 315.86 314.98 -1
```

恭喜你！你已经整理好了数据！

……但是我们的列没有被命名。
**我们需要做更多探索性数据分析。**

### Exploring Variable Feature Types

NOAA [网页](https://gml.noaa.gov/ccgg/trends/)可能有一些有用的信息片段（在本例中它没有）。

使用这些信息，我们将重新运行 `pd.read_csv`，但这次使用一些**自定义列名。**

```python
co2 = pd.read_csv(
    co2_file, header = None, skiprows = 72,
    sep = r'\s+', #regex for continuous whitespace (next lecture)
    names = ['Yr', 'Mo', 'DecDate', 'Avg', 'Int', 'Trend', 'Days']
)
co2.head()
```

```
     Yr  Mo  DecDate    Avg    Int  Trend  Days
0  1958   3  1958.21 315.71 315.71 314.62    -1
1  1958   4  1958.29 317.45 317.45 315.29    -1
2  1958   5  1958.38 317.50 317.50 314.71    -1
3  1958   6  1958.46 -99.99 317.10 314.85    -1
4  1958   7  1958.54 315.86 315.86 314.98    -1
```

### Visualizing CO<sub>2</sub>

科学研究通常具有非常干净的数据，对吧？……让我们直接开始，绘制 CO<sub>2</sub> 月平均值时间序列图。

```python
sns.lineplot(x='DecDate', y='Avg', data=co2);
```

上面的代码使用了 `seaborn` 绘图库（缩写为 `sns`）。我们将在可视化讲座中介绍它，但现在你不需要担心它是如何工作的！

哎呀！绘图数据揭示了一个问题。明显的垂直线表明我们有一些 **缺失值**。这里发生了什么？

```python
co2.head()
```

```
     Yr  Mo  DecDate    Avg    Int  Trend  Days
0  1958   3  1958.21 315.71 315.71 314.62    -1
1  1958   4  1958.29 317.45 317.45 315.29    -1
2  1958   5  1958.38 317.50 317.50 314.71    -1
3  1958   6  1958.46 -99.99 317.10 314.85    -1
4  1958   7  1958.54 315.86 315.86 314.98    -1
```

```python
co2.tail()
```

```
       Yr  Mo  DecDate    Avg    Int  Trend  Days
733  2019   4  2019.29 413.32 413.32 410.49    26
734  2019   5  2019.38 414.66 414.66 411.20    28
735  2019   6  2019.46 413.92 413.92 411.58    27
736  2019   7  2019.54 411.77 411.77 411.43    23
737  2019   8  2019.62 409.95 409.95 411.84    29
```

一些数据具有异常值，例如 -1 和 -99.99。

让我们再次检查文件顶部的描述。

* -1 表示该设备当月运行天数 `Days` 的缺失值。
* -99.99 表示缺失的每月平均值 `Avg`

我们如何解决这个问题？首先，让我们探索数据的其他方面。了解我们的数据将帮助我们决定如何处理缺失值。

### Sanity Checks: Reasoning about the data

首先，我们考虑数据的形状。我们应该有多少行？

* 如果按时间顺序，我们应该每个月有一个记录。
* 数据来自 1958 年 3 月到 2019 年 8 月。
* 我们应该有 $ 12 \times (2019-1957) - 2 - 4 = 738 $ 条记录。

```python
co2.shape
```

```
(738, 7)
```

Nice!! 行数（即记录数）与我们的预期一致。

现在让我们检查每个特征的质量。

### Understanding Missing Value 1: `Days`

`Days` 是一个时间字段，所以让我们分析其他时间字段，看看是否有解释操作天数的缺失值的原因。

Let's start with **months**, `Mo`.

我们是否缺少任何记录？月份的数量应该有62或61个实例（1957年3月-2019年8月）。

```python
co2["Mo"].value_counts().sort_index()
```

```
Mo
1     61
2     61
3     62
4     62
5     62
6     62
7     62
8     62
9     61
10    61
11    61
12    61
Name: count, dtype: int64
```

正如预期的一样，1月、2月、9月、10月、11月和12月各有61次出现，而其余月份则有62次。

接下来让我们探索**天数** `Days` 本身，它是测量设备工作天数的数量。

`> **dropdown — Click to see the code**

> :open: false
sns.displot(co2['Days']);
plt.title("Distribution of days feature"); # suppresses unneeded plotting output

```
````

```python
sns.displot(co2['Days']);
plt.title("Distribution of days feature"); # suppresses unneeded plotting output
```

就数据质量而言，有几个月的平均值是基于在少于一半天数内收集的测量值计算的。此外，还有近200个缺失值——**那大约占数据的27%**！

最后，让我们检查最后一个特征，**年** `Yr`。

让我们检查缺失值是否与录音的年份存在任何联系。

`> **dropdown — Click to see the code**

> :open: false
sns.scatterplot(x="Yr", y="Days", data=co2);
plt.title("Day field by Year"); # the ; suppresses output

```
````

```python
sns.scatterplot(x="Yr", y="Days", data=co2);
plt.title("Day field by Year"); # the ; suppresses output
```

**Observations**:

* 所有缺失数据都出现在操作的早期年份。
* 看起来在80年代中期到后期可能存在设备问题。

**潜在下一步：**

* 通过历史阅读的相关文档确认这些解释。
* 可能删除最早的录音。然而，我们希望在考察时间趋势并评估是否存在任何潜在问题后，再采取此类行动。

### Understanding Missing Value 2: `Avg`

接下来，让我们回到 `Avg` 中的 -99.99 值，来分析整体的 CO<sub>2</sub> 测量质量。我们将绘制平均 CO<sub>2</sub> 测量的直方图。

`> **dropdown — Click to see the code**

> :open: false

# Histograms of average CO2 measurements

sns.displot(co2['Avg']);

```
````

```python
# Histograms of average CO2 measurements
sns.displot(co2['Avg']);
```

非缺失值位于300-400范围（一个规律的CO<sub>2</sub>水平范围）。

我们还看到，只有少数`Avg`值缺失（**不足1%的值**）。让我们检查所有这些缺失值：

```python
co2[co2["Avg"] < 0]
```

```
       Yr  Mo  DecDate    Avg    Int  Trend  Days
3    1958   6  1958.46 -99.99 317.10 314.85    -1
7    1958  10  1958.79 -99.99 312.66 315.61    -1
71   1964   2  1964.12 -99.99 320.07 319.61    -1
72   1964   3  1964.21 -99.99 320.73 319.55    -1
73   1964   4  1964.29 -99.99 321.77 319.48    -1
213  1975  12  1975.96 -99.99 330.59 331.60     0
313  1984   4  1984.29 -99.99 346.84 344.27     2
```

除了大多数记录也缺失`Days`数据之外，这些值似乎没有明显的规律。

### Drop, `NaN`, or Impute Missing `Avg` Data?

我们应该如何处理无效的 `Avg` 数据？

1. 丢弃记录
2. 设置为 NaN
3. 使用某种策略进行插补

请记住，我们要修复以下图表：

`> **dropdown — Click to see the code**

> :open: false
sns.lineplot(x='DecDate', y='Avg', data=co2)
plt.title("CO2 Average By Month");

```
````

```python
sns.lineplot(x='DecDate', y='Avg', data=co2)
plt.title("CO2 Average By Month");
```

由于我们正在绘制 `Avg` 与 `DecDate` 的关系，因此只需关注 `Avg` 的缺失值处理即可。

我们来考虑几个选项：

1. 删除这些记录
2. 将 -99.99 替换为 NaN
3. 用平均 CO<sub>2</sub> 的可能值来替代它？

你认为每个可能行动的优缺点是什么？

让我们逐一考察这三个选项。

```python
# 1. Drop missing values
co2_drop = co2[co2['Avg'] > 0]
co2_drop.head()
```

```
     Yr  Mo  DecDate    Avg    Int  Trend  Days
0  1958   3  1958.21 315.71 315.71 314.62    -1
1  1958   4  1958.29 317.45 317.45 315.29    -1
2  1958   5  1958.38 317.50 317.50 314.71    -1
4  1958   7  1958.54 315.86 315.86 314.98    -1
5  1958   8  1958.62 314.93 314.93 315.94    -1
```

```python
# 2. Replace NaN with -99.99
co2_NA = co2.replace(-99.99, np.nan)
co2_NA.head()
```

```
     Yr  Mo  DecDate    Avg    Int  Trend  Days
0  1958   3  1958.21 315.71 315.71 314.62    -1
1  1958   4  1958.29 317.45 317.45 315.29    -1
2  1958   5  1958.38 317.50 317.50 314.71    -1
3  1958   6  1958.46    NaN 317.10 314.85    -1
4  1958   7  1958.54 315.86 315.86 314.98    -1
```

我们还将使用数据的第三个版本。

首先，我们注意到数据集已经为 -99.99 提供了一个**替代值**。

根据文件描述：

> `interpolated` 列包含前一列（`average`）的平均值和数据缺失时的**插值**。插值值
分两个步骤计算……

`Int` 特征的值与 `Avg` 中的值完全匹配，但当 `Avg` 为 -99.99 时，使用**合理的**估计值。

因此，我们数据的第三个版本将使用 `Int` 特征而不是 `Avg`。

```python
# 3. Use interpolated column which estimates missing Avg values
co2_impute = co2.copy()
co2_impute['Avg'] = co2['Int']
co2_impute.head()
```

```
     Yr  Mo  DecDate    Avg    Int  Trend  Days
0  1958   3  1958.21 315.71 315.71 314.62    -1
1  1958   4  1958.29 317.45 317.45 315.29    -1
2  1958   5  1958.38 317.50 317.50 314.71    -1
3  1958   6  1958.46 317.10 317.10 314.85    -1
4  1958   7  1958.54 315.86 315.86 314.98    -1
```

一个**合理的**估计是什么？

要回答这个问题，让我们聚焦在很短的时间段上，比如1958年的测量值（我们知道那里有两个缺失值）。

`> **dropdown — Click to see the code**

> :open: false

# results of plotting data in 1958

def line_and_points(data, ax, title):
    # axssumes single year, hence Mo
    ax.plot('Mo', 'Avg', data=data)
    ax.scatter('Mo', 'Avg', data=data)
    ax.set_xlim(2, 13)
    ax.set_title(title)
    ax.set_xticks(np.arange(3, 13))

def data_year(data, year):
    return data[data["Yr"] == 1958]

# uses matplotlib subplots

# you may see more next week; focus on output for now

fig, axes = plt.subplots(ncols = 3, figsize=(12, 4), sharey=True)

year = 1958
line_and_points(data_year(co2_drop, year), axes[0], title="1. Drop Missing")
line_and_points(data_year(co2_NA, year), axes[1], title="2. Missing Set to NaN")
line_and_points(data_year(co2_impute, year), axes[2], title="3. Missing Interpolated")

fig.suptitle(f"Monthly Averages for {year}")
plt.tight_layout()

```
````

```python
# results of plotting data in 1958

def line_and_points(data, ax, title):
    # axssumes single year, hence Mo
    ax.plot('Mo', 'Avg', data=data)
    ax.scatter('Mo', 'Avg', data=data)
    ax.set_xlim(2, 13)
    ax.set_title(title)
    ax.set_xticks(np.arange(3, 13))

def data_year(data, year):
    return data[data["Yr"] == 1958]
    
# uses matplotlib subplots
# you may see more next week; focus on output for now
fig, axes = plt.subplots(ncols = 3, figsize=(12, 4), sharey=True)

year = 1958
line_and_points(data_year(co2_drop, year), axes[0], title="1. Drop Missing")
line_and_points(data_year(co2_NA, year), axes[1], title="2. Missing Set to NaN")
line_and_points(data_year(co2_impute, year), axes[2], title="3. Missing Interpolated")

fig.suptitle(f"Monthly Averages for {year}")
plt.tight_layout()
```

从大局来看，由于只有7个`Avg`值缺失（约占738个月的**<1%**），任何这些方法都可以工作。

然而，有一些**选项C，插补**的吸引力：

* 显示CO<sub>2</sub>的季节性趋势
* 我们将数据中的所有月份绘制为折线图

让我们使用选项3重新绘制我们原始的图表：

`> **dropdown — Click to see the code**

> :open: false
sns.lineplot(x='DecDate', y='Avg', data=co2_impute)
plt.title("CO2 Average By Month, Imputed");

```
````

```python
sns.lineplot(x='DecDate', y='Avg', data=co2_impute)
plt.title("CO2 Average By Month, Imputed");
```

看起来非常接近我们 NOAA [网站](https://gml.noaa.gov/ccgg/trends/)上看到的内容！

### Presenting the Data: A Discussion on Data Granularity

从描述中：

* 月度测量值是平均日度测量值的平均值。
* NOAA GML 网站还有每日/每小时测量的数据集。

您呈现的数据取决于您的研究问题。

**CO<sub>2</sub> 水平如何随季节变化？**

* 您可能需要保留平均月度数据。

**过去 50+ 年 CO<sub>2</sub> 水平是否在上升，这与全球变暖预测一致吗？**

* 您可能更喜欢**更粗的粒度**的平均年数据！

`> **dropdown — Click to see the code**

> :open: false
co2_year = co2_impute.groupby('Yr').mean()
sns.lineplot(x='Yr', y='Avg', data=co2_year)
plt.title("CO2 Average By Year");

```
````

```python
co2_year = co2_impute.groupby('Yr').mean()
sns.lineplot(x='Yr', y='Avg', data=co2_year)
plt.title("CO2 Average By Year");
```

的确，自1958年毛纳罗亚开始记录以来，我们看到了二氧化碳浓度<sub></sub>上升了近100 ppm。
