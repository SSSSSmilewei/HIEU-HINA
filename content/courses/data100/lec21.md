> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **注意——学习成果**
> * 使用 `GROUP BY` 进行聚合
> * 介绍过滤组的能力
> * 在 SQL 中执行数据清洗和文本操作
> * 跨表连接数据

在本讲座中，我们将继续上次的工作，介绍一些高级的 SQL 语法。

首先，让我们加载 `basic_examples.db` 数据库。

`> **dropdown — Click to see the code**

> ```python
> # Load the SQL Alchemy Python library and DuckDB
> import sqlalchemy
> import duckdb

````

```python
# Load the SQL Alchemy Python library and DuckDB
import sqlalchemy
import duckdb
```

```python
# Load %%sql cell magic
%load_ext sql
```

```python
# Connect to the database
%sql duckdb:///data/basic_examples.db --alias basic
```

```
Connecting to 'basic'
```

## Aggregating with `GROUP BY`

At this point, we've seen that SQL offers much of the same functionality that was given to us by `pandas`. We can extract data from a table, filter it, and reorder it to suit our needs.

In `pandas`, much of our analysis work relied heavily on being able to use `.groupby()` to aggregate across the rows of our dataset. SQL's answer to this task is the (very conveniently named) `GROUP BY` clause. While the outputs of `GROUP BY` are similar to those of `.groupby()` — in both cases, we obtain an output table where some column has been used for grouping — the syntax and logic used to group data in SQL are fairly different to the `pandas` implementation.

To illustrate `GROUP BY`, we will consider the `Dish` table from our database.

```python
%%sql
SELECT * 
FROM Dish;
```

```
Running query in 'basic'
+------------+-----------+------+
|    name    |    type   | cost |
+------------+-----------+------+
|  ravioli   |   entree  |  10  |
|   ramen    |   entree  |  13  |
|    taco    |   entree  |  7   |
|  edamame   | appetizer |  4   |
|   fries    | appetizer |  4   |
| potsticker | appetizer |  4   |
| ice cream  |  dessert  |  5   |
+------------+-----------+------+
```

Notice that there are multiple dishes of the same `type`. What if we wanted to find the total costs of dishes of a certain `type`? To accomplish this, we would write the following code.

```python
%%sql
SELECT type, SUM(cost)
FROM Dish
GROUP BY type;
```

```
Running query in 'basic'
+-----------+-------------+
|    type   | sum("cost") |
+-----------+-------------+
|   entree  |      30     |
|  dessert  |      5      |
| appetizer |      12     |
+-----------+-------------+
```

What is going on here? The statement `GROUP BY type` tells SQL to group the data based on the value contained in the `type` column (whether a record is an appetizer, entree, or dessert). `SUM(cost)` sums up the costs of dishes in each `type` and displays the result in the output table.

You may be wondering: why does `SUM(cost)` come before the command to `GROUP BY type`? Don't we need to form groups before we can count the number of entries in each? Remember that SQL is a *declarative* programming language — a SQL programmer simply states what end result they would like to see, and leaves the task of figuring out *how* to obtain this result to SQL itself. This means that SQL queries sometimes don't follow what a reader sees as a "logical" sequence of thought. Instead, SQL requires that we follow its set order of operations when constructing queries. So long as we follow this order, SQL will handle the underlying logic.

In practical terms: our goal with this query was to output the total `cost`s of each `type`. To communicate this to SQL, we say that we want to `SELECT` the `SUM`med `cost` values for each `type` group. 

There are many aggregation functions that can be used to aggregate the data contained in each group. Some common examples are:

* `COUNT`: count the number of rows associated with each group
* `MIN`: find the minimum value of each group
* `MAX`: find the maximum value of each group
* `SUM`: sum across all records in each group
* `AVG`: find the average value of each group

We can easily compute multiple aggregations all at once (a task that was very tricky in `pandas`).

```python
%%sql
SELECT type, SUM(cost), MIN(cost), MAX(name)
FROM Dish
GROUP BY type;
```

```
Running query in 'basic'
+-----------+-------------+-------------+-------------+
|    type   | sum("cost") | min("cost") | max("name") |
+-----------+-------------+-------------+-------------+
|  dessert  |      5      |      5      |  ice cream  |
|   entree  |      30     |      7      |     taco    |
| appetizer |      12     |      4      |  potsticker |
+-----------+-------------+-------------+-------------+
```

