# Word Vectors: From Co-occurrence Counts to word2vec

> This page follows the official Stanford CS224n course notes (Winter 2023 Note 1, Introduction and Word2Vec, and the 2019 Note 2, Word Vectors II, © the Stanford CS224n course staff). The Chinese translation was machine-assisted and human-revised; formulas and code correspond paragraph by paragraph. The English original is authoritative. This unofficial translation is for internal, non-commercial study only.
## Introduction: language, meaning, and the distributional hypothesis

Natural language processing (NLP) is the science and engineering of automatic systems that understand and generate human language. Human language is an efficient carrier of complex ideas, facts, and intents: it packs enormous information into few bits, children acquire it with minimal supervision, and it evolves constantly. For anyone building intelligent systems it is both a fascinating object of study and a key modality for interacting with people. The deep-learning breakthrough in NLP starts from a deceptively simple question: **how do we turn words into numbers a computer can compute with?**
A classical answer is the **distributional hypothesis**: the meaning of a word is determined by the words that appear around it. J. R. Firth's dictum "you shall know a word by the company it keeps" is the starting point of the whole course: meaning does not come from dictionary definitions but from **usage statistics**. The linguist Zellig Harris had connected "distributional similarity" with "semantic similarity" as early as 1954. Representing meaning thus becomes "map every word to a real-valued vector so that semantically related words end up close in the vector space" — these are **word vectors** (word embeddings). The idea proved astonishingly powerful in the 2010s: word vectors are the first building block of deep NLP models, and "directions in a vector space carry meaning" is the first step toward representation learning in modern LLMs.
The crudest encoding is one-hot: with vocabulary size $|V|$, each word is a $|V|$-dimensional vector with a single 1 at its own index. It has two fatal flaws: the dimension explodes with the vocabulary, and any two words are orthogonal, so nothing can express that *cat* resembles *dog* more than *cat* resembles *pencil*. What we want is a low-dimensional (tens to a few hundreds of dimensions), dense representation that carries semantic similarity — and that can be learned **from raw text without any annotation**, which is exactly what word2vec achieved.
## word2vec: skip-gram and CBOW

word2vec (Mikolov et al., 2013) is remarkably bold: word vectors are trained as the parameters of a self-supervised prediction task, with no annotation at all. Given a token sequence $w_1, w_2, \dots, w_T$ of length $T$, there are two variants: **skip-gram** predicts context words from the center word, while **CBOW** (continuous bag-of-words) predicts the center word from the (averaged) context. Skip-gram treats rare words better and is the main line of the official notes, so this page follows it; CBOW trains somewhat faster and favors frequent words.
For each position $t$ with window radius $c$, the center word $w_t$ must predict every in-window word $w_{t+j}$ ($-c \le j \le c$, $j \ne 0$). The overall objective minimizes the average negative log-likelihood:
$$J(\theta) = -\frac{1}{T}\sum_{t=1}^{T}\sum_{\substack{-c \le j \le c \\ j \ne 0}} \log P(w_{t+j} \mid w_t; \theta)$$

Each word gets two vectors: $v_w$ when serving as the center word and $u_w$ when serving as a context word ($v, u \in \mathbb{R}^d$, with $d$ typically 100–500). The predictive distribution scores pairs by dot product and normalizes with a softmax:
$$P(o \mid c) = \frac{\exp(u_o^{\top} v_c)}{\sum_{w \in V} \exp(u_w^{\top} v_c)}$$

Splitting $\partial \log P(o \mid c) / \partial v_c$ into a numerator path and a denominator path, the softmax distribution itself appears midway:
$$\frac{\partial}{\partial v_c} \log P(o \mid c) = u_o - \frac{\sum_{w \in V} \exp(u_w^{\top} v_c)\, u_w}{\sum_{w \in V} \exp(u_w^{\top} v_c)}$$

Recognizing the fraction as $\sum_w P(w \mid c) u_w$ — the expectation of all context vectors under the model's current distribution — gives the compact final form:
$$\frac{\partial}{\partial v_c} \log P(o \mid c) = u_o - \sum_{w \in V} P(w \mid c)\, u_w$$

This gradient has a crisp interpretation: **observed minus expected**. The first term pulls the observed context vector $o$ toward the center; the second pushes away the probability-weighted "average context." Training word2vec is every word repeatedly being pulled toward its real neighbors and pushed away from its average neighbor. For the outside vectors, differentiating gives $\frac{\partial \log P(o \mid c)}{\partial u_o} = (1 - P(o \mid c))\, v_c$ for the observed word $o$, and $-P(w \mid c)\, v_c$ for every other word $w \ne o$. Assignment 1, Problem 3 has you implement this forward pass and gradient — in the negative-sampling form of the loss.
### Negative sampling: making the softmax affordable

