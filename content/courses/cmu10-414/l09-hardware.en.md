> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

The first eight lectures care about "what to compute": automatic differentiation computes gradients for us, the optimizer decides where to go, and the network architecture defines the function family. This lecture cares about "how fast it computes". The same mathematical formula is equivalent to everyone on paper, but when executed on different hardware, the speed can differ by several orders of magnitude—what differs is often not the computation itself, but **data movement**. Official course lectures 11, 12, and 13 (hardware acceleration, GPU architecture, and implementation walkthrough) are merged into this page, and there is only one main thread: the performance bottleneck of modern deep learning is mostly not in the compute units, but on the path of moving numbers from memory to the compute units. Section 2 builds intuition for the latency orders of magnitude of the memory hierarchy; Section 3 covers two weapons of the CPU—SIMD vector instructions and blocked matrix multiplication—and walks completely through the derivation that reduces the memory traffic of matrix multiplication from $3N^3$ to $O(N^3/\sqrt{M})$; Sections 4 and 5 move to the GPU: warps and coalesced access, tree reduction on shared memory, and blocked matrix multiplication; Section 6 uses the Roofline model to turn "memory-bound or compute-bound" into an arithmetic problem that can be calculated. All numbers on this page are pedagogical values for building order-of-magnitude intuition; specific values vary with hardware generation and model.

## Memory Hierarchy and Cache

Modern computer storage is a pyramid: the closer to the compute units, the faster, the smaller the capacity, and the more expensive per unit. Using "how long it takes to fetch one number" as the yardstick, the typical latency of each level is shown in the following table.

| Memory level | Typical latency (order of magnitude) | Relative to DRAM | Typical capacity |
| --- | --- | --- | --- |
| Register | about 1 ns | 1/100 | several KB per core |
| L1 Cache | about 4 ns | 1/25 | 32–64 KB per core |
| L2 Cache | about 10 ns | 1/10 | hundreds of KB to several MB per core |
| L3 Cache | about 40 ns | 2/5 | several MB to hundreds of MB, shared by multiple cores |
| Main memory (DRAM) | about 100 ns | 1 | several GB to several TB |

This table has two direct corollaries. First, the time to fetch one number from DRAM is enough for the compute units to do hundreds of floating-point additions; if every operand is fetched from DRAM, the compute units are almost entirely idle. Second, storage that is both "fast and large" does not exist, so the answer architects always give is hierarchy: keep the data to be used soon as high as possible, and use the large capacity at lower levels as a fallback. If the program can also cooperate—place data that will be used together close together, and keep repeatedly used data in cache—it runs fast, and this is called cache-friendly. All optimization techniques later in this lecture are essentially four concrete ways of "catering to the hierarchy": sequential access, keeping reused data resident, blocked transfer, and coalesced access.

**Locality** is the precondition for cache to help, and it comes in two kinds. **Spatial locality**: just used address $x$, and next it is highly likely to use an address near $x$—moving a whole cache line bets on this; **temporal locality**: data just used will be used again within a short time—the cache replacement policy (evicting the least recently used line) bets on this. Accessing a matrix row by row and reusing it by blocks are essentially actively creating these two kinds of locality. Converting latency to a human scale is more intuitive: if the register's 1 ns is magnified to 1 second, then L1 is about 4 seconds, L2 about 10 seconds, L3 about 40 seconds, while DRAM is 100 seconds—nearly two minutes to deliver one number. Any code that "fetches a number from DRAM just before computing each number" is making the compute units stand idle; optimization is turning the number of idle waits into batched supply by blocks.

The transfer unit of cache is the **cache line**, typically 64 bytes per line: even if only one float (4 bytes) is read, the hardware also brings in the remaining 60 bytes in the same line. Thus the access pattern directly determines efficiency: when sequentially scanning a region of memory, one transfer can feed 16 floating-point accesses; with strided access, the same line is repeatedly brought in but only 4 bytes are used. Do the math: a row of 1024 floats occupies 4096 bytes, exactly 64 cache lines—accessing a matrix row by row is cache-friendly; accessing by column (jumping 1024 floats, i.e., 4096 bytes, each time), almost every step lands in a new cache line, which is a typical anti-pattern.

