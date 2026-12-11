> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

Lectures 18–19 use recurrent neural networks (Recurrent Neural Network, RNN) to process variable-length sequences: unroll the network over time and use the same set of weights to process each word step by step. This design has two inherent system flaws. The first is seriality: step $t$ depends on the hidden state at step $t-1$; the previous step cannot finish, and the next step cannot begin. There is no parallelism at all along the sequence dimension, and the massive threads of the GPU can only do minor work within each time step. The second is that the path is too long: information from the 1st word to the $T$th word must pass through $T$ recurrent weight applications, and the gradient backpropagated along the same path must also be multiplied $T$ times; if the spectral radius is even slightly off, it explodes or vanishes—the gating structures discussed on the previous page (official Lectures 18–19) can cure vanishing but cannot cure seriality.

Lectures 20–21 (this page merges the two lectures) give a crisp answer: throw away the recurrent structure entirely. Transformer is completely non-recurrent; it turns “how a word collects information from other words” itself into a differentiable operator, namely attention (Attention). The entire model is stacked from attention, position-wise feed-forward networks, residual connections, and layer normalization; the sequence dimension is parallel everywhere, and any two words are separated by only one attention.

Route of this lecture: first establish the mathematical definition of attention from the perspective of “soft addressing,” derive the scaled dot-product attention (Scaled Dot-Product Attention) formula, and use a variance argument to explain clearly where the $\sqrt{d_k}$ in the denominator comes from; then use a worked example with only 2 tokens and $d_k = 2$ to hand-calculate the entire forward pass all the way through. Next, discuss the complexity bill of self-attention (Self-Attention), an item-by-item comparison with RNNs, multi-head attention (Multi-Head Attention), and positional encoding (Positional Encoding). Then assemble the arrangement of residual connections and layer normalization (Layer Normalization, LayerNorm) together with the causal mask into a complete Transformer block. Finally, return to Needle/HW4: the full shape table, the Python forward implementation of single-head attention, and the structure of building a complete Transformer in Needle from the official Lecture 21 notebook.

## Attention Mechanism: Turning “Dictionary Lookup” into a Differentiable Operator

### Query, Key, Value: One Soft Addressing

Retrieval in an ordinary dictionary is hard: a query either exactly hits a key and retrieves the corresponding value, or gets nothing. “Whether it hits” is a non-differentiable switch and cannot be put into a neural network. What attention does is relax this retrieval into a differentiable weighted average: the query does not need to exactly match any key; instead, it computes a similarity score with each key; the scores are normalized by softmax into a set of weights that sum to 1; finally, all values are weighted-summed according to the weights. There is no branching and no non-differentiable operation throughout, so it can directly participate in backpropagation (Backpropagation)—this is the fundamental reason attention can be trained end-to-end. Historically, the earliest approach that used it in neural machine translation was exactly to have the decoder perform such a soft retrieval over the source sentence at each generation step, replacing the RNN’s “hard compression” of the entire sentence into a single vector.

Let there be a query vector $q \in \mathbb{R}^{d_k}$; the sequence has $T$ keys $k_1, \ldots, k_T \in \mathbb{R}^{d_k}$ and corresponding values $v_1, \ldots, v_T \in \mathbb{R}^{d_v}$ ($d_v$ may not equal $d_k$). Three steps: first score each key, then normalize into weights, and finally perform weighted summation.

$$e_j = q \cdot k_j$$

$$\alpha_j = \frac{\exp(e_j)}{\sum_{j'=1}^{T} \exp(e_{j'})}$$

$$\mathrm{Attn}(q, K, V) = \sum_{j=1}^{T} \alpha_j v_j$$

The scoring function is not unique; the literature has seen additive attention (Additive Attention) that scores with a small network, bilinear forms $q^\top W k$, etc., but the dot product has an overwhelming engineering advantage: after arranging $T$ queries into a matrix $Q \in \mathbb{R}^{T \times d_k}$ and $T$ keys into a matrix $K \in \mathbb{R}^{T \times d_k}$, all $T \times T$ scores are computed at once by a single matrix multiplication $QK^\top$, and the shapes fall exactly on the general matrix multiply (GEMM) that hardware is best at; the pairwise-network approach of additive attention cannot be batched this way. Therefore modern implementations almost uniformly use the dot product, with a scaling factor added:

$$\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right)V$$

This is scaled dot-product attention (Scaled Dot-Product Attention), and it is the only form of attention used by Transformer. The softmax is performed along the rows of the matrix: the $t$-th row is the weight distribution of the $t$-th query over all keys. The $\sqrt{d_k}$ in the denominator is the most important detail in this lecture and deserves a section of its own.

### Why divide by $\sqrt{d_k}$: the variance argument

Assume that the components of $q$ and $k$ are mutually independent, zero-mean, and unit-variance—a well-initialized network largely satisfies this assumption early in training. Consider the dot product $q \cdot k = \sum_{i=1}^{d_k} q_i k_i$. By independence and zero mean, each product term has expectation zero and variance $\mathrm{Var}(q_i k_i) = E[q_i^2]\,E[k_i^2] = 1$; the product terms are also mutually independent, so the variance of the dot product accumulates with the dimension:

$$\mathrm{Var}\!\left(\sum_{i=1}^{d_k} q_i k_i\right) = \sum_{i=1}^{d_k} \mathrm{Var}(q_i k_i) = \sum_{i=1}^{d_k} E[q_i^2]\,E[k_i^2] = d_k$$

That is, the standard deviation of the dot product is $\sqrt{d_k}$: the larger the dimension, the more naturally “spread out” the scores are. When $d_k = 512$, the standard deviation is about $22.6$. Feed two scores that differ by one standard deviation (for example, $0$ and $22.6$) into softmax:

$$\mathrm{softmax}(0,\ 22.6)_2 = \frac{e^{22.6}}{1 + e^{22.6}} \approx 1 - 1.49 \times 10^{-10}$$

The result is almost a one-hot vector. This is not necessarily bad at inference time, but it is a disaster during training: when the softmax output is close to one-hot, each entry of the Jacobian $\partial \alpha_j / \partial e_i = \alpha_j(\delta_{ij} - \alpha_i)$ of the weights with respect to the scores is multiplied either by a $\alpha_j$ that tends to zero or by a parenthesized difference that tends to zero, so the whole thing approaches the zero matrix—the gradient is cut off at the attention layer, the scores can no longer distinguish good from bad, and training gets stuck. Dividing by $\sqrt{d_k}$ exactly pulls the variance back to 1:

$$\mathrm{Var}\!\left(\frac{q \cdot k}{\sqrt{d_k}}\right) = 1$$

The scores fall back into the sensitive region of softmax, and the gradient flows freely. This was verified empirically: taking 2000 groups of $d_k = 512$ and $q, k$ with independently standard normal components, the sample variance of the dot product is about 515, consistent with the theoretical value 512 (sampling error). Even with the per-head dimension $d_k = 64$ common in modern models, the standard deviation of the scores without scaling is still 8: after softmax, two scores differing by 8 have weights $0.99966$ and $0.00034$, which is already quite sharp; after scaling, the same score difference divided by 8 becomes 1, and the weights fall back to $0.731$ and $0.269$, with the gradient recovering accordingly.

### Worked example: attention forward pass with 2 tokens

Ground the formula in a minimal numerical example: $T = 2$ tokens, $d_k = d_v = 2$. To give the numbers some meaning, imagine feature dimension 1 as the “part-of-speech” dimension and feature dimension 2 as the “semantic” dimension. Let the three matrices be

$$Q = \begin{pmatrix} 2 & 0 \\ 0 & 2 \end{pmatrix},\qquad K = \begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix},\qquad V = \begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix}$$

Reading: token 1's key declares “I have a value in the part-of-speech dimension,” and token 2's key declares “I have a value in the semantic dimension”; token 1's query looks for part of speech, and token 2's query looks for semantics. Each step below has been verified by actual Python computation, and the implementation code at the end of this section can directly reproduce this set of numbers.

