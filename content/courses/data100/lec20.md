> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — 学习成果**
> * 识别需要使用“更强大”工具来操作数据的情况
> * 使用 `SELECT`、`FROM`、`WHERE`、`ORDER BY`、`LIMIT` 和 `OFFSET` 编写基本的 SQL 查询
> * 使用 `GROUP BY` 执行聚合操作

到目前为止，在课程中，我们已经走完了整个数据科学生命周期：我们学会了如何加载和探索一个数据集，提出问题，并使用预测和推断的工具来得出答案。在学期剩下的几周里，我们将对数据科学生命周期进行第二次通读，这次使用一组不同的工具、理念和抽象。

## 数据库

考虑到这一点，让我们回到数据科学生命周期的起点。我们首先通过查看 `pandas` 库开始数据分析工作，该库为我们提供了强大的工具来操作主要存储在 CSV 文件中的表格数据。CSV 在分析相对较小的数据集（小于 10GB）时效果很好，这些数据集是静态的、不变的，并且不需要在多个用户之间共享。然而，在研究和工业领域，数据科学家经常需要访问庞大的数据体，这些数据无法以 CSV 格式轻松存储。与 CSV 协作时也可能很棘手——现实世界中的数据科学家可能会遇到多个用户试图进行修改或更严重的安全问题时无法访问数据的情况。

