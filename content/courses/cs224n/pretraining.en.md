# Pretrained Language Models: BERT, GPT, and T5

> This page follows the official Stanford CS224n course slides (Winter 2023, Lecture 9: Pretraining, © the Stanford CS224n course staff, welcome to use with appreciation per the official statement). The Chinese translation was machine-assisted and human-revised; technical terms, formulas and code correspond paragraph by paragraph. The English original is authoritative. This unofficial translation is for internal, non-commercial study only.

## Word structure and subword modeling: byte-pair encoding

The models we have seen so far sit on an implicit vocabulary assumption: build a fixed vocabulary of tens of thousands of words from the training set, and map every word unseen at training time to a single UNK token. The assumption is already shaky for English and makes even less sense for many other languages: many languages have complex word morphology, with the effect of more word types, each occurring fewer times. The course example is the Swahili verb ambia ("to tell"): it has hundreds of conjugations, each encoding information such as tense, mood, definiteness, negation, and properties of the object — a fixed vocabulary plus UNK cannot cover this long tail.

Subword modeling is a family of methods for reasoning about structure below the word level (parts of words, characters, bytes). The dominant modern paradigm is to learn a vocabulary of subword tokens and, at both training and testing time, to split each word into a sequence of known subwords. Byte-pair encoding (BPE) is a simple, effective strategy for defining such a vocabulary:

- Step 1: start from a vocabulary of single characters, plus an end-of-word symbol.
- Step 2: find the most frequent adjacent pair of symbols (a, b) in the corpus and add the concatenation ab as a new subword.
- Step 3: replace all occurrences of the pair with the new subword and repeat until the vocabulary reaches the target size.

BPE was originally introduced into NLP for machine translation (Sennrich et al., 2016); the similar WordPiece (Wu et al., 2016) is used by later pretrained models. After subword segmentation, common words end up whole in the subword vocabulary, while rarer words are split into (sometimes intuitive, sometimes not) components; in the worst case a word is split into as many subwords as it has characters. The contrast between the fixed-vocabulary recipe and the subword recipe:

| Type | Word | Fixed vocabulary | Subwords |
| --- | --- | --- | --- |
| Common word | hat | hat (vocabulary index) | hat |
| Common word | learn | learn (vocabulary index) | learn |
| Variation / misspelling | taaaaasty | UNK | taa## aaa## sty |
| Variation / misspelling | laern | UNK | la## ern## |
| Novel item | Transformerify | UNK | Transformer## ify |

## From static word vectors to contextual representations

Recall the adage from the beginning of the course, "You shall know a word by the company it keeps" (J. R. Firth, 1957): it summarizes distributional semantics and motivated word2vec. But Firth said something sharper in 1935: the complete meaning of a word is always contextual, and no study of meaning apart from a complete context can be taken seriously. In the sentence "I record the record", the two instances of record mean different things, yet static word embeddings give them the very same vector. Context-dependent meaning calls for context-dependent representation.

The standard setup circa 2017: start from pretrained word embeddings (which carry no context at all), then learn how to incorporate context into an LSTM or Transformer while training on the downstream task. Two issues follow: first, the training data of the downstream task (question answering, say) must be sufficient to teach all the contextual aspects of language; second, most parameters in the network are randomly initialized — the knowledge of how to represent language has to be relearned from the task dataset, which is expensive and wasteful.

The first influential contextual-representation model, ELMo (Embeddings from Language Models, Peters et al., 2018), pushed pretraining one step forward: pretrain a bidirectional LSTM language model. The forward language model predicts each word from its left context, the backward language model from its right context, and the two are pretrained jointly on a large corpus, with the objective being the sum of the negative log-likelihoods of both directions:

$$
\mathcal{L}_{\text{biLM}}(\theta) = \sum_{t=1}^{T} \Big[\, -\log p\big(w_t \mid w_1, \dots, w_{t-1};\, \overrightarrow{\theta}\,\big) \;-\; \log p\big(w_t \mid w_{t+1}, \dots, w_T;\, \overleftarrow{\theta}\,\big) \Big]
$$

