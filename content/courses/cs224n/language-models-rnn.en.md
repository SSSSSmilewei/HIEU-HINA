# Language Models and Recurrent Neural Networks

> This page follows the official Stanford CS224n course notes (2019 Note 5, Language Models, RNN, GRU and LSTM, first half: language models and RNNs) and the Winter 2023 Lecture 5 slides, Language Models and Recurrent Neural Networks (© the Stanford CS224n course staff). The Chinese translation was machine-assisted and human-revised; technical terms, formulas and code correspond paragraph by paragraph. The English original is authoritative. This unofficial translation is for internal, non-commercial study only.

## Language modeling: predicting the distribution of the next word

Language modeling is the task of predicting what comes next: given a sequence of words $w_1, \dots, w_t$, compute the probability distribution of the next word over the vocabulary, $P(w_{t+1} \mid w_1, \dots, w_t)$, where $w_{t+1}$ can be any word in the vocabulary $V$. A system that does this is a **language model (LM)**. The official slides call it the most important concept of the course — the concept that leads to GPT-3 and ChatGPT. The running example: "the students opened their ___", where plausible answers include books, laptops, exams, and minds, and the model assigns a probability to every candidate.

In parametric notation: a language model is a family of conditional distributions $P(w_{t+1} \mid w_1, \dots, w_t; \theta)$, with the output usually written as a vector $\hat{y}^{(t)} \in \mathbb{R}^{|V|}$ — each component being the probability that the next word is that word. This lecture covers the non-neural n-gram realization first, then the neural ones (fixed window, RNN); the training procedure and the evaluation metric apply to both.

Equivalently, a language model is a system that assigns a probability to a piece of text. The probability of a whole sequence factorizes, by the chain rule of probability, into next-word predictions step by step:

$$P(w_1, \dots, w_m) = \prod_{i=1}^{m} P(w_i \mid w_1, \dots, w_{i-1})$$

The official notes also give this chain's "practical approximation": the further along the sequence, the longer the conditioning history — unmanageable to store and compute — so we condition only on the previous n words, which is exactly where n-gram models come from. This is also how language models sit inside speech and translation systems: judging which of the candidate transcriptions or translations sounds like language. The notes' little translation example: for one phrase, generate the candidates {I have, I had, I has, me have, me had}, score them one by one, and pick the most English-sounding one.

$$P(w_1, \dots, w_m) = \prod_{i=1}^{m} P(w_i \mid w_1, \dots, w_{i-1}) \approx \prod_{i=1}^{m} P(w_i \mid w_{i-n}, \dots, w_{i-1})$$

Why care? Language modeling is a subcomponent of many NLP tasks, above all those that generate text or estimate the probability of text: predictive typing, speech recognition, handwriting recognition, spelling and grammar correction, authorship identification, machine translation, summarization, dialogue, and so on — you use language models every day (input-method suggestions are a small LM). In machine translation the LM scores candidate word sequences: among candidates for the same meaning, "the cat is small" should score higher than "small the is cat", and "walking home after school" higher than "walking house after school" — the LM decides which word ordering sounds like language. Since 2018 nearly everything in NLP has been rebuilt on top of language modeling: GPT-3 is an LM.

## n-gram language models: counting, sparsity, and smoothing

### The Markov assumption and estimating probabilities by counting

Before deep learning, the standard way to learn a language model was the **n-gram language model**. An n-gram is a chunk of n consecutive words: for "the students opened their", the unigrams are the, students, opened, their; the bigrams are the students, students opened, opened their; the trigrams are the students opened, students opened their; the four-gram is the students opened their. The idea: collect statistics about how frequent different n-grams are in some large corpus, and use these counts to predict the next word.

Modeling the entire history $w_1, \dots, w_t$ directly is too expensive, so we first make a **Markov assumption**: the next word depends only on the preceding n−1 words. Each conditional probability is then approximated by a count ratio — "the number of times the n-gram occurred, divided by the number of times the (n−1)-gram occurred": 

$$p(w_2 \mid w_1) = \frac{\mathrm{count}(w_1, w_2)}{\mathrm{count}(w_1)}$$

