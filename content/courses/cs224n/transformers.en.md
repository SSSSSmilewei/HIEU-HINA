# Self-Attention and Transformers

> This page follows the official Stanford CS224n course notes (the Winter 2023 draft Note 10, Self-Attention & Transformers, and the Lecture 8 slides, Self-Attention and Transformers, © the Stanford CS224n course staff). The Chinese translation was machine-assisted and human-revised; formulas and code correspond paragraph by paragraph. The English original is authoritative. This unofficial translation is for internal, non-commercial study only.

## Why move away from recurrence: parallelism and interaction distance

By around 2016, the default recipe in NLP was: encode sentences with a bidirectional LSTM (say, the source sentence of a translation), define your output as a sequence, generate it with another LSTM, and add attention for flexible access to memory. The 2017 rethink targeted two flaws of the recurrent form — both rooted in the dependence on the sequence index, often called "time." First, **seriality**: in $h_t = \sigma(W h_{t-1} + U x_t)$, $h_2$ cannot be computed until $h_1$ is known, and $h_3$ waits for $h_2$ — every additional timestep adds one more computation that must queue. GPUs excel at executing huge numbers of independent multiply-adds at once (an ordinary matrix product $AB$, for instance), and the step-by-step dependency of recurrence starves them: the longer the sequence, the smaller the parallelizable fraction, which inhibits training on very large datasets. Second, **linear interaction distance**: when distant tokens need to interact (one token gainfully affecting the processing of another), the number of intervening computations scales with the words between them. In "The chef who ran out of blackberries and went to the stores **is**," the information of *chef* must pass through $O(\text{sequence length})$ operations to reach *is*; long gradient chains attenuate, so learning how far-away words should shape a current representation is hard. And linear order is a heuristic that sentences themselves refute — semantic connections routinely span long distances.

Attention fixes both at once: treat each word's representation as a query and softly retrieve information from the whole sequence. Every pair of words interacts directly across layers — **maximum interaction distance $O(1)$** — and the per-position computations are independent — **the number of serial operations does not grow with sequence length**. Last lecture's attention ran from decoder to encoder; this lecture runs it *inside a single sentence* and replaces recurrence with a stack of attention altogether. The route of this page: first assemble a minimal self-attention architecture (self-attention, position representations, elementwise nonlinearities, future masking), then add the remaining Transformer components (multiple heads, scaling, layer norm, residuals), and finally assemble encoder blocks, decoder blocks, and cross-attention into the full architecture.

### Notation and goal: contextual representations

Let $w_{1:n}$ be a sequence with each $w_i \in V$ (a finite vocabulary) and $E \in \mathbb{R}^{d \times |V|}$ an embedding matrix; the word embedding $x_i = E w_i$ is a **non-contextual representation** — identical no matter which sentence the word appears in. The goal of every method in this note is a **contextual representation** $h_i$: one that represents word $i$ while being a function of the **entire sequence** $x_{1:n}$ (or of the prefix $x_{1:i}$, as in language modeling). In matrix notation, treat $X = x_{1:n} \in \mathbb{R}^{n \times d}$ as the whole input and process the full sequence with one matrix operation at a time.

## Self-attention: queries, keys, values

Broadly construed, **attention** is a method for taking a **query** and softly looking up information in a key-value store: the query is compared with every key, the similarities are normalized into weights, and all the values are averaged under those weights. An ordinary lookup matches exactly one key and returns one value; attention is soft — every key contributes proportionally to its similarity. **Self-attention** means the queries, keys, and values all come from **one and the same sequence**.

### Definition and formulas

For each $x_i$ in the sequence define a query $q_i = Q x_i$; likewise, for each $x_j$ define a key $k_j = K x_j$ and a value $v_j = V x_j$:

$$q_i = Q x_i, \qquad k_j = K x_j, \qquad v_j = V x_j, \qquad Q, K, V \in \mathbb{R}^{d \times d}$$

The contextual representation $h_i$ is a weighted average of the values, with weights obtained by softmaxing the query-key affinities:

$$\alpha_{ij} = \frac{\exp(q_i^{\top} k_j)}{\sum_{j'=1}^{n} \exp(q_i^{\top} k_{j'})}, \qquad h_i = \sum_{j=1}^{n} \alpha_{ij} v_j$$

