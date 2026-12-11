> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — Learning Outcomes**
> - 理解 Python 字符串操作，`polars` `.str` 方法
> - 解析并创建正则表达式，并参考表格
> - 使用词汇（闭包、元字符、组等）描述正则表达式元字符

## Why Work with Text?

在本笔记中，我们将讨论操作文本所需的工具：Python 字符串操作和正则表达式。

处理文本有两大主要原因。

1. 规范化：将具有多种格式的数据转换为标准形式。
    - 通过操作文本，我们可以合并带有不匹配字符串标签的表格。

2. 将信息提取到新特征中。
    - 例如，我们可以从文本中提取日期和时间特征。

## Python String Methods

首先，我们将介绍一些用于字符串操作的方法。以下表格包含了 Python 和 `polars` 支持的多种字符串操作。Python 函数作用于单个字符串，而 `polars` 中的等效函数是**矢量化**的——它们作用于字符串数据 `Series`。

| 操作 | Python | `Polars`（`Series`） |
|:---|:---|:---|
| Transformation | `s.lower()` <br> `s.upper()` | `ser.str.to_lowercase()` <br> `ser.str.to_uppercase()` |
| Replacement + Deletion | `s.replace(_)` | `ser.str.replace_all(_)` |
| Split | `s.split(_)` | `ser.str.split(_)` |
| Substring | `s[1:4]` | `ser.str.slice(1, 4)` |
| Membership | `'_' in s` | `ser.str.contains(_)` |
| Length | `len(s)` | `ser.str.len_chars()` |
| Strip | `s.strip()` | `ser.str.strip_chars()` |

我们在下面关于规范化一节中将讨论 Python 字符串函数与 Polars `.str` 方法之间的差异。

### Canonicalization

假设我们要合并给定的表格。

`> **dropdown — Click to see the code**

> :open: falsepython
import polars as pl

with open('data/county_and_state.csv') as f:
    county_and_state = pl.read_csv(f)

with open('data/county_and_population.csv') as f:
    county_and_pop = pl.read_csv(f)

```
````

```python
import polars as pl

county_and_state = pl.read_csv("data/county_and_state.csv")
county_and_pop = pl.read_csv("data/county_and_population.csv")
```

```python
display(county_and_state), display(county_and_pop);
```

```
shape: (4, 2)
┌────────────────────────────┬───────┐
│ County                     ┆ State │
│ ---                        ┆ ---   │
│ str                        ┆ str   │
╞════════════════════════════╪═══════╡
│ De Witt County             ┆ IL    │
│ Lac qui Parle County       ┆ MN    │
│ Lewis and Clark County     ┆ MT    │
│ St John the Baptist Parish ┆ LS    │
└────────────────────────────┴───────┘
shape: (4, 2)
┌──────────────────────┬────────────┐
│ County               ┆ Population │
│ ---                  ┆ ---        │
│ str                  ┆ i64        │
╞══════════════════════╪════════════╡
│ DeWitt               ┆ 16798      │
│ Lac Qui Parle        ┆ 8067       │
│ Lewis & Clark        ┆ 55716      │
│ St. John the Baptist ┆ 43044      │
└──────────────────────┴────────────┘
```

我们可以将这些列转换为一种标准、规范的形式以合并两个表吗？

#### Canonicalization with Python String Manipulation

以下函数使用Python字符串操作将单个县名转换为规范形式。它通过消除空格、标点符号和不必要文本来实现。

```python
def canonicalize_county(county_name):
    return (
        county_name
            .lower()
            .replace(' ', '')
            .replace('&', 'and')
            .replace('.', '')
            .replace('county', '')
            .replace('parish', '')
    )

canonicalize_county("St. John the Baptist")
```

```
'stjohnthebaptist'
```

#### Canonicalization with Polars Series Methods

或者，我们可以使用 Polars `.str` 方法来创建这个标准化列。这些操作是向量化，所以它们可以应用于整个 `Series` 而无需手动遍历单个字符串。为此，我们在调用诸如 `.to_lowercase()` 和 `.replace()` 这样的字符串方法之前访问 `Series` 的 `.str` 命名空间。Polars 字符串方法名称与 Python 内置字符串方法类似，但并不总是完全相同。

