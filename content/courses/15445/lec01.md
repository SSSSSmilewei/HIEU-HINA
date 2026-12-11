# 第 1 讲：关系模型与现代 SQL

> 本页讲义由海纳协会依据 CMU 15-445 数据库系统导论官方课程讲义（Lecture Notes，Andy Pavlo 等著）整理编写，中英文逐段对照；如有出入以官方原文为准。官方讲义版权归 CMU 数据库组，整理与中文译文 © 海纳协会。本页是非官方讲义，仅供本校师生内部非商业学习交流使用，不得对外转载。

数据库（database）无处不在：手机里的通讯录、银行的核心系统、音乐流媒体平台的后台，绝大多数计算机应用的核心都是数据库。本讲回答两个基础问题：数据如何用统一而抽象的方式描述与组织（关系模型），以及我们用什么语言去查询和修改这些数据（SQL）。学完本讲，你应当能读懂一条中等复杂度的 SQL 查询，并说出它背后的形式化基础。

## 1.1 数据库与数据库管理系统

数据库是一个有组织、相互关联的数据集合，用来对真实世界的某个方面建模——例如一个班级的学生，或一家数字音乐商店。数据库是大多数计算机应用的核心组成部分。

人们常把「数据库」与「数据库管理系统」（database management system，DBMS）混为一谈。MySQL、Oracle、MongoDB、Snowflake 这些产品都是 DBMS 而不是数据库本身：DBMS 是管理数据库的软件。两者的关系，大致相当于「文件」与「文件系统」的关系。

DBMS 是让应用程序能在数据库中存储和分析信息的软件。通用 DBMS 的设计目标是依据某种数据模型，支持数据库的定义、创建、查询、更新与管理。数据模型（data model）是描述数据库中数据的一组概念，常见的有：

- 关系模型（Relational）：最主流，本课程的主角。
- NoSQL 一族：键/值、文档、图、宽列等。
- 数组/矩阵/向量：面向机器学习与向量检索。

模式（schema）是基于某个数据模型、对一个特定数据集合的描述，规定了这份数据的结构。没有模式，磁盘上就只是一堆没有任何含义的比特。

## 1.2 平面文件的困境

为什么需要专门的 DBMS？设想我们经营一家类似 Spotify 的数字音乐商店，数据库里有两个实体（entity）：艺术家 Artist 与专辑 Album，每个实体各存成一个逗号分隔值（CSV）文件，由应用程序自己解析：记录之间用换行分隔，记录内的属性用逗号分隔。艺术家的属性是 (name, year, country)，文件内容形如：

```csv
"Wu-Tang Clan", 1992, "USA"
"Notorious BIG", 1992, "USA"
"GZA", 1990, "USA"
```

用平面文件当数据库，一旦数据量、并发与可靠性要求上来了，就会暴露三大类问题：

- **数据完整性**：怎么保证每条专辑记录里的艺术家信息一致？有人把专辑年份改成非法字符串怎么办？一张专辑有多个艺术家怎么办？删掉一个还有专辑在售的艺术家会怎样？
- **实现**：怎么快速找到某条记录？第二个应用想复用同一份数据、而且跑在另一台机器上怎么办？两个线程同时写同一个文件怎么办？
- **持久性**：程序正在更新一条记录时机器崩溃怎么办？想把数据库复制到多台机器上以保证高可用怎么办？

这些问题并非无解，但每个应用都得把解法重新实现一遍。把解法统一起来做进一个系统，这个系统就是 DBMS。接下来看 DBMS 里最重要的数据模型：关系模型。

## 1.3 关系模型

早期的 DBMS 很难构建也很难维护，因为逻辑层与物理层紧紧耦合。逻辑层描述数据库里有哪些实体和属性；物理层描述这些实体和属性实际怎么存。早期系统的物理层直接写死在应用代码里，管理员想改存储方式，就得把所有应用代码改一遍。更糟的是，部署数据库之前程序员就得大致知道应用将来会跑什么查询：要支持等值查找（给一个键找相等的值），逻辑上该用哈希表；后来又要跑范围扫描（找键落在某个区间内的所有值），哈希表就不行了，得换成树——每次需求变化都可能推翻整个存储设计。