The vector ELMo assigns to word $w_k$ is no longer a single static vector: concatenate each LSTM layer's forward hidden state $\overrightarrow{h}_k^{(j)}$ with its backward hidden state $\overleftarrow{h}_k^{(j)}$ into $h_k^{(j)}$, then take a learnable weighted combination over all $2L+1$ layers (including the word-embedding layer):

$$
\text{ELMo}(w_k) = \gamma \sum_{j=0}^{L} s_j\, h_k^{(j)}, \qquad h_k^{(j)} = \big[\, \overrightarrow{h}_k^{(j)} ;\, \overleftarrow{h}_k^{(j)} \,\big]
$$

Here $s_j$ are softmax-normalized layer weights and $\gamma$ is a task-specific learnable scalar; downstream tasks freeze ELMo and feed its contextual vectors directly into the task model. For the first time the same word gets a vector that varies across sentences, and the two readings of "I record the record" are handled correctly. LSTM capacity for long-range modeling and training parallelism were limited, though; the real explosion of contextual representations had to await the Transformer and the idea of pretraining whole models: in modern NLP, all (or almost all) parameters of the network are initialized via pretraining, and pretraining methods hide parts of the input and train the model to reconstruct them. This one recipe delivers three things at once: strong representations of language, good parameter initializations for strong NLP models, and a probability distribution over language that we can sample from.

The slides use a series of fill-in-the-blank examples to show what reconstructing the input can teach — a single blank already tests knowledge from syntax to common sense:

- Stanford University is located in __________, California. — trivia (world knowledge)
- I put ___ fork down on the table. — syntax
- The woman walked across the street, checking for traffic over ___ shoulder. — coreference
- I went to the ocean to see the fish, turtles, seals, and _____. — lexical semantics / topic
- Overall, the value I got from the two hours watching it was the sum total of the popcorn and the drink. The movie was ___. — sentiment
- Iroh went into the kitchen to make some tea. Standing next to Iroh, Zuko pondered his destiny. Zuko left the ______. — some (basic) reasoning
- I was thinking about the sequence that goes 1, 1, 2, 3, 5, 8, 13, 21, ____ — some basic arithmetic (the next term is 34, the next Fibonacci number)

## Pretraining through language modeling and the pretrain/finetune paradigm

The earliest "pretrain a whole model" recipe used exactly the language modeling task we already know (Dai and Le, 2015): model $p_\theta(w_t \mid w_{1:t-1})$, the probability distribution over words given their past context — and there is lots of data for this (in English, at least). Take a large corpus, train a neural network (a Transformer, an LSTM, ...) to do language modeling on it, and save the resulting network parameters.

$$
p_\theta(w_1, w_2, \dots, w_T) = \prod_{t=1}^{T} p_\theta\big(w_t \mid w_1, \dots, w_{t-1}\big)
$$

$$
J_{\text{LM}}(\theta) = -\frac{1}{T} \sum_{t=1}^{T} \log p_\theta\big(w_t \mid w_1, \dots, w_{t-1}\big)
$$

The pretraining/finetuning paradigm uses pretraining as parameter initialization for downstream tasks: step 1, pretrain — lots of text, learning general things; step 2, finetune — not many labels, adapting to the task. This is also the winning formula of the BERT era: pretrain once, finetune many times.

From the "training neural networks" perspective, why should this help? Pretraining approximately solves $\min_\theta \mathcal{L}_{\text{pretrain}}(\theta)$ and yields $\hat{\theta}$; finetuning then approximately solves $\min_\theta \mathcal{L}_{\text{finetune}}(\theta)$ starting from $\hat{\theta}$. The likely reasons it works: stochastic gradient descent sticks (relatively) close to $\hat{\theta}$ during finetuning, so (1) the finetuning local minima near $\hat{\theta}$ tend to generalize well, and (2) the gradients of the finetuning loss near $\hat{\theta}$ may propagate nicely. Pretraining delivers optimization into a starting region that is both easy to learn from and generalizes well.

## Three architectures, three pretraining objectives

The architecture dictates the pretraining objective: what the model can and cannot see determines which self-supervised task makes sense, and which use cases come naturally. This lecture splits pretrained models into three families:

| Architecture | Context visibility | Pretraining objective | Representative model | Natural use cases |
| --- | --- | --- | --- | --- |
| Encoder | Bidirectional, sees future words | Masked language modeling | BERT | Sentence/document classification, tagging |
| Encoder-decoder | Encoder bidirectional, decoder left-to-right | Span corruption (denoising) | T5 | Text-to-text transformation (translation, summarization, QA) |
| Decoder | Left-to-right only | Autoregressive language modeling | GPT series | Free-form generation, dialogue, in-context learning |

The rest of this page follows these three lines: encoders first (BERT), then encoder-decoders (T5), and finally decoders (GPT, together with the in-context learning and scaling questions they lead to). Decoder pretraining is the plainest of the three — it is exactly the language-modeling objective written above; the real puzzle is how to pretrain the encoders and encoder-decoders that can see the future.

## BERT: masked language modeling and next sentence prediction

Encoders get bidirectional context and can condition on future words, so they cannot do language modeling at all — the future would leak the answer. The proposal of Devlin et al., 2018 is the Masked LM: mask out a random 15% or so of the (sub)word tokens in the input and have the model predict them back. With $\tilde{x}$ denoting the masked version of input $x$, we are learning $p_\theta(x_i \mid \tilde{x})$, and the loss is added only at the masked positions:

$$
h_1, \dots, h_T = \text{Encoder}_\theta\big(\tilde{x}_1, \dots, \tilde{x}_T\big)
$$

$$
\mathcal{L}_{\text{MLM}}(\theta) = -\sum_{i \in M} \log \frac{\exp\big(h_i^{\top} e_{x_i}\big)}{\sum_{w \in V} \exp\big(h_i^{\top} e_w\big)}
$$

Here $M$ is the set of masked positions and $e_w$ is the output embedding for word $w$. BERT deliberately avoids replacing every selected token with [MASK]: of the selected 15%, 80% are replaced with [MASK], 10% with a random token, and 10% keep the original word (which the model must still predict). A concrete accounting (verified in Python): for an input of 200 tokens, about 30 are selected, of which 24 become [MASK], 3 are replaced with random words, and 3 stay unchanged. The rationale: if the masked positions always showed [MASK], the model could get complacent and not build strong representations of non-masked words — yet no [MASK] is ever seen at finetuning time. The 80/10/10 recipe keeps every position effectively supervised.

Beyond the Masked LM, BERT's pretraining input is two separate contiguous chunks of text, and the model is also trained to predict whether the second chunk follows the first or is randomly sampled — this is next sentence prediction (NSP). Later work (Liu et al., 2019, i.e., RoBERTa) argues that NSP is not necessary: dropping it and simply training longer works just as well. The NSP-vs-MLM dispute is a footnote in the debate over pretraining objectives; the real weight lies in data and compute.

BERT's input format is [CLS] sentence A [SEP] sentence B [SEP]. The [CLS] token has nothing to do with the text itself; its job is to pool the whole sequence into a single vector: at finetuning time one typically takes the top-layer hidden state of [CLS], attaches a randomly initialized linear layer $y \sim A h_{[\text{CLS}]} + b$, and trains the whole network with cross-entropy. The [SEP] tokens separate sentence A from sentence B, naturally supporting sentence-pair tasks (paraphrase detection, natural language inference). Any task with a fixed label space can be cast into this "single sentence / sentence pair + [CLS] classification" form.

Two model cards were released: BERT-base, 12 layers, 768-dim hidden states, 12 attention heads, 110 million parameters; BERT-large, 24 layers, 1024-dim, 16 heads, 340 million parameters. Pretraining data: BooksCorpus (800 million words) and English Wikipedia (2,500 million words). Pretraining is expensive and impractical on a single GPU — BERT was pretrained with 64 TPU chips for a total of 4 days; finetuning is practical and common on a single GPU: pretrain once, finetune many times. Finetuned BERT led to new state-of-the-art results on a broad range of tasks: QQP (Quora paraphrase questions), QNLI (inference over question-answering data), SST-2 (sentiment analysis), CoLA (linguistic acceptability), STS-B (semantic textual similarity), MRPC (Microsoft paraphrase corpus), and RTE (a small natural-language-inference corpus).

