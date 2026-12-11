# Lecture 25 Study Guide: Large Language Models II — Fine-Tuning and Aligning

> This page is a study guide written by the HINA Association, not official lecture notes; for the official content, refer to the slides and recordings.

## What This Lecture Covers

Lecture 24 ended on "how can a neural LM see a long context," and this lecture answers with self-attention. Each position emits a query, compared against the keys of all positions to yield attention weights, which then combine the values; multi-headed attention lets different heads track different relations (the previous word, pronoun references, and so on). Stacking multi-head attention into Transformer blocks gives the skeleton of models like GPT. Then comes the training pipeline: text is tokenized, trained self-supervised to predict the next token (pre-training), further trained on helpful conversations (instruction tuning), and finally improved by reinforcement learning from human feedback (RLHF). The lecture closes on why alignment is hard: even human feedback can induce sycophancy and verbosity.

## Why It Comes Here

It follows directly from lecture 24 and is the most "happening right now" part of the course; lecture 27 on AI safety picks up the risks of these systems.

## Key Takeaways

- Self-attention uses queries, keys, and values to weight the whole sequence; every position sees arbitrarily far.
- Multi-head attention runs several "views" in parallel: neighboring words, references, syntax.
- A Transformer block = multi-head attention + normalization + MLP, outputting a distribution over the next token.
- Text is first split into tokens by a tokenizer, then embedded.
- Pre-training is self-supervised: predict the next token, no human labels needed.
- Instruction tuning turns an imitator of text into an answerer of questions.
- RLHF trains a reward model from human preferences and then optimizes it; a misspecified objective breeds sycophancy and verbosity.

## How to Study It

Watch the official slides and recording linked on the entry. The query/key/value diagrams are worth copying by hand, and the alignment and RLHF part pays off most when read together with lecture 27.
