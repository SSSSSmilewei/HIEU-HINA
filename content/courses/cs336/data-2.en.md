> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 14 (Data: filtering, deduplication, mixing, synthetic data, taught by Percy Liang). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 14: Data II — Filtering, Deduplication, Mixing, and Synthetic Data

Lecture 13 answered "where do we get the data"; this one asks "how do we make it usable". Raw Common Crawl mixes genuine long-form prose with navigation bars, keyword stuffing, mojibake, and mirrored copies of the same page. This lecture splits "cleaning the data" into four jobs: quality filtering, deduplication (exact and near, each with its own weapon), data mixture, and synthetic data.

### Quality filtering: does it look like real writing

The classic Gopher and C4 recipes are a bundle of heuristics that score how much a document looks like real writing: the word count must fall in a sane band (Gopher requires 50 to 100,000 words — too short means fragments, too long means machine-generated spam); the average word length must sit between 3 and 10 characters (too short is stop-word stuffing, too long is keyword stuffing); the symbol ratio must be low and the duplicate-line fraction small; C4 additionally requires a stop word and that sentences not end in an ellipsis. These rules are cheap, interpretable, and replayable offline — the standard starting point of a data pipeline.

```python
# Gopher-style heuristic quality filter (illustrative thresholds)
def passes_quality(doc: str) -> bool:
    words = doc.split()
    if not 50 <= len(words) <= 100_000:      # word count in a sane band
        return False
    mean_len = sum(len(w) for w in words) / len(words)
    if not 3 <= mean_len <= 10:              # average word length
        return False
    lines = [l for l in doc.split("\n") if l.strip()]
    if len(set(lines)) / max(len(lines), 1) < 0.7:   # at most 30% duplicate lines
        return False
    return True

doc_ok = " ".join("the quick brown fox jumps over the lazy dog" for _ in range(8))
print(passes_quality(doc_ok), passes_quality("lo rem lo rem lo rem " * 50))
```

This scaffold prints True for a normal sentence and False for a syllable soup, and both judgments cost a few counters. The other route is perplexity filtering: train a cheap 5-gram language model on Wikipedia (KenLM), score every document, and keep only those whose perplexity falls in a sane band — too high looks like gibberish, too low looks like a boilerplate template. RefinedWeb and CCNet both use such scores; they catch pages where every word is fine but it is not a sentence, at the cost of training one small model.

### Deduplication: exact first, then near

Exact deduplication catches byte-identical copies: normalize the document (lowercase, strip whitespace and punctuation), hash the whole text (say MD5), put the hash in a set, and delete anything seen twice. One hash and one set lookup per document — effectively constant time — and it wipes out mirror sites and syndicated copies. But change a single byte (append a footer, restyle the page) and the hash changes completely; exact dedup is blind to near duplicates.

Near deduplication stars MinHash. Chop the document into overlapping k-word shingles, so a document becomes a set, and measure similarity between two documents by the Jaccard coefficient: intersection size over union size. All-pairs comparison is quadratic, so MinHash computes a signature instead: take a few random hash functions, and under each one record the minimum hash over all of the document's shingles. The fraction of signature components where two documents agree is an unbiased estimate of their Jaccard similarity — the probability that "the minimum lands in the intersection" is exactly the intersection share.

```python
# MinHash in miniature: estimate Jaccard similarity from 3 hash functions
d1 = set(zip(s := "the quick brown fox jumps over the lazy dog".split(), s[1:]))
d2 = set(zip(t := "the quick brown fox leaps over the lazy dog".split(), t[1:]))

def h(shingle, a):
    x = sum((a ** i) * ord(c) for i, c in enumerate(" ".join(shingle)))
    return x % 10007                                   # deterministic "hash"

sig = lambda d: [min(h(s, a) for s in d) for a in (1, 2, 3)]   # 3-component signature
s1, s2 = sig(d1), sig(d2)
match = sum(x == y for x, y in zip(s1, s2))
print("signatures:", s1, s2)
print("estimate =", match / 3, " true Jaccard =", len(d1 & d2) / len(d1 | d2))
```

