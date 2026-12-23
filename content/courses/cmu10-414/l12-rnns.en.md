> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

Up to this point, the inputs we have handled have all been 'fixed-length chunks': images flattened into vectors, tabular data packed into batches. Language, speech, sensor logs, and other **sequence** data have variable length, and the order itself carries semantics—'dog bites man' and 'man bites dog' have identical bag-of-words features but opposite meanings. Official Lectures 18 and 19 are merged into this page. We first lay out applications to build motivation: language modeling and machine translation, acoustic sequences in speech recognition, code completion, sensor and financial time series—any data where 'order carries semantics' is in scope. Section 2 states the task formulation of sequence modeling clearly: autoregressive factorization and the limitations of n-grams; Section 3 gives the definition of the **recurrent neural network (RNN)** and uses a tiny worked example with vocabulary size 3 and hidden layer size 2 to hand-calculate the forward pass of two time steps term by term to the end (including softmax scores and loss); Section 4 follows the unrolled graph to do **backpropagation through time (BPTT)**, see clearly the root causes of exploding and vanishing gradients, and gives a worked example of clipping; Section 5 covers the two gating schemes—LSTM and GRU—with complete formulas and parameter accounting; Section 6 lands on the batched implementation and the Needle/HW4 route. The pace of this page matches the previous lectures: define first, then hand-calculate, then backpropagate, then engineer. Every intermediate number in the worked examples has been checked by actual Python computation. After learning recurrent structures, the next lecture's attention and Transformer are exactly a re-revolution of it starting from 'can we process the entire sequence in parallel'—only after getting the RNN accounting clear do we know what the successors actually improved.

## The Sequence Modeling Problem

The flagship task of sequence modeling is the **language model**: model the joint distribution of a sequence $x_1, \dots, x_T$. By the chain rule, perform **autoregressive factorization**:

$$p(x_1, \dots, x_T) = \prod_{t=1}^{T} p\big(x_t \mid x_1, \dots, x_{t-1}\big).$$

Training is maximizing the conditional probability of 'predicting the next word' at each position, which is equivalent to minimizing the sum of cross-entropy at each position (the softmax loss from Lecture 2 reused position by position); sampling is generating position by position from left to right. During training, the condition at each position is fed with the **ground-truth prefix** (teacher forcing), without waiting for the model to generate by itself—training and sampling are two different modes. This leads to an important asymmetry: under teacher forcing, the forward pass and loss at each position are independent of one another and can be unrolled in parallel as a whole batch; sampling, however, must be autoregressive and serial position by position. This 'fast training, slow sampling' asymmetry continues all the way into the Transformer era. This factorization is the common skeleton of all later sequence models—RNN, LSTM, Transformer decoder—and the only difference is what structure carries the conditional probability $p(x_t \mid x_{<t})$.

The classical approach without neural networks is the **n-gram**: make the Markov assumption—the next word depends only on the previous $n-1$ words, and the conditional probability is estimated directly from word-group frequencies. (The degenerate version $n=1$, unigram, is just looking up a word-frequency table.) Concretely, the trigram model probability of the sequence (I, love, NLP) is $p(\text{I}) \cdot p(\text{love}\mid\text{I}) \cdot p(\text{NLP}\mid\text{I, love})$—each term is a lookup in a frequency table. It has two structural defects. First, **the parameter table grows with the vocabulary**: with vocabulary $V$ set to 50,000, bigrams alone have $V^2 = 25$ hundred million cells, which at 4 bytes per cell is 10 GB, and the vast majority of cells never appear in the corpus (severely sparse, and smoothing techniques are also needed); trigram and four-gram tables are astronomical. Second, **long-range dependencies simply do not exist**: even if the bigram table is built perfectly, in 'he joined the Party in 1980 and retired forty years later,' the relationship between 'forty years later' and '1980' does not exist for it—all information outside the Markov window is discarded. This motivates the neural network approach: **do not look up a table; learn a function** that compresses arbitrarily long history into a fixed-dimensional state vector, with parameters shared across all time steps and all positions—the number of parameters is decoupled from sequence length.

