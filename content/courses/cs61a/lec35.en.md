# Lecture 35: Databases

> These notes were compiled by 海纳协会 (HINAA) from the official slides "Databases"; they are not a translation of the official notes. Section 4.3 of the textbook Composing Programs covers SELECT queries, but does not cover this lecture's topics of creating tables, modifying tables, and accessing a database from Python.

## Warm-Up: Two Ways to Find Remakes

The table `titles(title, year)` contains movie titles and release years. Find the movies that share a title and were released in different years (remakes), listing the title, the earlier year, and the later year.

**Approach one: join the table with itself.**

```sql
SELECT old.title, old.year AS first, new.year AS second
  FROM titles AS old JOIN titles AS new
    ON old.title = new.title AND old.year < new.year;
```

**Approach two: aggregation, no join.**

```sql
SELECT title, MIN(year) AS first, MAX(year) AS second
  FROM titles
  GROUP BY title
  HAVING COUNT(*) > 1;
```

Recalling the role of each SELECT clause: `FROM` supplies the input rows, `GROUP BY` groups the rows into the output rows, `HAVING` decides which output rows are kept, and `SELECT` decides which values (and column names) each output row contains.

## Creating and Dropping Tables

```sql
CREATE TABLE numbers (n, note);
CREATE TABLE numbers (n UNIQUE, note);   -- UNIQUE：这一列的值不能重复
DROP TABLE numbers;                      -- 删除整张表
```

After `CREATE TABLE`, each column can be given a constraint, such as `UNIQUE`, `PRIMARY KEY`, or a default value.

## Modifying Tables

```sql
INSERT INTO t VALUES (value0, value1);          -- 插入一行（t 有两列）
INSERT INTO t (column1) VALUES (value1);         -- 只给指定的列赋值
UPDATE t SET column = expression WHERE condition; -- 修改满足条件的行
DELETE FROM t WHERE condition;                   -- 删除满足条件的行
```

`UPDATE` sets certain columns of the rows satisfying the condition to new values; `DELETE` removes some or all of the rows. When `WHERE` is omitted, the statement applies to every row of the table — be especially careful about this in practice.

## Using SQLite in Python

Python ships with the `sqlite3` module:

```py
import sqlite3
db = sqlite3.Connection('number.db')
db.execute('CREATE TABLE nums (first INT, second INT);')
db.execute('INSERT INTO nums VALUES (?, ?), (?, ?);', range(6, 10))
print(db.execute('SELECT * FROM nums;').fetchall())   # [(6, 7), (8, 9)]
db.commit()
```

The `?` is a placeholder, and the parameters are passed to the database separately; `commit()` writes the changes into the file for real.

## SQL Injection Attacks

The following program is dangerous:

```py
name = "Robert'); DROP TABLE Students; --"
cmd = "INSERT INTO Students VALUES ('" + name + "');"
db.executescript(cmd)
```

After the concatenation, the string the database receives is:

```sql
INSERT INTO Students VALUES ('Robert'); DROP TABLE Students; --');
```

The user's input ends up executed as SQL code, and the entire students table is deleted (the famous xkcd comic number 327 is about exactly this).

The correct approach is to use placeholders:

```py
db.execute("INSERT INTO Students VALUES (?)", [name])
```

SQLite first builds an execution plan from the SQL statement and only then accepts the parameters separately. Whatever the parameters are, they are treated only as data, never as code to execute.

## Summary

- `CREATE TABLE` and `DROP TABLE` create and drop tables; `INSERT`, `UPDATE`, and `DELETE` modify the data in a table.
- Python accesses a database with `sqlite3`, and parameters are always passed with the placeholder `?`.
- Never concatenate user input directly into an SQL string.