Step 1: compute the score matrix $S = QK^\top$, i.e., the dot products of all “query-key” pairs:

$$S = QK^\top = \begin{pmatrix} 2 & 0 \\ 0 & 2 \end{pmatrix}$$

Step 2: divide by $\sqrt{d_k} = \sqrt{2} \approx 1.4142$:

$$\frac{S}{\sqrt{2}} = \begin{pmatrix} 1.4142 & 0 \\ 0 & 1.4142 \end{pmatrix}$$

Step 3: row-wise softmax. Taking the first row as an example: $e^{1.4142} = 4.1133$, $e^{0} = 1$, denominator $5.1133$, yielding weights $4.1133 / 5.1133 = 0.8044$ and $1 / 5.1133 = 0.1956$; the second row is symmetric by the same reasoning:

$$A = \mathrm{softmax}\!\left(\frac{S}{\sqrt{2}}\right) = \begin{pmatrix} 0.8044 & 0.1956 \\ 0.1956 & 0.8044 \end{pmatrix}$$

Each token allocates about 80% of its attention to the key aligned with its own query direction. Note that each row of the weight matrix is normalized independently; A is generally not required to be symmetric—in this example, the symmetry is merely a byproduct of the score matrix happening to be diagonal.

Step 4: weighted sum. The output for the first row is $0.8044 \times (1, 2) + 0.1956 \times (3, 4)$: the first component is $0.8044 + 0.1956 \times 3 = 1.3911$, and the second component is $0.8044 \times 2 + 0.1956 \times 4 = 2.3911$. Combining the two rows:

$$O = AV = \begin{pmatrix} 1.3911 & 2.3911 \\ 2.6089 & 3.6089 \end{pmatrix}$$

Compute the unscaled control group again: use $(2, 0)$ directly as the softmax input, $e^{2} = 7.3891$ versus $e^{0} = 1$, weights $(0.8808, 0.1192)$, and outputs $(1.2384, 2.2384)$ and $(2.7616, 3.7616)$. Comparing the two: without scaling, a token puts nearly 90% of the weight on itself, and the distribution is noticeably “sharper”; scaling reduces the gap from 2 to 1.4142, bringing the weights back to a moderate 80/20 split. Even when the dimension is only 2, the difference is already visible; the larger $d_k$ is, the more extreme the difference becomes—this is precisely the intuitive version of the variance argument from the previous subsection.

## Self-Attention: Three Roles of the Same Sequence

### From Retrieval to Self-Attention

The truly useful form of attention is self-attention (Self-Attention): letting the same sequence serve simultaneously as the source of queries, keys, and values. Let the input be $X \in \mathbb{R}^{T \times d}$, i.e., $T$ tokens, each represented by a $d$-dimensional vector; assign the sequence three roles through three learnable projection matrices:

$$Q = XW_Q,\qquad K = XW_K,\qquad V = XW_V$$

where $W_Q, W_K \in \mathbb{R}^{d \times d_k}$, $W_V \in \mathbb{R}^{d \times d_v}$. The output of the $t$-th token is: it uses its own query to 'ask a question', compares it one by one with the keys of all tokens (including itself), and then retrieves a weighted sum of the values of all tokens according to the match scores. 'What question to ask and what content to use to answer' are learned entirely from data by the projection matrices. In one sentence: self-attention delegates 'what information a word should collect from context' to two matrix multiplications to learn, whereas an RNN hard-codes this into a recurrence with fixed weights.

It simultaneously cures the two major pain points from the opening. First, computation at all positions is a single $T \times T \times d_k$ matrix multiplication, with the sequence dimension fully parallel, exactly what the GPU wants. Second, any two tokens are separated by only one attention operation, so the longest information path drops from $O(T)$ to $O(1)$, and gradients no longer have to pass through $T$ layers of repeated multiplication. Gating, clipping, and other 'patches' from the RNN era are all unnecessary in the Transformer.

