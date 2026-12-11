> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写：markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。

> **note — 学习成果**
> * 识别需要使用“更强大”工具来操作数据的情况
> * 使用 `SELECT`、`FROM`、`WHERE`、`ORDER BY`、`LIMIT` 和 `OFFSET` 编写基本的 SQL 查询
> * 使用 `GROUP BY` 执行聚合操作

到目前为止，在课程中，我们已经走完了整个数据科学生命周期：我们学会了如何加载和探索一个数据集，提出问题，并使用预测和推断的工具来得出答案。在学期剩下的几周里，我们将对数据科学生命周期进行第二次通读，这次使用一组不同的工具、理念和抽象。

## 数据库

考虑到这一点，让我们回到数据科学生命周期的起点。我们首先通过查看 `pandas` 库开始数据分析工作，该库为我们提供了强大的工具来操作主要存储在 CSV 文件中的表格数据。CSV 在分析相对较小的数据集（小于 10GB）时效果很好，这些数据集是静态的、不变的，并且不需要在多个用户之间共享。然而，在研究和工业领域，数据科学家经常需要访问庞大的数据体，这些数据无法以 CSV 格式轻松存储。与 CSV 协作时也可能很棘手——现实世界中的数据科学家可能会遇到多个用户试图进行修改或更严重的安全问题时无法访问数据的情况。

