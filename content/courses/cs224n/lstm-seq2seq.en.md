# LSTM, GRU, and Seq2Seq

> This page follows the official Stanford CS224n course notes (2019 Note 5, Language Models, RNN, GRU and LSTM, second half: LSTM and GRU; 2019 Note 6, Neural Machine Translation, Seq2seq and Attention, the seq2seq and subword sections) and the Winter 2023 Lecture 6 slides, LSTM RNNs and Neural Machine Translation (© the Stanford CS224n course staff). The Chinese translation was machine-assisted and human-revised; technical terms, formulas and code correspond paragraph by paragraph. The English original is authoritative. This unofficial translation is for internal, non-commercial study only.

This page continues directly from the last lecture: first we push the "why do gradients vanish" question from symptom to root cause (a product of Jacobian matrices), then make memory additive with two gated units (the LSTM and the GRU); we then upgrade last lecture's language model into a conditional language model — the encoder-decoder Seq2Seq — and finally deal with the large-vocabulary problem (BPE subwords). After this page you can parse the first half of the phrase the official slides end with: "stacked bidirectional LSTMs with residual connections and self-attention".

## The root of vanishing gradients: a product of derivatives

Last lecture showed the symptom: inside a plain RNN, gradients shrink or blow up exponentially; you can clip an explosion, but not a vanishing gradient. This section pins down the cause, so that the next section can explain why the LSTM is shaped the way it is. The hidden state of a plain RNN is **rewritten wholesale** at every step, $h_t = \sigma(W^{(hh)} h_{t-1} + W^{(hx)} x_t)$ — long-range information can only travel through repeated multiplication by $W^{(hh)}$. Take the simplest **linear case** (replace the nonlinearity with the identity) as the skeleton of the derivation:

$$\frac{\partial h_t}{\partial h_k} = \prod_{j=k+1}^{t} \frac{\partial h_j}{\partial h_{j-1}} = \prod_{j=k+1}^{t} W^{(hh)} = \left(W^{(hh)}\right)^{t-k}$$

This is exactly last lecture's product, made transparent by linearity: the product is a **power of one and the same matrix**. Decompose $W^{(hh)}$ in its eigenbasis, $W^{(hh)} = Q\, \mathrm{diag}(\lambda_1, \dots, \lambda_n)\, Q^{-1}$, and the power acts on each eigendirection independently, scaling it by a power of its eigenvalue:

$$\left(W^{(hh)}\right)^{t-k} = Q\, \mathrm{diag}\left(\lambda_1^{\,t-k}, \dots, \lambda_n^{\,t-k}\right) Q^{-1}$$

A 2×2 worked example (computed): let $W = \mathrm{diag}(0.9, 1.2)$ and $h = (1, 1)$. After 50 steps, the first component is down to $0.9^{50} \approx 0.005$ while the second has grown to $1.2^{50} \approx 9100$ — inside one and the same network, some directions vanish while others explode. Training is hijacked by the large-eigenvalue directions, and the parameters lying along the small-eigenvalue directions learn essentially nothing.

If every eigenvalue has absolute value below 1, each component dies exponentially as $t - k$ grows — **the gradient vanishes**; if some eigenvalue exceeds 1, its component blows up exponentially — **the gradient explodes** (a sufficient, not necessary, condition). With nonlinear activations the conclusion is essentially the same, except that the proof needs the activation's derivative norm to satisfy a dimension-dependent bound (roughly of the form $\beta_h \|W\| < 1$). Numerical intuition (the same numbers as last lecture): a factor of 0.9 multiplied 50 times leaves about $0.9^{50} \approx 0.005$, while 1.1 to the 50th is about 117-fold.

The consequence, in the official LM example: the training sentence "When she tried to print her tickets, she found that the printer was out of toner. She went to the stationery store to buy more toner. It was very overpriced. After installing the toner into the printer, she finally printed her ___". To learn from this example, the RNN-LM must model the dependency between "tickets" on the 7th step and the target word at the end; if the gradient is small, the dependency is never learned — and the model will fail to predict such long-distance dependencies at test time. The official rule of thumb: in practice a plain RNN only conditions about 7 tokens back; an LSTM, about 100.

