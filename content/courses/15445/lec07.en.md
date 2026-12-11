# Lecture 7: Join Algorithms

> These notes were compiled by the HINA Association from the official CMU 15-445 lecture notes (by Andy Pavlo et al.); the English and Chinese versions are aligned paragraph by paragraph. Official notes © the CMU Database Group; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

Good database design aims to minimize unnecessary duplication of information, so tables are usually decomposed according to normalization theory. Data that once lived together is thus spread across multiple tables, and it is the job of the join to stitch them back into the shape the user wants. As long as a database is normalized, joins are unavoidable in query processing, and they are among the most expensive steps of most queries.

This lecture discusses algorithms for binary inner equijoins, that is, joins whose condition states that the join keys on both sides are equal; with small adjustments these algorithms also support other join types. For a binary join, the convention is to put the smaller of the two tables on the outside, called the outer table, while the other is the inner table. Multi-way join algorithms live mainly in the research literature (e.g., worst-case optimal joins) and are out of scope here.

## 7.1 Operator Output

In a query plan, operators form a directed tree; data flows from the leaves toward the root, and the root's output is the query result. Let $r$ be a tuple in table $R$ and $s$ a tuple in table $S$ that match on the join attributes; the join operator concatenates $r$ and $s$ into a new output tuple. Exactly what ends up in that output depends on the DBMS's query processing model, storage model, and the query itself; two common designs exist.

### Full Tuples (Data, Early Materialization)

The first approach copies the values of the needed attributes from the outer and inner tables into an intermediate result table dedicated to this operator. The advantage is that operators higher in the plan never need to return to the base tables for more data; this is especially worthwhile with row storage (NSM, the N-ary Storage Model), since the whole tuple is brought into memory anyway. The cost is that materializing entire tuples requires more memory; this is called early materialization. The DBMS can go further and precompute expressions that upper operators need and omit attributes that will never be used later, shrinking the intermediate result further.

### Record Ids Only (Late Materialization)

The second approach copies only the join keys and the record ids of the matching tuples. It is ideal for column stores (DSM, the Decomposition Storage Model): the join can avoid dragging columns into memory just to copy them, and a column is fetched by record id only when the upper plan actually needs it. This is called late materialization.

Real-world DBMSs often mix the two strategies: depending on the number of tuples, the columns involved, and the operators that follow, different segments of the plan may choose different degrees of materialization.

## 7.2 Cost Analysis

The metric for judging join algorithms is the number of disk I/Os used to compute the join, covering both reading data from disk and writing intermediate data back out. This lecture optimizes I/O for disk-based systems; compute and network costs are ignored, because I/O dominates there. Note that the cost of emitting the final result is excluded: it depends on the data, and since every join algorithm produces the same output, this part does not differ between algorithms.

Consider a query that joins table $R$ with table $S$, and suppose the DBMS knows the following: table $R$ (the outer table) occupies $M$ pages with $m$ tuples in total; table $S$ (the inner table) occupies $N$ pages with $n$ tuples in total. Every cost formula in this lecture uses this notation.

The natural join $R \bowtie S$ is the most common operation and must be optimized carefully. One inefficient approach computes the cross product $R \times S$ first and then selects the tuples that satisfy the condition: the cross product pairs every tuple of one table with every tuple of the other, yielding $m \times n$ combinations, the vast majority of which fail the join predicate, making the approach extremely wasteful. In general, many algorithms and optimizations reduce join costs in some cases, but no single algorithm wins in every scenario.

## 7.3 Nested Loop Join

A nested loop join uses two nested for loops to iterate over the tuples of both tables and compare them pairwise, emitting a pair whenever the join predicate holds. The table in the outer loop is the outer table, the one in the inner loop the inner table. The DBMS always wants the "smaller" table as the outer table — smaller usually means fewer pages, sometimes fewer tuples — and it buffers as much of the outer table in memory as it can and exploits existing indexes. The family's greatest virtue is generality: any predicate whatsoever can be evaluated pairwise.

### Naive Nested Loop Join

The naive variant compares every tuple in the outer table against every tuple in the inner table, with no caching at all. In the worst case, the DBMS scans the entire inner table once for each single tuple of the outer table. The cost is:

$$M + (m \times N)$$

