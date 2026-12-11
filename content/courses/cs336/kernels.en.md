> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 6 (Kernels, Triton, taught by Percy Liang). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 6: Kernels and Triton — FlashAttention's Online Softmax

Last lecture took the GPU apart into SMs, warps, and a memory hierarchy; this one answers "how do I use it?" Behind every PyTorch operator is a kernel launch — a function handed from the host to the GPU to execute. When the framework's default path treats device memory as a serving window, writing the $T\times T$ intermediate matrices out and reading them back, hand-writing kernels becomes the main lever for pushing large-model training through the bandwidth wall. This lecture's protagonist, FlashAttention, is the finest victory on that road: mathematically equivalent to standard attention, while memory drops from materializing $O(T^2)$ to $O(T)$.

### What a kernel is: moving the program next to the data

A kernel is a function you write for the GPU: one launch from the host specifies how many blocks the grid has and how many threads each block has, and tens of thousands of blocks then blanket the 108 SMs and execute in parallel. Everything you need to worry about was laid out last lecture: how to tile the data, how to split work across threads, how to coalesce accesses. Tiling is the central move: copy a chunk of data from HBM into shared memory (192 KB per SM), reuse it up close many times, and write the result back — one transfer bought with tens of reuses, the standard stance against the bandwidth wall.

Row-wise normalization like softmax is the cautionary tale: if the score matrix $S=QK^{\top}/\sqrt{d}$ already sits in device memory, the normalization scans the row once for the max, once for the sum of exponentials, and once more to divide — three full-row passes, with HBM bandwidth burned on moving the same data over and over. Fused framework operators (like `torch.softmax`) collapse those into one pass, but they cannot save attention itself: the standard implementation materializes $S$, then materializes the normalized probability matrix — two $T\times T$ tables taking a round trip through device memory.

### Softmax: from two passes to one online pass

Numerically stable softmax subtracts the row max before exponentiating (in fp32, $e^{88}$ already overflows):

$$
\mathrm{softmax}(s)_i = \frac{e^{s_i - m}}{\sum_j e^{s_j - m}}, \qquad m = \max_j s_j
$$

The classic implementation therefore needs two passes: one scan of the full row to get $m$, then a second to compute the output — and the trouble is not the extra pass but that "full row" means $m$ can only be known after every score has been seen. The online version's key observation: $m$ and the denominator can both be revised as you go — after each block, rescale the old partial sums by the new max, so any new block can be merged at any time. That is the whole secret of FlashAttention.

### FlashAttention: running max and running sum