## RNN Cell and Hand-Computed Worked Example

The entire definition of an RNN is condensed into a one-line state update equation: read in the new input $x_t$, and refresh the old state $h_{t-1}$ into $h_t$:

$$h_t = \tanh\big(W_h h_{t-1} + W_x x_t + b\big).$$

The output layer (where the language model scores the vocabulary) is additionally connected to an affine: $s_t = V h_t + c$; applying softmax yields $p(x_{t+1} \mid x_{\le t})$. Let us first make three structural facts clear. First, **weights are shared across time steps**: $W_h, W_x, b$ is the same copy throughout $t = 1, 2, 3, \dots$, the parameter count is independent of sequence length, and any length can be handled. Second, **unrolling along time is a deep graph**: processing $T$ steps is equivalent to copying the same cell $T$ times and chaining them together; backpropagation goes along this unrolled graph, which is called **Backpropagation Through Time (BPTT)**. Third, **the hidden state is a trainable memory**: what history is compressed into and how long it is remembered are all left to gradient descent to arrange—what an RNN provides is a container and an update rule, and the content of the memory is learned. Connecting the three facts: an RNN is "the same function repeatedly composed along time"; its depth comes from unrolling rather than stacking layers—it is another form of deep network.

By the way, answer a common question: why use tanh instead of ReLU for the activation? The hidden state is used **repeatedly in a loop**, and ReLU has no upper bound, so the state can very easily roll into astronomical numbers; tanh keeps the state within $(-1, 1)$ and its derivative is also bounded, making it the natural choice for recurrent structures—the cost is that the derivative never exceeds 1, which sets the stage for the vanishing gradient in the next section.

**Worked example (vocabulary 3, hidden layer 2, two time steps, hand-calculated term by term).** The setup is as follows; all numbers are chosen as half-integers for easy verification:

- Vocabulary 3, inputs use one-hot: the sequence is $x_0 = $ word $0 = (1,0,0)$, $x_1 = $ word $2 = (0,0,1)$; training targets: position 0 predicts word 2, position 1 predicts word 0;
- Initial hidden state $h_{-1} = (0, 0)$, output bias $c = 0$;
- The weights are taken as

$$W_x = \begin{pmatrix} 0.6 & 0.4 \\ 0.2 & 0.8 \\ -0.5 & 0.3 \end{pmatrix}, \quad W_h = \begin{pmatrix} 0.5 & -0.2 \\ 0.1 & 0.3 \end{pmatrix}, \quad b = (0.1,\; -0.1),$$

$$V = \begin{pmatrix} 0.5 & 0.4 \\ -0.3 & 0.1 \\ 0.2 & -0.6 \end{pmatrix}.$$

**Step 1 ($t = 0$)** (using row-vector right multiplication $x_t W_x + h_{t-1} W_h + b$). One-hot row selection: $x_0 W_x$ is row 0 of $W_x$, $(0.6, 0.4)$; recurrence term $h_{-1} W_h = 0$; add bias to get pre-activation $(0.6 + 0.1,\; 0.4 - 0.1) = (0.7,\; 0.3)$; pass through tanh:

$$h_0 = \big(\tanh 0.7,\; \tanh 0.3\big) = (0.6044,\; 0.2913).$$

Scores: $s_0 = V h_0$, compute $(0.5 \times 0.6044 + 0.4 \times 0.2913,\; -0.3 \times 0.6044 + 0.1 \times 0.2913,\; 0.2 \times 0.6044 - 0.6 \times 0.2913) = (0.4187,\; -0.1522,\; -0.0539)$ term by term. softmax: first exponentiate $(1.5200,\; 0.8588,\; 0.9475)$, sum is 3.3263, normalize:

$$p_0 = (0.4569,\; 0.2582,\; 0.2849), \qquad L_0 = -\log p_0[2] = 1.2558.$$

