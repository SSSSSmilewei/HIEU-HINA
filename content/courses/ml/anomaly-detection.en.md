> These notes were written by the HINA Association from the official materials of Course 3, Week 1 (Anomaly detection) of Andrew Ng's Machine Learning Specialization. Course © DeepLearning.AI & Stanford Online (Coursera); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Formulas and code follow the official course; on any discrepancy, the official version prevails.

## Anomaly Detection: Gaussian Densities, Thresholds, and F1

Before an aircraft engine ships, it is screened with features of a few thousand freshly built engines (heat output, vibration): with almost no defective engines available to learn from, how do we automatically judge whether a brand-new engine is normal? Anomaly detection inverts the question: rather than learning what anomalies look like, it learns what normality looks like — fit a probability density on the normal samples, and flag any new sample landing in a low-probability region. This lecture covers three things: how to estimate the density, how to choose the threshold, and when anomaly detection is the right tool instead of supervised learning.

### Density estimation: model normality, flag low probability

The core is to model the probability density $p(x)$, with a one-line decision rule: $p(x)$ at or above the threshold $\epsilon$ means normal, below $\epsilon$ means anomaly.

$$
p(x) \ge \epsilon \ \Rightarrow\ \text{normal}, \qquad p(x) < \epsilon \ \Rightarrow\ \text{anomaly}
$$

The division of labor matters: $p(x)$ is fitted on normal samples only — they are abundant and easy to collect; anomalous samples are scarce, expensive, and endlessly novel, so they play no part in fitting and are kept only for threshold selection and evaluation.

### The Gaussian distribution and maximum-likelihood estimation

The course assumes a Gaussian for every feature dimension independently and takes the product as the joint density:

$$
p(x) = \prod_{j=1}^{n}\mathcal{N}\bigl(x_j;\,\mu_j,\,\sigma_j^2\bigr), \qquad
\mathcal{N}\bigl(x;\,\mu,\,\sigma^2\bigr) = \frac{1}{\sqrt{2\pi}\,\sigma}\exp\!\left(-\frac{(x-\mu)^2}{2\sigma^2}\right)
$$

Both parameters come from maximum likelihood: the mean is the column average, the variance the mean squared deviation:

$$
\mu_j = \frac{1}{m}\sum_{i=1}^{m}x_j^{(i)}, \qquad
\sigma_j^2 = \frac{1}{m}\sum_{i=1}^{m}\bigl(x_j^{(i)}-\mu_j\bigr)^2
$$

(The variance denominator is $m$, not $m-1$: the MLE convention, and the one the assignment grades by.) To get a feel for the scale: the peak of the standard normal $\mathcal{N}(\mu=0,\sigma=1)$ is $\tfrac{1}{\sigma\sqrt{2\pi}}=\tfrac{1}{\sqrt{2\pi}}\approx 0.3989$ — the larger $\sigma$, the flatter the density and the lower the peak.

```python
# peak density of N(mu=0, sigma=1), evaluated at the mean
import math
mu, sigma = 0.0, 1.0
peak = 1.0 / (sigma * math.sqrt(2 * math.pi)) * math.exp(-(0.0 - mu) ** 2 / (2 * sigma ** 2))
print(round(peak, 4))   # 0.3989
```

The core steps of the density-estimation pipeline can be summarized in pseudocode:

```text
# conceptual steps for independent Gaussian density estimation
estimate_params(X_normal):
    for each feature j = 1..n:
        mu[j]  <-  (1/m) * sum_i X_normal[i][j]
        var[j] <-  (1/m) * sum_i (X_normal[i][j] - mu[j])^2    # MLE denominator m
    return mu, var

evaluate_density(x, mu, var):
    p <- 1.0
    for each feature j = 1..n:
        p <- p * (1 / sqrt(2 * pi * var[j])) * exp(-(x[j] - mu[j])^2 / (2 * var[j]))
    return p
```