To count the number of rows associated with each group, we use the `COUNT` keyword. Calling `COUNT(*)` will compute the total number of rows in each group, including rows with null values. Its `pandas` equivalent is `.groupby().size()`.

Recall the `Dragon` table from the previous lecture:

```python
%%sql
SELECT * FROM Dragon;
```

```
Running query in 'basic'
+----------+------+------+
|   name   | year | cute |
+----------+------+------+
|  hiccup  | 2010 |  10  |
|  drogon  | 2011 | -100 |
| dragon 2 | 2019 |  0   |
|   puff   | 2010 | 100  |
|  smaug   | 2011 | None |
+----------+------+------+
```

Notice that `COUNT(*)` and `COUNT(cute)` result in different outputs.

```python
%%sql
SELECT year, COUNT(*)
FROM Dragon
GROUP BY year;
```

```
Running query in 'basic'
+------+--------------+
| year | count_star() |
+------+--------------+
| 2010 |      2       |
| 2011 |      2       |
| 2019 |      1       |
+------+--------------+
```

```python
%%sql
SELECT year, COUNT(cute)
FROM Dragon
GROUP BY year;
```

```
Running query in 'basic'
+------+-------------+
| year | count(cute) |
+------+-------------+
| 2010 |      2      |
| 2011 |      1      |
| 2019 |      1      |
+------+-------------+
```

With this definition of `GROUP BY` in hand, let's update our SQL order of operations. Remember: *every* SQL query must list clauses in this order. 

    SELECT <column expression list>
    FROM <table>
    [WHERE <predicate>]
    [GROUP BY <column list>]
    [ORDER BY <column list>]
    [LIMIT <number of rows>]
    [OFFSET <number of rows>];

Note that we can use the `AS` keyword to rename columns during the selection process and that column expressions may include aggregation functions (`MAX`, `MIN`, etc.).

## Filtering Groups

Now, what if we only want groups that meet a certain condition? `HAVING` filters groups by applying some condition across all rows in each group. We interpret it as a way to keep only the groups `HAVING` some condition. Note the difference between `WHERE` and `HAVING`: we use `WHERE` to filter rows, whereas we use `HAVING` to filter *groups*. `WHERE` precedes `HAVING` in terms of how SQL executes a query.

Let's take a look at the `Dish` table to see how we can use `HAVING`. Say we want to group dishes with a cost greater than 4 by `type` and only keep groups where the max cost is less than 10.

```python
%%sql
SELECT type, COUNT(*)
FROM Dish
WHERE cost > 4
GROUP BY type
HAVING MAX(cost) <  10;
```

```
Running query in 'basic'
+---------+--------------+
|   type  | count_star() |
+---------+--------------+
| dessert |      1       |
+---------+--------------+
```

Here, we first use `WHERE` to filter for rows with a cost greater than 4. We then group our values by `type` before applying the `HAVING` operator. With `HAVING`, we can filter our groups based on if the max cost is less than 10.

## Summary: SQL
With this definition of `GROUP BY` and `HAVING` in hand, let's update our SQL order of operations. Remember: *every* SQL query must list clauses in this order. 

    SELECT <column expression list>
    FROM <table>
    [WHERE <predicate>]
    [GROUP BY <column list>]
    [HAVING <predicate>]
    [ORDER BY <column list>]
    [LIMIT <number of rows>]
    [OFFSET <number of rows>];

Note that we can use the `AS` keyword to rename columns during the selection process and that column expressions may include aggregation functions (`MAX`, `MIN`, etc.). `WHERE` is for rows, `HAVING` is for groups, and `WHERE` precedes `HAVING`.

## EDA in SQL
In the last lecture, we mostly worked under the assumption that our data had already been cleaned. However, as we saw in our first pass through the data science lifecycle, we're very unlikely to be given data that is free of formatting issues. With this in mind, we'll want to learn how to clean and transform data in SQL. 

Our typical workflow when working with "big data" is:

1. Use SQL to query data from a database
2. Use Python (with `pandas`) to analyze this data in detail

We can, however, still perform simple data cleaning and re-structuring using SQL directly. To do so, we'll use the `Title` table from the `imdb_duck` database, which contains information about movies and actors.

Let's load in the `imdb_duck` database.

