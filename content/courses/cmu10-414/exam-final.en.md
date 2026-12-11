> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## What is tested

The final assessment is a timed quiz covering all 14 topic pages:

- **Fundamentals and automatic differentiation**: gradients of Softmax and cross-entropy ($p - y$), numerical stability, the gate pattern of backpropagation, trade-offs between forward/reverse mode AD, the role of topological sort in backpropagation.
- **Optimization and libraries**: update formulas for SGD/momentum/Adam, variance derivation for Xavier/He initialization, formulas for BatchNorm and LayerNorm and their differences between training/inference, expectation preservation of Dropout.
- **Convolution and hardware**: arithmetic of convolution output size and parameter count, im2col unfolding, memory access benefits of cache tiling, GPU warp and coalesced access, number of rounds in parallel reduction, Roofline.
- **Sequences and deployment**: gate formulas and gradient issues of RNN/LSTM, scaled dot-product attention and multi-head, positional encoding, what operator fusion saves, quantization levels.

## How to review

1. Go through the summaries of the 14 topic pages; **recalculate each worked example** (backpropagation in a two-layer network, one round of Adam update, convolution size, attention matrix).
2. Independently reproduce the problems in the 5 assignment packets on the site; the calculation problems in the assessment are of the same type as the assignment problems.
3. Self-check common point-loss areas: whether the $\\epsilon$ in the Adam denominator is inside or outside the square root; which dimension LayerNorm and BatchNorm each operate along; why divide by $\\sqrt{d_k}$.

## Exam instructions

- Time limit 90 minutes; timing starts after clicking "Start", and the exam is automatically submitted when time is up; answers are automatically saved.
- You may consult the lecture notes and your own notes, but you **must not** use AI, and do not discuss with others; during the quiz, the AI teaching assistant on the homework platform will be disabled.
- For calculation questions, compute the exact value; for fill-in-the-blank questions, leading and trailing whitespace is ignored. After submission, you can see the score, answer, and explanation for each question; you can retake the exam, and the best score is taken.
- The passing score is 70 (out of 100); those who reach the passing score will receive the Association's completion certificate.
