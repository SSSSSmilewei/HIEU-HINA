# Lecture #06: Sorting & Aggregations

> These notes were compiled by the HINA Association from the official CMU 15-445 lecture notes (by Andy Pavlo et al.); the English and Chinese versions are aligned paragraph by paragraph. Official notes © the CMU Database Group; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

The preceding lectures settled where data lives and how to find it (storage, the buffer pool, indexes). This lecture moves into query execution: official notes lecture #11, "Sorting & Aggregation Algorithms," discusses how a DBMS sorts data too large for memory and how it computes aggregations. Both look mundane, yet they are the algorithmic heart of a disk-oriented DBMS, and they pave the way for the join algorithms in the next lecture.

## 1 Query Plans and Why the DBMS Sorts

The DBMS compiles SQL into query plans — trees of operators — covered in detail in the query execution lectures. For a disk-oriented system, execution algorithms must be able to spill data to disk through the buffer pool, and the design goal is to minimize the number of I/Os each algorithm performs.

Tuples in the relational model carry no inherent order, yet many operators want sorted input: ORDER BY demands it explicitly, while GROUP BY, DISTINCT, and joins can all be simplified by ordered data. A DBMS can neither assume that the data to sort fits in memory nor treat sorting as something the operating system can take care of in passing — sorting must be an algorithm the DBMS itself controls: when the data fits in memory, a standard sorting algorithm (e.g., quicksort) suffices; when it does not, the DBMS needs external sorting that can spill intermediate results to disk as needed and that prefers sequential over random I/O.

A special case first: top-N heap sort. If a query combines ORDER BY with a LIMIT, the DBMS needs only one scan of the data while maintaining a priority queue of the top-N elements seen so far; when the scan ends, the answer is ready. The ideal scenario is that the top-N elements, heap included, fit in memory, so the whole computation never spills.

## 2 External Merge Sort

External merge sort is the standard algorithm when data exceeds memory. It is a divide-and-conquer algorithm: split the data set into separate runs, sort them individually, and merge the sorted runs into larger sorted runs. A run is a sequence of pages that is internally sorted and stored externally. The algorithm has two phases:

- Phase #1 (sorting): read in chunks small enough to fit in main memory, sort each chunk, and write the sorted pages back to disk.
- Phase #2 (merging): combine the sorted runs into larger sorted runs.

The data inside a run can be materialized in two ways: early materialization stores the entire tuple in the run's pages, while late materialization stores only record IDs and fetches the tuples later.

### 2.1 Two-Way Merge Sort

The most basic version is the two-way merge sort, which works with three buffer pages. Sorting phase: read each page, sort it, and write the sorted version back to disk — each page becomes a one-page run. Merging phase: read one sorted run into each of two input buffers and merge them into the third buffer page; whenever the output page fills up, write it back to disk and continue. Two runs merge into one longer run, and merging repeats recursively until a single run remains.

Let $N$ be the total number of data pages. The sorting phase counts as one pass, and each merge pass halves the number of runs, so merging needs another $\lceil \log_2 N \rceil$ passes. The total number of passes is:

$$
1 + \lceil \log_2 N \rceil
$$

Every pass reads and then writes each page exactly once, i.e., $2N$ page I/Os per pass. The total cost is therefore:

$$
\text{total I/O} = 2N \times \left(1 + \lceil \log_2 N \rceil\right)
$$

Plug in concrete numbers (a worked example): $N = 8$ pages of data and three buffer pages. The sorting phase produces eight one-page runs; merging shrinks the run count 8→4→2→1 in three passes; the total is $1 + \lceil \log_2 8 \rceil = 4$ passes; total I/O $= 2 \times 8 \times 4 = 64$ page reads and writes. The toy example confirms the point of the formula: the pass count grows only logarithmically with $N$, so the total cost is nearly linear — exactly what makes external merge sort practical.

### 2.2 General (K-way) Merge Sort