The quantity that measures how "bandwidth-hungry" an operator is is called **arithmetic intensity (Arithmetic Intensity)**: the average number of floating-point operations performed per byte read or written, in units of FLOP/byte. For example, for the vector operation $y_i \leftarrow a\,x_i + y_i$: reading $x$, reading $y$, and writing $y$ total 12 bytes, and it performs 2 floating-point operations, so the arithmetic intensity is $2/12 = 1/6$. In deep learning, most operators—elementwise operations, activation functions, reduction sums, BatchNorm, and small-sized per-channel convolution—have arithmetic intensity at this order of magnitude or even lower, so they are inherently **memory-bound (Memory-bound)**: doubling compute power will not make them faster; only doubling bandwidth will. Only operators with high operand reuse, such as matrix multiplication and large-sized convolution, can achieve an intensity of tens of floating-point operations per byte and thus qualify to keep the compute units fed. This is the starting point of this lecture: the first goal of optimization is usually not "computing less" but "moving less data".

## CPU: SIMD and Tiled Matrix Multiplication

The first weapon for boosting CPU compute throughput is **Single Instruction, Multiple Data (SIMD)**: the arithmetic circuits do not operate on a single floating-point number, but instead operate on an entire 128/256/512-bit vector register. SSE processes 4 floats at a time, AVX/AVX2 processes 8 at a time, and AVX-512 processes 16 at a time; combined with **Fused Multiply-Add (FMA)** instructions—one instruction completes $a \times b + c$ and is counted as 2 floating-point operations—single-core compute throughput can be roughly estimated as: 8 lanes × 2 (FMA counts as 2 FLOPs) × 2 (two FMA ports per cycle) × 3 GHz = 96 GFLOP/s. To approach this number, the prerequisite is that the vector registers remain fully loaded and the multiply-add pipeline is never starved; and the main cause of starvation is precisely memory access.

Let's start with the most naive matrix multiplication and count up the problems:

```cpp
// 朴素矩阵乘 C = A x B：三重循环，行主序存储
for (int i = 0; i < N; i++)
    for (int j = 0; j < N; j++)
        for (int k = 0; k < N; k++)
            C[i*N+j] += A[i*N+k] * B[k*N+j];
```

Do the accounting for the worst case where the cache is of no help at all: for every multiply-add, you need to fetch one number from $A$, one number from $B$, and also read-modify-write one number in $C$—**3 memory accesses for 2 floating-point operations**. Matrix multiplication has a total of $N^3$ multiply-adds and $2N^3$ FLOP, corresponding to $3N^3$ reads. Take $N = 1024$: $3 \times 2^{30} \approx 3.2 \times 10^9$ reads, which at 4 bytes each works out to about 12.9 GB of data movement, in exchange for $2.1 \times 10^9$ FLOP of computation. Computation and data movement are each converted to time at their own rate; whichever takes longer is the bottleneck—in the face of DRAM with about 100 ns latency, the arithmetic units are left waiting for data.

**Blocked Matrix Multiplication** in one sentence: cut the matrices into blocks of $b \times b$, keep one block each of $A$, $B$, and $C$ resident in cache simultaneously, perform $b^3$ multiply-adds fully within the blocks before switching to the next group of blocks—paying a memory-access tax only when switching blocks. Derivation: suppose the cache can hold $M$ floating-point numbers, and choose the block side length $3b^2 \le M$ (three blocks fit exactly). Each "block triple" loads $3b^2$ numbers and completes $b^3$ multiply-adds, amortized to only $3/b$ reads per multiply-add; there are $(N/b)^3$ block triples in total, and the total number of reads is

$$3N^3 \;\longrightarrow\; \left(\frac{N}{b}\right)^{3} \cdot 3b^{2} \;=\; \frac{3N^{3}}{b}.$$

Then substituting $b = O(\sqrt{M})$ (solved from $3b^2 \le M$), we obtain

$$\frac{3N^{3}}{b} \;=\; O\!\left(\frac{N^{3}}{\sqrt{M}}\right),$$

That is, each time the cache grows by 4×, the memory traffic halves; when $M$ is on the order of kilobytes, $\sqrt{M}$ is a few tens—a single tiling pass can save more than an order of magnitude of data movement.