### The Complexity Bill and Comparison with RNNs

There is no free lunch. Self-attention must compute and store a $T \times T$ score matrix at every layer: the complexity is $O(T^2 d)$, and during training this matrix (the post-softmax weights) must remain entirely in GPU memory for use in the backward pass, so the memory cost is also $O(T^2)$. Doubling the sequence length quadruples the attention cost—this is why the quadratic term becomes a bottleneck in scenarios such as long documents and serialized high-resolution images, and further motivates follow-up work such as sparse attention and linear attention (beyond the scope of this lecture). The table below compares the two architectures item by item ($T$ is the sequence length and $d$ is the representation dimension):

| Dimension | Recurrent network RNN | Self-attention |
| --- | --- | --- |
| Per-layer computational complexity | $O(T d^2)$ | $O(T^2 d)$ |
| Number of serial steps in the sequence dimension | $O(T)$, must proceed time step by time step | $O(1)$, can be parallelized over the entire sequence |
| Maximum information path between two tokens | $O(T)$ | $O(1)$ |
| Additional state | Step-by-step hidden state $O(T d)$ | Attention matrix $O(T^2)$ |

Which is more cost-effective depends on the relative sizes of $T$ and $d$: when $T$ is much smaller than $d$, self-attention is both faster and more memory-efficient; once $T$ exceeds $d$, the quadratic term begins to dominate. Also note that the RNN's $O(T d^2)$ hides $T$ serial kernel launches that cannot be parallelized, so the gap in actual wall-clock time is even larger than the complexity expressions themselves suggest.

### A Counterexample: Self-Attention Is Insensitive to Token Order

Shuffle 'cat chases dog' into 'dog chases cat', and the self-attention output merely permutes the rows accordingly; the content does not change at all—it is permutation equivariant: swapping the positions of any two tokens in the input swaps the corresponding two rows in the output as well. For per-token prediction this is not necessarily a bad thing, but if the model performs average pooling along the time dimension at the end before classification (the standard practice for many sequence classifiers), these two sentences will receive exactly the same representation. Positional information must be injected from outside; this is the topic of the next section.

## Multi-Head Attention and Positional Encoding

### Multi-Head Attention: Division of Labor in Low-Dimensional Subspaces

Single-head attention has only one “comparison scheme”: all tokens are squeezed into the same $d_k$-dimensional space and score each other. Multi-Head Attention splits the $d$-dimensional representation into $h$ subspaces of dimension $d_k = d/h$; each head independently performs attention in its own subspace, then concatenates the $h$ outputs and passes them through a unified output projection $W_O$:

$$\mathrm{head}_i = \mathrm{Attention}\!\left(XW_Q^{(i)},\ XW_K^{(i)},\ XW_V^{(i)}\right)$$

$$\mathrm{MultiHead}(X) = \mathrm{Concat}(\mathrm{head}_1, \ldots, \mathrm{head}_h)\,W_O$$

where $W_Q^{(i)}, W_K^{(i)}, W_V^{(i)} \in \mathbb{R}^{d \times d/h}$, $W_O \in \mathbb{R}^{d \times d}$. The four role matrices together still amount to parameters on the order of $4d^2$ and computation on the order of $T^2 d$—multi-head is no more expensive than single-head, but each head can focus on one type of relationship in its own low-dimensional subspace: visualization studies do show that some heads attend to adjacent words, some to syntactic dependencies, and some perform coreference. The original paper’s configuration is $d = 512$, $h = 8$, i.e., $d_k = 64$ per head.

By the way, keep the parameter count of a standard Transformer block in mind (useful for reading code): the attention projections are $4d^2$, the feed-forward network is $8d^2$ (derived in the next section), and with $d = 512$ these are $1{,}048{,}576$ and $2{,}097{,}152$, respectively, totaling about 3.15 million parameters—the feed-forward network is actually the larger part, consistent with the division of labor where “attention mixes tokens and the feed-forward network processes features.”

### Sinusoidal Positional Encoding

