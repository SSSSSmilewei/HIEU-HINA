> These notes were written by the HINA Association from the official materials of Course 2, Weeks 4–5 (Model evaluation / Iterative ML development) of Andrew Ng's Machine Learning Specialization. Course © DeepLearning.AI & Stanford Online (Coursera); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Formulas and code follow the official course; on any discrepancy, the official version prevails.

## Model Evaluation: Train/Validation/Test, Bias and Variance, and Error Analysis

Training a model is only half the job; the other half is answering "will it work on data it has never seen". This lecture is the course's methodology: how to carve up the data and what each piece is for; how to read two error curves to tell underfitting from overfitting; how error analysis decides whether to add data or features next; and what to report instead of accuracy when classes are imbalanced. The flow can be reasoned through without writing a line of code, yet it is the navigator that keeps every ML practitioner from detours.

### Training, cross-validation, and test sets each have one job

The official default split is 60/20/20 (with abundant data, as little as 1% validation and 1% test can suffice): the training set fits the parameters, the cross-validation set ("validation set" below) selects the model, and the test set is touched only once, for final evaluation. Each set has its own cost — same form, different sample pool:

$$
J_{\text{train}} = \frac{1}{2m_{\text{train}}}\sum_{i=1}^{m_{\text{train}}}\left(f(x^{(i)}) - y^{(i)}\right)^{2}, \qquad J_{\text{cv}} = \frac{1}{2m_{\text{cv}}}\sum_{i=1}^{m_{\text{cv}}}\left(f(x^{(i)}) - y^{(i)}\right)^{2}
$$

$J_{\text{test}}$ is analogous, computed on the test set. The single rule: **model selection never touches the test set** — once a test set has helped pick a model, it has degraded into another validation set, and the "generalization error" you report at the end is no longer trustworthy (quiz ev-q1).

### Model selection happens on the validation set

Take polynomial degree as the example: train degrees 1 through 10, evaluate $J_{\text{cv}}$ for each, crown the smallest, then evaluate once on the test set. The regularization strength $\lambda$ works the same way: train one model per value in $\lambda \in \{0,\, 0.01,\, 0.02,\, 0.04,\, \dots,\, 10\}$ and let the validation set pick the winner. The regularized cost reads:

$$
J = \frac{1}{2m}\sum_{i=1}^{m}\left(f(x^{(i)}) - y^{(i)}\right)^{2} + \frac{\lambda}{2m}\sum_{j=1}^{n} w_j^{2}
$$

$\lambda$ and bias/variance move together: too small and the penalty is nearly absent, the model grows freely and overfits (high variance); too large and the weights are crushed toward 0, the curve is ironed flat, and the model underfits (high bias). The sweet spot in between is located on the validation set.

### Diagnosing bias and variance

High bias means underfitting; high variance means overfitting. The diagnosis needs only two numbers, $J_{\text{train}}$ and $J_{\text{cv}}$ (quiz ev-q2):

- **High bias (underfitting)**: $J_{\text{train}}$ is high and $J_{\text{cv}}$ is high too, the two close together — the model cannot even fit the training set, so fresh data will fare no better.
- **High variance (overfitting)**: $J_{\text{train}}$ is low while $J_{\text{cv}}$ towers above it — the training set is memorized, and unseen data exposes it immediately.
- **Both at once**: $J_{\text{cv}}$ still far above $J_{\text{train}}$ even at a high baseline — bias and variance coexist; treat the bias first.
- **Just right**: both errors low and close together — ship it.

For neural networks, the course's advice is counterintuitive but practical: build the network large enough to visibly overfit (pure high variance), then press the variance back down with regularization or more data — with sound regularization, a bigger network pays almost no bias penalty; a small network, by contrast, is stuck with high bias that more data cannot fix.

### Learning curves: is more data the answer?

Plot $J_{\text{train}}$ and $J_{\text{cv}}$ against the training-set size $m$ and you get the learning curve. Read it by level and by gap:

- **High variance**: the two curves are far apart; as $m$ grows, $J_{\text{train}}$ creeps up and $J_{\text{cv}}$ keeps falling while the gap closes — **more data helps**.
- **High bias**: both curves flatten early, high and close together — **more data barely helps**; enlarge the model, add features, or shrink $\lambda$ instead.

### The iterative improvement loop

After diagnosis comes the remedy, and the course draws the whole development process as a loop: set a baseline first (human level or a competitor's performance); after training, read the errors on the training/validation sets to decide bias versus variance; for bias, scale up the network, add features, or shrink $\lambda$, for variance, add data, strengthen regularization, or drop features; then run **error analysis** — read the misclassified validation examples one by one for a pattern (e.g., dogs turn out to dominate the errors, so go collect more dog photos) and let that decide which data to add and which features to engineer; retrain, re-evaluate, and repeat. Every decision along the way is made on training/validation data only — the test set stays untouched.

### Skewed data: precision, recall, and F1

When classes are badly imbalanced, accuracy lies: at a 1% disease rate, a model that labels everyone "healthy" still scores 99% accuracy. The fix is to unpack the confusion matrix — true positives TP, false positives FP, false negatives FN — and switch to three metrics:

$$
P = \frac{TP}{TP + FP}, \qquad R = \frac{TP}{TP + FN}, \qquad F_1 = \frac{2PR}{P + R}
$$

Precision $P$ asks "of the flagged ones, how many are real"; recall $R$ asks "of the real cases, how many got caught". The two usually trade off (a stricter threshold lifts precision and sinks recall), so $F_1$ — their harmonic mean — captures both at once; pick the model and the threshold that maximize it (quiz ev-q3):

```python
# precision / recall / F1 from confusion-matrix counts
def rates(tp, fp, fn):
    precision = tp / (tp + fp)      # of flagged samples, the share that were real
    recall = tp / (tp + fn)         # of real positives, the share we flagged
    f1 = 2 * precision * recall / (precision + recall)
    return precision, recall, f1

p, r, f1 = rates(tp=3, fp=1, fn=2)  # counts from the practice quiz
print(round(p, 4), round(r, 4), round(f1, 4))
# -> 0.75 0.6 0.6667
```

### Common pitfalls

- **Tuning on the test set**: degree, $\lambda$, and the threshold are all chosen on training/validation data; a touched test set is "dirty" and its number meaningless.
- **Reusing the validation set hundreds of times**: after endless rounds of selection, the validation set is quietly being overfit too, and the champion model often flops in production; keep a holdout that has never voted on any decision.
- **Trusting accuracy alone**: with imbalanced classes accuracy says nothing; look at the class ratio first, then switch to precision/recall/F1.
- **Misreading bias as variance**: high training error points to underfitting first; only when training error is low does overfitting enter the picture — confirm with learning curves instead of piling on data by feel.
- **Reading "training loss dropped" as "the model improved"**: numbers on the training set are always optimistic; every conclusion is drawn from the validation set.

### Practice and self-check

The comprehension questions on this item test the three sets' jobs, the bias/variance table, and precision/recall. If you have just finished [Assignment 3](/workspace/ml/a3-neural-networks), go back, carve out a validation split, and compute $P$, $R$, and $F_1$ for your classifier by the method above; the last piece of supervised learning waits in [Lecture 7: Decision Trees](/courses/ml/learn/decision-trees) and [Assignment 4 "Decision Trees and Random Forests"](/workspace/ml/a4-trees).
