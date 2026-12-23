# Attention Mechanisms and Neural Machine Translation

> This page follows the official Stanford CS224n course notes (the 2019 Note VI, Neural Machine Translation, Seq2seq and Attention, and the Winter 2023 Lecture 6 slides, LSTM RNNs and Neural Machine Translation, © the Stanford CS224n course staff). The Chinese translation was machine-assisted and human-revised; formulas and code correspond paragraph by paragraph. The English original is authoritative. This unofficial translation is for internal, non-commercial study only.

## From rules to statistics to neurons: a short history of machine translation

Machine translation (MT) maps a sentence $x$ in a source language to a sentence $y$ in a target language, and it was one of the first NLP tasks handed to computers: research began in the early 1950s on machines less powerful than a high-school calculator, and the systems were essentially hand-written rules doing word substitution, which soon proved intractable. From the 1990s to the 2010s the mainstream was **statistical machine translation (SMT)**: learn a probabilistic model from data, and use Bayes' rule to split "find the best target sentence $y$ given the source sentence $x$" into two components learned separately:

$$P(y \mid x) \propto P(x \mid y)\, P(y)$$

The **translation model** $P(x \mid y)$ handles fidelity, learned from parallel data: what words and phrases of the source most plausibly translate to what. The **language model** $P(y)$ handles fluency, learned from monolingual data: what makes a good sentence of the target language. Naive word-based systems could not capture ordering differences between languages at all (where negation goes, subject versus verb); **phrase-based** systems handled more complex syntax, but long-distance dependencies remained hard. The engineering was also painful: the best systems had many separately designed subcomponents, heavy feature engineering to capture particular language phenomena, and phrase tables to compile and maintain — repeated for every language pair. The official slides leave a vivid failure sample: feeding the Chinese sentence about "600 Spaniards landing in Mexico in 1519 to conquer the Aztec empire and losing two thirds of their soldiers in the first clash" to translate.google.com in 2009 produced word-by-word substitution gibberish ("1519 600 Spaniards landed in Mexico, millions of people to conquer the Aztec empire, the first two-thirds of soldiers against their loss"), and the 2015 output was still broken.

**Neural machine translation (NMT)** replaces the pile of subcomponents with a single end-to-end trained network: the first seq2seq paper appeared in 2014, Google Translate switched from SMT to NMT in 2016, and by 2018 nearly everyone had followed. The official slides give word counts from the WMT evaluation campaign reports: in 2014 there were 0 neural systems; in 2016 the findings report mentions "RNN" 44 times (and those systems won); in 2019 "RNN" appears 7 times against 105 for "Transformer". Compared with SMT, NMT is more fluent and makes better use of context and phrase similarities; one network is optimized end-to-end, with no feature engineering and the same method for all language pairs; a system trained by a handful of engineers in months beat SMT systems maintained for years by hundreds — the first big success story of deep learning for NLP. The costs are real too: NMT is less interpretable, hard to debug, and hard to control with rules or safety constraints.

## seq2seq: the encoder-decoder framework

Before this lecture, our problems had a single output: an NER label for a word, the most likely next word given the past. Translation, conversation, and summarization instead require **sequential outputs of varying length**. The **sequence-to-sequence (seq2seq)** framework handles them with two recurrent neural networks: an **encoder** reads the input sequence and compresses it into a fixed-dimensional **context vector**, and a **decoder** uses that context vector as the seed from which it autoregressively generates the output sequence. That is why seq2seq models are also called encoder-decoder models. Beyond translation, summarization (long text to short text), dialogue (previous utterances to the next), parsing (text to a parse as a sequence), and code generation (natural language to a program) all fit the same frame

### The encoder: read the sentence, compress it into a vector

