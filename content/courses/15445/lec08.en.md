# Lecture 8: Query Execution

> These notes were compiled by the HINA Association from the official CMU 15-445 lecture notes (by Andy Pavlo et al.); the English and Chinese versions are aligned paragraph by paragraph. Official notes © the CMU Database Group; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

The DBMS translates a SQL statement into a query plan: a tree of operators in which data flows from the leaves to the root, and the root's output is the result of the query (the plan can equally be viewed as a directed acyclic graph). Operators are typically unary or binary, with one or two children. The key point: the same query plan can be executed in multiple ways — where execution is driven from, what operators pass to each other, and how much is passed at a time — and these choices belong to the processing model.

## 8.1 Processing Models

A processing model defines how the system executes a query plan: the direction in which the plan is evaluated and what data is passed between operators. Every execution path has two layers: control flow dictates how the DBMS invokes an operator; data flow decides how an operator hands up its results — either whole tuples (row store, NSM) or subsets of columns (column store, DSM). The models trade off differently for different workloads (OLTP vs. OLAP), and the three mainstream ones are the iterator model, the materialization model, and the vectorized model.

### Iterator Model (Volcano Model)

The iterator model, also known as the Volcano model or pipeline model, is the most common processing model, used by almost every row-based DBMS. It gives every operator a `Next` function: each node calls `Next` on its children from inside its own `Next`, descending all the way to the leaves, from which tuples start flowing upward one at a time; a parent processes each tuple as soon as it arrives, pushes it as far up as it can, and only then fetches the next one.

The two roles are clear-cut: on each call to `Next`, an operator returns either a single tuple or a null marker when no more tuples remain; internally, the operator implements a loop that calls `Next` on its children to retrieve and process tuples — so every `Next` call from a parent propagates into `Next` calls on its children. For a filter operator, the pseudocode looks like this:

```
next():
    loop
        t ← child.next()
        if t = EOF: return EOF
        if predicate(t) holds: return t
```

Operators in this model are highly composable and easy to reason about: as long as it implements the `Next` interface, each operator can be written entirely independently of its parents and children. The model supports pipelining naturally: a tuple can flow through as many operators as possible without waiting for any operator's full output to accumulate. The chain of operators a tuple passes through in sequence is called a pipeline.

Some operators cannot start until their children have emitted every tuple — for example the build side of a join, subqueries, and ordering (ORDER BY). Such operators are called pipeline breakers, and they mark the places where intermediate results must be materialized. Output control, on the other hand, is trivial in this model: once a LIMIT operator has collected enough tuples, it simply stops calling `Next` on its children, and the whole pipeline halts.

### Materialization Model

The materialization model is a specialization of the iterator model: each operator processes all of its input at once and then emits all of its output at once. Instead of a `Next` that yields one tuple per call, each operator implements an `Output` function: it processes every tuple from its children in one go; what it returns is not "the next tuple" but every tuple that operator will ever emit — once it finishes, the DBMS never needs to come back for more. To avoid scanning excessively many tuples, the DBMS can propagate information about how many tuples upper operators actually need (e.g., LIMIT) downward. The output can be whole tuples or subsets of columns.

This model suits OLTP workloads: such queries touch only a small number of tuples at a time, materializing them in bulk is cheap, and there are fewer function calls. It does not fit OLAP queries with large intermediate results, which may have to be spilled to disk between operators.

### Vectorized Model

Like the iterator model, the vectorized model gives every operator a `Next` function, but each call emits a batch (a vector) of data rather than a single tuple, and the operator's internal loops are optimized for batch processing; batch size can be tuned to hardware and query properties. For OLAP queries that scan huge numbers of tuples, the number of `Next` invocations drops sharply, and operators can more easily use vectorized (SIMD) instructions to process whole batches at once.

## 8.2 Pull-Based Execution

These models can be driven in two directions. The first is top-to-bottom: starting at the root, parents pull data from their children, and tuples always travel up inside function calls; output control like LIMIT is easy to implement, which makes this the more common direction, assumed throughout this lecture. The second is bottom-to-top: starting at the leaves, children push data up to parents, which allows tighter control over caches and registers in the pipeline.

## 8.3 Access Methods

An access method is how the DBMS reads the data stored in a table. Broadly there are two roads: a sequential scan over the whole table, or an index.

### Sequential Scan

