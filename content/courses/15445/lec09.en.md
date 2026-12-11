# Lecture 9: Query Optimization

> These notes were compiled by the HINA Association from the official CMU 15-445 lecture notes (by Andy Pavlo et al.); the English and Chinese versions are aligned paragraph by paragraph. Official notes © the CMU Database Group; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

## 9.1 Overview

SQL is a declarative language: a query tells the DBMS *what* to compute but not *how* to compute it. The DBMS therefore has to translate every SQL statement into an executable query plan. Many equivalent plans exist for the same query — each operator can be implemented in more than one way (a join may run as a hash join or a sort-merge join), and different join orders can differ dramatically in performance. The job of the optimizer is to pick an (approximately) optimal plan for any given query.

The first query optimizer was built for IBM System R in the 1970s. Before that, people did not believe a DBMS could ever construct a query plan better than one written by a human. Many concepts and design decisions from the System R optimizer are still in use today. Query optimization is regarded as the hardest part of building a DBMS; machine learning has been tried to improve optimizer accuracy and efficiency, but no major DBMS currently deploys a learning-based optimizer.

### The Query Processing Pipeline

A SQL statement passes through four stages on its way to an executable plan (the architecture figure in the official notes, restated here in words):

1. The parser tokenizes the SQL string and builds a syntax tree.\n2. The binder consults the system catalog to resolve named objects (tables, columns, ...) in the syntax tree into internal identifiers, producing a logical plan.\n3. The tree rewriter applies normalization rewrites to the logical plan using schema information.\n4. The optimizer selects the cheapest equivalent plan, producing a physical plan.

### Logical Plans vs. Physical Plans

Conceptually, the optimizer maps a logical algebra expression to an optimal equivalent physical algebra expression. The logical plan corresponds roughly to the relational algebra expressions in the query; physical operators define a specific execution strategy and access path for each operator, and may depend on the physical format of the data being processed (for example, its sort order or compression). The mapping from logical to physical operators is not always one-to-one: the same logical join may run as a hash join or a sort-merge join.

## 9.2 Two Strategies for Optimization

At a high level there are two complementary strategies for query optimization:

1. Static rules, or heuristics: portions of the query are matched against known patterns to assemble a plan. The rules transform the query to remove inefficiencies; they may consult the catalog to understand the structure of the data, but they never need to examine the data itself.\n2. Cost-based search: the DBMS reads statistics to estimate the cost of executing equivalent plans, and the cost model chooses the plan with the lowest cost.

Real systems layer the two strategies: rules first remove obvious inefficiencies, then cost-based search picks among the remaining alternatives. The rest of this lecture follows that order.

## 9.3 Logical Query Optimization

Logical optimization applies pattern-matching rules that transform a logical plan into an equivalent logical plan, without any notion of execution cost. The official notes group these rewrites under selections, projections, and expressions.

### Predicate Pushdown

- Predicate pushdown: perform filters as early as possible, so that fewer tuples flow into later operators.\n- Reorder predicates so that the most selective one is applied first.\n- Split conjunctive predicates: break a complex predicate apart and push each piece down.

Consider the query \"find the names of students with a grade of A\": the filter `grade = 'A'` touches only the `enrolled` table, so it can be pushed below the join into the scan. The plan trees before and after the rewrite:

```text
Before: filter above the join        After: filter pushed to the scan

     π name                             π name
       |                                  |
     σ grade='A'                       ⋈ sid=eid
       |                             /          \
     ⋈ sid=eid                  σ grade='A'     Scan student
    /         \                     |
Scan enrolled  Scan student      Scan enrolled
```

After the rewrite, only the enrolled tuples with grade A reach the join. The earlier the filter runs, the fewer rows the expensive operators must process — this is the most reliable rewrite in practice.

### Projection Pruning

- Perform projections as early as possible to create smaller tuples and shrink intermediate results (projection pushdown).\n- Project out every attribute that is neither requested by the query nor needed by later operators.\n- The benefit of projection pushdown depends on the number of columns.

If a query only selects `name` and `sid`, the DBMS can drop every other column before the scan feeds the join: wide tuples become narrow ones, and many more of them fit in the buffer pool and the CPU cache. The wider the table and the fewer the columns actually needed, the bigger the win.

### Expression Rewriting

The optimizer also rewrites the expressions in WHERE/ON clauses into a minimal equivalent set: it searches for expressions that match a pattern, rewrites them, and halts when no more rules match. Two classic examples:

```sql
-- Impossible predicate: the two equality checks can never both hold,
-- so the DBMS can determine the empty result at optimization time.
SELECT * FROM enrolled WHERE sid = 1 AND sid = 2;

-- Merging predicates: overlapping range constraints collapse into one.
SELECT * FROM student
WHERE age >= 1 AND age <= 150 AND age >= 1 AND age <= 100;
-- is rewritten as
SELECT * FROM student WHERE age BETWEEN 1 AND 100;
```

In the first query the predicate is always false, so the optimizer can replace the whole plan with \"return nothing\" at optimization time; in the second, redundant range checks collapse into a single interval, reducing the number of predicates evaluated per row at run time.

## 9.4 Subquery De-correlation

The DBMS treats a nested subquery in the WHERE clause as a function that takes parameters and returns a single value or a set of values. There are two ways to optimize it:

- Rewrite the query by de-correlating and/or flattening the nested subquery — for example, turning it into a JOIN, which removes one level of nesting.\n- Decompose the nested query and store its result in a temporary table, then use that table to realize the logic of the original query.

The payoff of de-correlation: a correlated subquery must be re-evaluated once per outer tuple, whereas a join is executed once as a whole and can be scheduled by cost-based search. The example below rewrites \"names of students who took a course with grade C\" from a correlated subquery into a join:

```sql
-- Correlated: the subquery reads s.sid from the outer query,
-- so it is re-evaluated for every outer tuple.
SELECT s.name FROM student AS s
WHERE 'C' IN (SELECT e.grade FROM enrolled AS e WHERE e.sid = s.sid);

-- De-correlated and flattened into a single join. The DBMS implements
-- it as a semi-join (or adds DISTINCT) to preserve duplicate semantics.
SELECT DISTINCT s.name FROM student AS s, enrolled AS e
WHERE s.sid = e.sid AND e.grade = 'C';
```

For complex nesting that cannot be de-correlated (nested aggregations, for example), the optimizer takes the second path: run the subquery first, materialize its result into a temporary table, and then execute the rest of the query against it — effectively splitting one large optimization problem into smaller blocks that can be optimized one at a time.

## 9.5 Single-Relation and Multi-Relation Plans

For single-relation query plans the biggest obstacle is choosing the best access method: sequential scan, binary search, index scan, and so on. Most new database systems just use heuristics rather than a sophisticated cost model to pick an access method. OLTP queries make this especially easy because they are sargable (Search Argument Able): a best index exists for the query, and simple heuristics find it.

For multi-relation plans the number of alternative plans grows rapidly as the number of joins increases, so the DBMS must restrict the search space to find an optimal plan in reasonable time. There are two ways to approach the search:

- Generative / bottom-up: start with nothing and build the plan up toward the outcome you want. Examples: IBM System R, DB2, MySQL, PostgreSQL, and most open-source DBMSs.\n- Transformation / top-down: start from the desired outcome and work down the tree to find the optimal plan that reaches it. Examples: MSSQL, Greenplum, CockroachDB, Volcano.

### Bottom-up: the System R Approach

- Break the query into blocks and generate the logical operators for each block.\n- For each logical operator, generate a set of physical operators that implement it.\n- Iteratively construct a \"left-deep\" tree that minimizes the estimated amount of work to execute the plan.

System R first applies static rules for the initial optimization, then uses dynamic programming with a divide-and-conquer search to determine the best join order. Most open-source database systems follow this pipeline; the details are in the next section.

### Top-down: the Volcano Approach

- Start from a logical plan of what the query should produce and perform a branch-and-bound search over the plan tree, converting logical operators into physical ones; rules are invoked to create new nodes as the tree is traversed.\n- Keep track of the global best plan during the search.\n- Treat the physical properties of data (such as sort order) as first-class entities during planning.

### Left-Deep Trees and Join-Order Enumeration

The shape of the plan tree determines the size of the search space. For join order alone the notes give a magnitude of $4^n$: an n-way join has on the order of $4^n$ orderings (joins are commutative and associative, so equivalent arrangements abound), which quickly makes exhaustive enumeration hopeless — the optimizer must limit the search space. The most common restriction is the left-deep tree: the inner (right) input of every join node is a base relation and intermediate results appear only along a single chain of the tree, which suits pipelined execution; fully arbitrary \"bushy\" trees come in too many shapes to enumerate.

Dynamic programming over left-deep trees takes \"a subset of the tables\" as its subproblems: for each subset, record the cost of the best left-deep plan that joins it. The 1-relation plans are table scans, and the best k-relation plan extends the best (k−1)-relation subplan with one more table. Each subproblem is solved once and its answer reused, which avoids enumerating the same subsequence over and over.

A minimal worked example. Let three tables A, B, and C be joinable in any pair, with scan costs of 100, 50, and 200 pages respectively; estimate the cost of a join as the sum of input costs plus its output size in pages. The DP fills the table level by level:

| Step | Subset | Best plan | Cost |\n| --- | --- | --- | --- |\n| 1 | {A} | Scan(A) | 100 |\n| 1 | {B} | Scan(B) | 50 |\n| 1 | {C} | Scan(C) | 200 |\n| 2 | {A,B} | Scan(A) ⋈ Scan(B) (output 1000 pages) | 1150 |\n| 2 | {A,C} | Scan(A) ⋈ Scan(C) (output 1500 pages) | 1800 |\n| 2 | {B,C} | Scan(B) ⋈ Scan(C) (output 600 pages) | 850 |\n| 3 | {A,B,C} | (Scan(B) ⋈ Scan(C)) ⋈ Scan(A) (output 500 pages) | 1350 |

At the three-table step the DP compares the three extensions: {A,B} joined with C costs 1150 + 500 = 1650; {A,C} joined with B costs 1800 + 500 = 2100; {B,C} joined with A costs 850 + 500 = 1350. The minimum is 1350, so the best left-deep plan is (B ⋈ C) ⋈ A. Note the essence of DP — reuse: the answer 850 for {B,C} comes straight from the previous level instead of being recomputed, and the more tables involved, the more repeated enumeration is saved. A real optimizer additionally chooses a physical implementation for each join node (hash join, merge join, ...) on top of this, and may replace a table scan with a cheaper index scan.

## 9.6 Cost Estimation

After rule-based rewriting, the DBMS enumerates alternative plans and estimates the cost of executing each, then chooses the best plan after exhausting the search or hitting a timeout. The metrics behind a cost model split into physical and logical costs:

- CPU: small cost, but hard to estimate.\n- Disk I/O: the number of block transfers.\n- Memory: the amount of DRAM used.\n- Network: the number of messages sent.

To approximate costs, DBMSs maintain internal statistics about tables, attributes, and indexes in their catalogs. Different systems maintain these statistics in different ways; most avoid on-the-fly computation by keeping an internal table of statistics that is refreshed in the background.

For each relation R, the DBMS maintains at least two numbers: the number of tuples $N_R$, and the number of distinct values $V(A,R)$ of attribute A. From these the optimizer derives the selection cardinality, the average number of records with a given value for attribute A:

$$SC(A,R) = \frac{N_R}{V(A,R)}$$

Note that this derivation assumes data uniformity. The assumption is often incorrect, but it greatly simplifies the optimization process.

### Selectivity

The selectivity of a predicate P is the fraction of tuples that qualify. The key observation: the selectivity of a predicate is equivalent to the probability of that predicate, so rules from probability theory apply directly when combining selectivities — especially handy for complex predicates. Selectivity formulas for the basic predicates (under the uniformity assumption):

| Predicate | Selectivity |\n| --- | --- |\n| $A = c$ | $SC(A,R) \\,/\\, N_R = 1 / V(A,R)$ |\n| $A \\neq c$ | $1 - 1 / V(A,R)$ |\n| $A > c$ | $(max(A) - c) \\,/\\, (max(A) - min(A))$ |\n| $c_1 < A < c_2$ | $(c_2 - c_1) \\,/\\, (max(A) - min(A))$ |

$$sel(P_1 \land P_2) = sel(P_1) \times sel(P_2)$$

$$sel(P_1 \lor P_2) = sel(P_1) + sel(P_2) - sel(P_1) \times sel(P_2)$$

$$sel(\neg P) = 1 - sel(P)$$

For a conjunction, assuming the predicates are independent, the total selectivity is the product of the individual selectivities; a disjunction is handled by inclusion-exclusion; a negation is one minus the original selectivity. The official notes' negation-query example works exactly this way: compute the selectivity of the positive query first, subtract it from 1, and the estimate matches the real answer exactly.

A small calculation. Let the `student` table have $N_R = 10000$ rows; the attribute `status` takes 20 values, uniformly distributed; `age` is uniform between 15 and 35. The query asks for `status = 'A'` and `age > 25`: $sel(\\text{status} = \\text{A}) = 1/20 = 0.05$ and $sel(\\text{age} > 25) = (35 - 25)/(35 - 15) = 0.5$; under independence the conjunction has selectivity $0.05 \\times 0.5 = 0.025$, so an estimated $10000 \\times 0.025 = 250$ rows qualify. Negating the predicate gives $1 - 0.025 = 0.975$.

### Join Cardinality Estimation

The size of a join output can be derived from the same statistics. For an equi-join $R \bowtie_A S$:

$$|R \bowtie_A S| = \frac{|R| \times |S|}{\max\bigl(V(A,R),\; V(A,S)\bigr)}$$

