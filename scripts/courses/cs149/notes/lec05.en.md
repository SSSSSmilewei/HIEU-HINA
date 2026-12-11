# Lecture 5: Performance Optimization I: Work Distribution and Scheduling

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

A working parallel program is only the first step; the performance wall it usually hits first is imbalance: some threads finish early and idle while others queue into the night. This lecture is about spreading work evenly — static blocked and interleaved partitions, dynamic self-scheduling with an atomic counter, then work stealing — and about accounting for the synchronization cost of each.

## Where Imbalance Comes From

Three sources. First, the work itself is uneven: Mandelbrot set rendering, the main scene of the original course Assignment 1, spends per point as many iterations as it takes the point to escape, and row costs differ by orders of magnitude — equal rows do not mean equal work. Second, the machine is uneven: clock frequencies, system interference, and SMT sibling threads sharing execution units make identical code take different time on different cores. Third, the amount of work is unknown up front: tasks whose cost varies with input (like network requests) cannot be scheduled in advance. Total time is set, approximately, by the busiest thread:

$$
T \approx \max_{i} W_i + T_{\text{sync}}
$$

$$
\text{speedup} \approx \frac{W_{\text{total}}}{\max_{i} W_i + T_{\text{sync}}}
$$

where $W_i$ is the work assigned to thread $i$ and $T_{\text{sync}}$ is synchronization overhead. Scheduling strategies come in two families: static (the assignment is fixed before the run) and dynamic (work is claimed at run time).

## Static Partitioning: Blocked and Interleaved

Static blocked partitioning: each thread takes a contiguous range. Locality is best — neighboring elements share cache lines and the walk follows the lines — but when cost varies gradually with position (light rows first, heavy rows last), imbalance is glaring. Interleaved (cyclic) partitioning: threads take turns (thread 0 takes rows 0, P, 2P, …; thread 1 takes 1, P+1, …), which flattens gradually varying loads; the price is losing spatial locality and stepping on false sharing: two threads update their own counters, logically sharing nothing, but the two variables sit in the same 64-byte cache line, so the coherence protocol bounces that line back and forth between the cores and performance collapses — the fix is padding and alignment so each thread's writes own their cache line. The chunk size (the run of consecutive items claimed at once) is the knob between the two extremes: chunk = N/P is pure blocking, chunk = 1 is pure interleave, and values in between tune between locality and balance. Feel it with a verifiable set of numbers (8 rows of increasing cost 100, 200, …, 800, total work 3600, 2 threads):

| Scheme | Thread 0 | Thread 1 | Busiest | Speedup |
|---|---|---|---|---|
| Blocked | 1000 | 2600 | 2600 | ≈1.39× |
| Interleaved | 1600 | 2000 | 2000 | 1.8× |
| Ideal | 1800 | 1800 | 1800 | 2.0× |

(The numbers are easy to check: blocking gives 100+200+300+400 = 1000 versus 500+600+700+800 = 2600; interleaving gives 100+300+500+700 = 1600 versus 200+400+600+800 = 2000.) On a gradually varying load, interleaving lifts the speedup from 1.39 to 1.8 — but still short of the ideal 2.0: static schemes know positions, not real row costs. Mandelbrot's row costs are neither gradual nor predictable, so no static cut is safe, and that is where dynamic scheduling takes over.

## Dynamic Self-Scheduling: An Atomic Counter and a Chunk

Dynamic self-scheduling: keep one global atomic counter; whenever a thread finishes its current block, it claims a fresh chunk of work (chunk rows) with one atomic increment, until the work runs out. Balance comes for free: fast threads claim more, slow threads less. The cost is synchronization: every claim is a global atomic operation contending for shared traffic. The number of claims is

$$
N_{\text{grabs}} = \left\lceil \frac{N}{\text{chunk}} \right\rceil
$$

With 1000 rows and chunk = 25, that is only 40 atomic claims (verified by a quick script); with chunk = 1 it is 1000 — synchronization can eat a visible fraction of performance, and in the extreme the atomic operations queue up and become the new bottleneck. Large chunk: cheap synchronization, but the last batch may keep early finishers waiting; small chunk: good balance, but the per-item claim cost grows. There is no universal optimum; tune to the variance of the load.

## Work Stealing: Steal from the Tail

Work stealing is the upgraded form of dynamic scheduling — used by Cilk, TBB, and the task system you build in Assignment 2. Each thread owns a double-ended queue (deque): it pushes and pops on one end like a local stack, while idle threads steal from the other end of somebody else's queue. Two clever touches. First, what a thief steals from the tail is usually a large subtask freshly pushed by recursive subdivision, so one theft lasts a long while — the fixed cost of stealing is amortized over a big chunk of work. Second, the owner works one end while thieves grab the other, so they rarely collide and lock contention stays low. The result: imbalance is repaired automatically by theft, the stolen task and its data tend to be near the thief, and synchronization overhead is amortized — spreading fixed scheduling cost over as much work as possible is the shared goal of every scheduler.

## Summary

- Three sources of imbalance: uneven work itself (Mandelbrot row costs span orders of magnitude), uneven machines, and work unknown before the run.
- Static blocking keeps locality; interleaving flattens gradual loads but hurts locality and invites false sharing; the chunk size is the knob in between.
- Dynamic self-scheduling: an atomic counter hands out chunks — good balance, and synchronization cost grows as the chunk shrinks.
- Work stealing: deques stolen from the tail, big steals amortizing the theft cost — the de facto standard for dynamic balance.

The next lecture turns to the memory system: locality, communication, and contention, completing the map of performance optimization.