Vanishing/exploding gradients are not an RNN-only disease: the chain-rule product haunts feed-forward and convolutional networks too, and in deep ones the lower layers train very slowly. The deep-vision remedy is to **straighten the gradient path**: residual connections (ResNet's skip connections — the identity preserves information by default, making deep nets far easier to train), dense connections (DenseNet — each layer connects directly to all later layers), and highway connections (HighwayNet — a gated identity passageway modeled on LSTM gates). RNNs are especially unstable because it is **the same $W$ multiplied over and over** (Bengio et al. 1994). Exploding gradients can be clipped away; vanishing needs an architectural change — can we give the network a separate memory that is added to, never rewritten? That is exactly the starting point of the LSTM.

Collect the "diseases and remedies" into one table; the rest of this page follows it:

| Disease | Remedy | Where |
| --- | --- | --- |
| exploding gradients | gradient clipping (same direction, smaller step) | last lecture |
| vanishing gradients | gated additive memory (LSTM / GRU) | this page |
| vanishing gradients | residual / dense / highway connections | deep feed-forward and convolutional nets |
| long-range dependencies | more direct, linear pass-through: attention, etc. | from the next lecture on |

## The LSTM: a cell state you can read, erase, and write

The **Long Short-Term Memory (LSTM)** was proposed by Hochreiter and Schmidhuber in 1997, aimed squarely at vanishing gradients; the crucial part of its modern form, the **forget gate**, comes from Gers et al. (2000), "Learning to Forget"; it only gained recognition through Graves's work around 2006 (in which he also invented CTC for speech recognition), and only became widely known after Hinton brought it to Google in 2013. Structurally: at each timestep $t$ there is a **hidden state** $h_t$ and a **cell state** $c_t$, both vectors of length $n$. The cell stores long-term information, and the LSTM reads, erases, and writes information from it — conceptually, the cell is rather like RAM in a computer. Each of the three operations has its own **gate**: gates are also vectors of length $n$, each element open (1), closed (0), or in between, and they are dynamic — computed from the current context. The full set of equations:

Real-world record and exit: in 2013–2015 the LSTM started achieving state-of-the-art results on handwriting recognition, speech recognition, machine translation, parsing, image captioning, and language modeling, becoming the dominant approach for most NLP tasks; from 2019 the Transformer took over everything. The official slides date the handover by word counts in the WMT findings reports: in 2014 there were 0 neural MT systems; in 2016 "RNN" appeared 44 times (and those systems won); in 2019 "RNN" was down to 7 mentions against 105 for "Transformer".

$$i_t = \sigma(W^{(i)} x_t + U^{(i)} h_{t-1})$$

$$f_t = \sigma(W^{(f)} x_t + U^{(f)} h_{t-1})$$

$$o_t = \sigma(W^{(o)} x_t + U^{(o)} h_{t-1})$$

$$\tilde{c}_t = \tanh(W^{(c)} x_t + U^{(c)} h_{t-1})$$

$$c_t = f_t \circ c_{t-1} + i_t \circ \tilde{c}_t$$

$$h_t = o_t \circ \tanh(c_t)$$

How to read the equations in order: the first four lines say the input gate, forget gate, output gate, and candidate new memory are each computed from the same pair of inputs $(x_t, h_{t-1})$ through their own weight matrices; the fifth line is the cell's additive update; the sixth decides how much to expose. The parameters an LSTM must learn are the four matrix sets $\{W^{(\ast)}, U^{(\ast)}\}$ with $\ast \in \{i, f, o, c\}$, trained by the same backpropagation as last lecture.

$\sigma$ is the sigmoid (all three gates output values in 0–1) and $\circ$ is the element-wise (Hadamard) product. The official notes read these equations as five stages:

- **New memory generation**: $\tilde{c}_t$ consolidates the new word $x_t$ with the past hidden state $h_{t-1}$ into a summary of the new word in light of the contextual past.
- **Input gate** $i_t$: the new-memory stage never checks whether the new word is worth keeping — that is exactly the input gate's job: it looks at $x_t$ and $h_{t-1}$, decides whether the input deserves preservation, and gates the new memory accordingly.
- **Forget gate** $f_t$: it ignores the new word and instead assesses whether the **past** memory cell $c_{t-1}$ remains useful for computing the current memory.
- **Final memory generation**: it forgets the old cell per $f_t$ and admits the new memory per $i_t$, then sums the two to produce $c_t$.
- **Output/exposure gate** $o_t$: the gate absent from GRUs; it separates "what the cell stores" from "what the hidden state exposes" — the hidden state feeds every gate of the LSTM, so $c_t$ need not be revealed wholesale; $o_t$ decides which parts of $\tanh(c_t)$ enter $h_t$.

What the cell does under the four extreme gate settings ($\circ$ is the element-wise product, read per dimension):

| Gate setting | Cell behavior |
| --- | --- |
| $f_t = 1, i_t = 0$ | $c_t = c_{t-1}$: preserved as is |
| $f_t = 0, i_t = 1$ | $c_t = \tilde{c}_t$: fully rewritten with the new memory |
| $f_t = 1, i_t = 1$ | $c_t = c_{t-1} + \tilde{c}_t$: accumulate |
| $f_t = 0, i_t = 0$ | $c_t = 0$: wiped clean |

Why does this cure vanishing gradients? The secret is the **plus sign** in the $c_t$ update: the cell state is updated additively, not rewritten by a matrix at every step. If for some cell dimension the forget gate is $f_t = 1$ and the input gate is $i_t = 0$, then along that dimension $c_t = c_{t-1}$ — the information is **preserved indefinitely**; and the gradient flowing back through the additive path is multiplied element-wise by $f_t$, not by the same matrix over and over. A plain RNN must learn a $W^{(hh)}$ that happens to preserve information; the LSTM preserves it by default. In practice this buys about 100 timesteps rather than about 7. A scalar worked example: with $c_{t-1} = 2$, candidate memory $\tilde{c}_t = 1$, $f_t = 0.9$ and $i_t = 0.2$, we get $c_t = 0.9 \times 2 + 0.2 \times 1 = 2.0$; with $f_t = 1$ and $i_t = 0$, $c_t = c_{t-1} = 2$ exactly, untouched.

Now dissect the "+" from the gradient's point of view: in $c_t = f_t \circ c_{t-1} + i_t \circ \tilde{c}_t$, the partial derivative through the additive slot holding $c_{t-1}$ is exactly $\mathrm{diag}(f_t)$ — the gradient traveling back along the cell path is multiplied element-wise by $f_t$, so with gates near 1 there is no decay; the corresponding slot of a plain RNN multiplies by the whole matrix $W^{(hh)}$, which is precisely the $(\beta_W \beta_h)^{t-k}$ product computed above.

## The GRU: a two-gate simplification

The **Gated Recurrent Unit (GRU)** shares the LSTM's idea — more complex activation units give the RNN more persistent memory, making long-term dependencies easier to capture — in a leaner package. The equations (the official notes' version):

