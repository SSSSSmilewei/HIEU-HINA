> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

The previous lectures were all about “training models”: automatic differentiation builds the reverse pass, the optimizer updates weights, and hardware accelerates operators. This lecture (a merge of official Lectures 23–24) turns to the latter half of the story: after a model is trained, how do we turn it into a low-latency, low-cost service that can fit on a phone or run reliably on a server. The objective functions of training and deployment optimization are different: training competes on throughput and convergence, that is, how many samples can be consumed per second and how many steps it takes to bring the loss down; deployment competes on per-request latency and unit cost, that is, how much every thousand inferences cost, and it is also constrained by hard limits such as memory and power consumption. The same mathematics, two worlds.

The good news is that most of the gains from deployment optimization come not from better algorithms but from smarter execution—systematically eliminating the overhead paid during training for flexibility. This lecture organizes these techniques into three layers: graph-level optimization, performing algebraic transformations and operator fusion on the computational graph; tensor-level optimization, namely tiling, quantization, and sparsity; and machine learning compilation (MLC), which strings the two into a pipeline. Operator fusion is the climax of the lecture: we will calculate byte by byte why fusing adjacent operators into a single kernel can achieve a two- to threefold speedup without changing the mathematics at all. Finally, we make a course-closing comparison: the gap and inheritance relationship between Needle, built from scratch this semester, and PyTorch and TVM—the end of modern frameworks is a compiler.

## System Constraints of Deployment

### Latency: Averages Lie, Look at P99

Latency metrics for inference services do not look at the average but at percentiles. Sort the response times of all requests over a period from smallest to largest; the value at the 99th percentile is P99: the level of the slowest one among one hundred requests. Why ignore the average? Because users remember the slowest few requests, and service-level objectives (SLOs) are also written according to the tail: for a request that takes 800 milliseconds after pressing Enter in a search box, even if ninety percent of requests return within 50 milliseconds, the experience still collapses. The sources of the tail are also quite systematic: a garbage collection, a memory page swap, or a queueing wait to form a batch will all push some innocent request onto the tail of the percentile distribution. The average naturally hides these spikes; percentiles expose them.

Methods for optimizing P99 often conflict with optimizing throughput, and the most typical is batching: on a GPU, computing one sample at a time versus 32 samples at a time differs greatly in per-sample cost, and forming large batches can raise throughput severalfold; but waiting to form a batch is itself queueing latency, short requests are held back by long requests, and P99 directly worsens. Production systems use dynamic batching as a compromise: set a time window (for example, 5 milliseconds) and a batch cap, dispatch when the window expires, and try to keep “fast requests” from being held hostage by “slow requests.” Behind this is a tradeoff from queueing theory; this lecture only emphasizes the intuition: larger batches save more money, more scattered batches are faster, and the entire job of a deployment engineer is to find the balance point on this line.

### Throughput, Memory, and Power

Throughput refers to the number of requests the system can complete per second, determining how many cards to buy; cost is often converted into the price per thousand inferences (or per million tokens), amortizing card price, electricity price, and utilization. Memory (or video memory) is another hard wall: weights, activations, and framework runtime all take space, and edge devices often have only a few hundred MB budget; if it doesn't fit, you have to switch to a smaller model or lower precision. Power is a hard constraint on the edge: the inference power budget of a phone SoC is only a few watts; running at full load continuously causes heating and frequency reduction, making the experience worse; this directly drives int8 quantization, to be discussed later, to become standard on phones.

Comparing these constraints with training, the differences are immediately clear:

| Dimension | Training | Inference deployment |
| --- | --- | --- |
| Optimization objective | Throughput (samples per second) and convergence speed | Tail latency (P99), unit cost, energy consumption |
| Batch size | Larger is more stable (smoother gradients) | Throughput wants large batches, latency wants small batches; compromise by batching |
| Numerical precision | Must ensure gradient stability (mixed precision was covered) | Can be more aggressive; int8 is already mainstream on edge |
| Computational graph | Dynamic, evolves with training | Frozen: weights are constants, shapes can be predicted |
| Required operators | Forward plus backward | Only forward |

The last row deserves a bit more explanation: deployment does not need backpropagation, and this cut removes exactly half of the computational graph—intermediate activations kept during training for gradients and dynamic branches kept for flexibility can all be discarded in the deployment artifact. The first principle of inference optimization can thus be stated in one sentence (echoing the arithmetic intensity from Lectures 11–13): deep learning operators are mostly memory-bound, so the bulk of deployment optimization is to make each byte moved do several more useful computations, or simply move fewer bytes.