Reading the outer table costs $M$ I/Os; each of the $m$ outer tuples triggers a full scan of the $N$ inner pages, giving $m \times N$ I/Os for the comparisons. This tuple-at-a-time cost is the upper bound among join algorithms.

### Block Nested Loop Join

The improvement is to scan the inner table per block of the outer table instead of per tuple: for each outer block, fetch the entire inner table and compare all tuples in those two blocks. The inner table is now traversed once per outer block rather than once per outer tuple, so disk accesses drop dramatically. Suppose the system has $B$ buffers for the join: $B-2$ of them hold the outer table (the table with fewer pages is the outer one), one scans the inner table, and the last buffers the join output. The outer table is thus split into $\lceil M/(B-2) \rceil$ chunks, each triggering one inner scan; the cost is:

$$M + \left( \left\lceil \frac{M}{B-2} \right\rceil \times N \right)$$

A worked example: $M = 1000$, $m = 100{,}000$, $N = 500$, $B = 100$. The naive nested loop join costs $1000 + 100{,}000 \times 500 = 50{,}001{,}000$ I/Os; the block nested loop join needs only $1000 + \lceil 1000/98 \rceil \times 500 = 1000 + 11 \times 500 = 6500$ I/Os. At 0.1 ms per I/O that is roughly 1.4 hours versus about 0.65 seconds — four orders of magnitude apart.

### Index Nested Loop Join

The previous variants are slow for one root reason: to find matches they must sequentially scan the inner table. If one table already has an index on its join key, however, the DBMS can probe it directly with each outer tuple's key; the index may be pre-existing or built temporarily just for this join. The outer table is then the one without the index, and the inner table the one with it. If each probe costs a constant $C$, the total cost is:

$$M + (m \times C)$$

As long as $C$ is far below $N$ (a probe typically touches only a few pages), the index nested loop join beats brute-force scanning by a wide margin; of the three variants, it alone leans on an auxiliary data structure.

## 7.4 Sort-Merge Join

A sort-merge join first sorts both tables on their join keys — using the external merge sort from Lecture 5 — and then advances two cursors through the two sorted tables in lockstep, emitting matching pairs along the way, exactly like the merge step of mergesort.

The algorithm shines in two situations: one or both tables are already sorted on the join attribute (for example via a clustered index), or the query result must itself be sorted on the join key — the sorting effort is then reused rather than wasted. The worst case is that every tuple in both tables carries the same join value: each outer page must then be matched against the entire inner table, and the merge cost degenerates to $M \times N$. Real databases almost never look like this; when keys are mostly unique, the merge cost can be approximated as $M + N$.

Suppose the DBMS has $B$ buffers. Sorting table $R$ costs:

$$2M \times (1 + \lceil \log_{B-1} \lceil M/B \rceil \rceil)$$

and sorting table $S$ likewise:

$$2N \times (1 + \lceil \log_{B-1} \lceil N/B \rceil \rceil)$$

The merge phase reads both tables once more, costing $M + N$. The total cost is sorting plus merging.

Checking with the official notes' parameters: $M = 1000$, $N = 500$, $B = 100$. Since $\lceil M/B \rceil = 10$ and $\lceil \log_{99} 10 \rceil = 1$, sorting $R$ costs $2 \times 1000 \times 2 = 4000$ I/Os; likewise sorting $S$ costs $2 \times 500 \times 2 = 2000$ I/Os. Adding the merge cost $M + N = 1500$ gives 7500 I/Os in total, about 0.75 seconds at 0.1 ms per I/O.

## 7.5 Hash Join

A hash join uses a hash table to split tuples into smaller chunks based on the join attributes, cutting down the comparisons each tuple needs; it can only be used for equi-joins on the complete join key. The key observation: if $r \in R$ and $s \in S$ satisfy the join condition, their join attribute values are equal; that value hashes under $h_1$ to some bucket index $i$, so $r$ must sit in bucket $r_i$ of $R$ and $s$ in bucket $s_i$ of $S$. Tuples in $r_i$ therefore need to be compared only with tuples in $s_i$; all cross-bucket comparisons vanish.

### Basic Hash Join (Build/Probe, In-Memory)

