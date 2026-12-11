# Study Guide

> This in-site study guide for Stanford CS224n: Natural Language Processing with Deep Learning was written by the Haina Association; it is not an official course document. The course and official materials are © the Stanford CS224n course staff (the official site welcomes use with acknowledgment); this unofficial translation and adaptation is for internal, non-commercial study at our school only and may not be redistributed.

## What this course is

**Stanford CS224n: Natural Language Processing with Deep Learning** is Stanford's classic NLP course, taught for many years by Christopher Manning, with Percy Liang, Tatsu Hashimoto, and Diyi Yang among the later instructors. Starting from word vectors, it builds up through recurrent networks, attention and Transformers, pretrained language models, prompting and RLHF — one of the best on-ramps to understanding modern large language models (LLMs).

Official course site (current offering): <https://web.stanford.edu/class/cs224n/>.

## Semester alignment of this course package

The lecture texts are translated from the official course notes (maintained across semesters); the course structure, slides, and assignments follow **Winter 2023** (the archived site is publicly accessible):

- Lecture notes: official readings (wi23 and 2019 notes; English originals with paragraph-aligned Chinese translations in-site);
- Slides: official Winter 2023 slide PDFs (linked per item);
- Primary videos: a Bilibili collection with Chinese-English subtitles (2023 and 2021 recordings edited into 23 parts, mapped per lecture in-site); alternate sources: the official Winter 2023 YouTube playlist (English) and a 2019 Bilibili subtitled version (22 parts);
- Assignments: the five official wi23 programming assignments A1–A5, whose core algorithms are re-cast as pure-Python OJ problems in-site (next section).

Video and note semesters are not identical (the Bilibili collection mixes 2021/2023 recordings), but the per-lecture topics match; the module order in this site is authoritative.

## Learning order and modules

The material is cumulative; take it in order:

1. **Word vectors and neural network basics**: word vectors and word2vec, neural classification and backpropagation, dependency parsing; with Assignment 1 (word vectors) and Assignment 2 (parsing).
2. **Language models and machine translation**: n-gram LMs and RNNs, LSTM/GRU and Seq2Seq, attention and NMT; with Assignment 3 (beam search and BLEU).
3. **Transformers, pretraining and LLMs**: self-attention and Transformers, pretrained models (BERT/GPT/T5), prompting and RLHF, QA and retrieval-augmented generation (RAG), text generation, evaluation and hallucination; with Assignment 4 (multi-head attention).
4. **Final exam**: a timed quiz covering all lectures.

Expect 80–120 hours: roughly 20 hours of video, with the four in-site assignments and the full official A1–A5 taking the rest.

## How in-site assignments are submitted and judged

The official A1–A5 are PyTorch notebooks graded on Gradescope (some need GPUs). The in-site OJ assignments extract the **GPU-free, corpus-free core algorithms** into pure-Python problems judged in a real sandbox:

| In-site assignment | Official counterpart | Contents |
| --- | --- | --- |
| Assignment 1: word vectors | A1 + A2 | co-occurrence matrix and truncated SVD, word analogy and nearest neighbors, Skip-Gram negative-sampling loss and gradients |
| Assignment 2: dependency parsing | A3 | arc-standard transition parser, window-classification neural network |
| Assignment 3: machine translation | A4 | beam search decoder with length penalty, BLEU-4 and perplexity evaluator |
| Assignment 4: Transformer | A5 | causally masked multi-head self-attention, Transformer encoder block forward pass |

- **Judging environment (important)**: the in-site sandbox runs **pure Python 3.11 (no NumPy, no PyTorch)** — matrix operations that take one line of NumPy in the official notebooks must be implemented with **native lists and loops** here. This forces you to truly digest the matrix semantics, and it is what the judge supports. Each statement gives the flat input format and the output precision.
- Floats are compared with a $10^{-4}$ tolerance; every problem has three-level hints; use AI Q&A and pin discussion when stuck.
- **The full official assignments** (notebooks, word-vector practice, BERT fine-tuning, the GPT-2 default project) are meant to be done with the official wi23 pages and Colab; the assignment items link the official zips and handouts.

## Prerequisites and tools

- **Prerequisites**: Python (comfortable with loops and dicts), linear algebra (matrix products, the chain rule), basic probability and statistics; machine learning background (CS229 / CS231n) helps but is not required.
- **Tools**: in-site assignments need only pure Python; the full official assignments need Jupyter/Colab + PyTorch (free Colab suffices).

## Study tips

- **Derive by hand**: the word2vec objective, every backprop step, the attention scale $\sqrt{d_k}$ — work them out on paper before coding; the OJ problems grade exactly these derivations numerically.
- **Videos and notes cross-reference**: Bilibili parts are mapped per lecture, and note sections match the slides one-to-one; the English original in the official readings is authoritative.
- **Use the alternate sources**: if one video source is unreachable, switch to the YouTube official source or the 2019 Bilibili source in the item; if a slide PDF will not open, the in-site lecture text already covers the core content.
