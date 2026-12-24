> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 1 (Overview, tokenization, taught by Percy Liang). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 1: Overview and Tokenization

This lecture is the map of the whole course: it first sketches the full pipeline of building a language model from scratch (data → tokenization → pretraining → evaluation → alignment), then dives straight into the first component you build by hand — the tokenizer. Why start there? Because the tokenizer is the "physical interface" of a language model: the corpus is a byte stream, the model consumes a token sequence, and the conversion rule in between is entirely yours to choose — with more downstream impact than most people expect.

### What language modeling computes

The training objective of a language model is one thing: given the prefix, predict the next token. Formally, for a sequence of length $T$ we minimize the average cross-entropy

$$
\mathcal{L} = -\frac{1}{T}\sum_{t=1}^{T} \log p(x_t \mid x_{<t})
$$

Once the loss reaches $L$, the model's perplexity is $\mathrm{PPL} = e^{L}$ — intuitively, "how many equally likely candidates it hesitates among at each step". The lecture uses this one quantity to thread the whole course: training is about driving it down (architecture, optimization, data), systems is about affording to compute it (FLOPs, memory, parallelism), and evaluation is about measuring it honestly (benchmarks, contamination, panels).

### Tokenization: from byte stream to token sequence

On disk, text is a byte string. Modeling raw bytes (256 symbols) makes sequences extremely long, and since attention is $O(T^2)$, long sequences are ruinous; modeling whole words blows up the vocabulary and can never handle an unseen word (OOV). Subword tokenization is the compromise: frequent words stay whole, rare words split into fragments, the vocabulary stays a fixed size (tens of thousands to a few hundred thousand), and any new string can still be spelled out.

Byte-Pair Encoding (BPE) is the most common way to learn such a vocabulary, and its training loop is surprisingly simple:

```text
# conceptual pseudocode for BPE training
initialize corpus as (symbol_sequence, frequency) pairs
merges <- []
repeat num_merges times:
    count weighted frequency of every adjacent symbol pair (a, b)
    if no adjacent pairs remain: break
    pick pair (a*, b*) maximizing frequency (with deterministic tie-breaking)
    append (a*, b*) to merges
    replace all non-overlapping occurrences of (a*, b*) with a*b* (left-to-right)
```

Each round merges the **most frequent adjacent symbol pair** into a new symbol, repeating until `num_merges` merges are learned. The official Stanford CS336 Assignment 1 breaks ties by taking the **lexicographically largest** pair (while the simplified on-site Task 1 specifies **lexicographically smallest**) — tie-breaking is not a mathematical requirement, but fixing it makes everyone's learned vocabulary bit-for-bit reproducible.

### A worked example

Run the classic Sennrich example (using the on-site lexicographically-smallest tie-break). The corpus has `low` ×5, `lower` ×2, `newest` ×3, `widest` ×1, all initially split into characters:

```text
corpus:  low×5  lower×2  newest×3  widest×1
round 1: (l,o)×7 and (o,w)×7 tie -> merge (l,o) to "lo"
         now  lo w ×5 | lo w e r ×2 | n e w e s t ×3 | w i d e s t ×1
round 2: (lo,w)×7 -> "low"
         remaining top pairs: (e,s)×4 and (s,t)×4 tie; (e,s) wins next
round 3: (e,s)×4 -> "es";  round 4: (es,t)×4 -> "est"
merges:  l o -> lo,  lo w -> low,  e s -> es,  es t -> est
encode "lowest" -> [low][est]  (apply merges in learned order, greedily left-to-right)
```

Two details to notice: first, the `(l,o)` count for `low` also counted the one inside `lower` — frequencies count every occurrence; second, encoding `lowest` applies the merges in their learned order, earlier merges first, which is exactly the right way to run the greedy matching.

### Common pitfalls

- **Where did the spaces go**: real implementations fold spaces into tokens (GPT-2 uses `Ġ` for a leading space); skip this and `hello world` becomes indistinguishable from `helloworld`.
- **Special symbols**: tokens like `<|endoftext|>` go before any BPE merge; the official Assignment 1 asks you to strip special symbols from the corpus before training.
- **Unreproducible ties**: without a fixed tie-breaking rule, two training runs on the same corpus learn different vocabularies — judging, reproduction, and safety audits all break.
- **Token count ≠ characters ≠ words**: a Chinese character often becomes 1–3 tokens (three UTF-8 bytes); losses computed per token cannot be compared with per-character perplexities without care.
- **BPE is a compressor**: at heart it is greedy compression of the corpus — larger `num_merges` means higher compression and shorter sequences, so the compute budget and vocabulary size are knobs you turn together.

### Practice and self-check

Finish [Assignment 1, Task 1 "BPE Tokenizer — Training, Merges and Encoding"](/workspace/cs336/a1-basics) in the workspace: implement BPE training and encoding with the tie rule, and pass all four (including hidden) cases. The comprehension questions on this item check whether you really read this page: the initial vocabulary size, what the frequency counts include, and the per-round pair choice.