**Worked example 1 (small enough to count by hand)**: Take $N = 4$, $b = 2$; the cache only needs to hold $3 \times 2^2 = 12$ values. The naive method performs $3 \times 4^3 = 192$ reads; after tiling, there are $(4/2)^3 = 8$ block triples in total, each holding $3 \times 2^2 = 12$ values, for a total of $8 \times 12 = 96$ reads—exactly half saved, consistent with the prediction for $b=2$ in the formula $3N^3/b$.

**Worked example 2 (scaled up to realistic scale)**: $N = 1024$, take $b = 32$, the working set of $3 \times 32^2 = 3072$ floats is about 12 KB, which fits into a 32 KB L1 cache. The total number of reads is $3 \times 2^{30} / 32 = 1.0 \times 10^8$, about 0.4 GB—one thirty-second of the naive version's 12.9 GB. Not a single multiply-add is reduced, while data movement is reduced by 32×; this is the entire point of tiling.

Beyond tiling, **loop order** also matters. In the naive version, the innermost loop is $k$: with $j$ fixed, it scans along $k$ over the $j$-th column of $B$; under row-major storage, each step jumps $N$ floats, and at $N = 1024$ it is exactly one step across a cache line, making it the least cache-friendly of the three loop orders. After changing to i-k-j order, the innermost loop scans along $j$ over the $k$-th row of $B$ and the $i$-th row of $C$—both segments are contiguous by row, with spatial locality maxed out; $A[i][k]$ is reused $N$ times in registers; the $i$-th row of $C$ stays hot while $k$ advances. SIMD and tiling are actually two sides of the same coin: tiling lets data be reused in cache, and SIM

The `blocked-matmul` (C++ implementation) in the site's practice section is exactly the hands-on exercise for this section: implement tiled matrix multiplication with a given block size and verify the speedup firsthand. Teaching version of the tiled code:

```cpp
// 分块矩阵乘：块驻缓存，块间才付访存税
const int B = 64;
for (int ii = 0; ii < N; ii += B)
    for (int kk = 0; kk < N; kk += B)
        for (int jj = 0; jj < N; jj += B)
            // 以下三重循环只在 64x64 的小块内工作
            for (int i = ii; i < ii + B; i++)
                for (int k = kk; k < kk + B; k++) {
                    float a = A[i*N+k];        // 块内命中，一次载入多次复用
                    for (int j = jj; j < jj + B; j++)
                        C[i*N+j] += a * B[k*N+j];
                }
```

A real high-performance BLAS also performs multi-level tiling and SIMD data packing, but the skeleton is just these twenty-odd lines. The picture of multi-level tiling is like this: the innermost level first puts a 4×4 micro-tile into 16 floating-point registers (register tiling, the layer with the highest reuse, where the microkernel loads once and multiply-adds many times), wrapped outside by a medium block fitting L1 capacity, then by a large block fitting L2 and L3—each level repeats the same inequality 'the sum of the three blocks does not exceed the capacity at this level'. Also, to be honest: the $3N^3$ count is the worst-case upper bound where 'the cache does not help at all'; a real CPU cache, even for naive loops, can capture some reuse, so naive code may not be a full 32 times slower; but the order-of-magnitude gap is real, and in measurements it is not rare for a decent tiling to bring an order-of-magnitude speedup.

## GPU Architecture

The design philosophy of the **Graphics Processing Unit (GPU)** is almost the opposite of that of the CPU. The CPU uses large caches, out-of-order execution, and branch prediction to minimize single-thread latency; the GPU simply gives up on reducing single-thread latency and uses the concurrency of thousands of simple threads to **hide** latency: when one thread stalls on a memory access, the hardware immediately switches to another ready warp, so the arithmetic pipeline always has work to do. A GPU consists of dozens to more than a hundred **Streaming Multiprocessors (SMs)**, and each SM simultaneously hosts hundreds of warps and around two thousand threads.

