# Lecture 15: Parallel Graph Processing, Accessing Memory, and Course Wrap-Up

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

Graphs are the most unruly common workload in parallel computing: the computation follows the data's topology, and memory access is unpredictable. The first half of this lecture covers graph programming models (vertex-centric, GAS, BSP) and CSR storage; the second half covers how DRAM really behaves — why graph programs stay slow; and the end ties the whole course together. This page is an unofficial association write-up and no substitute for the lectures.

## Why Graphs Are Hard

Graph algorithms (BFS, PageRank, shortest paths) are the opposite of image processing and dense linear algebra: they hit nearly every weak point of the memory system at once. Irregular access: the next vertex to visit depends on the adjacency list just read, defeating prefetchers. Load imbalance: degrees follow a power law — the neighbors of a popular vertex outnumber a cold vertex's by thousands, so any even partition hands someone a giant chunk. Communication-dense: every edge means read a neighbor, compute, write back, so arithmetic intensity (operations per byte moved) is tiny and the program is memory-bound. These three difficulties stack, and the optimization space for graph programs lives mostly in "move less data, make irregular access regular".

## Programming Models: Vertex-Centric and BSP

The vertex-centric style writes the program as each vertex's local behavior — receive messages from neighbors, compute a new state, send messages to neighbors: the three GAS phases (Gather, Apply, Scatter). The edge-centric model makes the edge stream the protagonist, reading (u, v) pairs one by one and updating both ends. Both models push the irregularity into the runtime; the programmer writes only per-vertex or per-edge logic.

The execution chassis is usually bulk synchronous parallel (BSP): computation is cut into supersteps; within a superstep vertices compute independently, and a global barrier ends the step; messages sent in superstep k become visible only in step k+1. Each round's result is deterministic and reason-friendly, but the barrier waits for the slowest, amplifying imbalance round after round. Level-synchronous BFS is the prototype of BSP: the layer-k vertex set (the frontier) satisfies

$$
F_{k+1} \;=\; \bigl\{\, v \notin \bigcup_{j \le k} F_j \;:\; \exists\, u \in F_k,\ (u,v) \in E \,\bigr\}
$$

## CSR: Compressed Adjacency and Locality

The standard graph storage is an adjacency list, but one pointer per edge wastes half the memory and shatters locality. CSR (compressed sparse row) uses two arrays: offsets records the starting index of each vertex's neighbor segment (|V|+1 entries), and edges lays out every neighbor id flat (2|E| for an undirected graph). The same graph then costs half the memory, neighbors sit contiguously (prefetch-friendly), and cache lines are fully utilized. The price: no dynamic insertion or deletion — rebuild on change — which is perfectly fine for static graphs (analysis snapshots of social networks or the Web).

## How DRAM Actually Behaves

Why is BFS-by-pointer-chasing slow? The answer lives inside DRAM. DRAM is organized as channels, ranks, and banks; within a bank, a row must be activated into the row buffer before column accesses read data out. Hitting an already-open row costs only the column-access latency; switching rows first precharges the old row closed, then activates the new one:

$$
T_{\mathrm{hit}} \approx t_{\mathrm{CL}}, \qquad T_{\mathrm{miss}} \approx t_{\mathrm{RP}} + t_{\mathrm{RCD}} + t_{\mathrm{CL}}
$$

A row conflict runs about three times slower than a row hit; add the poor bandwidth utilization of single accesses, and pointer-chasing graph traversal commits all three sins at once: random addresses, a few bytes per request, and a dependency chain (the next address needs the previous data back) — the textbook latency-bound case. Relief comes from bank-level parallelism and memory-level parallelism (keep misses to different banks outstanding at the same time); software prefetch is useless for random access, so the only cure is changing the algorithm and the layout (CSR, vertex reordering) to make access regular.

## Course Wrap-Up

The course has a single through-line: **beneath the abstraction is the machine**. Threads, ISPC, CUDA, Spark, transactions — each abstraction promises "write parallel, performance comes"; but performance does not come from the abstraction itself, it comes from the machine underneath: caches and locality, coherence protocols and memory ordering, the cost of synchronization, memory bandwidth and latency, the throughput design of GPUs, networks and clusters. Abstractions buy you productivity; the machine decides your performance; the engineer's craft is knowing both: write the program correctly with abstractions, then make it fast by understanding the machine. Hence the course's definition: **performance = correctness + efficiency** — prove it right first, then make it efficient, and back every optimization with a measurement.

One last piece of advice: finish Assignment 4 (graphs + shared memory, which ties the whole course together), and against the official PA write a performance report — what you measured, what you changed, why it helped (or did not); keep that report, it is the real deliverable of this course. Parallel hardware and languages will keep changing (heterogeneous chips, DSLs, accelerator generations), but the kernel "understand the machine before you talk parallel" does not age.

## Summary

- Graph parallelism has three hard parts: irregular access, load imbalance (power-law degrees), communication density; optimization is a fight against all three.
- Vertex-centric + GAS + BSP is the mainstream model: a barrier per round, messages visible next round, frontiers advancing level by level.
- CSR trades two flat arrays for half the memory and contiguous neighbors; a DRAM row conflict is about three times slower than a row hit, and pointer chasing is latency-bound.
- The course's through-line: understand the machine beneath abstractions; performance = correctness + efficiency; finish Assignment 4 and write the performance report.

The course ends here: nail Assignment 4 and the performance report, and carry "correct first, fast second, measured always" into every line of parallel code you write from now on.