How is position injected? The original Transformer uses fixed sinusoidal positional encoding (Sinusoidal Positional Encoding): the $2i$-th and $2i+1$-th components of the encoding vector for position $pos$ are

$$PE_{(pos,\,2i)} = \sin\!\left(\frac{pos}{10000^{2i/d}}\right),\qquad PE_{(pos,\,2i+1)} = \cos\!\left(\frac{pos}{10000^{2i/d}}\right)$$

Think of dimensions in pairs as 'clocks of different frequencies': low-dimensional components (small $i$) have high frequency and wavelength about $2\pi$, flipping at each position, and are responsible for distinguishing adjacent positions; high-dimensional components have long wavelengths (when $d = 512$, the longest wavelength is about $5.8 \times 10^4$), nearly gentle slopes, and are responsible for distinguishing positions far apart. The position vector is directly added to the word vector (not concatenated), and the dimension remains unchanged. Taking $d = 4$ as an example, there are only two pairs of frequencies (denominators are $10000^{0/4} = 1$ and $10000^{2/4} = 100$), and the encoding values for the first four positions are as follows (verified by actual calculation):

| pos | $\sin(pos)$ | $\cos(pos)$ | $\sin(pos/100)$ | $\cos(pos/100)$ |
| --- | --- | --- | --- | --- |
| 0 | 0 | 1 | 0 | 1 |
| 1 | 0.8415 | 0.5403 | 0.0100 | 0.99995 |
| 2 | 0.9093 | -0.4161 | 0.0200 | 0.99980 |
| 3 | 0.1411 | -0.9900 | 0.0300 | 0.99955 |

Sinusoidal encoding has a beautiful property: for any fixed offset $k$, $PE_{pos+k}$ is always a fixed linear transformation of $PE_{pos}$—this can be understood by viewing each pair of $(\sin, \cos)$ as a rotation on the unit circle. In other words, when the model wants to learn 'relative position' relationships, the required transformation does not change with absolute position; moreover, the encoding is a deterministic function, so lengths unseen during training are also defined at inference time.

### Learnable Positional Embedding

Subsequent models such as BERT and GPT switched to learnable positional embedding (Learnable Positional Embedding): each position index $0, 1, \ldots, T_{\max}-1$ is assigned a learnable $d$-dimensional vector, which is looked up by position like a word embedding and then added to the word vector. It is more flexible in expression within the training length, at the cost of not being able to naturally extrapolate to sequences longer than those seen in training; sinusoidal encoding, by contrast, naturally supports arbitrary lengths. On medium-length tasks the two perform similarly, and the trade-off is more a matter of engineering preference. Modern models also have schemes such as rotary positional encoding (RoPE) that incorporate relative position into attention scores, which is beyond the scope of this course; here you only need to remember the conclusion: positional information must be explicitly injected, and the injection method itself is a replaceable design choice.

## Transformer Block: Residuals, LayerNorm, and Causal Mask

### Feed-forward network: 4× intermediate expansion

After each token has "gathered information" through attention, it must also independently "process information". This step is performed by the position-wise feed-forward network (FFN): two linear transformations with a nonlinearity in between, where the intermediate dimension is expanded to $4d$ and then compressed back:

$$\mathrm{FFN}(x) = W_2\,\sigma(W_1 x + b_1) + b_2,\qquad W_1 \in \mathbb{R}^{d \times 4d},\quad W_2 \in \mathbb{R}^{4d \times d}$$

The FFN is applied independently at each time step with weights shared throughout, and does not mix information between tokens — mixing is attention's job, processing is the FFN's job. The parameter count is $2 \times 4d^2 = 8d^2$, twice that of the attention projections (see the earlier accounting). The original paper used ReLU as the nonlinearity; the GPT family switched to the smoother GELU.

### Two arrangements of residual and LayerNorm

Wrapping the attention sublayer and the FFN sublayer each with a residual connection and layer normalization yields a complete Transformer block. The residual provides an identity path for gradients, and LayerNorm pulls each token's representation back to a standard scale along the feature dimension (echoing the normalization page (official Lecture 9): in sequence models each sample is self-contained and batch statistics are unstable, so LayerNorm is used rather than BatchNorm). The normalization formula is