The thread organization of a GPU program has three levels: **thread → thread block (block) → grid**. When launching a GPU kernel, the programmer declares a grid, the grid is divided into several blocks, and each block has at most 1024 threads. The hard constraints are: **threads in the same block** can exchange data through **Shared Memory** and synchronize with barrier instructions; **different blocks by default cannot communicate**, nor is execution order guaranteed. Shared memory is an on-chip storage on each SM, on the order of tens to two hundred KB, divided among the threads in the same block, with latency close to L1 cache—essentially 'a cache manually managed by the programmer': the CPU leaves the fastest storage to automatic hardware management, while the GPU hands it directly to the programmer.

The smallest unit of GPU scheduling is the **warp**: a fixed 32 threads, and the hardware makes them execute the same instruction in **lockstep**. Three corollaries are worth engraving in your mind.

First, **Branch Divergence**: if the 32 threads in the same warp take the two branches of an if, the hardware can only execute one branch serially first and then the other, and the throughput of both branches is halved—on the GPU, 'each computing its own' is much more expensive than CPU intuition suggests.

Second, **idling is also waste**: a warp is issued as a whole bundle; even if only 3 elements are computed, it still occupies slots for 32 threads. When Lecture 8 trims threads for convolution according to output size, block sizes should be chosen as multiples of 32 as much as possible; this is the reason.

Third, **memory accesses must be coordinated, i.e., Coalesced Access**: when the 32 threads in a warp each fetch a 4-byte number at the same time, if these 32 addresses are **adjacent** (totaling exactly 128 contiguous bytes), the hardware coalesces them into 1 memory transaction; scattered addresses must be split into multiple transactions. In numbers: contiguous addresses, 1 transaction; taking every other float (stride 2), covering 256 bytes, 2 transactions, bandwidth utilization halved; worst case reading a row-major matrix by column (stride 32 floats, covering 4096 bytes), 32 transactions, **32 times slower**. The first rule of writing GPU kernels follows: make adjacent threads read adjacent addresses. It is in the same vein as the CPU-side intuition of 'scanning a matrix by rows', except the supervisor changes from automatic cache hardware to you, the kernel writer.

Let's add one more scheduling perspective and one bandwidth perspective. The scheduling perspective is **occupancy (Occupancy)**: the number of threads each SM can host has an upper limit (on the order of thousands); the more warps resident, the more candidates there are to switch to, and the better memory access latency is hidden. The residency limit is in turn squeezed by the registers and shared memory each thread consumes—if a kernel uses one more register per thread, it may host an entire row of warps fewer. When writing kernels, the "register budget" is a real account. The bandwidth perspective: GPU global memory generally uses stacked high-bandwidth memory (HBM and the like), with bandwidth on the order of TB/s, about an order of magnitude higher than a typical CPU's dual-channel DRAM (on the order of hundreds of GB/s). Deep learning favors GPUs half because of parallel compute throughput and half precisely because of this tier of memory bandwidth.

## Reduction and Tiled Matrix Multiplication on GPU

**Parallel Reduction**: Summing $n$ numbers is inherently a chain of dependencies of $n-1$ steps in serial, with no parallelism to speak of. Tree-based modification: in the first round, half the threads each add two adjacent numbers, yielding $n/2$ partial sums; in the second round, the active threads are halved again... the amount of data halves each round, and $n$ numbers require $\lceil \log_2 n \rceil$ rounds. With 256 threads in a block: round 1 has 128 additions, round 2 has 64 additions... round 8 has 1 addition, for a total of $\log_2 256 = 8$ rounds. Why is reduction worth designing specially? Because losses in deep learning are reductions almost everywhere: the denominator of softmax sums over the class dimension (Lecture 2), cross-entropy averages over samples in the batch, BatchNorm's mean and variance are computed over the batch dimension (Lecture 7), and the backward pass of a fully connected layer also reduces along the batch dimension. If reduction is a little slow, every layer above it is slow as well. Classic teaching kernel (CUDA style):

```cpp
// 块内树形归约：全局内存 -> 共享内存 -> 逐轮折半
__shared__ float sdata[256];
unsigned tid = threadIdx.x;
sdata[tid] = g_in[blockIdx.x * 256 + tid];   // 一次合并访存批量载入
__syncthreads();
for (unsigned s = 128; s > 0; s >>= 1) {
    if (tid < s) sdata[tid] += sdata[tid + s];
    __syncthreads();                         // 轮与轮之间的栅栏
}
if (tid == 0) g_out[blockIdx.x] = sdata[0];  // 每块交出一个部分和
```

