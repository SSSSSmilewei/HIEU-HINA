# Lecture 1: The Relational Model & Modern SQL

> These notes were compiled by the HINA Association from the official CMU 15-445 lecture notes (by Andy Pavlo et al.); the English and Chinese versions are aligned paragraph by paragraph. Official notes © the CMU Database Group; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

Databases are everywhere: the contacts on your phone, a bank's core systems, the back end of a music streaming platform—the core of most computer applications is a database. This lecture answers two foundational questions: how data can be described and organized in a uniform, abstract way (the relational model), and what language we use to query and modify that data (SQL). By the end, you should be able to read a moderately complex SQL query and name the formal foundation underneath it.

## 1.1 Databases and DBMSs

A database is an organized collection of inter-related data that models some aspect of the real world—for example, the students in a class or a digital music store. Databases are the core component of most computer applications.

People often confuse "databases" with "database management systems." MySQL, Oracle, MongoDB, and Snowflake are all DBMSs (database management systems), not databases: a DBMS is the software that manages a database. The relationship between the two is roughly that between a "file" and a "file system."

A DBMS is software that allows applications to store and analyze information in a database. A general-purpose DBMS is designed to support the definition, creation, querying, update, and administration of databases in accordance with some data model. A data model is a collection of concepts for describing the data in a database. Common examples include:

- Relational: the most prevalent, and the star of this course.
- The NoSQL family: key/value, document, graph, wide-column, and so on.
- Array/matrix/vector: aimed at machine learning and vector retrieval.

A schema is a description of a particular collection of data based on a data model; it fixes the structure of that data. Without a schema, all you have is random bits with no meaning.

## 1.2 The Trouble with Flat Files

Why do we need a dedicated DBMS? Imagine we run a digital music store like Spotify. The database has two entities—Artists and Albums—each stored as its own comma-separated value (CSV) file, parsed by the application itself: records are delimited by new lines, and attributes within a record by commas. Artists have the attributes (name, year, country), and the file looks like this:

```csv
"Wu-Tang Clan", 1992, "USA"
"Notorious BIG", 1992, "USA"
"GZA", 1990, "USA"
```

Once data volume, concurrency, and reliability requirements grow, flat files expose three broad families of problems:

- **Data integrity**: How do we ensure the artist is the same for each album entry? What if somebody overwrites the album year with an invalid string? What if there are multiple artists on an album? What happens if we delete an artist that still has albums?
- **Implementation**: How do you find a particular record? What if a second application wants to use the same data, running on a different machine? What if two threads write to the same file at the same time?
- **Durability**: What if the machine crashes while the program is updating a record? What if we want to replicate the database across multiple machines for high availability?

These problems are not unsolvable—but every application would have to re-implement the solutions itself. Unify the solutions inside one system, and that system is a DBMS. Next comes the most important data model in a DBMS: the relational model.

## 1.3 The Relational Model

Early DBMSs were difficult to build and maintain because of a tight coupling between the logical and physical layers. The logical layer describes which entities and attributes the database has; the physical layer describes how those entities and attributes are actually stored. In early systems the physical layer was hard-wired into the application code, so changing how data was stored meant rewriting all of the application code. Worse, programmers had to know roughly what queries the application would run before deploying the database: to support equality lookups (find the value matching a key), a hash map is the natural logical choice; when range scans (find all values with keys between two bounds) come along, the hash map fails and a tree is needed—every new requirement could overturn the entire storage design.

In 1969, Ted Codd, a mathematician at IBM Research, proposed the relational model to escape this maintenance overhead. It rests on three key ideas:

- Store the database in simple data structures (relations).
- Leave physical storage up to the DBMS implementation.
- Access data through a high-level language, and let the DBMS figure out the best execution strategy.

The relational model defines three concepts:

- Structure: the definition of relations and their contents, independent of their physical representation.
- Integrity: ensuring the database's contents satisfy certain constraints.
- Manipulation: the programming interface for accessing and modifying a database's contents.

This abstraction yields an important property: data independence. Applications are isolated from the low-level data representation and only worry about high-level logic; the DBMS, in turn, can optimize the data layout according to the operating environment, the database's contents, and the workload—and re-optimize when those factors change.

A relation is an unordered set that captures the relationship of attributes representing entities. Precisely because relations are unordered, the DBMS may store them any way it wants—sorted, hashed, by column, all legal—which leaves room for optimization. Duplicate elements are allowed within a relation.

A tuple is a set of attribute values in a relation, with each attribute drawing values from its domain. Values used to have to be atomic (scalar); nowadays they may also be lists or even nested structures. Every attribute can take the special value NULL, meaning it is undefined for a given tuple. A relation with $n$ attributes is called an n-ary relation; in this course we use "relation" and "table" interchangeably, and an n-ary relation is a table with $n$ columns.