The sequential scan operator iterates over every page in the table, fetches it from the buffer pool, and evaluates the predicate on each tuple on the page: tuples that pass are emitted to the next operator, the rest are skipped. The scanner keeps an internal cursor recording the last page/slot examined. A sequential scan is almost always the least efficient access path, so systems have accumulated a long list of optimizations:

- Compression: schemes such as run-length encoding (RLE) retrieve multiple tuples in a single fetch.
- Prefetching: fetch the next few pages in advance so the scan never blocks on storage I/O.
- Buffer pool bypass: the scan keeps fetched pages in its own local memory instead of the buffer pool, avoiding the eviction of popular pages.
- Parallelization: execute the scan with multiple threads/processes.
- Late materialization: column stores delay stitching tuples together until the upper plan, passing only minimal information (record ids, offsets within columns) between operators.
- Heap clustering: tuples are laid into heap pages in the order dictated by a clustering index.
- Result caching / materialized views: cache the results of frequently occurring queries or subqueries.
- Code specialization / compilation: precompile functions (JIT) so they run fast when actually needed.
- Approximate queries: execute on a sampled subset, trading a controlled error for speed; typically used for aggregations.
- Zone maps: pre-compute per-page aggregates for every attribute; consult the zone map before deciding whether to read a page.

The zone map deserves a closer look: for every attribute of every page it pre-stores aggregates such as min and max, and the zone maps themselves live in separate pages. The example from the official notes: a page's zone map records the maximum value of some attribute as $400$, while the query asks for that attribute to be $> 600$ — one look at the zone map shows that no tuple in the page can qualify, and the page is never read at all. A sequential scan can therefore skip whole pages; in cloud databases where data must travel over a network, this trick is worth real money.

### Index Scan

In an index scan, the DBMS picks an index to locate the tuples a query needs. The choice depends on what attributes the index covers, what attributes the query references, the attributes' value domains, the predicate composition, and whether the keys are unique. The example from the official notes: a table of 100 tuples with an index on age and one on department. A query filtering on department — only two tuples match — touches just two records through the department index, far better than a scan; but an age-range predicate that most tuples satisfy leaves the age index with little to save, and a plain sequential scan wins instead. The core intuition: an index scan saves exactly the tuples it does not have to read; the fewer rows it expects to hit, the better the payoff.

More advanced DBMSs support multi-index scans: compute, with each matching index, the set of record ids satisfying its predicate; combine the sets per the query's predicates (intersection/union); then fetch the records and apply whatever predicates remain. Set intersection can be computed with bitmaps, hash tables, or Bloom filters. With the same table: compute the record id sets for the age and dept predicates with their respective indexes, intersect them, fetch the records, and apply the remaining predicate country = 'US'.

## 8.4 Modification Queries

Operators that modify the database (INSERT, UPDATE, DELETE) are responsible for checking constraints and updating indexes. For UPDATE/DELETE, child operators pass the record ids of the target tuples, and the operator must keep track of previously seen tuples. There are two implementation choices for the INSERT operator: materialize the tuples to insert inside the operator, or insert whatever the child operators pass in.

Here lies a famous pitfall — the Halloween Problem: an update changes the physical location of a tuple, causing a scan operator to visit that tuple multiple times; this can happen on clustered tables or with index scans. The name comes from IBM researchers who discovered the anomaly while building System R on Halloween day in 1976. The fix: track the record ids each query has modified, and never revisit a tuple it has already updated.

## 8.5 Predicate and Projection Pushdown

The description of the sequential scan already buried the seed: the scanner evaluates the predicate on each tuple as it reads the page and skips the failures — in effect, the filter operator is pushed down into the access method. The earlier unneeded tuples are discarded, the less data every operator above must carry. Projections can be pushed down too: each operator passes up only the columns actually needed later — row stores prune attributes, column stores pass record ids and column offsets — settling "how wide is each tuple" at the very bottom of the plan. Which predicates may be pushed down is constrained by semantics (for example, the ON and WHERE clauses of an outer join mean different things and cannot be moved freely); policing those boundaries is the optimizer's job.

## 8.6 Expression Evaluation

A WHERE clause is represented inside the DBMS as an expression tree whose nodes carry the various expression types: comparisons (=, <, >, !=), conjunction (AND), disjunction (OR), arithmetic (+, -, *, /, %), constants and parameter values, and tuple attribute references. To evaluate it, the DBMS holds a context handle carrying metadata — the current tuple, the query parameters, the table schema — and walks the whole tree to produce a result.

