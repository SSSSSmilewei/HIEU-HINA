This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.
## Lecture Overview



First, quantify the word "large." GPT-2 has 1.5 billion parameters, and GPT-3 has 175 billion; according to the accounting method in Section 5 of this page, the GPU memory state required to train the latter is measured in TB, while the largest single-GPU memory is only between 80–192 GB—a gap of one to two orders of magnitude, so "how to split" is therefore not a multiple-choice question but a required one. Fortunately, the answer is composable: the three types of parallelism each resolve one conflict and are basically orthogonal to one another, and modern large-model training is almost always a combination of the three. After studying this page, you should be able to look at the two rows of numbers for "GPU count—parameter count" and work out a feasible training plan yourself. First, remember three anchor numbers for this page: 16 bytes of training state per parameter, pipeline bubble rate $(p-1)/(m+p-1)$, and gradient synchronization of about $2S$ bytes per GPU.

With the systems accounting settled, the course returns to modeling itself: the next lecture moves into generative models and adversarial training.

## Data parallelism

**Data parallelism (Data Parallelism)** is the most direct scaling approach: each card holds a **complete model replica**, splits a large batch into $s$ shards, with each card taking one shard, and each performs forward and backward passes to compute local gradients; then the whole team **aggregates and averages** the gradients, and each card performs the same update. Before the update, the gradients of all replicas are strictly identical, so mathematically one step of data parallelism is equivalent to "performing one step of gradient descent with a batch $s$ times larger"—**trading communication for batch size**; that is its entire essence. There is one detail to note: for operators such as BatchNorm (Lecture 7) that depend on within-batch statistics, each card computes statistics from its own shard, so the replicas are not bitwise identical; therefore, one needs to synchronize statistics across cards or switch to a normalization layer that is insensitive to batch size.

Equivalence can be verified in two lines: let the full batch have $2s$ samples and each card receive $2$ (for simplicity); each card computes the average gradient over its own shard $\bar g_i$; all-reduce averaging yields $\frac{1}{s}\sum_i \bar g_i$, which under equal sharding is exactly equal to the average gradient over the full batch of $2s$ samples. Therefore, data parallelism does not change the math of any update step; it only raises the upper limit on "how large a batch can be" by a factor of $s$—it is the only parallel approach that leaves the optimization semantics untouched, which is also why it was the first to mature and is the most widely used.



Also note a scaling limit: the per-step communication volume of data parallelism is $2S$ and is independent of batch size, while the per-step computation grows with batch size—**the larger the batch, the more easily communication is amortized by computation**; conversely, with an extremely small batch and multiple GPUs, the communication proportion becomes unacceptably high. This explains why the premise for "data parallelism works everywhere" is that the per-GPU batch size should not be too small.

**Synchronous vs. asynchronous**. Synchronous data parallelism must wait for the slowest GPU at every step (the bucket effect), and in exchange the gradients are a clean average of the current batch; asynchronous data parallelism lets each GPU push gradients on its own without waiting for others, at the cost of **stale gradients**—the parameters in your hands may lag several steps behind others. Stale gradients are equivalent to adding noise to updates; gradients in small-batch settings are noisy to begin with and are often tolerated, but exact convergence requires additional conditions as safeguards, so the mainstream of large-scale training today is still synchronous. Historical footnote: asynchronous schemes were first implemented with **parameter servers**—dedicated machines hold an authoritative copy of the parameters, and workers continuously pull parameters and push gradients; the drawbacks are that a central service is required and staleness is uncontrolled. Later, as collective communication (all-reduce such as NCCL) matured, synchronous data parallelism grew into a decentralized, fully symmetric structure, and parameter servers thus faded from the mainstream. Structural diagram:

```python
init_process_group()                 # 建立 s 个进程的通信组
model = build_model().to(device)     # 每卡一份完整副本
for x, y in shard(loader):           # 每卡只迭代自己的数据分片
    loss = loss_fn(model(x), y)
    loss.backward()                  # 各自反向，得到本地梯度
    all_reduce_mean(model.grads())  # 梯度求和取平均（分块流水化进行）
    optimizer.step()
    optimizer.zero_grad()
```

## Pipeline parallelism

Data parallelism presupposes that "a single GPU can hold the entire model"; when it cannot, the model must be split along two dimensions: depth and width. This section first covers **splitting depth**: pipeline parallelism, and the next section covers **splitting width**: tensor parallelism.



$$\frac{p-1}{m+p-1}.$$

Worked example: $p = 4$ stages, $m = 4$ microbatches, forward fill diagram (numbers are microbatch IDs, · is a bubble):

```text
时间槽:   1   2   3   4   5   6   7
设备 1:  1   2   3   4   .   .   .
设备 2:  .   1   2   3   4   .   .
设备 3:  .   .   1   2   3   4   .
设备 4:  .   .   .   1   2   3   4
```



One small step further: in the figure above, each device runs all forward passes of the 4 micro-batches to completion before starting backward, so **in-flight activations** (forward results kept for backward) pile up to at most $m$ copies. The improved schedule **1F1B** (one-forward-one-backward, alternating one forward pass with one backward pass) lets devices take in and drain as they go: after entering steady state, each forward pass is followed by retiring one backward pass, and in-flight activations fall back to about $p$ copies. The bubble rate is unchanged (still $(p-1)/(m+p-1)$), yet memory pressure is much lower—the trade-off between time and space is a recurring theme in this lecture.

## Tensor parallelism and 3D parallelism



**3D parallelism** is the standard answer for combining the three, with the division of labor matched to the "frequency and volume" of communication: **tensor parallelism** communicates most frequently, so it is placed within a single machine's high-bandwidth domain; **pipeline parallelism** only passes activation tensors at stage boundaries, with small volume and point-to-point communication across machines; **data parallelism** replicates the entire training replica at the outermost layer, with one large all-reduce per step, is the easiest to overlap with computation, and can span many machines. The typical deployment of GPT-style large models can be summed up in one sentence: "tensor within a machine, pipeline across machines, data globally." The symptoms of exceeding GPU memory are worth knowing in advance: either a hard failure (out-of-memory directly reports an error and exits), or a soft failure—the framework swaps overflowing tensors to host memory, throughput plummets without any error, and it is extremely difficult to pinpoint at a glance. Therefore, GPU memory should be **calculated in advance according to the accounting in this section**, rather than waiting until training crashes to go back and investigate.

Take a concrete combination to calculate the scale: training a 175B model, with 8 GPUs within a machine using NVLink for tensor parallelism (each GPU holds $1/8$ of the weights within a layer), 16 pipeline stages across 16 machines, and data parallelism with 32 ways, for a total of $8 \times 16 \times 32 = 4096$ GPUs—the same order of magnitude as publicly reported large-model training scales. The numbers are pedagogical calculations; the multiplicative relationship is the real structure.

## Mixed precision

When compute is insufficient, the second lever is word length. An fp32 number is 4 bytes: 1 sign bit + 8 exponent bits + 23 mantissa bits. **Half-precision fp16**: 1 + 5 + 10, 2 bytes; **bfloat16 (bf16)**: 1 + 8 + 7, 2 bytes. The mantissa determines precision, and the exponent determines dynamic range: the normal number range of fp16 is approximately $[6 \times 10^{-5}, 65504]$; smaller values fall into the **subnormal** range (representable down to $6 \times 10^{-8}$, but precision drops sharply), and anything smaller **underflows to 0**; bf16 shares an 8-bit exponent with fp32 and has the same dynamic range (about $10^{\pm 38}$), at the cost of only 7 mantissa bits remaining.

The standard recipe for mixed precision training involves four things.

First, **the forward pass and matrix multiplication run in 16-bit**: both throughput and memory are roughly halved, which is the gain.