## Graph-level optimization: computational graph and operator fusion

### Computational graph as an intermediate representation

Lectures 4–5 said: a program is a computational graph. What deployment receives is a “frozen” graph: weights are known (can be treated as constants), and shapes are mostly statically inferable (dynamic shapes are a special case to be handled separately). Freezing brings two kinds of optimization space. The first is algebraic transformation: constant folding—any subgraph that can be computed from constants is computed directly at “compile time,” for example, convolution weights undergo a layout transformation once before deployment; dead code elimination—output branches not needed for inference are pruned entirely; common subexpression merging—two identical subgraphs are computed only once. The second is layout transformation: convolution frameworks prefer NCHW or NHWC, and different hardware and different operators have different preferences (the convolution implementation page discussed the cooperation between im2col and GEMM); uniformly arranging layouts at the graph level and avoiding layout switches back and forth at runtime is real speed.

Algebraic transformations are “free” cleanup; the protagonist of graph-level optimization is operator fusion. Its benefit does not come from reducing computation—not a single multiply-add is saved—but from reducing memory access: after adjacent operators are merged into one kernel, the intermediate tensor does not need to be written back to memory and read out again at all; the next step is taken directly in registers or on-chip cache. Lectures 11–13 repeatedly calculated: a DRAM round trip is on the order of nanoseconds, registers are sub-nanosecond, and deep learning operators are precisely memory-bound, so “saving one write plus one read” is often a speedup of tens of percent. Let's work through the accounting to the end.

### Worked example 1: memory access accounting for an elementwise chain

Suppose input $X$ is a $4096 \times 4096$ single-precision matrix, with $16{,}777{,}216$ elements in total and $67.1$ MB (in decimal MB). The computation chain is the most common two-op sequence: first add a bias and then pass through ReLU, $Y = \mathrm{ReLU}(X + B)$ ($B$ has the same shape; in real networks the bias is often a small broadcastable vector, which does not affect the order of magnitude). Without fusion, two kernels are needed: the addition kernel reads $X$, reads $B$, and writes the intermediate result $S$; the ReLU kernel reads $S$ and writes $Y$. Four passes of $67.1$ MB of main memory traffic:

$$4 \times 67.1\,\mathrm{MB} \approx 268.4\,\mathrm{MB}$$

Taking the effective memory bandwidth of a typical server CPU as $50\,\mathrm{GB/s}$ (an order-of-magnitude reference; modern platforms range from 50 to 200 GB/s), memory access alone requires

$$\frac{268.4\,\mathrm{MB}}{50\,\mathrm{GB/s}} \approx 5.37\,\mathrm{ms}$$

Yet the computation in this chain is only 33.55 million floating-point operations (half additions and half comparisons), and at a conservative peak of 500 GFLOPS it takes only 67 microseconds—computation is almost free, and all the time is spent moving data. After fusing into one kernel: read $X$, read $B$ (broadcast, negligible), write $Y$, two passes of main memory traffic totaling 134.2 MB, taking 2.68 ms. The amount of computation is exactly unchanged, while the time is halved. Put the accounting for this example into a table:

| Scheme | Main memory traffic | Time (50 GB/s) | Computation time (500 GFLOPS) |
| --- | --- | --- | --- |
| Unfused (two kernels: addition and ReLU) | 268.4 MB | 5.37 ms | 67 microseconds (combined for both kernels) |
| Fused (one kernel) | 134.2 MB | 2.68 ms | 67 microseconds |
| Ideal lower bound (pure computation) | 0 | 0 | 67 microseconds |

The last row of the table is a stark reminder: this chain, which “barely has any multiplications,” is still 80 times away from the computational lower bound on a real machine, all wasted on memory access. The arithmetic intensity perspective is equally intuitive: each byte of memory access buys back only $0.125$ floating-point operations, far below the Roofline inflection point, making it a textbook memory-bound scenario.

### Worked example 2: elementwise addition and reduction, intermediate tensor completely disappears

