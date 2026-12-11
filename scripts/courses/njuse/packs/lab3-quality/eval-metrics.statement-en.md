## Background

Evaluating any "detector" (bug prediction, spam classification, AI grading) starts with the confusion matrix, from which precision, recall, and F1 derive. An "eval harness" in the LLM era is essentially this metrics engineering plus dataset management. This problem (adapted from the "Software Quality Assurance" lecture and Lab 3 "Distill Yourself" of Nanjing University's Generative Software Engineering course, Fall 2026) asks you to compute all the core metrics from a prediction report.

## Task

Read a JSON object from standard input:

```json
{"positive": "<positive class label>", "items": [{"label": "<true label>", "pred": "<predicted label>"}, ...]}
```

For each item: true == positive and pred == positive → TP; true != positive and pred == positive → FP; true == positive and pred != positive → FN; the rest (true != positive and pred != positive) → TN. Print:

- `tp <n> fp <n> fn <n> tn <n>`: the four counts;
- `precision <x>`: TP/(TP+FP) with 4 decimal places (Python `f"{v:.4f}"`); with zero denominator print `precision none`;
- `recall <x>`: TP/(TP+FN), same rules;
- `f1 <x>`: 2PR/(P+R); if P or R is none, or P+R is 0, print `f1 none`;
- `accuracy <x>`: (TP+TN)/total with 4 decimals (the total is ≥ 1, so the denominator never vanishes).

## Input

The JSON above; items ≤ 10000; labels are whitespace-free strings.

## Output

Five lines as above.

## Examples

Input:

```json
{"positive": "spam", "items": [{"label": "spam", "pred": "spam"}, {"label": "spam", "pred": "ham"}, {"label": "ham", "pred": "spam"}, {"label": "ham", "pred": "ham"}, {"label": "spam", "pred": "spam"}]}
```

TP=2 (items 1 and 5), FP=1 (item 3), FN=1 (item 2), TN=1 (item 4). precision = 2/3 = 0.6667, recall = 2/3 = 0.6667, f1 = 2×(2/3×2/3)/(4/3) = 0.6667, accuracy = 3/5 = 0.6000. Output:

```text
tp 2 fp 1 fn 1 tn 1
precision 0.6667
recall 0.6667
f1 0.6667
accuracy 0.6000
```

## Notes

- "4 decimal places" means Python's `f"{v:.4f}"` (rounding per Python format semantics); judging is byte-for-byte — do not implement your own rounding;
- Order of the none checks: compute the four counts first, then the denominators of precision, recall, f1, and accuracy in turn;
- Worth pondering: why does a spam filter care more about precision while cancer screening cares more about recall? Choosing the metric is itself an engineering decision — exactly the judgment "Distill Yourself" wants you to internalize.

## Constraints

- items ≤ 10000; time limit 2000 ms, memory limit 256 MB.