$$z_t = \sigma(W^{(z)} x_t + U^{(z)} h_{t-1})$$

$$r_t = \sigma(W^{(r)} x_t + U^{(r)} h_{t-1})$$

$$\tilde{h}_t = \tanh(r_t \circ U h_{t-1} + W x_t)$$

$$h_t = (1 - z_t) \circ \tilde{h}_t + z_t \circ h_{t-1}$$

The official notes' four-stage reading:

- **New memory generation**: $\tilde{h}_t$ consolidates the new input word $x_t$ with the past hidden state $h_{t-1}$ into a new memory.
- **Reset gate** $r_t$: it decides how important $h_{t-1}$ is for the new memory $\tilde{h}_t$; if the past is irrelevant, the reset gate can completely diminish it.
- **Update gate** $z_t$: it decides how much of $h_{t-1}$ is carried forward — with $z_t \approx 1$, $h_t$ almost copies $h_{t-1}$; with $z_t \approx 0$, the new memory $\tilde{h}_t$ takes over.
- **Hidden state**: $h_t$ finally blends old and new under the update gate's advice.

A numerical mini-example (computed): with $z_t = 0.7$, $h_{t-1} = 1$ and $\tilde{h}_t = 2$, we get $h_t = (1 - 0.7) \times 2 + 0.7 \times 1 = 1.3$ — seventy percent old, thirty percent new.

