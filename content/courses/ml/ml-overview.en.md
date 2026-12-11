> These notes were written by the HINA Association from the official materials of Course 1, Week 1 (Introduction to Machine Learning) of Andrew Ng's Machine Learning Specialization. Course © DeepLearning.AI & Stanford Online (Coursera); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Formulas and code follow the official course; on any discrepancy, the official version prevails.

## Machine Learning Overview: Supervised Learning, Unsupervised Learning, and the Regression/Classification Split

This opening lecture holds back the formulas and unfolds the map of the specialization first: what "learning" actually means, where the supervised/unsupervised divide falls, how regression differs from classification, and why the field is exploding right now. The official syllabus frames this week as a no-code panoramic tour; from Lecture 2 onward, every algorithm comes with hands-on, pure-Python assignments.

### What is machine learning

Arthur Samuel's classic definition: the field of study that gives computers "the ability to learn without being explicitly programmed." Tom Mitchell made it operational: given a task T, a performance measure P, and experience E, a program learns if its performance on T, as measured by P, improves with experience E. Drawn as a dataflow, machine learning is a pipeline of three stages — training data, a learning program, and a task program:

$$
\{(x^{(i)}, y^{(i)})\}_{i=1}^{m} \;\longrightarrow\; \text{learning program} \;\longrightarrow\; f:\; x \mapsto y
$$

Consider spam filtering: the training set is emails already labeled "spam or not", the learning program distills them into a function f, and the task program applies f to new mail, outputting 0 or 1. The crucial point is that nobody hand-writes the rules in advance — they grow out of the data: classical programming wires "input → hand-written rules → output", while machine learning wires "input plus correct answers → learned rules". House-price prediction is the same pattern on continuous values. The two-line Python below is the smallest runnable version of "learning from data":

```python
# the smallest "learning from data" demo: predict with the training-set mean
prices = [100, 120, 140, 160, 180]      # five observed training examples
f = sum(prices) / len(prices)           # the learned model: one number fitted to data
print(f)                                 # 140.0 — no rules were written by hand
```

This "mean model" only recites the overall average — it never looks at size or age. The next lecture upgrades it to a line $f_{w,b}(x)=wx+b$ that actually looks at features, and introduces the full loop of "define a model → define a cost → improve iteratively by gradient descent" — the very skeleton of the specialization.

### Supervised versus unsupervised learning

Supervised learning works with data that carry "both x and y": every email is labeled, every house has its sale price, and the learning program maps x to y; both regression and classification belong here. Unsupervised learning receives only x and must find structure on its own — most typically clustering (grouping news articles into topics, segmenting customers), with anomaly detection (fishing defective units out of mostly normal samples) in the same family. Reinforcement learning learns by trial and error from rewards; the course parks it in Course 3 as optional. The three paradigms at a glance:

| Type | Representative tasks | Does the training data carry labels $y$? |
| --- | --- | --- |
| Supervised learning | Regression (house prices), classification (spam filtering, tumor diagnosis) | Yes — every example comes with the right answer $y$ |
| Unsupervised learning | Clustering (news grouping, customer segmentation), anomaly detection | No — only $x$; the structure must be discovered by the algorithm |
| Reinforcement learning | An agent learns by trial and error with rewards (lunar lander) | No — a reward signal replaces the labeled answer |

To place a new problem, ask two questions: do the data carry annotated answers, and is the predicted quantity continuous or discrete? The first separates supervised from unsupervised; the second splits supervised learning into regression and classification. The practice items mi-q1 and mi-q2 probe exactly these two questions.

### Regression versus classification: two shapes of output

Regression predicts a continuous quantity that can take any real value: a house may sell for 1.273 million or 1.274 million, and the closer the prediction lands, the better. Classification predicts a discrete category: spam or not, cat or dog, benign or malignant — the output must be one member of a finite set. The course contrasts house prices with spam filtering: both are supervised learning, and the only difference is the shape of the output. That divide dictates every technical choice that follows: regression pairs with squared-error loss, classification with cross-entropy; regression is scored by error magnitude, classification by verdicts right or wrong. Loose talk does no harm, but "spam regression" as a habit will steer you into a dead end the moment you pick a loss.

### Why now: data and compute

None of the core ideas are new: linear regression is nineteenth-century statistics, and neural networks are over half a century old. The explosion rides on two growth curves: data, as digitization keeps inflating the volume of training data, and compute, as hardware capability compounds exponentially. They intersect in a key observation: traditional hand-engineered, small-model algorithms saturate quickly as data grows, whereas scalable neural networks keep climbing with data and compute; once the curves crossed, deep learning became the economical choice for large-scale applications.

### Course roadmap and on-site assignments

Course 1, Supervised Machine Learning: Regression and Classification — the ML landscape, linear regression and gradient descent, logistic regression and regularization; on this site, Lectures 1–3. Course 2, Advanced Learning Algorithms — neural networks and their training, model evaluation and bias/variance, decision trees and tree ensembles; Lectures 4–7. Course 3, Unsupervised Learning, Recommenders, and Reinforcement Learning — K-Means, Gaussian anomaly detection, recommender systems, and an optional introduction to reinforcement learning; Lectures 8–11. On-site assignments sit in the workspace, ordered by lecture: Assignment 1 linear and polynomial regression, Assignment 2 logistic and regularized logistic regression, Assignment 3 forward/backward propagation and softmax, Assignment 4 decision trees and random forests, Assignment 5 K-Means, anomaly detection, and collaborative filtering. The recommended rhythm: watch the video, read the notes, self-test with the practice items, then code.

### Bilibili videos and the Jupyter environment

The official lectures are mirrored in full on Bilibili (BV19B4y1W76i, 142 parts, English and Chinese subtitles); each item's video link jumps to its starting part, and the note sections follow the video order one to one. The official labs run inside Coursera's hosted Jupyter notebooks on NumPy; this site's assignment workspace is a pure-Python sandbox (standard library only), so the on-site assignments unroll the official vectorized code into plain Python loops with identical mathematics.

### Common pitfalls

- **Mixing up the vocabulary**: calling a classification problem "regression." Fix the convention: predicting a continuous number is regression, predicting a discrete category is classification; "logistic regression" is a historical misnomer — it is a classification algorithm (Lecture 3 dwells on this).
- **Believing machine learning requires a PhD of math**: the course deliberately keeps the bar low — high-school functions, a little calculus, and matrix multiplication carry you through; those who want the theory can take CS229 afterwards.
- **Running before walking**: skipping Course 1 to jump straight into neural networks. Gradient descent, cost functions, overfitting — the foundation is laid in Course 1, and without it the Course 2 code degenerates into copying.
- **Reading "supervised" literally**: the supervision is the labeled answer attached to each example, not a person watching the program; unsupervised learning still needs design and debugging, it simply lacks the y.
- **Dismissive of unsupervised learning**: clustering and anomaly detection (fraud screening, equipment-failure early warning) are industrial workhorses; choose the paradigm by whether the data carry labels, not by which name sounds trendier.

### Practice and self-check

This lecture is a panoramic tour with no programming assignment; the two practice questions on the item page (supervised versus unsupervised, and where spam filtering belongs) serve as the self-check. Hands-on work starts with the next lecture: read [Lecture 2: Linear Regression and Gradient Descent](/courses/ml/learn/linear-regression) before completing the 3 problems of [Assignment 1 "Linear and Polynomial Regression"](/workspace/ml/a1-regression) in the workspace; this lecture's entry (video parts and practice questions) is at [Machine Learning Overview](/courses/ml/learn/ml-overview).