`> **dropdown — Click to see the code**
> ```python
> import os
> os.environ["TQDM_DISABLE"] = "1"
> if os.path.exists("/home/jovyan/shared/sql/imdb_duck.db"):
>     imdbpath = "duckdb:////home/jovyan/shared/sql/imdb_duck.db"
> elif os.path.exists("data/imdb_duck.db"):
>     imdbpath =  "duckdb:///data/imdb_duck.db"
> else:
>     import gdown
>     url = 'https://drive.google.com/uc?id=10tKOHGLt9QoOgq5Ii-FhxpB9lDSQgl1O'
>     output_path = 'data/imdb_duck.db'
>     gdown.download(url, output_path, quiet=False)
>     imdbpath = "duckdb:///data/imdb_duck.db"
````

```python
import os
os.environ["TQDM_DISABLE"] = "1"
if os.path.exists("/home/jovyan/shared/sql/imdb_duck.db"):
    imdbpath = "duckdb:////home/jovyan/shared/sql/imdb_duck.db"
elif os.path.exists("data/imdb_duck.db"):
    imdbpath =  "duckdb:///data/imdb_duck.db"
else:
    import gdown
    url = 'https://drive.google.com/uc?id=10tKOHGLt9QoOgq5Ii-FhxpB9lDSQgl1O'
    output_path = 'data/imdb_duck.db'
    gdown.download(url, output_path, quiet=False)
    imdbpath = "duckdb:///data/imdb_duck.db"
```

```
Downloading...
From (original): https://drive.google.com/uc?id=10tKOHGLt9QoOgq5Ii-FhxpB9lDSQgl1O
From (redirected): https://drive.google.com/uc?id=10tKOHGLt9QoOgq5Ii-FhxpB9lDSQgl1O&confirm=t&uuid=cb6d449f-e190-4ea1-884f-6eb6cf4fb7ac
To: /Users/silascs/Documents/data100/course-notes/content/sql_II/data/imdb_duck.db
```

```python
from sqlalchemy import create_engine
imdb_engine = create_engine(imdbpath, connect_args={'read_only': True})
%sql imdb_engine --alias imdb
```

既然我们将使用 `Title` 表，让我们快速查看它包含的内容。

```python
%%sql imdb 
    
SELECT *
FROM Title
WHERE primaryTitle IN ('Ginny & Georgia', 'What If...?', 'Succession', 'Veep', 'Tenet')
LIMIT 10;
```

```
+-----------+-----------+--------------+---------------------------+---------+-----------+---------+----------------+------------------------+
|   tconst  | titleType | primaryTitle |        originaTitle       | isAdult | startYear | endYear | runtimeMinutes |         genres         |
+-----------+-----------+--------------+---------------------------+---------+-----------+---------+----------------+------------------------+
| tt4097596 |   movie   | What If...?  |        What If...?        |  False  |    None   |   None  |       25       |      Action,Drama      |
| tt0254490 |   movie   |  Succession  |      Keisho sakazuki      |  False  |    1992   |   None  |      119       |         Drama          |
| tt1003027 |   movie   | What If...?  | Notre univers impitoyable |  False  |    2008   |   None  |       87       |         Comedy         |
| tt6723592 |   movie   |    Tenet     |           Tenet           |  False  |    2020   |   None  |      150       | Action,Sci-Fi,Thriller |
| tt8008862 |   movie   |  Succession  |         Succession        |  False  |    2018   |   None  |      None      |         Horror         |
| tt8819150 |   movie   |  Succession  |         Succession        |  False  |    2018   |   None  |       71       |      Documentary       |
| tt9663946 |   movie   |    Tenet     |           Tenet           |  False  |    2020   |   None  |      150       | Action,Sci-Fi,Thriller |
+-----------+-----------+--------------+---------------------------+---------+-----------+---------+----------------+------------------------+
```

### Matching Text using `LIKE`

在第一次探索性数据分析中，我们遇到的一个常见任务是需要匹配字符串数据。例如，我们可能希望在数据清洗过程中删除开头带有相同前缀的条目。

在 SQL 中，我们使用 `LIKE` 运算符（你猜对了）来查找与给定字符串模式 *类似* 的字符串。

```python
%%sql
SELECT titleType, primaryTitle
FROM Title
WHERE primaryTitle LIKE 'Star Wars: Episode I - The Phantom Menace'
```