Look at another combination that better demonstrates the power of fusion: $s = \sum_i \mathrm{ReLU}(x_i)$, i.e., first pass elementwise through ReLU, then sum the entire tensor. The elementwise part is exactly the same as above; the reduction part only needs to “read once and add up.” Without fusion: the ReLU kernel reads $X$ (67.1 MB) and writes $Z$ (67.1 MB), and the reduction kernel then reads $Z$ (67.1 MB), for a total of 201.3 MB, about 4.03 ms. After fusion, the reduction does not need the intermediate tensor $Z$ to exist at all: each element, after passing through ReLU, is directly accumulated into a register, and once a block finishes computing, only one partial sum is written back. Memory access is reduced to only the 67.1 MB read of $X$, about 1.34 ms—a 3x speedup, and what is also saved is the 67.1 MB of memory occupied by the intermediate tensor (when memory budgets are tight during deployment, this is often worth more than speed). This pattern is worth remembering: an elementwise chain ending in a reduction is the form with the greatest fusion benefit.

### Worked example 3: conv+BN+ReLU, one layer in a real network

Apply the same accounting to a typical layer in a real network: a ResNet-style layer with a $3 \times 3$ convolution, 256 inputs to 256 outputs, and a $56 \times 56$ feature map. First note three basic quantities: the convolution's floating-point operation count is about $3.70$ GFLOP ($2 \times 56 \times 56 \times 256 \times 256 \times 9$); the output activations are $56 \times 56 \times 256$ single-precision numbers, about $3.21$ MB; batch normalization (BatchNorm, inference mode after training) at deployment is merely an elementwise affine "multiply by scale, add shift"—but if no fusion is done, it still has to pass through the data independently. Calculate the extra accounting according to the classic implementation: BN must first scan the activations to compute statistics, then scan again to normalize (inference mode actually does not need statistics; see "folding" below); the two passes plus ReLU's one read and one write mean the extra memory traffic on activations totals $5 \times 3.21 = 16.1$ MB; even if BN is completed in a single pass, ReLU's read/write cannot be saved, at least $3 \times 3.21 = 9.6$ MB. And the convolution's own read/write already has input plus output totaling about 6.4 MB. Make a total account (with order-of-magnitude assumptions of 20 TFLOPS compute peak and 1 TB/s memory bandwidth for the GPU):

| Item | Compute time | Extra memory access | Extra memory access time |
| --- | --- | --- | --- |
| $3 \times 3$ convolution itself (3.70 GFLOP) | about 185 microseconds | — | — |
| BN (two passes) plus ReLU without fusion | — | 16.1 MB | about 16 microseconds |
| $1 \times 1$ convolution with the same configuration (0.41 GFLOP) | about 21 microseconds | — | — |
| BN+ReLU overhead for the same configuration | — | 9.6 to 16.1 MB | about 10 to 16 microseconds |

The conclusion has two parts. For a "heavy" layer such as $3 \times 3$, the memory access of BN+ReLU accounts for less than 20%, so fusion is merely a bonus; for a "light" layer such as $1 \times 1$, the memory access overhead of BN+ReLU is on the same order as the convolution itself, so not fusing is equivalent to throwing away half the time for nothing. In real networks, light layers are the majority (half of the bottleneck block in ResNet is $1 \times 1$), so fusion is a systematic benefit rather than a local trick. On CPU (assuming 500 GFLOPS and 50 GB/s), the same calculation is even more striking: the $1 \times 1$ convolution itself takes about 822 microseconds, and the extra memory access for BN+ReLU takes about 193 microseconds, accounting for nearly a quarter.

Also need to add a deployment-specific transformation: BN folding. After training converges, BN's moving average $\mu$, variance $\sigma^2$, and affine parameters $\gamma$, $\beta$ are all constants, and the entire BN layer is equivalent to per-channel scaling $a = \gamma/\sqrt{\sigma^2 + \epsilon}$ and shifting $b = \beta - a\mu$. Since the convolution (or fully connected layer) immediately following it is itself a linear transformation, these two sets of numbers can be folded directly into the convolution weights and bias: multiply the convolution kernel by $a$ and add $b$ to the bias, and the BN layer disappears entirely from the graph. In an inference deployment pipeline, this is a classic application of constant folding: the math is completely equivalent, and a whole layer of operators is directly zeroed out.

### What can be fused and what cannot

