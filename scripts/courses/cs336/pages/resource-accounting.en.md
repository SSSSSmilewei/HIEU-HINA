> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 2 (PyTorch, resource accounting, taught by Percy Liang). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 2: PyTorch and Resource Accounting

This lecture turns "training a language model" into an exercise in applied arithmetic: before writing the first line of training code, settle two budgets that decide whether the plan can work at all — compute (how many floating-point operations you must perform) and memory (how many bytes must fit on the device). The official lecture validates these estimates by running PyTorch live in executable slides; this page strips the framework details and keeps the three quantities you should compute before every serious run: total training FLOPs, training-state memory, and the arithmetic intensity that tells whether a kernel is compute- or bandwidth-limited.

### Budget before you build: the FLOPs rule of thumb

FLOPs estimates can be crude to a surprising degree of accuracy: in the forward pass each parameter does exactly one multiply and one add per token — about 2 FLOPs per parameter per token — so a forward pass over $D$ tokens with $N$ parameters costs about $2ND$. The backward pass computes two chains — the gradient of the loss with respect to every weight, and the gradient flowing back into the previous layer — so it costs roughly twice the forward ($4ND$). Training end to end:

$$
C_{\mathrm{train}} \approx \underbrace{2ND}_{\text{forward}} + \underbrace{4ND}_{\text{backward}} = 6ND
$$

Plug in the course's running example: $N=10^9$, $D=10^9$ gives about $6\times 10^{18}$ FLOPs. On 8 A100s (bf16 peak 312 TFLOPS) at 50% model FLOPs utilization (MFU), the fleet actually delivers $8\times 312\times 0.5 = 1248$ TFLOPs per second, so the run finishes in about $4808$ seconds — barely over an hour. Scale the problem up (say $N=6.7\times 10^9$, $D=3\times 10^{11}$) and the same formula directly returns an answer of "112 days", as the code example below shows.

MFU (Model FLOPs Utilization) — achieved FLOPs per second divided by peak — is the first-number metric of training efficiency. $312\ \mathrm{TFLOPS}$ is the tensor-core ideal; real large-scale training runs land at 30%–60%, so budget with that range rather than with the peak.

### Memory accounting: weights, gradients, and optimizer states

Memory is accounted per parameter. In mixed-precision training, weights and gradients live in bf16 (2 bytes each), while AdamW's full state lives in fp32: master weights, first-moment momentum $m_t$, and second-moment variance $v_t$, 4 bytes apiece. The three categories total:

$$
\underbrace{2}_{\text{bf16 weights}} + \underbrace{2}_{\text{bf16 grads}} + \underbrace{4+4+4}_{\text{AdamW fp32 states}} = 16\ \text{bytes/param}
$$

A $7\times 10^9$-parameter model therefore needs $7\times 10^9 \times 16\ \mathrm{B} = 112\ \mathrm{GB} \approx 104.3\ \mathrm{GiB}$ for weights + gradients + optimizer states alone; bf16 inference needs only $7\times 10^9\times 2/2^{30} \approx 13.0\ \mathrm{GiB}$ of weights. Rules of thumb: $10^9$ parameters is about 2 GiB of bf16 weights, and the full training state multiplies that by 8.

The fourth category is activation memory: every layer's intermediates must be kept for the backward pass, growing linearly with batch size × sequence length — in long-context experiments this is usually what runs out of memory first. Activation checkpointing recomputes the forward pass during the backward pass, compressing this part to near-logarithmic levels for about one extra third of forward compute.

### Arithmetic intensity and the roofline model

Some kernels are limited by math, others by data movement. The quantity that separates them is arithmetic intensity: the number of FLOPs performed per byte read from or written to memory. The roofline model asserts that a kernel attains the smaller of two ceilings — peak compute, or memory bandwidth times arithmetic intensity:

$$
P_{\mathrm{attainable}} = \min\left(P_{\mathrm{peak}},\ \beta \cdot I\right), \qquad I = \frac{\mathrm{FLOPs}}{\mathrm{bytes}}
$$

For an A100: bf16 peak $312\ \mathrm{TFLOPS}$ and HBM bandwidth of about $1.555\ \mathrm{TB/s}$ put the ridge point at $312\times 10^{12} / 1.555\times 10^{12} \approx 200\ \mathrm{FLOP/byte}$. An elementwise add over $n$ bf16 values performs $n$ additions while moving about $6n$ bytes, $I\approx 0.17$ — far left of the ridge, bandwidth-bound; a $4096^3$ GEMM has $I\approx 2n^3/6n^2 = n/3\approx 1365$ — comfortably compute-bound. The big matmuls of LLM training already live on the right of the roof; every elementwise op lives on the left — which is precisely the problem that kernel fusion attacks in Lecture 6.