**Step 2 ($t = 1$)**. One-hot row selection: $x_1 W_x$ is row 2 of $W_x$, $(-0.5,\; 0.3)$; recurrence term $h_0 W_h = (0.5 \times 0.6044 + 0.1 \times 0.2913,\; -0.2 \times 0.6044 + 0.3 \times 0.2913) = (0.3313,\; -0.0335)$; add the three terms to get pre-activation $(-0.5 + 0.3313 + 0.1,\; 0.3 - 0.0335 - 0.1) = (-0.0687,\; 0.1665)$; pass through tanh:

$$h_1 = (-0.0686,\; 0.1650).$$

Scores: $s_1 = V h_1 = (0.0317,\; 0.0371,\; -0.1127)$; exponentiate $(1.0322,\; 1.0378,\; 0.8934)$, sum 2.9634:

$$p_1 = (0.3483,\; 0.3502,\; 0.3015), \qquad L_1 = -\log p_1[0] = 1.0546.$$

The average loss over the two positions is $(L_0 + L_1)/2 = 1.1552$. (Every intermediate number above has been rechecked with Python; having the reader follow it digit by digit with a calculator is exactly the purpose of this worked example.)

**A first look at the gradient**. The gradient of softmax and cross-entropy with respect to the scores is the old friend $p - y$ (the conclusion from Lecture 2 is reused directly): the target one-hot at position 0 is $y = (0, 0, 1)$, so

$$\frac{\partial L_0}{\partial s_0} = p_0 - y = (0.4569,\; 0.2582,\; -0.7151),$$

The contribution to the output weights $V$ is the outer product $\partial L_0 / \partial V = (p_0 - y)\, h_0^{\top}$, written out element by element:

$$\frac{\partial L_0}{\partial V} = \begin{pmatrix} 0.2762 & 0.1331 \\ 0.1560 & 0.0752 \\ -0.4322 & -0.2083 \end{pmatrix}.$$

Position 1 will contribute another copy of $\partial L_1 / \partial V$. Following the same recipe: the target one-hot is $y_1 = (1, 0, 0)$, $\partial L_1 / \partial s_1 = p_1 - y_1 = (-0.6517,\; 0.3502,\; 0.3015)$, and the outer product gives

$$\frac{\partial L_1}{\partial V} = \begin{pmatrix} 0.0447 & -0.1075 \\ -0.0240 & 0.0578 \\ -0.0207 & 0.0497 \end{pmatrix}.$$

Adding the two steps (when the loss is taken as the sum of the two steps) gives $\partial L / \partial V = \partial L_0/\partial V + \partial L_1/\partial V$, element by element: the first row is $(0.2762 + 0.0447,\; 0.1331 - 0.1075) = (0.3209,\; 0.0256)$, and the rest follow similarly. **The gradient of $V$ is the sum of the contributions from each time step**; $W_h$ and $W_x$ follow similarly (they also need to be chained through tanh and $W_h$, see the next section)—once this row of outer products is computed cleanly, the first layer of the recurrent structure's "gradients accumulate over time" becomes visible. The shape of this outer product is worth a look: a 3-dimensional score error is spread back onto a 2-dimensional hidden state, which is exactly a concrete instance of the "transpose multiplication" shape rule from Lecture 4.

**Intuition for memory**. Replace the first word with word 1 (one-hot $(0,1,0)$, leave everything else unchanged): the first-step pre-activation becomes $(0.2 + 0.1,\; 0.8 - 0.1) = (0.3,\; 0.7)$, $h_0 = (0.2913,\; 0.6044)$; under the same $x_1$, $h_0 W_h = (0.5 \times 0.2913 + 0.1 \times 0.6044,\; -0.2 \times 0.2913 + 0.3 \times 0.6044) = (0.2061,\; 0.1231)$, the pre-activation $(-0.5 + 0.2061 + 0.1,\; 0.3 + 0.1231 - 0.1) = (-0.1939,\; 0.3231)$, $h_1 = (-0.1915,\; 0.3123)$—clearly different from $h_1 = (-0.0686,\; 0.1650)$ of the original sequence. At the same time step and with the same input, the state differs only because the history differs: this is the context sensitivity bought by "recurrence".