Against the LSTM: the GRU has no separate cell state (memory and hidden state are one) and no output gate, so it has fewer parameters and trains faster; the update $h_t = (1 - z_t) \circ \tilde{h}_t + z_t \circ h_{t-1}$ is likewise additive, so its gradient path is equally direct. The two perform comparably on many tasks, and the choice is often a matter of compute and taste; the official assignments and notes keep the LSTM as the workhorse. The gated parameters ($W$, $U$, and the matrices with the $(r)$ and $(z)$ superscripts) are trained by the same backpropagation procedure as before.

Count the sets of recurrent matrices to be learned (each set has an input-side $W$ and a recurrent-side $U$; counted): a plain RNN needs 2 ($W^{(hh)}$, $W^{(hx)}$), a GRU 3 (update gate, reset gate, new memory), an LSTM 4 ($i$, $f$, $o$, $c$). At equal dimensions the GRU spends 25% fewer recurrent parameters than the LSTM and 50% more than the plain RNN — persistent memory is not free.

As for why the LSTM's output gate disappears in the GRU: the LSTM uses the output gate to separate "what the cell stores" from "what the hidden state exposes"; the GRU simply makes the hidden state itself the memory — with nothing separated, no gate is needed for the separation. The two designs meet at the same place: both make the memory's update additive.

Gradient-wise, the GRU is isomorphic to the LSTM: in $h_t = (1 - z_t) \circ \tilde{h}_t + z_t \circ h_{t-1}$, the partial derivative through the additive slot holding $h_{t-1}$ is exactly $\mathrm{diag}(z_t)$ — with the update gate kept near 1, both information and gradient pass straight through.

| | LSTM | GRU |
| --- | --- | --- |
| Gates | input, forget, output (3) | update, reset (2) |
| Memory carrier | separate cell state $c_t$, additive update | the hidden state is the memory, blended update |
| Output gate | present: what the cell stores and what the hidden state exposes are separated | absent |
| Parameter count | larger | smaller, faster |
| Long-range retention | on the order of 100 steps | comparable to the LSTM |

## Bidirectional and multi-layer RNNs

### Bidirectional RNNs

The motivation (the official example): sentiment classification on "the movie was terribly exciting". A unidirectional RNN reading left-to-right has, at "terribly", a hidden state containing only the left context (the movie was) — where "terribly" would conventionally read as negative; it is the right neighbor "exciting" that flips it to positive. The **contextual representation** at position $t$ should see both sides.

Mechanism: two RNNs **with separate weights** — one reading from $x_1$ forward to $x_T$, the other reading from $x_T$ backward to $x_1$; the bidirectional RNN's hidden state at position $t$ is the concatenation $h_t = [\overrightarrow{h}_t; \overleftarrow{h}_t]$, which summarizes past and future around position $t$ and is what gets passed on to the rest of the network:

$$\overrightarrow{h}_t = f\left(\overrightarrow{W} x_t + \overrightarrow{V} \overrightarrow{h}_{t-1} + \overrightarrow{b}\right)$$

$$\overleftarrow{h}_t = f\left(\overleftarrow{W} x_t + \overleftarrow{V} \overleftarrow{h}_{t+1} + \overleftarrow{b}\right)$$

$$\hat{y}_t = g\left(U h_t + c\right) = g\left(U [\overrightarrow{h}_t; \overleftarrow{h}_t] + c\right)$$

The price is doubled memory and parameters (two sets of $W$, $V$, $b$). There is a precondition: **you must have access to the entire input sequence**. Hence bidirectional RNNs are **not applicable to language modeling** (at each step an LM sees only the left context); but for any kind of encoding — NER, question answering, the encoder of a translation system — use bidirectionality by default; the B in BERT stands for bidirectional.

A related remark (the notes06 phrasing): the "final hidden state" a bidirectional encoder hands the decoder is also the concatenation $[h^{(f)}; h^{(b)}]$ of the two directions — so the seq2seq encoder of this page's fifth section can be swapped to bidirectional wholesale, which is exactly official Extension IV below.

Which tasks can cash in on bidirectionality, one table (the single criterion: whether the full input is visible when step $t$ is computed):