### Worked code: a pure-Python "can we afford it?" calculator

```python
# A "can we afford it?" calculator for a GPT-style model -- pure Python, no framework.
def count_params(vocab, d, layers, ffn_hidden):
    emb = 2 * vocab * d                        # input embedding + output head (no tying)
    attn = 4 * d * d                           # Wq, Wk, Wv, Wo
    ffn = 3 * d * ffn_hidden                   # SwiGLU: W1, W2, W3
    return emb + layers * (attn + ffn)

N = count_params(vocab=32000, d=4096, layers=32, ffn_hidden=11008)  # Llama-7B-ish
D = 300_000_000_000                            # 300B training tokens
train_flops = 6 * N * D
print(f"params            = {N/1e9:.2f} B")
print(f"train FLOPs 6ND   = {train_flops:.3e}")

peak, mfu, gpus = 312e12, 0.5, 8               # A100 bf16 peak, assumed MFU, device count
days = train_flops / (gpus * peak * mfu) / 86400
print(f"wall-clock        = {days:.0f} days on {gpus} x A100 @ {mfu:.0%} MFU")

print(f"bf16 weights      = {N * 2 / 2**30:.1f} GiB")
print(f"training states   = {N * 16 / 2**30:.1f} GiB  (weights + grads + AdamW)")

# roofline: big GEMM is compute-bound, elementwise add is bandwidth-bound
beta = 1555e9                                  # A100 40GB HBM bandwidth, bytes/s
ridge = peak / beta
print(f"ridge point       = {ridge:.0f} FLOP/byte")
n = 4096
print(f"GEMM intensity    = {2*n**3 / (3*n*n*2):.0f} FLOP/byte (compute-bound)")
print(f"add  intensity    = {n / (3*n*2):.2f} FLOP/byte (bandwidth-bound)")
```

The calculator counts a Llama-7B-scale configuration (vocabulary 32000, $d=4096$, 32 layers, SwiGLU hidden width 11008) at $6.74\ \mathrm{B}$ parameters, then settles the whole bill in one sweep: training on 300B tokens costs $1.213\times 10^{22}$ FLOPs, and 8 A100s at 50% MFU need about 112 days — which is exactly why real 7B pretraining runs use thousands of GPUs. Training-state memory is about 100.4 GiB, not fitting a single 80 GB card even before activations, so parallelism and sharding (Lectures 7 and 8) are not optional. The three printed values — ridge 201, GEMM 1365, elementwise 0.17 — confirm the roofline analysis above.

### Common pitfalls

- **Forgetting the embedding and output head**: parameters are not just "layers of attention plus FFN"; with vocabulary $V$ and width $d$, the embedding and head add up to $2Vd$ ($Vd$ each when untied). At $V=32000$, $d=4096$ that is about 0.26B parameters, and the share is far larger in small models. Count the whole parameter table before stacking more layers.
- **Confusing GB with GiB**: vendors advertise decimal $10^9$-based GB, while memory math needs $2^{30}$-based GiB: an 80 GB card is really 74.5 GiB, and 7B bf16 weights are 13.0 GiB. That 7% gap is a whole GPU in a large budget.
- **MFU is not peak**: "the card does 312 TFLOPS" does not mean "we really perform 312 trillion operations per second"; measured MFU is typically 30%–60%, and time estimates must use the achieved number.
- **Counting backward once**: writing the training total as $4ND$ (forward 2 plus backward 2) underestimates it by a third — backward is about twice the forward, and the total is $6ND$.
- **Skipping activation memory**: after weights and states say "it fits", a long-sequence run can still die on activation memory; estimate batch size × sequence length × layers first, then decide whether to switch on activation checkpointing.

### Practice and self-check

Finish [Assignment 1, Task 5 "AdamW Optimizer Step-by-Step"](/workspace/cs336/a1-basics) in the workspace: maintaining the fp32 master weights, momentum, and variance by hand shows exactly where those 12 bytes per parameter of training memory go. The comprehension questions on this item check whether you really read this page: the worked $6ND$ number, the GiB conversion for bf16 weights, the backward-to-forward ratio, and the definition of arithmetic intensity. When you need a review, return to the [lecture page](/courses/cs336/learn/resource-accounting) and read the bilingual editions side by side.
