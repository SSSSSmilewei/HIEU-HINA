> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 3 (Architectures and hyperparameters, taught by Tatsunori Hashimoto). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 3: Architectures and Hyperparameters

Lecture 2 asked "can we afford to train it"; this lecture asks "how do we build it so it trains at all". The 2017 Transformer has been heavily reworked since: the position and form of normalization, the position encoding, the feed-forward block, and the organization of attention KV heads have all changed, each for a concrete reason. This page contrasts the original recipe with the modern one (as represented by the Llama family), working through the formulas, worked examples, and motivations of the four core components — Pre-Norm, RMSNorm, RoPE, and SwiGLU — and closes with a hyperparameter inventory at Llama-7B scale.

### From the original Transformer to the modern recipe

The original Transformer (2017) used post-norm LayerNorm, sinusoidal absolute position encodings, and a two-matrix ReLU feed-forward. Today's dominant open models (Llama, Qwen, Mistral, and peers) instead use: Pre-Norm with RMSNorm (normalize before the sublayer, with a cheaper root-mean-square normalizer), RoPE rotary position embeddings (bake position into attention q and k instead of adding it to token embeddings), gated SwiGLU feed-forward (three matrices), and grouped-query attention GQA (a few KV heads shared across groups of query heads). The four changes address, respectively, unstable deep training, relative position and extrapolation, feed-forward expressiveness, and KV-cache memory — none of them is fashion.

### Pre-Norm and RMSNorm

Post-Norm places the normalizer after the residual add ($x \to \mathrm{Norm}(x + f(x))$); once the stack deepens, every layer "rinses" the signal on the trunk once more, gradients no longer reach shallow layers cleanly, and training becomes acutely sensitive to learning rate and prone to divergence. Pre-Norm moves it before the sublayer ($x \to x + f(\mathrm{Norm}(x))$), turning the residual trunk into an identity path: gradients reach every depth untransformed, and dozens of layers train stably — at a mild cost in effective depth, usually repaid by one extra normalization at the output end. The normalizer itself switches from LayerNorm to the cheaper RMSNorm: no mean subtraction, no bias, just scaling by the root mean square:

$$
\mathrm{RMSNorm}(x) = \frac{x}{\sqrt{\mathrm{mean}(x^2) + \epsilon}} \odot g
$$

Worked example: with $x=(3,4)$ and $g=1$, the denominator is $\sqrt{(3^2+4^2)/2} = \sqrt{12.5} \approx 3.5355$, and the output is $(0.8485, 1.1314)$. Compared with LayerNorm this skips the mean-centering step (LayerNorm would first recenter $x$ at the origin), loses almost nothing in practice, and saves one pass plus a whole bias vector — a bill that adds up at large batch sizes.

### RoPE: rotary position embeddings

Sinusoidal absolute encodings are added directly to token embeddings, so attention scores entangle the two absolute positions and the model must work extra hard to learn "only the gap matters". RoPE (Rotary Position Embedding) treats a $d$-dimensional vector as $d/2$ points on 2-D planes and rotates the position-$m$ copies of $q$ and $k$ in each plane by the angle $m\theta_i$, where the frequency depends only on the plane index $i$:

$$
\theta_i = 10000^{-2i/d}, \qquad R_m^{\top} R_n = R_{n-m}
$$

Orthogonality of rotations buys the key property: $\langle R_m q, R_n k\rangle = \langle q, R_{n-m} k\rangle$ — attention scores depend only on the relative offset $n - m$ (the code below verifies it numerically: two pairs with the same gap of 2 give identical inner products). Low-index planes rotate fast ($\theta_0 = 1$, period about $2\pi$) and encode fine local distinctions; high-index planes rotate slowly ($\theta_1 = 0.01$ at $d=4$) and encode long-range structure. Extrapolating past the training length pushes rotation angles outside the seen range and quality collapses, so long-context models interpolate RoPE (position interpolation) or retune the frequency base (NTK-aware scaling) to fold new positions back into trained angles.