The intuition for the three projections $Q$, $K$, $V$: the same word gets different representations for its three roles — asking (query), being matched (key), and being handed over (value) — so a word can separate "what I look for" from "how others find me" and "what I give up once found." Running this for every $i \in \{1, \ldots, n\}$ yields contextual representations for the whole sequence — with no recurrence and no serial dependence.

### Matrix form

Compressing the per-word formulas into matrix operations: the query matrix $XQ$, key matrix $XK$, and value matrix $XV$ are each in $\mathbb{R}^{n \times d}$; one product $(XQ)(XK)^{\top}$ yields all $n^2$ query-key scores, a row-wise softmax normalizes them into an $n \times n$ attention matrix, and one more product with $XV$ produces every output at once:

$$h_{1:n} = \mathrm{softmax}\!\left(\frac{(XQ)(XK)^{\top}}{\sqrt{d}}\right) XV \in \mathbb{R}^{n \times d}$$

Three matrix products and one row-wise softmax compute the entire sequence at once — exactly the shape GPUs like, in contrast with the recurrent queue. The factor $\sqrt{d}$ is the subject of the next subsection.

### The scaling factor $\sqrt{d}$: a variance argument

Vaswani et al. call this operation **scaled dot-product attention**. Why divide the dot products by $\sqrt{d}$? The key fact: **when dimensionality is large, even random dot products grow large**. Suppose at initialization the entries of $q$ and $k$ are independent with mean 0 and variance 1; then the dot product $q^{\top} k = \sum_{a=1}^{d} q_a k_a$ is a sum of $d$ independent zero-mean terms:

$$\mathbb{E}[q^{\top} k] = 0, \qquad \mathrm{Var}(q^{\top} k) = \sum_{a=1}^{d} \mathrm{Var}(q_a)\,\mathrm{Var}(k_a) = d \quad \Rightarrow \quad \mathrm{std}(q^{\top} k) = \sqrt{d}$$

With $d = 512$, the standard deviation of a dot product is about $\sqrt{512} \approx 22.6$ — the softmax inputs routinely swing over tens. Large inputs saturate the softmax into a near one-hot: one key takes almost all the mass, the rest go to zero, and the gradient in the saturated region dies with them, strangling the training signal. Dividing by $\sqrt{d}$ pulls the variance back to 1 and returns the softmax to a temperate working range. Measured with random numbers ($d = 512$, 10 keys, averaged over 2000 draws): unscaled, the dot products have std $\approx 22.7$ and the top softmax probability averages $\approx 0.96$; scaled, the std is $\approx 1$ and the top probability drops to $\approx 0.32$ — from "one-hot" back to "a genuine weighted average." In the multi-head setting, each head scores in its own $d/k$-dimensional space, so it divides by $\sqrt{d/k}$.

$$\alpha_{ij} = \frac{\exp\!\left(q_i^{\top} k_j / \sqrt{d}\right)}{\sum_{j'=1}^{n} \exp\!\left(q_i^{\top} k_{j'} / \sqrt{d}\right)}$$

## Multi-head attention

A single call of self-attention has a weakness: it is best at softly picking out roughly **one value** — a weighted average over all positions — and attending to two or more things at once requires a careful balancing act in the key-query dot products. **Multi-head attention** runs self-attention $k$ times on the same input, each with its own key, query, and value transformations, then combines the outputs. For each head $\ell \in \{1, \ldots, k\}$ there is a separate set of projections:

$$K^{(\ell)}, Q^{(\ell)}, V^{(\ell)} \in \mathbb{R}^{d \times d/k}, \qquad k_j^{(\ell)} = K^{(\ell)} x_j, \quad q_i^{(\ell)} = Q^{(\ell)} x_i, \quad v_j^{(\ell)} = V^{(\ell)} x_j$$

Each head performs (scaled dot-product) attention independently, and each output $h_i^{(\ell)}$ lives in the reduced dimensionality $d/k$:

$$h_i^{(\ell)} = \sum_{j=1}^{n} \alpha_{ij}^{(\ell)} v_j^{(\ell)}$$

Finally, concatenate the $k$ head outputs along the feature axis ($k$ chunks of $d/k$ reassembled into $d$) and pass through an output projection $O$:

$$h_i = O\,\big[v_i^{(1)}; \ldots; v_i^{(k)}\big], \qquad O \in \mathbb{R}^{d \times d}$$

Why reduce each head to $d/k$? The implementation makes it obvious: reshape $XQ \in \mathbb{R}^{n \times d}$ directly into $\mathbb{R}^{n \times k \times d/k}$ (likewise for $XK$ and $XV$), then transpose to $\mathbb{R}^{k \times n \times d/k}$ — the **head axis behaves like a batch axis**, $k$ heads run their own low-dimensional attention in parallel, and apart from the final concatenation and projection the total matrix sizes match single-head attention in $d$ dimensions. So multi-head costs almost nothing extra: the total computation is unchanged, merely distributed across $k$ lower-rank heads. Each head thereby gains freedom — attending to different patterns in different subspaces and constructing values differently. Post-training, one routinely observes heads specializing, say, in adjacent syntax versus long-distance agreement.

## Position representations

Self-attention has an inborn defect: **it has no built-in notion of order**. Take "the oven cooked the bread so": the oven baked the bread. Permute it into "the bread cooked the oven so," and now the bread somehow baked the oven. A recurrent network unrolls in order, so the two sequences get different representations by construction; but nothing in the self-attention operation knows order — the embedding $x_i = E w_i$ depends only on the word's identity, not its position, and the attention weights $\alpha$ are a softmax over query-key dot products: permuting the sequence merely rearranges the terms in the numerator and denominator sums, leaving every weight unchanged. The two sentences produce identical self-attention outputs.

There are two remedies: feed the network inputs that already carry positional information, or modify the attention formula itself. First, the most common route.

### Learned absolute position embeddings

Give every position a learnable vector: introduce a parameter matrix $P \in \mathbb{R}^{N \times d}$ ($N$ being the maximum sequence length the model can process), and simply add the position embedding to the word embedding:

$$\tilde{x}_i = P_i + x_i$$

Self-attention then proceeds as usual, but it can treat "the word at position $i$" differently from "the same word at position $j$" via $P_i$. **Pros**: flexibility — each position is learned to fit the data (BERT does exactly this). **Cons**: indices outside $1, \ldots, N$ **cannot be extrapolated at all** — positions unseen in training have no embedding. Most systems use this approach. In deep self-attention networks, position information is added once at the first layer (one could also concatenate it with the word embedding, but people mostly just add).

### Sinusoidal position encodings

The other route is the **sinusoidal** representation: concatenate sine and cosine functions of varying periods — spanning wavelengths from $2\pi$ to $10000 \cdot 2\pi$ — matching dimensions to indices:

$$p_i^{(2j)} = \sin\!\left(\frac{i}{10000^{2j/d}}\right), \qquad p_i^{(2j+1)} = \cos\!\left(\frac{i}{10000^{2j/d}}\right), \qquad j = 0, 1, \ldots, \tfrac{d}{2} - 1$$

Low dimensions oscillate fast, high dimensions slowly; for a feel, take $d = 4$, position $i = 1$: $(\sin 1, \cos 1, \sin 0.01, \cos 0.01) \approx (0.841,\ 0.540,\ 0.010,\ 1.000)$. **Pros**: the periodicity hints that "absolute position" may not matter much, and it might extrapolate to longer sequences as the periods restart. **Cons**: it is not learnable, and the extrapolation does not really work. The learned and sinusoidal camps each keep their trade-offs, and both survive to this day.

More flexible variants of position exist: relative linear position attention (Shaw et al., 2018 — writing word distance directly into attention) and dependency-syntax-based position (Wang et al., 2019 — replacing linear distance with tree distance). As an example of modifying attention itself, the notes present **Attention with Linear Biases (ALiBi, Press et al., 2022)**: add to the raw scores a negative bias that grows with distance, so attention prefers nearby words by default:

$$\alpha_i = \mathrm{softmax}\left(k_{1:n}^{\top} q_i + [-i, \ldots, -1, 0, -1, \ldots, -(n-i)]\right)$$

Odd as the bias looks, it lets models "train short, test long" — partially solving the extrapolation problem the absolute schemes cannot.

## Elementwise nonlinearity: the feed-forward layer