$$p(w_3 \mid w_1, w_2) = \frac{\mathrm{count}(w_1, w_2, w_3)}{\mathrm{count}(w_1, w_2)}$$

Worked example (the official 4-gram case): "as the proctor started the clock, the students opened their ___". The window keeps only the last four words and discards the proctor context. Suppose the corpus statistics are: the trigram "students opened their" occurred 1000 times, of which "students opened their books" occurred 400 times and "students opened their exams" 100 times. Then $P(\text{books} \mid \text{students opened their}) = 400/1000 = 0.4$ and $P(\text{exams} \mid \cdots) = 100/1000 = 0.1$. But had the window been large enough to include the proctor, the model might have favored exams — with too short a window, the decisive evidence gets thrown away.

### Sparsity problems: smoothing and backoff

The fatal weakness of counting is **sparsity**, which the official notes split into two problems. Sparsity problem 1 sits in the numerator: if the four-word sequence "students opened their w" never occurred in the corpus, then $P(w \mid \cdots) = 0$ for every $w$ — "unseen" should not mean "impossible". A (partial) solution is **smoothing**: add a small $\delta > 0$ to the count of every word in the vocabulary; the classic **Laplace add-one smoothing** takes $\delta = 1$, and **interpolation** methods blend the probabilities of several n-gram orders with weights, in the same spirit.

Smoothing in concrete arithmetic (Laplace add-one): $p_{\text{add-1}}(w_2 \mid w_1) = \frac{\mathrm{count}(w_1, w_2) + 1}{\mathrm{count}(w_1) + |V|}$. A worked example (computed, not eyeballed): with $\mathrm{count}(\text{the, cat}) = 3$, $\mathrm{count}(\text{the}) = 1000$ and $|V| = 10000$, the maximum-likelihood estimate gives $3/1000 = 0.003$ while add-one smoothing gives $4/11000 \approx 0.00036$ — roughly 8 times the probability mass is spread over words never seen, at the price of pushing down every word that was seen.

Sparsity problem 2 sits in the denominator: if the trigram "students opened their" never occurred at all, the denominator is 0 and no conditional probability can be computed for any $w$. A (partial) solution is **backoff**: fall back to a shorter history, e.g., conditioning only on "opened their". Two further cautions: increasing n makes both sparsity problems worse, and there is a **storage problem** — the model must store the counts of all n-grams seen in the corpus, so growing n or the corpus grows the model. In practice, typically $n \le 5$.

How sparse is sparse? Count it (take $|V| = 50000$; computed): the bigram count table has $50000^2 = 2.5 \times 10^9$ cells and the trigram table $50000^3 = 1.25 \times 10^{14}$; the Reuters corpus has only 1.7 million words, so even if every word opened a brand-new trigram, only $1.7 \times 10^6$ cells would ever be touched — a coverage ratio on the order of $10^{-8}$. The overwhelming majority of cells are never visited once.

### A sense of scale: a Reuters trigram model, and generation by sampling

For a sense of scale: on a 1.7-million-word Reuters news corpus, a trigram language model can be built on a laptop in a few seconds. For the prefix "today the", the model's next-word distribution is roughly: company 0.153, bank 0.153, price 0.077, italian 0.039, emirate 0.039, and so on. It looks reasonable, but there is not much granularity — the probability mass concentrates on a few frequent words, the other face of sparsity.

| Prefix (condition) | Next-word distribution (excerpt) |
| --- | --- |
| today the | company 0.153, bank 0.153, price 0.077, italian 0.039, emirate 0.039 |
| today the price | of 0.308, for 0.050, it 0.046, to 0.046, is 0.031 |
| today the price of | the 0.072, 18 0.043, oil 0.043, its 0.036, gold 0.018 |

A language model can also be run the other way, as a generator: **generating text**. Sample a word from the current prefix's distribution, append it, re-condition on the new prefix, and repeat. Following "today the", the official slides sample "price" (0.077), "of" (0.308), "gold" (0.018), and then continue into a whole passage:

> today the price of gold per ton , while production of shoe lasts and shoe industry , the bank intervened just after it considered and rejected an imf demand to rebuild depleted european stocks , sept 30 end primary 76 cts a share .

The official verdict: "surprisingly grammatical … but incoherent." Conditioning on three words at a time cannot produce coherent prose; to model language well we need to consider more than three words at a time. But increasing n worsens the sparsity problem and increases the model size — this dilemma is exactly what pushed language modeling toward neural networks.

## Neural language models: the fixed-window attempt

The "curse of dimensionality" of counting was first tackled head-on by Bengio et al. (2000/2003) in A Neural Probabilistic Language Model — the first large-scale deep-learning model for NLP: it learns a distributed representation of words together with a probability function for word sequences expressed in terms of those representations. The input is the concatenation of the previous n word vectors, $e = [e^{(1)}; e^{(2)}; e^{(3)}; e^{(4)}]$; a nonlinear hidden layer computes $h = f(We + b_1)$; and a softmax over the vocabulary produces $\hat{y} = \mathrm{softmax}(Uh + b_2)$. The official notes' full form (their Equation 4) also includes a bypass from the inputs straight to the outputs:

$$\hat{y} = \mathrm{softmax}\left(W^{(2)} \tanh(W^{(1)} x + b^{(1)}) + W^{(3)} x + b^{(3)}\right)$$

Per the official notes' annotation of these equations: $W^{(1)}$ is applied to the input word vectors, $W^{(2)}$ to the hidden layer, and $W^{(3)}$ is the bypass taking the word vectors straight to the outputs (the dashed arrows in the original figure) — the input word vectors are used by both the hidden layer and the output layer, which is what "learning distributed representations and a probability function jointly" means.

The improvements over n-grams: no sparsity problem (similar contexts share statistical strength through the word vectors), and no need to store all observed n-grams. The remaining problems still bite: the fixed window is too small; enlarging the window enlarges $W$; the window can never be large enough; and $x^{(1)}$ and $x^{(2)}$ are multiplied by completely different weights in $W$ — there is no symmetry in how the inputs are processed. We need a neural architecture that can process any-length input.

## Recurrent neural networks: the same weights, applied over and over

The core idea of a **recurrent neural network (RNN)** is a single sentence: **apply the same weights $W$ repeatedly**. At each timestep $t$, the hidden state $h_t$ is determined by two inputs — the previous hidden state $h_{t-1}$ (multiplied by the recurrent weights $W^{(hh)}$) and the current input $x_t$ (multiplied by the input weights $W^{(hx)}$) — passed through a nonlinearity; the output layer then maps $h_t$ through $W^{(S)}$ to a softmax over the vocabulary:

$$h_t = \sigma\left(W^{(hh)} h_{t-1} + W^{(hx)} x_t\right)$$

$$\hat{y}_t = \mathrm{softmax}\left(W^{(S)} h_t\right)$$

The dimensions (following the official notes): the input $x_t \in \mathbb{R}^d$ is the word vector at step $t$; $W^{(hx)} \in \mathbb{R}^{D_h \times d}$; $W^{(hh)} \in \mathbb{R}^{D_h \times D_h}$; $h_{t-1} \in \mathbb{R}^{D_h}$, with $h_0 \in \mathbb{R}^{D_h}$ an initialization vector; $W^{(S)} \in \mathbb{R}^{|V| \times D_h}$ and $\hat{y} \in \mathbb{R}^{|V|}$. The point is that $W^{(hh)}$ and $W^{(hx)}$ are **shared** across every timestep, so the number of parameters is independent of the input length — and unlike an n-gram model, the model size does not grow with the corpus (with a 1000-unit hidden layer, $W^{(hh)}$ is a 1000×1000 matrix however large the corpus is); at run time the cost scales with the sentence length, a k-word sentence keeping k hidden states.

