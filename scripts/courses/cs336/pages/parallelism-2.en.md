> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 8 (Parallelism, taught by Tatsu Hashimoto). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 8: Tensor and Pipeline Parallelism

Last lecture's data parallelism quietly assumed that every GPU can hold the full model — weights, gradients, and optimizer state. Past a certain parameter count the assumption collapses, and this lecture introduces two ways to cut the model itself apart: tensor parallelism (TP) splits the large matrix multiplies inside a layer across GPUs, while pipeline parallelism (PP) slices the stacked layers into stages, each owned by its own group of GPUs. The former adds communication inside the layer, the latter adds idle time to the schedule; wrapped in an outer layer of data parallelism, they form the 3D parallelism of modern large-model training.

### Tensor parallelism: slicing the matmuls

Megatron-LM's cuts are plain and exact: the attention QKV projection is split along the output dimension (by **columns**) and the output projection along the input dimension (by **rows**); in the MLP the first matrix is column-split and the second row-split. Column-splitting gives every rank the same input, each computing a slice of output columns that concatenate back with no communication; row-splitting leaves each rank holding only a partial sum, and the pieces must be added across GPUs to recover the full output — that addition is an all-reduce:

$$
\underbrace{Y = [\,X A^{(1)} \;\cdots\; X A^{(t)}\,]}_{\text{column split: outputs concatenate, no communication}} \qquad
\underbrace{Y = \sum_{i=1}^{t} X^{(i)} A^{(i)}}_{\text{row split: partial sums need an AllReduce}}
$$

Pairing the two cuts leaves exactly two communication points per layer: one at the attention exit, one at the MLP exit. Every transformer layer therefore issues **exactly 2 all-reduces in the forward pass, and backward adds one at each of the same points**. The traffic scales with depth and sits on the critical path of every layer — a realistically sized configuration shows how heavy that is:

```python
# Per-micro-batch all-reduce traffic of Megatron-style tensor parallelism
b, s, d = 8, 2048, 4096        # micro-batch, sequence length, hidden dimension
msg = b * s * d * 2             # one bf16 activation block: 2 bytes per element
per_layer = 4 * msg             # 2 all-reduces forward (attn + MLP) + 2 backward
total = per_layer * 80          # an 80-layer transformer
print(f"{msg / 1e6:.1f} MB per all-reduce")
print(f"{total / 1e9:.1f} GB per micro-batch over 80 layers")
print(f"NVLink at 600 GB/s: {total / 600e9 * 1e3:.1f} ms")
print(f"NIC at 25 GB/s:     {total / 25e9:.2f} s  ({600 / 25:.0f}x slower)")
```

Running it: one all-reduce message is 134.2 MB, and 80 layers move 42.9 GB per micro-batch; at 600 GB/s NVLink this costs 71.6 ms, while a 25 GB/s inter-node NIC turns the same bytes into 1.72 s — 24 times slower, communication overtaking compute. The conclusion is blunt: **TP degree belongs inside the high-bandwidth domain** (typically the 8-GPU NVLink box); running TP across machines swaps every layer's critical path for a network cable.

### Pipeline parallelism: micro-batches and bubbles

When TP stops scaling, cut differently: split the model's layers into $p$ stages, each resident on its own group of GPUs, with only activations passed point-to-point between adjacent stages — large messages, low frequency, a natural fit for crossing machines. Each batch is further split into $m$ micro-batches that flow through the pipe in turn. Pipelines inherently fill and drain: at the start the last stage idles waiting for the first micro-batch to traverse the whole pipe, and at the end the first stage waits for the last backward to return — this collective idling is the **bubble**. A step takes roughly $m+p-1$ micro-batch times, of which only $m$ do useful work:

$$
\text{bubble fraction} = \frac{p - 1}{m + p - 1}
$$

The bubble depends only on the relative size of $p$ and $m$ — the more stages, the more micro-batches it takes to keep the pipe full:

```python
# Pipeline bubble fraction (p - 1) / (m + p - 1) with p = 8 stages
p = 8
for m in (8, 16, 56):
    frac = (p - 1) / (m + p - 1)
    print(f"m = {m:2d}: bubble = {frac * 100:.1f}%")
```

Running it: with $p=8$, micro-batches $m=8$ idle 46.7% of the time (nearly half), $m=16$ brings that to 30.4%, and $m=56$ down to 11.1% — the exact number comprehension question par2-q2 asks for. Raising the micro-batch count is the first lever against bubbles, which is why pipeline training splits its batch so finely.

### 1F1B scheduling: taming activation memory

Naive GPipe scheduling runs the forward pass for all $m$ micro-batches before starting backward from the last one, so the busiest stage holds $m$ sets of activations at once and peak memory grows linearly in $m$ — the bubble formula pushes $m$ up, the memory budget pushes it down. 1F1B (one-forward-one-backward) breaks the deadlock: once the pipeline is full, the steady state alternates one forward with one backward, so the earliest micro-batch finishes backward first and releases its activations first; resident activations per GPU drop from $m$ sets to about $p$, while the bubble is untouched. Megatron and DeepSpeed use it by default.

### The 3D composition: data × tensor × pipeline

Real training nests all three: data parallelism at the outermost layer replicates the whole TP×PP combination; inside, PP cuts layers across machines; within a machine, TP cuts the matmuls. There is exactly one constraint among the three degrees:

$$
d_{\mathrm{dp}} \times d_{\mathrm{tp}} \times d_{\mathrm{pp}} = \#\mathrm{GPUs}
$$

Placement follows the "communication personality" of each axis: TP's all-reduces are large and frequent, so TP stays locked inside the NVLink domain ($d_{\mathrm{tp}}=8$ is the usual ceiling); PP passes activations point-to-point between adjacent stages — big, infrequent, suited to crossing machines; DP synchronizes gradients once per step, small enough to overlap with compute and free to scale at the outermost layer. On 64 GPUs a natural layout is $d_{\mathrm{tp}}=8 \times d_{\mathrm{pp}}=4 \times d_{\mathrm{dp}}=2$: TP within each NVLink box, PP across 4 machines, DP replicating the whole thing twice. The three degrees must multiply to exactly the GPU count — one off in either direction and no legal topology exists.

### Common pitfalls

- **TP across machines**: setting $d_{\mathrm{tp}}=16$ over two nodes sends all four per-layer all-reduces over 25 GB/s NICs, and communication outlasts compute; keep TP inside the NVLink domain and hand cross-machine work to PP.
- **Too few micro-batches**: $p=8$ stages fed with $m=8$ micro-batches wastes 46.7% of every step to bubbles; run the bubble formula before choosing $m$.
- **Degrees that don't multiply to the GPU count**: if $d_{\mathrm{dp}} \times d_{\mathrm{tp}} \times d_{\mathrm{pp}}$ misses the total, launch either fails or silently degrades into a wrong topology; fix the product in the launch script.
- **Stages split by layer count, not FLOPs**: an even split by layers overloads the stage holding the embedding and the output projection, and the slowest stage drags the whole pipeline; balance stages by compute and move half a layer when needed.
- **TP degree not dividing the head count**: with 8 attention heads there is no legal $d_{\mathrm{tp}}=16$ sharding — heads will not split; TP must divide the number of heads, which often caps it at 8.

### Practice and self-check

Finish [Assignment 2, Task 3 "Parallel strategies: memory and bubbles"](/workspace/cs336/a2-systems) in the workspace: turn this page's bubble formula and memory accounting into code, and pass all four (including hidden) cases. The comprehension questions on the item page ([Tensor and pipeline parallelism, and the 3D composition](/courses/cs336/learn/parallelism-2)) check whether you really read this page: how many all-reduces a layer incurs under TP, how to plug numbers into the bubble formula, and who stays on-node versus crosses machines in 3D parallelism.