Pretrained encoders have a clear boundary though: if your task involves generating sequences, consider a pretrained decoder. BERT-style encoders do not naturally lead to nice autoregressive, one-word-at-a-time generation — the masked objective never ties "the next token" to "the tokens already generated", so the generation dynamics needed at inference time are never practiced during pretraining. Summarization, dialogue, and free-form generation are decoder territory.

You will see plenty of BERT variants (RoBERTa, SpanBERT, ...), with two generally accepted improvements to the pretraining formula. RoBERTa: mainly just train BERT for longer and remove next sentence prediction — its takeaway is that more compute and more data improve pretraining even when the underlying Transformer encoder is not changed at all. SpanBERT: masking contiguous spans of words instead of scattered positions makes a harder, more useful pretraining task, forcing the model to build representations over a whole span rather than dictating single tokens.

## Three ways to use a pretrained model: finetuning, probing, prompting

Full finetuning unlocks all pretrained parameters and updates the whole network together with a new task head on downstream data — it works best but is memory-intensive (a full set of gradients and optimizer states must be stored). The family of parameter-efficient finetuning methods adapts pretrained models in a constrained way: Prefix-Tuning (Li and Liang, 2021) prepends a prefix of learnable parameters and freezes all pretrained parameters, and the prefix is processed by the model just like real words would be; its advantage is that each element of a batch at inference could run a different tuned model.

Low-Rank Adaptation (LoRA, Hu et al., 2021) learns a low-rank "diff" between the pretrained weight matrix and the finetuned one, which is easier to learn than prefix-tuning:

$$
W' = W + AB, \qquad W \in \mathbb{R}^{d \times d},\;\; A \in \mathbb{R}^{d \times k},\;\; B \in \mathbb{R}^{k \times d},\;\; k \ll d
$$

Only $A$ and $B$ are updated while $W$ stays frozen; with $k$ far smaller than $d$, the number of trainable parameters drops by orders of magnitude, and at deployment $W + AB$ can be folded back into the same matrix shape.

Probing answers a different question: what did pretraining actually put inside the model? Freeze all pretrained parameters, feed some layer's representations into a very small probe model (usually a linear classifier), and train only the probe. If the linear probe can read a property out of that layer's representations (the part of speech of a word, the sentiment polarity of a sentence), the property is (at least linearly) encoded there. Interpret with care, though: the stronger the probe, the easier it is to mistake the probe's own learning ability for the pretrained representation's capability, so reliable conclusions usually report results under several probe strengths.

Prompting touches no parameters at all: the input text itself tells the model what to do — give a few examples or a task description, and let the pretrained probability distribution continue. It costs the least (inference only) but is the most sensitive to how the prompt is written; the next page of this course, "Prompting, Instruction Finetuning, and RLHF", is devoted to it. The three usages differ in where the supervision lands: finetuning puts it into gradient updates of the parameters, probing puts it into a small classifier that reads the representations, and prompting puts it into the input text itself.

| Usage | Updated parameters | Cost | Typical question |
| --- | --- | --- | --- |
| Full finetuning | All parameters | High (memory-hungry) | How well does it do on this task? |
| Parameter-efficient finetuning | Prefix or low-rank diff | Medium | How to adapt one pretrained backbone to many tasks? |
| Probing | Only the small probe | Low | What is encoded in the representations? |
| Prompting | No parameters | Lowest (inference only) | What task does the input text specify? |

## GPT: autoregressive pretraining, scaling, and in-context learning

GPT (Radford et al., 2018) was the first big success in pretraining a decoder: a Transformer decoder with 12 layers and 117M parameters, 768-dimensional hidden states, 3072-dimensional feed-forward hidden layers, byte-pair encoding with 40,000 merges, pretrained on BooksCorpus (over 7000 unique books, whose long spans of contiguous text are good for learning long-range dependencies). A trivia note: the acronym "GPT" never showed up in the original paper; it could stand for "Generative PreTraining" or "Generative Pretrained Transformer".

How do we format inputs to a decoder for finetuning tasks? Take natural language inference: with premise "The man is in the doorway" and hypothesis "The person is near the door", the tokens fed to the decoder look roughly like [START] premise [DELIM] hypothesis [EXTRACT], and the linear classifier is applied to the representation of [EXTRACT]. Another approach: train a classifier on the last word's hidden state, $y \sim A h_T + b$ — where $A$ and $b$ are randomly initialized and must be learned from scratch, with gradients backpropagating through the whole network.