1969 年，IBM 研究院的数学家 Ted Codd 提出关系模型（relational model）来摆脱这种维护开销。它有三个关键想法：

- 用简单的数据结构（关系）来存储数据库。
- 物理存储方式交给 DBMS 的实现自行决定。
- 通过高级语言访问数据，最优执行策略由 DBMS 自己寻找。

关系模型定义了三个概念：

- 结构（Structure）：定义关系及其内容，与物理表示无关。
- 完整性（Integrity）：保证数据库内容满足特定约束。
- 操作（Manipulation）：访问与修改数据库内容的编程接口。

这套抽象带来一个重要性质：数据独立性（data independence）。应用被隔离在低层数据表示之外，只操心高层逻辑；DBMS 则可以按运行环境、数据库内容与工作负载来优化数据布局，当这些因素变化时还能重新优化。

关系（relation）是一个无序集合，刻画实体属性之间的关联。正因为关系无序，DBMS 想怎么存都行——按序、按哈希、按列都合法，这留下了优化空间。关系中允许出现重复元素。

元组（tuple）是关系中一组属性值，每个属性取值于自己的域（domain）。过去要求值必须是原子的（标量），如今也可以是列表甚至嵌套结构。每个属性还可以取特殊值 NULL，表示该属性在这个元组上未定义。有 $n$ 个属性的关系称为 $n$ 元关系（n-ary relation）；本课程中「关系」与「表」同义，$n$ 元关系就是一张 $n$ 列的表。

### 1.3.1 键与约束

主键（primary key）唯一标识表中的一个元组。有些 DBMS 在你没有定义主键时会自动生成内部主键；不少系统支持自动生成键，省得应用手工递增；但在部分 DBMS 中，显式声明主键仍是必须的。

外键（foreign key）指定一个关系的属性映射到另一个关系中的元组，通常指向另一张表的主键。例如选课表 `enrolled` 的 `sid` 指向学生表 `student` 的主键，就能保证「选课的一定是真实存在的学生」。

约束（constraint）是用户定义、任何数据库实例都必须满足的条件。最常见的是唯一键约束与引用（外键）约束。

### 1.3.2 模式与实例

模式（schema）是数据库的逻辑设计，变化很慢；实例（instance）是某个时刻数据库里的实际数据，变化频繁。可以类比：模式相当于变量的类型，实例相当于变量此刻的取值。下表是关系 `Artist(name, year, country)` 的模式与它某一时刻的一个实例：

| name | year | country |
| --- | --- | --- |
| Wu-Tang Clan | 1992 | USA |
| Notorious BIG | 1992 | USA |
| GZA | 1990 | USA |

## 1.4 操作语言：过程式与声明式

数据操纵语言（Data Manipulation Language，DML）是从数据库里存取信息的方法，分两类：

- 过程式（procedural）：查询指定 DBMS 该用什么（高层）策略找结果。比如「用 for 循环扫全表、数一数有多少条记录」。
- 非过程式，也叫声明式（declarative）：查询只说明想要什么数据，不说明怎么找。比如 `SELECT COUNT(*) FROM artist;`，数记录的策略交给 DBMS。

关系代数是过程式的；SQL 是声明式的。

## 1.5 关系代数

关系代数（relational algebra）是检索和操作关系中元组的一组基本运算。每个算子接收一个或两个关系作为输入，输出一个新的关系。把算子链起来（通常组织成树或有向无环图），就能表达复杂的查询。下面介绍最常用的算子；例子基于关系 $R(a\_id, b\_id)$ 与 $S(a\_id, b\_id)$。

### 1.5.1 选择 σ

选择（selection）接收一个关系，输出其中满足选择谓词的元组子集。谓词像过滤器，多个谓词可以用「与」「或」组合。记号是 $\sigma_{predicate}(R)$，例如 $\sigma_{a\_id=\text{'a2'}}(R)$ 对应的 SQL 是：

```sql
SELECT * FROM R WHERE a_id = 'a2';
```

### 1.5.2 投影 π

投影（projection）接收一个关系，输出只包含指定属性的元组，还可以重排属性顺序、对值做运算。记号是 $\pi_{A_1,A_2,\dots,A_n}(R)$。例如 $\pi_{b\_id-100,\;a\_id}\bigl(\sigma_{a\_id=\text{'a2'}}(R)\bigr)$ 先过滤、再取列并做运算：