How are blocks merged with one another? Two paths: after each block's partial sums are written back, use **atomic add (atomicAdd)** to accumulate them directly into the result (simple to implement, but atomic operations are inherently serialized and congest when there are many blocks); or the **two-pass method**—first write to a temporary array, then launch a small kernel with only a few blocks to perform a second reduction (general, lock-free, and can be nested multiple levels). Within a warp there is an even faster path: warp shuffle instructions let threads in the same warp exchange register values directly; a warp-level reduction of 32 numbers takes only $\log_2 32 = 5$ steps and does not even need to touch shared memory. Reduction optimization has dedicated classic papers that speed it up level by level; on this page just remember the conclusion: **tree reduction equals $\log_2 n$ rounds, use shared memory within a block, and finish with atomicAdd or a two-pass approach across blocks**.

**Tiled GEMM on GPU**: Move the idea of "intra-block cooperation" to matrix multiplication. Layout convention: each thread block is responsible for a TILE×TILE output tile (e.g., 64×64); along the $K$ dimension, every TILE steps, all threads in the block cooperate to load a $A$ tile and a $B$ tile into shared memory and synchronize once; then each thread performs multiply-add and accumulates for the output cells assigned to it. Each step loads $2 \times \text{TILE}^2$ numbers and completes $\text{TILE}^3$ multiply-adds, reducing the data movement cost per multiply-add to $2/\text{TILE}$, corresponding to an arithmetic intensity of about $\text{TILE}/4$—when TILE is 64, this is about 16 FLOP/byte, already approaching or even exceeding the bandwidth balance point of many GPUs (the next section gives the criterion and a worked example). The official HW3 route is exactly this line: first implement a full set of NDArray operators on the CPU backend in C++ (compact layout, elementwise, reduction, `matrix_multiply`), then move matrix multiplication to the CUDA backend—starting from the naive kernel of "one thread computes one output element" and gradually adding output tiling, shared-memory tiles, and register reuse. On-site `blocked-matmul` corresponds to the CPU-side tiling exercise and is worth doing first.

## Complexity and Roofline

"Memory-bound or compute-bound" can be drawn as a chart and calculated as a problem: the **Roofline model**. Let the hardware peak compute throughput be $P_{\max}$ (FLOP/s), peak bandwidth be $B$ (byte/s), and the operator's arithmetic intensity be $I$ (FLOP/byte); then the achievable performance of the operator is

$$\min\big(P_{\max},\; I \times B\big).$$

With $I$ on the x-axis (logarithmic scale) and performance on the y-axis: when $I$ is small, performance climbs along a "bandwidth slope" with slope $B$, and after reaching the **balance point (Ridge Point)** $I^* = P_{\max}/B$ it is capped by the "compute ceiling" of $P_{\max}$. A piece of hardware's ridge point is its personality: if the operator intensity cannot cross $I^*$, it will always be memory-bound; to cross the line, the only way is to increase reuse.

**Worked example (a hypothetical GPU for teaching)**: Take $P_{\max} = 20$ TFLOP/s (fp32), $B = 1$ TB/s, balance point $I^* = 20$ FLOP/byte. Place the operators that have appeared on this page onto it:

| Operator | Per-step accounting | Arithmetic intensity $I$ | Achievable performance |
| --- | --- | --- | --- |
| AXPY (elementwise) | 12 B / 2 FLOP | $1/6 \approx 0.17$ | About 167 GFLOP/s, 0.8% of peak |
| Reduction sum | 4 B / 1 FLOP | $1/4$ | About 250 GFLOP/s, 1.25% of peak |
| Naive matrix multiplication | 12 B / 2 FLOP | $1/6$ | Stuck on the same slope as AXPY |
| Tiled matrix multiplication $b=32$ | Amortized $3/b$ reads per multiply-add | $b/6 \approx 5.3$ | About 5.3 TFLOP/s, still on the slope |
| Ideal matrix multiplication $N=1024$ | Each matrix element is moved only a constant number of times | $N/6 \approx 171$ | Hits the 20 TFLOP/s compute ceiling |