$$\mathrm{LN}(x) = \gamma \odot \frac{x - \mu(x)}{\sqrt{\sigma^2(x) + \epsilon}} + \beta$$

where $\mu(x)$ and $\sigma^2(x)$ are computed along the feature dimension, and $\gamma$ and $\beta$ are per-feature learnable scale and shift. There are two arrangements of the relative position of the residual and LN. Post-LN (original Transformer): normalization comes after the residual addition:

$$x \leftarrow \mathrm{LN}\!\left(x + \mathrm{Attn}(x)\right),\qquad x \leftarrow \mathrm{LN}\!\left(x + \mathrm{FFN}(x)\right)$$

Pre-LN (mainstream since GPT-2): normalization moved to the sublayer input:

$$x \leftarrow x + \mathrm{Attn}\!\left(\mathrm{LN}(x)\right),\qquad x \leftarrow x + \mathrm{FFN}\!\left(\mathrm{LN}(x)\right)$$

The difference lies in the path of gradient backpropagation. In Pre-LN, there is a pure identity path from the topmost output to the bottommost input, so gradients can reach the bottom layers without passing through any normalization scaling, making deep stacking stable to train; in Post-LN, the output of each layer is rescaled by normalization, so gradients must pass through LN, and after stacking deep, it can only be trained with careful initialization and learning rate warmup—the famous saying “Post-LN Transformers diverge without warmup” refers exactly to this. Engineering defaults have already shifted toward Pre-LN, but both architectures are common in the literature; when reading code, the first thing to check is where LN is placed.

### Causal mask: no looking into the future

When training a language model with a Transformer, the prediction at position $t$ may only depend on the previous $t$ tokens; if it is allowed to look at later tokens, the supervision signal itself leaks. The implementation is very simple: before softmax, add a causal mask (Causal Mask) whose upper triangle is $-\infty$ to the score matrix:

$$M = \begin{pmatrix} 0 & -\infty & -\infty \\ 0 & 0 & -\infty \\ 0 & 0 & 0 \end{pmatrix},\qquad A = \mathrm{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}} + M\right)$$

Because $e^{-\infty} = 0$, the masked positions have exactly zero weight in softmax, and normalization automatically distributes only among visible positions. Note that the mask is additive, not multiplicative: using multiplication before softmax would complicate the $-\infty$ problem, whereas addition expresses “invisible” as a very small score.

Run the earlier 2-token worked example from this lecture through the causal mask. After masking, the first row is allowed to see only token 1, the softmax input becomes $(1.4142, -\infty)$, the weights degenerate to $(1, 0)$, and the output is exactly token 1's own value $(1, 2)$; the second row can already see everything, so it remains $(0.1956, 0.8044)$:

$$A_{\mathrm{mask}} = \begin{pmatrix} 1 & 0 \\ 0.1956 & 0.8044 \end{pmatrix},\qquad O_{\mathrm{mask}} = A_{\mathrm{mask}} V = \begin{pmatrix} 1 & 2 \\ 2.6089 & 3.6089 \end{pmatrix}$$

Language modeling must enable masking; for tasks such as classification and encoding that “look at the whole sentence before deciding,” bidirectional viewing is allowed, and the mask does not need to be added.

### Encoder-Decoder and Decoder-Only

The original Transformer was designed for machine translation and has an encoder-decoder (Encoder-Decoder) architecture: the encoder reads the source sentence bidirectionally (self-attention without a mask), the decoder generates the target sentence (self-attention with a causal mask), and cross-attention (Cross-Attention) connects the decoder's queries to the encoder output's keys and values—Q comes from the decoder, K and V come from the encoder; the math is still the same formula, only Q and K/V come from different sources. Later mainstream approaches are two simpler variants: the GPT family is decoder-only (Decoder-Only), with a single causal-masked self-attention stack directly performing next-token prediction; BERT and ViT are encoder-only (Encoder-Only), with bidirectional attention followed by a task head. The attention math is exactly the same for all three; the only difference is the mask and the direction of information flow.