Not all adjacent operators can fit into one kernel. Rule of thumb: elementwise with elementwise is naturally fusible (each output element depends only on the input at the same position); an elementwise chain ending in a reduction is fusible (as in worked example 2); operators that 'produce small tensors' (such as per-channel scaling and pooling) can pair with anything. What is hard to fuse are combinations that require global information: doing elementwise after a reduction (there are dependencies between elements), operators that require cross-block communication, and control flow with extremely irregular shapes. A real compiler performs equivalence class partitioning on the graph, splitting fusible subgraphs into several 'fusion domains'; within a domain they are fused into one kernel, while between domains they remain separate kernels and separate memory accesses. The script that recomputes the numbers in the three worked examples is as follows (the numbers are exactly consistent with the preceding text):

```python
import numpy as np

def traffic_bytes(passes, elems=4096 * 4096, dtype_bytes=4):
    # 主干访存 = 趟数 × 张量字节数
    return passes * elems * dtype_bytes

bw = 50e9                                     # 假设：有效带宽 50 GB/s
print(traffic_bytes(4) / 1e6, "MB,", round(traffic_bytes(4) / bw * 1e3, 2), "ms")
print(traffic_bytes(2) / 1e6, "MB,", round(traffic_bytes(2) / bw * 1e3, 2), "ms")
print(traffic_bytes(3) / 1e6, "MB,", round(traffic_bytes(3) / bw * 1e3, 2), "ms")

act = 56 * 56 * 256 * 4                        # 单张激活 3.21 MB
flops_1x1 = 2 * 56 * 56 * 256 * 256            # 1x1 卷积计算量
print("1x1 FLOPs =", flops_1x1 / 1e9, "GFLOP; CPU 计算",
      round(flops_1x1 / 500e9 * 1e6, 1), "us")
print("BN+ReLU 额外访存", 3 * act / 1e6, "MB, 50GB/s 下",
      round(3 * act / 50e9 * 1e6, 1), "us")
```

The run output is

```text
268.435456 MB, 5.37 ms
134.217728 MB, 2.68 ms
201.326592 MB, 4.03 ms
1x1 FLOPs = 0.411041792 GFLOP; CPU 计算 822.1 us
BN+ReLU 额外访存 9.633792 MB, 50GB/s 下 192.7 us
```

## Tensor-level optimization: tiling, quantization, and sparsity

### Tiling reappears

Graph-level fusion combines 'what should be computed together' into one kernel; how to compute fast inside the kernel is a tensor-level problem. The blocked matmul hand-written on CPU and GPU in Lectures 11–13 is the prototype of this layer: choose tile sizes to fill the cache and shared memory, traverse in tile order to improve reuse, and SIMD-vectorize the innermost loop. The difference in deployment scenarios is that we now face fused 'large operators', the loop structure and memory access patterns are more complex, and the sweet spot of each hardware (tile size, unroll factor, parallel granularity) is different. This leads to the core claim of MLC later: rather than manually tuning once for each hardware, it is better to make 'scheduling' itself an object that can be searched and generated.

### Quantization: fp16, bf16, and int8

The motivation for quantization is straightforward: the narrower the numeric type, the smaller the weights, the less data movement, and the faster the arithmetic. First, look at the specifications of three candidate formats (together with the fp32 baseline):

| Type | Sign bit | Exponent bits | Mantissa bits | Range and precision characteristics | Role in deployment |
| --- | --- | --- | --- | --- | --- |
| fp32 | 1 | 8 | 23 | Baseline format | Fallback for calibration and sensitive layers |
| fp16 | 1 | 5 | 10 | Range approximately $\pm 6.55 \times 10^{4}$, mantissa acceptable, range narrow | One of the mainstays for GPU inference; loss scaling is needed in small-gradient scenarios |
| bf16 | 1 | 8 | 7 | Exponent same width as fp32, same range, coarser precision | Mainstay for training and inference of large models (echoing Lecture 15) |
| int8 | 1 (signed) | None | 8-bit value | No floating-point exponent; dynamic range is mapped via a scale factor | Standard for edge devices and bandwidth-constrained layers |

Halving floating point (fp16/bf16) barely hurts accuracy and delivers immediate benefits: weights and activations are halved, and the time of bandwidth-constrained operators is nearly halved. int8 goes further: 1 byte per parameter, so the weight volume is one quarter of fp32; but it comes at two costs—there is no floating-point exponent, so a scale factor must be used to map the real numerical range into $[-127, 127]$; and the operands change from floating point to integers, requiring hardware to have an efficient int8 path (modern CPU VNNI instructions, mobile NPUs, and GPU int8 tensor cores are all designed specifically for this).

The simplest form is symmetric post-training quantization (PTQ): quantize directly after training, with no need for retraining. The scale factor is taken as the maximum absolute value of the entire tensor:

$$s = \frac{\max_i |x_i|}{127},\qquad q_i = \mathrm{round}\!\left(\frac{x_i}{s}\right),\qquad \hat{x}_i = s \, q_i$$

Dequantization $\hat{x}_i$ is the approximate value that can be recovered, and $|x_i - \hat{x}_i|$ is the quantization error. Take a minimal worked example: $x = (0.4,\ 1.2,\ -0.7,\ 2.3)$, then $s = 2.3 / 127 \approx 0.018110$; divide term by term and round to obtain $q = (22,\ 66,\ -39,\ 127)$, and dequantize to

$$\hat{x} = (0.3984,\ 1.1953,\ -0.7063,\ 2.3000)$$

The maximum absolute error is 0.0063, and the relative error is less than one percent. Full-pipeline code:

```python
import numpy as np

def quantize_symmetric_int8(x):
    # 对称后训练量化：缩放因子由最大绝对值决定
    s = np.abs(x).max() / 127.0
    q = np.clip(np.round(x / s), -127, 127).astype(np.int8)
    return q, s

x = np.array([0.4, 1.2, -0.7, 2.3])
q, s = quantize_symmetric_int8(x)
print(q)                          # [ 22  66 -39 127]
print(q.astype(np.float32) * s)   # [0.3984 1.1953 -0.7063 2.3   ]
print(np.abs(q.astype(np.float32) * s - x).max())   # 0.0062992...
```

A scheme where an entire tensor shares one scale factor is very sensitive to outliers: a single wild value of 1000 squeezes all normal values into the lower eight bits. Improvements are per-channel scaling and searching for tighter scales with a small amount of calibration data—both are part of the PTQ engineering toolkit. When PTQ accuracy drops unacceptably, switch to Quantization-Aware Training (QAT): insert fake-quantization nodes of “quantize then dequantize” into the training graph, so weights actively adapt to quantization error, at the cost of returning to the training pipeline. The criterion for choosing between the two routes is one sentence: if the target accuracy can be achieved with PTQ, do not touch QAT.

### A Sobering Reminder About Sparsity and Pruning

Pruning sets small weights to zero to obtain a sparse tensor, which sounds like free compression. But turning it into speedup has two prerequisites: the sparsity must be structured (prune entire rows or entire channels, and hardware skips according to the rules), or the hardware must natively support unstructured sparsity (such as the sparse tensor cores of some GPUs); when neither is satisfied, sparsity only saves storage, and computation time is not reduced at all—the irregular memory access needed to skip zeros may itself be slower. For deployment, the recommended order is: fuse first, then quantize, with pruning as the last optional item.

## Machine Learning Compilation: Treating Deployment as a Compilation Problem

### Layered IR: From Graph to Tensor Program to Target Code

The techniques from the previous two sections—fusion, folding, layout transformation, tiling schedules, quantization—are scattered across different levels. Machine learning compilation unifies them: it treats the entire process from “model (graph plus weights) to deployment artifact (executable on specific hardware)” as one compilation, processing it in layers like a compiler does with syntax trees, intermediate representations, and target code. TVM is the representative project of this route (instructor Tianqi Chen is a core author of TVM and the MLC course), and its three-layer structure is as follows.

The first layer is the computational graph intermediate representation (called Relay in TVM): operators as nodes and tensors as edges, carrying shape and type information. Graph-level optimizations all happen at this layer: the fusion domain partitioning from the previous section, BN folding, constant folding, layout unification, and dead code elimination. This layer answers “what to compute and in what order”; it does not yet know what the loops look like.

The second layer is tensor program intermediate representation (called TIR in TVM): after the graph is split by fusion domains, each domain generates an explicit loop program—a tensor program. It looks like low-level code with scalar loops, but carries the transformable dimension of “schedule”: loops can be reordered, tiled, parallelized, and vectorized. The tiled matrix multiplication and reduction tree from the previous section are here forms of tensor programs plus concrete schedules. This layer answers “how computation inside a kernel is done”.

The third layer is target code generation (codegen): tensor programs land on concrete backends—CPU goes through LLVM to generate machine code, GPU goes through CUDA or other GPU compilation stacks, and mobile goes through various vendors’ operator libraries or NPU compilers. Add weight packing (constant bundling, layout pre-transformation) and a lightweight runtime (memory planning, operator scheduling, dynamic shape support), and together they form the complete deployment artifact.