Second, **keep an fp32 master copy of the weights (Master Weights)**. The update amount of one optimizer step (e.g., $\alpha \hat m / (\sqrt{\hat v} + \epsilon)$) is often smaller than the representation granularity of 16-bit floating point; accumulating directly on 16-bit weights will cause the "rounding-to-identical" phenomenon where "the weights before and after the update are bit-for-bit the same"—the update is done in vain. Therefore, store the weights in fp32 and apply updates back to fp32, and at each step **project** out a 16-bit copy for use in the forward and backward passes. To calculate the "rounding-to-identical" more concretely: the representation granularity of fp16 near 1.0 is $2^{-10} \approx 9.8 \times 10^{-4}$; if the update amount of one step is $5 \times 10^{-4}$ (a completely normal magnitude), then $1.0 + 0.0005$ rounds back to 1.0—this step is as if it were not taken; if this happens for several consecutive steps, training appears to be running while the weights do not move at all. The granularity of fp32 is $2^{-23} \approx 1.2 \times 10^{-7}$, which is more than enough for the update magnitude.

Third, **loss scaling (Loss Scaling)**. The gradients in backpropagation are numbers obtained by multiplying all the way back from the loss, successively multiplied by several Jacobians smaller than 1; the true gradient may be so small that it falls outside the representable range of fp16. Worked example: a parameter's true gradient is $1 \times 10^{-8}$—fp16 cannot even reach the subnormal lower limit $6 \times 10^{-8}$, so it directly underflows to 0, and this entire piece of gradient information is lost; multiply the loss by $2^{16} = 65536$ and then backpropagate, and this gradient is scaled up to $6.55 \times 10^{-4}$, falling safely within the normal representable range; before the optimizer update, divide the gradient back by 65536. Mathematically an identity, numerically a lifesaver. The scaling factor is adaptively maintained by the framework (if overflow is detected, halve the factor; if stable for a long time, try doubling it).

Fourth, **use fp32 for accumulation and reduction**: the rounding error of the sum is no longer amplified by a short mantissa.

Why must fp16 be paired with loss scaling, and why does bf16 basically not use it? bf16 has the same dynamic range as fp32, so the magnitudes of gradients basically will not go out of range, and **no scaling is needed**; the cost is coarse precision per operation, with an fp32 master copy and fp32 accumulation as a fallback. Large-scale training in recent years has therefore generally switched to bf16, eliminating a whole scaling mechanism. Why scale up from the loss side rather than from the gradient side? Because the backpropagation graph from the loss to each parameter is a multiplication chain: multiply the loss at the head of the chain by $\lambda$, and every gradient at the tail of the chain is automatically multiplied by $\lambda$—without touching any intermediate implementation. Scaling must be applied at the head of the chain: scale in one place, benefit throughout. A hardware-side echo: modern GPU matrix multiplication units (tensor cores) natively accept 16-bit inputs and accumulate internally in fp32—the "matrix multiplication beyond the balance point" in the roofline from the previous lecture is exactly realized in hardware in the form of "low-precision in, high-precision accumulation."

All three formats consolidated into one table:

| Format | Sign/Exponent/Mantissa | Bytes | Dynamic range | Typical use |
| --- | --- | --- | --- | --- |
| fp32 | 1/8/23 | 4 | about $10^{\pm 38}$ | master weights, moments, accumulation |
| fp16 | 1/5/10 | 2 | about $6\times10^{-5}$ to 65504 | forward and backward (with loss scaling) |
| bf16 | 1/8/7 | 2 | about $10^{\pm 38}$ | forward and backward (no scaling needed) |

## GPU memory economics

Training large models requires accounting for GPU memory in four categories: **training state** (parameters, gradients, and optimizer states), **activations**, **communication and temporary buffers**, and **state sharding** that partitions them. Let's first account for the most rigid item—the training state under the Adam optimizer with mixed precision (fp16)—listing it item by item:

| State | Precision | Bytes/parameter |
| --- | --- | --- |
| Training weight copy | fp16 | 2 |
| Gradient | fp16 | 2 |
| fp32 master weight copy | fp32 | 4 |
| Adam first moment $m$ | fp32 | 4 |
| Adam second moment $v$ | fp32 | 4 |
| Total | — | 16 |

The origin of the two moments is covered in Lecture 5: Adam maintains two running averages for each parameter — the first moment $m$ and the second moment $v$ — and these are exactly the terms that take up half of the 16 bytes.

**16 bytes per parameter**. Along with an easily overlooked fact: pure fp32 training (weights 4 + gradients 4 + two moments 8) is likewise 16 bytes per parameter—what mixed precision saves is the word length of activations and the forward pass, not a single byte of optimizer state. Zooming out to model scale to see how rigid this is: 7 billion parameters need $7 \times 10^9 \times 16 = 112$ GB for training state alone, which won't fit on a single 80 GB card; 13 billion parameters 208 GB; 70 billion parameters 1.12 TB. By contrast, **inference** needs only fp16 weights totaling $2 \times 7 \times 10^9 = 14$ GB, more than enough for one card—"training is more expensive than inference" is first and foremost expensive because of this optimizer bill.

The second is **activations**. Backpropagation requires the forward intermediate results of each layer, and this grows multiplicatively with the number of layers, batch size, and sequence length. Worked example (order-of-magnitude estimate; specifics vary by implementation): for a 24-layer Transformer with batch size 8, sequence length 1024, and hidden width 4096, the input tensor of each block is $8 \times 1024 \times 4096 \times 2$ bytes $= 64$ MB; when storing only block inputs (with checkpointing enabled), it is about $24 \times 64\text{MB} \approx 1.5$ GB; if checkpointing is not enabled, each layer also has to additionally retain attention matrices (about $8 \times 1024 \times 1024$ per head, plus the intermediate tensors of each layer) for use in the backward pass, and the total can easily reach tens of GB. The trade-off of **activation checkpointing (Activation Checkpointing, also called gradient checkpointing)** is "trading recomputation for memory": the forward pass saves only the input of each block and discards the intermediate results within the block, and when the backward pass reaches that block, it recomputes them on the spot. The cost is roughly equivalent to doing one extra forward pass (step time is multiplied by about 1.33), and activation memory drops to "one tensor per block". It is almost always enabled for 7B-scale training.

The third item is **communication and temporary buffers**: all-reduce buckets, temporary storage for ZeRO parameter gathering, and the one-off workspace when the optimizer performs a fused update together often take up several GB—when per-GPU memory is tight, they are exactly the few GB that break the camel's back. The fourth item is **state sharding**. **ZeRO (Zero Redundancy Optimizer)** observes that data parallelism makes every GPU redundantly store the same 16 bytes/parameter of state, which is pure redundancy. The sharding scheme is staged according to "shard whichever item is over budget": stage 1 shards the optimizer states (two moments totaling 8 bytes/parameter) across $s$ GPUs; stage 2 also shards the gradients (2 bytes); stage 3 shards even the weights together with the master copy—each GPU keeps only $\frac{2+2+8}{s}$ bytes/parameter in steady state (ignoring temporary gathering when used). Worked example: a 7

Work through all three calculations together: a 13B model and 8 80 GB cards. With no sharding at all: the training state is $13 \times 16 = 208$ GB, which cannot fit on a single card, so it is ruled out immediately. ZeRO-2 (shard gradients and optimizer states, keep weights): per card $2 + 4 + \frac{2+8}{8} \approx 7.25$ bytes/parameter, about 94 GB, still exceeds capacity. ZeRO-3: per card $\frac{16}{8} = 2$ bytes/parameter, about 26 GB; adding activations (a few GB after checkpointing) and communication buffers, it fits on an 80 GB card—the scheme is viable. The real layout of course still needs further fine-tuning, but this algorithm of "stepping up level by level until it fits" is the entire skeleton of the layout.