The encoder's job is to read an arbitrary-length input into a fixed-dimensional vector: a recurrent cell (usually an LSTM) reads the tokens one at a time, and the final hidden state becomes the context vector. Because compressing an arbitrary-length sequence into one fixed-size vector is genuinely hard (especially for a task like translation), practical encoders use **stacked LSTMs**: several LSTM layers stacked so that each layer's output sequence is the next layer's input, taking the top layer's final hidden state. Encoders also do something that looks strange at first: they **read the input in reverse**, on purpose. Reversed, the last thing the encoder sees corresponds, roughly, to the first thing the decoder must produce, which makes it easier for the decoder to get started: once the first few words are translated correctly, continuing to a correct sentence is much easier than constructing one from scratch. The original 2014 seq2seq paper already used this trick.

Dependencies in sentences run in both directions: a word may depend on words before or after it. A unidirectional encoder only has left context at each step, which is not enough for NMT, where the encoder must handle inputs regardless of dependency direction. **Bidirectional RNNs** fix this: two recurrent networks with separate weights traverse the sequence forward and backward, and the representation of the word at position $t$ is the concatenation of the two directional outputs $[\,o_t^{(f)},\ o_t^{(b)}\,]$; the final hidden state likewise becomes the concatenation $[\,h^{(f)},\ h^{(b)}\,]$. Note the prerequisite: bidirectional models need **access to the entire input sequence**. Language modeling, with only left context, cannot use them; for any encoding task, use them by default.

### The decoder: a language model seeded by the context vector

The decoder is another stacked LSTM, but it is used more like a language model. The key step is step zero: rather than a usual initialization, the hidden state of its first layer is **initialized directly with the encoder's context vector** — from then on the decoder "knows" the entire input. Generation starts by feeding a special start token (`<START>`; the literature also appends an `<EOS>` to the end of the input and the output), running the LSTM layers, and applying a softmax to the top layer's output to get the first word's distribution; the generated word is then fed back into the first layer, and the process repeats until `<EOS>`. During training the decoder receives the corpus's target sentence: the loss is the cross-entropy of the predictions at every position, minimized by gradient descent, and **the encoder and decoder are trained at the same time**, jointly learning one shared notion of the context vector. 

Written as a probabilistic model, the whole system directly computes

$$P(y_1, \ldots, y_m \mid x) = \prod_{i=1}^{m} P(y_i \mid y_1, \ldots, y_{i-1}, x)$$

In other words, NMT is a **conditional language model**: the decoder is a language model predicting the next word of the target sentence, and every prediction is conditioned on the source sentence $x$. Training needs a big parallel corpus; at inference time the decoder feeds its own output back in as the next input (unlike training, which feeds the ground truth), which is exactly the self-feeding loop of sampling from a language model.

### The bottleneck: one fixed-size vector cannot hold a sentence

There is no connection between input and output lengths — any length in, any length out — but the price is that **every bit of input information must squeeze through that one fixed-size context vector**. The official slides label this directly as "conditioning = bottleneck": the vector must hold the semantics of the whole sentence and carry all conditioning information for the decoder, so long sentences inevitably lose information. In practice, seq2seq without attention degrades markedly on long inputs — a consequence of the practical limits of LSTMs. The notes also cite the massive architecture exploration of Britz et al. 2017: 2 to 4 encoder layers and 4 decoder layers are best for NMT, with skip-connections needed to train deeper stacks — still nowhere near the depth of convolutional or feed-forward networks. 

## Attention

### Motivation: not every word deserves equal weight

When you hear "the ball is on the field," you do not assign equal importance to all six words — "ball," "on," and "field" are what matter. Bahdanau et al. noticed precisely the flaw of using the final RNN hidden state as the single context vector: different parts of the input matter to different degrees, and **different parts of the output care about different parts of the input** — in translation, the first output word is usually based on the first few input words, while the last one is mostly based on the last few. The **attention mechanism** fixes this by letting the decoder look back at the entire input sequence **at every decoding step**, deciding for itself which input words matter right now.

### Bahdanau attention: one context vector per decoding step

Let the input sentence be $x_1, \ldots, x_n$ and the target sentence $y_1, \ldots, y_m$. The encoder (a bi-LSTM, for instance) produces hidden vectors $h_1, \ldots, h_n$, each carrying a contextual representation of its word. The decoder computes its hidden states with the recurrence

$$s_i = f(s_{i-1}, y_{i-1}, c_i)$$