In the RNN language-model picture (the official notes' Figure 5): the one-hot $x_t$ first goes through an embedding layer $E$ to become $e^{(t)}$; the hidden state starts from $h_0$ and runs to the end of the sentence, with a softmax over the vocabulary at every position. The whole input can now be far longer than a fixed window's 4–5 words. The official figure uses slightly different symbols — $W^{(hh)}$ as $W_h$, $W^{(hx)}$ as $W_e$, $W^{(S)}$ as $U$ — the same thing.

A numerical mini-example of the recurrent forward pass (computed): take a scalar hidden state, $h_t = \tanh(0.5\, h_{t-1} + x_t)$, with $h_0 = 0$ and inputs $x_1 = 1$, $x_2 = 0$. Then $h_1 = \tanh(1) \approx 0.7616$, and $h_2 = \tanh(0.5 \times 0.7616) \approx 0.3634$. This two-line example makes two points: on the step where $x_2 = 0$, the hidden state still carries the warmth of $x_1$ — that is what "recurrence" buys; and the signal weakens at every step — the forward shadow of vanishing gradients.

- Pros: it can process any-length input; the model size does not grow with longer input; the computation at step $t$ can (in theory) use information from many steps back; the same weights are applied at every timestep, so inputs are processed symmetrically.
- Cons: the recurrent computation is sequential and cannot be parallelized, so training is slow; and in practice it is difficult to access information from many steps back — the vanishing and exploding gradient problems, discussed below.

| | n-gram LM | Fixed-window neural LM | RNN LM |
| --- | --- | --- | --- |
| Context window | $n-1$ words, in practice $n \le 5$ | a small fixed window | unbounded in principle |
| Model size | stores all n-gram counts; grows with the corpus | $W$ grows with the window | fixed, independent of input length |
| Sparsity | severe: unseen means probability 0 | none | none |
| Symmetry across positions | not applicable | completely different weights per position | the same weights at every step |
| Main weakness | small window, huge storage | small window, growing $W$ | sequential and slow; long-range dependencies hard to learn |

Do not equate RNNs with language models: an RNN is a family of architectures that take sequential input of any length, apply the same weights at each step, and optionally produce outputs at each step; language modeling is only one of their uses. Other classic uses: **sequence tagging** (part-of-speech tagging, named entity recognition — one label per step); **sentence classification** (e.g., sentiment — encode the sentence, then classify; the encoding can be the final hidden state, though usually better is the element-wise max or mean of all the hidden states); **encoder modules** (encoding a question or a source sentence inside a larger system, e.g., for QA or machine translation). There is also the **conditional language model**: feed some other signal (say, speech features) into an RNN-LM as the condition for generation — the seed of next lecture's Seq2Seq.

The official slides sketch a prototype of the conditional LM: in speech recognition, the acoustic signal proposes candidates, and an RNN-LM continues generating under "text history + acoustic condition" — audio in, "what's the weather" out. The language model now conditions not only on previous words but on another modality; replace "the other modality" with "an encoding of the source sentence", and you get next lecture's seq2seq.

## Training an RNN LM: cross-entropy, teacher forcing, and perplexity

Training: feed a big corpus (a sequence of words) into the RNN-LM; at every position $t$ compute the output distribution $\hat{y}^{(t)}$ — the model's prediction of the next word given everything so far. The loss at each position is the **cross-entropy** between the predicted distribution and the true next word (a one-hot vector $y^{(t)}$):

$$J^{(t)}(\theta) = -\sum_{j=1}^{|V|} y_{t,j} \log \hat{y}_{t,j}$$

$$J = \frac{1}{T} \sum_{t=1}^{T} J^{(t)}(\theta) = -\frac{1}{T} \sum_{t=1}^{T} \sum_{j=1}^{|V|} y_{t,j} \log \hat{y}_{t,j}$$

Position by position (corpus: the students opened their exams …): the loss at step 1 is the negative log-probability the model assigns to "students", step 2 to "opened", step 3 to "their", step 4 to "exams", and so on. When $y^{(t)}$ is one-hot, $J^{(t)} = -\log \hat{y}^{(t)}$ is exactly the negative log-probability of the true word. Note that during training the input at every position is the **true** word from the corpus, not the model's own sample — this is **teacher forcing**; the per-step losses add up to the sentence loss. Computing loss and gradients over the entire corpus at once is hopeless memory-wise, so in practice we follow stochastic gradient descent: treat a sentence (really a batch of sentences) as a minibatch, compute the loss and gradients, update, and move to the next batch.

A sentence-level loss example (computed): if the model gives the four true words of the students opened their exams probabilities 0.4, 0.3, 0.2 and 0.1, the per-word information is 1.322, 1.737, 2.322 and 3.322 bits, the sentence average is $J \approx 2.176$ bits per word, and the perplexity is $\mathrm{PPL} = 2^{2.176} \approx 4.52$ — training is exactly the business of pushing this number down.

### Perplexity: the standard metric for language models

The standard evaluation metric for language models is **perplexity (PPL)**: the inverse probability of the test corpus, normalized by the number of words. It links directly to the loss above — it equals 2 to the power of the per-word cross-entropy (the official notes' Equation 9):

$$\mathrm{PPL} = 2^{J}$$

$$\mathrm{PPL} = \left(\prod_{t=1}^{T} \frac{1}{P(w_t \mid w_1, \dots, w_{t-1})}\right)^{1/T}$$

Watch the base of the logarithm: when the log in $J$ is base 2 (bits), $\mathrm{PPL} = 2^{J}$; with natural logs the same relation reads $\mathrm{PPL} = e^{J}$. Intuition: perplexity can be read as "how many equally likely candidates the model hesitates among at each position", and lower is better. Example 1: if the model always gives the true word probability 0.4, the per-word cross-entropy is $-\log_2 0.4 \approx 1.322$ bits and $\mathrm{PPL} = 2^{1.322} = 2.5 = 1/0.4$. Example 2 (following the Reuters sampling chain above): with predicted probabilities 0.077, 0.308 and 0.018 at three positions, the per-word information is about 3.699, 1.699 and 5.796 bits, the average $J \approx 3.731$ bits per word, and $\mathrm{PPL} = 2^{3.731} \approx 13.28$. Example 3: if the model spreads probability uniformly over $|V|$ words, $\mathrm{PPL} = |V|$ — a uniform model knows nothing. Historically, RNNs pushed language-model perplexity well below n-grams (Facebook's billion-word experiments: from n-gram to increasingly complex RNNs, perplexity improves step by step).

The derivation from definition to $2^J$ fits in one line: $\mathrm{PPL} = \left(\prod_t 1/P(w_t \mid \cdots)\right)^{1/T} = 2^{\frac{1}{T} \sum_t \left(-\log_2 P(w_t \mid \cdots)\right)} = 2^{J}$ — "the geometric mean of inverse probabilities" and "2 to the average bits per word" are two readings of the same thing. The examples above, laid out in a table:

| Model behavior | Per-word cross-entropy $J$ | Perplexity |
| --- | --- | --- |
| always gives the true word 0.4 | 1.322 bits | 2.5 |
| the Reuters sampling chain (0.077 / 0.308 / 0.018) | 3.731 bits | 13.28 |
| uniform over $|V| = 50000$ | 15.61 bits | 50000 |

Run the same Reuters chain on natural logs as a cross-check (computed): $J_{\ln} \approx 2.586$ nats per word and $\mathrm{PPL} = e^{2.586} \approx 13.28$ — two roads to the same number as the bit convention.

### Generation by sampling: letting the RNN write

Exactly as with n-grams, an RNN language model generates text by repeated sampling (the slides' "generating rollouts"): start from the BOS token, at each step sample a word from $\hat{y}^{(t)}$, feed the sampled word as the next step's input, and repeat until an EOS token is sampled. The little example from the official slides:

| Step | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Input | BOS | my | favorite | season | is | spring |
| Sampled output | my | favorite | season | is | spring | EOS |

As pseudocode (BOS/EOS being the start- and end-of-sentence tokens):

```text
h = h_0, words = [BOS]
while True:
    y_hat = softmax(W_S * h)
    w = sample(y_hat)
    if w == EOS: break
    words.append(w)
    h = sigma(W_hh * h + W_hx * E[w])
```

Trained on any kind of text, it generates text in that style. The official slides show four for-fun examples: Obama speeches, Harry Potter, recipes, and paint-color names generated by a **character-level** RNN-LM (predicting the next character). These examples show both that an RNN-LM learns local grammar and style, and that long-range coherence is its weak spot — the subject of the next two sections.

Put training and generation side by side, and the source of each step's input differs — the point beginners most easily confuse:

| Phase | Source of each step's input | Purpose |
| --- | --- | --- |
| Training | the true previous word from the corpus (teacher forcing) | compute the loss, backpropagate |
| Generation / testing | the model's own previous output (sampling or argmax) | roll out generated text |

### A quick training toolkit: regularization, dropout, and engineering details

The official slides also open this lecture with a quick training toolkit. First, the shape of overfitting: as model "power" grows, training error keeps falling while test error falls and then rises — the classic view calls this "preventing overfitting"; the course's newer stance is that we want exactly such big models, and the goal is low training loss with good generalization, achieved by regularization. L2 regularization adds $\lambda \|\theta\|^2$ to the loss, keeping weights from growing large.

Second, **dropout** (Srivastava et al., 2012/2014): during training, randomly set each neuron's inputs to zero with probability $p$ (often 0.5); at test time, multiply the weights by $1 - p$ to compensate (usually the input layer is dropped only lightly, ~15%, or not at all). The intuition is preventing feature co-adaptation: no feature should be useful only in the presence of particular other features; in a single layer it is a middle ground between naive Bayes (feature weights set independently) and logistic regression (weights set in the context of all others), and it can also be read as a form of model bagging (an ensemble).

Third, engineering details. **Vectorization**: the same computation takes 639 µs as a Python for loop and 53.8 µs as one matrix product (the official slides' measurement, about 12× faster), with 1–2 orders of magnitude to gain on GPUs. **Parameter initialization**: weights should be small random values, not all zeros (zero matrices are symmetric and never specialize); hidden biases start at 0; Xavier initialization scales the variance with fan-in and fan-out. **Optimizers**: plain SGD often works fine but needs a hand-tuned learning rate (e.g., halved every k epochs); the convenient alternative is per-parameter adaptive optimizers — Adagrad (tends to stall early), RMSprop, Adam (a safe default, initial learning rate around 0.001), AdamW, NAdamW (friendlier to word vectors and to speed).

## Backpropagation through time (BPTT) and gradient clipping

### The gradient w.r.t. a repeated weight is a sum

The weight $W$ of an RNN appears once at every timestep. By the multivariable chain rule, **the gradient with respect to a repeated weight is the sum of the gradients with respect to each of its appearances**. The total error first sums over timesteps:

$$\frac{\partial E}{\partial W} = \sum_{t=1}^{T} \frac{\partial E_t}{\partial W}$$

Unroll the $T = 3$ computation graph explicitly: $J$ is computed from $\hat{y}_3$, which depends only on $h_3$; $h_3$ depends on $(h_2, x_3)$, $h_2$ on $(h_1, x_2)$, $h_1$ on $(h_0, x_1)$ — and $W$ appears once at each of the three steps:

$$J \leftarrow \hat{y}_3 \leftarrow h_3, \qquad h_3 \leftarrow (h_2, x_3), \qquad h_2 \leftarrow (h_1, x_2), \qquad h_1 \leftarrow (h_0, x_1)$$

So $\partial J / \partial W$ is the sum over three paths: the one-step path ($h_3 \to W$), the two-step path ($h_3 \to h_2 \to W$), and the three-step path ($h_3 \to h_2 \to h_1 \to W$). The longest of them contains products of the $\partial h_3 / \partial h_1$ kind — computed below.

Each timestep's error then expands by the chain rule across the whole path from the hidden state at step $k$ to the output at step $t$, summing over every earlier $k$:

$$\frac{\partial E_t}{\partial W} = \sum_{k=1}^{t} \frac{\partial E_t}{\partial y_t} \frac{\partial y_t}{\partial h_t} \frac{\partial h_t}{\partial h_k} \frac{\partial h_k}{\partial W}$$

The cross-step Jacobian $\partial h_t / \partial h_k$ is a **product** of the per-step Jacobians over the interval $[k, t]$ — the chain rule applied repeatedly through every hidden layer in between (with $h \in \mathbb{R}^{D_n}$, each factor is a Jacobian matrix):

$$\frac{\partial h_t}{\partial h_k} = \prod_{j=k+1}^{t} \frac{\partial h_j}{\partial h_{j-1}} = \prod_{j=k+1}^{t} W^{\top} \, \mathrm{diag}\left[f'(h_{j-1})\right]$$

Turn the product into numbers (reusing the scalar mini-example $h_t = \tanh(0.5\, h_{t-1} + x_t)$; computed): $f'(h) = 1 - h^2$, so $f'(h_1) = 1 - 0.7616^2 \approx 0.4200$ and $f'(h_2) = 1 - 0.3634^2 \approx 0.8679$; hence $\partial h_3 / \partial h_1 = (0.5 \times 0.4200) \times (0.5 \times 0.8679) \approx 0.091$ — merely two steps apart, and the gradient has already lost an order of magnitude. The longer the gap, the harder the fall — exactly the shape of the exponential bound in the next subsection.

Backpropagating from $i = t$ down to $0$ while summing gradients as you go — this algorithm is **backpropagation through time (BPTT)** (Werbos 1988, and others). In practice it is often **truncated** for efficiency: backprop only about 20 timesteps.

### Why the product vanishes, or explodes

Each factor's norm is bounded: $\|W\| \le \beta_W$ and $\|\mathrm{diag}[f'(h)]\| \le \beta_h$ (for the sigmoid nonlinearity the derivative norm is at most 1, and the tighter pointwise bound is $\sigma'(x) \le 0.25$). The cross-step Jacobian norm is thus pinched exponentially:

$$\left\| \frac{\partial h_j}{\partial h_{j-1}} \right\| \le \beta_W \beta_h$$

$$\left\| \frac{\partial h_t}{\partial h_k} \right\| \le \prod_{j=k+1}^{t} \left\| \frac{\partial h_j}{\partial h_{j-1}} \right\| \le \left(\beta_W \beta_h\right)^{t-k}$$

If $\beta_W \beta_h < 1$, then once $t - k$ is large, $(\beta_W \beta_h)^{t-k}$ dies exponentially — gradient signals from far away become inaudible, and the weights are effectively updated only with respect to near effects; if $\beta_W \beta_h > 1$, it explodes exponentially, and a single update can throw the parameters far off. A sense of magnitude (the table is computed, not eyeballed):

| Gap $t-k$ | Factor bound 0.9: $0.9^{\,t-k}$ | Factor bound 1.1: $1.1^{\,t-k}$ |
| --- | --- | --- |
| 10 | 0.3487 | 2.5937 |
| 20 | 0.1216 | 6.7275 |
| 50 | 0.0052 | 117.39 |

The official notes' paired sentences: sentence 1, "Jane walked into the room. John walked in too. Jane said hi to ___"; sentence 2 is the same with a long irrelevant narration stuffed in the middle. Both should predict John — the second person to appear, many steps back. In practice a plain RNN gets the short one right more often: during backpropagation the gradient contributions from early timesteps fade along the way, and in the long sentence the signal about John never arrives. An explosion (overflow, NaN) is loud — it shows up at runtime; **vanishing is silent** — you cannot tell "there is no such dependency in the data" apart from "the dependency exists but the model cannot capture it".

### Gradient clipping: the engineering fix for explosions

The fix for explosions is simple and effective: **gradient clipping** — a heuristic first introduced by Thomas Mikolov and analyzed systematically by Pascanu et al. (2013). If the gradient's norm exceeds a threshold, scale it back down: **the same direction, a smaller step**.

```text
g_hat = dE/dW
if norm(g_hat) >= threshold:
    g_hat = (threshold / norm(g_hat)) * g_hat
```

Worked example: gradient $g = (6, 8)$ with $\|g\| = 10$ and threshold 5. Since $10 \ge 5$, the scale factor is $5/10 = 0.5$, and after clipping $g = (3, 4)$ — norm exactly 5, direction identical to the original. The geometric intuition (Pascanu's error-surface picture): the error surface of a small RNN has high-curvature "walls"; without clipping, SGD hitting a wall gets bounced far across the surface (the solid trajectories), while clipping pulls the step back near the original gradient landscape (the dashed line). The official summary: **remembering to clip matters, but exploding gradients are the easy problem**; the hard one is vanishing — the hidden state of a plain RNN is constantly rewritten, and information cannot persist. The official notes offer two direct mitigations: initialize $W^{(hh)}$ as the identity matrix, and use ReLU instead of sigmoid (its derivative is 0 or 1, so gradients pass back unattenuated). The radical cure is to give the network a separate memory that is added to rather than overwritten — next lecture's LSTM.

Assignment tie-in: the encoder-decoder of the next page, and the training loop of official Assignment 4 (the on-site item "Assignment 3: machine translation"), use exactly this page's combination — teacher forcing with true previous words, per-step cross-entropy, per-batch backpropagation, and clipping against explosions. Only after BPTT and clipping are clear does the training curve in the assignment start to make sense — why it wobbles, and what to tune.

## Summary

The takeaways of this lecture:

- Language modeling is predicting the next word; the probability of a whole sequence factorizes by the chain rule into stepwise conditionals, and GPT-3 is nothing but a language model.
- The n-gram LM pairs the Markov assumption with count ratios; its sparsity (unseen means zero — softened by smoothing and backoff) and storage problems keep $n \le 5$ in practice.
- The fixed-window neural LM (Bengio 2003) kills sparsity but keeps a small window and asymmetric weights; the RNN's "same weights applied repeatedly" buys any-length input at a fixed parameter count.
- Training is per-step cross-entropy with teacher forcing, in sentence-level minibatches under SGD; evaluation is perplexity, $\mathrm{PPL} = 2^{J}$ — 2 to the average bits per word, lower is better.
- BPTT sums gradients over the repeated weight; the product of cross-step Jacobians is pinched by $(\beta_W \beta_h)^{t-k}$ — below 1 it vanishes, above 1 it explodes.
- Exploding is solved by gradient clipping (same direction, smaller step); vanishing demands an architectural change — a separate additive memory, which is next lecture's LSTM and the seed of deeper ideas (residuals, attention) beyond this page.

## Further reading

- Bengio et al.: [A Neural Probabilistic Language Model](https://www.jmlr.org/papers/volume3/bengio03a/bengio03a.pdf) (the founding paper of neural language models).
- Mikolov et al.: [Recurrent neural network based language model](https://www.fit.vutbr.cz/research/groups/speech/publi/2010/mikolov_interspeech2010_IS100722.pdf) (where the RNN-LM — and gradient clipping — began).
- Pascanu et al.: [On the difficulty of training Recurrent Neural Networks](http://proceedings.mlr.press/v28/pascanu13.pdf) (the systematic analysis of exploding/vanishing gradients and clipping).
- Karpathy: [The Unreasonable Effectiveness of Recurrent Neural Networks](https://karpathy.github.io/2015/05/21/rnn-effectiveness/) (the classic post on RNN-LM text generation).
- Jozefowicz et al.: [An Empirical Exploration of Recurrent Network Architectures](https://proceedings.mlr.press/v37/jozefowicz15.pdf) (an ablation over a hundred RNN cells — is LSTM or GRU better?).
- Jurafsky & Martin: [Speech and Language Processing, the n-gram language modeling chapter](https://web.stanford.edu/~jurafsky/slp3/3.pdf) (the corresponding chapter of the official textbook).
- Facebook AI: [Building an efficient neural language model over a billion words](https://research.fb.com/building-an-efficient-neural-language-model-over-a-billion-words/) (the source of the n-gram-to-RNN perplexity improvements).
