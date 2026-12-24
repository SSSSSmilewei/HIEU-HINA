# Text Generation, Evaluation, and Hallucination

> This page follows the official Stanford CS224n course materials (Winter 2023 lecture slides "Natural Language Generation", delivered by Xiang Lisa Li, adapted from slides by Antoine Bosselut and Chris Manning; © the Stanford CS224n course staff). The Chinese translation was machine-assisted and human-revised; technical terms, formulas and code correspond paragraph by paragraph, with the English original authoritative. This unofficial translation is for internal, non-commercial study only.

## What is natural language generation?

Natural language processing has two sides: natural language understanding (NLU) and natural language generation (NLG). NLG is about systems that produce fluent, coherent, useful language output for human consumption — and deep learning is the engine of this generation of NLG systems.

Typical uses: machine translation (source-language utterances in, translated text out); digital assistants and dialogue systems (dialogue history in, responses out); summarization (long documents in, summaries out). More interesting directions include creative story generation, data-to-text (writing structured records into sentences — turning Craig's NFL statistics into "Craig finished his eleven NFL seasons with 8,189 rushing yards and 566 receptions for 4,911 receiving yards"), and visual description. ChatGPT is an NLG system — general-purpose, handling many generation tasks at once, even poetry.

## The task spectrum: from closed-ended to open-ended generation

NLG tasks line up on a spectrum of open-endedness: machine translation → summarization → task-driven dialogue → chitchat dialogue → story generation. Translation is the least open-ended end: given 当局已经宣布今天是节假日。 the reference translations are essentially the likes of "Authorities have announced a national holiday today.", "Authorities have announced that today is a national holiday.", and "Today is a national holiday, announced by the authorities." — the output space is not very diverse.

Toward the chitchat end, given "Hey, how are you?", all three of "Good! You?", "I just heard an exciting news, do you want to hear it?", and "Thx for asking! Barely surviving my hws." are perfectly good answers — the output space is getting more diverse. At the story end, "Write a story about three little pigs?" has essentially unbounded good outputs — the output space is extremely diverse.

The official definitions: in open-ended generation the output distribution still has high freedom; in non-open-ended generation the input mostly determines the output. One way to formalize the spectrum is entropy. This spectrum is the main thread of this lecture: the two classes of tasks need different decoding strategies and training methods.

## Autoregressive generation and its training

Neural text generation is autoregressive: at each time step $t$, the model reads the prefix $y_{<t}$ and outputs the next token $y_t$. The model $f$ produces a vector of scores $S = f(y_{<t}, \theta) \in \mathbb{R}^{|V|}$ over the vocabulary $V$, normalized by a softmax:

$$P(y_t = w \mid y_{<t}) = \frac{\exp(S_w)}{\sum_{w' \in V} \exp(S_{w'})}$$

Non-open-ended tasks (e.g., machine translation) usually use an encoder-decoder architecture: this autoregressive model serves as the decoder, with a bidirectional encoder in front reading the input. For open-ended tasks (e.g., story generation), the autoregressive model is often the only component.

Training uses maximum likelihood, one token at a time: at each time step the model predicts the true next token $y_t^{*}$ from the training data — a classification problem at each step.

$$\mathcal{L} = -\sum_{t=1}^{N} \log P(y_t^{*} \mid y_{<t}^{*})$$

This recipe is called teacher forcing — because each step resets the input back to the gold prefix. At inference time, the decoding algorithm $g$ decides how to select a token from the distribution: $y_t = g(P(y_t \mid y_{<t}))$. The "obvious" algorithm greedily picks the highest-probability token each step, but better generation has two main avenues: improve the decoding, and improve the training (improving training data and model architecture being the third).

## Decoding strategies

### Greedy decoding and beam search

Greedy decoding picks the highest-probability token of the distribution at each step:

$$y_t = \operatorname*{arg\,max}_{w \in V}\; P(y_t = w \mid y_{<t})$$

Beam search (covered in Lecture 7 on machine translation) likewise aims to maximize the whole-sequence log-probability, but keeps $b$ partial candidates in parallel and retains the top $b$ by total score after each expansion, exploring more broadly. Overall, maximum-probability decoding suits low-entropy tasks such as machine translation and summarization.

### In open-ended generation, the most likely string repeats itself