where $s_{i-1}$ is the previous hidden state, $y_{i-1}$ the previously generated word, and $c_i$ a **context vector that changes from step to step** — the essential difference from standard seq2seq, which has a single $C$ throughout. Building $c_i$ takes three steps. **First, scoring**: for each source hidden vector $h_j$ compute

$$e_{i,j} = a(s_{i-1}, h_j)$$

where $a$ can be any real-valued function, for instance a single-layer fully-connected network. **Second, normalization**: pass the scalar sequence $e_{i,1}, \ldots, e_{i,n}$ through a softmax to obtain the **attention vector** $\alpha_i = (\alpha_{i,1}, \ldots, \alpha_{i,n})$:

$$\alpha_{i,j} = \frac{\exp(e_{i,j})}{\sum_{k=1}^{n} \exp(e_{i,k})}$$

**Third, the weighted average**: sum the source hidden vectors weighted by the attention distribution to obtain the context vector

$$c_i = \sum_{j=1}^{n} \alpha_{i,j} h_j$$

The intuition: $c_i$ is the relevant context the decoder looks up from the source at step $i$ — a soft, relevance-weighted retrieval. Suppose the decoder is generating the word aligned with "pomme" (apple), and the scores over the four source positions are $e = (1.2,\ 0.4,\ 0.9,\ 3.4)$. The softmax gives $\alpha \approx (0.089,\ 0.040,\ 0.066,\ 0.805)$ — about 80% of the mass lands on the hidden vector of "pomme" itself, so $c_i$ is essentially the representation of that apple-in-context, with the other positions contributing only background.

### Three choices of scoring function: dot, bilinear, additive

How should the scoring function be chosen? Luong et al. organize the common options into three families. With $\bar{h}_i$ a decoder hidden state and $h_j$ an encoder hidden state:

$$\text{score}(\bar{h}_i, h_j) = \begin{cases} \bar{h}_i^{\top} h_j & \text{dot} \\ \bar{h}_i^{\top} W h_j & \text{general} \\ v_a^{\top} \tanh\!\left(W\,[\bar{h}_i; h_j]\right) & \text{concat} \end{cases}$$

The **dot** variant is the cheapest in parameters: with both sides the same dimensionality, score by a plain inner product — "relatedness without changing space." The **general** (bilinear) variant inserts a learnable matrix $W$, letting the two representations be linearly re-mixed before comparison. The **concat** (additive) variant feeds the concatenation through a fully-connected layer — Bahdanau's original $a$ was exactly such a small feed-forward network — the most flexible and the most expensive. After scoring, the pipeline is identical across the three: softmax, weighted average, and hand $c_i$ to the decoder. The best choice varies with task and scale, and the official notes stress that **there are lots of ways of doing attention**.

### Luong attention: global, local, and input feeding

Luong et al. offer two attention variants in the same framework. **Global attention**: first run a vanilla seq2seq, obtaining encoder hidden states $h_1, \ldots, h_n$ and decoder hidden states $\bar{h}_1, \ldots, \bar{h}_m$; for each $\bar{h}_i$, score against **all** encoder hidden states with the functions above, normalize and average the same way to get $c_i$, then combine $c_i$ with the decoder hidden state into an attentional output vector

$$\tilde{h}_i = f([\bar{h}_i, c_i])$$