```
Running query in 'imdb'
+-----------+-------------------------------------------+
| titleType |                primaryTitle               |
+-----------+-------------------------------------------+
|   movie   | Star Wars: Episode I - The Phantom Menace |
+-----------+-------------------------------------------+
```

如果我们想找到所有《星球大战》电影呢？`%`是通配符运算符，它的意思是“查找任意字符，任意次数”。这使得即使我们不知道要提取内容的完整文本，也能帮助识别与我们目标模式相似的字符串。

```python
%%sql
SELECT titleType, primaryTitle
FROM Title
WHERE primaryTitle LIKE '%Star Wars%'
LIMIT 10;
```

```
Running query in 'imdb'
+-----------+--------------------------------------------------------------------+
| titleType |                            primaryTitle                            |
+-----------+--------------------------------------------------------------------+
|   movie   |                 Star Wars: Episode IV - A New Hope                 |
|   movie   |           Star Wars: Episode V - The Empire Strikes Back           |
|   movie   |             Star Wars: Episode VI - Return of the Jedi             |
|   movie   |             Star Wars: Episode I - The Phantom Menace              |
|   movie   |            Star Wars: Episode II - Attack of the Clones            |
|   movie   |            Star Wars: Episode III - Revenge of the Sith            |
|  tvMovie  |                   The Star Wars Holiday Special                    |
|  tvMovie  | From Star Wars to Star Wars: The Story of Industrial Light & Magic |
|  tvMovie  |                           Star Wars City                           |
|  tvMovie  |          From 'Star Wars' to 'Jedi': The Making of a Saga          |
+-----------+--------------------------------------------------------------------+
Truncated to displaylimit of 10.
```

或者，我们可以使用正则表达式！DuckDB 和大多数真实数据库管理系统都允许使用这一点。请注意，在这里，我们必须使用 `SIMILAR TO` 运算符而不是 `LIKE`。

```python
%%sql
SELECT titleType, primaryTitle
FROM Title
WHERE primaryTitle SIMILAR TO '.*Star Wars.*'
LIMIT 10;
```

```
Running query in 'imdb'
+-----------+--------------------------------------------------------------------+
| titleType |                            primaryTitle                            |
+-----------+--------------------------------------------------------------------+
|   movie   |                 Star Wars: Episode IV - A New Hope                 |
|   movie   |           Star Wars: Episode V - The Empire Strikes Back           |
|   movie   |             Star Wars: Episode VI - Return of the Jedi             |
|   movie   |             Star Wars: Episode I - The Phantom Menace              |
|   movie   |            Star Wars: Episode II - Attack of the Clones            |
|   movie   |            Star Wars: Episode III - Revenge of the Sith            |
|  tvMovie  |                   The Star Wars Holiday Special                    |
|  tvMovie  | From Star Wars to Star Wars: The Story of Industrial Light & Magic |
|  tvMovie  |                           Star Wars City                           |
|  tvMovie  |          From 'Star Wars' to 'Jedi': The Making of a Saga          |
+-----------+--------------------------------------------------------------------+
Truncated to displaylimit of 10.
```

### `CAST`ing Data Types

数据清洗的一个常见任务是将数据转换为正确的变量类型。`CAST` 关键字用于生成一个新的输出列。此输出列中的每个条目都是将现有列中的数据转换为新数据类型的结果。例如，我们可能希望将存储为字符串的数字数据转换为整数。

```python
%%sql
SELECT primaryTitle, CAST(runtimeMinutes AS INT)
FROM Title;
```

```
Running query in 'imdb'
+--------------------------------+---------------------------------+
|          primaryTitle          | CAST(runtimeMinutes AS INTEGER) |
+--------------------------------+---------------------------------+
|           Miss Jerry           |                45               |
| The Corbett-Fitzsimmons Fight  |               100               |
|            Bohemios            |               100               |
|  The Story of the Kelly Gang   |                70               |
|        The Prodigal Son        |                90               |
|       Robbery Under Arms       |               None              |
|             Hamlet             |               None              |
|          Don Quijote           |               None              |
| The Fairylogue and Radio-Plays |               120               |
|       A Cultura do Cacau       |               None              |
+--------------------------------+---------------------------------+
Truncated to displaylimit of 10.
```