The softmax denominator sums over the whole vocabulary $|V|$ (hundreds of thousands to millions), so each gradient step costs $O(|V| d)$ — hopeless on real corpora. Two engineering fixes exist: hierarchical softmax (a Huffman tree turns normalization into binary decisions along a path) and **negative sampling**. Negative sampling recasts "predict the whole vocabulary" as "one binary decision": the true pair $(c, o)$ is the positive, and $K$ negative words $w_k$ are drawn from a noise distribution $P_n(w)$:
$$J_{\text{neg}} = -\log \sigma(u_o^{\top} v_c) - \sum_{k=1}^{K} \mathbb{E}_{w_k \sim P_n(w)} \log \sigma(-u_{w_k}^{\top} v_c)$$

where $\sigma(x) = 1/(1+e^{-x})$ is the logistic function with derivative $\sigma'(x) = \sigma(x)(1-\sigma(x))$. The intuition: the positive pair should have a large dot product ($\sigma(u_o^{\top} v_c) \to 1$), and negatives a small one ($\sigma(-u_{w_k}^{\top} v_c) \to 1$). Each step then costs $O(K+1)$ instead of $O(|V|)$ ($K$ is typically 5–20), with essentially no loss in quality. The noise distribution is usually the **smoothed unigram frequency** $P_n(w) \propto \text{freq}(w)^{0.75}$: it tames very frequent words and gives rare words a chance.
Three further training details the official notes single out: **frequent-word subsampling** (probabilistically drop words that are too frequent, with probability $1 - \sqrt{t / f(w)}$ and threshold $t \approx 10^{-5}$); **dynamic windows** (the actual window size is drawn uniformly from 1 to $c$ at each position, up-weighting close neighbors); and a **learning rate** that starts at 0.025 and decays linearly to zero. None of these change the objective, yet all materially affect quality.
## Counting methods: co-occurrence matrices and SVD

Before word2vec, the mainstream recipe was "count first, then reduce dimensions." Step one builds a **co-occurrence matrix** $X \in \mathbb{R}^{|V| \times N}$: rows are words, columns are either documents (the word-document matrix, whose SVD is LSA in information retrieval) or context words (**windowed co-occurrence**: how often word $j$ falls inside the window of word $i$, optionally weighted by distance). Here is a minimal example: for the corpus "i like deep learning i like nlp i enjoy flying" with a symmetric window of radius 1 (a word never co-occurs with itself), the counts among a subset of words are:
|  | deep | i | like | learning | nlp |
| --- | --- | --- | --- | --- | --- |
| deep | 0 | 0 | 1 | 1 | 0 |
| i | 0 | 0 | 2 | 1 | 1 |
| like | 1 | 2 | 0 | 0 | 1 |
| learning | 1 | 1 | 0 | 0 | 0 |
| nlp | 0 | 1 | 1 | 0 | 0 |
The counts are huge and long-tailed (most cells are zero while a few frequent words dominate the mass), so they are usually reweighted first: either $\log(1 + X_{ij})$ to compress the dynamic range, or a replacement by **positive pointwise mutual information (PPMI)** — PMI measures how much a pair co-occurs beyond independence, and the positive part keeps never-co-occurring pairs from contributing negatively:
$$\text{PMI}(i, j) = \log \frac{P(i, j)}{P(i)\,P(j)}, \qquad \text{PPMI}(i, j) = \max(0, \ \text{PMI}(i, j))$$

PPMI becomes concrete on the mini corpus above: there are 18 windowed co-occurrence pairs, with word frequencies i:3, like:2, and 1 for the rest. For $(\text{like}, \text{i})$ with 2 co-occurrences, $\text{PMI} = \log \frac{2/18}{(2/10)(3/10)} \approx 0.616$; for $(\text{deep}, \text{like})$ with 1 co-occurrence, $\text{PMI} \approx 1.022$; for $(\text{learning}, \text{deep})$, $\text{PMI} \approx 1.715$. Rare pairs earn higher mutual information — precisely the correction PPMI makes over raw counts: frequent words co-occur a lot but **barely beyond independence**, while one co-occurrence of rare words is highly informative.