($f$ is a nonlinear transform, a tanh layer in Luong's paper), and $\tilde{h}_i$ is used for the final word prediction. To improve **coverage** — no source words missed or translated twice — Luong also introduce **input feeding**: $\tilde{h}_i$ is fed back as the input of the decoder RNN at the next step, so each attention decision sees the history of all previous attention steps, in the same spirit as Bahdanau writing $c_i$ into the recurrence. **Local attention** is the compromise: the model first predicts an aligned position $p_i$ in the source, then computes attention only within a window centered on $p_i$ — this step costs a constant amount and does not blow up with sentence length, which suits long sentences and tight compute budgets.

### Attention as soft alignment

In the context of translation, attention can be read as **alignment**: Bahdanau et al. argue that the attention scores $\alpha_{i,j}$ at decoding step $i$ mark which source words align with target word $i$. Plotting the attention scores of a trained NMT system as a source-by-target alignment table shows the soft alignment the model has learned — practically the only interpretability NMT leaves you. The most direct payoff is **long sentences**: the longer the input, the more information a model with a single final representation loses, and Luong et al.'s long-sentence experiments confirm that attention-based models barely degrade. Attention keeps an information channel from every source position straight to the decoder, so the bottleneck is no longer the fixed-size vector.

## Decoding in NMT: from greedy to beam search

The model gives a conditional distribution $P(\bar{s} \mid s)$, but what we want is the most probable translation $\bar{s}^{*} = \arg\max_{\bar{s}} P(\bar{s} \mid s)$. The search space grows exponentially with output length, so **decoding** is itself a search problem. The official notes list four decoding strategies:

- **Exhaustive search**: compute the probability of every candidate sequence and take the maximum. It does not scale at all to long outputs — the space is exponential in input size, and this decoding problem is NP-complete.
- **Ancestral sampling**: at each step, sample $x_t \sim P(x_t \mid x_1, \ldots, x_{t-1})$ by the conditional probability. Efficient and asymptotically exact, but in practice it has low performance and high variance.
- **Greedy search**: at each step take the most probable token $x_t = \arg\max_{\tilde{x}_t} P(\tilde{x}_t \mid x_1, \ldots, x_{t-1})$. Efficient and natural, but it explores a tiny slice of the space, and one mistake at one step can wreck the rest of the sentence.
- **Beam search**: maintain $K$ candidates at every time step, expanding and pruning as you go.

### Beam search: keep the best K partial sequences

Concretely, maintain the set

$$H_t = \{(x_1^{1}, \ldots, x_t^{1}), \ldots, (x_1^{K}, \ldots, x_t^{K})\}$$

and build $H_{t+1}$ from $H_t$: extend each candidate by every one of the $|V|$ words, then keep the best $K$ of the results:

$$\tilde{H}_{t+1} = \bigcup_{k=1}^{K} H_{t+1}^{k}, \qquad H_{t+1}^{k} = \{(x_1^{k}, \ldots, x_t^{k}, v_1), \ldots, (x_1^{k}, \ldots, x_t^{k}, v_{|V|})\}$$

Whenever a beam entry ends with `<EOS>`, move it to a "finished" pool and stop expanding it; the beam keeps holding the $K$ best unfinished candidates. Larger $K$ gains precision, and as $K \to \infty$ beam search is asymptotically exact; since the improvement is not monotonic, one can simply pick a $K$ that balances performance against compute. Thanks to this trade-off, **beam search is the most commonly used decoding technique in NMT**. In pseudocode:

```
def beam_search(next_dist, K, max_len):
    beams = [(0.0, [START])]              # (sum of log-probs, tokens)
    finished = []                         # complete hypotheses
    while beams:
        candidates = []
        for logp, tokens in beams:
            if len(tokens) - 1 >= max_len:
                finished.append((logp, tokens + [END]))   # force end at max length
                continue
            for v, p in next_dist(tokens).items():        # expand by every word v
                cand = (logp + log(p), tokens + [v])
                if v == END:
                    finished.append(cand)                 # complete: out of the beam
                else:
                    candidates.append(cand)
        candidates.sort(key=lambda c: -c[0])
        beams = candidates[:K]                           # keep best K unfinished
    # compare finished hypotheses of different lengths fairly:
    return max(finished, key=lambda h: h[0] / length_penalty(h[1]))
```

### A beam search worked example

To see exactly how greedy search is short-sighted and beam search is not, here is a hand-computable toy. Let the vocabulary be `{A, B, <END>}`, with conditional probabilities looked up by the previously generated token (no ending allowed at the first step):

| Previous | A | B | `<END>` |
| --- | --- | --- | --- |
| start | 0.6 | 0.4 | 0 |
| A | 0.5 | 0.3 | 0.2 |
| B | 0.05 | 0.05 | 0.9 |

Set also a maximum length of 4 generated tokens: once 4 words accumulate, the hypothesis is forced to end (this mirrors the `max_len` cap of a real decoder). Take $K = 2$. At $t=1$ the candidates are A (0.6) and B (0.4); both stay. At $t=2$ there are six extensions — AA 0.30, AB 0.18, `A<END>` 0.12, `B<END>` 0.36, BA 0.02, BB 0.02; the two complete ones, `A<END>` (0.12) and `B<END>` (0.36), move to the finished pool, and the beam keeps the two best unfinished ones, AA (0.30) and AB (0.18). At $t=3$, AA expands into AAA 0.15, AAB 0.09, `AA<END>` 0.06, and AB into `AB<END>` 0.162 and others; the beam keeps AAA 0.15 and AAB 0.09. At $t=4$ the beam holds AAAA 0.075 and AAAB 0.045. At $t=5$ the length cap forces the end: `AAAA<END>` 0.075 and `AAAB<END>` 0.045 join the finished pool and the beam is empty. In the final pool, `B<END>` wins comfortably with 0.36 — nearly five times the longest candidate `AAAA<END>` (0.075).

And **greedy search**? The first step takes A (0.6 beats 0.4); from then on, A's 0.5 beats `<END>`'s 0.2 every step, so it produces AAAA straight to the forced cutoff, ending with `AAAA<END>` at probability $0.6 \times 0.5^3 = 0.075$ — the path "after B, end immediately with 90% certainty" never entered its view. Greedy sees only the next conditional probability at each step; beam search's kept slack lets the globally better `B<END>` surface. 

### Length penalty: comparing hypotheses of different lengths

Beam search scores candidates by the sum of log-probabilities, and log-probabilities are negative — **each extra token can only lower the sum**. When complete hypotheses of different lengths are compared, short outputs win by default, and in the extreme the model prefers to emit `<EOS>` as early as possible. Two common corrections: **length normalization**, dividing the log-probability sum by the length (or a power of the length); and the **GNMT-style length penalty**, dividing the score by

$$\mathrm{lp}(Y) = \left(\frac{5 + |Y|}{6}\right)^{\alpha}$$

(where $|Y|$ is the hypothesis length; the original Transformer paper takes $\alpha = 0.6$). Compare the three conventions on the toy above: the log-probability sums are $\ln 0.36 \approx -1.02$ for `B<END>` versus $\ln 0.075 \approx -2.59$ for `AAAA<END>`, so the short one wins by 1.57 outright; under the **per-token average** (dividing by $|Y|$) they are $-0.511$ versus $-0.518$, nearly a tie; under the GNMT penalty ($\mathrm{lp}(2) \approx 1.097$, $\mathrm{lp}(5) \approx 1.359$) they are $-0.93$ versus $-1.91$. All three conventions agree in this toy, but for real translations of dozens of tokens, the convention can flip rankings — an implementation must state which one it uses.

## BLEU: automatic evaluation of machine translation

Evaluating translation quality is notoriously subjective: hand the same paragraph to ten translators and you get ten different translations back — some preserve metaphors and long-range ideas, some aim at faithful word-to-word syntax. This flexibility is not a burden but a testament to the complexity of language. For that reason, the training loss (cross-entropy) and the evaluation metric are different things: Evaluation has grown into its own research area, with proposals such as TER, METEOR, MaxSim, SEPIA, and RTE-MT; the official notes focus on three basic approaches.

### Human evaluation and evaluation against another task

**Human evaluation**: ask people to judge the correctness, adequacy, and fluency of translations. In Turing-test terms, if a human cannot tell a machine translation from a human one, the system passes. It remains the gold standard, but it is costly and inefficient. **Evaluation against another task**: feed the translations to a downstream task (say, question answering in the translated language); if the second task performs as well on your predictions as on well-formed data, the relevant information survived translation. The flaw is that the second task may be insensitive to the finer points: a translation that keeps the topic words but mangles syntax can still serve retrieval well, without proving anything about translation quality — the judgment is just shifted to "how good is that task," which may or may not be a good standard.

### n-gram precision and clipped counting

**BLEU (Bilingual Evaluation Understudy)** was developed by IBM researchers in 2002 and remains one of the most respected and widely used MT metrics. The idea: compare the machine translation against a human reference with **n-gram precision** — the fraction of the machine translation's n-grams that also appear in the reference. For each length $n$:

$$p_n = \frac{\#\{\text{matched n-grams}\}}{\#\{\text{n-grams in the candidate translation}\}}$$

Two constraints block the cheats. **First, clipped counting**: a gram in the reference cannot be matched more than once. In the notes' example, the unigram "a" appears twice in the candidate but only once in the reference, so it counts as one match — without clipping, you could stuff the candidate with a frequent word and inflate the precision. **Second, brevity must be penalized**: the single word "there" scores a perfect 1.0 unigram precision against the reference, yet it is obviously not a good translation — hence a **brevity penalty**. The notes' other, longer reference-candidate pair works the same way: matches of every n-gram size (including the unigrams) are identified one by one, and the strength of the match is measured by the precision above.

### The complete formula

The brevity penalty is computed from two lengths:

$$\beta = e^{\min\left(0,\ 1 - \mathrm{len}_{\mathrm{ref}} / \mathrm{len}_{\mathrm{MT}}\right)}$$

where $\mathrm{len}_{\mathrm{ref}}$ and $\mathrm{len}_{\mathrm{MT}}$ are the word counts of the reference and the machine translation: $\beta = 1$ whenever the candidate is at least as long as the reference, and it decays exponentially when it is shorter. Finally:

$$\mathrm{BLEU} = \beta \prod_{n=1}^{k} p_n^{w_n}$$

The official notes take a geometric weighting $w_n = 1/2^n$, with $k$ the maximum n-gram length scored — $k = 4$ (BLEU-4) means only n-grams of length up to 4 are counted. Note a convention gap: the original BLEU paper (and the convention implemented in the on-site Assignment 3) uses the **uniform** weights $w_n = 1/k$, so BLEU-4 is the geometric mean of the four precisions times $\beta$ — the version almost every tool and paper reports. Both are "geometric weightings"; state which one you use.

### A BLEU worked example

Hand-compute a sentence-level BLEU-2 (uniform weights). Reference "the cat sat on the mat", candidate "the cat is on the mat", both 6 words, so $\beta = 1$. Unigrams: of the candidate's 6, the×2, cat, on, mat all appear in the reference (which also has exactly two "the", so clipping loses nothing), while "is" does not match: $p_1 = 5/6$. Bigrams: (the, cat), (on, the), (the, mat) match while (cat, is) and (is, on) do not: $p_2 = 3/5$. Hence $\mathrm{BLEU}\text{-}2 = \sqrt{\tfrac{5}{6} \cdot \tfrac{3}{5}} = \sqrt{0.5} \approx 0.707$.

Now watch the brevity penalty bite. Let the candidate be "the cat on the mat" (5 words — one dropped): $p_1 = 5/5 = 1$ and $p_2 = 3/4$, so the unpenalized geometric mean is $\sqrt{1 \times 0.75} \approx 0.866$; multiplying by $\beta = e^{1 - 6/5} = e^{-0.2} \approx 0.819$ pulls it back down to $\approx 0.709$ — the brevity penalty nearly erases the entire precision gain (and if a system aggressively truncates to 3 words, "the cat sat", then despite $p_1 = p_2 = 1$, $\beta = e^{1 - 6/3} = e^{-1} \approx 0.368$ drives BLEU-2 down to $0.368$, far below the complete translation's $0.707$). Note also that "the cat on the mat" has zero trigram matches (no run of three words survives), so a BLEU-4 score would collapse the whole product to zero. **This is exactly why BLEU works well only at the corpus level**: corpus-level evaluation pools the match counts and totals over all sentences before dividing, so a zero in one sentence does not zero the whole; sentence-level BLEU needs smoothing. Other limitations: it compares against a single reference (one translation is a noisy sample of the relevant n-grams; variants extend to multiple references), and it is at best a necessary condition — researchers have optimized BLEU to scores comparable to those between reference translations, while true quality still trails human translation.

## The trouble with big vocabularies: softmax and subwords

The NMT decoder must compute a softmax over the entire target vocabulary (hundreds of thousands of words) at every step, a cost that scales linearly with $|V|$. The notes lay out two directions. **Make the softmax cheaper**: Noise Contrastive Estimation (NCE) approximates it by sampling $K$ negative words — proven in word2vec and brought to LSTM language models by Zoph et al. hierarchical softmax computes each word's probability as a product of $O(\log |V|)$ binary decisions down a tree. Both share one limitation: **they only save computation during training** — at training time the target is known and only it plus the negatives need scoring, but at test time a full distribution over the vocabulary is still required, and tree structures parallelize poorly on GPUs. **Shrink the effective vocabulary**: Jean et al. keep a small candidate list of size $|V'|$ per mini-batch (each batch accumulates $\tau$ unique target words, with $\tau = |V'|$ typically 30K–50K), saving roughly 10x in training; the price is that target words outside the list become `<UNK>`, and at test time the candidate list must be assembled per source sentence from the $K$ most frequent words plus $K'$ likely translations of each source word.

For the `<UNK>` tokens that survive, Gulcehre et al. introduce a **pointer** mechanism: the attention distribution $l_t$ decides where in the source to point, and a binary variable $Z_t$ predicted from the decoder hidden state decides whether this step picks a word from the vocabulary (softmax over the candidate list) or copies from the source. It helps on translation and summarization, but Google's NMT paper is blunt about its limits: at scale "this approach is both unreliable — the attention mechanism is unstable when the network is deep — and copying may not always be the best strategy for rare words; sometimes transliteration is more appropriate."

### BPE: break rare words into subwords

The more radical fix is not to translate at the word level at all. Sennrich et al. use **Byte Pair Encoding (BPE)** — originally a compression algorithm — for open-vocabulary translation: start from characters and repeatedly merge the **most frequent adjacent pair of symbols** in the corpus, until the vocabulary reaches a target size. In the official example the corpus has 4 word types — low (5 times), lower (2), newest (6), widest (3). The first count round finds (e, s) and (s, t) tied as the most frequent pairs, 9 each (newest and widest contributing 6 and 3); the figure merges (e, s) into es first. The next round's most frequent pair is (es, t), again 9, merged into est; and so on. Once the vocabulary is built, "newest" may be represented as "new + est", and words never seen in training still decompose into known subwords — **the system can produce a representation for any word**, and `<UNK>` leaves the stage. Sennrich et al. trained a Bahdanau-style NMT directly on these subword units and won top places at WMT 2016; vocabularies can be built separately for training and test, though in practice one is built jointly.

### Character-level and hybrid models

The other direction builds words themselves out of characters. The character-based model of Ling et al. produces open-vocabulary word representations: a word $w$ with $m$ characters $c_1, c_2, \ldots, c_m$ looks up character embeddings $e_1, e_2, \ldots, e_m$, feeds them through a bi-LSTM, takes the final forward and backward states $H_f$ and $H_b$, and composes the word embedding by an affine transform:

$$e_w = W_f H_f + W_b H_b + b$$

There is also a family of CNN character models, covered later in the course. The **hybrid word-character NMT** of Luong et al. takes the best of both: the backbone is a word-level deep LSTM encoder-decoder (fast, easy to train), with characters consulted only for rare words — on the source side, a character-level LSTM over the characters of a rare word replaces the one-size-fits-all `<unk>` embedding; on the target side, a separate character-level LSTM "translator" is asked to spell out the surface form whenever the word-level decoder wants to emit `<unk>`, conditioned on the current word-level state. You keep the speed of the word-level model and the open-vocabulary guarantee at the same time.

## Google's multilingual NMT and zero-shot translation

Johnson et al. 2016 pushed NMT a step further: instead of one Seq2Seq model per language pair — a tremendous cost in data and compute — a **single system translates between any two languages**: the input is the sentence plus a token specifying the target language, and parameters are shared across all pairs. The first benefit is data and compute economy; the more startling byproduct is **zero-shot translation**: the multilingual system trained only on Japanese-English and Korean-English data can generate reasonable Japanese-Korean translations. The implication is powerful: part of the decoding process is not language-specific — the model maintains an internal representation of the sentence independent of the actual languages involved.

Attention soon found uses well beyond translation: neural image caption generation (Show, Attend and Tell learns word-to-image alignment), NMT with a **coverage vector** (Tu et al. fold the attention history into future decisions to fix under- and over-translation), and work that injects structural alignment biases from linguistics into attention (Cohn et al.) are all variations on the same idea. 

## Mapping to the on-site assignment

This page maps directly onto **the on-site Assignment 3, "Machine Translation: beam search decoding and BLEU-4 evaluation"** (the NMT lab of the official Assignment 4). The decoding half implements Sections 4–5 of this page: from the model's conditional distributions, maintain a $K$-way beam, expand, move complete hypotheses out, and compare different-length translations with length normalization before picking the winner. The evaluation half implements Section 6's uniform-weight BLEU-4: clipped n-gram matching, the brevity penalty, and corpus-level aggregation. Before starting, hand-trace the two worked examples above (beam search and BLEU): the log-probability accumulation, the handling of finished `<EOS>` hypotheses, and the direction of the penalty (divide or multiply, plus or minus in the exponent) are exactly the spots where implementations go wrong.

## Summary

The takeaways of this lecture:

- MT went from 1950s rules to 1990s statistics (the Bayes split into translation and language models) to 2014 seq2seq and the 2016 industry-wide switch; in WMT reports, "RNN" appears 44 times in 2016 and "Transformer" 105 times in 2019.
- seq2seq = encoder + decoder (a conditional language model), trained end-to-end; the bottleneck is all information squeezing through one fixed-size context vector.
- Attention gives every decoding step its own context vector: score (dot / bilinear / additive), softmax, weighted average; Bahdanau writes $c_i$ into the recurrence, Luong splits global/local and adds input feeding; attention is soft alignment, and long sentences stop degrading.
- Four decoding strategies: exhaustive (NP-complete), ancestral sampling (high variance), greedy (short-sighted), beam search (keep $K$; the workhorse) — comparing different lengths requires length normalization or a length penalty, and the convention must be stated.
- BLEU: clipped n-gram precision times the brevity penalty; the notes use geometric weights, the common convention is uniform $w_n = 1/k$; it is stable only at corpus level and only a necessary condition for a good translation.
- Two routes around big vocabularies: NCE and hierarchical softmax save training only; Jean's candidate lists and pointer-copying treat the symptoms, while BPE subwords, character-level and hybrid models fix the root — open vocabularies become practical, and shared multilingual parameters even yield zero-shot translation.

## Further reading

- Sutskever et al.: [Sequence to Sequence Learning with Neural Networks](https://arxiv.org/pdf/1409.3215.pdf) (the original seq2seq paper).
- Bahdanau et al.: [Neural Machine Translation by Jointly Learning to Align and Translate](https://arxiv.org/pdf/1409.0473.pdf) (the original attention paper).
- Luong et al.: [Effective Approaches to Attention-based Neural Machine Translation](https://arxiv.org/pdf/1508.04025.pdf) (global/local attention, scoring functions, input feeding).
- Papineni et al.: [BLEU: a Method for Automatic Evaluation of Machine Translation](https://www.aclweb.org/anthology/P02-1040.pdf) (the original BLEU paper).
- Wu et al.: [Google's Neural Machine Translation System](https://arxiv.org/pdf/1609.08144.pdf) (GNMT: the source of the length penalty and multilingual NMT).
- Sennrich et al.: [Neural Machine Translation of Rare Words with Subword Units](https://arxiv.org/pdf/1508.07909.pdf) (BPE subword NMT).
- Britz et al.: [Massive Exploration of Neural Machine Translation Architectures](https://arxiv.org/pdf/1703.03906.pdf) (a census of NMT architectures and hyperparameters).