我们在 `SELECT` 列以生成我们的输出表时使用 `CAST`。在上例中，我们想要 `SELECT` 由 `CAST` 创建的整数年份和运行时数据的列。

SQL 将根据用于 `SELECT` 它的命令自动命名新列，这可能会导致列名难以使用。我们可以使用 `AS` 关键字重命名 `CAST` 列。

```python
%%sql
SELECT primaryTitle AS title, CAST(runtimeMinutes AS INT) AS minutes, CAST(startYear AS INT) AS year
FROM Title
LIMIT 5;
```

```
Running query in 'imdb'
+-------------------------------+---------+------+
|             title             | minutes | year |
+-------------------------------+---------+------+
|           Miss Jerry          |    45   | 1894 |
| The Corbett-Fitzsimmons Fight |   100   | 1897 |
|            Bohemios           |   100   | 1905 |
|  The Story of the Kelly Gang  |    70   | 1906 |
|        The Prodigal Son       |    90   | 1907 |
+-------------------------------+---------+------+
```

### Using Conditional Statements with `CASE`

在使用 `pandas` 时，我们经常遇到希望使用某种形式的条件语句生成新列的情况。例如，我们希望根据电影上映年份将其标题描述为 “old”“mid-aged” 或 “new”。

在 SQL 中，条件操作使用 `CASE` 子句来执行。概念上，`CASE` 的行为与 `CAST` 操作非常相似：它创建一个新列，然后我们可以在 `SELECT` 中选择它以显示在输出中。`CASE` 子句的语法如下：

    CASE WHEN <condition> THEN <value>
         WHEN <other condition> THEN <other value>
         ...
         ELSE <yet another value>
         END

浏览上面的骨架代码，您可以看到逻辑类似于 Python 中的 `if` 语句。条件语句首先通过调用 `CASE` 打开。每个新条件由 `WHEN` 指定，`THEN` 表示满足条件时应填充的值。`ELSE` 指定如果没有其他条件满足时应填充的值。最后，`END` 表示条件语句结束；一旦调用 `END`，SQL 将继续像往常一样评估查询。

让我们在实际中看看。在下面的示例中，我们将 `CASE` 语句创建的新列命名为 `movie_age`。

```python
%%sql
/* If a movie was filmed before 1950, it is "old"
Otherwise, if a movie was filmed before 2000, it is "mid-aged"
Else, a movie is "new" */

SELECT titleType, startYear,
CASE WHEN startYear < 1950 THEN 'old'
     WHEN startYear < 2000 THEN 'mid-aged'
     ELSE 'new'
     END AS movie_age
FROM Title;
```

```
Running query in 'imdb'
+-----------+-----------+-----------+
| titleType | startYear | movie_age |
+-----------+-----------+-----------+
|   movie   |    1894   |    old    |
|   movie   |    1897   |    old    |
|   movie   |    1905   |    old    |
|   movie   |    1906   |    old    |
|   movie   |    1907   |    old    |
|   movie   |    1907   |    old    |
|   movie   |    1908   |    old    |
|   movie   |    1908   |    old    |
|   movie   |    1908   |    old    |
|   movie   |    1909   |    old    |
+-----------+-----------+-----------+
Truncated to displaylimit of 10.
```

## `JOIN`ing Tables

此时，我们已经熟练使用 SQL 作为工具来清洗、操纵和转换表格中的数据。注意到这个句子指的是一个*表格*，具体来说是什么。 如果我们需要的数据分布在多个表格中会发生什么？ 在使用 SQL 时，这是一个重要考虑——回想一下，我们首先将 SQL 介绍为从数据库查询的语言。 数据库通常以多维结构存储数据。 也就是说，信息存储在多个表格中，每个表格包含数据库存储的所有数据的较小子集。 

组织数据库的常见方法是使用**星型模式**。 星型模式由两种类型的表格组成。 **事实表格** 是数据库的中心表格——它包含链接多个**维度表格**中条目的信息，这些表格包含有关数据的更详细的信息。 

假设我们在处理有关伯克利奶茶供应的数据库。 数据库的维度表格可能包含有关茶品种和奶茶配料的信息。 事实表格将用于将此信息链接到各个维度表格中。 

> **image — images/multidimensional.png**
> :alt: multidimensional
> :width:850

如果我们明确标记表格之间的关系，我们就会开始看到星型模式的星状结构。 