Using TVM’s early Tensor Expression interface to write a minimal fusion example makes it clear how a “graph operator” becomes a “scheduled loop program”:

```python
import tvm
from tvm import te

n = te.var("n")                            # 符号尺寸：长度运行期才定
X = te.placeholder((n,), dtype="float32", name="X")   # 输入激活
B = te.placeholder((n,), dtype="float32", name="B")   # 逐元素偏置
S = te.compute((n,), lambda i: X[i] + B[i], name="add")
Y = te.compute((n,), lambda i: te.max(S[i], 0.0), name="relu")
s = te.create_schedule(Y.op)               # 调度：循环怎么排由它决定
s[S].compute_inline()                      # 融合：中间张量直接内联进 ReLU
print(tvm.lower(s, [X, B, Y], simple_mode=True))
```

compute_inline expands the computation of intermediate tensor S in place into the loop body of Y—this is exactly the compiler’s way of writing “two memory passes become one” in worked example one. A real TVM flow uses a higher-level graph IR and automated fusion passes, but the dichotomy of “expressions declare computation, schedules declare execution” has never changed: computation is mathematics, scheduling is engineering, and decoupling the two is the foundation of the entire MLC methodology.

### Auto-scheduling: turning parameter tuning into search

The scheduling parameters of a tensor program (tile size, vectorization width, parallel splitting) combine into a huge search space, and manual tuning cannot exhaustively cover every hardware. TVM’s answer is a one-sentence philosophy: treat scheduling as a search problem—the auto-scheduler enumerates candidate schedules, measures them on real hardware (or a simulator), and keeps the fastest configuration. This is auto-tuning; the search costs a non-trivial amount of computation, but it only needs to be done once for each “operator shape × backend” combination, after which all models share the cached results. The experience from Lectures 11–13 on hand-writing tiled matrix multiplication (the i-k-j order, blocks must fit into cache) is systematized here: heuristics summarized by humans are found by machines themselves using measurement feedback.

### End to end: the same model, three artifacts

Put the entire pipeline together and look at a concrete example. The input is a typical convolutional network: a convolutional backbone (with BN and ReLU) plus global average pooling plus a fully connected head. After “import → graph-level optimization (fusion plus folding) → tensor programs plus automatic scheduling → code generation”, the same model yields three completely different artifacts on three types of backends:

| Backend | Graph-level actions | Numerical scheme | Artifact form |
| --- | --- | --- | --- |
| Server CPU | Convolution chain fusion, BN folded into weights | int8 (per-channel scaling) | LLVM machine code, AVX-512 vector kernels, weights reordered to NHWC |
| Server GPU | Larger fusion domains (e.g., conv plus activation) | fp16 or bf16 | CUDA kernels, shared-memory tiles, tensor-core-friendly layouts |
| Mobile SoC | Whole-segment replacement that can be mapped to vendor operator libraries | int8 | Vendor library calls plus mixed NPU compilation artifacts, running at full utilization within the power budget |

The same model definition, three artifacts sharing the same mathematics while their executions are completely different—this is exactly the meaning of “deployment as compilation.” It also settles the accounts from earlier: the CPU artifact benefits from the two-to-threefold gain of fusion (memory-bound elementwise chains) and the bandwidth dividend from quantization compressing weight size to one quarter; the GPU artifact concentrates fusion gains in lightweight convolution layers; the mobile artifact completes inference within a budget of a few watts. The orders of magnitude and first principles (arithmetic intensity, Roofline) have already been calculated in Lectures 11–13 and are not repeated here.

## From Needle to Real Frameworks: Gaps and Inheritance

### What Was Built This Semester, and What Is Missing

After completing the five assignments, the Needle in hand already has the entire skeleton of a deep learning framework: HW1’s scalar automatic differentiation (computational graph, topological sort, backpropagation); HW2’s tensorization and neural network library (NDArray, Module, optimizer, DataLoader); HW3’s efficient operators (CPU and CUDA backends, matrix multiplication, reduction); HW4’s structural operators (convolution, RNN, attention) and Transformer. Compare it item by item with production frameworks: Needle’s Value/Tensor corresponds to PyTorch’s Tensor plus autograd; NDArray’s forward and backward operators correspond to ATen’s operator library; the Module system corresponds to torch.nn. The structure is isomorphic; the difference lies in the depth of each layer.