## BPTT and the Gradient Problem

Backpropagation proceeds along the unrolled graph; the gradient of the loss with respect to a state $T$ steps earlier must be propagated back through a chain of **identical** cells. Specifically, the gradient of the loss $L_t$ at position $t$ with respect to the hidden state at position $k < t$ is

$$\frac{\partial L_t}{\partial h_k} = \left( \prod_{j=k+1}^{t} W_h^{\top}\, \mathrm{diag}\big(1 - h_j^2\big) \right) \frac{\partial L_t}{\partial h_t},$$

where $\mathrm{diag}(1 - h_j^2)$ is the elementwise derivative of tanh (each component of $h_j$ is squared, and each term is at most 1). The behavior of the product factor is dominated by the **spectral radius (Spectral Radius)** of $W_h$—the absolute value of the largest eigenvalue. If the spectral radius is greater than 1, the product grows exponentially with distance, which is **exploding gradients**: if the training step size is slightly too large, the weights fly out of the valid range in one step and the loss becomes NaN. If the spectral radius is less than 1, the product decays exponentially, which is **vanishing gradients**: distant time steps learn nothing—you want the network to remember the content of step 2 to predict step 200, but the gradient decays away before it can be transmitted there. Note that the tanh derivative term also applies an extra squeeze (it never exceeds 1), so vanishing is the more common default fate. To quantify vanishing: if the spectral radius of $W_h$ is 0.5, then beyond twenty steps the gradient is compressed to $0.5^{20} \approx 10^{-6}$ times—if you expect the network to learn a dependency across twenty steps, the gradient has long evaporated along the way.

Two remedies correspond to two symptoms. **Curing explosion: gradient clipping (Gradient Clipping)**. Global norm clipping: concatenate the gradients of all parameters into one large vector $g$; if $\|g\|$ exceeds threshold $\tau$, scale everything

$$g \leftarrow g \cdot \min\big(1,\; \tau / \|g\|\big).$$

Worked example: gradient vector $(3, 4)$, norm $\sqrt{9 + 16} = 5$, threshold $\tau = 2.5$, scaling coefficient $\min(1, 2.5/5) = 0.5$, after clipping $(1.5,\; 2.0)$—direction unchanged, length capped. Clipping is cheap and effective and is standard in RNN training. In engineering there is a third option: **truncated BPTT (Truncated BPTT)**—backpropagation only goes back a fixed $k$ steps (e.g., 20 steps), and gradients farther away are simply discarded; from another angle, it is equivalent to detaching the hidden state once every $k$ steps. Gradients are saved, but long-range dependencies are also given up; it is a three-way trade-off among speed, memory, and long-range capability. The clipping from the previous two sections and the truncation in this section, together with the gating in Section 5, are three tools with different roles, and in practice they are often used together. **Curing vanishing: cannot rely on clipping**. Clipping only truncates excess and does not amplify decay; a fundamental cure requires changing the architecture so that the gradient has a path that does not decay with the product—this is exactly the motivation for gating in the next section.

## LSTM and GRU

**Long Short-Term Memory (LSTM)** adds two things to an RNN: a **cell state (Cell State)** $c_t$, and a set of **gates (Gate)** that control information entering and leaving. A gate is a vector with range $(0, 1)$—sigmoid element-wise output—whose semantics is "valve opening". There are six formulas in total, where $\odot$ is element-wise multiplication:

$$f_t = \sigma(W_f h_{t-1} + U_f x_t + b_f),$$

$$i_t = \sigma(W_i h_{t-1} + U_i x_t + b_i),$$

$$\tilde{c}_t = \tanh(W_c h_{t-1} + U_c x_t + b_c),$$

$$c_t = f_t \odot c_{t-1} + i_t \odot \tilde{c}_t,$$

$$o_t = \sigma(W_o h_{t-1} + U_o x_t + b_o),$$

$$h_t = o_t \odot \tanh(c_t).$$