> **image — images/star.png**
> :alt: star
> :width:650

要连接多个表格中的数据，我们将使用（创意命名的）`JOIN` 关键字。 现在让我们先考虑更简单的 `cats` 数据集，它包含表格 `s` 和 `t`。 

> **image — images/cats.png**
> :alt: cats 
> :width: 500

要执行一个连接，我们修改`FROM`子句。您可以将此理解为：“`SELECT` 我的数据 `FROM` 已`JOIN`在一起的表。”

记住：SQL 在解释查询时不考虑换行符或空白。下面的示例中的缩进是为了帮助提高可读性。如果你愿意，你可以编写不遵循这种格式的代码。

    SELECT <column list>
    FROM table_1 
        JOIN table_2 
        ON key_1 = key_2;

我们还需要指定每个表中的哪个列应该用于确定匹配的条目。通过定义这些键，我们为 SQL 提供了将数据行配对在一起所需的全部信息。

最常用的 SQL `JOIN` 类型是 **内连接**。你会发现你已经熟悉内连接的作用和实现方式——这就是我们一直以来在 `pandas` 中使用的连接类型。在内连接中，我们将第一张表中的每一行与其在第二张表中的匹配条目组合在一起。如果任一张表中的一行在另一张表中没有匹配项，则该行将从输出中省略。

> **image — images/inner.png**
> :alt: inner
> :width: 800

在 **交叉连接** 中，*所有* 可能的行组合都出现在输出表中，无论行是否共享匹配键。由于所有行都被连接在一起，即使没有匹配键，也不需要在 `ON` 语句中指定要考虑的键。交叉连接也称为笛卡尔积。

> **image — images/cross.png**
> :alt: cross
> :width: 800

概念上，我们可以将内连接理解为先进行交叉连接，然后移除所有不共享匹配键的行。请注意，上述内连接的输出包含交叉连接示例中在整个行中包含单一颜色的所有行。

在**左外连接**（或简称为**左连接**）中，*左侧表*中的所有行都会保留在输出表中。如果左侧表中的某行与右侧表共享匹配，则该行将被保留；否则，右侧表中的行将从输出中省略。我们可以使用 `NULL` 填充任何缺失值。使用 `LEFT OUTER JOIN` 或 `LEFT JOIN` 将产生相同的结果。

> **image — images/left.png**
> :alt: left
> :width: 800

**右外连接**（或简称为**右连接**）保留右侧表中的所有行。左侧表中的行仅在与右侧表共享匹配时才会被保留。同样，我们可以使用 `NULL` 填充任何缺失值。使用 `RIGHT OUTER JOIN` 或 `RIGHT JOIN` 将产生相同的结果。

> **image — images/right.png**
> :alt: right
> :width: 800

在**全外连接**中，两个表之间有匹配的所有行都会被连接起来。如果某行在第二个表中没有匹配，则该第二个表的列值将填充为 `NULL`。换句话说，全外连接执行内连接*同时仍然保留*在另一个表中没有匹配的行。这最好通过视觉理解：

> **image — images/full.png**
> :alt: full
> :width: 800

使用 `FULL OUTER JOIN` 或 `FULL JOIN` 将产生相同的结果。我们保留了使用内连接获得的相同输出，并添加了 `s` 和 `t` 中在第二个表中没有匹配的条目的部分空行。

### Aliasing in `JOIN`s

在连接表时，我们经常为表名创建别名（类似于我们在上一讲中对列名所做的工作）。我们这样做是因为，通常更方便使用别名，特别是当我们处理长表名时。我们甚至可以使用别名的表名来引用列名！

假设我们想确定各种电影的平均评分。我们需要`JOIN` `Title` 和 `Rating` 表，并可以为两个表创建别名。

```python
%%sql
SELECT primaryTitle, averageRating
FROM Title AS T INNER JOIN Rating AS R
ON T.tconst = R.tconst;
```

```
Running query in 'imdb'
+--------------------------------+--------------------+
|          primaryTitle          |   averageRating    |
+--------------------------------+--------------------+
|           Miss Jerry           | 5.300000190734863  |
| The Corbett-Fitzsimmons Fight  | 5.199999809265137  |
|            Bohemios            | 4.199999809265137  |
|  The Story of the Kelly Gang   |        6.0         |
|        The Prodigal Son        | 5.400000095367432  |
|       Robbery Under Arms       | 4.300000190734863  |
|             Hamlet             | 2.9000000953674316 |
|          Don Quijote           | 4.199999809265137  |
| The Fairylogue and Radio-Plays | 5.099999904632568  |
|           Faldgruben           | 4.400000095367432  |
+--------------------------------+--------------------+
Truncated to displaylimit of 10.
```

