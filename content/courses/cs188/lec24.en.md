# Lecture 24 Study Guide: Large Language Models I — Language Models

> This page is a study guide written by the HINA Association, not official lecture notes; for the official content, refer to the slides and recordings.

## What This Lecture Covers

A language model assigns probabilities to whole sentences, and it is a load-bearing component of modern AI. The lecture starts with noisy channel models: speech recognition and machine translation both rely on a language model to score candidate sentences. Then come n-gram models: generate word by word with the chain rule, make a Markov assumption that only the previous n−1 words matter, and estimate conditional probabilities by counting in a corpus. N-grams capture plenty of local structure, but they cannot see dependencies beyond the window, and unseen combinations get probability zero, forcing smoothing or back-off. The lecture ends with the three key ideas of neural language models (word embeddings, partially factored representations, long-distance dependencies) and GPT-2 continuations.

## Why It Comes Here

By now you have the basics of probability and machine learning, and language models combine the two: a direct descendant of generative probabilistic models, and a real case of training neural networks. It also sets up lecture 25.

## Key Takeaways

- A language model assigns probabilities to whole word sequences, generating word by word with the chain rule.
- Noisy channel: recognition and translation = acoustic (translation) model × language model.
- N-gram models make a Markov assumption and estimate conditionals by corpus counts.
- Larger n captures more correlations but also more unseen combinations, requiring smoothing or back-off.
- Word embeddings turn discrete words into vectors; semantically similar words sit close together.
- The key ideas of neural language models: embeddings, partially factored representations, long-distance dependencies.
- Autoregressive models predict one word at a time; iterating generates whole passages.

## How to Study It

This lecture has no textbook text, so go straight to the official slides and recording linked on the entry (the Bilibili source is the 2024 spring language-model lecture). Work the n-gram counting examples by hand — that is where it clicks.
