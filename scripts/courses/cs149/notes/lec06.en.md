# Lecture 6: Performance Optimization II: Locality, Communication, and Contention

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

Lecture 5 dealt with how to distribute work across workers; this lecture adds the other two legs: **locality and communication** (how expensive moving data is, and how to move less of it) and **contention** (workers crowding one resource). A parallel program is often not short on arithmetic but drowning in data movement: an L1 hit costs a few cycles, a cross-core communication hundreds, a cross-machine transfer microseconds to milliseconds. 15-418 sorts the extra costs into three buckets — **extra work (overhead), communication, contention** — and this lecture takes up the latter two, plus the first tool for shrinking them: locality.

## Locality: What "Cache-Friendly" Means

A processor does not touch memory directly; it goes through a cache hierarchy: a hit costs a few nanoseconds, a miss tens to hundreds, so "cache-friendly" often buys more than "fewer instructions." Locality has two faces: **temporal locality** — an address touched now will be touched again soon (loop indices, accumulators, the stack); and **spatial locality** — after an address is touched, its neighbors soon will be. Caches move data in **cache lines** (typically 64 bytes): streaming through a float array, one 64-byte line serves 16 elements per bus transaction. Contrast two summation loops:

- Walking a row-major matrix row by row: addresses advance contiguously, good spatial locality, all 16 floats of a line get used.
- Walking it column by column: each step skips $N$ elements (strided access), only 1 of the 16 floats in a line is used, the other 15 hauled for nothing.

Three rules of thumb: traverse data in memory-layout order; keep hot data resident in registers and L1; avoid pointer chasing (linked lists and random hashes are cache killers). They are the foundation for the tiling and communication minimization below.

## Tiling: Manufacturing Reuse on Purpose

Consider matrix multiply $C = A \times B$ ($N \times N$). The naive triple loop fixes an output $C[i][j]$ and sweeps row $i$ of $A$ and column $j$ of $B$; once the matrices outgrow the cache, columns of $B$ are hauled over and over, for a total traffic of about $2N^3$ words. **Tiling** cuts $A$, $B$, and $C$ into $T \times T$ blocks, loads a block into the cache, and finishes every multiply-add it contributes to — each word is hauled once and reused $T$ times:

$$
D_{\text{naive}} = 2N^3 \ \text{words}, \qquad D_{\text{tiled}} = \frac{2N^3}{T} \ \text{words}
$$

(Derivation: one $T \times T$ output tile reads $2TN$ input words; there are $(N/T)^2$ tiles; the product is $2N^3/T$.)

```cpp
// Tiled matrix multiply: C = A * B (boundary handling omitted)
for (int ii = 0; ii < N; ii += T)
  for (int jj = 0; jj < N; jj += T)
    for (int kk = 0; kk < N; kk += T)
      for (int i = ii; i < ii + T; ++i)
        for (int j = jj; j < jj + T; ++j) {
          float sum = 0.f;
          for (int k = kk; k < kk + T; ++k)
            sum += A[i][k] * B[k][j];
          C[i][j] += sum;
        }
```

Tiling removes no multiply-adds; it turns "hauling the same data repeatedly" into "haul once, use $T$ times." Larger $T$ means more reuse, bounded by cache capacity and associativity. The same idea also serves multicore (saving the bus) and clusters (saving network traffic).

## A Cost Model for Communication

The most primitive form of inter-thread communication is message passing: one side `send`s, the other `recv`s. Pricing takes two measurements. The **zero-byte ping-pong**: bouncing an empty message between two processors yields the round-trip latency $t_{pp}$, the per-message fixed cost $t_0$ (routing, protocol stack, handshake; usually $t_0 \approx t_{pp}/2$). **Bandwidth from large messages**: beyond some size the time grows linearly with length, the inverse slope being the bandwidth $B$. Together, the classic per-message cost model:

$$
t(L) = t_0 + \frac{L}{B}
$$

Read it as: small messages are dominated by the fixed term $t_0$ (sending 1 byte costs about the same as 1 KB), large messages by $L/B$. Corollaries: batch when you can (accumulate 1000 small updates into one big message); and bandwidth is a machine-wide scarce resource — traffic that grows with processor count hits the wall quickly.

## Synchronous, Asynchronous, and Pipelined Overlap

A `send` comes in two flavors. A **synchronous** send blocks until the receiver takes the message, exposing the whole latency on the critical path; an **asynchronous** (non-blocking) send hands the message to the communication system and returns, letting compute overlap the transfer. Latency cannot be eliminated, only **hidden**: double buffering (compute the current block while prefetching and sending the next) and slicing large messages into a pipeline are the standard tricks. Under ideal overlap, total time degrades from "compute + communicate" to "the larger of the two, plus a little exposed remainder":

$$
t_{\text{total}} \approx \max(t_{\text{comp}},\, t_{\text{comm}}) + t_{\text{exposed}}
$$

Programs that exchange only local boundary data (ghost cells in grid simulations, image-processing pipelines) overlap naturally: post the boundary first, compute the interior meanwhile. Asynchrony is a performance trick only; the synchronizations correctness demands — confirming receipt, producer–consumer handshakes — cannot be skipped.

## Contention: Hotspots and Locks

The third overhead is **contention**: many workers crowding one resource drag a parallel section back toward serial. One frequent pattern is the **hotspot**: every thread atomically updates the same address (say, one global counter); the line ping-pongs between cores and throughput collapses toward the serial rate.

The other pattern is **lock contention**: everyone queues for the same lock, the critical section becomes a serial segment, and the lock word itself is a fresh hotspot. The fix in both cases is to break the sharing apart: per-thread local accumulators merged at the end (a reduce); finer-grained or hash-sharded locks; CAS fast paths instead of heavy locks. The distinction from communication is worth memorizing: communication is the cost of data that must move; contention is the cost of queuing — and it manufactures extra coherence traffic too (Lecture 10 expands).

## Arithmetic Intensity: Move Less, Then Hide, Then Split

Condense the analysis into one number — **arithmetic intensity**: how many floating-point operations each moved byte buys:

$$
\mathrm{AI} = \frac{F}{D}
$$

$F$ is the total FLOPs and $D$ the total bytes moved. Every machine has a balance point, peak arithmetic rate divided by bandwidth: a program with AI below it is memory-bound, and more cores will not help; above it, the program is compute-bound. The recommended order of attack: **first reduce communication** (reorder accesses, tile, shrink $D$), **then hide latency** (asynchrony and prefetch, covering the waits with compute), **finally split contention** (spread hotspots and locks); tuning thread counts first is effort spent at the wrong layer.

## Summary

- Locality is a free lunch: sequential access, register and cache reuse, tiling.
- Tiling drops matrix-multiply traffic from $2N^3$ words to $2N^3/T$ words: haul once, use $T$ times.
- The communication model $t(L) = t_0 + L/B$: small messages are latency-bound, large ones bandwidth-bound.
- Synchronous communication exposes all the latency; async plus pipelining hides it behind compute.
- Hotspots and lock contention serialize parallel sections: reduce communication first, hide latency next, split contention last.

Lecture 7 pushes "hiding latency" to the extreme: the GPU keeps thousands of simple cores and a flood of resident threads, swallowing memory waits by constantly switching.