### 1.3.1 Keys and Constraints

A primary key uniquely identifies a single tuple in a table. Some DBMSs automatically create an internal primary key if you do not define one; many support auto-generated keys so applications need not increment keys by hand, though some DBMSs still require an explicit primary key.

A foreign key specifies that an attribute of one relation maps to a tuple in another relation, usually pointing at a primary key of another table. For example, if the `sid` of the enrollment table `enrolled` points at the primary key of the student table `student`, then "whoever enrolls must be a real student" is guaranteed.

A constraint is a user-defined condition that must hold for any instance of the database. Unique-key constraints and referential (foreign-key) constraints are the most common ones.

### 1.3.2 Schema vs. Instance

The schema is the logical design of the database; it changes slowly. The instance is the actual data in the database at a given moment; it changes frequently. As an analogy, the schema is like a variable's type, and the instance like the variable's current value. The table below shows the schema of the relation `Artist(name, year, country)` together with one possible instance:

| name | year | country |
| --- | --- | --- |
| Wu-Tang Clan | 1992 | USA |
| Notorious BIG | 1992 | USA |
| GZA | 1990 | USA |

## 1.4 Manipulation Languages: Procedural vs. Declarative

Data Manipulation Languages (DMLs) are methods for storing and retrieving information from a database. There are two classes:

- Procedural: the query specifies the (high-level) strategy the DBMS should use to find the result—for example, "use a for loop to scan all records and count how many there are."
- Non-procedural, also called declarative: the query specifies only what data is wanted, not how to find it—for example, `SELECT COUNT(*) FROM artist;` leaves the counting strategy to the DBMS.

Relational algebra is procedural; SQL is declarative.

## 1.5 Relational Algebra

Relational algebra is a set of fundamental operations to retrieve and manipulate tuples in a relation. Each operator takes one or two relations as input and outputs a new relation. We "chain" operators (usually organized as a tree or a directed acyclic graph) to express more complex queries. The most common operators follow; the examples use relations $R(a\_id, b\_id)$ and $S(a\_id, b\_id)$.

### 1.5.1 Selection σ

Selection takes a relation and outputs the subset of tuples that satisfy a selection predicate. The predicate acts as a filter, and multiple predicates can be combined with conjunctions and disjunctions. The notation is $\sigma_{predicate}(R)$; for example, $\sigma_{a\_id=\text{'a2'}}(R)$ corresponds to:

```sql
SELECT * FROM R WHERE a_id = 'a2';
```

### 1.5.2 Projection π

Projection takes a relation and outputs a relation whose tuples contain only the specified attributes; it can also reorder the attributes and manipulate values. The notation is $\pi_{A_1,A_2,\dots,A_n}(R)$. For example, $\pi_{b\_id-100,\;a\_id}\bigl(\sigma_{a\_id=\text{'a2'}}(R)\bigr)$ first filters, then projects and computes:

```sql
SELECT b_id-100, a_id FROM R WHERE a_id = 'a2';
```

### 1.5.3 Union and Difference

Union ($\cup$) takes two relations and outputs all tuples that appear in at least one of the inputs; Difference ($-$) outputs the tuples that appear in the first relation but not the second. The two input relations must have exactly the same attributes.

```sql
(SELECT * FROM R) UNION ALL (SELECT * FROM S);
(SELECT * FROM R) EXCEPT (SELECT * FROM S);
```

### 1.5.4 Join ⋈

Join takes two relations and outputs all tuples that are combinations of two tuples where, for every attribute shared by the two relations, the two tuples agree on the value of that attribute. The notation is $R \bowtie S$.

```sql
SELECT * FROM R JOIN S USING (attribute1, attribute2);
```

An observation: relational algebra does not just define the operations—it also fixes the order in which they execute. The same result can be produced by different arrangements of operators, such as these two:

$$\sigma_{b\_id=102}(R \bowtie S)\;,\qquad R \bowtie \bigl(\sigma_{b\_id=102}(S)\bigr)$$

Both always produce the same answer, but if $S$ has a billion tuples and only one satisfies the predicate, selecting first and then joining is vastly faster. Rather than hand-arranging the execution steps, state only the high-level result you want and let the DBMS decide how to compute it—this is exactly the SQL approach, and the payoff of the relational model's third idea.

## 1.6 SQL at a Glance

SQL is a declarative query language for relational databases. It was developed in the 1970s as part of the IBM System R project, originally under the name SEQUEL (Structured English Query Language), and was renamed SQL (Structured Query Language) in the 1980s. SQL is not a dead language: the standard grows new features every few years. SQL-92 is the minimum a system must support to claim SQL support, and every vendor layers proprietary extensions on top. Major milestones include:

- SQL:1999: regular expressions, triggers.
- SQL:2003: XML, window functions, sequences.
- SQL:2008: truncation, fancy sorting.
- SQL:2011: temporal databases, pipelined DML.
- SQL:2016: JSON, polymorphic tables.
- SQL:2023: property graph queries, multi-dimensional arrays.

One important difference: relational algebra is set-based (unordered, no duplicates), while SQL is bag-based (unordered, duplicates allowed). SQL is composed of several classes of commands:

- Data Manipulation Language (DML): `SELECT`, `INSERT`, `UPDATE`, `DELETE`.
- Data Definition Language (DDL): schema definitions for tables, indexes, views, and other objects.
- Data Control Language (DCL): security and access controls.

### 1.6.1 Running Example Database

The SQL examples in the rest of this lecture all use this student-enrollment database:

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

## 1.7 Joins

An inner join (INNER JOIN; `JOIN` means inner join by default) keeps only the rows of the two tables for which the join condition holds. The `ON` clause states the join condition, and `AS` assigns a correlated name (alias) that can be used as the table's name throughout the query:

```sql
SELECT s.name, e.grade
  FROM student AS s
  JOIN enrolled AS e ON e.sid = s.sid
 WHERE e.cid = '15-445';
```

Outer joins additionally keep the rows that fail to pair up: a left outer join (LEFT OUTER JOIN) keeps every row of the left table, filling the right table's columns with NULL when there is no match; a right outer join does the symmetric thing; a full outer join keeps both sides. A typical use is the "anti-join"—for example, finding students who are not enrolled in any course—by left-joining and then filtering for NULL keys on the right side:

```sql
SELECT s.name
  FROM student AS s
  LEFT OUTER JOIN enrolled AS e ON e.sid = s.sid
 WHERE e.sid IS NULL;
```

## 1.8 Aggregates, GROUP BY, and HAVING

An aggregation function takes a bag of tuples as input and produces a single scalar value as output. Aggregate functions can (almost) only be used in the SELECT output list. The common ones:

- `AVG(col)`: the average of the values in the column.
- `MIN(col)` / `MAX(col)`: the minimum / maximum value in the column.
- `SUM(col)`: the sum of the values in the column.
- `COUNT(col)`: the count of values; `COUNT(*)` counts all rows.

Two string rules first: the SQL standard says strings are case sensitive and single-quotes only. `LIKE` performs pattern matching: `%` matches any substring (including the empty one), and `_` matches any single character, so `'%@cs'` matches every login ending in `@cs`. When counting matching rows, `COUNT(*)`, `COUNT(login)`, and `COUNT(1)` are equivalent; some aggregates (`COUNT`, `SUM`, `AVG`) also support `DISTINCT` to count only unique values:

```sql
SELECT COUNT(DISTINCT login)
  FROM student WHERE login LIKE '%@cs';
```

A single SELECT statement may contain multiple aggregate functions. The rule: any column in the SELECT output list that is not inside an aggregate must appear in the GROUP BY clause, otherwise its value is undefined. For example, computing students' average GPA per course:

```sql
SELECT AVG(s.gpa), e.cid
  FROM enrolled AS e JOIN student AS s
    ON e.sid = s.sid
 GROUP BY e.cid;
```

The HAVING clause filters groups based on the result of an aggregation; it behaves like a WHERE clause for a GROUP BY. The query below keeps only courses whose average GPA exceeds 3.9 (many systems let HAVING reference the output alias `avg_gpa`, but that is not standard—the standard requires repeating the aggregate expression verbatim):

```sql
SELECT AVG(s.gpa), e.cid
  FROM enrolled AS e, student AS s
 WHERE e.sid = s.sid
 GROUP BY e.cid
HAVING AVG(s.gpa) > 3.9;
```

A quick computation. Suppose the joined data feeding the grouping consists of only three rows: ('15-445', 3.0), ('15-445', 3.8), ('15-721', 4.0) (course, GPA). The 15-445 group's average GPA is $(3.0+3.8)\div 2=3.4$, and the 15-721 group's is $4.0$; after the `HAVING AVG(s.gpa) > 3.9` filter, only the 15-721 row survives.

## 1.9 Sorting and Limiting Output

The relational model imposes no order, so query results are unordered by default; sorting requires `ORDER BY` (ascending `ASC` by default, `DESC` to reverse, multiple keys to break ties), `LIMIT` restricts the number of result tuples, and `OFFSET` skips the first few. With `LIMIT` but no `ORDER BY`, the DBMS may return different tuples on each invocation:

```sql
SELECT sid, grade FROM enrolled WHERE cid = '15-721'
 ORDER BY grade DESC, sid ASC
 LIMIT 20 OFFSET 10;
```

## 1.10 Window Functions

A window function performs a "sliding" computation across a set of related tuples. It resembles aggregation, but tuples are not collapsed into a single output tuple: every tuple remains in the output, gaining an extra column with the function value. The conceptual execution is:

1. The table is partitioned.
2. Each partition is sorted (if the OVER clause has an `ORDER BY`).
3. A window spanning multiple records is created for each record.
4. The output is computed for each window.

The `OVER` clause specifies how to group, and `PARTITION BY` names the partition key. A window function can be any of the aggregation functions, plus two special ones: `ROW_NUMBER()` returns the current row's number, and `RANK()` returns its rank. Numbering the enrollments of each course:

```sql
SELECT cid, sid, ROW_NUMBER() OVER (PARTITION BY cid)
  FROM enrolled ORDER BY cid;
```

The key point: `RANK` is computed after the window-function sorting—equal values share a rank and subsequent ranks skip—whereas `ROW_NUMBER` numbers before the sorting and is always consecutive. Example: for a sorted column of A, A, B, `ROW_NUMBER` yields 1, 2, 3 while `RANK` yields 1, 1, 3. The official notes use it to find "the student with the second-highest grade in each course": grades are letters A, B, C (A is best), so sort ascending and take the rows with rank 2:

```sql
SELECT * FROM (
  SELECT *, RANK() OVER (PARTITION BY cid
           ORDER BY grade ASC) AS rank
    FROM enrolled) AS ranking
WHERE ranking.rank = 2;
```

## 1.11 Common Table Expressions

A Common Table Expression (CTE) is another tool for writing complex queries: the `WITH` clause binds the output of an inner query to a temporary table scoped to that single query. The minimal example:

```sql
WITH cteName AS (
    SELECT 1
)
SELECT * FROM cteName;
```

You can bind output column names before `AS`, and a single query may declare multiple CTEs:

```sql
WITH cte1 (col1) AS (SELECT 1), cte2 (col2) AS (SELECT 2)
SELECT col1 + col2 FROM cte1, cte2;
```

Adding the `RECURSIVE` keyword after `WITH` lets a CTE reference itself, enabling recursion in SQL—with recursive CTEs, SQL is provably Turing-complete. The following query outputs the numbers 1 through 10:

```sql
WITH RECURSIVE cteSource (counter) AS (
    ( SELECT 1 )
    UNION
    ( SELECT counter + 1 FROM cteSource
       WHERE counter < 10 )
)
SELECT * FROM cteSource;
```

## 1.12 Views

A view is a named query used as if it were a virtual table: `CREATE VIEW` gives a `SELECT` statement a name, and later queries can use that name wherever a table is expected. A view stores no data of its own; whenever it is used, the DBMS dynamically expands it into its definition. Typical uses are simplifying frequent queries and exposing only some columns to users with different permissions:

```sql
CREATE VIEW csStudents AS
SELECT sid, name, gpa
  FROM student WHERE login LIKE '%@cs';

SELECT name FROM csStudents WHERE gpa > 3.5;
```

Some systems also support materialized views: the query result is actually stored, reads are faster, but an extra update-maintenance policy is required.

## 1.13 Triggers

A trigger makes the database automatically execute an action when a specific event occurs: the event is usually an `INSERT`, `UPDATE`, or `DELETE` on some table; the timing can be BEFORE or AFTER; and the granularity can be per statement or per row. SQL:1999 brought triggers into the standard. Common uses are enforcing complex constraints and keeping audit logs. Trigger syntax varies a lot across systems; the following is an illustrative example—every time a grade is modified, a record is inserted into a log table:

```sql
CREATE TRIGGER log_grade_change
AFTER UPDATE OF grade ON enrolled
REFERENCING NEW ROW AS new_row
FOR EACH ROW
INSERT INTO grade_log (sid, cid, grade)
VALUES (new_row.sid, new_row.cid, new_row.grade);
```

## 1.14 Transactions and ACID

A transaction is one execution unit of database operations and the basic granularity at which a DBMS guarantees correctness. The textbook properties are collectively called ACID:

- Atomicity: all operations of a transaction happen, or none of them do.
- Consistency: the database satisfies all integrity constraints both before and after the transaction.
- Isolation: concurrently executing transactions do not interfere with each other, as if they ran one at a time.
- Durability: once a transaction commits, its effects survive power loss and crashes.

The precise meaning of each word and the mechanisms a DBMS uses to guarantee them are topics for the second half of the course; for now just remember the four words—the details come in Lecture 10.

## 1.15 Summary

- The relational model describes the logical structure of data with relations, tuples, attributes, and keys, and hands physical storage entirely to the DBMS, buying data independence and room for optimization.
- Relational algebra provides the primitive operators—selection, projection, union, difference, join—and is the formal skeleton of SQL, but it hard-codes execution order; SQL is declarative and leaves the execution plan to the DBMS.
- Aggregates with GROUP BY/HAVING, window functions, CTEs, views, and triggers let a single SQL statement express fairly complex logic.
