# Question Answering and Retrieval-Augmented Generation

> This page follows the official Stanford CS224n course materials (Winter 2023 lecture slides "Question Answering", delivered by John Hewitt, based on slides by Chris Manning and Danqi Chen; © the Stanford CS224n course staff). The Chinese translation was machine-assisted and human-revised; technical terms, formulas and code correspond paragraph by paragraph, with the English original authoritative. This unofficial translation is for internal, non-commercial study only.

## What is question answering?

Question answering (QA) aims to build systems that automatically answer questions posed by humans in natural language. The task predates deep learning: the earliest QA systems date back to the 1960s (Simmons et al., 1964), built on hand-written grammars and pattern matching. Today QA is embedded in search engines, voice assistants, and enterprise knowledge bases, and it is one of the most typical application shapes of large language models.

The official slides classify QA systems along three dimensions:

- Information source: what the system builds on — a passage of text, all web documents, knowledge bases, tables, images, and so on;
- Question type: factoid vs. non-factoid, open-domain vs. closed-domain, simple vs. compositional, and so on;
- Answer type: a short segment of text, a paragraph, a list, a yes/no decision, and so on.

The pre-neural highlight was IBM Watson beating human champions on the quiz show Jeopardy! in 2011, with a four-stage pipeline:

1. Question processing;
2. Candidate answer generation;
3. Candidate answer scoring;
4. Confidence merging and ranking.

In the deep learning era, almost all state-of-the-art QA systems are built on end-to-end training and pre-trained language models such as BERT. This page focuses on the most basic form — answering questions from unstructured text. Knowledge-base QA and visual QA are beyond this lecture's scope, but the skeleton of "first locate evidence, then compose an answer" carries over.

## Reading comprehension and SQuAD

Reading comprehension is the setting where, given a passage $P$ and a question $Q$, the system outputs an answer $A$, written (P, Q) → A. The official first example: a passage about Tesla's childhood and schooling asks "What language did Tesla study while in school?", and the answer German is stated in the text. The second example goes further: given a passage listing the linguistic groups of Karnataka, "Which linguistic minority is larger, Hindi or Malayalam?" — answer Hindi — requires comparing the 3.3% and 1.27% figures in the text.

Why care about reading comprehension? The official slides give three reasons. First, it has many practical applications. Second, it is an ideal testbed for how well computer systems understand language — as Wendy Lehnert put it in 1977: "Since questions can be devised to query any aspect of text comprehension, the ability to answer questions is the strongest possible demonstration of understanding." Third, many NLP tasks can be reduced to reading comprehension: rewrite the information-extraction triple (Barack Obama, educated_at, ?) into the question "Where did Barack Obama graduate from?" and attach a passage (Levy et al., 2017); semantic role labeling can be rewritten the same way (He et al., 2015).

The Stanford Question Answering Dataset (SQuAD, Rajpurkar et al., 2016) brought the task into the deep learning era:

- 100k annotated (passage, question, answer) triples — large-scale supervised data is a key ingredient for training effective neural models;
- passages are selected from English Wikipedia, usually 100–150 words;
- questions are crowd-sourced;
- each answer is a short segment of text (a span) in the passage — a limitation, since not all questions can be answered this way.

SQuAD was for years the most popular reading comprehension dataset, and it is "almost solved" today: the state of the art exceeds the estimated human performance — though the underlying task itself is not solved.

### Scoring SQuAD: exact match and F1

SQuAD is scored by two metrics: exact match (EM, 0 or 1) and F1 (partial credit). Because one question often admits several plausible answers, 3 gold answers are collected per dev/test example; the prediction is normalized first (remove a, an, the and punctuation, lowercase), compared against each gold, and the max score is kept, then averaged over all examples. The metrics are defined on word-level overlap:

$$P = \frac{|\,\text{pred} \cap \text{gold}\,|}{|\text{pred}|}, \qquad R = \frac{|\,\text{pred} \cap \text{gold}\,|}{|\text{gold}|}, \qquad F_1 = \frac{2 P R}{P + R}$$

The worked example from the official slides (recomputed in Python for this page): for "What did Tesla do in December 1878?" the three gold answers are left Graz, left Graz, and left Graz and severed all relations with his family, and the prediction is left Graz and severed. Word-level F1: against the first two golds {left, graz} the overlap is 2 words, precision 2/4 and recall 2/2, giving 0.6667; against the third gold the overlap is 4 words, precision 4/4 and recall 4/9, giving 0.6154. Hence EM = max{0, 0, 0} = 0 and F1 = max{0.67, 0.67, 0.61} = 0.67. Estimated human performance: EM = 82.3, F1 = 91.2.

