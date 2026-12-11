> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 5 (GPUs, TPUs, taught by Tatsu Hashimoto). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 5: GPUs and TPUs — Execution Model, Bandwidth, and Compute

This lecture pulls the training loop back down to hardware: every step of training a large language model is, in the end, thousands of warps moving bytes between tens of gigabytes of device memory and hundreds of TFLOPS of multiply-accumulate units. The GPU execution model and memory hierarchy are the foundation for the next three lectures (kernels, parallelism): why big matmuls saturate compute while elementwise ops cannot, why FlashAttention has to be written as a kernel that never touches the big matrix, and why distributed training is accounted in bytes of communication — all of it lands on one scale: which saturates first, compute or bandwidth?

### The execution model: from SMs to warps

An A100 consists of 108 streaming multiprocessors (SMs), each effectively a small SIMD machine. A kernel you launch (the formal subject of the next lecture) is split into thousands of thread blocks scheduled onto the SMs, and each block is further cut into warps of 32 threads. The warp is the GPU's true scheduling unit: the 32 threads of a warp execute the same instruction in lockstep (the SIMT model), and threads that take different branches must serialize through their paths (branch divergence). Each SM can host up to 2048 resident threads (64 warps), far more than its ALUs can issue in a cycle — the GPU uses thousands-way thread parallelism to hide the hundreds-of-cycles latency of each memory access: while one warp waits on data, the scheduler switches to another and keeps computing.

Memory efficiency is likewise settled per warp. If the 32 threads of a warp access a contiguous stretch of device memory (say, one row of a matrix), the hardware coalesces them into a few wide transactions (coalescing); if each thread pokes a scattered address, the transaction count multiplies and measured bandwidth can drop by an order of magnitude. "Adjacent threads access adjacent addresses" is not a style preference when writing kernels — it is a precondition for bandwidth utilization.

### The memory hierarchy: registers, shared memory, and HBM

The closer a store sits to the compute units, the smaller and faster it is. A100's hierarchy, from nearest to farthest:

| Storage level | Capacity | Bandwidth |
| --- | --- | --- |
| Registers (256 KB per SM) | up to 255 per thread, ~27 MB per chip | one per pipeline cycle, fastest |
| Shared memory / L1 (192 KB per SM) | tens of KB per block, programmer-managed | aggregate on the order of 20 TB/s |
| L2 cache | 40 MB per chip | ~5 TB/s |
| HBM2e device memory | 40/80 GB | 1.555 TB/s (40 GB SKU) |

The key intuition is that adjacent levels differ by an order of magnitude, and registers versus HBM by three: every round trip a datum makes between HBM and the arithmetic units costs hundreds of times more than keeping it in shared memory. So a kernel writer's first instinct is to tile — copy the data you will reuse into shared memory once, compute on it up close, and write the result back. The next lecture's Triton block programming model is, at heart, writing this "load — compute — store" loop as code.

### The roofline: arithmetic intensity decides what you are

How many FLOPs per second a kernel can deliver is capped by two ceilings: peak compute $P_{\max}$ and memory bandwidth $\mathrm{BW}$. Define arithmetic intensity as the floating-point operations performed per byte of device memory moved; attainable performance is the smaller of the two limits:

$$
\mathrm{AI} = \frac{\mathrm{FLOPs}}{\mathrm{bytes}}, \qquad
P_{\text{attainable}} = \min\!\left(P_{\max},\; \mathrm{BW} \times \mathrm{AI}\right)
$$

Below some cutoff intensity the kernel is bandwidth-bound (time goes to moving data); above it, compute-bound (the multiply-accumulate units saturate first). The cutoff is the ridge point. Plugging in the A100 numbers — 312 TFLOPS dense bf16 peak, 1.555 TB/s HBM bandwidth:

$$
\mathrm{AI}^{*} = \frac{P_{\max}}{\mathrm{BW}} = \frac{312 \times 10^{12}\ \mathrm{FLOP/s}}{1.555 \times 10^{12}\ \mathrm{B/s}} \approx 200.6\ \mathrm{FLOP/B}
$$

Bookend it with two extremes. A big GEMM (say $8192\times 8192\times 8192$) reads A and B once and reuses them many times, so its arithmetic intensity is in the thousands: compute-bound, and the optimization goal is to keep the tensor cores fed. An elementwise op (bias add, activation) does one or two operations per number it reads and writes back: intensity about 0.25 FLOP/B, bandwidth-bound — computing faster is useless, because the time is all spent moving data. The row-wise softmax inside attention belongs to the second camp, which is exactly the target of the next lecture's FlashAttention.

### Tensor cores and bf16/tf32

The general-purpose CUDA cores deliver only 19.5 TFLOPS of fp32 multiply-accumulate; the tensor core is a purpose-built matrix multiply-accumulate unit: on A100, bf16 and fp16 inputs both reach 312 TFLOPS (dense), and tf32 reaches 156 TFLOPS. The standard recipe for training large models puts weights and activations in bf16 (8-bit exponent, 8-bit mantissa — the same dynamic range as fp32): the precision loss is barely visible in final metrics, while throughput is an order of magnitude above fp32; tf32 is the no-code-changes default that already reaches tensor cores. The lecture stresses repeatedly: these are **dense** numbers; 2:4 structured sparsity doubles them to 624 TFLOPS, but that is a marketing figure — normal training never uses it.