| Task | Bidirectional? | Why |
| --- | --- | --- |
| language modeling | no | only left context exists while generating |
| POS tagging / NER | yes | whole sentence visible; labels consult the right neighbors |
| encoder of MT / QA | yes | the source sentence is fully visible (official Extension IV) |
| decoder of MT | no | autoregressive generation; the target's right side is unwritten |
| sentiment classification | yes | the whole sentence is visible |

### Multi-layer (stacked) RNNs

An RNN is already "deep" along the time dimension; it can be made deep along the layer dimension as well: stack $L$ RNN layers, where layer $i$ takes as its input, at each timestep, the hidden state of layer $i-1$ at the same timestep, while keeping its own recurrent weights along time:

$$\overrightarrow{h}_t^{(i)} = f\left(\overrightarrow{W}^{(i)} h_t^{(i-1)} + \overrightarrow{V}^{(i)} \overrightarrow{h}_{t-1}^{(i)} + b^{(i)}\right)$$

$$\overleftarrow{h}_t^{(i)} = f\left(\overleftarrow{W}^{(i)} h_t^{(i-1)} + \overleftarrow{V}^{(i)} \overleftarrow{h}_{t+1}^{(i)} + b^{(i)}\right)$$

$$\hat{y}_t = g\left(U [\overrightarrow{h}_t^{(L)}; \overleftarrow{h}_t^{(L)}] + c\right)$$

Lower layers compute lower-level features, higher layers higher-level features. The empirical numbers (Britz et al. 2017, a massive NMT exploration): 2 to 4 layers is best for the encoder RNN, 4 for the decoder; 2 layers is often a lot better than 1, and 3 a little better than 2; going deeper (say 8 layers) needs skip/dense connections to train at all. High-performing RNNs are usually multi-layer, though nowhere near as deep as convolutional or feed-forward networks; by the Transformer era, 12 to 24 layers is the norm for that family.

Bidirectionality and depth stack into the "deep bidirectional RNN" of the official notes' figure: layer one reads the word vectors; each higher layer, at each timestep, receives three inputs — the same layer's previous hidden state, plus the leftward and rightward hidden states of the layer below at the same position; the top layer's left/right hidden states are concatenated and handed to the output layer.

## Seq2Seq: the encoder-decoder as a conditional language model

### From statistical to neural translation

Machine translation (MT) maps a sentence $x$ in one language (the source) to a sentence $y$ in another (the target). The official slides open with the Rousseau example: French "L'homme est né libre, et partout il est dans les fers" → English "Man is born free, but everywhere he is in chains".

A whole class of NLP tasks has **sequential output** of varying length: translation (source sentence to target sentence), conversation (utterance to response), summarization (long text to short text). In the statistical machine translation (SMT) era, translation was split by Bayes' rule into two separately trained components: the **translation model** $P(x \mid y)$, modeling how to translate faithfully (fidelity), learned from parallel data; and the **language model** $P(y)$, modeling how to write well (fluency), learned from monolingual data:

$$\underset{y}{\arg\max}\; P(y \mid x) = \underset{y}{\arg\max}\; P(x \mid y)\, P(y)$$

Word-based SMT could not even get word order right; phrase-based SMT, the mainstream before seq2seq, handled more complex syntax, but the systems were extraordinarily complex — hundreds of details, heavy feature engineering, phrase tables maintained per language pair, and long-range dependencies still out of reach. **Neural machine translation (NMT)** replaces the whole pipeline with **a single end-to-end neural network**: better use of context, more fluent output, better exploitation of phrase similarities; no subcomponents to tune separately, and the same method for every language pair. The first seq2seq paper appeared in 2014, Google Translate switched from SMT to NMT in 2016, and by 2018 everyone had followed — SMT systems built by hundreds of engineers over many years were surpassed by networks trained by a small team in months, which the official material calls the first big success story of deep-learning NLP. The price: NMT is less interpretable and less controllable (no easy way to impose rules — a safety concern).