For open-ended tasks, greedy and beam search fail badly. The classic official demo (Holtzman et al., ICLR 2020): given the opening about a herd of unicorns speaking perfect English discovered in a remote, previously unexplored valley of the Andes, the maximum-probability continuation is an earnest passage in "PNAS paper" register, after which the phrase Universidad Nacional Autónoma de México (UNAM) begins to loop: UNAM/Universidad Nacional Autónoma de México/Universidad Nacional Autónoma de México/…

Why? A self-amplification effect: once a phrase appears, the model likes repeating it more and more. Scale does not fix it — a 175-billion-parameter language model still repeats. The deeper issue: for open-ended generation, "find the most likely string" is itself the wrong objective. Human text concentrates high probability on a few tokens at each step yet always keeps uncertainty; chaining together the per-step modes yields a string that neither looks human nor matches the uncertainty distribution of human text.

Ways to reduce repetition, from easy to hard: heuristics — don't repeat n-grams; different training objectives — the unlikelihood objective (Welleck et al., 2020, penalizing already-seen tokens) and coverage loss (See et al., 2017, stopping attention from dwelling on the same words); different decoding objectives — contrastive decoding (Li et al., 2022) searches for strings maximizing the large model's log-probability minus the small model's:

$$\mathrm{score}(x) = \log p_{\text{large LM}}(x) - \log p_{\text{small LM}}(x)$$

### Pure sampling and temperature

Since deterministic optimization fails, bring in randomness: sample from the model distribution at each step.

$$y_t \sim P(y_t = w \mid y_{<t})$$

Sampling means any token can be drawn — after "He wanted to go to the", all of restroom, grocery store, airport, bathroom, beach, doctor, hospital, pub, gym are candidates. The problem with pure sampling is the long tail: natural language distributions are heavy-tailed; individually the clearly-wrong tokens carry tiny probability, but collectively they amount to considerable mass — sampling will eventually step on one.

Temperature adds a hyperparameter $\tau$ to the softmax, reshaping the distribution before sampling:

$$P_t^{(\tau)}(y_t = w) = \frac{\exp(S_w / \tau)}{\sum_{w' \in V} \exp(S_{w'} / \tau)}$$

$\tau > 1$ makes the distribution flatter and outputs more diverse; $\tau < 1$ makes it spikier and outputs more conservative; the temperature knob works for both sampling and beam search. A small example computed in Python: with four token scores $S = (2.0,\ 1.2,\ 0.3,\ -0.5)$, the distributions under three temperatures are:

| Token | τ=1.0 | τ=0.7 | τ=1.5 |
| --- | --- | --- | --- |
| w1 | 0.5834 | 0.6968 | 0.4768 |
| w2 | 0.2621 | 0.2222 | 0.2797 |
| w3 | 0.1066 | 0.0614 | 0.1535 |
| w4 | 0.0479 | 0.0196 | 0.0900 |

Lowering the temperature from 1.0 to 0.7 lifts the top token from 0.5834 to 0.6968 and nearly wipes out the tail; raising it to 1.5 flattens everything. In everyday practice τ ≈ 0.7 is the most common compromise — enough to cut the noisy tail without killing diversity.

### Top-k sampling

The direct patch on pure sampling is top-k sampling (Fan et al., 2018; Holtzman et al., 2018): sample only among the k highest-probability tokens and drop the rest. k = 50 is common (but it's up to you). Larger k yields more diverse but riskier outputs; smaller k safer but more generic.

But top-k has an inborn awkwardness: the real distributions are dynamic. On steps where the distribution is flat, a fixed small k removes many viable options (cutting off too quickly); on steps where it is peaked, a fixed large k lets in many bad options (cutting off too slowly). How much to keep should never have been a constant.

### Nucleus (top-p) sampling

Nucleus sampling (Holtzman et al., ICLR 2020) lets the distribution itself decide how much to keep: take the smallest set of tokens whose cumulative probability reaches p (the nucleus), renormalize, and sample within it:

$$V_t^{(p)} = \min\Big\{\, V' \subseteq V \;:\; \sum_{w \in V'} P_t(y_t = w \mid y_{<t}) \ge p \,\Big\}$$

When the distribution is flat the nucleus holds many tokens; when it is peaked, few — the set size adapts to the distribution's shape. Two later variants of the same idea: typical sampling (Meister et al., 2022, reweighting scores by the distribution's entropy) and epsilon sampling (Hewitt et al., 2022, thresholding a minimum valid probability).