### SwiGLU feed-forward and attention variants

The original feed-forward is "up-project, ReLU, down-project" with two matrices; the modern recipe is gated SwiGLU: the up-projection is computed twice — one branch passes through SiLU as the gate, the other stays linear as the content — the two are multiplied elementwise, then down-projected: three matrices in total:

$$
\mathrm{FFN}_{\mathrm{SwiGLU}}(x) = W_2\left(\mathrm{SiLU}(W_1 x) \odot W_3 x\right), \qquad \mathrm{SiLU}(x) = x\,\sigma(x)
$$

The organization of Query, Key, Value heads has evolved in parallel: multi-head attention (MHA) gives every head its own KV; multi-query attention (MQA) shares one KV set across all query heads, shrinking the KV cache by the head count at some quality cost; grouped-query attention (GQA) sits in between, with groups of query heads sharing KV sets (Llama-2-70B shares 8 KV sets across 64 query heads). The more aggressive MLA (Multi-head Latent Attention, in the DeepSeek family) compresses KV into a low-rank latent and reconstructs it on demand. The KV cache dominates inference memory (Lecture 10 computes it in detail), and this whole line of work is motivated by memory and bandwidth.

### Hyperparameter inventory (Llama-7B scale)

- hidden width $d=4096$; 32 attention heads of dimension 128
- $L=32$ layers; depth grows only mildly as models widen
- SwiGLU hidden width $h = 11008 \approx \tfrac{8}{3}d$ (the three-matrix FFN has one extra up-projection, so the width must drop to $\tfrac{8}{3}d$ to match the two-matrix $4d$ parameter count)
- vocabulary $V=32000$; embedding and output head untied, together $2Vd \approx 0.26\ \mathrm{B}$
- Llama-2-7B keeps full multi-head attention (32 KV sets); 70B drops to GQA with 8 KV heads; from Llama-3 the whole family uses GQA
- counting the table above item by item yields about $6.7\ \mathrm{B}$ parameters — exactly what the Lecture 2 calculator counts

### Worked code: one pre-norm layer in pure Python

```python
# One pre-norm Transformer layer in pure Python: RMSNorm + RoPE attention + SwiGLU.
import math

seed = 42
def rnd():                       # deterministic pseudo-random weights -> reproducible demo
    global seed
    seed = (1103515245 * seed + 12345) % (2 ** 31)
    return seed / 2 ** 30 - 1.0

def mat(r, c):
    return [[rnd() for _ in range(c)] for _ in range(r)]

def lin(W, x):
    return [sum(w * v for w, v in zip(row, x)) for row in W]

def rmsnorm(x, eps=1e-6):        # x / sqrt(mean(x^2) + eps), elementwise gain omitted
    rms = math.sqrt(sum(v * v for v in x) / len(x) + eps)
    return [v / rms for v in x]

def rope(x, pos):                # rotate each (even, odd) pair by pos * theta_i
    out = list(x)
    for i in range(len(x) // 2):
        ang = pos * 10000 ** (-2 * i / len(x))
        c, s = math.cos(ang), math.sin(ang)
        out[2 * i] = c * x[2 * i] - s * x[2 * i + 1]
        out[2 * i + 1] = s * x[2 * i] + c * x[2 * i + 1]
    return out

def softmax(z):
    e = [math.exp(v - max(z)) for v in z]
    return [v / sum(e) for v in e]

def silu(v):
    return v / (1 + math.exp(-v))

def swiglu(x, W1, W2, W3):       # W2(silu(W1 x) * W3 x): gate branch times up branch
    hidden = [a * b for a, b in zip(map(silu, lin(W1, x)), lin(W3, x))]
    return lin(W2, hidden)

dot = lambda a, b: sum(u * v for u, v in zip(a, b))

# --- check 1: RMSNorm of (3, 4) divides by sqrt(mean(x^2)) = sqrt(12.5) ---
print("rmsnorm((3, 4))   =", [round(v, 4) for v in rmsnorm([3.0, 4.0])])

# --- check 2: <R_m q, R_n k> depends only on the gap m - n ---
q, k = [1.0, 2.0, 3.0, 4.0], [0.5, -1.0, 2.0, 0.3]
print("dot(R_3 q, R_1 k) =", round(dot(rope(q, 3), rope(k, 1)), 6))
print("dot(R_7 q, R_5 k) =", round(dot(rope(q, 7), rope(k, 5)), 6))

# --- one pre-norm layer forward over T tokens (single head, causal) ---
d, T, nff = 8, 4, 16
Wq, Wk, Wv, Wo = mat(d, d), mat(d, d), mat(d, d), mat(d, d)
W1, W2, W3 = mat(nff, d), mat(d, nff), mat(nff, d)
tokens = [lin(mat(d, d), [rnd() for _ in range(d)]) for _ in range(T)]

x = list(tokens)
xn = [rmsnorm(t) for t in x]                    # normalize BEFORE the block: pre-norm
qs = [rope(lin(Wq, t), i) for i, t in enumerate(xn)]
ks = [rope(lin(Wk, t), i) for i, t in enumerate(xn)]
vs = [lin(Wv, t) for t in xn]
att = []
for i in range(T):                              # causal: attend to positions 0..i only
    w = softmax([dot(qs[i], ks[j]) for j in range(i + 1)])
    att.append([sum(wj * vs[j][c] for j, wj in enumerate(w)) for c in range(d)])
x = [[a + o for a, o in zip(t, lin(Wo, att[i]))] for i, t in enumerate(x)]   # residual 1
xn = [rmsnorm(t) for t in x]
x = [[a + f for a, f in zip(t, swiglu(n, W1, W2, W3))] for t, n in zip(x, xn)]
print("layer out [0]     =", [round(v, 4) for v in x[0]])
print("layer out [T-1]   =", [round(v, 4) for v in x[-1]])
```