Step two reduces dimensionality with the **singular value decomposition (SVD)**: factor $X = U \Sigma V^{\top}$, with singular values sorted on the diagonal of $\Sigma$; the first $k$ columns of $U$ (scaled by $\Sigma_{1:k}^{1/2}$) become $k$-dimensional word vectors. SVD is the rank-$k$ matrix with the smallest linear reconstruction error (the Eckart–Young theorem). A useful equivalent view: the eigendecomposition of the symmetrized $X X^{\top}$ yields the top $k$ left singular vectors as its top eigenvectors — exactly what Assignment 1, Problem 1 asks you to implement from scratch with **power iteration**: repeatedly multiply $M = X X^{\top}$ onto a vector and normalize; the direction converges to the top eigenvector, and deflation (subtracting the converged direction's projection) hands you the second. This is the smallest runnable version of SVD word vectors.
Further common fixes for the counting route (the "hacks" of the official Note 2): down-weight frequent function words (*the*, *of*) inside windows with $\alpha < 1$ or cap their counts; prefer PPMI over raw counts with SVD; and note that the choice of association measure (what matrix cosine distance sees) matters downstream. Broadly: counting is "compute once, interpretable, symmetric by construction"; prediction "trains incrementally and scales to huge corpora" — GloVe is precisely the bridge between them.
## GloVe: counting meets prediction

Prediction-style methods such as word2vec learn from local windows; counting-style methods such as SVD exploit global statistics; before 2014 the two camps talked past each other. GloVe (Global Vectors, by Pennington, Socher & Manning — also Stanford) unifies them: the dot product of word vectors is made to fit the logarithm of global co-occurrence counts, via a weighted squared error over all nonzero pairs:
$$J = \sum_{i,j=1}^{|V|} f(X_{ij}) \left( w_i^{\top} \tilde{w}_j + b_i + \tilde{b}_j - \log X_{ij} \right)^2$$

Here $w_i$ and $\tilde{w}_j$ are word and context vectors and $b$ are biases. The weight $f$ obeys three design constraints: zero co-occurrences are skipped outright ($f(0) = 0$ — no information); very frequent pairs must not dominate without bound ($f(x)$ caps above a threshold); rare pairs should not be discarded entirely ($f$ keeps a small positive value for small $x$). Crucially, $X_{ij}$ counts the **whole corpus**, not a local mini-batch — the essential difference from word2vec, and the return of "counting." GloVe vectors remain a default baseline in many pipelines today.
## How do we evaluate word vectors?

**Intrinsic evaluation** trains nothing downstream and probes the vectors directly: correlation against human similarity ratings (e.g., WordSim-353); the **word analogy** task: given $a : b :: c : ?$, answer $\arg\max_d \cos(d,\; b - a + c)$ (excluding $a, b, c$); and eyeballing top-$k$ nearest neighbors. The analogy benchmark was the word2vec paper's signature result: $\text{king} - \text{man} + \text{woman} \approx \text{queen}$ in the vector space — gender, tense, and capital-country relations each correspond to an approximately **linear direction**. "A semantic relation is a translation in vector space" is the most famous property of word vectors. The notes also observe that a polysemous word's vector is roughly a **linear superposition** of its sense vectors, which is why one static vector cannot serve every sense.
**Extrinsic evaluation** feeds the vectors to a real task (named entity recognition, sentiment classification, QA) and reads the final metric. The two lenses must be read together: high intrinsic scores do not guarantee downstream gains (vectors may only capture syntactic similarity); extrinsic evaluation is slow and costly but is the final standard. Assignment 1, Problem 2 has you implement cosine similarity, top-$k$ nearest neighbors, and analogy arithmetic — the smallest possible intrinsic evaluation.
| Layer | Typical protocol | Pros | Cons |
| --- | --- | --- | --- |
| Intrinsic | similarity ratings, analogies, nearest neighbors | fast, no downstream data needed | may not track real gains |
| Extrinsic | end-to-end metrics on NER / sentiment / QA | measures actual utility | slow, entangled with the downstream model |
Given word vectors, the next natural idea is to give **a short window of consecutive words** a single representation and put a classifier on top — e.g., deciding which token in a sentence is a named entity. Concatenate (or average) the vectors in the window into features $x \in \mathbb{R}^{(2c+1)d}$, then apply a linear layer and a softmax. This is the starting point of the next lecture, "neural classification," and the skeleton of the neural dependency parser in official Assignment A3: at each step the parser concatenates vectors from the top of the stack and the front of the buffer and lets a feed-forward network pick the next transition.

## Summary

The takeaways of this lecture:
- Distributional hypothesis: meaning comes from usage statistics; word vectors map words into a low-dimensional dense space, while one-hot carries no similarity structure.
- word2vec trains vectors with the "center predicts context" self-supervised objective; the skip-gram gradient is "observed minus expected."
- Softmax normalization costs linearly in the vocabulary; negative sampling reduces it to $O(K+1)$ binary decisions with a smoothed-frequency noise distribution.
- The counting route — windowed co-occurrence matrices (usually with PPMI and log compression) plus SVD for the top singular directions — has the optimal linear reconstruction guarantee of Eckart–Young.
- GloVe fits dot products to log global co-occurrence counts, unifying counting and prediction.
- Evaluation has an intrinsic layer (similarity, analogy) and an extrinsic layer (real tasks); a polysemous word's vector is approximately a linear superposition of its sense vectors.
## Further reading

- Mikolov et al.: [Efficient Estimation of Word Representations in Vector Space](https://arxiv.org/pdf/1301.3781.pdf) (the original word2vec paper).
- Mikolov et al.: [Distributed Representations of Words and Phrases and their Compositionality](https://papers.nips.cc/paper/5021-distributed-representations-of-words-and-phrases-and-their-compositionality.pdf) (the negative-sampling paper).
- Pennington, Socher & Manning: [GloVe: Global Vectors for Word Representation](https://nlp.stanford.edu/pubs/glove.pdf).
- Levy & Goldberg: [Neural Word Embedding as Implicit Matrix Factorization](https://www.aclweb.org/anthology/N14-1823.pdf) — proves skip-gram negative sampling implicitly factorizes a PMI matrix, the mathematical basis of the counting/prediction unification.
- The official Note 2 also discusses word senses and sparse coding, omitted here; read the original for that.