一个 **数据库** 是一个大型、有组织的、收集在一起的数据集合。数据库由 **数据库管理系统（DBMS）** 管理，DBMS 是软件系统，用于 **存储**、**管理** 和 **促进访问** 一个或多个数据库。数据库帮助缓解使用 CSV 进行数据存储时出现的许多问题：它们提供可靠的存储，可以在系统崩溃或磁盘故障后幸存下来，优化计算不适合内存的数据，并包含特殊的数据结构来提高性能。从数据管理的角度来看，使用数据库而不是 CSV 提供了进一步的益处。DBMS 可以应用设置来配置数据如何组织，阻止某些数据异常（例如，强制非负权重或年龄），并确定谁有权访问数据。它还可以确保安全的并发操作，其中多个用户读取和写入数据库不会导致致命错误。下面，您可以看到不同类型的数据存储和管理架构的功能。在数据科学中，常见的大规模 DBMS 系统包括 Google BigQuery、Amazon Redshift、Snowflake、Databricks、Microsoft SQL Server 等。要了解更多信息，请考虑学习 [Data 101](https://www.data101.org/sp24/)！

> **image — images/data_storage.png**
> :width: 700 
> :alt: 图形解释了不同种类的存储方式、它们的属性，以及你如何与之交互。

正如您可能猜到的，我们不能使用通常的 `pandas` 方法来处理数据库中的数据。相反，我们将转向结构化查询语言。

## SQL 入门

**结构化查询语言**，或**SQL**（通常发音为“sequel”，尽管这是[激烈辩论](https://patorjk.com/blog/2012/01/26/pronouncing-sql-s-q-l-or-sequel/)的主题），是一种专为与数据库通信而设计的特殊编程语言，它是处理数据的**主导语言和技术**。你可能在 CS 61A 或 Data C88C 等课程中遇到过它，并且未来也会遇到。它是**表格的语言**：所有输入和输出都是表格。与 Python 不同，它是一种**声明式编程语言**——这意味着你不必编写完成任务所需的精确逻辑，SQL 代码会“声明”所需最终输出的内容，并让程序自行确定要实现的逻辑。这种逻辑取决于 SQL 代码本身或它运行的系统（即 [MongoDB](https://www.mongodb.com/)、[SQLite](https://www.sqlite.org/)、[DuckDB](https://duckdb.org/) 等）。大多数系统不遵循标准，你所使用的每个系统都会有所不同。

对于 Data 100，我们使用**SQLite**或**DuckDB**。SQLite 是一个易于使用的库，使用简化版的 SQL 允许用户直接操作数据库文件或内存数据库。它通常用于为移动设备上的小型应用存储数据，并针对简单数据任务的简便性和速度进行了优化。DuckDB 是一个易于使用的库，让你能够直接操作数据库文件、表格格式的文件集合（例如 CSV）或内存中的 `pandas` `DataFrame`，使用**更完整的 SQL 版本**。它针对高级数据分析任务的简便性和速度进行了优化，并且越来越受欢迎于处理大型数据集的数据分析任务。

有必要重申，SQL 是一种与 Python 完全不同的语言。然而，Python **确实**有特殊的引擎，允许我们在 Jupyter 笔记本中运行 SQL 代码。尽管这通常不是在教育环境之外使用 SQL 的方式，但我们将使用这种工作流来展示如何使用本学期已经使用过的工具构建 SQL 查询。你将在即将到来的实验和作业中学习如何在 Jupyter 中运行 SQL 查询。

下面的语法对你来说可能会显得陌生；暂时只需专注于理解显示的输出。我们稍后会澄清 SQL 代码。

首先，我们将查看名为 `example_duck.db` 的数据库，并使用 DuckDB 连接到它。

> **dropdown — 点击查看代码**

> ```python
> # 加载 SQL Alchemy Python 库和 DuckDB
> import sqlalchemy
> import duckdb`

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
%sql duckdb:///data/example_duck.db --alias duck
```

```
Connecting to 'duck'
```

Now that we’re connected, let’s make some queries! Note that SQL statements are terminated with semicolons, and a SQL query is a SQL statement that returns data.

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

Thanks to the `pandas` magic, the resulting return data is displayed in a format almost identical to our `pandas` tables but without an index.

## Tables and Schema
> **image — images/sql_terminology.png**
> :width: 700px" 
> :alt: Example of a returned table. Annotated are the column labels titled 'Column or Attribute or Field.' And the rows are annotated as 'Row or Record or Tuple'


Looking at the `Dragon` table above, we can see that it contains contains three columns. The first of these, `"name"`, contains text data. The `"year"` column contains integer data, with the constraint that year values must be greater than or equal to 2000. The final column, `"cute"`, contains integer data with no restrictions on allowable values.

Now, let's look at the **schema** of our database. A schema describes the logical structure of a table. Whenever a new table is created, the creator must declare its schema.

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

The summary above displays information about the database; it contains three tables named `Dragon`, `Dish`, and `Scene`. The rightmost column above lists the command that was used to construct each table. 

Let's look more closely at the command used to create the `Dragon` table (the second entry above). 

    CREATE TABLE Dragon (name TEXT PRIMARY KEY,
                         year INTEGER CHECK (year >= 2000),
                         cute INTEGER)

The statement `CREATE TABLE` is used to specify the **schema** of the table – a description of what logic is used to organize the table. Schema follows a set format:

* `ColName`: the name of a column
* `DataType`: the type of data to be stored in a column. Some of the most common SQL data types are:

  * `INT` (integers)
  * `FLOAT` (floating point numbers)
  * `VARCHAR` (strings of text, also called `TEXT`)
  * `BLOB` (arbitrary data, such as audio/video files)
  * `DATETIME` (a date and time)
* `Constraint`: some restriction on the data to be stored in the column. Common constraints are:
  * `CHECK` (data must obey a certain condition)
  * `PRIMARY KEY` (designate a column as the table's primary key)
  * `NOT NULL` (data cannot be null)
  * `DEFAULT` (a default fill value if no specific entry is given)

Note that different implementations of SQL (e.g., [DuckDB](https://duckdb.org/docs/sql/data_types/overview.html), [SQLite](https://www.sqlite.org/datatype3.html), [MySQL](https://dev.mysql.com/doc/refman/8.0/en/data-types.html)) will support different types. In Data 100, we'll primarily use DuckDB.

Database tables (also referred to as **relations**) are structured much like `DataFrame`s in `pandas`. Each row, sometimes called a **tuple**, represents a single record in the dataset. Each column, sometimes called an **attribute** or **field**, describes some feature of the record. 

### Primary Keys
The **primary key** is a set of column(s) that uniquely identify each record in the table. In the `Dragon` table, the `"name"` column is its primary key that *uniquely* identifies each entry in the table. Because `"name"` is the primary key of the table, no two entries in the table can have the same name – a given value of `"name"` is unique to each dragon. Primary keys are used to **ensure data integrity** and **to optimize data access**.

### Foreign Keys
A **foreign key** is a column or set of columns that references a *primary key in another table*. A foreign key constraint ensures that a primary key exists in the referenced table. For example, let's say we have 2 tables, `student` and `assignment`, with the following schemas: 

    CREATE TABLE student (
        student_id INTEGER PRIMARY KEY,
        name VARCHAR,
        email VARCHAR
    );

    CREATE TABLE assignment (
        assignment_id INTEGER PRIMARY KEY,
        description VARCHAR
    );

Note that each table has a primary key that uniquely identifies each student and assignment.

Say we want to create the table `grade` to store the score each student got on each assignment. Naturally, this will depend on the information in `student` and `assignment`; we should not be saving the grade for a nonexisistent student nor a nonexisistent assignment. Hence, we can create the columns `student_id` and `assignment_id` that reference foreign tables `student` and `assignment`, respectively. This way, we ensure that the data in `grade` is always up-to-date with the other tables.  

    CREATE TABLE grade (
        student_id INTEGER,
        assignment_id INTEGER,
        score REAL,
        FOREIGN KEY (student_id) REFERENCES student(student_id),
        FOREIGN KEY (assignment_id) REFERENCES assignment(assignment_id)
    );

## Basic Queries
To extract and manipulate data stored in a SQL table, we will need to familiarize ourselves with the syntax to write pieces of SQL code, which we call **queries**. 

### `SELECT`ing From Tables

The basic unit of a SQL query is the `SELECT` statement. `SELECT` specifies what columns we would like to extract from a given table. We use `FROM` to tell SQL the table from which we want to `SELECT` our data.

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

In SQL, `*` means "everything." The query above grabs *all* the columns in `Dragon` and displays them in the outputted table. We can also specify a specific subset of columns to be `SELECT`ed. Notice that the outputted columns appear in the order they were `SELECT`ed.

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

**Every** SQL query must include both a `SELECT` and `FROM` statement. Intuitively, this makes sense — we know that we'll want to extract some piece of information from the table; to do so, we also need to indicate what table we want to consider. 

It is important to note that SQL enforces a strict "order of operations" — SQL clauses must *always* follow the same sequence. For example, the `SELECT` statement must always precede `FROM`. This means that any SQL query will follow the same structure. 

    SELECT <column list>
    FROM <table>
    [additional clauses]
    
The additional clauses we use depend on the specific task we're trying to achieve. We may refine our query to filter on a certain condition, aggregate a particular column, or join several tables together. We will spend the rest of this note outlining some useful clauses to build up our understanding of the order of operations.

#### SQL Style Conventions
And just like that, we've already written two SQL queries. There are a few things to note in the queries above. Firstly, notice that every "verb" is written in uppercase. It is convention to write SQL operations in capital letters, but your code will run just fine even if you choose to keep things in lowercase. Second, the query above separates each statement with a new line. SQL queries are not impacted by whitespace within the query; this means that SQL code is typically written with a new line after each statement to make things more readable. The semicolon (`;`) indicates the end of a query. There are some "flavors" of SQL in which a query will not run if no semicolon is present; however, in Data 100, the SQL version we will use works with or without an ending semicolon. Queries in these notes will end with semicolons to build up good habits.

#### Aliasing with `AS`
The `AS` keyword allows us to give a column a new name (called an **alias**) after it has been `SELECT`ed. The general syntax is:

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

#### Uniqueness with `DISTINCT`
To `SELECT` only the *unique* values in a column, we use the `DISTINCT` keyword. This will cause any any duplicate entries in a column to be removed. If we want to find only the unique years in `Dragon`, without any repeats, we would write:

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

### Applying `WHERE` Conditions

The `WHERE` keyword is used to select only some rows of a table, filtered on a given Boolean condition.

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

We can add complexity to the `WHERE` condition using the keywords `AND`, `OR`, and `NOT`, much like we would in Python.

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

To spare ourselves needing to write complicated logical expressions by combining several conditions, we can also filter for entries that are `IN` a specified list of values. This is similar to the use of `in` or `.isin` in Python.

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

#### Strings in SQL
In `Python`, there is no distinction between double `""` and single quotes `''`. SQL, on the other hand, distinguishes double quotes `""` as *column names* and single quotes `''` as *strings*. For example, we can make the call
  
    SELECT "birth weight"
    FROM patient
    WHERE "first name" = 'Joey'

to select the column `"birth weight"` from the `patient` table and only select rows where the column `"first name"` is equal to `'Joey'`.

#### `WHERE` WITH `NULL` Values

You may have noticed earlier that our table actually has a missing value. In SQL, missing data is given the special value `NULL`. `NULL` behaves in a fundamentally different way to other data types. We can't use the typical operators (=, >, and <) on `NULL` values (in fact, `NULL == NULL` returns `False`!). Instead, we check to see if a value `IS` or `IS NOT` `NULL`.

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

### Sorting and Restricting Output

#### Sorting with  `ORDER BY`
What if we want the output table to appear in a certain order? The `ORDER BY` keyword behaves similarly to `.sort_values()` in `pandas`.

```python
%%sql
SELECT *
FROM Dragon
ORDER BY cute;
```

By default, `ORDER BY` will display results in ascending order (`ASC`) with the lowest values at the top of the table. To sort in descending order, we use the `DESC` keyword after specifying the column to be used for ordering.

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

We can also tell SQL to `ORDER BY` two columns at once. This will sort the table by the first listed column, then use the values in the second listed column to break any ties.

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

Note that in this example, `year` is sorted in ascending order and `cute` in descending order. If you want `year` to be ordered in descending order as well, you need to specify `year DESC, cute DESC;`.

#### `LIMIT` vs. `OFFSET`
In many instances, we are only concerned with a certain number of rows in the output table (for example, wanting to find the first two dragons in the table). The `LIMIT` keyword restricts the output to a specified number of rows. It serves a function similar to that of `.head()` in `pandas`.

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

The `OFFSET` keyword indicates the index at which `LIMIT` should start. In other words, we can use `OFFSET` to shift where the `LIMIT`ing begins by a specified number of rows. For example, we might care about the dragons that are at positions 2 and 3 in the table.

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

With these keywords in hand, let's update our SQL order of operations. Remember: *every* SQL query must list clauses in this order. 

    SELECT <column expression list>
    FROM <table>
    [WHERE <predicate>]
    [ORDER BY <column list>]
    [LIMIT <number of rows>]
    [OFFSET <number of rows>];

### Sampling the Dataset
We can use `RANDOM` or `SAMPLE` to get a sample of the dataset. The `RANDOM` keyword randomizes the entire table (reordering rows randomly). In the example below, we randomize and returns the first two rows as requested.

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

The `SAMPLE` keyword instead uses a seed to randomly draw samples from the table, and it's more efficient than ordering the entire table using `RANDOM`. In the example below, we randomly draw two samples from the table, and the `REPEATABLE` keyword is used here as a seed so that the same rows are drawn each time we run this.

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

## Summary
Let's summarize what we've learned so far. We know that `SELECT` and `FROM` are the fundamental building blocks of any SQL query. We can augment these two keywords with additional clauses to refine the data in our output table. 

Any clauses that we include must follow a strict ordering within the query:

    SELECT <column list>
    FROM <table>
    [WHERE <predicate>]
    [ORDER BY <column list>]
    [LIMIT <number of rows>]
    [OFFSET <number of rows>]
    
Here, any clause contained in square brackets `[ ]` is optional —— we only need to use the keyword if it is relevant to the table operation we want to perform. Also note that by convention, we use **all caps** for keywords in SQL statements and use **newlines** to make code more readable.