### Other QA datasets

After SQuAD, a wave of datasets pushed the task toward more realistic conditions:

- TriviaQA: questions and answers come from trivia enthusiasts, paired with web paragraphs independently collected because they contain the answer and seem to discuss the question — but no one verified that the paragraph actually supports the answer (classic distant supervision);
- Natural Questions: questions drawn from frequently asked Google search queries, answers from Wikipedia paragraphs — a substring, yes, no, or "not present", verified by human annotation;
- HotpotQA: built for multi-hop reasoning over Wikipedia, combining information from two pages, e.g., "Which novel by the author of 'Armada' will be adapted as a feature film by Steven Spielberg?" — first recall the author of Armada, then answer Ready Player One.

## Neural models for reading comprehension

How do we solve SQuAD? First formalize the problem: the input is a passage $C = (c_1, \dots, c_N)$ and a question $Q = (q_1, \dots, q_M)$ (words from a vocabulary $V$), and the output is the start and end positions of the answer span, $1 \le \text{start} \le \text{end} \le N$ — the answer must be a contiguous span of the passage. Typical scales: $N$ is about 100 and $M$ about 15.

The 2016–2018 mainstream was the family of LSTM-plus-attention models: Attentive Reader (Hermann et al., 2015), Stanford Attentive Reader (Chen et al., 2016), Match-LSTM (Wang et al., 2017), BiDAF (Seo et al., 2017), the Dynamic Coattention Network DCN (Xiong et al., 2017), DrQA (Chen et al., 2017), R-Net, ReasoNet… From 2019 onward, fine-tuning BERT-style pre-trained models became the dominant approach.

### The Stanford Attentive Reader

The Stanford Attentive Reader (Chen, Bolton & Manning 2016) showed that a minimal architecture could reach the best results of its day, and DrQA later reused it directly as the reader for open-domain QA. Passage and question each pass through a bidirectional LSTM; the question side first applies attention pooling, compressing the $M$ question words into a single vector:

$$q = \sum_{j=1}^{M} b_j\, q_j, \qquad b_j = \frac{\exp(w \cdot q_j)}{\sum_{j'} \exp(w \cdot q_{j'})}$$

On the passage side, position $i$ then attends over the question, producing an attention-weighted question representation; finally two classifier heads score each position for "start" and "end", the scores are softmax-normalized, and the training objective maximizes the probability of the gold start and end positions:

$$P(\text{start} = i \mid C, Q) = \frac{\exp(s_i^{\text{start}})}{\sum_{j=1}^{N} \exp(s_j^{\text{start}})}, \qquad \mathcal{L} = -\log P(\text{start} = s^{*}) - \log P(\text{end} = e^{*})$$

The input features beyond word embeddings are deliberate (the DrQA recipe): GloVe 300-dimensional embeddings; one-hot POS and NER tags; unigram term frequency; three binary features for whether the passage word appears in the question (exact, uncased, lemma); and aligned question embeddings (letting car match vehicle). The official slides also note: a deep (three-layer) BiLSTM encoder works better.

### BiDAF: bidirectional attention flow

BiDAF (bidirectional attention flow, Seo et al., 2017) used the single weapon of attention to the fullest and became the standard baseline for years. The core idea: attention between passage and question should flow in both directions — "query to context" as well as "context to query". The first step computes an $N \times M$ similarity matrix with a small feed-forward network:

$$S_{ij} = w_{\text{sim}}^{\top}\, [\, c_i;\, q_j;\, c_i \odot q_j \,]$$

Then attention runs once in each direction:

$$\tilde{a}_i = \sum_{j=1}^{M} \frac{\exp(S_{ij})}{\sum_{j'} \exp(S_{i j'})}\, q_j, \qquad \tilde{c} = \sum_{i=1}^{N} \frac{\exp(\max_j S_{ij})}{\sum_{i'} \exp(\max_j S_{i' j})}\, c_i$$

The first equation is context-to-query (C2Q): each passage position gets a relevance-weighted question vector; the second is query-to-context (Q2C): the passage words most relevant to the question are aggregated into one query-aware passage vector. Together with elementwise products they form per-position features $[\, c_i;\, \tilde{a}_i;\, c_i \odot \tilde{a}_i;\, c_i \odot \tilde{c} \,]$, handed to the modeling layers and the output layer. The attention visualization in the official slides shows this "question word ↔ passage evidence" alignment directly.