### Re-ranking

What if the decoded string is bad? Re-ranking: decode a bunch of candidates (10 is a common number), define a score approximating quality, and re-select by that score. The simplest score is (low) perplexity — but careful: repetitive utterances get precisely low perplexity. Re-rankers can score many properties: style (Holtzman et al., 2018), discourse (Gabriel et al., 2021), entailment/factuality (Goyal et al., 2020), logical consistency (Lu et al., 2020), and more; beware poorly-calibrated re-rankers; multiple re-rankers can be composed.

| Strategy | How the next token is chosen | Intuition |
| --- | --- | --- |
| Greedy | always the highest-probability token | fast, deterministic, repetition-prone |
| Beam search | keeps b partial candidates, ranks by total sequence log-prob | fits low-entropy tasks (MT, summarization) |
| Pure sampling | draw from the full distribution | free, but the long tail hides bad tokens |
| Top-k | sample only among the top-k tokens | trims the tail; k is fixed regardless of shape |
| Nucleus (top-p) | sample from the smallest set with cumulative probability ≥ p | the set size adapts to the distribution |
| Temperature | rescale the distribution by τ before choosing | τ<1 safer, τ>1 wilder; stacks with the above |

The takeaways of this decoding section: decoding remains an open problem in NLG; different decoding algorithms are the means of injecting different biases into generation; a good share of the most impactful NLG advances of recent years came from simple but effective modifications to decoding algorithms.

## Training-side problems and remedies

Repetition is only the symptom; the disease is in training. Maximum likelihood learns bad modes of the text distribution (diversity issues); one level deeper lies exposure bias.

### Exposure bias

Under teacher forcing, the model's input at each training step is the gold context written by humans; at generation time the input is the model's own previously decoded tokens — training and inference consume different things:

$$\mathcal{L}_{\text{TF}} = -\log P(y_t^{*} \mid y_{<t}^{*}) \qquad \text{vs.} \qquad \mathcal{L}_{\text{gen}} = -\log P(y_{t} \mid \hat{y}_{<t})$$

During training a wrong step costs nothing — the next input resets to the gold prefix; during generation the model must live with every mistake, and it has never learned to recover from its own bad samples.

- Scheduled sampling (Bengio et al., 2015): with probability p, feed the model's own decoded token instead of the gold token as the next input, increasing p over training; helps in practice, but the training objective becomes strange;
- DAgger (Ross et al., 2011): at intervals during training, generate sequences from the current model and add them, with corrected labels, to the training set — essentially a variant of the same idea;
- Retrieval augmentation (Guu & Hashimoto et al., 2018): first retrieve a prototype sequence from a corpus of human-written text (e.g., a dialogue response), then learn to edit it by adding, removing, and modifying tokens — the output stays more human-like;
- Reinforcement learning: cast generation as a Markov decision process — the state is the model's representation of the context, actions are the words that can be generated, the policy is the decoder, and rewards come from an external score; reward the behaviors you want (go study CS 234).

### Where rewards come from: metrics, behaviors, and human preference

The most ready-made source of reward functions is evaluation metrics: BLEU for machine translation (Ranzato et al., 2016; Wu et al., 2016), ROUGE for summarization (Paulus et al., 2018; Celikyilmaz et al., 2018), CIDEr for image captioning (Rennie et al., 2017) and SPIDEr (Liu et al., 2017). But beware of gaming the reward: metrics are merely proxies for generation quality. The lesson of Wu et al. (2016) is worth memorizing: "even though RL refinement can achieve better BLEU scores, it barely improves the human impression of the translation quality."

Rewards can also be tied to specific behaviors: cross-modality consistency in captioning (Ren et al., 2017), sentence simplicity (Zhang & Lapata, 2017), temporal consistency (Bosselut et al., 2018), utterance politeness (Tan et al., 2018), formality (Gong et al., 2019). The heaviest weight is human preference: RLHF — humans rank generated texts by preference, a reward function is learned from the rankings, and RL follows; this is the technique behind ChatGPT (Ziegler et al., 2019; Stiennon et al., 2020), covered in [Lecture 10: Prompting, Instruction Finetuning, and RLHF](/courses/cs224n/learn/prompting-rlhf).