The two-way version uses only three buffer pages, which is overly conservative. Suppose the buffer pool can lend the sort $B$ pages; the generalized K-way version puts them to work as follows. In the sorting phase, read and sort $B$ pages at a time, producing $\lceil N/B \rceil$ runs of $B$ pages each. In the merge phase, combine up to $B-1$ runs per pass — one input buffer page per run plus one output buffer page, exactly filling $B$ pages. Total I/O remains $2N$ per pass, and the pass count switches to base $B-1$:

$$
\text{total I/O} = 2N \times \left(1 + \left\lceil \log_{B-1} \left\lceil \tfrac{N}{B} \right\rceil \right\rceil\right)
$$

A worked example of sorting $N$ pages with three buffer pages (following the formula above): let $B = 3$ and $N = 108$. The sorting phase produces $\lceil 108/3 \rceil = 36$ runs of three pages each. The merge phase combines $B - 1 = 2$ runs per pass, shrinking the run count 36→18→9→5→3→2→1, which takes $\lceil \log_2 36 \rceil = 6$ passes. Total passes: $1 + 6 = 7$; total I/O: $2 \times 108 \times 7 = 1512$ page operations. For a sense of how the algorithm scales, doubling the data to 216 pages only raises the pass count to $1 + \lceil \log_2 72 \rceil = 8$.

### 2.3 Replacement Selection

The sorting phase has a classic variant: replacement selection. Instead of mechanically filling $B$ pages, sorting, and emitting, it maintains a min-heap of roughly $B$ pages in memory: each step pops the heap's minimum as the next output of the current run while reading in the next input tuple. If the new tuple is not smaller than the one just output, it can still extend the current run, so it enters the heap; otherwise it is frozen and reserved for the next run. When the heap holds nothing more for the current run, the run ends and the frozen elements start the next one. For randomly distributed keys, the average run length is about $2B$ pages — twice the fixed-size runs, which means fewer merge passes later. The costs are implementation complexity and the worst case (nearly reverse-sorted input), where the scheme degenerates to the plain approach.

### 2.4 Double Buffering and Comparison Optimizations

Double buffering: while merging the current run, prefetch the next run in the background into a second buffer set, keeping the disk continuously busy and cutting the wait at each step. The price is that effective buffer capacity is halved, and since the prefetch must overlap with the current computation, this optimization requires multiple threads.

Comparison optimizations: comparisons dominate the cost of sorting. One is code specialization: instead of passing the comparator as a function pointer, hard-code the comparison for the specific key type (C++ template specialization is an example), eliminating the indirection. Another, aimed at strings, is suffix truncation: for long VARCHAR keys, first compare a binary prefix for an equality check and fall back to the slower full string comparison only when the prefixes are equal.

### 2.5 Avoiding the Sort with a B+ Tree

The B+ Tree built in the previous lecture can sometimes replace external merge sort altogether. If the attribute in the query's ORDER BY carries a clustered index, the DBMS can simply walk the index's leaf chain: the table is already stored in the index-key order, the I/O is sequential, and no computation is needed at all — always better than external merge sort. Conversely, with an unclustered index, traversing the tree is almost always worse: each record may sit on any page, so fetching records one by one amounts to one random disk read per record. The only exception is a Top-N query where $N$ is small relative to the table's tuple count, where following the unclustered index for a few records may still pay off.

## 3 Aggregations

The aggregation operator in a query plan collapses the values of one or more tuples into a single scalar value (a count, a sum, an average, ...). There are two approaches to implementing it: sorting and hashing.

### 3.1 Sorting

The sorting approach first sorts the tuples on the GROUP BY key(s) — in-memory sorting (e.g., quicksort) if everything fits in the buffer pool, external merge sort otherwise — and then makes a sequential scan over the sorted data, emitting each group's aggregate as the scan crosses a group boundary. The output comes out sorted on the keys for free, which also satisfies queries that want ordered results. The order of operations matters for efficiency: if the query also has a filter, perform the filter first and then sort the filtered data, so that less data has to be sorted at all.