Decoders are natural generators: finetuning reuses the pretrained $p_\theta(w_t \mid w_{1:t-1})$ for generation directly (the output projection $A, b$ is itself part of the language model and already pretrained), which makes them strong on tasks whose output vocabulary and register resemble pretraining data — dialogue (context = dialogue history) and summarization (context = document). GPT-2 is a larger version of GPT (1.5B parameters) trained on much more data (about 40GB of internet text, WebText), and it was shown to produce relatively convincing samples of natural language.

GPT-3 (Brown et al., 2020) is another leap in size: 175B parameters and over 600GB of data. It made the new usage famous: in-context learning. Very large language models seem to perform some kind of learning without gradient steps, simply from the examples you provide within their context — the in-context examples specify the task to be performed, and the conditional distribution mocks performing the task to a certain extent. The slide's English-to-French example: put thanks -> merci, hello -> bonjour, mint -> menthe in the context, then ask otter ->, and the model continues loutre.

GPT-3's scaling accounting is worth memorizing: 175B parameters, trained on 300B tokens of text; roughly, the cost of training a large Transformer scales as parameters times tokens — $175 \times 10^9$ parameters times $300 \times 10^9$ tokens is about $5.25 \times 10^{22}$ (verified in Python). Did OpenAI strike the right parameter-token balance? Later work says no: a better parameter/data allocation under the same compute (a model of about 70B parameters) beats the much larger GPT-3 — size only counts when it is spent where it matters.

The slides title this part "very large models and in-context learning" and leave a teaser here for the chain-of-thought (Wei et al., 2023): the prefix can serve not only as task specification but also as a scratch pad — let the model write out the intermediate steps of its reasoning before the final answer, and accuracy on multi-step reasoning improves markedly. This is a pure prompting technique requiring no gradient updates; the next page develops it.

## T5: casting every task as text-to-text

The encoder-decoder takes the good parts of both: the encoder reads the input and enjoys bidirectional context; the decoder generates left to right. The first pretraining option is language modeling with a prefix: give the encoder a prefix $w_1, \dots, w_T$ and do not predict it, while the decoder autoregressively produces the rest — the encoder benefits from bidirectional context, and the decoder trains the whole model through language modeling:

$$
h_1, \dots, h_T = \text{Encoder}\big(w_1, \dots, w_T\big), \qquad h_i = \text{Decoder}\big(w_1, \dots, w_{i-1};\; h_1, \dots, h_T\big), \quad i > T
$$

$$
y_i \sim A h_i + b, \qquad i > T
$$

What Raffel et al., 2020 (arXiv 2019) found to work best is span corruption: replace spans of different lengths in the input with unique placeholders, and decode out exactly the spans that were removed. This denoising objective is implemented in text preprocessing, so it still looks like language modeling on the decoder side. They found that encoder-decoders work better than decoders for their tasks, and span corruption (denoising) works better than language modeling. Their model is T5 (Text-to-Text Transfer Transformer).

T5's conceptual contribution is unifying all tasks behind one interface — text in, text out: translation, summarization, question answering, and classification are all cast as "instruction + input" mapped to text output. T5 released a family of models from 220 million to 11 billion parameters, and the largest T5 model had 11 billion parameters. A fascinating property: T5 can be finetuned to answer a wide range of questions, retrieving knowledge from its parameters — on question-answering benchmarks such as NQ (Natural Questions), WQ (WebQuestions), and TQA (Trivia QA), all in their open-domain versions, the larger the model, the higher its closed-book accuracy — pretraining packs world knowledge into the parameters.

## What pretraining teaches, and the trade-offs among objectives

Back to the fill-in-the-blank examples at the top of this page: what exactly does pretraining teach? There is increasing evidence that pretrained models learn a wide variety of things about the statistical properties of language — trivia, syntax, coreference, lexical semantics, sentiment, basic reasoning, and basic arithmetic. The Fibonacci example deserves a remark of its own: the model usually fills in 34 (the next term), but that is more "a plausible continuation of the sequence" than mastery of the Fibonacci recurrence — the models do not learn the Fibonacci sequence. And pretraining does not only teach good things: models also learn, and can exacerbate, racism, sexism, and all manner of bad biases — more in the interpretability lecture.

