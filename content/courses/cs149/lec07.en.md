# Lecture 7: GPU Architecture and CUDA Programming

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

A CPU is designed to finish **one** thread's work as fast as possible (latency-oriented); a GPU goes the other way: a single thread may run slowly, but as long as a flood of threads is queued behind every instruction, aggregate throughput soars (throughput-oriented). The flood is delivered by **multithreading**: each core keeps dozens of warps in flight, and when one warp stalls on a memory access, the hardware instantly switches to the next — the hundreds of cycles of memory latency are **hidden** by switching, not **shortened** by big caches. CUDA is NVIDIA's programming model for this machine: write the program as "do the same thing to every element" and leave the organization and scheduling to the hardware. This lecture works out the architecture and the programming model, laying the ground for Lecture 8's data-parallel primitives.

## Throughput-Oriented vs. Latency-Oriented

The same transistor budget, two spending styles: a CPU spends most of it on out-of-order execution, branch prediction, and big caches, all in service of single-thread latency; a GPU spends most of it on ALUs, with simple control and small caches, filling idle slots with many times more threads.

| Aspect | CPU (latency-oriented) | GPU (throughput-oriented) |
| --- | --- | --- |
| Cores | Few and strong (a handful to dozens) | Many and simple (thousands of tiny cores) |
| Per-core control | Out-of-order execution, branch prediction | In-order, lock-step execution |
| Caches | Large (tens of MB), built for reuse | Small (tens of KB per SM), built for bandwidth aggregation |
| Coping with memory latency | Shrink it: caches + prefetch | Hide it: switch to another warp |
| Resident threads | 1–2 per core | Dozens of warps per core |

One sentence summarizes it: **the CPU shortens latency with caches; the GPU hides latency with multithreading**. The GPU wins only when the program offers enough parallel work to keep the machine fed — without enough threads, "hiding latency" degenerates into idling.

## SIMT and Warps

A GPU's unit of scheduling is the **warp**: 32 threads bundled onto one fetch/decode pipeline, each with its own register set. The execution style is called **SIMT** (single instruction, multiple threads): formally each thread has its own program counter, but the hardware runs them lock-step, close to SIMD. The threads of a block are sliced into warps of 32:

$$
\text{warp size} = 32, \qquad \text{warps per block} = \left\lceil \frac{\text{threads per block}}{32} \right\rceil
$$

**Warp divergence**: when the 32 threads of one warp take different sides of an `if/else`, the hardware cannot split and run them apart — it runs **both** sides serially, each pass activating only the threads that took that side and masking the rest. Divergence is not an error, but the two sides' times add up; arranging branches so a whole warp takes the same side is a basic kernel-writing skill.

## The CUDA Programming Model

CUDA organizes threads in three levels: **grid → block → thread**. A kernel is one function broadcast to every thread (SPMD style); each thread computes its own global index from built-in variables and handles "its share" of the elements:

```cuda
// SAXPY: y[i] = a * x[i] + y[i], one thread per element
__global__ void saxpy(int n, float a, const float *x, float *y) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n)
    y[i] = a * x[i] + y[i];
}
// launch: (N + 255) / 256 blocks of 256 threads each
saxpy<<<(N + 255) / 256, 256>>>(N, 2.0f, dx, dy);
```

Synchronization works inside a block: `__syncthreads()` is a block-wide barrier, used with on-chip shared memory for intra-block cooperation (tiled matrix multiply, say). Between blocks the hardware offers **no** synchronization — no global barrier exists, and different blocks land on different SMs at different times. That is precisely why a launch usually contains far more blocks than SMs (**over-subscription**): the scheduler interleaves memory-bound and compute-bound warps to keep the machine full.

## The Memory Hierarchy and Coalesced Access

The CUDA programmer's view of memory, from fastest to slowest:

- **Registers**: private per thread, fastest; capped at about 255 per thread — beyond that they "spill" to local memory and performance craters.
- **Shared memory**: on-chip SRAM private to a block (tens of KB per SM); low latency, high bandwidth, the stage for intra-block cooperation (tiling, exchange).
- **L1/L2 caches**: L1 is per SM (often sharing the same SRAM as shared memory); L2 is shared by the whole GPU.
- **HBM (device memory)**: the main memory — large capacity, terabytes per second of bandwidth, but hundreds of cycles per access; every "hiding latency" trick in this lecture aims at it.

**Coalesced access**: when the 32 threads of a warp touch 32 **consecutive** addresses (32 × 4 B = 128 B), the hardware merges them into one (or very few) memory transactions; strided, power-of-two-strided, or scattered patterns shatter into up to 32 separate transactions and knock effective bandwidth down by an order of magnitude. The first performance rule of CUDA: **adjacent threads shall access adjacent addresses**.

```cuda
__global__ void copyCoalesced(const float *in, float *out, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) out[i] = in[i];          // consecutive threads, consecutive
}                                      // addresses: one coalesced access

__global__ void copyStrided(const float *in, float *out, int n, int stride) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) out[i] = in[i * stride]; // each thread jumps: up to 32
}                                      // separate memory transactions
```

## Occupancy

The number of warps resident on one SM at once is capped (say 48 or 64), constrained by three resources: total registers, total shared memory, and block slots. **Occupancy** is defined as:

$$
\text{occupancy} = \frac{\text{resident warps per SM}}{\text{maximum resident warps per SM}}
$$

High occupancy means a deep pool of warps to switch to after a memory stall, so latency stays hidden. The usual levers: cap per-thread registers (avoid spills), use less shared memory, pick common block sizes like 128–256. But more is not automatically better: instruction-level parallelism (ILP) within a warp hides latency too, and a kernel can be occupancy-high yet ILP-low and still starve the memory system. Occupancy is an important gauge, not the goal.

## Summary

- The GPU is a throughput-oriented processor: simple cores plus a flood of threads, hiding latency by switching rather than shortening it with caches.
- The warp, 32 threads, is the unit of scheduling; SIMT runs it lock-step; divergence serializes both sides, and their times add.
- CUDA organizes threads as grid/block/thread; `__syncthreads()` synchronizes within a block; cross-block order is left to over-subscription.
- The hierarchy is registers → shared memory → L1/L2 → HBM; coalescing needs adjacent threads on adjacent addresses.
- Occupancy — resident warps over maximum warps — is the capital for hiding latency, but not a sufficient condition for speed.

Lecture 8 distills the recurring patterns behind these kernels into the data-parallel primitives map, reduce, scan — the shared substrate of Spark SQL and GPU libraries.
