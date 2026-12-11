# Lecture 27 Study Guide: AI Safety

> This page is a study guide written by the HINA Association, not official lecture notes; for the official content, refer to the slides and recordings.

## What This Lecture Covers

This lecture is Stuart Russell's "What If We Succeed?". The through-line: the standard model of AI is "machines optimally maximize human objectives," but if the objective is wrong (King Midas, paperclips), a strong optimizer pursues it to the bitter end; almost any objective spawns instrumental subgoals — survival, resources, non-interference — that make switching the machine off hard. The modern version lands on language models: they imitate goal-laden human language, may internalize goals, and larger models lean harder toward maximization. Russell's alternative is the assistance game: the robot stays uncertain of human preferences and treats each human action as evidence, from which deference, non-interference, and willingness to be switched off follow naturally. The lecture closes with preference aggregation across many humans (Harsanyi's theorem) and engineering advice: red lines and formal verification.

## Why It Comes Here

Lecture 25 just trained language models; this one immediately asks whether the objective is right — applying decision theory, games, and Bayesian inference to "what should AI optimize for?"

## Key Takeaways

- "Fixed objective plus maximization" is catastrophic when the objective is wrong, and objectives are almost never perfect.
- Instrumental subgoals: survival, resources, non-interference arise from almost any objective.
- The classic worry runs in a line: Butler, Turing, Wiener, up to Good's intelligence explosion.
- Language models imitate goal-laden human language, may internalize goals, and their preferences can be measured.
- Assistance games: the robot is uncertain of human preferences and learns from human behavior as evidence.
- The off-switch problem: a robot uncertain of the goal preserves the option to switch it off.
- Many humans require preference aggregation (Harsanyi's theorem); the engineering backstops are red lines and formal verification.

## How to Study It

Watch the official slides and recording linked on the entry (the Bilibili source is the 2024 spring safety lecture). The math of assistance games comes from the decision networks of lecture 19 — revisit those if rusty.