### Worked examples: the ridge point, a big GEMM, and MFU

Put the magnitudes into a program and run it (using the published A100 40 GB specs):

```python
# A100 (40 GB, SXM): dense bf16 peak 312 TFLOPS, HBM bandwidth 1.555 TB/s
peak, bw = 312e12, 1.555e12
print(f"ridge point AI* = peak / bw = {peak / bw:.1f} FLOP/B")

# MFU 50%: the throughput a real training run actually achieves
print(f"achieved throughput = {312 * 0.5:.0f} TFLOPS")

# Big square GEMM (M = N = K = 8192, bf16): read A and B once, write C once
M = N = K = 8192
flops, bytes = 2 * M * N * K, (M*K + K*N + M*N) * 2
print(f"GEMM: {flops:.2e} FLOP over {bytes:.2e} B -> AI = {flops/bytes:.0f} FLOP/B")
print(f"GEMM time: compute-bound floor {flops/peak*1e3:.2f} ms vs memory floor {bytes/bw*1e3:.3f} ms")

# Elementwise ReLU over the same square matrix: read once, write once
n = M * N
print(f"ReLU: {n} FLOP over {4*n} B -> AI = {n/(4*n):.2f} FLOP/B")
```

The standard yardstick for real training efficiency is MFU (model FLOPs utilization): the theoretical FLOPs (forward $2ND$, backward $4ND$, total $6ND$) divided by the product of wall-clock time and peak compute:

$$
\mathrm{MFU} = \frac{6ND}{t \cdot P_{\max}}
$$

Actual output: ridge point 200.6 FLOP/B; MFU 50% corresponds to 156 TFLOPS — practice question 3 is exactly $312\times 0.5=156$. The $8192^3$ GEMM does $1.10\times 10^{12}$ FLOP while moving only $4.03\times 10^{8}$ B — intensity 2731 FLOP/B, compute floor 3.52 ms versus memory floor 0.26 ms: textbook compute-bound. The same matrix run through an elementwise ReLU has intensity 0.25 FLOP/B, nearly three orders of magnitude below the ridge point: pure bandwidth-bound. Typical large-model training runs at 30%–60% MFU; what is missing hides in kernel launch overhead, bandwidth-bound operators, and multi-GPU communication.

### TPUs: the systolic-array answer

TPUs take the other route: trade generality for maximal matmul throughput. The core is a systolic array (the MXU) — data is pumped in at one edge and advances through the array beat by beat, multiplying and accumulating against weights resident in place; one load of data participates in many beats of compute, naturally friendly to the high arithmetic intensity of big GEMMs. The price is a simple control path: less flexible than a GPU for irregular operators (embedding lookups, dynamic shapes). For workloads like LLM training, where the overwhelming majority of time goes to GEMMs, TPUs and GPUs are two implementations of the same roofline chart: arithmetic intensity, the memory hierarchy, and the bandwidth wall carry over to TPUs unchanged.

### Common pitfalls

- **Marketing peaks versus dense peaks**: spec sheets love to quote "624 TFLOPS" for the A100 — that is the 2:4 structured-sparsity figure; dense bf16 is 312 TFLOPS. Always use dense numbers for MFU accounting and hardware comparisons, or utilization comes out doubled.
- **Unmerged tiny operators**: a kernel launch costs microseconds of fixed overhead; launch hundreds of elementwise ops in sequence and the GPU spends most of its time waiting for instructions rather than computing. Fuse what can be fused — that is precisely what the next lecture's fused kernels are for.
- **Benchmarking without locked clocks**: GPUs downclock dynamically; lock the core clock with `nvidia-smi -lgc` before measuring, or thermal throttling turns a 10% real gap into an apparent 30%.
- **Optimizing compute on a bandwidth-bound operator**: for elementwise and normalization ops the time is in moving bytes, not in arithmetic — the lever is moving less data (fusion, in-place ops, lower-precision storage), not computing faster.
- **Uncoalesced access without knowing it**: scattered per-thread addresses inside a warp defeat coalescing and crater bandwidth utilization; make adjacent threads access adjacent addresses first, then confirm achieved bandwidth with a profiler.

### Practice and self-check

First go back to [this lecture's item](/courses/cs336/learn/gpus) and clear the three practice questions: what limits a big GEMM versus an elementwise op, and how many TFLOPS an A100 actually delivers at 50% MFU. Then open [Assignment 2, "Systems"](/workspace/cs336/a2-systems) in the workspace — its memory-accounting and parallel-strategy tasks turn this module's back-of-envelope calculations into judgeable programs; the profiling part of the official Assignment 2 needs a real GPU with PyTorch, so pair it with the official repo and a cloud GPU. Closing the notes, you should be able to answer without looking anything up: how to compute the ridge point, why a big GEMM is compute-bound, and where an elementwise op loses.