```sql
SELECT b_id-100, a_id FROM R WHERE a_id = 'a2';
```

### 1.5.3 并与差

并（union）$\cup$ 接收两个关系，输出至少出现在一个输入关系中的所有元组；差（difference）$-$ 输出出现在第一个而不在第二个关系中的元组。两个输入关系的属性必须完全相同。

```sql
(SELECT * FROM R) UNION ALL (SELECT * FROM S);
(SELECT * FROM R) EXCEPT (SELECT * FROM S);
```

### 1.5.4 连接 ⋈

连接（join）接收两个关系，输出所有满足以下条件的元组组合：对于两个关系同名的共享属性，参与组合的两个元组在该属性上取值相同。记号是 $R \bowtie S$。

```sql
SELECT * FROM R JOIN S USING (attribute1, attribute2);
```

值得观察的是：关系代数不仅定义了运算，还定义了运算的执行顺序。同一个结果可以有不同的算子排列，比如下面两式：

$$\sigma_{b\_id=102}(R \bowtie S)\;,\qquad R \bowtie \bigl(\sigma_{b\_id=102}(S)\bigr)$$

两式结果永远相同，但若 $S$ 有十亿元组而满足条件的只有一个，先选择再连接的写法会快得多。与其手工安排执行步骤，不如只描述想要的高层结果，让 DBMS 去决定怎么算——这正是 SQL 的思路，也是关系模型第三条想法的落地。

## 1.6 SQL 概览

SQL 是关系数据库的声明式查询语言，1970 年代诞生于 IBM 的 System R 项目，最初叫 SEQUEL（Structured English Query Language），1980 年代改名为 SQL（Structured Query Language）。SQL 不是一门死语言，每隔几年标准就扩充新特性；SQL-92 是一个 DBMS 宣称「支持 SQL」的最低门槛，各厂商在标准之上都有私有扩展。主要版本节点有：

- SQL:1999：正则表达式、触发器。
- SQL:2003：XML、窗口函数、序列。
- SQL:2008：截断（TRUNCATE）、精细排序。
- SQL:2011：时态数据库、流水线 DML。
- SQL:2016：JSON、多态表。
- SQL:2023：属性图查询、多维数组。

一条重要差异：关系代数基于集合（无序、无重复），而 SQL 基于包（bag：无序、允许重复）。SQL 由几类命令组成：

- 数据操纵语言（DML）：`SELECT`、`INSERT`、`UPDATE`、`DELETE`。
- 数据定义语言（DDL）：表、索引、视图等对象的结构定义。
- 数据控制语言（DCL）：安全性与访问控制。

### 1.6.1 示例数据库

本讲后面的 SQL 例子都基于下面这个学生选课数据库：

```sql
CREATE TABLE student (
   sid INT PRIMARY KEY,
   name VARCHAR(16),
   login VARCHAR(32) UNIQUE,
   age SMALLINT,
   gpa FLOAT
);

CREATE TABLE course (
   cid VARCHAR(32) PRIMARY KEY,
   name VARCHAR(32) NOT NULL
);

CREATE TABLE enrolled (
   sid INT REFERENCES student (sid),
   cid VARCHAR(32) REFERENCES course (cid),
   grade CHAR(1)
);
```

## 1.7 连接

内连接（INNER JOIN，`JOIN` 默认即内连接）只保留两表中连接条件成立的行；`ON` 写连接条件，`AS` 给表起别名，别名在整条查询里当表名用：

```sql
SELECT s.name, e.grade
  FROM student AS s
  JOIN enrolled AS e ON e.sid = s.sid
 WHERE e.cid = '15-445';
```

外连接（OUTER JOIN）把配不上对的行也留下：左外连接（LEFT OUTER JOIN）保留左表的全部行，右表没有配对时右表的列补 NULL；右外连接对称地保留右表；全外连接两边都保留。典型用法是「反查」，比如找出没有选修任何课程的学生——左连接之后筛右表键为空的行：