Suppose several blocks have been processed and we maintain three quantities: the running max $m$, the running sum $l=\sum e^{s-m}$, and the unnormalized output accumulator $\mathrm{acc}=\sum e^{s-m}v$. A new block arrives with in-block scores $s_i$ ($i$ ranges over the block's keys); the update is three steps:

$$
m^{\text{new}} = \max\!\left(m,\; \max_i s_i\right)
$$

$$
l^{\text{new}} = l \cdot e^{\,m - m^{\text{new}}} + \sum_i e^{\,s_i - m^{\text{new}}}
$$

$$
\mathrm{acc}^{\text{new}} = \mathrm{acc} \cdot e^{\,m - m^{\text{new}}} + \sum_i e^{\,s_i - m^{\text{new}}} v_i
$$

The old accumulated values are rescaled by $e^{m-m^{\text{new}}}$; if the new block did not raise the max, the factor is 1 — a wasted multiply, but harmless. After the last block, $o=\mathrm{acc}/l$ finishes with a single normalization. Throughout, each block of scores is discarded as soon as it is used, and the $T\times T$ matrix never enters device memory: attention memory is $O(T)$, and the result is mathematically identical to the standard implementation (only the floating-point association order differs). The backward pass does the same, recomputing instead of storing, which saves the most expensive copy of memory in training.

### Worked example 1: how big is one attention matrix?

Single head, sequence length $T=4096$, fp16 storage — the device-memory cost of one $T\times T$ score matrix:

```python
# Single head, fp16: how much device memory does one T x T score matrix take?
T = 4096
bytes_matrix = T * T * 2                    # 2 bytes per fp16 element
print(f"T={T}: {bytes_matrix} B = {bytes_matrix / 2**20:.0f} MiB per head")
n_heads = 32
total = bytes_matrix * n_heads
print(f"32 heads: {total} B = {total / 2**30:.1f} GiB per layer (scores only)")
```

Actual output: a single head costs $4096^2\times 2=33554432$ B, i.e. 32 MiB; 32 heads make 1.0 GiB per layer — and that is only one forward score table; the standard implementation also materializes the normalized probability matrix, and the backward pass either stores or recomputes yet more. One such copy per layer per sample, and device memory detonates immediately; practice question 2 tests exactly this 32 MiB.

### Worked example 2: single-query online softmax, step by step

Take the scale of Assignment 2 Task 1's public test case: $d=2$, $T=4$, block size $B=2$, query $q=(1.0,\ 0.5)$, with 4 rows each of keys and values. Walk the blocks with the three-step recurrence:

```python
# Worked example: single-query online softmax, d=2, T=4, block size B=2
import math
q  = [1.0, 0.5]
K  = [[1, 0], [0, 1], [1, 1], [0, 0]]
V  = [[1, 0], [0, 1], [0, 0], [1, 1]]
m, l, acc = -math.inf, 0.0, [0.0, 0.0]
for j in range(0, 4, 2):                              # stream key/value blocks
    s = [sum(q[i]*k[i] for i in range(2)) / math.sqrt(2) for k in K[j:j+2]]
    m_new = max(m, max(s))                            # running max
    a = 0.0 if m == -math.inf else math.exp(m - m_new)
    l  = l*a + sum(math.exp(si - m_new) for si in s)  # rescale, then add
    acc = [c*a for c in acc]
    for i, si in enumerate(s):
        e = math.exp(si - m_new)                      # stable exponentials
        acc = [acc[c] + e*V[j+i][c] for c in range(2)]
    m = m_new
    print(f"block: m = {m:.6f}, l = {l:.6f}")
print("o = " + " ".join(f"{c/l:.6f}" for c in acc))
```

Actual output: after block 1, $m=0.707107$ and $l=1.702189$; block 2 first rescales the old sum by $e^{0.707107-1.060660}=0.702189$ and then accumulates, giving $m=1.060660$ and $l=2.541484$; finally $o=(0.412521,\ 0.330238)$. Assignment 2 Task 1 asks precisely for the per-block running statistics and the final vector — these $m$ and $l$ values are the standard answer on the first line of the judge's test case.

### Triton: the block-level programming model

Writing CUDA means facing threads, shared memory, and synchronization primitives head-on; Triton raises the abstraction to the block level: a program written in Python syntax and decorated with `@triton.jit` pretends to own a block-sized tensor, and the compiler lays it onto warps, registers, and shared memory. Triton pseudocode for the single-query online softmax, in exactly the same terms as the worked example above and Assignment 2 Task 1:

```python
# Triton-style pseudocode: one program per query row, stream K/V in blocks
@triton.jit
def flash_attn_kernel(Q, K, V, O, T, B: tl.constexpr):
    row = tl.program_id(0)                       # one program per query row
    q = tl.load(Q + row * d + tl.arange(0, d))   # this row's query vector
    m = -float("inf"); l = 0.0; acc = tl.zeros([d], tl.float32)
    for j in range(0, T, B):                     # stream key/value blocks
        k_block = tl.load(...)                   # B x d tile of K
        v_block = tl.load(...)                   # B x d tile of V
        s = tl.dot(q, tl.trans(k_block)) / sqrt(d)   # block scores
        m_new = tl.maximum(m, tl.max(s))            # running max
        a = tl.exp(m - m_new)                       # rescale factor
        p = tl.exp(s - m_new)                       # stable exponentials
        l = l * a + tl.sum(p)                       # running sum
        acc = acc * a + tl.dot(p, v_block)          # unnormalized output
        m = m_new
    tl.store(O + row * d + tl.arange(0, d), acc / l)   # normalize once
```

In the pseudocode, `tl.dot` goes to tensor cores, and the block size $B$ is a compile-time constant that sets shared-memory usage and the degree of GPU parallelism. The real FlashAttention2 kernel additionally handles multiple heads, causal masks, and the backward pass — but its soul is those three lines of recurrence.

### Common pitfalls

- **Forgetting the $\sqrt{d}$**: scores without the $1/\sqrt{d}$ scaling grow with the feature dimension, the softmax saturates to one-hot, gradients vanish — the most common elementary mistake when implementing attention.
- **Exponentiating without subtracting the max**: in fp32, $e^{88}$ already overflows, and scores easily run past a hundred on long sequences; maintaining the running max is not cosmetic polish, it is what makes the computation possible at all.
- **Non-deterministic atomic accumulation**: if several blocks add into the same location with atomic adds, floating-point addition's non-associativity means each run associates in a different order and results drift bit-wise; when bit-exact reproducibility matters, switch to deterministic block-local reductions.
- **Treating FlashAttention as an approximation**: it only reorders which block is computed when and when rescaling happens, and is mathematically equivalent to plain softmax; it wins on memory and bandwidth, not by trading away precision.
- **Re-reading the full row in a two-pass softmax**: the tiling already brought the row into shared memory, yet the kernel goes back to HBM for the max; before writing a kernel, count how many times each byte gets moved.
- **Careless block sizes**: $B$ too small and loop/launch overhead eats the gains; too large and it no longer fits in shared memory and resident warps shrink; $B$ must divide $T$, which the Assignment 2 statement guarantees.

### Practice and self-check

Complete [Assignment 2, Task 1, "FlashAttention Online Softmax"](/workspace/cs336/a2-systems) in the workspace: implement the single-query blocked recurrence, print each block's running statistics and the final vector, and pass all public and hidden cases; Tasks 2 and 3 of the same pack turn the memory and parallelism accounting into programs. Then return to [this lecture's item](/courses/cs336/learn/kernels) and self-check with the three practice questions: the core idea of FlashAttention, where the 32 MiB comes from, and the two statistics that must be maintained per block.