What is missing is equally clear, and the gaps are valuable. First, there is no graph capture and compilation: PyTorch 2’s torch.compile can just-in-time compile a dynamic Python forward pass into fused kernels, whereas Needle can only interpret and execute; second, there is no scheduling and code generation: TVM can search for tensor programs for any backend, whereas Needle’s kernels are all handwritten; third, there are no passes for numerical transformations such as quantization and sparsity, no runtime for dynamic shapes, and no distributed training (the all-reduce discussed in Lecture 15, etc., was only discussed at the conceptual level); fourth, the scale and tuning depth of the operator library: industrial kernels are the product of architecture-by-architecture assembly tuning, and HW3’s CUDA matrix multiplication is only an introduction.

### Inheritance and “Framework as Compiler”

But the point of “building it once from scratch” is precisely to turn these gaps into an understandable map: when torch.compile reports a fusion-failure warning, you know which layer of the graph IR it is struggling at; when TVM’s auto-tuning runs all afternoon, you know which scheduling space it is searching; when an int8 deployment loses two points of accuracy, you know whether to check the scaling factor first or the calibration set first. The internals of a framework are not magic; they are the pieces assembled from each lecture of this course: tensors, automatic differentiation, operators, scheduling, and compilation.

The closing viewpoint is one sentence: modern deep learning frameworks are converging into compilers—the training state retains the flexibility of interpreted execution (eager mode), while the deployment state delivers fully optimized compiled artifacts; the two share the same set of operators and graph semantics and switch via different execution strategies. PyTorch’s answer is compiling into the framework (torch.compile); TVM’s answer is an independent compilation stack (models in, artifacts out)—different routes, same goal. The training in this course is over, but the next leg of ML systems (the complete theory of machine learning compilation) has a ready-made open-source course MLC (mlc.ai) that can connect directly—that course shares the same origin as this lecture, and the format of the notes and assignments is almost the same.

## Summary and Self-Check

Key points review:

- Deployment and training have different goals: training optimizes for throughput and convergence, while deployment optimizes for P99 latency, unit cost, and power consumption; inference only needs the forward pass, and the graph is already frozen, so a large amount of “overhead paid for flexibility” can be systematically reclaimed.
- Operator fusion does not save computation; it only saves memory access: intermediate tensors do not land in memory. For an elementwise chain, four memory-access passes are cut to two (5.37 ms to 2.68 ms); for a chain with a reduction, three passes are cut to one (4.03 ms to 1.34 ms); for lightweight convolutions such as $1 \times 1$, the memory-access overhead of not fusing BN+ReLU is on the same order as the convolution itself. In inference mode, BN is a constant affine transform and can be folded directly into the convolution weights.
- Quantization trades narrow types for bandwidth and size: fp16/bf16 halves them almost losslessly, while int8 gets one quarter but requires scaling factors (PTQ formula $s = \max|x|/127$) and hardware int8 paths; keeping the error within about one percent relative is usually acceptable, and if not, move on to QAT. Sparsity only yields real speedup when it is structured or hardware-supported.
- Machine learning compilation organizes deployment as a compilation problem: computational graph IR (fusion, folding, layout) → tensor program IR (scheduling, tiling, vectorization) → target code (LLVM, CUDA, vendor operator libraries), plus weight packing and a runtime to form the artifact; scheduling is treated as a search problem and handed to auto-tuning.
- Needle is structurally isomorphic to PyTorch/TVM but differs in depth: the former provides the skeleton and intuition, while the latter two add graph compilation, scheduling search, and numerical transformations. Interpreted execution in training mode and compiled execution in deployment mode—“the framework is a compiler”—is the convergence direction of modern systems.

Self-check questions:

1. Change worked example one into a three-op chain $Y = \mathrm{ReLU}(\mathrm{ReLU}(X + B) + C)$. Following the main text, list the number of memory-access passes, the number of bytes, and the runtime at 50 GB/s for both the unfused and fused schemes (you can verify directly by changing two lines in the script from the main text).
2. An inference service has an average latency of 30 ms and a P99 latency of 900 ms. Give at least three possible sources of tail latency, and explain for each whether dynamic batching would amplify or mitigate it.
3. Use symmetric int8 to quantize the vector $(2.0,\ -3.0,\ 0.1)$: manually compute the scaling factor, the quantized values, and the dequantized values, and explain why the relative error of the 0.1 component is particularly large. Which PTQ improvement method can specifically mitigate this?