Is a stack of self-attention layers already a deep network? No — it lacks the **elementwise nonlinearity** deep learning runs on. Compute the collapse directly: stacking two self-attention layers yields

$$o_i = \sum_{j=1}^{n} \alpha_{ij}^{(2)} V^{(2)} \sum_{k=1}^{n} \alpha_{jk}^{(1)} x_k = \sum_{k=1}^{n} \alpha^{*}_{ik} V^{*} x_k$$

where $\alpha^{*}_{ik} = \alpha_{jk} \sum_{j=1}^{n} \alpha_{ij}$ and $V^{*} = V^{(2)} V^{(1)}$ — **two layers collapse into one**: a linear combination of a linear transformation of the input, no richer than a single layer. The fix: after each self-attention layer, apply a small feed-forward network **independently to each word's representation**,

$$h_i^{\mathrm{FF}} = W_2\, \mathrm{ReLU}(W_1 h_i + b_1) + b_2, \qquad W_1 \in \mathbb{R}^{5d \times d}, \quad W_2 \in \mathbb{R}^{d \times 5d}$$

Note that the feed-forward hidden dimension is typically **much larger** than $d$ ($5d$ in the official notes): this matrix multiply is fully parallelizable (the $n$ positions are independent), making it the most cost-effective place to put parameters and computation — in fact most of each layer's capacity lives here.

## Future masking

The language-modeling (autoregressive) constraint is $w_t \sim \mathrm{softmax}(f(w_{1:t-1}))$: when predicting word $t$, the model **must not look at the future**, or the task collapses into copying. Recurrence is compliant by construction — the hidden state after step $t-1$ has only seen $w_1, \ldots, w_{t-1}$, and multiplying it by the embedding matrix gives the distribution. Self-attention has no such built-in restraint: the weights $\alpha$ treat the future like any other position. The fix is direct — push the scores for every $j > i$ to minus infinity, equivalently zeroing those attention weights:

$$e_{ij} = \begin{cases} q_i^{\top} k_j / \sqrt{d} & j \le i \\ -\infty & j > i \end{cases}$$

An implementation detail: one does not literally use $-\infty$ but a large negative constant (like $-10^5$). Infinity invites NaNs in floating point, and libraries disagree on how to treat infinite inputs; under finite precision, a sufficiently large negative constant already drives the softmax output to exactly zero. The mask buys **massive training parallelism**: the whole sequence goes through in one forward pass (all positions computed simultaneously, the future masked out), instead of unrolling word by word as recurrence must — the engineering precondition for Transformer-scale pretraining.

## Layer normalization and residual connections

**Residual connections** (He et al., 2016) add a layer's input directly to its output:

$$f_{\mathrm{residual}}(h_{1:n}) = f(h_{1:n}) + h_{1:n}$$

Two intuitions: the identity path carries gradient 1 everywhere, letting it reach shallow layers directly so that depth becomes trainable; and learning a *delta from the identity* is easier than learning the target function from scratch. Residuals are massively useful across deep learning, not just in Transformers.

**Layer normalization** (Ba et al., 2016) cuts down uninformative variation in a layer's activations, handing the next layer a steadier input; follow-up work suggests its real benefit is normalizing gradients in the backward pass. The key question is "statistics over what?": in Transformers the answer is always **a single index into the sequence** — the statistics for position $i$ never touch position $j \ne i$, and they are shared across that position's $d$ hidden dimensions:

$$\hat{\mu}_i = \frac{1}{d} \sum_{j=1}^{d} h_{ij}, \qquad \hat{\sigma}_i = \sqrt{\frac{1}{d} \sum_{j=1}^{d} (h_{ij} - \hat{\mu}_i)^2}, \qquad \mathrm{LN}(h_i) = \frac{h_i - \hat{\mu}_i}{\hat{\sigma}_i}$$

(The mean and standard deviation are scalars, broadcast across the $d$ dimensions.) The original recipe also learns an elementwise gain and bias to "de-normalize" in a controlled way; that third part seems not to be crucial and may even be harmful, so this page follows the notes' simplified form.