Run it: the two sentences differ in one verb (jumps → leaps), the 8 word-pair shingles intersect in 6 and union in 10, so the true Jaccard is 0.6; the 3-hash signatures are [794, 891, 293] and [794, 813, 293], agreeing in 2 of 3 components — an estimate of 0.67. The agreement fraction really does hover around the similarity; three hashes are just coarse, and production pipelines use hundreds or thousands.

$$
\Pr[\text{candidate} \mid \text{similarity } s] = 1 - \left(1 - s^{r}\right)^{b}
$$

However long the signature, it does not answer "which documents are near each other" — all-pairs is still quadratic. Locality-sensitive hashing (LSH) cuts the length-$k$ signature into $b$ bands of $r$ rows: if **any single band matches exactly**, the two documents become a candidate pair and are sent to exact comparison. The formula above gives the recall probability for a pair at similarity $s$: with 3 hashes split as $b=3$, $r=1$, a pair at similarity $0.6$ is recalled with probability $1-0.4^{3}\approx 0.936$, while unrelated pairs ($s\approx 0$) almost never enter the candidate pool — the quadratic scan collapses to nearly linear.

### Data mixture: proportions are an experimental science

After filtering and deduplication the corpus splits into domains: web pages, code, Wikipedia, books, math, dialogue, ... The pretraining corpus is a mixture sampled from these domains by weight, and the weights decide what the model knows and what it forgets. Sweeping proportions on the big model is unaffordable, so the standard move is to experiment on small proxy models first: DoReMi trains a group of small models to learn domain weights, then scales them to the real run; RegMix treats "domain weights → validation loss" as a regression problem. In one sentence: proportions are not guesswork, but there is no closed form either — mixture is an experimental science run on small models.

### Synthetic data and curriculum

The stock of high-quality human-written text has a ceiling, so two routes extend the data supply. One is synthetic data: let a strong model generate instruction answers, math derivations, and code, filter the output, and mix it back into the corpus; for domains the model can self-supply (mathematics, say) this is especially economical, but a feedback loop of training on the model's own output degrades generation after generation if left unchecked — model collapse. The other is curriculum learning: order the data by difficulty or topic instead of shuffling uniformly, easy before hard, general before specialized. The intuition is seductive, but at pretraining scale the gains remain unsettled; the lecture presents it as an open question.

### Common pitfalls

- **Filters carry bias**: Gopher-style rules are calibrated to standard English prose, so dialectal text such as African-American English, oral transcripts, and poetry gets systematically marked low-quality — the filter deletes not just junk but also minority language; later work repairs this with fairer signals such as round-trip readability.
- **Over-dedup hurts diversity**: wire copy, statutes, and recipes — text that legitimately repeats — get wiped in swaths by near dedup, narrowing the facts the model ever sees; tune thresholds to delete repetition while keeping variety, not to maximize deletion.
- **English-centric rules break multilingual**: stop-word lists, word-length bands, and word-count floors are tuned on English; Chinese (no whitespace tokenization) and code (short tokens, no stop words) get killed by accident — each language needs its own thresholds.
- **Forgetting to normalize before hashing**: the same text differing by one space or in case slips through; exact dedup must normalize first, or the dedup rate is fiction.
- **Unbounded synthetic loops**: text the model feeds itself gets re-fed generation after generation, losing tail facts and converging in style; cap the synthetic fraction and keep human-written anchors.

### Practice and self-check

Finish the three tasks of [Assignment 4: Data — exact dedup, MinHash near dedup, and quality filtering](/workspace/cs336/a4-data) in the workspace: exact-dedup (normalized hashing), minhash-dedup (signatures and banded LSH retrieval), and quality-filter (the heuristic rule table). The practice questions on the [Lecture 14 page](/courses/cs336/learn/data-2) check whether you really read this page: what each kind of dedup catches, what Gopher-style filtering relies on, and how mixture weights get set.