注意，`AS` 实际上是可选的！即使没有它，我们也可以为表创建别名，但通常为了清晰起见，我们会包含它。

```python
%%sql
SELECT primaryTitle, averageRating
FROM Title T INNER JOIN Rating R
ON T.tconst = R.tconst;
```

```
Running query in 'imdb'
+----------------------------------+-------------------+
|           primaryTitle           |   averageRating   |
+----------------------------------+-------------------+
|         Madame Sans-Gêne         | 6.900000095367432 |
| La maison des sept jeunes filles | 6.099999904632568 |
|             Malambo              |        6.5        |
|          Mansfield Park          |        7.0        |
|            Marinella             | 5.599999904632568 |
|        María Montecristo         | 5.400000095367432 |
|         Matter of Trust          | 4.400000095367432 |
|      Maîtresse pour couple       | 6.400000095367432 |
|     Me casé con una estrella     | 6.199999809265137 |
|      Memphis Cathouse Blues      | 6.300000190734863 |
+----------------------------------+-------------------+
Truncated to displaylimit of 10.
```

### Common Table Expressions

对于更复杂的数据问题，查询可能会变得非常复杂。公共表表达式 (CTEs) 允许我们将这些复杂查询分解为更易于管理的部分。为此，我们创建对应于问题不同方面的临时表，然后在最终查询中引用它们：

    WITH 
    table_name1 AS ( 
        SELECT ...
    ),
    table_name2 AS ( 
        SELECT ...
    )
    SELECT ... 
    FROM 
    table_name1, 
    table_name2, ...

假设我们要识别顶级 10 部高评分（平均评分大于 7）且受欢迎（拥有超过 5000 票）的动作电影，以及最受欢迎的主要演员。我们可以使用 CTEs 将此查询分解为单独的问题。首先，我们可以单独筛选出优质动作电影和多产演员。这样，在最终的连接中，我们只需要改变顺序。

```python
%%sql
WITH 
good_action_movies AS (
    SELECT *
    FROM Title T JOIN Rating R ON T.tconst = R.tconst  
    WHERE genres LIKE '%Action%' AND averageRating > 7 AND numVotes > 5000
),
prolific_actors AS (
    SELECT N.nconst, primaryName, COUNT(*) as numRoles
    FROM Name N JOIN Principal P ON N.nconst = P.nconst
    WHERE category = 'actor'
    GROUP BY N.nconst, primaryName
)
SELECT primaryTitle, primaryName, numRoles, ROUND(averageRating) AS rating
FROM good_action_movies m, prolific_actors a, principal p
WHERE p.tconst = m.tconst AND p.nconst = a.nconst
ORDER BY rating DESC, numRoles DESC
LIMIT 10;
```

```
Running query in 'imdb'
+----------------------------------+------------------+----------+--------+
|           primaryTitle           |   primaryName    | numRoles | rating |
+----------------------------------+------------------+----------+--------+
| Threat Level Midnight: The Movie |   Steve Carell   |    51    |  10.0  |
| Threat Level Midnight: The Movie |   Steve Carell   |    51    |  10.0  |
| Threat Level Midnight: The Movie |     Ed Helms     |    36    |  10.0  |
| Threat Level Midnight: The Movie |     Ed Helms     |    36    |  10.0  |
| Threat Level Midnight: The Movie |   Rainn Wilson   |    36    |  10.0  |
| Threat Level Midnight: The Movie |  John Krasinski  |    28    |  10.0  |
| Threat Level Midnight: The Movie |  Craig Robinson  |    26    |  10.0  |
| Threat Level Midnight: The Movie |  Ricky Gervais   |    17    |  10.0  |
| Threat Level Midnight: The Movie | Stephen Merchant |    14    |  10.0  |
| Threat Level Midnight: The Movie |  Creed Bratton   |    12    |  10.0  |
+----------------------------------+------------------+----------+--------+
Truncated to displaylimit of 10.
```