Naming intuition: **forget gate $f_t$** determines how much of the old cell state is retained; **input gate $i_t$** determines how much of the new candidate $\tilde c_t$ is written in; **output gate $o_t$** determines how much of the cell state goes into the externally visible hidden state $h_t$. The cell state itself is not output directly; it is like a conveyor belt, and at each time step it only "erases a little ($f_t$) and writes a little ($i_t$)" on the belt.

The name LSTM is also worth explaining: the **short-term** memory is $h_t$—it is refreshed by gating at every time step and changes quickly; the **long-term** memory is $c_t$—it is only slowly added to or removed from the conveyor belt. One fast and one slow channel running in parallel—that is "long short-term memory".

Why can this cure vanishing gradients? The key is that the update of $c_t$ is **addition**, and the gradient backpropagated along the "memory highway" takes a direct path:

$$\frac{\partial c_t}{\partial c_{t-1}} = f_t,$$

a **learnable** elementwise factor, rather than a product of fixed matrices. The network can perfectly well let $f_t \approx 1$ keep the gradient path open all the time—"how long to remember" changes from being doomed by the spectral radius of $W_h$ into a degree of freedom that the network learns itself. (Strictly speaking, $\tilde c_t$ also depends on $c_{t-1}$ through $h_{t-1}$, so there is a secondary branch, but the dominant gradient path is this direct additive channel.) An engineering detail echoes this nicely: the forget gate bias of LSTM is often initialized to 1 to 2, so that at the beginning of training $f_t$ is close to 1—first build the highway, then let the network learn the switches itself.

**Gated Recurrent Unit (GRU)** is a simplified version of LSTM: it removes the independent cell state and compresses four sets of weights into three sets:

$$z_t = \sigma(W_z h_{t-1} + U_z x_t + b_z),$$

$$r_t = \sigma(W_r h_{t-1} + U_r x_t + b_r),$$

$$\tilde{h}_t = \tanh\big(W_h (r_t \odot h_{t-1}) + U_h x_t + b_h\big),$$

$$h_t = (1 - z_t) \odot h_{t-1} + z_t \odot \tilde{h}_t.$$

**Update gate (update gate)$z_t$** One gate serves two purposes: it acts as both the forget gate ($1 - z_t$ retains the old state) and the input gate ($z_t$ writes the new value); the final step is a convex combination of the old and new states—the gradient simultaneously has two paths: "pass-through" and "write". **Reset gate (reset gate)$r_t$** determines how much of the old state to look at when computing the candidate value.



**Parameter accounting**: each gate group takes one $W$ ($H \times H$), one $U$ ($D \times H$), and one $b$ ($H$), totaling $H^2 + HD + H$. LSTM has four groups and GRU three — exactly three quarters. Plugging in the worked example ($D = 3$, $H = 2$): LSTM has $4 \times (4 + 6 + 2) = 48$ parameters, GRU has $3 \times 12 = 36$. Scaling up to $D = H = 512$: LSTM about 2.099 million, GRU about 1.574 million. Note that the $H^2$ term grows quadratically with width — when the hidden width $H$ is clearly larger than the input dimension $D$, the parameters are spent mainly on the "hidden-state to hidden-state" recurrence. Gating is not free: an LSTM performs four matrix multiplications per step, roughly four times the compute of a bare RNN — that is where the "training cost" column of the table comes from. GRU is smaller and faster and often ties with LSTM on many tasks; choose by validation set, defaulting to GRU. Historical footnote: LSTM was proposed in 1997 (Hochreiter and Schmidhuber), and GRU is a 2014 simplification (Cho et al.); seventeen years apart, yet the idea of "leaving a straight lane for the gradient" runs through both.

| Comparison item | RNN | LSTM | GRU |
| --- | --- | --- | --- |
| Number of gates | 0 | 3 (f, i, o) | 2 (z, r) |
| Independent cell state | No | Yes | No |
| Number of parameter groups | 1 | 4 | 3 |
| Long-range gradient | Prone to vanishing | Has an additive direct path | Has a convex-combination direct path |
| Training cost | Lowest | Highest | About 3/4 of LSTM |