### What do these neural models learn?

Chen, Bolton, and Manning (2016) sorted SQuAD questions by difficulty: easy questions (direct segment match) are 13%, paraphrasing questions (recognizing rephrasing) 41%, partial-extraction questions 19%, multi-sentence synthesis 2%, and hard/error questions 25%. On easy and paraphrasing questions, traditional feature-based classifiers come close to neural models; on partial-extraction and cross-sentence questions the neural model truly pulls ahead; on the hardest class, both fail. The gains of attention-based models come mostly from "aligning the question with passage evidence".

### The single-model leaderboard, early 2017

| Model | F1 |
| --- | --- |
| Logistic regression (baseline) | 51.0 |
| Fine-Grained Gating (Carnegie Mellon U) | 73.3 |
| Match-LSTM (Singapore Management U) | 73.7 |
| DCN (Salesforce) | 75.9 |
| BiDAF (UW & Allen Institute) | 77.3 |
| Multi-Perspective Matching (IBM) | 78.7 |
| ReasoNet (MSR Redmond) | 79.4 |
| DrQA (Chen et al., 2017) | 79.4 |
| R-Net (MSR Asia) | 79.7 |
| Google Brain / CMU (Feb 2018) | 88.0 |
| Human performance | 91.2 |
| Pretrained + finetuned models (circa 2021) | >93.0 |

The climb from 51 to 80 came from attention architectures; the 88 of early 2018 already carried the dividend of pretrained word vectors; the generation above 93 rides on the protagonist of the next section — pre-trained language models.

## BERT and the pre-training era

BERT is a deep bidirectional Transformer encoder pre-trained on large corpora (Wikipedia + BooksCorpus), with two pre-training objectives: masked language modeling (MLM) and next sentence prediction (NSP). BERT-base has 12 layers and 110M parameters; BERT-large has 24 layers and 330M.

For reading comprehension, the question is attached as segment A and the passage as segment B, and the answer is two endpoints predicted inside segment B:

$$P(\text{start} = i) = \frac{\exp(w_s^{\top} h_i)}{\sum_{j} \exp(w_s^{\top} h_j)}$$

where $h_i$ is BERT's hidden vector for passage word $i$. All BERT parameters (e.g., 110M) are optimized together with the newly introduced endpoint parameters (768 × 2 = 1536), and the results are striking; SQuAD thereby became the standard benchmark for testing pre-trained models. Dev-set scores (human performance is an estimate):

| Model | F1 | EM |
| --- | --- | --- |
| Human performance | 91.2 | 82.3 |
| BiDAF | 77.3 | 67.7 |
| BERT-base | 88.5 | 80.8 |
| BERT-large | 90.9 | 84.1 |
| XLNet | 94.5 | 89.0 |
| RoBERTa | 94.6 | 88.9 |
| ALBERT | 94.8 | 89.3 |

BiDAF vs. BERT-style models: two orders of magnitude more parameters (about 2.5M vs. 110M/330M); a stack of bidirectional LSTMs vs. a Transformer (no recurrence, easy to parallelize); BiDAF starts from GloVe and must learn everything else from supervision, while BERT enters fine-tuning armed with parameters learned from massive text. Pre-training is clearly a game changer — and expensive, which raises the next question: can we design pre-training objectives better suited to extractive QA?

### SpanBERT: pre-training designed for span prediction

SpanBERT (Joshi & Chen et al., 2020) offers two ideas: first, instead of randomly masking 15% scattered words, mask contiguous spans of words; second, use only the two endpoints of a span to predict all the masked words in between — compressing the span's information into its endpoints, which is exactly what extractive QA needs, "recovering the span from its endpoints".

The comparison chart in the official slides shows SpanBERT beating the corresponding BERT baselines consistently across seven extractive QA datasets — SQuAD 1.1, SQuAD 2.0, NewsQA, TriviaQA, SearchQA, HotpotQA, and Natural Questions — reaching F1 94.6 on SQuAD 1.1 against 92.6 for their own BERT.

### Is reading comprehension solved?