Interpreting the tree node by node is slow: every operator traverses the tree, inspects node types, and dispatches actions. A better approach compiles the expression directly into native code (JIT compilation); based on an internal cost model, the DBMS decides whether to adopt code generation. Better still, evaluate vectorized over whole batches of tuples at once. Two purely software optimizations round it out: constant folding — identify operations that need to run only once (e.g., UPPER on a constant) and reuse the result — and common subexpression elimination — find repeated subexpressions in the tree and compute them once.

## 8.7 Where Intermediate Results Are Materialized

Putting processing models and access methods together answers a key question: where do intermediate results actually live? Pipelined execution avoids landing them whenever possible: in the iterator model a tuple stays on the call stack and travels the whole plan. Only three kinds of places force materialization: pipeline breakers — the build side of joins, subqueries, ORDER BY — which must wait for children to finish; the materialization model itself, which materializes every operator's output as one block; and exhausted memory, where intermediates spill to disk — the partitions of a Grace hash join being one example. The rule of thumb when designing an execution engine: the fewer the breakers and the later the materialization, the less data gets moved.

## 8.8 A Tour of Common Operators

The table below summarizes the most common operators in an execution engine and their key points, for review:

| Operator | Role | Notes |
| --- | --- | --- |
| Filter | Drop tuples that fail the predicate | Often pushed into the sequential scan; does not change tuple width |
| Projection | Keep only the needed attributes | Row stores prune attributes; column stores pass ids and offsets |
| Limit | Pass only the first $k$ tuples upward | In the iterator model, just stop calling `Next` |
| Sort | Order tuples by the given attributes | Pipeline breaker; external merge sort when memory is short |
| Join | Combine two inputs per the condition | The build side is a breaker; algorithms in Lecture 7 |
| Aggregate | Group and compute aggregate values | Hash or sort aggregation; both are breakers |

## 8.9 Toward Parallel Execution

The discussion so far assumed each query runs on a single worker (thread); in practice queries often execute in parallel on multiple workers. Parallelism buys three things: higher throughput (more queries per second) and lower latency (less time per query), better responsiveness and availability for external clients, and potentially lower total cost of ownership (TCO — hardware procurement, software licenses, deployment labor, and energy).

Two terms must be kept apart: in a parallel DBMS the nodes sit physically close and communicate over a high-speed interconnect — communication is fast, cheap, and reliable; in a distributed DBMS nodes may be racks or continents apart, communicating over slower public networks, where communication costs more and failures cannot be ignored. Either way, the database still appears as one logical instance to the application, and the same SQL must return exactly the same result as on a single node.

At the system level, the process model decides how concurrent requests from multiple users are served. Process per worker is the old guard (e.g., Postgres): one crashing worker does not take down the whole system, but shared data structures must rely on shared memory or message passing. Thread per worker is the mainstream of the last twenty years (e.g., MySQL, SQL Server): context switches are cheaper, though one crashing thread can kill the whole process. The third pattern is embedded usage: the DBMS lives in the application's own address space (DuckDB, SQLite, RocksDB), and the application itself does the scheduling.

Within a query there are two kinds of parallelism. Inter-query parallelism runs multiple queries concurrently; if the queries are read-only, little coordination is needed. Intra-query parallelism splits the operations of a single query across workers to cut the latency of long queries, and it splits three ways: intra-operator parallelism decomposes an operator into fragments doing the same work on disjoint subsets of data, coalesced by an exchange operator — of Gather (many into one), Distribute (one into many), and Repartition (many re-split) kinds; inter-operator parallelism overlaps adjacent operators so data pipelines from one stage to the next, common in stream processing systems; and bushy parallelism is a hybrid of the two, with multiple plan segments executing simultaneously.

Finally, if the disk itself is the bottleneck, more threads achieve nothing, and I/O parallelism is needed: multi-disk parallelism (spreading the DBMS's files across devices via storage appliances or RAID, transparent to the DBMS) or database partitioning (splitting databases/tables across disks, transparent to the application; the change log is usually shared). These topics return in the lecture on distributed databases.

## 8.10 Conclusion

Query execution turns "a query plan on paper" into "an actual run": the processing model decides how tuples flow between operators (one at a time, one batch at a time, or one block at a time), access methods decide where the data comes from, expression evaluation decides how fast predicates are computed, and materialization points decide whether intermediates stay in memory or hit the disk. Understanding these trade-offs is the foundation for query optimization and parallel execution.