The basic hash join runs in two phases. Phase 1, Build: scan the smaller table and populate, under hash function $h_1$ on the join attributes, a hash table that fits in memory; the keys are the join attributes, and the values depend on the implementation — full tuples or tuple ids, mirroring the early vs. late materialization trade-off. Phase 2, Probe: scan the other table, apply $h_1$ to each tuple's join attributes, and jump straight to the matching slot in the hash table; because collisions are unavoidable, the original join attribute values are still compared to confirm a true match.

A famous probe-phase optimization: while building the table, also construct a Bloom filter. This probabilistic data structure is small enough to live in the CPU cache and answers "is key $x$ in the hash table?" with either "definitely no" or "probably yes"; probes answered in the negative are skipped outright, saving disk reads that would never have matched. Passing such auxiliary metadata along is collectively called sideways information passing. Moreover, if the DBMS knows the outer table's size in advance it can use a static hash table; otherwise it must use a dynamically resized table or allow overflow pages.

### Grace Hash Join (Partitioned Hash Join)

The basic hash join requires the whole hash table to fit in memory; when it does not, the system must swap pages in and out at random, performing terribly and abusing the buffer pool. The Grace hash join extends it: hash both tables into partitions under $h_1$ and write the partitions to disk as needed. Phase 1, Partitioning: scan both tables and hash each tuple into its bucket; if a bucket still does not fit in memory, recursively subdivide it with a different hash function $h_2$ ($h_1 \ne h_2$) until every bucket fits. Phase 2, Probing: for each bucket index, fetch the corresponding partitions from both sides — they fit in memory — and run a nested loop join directly on them; if one key has so many matches that they overflow a single block, fall back to a block nested loop join for that key, trading random I/O for sequential I/O.

As for cost, the partitioning phase reads both tables once and writes them out once, $2(M+N)$ I/Os in all; the probing phase reads every partition back in, another $M+N$; in total:

$$3 \times (M + N)$$

There is also a hybrid hash join optimization that adapts between the basic and Grace variants: when keys are skewed, keep the hot partition in memory and compare it immediately instead of spilling it to disk. It is difficult to implement correctly and rarely seen in practice.

## 7.6 Cost Comparison and Choosing an Algorithm

The official notes compare the algorithms under one common set of parameters: $M = 1000$, $m = 100{,}000$, $N = 500$, $n = 40{,}000$, $B = 100$, 0.1 ms per I/O, with the sort cost taken as the $4000 + 2000$ I/Os computed above. The results:

| Algorithm | I/O Cost | Example |
| --- | --- | --- |
| Simple Nested Loop | $M + (m \cdot N)$ | ~1.4 hours |
| Block Nested Loop | $M + (M \cdot N)$ | ~50 seconds |
| Index Nested Loop | $M + (m \cdot C)$ | depends on $C$ |
| Sort-Merge | $M + N$ + sort cost | ~0.75 seconds |
| Hash | $3 \cdot (M + N)$ | ~0.45 seconds |

The block nested loop row counts one outer page per block; if all $B = 100$ buffers are used (98 pages per block), the cost drops to $1000 + 11 \times 500 = 6500$ I/Os, about 0.65 seconds — still behind the hash join.

For equi-joins the default choice is hashing: hash joins are almost always better than sort-based join algorithms. Sort-merge, however, is preferable when the data is non-uniformly distributed on the join key (hash buckets would skew), when the input is already sorted on the join key, or when the result must be sorted on the join key anyway. Good DBMSs use either, or both.

## 7.7 The Impact of Join Order

Join order affects cost at two levels. First, which table plays the outer role in a binary join: the nested loop family's cost formulas are not symmetric — the block nested loop join wants the table with fewer pages outside, and the index nested loop join requires the indexed table inside; pick the wrong sides and the cost can differ by orders of magnitude. Second, the association order of a multi-table join: $R \bowtie S \bowtie T$ can be computed as $(R \bowtie S)$ first and then joined with $T$, or as $(S \bowtie T)$ first and then joined with $R$, and the intermediate result sizes can be worlds apart. Choosing join orders belongs to query optimization, which gets its own lecture later; the takeaway here is that the same query plan can cost vastly different amounts depending on the order of execution.

## 7.8 Conclusion

Joins sit at the heart of query processing in relational databases, and a DBMS must keep a full toolkit of efficient algorithms ready: the nested loop family is the most general and can exploit indexes; sort-merge fits pre-sorted inputs and sorted outputs; the hash join is the default winner for equi-joins. There is no universal algorithm; the cost model and statistics decide.