Surpassing humans on SQuAD does not mean reading comprehension is solved. Three counterexamples: adversarial examples — Jia and Liang (2017) added one plausible-sounding but irrelevant distractor sentence to passages and accuracy dropped sharply; cross-dataset generalization — a model trained on one dataset performs far worse on others (Sen & Saffari, 2020); behavioral testing — systematic CheckList perturbations (Ribeiro et al., 2020) such as changing a name or adding negation still break a BERT-large trained on SQuAD. Beating humans on average is a long way from actually understanding.

## Open-domain QA and the retriever-reader pipeline

Open-domain QA no longer assumes a given passage: all we hold is a large collection of documents (say, all of English Wikipedia); we do not know where the answer is, yet we must answer questions from any domain. This is much harder than reading comprehension — and much more practical — in contrast to closed-domain systems that handle questions under one specific domain (medicine, technical support).

DrQA (Chen et al., 2017) splits the problem into two stages:

$$f(\mathcal{D}, Q) \to \{P_1, \dots, P_K\}, \qquad g\big(Q, \{P_1, \dots, P_K\}\big) \to A$$

The retriever $f$ selects $K$ candidate passages for the question $Q$ from the document collection $\mathcal{D}$ ($K$ is pre-defined, e.g., 100), and the reader $g$ turns "question + candidate passages" into the answer — the latter being exactly the reading comprehension problem we just covered. DrQA's division of labor: the retriever is a standard TF-IDF information-retrieval sparse model (a fixed module); the reader is the neural reading comprehension model, trained on SQuAD and other distantly-supervised QA datasets — distant supervision means only (Q, A) pairs are available, and $P$ is matched automatically by treating passages that contain the answer as positives, yielding (P, Q, A). In the official demo, asked "How many of Warsaw's inhabitants spoke Polish in 1933?", the retriever recalls the Warsaw article and the reader extracts 833,500.

## From sparse to dense retrieval

DrQA's TF-IDF is the canonical sparse retrieval: documents are sparse "word → weight" vectors matched lexically through inverted indexes. It is fast, stable, and training-free, but its Achilles heel is vocabulary mismatch — a query about vehicle cannot retrieve car. Dense retrieval changes the representation: BERT encodes the question and the passage into dense vectors, and similarity is a dot product. The two routes side by side:

| | Sparse retrieval (TF-IDF / BM25) | Dense retrieval (dual encoder / DPR) |
| --- | --- | --- |
| Representation | sparse weight vectors over the vocabulary | BERT-grade dense vectors |
| Matching signal | exact lexical match with frequency weighting | semantic similarity; paraphrases match |
| Index | inverted index, training-free | nearest-neighbor index; must encode the whole corpus |
| Weakness | vocabulary mismatch; blind to paraphrase | training and encoding cost |
| Milestone | DrQA's fixed retriever | DPR and successors |

The hard part of dense retrieval is scale: English Wikipedia splits into roughly 21 million passages, all of which must be encoded and indexed for nearest-neighbor search, and the encoder must be trained well. DPR (dense passage retrieval, Karpukhin et al., 2020) made the key observation: no manual question-passage annotation is needed — train the dual encoder directly from existing question-answer pairs. Positive passages $p^{+}$ come from passages containing the answer (distant supervision); negatives come from other passages in the same training batch (in-batch negatives) plus hard negatives retrieved by BM25; the objective is a contrastive softmax:

$$\mathcal{L} = -\log \frac{\exp\big(\mathrm{sim}(q, p^{+})\big)}{\exp\big(\mathrm{sim}(q, p^{+})\big) + \sum_{i=1}^{m} \exp\big(\mathrm{sim}(q, p_i^{-})\big)}, \qquad \mathrm{sim}(q, p) = E_Q(q)^{\top} E_P(p)$$

A three-passage mini example makes the formula concrete (computed in Python for this page): suppose the question's dot product with the positive passage is 2.0 and with two negatives is 0.5 and -1.0. The positive's softmax probability is exp(2.0) / (exp(2.0) + exp(0.5) + exp(-1.0)) = 7.389 / 9.406 ≈ 0.786. Contrastive training keeps pushing this probability toward 1. The official conclusion: a trainable (BERT-based) dense retriever largely outperforms traditional information-retrieval models.

## Generative open-domain QA and RAG

The next evolution replaced extraction with generation. Fusion-in-Decoder (FID = DPR + T5; Izacard and Grave, 2020) showed that handing the retrieved passages to a generative model and generating the answer directly beats extracting from each passage. Two extreme routes drop one stage entirely: phrase indexing — encoding all ~60 billion Wikipedia phrases as dense vectors and doing only nearest-neighbor search at inference, with no reader model (Seo et al., 2019; Lee et al., 2020); closed-book QA — large language models pack knowledge into their parameters and answer open-domain questions without any explicit retriever (Roberts et al., 2020).

