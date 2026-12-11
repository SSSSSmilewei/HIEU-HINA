> These notes were written by the HINA Association from the official materials of Course 2, Week 6 (Decision trees) of Andrew Ng's Machine Learning Specialization. Course © DeepLearning.AI & Stanford Online (Coursera); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Formulas and code follow the official course; on any discrepancy, the official version prevails.

## Decision Trees: Entropy, Information Gain, and Random Forests/Boosting

Every model so far has been "multiply the inputs by weights and add them up"; a decision tree takes a different route: a chain of if-else rules. A trained tree can be read like a policy — every decision is a rule a human can state out loud; it handles categorical features natively, needs no feature scaling, and remains a fast, strong baseline on tabular data. This lecture covers three things: how a single tree grows (entropy and information gain), how various kinds of features enter a tree (one-hot encoding, threshold search, regression trees), and why practice almost always plants a whole forest instead of trusting one tree.

### The shape of a tree: nodes, leaves, and predictions

A classification tree is nested if-else: an internal node asks about one feature ("are the ears pointy?") and branches by the answer; a leaf issues the prediction (the majority vote of the training samples that land there). Making a prediction is walking from the root to a leaf. Training is a greedy recursion: at each node, score every candidate split by "how much purer would the children be", execute the best-scoring one, and repeat on each child until the node is pure enough, the features run out, or a preset depth limit is reached.

### Entropy and information gain

"Purity" needs a number, and the course uses entropy: a node split 50/50 between two labels is maximally jumbled (entropy at its largest), while a node holding a single label is perfectly pure (entropy 0):

$$
H = -\sum_{c} p_c \log_2 p_c
$$

Here $p_c$ is the share of class $c$ at the node, and the logarithm is base 2 (the unit is the bit). A 50/50 mix such as $[9, 9]$ has $H = 1$; a single class has $H = 0$ (quiz dt-q1). The payoff of a split is measured by information gain — how much entropy it removes:

$$
IG = H(\text{parent}) - \frac{|L|}{|P|}H(L) - \frac{|R|}{|P|}H(R)
$$

$|P|$, $|L|$, $|R|$ are the sample counts of the parent and the two children: the children's entropies are averaged with weights whose denominator is the **parent**'s sample count (exactly the convention Assignment 4 grades against). At every step, growing the tree means taking the split with the largest $IG$ (quiz dt-q2):

```python
# entropy and information gain in pure python (official lab form)
import math
from collections import Counter

def entropy(labels):
    n = len(labels)
    return -sum((c / n) * math.log2(c / n) for c in Counter(labels).values())

def info_gain(parent, left, right):
    n = len(parent)
    return entropy(parent) - (len(left) / n) * entropy(left) - (len(right) / n) * entropy(right)

print(round(entropy([0] * 9 + [1] * 9), 4))                 # 1.0: a 50/50 mix is maximally impure
left, right = [0] * 4 + [1] * 2, [0] * 2 + [1] * 4
print(round(entropy(left), 4))                              # 0.9183
print(round(info_gain([0] * 6 + [1] * 6, left, right), 4))  # 0.0817
```

### Feeding features to a tree: categorical, continuous, and regression

- **Categorical features**: one branch per value; with many values, one-hot encode first into 0/1 columns so every question becomes a uniform yes/no binary test — the tree grows tidier and the features compete on equal footing.
- **Continuous features**: try every candidate threshold ($x_j \le t$ goes left) and keep the split with the largest information gain.
- **Regression trees**: leaves stop voting and instead output the mean of the training targets that land there; the splitting criterion switches from "reduce entropy" to "reduce variance".

### A single tree overfits: bagging and random forests

An unrestricted tree can grow until every leaf holds one sample — training error a perfect zero, yet swap a few training examples and the whole tree reshapes: extremely high variance. The remedy is ensembling: rather than trusting one tree, train many slightly different trees and let them vote.

Bagging (bootstrap aggregating) manufactures the differences by **sampling with replacement**: draw $m$ samples with replacement, grow one tree, repeat $B$ times for $B$ trees; each tree has seen "a different copy of the same data", and at prediction time they cast majority votes (averages for regression). Each tree's uncorrelated wobble cancels in the average, and the variance falls.

The random forest adds **feature randomness**: each node may split only on a randomly drawn subset of features (roughly $\sqrt{n}$ of them), forcing every tree to look at the problem from a different angle — the trees go from near-clones to independent experts, their correlations are broken up, and averaging brings the variance down another notch (quiz dt-q3).

### Boosting: serial error correction

Bagging's trees are independent and can train in parallel; boosting runs the other way: trees are trained serially, and each new tree deliberately fits the residuals left by all its predecessors — the problems the earlier trees got wrong get drilled round after round, each tree more accurate than the last. XGBoost is the modern, efficient open-source implementation of boosting (with built-in regularization, pruning, and engineering polish) and remains a dominant pick for tabular problems in competitions and industry: "run XGBoost first as the baseline" is still a common opening move on structured data (quiz dt-q4).

### Common pitfalls

- **No depth limit, and the tree memorizes the training set**: with one sample per leaf the training error is 0 and validation error takes off; a depth cap and a minimum leaf size are the first gates.
- **Leaves too tiny, storing pure noise**: a leaf of three or four samples is memorizing noise; set a minimum sample count per leaf and let the tree stay a little shallower.
- **Treating random forests as a panacea**: averaging removes variance, not bias — a signal absent from the data cannot be voted into existence; think about features and targets before ensembles.
- **Never comparing against boosting**: on tabular data boosting (e.g., XGBoost) often beats a bagged forest and runs faster; refusing to look past random forests costs accuracy.
- **Getting the IG convention wrong**: the weighted child entropies divide by the **parent**'s sample count (not $|L|+|R|$, and not the full training size), and entropy's base is $\log_2$; a slightly-off convention selects completely different splits.

### Practice and self-check

Complete the 3 problems of [Assignment 4 "Decision Trees and Random Forests"](/workspace/ml/a4-trees) in the workspace: entropy and information gain, ID3 tree construction and prediction, and the bagged random forest with sampling with replacement. The comprehension questions on this item test entropy, information gain, and the bagging/boosting contrast; with this, the supervised-learning half of the course is complete, and [Lecture 8: K-Means Clustering](/courses/ml/learn/kmeans) opens the unsupervised half.
