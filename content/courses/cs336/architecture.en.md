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

### Dataflow pseudocode: one pre-norm layer forward

```text
# Conceptual dataflow of one Pre-Norm Transformer block (causal self-attention + SwiGLU)
input: hidden states x[0..T-1] of dimension d

# Sublayer 1: Pre-Norm + RoPE Causal Self-Attention + Residual
x_norm[t]  <-  RMSNorm(x[t])                          # normalize BEFORE attention
q[t]       <-  RoPE(W_Q * x_norm[t], pos = t)
k[t]       <-  RoPE(W_K * x_norm[t], pos = t)
v[t]       <-  W_V * x_norm[t]
for each query position i in 0..T-1:
    scores <-  [ dot(q[i], k[j]) / sqrt(d_head)  for j = 0..i ]   # causal mask + 1/sqrt(d)
    probs  <-  softmax(scores)
    att[i] <-  sum_{j=0..i} probs[j] * v[j]
x[t]       <-  x[t] + W_O * att[t]                    # identity residual trunk

# Sublayer 2: Pre-Norm + SwiGLU FFN + Residual
x_norm[t]  <-  RMSNorm(x[t])                          # normalize BEFORE FFN
ffn[t]     <-  W_2 * ( SiLU(W_1 * x_norm[t]) (*) (W_3 * x_norm[t]) )
x[t]       <-  x[t] + ffn[t]                          # identity residual trunk
```

Connecting each step back to the formulas above: `RMSNorm((3, 4))` divides by $\sqrt{12.5} \approx 3.5355$ to yield `(0.8485, 1.1314)`; for any vectors $q, k$, two rotated inner products sharing the same offset $m - n = 2$, namely $\langle R_3 q, R_1 k\rangle$ and $\langle R_7 q, R_5 k\rangle$, are numerically identical; and attention scores must divide by $\sqrt{d_{\text{head}}}$ to prevent softmax saturation. The two `x = x + f(Norm(x))` updates are the whole of Pre-Norm: normalization moves off the residual trunk, leaving only identity additions on it.

### Common pitfalls

- **Post-Norm instability at depth**: stack the 2017 recipe to a few dozen layers and training becomes hypersensitive to learning rate and prone to divergence; either switch to Pre-Norm or budget for delicate warmup and learning-rate tuning.
- **Naive RoPE extrapolation**: feed a model trained at 4K a 32K context and rotation angles leave the trained range — quality collapses; do position interpolation or NTK-aware base scaling first.
- **Tied weights count once**: when the embedding and output head are tied (weight tying), count the shared matrix once, $Vd$; counting it twice corrupts both accounting and reproduction.
- **Forgetting the SwiGLU width fix**: the three-matrix FFN has one more up-projection than the two-matrix one, so the hidden width must drop to about $\tfrac{8}{3}d$ (11008 is $\tfrac{8}{3}\times 4096$ rounded up to a multiple of 256) or the parameter count quietly balloons.
- **Misreading where GQA's savings matter most**: GQA does reduce the parameter count of the $W_K$ and $W_V$ projections (proportionally to the KV group ratio), yet its primary systems motivation is shrinking KV-cache memory and decoding bandwidth during inference — so models often reallocate the saved parameters back into FFN width.

### Practice and self-check

Finish [Assignment 1, Task 2 "RMSNorm and SwiGLU Forward"](/workspace/cs336/a1-basics) and [Task 3 "RoPE Rotary Position Embedding"](/workspace/cs336/a1-basics) in the workspace: implement the three formulas by hand in the pure-Python sandbox and pass all public and hidden numerical test cases. The comprehension questions on this item check whether you really read this page: the modern normalization combo, the key property of RoPE, the RMSNorm denominator worked example, and the gated structure of SwiGLU. When you need a review, return to the [lecture page](/courses/cs336/learn/architecture) and read the bilingual editions side by side.
