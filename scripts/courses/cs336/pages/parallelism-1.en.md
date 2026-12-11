> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 7 (Parallelism, taught by Percy Liang). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 7: Parallelism I — Data Parallelism and ZeRO

When a model no longer fits on one GPU, or one batch no longer finishes in reasonable time, training has to be cut across devices. This lecture covers the simplest and most widely used cut: data parallelism — every GPU holds a full replica of the model, eats a different shard of the batch, and averages gradients after backward. Two questions follow: what exactly gets synchronized each step, and how many bytes it costs; and how to eliminate the redundancy of every card storing everything — the answer is ZeRO sharding. The discipline of this lecture is accounting for memory byte by byte; tensor and pipeline parallelism wait until the next lecture.

### Data-parallel DDP: replicate the model, split the data

DistributedDataParallel (DDP) works like this: $N$ GPUs each hold a full parameter replica; each step the global batch is split into $N$ shards, one per GPU; forward and backward proceed independently, and after backward every card all-reduces its local gradients to the average, so every replica applies the same update and the parameters stay identical. The communication has an exact accounting: in a ring all-reduce, each card sends and receives $\frac{2(N-1)}{N}$ copies' worth of the gradient tensor. With $P$ parameters and $p$ bytes of gradient per parameter, per-GPU traffic per step is

$$
\text{per-GPU traffic per step} = \frac{2(N-1)}{N} \cdot P \cdot p\ \text{bytes}
$$

With 8 GPUs the factor is $2\times 7/8=1.75$: for a $4\times 10^9$-parameter model with bf16 gradients, each card sends and receives $1.75\times 8\ \mathrm{GB}=14$ GB every step. Bucketing gradients and launching reductions as backward proceeds lets the all-reduce overlap with the backward computation of later layers; the total volume of communication itself cannot be removed — it is the fixed tax of data parallelism.

### ZeRO: shard the three copies

Under mixed precision with AdamW, every parameter costs three things in device memory: bf16 weights 2 B, bf16 gradients 2 B, and optimizer states 12 B (fp32 master weight, momentum, and variance, 4 B each) — 16 B per parameter in all. Plain data parallelism has every card store all three in full. ZeRO (Zero Redundancy Optimizer) makes the plain observation that these quantities are independent parameter-by-parameter: they can be sharded across $N$ cards and gathered on demand. The three stages slice in, starting with the largest term:

| Stage | Sharded | Local bytes per param (8 GPUs) | Per GPU on 8 GPUs ($4\times10^9$ params) |
| --- | --- | --- | --- |
| Data parallelism (no sharding) | none | $2+2+12=16$ B | 64 GB |
| ZeRO-1 | optimizer states | $2+2+12/8=5.5$ B | 22 GB |
| ZeRO-2 | plus gradients | $2+14/8=3.75$ B | 15 GB |
| ZeRO-3 | plus weights (full sharding) | $16/8=2$ B | 8 GB = 7.45 GiB |

Note that every stage saves only memory: the FLOP count and per-step time do not shrink, and ZeRO-3 actually adds an all-gather of the weights before each layer's forward (and another gather in backward). PyTorch's FSDP (Fully Sharded Data Parallel) is the engineered realization of ZeRO-3: parameters are stored flat and sharded, gathered layer by layer for forward and released after use, gradients are reduce-scattered, and optimizer states are kept sharded — the same mathematics, pipelined into the training loop.

### Worked example: 4×10^9 parameters, 8 GPUs

Turn the table's accounting into a program and check it (practice question par2-q2b is exactly this computation):

```python
# 4e9 params, mixed precision + AdamW: 2 B weights + 2 B grads + 12 B optimizer
P, p_bytes = 4e9, 16
total = P * p_bytes
print(f"total states = {total/1e9:.0f} GB = {total/2**30:.2f} GiB")
N = 8
z3 = total / N
print(f"ZeRO-3 per GPU = {z3/1e9:.0f} GB = {z3/2**30:.2f} GiB")
z2 = P*2 + P*(2+12)/N
print(f"ZeRO-2 per GPU = {z2/1e9:.0f} GB = {z2/2**30:.2f} GiB")
comm = 2*(N-1)/N * P * 2
print(f"DDP gradient all-reduce per GPU per step = {comm/1e9:.0f} GB")
```

Actual output: the three memory terms total $4\times10^9\times 16=64$ GB $=59.60$ GiB; sharded evenly over 8 GPUs, ZeRO-3 puts 8 GB $=7.45$ GiB per card — precisely the answer to practice question par2-q2b; plain data parallelism instead leaves 59.60 GiB on every card, so ZeRO-3 cuts per-card pressure to one eighth of DDP's. Mind the units as well: 64 GB (decimal) is 59.6 GiB (binary); check which convention the question wants before answering.

### Gradient accumulation: saves activation memory, not time

When the desired batch does not fit, the standard trick is gradient accumulation: split a batch into $k$ micro-batches, run forward and backward on each, accumulating gradients weighted by $1/k$ into the same buffer, and only step the optimizer once all $k$ have run. What it saves is **activation memory** — only one micro-batch's activations are alive at a time, and activations grow linearly with batch size. What it does not save is **time** — the total FLOPs are unchanged, backward runs in full, and optimizer steps are fewer. Gradient accumulation is a batching workaround for tight memory, not an accelerator; to amortize communication as well, pair it with data parallelism and all-reduce the accumulated gradients once per step.

### Common pitfalls

- **Mistaking sharding for speed**: ZeRO removes memory redundancy, not compute time; ZeRO-3 adds two weight gathers per layer, and blindly maxing out sharding can be slower than ZeRO-1. First ask whether you are short on memory or short on speed, then pick a stage.
- **Ignoring activations**: 16 B/param covers only weights, gradients, and optimizer states; at large batch and long sequence lengths, activations easily exceed all three combined — without activation checkpointing, ZeRO-3 still overflows.
- **Communication not overlapped with compute**: if the all-reduce is serialized after the entire backward pass, every step pays a full communication stall; bucketed, overlapped reduction is DDP's default correct posture.
- **Treating gradient accumulation as free**: it saves no time, and it changes the effective batch size — learning rate and warmup must be re-tuned for the new effective batch; a run that "works" is not a validated experiment.
- **Mixing GB and GiB**: hardware specs use decimal GB, memory accounting often uses binary GiB, and the two differ by 7%; this page's 64 GB turning into 7.45 GiB per card is the product of two conversions — fix the convention before writing the number down.
- **Forgetting that all-reduce is about gradients**: DDP synchronizes the gradients from backward, not the parameters, not the optimizer states; miss the averaging for one step and the $N$ replicas immediately diverge into $N$ different models.

### Practice and self-check

Complete [Assignment 2, Task 2, "Training Memory Accounting", and Task 3, "Parallelism Memory and Bubble Accounting"](/workspace/cs336/a2-systems) in the workspace: turn this lecture's memory and communication formulas into programs, compared byte-exact as integers. Then return to [this lecture's item](/courses/cs336/learn/parallelism-1) and self-check with the three practice questions: what DDP synchronizes each step, how many GiB per GPU ZeRO-3 leaves for a $4\times 10^9$-parameter model, and what gradient accumulation does and does not save.