以这种方式链接多个 `Series` 方法消除了使用 `map` 函数的需要（因为此代码是向量化）。

```python
def canonicalize_county_series(county_series):
    return (
        county_series
        .str.to_lowercase()
        .str.replace_all(" ", "")
        .str.replace_all("&", "and")
        .str.replace_all(r"\.", "")
        .str.replace_all("county", "")
        .str.replace_all("parish", "")
    )

county_and_pop = county_and_pop.with_columns(
    canonicalize_county_series(county_and_pop["County"]).alias("clean_county_polars")
)

county_and_state = county_and_state.with_columns(
    canonicalize_county_series(county_and_state["County"]).alias("clean_county_polars")
)

display(county_and_pop), display(county_and_state);
```

```
shape: (4, 3)
┌──────────────────────┬────────────┬─────────────────────┐
│ County               ┆ Population ┆ clean_county_polars │
│ ---                  ┆ ---        ┆ ---                 │
│ str                  ┆ i64        ┆ str                 │
╞══════════════════════╪════════════╪═════════════════════╡
│ DeWitt               ┆ 16798      ┆ dewitt              │
│ Lac Qui Parle        ┆ 8067       ┆ lacquiparle         │
│ Lewis & Clark        ┆ 55716      ┆ lewisandclark       │
│ St. John the Baptist ┆ 43044      ┆ stjohnthebaptist    │
└──────────────────────┴────────────┴─────────────────────┘
shape: (4, 3)
┌────────────────────────────┬───────┬─────────────────────┐
│ County                     ┆ State ┆ clean_county_polars │
│ ---                        ┆ ---   ┆ ---                 │
│ str                        ┆ str   ┆ str                 │
╞════════════════════════════╪═══════╪═════════════════════╡
│ De Witt County             ┆ IL    ┆ dewitt              │
│ Lac qui Parle County       ┆ MN    ┆ lacquiparle         │
│ Lewis and Clark County     ┆ MT    ┆ lewisandclark       │
│ St John the Baptist Parish ┆ LS    ┆ stjohnthebaptist    │
└────────────────────────────┴───────┴─────────────────────┘
```

### Extraction

提取探讨了从文本数据中获取有用信息的方法。这在接下来的几周将要学习的模型构建中尤为重要。

假设我们想从一个 `.txt` 文件中读取一些数据。

```python
with open('data/log.txt', 'r') as f:
    log_lines = f.readlines()

log_lines
```

```
['169.237.46.168 - - [26/Jan/2014:10:47:58 -0800] "GET /stat141/Winter04/ HTTP/1.1" 200 2585 "http://anson.ucdavis.edu/courses/"\n',
 '193.205.203.3 - - [2/Feb/2005:17:23:6 -0800] "GET /stat141/Notes/dim.html HTTP/1.0" 404 302 "http://eeyore.ucdavis.edu/stat141/Notes/session.html"\n',
 '169.237.46.240 - "" [3/Feb/2006:10:18:37 -0800] "GET /stat141/homework/Solutions/hw1Sol.pdf HTTP/1.1"\n']
```

假设我们想要提取天、月、年、小时、分钟、秒和时区。不幸的是，这些项不是从字符串的开头固定位置开始的，所以通过一些固定的偏移量进行切片是行不通的。

相反，我们可以通过一些巧妙的想法来实现。注意到相关信息包含在一组括号内，进一步由`/`和`:`分隔。我们可以聚焦于文本的这一区域，并根据这些字符分割数据。Python内置的`.split`函数使其变得很容易。

```python
first = log_lines[0] # Only considering the first row of data

pertinent = first.split("[")[1].split(']')[0]
day, month, rest = pertinent.split('/')
year, hour, minute, rest = rest.split(':')
seconds, time_zone = rest.split(' ')
day, month, year, hour, minute, seconds, time_zone
```

```
('26', 'Jan', '2014', '10', '47', '58', '-0800')
```