How to read this table: elementwise operations and reductions are **always on the slope**; no matter how fast the hardware, it can only bring them to $I \times B$. The way to optimize them is to "move less"—write fewer intermediate results and compute adjacent operators together. Operator fusion in the next lecture on deployment is systematic moving less. Matrix multiplication starts from the bottom of the slope (naive, $I = 1/6$); the larger the tiling, the higher it climbs ($b/6$); under ideal reuse it reaches $N/6$, crosses the balance point, and hits the compute roof. **Which segment of the roofline the same operator falls into is entirely determined by the implementation**—this is the exact meaning of "the last mile from algorithm to hardware".

The practical use of Roofline is **diagnosis**: first measure the FLOP/s actually achieved by the operator. If it is significantly below the theoretical value of $I \times B$, there is waste in the implementation (uncoalesced memory access, synchronization stalls, branch divergence); if it is already close to $I \times B$ but still considered slow, then it is time to increase intensity: larger tiles, deeper reuse, and fusing in neighboring operators. Incidentally, let us close out the loose end about im2col from Lecture 8: im2col rewrites convolution as a large matrix multiplication, which amounts to letting convolution "inherit" the position of matrix multiplication on the roofline—this is the complete answer to "why im2col-based convolution is fast" from back then.

Finally, let us gather the complexity accounting together. The multiply-adds in matrix multiplication are $O(N^3)$, and the storage is $O(N^2)$; a tree reduction over $n$ numbers has $O(n)$ work and $O(\log n)$ depth. In roofline terms, matrix multiplication is one of the few operators whose intensity can cross the balance point—which is why it is worthwhile for GPU vendors to build dedicated circuits for it (matrix multiplication units such as tensor cores, where one instruction completes a small matrix multiplication); by contrast, low-intensity operators such as elementwise, activation, and LayerNorm fill deep learning frameworks, and their remedy is not inside a single kernel but at the system level: operator fusion merges a chain of low-intensity operators into one, so intermediate results do not land in GPU memory and are moved only once. The next lecture on machine learning compilation will address this topic head-on.

## Summary and Self-Check

Key points:

1. The memory hierarchy from registers (about 1 ns) to DRAM (about 100 ns) differs by about two orders of magnitude; a cache line is 64 bytes, and data reuse across levels is the source of hardware speed. Most deep learning operators have low arithmetic intensity and are inherently memory-bound.
2. Naive matrix multiplication reads 3 numbers per multiply-add, for a total of $3N^3$ reads; tiling keeps block triples resident in cache, reducing total reads to $3N^3/b = O(N^3/\sqrt{M})$, with the block side length solved from $3b^2 \le M$.
3. The GPU uses warps (32 threads in lockstep) as the scheduling unit and hides latency through massive concurrency; coalesced access requires adjacent threads to read adjacent addresses, while strided access can cut bandwidth utilization to one thirty-second.
4. Parallel reduction uses shared memory for tree halving, with $n$ numbers in $\log_2 n$ rounds, and finishes between blocks with atomic add or a second reduction; GPU tiled matrix multiplication applies the same "intra-block collaboration" to the output tile, with intensity about $\text{TILE}/4$.
5. Roofline: achievable performance $= \min(P_{\max}, I \times B)$, balance point $I^* = P_{\max}/B$, before and after which are the bandwidth slope and the compute roof respectively; an operator's position on the graph is determined by the implementation, not by the operator's name.

Self-check questions:

1. With $N = 2048$ and block length $b = 64$, what is the total number of reads for tiled matrix multiplication? How many times fewer is it than the naive version? (Naive $3 \times 2048^3 \approx 2.6 \times 10^{10}$ reads; tiled divided by 64, about $4.0 \times 10^8$ reads, saving 64 times.)
2. A warp's 32 threads each read one float, with an address stride of exactly 32 floats (i.e., reading a column of the matrix); how many transactions must memory be split into? What access pattern can be coalesced into one?
3. An operator has arithmetic intensity $I = 10$ FLOP/byte; on a GPU with $P_{\max} = 20$ TFLOP/s and $B = 1$ TB/s, what is it limited by? If bandwidth and compute are each doubled, how much faster can it get in each case? (Bandwidth-limited: $10 \times 1 = 10 < 20$; doubling bandwidth makes it twice as fast, while doubling compute leaves it unchanged.)