Fitting the heat readings of 5 normal engines $[10.0, 10.2, 9.8, 10.1, 9.9]$ gives $\mu=10$ and $\sigma^2=0.02$; a new engine at $x=10$ has density about $2.8$, while $x=15$ has density only on the order of $10^{-271}$ — far below any sensible threshold, so it is flagged immediately.

### Choosing the threshold: by F1 on the cross-validation set

$\epsilon$ is the only hyperparameter. The official recipe: sweep candidate values on the cross-validation set (the $p(x)$ values of the CV samples themselves are a natural candidate list), compute the confusion matrix for each $\epsilon$, and keep the one with the best F1 — where precision is $\mathrm{prec} = \dfrac{\mathrm{TP}}{\mathrm{TP}+\mathrm{FP}}$, recall is $\mathrm{rec} = \dfrac{\mathrm{TP}}{\mathrm{TP}+\mathrm{FN}}$, and F1 is their harmonic mean:

$$
F_1 = \frac{2\cdot\mathrm{prec}\cdot\mathrm{rec}}{\mathrm{prec}+\mathrm{rec}}
$$

Why not accuracy: with 99% normal samples, predicting "normal" for everything is 99% accurate while catching zero anomalies; F1 is sensitive to misses. Keep the split clean: the Gaussian is fitted on normal training samples only; labeled anomalies appear only in the cross-validation and test sets.

### Anomaly detection or supervised learning?

Choose anomaly detection when normal samples are plentiful, anomalies are very few (say, 0 to 20 of them) and endlessly varied in form — aircraft engine screening, financial fraud, factory equipment monitoring, data-center machine failures. The anomalies that show up in the future are mostly new shapes never seen in training, so "model normality" is more robust than "model anomalies". Choose supervised learning when both classes have plenty of data and the anomaly types are fixed and enumerable — spam filtering, weather prediction, disease classification. A one-line rule: anomalies that are few and ever-changing call for anomaly detection; anomalies that are plentiful and stable call for supervised learning.

### Feature engineering

Before fitting, histogram every feature and check whether it looks bell-shaped. If not, transform it: the most common choice is $x \leftarrow \log(x+c)$ (right-skewed data-center telemetry, for instance, becomes much closer to Gaussian after a log); square roots and power transforms are worth trying too. New combination features also help capture interactions: CPU load and network traffic may each look normal, while "low load but heavy traffic" is suspicious — build ratios like $x_1/x_2$ or $x_1^2/x_2$ so the independent Gaussian model can flag that combination.

### Common pitfalls

- **Tuning ε on the test set**: ε is chosen on the cross-validation set only; the test set is touched once, at the very end.
- **Forcing skewed features into a Gaussian**: a long right tail dressed up as a bell curve corrupts the density in the middle; take logs first.
- **Labeled anomalies leaking into the training set**: the Gaussian is fitted on normal samples only; labeled anomalies belong to the cross-validation and test sets.
- **Using accuracy as the metric**: accuracy lies on skewed data; select the threshold by F1.
- **Using m−1 in the variance denominator out of habit**: the course and the assignment both use the MLE convention of dividing by m; the unbiased m−1 estimator from statistics class is not wrong, but grading follows m — don't mix conventions.
- **Missing combination features for correlated inputs**: when two features look normal individually yet anomalous together, an independent product misses them; craft ratio or product features via error analysis (or use a multivariate Gaussian in advanced settings).

### Practice and self-check

Complete Task 2 of [Assignment 5 "K-Means, Anomaly Detection, and Collaborative Filtering"](/workspace/ml/a5-unsupervised) in the workspace (Gaussian anomaly detection); then return to [this item](/courses/ml/learn/anomaly-detection) for the comprehension questions on Gaussian peak density, the detection-vs-supervised trade-off, and F1-based threshold selection; afterwards move on to [Lecture 10: Recommender Systems](/courses/ml/learn/recommender-systems).
