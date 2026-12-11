# Project 3 Guide: Query Execution & Optimization

> This guide was compiled by the HINA Association from the official CMU 15-445 project documents (BusTub Project 3/4, 15445.courses.cs.cmu.edu, © CMU Database Group); the English and Chinese versions are aligned paragraph by paragraph. Compilation and translation © the HINA Association. For on-campus, non-commercial learning only; do not redistribute.

Project 3 is the largest and longest of the four BusTub projects: instead of building yet another isolated component, you wire the results of the previous projects into a pipeline that actually executes SQL. This page is the HINA architecture guide: we start with the official task landscape, then explain the executor architecture and data flow, and finish with a step-by-step local build-and-test tutorial. Commands are quoted verbatim from the official project page and the official repository README; wherever something is not spelled out, the official README prevails.

## 1. Why Project 3 Is the Course's Largest Engineering Effort

By the end of Project 2 you have a buffer pool manager that can fetch pages and a B+ tree index that can answer queries—but BusTub only pretends to execute SQL: the query layer uses a MockScan executor that fabricates tuples with a fixed algorithm, which is why those tables cannot be modified. Project 3 connects the storage layer to the query layer for real: pages come through the buffer pool, tuples are read from the table heap, your B+ tree serves index scans, and a SQL statement becomes a tree of executors that produces actual results.

Three reasons make it the largest. First, breadth: you write or touch 11 executors plus 2 optimizer rules, spanning the table heap, the system catalog, indexes, the buffer pool, and the optimizer. Second, it is the assembly point of everything before it: the official page states plainly that this project relies on your Project 2 B+ tree—every index operation runs on it—and the external merge sort stores intermediate results in temporary pages whose pinning, eviction, and deletion all rest on the Project 1 page guards and buffer pool. Third, it contains an open-ended design task: the intermediate page format for the external merge sort (`SortPage`) is not provided; you design the page layout and its read/write methods yourself. The project must be completed individually—no groups.

## 2. Official Task Overview (Fall 2024)

HINA follows the Fall 2024 official project. Project 3 consists of four required tasks plus an optional leaderboard task; before starting, run `git pull public master` in your repository to fetch the latest code.

| Task | Executors & rules | Key points |
| --- | --- | --- |
| Task #1 Access Method Executors | SeqScan, Insert, Update, Delete, IndexScan, and the SeqScan→IndexScan optimizer rule | Read and write real tables; insert/update/delete must maintain every index on the table; the optimizer rule must handle the three point-lookup shapes `WHERE v1 = 1`, `WHERE 1 = v1`, and `WHERE v1 = 1 OR v1 = 4`, while multi-condition predicates joined by AND are not split up and still use a sequential scan |
| Task #2 Aggregation & Join Executors | Aggregation, NestedLoopJoin, NestedIndexJoin | Aggregation accumulates per group in a hash table, and `DISTINCT` is carried by the aggregation executor as well; the nested loop join supports inner and left joins; an equi-join whose right table has an index is rewritten into a nested index join by the optimizer |
| Task #3 HashJoin & Optimization | HashJoin and the NestedLoopJoin→HashJoin optimizer rule | Applies when the join predicate is a conjunction of column-to-column equi-conditions; the left and right join-key expressions must be pulled out of the predicate tree, and the two sides of an equi-condition may be flipped |
| Task #4 External Merge Sort + Limit | ExternalMergeSort, Limit | ORDER BY uses the sort node unless the sort keys match an index; data does not fit in memory, intermediate results live in temporary pages, and two-way merging suffices this semester; Limit only truncates the output count and does not support OFFSET |

The optional leaderboard asks you to speed up three deliberately terrible queries: decompose and push down the predicates of a multi-table join; prune columns, eliminate common sub-expressions for the "Mad Data Scientist" query, and turn an always-false filter into a dummy scan; and add a Bloom filter to the build side of a hash join. The leaderboard does not affect full marks, and segfaults or timeouts in leaderboard tests do not hurt your score; some tests force the starter rules with `set force_optimizer_starter_rule=yes` so that optimization never breaks correctness.

## 3. The Operator I/O Model: Where Your P0–P2 Work Pays Off

BusTub processes queries with the iterator model (also known as the Volcano model): every executor implements a `Next` function that is called repeatedly and returns either one tuple or an "no more tuples" indicator; a parent executor loops over its children's `Next` and processes tuples one at a time. BusTub's `Next` additionally returns a record identifier (RID)—the tuple's unique identifier in the table. Executors are created from the plan tree by `src/execution/executor_factory.cpp`.

Every plan node declares its own output schema, and every executor must assemble its tuples exactly as that schema prescribes, or the official unit tests will fail you. Before writing each executor, answer three questions: where does the input come from (a child executor, the table heap, or an index); what does the output look like (schema and column types); and where does the state live (built in `Init()`, consumed in `Next()`).