RAG (retrieval-augmented generation, Lewis et al., 2020) assembles retrieval and generation into one joint probabilistic model: for input $x$, the retriever (parameters $\eta$) defines a distribution over candidate documents $z$, the generator (parameters $\theta$) generates the output $y$ conditioned on the input and a document, and the result marginalizes over the top-K documents:

$$p(y \mid x) = \sum_{z \,\in\, \text{top-}K(p_\eta)} p_\eta(z \mid x)\, p_\theta(y \mid x, z), \qquad p_\eta(z \mid x) \propto \exp\big(d_\eta(x)^{\top} d_\eta(z)\big)$$

The retriever is the DPR-style dual encoder, and the generator is typically a pre-trained sequence-to-sequence model such as BART. Two variants by where marginalization happens: RAG-Sequence assumes one latent document for the whole output sequence and marginalizes at the sequence level; RAG-Token allows a different document for every generated token. Compared with packing all knowledge into parameters, RAG keeps knowledge explicitly in external documents: updates take effect immediately as the corpus changes, capacity is not tied to parameter count, and — crucially — answers can be attributed to specific documents that humans can verify.

### Hallucination and attribution

The official slides close with a live demo: an LLM QA system wired to web search is asked about a person's most-cited paper. The answer looks completely plausible — but (1) it is not his most cited paper, and (2) it does not have that many citations; worse, the web page it cites does not help either, supporting nothing. This is hallucination: the model is fluent and confident while the content contradicts fact or source, and "including a link" is not the same as "being grounded".

The countermeasures stand on two legs: first, ground the generation to retrieved evidence — RAG-style structures force the generator to speak from the documents, and retrieval quality and generation faithfulness can be measured and improved separately; second, require attribution (citation) — every claim should trace back to a concrete source, which retrieval-based systems support naturally and purely parametric closed-book models cannot. Combined with entailment-based consistency checks and human spot-checks, this is how "looks right" can become "verifiably right". The next lecture generalizes the same lesson to the evaluation of all text generation.

## Summary

The takeaways of this lecture:
- QA is classified by information source, question type, and answer type; reading comprehension (P, Q) → A is the basic form, scored by SQuAD's EM and F1, with F1 taking the max over gold answers at word level.
- Attention-based readers (Stanford Attentive Reader, BiDAF) first align "question words ↔ passage evidence", then predict answer endpoints; after fine-tuning BERT, SQuAD exceeds estimated human performance.
- Beating humans on average does not mean solved: adversarial examples, cross-dataset generalization, and behavioral testing all punch through.
- Open-domain QA = a retriever-reader pipeline (DrQA: TF-IDF retriever + neural reader + distant supervision).
- Sparse retrieval matches word forms and dies on vocabulary mismatch; DPR's dual encoder trains on QA pairs with a contrastive objective, and dense retrieval largely beats traditional IR.
- Generative QA and RAG merge the two stages into one joint model $p(y \mid x) = \sum_z p_\eta(z \mid x)\, p_\theta(y \mid x, z)$: external, updatable, attributable knowledge.
- Hallucination is the fatal threat to LLM QA; grounding and citation-based attribution are the current main line of defense.

## Further reading

- Rajpurkar et al.: [SQuAD: 100,000+ Questions for Machine Comprehension of Text](https://arxiv.org/pdf/1606.05250.pdf) (the SQuAD dataset paper).
- Seo et al.: [Bidirectional Attention Flow for Machine Comprehension](https://arxiv.org/pdf/1611.01603.pdf) (the BiDAF paper).
- Chen et al.: [Reading Wikipedia to Answer Open-domain Questions](https://arxiv.org/pdf/1704.00051.pdf) (the DrQA retriever-reader framework).
- Karpukhin et al.: [Dense Passage Retrieval for Open-Domain Question Answering](https://arxiv.org/pdf/2004.04906.pdf) (the DPR dual encoder and its contrastive objective).
- Lewis et al.: [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/pdf/2005.11401.pdf) (the RAG joint model).
- Ribeiro et al.: [Beyond Accuracy: Behavioral Testing of NLP Models with CheckList](https://arxiv.org/pdf/2005.04118.pdf) (behavioral testing; evidence that reading comprehension is not solved).