Transformer diagrams usually fold both into a single "Add & Norm" box, with two possible placements: **pre-normalization**, $f(\mathrm{LN}(h)) + h$, and **post-normalization**, $\mathrm{LN}(f(h) + h)$, with $f$ the self-attention or the feed-forward operation. The gradients of pre-normalization are much better at initialization, leading to much faster training (Xiong et al., 2020); modern implementations mostly pre-normalize.

$$h_{\mathrm{pre}} = f(\mathrm{LN}(h)) + h, \qquad h_{\mathrm{post}} = \mathrm{LN}(f(h) + h)$$

## Transformer encoder blocks, decoder blocks, and cross-attention

The parts are ready; assemble the machine. A **Transformer encoder** takes a single sequence $w_{1:n}$ with **no future masking**: embed, add the position representation, and pass through a stack of independently parameterized **encoder blocks**, each doing two things — (1) multi-head attention plus Add & Norm, and (2) feed-forward plus Add & Norm — with one block's output feeding the next. With no mask, every position (the first token included) sees the whole sequence, so the representations are **bidirectional**; to emit probabilities (as in masked language modeling, BERT-style), cap the stack with a linear transformation and a softmax. When is an encoder right? Tasks that do not generate autoregressively but need strong whole-sequence representations: encoding, extraction, understanding.

A **Transformer decoder** differs from the encoder in exactly one respect: every self-attention applies **future masking**, so it can generate text autoregressively — GPT-2, GPT-3, and BLOOM are famous decoders (again capped by a linear layer and a softmax over the vocabulary). Block by block: a decoder block is masked multi-head attention plus Add & Norm, then feed-forward plus Add & Norm. That is all there is.

**Cross-attention** connects two sequences and looks exactly like last lecture's decoder-to-encoder attention: keys and values come from one sequence (the encoder output, serving as memory), queries from the other. If the encoder maps $w_{1:n}$ to $h_{1:n}^{(x)}$ and the decoder holds intermediate representations $h_{1:m}^{(y)}$, then

$$q_i = Q h_i^{(y)}, \qquad k_j = K h_j^{(x)}, \qquad v_j = V h_j^{(x)}$$

Scoring, normalization, and averaging are identical to self-attention. The **Transformer encoder-decoder** assembles exactly this: the source sequence goes through a full encoder (bidirectional), and the target sequence goes through a modified decoder whose every block adds, besides masked self-attention and the feed-forward, a sublayer of **cross-attention into the last encoder block's output** — the shape for machine translation and summarization, tasks that read the whole input bidirectionally and then generate autoregressively. Empirically the encoder-decoder beats decoder-only models at modest scale (Raffel et al., 2020), but it splits parameters across two stacks, and the largest language models are almost all decoder-only.

## Complexity: $O(T^2 d)$ versus recurrence and convolution

