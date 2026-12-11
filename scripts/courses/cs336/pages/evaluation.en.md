> These notes were written by the HINA Association from the public materials of Stanford CS336 Spring 2026, Lecture 12 (Evaluation, taught by Percy Liang). Lecture © the Stanford CS336 teaching staff (cs336.stanford.edu, MIT License); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Technical terms, formulas, and code follow the official materials; the official version prevails on any discrepancy.

## Lecture 12: Evaluation — Perplexity, Benchmarks, and Contamination

The training curve drives the loss steadily down, but a low loss and a useful model are separated by an entire discipline. This lecture answers three questions: what number measures model quality (perplexity); how "useful" is grounded in tasks (benchmarks and their taxonomy); and why leaderboard scores deserve suspicion (contamination and Goodhart's law). The official course places this lecture before the two data lectures deliberately: fix "how to measure" first, then ask how the data moves it.

### Perplexity and cross-entropy

The most natural measure of a language model is still its training objective: the average per-token cross-entropy loss on held-out text that never took part in training. Exponentiating it yields the perplexity — intuitively, "how many equally likely candidates it hesitates among at each step":

$$
\mathcal{L} = -\frac{1}{T}\sum_{t=1}^{T} \log p(x_t \mid x_{<t}), \qquad \mathrm{PPL} = e^{\mathcal{L}}
$$

Perplexity is an **intrinsic metric**: it needs no labels and no human judgment, can be computed on any corpus, and carries both training monitoring and scaling experiments. But because it averages over tokens, cross-model comparison has two preconditions: the same tokenizer (different vocabularies pack different amounts of information per token — across tokenizers, compare bits per byte instead) and the same held-out set. Remember also that PPL exponentiates the loss: dropping $\mathcal{L}$ from 3.0 to 2.9 may look like 0.1, but perplexity falls multiplicatively from 20.1 to 18.2.

```python
# Perplexity from average token cross-entropy (nats per token)
import math
L = 3.0                                        # average loss on held-out tokens
ppl = math.exp(L)
print(f"e^{L} = {ppl:.4f}")                     # 20.0855: hesitates among ~20 candidates
print(f"bits per token = {L / math.log(2):.2f}")  # 4.33
```

The worked example matches comprehension question ev-q1: at $\mathcal{L}=3.0$, $\mathrm{PPL} = e^{3} = 20.0855\ldots \approx 20.09$, or about 4.33 bits of self-information per token. Held-out perplexity is the vertical axis of the scaling curve — the power law of Lecture 9 is fit to exactly this quantity.

### A taxonomy of benchmarks: knowledge, code, math

Beyond the intrinsic metric, "what the model can do" is measured by external benchmarks. Three task families anchor the field: **knowledge**, exemplified by MMLU — multiple-choice questions across 57 subjects from elementary mathematics to US history, computer science, and law, with a standard five-shot protocol; **code**, exemplified by HumanEval — 164 Python problems that ask the model to implement a function from its docstring, scored not by string matching but by unit tests, summarized as pass@$k$ (sample $k$ times, count the problem solved if any sample passes); and **math**, exemplified by GSM8K — 8.5K grade-school word problems that test multi-step reasoning, graded by comparing the final numeric answer. Zero-shot versus few-shot is a property of the prompt: worked examples demonstrate both the format and the reasoning pattern, and protocol choices (how many shots, which template, how answers are extracted) can inflate or erase gaps between models — a paper that does not pin them down cannot be compared.

A single benchmark measures one projection. Why organize a **family** of benchmarks along capability dimensions? Because progress is uneven across them: one model approaches human level on MMLU while failing GSM8K outright. A panel organized as capabilities × scenarios locates the weaknesses and tracks regressions.

### Contamination: when the test set leaks into the training set

Pretraining corpora are scraped from the web — and so are benchmark problems. When test data enters the training set, that is **contamination**: the model has seen the exact problem, the leaderboard inflates, and real capability has not moved. The GPT-3 technical report set the canonical procedure: flag any test example overlapping the training data on a 13-gram as potentially leaked, and separately evaluate a "clean" version of every benchmark — scores on the clean subsets came out visibly lower, confirming the concern is not paranoid.

Defenses come in three layers: **decontamination** — match n-grams of the test set against the training corpus and drop any document that hits; **canary strings** — BIG-bench embeds a unique GUID in every task file, so dataset builders can search for the string and excise the task wholesale; and **private held-out sets** — reserve problems that are never published and evaluate on them periodically, so public-leaderboard gaming cannot reach the real target. Note that n-grams only catch verbatim leakage; paraphrased or translated contamination is far harder to detect.

### Human evaluation and arenas

Open-ended generation (dialogue, writing) has no single correct answer, automatic metrics fail, and humans are the only ground truth. Human evaluation is the most faithful and the most expensive, with large inter-annotator variance and poor reproducibility. The scalable compromise is the **arena**: Chatbot Arena pairs models for anonymous side-by-side battles, crowdsourced users vote for the better answer, and after hundreds of thousands of votes an Elo (Bradley-Terry) rating ranks the models — open, cheap, and close to real usage, but with its own bias: voters reward fluency and agreeableness rather than correctness. Every evaluation channel has a blind spot, which is the point of the next section.

### Evaluation panels: HELM and Goodhart's law

The vernacular form of Goodhart's law: **when a measure becomes a target, it ceases to be a good measure.** Once a public leaderboard becomes the thing being chased, someone will optimize around it. Stanford's HELM (Holistic Evaluation of Language Models) is the engineered countermeasure: evaluation as a scenarios × metrics matrix, spanning scenarios such as question answering, reasoning, and summarization, reporting 7 metrics per scenario (accuracy, calibration, robustness, fairness, bias, toxicity, efficiency) and releasing all raw outputs. The result is not a column of ranks but a panel: which dimensions are strong, which regressed, all visible at a glance. The conclusion of an evaluation shifts from "who is first" to "who is strong where."

### Common pitfalls

- **Overfitting a single leaderboard**: optimizing around one benchmark raises the score without moving real capability — the cost of Goodhart's law.
- **Public test sets degrade with reuse**: problems that have served as both training signal and evaluation object accumulate "progress" that is partly contamination and overfitting; keep a private held-out set as the anchor.
- **Prompt sensitivity destabilizes rankings**: change the number of shots, the template wording, or the answer extraction, and the ordering shuffles; a comparison without a pinned protocol is no comparison.
- **Comparing PPL across tokenizers**: different vocabularies mean different information per token; perplexities are not directly comparable — convert to bits per byte.
- **Reading the average instead of the breakdown**: strong subjects prop up the mean across 57 MMLU subjects while weaknesses drown; only a panel-style breakdown exposes the holes.

### Practice and self-check

Return to [this lecture's item](/courses/cs336/learn/evaluation) for the comprehension questions: ev-q1 computes the perplexity $e^{3}$, ev-q2 probes the causes of and defenses against contamination, and ev-q3 asks why evaluation should be organized as a capability panel. The hands-on piece connects to [Assignment 3, Task 3, "Power-Law Fit of Scaling Laws"](/workspace/cs336/a3-scaling): the quantity you fit there is exactly the cross-entropy loss this page opens with — exponentiate any point $\mathcal{L}$ you computed and you have the model's perplexity.
