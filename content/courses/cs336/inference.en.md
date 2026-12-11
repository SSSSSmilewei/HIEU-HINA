> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 10 (Inference, taught by Percy Liang). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 10: Inference

Training ends; the rest of a model's life is inference, and so is almost all of the serving cost. This lecture takes autoregressive decoding apart and audits it: why generating one token reads every weight, what the KV cache saves, why prefill and decode are two entirely different workloads, and which line item each piece of the modern inference stack — continuous batching, PagedAttention, and speculative decoding — settles.

### Autoregressive decoding: one token at a time

Inference is a loop: feed the sequence in, read the next-token distribution off the last layer, sample one token, append it, repeat. The first pass over the prompt is **prefill**: its $T$ positions compute in parallel, an honest large matmul with high arithmetic intensity that keeps the GPU fed. Every step after that adds a single token and is **decode**: about 2 FLOPs per parameter, yet the whole weight matrix must be dragged through memory — roughly 1 FLOP per byte, pinned down by bandwidth. Measure a 7B model against the roofline:

```python
# Decode vs prefill arithmetic intensity (FLOPs per byte moved) for a 7B model
N = 7e9                       # parameters
w_bytes = 2 * N               # bf16 weights, read once per decode step
flops_decode = 2 * N           # one new token: ~2 forward FLOPs per parameter
print(f"decode, batch 1: {flops_decode / w_bytes:.0f} FLOP/byte")
T = 2048
print(f"prefill, T={T}:      ~{T * 2 * N / w_bytes:.0f} FLOP/byte (weights amortized over T tokens)")
print(f"A100 ridge point:    {312e12 / 1.55e12:.0f} FLOP/byte")
```

Running it: a decode step sits at about 1 FLOP/byte, prefill at about 2048, while the A100's ridge point (peak compute divided by bandwidth) is about 200 FLOP/byte. Same model, same card: prefill is a compute-bound batch job, decode a bandwidth-bound token-by-token crawl — every inference-engine design choice revolves around this asymmetry.

### The KV cache: never compute it twice

Each decode step produces one new token, yet attention must let it interact with every past position. The naive fix — re-running the forward pass over the whole prefix each step — repeats the work of $T$ tokens $T$ times and blows up quadratically in length. The KV cache stores the K and V of every past position at every layer: the new token computes only its own q, k, v and attends against the cache, so the repeated work drops to O(1) per step. The price is memory:

$$
\text{KV cache bytes} = 2 \cdot L \cdot T \cdot n_h \cdot d_h \cdot \text{bytes per element}
$$

The factor 2 is the two copies K and V; $L$ is layers, $T$ sequence length, $n_h$ heads, $d_h$ head dimension. A realistic ledger:

```python
# KV cache size: 2 * layers * tokens * heads * head_dim * bytes per element
L, n_h, d_h, T, elem_bytes = 32, 8, 64, 2048, 2     # fp16: 2 bytes per element
kv_bytes = 2 * L * T * n_h * d_h * elem_bytes       # one K and one V per layer/head
per_token = 2 * L * n_h * d_h * elem_bytes
print(f"{per_token / 1024:.0f} KiB per token")
print(f"{kv_bytes / 2**20:.0f} MiB for T = {T}, batch 1")
print(f"{40 * 2**30 / kv_bytes:.0f} concurrent sequences fit in 40 GiB")
```

Running it: 64 KiB per token, so a single 2048-token sequence costs 128 MiB — the number comprehension question inf-q1 asks for. With 40 GiB set aside for the cache, one card serves 320 such sequences concurrently. The KV cache grows linearly with sequence length; in long-context serving the memory hog is usually not the weights but the cache.

### Throughput, latency, and continuous batching

A single decode stream runs at an arithmetic intensity of about 1, but decoding $B$ sequences in one batch reads the weights once and performs $B$ sets of multiplies, lifting the intensity to about $B$ FLOPs per byte — the per-token matrix-vector products accumulate into a matmul, the bandwidth bill stays flat, and the FLOPs come free. Serving throughput is therefore stacked with batching: the bigger the batch, the more tokens per second, until the compute-bound side is reached.