The intuition: each tuple of the outer relation matches on average $|S|/V(A,S)$ tuples of the inner relation (assuming each inner key also exists in the outer relation), and symmetrically $|R|/V(A,R)$ the other way around; taking the larger denominator keeps the more conservative of the two estimates.

## 9.7 Histograms and Sampling

Real data is often skewed, which makes the uniformity assumption fragile; on the other hand, storing the count of every single value is expensive. A histogram is the compromise: it groups adjacent values into buckets and stores one count per bucket.

An equi-width histogram slices the value range into buckets of equal width; an equi-depth histogram varies the bucket boundaries so that each bucket holds roughly the same number of tuples. Using one toy set of counts, compare the two bucketings:

| Value | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n| Count | 45 | 5 | 5 | 40 | 3 | 1 | 1 | 0 |

An equi-width split into two buckets [1,4] and [5,8] gives counts 95 and 5 — almost all the information is squeezed into the first bucket and the second is nearly useless; an equi-depth split puts the boundary between 3 and 4, giving roughly 55 and 45 per bucket, so a predicate falling anywhere has a usable count. For skewed data, equi-depth histograms are usually the steadier choice. Beyond histograms, some systems use sketches to generate approximate statistics about a data set.

The other road is sampling: the DBMS keeps a smaller copy of the table with a similar distribution, applies predicates to the sample to measure selectivity, and scales the result back up. The sample is refreshed whenever the amount of change to the underlying table exceeds some threshold (for example, 10% of the tuples).

## 9.8 Pitfalls of Selectivity Estimation

Every formula above rests on three assumptions:

- Uniform data: the distribution of values is the same everywhere, except for the heavy hitters (the few values that occur extremely often).\n- Independent predicates: predicates on different attributes are independent of each other.\n- Inclusion principle: the domains of join keys overlap, so each key in the inner relation also exists in the outer relation.

Real data often violates these assumptions, and the painful one is correlation. Consider an example: the attributes `make` and `model` each have 100 distinct values. Under the independence assumption,

$$sel(\text{make} = \text{Toyota} \land \text{model} = \text{Corolla}) = \frac{1}{100} \times \frac{1}{100} = \frac{1}{10000}$$

But a Corolla is only ever made by Toyota — the two predicates are strongly correlated: every row satisfying `model = 'Corolla'` also satisfies `make = 'Toyota'`, so the true selectivity is about $1/100$, and the independence assumption underestimates it by a factor of roughly 100. The estimated size of the intermediate result is then off by the same factor, and the optimizer may well pick the wrong join order on that basis.

Practical mitigations include collecting histograms over correlated attribute combinations, or calibrating statistics with query feedback — the actual cardinalities observed by recently executed queries on the same tables. These narrow the error but cannot eliminate it: cardinality estimation is approximate by nature, which is exactly why the \"adaptive\" techniques in the next section exist.

## 9.9 Adaptive Query Execution

Estimates go wrong, and when they go badly wrong even a carefully chosen plan runs slowly. The idea of adaptive query execution: rather than freezing the plan before execution, adjust the not-yet-executed part of the plan based on the intermediate result sizes actually observed while running. Two common shapes:

- Mid-query re-optimization: the plan carries checkpoints; when execution reaches one, the DBMS compares actual cardinalities with the estimates and re-optimizes the remainder if the gap is too large.\n- Algorithm switching: an operator chooses among implementations based on the number of rows that actually arrive — a hash join that sees only a trickle of rows on its build side would rather have been a nested-loop join.

The price is keeping checkpoints, counting actual rows, and paying the extra scheduling cost of a plan change; the payoff is that a bad estimate degrades one operator instead of the whole query. It remains an area of ongoing investment in production databases.

## 9.10 The Pipeline of a Simple Optimizer

Putting the lecture together, a toy optimizer looks roughly like this (Python pseudocode):

```python
def optimize(sql):
    # 1) Parse: SQL string -> syntax tree
    ast = parse(sql)

    # 2) Bind: resolve names via the catalog -> logical plan
    logical = bind(ast, catalog)

    # 3) Rewrite: heuristic rules (pushdown, pruning, decorrelation)
    logical = rewrite(logical, rules)

    # 4) Search: enumerate left-deep join orders with dynamic
    #    programming over subsets of tables, guided by statistics
    best = join_order_search(logical, stats)

    # 5) Physicalize: pick an implementation and access path
    #    for every logical operator
    plan = physicalize(best, stats)

    return plan
```

A production optimizer is far more intricate — rule firing order, cost-model calibration, and statistics refresh strategies are all engineered and re-engineered — but every industrial-strength optimizer is an elaboration of this pipeline: rewrite, enumerate, estimate, choose.
