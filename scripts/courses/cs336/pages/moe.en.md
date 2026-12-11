> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 4 (Attention alternatives and mixture of experts, taught by Tatsunori Hashimoto). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 4: Attention Alternatives and Mixture of Experts

This lecture follows two threads: "attention is expensive" and "the feed-forward layer holds most of the parameters". As sequences grow, both the compute and the memory of standard attention scale with $T^2$, which motivates a family of alternatives (linear attention, sliding windows, and peers — surveyed briefly here). But the centerpiece is the other road: leave attention alone and sparsify the feed-forward layer, which holds about two-thirds of a Transformer's parameters — each token enters only a small subset of "experts". This is the Mixture of Experts (MoE), the main trick modern large models use to grow parameter count without growing compute.

### Alternatives to attention

Standard self-attention walks every query position past all keys and values, costing $O(T^2 d)$ — the first thing to blow up as sequences grow. Three remedies dominate. Linear attention replaces softmax with a feature map $\phi$ and rewrites $(\phi(Q)\phi(K)^{\top})V$ by associativity as $\phi(Q)(\phi(K)^{\top}V)$, dropping the cost from quadratic to linear. Sliding-window attention lets each position attend only to its $w$ neighbors. And hybrid layouts run local windows in most layers with a global layer every few, buying both short- and long-range reach:

$$
\underbrace{O(T^2 d)}_{\text{softmax attention}} \;\longrightarrow\; \underbrace{O(T d^2)}_{\text{linear attention}} \quad \text{or} \quad \underbrace{O(T w d)}_{\text{sliding window}}
$$

The price is expressiveness: linear attention approximates softmax and still trails on long-range tasks that need precise retrieval; sliding windows are structurally forgetful, with long-range dependencies relayed layer by layer. Hence this lecture spends most of its time on the other, more mature compute-saving road — leave the attention module alone, sparsify the feed-forward.

### Mixture of experts: sparsifying the feed-forward layer

The Lecture 3 parameter count showed the feed-forward layer holds roughly two-thirds of a Transformer's parameters. The MoE idea is blunt: replace the feed-forward of each layer (or every few layers) with $E$ identical "experts" plus a small router; for each token, score every expert, take the top $k$ after a softmax, and merge the outputs weighted by the routing scores:

$$
y = \sum_{i \in \mathrm{TopK}(w)} w_i \cdot \mathrm{FFN}_i(x), \qquad w = \mathrm{softmax}(W_r x)
$$

### Load balancing: the auxiliary loss and the capacity factor

Routing is "self-service", and self-service routing has a positive feedback loop: an expert that starts slightly stronger receives more tokens, trains more, and attracts still more — winner-take-all — while the other experts idle, wasting their memory and capacity. Switch Transformers supply the standard fix: an auxiliary load-balancing loss that sums, over experts, the product of "share of tokens received" ($f_i$) and "mean router probability" ($P_i$), penalizing imbalance:

$$
\mathcal{L}_{\mathrm{aux}} = \alpha \cdot n \cdot \sum_{i=1}^{n} f_i \cdot P_i
$$

This term is smallest when balanced and blows up at collapse: with $E=8$ and top-2, uniform routing (per-expert load $f_i=1/4$, probability $P_i=1/8$) gives $\mathcal{L}_{\mathrm{aux}} = 2\alpha$, while all tokens crowding into two experts ($f_i = P_i = 0.5$) drive it to $8\alpha$ — a 4x penalty (the code below reproduces both), so the gradient flattens the token traffic. The coefficient $\alpha$ needs tuning: too large and it hijacks the main objective, too small and it fails to hold the loop down; Mixtral uses $\alpha=0.01$.

Training and inference share one more engineering gate: expert capacity. Each expert accepts at most capacity = tokens × k / E × CF tokens per batch (CF is the capacity factor); the overflow is dropped or passed through the residual only. Too small a CF drops tokens and hurts quality; too large wastes memory — the drop rate is a dashboard metric every MoE training run must watch.

### Sparse activation: a worked accounting example

