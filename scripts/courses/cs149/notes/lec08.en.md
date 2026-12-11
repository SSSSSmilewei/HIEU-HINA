# Lecture 8: Data-Parallel Thinking

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

After a few weeks of CUDA one notices that the endless variety of kernels keeps reusing a handful of patterns: do the same thing to every element, read by index table, write by index table, halve and merge, prefix-accumulate. This lecture formalizes that **data-parallel thinking**: **map, gather, scatter, reduce, scan**, and what they compose into — compact, segmented operations, parallel sorting. These primitives are not just GPU idiom: Spark SQL's relational operators, vectorized database execution, and sparse structures in machine learning all sit on the same bricks. The in-site Assignment 3 is built around them.

## map, gather, scatter

Three basic "shapes": **map** is element-wise — output $i$ depends only on input $i$; **gather** indexes by an *input-address table*: output $i$ reads $in[\text{src}[i]]$, read-only, so no conflicts; **scatter** indexes by an *output-address table*: it writes $in[i]$ to $dst[i]$, several elements may hit the same address, and a conflict rule must be defined (who wins? accumulate? or simply declared undefined behavior).

```cpp
// map: element-wise, embarrassingly parallel
for (int i = 0; i < n; i++)
  out[i] = f(in[i]);
// gather: indexed reads (no conflicts possible)
for (int i = 0; i < n; i++)
  out[i] = in[src[i]];
// scatter: indexed writes (conflicts must be resolved)
for (int i = 0; i < n; i++)
  dst[d[i]] = in[i];
```

map is the freest parallelism: zero dependencies among elements, any thread count works. gather is naturally parallel and conflict-free, but when `src` jumps around, the accesses have no locality at all. scatter is the only one with correctness to worry about: CUDA's atomic adds, key-bucketed writes, and histogram counting all hide behind it; many frameworks deliberately rewrite scatter as gather + compact to dodge conflicts.

## reduce: Divide-and-Conquer Reduction

$sum = x_0 + x_1 + \dots + x_{N-1}$ looks thoroughly sequential (the accumulator depends on the previous step), but addition is **associative**, so values can be paired up and halved layer by layer, growing a reduction tree:

$$
\text{steps} = \log_2 N, \qquad \text{work} = N - 1
$$

```cpp
// pairwise tree reduce (in place): result ends up in a[0]
for (int stride = 1; stride < n; stride *= 2)
  for (int i = 0; i + stride < n; i += 2 * stride)
    a[i] = a[i] + a[i + stride];
```

Level 0 offers $N/2$ additions at once; parallelism halves every level, and the last level is inherently serial — "the root of the tree is serial" is reduction's inborn shape, so do not chase perfection. Two reminders: floating-point addition is not strictly associative, so a tree sum may differ in rounding from a serial one (often it is *more* accurate); and reduce generalizes to any associative operator — min/max, matrix multiply, set union — **find the associative law, and you have found the key to parallelization**.

## scan: Prefix Sums

The prefix sum $out[i] = x_0 + \dots + x_i$ (inclusive) or $out[i] = x_0 + \dots + x_{i-1}$ (exclusive) is even more thoroughly sequential: every output depends on all inputs before it. That a parallel scan exists at all is this lecture's most counterintuitive — and most useful — result: address computation, bucketing, and stream compaction all stand on it. Two classic algorithms trade differently. **Hillis–Steele** (inclusive): each round, $x_i$ gains the element $i - \text{stride}$ places to its left, and the stride doubles every round:

$$
\text{Hillis--Steele: } \text{steps} = \log_2 N, \qquad \text{work} = N \log_2 N
$$

Run it on $[1, 2, 3, 4]$: stride 1 gives $[1, 3, 5, 7]$, stride 2 gives $[1, 3, 6, 10]$. The step count is optimal ($\log N$ rounds), but every round adds across the whole array, so total work is $\log N$ times the serial version — the textbook case of **trading work for steps**. **Blelloch** (exclusive): the up-sweep is exactly the tree reduction above, stashing partial sums into the back half of the array; the down-sweep starts from the identity 0 and redistributes those partial sums back to every position, right to left:

$$
\text{Blelloch: } \text{work} = 2(N-1) = O(N), \qquad \text{steps} = 2\log_2 N
$$

The exclusive scan of the same $[1, 2, 3, 4]$ is $[0, 1, 3, 6]$. Work $2(N-1)$ is the same order as serial while steps stay $O(\log N)$ — use Blelloch when data is large and scan sits on the hot path; Hillis–Steele is fine when convenience or small sizes matter.

## compact and Segmented Scan

**compact** (stream compaction): pack the qualifying elements to the front while keeping their relative order — "keep the positive numbers," say. Three steps:

- `map` out a 0/1 flag array (who stays);
- run an **exclusive scan** on the flags to get each survivor's destination index (how many survivors precede it);
- one `scatter` moves each element to its slot.

Zero-removal, sparsification, filters, histogram-bucket cleanup — all compact in costume. **Segmented scan** handles variable-length structures: flatten a list of lists into one array, give each element an "am I a segment head?" flag, and make the scan restart at segment boundaries — the equivalent of an independent scan/reduce per segment. Database aggregation by row group, graph algorithms over each vertex's adjacency — they compile to segmented primitives.

## The Idea of Parallel Merge Sort

Merge sort is naturally divide-and-conquer: the two halves **sort fully in parallel**; the hard part is the merge. Two common lines of attack: parallel merging — each element binary-searches the other half for "how many elements are smaller than me," the two ranks add up to the final index, one scatter away (merge rewritten as rank + scatter); or comparison networks (e.g., bitonic sort), which use $O(\log^2 N)$ steps of a fixed swap pattern and feel very hardware-like. The point is not which to pick, but the experience: **even the apparently serial "merge" can be re-expressed as a composition of the primitives**.

## Why These Primitives Are the Substrate

Look around: Spark SQL's filter is compact, join is gather (or hash scatter), group-by aggregation is segmented reduce; GPU libraries (Thrust, CUB) package sort/reduce/scan as APIs; vectorized database engines, sparse matrix multiply, and graph algorithms are all assembled from these bricks. Learning to interrogate a serial program with "could map/reduce/scan express this?" is the parallel programmer's biggest upgrade in thinking — every task of the in-site Assignment 3 is one such translation exercise.

## Summary

- map/gather/scatter are the three basic bricks; only scatter needs conflict rules.
- reduce builds a tree out of associativity: $\log_2 N$ steps, $N-1$ operations.
- scan: Hillis–Steele takes $\log_2 N$ steps but $N\log_2 N$ work; Blelloch $2(N-1)$ work and $2\log_2 N$ steps.
- compact = flags + exclusive scan + scatter; segmented scan pulls variable-length structures back into the primitive world.
- Merge sort's merge can be rewritten as rank + scatter or comparison networks.
- These primitives are the common substrate of Spark SQL, GPU libraries, and database engines.

Lecture 9 lifts the primitives to cluster scale: data no longer shares memory, and the programming model becomes immutable datasets and lineage — enter Spark.