**Gradient Accumulation** is an orthogonal technique for achieving a large batch with limited GPU memory: split a logically large batch into several micro-batches and run forward and backward sequentially, **without zeroing the gradients and accumulating them step by step**, and after accumulating $k$ micro-batches, take one optimizer step. For example, with micro-batch size 4 and 8 accumulation steps, the effective batch size is 32. It is naturally complementary to data parallelism: use it when a single GPU can fit the model but not the desired batch size; in multi-GPU scenarios, "intra-GPU accumulation + inter-GPU all-reduce" can push the effective batch size arbitrarily large. For example, if a single GPU's memory is only enough for micro-batch size 2, use 4 accumulation steps and then 8-GPU data parallelism, giving an effective batch size of $2 \times 4 \times 8 = 64$. Note that during accumulation, gradients reside in memory—what it saves is activations, not gradients and states. Semantically, it produces the same gradient as data parallelism: the average over $k$ micro-batches is exactly equal to the average gradient of computing a batch $k$ times larger all at once (with equal sharding, the mean equals the mean of means); the only difference is wall-clock time—serial accumulation has no parallel speedup and is purely a compromise when memory is insufficient.

## Summary and Self-Check

Key points:

1. Data parallelism: each GPU holds a full replica and only the data is split: after all-reduce averages the gradients, updates are synchronized, equivalent to one step of gradient descent with a batch size $s$ times larger; each GPU sends and receives about $2S$ bytes per step ($S$ is the total gradient size), and must use a low-latency interconnect and overlap with computation.
2. Pipeline parallelism bubble rate $(p-1)/(m+p-1)$: increasing the number of micro-batches $m$ is the primary lever for reducing bubbles; at $p=8$, the bubble rate for $m=16$ is 30.4%, and for $m=64$ it drops to 9.9%.
3. Tensor parallelism uses "column splitting + row splitting" to split intra-layer matrix multiplication, with all-reduce only at layer boundaries; communication is the most frequent, so keep it within a single machine; 3D parallelism is "intra-machine tensor, inter-machine pipeline, global data".
4. The four components of mixed precision: 16-bit forward, fp32 master weights, loss scaling, and fp32 accumulation; bf16 has the same dynamic range as fp32, so scaling can be omitted.
5. The training state for Adam with mixed precision is 16 bytes per parameter, so 7B is 112 GB; the remedies, in order, are activation checkpointing (saves activations), ZeRO sharding (saves state), and gradient accumulation (build a large batch with small GPU memory).
6. Order-of-magnitude quick reference: 7B weights in fp16 total 14 GB; training state 112 GB; with ZeRO-3 and 64 GPUs, each GPU has about 1.3 GB steady state; gradient all-reduce traffic is about $2S$ bytes per GPU.

Self-check questions:

1. For data parallel training of a 3-billion-parameter fp16 model on 12 GPUs, approximately how much all-reduce traffic is there per GPU per step? ($S = 6$ GB, about $2 \times \frac{11}{12} \times 6 = 11$ GB per GPU.)
2. For a pipeline at the $p = 6$ stage, to reduce the bubble rate below 20%, at least how many micro-batches are needed? (Solve $\frac{5}{m+5} < 0.2$, obtaining $m > 20$, at least 21.)
3. Why must Adam's two moments be kept in fp32? What problem arises if $v$ (the moving average of squared gradients) is also compressed to fp16? (The magnitude of $v$ is very small, and after taking the square root it directly enters the update denominator; fp16's range and precision are both insufficient to preserve it, so the update will be distorted or even diverge.)
4. Why can bf16 be used without loss scaling? (Its exponent bits are the same as fp32 and its dynamic range is identical, so the magnitude of gradients will not go out of range; the cost is a shorter mantissa and coarse precision for a single operation, which is backed by the fp32 master copy and accumulation.)
