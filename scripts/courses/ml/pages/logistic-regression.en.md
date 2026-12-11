> These notes were written by the HINA Association from the official materials of Course 1, Week 3 (Classification) of Andrew Ng's Machine Learning Specialization. Course © DeepLearning.AI & Stanford Online (Coursera); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Formulas and code follow the official course; on any discrepancy, the official version prevails.

## Logistic Regression: Sigmoid, Cross-Entropy Loss, and Regularization

Linear regression predicts continuous values, yet the more common shape of real problems is "render a verdict": is this email spam, is this tumor malignant. Logistic regression is the course's first algorithm for classification. Despite the name, it is a classifier — a fossil of its origin in linear regression, squashing the line's output into (0,1) to be read as a probability. The retrofit touches exactly two places: swap the output function for a sigmoid, swap the loss for cross-entropy; the gradient-descent loop that trains it carries over unchanged.

### Sigmoid and the decision boundary

Classification proceeds in two steps: compute a linear score $z=\mathbf{w}\cdot\mathbf{x}+b$ exactly as in linear regression, then squash that arbitrary real number into a probability in (0,1) with the sigmoid. The sigmoid is a monotone S-shaped curve: $\sigma(0)=0.5$, rising toward 1 as $z$ grows and toward 0 as $z$ plunges — flat at both ends, steep in the middle.

$$
\sigma(z) = \frac{1}{1+e^{-z}}, \qquad f_{\mathbf{w},b}(\mathbf{x}) = \sigma(\mathbf{w}\cdot\mathbf{x}+b)
$$

The model output $f$ is read as "the probability that $y=1$", and the prediction rule thresholds at 0.5: class 1 when $f\ge 0.5$, class 0 otherwise. Two numeric anchors (verified in the code block below): $\sigma(0)=1/(1+e^0)=0.5$ — a point with zero linear score sits exactly on the boundary, split evenly between the classes; and $\sigma(2)\approx 0.88$ versus $\sigma(-2)\approx 0.12$ — the sigmoid turns distance from the boundary into confidence. Once the threshold is fixed at 0.5, the probability rule collapses into a purely geometric statement:

$$
f_{\mathbf{w},b}(\mathbf{x}) \ge 0.5 \;\Longleftrightarrow\; \sigma(z)\ge 0.5 \;\Longleftrightarrow\; z = \mathbf{w}\cdot\mathbf{x}+b \ge 0
$$

The decision boundary is therefore the set of points whose linear score is exactly zero: with two features, a line ($\mathbf{w}\cdot\mathbf{x}+b=0$); in higher dimensions, a hyperplane. The boundary is determined by the parameters $\mathbf{w}$ and $b$ — training logistic regression is, geometrically, moving this line. Practice items lc-q1 and lc-q2, and Assignment 2, Task 1, all hang on this equivalence.

### Cross-entropy loss

Squaring the error no longer makes sense for a probability output. The course defines a per-example loss $L(f,y)$ and averages it over the $m$ examples into the cost $J$:

$$
L(f, y) = -y\,\log(f) - (1-y)\,\log(1-f), \qquad J = \frac{1}{m}\sum_{i=1}^{m} L\!\left(f^{(i)},\, y^{(i)}\right)
$$

Read its shape in two cases. When the true $y=1$, $L=-\log f$: the loss approaches 0 as $f$ nears 1 and explodes as $f$ nears 0. When $y=0$, $L=-\log(1-f)$, perfectly symmetric. Cross-entropy specifically punishes confident mistakes: a sample with $y=1$ predicted at low probability costs a logarithmic — not quadratic — explosion, which is exactly the gradient shape training needs.

A numeric example (practice item lc-q3): with true $y=1$ and model output $f=0.8$, the loss is $L=-\ln 0.8=0.2231$ (four decimals; verified in the code block below); if $f=0.9$ then $L=0.1054$, and if $f=0.3$ then $L=1.204$ — the same sample, with the curve's steepness and asymmetry on full display.

```python
# numeric checks for sigmoid and cross-entropy (run and verified)
import math
sigma = lambda z: 1 / (1 + math.exp(-z))
print(sigma(0))                  # 0.5: z = 0 sits exactly on the decision boundary
print(sigma(2), sigma(-2))       # 0.8807970779778823 0.11920292202211755: confidence grows with |z|
print(round(-math.log(0.8), 4))  # 0.2231: loss when y = 1 and f = 0.8 (practice item lc-q3)
print(round(-math.log(0.9), 4), round(-math.log(0.3), 4))  # 0.1054 1.204
```

### Why not squared error

Why not reuse the squared error? The course gives two reasons. First, non-convexity: with a sigmoid inside, the squared-error surface stops being a bowl and becomes a rugged landscape riddled with local minima, voiding gradient descent's guarantee — the convexity of linear regression was exactly what made it safe (Lecture 2). Second, excruciatingly slow learning: the sigmoid saturates at both ends (its derivative tops out at 0.25), and the squared-error gradient is multiplied by that saturation factor, so the more wrong the sample, the flatter the sigmoid, the smaller the gradient — the samples that most deserve a push are precisely the ones that cannot move the parameters. Cross-entropy paired with the sigmoid cancels $\sigma$'s derivative out of the gradient: no saturation factor survives, and the wronger the prediction, the harder the push.

### The gradient: the same shape as linear regression

With the loss in place, training is the gradient-descent loop of Lecture 2, and the formula looks strikingly familiar:

$$
\frac{\partial J}{\partial w_j} = \frac{1}{m}\sum_{i=1}^{m}\left(f^{(i)}-y^{(i)}\right)x_j^{(i)}, \qquad \frac{\partial J}{\partial b} = \frac{1}{m}\sum_{i=1}^{m}\left(f^{(i)}-y^{(i)}\right)
$$

Compare it word for word with Lecture 2: the gradient is still "error times feature", averaged — $(f-y)x$ for linear regression and $(f-y)x$ for logistic regression, the only difference being that $f$ changes from the line $wx+b$ to $\sigma(wx+b)$. That is why the course teaches both under one roof: you are not learning two machines but one gradient-descent engine with interchangeable activations. Assignment 2, Task 2 asks you to write the complete loop: the cross-entropy cost $J$, the gradients, and the iterative update.

### L2 regularization: reining in the weights

Logistic regression overfits too: with many features (polynomial terms, high-dimensional word counts) the decision boundary contorts into a curve that flatters the training set. The official prescription matches linear regression — append a penalty to the cost that keeps the weights small overall:

$$
J_{\text{reg}} = -\frac{1}{m}\sum_{i=1}^{m}\left[y^{(i)}\log f^{(i)} + \left(1-y^{(i)}\right)\log\left(1-f^{(i)}\right)\right] + \frac{\lambda}{2m}\sum_{j=1}^{n} w_j^2
$$

Three points. First, the penalty targets the sum of squared weights and excludes the bias $b$: $b$ only shifts things and never amplifies a feature, so penalizing it is friendly fire. Second, $\lambda$ is a hyperparameter with two ends: $\lambda=0$ recovers plain logistic regression (possibly overfitting); a huge $\lambda$ lets the penalty dominate, crushes every weight toward zero, and collapses the boundary into a nearly constant verdict — underfitting (high bias). Third, regularization only edits the cost: the descent loop is untouched, and each $w_j$'s gradient simply gains a term $\lambda w_j / m$, while $b$'s gradient is unchanged. Tune $\lambda$ on the cross-validation set, sweeping a few orders of magnitude (…1, 0.3, 0.1, 0.03…), in the same spirit as tuning the learning rate (practice item lc-q4).

```python
# L2-regularized logistic regression in pure python (assignment 2, task 3)
import math

def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))

def compute_cost_reg(X, y, w, b, lam):
    m = len(X)
    ce = 0.0
    for xi, yi in zip(X, y):
        f = sigmoid(sum(wj * xij for wj, xij in zip(w, xi)) + b)
        ce += yi * math.log(f) + (1 - yi) * math.log(1 - f)
    reg = lam / (2 * m) * sum(wj * wj for wj in w)   # penalty on the weights only
    return -ce / m + reg                              # the bias is never regularized

def compute_gradients_reg(X, y, w, b, lam):
    m = len(X)
    gw = [0.0] * len(w)
    gb = 0.0
    for xi, yi in zip(X, y):
        err = sigmoid(sum(wj * xij for wj, xij in zip(w, xi)) + b) - yi
        for j, xij in enumerate(xi):
            gw[j] += err * xij
        gb += err
    return [gw[j] / m + lam * w[j] / m for j in range(len(w))], gb / m

for _ in range(iters):                                # the same descent loop as before
    gw, gb = compute_gradients_reg(X, y, w, b, lam)
    w = [wj - alpha * gj for wj, gj in zip(w, gw)]
    b = b - alpha * gb
```

### Common pitfalls

- **The name trap**: "logistic regression" is a classification algorithm. The name is a fossil of its origin — what it learns is a probability and a decision boundary, not a regression line.
- **A shaky grasp of the threshold**: the equivalence $\sigma(z)\ge 0.5 \Leftrightarrow z\ge 0$ is the source of every geometric intuition here; misremembering the boundary as "the horizontal line $y=0.5$" is the classic wrong answer in practice item lc-q2.
- **Regularizing $b$ along with the weights**: $b$ stays out of the penalty — it shifts without amplifying; crushing it toward zero only weakens the model for nothing.
- **Mixing up the two ends of $\lambda$**: $\lambda=0$ is the hands-off, overfitting end; a huge $\lambda$ is the clueless, underfitting end (high bias). Decide which end you are on before turning the dial.
- **The $\log(0)$ cliff**: in theory $f\in(0,1)$ never touches 0 or 1, but in floating point a sigmoid can saturate to exactly 1.0 or 0.0, and $\log(1-f)$ or $\log f$ explodes on the spot. The on-site judge data are constructed to stay off the cliff; on your own data, clipping $f$ a little is standard engineering hygiene.

### Practice and self-check

Complete the 3 problems of [Assignment 2 "Logistic and Regularized Logistic Regression"](/workspace/ml/a2-classification) in the workspace: sigmoid and the decision boundary, cross-entropy and gradient descent, and regularized logistic regression — Task 3's function signatures match the code block above. The practice items lc-q1 through lc-q4 on the entry page self-test the four concepts: sigmoid, boundary, cross-entropy, and $\lambda$. Afterwards, read [Lecture 4: Neural Networks and Forward Propagation](/courses/ml/learn/neural-networks): stack sigmoid units into layers, and logistic regression grows into a neural network. This lecture's entry (video parts and practice questions) is at [Logistic Regression](/courses/ml/learn/logistic-regression).