The two generations side by side (the official slides' framing):

| | Pros | Cons |
| --- | --- | --- |
| NMT | more fluent; better use of context and phrase similarities; a single end-to-end network; no feature engineering, one method for all language pairs | less interpretable, hard to debug; rules and red lines are hard to impose (safety concerns) |
| SMT | interpretable, controllable, rules can be plugged in | hundreds of subcomponents to tune separately; feature engineering and phrase tables maintained per language pair |

### The encoder and the decoder

The **sequence-to-sequence (seq2seq)** framework (Sutskever et al. 2014, first published for English-French translation) is made of two RNNs, hence the name **encoder-decoder model**. The **encoder** reads the whole input sequence and compresses it into a **fixed-size context vector** — the encoder's final hidden state; the **decoder** takes that vector as a seed: it initializes its hidden state from it and then generates the output sequence step by step, like a language model.

To be precise: a seq2seq model is a **conditional language model**. A language model, because the decoder predicts the next word of the target sentence at each position; conditional, because the prediction is also conditioned on the source sentence $x$:

$$P(y_1, \dots, y_m \mid x) = \prod_{i=1}^{m} P\left(y_i \mid y_1, \dots, y_{i-1}, x\right)$$

The training objective is the average log-likelihood over the parallel corpus (the official notes' Equation 26) — the per-step cross-entropies of every sentence, summed and averaged:

$$\max_{\theta}\; \frac{1}{N} \sum_{n=1}^{N} \log p_\theta\left(y^{(n)} \mid x^{(n)}\right)$$

The plainest version (the official notes' RNN translation model): the encoder is exactly the RNN of the previous lectures, reading the source sentence; the decoder has the same shape but reads no input word, relying only on its recurrence, and applies a softmax over the vocabulary at each step:

$$h_t = \phi(h_{t-1}, x_t) = f\left(W^{(hh)} h_{t-1} + W^{(hx)} x_t\right)$$

$$h_t = \phi(h_{t-1}) = f\left(W^{(hh)} h_{t-1}\right)$$

$$y_t = \mathrm{softmax}\left(W^{(S)} h_t\right)$$

Two further remarks from the official notes on the encoder side: compressing an arbitrary-length sequence into one fixed-size vector is intrinsically hard (especially for demanding tasks like translation), so the encoder is usually a **stacked LSTM** — multiple layers stacked for encoding capacity, whose top layer's final hidden state becomes the context vector $C$ handed to the decoder.

How generation starts and proceeds: the input ends with a special token (EOS), the decoder first receives a "start generating" signal (some versions use a START/GO token), runs one step, picks the first output word via the softmax, and then feeds **that very word back as the next step's input**, repeating — this is the test-time behavior. The official German-to-English example: il a m'entarté → he hit me with a pie; the notes' phrase pair Echt dicke Kiste → Awesome sauce. A full walkthrough (notes06): the four word vectors of "what is your name" are read **in reverse** by a stacked LSTM and encoded into a context vector — a vector-space representation of the notion of asking someone's name; it initializes the first layer of another stacked LSTM, which runs a step, applies a softmax, picks the first output word, and feeds it back, decoding "comment t'appelles tu" step by step. Under backpropagation, the encoder's weights learn to encode sentences into a better vector space, and the decoder's weights learn to generate grammatical sentences relevant to the context vector.

The decoder rollout as pseudocode (START/END are the boundary tokens; argmax can be replaced by sampling):

```text
h = encoder_final_state, w = START
while w != END:
    h = f(W_hh * h + W_hx * E[w])
    y_hat = softmax(W_s * h)
    w = argmax(y_hat)
```

Training and testing divide the labor cleanly: training uses a parallel corpus with cross-entropy on the predicted sequence (teacher forcing — the decoder consumes the true previous word from the corpus at each step), and the encoder and decoder are optimized **end-to-end as a single system**, learning a shared context-vector representation; at test time the decoder consumes its own previous output. How to search for a good output sequence at decoding time — greedy, beam search — and BLEU evaluation are the subject of the next lecture.

The conditional language model is likewise trained and inspected with per-step cross-entropy (computed): for instance, if the decoder gives the true words of a target sentence probabilities 0.3, 0.5, 0.2, 0.25 and 0.4 at five positions, the average cross-entropy is about 1.676 bits per word and the sentence perplexity is $2^{1.676} \approx 3.20$ — training is pushing it toward 1.

### Five official extensions, and "conditioning = bottleneck"

The plain RNN translation model is not strong enough; the official notes list five extensions (each later became an NMT standard):

- Extension I: give the encoder and decoder **separate RNN weights**, decoupling the two modules so each can be learned more accurately.
- Extension II: feed the decoder **three inputs** at each step — the previous hidden state (standard), the encoder's final hidden state $c$, and the previous predicted output word $y_{t-1}$, i.e., $h_t = \phi(h_{t-1}, c, y_{t-1})$.
- Extension III: **multi-layer stacked** RNNs — higher capacity (which of course demands a bigger corpus to feed it).
- Extension IV: **bidirectional encoders**.
- Extension V: **read the source sentence in reverse** — train on C B A → X Y instead of A B C → X Y: the intuition is that A is most likely to translate to X, and reversing the input puts them adjacent, which, given the vanishing-gradient reality, noticeably reduces the error rate on the output phrase.

Note that input and output lengths are unrelated: any-length input can go in and any-length output can come out. But seq2seq **loses effectiveness on very long inputs** — compressing an arbitrary-length sentence into one fixed-size vector is intrinsically hard (conditioning becomes the bottleneck, in the slides' words: "conditioning = bottleneck"); you will hit this wall yourself on long sentences in official Assignment 4, and it is precisely the target of next lecture's attention mechanism. Assignment tie-in: the skeleton of official Assignment 4 (the on-site item "Assignment 3: machine translation") is exactly this page's encoder-decoder, plus a character-level encoder and a char-CNN decoder for unknown words — the worksheet version of the hybrid models in this page's final section.

A first look at next lecture's target, with the official notes' observation: hearing "the ball is on the field", you do not assign the same importance to all six words — ball, on, and field are what matter; likewise, the first words of a translation mostly correspond to the beginning of the source, the last words to the end. Letting the decoder look back at all encoder hidden states at every step and take a relevance-weighted pick — that is the attention mechanism, replacing "compress the whole sentence into one vector", after which translation quality no longer degrades on long sentences.

## Subword models: BPE and the open vocabulary

A large vocabulary makes the softmax cost linearly in vocabulary size; naively truncating the vocabulary maps every rare word to UNK, and proper nouns and numbers suffer most in translation. The official notes discuss three routes: speed up the softmax (NCE negative sampling, hierarchical softmax — see this site's word-vectors page; these only save training time, since at test time the full vocabulary is still needed); **copy mechanisms** (pointer networks: an attention distribution points into the source text and copies from it, Gulcehre et al. 2016; Google's GNMT comments that the approach is unreliable at scale, and that transliteration is sometimes more appropriate than copying); and the mainstream third route — **cut the unit smaller: subword models**.

**Byte Pair Encoding (BPE; Sennrich et al. 2016)** was originally a compression algorithm, repurposed by the authors as a tokenization algorithm: start from characters, and in each round merge the **most frequent adjacent pair** in the corpus into a new unit, repeating until the vocabulary reaches a threshold. From then on any word — including words unseen at test time — is representable as a sequence of subword units: **open-vocabulary** translation. The official example (corpus: low ×5, lower ×2, newest ×6, widest ×3):

| Round | Most frequent pair selected | Count | New unit |
| --- | --- | --- | --- |
| 1 | (e, s) | 9 | es |
| 2 | (es, t) | 9 | est |

Count them (computed, not eyeballed): each occurrence of newest (n e w e s t) and widest (w i d e s t) contains one adjacent pair (e, s), totaling 6 + 3 = 9 — round one merges them into es; after that, es sits next to t also 9 times, and round two merges them into est. The pair (s, t) is tied at 9 as well; ties are broken by an implementation-defined order, and the official figure picks (e, s). Real implementations also append an end-of-word marker (newest is written as n e w e s t followed by an end-of-word symbol), and vocabularies can be built separately or jointly for training and test; the system that trained a Bahdanau-style seq2seq directly on this segmentation took top places at WMT 2016.

| Pair | low (×5) | lower (×2) | newest (×6) | widest (×3) | Total |
| --- | --- | --- | --- | --- | --- |
| (e, s) | 0 | 0 | 6 | 3 | 9 |
| (s, t) | 0 | 0 | 6 | 3 | 9 |
| (w, e) | 0 | 2 | 6 | 0 | 8 |
| (l, o) | 5 | 2 | 0 | 0 | 7 |
| (o, w) | 5 | 2 | 0 | 0 | 7 |

Keep merging: once es and est enter the vocabulary, newest splits into n-e-w-est and widest into w-i-d-est; next in line for most frequent are (l, o) and (o, w) from low and lower (5 + 2 = 7 each). BPE thus welds "frequent character pairs → frequent subwords → frequent words" into the vocabulary layer by layer, with the size controlled by the number of merge rounds (a threshold). The official notes' other section gives the scale of the payoff: shrinking the effective output vocabulary from 500K to 30K–50K saves about 10× in softmax cost — subword segmentation is precisely the mainstream way to build such a small-but-universal vocabulary.

Other approaches in the same direction (from the official notes): **character-based models** (Ling et al. 2015: store no word embedding; feed the word's character embeddings through a biLSTM and compose the word vector from the final forward/backward states by an affine transform, $e_w = W_f H_f + W_b H_b + b$; CNN character models come in lecture 13); **hybrid word-character NMT** (Luong et al. 2016): keep word-level translation as the backbone, learn character-level LSTM representations for rare source words, and run a separate character-level decoder that recovers the correct surface form whenever the word-level decoder outputs UNK — faster and easier to train than fully character-level models, while never producing an unknown word. Assignment tie-in: official Assignment 4's encoder-decoder is precisely such a character-plus-word hybrid.

## Summary

The takeaways of this lecture:

- Vanishing/exploding gradients come from multiplying the same $W$ over and over: in the linear case, a matrix power, scaling each eigendirection by a power of its eigenvalue; clipping cures explosions, vanishing needs an architectural change.
- The LSTM keeps a separate cell state and three gates (input, forget, output): the additive update $c_t = f_t \circ c_{t-1} + i_t \circ \tilde{c}_t$ preserves the gradient, stretching memory from about 7 steps to about 100.
- The GRU simplifies to two gates (update and reset): no separate cell, no output gate, fewer parameters, and quality comparable to the LSTM.
- A bidirectional RNN concatenates hidden states from both directions but requires the whole sentence — not applicable to language modeling or autoregressive decoding; multi-layer RNNs typically use 2–4 layers.
- seq2seq = encoder (compress the source into a context vector) + decoder (a conditional language model), trained end-to-end on the average log-likelihood of a parallel corpus.
- On long sentences "conditioning is the bottleneck" — one fixed vector cannot carry a whole sentence, which is exactly what next lecture's attention targets.
- BPE builds a subword vocabulary by frequency-based merging, giving an open vocabulary; character-level and hybrid models back up the unknown words.
- Assignment tie-in: official Assignment 4 (machine translation) has you build this page's encoder-decoder by hand and deal with unknown words — its character-level and subword pieces come from this page's final section.

## Further reading

- Hochreiter & Schmidhuber: [Long Short-Term Memory](https://www.bioinf.jku.at/publications/older/2604.pdf) (1997, the original LSTM paper).
- Gers, Schmidhuber & Cummins: [Learning to Forget](https://dl.acm.org/doi/10.1162/089976600300015015) (2000, the forget gate).
- Olah: [Understanding LSTM Networks](http://colah.github.io/posts/2015-08-Understanding-LSTMs/) (the source of this lecture's LSTM pictures).
- Sutskever et al.: [Sequence to Sequence Learning with Neural Networks](https://arxiv.org/pdf/1409.3215.pdf) (the original seq2seq paper).
- Cho et al.: [Learning Phrase Representations using RNN Encoder-Decoder](https://arxiv.org/pdf/1406.1078.pdf) (the paper that introduced the GRU).
- Sennrich et al.: [Neural Machine Translation of Rare Words with Subword Units](https://arxiv.org/pdf/1508.07909.pdf) (BPE for NMT).
- Luong & Manning: [Achieving Open Vocabulary Neural Machine Translation with Hybrid Word-Character Models](https://arxiv.org/pdf/1604.00788.pdf) (hybrid word-character models).
- Britz et al.: [Massive Exploration of Neural Machine Translation Architectures](https://arxiv.org/pdf/1703.03906.pdf) (the big sweep over layers and hyperparameters).