Running it prints `rmsnorm((3, 4)) = [0.8485, 1.1314]` — the hand computation above — and two rotated inner products with the same gap of 2, both `5.862195`, verifying RoPE's relative-position invariance; the layer forward (normalize, attend, add; then normalize, SwiGLU, add) then runs over 4 tokens. The two `x = x + f(Norm(x))` updates are the whole of Pre-Norm: the normalizer moves off the residual trunk, leaving only additions on it.

### Common pitfalls

- **Post-Norm instability at depth**: stack the 2017 recipe to a few dozen layers and training becomes hypersensitive to learning rate and prone to divergence; either switch to Pre-Norm or budget for delicate warmup and learning-rate tuning.
- **Naive RoPE extrapolation**: feed a model trained at 4K a 32K context and rotation angles leave the trained range — quality collapses; do position interpolation or NTK-aware base scaling first.
- **Tied weights count once**: when the embedding and output head are tied (weight tying), count the shared matrix once, $Vd$; counting it twice corrupts both accounting and reproduction.
- **Forgetting the SwiGLU width fix**: the three-matrix FFN has one more up-projection than the two-matrix one, so the hidden width must drop to about $\tfrac{8}{3}d$ (11008 is $\tfrac{8}{3}\times 4096$ rounded up to a multiple of 256) or the parameter count quietly balloons.
- **GQA does not save weights**: MQA/GQA shrink the KV cache and bandwidth (inference-side memory), not the attention projection parameters; expecting parameter savings from them misses the category.

### Practice and self-check

Finish [Assignment 1, Task 2 "RMSNorm and SwiGLU Forward"](/workspace/cs336/a1-basics) and [Task 3 "RoPE Rotary Position Embedding"](/workspace/cs336/a1-basics) in the workspace: turn the three formulas on this page into vectorized implementations and match the PyTorch reference on every case. The comprehension questions on this item check whether you really read this page: the modern normalization combo, the key property of RoPE, the RMSNorm denominator worked example, and the gated structure of SwiGLU. When you need a review, return to the [lecture page](/courses/cs336/learn/architecture) and read the bilingual editions side by side.