## Implementation: Needle/HW4 Route

### Full Shape Table: (T, N, D) to (T, N, H)

HW4 follows the input convention from the RNN assignment: the shape is $(T, N, D)$—time steps first, batch in the middle, and features last. The difficulty in the attention forward pass lies entirely in shape manipulation: to compute the $T \times T$ scores within the batch, the batch dimension must first be moved to the front. The table below lists each step of the single-head attention forward pass ($H$ is the single-head dimension; for multi-head, run through the table once per head and finally concatenate along the feature dimension):

| Step | Expression | Shape |
| --- | --- | --- |
| Input | $X$ | $(T, N, D)$ |
| Query projection | $Q = XW_Q$ | $(T, N, H)$ |
| Key projection | $K = XW_K$ | $(T, N, H)$ |
| Value projection | $V = XW_V$ | $(T, N, H)$ |
| Axis transformation (batch first) | $Q' = Q.\mathrm{transpose}(1,0,2)$ etc. | $(N, T, H)$ |
| Score and scale | $S = Q'K'^\top / \sqrt{H}$ | $(N, T, T)$ |
| Causal mask | $S \leftarrow S + M$ | $(N, T, T)$ |
| Weights | $A = \mathrm{softmax}(S)$ (row-wise) | $(N, T, T)$ |
| Weighted values | $O = AV'$ | $(N, T, H)$ |
| Axis transformation (back to original order) | $Y = O.\mathrm{transpose}(1,0,2)$ | $(T, N, H)$ |

Needle's Linear only takes two-dimensional input, so reshape is needed before and after projection: first flatten $(T, N, D)$ into $(TN, D)$, then fold back to $(T, N, H)$ after multiplication; for the $T \times T$ matrix multiplication within a batch, either use the framework-supported batched matmul, or fold $N$ into the batch dimension. Backpropagation does not need to be handwritten—the transpose of the scores, the Jacobian of softmax, and the gradients of the two matrix multiplications are all automatically completed by Needle's automatic differentiation engine along the computational graph; this is exactly the payoff of the infrastructure built in official lectures 4–5 when applied to sequence models.

### Single-head attention forward code

Below is an equivalent implementation in NumPy notation; the interface follows the shape conventions of the HW4 attention forward pass, and readers can run it directly in any environment to verify (the worked example at the beginning of this lecture is recomputed with it):

```python
import numpy as np

def softmax_lastdim(x):
    # 数值稳定：每行先减去最大值，防止 exp 上溢
    x = x - x.max(axis=-1, keepdims=True)
    e = np.exp(x)
    return e / e.sum(axis=-1, keepdims=True)

def single_head_attention(x, wq, wk, wv, causal=True):
    """单头自注意力前向。
    x 形状 (T, N, D)；wq / wk / wv 形状 (D, H)。
    返回输出 (T, N, H) 与注意力权重 (N, T, T)；
    Needle 中对应 reshape / transpose / matmul / softmax 的组合。
    """
    T, N, _ = x.shape
    H = wq.shape[1]
    q = x @ wq                                # (T, N, H) 三份投影
    k = x @ wk
    v = x @ wv
    qt = q.transpose(1, 0, 2)                 # (N, T, H) 批维换到最前
    kt = k.transpose(1, 0, 2)
    vt = v.transpose(1, 0, 2)
    scores = qt @ kt.transpose(0, 2, 1)       # (N, T, T) 批内打分
    scores = scores / np.sqrt(H)              # 除以根号 d_k
    if causal:
        # 因果掩码：上三角（未来）置 -inf，softmax 后权重恰为 0
        mask = np.triu(np.full((T, T), -np.inf), k=1)
        scores = scores + mask
    weights = softmax_lastdim(scores)         # (N, T, T) 逐行归一化
    out = weights @ vt                        # (N, T, H) 加权取值
    return out.transpose(1, 0, 2), weights     # (T, N, H), (N, T, T)
```