```sql
SELECT s.name
  FROM student AS s
  LEFT OUTER JOIN enrolled AS e ON e.sid = s.sid
 WHERE e.sid IS NULL;
```

## 1.8 聚合、GROUP BY 与 HAVING

聚合函数（aggregation function）把一个包的元组作为输入，产生一个标量作为输出。聚合函数（几乎）只能用在 SELECT 的输出列表里。常用的有：

- `AVG(col)`：该列的平均值。
- `MIN(col)` / `MAX(col)`：该列的最小值 / 最大值。
- `SUM(col)`：该列的总和。
- `COUNT(col)`：该列的计数；`COUNT(*)` 统计所有行。

先记两条字符串规则：SQL 标准里字符串大小写敏感，且只用单引号。`LIKE` 做模式匹配：`%` 匹配任意子串（含空串），`_` 匹配任意单个字符，所以 `'%@cs'` 匹配所有以 `@cs` 结尾的登录名。统计满足条件的行数时，`COUNT(*)`、`COUNT(login)`、`COUNT(1)` 三种写法等价；部分聚合（如 `COUNT`、`SUM`、`AVG`）还支持 `DISTINCT`，只统计不重复的值：

```sql
SELECT COUNT(DISTINCT login)
  FROM student WHERE login LIKE '%@cs';
```

一条 SELECT 语句可以包含多个聚合函数。规则是：SELECT 输出列表里不落在聚合函数里的列，必须出现在 GROUP BY 子句中，否则该列的取值无定义。比如按课程分组求学生的平均绩点：

```sql
SELECT AVG(s.gpa), e.cid
  FROM enrolled AS e JOIN student AS s
    ON e.sid = s.sid
 GROUP BY e.cid;
```

HAVING 子句基于聚合计算的结果过滤分组，相当于作用于 GROUP BY 的 WHERE。下面的查询只保留平均绩点高于 3.9 的课程（不少系统允许在 HAVING 里引用输出别名如 `avg_gpa`，但这不是标准写法，标准要求把聚合表达式原样重复一遍）：

```sql
SELECT AVG(s.gpa), e.cid
  FROM enrolled AS e, student AS s
 WHERE e.sid = s.sid
 GROUP BY e.cid
HAVING AVG(s.gpa) > 3.9;
```

做个小计算。设连接后参与分组的数据只有三行：('15-445', 3.0)、('15-445', 3.8)、('15-721', 4.0)（课程号，绩点）。分组后 15-445 组的平均绩点是 $(3.0+3.8)\div 2=3.4$，15-721 组是 $4.0$；经 `HAVING AVG(s.gpa) > 3.9` 过滤，只剩 15-721 一行。

## 1.9 排序与限制输出

关系模型不保证顺序，所以查询结果天然无序；要排序必须用 `ORDER BY`（默认升序 `ASC`，可指定 `DESC`，多个排序键可以破平），限制条数用 `LIMIT`，跳过前若干条用 `OFFSET`。若不带 `ORDER BY` 直接 `LIMIT`，每次执行可能返回不同的行：

```sql
SELECT sid, grade FROM enrolled WHERE cid = '15-721'
 ORDER BY grade DESC, sid ASC
 LIMIT 20 OFFSET 10;
```

## 1.10 窗口函数

窗口函数（window function）在一组彼此相关的元组上做「滑动」计算。它像聚合，但不把元组折叠成一行：每个元组都保留在输出里，同时多出一列函数值。概念上的执行过程是：

1. 把表分区（partition）。
2. 每个分区排序（如果 OVER 里有 `ORDER BY`）。
3. 为每行生成一个横跨多行的窗口。
4. 对每个窗口算出输出值。

`OVER` 子句指定怎样分组，`PARTITION BY` 指定分区键。窗口函数可以是任意聚合函数，另有专用函数：`ROW_NUMBER()` 返回当前行在分区内的序号，`RANK()` 返回当前行的名次。给每门课的选课记录编号：

```sql
SELECT cid, sid, ROW_NUMBER() OVER (PARTITION BY cid)
  FROM enrolled ORDER BY cid;
```