一个 **数据库** 是一个大型、有组织的、收集在一起的数据集合。数据库由 **数据库管理系统（DBMS）** 管理，DBMS 是软件系统，用于 **存储**、**管理** 和 **促进访问** 一个或多个数据库。数据库帮助缓解使用 CSV 进行数据存储时出现的许多问题：它们提供可靠的存储，可以在系统崩溃或磁盘故障后幸存下来，优化计算不适合内存的数据，并包含特殊的数据结构来提高性能。从数据管理的角度来看，使用数据库而不是 CSV 提供了进一步的益处。DBMS 可以应用设置来配置数据如何组织，阻止某些数据异常（例如，强制非负权重或年龄），并确定谁有权访问数据。它还可以确保安全的并发操作，其中多个用户读取和写入数据库不会导致致命错误。下面，您可以看到不同类型的数据存储和管理架构的功能。在数据科学中，常见的大规模 DBMS 系统包括 Google BigQuery、Amazon Redshift、Snowflake、Databricks、Microsoft SQL Server 等。要了解更多信息，请考虑学习 [Data 101](https://www.data101.org/sp24/)！

![Graphic explanining different kinds of data storage, their attributes, and how you interact with them.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/sql_I/images/data_storage.png)

正如您可能猜到的，我们不能使用通常的 `pandas` 方法来处理数据库中的数据。相反，我们将转向结构化查询语言。

## SQL 简介

**结构化查询语言**，或**SQL**（通常发音为“sequel”，尽管这是[激烈辩论](https://patorjk.com/blog/2012/01/26/pronouncing-sql-s-q-l-or-sequel/)的主题），是一种专为与数据库通信而设计的特殊编程语言，它是处理数据的**主导语言和技术**。你可能在 CS 61A 或 Data C88C 等课程中遇到过它，并且未来也会遇到。它是**表格的语言**：所有输入和输出都是表格。与 Python 不同，它是一种**声明式编程语言**——这意味着你不必编写完成任务所需的精确逻辑，SQL 代码会“声明”所需最终输出的内容，并让程序自行确定要实现的逻辑。这种逻辑取决于 SQL 代码本身或它运行的系统（即 [MongoDB](https://www.mongodb.com/)、[SQLite](https://www.sqlite.org/)、[DuckDB](https://duckdb.org/) 等）。大多数系统不遵循标准，你所使用的每个系统都会有所不同。

对于 Data 100，我们使用**SQLite**或**DuckDB**。SQLite 是一个易于使用的库，使用简化版的 SQL 允许用户直接操作数据库文件或内存数据库。它通常用于为移动设备上的小型应用存储数据，并针对简单数据任务的简便性和速度进行了优化。DuckDB 是一个易于使用的库，让你能够直接操作数据库文件、表格格式的文件集合（例如 CSV）或内存中的 `pandas` `DataFrame`，使用**更完整的 SQL 版本**。它针对高级数据分析任务的简便性和速度进行了优化，并且越来越受欢迎于处理大型数据集的数据分析任务。

有必要重申，SQL 是一种与 Python 完全不同的语言。然而，Python **确实**有特殊的引擎，允许我们在 Jupyter 笔记本中运行 SQL 代码。尽管这通常不是在教育环境之外使用 SQL 的方式，但我们将使用这种工作流来展示如何使用本学期已经使用过的工具构建 SQL 查询。你将在即将到来的实验和作业中学习如何在 Jupyter 中运行 SQL 查询。

下面的语法对你来说可能会显得陌生；暂时只需专注于理解显示的输出。我们稍后会澄清 SQL 代码。

首先，我们将查看名为 `example_duck.db` 的数据库，并使用 DuckDB 连接到它。

<details>
<summary>点击查看代码</summary>

```python
# Load the SQL Alchemy Python library and DuckDB
import sqlalchemy
import duckdb
```

</details>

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
%sql duckdb:///data/example_duck.db --alias duck
```

```
Connecting to 'duck'
```

既然我们已经连上了数据库，就开始编写一些查询吧！注意，SQL 语句以分号结尾，而 SQL 查询（query）是一种会返回数据的 SQL 语句。

```python
%%sql
SELECT * FROM Dragon;
```

```
Running query in 'duck'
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

多亏了 `pandas` 魔法命令，返回的数据会以几乎与 `pandas` 表格完全相同的格式显示，只是没有索引。

## 表与模式（Schema）

![Example of a returned table. Annotated are the column labels titled 'Column or Attribute or Field.' And the rows are annotated as 'Row or Record or Tuple'](https://raw.githubusercontent.com/DS-100/course-notes/main/content/sql_I/images/sql_terminology.png)

观察上面的 `Dragon` 表，我们可以看到它包含三列。第一列 `"name"` 包含文本数据。`"year"` 列包含整数数据，并带有年份必须大于或等于 2000 的约束。最后一列 `"cute"` 包含整数数据，对允许的值没有限制。

现在，让我们看看数据库的**模式（schema）**。模式描述了一张表的逻辑结构。每当创建新表时，创建者都必须声明它的模式。

```python
%%sql
SELECT * 
FROM sqlite_master
WHERE type='table'
```

```
Running query in 'duck'
+-------+--------+----------+----------+------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
|  type |  name  | tbl_name | rootpage |                                                                                        sql                                                                                         |
+-------+--------+----------+----------+------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| table |  dish  |   dish   |    0     |                                        CREATE TABLE dish("name" VARCHAR PRIMARY KEY, "type" VARCHAR, "cost" INTEGER, CHECK(("cost" >= 0)));                                        |
| table | dragon |  dragon  |    0     |                                      CREATE TABLE dragon("name" VARCHAR PRIMARY KEY, "year" INTEGER, cute INTEGER, CHECK(("year" >= 2000)));                                       |
| table | scene  |  scene   |    0     | CREATE TABLE scene(id INTEGER PRIMARY KEY, biome VARCHAR NOT NULL, city VARCHAR NOT NULL, visitors INTEGER, created_at TIMESTAMP DEFAULT(current_date()), CHECK((visitors >= 0))); |
+-------+--------+----------+----------+------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
```

上面的摘要展示了该数据库的信息；它包含三张表，分别名为 `Dragon`、`Dish` 和 `Scene`。最右侧一列列出了用于构造每张表的命令。

让我们仔细看看用于创建 `Dragon` 表的命令（即上面的第二条记录）。

CREATE TABLE Dragon (name TEXT PRIMARY KEY,
                         year INTEGER CHECK (year >= 2000),
                         cute INTEGER)

`CREATE TABLE` 语句用于指定表的**模式（schema）**——即对表如何组织的逻辑描述。模式遵循固定的格式：

* `ColName`：列的名称
* `DataType`：列中存储的数据类型。一些最常见的 SQL 数据类型包括：

  * `INT`（整数）
  * `FLOAT`（浮点数）
  * `VARCHAR`（文本字符串，也称为 `TEXT`）
  * `BLOB`（任意数据，例如音频/视频文件）
  * `DATETIME`（日期和时间）
* `Constraint`：对列中所存数据的某种限制。常见约束包括：
  * `CHECK`（数据必须满足特定条件）
  * `PRIMARY KEY`（将某列指定为表的主键）
  * `NOT NULL`（数据不能为空值）
  * `DEFAULT`（未提供具体值时的默认填充值）

注意，不同的 SQL 实现（例如 [DuckDB](https://duckdb.org/docs/sql/data_types/overview.html)、[SQLite](https://www.sqlite.org/datatype3.html)、[MySQL](https://dev.mysql.com/doc/refman/8.0/en/data-types.html)）支持的数据类型有所不同。在 Data 100 中，我们主要使用 DuckDB。

数据库表（也称为**关系（relations）**）的结构与 `pandas` 中的 `DataFrame` 非常相似。每一行（有时称为**元组（tuple）**）代表数据集中的一条记录。每一列（有时称为**属性（attribute）**或**字段（field）**）描述记录的某项特征。

### 主键（Primary Keys）

**主键**是一组用于唯一标识表中每条记录的列。在 `Dragon` 表中，`"name"` 列就是它的主键，能够*唯一*标识表中的每一条记录。因为 `"name"` 是该表的主键，所以表中不可能有两条记录具有相同的名字——每一个 `"name"` 值对于每条龙都是唯一的。主键用于**确保数据完整性**以及**优化数据访问**。

### 外键（Foreign Keys）

**外键**是一个或多个引用*另一张表中主键*的列。外键约束确保所引用的表中确实存在该主键。例如，假设我们有两张表 `student` 和 `assignment`，其模式如下：

CREATE TABLE student (
        student_id INTEGER PRIMARY KEY,
        name VARCHAR,
        email VARCHAR
    );

CREATE TABLE assignment (
        assignment_id INTEGER PRIMARY KEY,
        description VARCHAR
    );

注意，每张表都有一个主键，用于唯一标识每一位学生和每一项作业。

假设我们想创建一张名为 `grade` 的表，用来存储每位学生在每项作业上的得分。自然地，这会依赖于 `student` 和 `assignment` 中的信息；我们不应该保存一个不存在的学生或一项不存在的作业的成绩。因此，我们可以创建 `student_id` 和 `assignment_id` 列，分别引用外部表 `student` 和 `assignment`。这样，就能确保 `grade` 中的数据始终与其他表保持一致。

    CREATE TABLE grade (
        student_id INTEGER,
        assignment_id INTEGER,
        score REAL,
        FOREIGN KEY (student_id) REFERENCES student(student_id),
        FOREIGN KEY (assignment_id) REFERENCES assignment(assignment_id)
    );

## 基本查询

为了提取和操作存储在 SQL 表中的数据，我们需要熟悉编写 SQL 代码的语法，这些代码段被称为**查询（queries）**。

### 使用 `SELECT` 从表中选取数据

SQL 查询的基本单元是 `SELECT` 语句。`SELECT` 指定我们想从给定表中提取哪些列。我们使用 `FROM` 告诉 SQL 我们想从哪张表中 `SELECT` 数据。

```python
%%sql
SELECT *
FROM Dragon;
```

```
Running query in 'duck'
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

在 SQL 中，`*` 表示“全部”。上面的查询会提取 `Dragon` 中的*所有*列，并将它们显示在输出表中。我们也可以指定要 `SELECT` 的特定列子集。注意，输出列的显示顺序与它们被 `SELECT` 的顺序一致。

```python
%%sql
SELECT cute, year
FROM Dragon;
```

```
Running query in 'duck'
+------+------+
| cute | year |
+------+------+
|  10  | 2010 |
| -100 | 2011 |
|  0   | 2019 |
| 100  | 2010 |
| None | 2011 |
+------+------+
```

**每一条** SQL 查询都必须同时包含 `SELECT` 和 `FROM` 语句。从直觉上讲这很合理——我们知道自己想从表中提取某些信息；为此，我们还需要指明要查询哪张表。

需要注意的是，SQL 强制执行严格的“运算顺序”——SQL 子句必须*始终*遵循相同的先后顺序。例如，`SELECT` 语句必须始终位于 `FROM` 之前。这意味着任何 SQL 查询都将遵循相同的结构。

SELECT <column list>
    FROM <table>
    [additional clauses]

我们使用的附加子句取决于具体要完成的任务。我们可以进一步细化查询，以按特定条件过滤、对某一列进行聚合，或将多张表连接在一起。本笔记接下来的部分将介绍一些常用子句，以建立我们对 SQL 执行顺序的理解。

#### SQL 编码风格规范

就这样，我们已经写出了两条 SQL 查询。上面的查询中有几点需要注意。首先，注意每一个“动词”都是用大写字母写的。按惯例我们通常将 SQL 关键字写成大写，不过即使你选择全部小写，代码也一样能正常运行。其次，上面的查询用换行分隔了每条语句。SQL 查询不受代码内部空白符的影响；这意味着人们通常在每条语句后换行，以提高代码可读性。分号（`;`）表示一条查询的结束。在某些 SQL“方言”中，如果没有分号，查询将无法运行；不过在 Data 100 中，我们使用的 SQL 版本无论末尾是否有分号都能运行。这些笔记中的查询都会以分号结尾，以养成良好的习惯。

#### 使用 `AS` 起别名

`AS` 关键字允许我们在 `SELECT` 选出某一列后为其赋予一个新名称（称为**别名（alias）**）。通用语法为：

SELECT column_in_input_table AS new_name_in_output_table

```python
%%sql
SELECT cute AS cuteness, year AS birth
FROM Dragon;
```

```
Running query in 'duck'
+----------+-------+
| cuteness | birth |
+----------+-------+
|    10    |  2010 |
|   -100   |  2011 |
|    0     |  2019 |
|   100    |  2010 |
|   None   |  2011 |
+----------+-------+
```

#### 使用 `DISTINCT` 去重

若只想 `SELECT` 某列中的*唯一*值，我们使用 `DISTINCT` 关键字。这会移除列中的所有重复项。如果我们想找出 `Dragon` 中不重复的所有年份，可以这样写：

```python
%%sql
SELECT DISTINCT year
FROM Dragon;
```

```
Running query in 'duck'
+------+
| year |
+------+
| 2010 |
| 2019 |
| 2011 |
+------+
```

### 应用 `WHERE` 条件

`WHERE` 关键字用于根据给定的布尔条件对表进行过滤，只选取部分行。

```python
%%sql
SELECT name, year
FROM Dragon
WHERE cute > 0;
```

```
Running query in 'duck'
+--------+------+
|  name  | year |
+--------+------+
| hiccup | 2010 |
|  puff  | 2010 |
+--------+------+
```

我们可以使用 `AND`、`OR` 和 `NOT` 关键字来增加 `WHERE` 条件的复杂度，这与我们在 Python 中的用法非常相似。

```python
%%sql
SELECT name, year
FROM Dragon
WHERE cute > 0 OR year > 2013;
```

```
Running query in 'duck'
+----------+------+
|   name   | year |
+----------+------+
|  hiccup  | 2010 |
| dragon 2 | 2019 |
|   puff   | 2010 |
+----------+------+
```

为了避免组合多个条件而写出冗长复杂的逻辑表达式，我们还可以过滤出值位于指定列表（`IN`）中的记录。这类似于 Python 中的 `in` 或 `.isin`。

```python
%%sql
SELECT name, year
FROM Dragon
WHERE name IN ('hiccup', 'puff');
```

```
Running query in 'duck'
+--------+------+
|  name  | year |
+--------+------+
| hiccup | 2010 |
|  puff  | 2010 |
+--------+------+
```

#### SQL 中的字符串

在 `Python` 中，双引号 `""` 和单引号 `''` 没有区别。而 SQL 则明确区分两者：双引号 `""` 表示*列名*，单引号 `''` 表示*字符串*。例如，我们可以执行如下查询：

SELECT "birth weight"
    FROM patient
    WHERE "first name" = 'Joey'

从而从 `patient` 表中选取 `"birth weight"` 列，并且只选出 `"first name"` 列等于 `'Joey'` 的行。

#### 在 `WHERE` 中处理 `NULL` 值

你可能前面已经注意到，我们的表中其实存在缺失值。在 SQL 中，缺失数据被赋予特殊值 `NULL`。`NULL` 的行为与其他数据类型有着本质区别。我们不能对 `NULL` 值使用常规运算符（=、> 和 <）（事实上，`NULL == NULL` 返回的是 `False`！）。相反，我们使用 `IS` 或 `IS NOT` 来检查某个值是否为 `NULL`。

```python
%%sql
SELECT name, cute
FROM Dragon
WHERE cute IS NOT NULL;
```

```
Running query in 'duck'
+----------+------+
|   name   | cute |
+----------+------+
|  hiccup  |  10  |
|  drogon  | -100 |
| dragon 2 |  0   |
|   puff   | 100  |
+----------+------+
```

### 排序与限制输出

#### 使用 `ORDER BY` 排序

如果我们希望输出表按某种顺序排列该怎么办？`ORDER BY` 关键字的行为类似于 `pandas` 中的 `.sort_values()`。

```python
%%sql
SELECT *
FROM Dragon
ORDER BY cute;
```

默认情况下，`ORDER BY` 会按升序（`ASC`）显示结果，最小值排在表格顶部。要按降序排列，我们在指定排序列之后加上 `DESC` 关键字。

```python
%%sql
SELECT *
FROM Dragon
ORDER BY cute DESC;
```

```
Running query in 'duck'
+----------+------+------+
|   name   | year | cute |
+----------+------+------+
|   puff   | 2010 | 100  |
|  hiccup  | 2010 |  10  |
| dragon 2 | 2019 |  0   |
|  drogon  | 2011 | -100 |
|  smaug   | 2011 | None |
+----------+------+------+
```

我们还可以让 SQL 同时按两列执行 `ORDER BY`。这会先按列出的第一列对表进行排序，再用第二列中的值来打破平局（tie）。

```python
%%sql
SELECT *
FROM Dragon
ORDER BY year, cute DESC;
```

```
Running query in 'duck'
+----------+------+------+
|   name   | year | cute |
+----------+------+------+
|   puff   | 2010 | 100  |
|  hiccup  | 2010 |  10  |
|  drogon  | 2011 | -100 |
|  smaug   | 2011 | None |
| dragon 2 | 2019 |  0   |
+----------+------+------+
```

注意在这个例子中，`year` 是按升序排列，而 `cute` 是按降序排列。如果你希望 `year` 也按降序排列，则需要明确写成 `year DESC, cute DESC;`。

#### `LIMIT` 与 `OFFSET`

在许多情况下，我们只关心输出表中的特定数量的行（例如，只想找出表中的前两条龙）。`LIMIT` 关键字用于将输出限制为指定的行数，它的作用类似于 `pandas` 中的 `.head()`。

```python
%%sql
SELECT *
FROM Dragon
LIMIT 2;
```

```
Running query in 'duck'
+--------+------+------+
|  name  | year | cute |
+--------+------+------+
| hiccup | 2010 |  10  |
| drogon | 2011 | -100 |
+--------+------+------+
```

`OFFSET` 关键字指明了 `LIMIT` 应当从哪个索引位置开始。换句话说，我们可以用 `OFFSET` 将 `LIMIT` 的起始位置向后移动指定的行数。例如，我们可能只关心表中第 2 和第 3 条龙。

```python
%%sql
SELECT *
FROM Dragon
LIMIT 2
OFFSET 1;
```

```
Running query in 'duck'
+----------+------+------+
|   name   | year | cute |
+----------+------+------+
|  drogon  | 2011 | -100 |
| dragon 2 | 2019 |  0   |
+----------+------+------+
```

掌握了这些关键字后，让我们更新一下 SQL 语句的书写顺序。记住：*每一条* SQL 查询都必须按此顺序列出子句。

SELECT <column expression list>
    FROM <table>
    [WHERE <predicate>]
    [ORDER BY <column list>]
    [LIMIT <number of rows>]
    [OFFSET <number of rows>];

### 对数据集抽样

我们可以使用 `RANDOM` 或 `SAMPLE` 来获取数据集的样本。`RANDOM` 关键字会将整张表随机化（随机打乱行的顺序）。在下面的例子中，我们先随机打乱顺序，然后按要求返回前两行。

```python
%%sql
SELECT * 
FROM Dragon
ORDER BY RANDOM()
LIMIT 2;
```

```
Running query in 'duck'
+--------+------+------+
|  name  | year | cute |
+--------+------+------+
| smaug  | 2011 | None |
| hiccup | 2010 |  10  |
+--------+------+------+
```

而 `SAMPLE` 关键字则使用随机种子从表中随机抽取样本，它比用 `RANDOM` 对整张表排序更高效。在下面的例子中，我们从表中随机抽取两个样本，其中的 `REPEATABLE` 关键字在这里用作随机种子，从而确保每次运行这段代码时都抽取到相同的行。

```python
%%sql
SELECT *
FROM Dragon USING SAMPLE reservoir(2 ROWS) REPEATABLE (100);
```

```
Running query in 'duck'
+--------+------+------+
|  name  | year | cute |
+--------+------+------+
| drogon | 2011 | -100 |
| smaug  | 2011 | None |
+--------+------+------+
```

## 小结

让我们总结一下目前学到的内容。我们知道 `SELECT` 和 `FROM` 是任何 SQL 查询的基本构建块。我们可以在这两个关键字的基础上添加附加子句，以进一步筛选和整理输出表中的数据。

我们在查询中包含的所有子句都必须遵循严格的顺序：

SELECT <column list>
    FROM <table>
    [WHERE <predicate>]
    [ORDER BY <column list>]
    [LIMIT <number of rows>]
    [OFFSET <number of rows>]

这里，方括号 `[ ]` 中的任何子句都是可选的——只有当它与我们要执行的表操作相关时才需要使用。另外注意，按照惯例，我们在 SQL 语句中使用**全大写**表示关键字，并使用**换行**来让代码更易读。