The training-side takeaways: teacher forcing is still the main algorithm for training text generation models; exposure bias makes models lose coherence easily — either teach them to recover from their own bad samples (scheduled sampling, DAgger), or don't let them generate bad text to begin with (retrieval + editing); RL lets models learn behaviors rewarded by human preference or metrics.

## Perplexity

The intrinsic metric of a language model is perplexity (PPL): for test text $W = (w_1, \dots, w_N)$, take the geometric mean of the probability the model assigns to it, then invert:

$$\mathrm{PPL}(W) = P(w_1, \dots, w_N)^{-1/N} = \exp\Big(-\frac{1}{N} \sum_{i=1}^{N} \log P(w_i \mid w_{<i})\Big)$$

Intuitively, PPL is "how many tokens the model hesitates over per step on average"; it is the exponential of the average negative log-likelihood, i.e., the exponential of entropy. A mini example (computed in Python): with model probabilities 0.7, 0.5, and 0.8 for three tokens, the product is 0.28 and PPL = 0.28 raised to -1/3 ≈ 1.53 — on average the model hesitates among about 1.5 "effective tokens" per step; the corresponding average per-token negative log-likelihood is (-ln 0.7 - ln 0.5 - ln 0.8)/3 ≈ 0.424.

Three disciplines for using PPL: it is comparable only on the same data with the same tokenizer (changing tokenization breaks comparability); low PPL does not directly mean good generation — repetitive strings get extremely low PPL — so it can rank language models and score re-rankers but cannot serve as a sufficient criterion of generation quality; for open-ended tasks, read it together with the content metrics and human evaluation below.

## Word-overlap metrics: BLEU and ROUGE

The content-overlap family (BLEU, ROUGE, METEOR, CIDEr, etc.) measures the lexical similarity between generated and gold-standard human text: fast, efficient, and everywhere. This section uses the running pair from the official slides — reference "They walked to the grocery store." versus generation "The woman went to the hardware store.".

### The BLEU formula

BLEU (the machine-translation standard) has two parts: modified n-gram precision $p_n$ and the brevity penalty BP. $p_n$ counts how many of the generation's n-grams also appear in the reference, with clipping (a matching n-gram cannot be credited more times than it occurs in the reference — preventing "the the the" from racking up score); BP penalizes overly short outputs. BLEU-4 is the geometric mean of the modified precisions for n = 1 to 4, multiplied by BP:

$$\mathrm{BLEU} = \mathrm{BP} \cdot \exp\Big(\sum_{n=1}^{4} \frac{1}{4} \log p_n\Big), \qquad \mathrm{BP} = \begin{cases} 1 & c > r \\ \exp(1 - r/c) & c \le r \end{cases}$$

where c is the generation length and r the reference length. A minimal example computed in Python: reference "the cat sat on the red mat" (7 words), generation "the cat sat on the old mat" (7 words). Modified precisions: p1 = 6/7, p2 = 4/6, p3 = 3/5, p4 = 2/4 (only old is absent from the reference); c = r = 7, so BP = 1, and BLEU-4 = (6/7 × 4/6 × 3/5 × 2/4) raised to 1/4 ≈ 0.643.

### The ROUGE formula

ROUGE (the summarization standard) swaps the precision view for recall: ROUGE-N measures how many of the reference's n-grams are covered by the generation (with the same clipping):

$$\mathrm{ROUGE}\text{-}N = \frac{\sum_{S \in \mathrm{Refs}} \sum_{g_n \in S} \mathrm{Count}_{\mathrm{clip}}(g_n)}{\sum_{S \in \mathrm{Refs}} \sum_{g_n \in S} \mathrm{Count}(g_n)}$$

ROUGE-L switches to the longest common subsequence (LCS): with $R_{\mathrm{lcs}} = \mathrm{LCS}(X, Y)/m$ and $P_{\mathrm{lcs}} = \mathrm{LCS}(X, Y)/n$ (m and n are the two lengths) it forms an F-measure $F_{\mathrm{lcs}}$ that tolerates small word-order perturbations; ROUGE-S counts skip-bigrams that may skip over words.

### Known flaws

The fatal flaw of word-overlap metrics: no concept of semantic relatedness. The memorable official slide — four answers to "Are you enjoying the CS224N lectures?" with their word-overlap scores:

| Answer | Word-overlap score | Human judgment |
| --- | --- | --- |
| Heck yes! | 0.61 | correct |
| Yes! | 0.25 | correct |
| Yup. | 0 | correct (false negative) |
| Heck no! | 0.67 | wrong (false positive) |

"Yup." is perfectly correct yet scores 0 (false negative), while "Heck no!" says the opposite yet scores highest (false positive) — because Heck and yes collide with the reference's word surface. Moreover, this family is not even ideal for machine translation, and it degrades progressively as tasks open up: worse for summarization (longer outputs are harder to measure), much worse for dialogue, much much worse for story generation — whose long sequences can even make you believe the scores are decent. For open-ended generation, word-overlap metrics largely fail.

## Model-based metrics

Since word overlap does not understand semantics, use learned representations to measure semantic similarity. Word level: Embedding Average (Liu et al., 2016), Vector Extrema (Liu et al., 2016), MEANT (Lo, 2017), YISI (Lo, 2019), Word Mover's Distance (Kusner et al., 2015); contextual level: BERTScore (Zhang et al., 2020) uses pre-trained contextual embeddings from BERT and matches words in candidate and reference sentences by cosine similarity — no more n-gram bottleneck, with pretrained embeddings and fixed distance metrics.

Going further: sentence-level Sentence Movers Similarity (Clark et al., 2019, lifting Word Mover's Distance onto sentence embeddings); regression-style BLEURT (Sellam et al., 2020, a regressor over BERT that directly outputs to what extent the candidate text is grammatical and conveys the meaning of the reference); distribution-level MAUVE (Pillutla et al., 2022, computing the information divergence between the generated-text distribution and the human-text distribution in a quantized embedding space — aimed at open-ended generation with no single reference). Model-based metrics correlate better with human judgment, but their behavior is not interpretable.

Then how do we evaluate an evaluation metric? The official answer: by its correlation with human evaluation (Liu et al., 2016) — human judgment is the gold standard.

## Human evaluation and unit tests

### Human evaluation

Where automatic metrics fall short, the final court is human. Human evaluation is the most important form of evaluation for text generation systems, and the gold standard for developing new automatic metrics — new metrics must correlate well with human evaluations. Humans can score overall or along specific dimensions:

- Fluency
- Coherence / consistency
- Factuality and correctness
- Commonsense
- Style / formality
- Grammaticality
- Typicality
- Redundancy

One caution: human scores from differently conducted studies cannot be compared directly — even when the studies claim to evaluate the same dimensions. And human evaluation is far from perfect: slow, expensive, inconsistent, not reproducible; annotators can be illogical and misinterpret the question; and they judge precision, not recall (they only see the samples you show them).

### Unit tests and behavioral testing

Software engineering experience transfers directly: test the model like a program (CheckList, Ribeiro et al., 2020). Three families of tests: minimum functionality tests (MFT, probing one capability in isolation, e.g., does negation break the answer); invariance tests (INV, perturbations that should not change the output, e.g., swapping person or place names); directional expectation tests (DIR, perturbations that should change the output in the expected direction, e.g., adding negation). In the CheckList experiment cited in the previous lecture, a BERT-large trained on SQuAD fails massively under such systematic perturbations — a high average score is not the same as correct behavior.

Automatic judges can also be learned from human feedback: ADEM (Lowe et al., 2017) learns a scoring model for dialogue systems from human judgments; HUSE (Hashimoto et al., 2019) measures the similarity between the model's output distribution and the human reference distribution; evaluation can also be made interactive — humans converse with the model and evaluate all axes through the interaction (Lee et al., 2022).

The takeaways of this evaluation section:
- Content overlap metrics are a good starting point, but not good enough on their own;
- Model-based metrics correlate better with human judgment, but their behavior is not interpretable;
- Human judgments are critical — but humans are inconsistent themselves;
- In many cases, the best judge of output quality is you: look at large samples of your model's generations instead of trusting numbers alone, and publicly release large samples of the output of systems you build.

## Hallucination: detection and mitigation

The ethics section of the official slides displays the live wounds of today's NLG systems: ChatGPT is heavily filtered to avoid generating toxic content, yet jailbreaks exist; and even the most well-behaved answers still contain factual errors. Such fluent, confident output that contradicts fact or source is hallucination.

Why hallucination? Every piece of this lecture's puzzle contributes: maximum likelihood rewards "sounds human" but never penalizes "unfaithful"; teacher forcing means the model never sees its own mistakes; the self-amplification of decoding favors repetitive, confident ruts; and packing world knowledge into parameters guarantees staleness, unauditability, and unattributability.

Four main lines of detection: grounding checks — use natural language inference / entailment models to verify, claim by claim, that the output is entailed by the source text (or by retrieved evidence), called faithfulness evaluation in summarization and QA; sampling self-consistency — sample multiple answers to the same question and check whether key facts are stable; demand citations, then check one by one whether they actually support the claims; calibration — teach the model that it knows what it doesn't know, and abstain when uncertain.

Mitigation also comes in four moves: grounding — anchor generation to retrieved or given text; the faithfulness constraints of summarization and the RAG approach to open-domain QA (previous lecture) are this idea, and with evidence in view there is less room to invent; citation (attribution) — require every claim to carry a verifiable source, which retrieval-based systems support naturally and purely parametric closed-book models cannot; training side — use RLHF, factuality rewards, and faithfulness constraints to make "not fabricating" a rewarded behavior; decoding and re-ranking — factuality / entailment re-rankers pull outputs from "sounds right" toward "verifiably right".

The same ethics section adds: NLG systems inherit harmful biases from language corpora — they repeat negative stereotypes when prompted (Sheng et al., 2019); universal adversarial triggers (Wallace et al., 2019) can unleash extremely toxic content with a few characters; seemingly innocuous prompts can degenerate into toxic text (Gehman et al., 2020). Before shipping, think about what you are building: is the output harmless, is it robust to trigger words, how will users interact with it (Zellers et al., 2019).

## Summary

The takeaways of this lecture:
- NLG tasks form a spectrum by open-endedness: translation → summarization → task dialogue → chitchat → story generation; open-ended and non-open-ended tasks need different decoding and training.
- Maximum-probability decoding suits low-entropy tasks; in open-ended generation greedy/beam search repeats (self-amplification), eased by different training objectives (unlikelihood, coverage) or decoding objectives (contrastive decoding).
- The decoding spectrum: greedy, beam search, pure sampling, temperature rescaling, top-k, nucleus top-p (set size adapts to the distribution), typical / epsilon sampling, and re-ranking.
- Exposure bias: training consumes gold prefixes, inference consumes the model's own outputs; remedies include scheduled sampling, DAgger, retrieval + editing, and RL (rewards from metrics, behaviors, or RLHF's human preference).
- Perplexity = the inverse of the geometric mean of probability = the exponential of average negative log-likelihood; comparable only on the same data and tokenization; low PPL does not mean good generation.
- BLEU = geometric mean of modified n-gram precisions × brevity penalty; ROUGE is recall-oriented; neither has any notion of semantics, and both degrade as tasks open up.
- Model-based metrics (BERTScore, BLEURT, MAUVE) track human judgment better; human evaluation is the gold standard but costly and unstable; unit tests (CheckList) test model behavior like software.
- Hallucination: detect by grounding checks, self-consistency, citation verification, and abstention calibration; mitigate by grounding, citation, RLHF, and factuality re-ranking.

## Further reading

- Holtzman et al.: [The Curious Case of Neural Text Degeneration](https://arxiv.org/pdf/1904.09751.pdf) (the source of repetition, self-amplification, and nucleus sampling).
- Fan et al.: [Hierarchical Neural Story Generation](https://arxiv.org/pdf/1805.04833.pdf) (top-k sampling).
- Welleck et al.: [Neural Text Generation with Unlikelihood Training](https://arxiv.org/pdf/1908.04319.pdf) (the unlikelihood objective).
- Liu et al.: [How NOT To Evaluate Your Dialogue System](https://arxiv.org/pdf/1603.08023.pdf) (word-overlap metrics failing on dialogue; human evaluation as the gold standard).
- Zhang et al.: [BERTScore: Evaluating Text Generation with BERT](https://arxiv.org/pdf/1904.09675.pdf) (BERTScore).
- Pillutla et al.: [MAUVE: Measuring the Gap Between Neural Text and Human Text using Divergence Frontiers](https://arxiv.org/pdf/2102.01434.pdf) (MAUVE).
- Ribeiro et al.: [Beyond Accuracy: Behavioral Testing of NLP Models with CheckList](https://arxiv.org/pdf/2005.04118.pdf) (behavioral / unit testing).