Put the three pretraining objectives side by side, and each one's costs become clear:

- Autoregressive language modeling: pretraining coincides with the use case — what is trained is what is tested, and every token contributes a unit of supervision; but each position sees only left context, which mismatches tasks that need bidirectional understanding, and classification requires special input formatting such as [START]/[DELIM]/[EXTRACT].
- Masked language modeling: encoders gain bidirectional understanding, a natural fit for classification and tagging; but only 15% of positions carry supervision, the [MASK] token is never seen at finetuning time (a train/use mismatch), and it cannot generate autoregressively.
- Span corruption: the encoder sees the complete corrupted input and the decoder practices generating the removed spans, so supervision density and generation practice are both satisfied; the cost is an encoder-decoder architecture plus a preprocessing pipeline that does the corrupting.

| Pretraining objective | Architecture | Pros | Cons |
| --- | --- | --- | --- |
| Autoregressive language modeling | Decoder | Trains exactly what is tested, dense supervision | One-directional only; classification needs special formatting |
| Masked language modeling | Encoder | Bidirectional understanding, natural for classification | Only 15% of positions supervised; weak at generation |
| Span corruption | Encoder-decoder | Balances understanding and generation, tunable difficulty | Bigger architecture, needs preprocessing |

To close the lecture in one sentence: decoders are far ahead at generation, and all the biggest pretrained models are decoders; encoders remain the most convenient choice for understanding tasks; encoder-decoders (T5) provide a unified text-to-text interface. Which to pick depends on the task, the data, and the compute. The finetuning part of official Assignment 5 (the assignment entry in module 3 on this site) tests exactly this lecture — go feel what "pretrain once, finetune many times" means in practice.

## Summary

- Subword modeling handles the long tail of novel words and misspellings: BPE builds a vocabulary of word pieces bottom-up from frequent character pairs, so unseen words can still be spelled from known fragments.
- Static word vectors cannot carry context: ELMo pretrained a bidirectional LSTM to produce contextual vectors; "pretrain all parameters by reconstructing masked input" took over in the Transformer era.
- Pretraining is parameter initialization: during finetuning SGD stays relatively close to the pretrained solution, whose nearby minima generalize well and whose gradients propagate nicely.
- BERT pretrains with masked language modeling (the 80/10/10 recipe) plus next sentence prediction, and finetunes a classification head on [CLS]; RoBERTa showed that training longer and dropping NSP is the better deal.
- The three usages each have their place: full / parameter-efficient finetuning (prefix, LoRA) updates parameters; probing freezes the encoder and trains only a small probe; prompting touches no parameters and lets the input specify the task.
- The GPT family scaled autoregressive pretraining from 117M to 175B parameters; GPT-3 made in-context learning famous; training cost scales roughly as parameters times tokens, and the parameter/data ratio must be budgeted.
- T5 casts every task as text-to-text and pretrains with span corruption; the bigger the model, the more world knowledge it carries in its parameters.
- Pretraining teaches more than syntax: also knowledge, reasoning, and arithmetic — and biases too; the choice among objectives (autoregressive / masked / span corruption) is dictated by architecture and use case.

## Further reading

- Devlin et al.: [BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding](https://arxiv.org/pdf/1810.04805.pdf) (the original BERT paper).
- Radford et al.: [Improving Language Understanding by Generative Pre-Training](https://s3.amazonaws.com/openai-assets/research-covers/language-unsupervised/language_understanding_paper.pdf) (GPT-1).
- Radford et al.: [Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf) (GPT-2).
- Brown et al.: [Language Models are Few-Shot Learners](https://arxiv.org/pdf/2005.14165.pdf) (GPT-3).
- Raffel et al.: [Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer](https://arxiv.org/pdf/1910.10683.pdf) (T5).
- Liu et al.: [RoBERTa: A Robustly Optimized BERT Pretraining Approach](https://arxiv.org/pdf/1907.11692.pdf).
- Peters et al.: [Deep Contextualized Word Representations](https://arxiv.org/pdf/1802.05365.pdf) (ELMo).
- Hu et al.: [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/pdf/2106.09685.pdf).