The trouble is variable length: requests finish and leave at different times, and static batching holds every slot until the whole batch drains, leaving a high vacancy rate. Continuous batching schedules every step: fresh requests drop into vacancies on the spot, finished sequences leave immediately and free their memory, and the batch stays full. The batch ceiling is set not by memory alone but by the latency budget: per-step time creeps up with batch size, and past the latency line the server must throttle — throughput and latency haggle over the same card.

### PagedAttention: paging the KV cache

Reserving contiguous KV space for the maximum sequence length reproduces both fragments of an operating-systems textbook: reservations longer than needed are internal fragmentation, and free blocks too scattered to fit a new sequence are external fragmentation — legacy inference systems wasted more than half their cache this way.

vLLM's PagedAttention manages the KV cache like virtual memory: fixed-size pages, a sequence that is logically contiguous but physically scattered, and a block table for the mapping. A sequence that grows takes one more page; one that finishes returns its pages whole; fragmentation nearly vanishes. Combined with continuous batching, the same card multiplies its concurrent requests — the most operating-systems-flavored move in the vLLM paper.

### Speculative decoding: draft small, verify big

Decode is slow because it is serial: one token per step, the big model reading all its weights to do almost no arithmetic. Speculative decoding takes several steps at once: a small draft model autoregressively proposes $\gamma$ candidate tokens — few parameters, little to read per step — and the large target model then verifies all $\gamma$ positions plus the last confirmed token in one parallel forward pass, a prefill-style matmul that uses compute efficiently. A per-position accept/resample rule is applied in order: the longest acceptable prefix is adopted, and the first position that fails is resampled from the target's own distribution. The rule is exactly what makes the output distribution identical to the target decoding on its own — this is not lossy acceleration, it is free. At an average per-token acceptance rate $\alpha$, each verification round yields on average:

$$
\mathbb{E}[\text{tokens per verification step}] = \frac{1 - \alpha^{\gamma+1}}{1 - \alpha}
$$

```python
# Expected tokens emitted per verification step at acceptance rate alpha
alpha, gamma = 0.8, 4        # draft proposes gamma tokens each round
expected = (1 - alpha ** (gamma + 1)) / (1 - alpha)
print(f"E[tokens per step] = {expected:.2f}")
print(f"~{expected:.2f}x fewer target forward passes per generated token")
```

Running it: at $\alpha=0.8$ with $\gamma=4$, each round emits 3.36 tokens on average — the serial steps of the big model are what get saved. The cost sits with the draft: if drafting is slow or the acceptance rate low, the whole round is wasted — measure the acceptance rate before speculating.

### Common pitfalls

- **Treating greedy and sampling as the same thing**: greedy always takes the argmax; only sampling has temperature and randomness. Evaluation scripts default to greedy while production serves samples — check here first when numbers disagree — and greedy output easily locks into repetition loops.
- **Over-quantized KV cache**: fp8 halves the cache, but quantization error accumulates over long contexts and quality degrades; test at your target length before shipping, not on short sequences.
- **Reading decode's MFU as an efficiency metric**: decode is bandwidth-bound by nature, a low MFU there is physics, not bad engineering; watch bandwidth utilization and tokens per second for decode, and save MFU for prefill and training.
- **Co-locating prefill and decode blindly**: one eats compute, the other bandwidth, and sharing a batch drags both down; production systems schedule them separately.

### Practice and self-check

Finish [Assignment 2, Task 2 "Training memory accounting"](/workspace/cs336/a2-systems) in the workspace: the same "bytes equals shape times bytes per element" accounting craft, which this page moves from training to inference. The comprehension questions on the item page ([Inference: KV cache, sampling, and speculative decoding](/courses/cs336/learn/inference)) check whether you really read this page: how to size the KV cache, what bottlenecks each decode step, and what PagedAttention fixes.