MoE bookkeeping runs on two ledgers: total parameters decide memory and deployment cost, activated parameters decide per-token compute. The running example: 46B total, 8 equal experts, top-2 routing — each expert is 46/8 = 5.75B, so each token activates two experts, 11.5B (the code below recomputes it). Mixtral 8x7B is the same arithmetic: about 11.75B in experts, plus the always-on attention and embedding parameters, roughly 13B active per token by the paper's accounting. Deployment in one sentence: expert parallelism shards experts across devices, and tokens travel to the cards hosting their chosen experts via all-to-all communication.

```python
# Top-2 MoE routing, load-balancing loss, and sparse-activation accounting.
import math

def softmax(z):
    e = [math.exp(v - max(z)) for v in z]
    return [v / sum(e) for v in e]

def aux_loss(picked_lists, prob_lists, E, alpha=0.01):
    # Switch-style balancing loss: alpha * E * sum_i f_i * P_i
    # f_i = fraction of expert slots taken by expert i, P_i = mean router prob of i
    T = len(picked_lists)
    f = [sum(i in picked for picked in picked_lists) / T for i in range(E)]
    P = [sum(p[i] for p in prob_lists) / T for i in range(E)]
    return alpha * E * sum(fi * pi for fi, pi in zip(f, P))

E, T = 8, 1000
# balanced: round-robin top-2 routing, uniform router probabilities
picked_b = [[t % E, (t + 1) % E] for t in range(T)]
probs_b = [[1 / E] * E for _ in range(T)]
# collapsed: every token routes to the same two experts, router fully confident
picked_s = [[0, 1] for _ in range(T)]
probs_s = [[0.5, 0.5] + [0.0] * (E - 2) for _ in range(T)]
print(f"balanced aux loss  = {aux_loss(picked_b, probs_b, E):.4f}   (alpha = 0.01)")
print(f"collapsed aux loss = {aux_loss(picked_s, probs_s, E):.4f}   -> 4x penalty")

# sparse activation: total 46B, 8 equal experts, top-2 experts per token
total, n_experts, topk = 46e9, 8, 2
per_expert = total / n_experts
print(f"per expert  = {per_expert/1e9:.2f} B, activated = {per_expert*topk/1e9:.2f} B")
print(f"Mixtral:    expert part = {47/8*2:.2f} B, plus always-on attention -> ~13B active")
```

The code first computes the auxiliary loss under balanced versus collapsed routing (0.0200 against 0.0800, the 4x relation), then checks the activation ledger: 46B divided by 8, times 2, is 11.5B. The conclusion in one line: an MoE stores its knowledge in 46B of memory but runs each forward pass at the compute of 11.5B — that is the entire secret of "more parameters at the same training compute".

### Common pitfalls

- **Winner-take-all**: without the auxiliary loss, the routing feedback loop quickly funnels tokens into a few experts while the rest idle; monitoring the per-expert load distribution is a routine check in every MoE training run.
- **Unstable router training**: the discrete top-k choice is non-differentiable, so gradients ride the softmax probabilities; too large an $\alpha$ lets the auxiliary loss hijack the main objective, too small and balancing fails — tune it against the training curves.
- **Slower at small inference batch**: each token activates only 2 of 8 experts, but all 46B of weights must stay resident; at low concurrency each byte of weight read buys almost no math, so the run is purely bandwidth-bound — MoE pays off with large batches, and a small-batch deployment can lose to a dense model of the same activated size.
- **Token dropping is a silent quality hole**: squeeze the capacity factor and overflow tokens vanish quietly — the loss curve looks fine while downstream quality slips; the drop rate must be watched in the training logs.
- **Report total and activated parameters separately**: a 46B MoE computes like an 11.5B dense model, but memory, weight loading, and deployment cost all scale with 46B; capacity planning and public reporting both need the two ledgers.

### Practice and self-check

Finish [Assignment 1, Task 2 "RMSNorm and SwiGLU Forward"](/workspace/cs336/a1-basics) in the workspace: copy the dense feed-forward `FFN(x) = W2(SiLU(W1x) * W3x)` from that task eight times and add a top-2 router — that is the entire skeleton of this page's MoE layer. The comprehension questions on this item check whether you really read this page: the activated parameter count under 46B, 8-expert, top-2 routing, and the motivation of the auxiliary load-balancing loss. When you need a review, return to the [lecture page](/courses/cs336/learn/moe) and read the bilingual editions side by side.