要点：`RANK` 在窗口排序之后计算，同值同名次、后面的名次会跳号；`ROW_NUMBER` 在排序前编号，永远连续。例：某列排序后依次为 A、A、B，`ROW_NUMBER` 依次是 1、2、3，而 `RANK` 依次是 1、1、3。官方讲义用它找「每门课成绩第二高的学生」：成绩是字母 A、B、C（A 最高），所以按升序排，名次为 2 的行即所求：

```sql
SELECT * FROM (
  SELECT *, RANK() OVER (PARTITION BY cid
           ORDER BY grade ASC) AS rank
    FROM enrolled) AS ranking
WHERE ranking.rank = 2;
```

## 1.11 公用表表达式

公用表表达式（Common Table Expression，CTE）是写复杂查询的又一种手段：`WITH` 子句把内层查询的输出绑定成一张临时表，作用域仅限本条查询。最小的例子：

```sql
WITH cteName AS (
    SELECT 1
)
SELECT * FROM cteName;
```

可以在 `AS` 前给输出列绑定名字，一条查询里也可以声明多个 CTE：

```sql
WITH cte1 (col1) AS (SELECT 1), cte2 (col2) AS (SELECT 2)
SELECT col1 + col2 FROM cte1, cte2;
```

在 `WITH` 后加 `RECURSIVE` 关键字，CTE 就能引用自身，从而在 SQL 里实现递归——理论上 SQL 由此图灵完备。下面这条查询输出 1 到 10：

```sql
WITH RECURSIVE cteSource (counter) AS (
    ( SELECT 1 )
    UNION
    ( SELECT counter + 1 FROM cteSource
       WHERE counter < 10 )
)
SELECT * FROM cteSource;
```

## 1.12 视图

视图（view）是一个命名的查询，当成虚拟表用：`CREATE VIEW` 给一条 `SELECT` 起名字，之后的查询里直接拿这个名字当表写。视图本身不单独存数据，每次用到时由 DBMS 动态展开成定义；典型用途是简化常用查询、向不同权限的用户只暴露部分列：

```sql
CREATE VIEW csStudents AS
SELECT sid, name, gpa
  FROM student WHERE login LIKE '%@cs';

SELECT name FROM csStudents WHERE gpa > 3.5;
```

部分系统还支持物化视图（materialized view）：把查询结果真正存下来，读取更快，但需要额外的更新维护策略。

## 1.13 触发器

触发器（trigger）让数据库在特定事件发生时自动执行一段动作：事件通常是某张表上的 `INSERT`、`UPDATE` 或 `DELETE`，时机可取事前（BEFORE）或事后（AFTER），粒度可以是语句级或行级。SQL:1999 把触发器纳入标准。常见用途是维护复杂约束、记审计日志。各系统的触发器语法差异较大，下面是一个示意性的例子——每次成绩被修改，就往日志表里插一条记录：

```sql
CREATE TRIGGER log_grade_change
AFTER UPDATE OF grade ON enrolled
REFERENCING NEW ROW AS new_row
FOR EACH ROW
INSERT INTO grade_log (sid, cid, grade)
VALUES (new_row.sid, new_row.cid, new_row.grade);
```

## 1.14 事务与 ACID

事务（transaction）是数据库操作的一个执行单元，也是 DBMS 保证正确性的基本粒度。教科书式的四条性质合称 ACID：

- 原子性（Atomicity）：事务的全部操作要么都生效，要么都不生效。
- 一致性（Consistency）：事务执行前后，数据库都满足全部完整性约束。
- 隔离性（Isolation）：并发执行的事务互不干扰，效果如同串行执行。
- 持久性（Durability）：事务提交后，其影响在断电、崩溃之后仍然保留。

四个词各自的准确含义、以及 DBMS 用什么机制保证它们，是本课程后半部分的主题；本讲先记住这四个词，细节留到第 10 讲。

## 1.15 小结

- 关系模型用关系、元组、属性、键描述数据的逻辑结构，把物理存储完全交给 DBMS，换来数据独立性与优化空间。
- 关系代数给出选择、投影、并、差、连接等基本算子，是 SQL 的形式化骨架，但它把执行顺序写死了；SQL 是声明式的，把执行计划留给 DBMS。
- 聚合与 GROUP BY/HAVING、窗口函数、CTE、视图、触发器让单条 SQL 能表达相当复杂的逻辑。