Mnemonic comparison: RNN has no gates, LSTM has three gates with an independent cell state, GRU has two gates in a convex combination — the direction of evolution is to gradually replace "repeated multiplication of fixed matrices" with "additive channels with learnable switches".

## Implementation: Batching and the Needle/HW4 Track

Engineering shape conventions: the batched sequence input is $(T, N, D)$—three dimensions of time, batch, and features; the hidden state is $(N, H)$; and the output scores are $(T, N, C)$. The loop steps along the time dimension, but **the $N$ sequences at the same time step are combined into one matrix multiplication and computed as a whole batch**—"slow along the time dimension, fast along the batch dimension"—so that each cell update fully exploits the efficiency of matrix multiplication (Lecture 9's roofline speaks again: the larger the batch dimension, the higher the arithmetic intensity of the matrix multiplication). Needle-style forward pass (the official HW4 route):

```python
class RNN(Module):
    def __init__(self, d_in, d_hidden, d_out):
        self.Wx = Parameter(init((d_in, d_hidden)))      # (D, H)
        self.Wh = Parameter(init((d_hidden, d_hidden)))  # (H, H)
        self.b  = Parameter(zeros((1, d_hidden)))       # 广播加偏置
        self.V  = Parameter(init((d_hidden, d_out)))    # (H, C)

    def forward(self, x, h0):            # x:(T,N,D)  h0:(N,H)
        h, logits = h0, []
        for t in range(x.shape[0]):       # 时间维慢、批维快
            h = ops.tanh(ops.matmul(x[t], self.Wx)
                         + ops.matmul(h, self.Wh) + self.b)
            logits.append(ops.matmul(h, self.V))
        return ops.stack(logits), h       # (T,N,C), (N,H)
```

The forward structure of LSTMCell (paraphrasing the key points of the official implementation): concatenate the four groups of weights of $W_f, W_i, W_o, W_c$ along the output dimension into **one large matrix $(4H) \times (H + D)$**, concatenate $h_{t-1}$ and $x_t$ along the feature dimension into a long vector, and perform **one** matrix multiplication to obtain $4H$-dimensional pre-activations, then split them into four segments—three segments pass through sigmoid, and one segment passes through tanh—and combine them according to the formulas in Section 5 to form $c_t$ and $h_t$. Combining the four gates merges four small matrix multiplications into one large matrix multiplication, once again reflecting the hardware logic that "the larger the GEMM, the higher the intensity." Write the above structure as code (Needle style, implementation before per-gate splitting):

```python
def lstm_cell(x_t, h_prev, c_prev, U_all, W_all, b_all):
    # x_t:(N,D) h_prev:(N,H) c_prev:(N,H)
    # U_all:(D,4H) W_all:(H,4H) b_all:(4H,)
    pre = ops.matmul(x_t, U_all) + ops.matmul(h_prev, W_all) + b_all
    f, i, o, g = ops.split(pre, 4, axis=1)   # 四门预激活，各 (N,H)
    f, i, o = ops.sigmoid(f), ops.sigmoid(i), ops.sigmoid(o)
    c = f * c_prev + i * ops.tanh(g)          # 细胞状态：加法直通道
    h = o * ops.tanh(c)                        # 对外隐状态
    return h, c
```

Read line by line against the formulas in Section 5: the four segments split out by split are, in order, $f_t$, $i_t$, $o_t$, and the pre-activation of candidate $\tilde c_t$; the two core lines of computation are exactly $c_t = f_t \odot c_{t-1} + i_t \odot \tilde c_t$ and $h_t = o_t \odot \tanh(c_t)$.



What about the backward pass? **Not a single line needs to be written.** In the official HW4, the forward passes of both the RNN and the LSTM cell are composed from primitive operators, so the backward pass requires no hand-written code at all. Every matmul, tanh, and element-wise multiply-add inside the loop is a registered operator, and the automatic differentiation engine walks back along the unrolled graph automatically — the general mechanism from Lecture 4 upgrades itself into BPTT here for free. This is autodiff's biggest dividend for sequence modeling: hand-derived BPTT used to be a standard appendix in RNN papers; today it is a single `backward()` call. One vocabulary detail: real language models do not literally multiply one-hot vectors by $W_x$ (sparse and huge); instead an **embedding layer** first maps word indices to dense vectors — but "one-hot times matrix" and "looking up one row of the weight matrix" are mathematically equivalent, and the $W_x x_0$ in this page's worked example, which directly takes row 0, uses exactly that equivalence. Two engineering details complete the picture. First, **the graph must be cut between batches**: if $h$ is carried directly from one batch into the next, the backward pass may trace back arbitrarily many steps across batches; the standard practice is to zero $h$ or detach it at every new batch (truncated BPTT). Second, **variable-length sequences** are bucketed by length into batches, or masked so that padded positions are excluded from the loss and the gradient — the masking idea will reappear in the attention and Transformer pages.

## Summary and Self-Check

Key points:

1. Sequence modeling uses autoregressive factorization $p(x_1, \dots, x_T) = \prod_t p(x_t \mid x_{<t})$ as its skeleton; n-grams are limited by parameter table explosion and the Markov window, so neural network approaches instead "learn a compression function and share parameters across time."
2. RNN update equation $h_t = \tanh(W_h h_{t-1} + W_x x_t + b)$; the hidden state is trainable memory. In the worked example (vocabulary 3, hidden layer 2), $h_0 = (0.6044, 0.2913)$, $h_1 = (-0.0686, 0.1650)$, the two-step average loss is 1.1552, and each term can be manually checked.
3. BPTT gradients contain the repeated product $\prod W_h^{\top}\mathrm{diag}(1 - h_j^2)$: spectral radius greater than 1 explodes, less than 1 vanishes; clipping (global norm, direction-preserving length cap) remedies explosion, gating remedies vanishing.
4. LSTM has three gates plus a candidate, and the cell state uses additive updates; $\partial c_t / \partial c_{t-1} = f_t$ provides a learnable direct gradient channel; GRU has two gates and a convex combination of old and new states, with exactly three-quarters of LSTM's parameters (36 versus 48 at $D=3, H=2$).
5. The implementation is written as "slow in the time dimension, fast in the batch dimension": input $(T, N, D)$, hidden state $(N, H)$, loop over time steps with whole-batch matrix multiplication; LSTMCell concatenates the four gates into one large matrix multiplication; backward is delegated to automatic differentiation, and remember to detach the graph between batches. When the vocabulary is large, do not actually use one-hot; use an embedding layer to look up rows—multiplying one-hot by a matrix is mathematically equivalent to row lookup.

Self-check questions:

1. In the worked example, if $x_0$ is replaced with word 1, $h_0$ becomes $(0.2913, 0.6044)$, and $h_1$ becomes $(-0.1915, 0.3123)$. Which essential property of RNNs does this illustrate? (Same input, different history, different hidden state—recurrence buys context sensitivity.)
2. Why can't gradient clipping cure vanishing gradients? (Clipping only truncates overly long vectors; it does not amplify decaying gradients. Vanishing must be addressed by changing the architecture to leave a non-decaying path for gradients, such as the additive cell state in LSTM.)
3. Use shape derivation: when the input is $(T, N, D)$ and the hidden state is $(N, H)$, why is multiplying $x[t]$ and $W_x$ written as $x[t] @ W_x$ rather than $W_x @ x[t]$? ($x[t]$ is $(N, D)$, $W_x$ is $(D, H)$; the former gives $(N, H)$; the reversed order does not match the shapes.)
4. How many parameters does one LSTM layer with $D = 64$ and $H = 128$ have in total? What about GRU? (LSTM $4 \times (128 \times 64 + 128 \times 128 + 128) = 4 \times 24704 = 98816$; GRU is three quarters of that, 74112.)