这段代码有两个问题:

1. Python内置函数限制我们一次只提取一条记录的数据，
2. 代码相当冗长。
    - 这是一个较大的问题，但解决起来更棘手。

在下一节中，我们将介绍正则表达式——一个解决问题 2 的工具。

## RegEx Basics

一个**正则表达式（"RegEx"）**是一个字符序列，用于指定搜索模式。它们被编写用于从文本中提取特定信息。正则表达式本质上是嵌入在 Python 中的较小编程语言的一部分，通过 `re` 模块提供。因此，它们具有独立的语法和各种功能的方法。

正则表达式在数据科学以外的许多应用中很有用。例如，社会安全号码（SSN）通常使用正则表达式进行验证。

```python
r"[0-9]{3}-[0-9]{2}-[0-9]{4}" # Regular Expression Syntax

# 3 of any digit, then a dash,
# then 2 of any digit, then a dash,
# then 4 of any digit
```

```
'[0-9]{3}-[0-9]{2}-[0-9]{4}'
```

<!-- The goal of today is NOT to memorize regex. At a high level, we want you to:

1. 了解正则表达式的能力
2. 解析和创建正则表达式，参考表格 -->

有许多资源可供学习和实验正则表达式。以下提供了一些：

- [官方正则表达式指南](https://docs.python.org/3/howto/regex.html)
- [Regex101.com](https://regex101.com/)
    - 务必在左侧类别中检查 Python。

### Basic RegEx Syntax

正则表达式有四个基本操作。

| 操作 | 优先级 | 语法示例 | 匹配 | 不匹配 |
| :--- | :--- | :--- | :--- | :--- |
| `Or`: `\|` | 4 | `AA\|BAAB` | `AA`<br />`BAAB` | 其他所有字符串 |
| `Concatenation` | 3 | `AABAAB` | `AABAAB` | 其他所有字符串 |
| `Closure`: `*`<br />(零个或多个) | 2 | `AB*A` | `AA`<br />`ABBBBBBA` | `AB`<br />`ABABA` |
| `Group`: `()` <br />(括号) | 1 | `A(A\|B)AAB`<br /><br />`(AB)*A` | `AAAAB`<br />`ABAAB`<br />`A`<br />`ABABABABA` | 其他所有字符串<br /><br />`AA`<br />`ABBA` |

注意这些元字符操作的优先级顺序。这些**元字符**不是字面字符，而是操纵相邻字符。`()`优先级最高，接着是`*`，最后是`|`。这使我们能够区分`AB*`和`(AB)*`这样的不同正则表达式。前者读取为“`A`后跟零个或多个`B`”，而后者指定“零个或多个`AB`的副本”。

#### Examples

**问题1**：给出匹配`moon`、`moooon`等的正则表达式。您的表达式应匹配任何偶数个`o`（不包括零，即不要匹配`mn`）。

> **note — Answer 1**
> :class: dropdown
> `moo(oo)*n`
>
> - 在捕获组之前硬编码 `oo`，确保 `mn` 不会被匹配。
> - 捕获组 `(oo)*` 确保 `o` 的数量是偶数。

**Question 2**: 只使用基本操作，制定一个正则表达式匹配 `muun`、`muuuun`、`moon`、`moooon` 等。你的表达式应匹配任意偶数个 `u` 或 `o`（除了零，即不要匹配 `mn`）。

> **note — Answer 2**
> :class: dropdown
>
> `m(uu(uu)*|oo(oo)*)n`
>
> - 开头的 `m` 和结尾的 `n` 可确保仅匹配以 `m` 开头并以 `n` 结尾的字符串。
> - 注意外捕获组如何包围 `|`。
>     - 考虑正则表达式 `m(uu(uu)*)|(oo(oo)*)n`。这会错误匹配 `muu` 和 `oooon`。
>         - 每个 OR 子句都是 `|` 左侧和右侧的一切。此错误解法仅匹配字符串的一部分，并忽略了开头的 `m` 或结尾的 `n`。
>         - 必须有一组括号包围 `|`。这样，每个 OR 子句都是括号内的 `|` 左侧和右侧的一切。这样可确保同时匹配开头的 `m` *和* 结尾的 `n`。

## RegEx Expanded

下面提供了更复杂的正则表达式函数。

| 操作 | 语法示例 | 匹配 | 不匹配 |
| :--- | :--- | :--- | :--- |
| `Any Character`: `.` <br /> (except newline) | `.U.U.U.` | `CUMULUS` <br /> `JUGULUM` | `SUCCUBUS` <br /> `TUMULTUOUS` |
| `Character Class`: `[]` <br /> (match one character in `[]`) | `[A-Za-z][a-z]*` | `word` <br /> `Capitalized` | `camelCase` <br /> `4illegal` |
| `Repeated "a" Times`: `{a}` | `j[aeiou]{3}hn` | `jaoehn` <br /> `jooohn` | `jhn` <br /> `jaeiouhn` |
| `Repeated "from a to b" Times`: `{a,b}` | `j[ou]{1,2}hn` | `john` <br /> `juohn` | `jhn` <br /> `jooohn` |
| `At Least One`: `+` | `jo+hn` | `john` <br /> `joooooohn` | `jhn` <br /> `jjohn` |
| `Zero or One`: `?` | `joh?n` | `jon` <br /> `john` | Any other string |

字符类可匹配其类别中的单个字符。这些字符可以是硬编码的——例如 `[aeiou]`——或指定简写表示字符范围。例如：

1. `[A-Z]`：任何大写字母
2. `[a-z]`：任何小写字母
3. `[0-9]`：任何单个数字
4. `[A-Za-z]`：任何大写或小写字母
5. `[A-Za-z0-9]`：任何大写或小写字母或单个数字

#### Examples

让我们分析几个复杂的正则表达式示例。

| 正则表达式模式 | 匹配 | 不匹配 |
| :--- | :--- | :--- |
| **1.** `.*SPB.*` | `RASPBERRY` <br /> `SPBOO` | `SUBSPACE` <br /> `SUBSPECIES` |
| **2.** `[0-9]{3}-[0-9]{2}-[0-9]{4}` | `231-41-5121` <br /> `573-57-1821` | `231415121` <br /> `57-3571821` |
| **3.** `[a-z]+@([a-z]+\.)+(edu\|com)` | `horse@pizza.com` <br /> `horse@pizza.food.com` | `frank_99@yahoo.com` <br /> `hug@cs` |

**解释**

1. `.*SPB.*` 仅匹配包含子字符串 `SPB` 的字符串。
    - `.*` 元字符匹配任意数量的非负字符。不计入换行。
2. 此正则表达式匹配任意3个数字，随后是破折号，再匹配任意2个数字，随后是破折号，再匹配任意4个数字。
    - 你会认出这是熟悉的社会安全号码正则表达式。
3. 匹配所有字符为字母的包含 `com` 或 `edu` 域名的任何电子邮件。
    - 域名之前必须至少有一个 `.`。在任何元字符（如 `.`）之前包含反斜杠 `\`，会告诉 RegEx 精确匹配该字符。

## Convenient RegEx

这里有几个更方便的正则表达式。 

| 操作 | 语法示例 | 匹配 | 不匹配 |
| :--- | :--- | :--- | :--- |
| `built in character class` | `\w+`<br />`\d+`<br />`\s+` | `Fawef_03`<br />`231123`<br />` ` (whitespace) | `this person`<br />`423 people`<br />`non-whitespace` |
| `character class negation`: `[^]` <br /> (everything except given characters) | `[^a-z]+.` | `PEPPERS3982`<br />`17211!↑å` | `porch`<br />`CLAmS` |
| `escape character`: `\` <br /> (match the literal next character) | `cow\.com` | `cow.com` | `cowscom` |
| `beginning of string`: `^` | `^ark` | `ark two`<br />`ark o ark` | `dark` |
| `end of string`: `$` | `ark$` | `dark`<br />`ark o ark` | `ark two` |
| `lazy version of zero or more`: `*?` | `5.*?5` | `5005`<br />`55` | `5005005` |

### Greediness

为了充分理解表中的最后一个操作，我们必须讨论贪婪性。RegEx 是贪婪的——它将在字符串中查找最长的可能匹配。默认情况下，RegEx 量词（如 `*`、`+` 和 `{}`）是贪婪的。这意味着它们将在字符串中查找最长的可能匹配，使得模式的其余部分仍然可以匹配。在量词可以“缩短重复”的任何地方，贪婪性变得相关。

为了举例说明这一点，请考虑模式 `<div>.*</div>`。在下面的句子中，我们希望两个加粗的部分分别被匹配：

"This is a **\<div>example\</div>** of greediness **\<div>in\</div>** regular expressions."

然而，实际上，RegEx 捕获了句子的更多内容。RegEx 处理给定该模式的文本的方式如下：

1. “查找精确字符串 \<div>” 

2. 然后，“查找任意字符 0 次或多次” 

3. 然后，“查找精确字符串 \</div>”

结果将是所有从最左边的 \<div> 到最右边的 \</div>（包括两者）的字符：

"This is a **\<div>example\</div> of greediness \<div>in\</div>** regular expressions."

我们可以在量词后面加上 ?，把模式改成非贪婪的，也就是 `<div>.*?</div>`。类似地，`+?` 是 `+` 的非贪婪版本。这里的 `?` 修饰的是量词本身，这是 `?` 不同于「零个或一个」量词的另一种用法。更多内容可阅读[文档](https://docs.python.org/3/howto/regex.html#greedy-versus-non-greedy)。如果仍然觉得困惑，[Regex 101](https://regex101.com/) 是试验不同字符串、观察模式行为的好工具。

### Examples

让我们回顾一下从给定的 `.txt` 文件中提取日期/时间数据的早期问题。数据长这样。

```python
log_lines[0]
```

```
'169.237.46.168 - - [26/Jan/2014:10:47:58 -0800] "GET /stat141/Winter04/ HTTP/1.1" 200 2585 "http://anson.ucdavis.edu/courses/"\n'
```

**问题**：给出一个正则表达式，该表达式匹配并包括括号内的所有内容——即日期、月份、年份、小时、分钟、秒和时区。

> **注意——答案**
> :class: dropdown
>
> `\[.*\]`
>
> - 注意匹配字面量 `[` 和 `]` 是必要的。因此，在 `[` 和 `]` 之前都需要转义字符 `\` ——否则这些元字符会匹配字符类。
> - 我们需要匹配 `[` 和 `]` 之间的特定格式。对于这个示例，`.*` 就足够了。
>
> **备选方案**：`\[\d+/\w+/\d+:\d+:\d+:\d+\s-\d+\]`
>
> - 这个方案更安全。
>     - 假设 `[` 和 `]` 之间的数据是垃圾数据——`.*` 仍然会匹配它。
>     - 备选方案只会匹配遵循预期一般结构的数据。

## Regex in Python and Polars (RegEx Groups)

### Canonicalization

#### Canonicalization with RegEx

在本笔记中，我们之前研究了使用 `python` 字符串操作和 `polars` `Series` 方法进行标准化的过程。然而，我们提到这种方法存在一个主要缺陷：我们的代码不必要地冗长。借助我们对正则表达式的知识，让我们来修复这个问题。

为此，我们需要了解 `re` 模块中的几个函数。这些函数中的第一个是替换函数：`re.sub(pattern, repl, text)`。它与 `python` 内置的 `.replace` 函数行为类似，并返回将 `pattern` 的所有实例替换为 `repl` 的文本。

这里的正则表达式去除了 `<>` 包围的文本（也称为 HTML 标签）。

顺序如下，模式匹配 ...

1. 一个单个 `<`
2. 任何不是 `>` 的字符：div, td valign..., /td, /div
3. 一个单个 `>`

`text` 中满足所有三个条件的任何子字符串将被替换为 `''`。

```python
import re

text = "<div><td valign='top'>Moo</td></div>"
pattern = r"<[^>]+>"
re.sub(pattern, '', text)
```

```
'Moo'
```

请注意正则表达式模式前面的`r`；这指定正则表达式是一个原始字符串。原始字符串不识别转义序列（即，Python换行元字符`\n`）。这使得它们对于正则表达式非常有用，正则表达式通常包含文字`\`字符。

换句话说，不要忘记用`r`标记你的RegEx。

#### Canonicalization with `polars`

我们还可以将正则表达式与`polars` `Series`方法一起使用。这使我们能够对整个数据列进行操作，而不是单个值。代码很简单：<br /> `ser.str.replace_all(pattern, repl)`。

考虑以下包含单列的`DataFrame` `html_data`。

```python
data = {"HTML": ["<div><td valign='top'>Moo</td></div>", \
                 "<a href='http://ds100.org'>Link</a>", \
                 "<b>Bold text</b>"]}
html_data = pl.DataFrame(data)
```

```python
html_data
```

```
shape: (3, 1)
┌─────────────────────────────────┐
│ HTML                            │
│ ---                             │
│ str                             │
╞═════════════════════════════════╡
│ <div><td valign='top'>Moo</td>… │
│ <a href='http://ds100.org'>Lin… │
│ <b>Bold text</b>                │
└─────────────────────────────────┘
```

```python
pattern = r"<[^>]+>"
html_data['HTML'].str.replace_all(pattern, "")
```

```
shape: (3,)
Series: 'HTML' [str]
[
	"Moo"
	"Link"
	"Bold text"
]
```

### Extraction

#### Extraction with RegEx

就像规范化和标记化一样，`re` 模块提供了从字符串中提取相关文本的能力：<br /> `re.findall(pattern, text)`。此函数返回对 `pattern` 的所有匹配项。

使用熟悉的用于社会安全号的正则表达式：

```python
text = "My social security number is 123-45-6789 bro, or maybe it’s 321-45-6789."
pattern = r"[0-9]{3}-[0-9]{2}-[0-9]{4}"
re.findall(pattern, text)
```

```
['123-45-6789', '321-45-6789']
```

#### Extraction with `polars`

`polars` 提供对数据 `Series` 使用 `ser.str.extract_all(pattern)` 进行提取功能。

考虑以下 `DataFrame` `ssn_data`。

```python
data = {"SSN": ["987-65-4321", "forty", \
                "123-45-6789 bro or 321-45-6789",
               "999-99-9999"]}
ssn_data = pl.DataFrame(data)
```

```python
ssn_data
```

```
shape: (4, 1)
┌────────────────────────────────┐
│ SSN                            │
│ ---                            │
│ str                            │
╞════════════════════════════════╡
│ 987-65-4321                    │
│ forty                          │
│ 123-45-6789 bro or 321-45-6789 │
│ 999-99-9999                    │
└────────────────────────────────┘
```

```python
ssn_data["SSN"].str.extract_all(pattern)
```

```
shape: (4,)
Series: 'SSN' [list[str]]
[
	["987-65-4321"]
	[]
	["123-45-6789", "321-45-6789"]
	["999-99-9999"]
]
```

此函数返回给定字符串中每个包含模式匹配的行的列表。

对于捕获组，`polars` 提供 `ser.str.extract_groups(pattern)`。要将捕获组扩展为单独的列，后跟 `.struct.unnest()`。

```python
pattern_cg = r"([0-9]{3})-([0-9]{2})-([0-9]{4})"

(
    ssn_data["SSN"]
    .str.extract_groups(pattern_cg)
    .struct.unnest()
)
```

```
shape: (4, 3)
┌──────┬──────┬──────┐
│ 1    ┆ 2    ┆ 3    │
│ ---  ┆ ---  ┆ ---  │
│ str  ┆ str  ┆ str  │
╞══════╪══════╪══════╡
│ 987  ┆ 65   ┆ 4321 │
│ null ┆ null ┆ null │
│ 123  ┆ 45   ┆ 6789 │
│ 999  ┆ 99   ┆ 9999 │
└──────┴──────┴──────┘
```

### Regular Expression Capture Groups

之前我们使用括号 `(` `)` 来指定正则表达式中的最高运算顺序。然而，它们还有另一个含义；括号通常用于表示 **捕获组**。捕获组本质上是一组较小的正则表达式，用于匹配文本数据中的多个子字符串。 

让我们来看一个例子。

#### Example 1

```python
text = "Observations: 03:04:53 - Horse awakens. \
        03:05:14 - Horse goes back to sleep."
```

假设我们想将时间数据（小时、分钟和秒）捕获为*单独的实体*。

```python
pattern_1 = r"(\d\d):(\d\d):(\d\d)"
re.findall(pattern_1, text)
```

```
[('03', '04', '53'), ('03', '05', '14')]
```

注意给定的模式有3个捕获组，每个由正则表达式 `(\d\d)` 指定。然后我们使用 `re.findall` 来返回这些捕获组，每个作为包含3个匹配项的元组。

这些正则表达式捕获组可以不同。我们可以使用 `(\d{2})` 简写来提取相同的数据。

```python
pattern_2 = r"(\d\d):(\d\d):(\d{2})"
re.findall(pattern_2, text)
```

```
[('03', '04', '53'), ('03', '05', '14')]
```

#### Example 2

借助捕获组的概念，说服自己以下正则表达式是如何工作的。

```python
first = log_lines[0]
first
```

```
'169.237.46.168 - - [26/Jan/2014:10:47:58 -0800] "GET /stat141/Winter04/ HTTP/1.1" 200 2585 "http://anson.ucdavis.edu/courses/"\n'
```

```python
pattern = r'\[(\d+)\/(\w+)\/(\d+):(\d+):(\d+):(\d+) (.+)\]'
day, month, year, hour, minute, second, time_zone = re.findall(pattern, first)[0]
print(day, month, year, hour, minute, second, time_zone)
```

```
26 Jan 2014 10 47 58 -0800
```

## String Function Summary

| 基础 Python | `re` | Polars `.str` |
|:---|:---|:---|
| `s.lower()` | | `ser.str.to_lowercase()` |
| `s.upper()` | | `ser.str.to_uppercase()` |
| `s.replace(...)` | `re.sub(...)` | `ser.str.replace_all(...)` |
| `s.split(...)` | `re.split(...)` | `ser.str.split(...)` |
| `s[1:4]` | | `ser.str.slice(1, 4)` |
| | `re.findall(...)` | `ser.str.extract_all(...)` |
| `'ab' in s` | `re.search(...)` | `ser.str.contains(...)` |
| `len(s)` | | `ser.str.len_chars()` |
| `s.strip()` | | `ser.str.strip_chars()` |

## Limitations of Regular Expressions

今天，我们探索了正则表达式在文本数据数据整理中的能力。然而，需要警惕一些事情。

编写正则表达式就像编写程序一样。

- 需要很好地了解语法。
- 比阅读更容易编写。
- 调试可能较困难。

正则表达式在某些类型的问题上表现很差：

- 对于解析层次结构，例如 JSON，使用 `json.load()` 解析器，而不是正则表达式。
- 对于解析真实世界的 HTML/XML，使用合适的解析器如 `html.parser` 而不是正则表达式。
- 正则表达式无法处理像统计两个不同模式相同实例数量这样的任务。

大语言模型有时可以解决类似的文本解析任务，但它们可能不太可靠且计算成本更高。对于清晰且定义良好的模式，正则表达式通常是更好的工具；更复杂的文本任务可能更适合使用大语言模型。

最终，目标并不是记住所有的正则表达式。相反，目标是：

- 理解正则表达式能做什么。
- 会解析并编写正则表达式，并对照参考表使用。
- 会用专业词汇（元字符、转义字符、分组等）描述正则的元字符。
- 能区分 ()、[]、{}
- 会用 `\\d`、`\\w`、`\\s`、`[…-…]`、`^` 等设计自己的字符类。
- 会用 Python 的 `re` 函数与 Polars 的 `.str` 方法。