Use it to recompute the 2-token worked example at the beginning of this lecture (treating $Q, K, V$ as produced from the input $X$ and the three projection matrices):

```python
x  = np.array([[[1., 0.]], [[0., 1.]]])      # (T=2, N=1, D=2) 两个 one-hot token
wq = np.array([[2., 0.], [0., 2.]])          # 投影后 Q = [[2,0],[0,2]]
wk = np.array([[1., 0.], [0., 1.]])          # 投影后 K = [[1,0],[0,1]]
wv = np.array([[1., 2.], [3., 4.]])          # 投影后 V = [[1,2],[3,4]]
out, w = single_head_attention(x, wq, wk, wv, causal=False)
print(np.round(w[0], 4))
print(np.round(out[:, 0], 4))
```

The output is

```text
[[0.8044 0.1956]
 [0.1956 0.8044]]
[[1.3911 2.3911]
 [2.6089 3.6089]]
```

Matches the hand-computed weight matrix and output matrix entry by entry; setting causal to True yields the masked version of the weights $\begin{pmatrix} 1 & 0 \\ 0.1956 & 0.8044 \end{pmatrix}$ and output $\begin{pmatrix} 1 & 2 \\ 2.6089 & 3.6089 \end{pmatrix}$.

### The complete Transformer in the official notebook

The Lecture 21 notebook assembles these components in Needle into a complete trainable model; the structure is paraphrased as follows (refer to the official notebook for details): an embedding layer (including positional encoding) turns token indices into vectors, stacks several “causal self-attention + feedforward network” sublayers (each with residual connections and LayerNorm), and at the end, after aggregating along the time dimension, connects to a linear classification head; the training loop is exactly the same as the style since HW2—forward computes the loss, backward computes gradients, and the optimizer takes one update step. Attention is just an ordinary Module in it: when the framework abstractions are well designed, a new architecture is just a new combination of old operators; this is the conclusion repeatedly verified in this course being fulfilled once again on the Transformer.

## Summary and Self-Check

Key points review:

- Attention is softmax-weighted soft addressing: $\mathrm{softmax}(QK^\top/\sqrt{d_k})V$. Dividing by $\sqrt{d_k}$ pulls the dot-product variance from $d_k$ back to 1, preventing softmax from saturating into one-hot and killing the gradients.
- Self-attention lets the same sequence serve simultaneously as Q, K, and V: the sequence dimension is fully parallel, and the path length between any two tokens is $O(1)$; the cost is the computation and memory of $O(T^2)$.
- Self-attention is naturally insensitive to token order, so positional information must be explicitly injected via positional encoding; multi-head attention performs attention in parallel in $h$ low-dimensional subspaces, with each head learning different relationships.
- A Transformer block = residual + LayerNorm + attention + FFN: LN after the residual is Post-LN, while at the sublayer input it is Pre-LN; the latter has an identity path for gradients and is more stable when stacked deeply; language modeling requires adding an $-\infty$ upper-triangular causal mask.
- The key to the implementation is shape manipulation: project $(T, N, D)$ to $(T, N, H)$, swap axes to $(N, T, H)$, compute scores within the batch to get $(N, T, T)$, then swap the weighted values back to $(T, N, H)$; backpropagation is handled by automatic differentiation.

Self-check questions:

1. In the 2-token example, change the query for token 1 to $(0, 2)$ (change it to look for semantics rather than part of speech), keeping everything else unchanged. Please compute by hand the new score matrix and the masked version of the weights and output (you can check your answer using the code on this page).
2. Why is Pre-LN easier than Post-LN for training deep Transformers? Starting from the gradient backpropagation path from the output layer down to the bottom layers, explain clearly what the “identity path” specifically refers to.
3. The per-layer complexity of self-attention is $O(T^2 d)$, and that of an RNN is $O(T d^2)$. Given $T = 1024$ and $d = 512$, which is more expensive? What if the task is changed to short sentence classification with $T = 64$?