Zoom in on the data flow and you can see exactly where the earlier projects pay off:

- **SeqScan**: walks the table heap page by page with the `TableIterator` of `TableHeap`, and every page passes through the Project 1 `BufferPoolManager`; mind the difference between pre-increment and post-increment on `TableIterator`, skip tuples whose `TupleMeta` has `is_deleted_` set, and emit a copy of each matching tuple together with its original RID.
- **Insert / Update / Delete**: modify data through `TableHeap` and use `Catalog::GetTableIndexes()` to find and maintain every index of the table—the index underneath is exactly your Project 2 B+ tree; the official page hints that an update can be implemented as "delete first, then insert".
- **IndexScan**: safely cast the index object to `BPlusTreeIndexForTwoIntegerColumn`, use `ScanKey` for point lookups and the index iterator for ordered scans, and handle ascending order only; this semester only single-column, unique, integer indexes are tested, and no duplicate keys are inserted.
- **ExternalMergeSort**: the official page assumes the data does not fit in memory; intermediate sorted runs live in temporary pages whose layout you design; this semester only fixed-length tuples are sorted, `std::sort` may be used within one page but never over all tuples; page manipulation is handed to the Project 1 page guards (which pin and unpin automatically), and pages that are no longer needed after each merge round must be deleted, or the buffer pool fills up with "zombie" pages.
- **Aggregation / HashJoin**: aggregation uses the provided `SimpleAggregationHashTable`, and the hash join may likewise assume its hash table fits entirely in memory; but the build phases of both are pipeline breakers—decide carefully whether the build belongs in `Init()` or the first `Next()`.

The official page hands you the cast for IndexScan directly:

```cpp
tree_ = dynamic_cast<BPlusTreeIndexForTwoIntegerColumn *>(index_info_->index_.get())
```

## 4. Architecture Walkthrough: From SQL to an Executor Tree

A SQL statement travels through four stages in BusTub: the parser and binder turn it into an abstract syntax tree (the `*` is expanded into concrete columns at this stage); the planner produces a query plan tree; the optimizer rewrites the plan with rules; finally `ExecutorFactory` instantiates executors from the plan tree. `EXPLAIN` prints the output of each stage and is the single most important self-check tool in this project—the official page asks you to use it to construct test queries for yourself:

```sql
bustub> EXPLAIN SELECT * FROM __mock_table_1;
=== BINDER ===
BoundSelect {
 table=BoundBaseTableRef { table=__mock_table_1, oid=0 },
 columns=[__mock_table_1.colA, __mock_table_1.colB],
 groupBy=[],
 having=,
 where=,
 limit=,
 offset=,
 order_by=[],
 is_distinct=false,
}
=== PLANNER ===
Projection { exprs=[#0.0, #0.1] } | (__mock_table_1.colA:INTEGER, __mock_table_1.colB:INTEGER)
MockScan { table=__mock_table_1 } | (__mock_table_1.colA:INTEGER, __mock_table_1.colB:INTEGER)
=== OPTIMIZER ===
MockScan { table=__mock_table_1 } | (__mock_table_1.colA:INTEGER, __mock_table_1.colB:INTEGER)
```

In this example the binder expands `SELECT *` into the `colA` and `colB` columns, the planner produces a two-node projection-plus-MockScan plan, and the optimizer removes the redundant projection. A plan tree is built from three kinds of parts:

- **Plan nodes**: one class per operator under `include/execution/plans/` (`SeqScanPlanNode`, `HashJoinPlanNode`, and so on), carrying the operator's parameters and output schema; the notation `#0.0` means "the 0th column of child 0", which is where the `#0.0 = #1.0` commonly seen in join plans comes from.
- **Expressions**: defined under `include/execution/expressions/`, with three common ones: `ColumnValueExpression`, which forwards a column of a child's output; `ConstantExpression`, which represents a constant; and `ArithmeticExpression`, which composes a computation as a tree (`1 + 2` is one arithmetic node over two constant subtrees).
- **Executor context**: the global environment an executor runs in; it holds pointers to the current transaction, the system catalog, the buffer pool manager, the transaction manager, and the lock manager, accessed via `GetExecutorContext()`.

The optimizer is rule-based: every rule recursively applies itself to the children first, then decides whether the current node matches the source pattern and can be rewritten into the target one. The public repository ships a set of starter rules for reference (merging identical projections, merging a Filter into a nested loop join, eliminating always-true filters, rewriting ORDER BY to use an index, and so on); the two you implement are:

- **SeqScan→IndexScan** (`src/optimizer/seqscan_as_indexscan.cpp`): first push the filter predicate down into the SeqScan (the `merge_filter_scan` rule that merges a Filter into the scan is already provided), then check whether an index exists on the filtered column; if so, rewrite the scan into an index scan. All three point-lookup shapes must be supported: the plain equality, the flipped form with the column on the right, and several equality lookups on the same index (joined by OR).
- **NestedLoopJoin→HashJoin** (`src/optimizer/nlj_as_hash_join.cpp`): when the join predicate is a conjunction of column-to-column equi-conditions, recursively extract the left and right join-key expressions from the predicate tree and rewrite the plan as a hash join; `ColumnValueExpression::GetTupleIdx` tells you which side of the join a column belongs to. The official page warns that the order of rules matters: merge the Filter into the join first, then rewrite NLJ into a hash join.

One more thing to note: `SELECT DISTINCT` has no dedicated deduplication executor in BusTub—the planner turns it into an aggregation grouped by all output columns; HAVING is not handled inside the aggregation executor either—the planner places a Filter node above the aggregation node.

## 5. Local Build and Testing Tutorial

The steps below follow the official README and project page; commands are quoted verbatim. Details may shift between semesters, in which case the official README prevails. BusTub recommends developing on Ubuntu 24.04 or macOS; the grading environment runs Ubuntu 24.04, and WSL is not supported.

Step one: get the code. The official procedure has CMU students duplicate the public repository into a private one, and stresses never publishing project code; HINA self-learners can clone the public repository directly:

```console
$ git clone https://github.com/cmu-db/bustub.git
$ cd bustub
```

Step two: install dependencies, configure, and build. On Linux, run the package installation script first; a Debug build enables AddressSanitizer by default:

```console
$ sudo build_support/packages.sh
$ mkdir build
$ cd build
$ cmake -DCMAKE_BUILD_TYPE=Debug ..
$ make -j$(nproc)
```

Step three: compile and run the BusTub shell, and play with it like any other database. The official commands:

```console
cd build && make -j$(nproc) shell
./bin/bustub-shell
```

Inside the shell, `\dt` lists all tables—three mock tables pre-populated with data are created by default; statements must end with a semicolon (internal commands such as `\dt` excepted); only INT and VARCHAR(n) are supported, and strings use single quotes; DROP TABLE / DROP INDEX are unsupported, so restart the shell to reset; if you run the shell inside CLion's terminal, add the `--disable-tty` parameter. When testing each executor, first confirm with `EXPLAIN` that the query actually lands on the executor you want to test.

Step four: run the official tests. Every test case in this project is a SQLLogicTest file (derived from SQLite); the official page states that all tests are given to you—there are no hidden tests—and they live in `test/sql/`:

```console
make -j$(nproc) sqllogictest
./bin/bustub-sqllogictest ../test/sql/p3.00-primer.slt --verbose
```

Per the official milestones: after Task #1 you should pass SQLLogicTests #1 through #6; after Task #2, #7 through #13; after Task #3, #14 and #15.

Step five: style checks. The code must follow the Google C++ style, or the project scores zero:

```console
$ make format
$ make check-lint
$ make check-clang-tidy-p3
```

If AddressSanitizer interferes with your debugger, you can disable all sanitizers and reconfigure (macOS has address sanitizer but no leak sanitizer):

```console
$ cmake -DCMAKE_BUILD_TYPE=Debug -DBUSTUB_SANITIZER= ..
```

To submit: run `make submit-p3` in the build directory to produce `project3-submission.zip`, and submit it to Gradescope. Non-CMU students can use the public autograder after the due date; before submitting, run `python3 gradescope_sign.py` to sign the agreement as the official README requires.

## 6. Tips for HINA Students

Get the dependency order right: Project 3 sits directly on Projects 1 and 2—IndexScan and the index maintenance of insert/update/delete run on the P2 B+ tree, and the external merge sort manages its temporary pages through the P1 page guards. Pass the on-site Proj1 (LRU-K and the buffer pool) and Proj2 (B+ tree) judged assignments first, then start P3; the on-site assignments are standalone trimmed versions of the official interfaces, and code can be reused in both directions. For pacing, finish HINA Lectures 6–9 (sorting & aggregation, join algorithms, query execution, query optimization) before you start—learning and building in lockstep gives the strongest feedback loop.

Follow the official task order: after Task #1 you can create tables and insert rows to test the later executors. Before writing the aggregation and hash join, decide whether the build phase belongs in `Init()` or the first `Next()`; the official page also allows implementing the simpler Limit first to get moving (though it is never tested without the external merge sort). The classic pitfalls are all in the official page: do not confuse pre- and post-increment on `TableIterator`; do not emit deleted tuples; on an empty table `CountStarAggregate` returns 0 while every other aggregate returns integer NULL; `make clean` does not fully reset the build—delete the build directory and re-run cmake when needed. Finally, academic integrity: do not publish your implementation in any public repository.