The cost structure of self-attention is transparent: $(XQ)(XK)^{\top}$ is an $n \times n$ matrix of **all pairs** — every two words must meet once, each meeting a $d$-dimensional dot product, so each layer costs $O(n^2 d)$ in total. The bought benefit is parallelism: these operations complete at once with no serial chain, and the maximum path length between any two positions is $O(1)$. Put the three layer types side by side ($n$ sequence length, $d$ representation dimension, $k$ convolution kernel width, $r$ the restricted neighborhood size; the convolution row's path length follows dilated convolutions):

| Layer type | Complexity per layer | Sequential operations | Maximum path length |
| --- | --- | --- | --- |
| Self-attention | $O(n^2 \cdot d)$ | $O(1)$ | $O(1)$ |
| Recurrent | $O(n \cdot d^2)$ | $O(n)$ | $O(n)$ |
| Convolutional | $O(k \cdot n \cdot d^2)$ | $O(1)$ | $O(\log_k n)$ |
| Restricted self-attention | $O(r \cdot n \cdot d)$ | $O(1)$ | $O(n/r)$ |

Feel the numbers with $d$ around 1,000. A short sentence with $n \le 30$ has $n^2 \le 900$: self-attention costs about $9 \times 10^5$ multiply-adds per layer against the recurrent layer's $3 \times 10^7$ — 30x cheaper per layer; in practice $n$ is usually capped at 512 (self-attention $2.62 \times 10^8$, recurrent $5.12 \times 10^8$). **Whenever $n < d$, self-attention is the cheaper per-layer choice** — exactly the typical short-sentence regime. But the length bill is quadratic: document-scale tasks want $n \ge 50{,}000$, where self-attention costs $2.5 \times 10^{12}$ per layer against the recurrent $5 \times 10^{10}$ — a 50-fold reversal, and the quadratic bill wins outright.

A whole research line asks whether the quadratic bill can be avoided (Linformer projects the sequence dimension to a lower space; sparse and linear attentions abound). Two facts keep the textbook version dominant in practice: as models grow, a larger and larger share of compute sits outside attention (feed-forward layers, projections); and at scale the cheaper methods tend to underperform. The slide's citation is blunter still: "Surprisingly, we find that most modifications do not meaningfully improve performance." The open question flips around: stop modifying altogether, or get it right and unlock models with hundred-thousand-token contexts?

## Mapping to the on-site assignment

This page maps onto **the on-site Assignment 4, "Transformer: multi-head self-attention and causal masking"** (the official Assignment 5). The assignment's core is Sections 2–3 of this page turned into code: implement scaled dot-product attention from scratch — the $Q$, $K$, $V$ projections, the $(XQ)(XK)^{\top}$ scores, the division by $\sqrt{d}$, the row-wise softmax, the final product with $XV$; implement the causal mask (push the $j > i$ scores to a large negative constant before the softmax, and watch how it blocks information leaks); then grow one head into many (reshape the projections so the head axis acts like a batch axis, attend in parallel, concatenate, output-project). The three classic failure points all have anchors on this page: the mask constant should be a large negative like $-10^5$, not a true infinity; multi-head dimensions are $d/k$ with scaling by $\sqrt{d/k}$; and the order of residual versus layer normalization (pre-norm) decides whether your network trains at all. The fine-tuning experiments in the assignment's second half run exactly the standard encoder blocks of Section 6.

## Summary

The takeaways of this lecture:

- Recurrence has two flaws: the dependence on the sequence index leaves $O(n)$ serial operations that starve GPUs, and linear interaction distance separates distant word pairs by $O(n)$ steps with gradients that barely survive.
- Self-attention = three projections for query/key/value + softmaxed scoring + a weighted average of values; in matrix form, three matrix products finish the whole sequence; attention is a soft key-value lookup, and self-attention draws q, k, v from one source.
- The $\sqrt{d}$ scaling by variance: a dot product of $d$-dimensional random vectors has variance $d$, and an unscaled softmax saturates (measured top probability drops from $0.96$ to $0.32$ when scaled), killing gradients.
- Multi-head: each head runs low-rank $d/k$-dimensional attention, the head axis doubles as a batch axis, total cost matches single-head; heads can attend to different patterns in different subspaces.
- Self-attention is order-blind, so positions must be represented: learned (flexible, no extrapolation) versus sinusoidal (periodic, not learnable) trade off; ALiBi adds a distance bias straight into the scores.
- Stacked pure self-attention collapses back to one layer, so per-position feed-forward layers are essential (hidden width often $5d$ — where most layer capacity lives); generation uses future masking (a large negative constant, not $-\infty$).
- Residuals open gradient shortcuts; layer norm computes statistics per position, and pre-norm trains faster; encoder blocks (unmasked, bidirectional) and decoder blocks (masked, autoregressive) are joined by cross-attention into the encoder-decoder.
- Per layer $O(n^2 d)$, sequential $O(1)$, path $O(1)$: cheaper than recurrence when $n < d$; the quadratic bill over length is the main cost, and cheaper alternatives have not yet won at scale.

## Further reading

- Vaswani et al.: [Attention Is All You Need](https://arxiv.org/pdf/1706.03762.pdf) (the original Transformer paper; the source of the complexity table).
- Jay Alammar: [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/) (a part-by-part visual walkthrough).
- Ba et al.: [Layer Normalization](https://arxiv.org/pdf/1607.06450.pdf).
- He et al.: [Deep Residual Learning for Image Recognition](https://arxiv.org/pdf/1512.03385.pdf) (the origin of residual connections).
- Xiong et al.: [On Layer Normalization in the Transformer Architecture](https://arxiv.org/pdf/2002.04745.pdf) (why pre-norm trains faster).
- Press et al.: [Train Short, Test Long](https://arxiv.org/pdf/2108.12409.pdf) (ALiBi: attention with linear biases).