Sorted input also enables pipelined grouping: the operator need not buffer every group before producing output; as the scan over ordered data crosses a boundary, the finished group is emitted — scanning and aggregating proceed in pipeline fashion, and only the small state of the current group needs to stay in memory. If the input arrives already ordered (for example, from a scan over a clustered index), even the sorting step can be skipped.

### 3.2 Hashing

When the order of the output does not matter, hashing is usually computationally cheaper than sorting. As the DBMS scans the table, it populates an ephemeral hash table on the fly: for each record, check whether the table already has an entry for its group, update it if so, insert one if not. What if the hash table is too large for memory? Spill it to disk and handle it divide-and-conquer, in two phases:

- Phase #1 (Partition): use a hash function $h_1$ to split tuples into partitions on disk based on the target hash key, which places all tuples of the same group into the same partition. Given $B$ buffer pages in total, use $B-1$ pages as output buffers for the partitions and one page for input, spilling a partition to disk when its buffer fills. This phase produces $B-1$ partitions.
- Phase #2 (ReHash): for each partition on disk, read its pages into memory and build an in-memory hash table from a second hash function $h_2$ (with $h_1 \ne h_2$), bringing all tuples of a group into the same bucket; then walk the buckets to compute the aggregation. This phase assumes that each partition fits in memory.

During the ReHash phase, the hash table stores pairs of the form (GroupByKey → RunningValue). The contents of RunningValue depend on the aggregation function — computing AVG keeps a COUNT and a SUM as its running values. To insert a new tuple: if a matching GroupByKey is found, update its RunningValue appropriately; otherwise insert a new (GroupByKey → RunningValue) pair.

A small example: for the table sales(pid, amount), execute SELECT pid, AVG(amount) FROM sales GROUP BY pid. Hashing partitions the scan output by pid with $h_1$; during the rehash each pid keeps a (COUNT, SUM) pair, and the average SUM/COUNT is emitted when the partition is exhausted — no sorting anywhere in the pipeline.

The general rule: hashing is always more efficient for aggregation unless the data is already sorted beforehand (e.g., immediately following an ORDER BY).

### 3.3 A First Look at Outer Joins

Aggregation queries often run right after a join (join the tables first, then group and aggregate), so this is a good place for a first look at joins: the outer join. An inner join emits only rows that match on both sides; when a query must keep rows from one side even if unmatched, an outer join applies: a LEFT OUTER JOIN keeps every row of the left table, padding the right side with NULLs when no match exists; a RIGHT OUTER JOIN keeps every row of the right table symmetrically; a FULL OUTER JOIN keeps both sides. The implementation of the join operator is the subject of the next official lecture (#12).

```
-- employees(id, name, dept_id)
-- departments(id, dept_name)
SELECT e.name, d.dept_name
FROM employees AS e
LEFT OUTER JOIN departments AS d
  ON e.dept_id = d.id;
```

The query above lists every employee together with the department name; an employee who has not been assigned a department (a NULL dept_id) still appears in the output of the left outer join, with NULL in the dept_name column. An inner join would drop such employees entirely.

## 4 Summary

The heart of this lecture is algorithm design centered on I/O: external merge sort chops the data into memory-sized runs and merges pass by pass, driving the cost to roughly $2N \cdot (1 + \lceil \log_{B-1} \lceil N/B \rceil \rceil)$ I/Os; double buffering, code specialization, and replacement selection each shave waiting or comparison costs; a clustered index can eliminate the sort outright, while an unclustered one almost always hurts. Aggregation has two implementations, sorting and hashing — pick sorting when the output must be ordered, hashing otherwise — and the two-phase partition-then-rehash scheme lets hash aggregation survive data larger than memory. The next lecture moves on to join algorithms.
