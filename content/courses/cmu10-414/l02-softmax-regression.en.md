> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

This page corresponds to Lecture 2 of the course, “Machine Learning Review and Softmax Regression” (three class hours). The previous lecture split deep learning systems into three layers; this lecture goes inside the topmost layer, reviews the basic concepts of machine learning, and thoroughly masters softmax regression (Softmax Regression) as the first complete example of the entire course.

Calling softmax regression the “atomic form of deep learning” is not an exaggeration: model (linear scoring), loss (cross-entropy), gradient (a two-line derivation), optimization (gradient descent), loop (forward, backward, update)—all the elements of deep learning appear here in their smallest, most verifiable form. Even better, its gradient formula $\partial \ell/\partial s = p - y$ (predicted probability minus label) is unexpectedly elegant, and for all later networks, no matter how many layers or what structure, the relationship between the output layer and the loss is always the content of this page; no matter how many intermediate structures there are, they merely “relay” the gradient back. Once this page is thoroughly understood, the work done on pages 3 and 4 is just “stuffing a few more layers in the middle.”

Structure of this lecture: first fix the shape conventions of the linear model; then explain the definition, properties, and numerically stable implementation of softmax and cross-entropy; then personally complete the entire derivation from $\partial L/\partial s$ to $\partial L/\partial W$, $\partial L/\partial b$, accompanied by a small numerical worked example with 2 samples, 2 features, and 2 classes, calculating the loss and all gradients term by term, and then independently checking them using central differences; next, explain the training loop and the intuition of the learning rate (with a one-step update and an empirical comparison of five learning rates); finally, explain the connection between the two exercises on the site and the official HW0. All numbers on this page have been verified by actual program computation; it is recommended to follow along with paper and pen.

To situate the relationship between this lecture and the homework: official HW0 is the complete implementation of this page’s content—implement the softmax loss and gradient with numpy, perform gradient checking, and then run the training loop on a real small dataset. So this page is not a perfunctory “review lecture”; what it produces is the first runnable piece of the entire course.

## Linear Models and Scores

### From Binary Classification to Multiclass Classification

The simplest classifier assigns a score to a feature vector. Binary classification uses an inner product:

$$s = w^\top x + b$$

Here $x \in \mathbb{R}^D$ is the feature vector, $w \in \mathbb{R}^D$ is the weight (Weight), and $b$ is the bias (Bias). Geometrically, $w^\top x + b = 0$ is a hyperplane in the feature space, and the sign of the score divides the space into two sides. The $i$-th component of $w$ determines “which way the score moves when feature $i$ becomes larger,” and $b$ shifts the score as a whole.

Multi-class classification ($C$ classes) assigns a set of weights to each class, stacks the $C$ sets of weights into a matrix and the $C$ biases into a vector, and obtains all scores with one matrix multiplication. A larger score means the model is more inclined toward that class, but it is not yet a probability—it can be negative and is not normalized—“turning scores into probabilities” is the task of softmax.

### Shape conventions (hard-coded, used throughout)

Matrixization must first fix the shape conventions. All pages on this site and the Needle framework follow the same “row-sample” convention:

- $X \in \mathbb{R}^{N\times D}$: $N$ samples arranged by row, with each row containing the $D$-dimensional features of one sample;
- $W \in \mathbb{R}^{D\times C}$: the $c$-th column is the set of weights that “scores class $c$”;
- $b \in \mathbb{R}^{C}$: one bias per class, added to every row (broadcast along rows);
- Score matrix $S = XW + b \in \mathbb{R}^{N\times C}$: the entry at the $n$-th row and $c$-th column is the score of sample $n$ belonging to class $c$.

Some textbooks write samples as column vectors and use $W^\top x$; the two conventions are mathematically equivalent, and mixing them is the root of errors. Needle’s Linear layer implements $y = xW + b$, consistent with this convention. Listing the shape of every quantity before implementing code can prevent more than half of the bugs later—this sentence will run throughout the entire course.

### A small forward example

Get a feel for the shape flow with a single sample. Take $x = (1, 2)$, three classes, and set the weights and biases to

$$W = \begin{bmatrix} 1 & 0 & -1 \\ 0.5 & 2 & 1 \end{bmatrix}, \quad b = (0, -1, 0.5)$$

Then the scores for the three classes are computed term by term: class 1 $1\times1+2\times0.5+0 = 2$; class 2 $1\times0+2\times2-1 = 3$; class 3 $1\times(-1)+2\times1+0.5 = 1.5$. The score vector is $(2, 3, 1.5)$: the model currently favors class 2 the most. Note that this set of $W$ and $b$ is given arbitrarily—the real parameters should be learned from data, and “learning” requires two things: a loss function that compares scores with labels, and an algorithm that modifies parameters in the direction of “making the loss smaller.” This is the content of the next two sections.

### Where features come from and where the loss goes

Add a couple of sentences of context for the machine learning review. The feature $x$ is the result of converting raw data into numerical form: flattening the 28×28 grayscale image of a handwritten digit dataset into a 784-dimensional vector is the most common $X$ in this course’s assignments. What is done on the training set is “empirical risk minimization”: make the average loss over $N$ samples as small as possible; whether the model is equally good on new samples (generalization ability) is another question, so in practice a portion of the data must be held out from training and used only for validation. This page first focuses on getting training right; techniques related to generalization (regularization, early stopping) are covered on page l07.

## Softmax and Cross-Entropy

### From scores to probabilities

softmax turns $C$ scores into $C$ positive numbers that sum to one:

$$p_i = \frac{e^{s_i}}{\sum_{j=1}^{C} e^{s_j}}, \quad i = 1, \ldots, C$$

The exponential brings two nice properties. First, it amplifies differences: for every 1 increase in the score, the relative weight of that class is multiplied by $e \approx 2.72$, winner takes all; softmax can therefore be seen as a 'softened argmax'—the soft in the name refers exactly to this. Second, when the exponential meets the logarithm in the next section, they largely cancel, making the gradient formula exceptionally concise. There is also a nice degenerate case for the two-class setting: the two class probabilities depend only on the difference in scores, $p_1 = e^{s_1}/(e^{s_0}+e^{s_1}) = \sigma(s_1 - s_0)$, which is exactly sigmoid—softmax and logistic regression are two ways of writing the same thing. Here is another useful perspective: log odds. $\log\frac{p_i}{p_j} = s_i - s_j$, the log odds of a softmax probability is exactly equal to the score difference—so 'score' is also often called logits (log odds) in the literature. The exponential in softmax is not chosen arbitrarily: it connects 'unconstrained real-valued scores' and 'normalized probabilities' in the most natural way.

### Cross-Entropy Loss

Cross-entropy loss (Cross-Entropy Loss) measures 'the gap between the predicted probability distribution and the correct answer.' Let the correct class of sample $n$ be $y_n$, and let the probability the model assigns to this class be $p_{n,y_n}$, then

$$L = -\frac{1}{N}\sum_{n=1}^{N} \log p_{n,y_n}$$

The per-sample part is $\ell = -\log p_y$. Information-theoretic intuition: $-\log p$ is the length required to encode an event that actually occurred using a code that 'believes the probability is $p$'; the more accurate the prediction, the shorter the code. The numerical behavior is more intuitive; here are several verified numbers:

| Correct-class probability $p_y$ | Loss $\ell = -\log p_y$ |
| --- | --- |
| 0.99 | 0.010050 |
| 0.9 | 0.105361 |
| 0.731059 | 0.313261 |
| 0.5 | 0.693147 |
| 0.01 | 4.605170 |

It can be seen that cross-entropy does not penalize modest mistakes (a probability of 0.5 gives a loss of only 0.69), but severely penalizes confident mistakes (a probability of 0.01 gives a loss of 4.6, and it skyrockets as confidence continues to increase). This is exactly the behavior we want. As an aside, an information-theoretic explanation: when the true label is a one-hot distribution, cross-entropy is exactly the KL divergence between the true distribution and the predicted distribution (the entropy of a one-hot distribution is zero), and 'making cross-entropy decrease' is strictly equivalent to 'making the predicted distribution approach the true distribution.' The choice of loss function does not require much 'design sense': cross-entropy plus softmax is both the most natural measure in information theory and the reason the gradient formula in the next section is concise.

### Numerical stability: subtract the maximum first

The naive implementation hides an engineering landmine: exponential explosion. Double-precision floating point overflows at around $e^{709}$, while float32 can only hold up to near $e^{88}$. For scores $s = (1000, 1001)$, the naive softmax computation:

```python
import numpy as np
s = np.array([1000.0, 1001.0])
p = np.exp(s) / np.exp(s).sum()
print(p)        # [nan nan] —— 直接爆炸
```

The measured output is two nan values: both $e^{1000}$ and $e^{1001}$ are inf, and inf divided by inf yields nan, so the loss and gradients are completely contaminated from this point on. The fix is extremely elegant: subtract the maximum value of this row $m = \max_j s_j$ from each score first:

$$p_i = \frac{e^{s_i - m}}{\sum_{j} e^{s_j - m}}$$

Why is it valid? Multiplying both the numerator and denominator by $e^{-m}$ leaves the value unchanged—softmax is inherently insensitive to a global constant shift of the scores. Why is it safe? After subtraction, all inputs to the exponential are less than or equal to zero, so they will never overflow upward; at worst, extremely small numbers underflow to 0, which only corresponds to probabilities that are already approximately zero and is harmless. Measured on the same set of scores:

```python
m = s.max()
p = np.exp(s - m) / np.exp(s - m).sum()
print(p)        # [0.26894143 0.73105857] —— 完全正常
```

There is also a second engineering iron rule to go with it: when computing the loss, do not compute probabilities first and then take the logarithm; instead, use log-sum-exp to get it in one step:

$$\mathrm{logsumexp}(s) = m + \log \sum_j e^{s_j - m}, \quad \ell = \mathrm{logsumexp}(s) - s_y$$

Take the log first and then subtract, fundamentally avoiding $\log 0$. These two points (subtracting the maximum in softmax, using logsumexp for the loss) are the grading points for the logsumexp-softmax exercise on the site, and are also how all real frameworks implement it.

## Gradient derivation (must derive by hand)

This is the core of this lecture: starting from $L$, derive all the gradients with respect to the scores $S$, the parameters $W$, and $b$, with every step verifiable. Please follow along with pen and paper.

### Step 1: Gradient of the single-sample loss with respect to the scores

Rewrite the single-sample loss as “logsumexp minus the score of the correct class” (which is exactly the equivalent expansion of $-\log p_y$):

$$\ell = -s_y + \log \sum_k e^{s_k}$$

First prove a key lemma:

$$\frac{\partial}{\partial s_j} \log\sum_k e^{s_k} = \frac{e^{s_j}}{\sum_k e^{s_k}} = p_j$$

The derivation has only two lines: let $Z = \sum_k e^{s_k}$, then $\partial Z/\partial s_j = e^{s_j}$; composite differentiation $(\log Z)' = Z'/Z = e^{s_j}/Z = p_j$.

Thus, the gradient of the single-sample loss with respect to the scores is

$$\frac{\partial \ell}{\partial s_j} = p_j - \mathbb{1}[j = y]$$

where the indicator function $\mathbb{1}[j=y]$ takes 1 when $j$ is the correct class and 0 otherwise; it is exactly the $j$-th component of the label one-hot encoding (One-Hot Encoding). In vector form, in one sentence:

$$\nabla_s \ell = p - y$$

The intuition behind this formula is very straightforward: the gradient equals “predicted probability minus the correct answer.” If a class is overestimated ($p_j > y_j$), the gradient is positive, and gradient descent will suppress its score; an underestimated class is raised. The exponential and logarithm cancel exactly in the derivation—this is the deeper reason for pairing softmax with cross-entropy.

### Step 2 and Step 3: Batch averaging, then chain to the parameters

Training minimizes the full-batch average $L = \frac{1}{N}\sum_n \ell_n$. The averaging only introduces a single division:

$$\frac{\partial L}{\partial S} = \frac{1}{N}(P - Y) = G$$

where $P$ is the softmax probability matrix over all samples, and $Y$ is the one-hot label matrix. Then chain the gradient back to the parameters along $S = XW + b$. Weights: $S_{nc} = \sum_d X_{nd}W_{dc} + b_c$; each $W_{dc}$ affects the scores of all $N$ samples on class $c$, and summing them up yields

$$\frac{\partial L}{\partial W} = X^\top G = \frac{1}{N}X^\top(P - Y)$$

Bias: $b_c$ likewise appears in the class-$c$ score of every sample, and the gradient is the average over samples of their contributions in the class direction

$$\frac{\partial L}{\partial b} = \frac{1}{N}\sum_{n=1}^{N}(p_n - y_n) = G^\top \mathbf{1}_N$$

Shape self-check: $X^\top G$ is $(D\times N)(N\times C) = D\times C$, with the same shape as $W$; the gradient of $b$ is $C$-dimensional. Every matrix shape “matches up,” which is evidence that the derivation did not mix up rows and columns.

The three most common implementation pitfalls all occur in this section: first, forgetting to divide by $N$—the gradient is magnified by a factor of $N$, the effective learning rate becomes larger, which is unnoticeable on small data but immediately diverges on real data; second, not subtracting the maximum in softmax—with large scores, the forward pass becomes nan first, and the gradient follows as nan; third, not converting labels to one-hot and directly treating class indices as numerical values—the gradient is completely wrong. None of these three problems raises an error; they only make training fail silently, so after writing the code, run a gradient check first before training.

### Complete worked example: 2 samples, 2 features, 2 classes

All numbers have been verified by program (the products below are calculated at full precision and displayed to 6 decimal places; when recalculating with the rounded values in the table, a discrepancy of 0.000001 may appear in the last digit, which is normal rounding error). Setup:

$$X = \begin{bmatrix} 1 & 2 \\ 3 & 1 \end{bmatrix}, \quad W = \begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}, \quad b = (0, 0), \quad y = (0, 1)$$

Step 1, compute the scores, term by term: $s_{11} = 1\times0+2\times1 = 2$, $s_{12} = 1\times1+2\times0 = 1$, $s_{21} = 3\times0+1\times1 = 1$, $s_{22} = 3\times1+1\times0 = 3$:

$$S = XW + b = \begin{bmatrix} 2 & 1 \\ 1 & 3 \end{bmatrix}$$

Step 2, compute the probabilities. Keep the exact exponential form for easy manual verification (divide numerator and denominator by $e$ or $e^1$):

- Sample 1: softmax$(2, 1) = \dfrac{(e^2, e)}{e^2+e} = \dfrac{(e, 1)}{e+1} = (0.731059,\ 0.268941)$
- Sample 2: softmax$(1, 3) = \dfrac{(e, e^3)}{e+e^3} = \dfrac{(1, e^2)}{1+e^2} = (0.119203,\ 0.880797)$

$$P = \begin{bmatrix} 0.731059 & 0.268941 \\ 0.119203 & 0.880797 \end{bmatrix}$$

Step 3, compute the loss. The correct class for sample 1 is 0, with probability 0.731059, so it is correct: $\ell_1 = -\ln 0.731059 = 0.313262$; the correct class for sample 2 is 1, with probability 0.880797, also correct: $\ell_2 = -\ln 0.880797 = 0.126928$.

$$L = \frac{0.313262 + 0.126928}{2} = 0.220095$$

Step 4, score gradient $G = (P - Y)/2$ ($Y$ is the one-hot label matrix $\begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$):

$$G = \frac{1}{2}\left(\begin{bmatrix} 0.731059 & 0.268941 \\ 0.119203 & 0.880797 \end{bmatrix} - \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}\right) = \begin{bmatrix} -0.134471 & 0.134471 \\ 0.059601 & -0.059601 \end{bmatrix}$$

Step 5, weight gradient (listed term by term):

$$\frac{\partial L}{\partial W} = X^\top G = \begin{bmatrix} 1 & 3 \\ 2 & 1 \end{bmatrix}\begin{bmatrix} -0.134471 & 0.134471 \\ 0.059601 & -0.059601 \end{bmatrix} = \begin{bmatrix} 0.044334 & -0.044334 \\ -0.209340 & 0.209340 \end{bmatrix}$$

The four elements are computed separately: at $(1,1)$, $1\times(-0.134471)+3\times0.059601 = 0.044334$; at $(1,2)$, $1\times0.134471+3\times(-0.059601) = -0.044334$; at $(2,1)$, $2\times(-0.134471)+1\times0.059601 = -0.209340$; at $(2,2)$, $2\times0.134471-0.059601 = 0.209340$.

Step 6, bias gradient (sum over samples and then average):

$$\frac{\partial L}{\partial b} = \begin{bmatrix} -0.134471+0.059601 \\ 0.134471-0.059601 \end{bmatrix} = \begin{bmatrix} -0.074869 \\ 0.074869 \end{bmatrix}$$

Finally, independently verify with central difference (Central Difference, detailed on page 3), step size $h = 10^{-5}$:

```python
import numpy as np

X = np.array([[1., 2.], [3., 1.]])
W = np.array([[0., 1.], [1., 0.]])
b = np.zeros(2)
y = np.array([0, 1])

def loss(W, b):
    s = X @ W + b
    m = s.max(axis=1, keepdims=True)                 # 数值稳定：减行最大值
    lse = m + np.log(np.exp(s - m).sum(axis=1, keepdims=True))
    return (lse.reshape(2) - s[np.arange(2), y]).mean()

h = 1e-5
num = np.zeros_like(W)
for i in range(2):
    for j in range(2):
        Wp, Wm = W.copy(), W.copy()
        Wp[i, j] += h
        Wm[i, j] -= h
        num[i, j] = (loss(Wp, b) - loss(Wm, b)) / (2 * h)
print(num)
```

The measured output matches the analytical gradient element by element: [[ 0.044334, -0.044334], [-0.20934, 0.20934 ]], with a maximum absolute error of $1.8\times10^{-11}$ (same for the bias). The analytical derivation and machine reconciliation all pass.

## Training loop

### Pseudocode and walking through one step

With the forward pass, loss, and gradients in place, the training loop is simply mechanically repeating "forward, backward, update":

```text
初始化 W、b（全零或小随机数）
重复 T 步：
    S ← XW + b                前向：算得分
    L ← 交叉熵损失(S, y)       前向：算损失
    dW, db ← 解析梯度公式      反向：套上一节的两条公式
    W ← W − lr·dW             更新：沿负梯度走一小步
    b ← b − lr·db
```

Take one actual step with the example just used, learning rate (Learning Rate) lr = 0.5. After the update

$$W' = W - 0.5\frac{\partial L}{\partial W} = \begin{bmatrix} -0.022167 & 1.022167 \\ 1.104670 & -0.104670 \end{bmatrix}$$

Recompute the loss to get $L' = 0.180942$, dropping from 0.220095 to 0.180942—gradient descent really is descending. Looking closer at what one update did to the two samples respectively: sample 1's loss dropped from 0.313262 to 0.225545, while sample 2's loss slightly rose from 0.126928 to 0.136340. The reason lies in parameter sharing: both samples use the same set of $W$; sample 1 strongly demands lowering the $(2,2)$ position of $W$ (downward pressure $2\times0.134471 = 0.268941$), while sample 2 only mildly demands raising it ($1\times0.059601$), and the net gradient $+0.209340$ is still downward—so sample 2's correct-class score instead slightly decreases. This is exactly the essence of batch gradient descent: $W$ moves along the direction of 'decreasing the average loss over the whole batch,' and an individual sample's loss can absolutely rise temporarily. The reconciliation number for the full-batch average: $(0.225545 + 0.136340)/2 = 0.180942$, it checks out.

### Learning rate: measured comparison of one step

The learning rate is the step-size hyperparameter (Hyperparameter): too small and it moves too slowly; too large and it crosses over the valley bottom in one step. On the same example, actually test one step for each of several different learning rates:

| Learning rate lr | Loss L after one step | Effect of a single step |
| --- | --- | --- |
| 0.1 | 0.211216 | slow decrease |
| 0.5 | 0.180942 | clear decrease |
| 2.0 | 0.123852 | The problem in this example is extremely small; a large step is instead faster |
| 10.0 | 0.242239 | Crosses over the valley bottom; loss rebounds beyond the starting point |
| 25.0 | 0.983769 | diverges greatly |

When lr = 25, the conflict is sharply amplified: after the update, sample 1's loss is driven to 0 (one step 'serves' it to perfection), while sample 2's loss rises to 1.97. When the learning rate is too large, this 'favoring one at the expense of the other' can turn into training divergence and loss becoming NaN in real networks. One more thing puts us at ease: the cross-entropy loss of softmax regression is a convex function (Convex Function) with respect to $W$ and $b$, and a local optimum is the global optimum—when training goes poorly, the problem is almost always the learning rate or an implementation bug, not 'getting stuck in a bad local minimum.' More refined learning rate schedules (warmup, cosine decay) are expanded on in the l05 page.

The goal of HW0 is to run this entire loop end to end on a real small dataset: implement a stable softmax loss and gradient (using the formulas on this page), and after looping for some number of steps, have the loss converge and the classification accuracy pass the threshold. This is the first 'from formulas to a runnable program' in the entire course.

### From one step to one hundred steps: the complete training loop

Stringing “one step” into “one hundred steps” gives the complete training program, and it is also the skeleton of the softmax-regression problem on the site:

```python
import numpy as np

X = np.array([[1., 2.], [3., 1.]])
y = np.array([0, 1])
Y = np.eye(2)[y]                     # 独热标签
W = np.zeros((2, 2))                 # 从全零参数开始
b = np.zeros(2)
lr = 0.5

for t in range(1, 101):
    S = X @ W + b                    # 前向：得分
    m = S.max(axis=1, keepdims=True)
    lse = m + np.log(np.exp(S - m).sum(axis=1, keepdims=True))
    L = (lse.reshape(2) - S[np.arange(2), y]).mean()
    P = np.exp(S - m)
    P = P / P.sum(axis=1, keepdims=True)
    G = (P - Y) / 2                  # 反向：得分梯度
    W = W - lr * (X.T @ G)           # 更新权重
    b = b - lr * G.sum(axis=0)       # 更新偏置
    if t in (1, 5, 10, 100):
        print(t, L)
```

Measured output (lr = 0.5; what is printed is the loss before each step’s update):

```text
1 0.693147
5 0.211806
10 0.105572
100 0.009871
```

Starting from all-zero parameters, the loss at the first step is $\ln 2 = 0.693147$—with all-zero scores the two classes each have probability one half; this is the “knows nothing” baseline, and it is also the expected loss of any random binary classifier. After that the loss decreases monotonically: step 5 is 0.211806, step 10 is 0.105572, and step 100 is 0.009871; the final parameters are $W = \begin{bmatrix} -1.483584 & 1.483584 \\ 1.671481 & -1.671481 \end{bmatrix}$, $b = (0.371876, -0.371876)$. The two samples are linearly separable to begin with, and training makes the boundary increasingly “confident”; the loss tending to zero is the expected outcome for a convex problem.

One last honest note: full-batch gradient descent is not realistic on real datasets—every step requires scanning all the data. Real training uses mini-batches: each step samples only a subset of examples to estimate the gradient; the gradient is noisy, but each step is much cheaper. The trade-off is expanded on the l05 page. This page first works through the mechanics of the “noise-free version.”

## Connection to the problems on the site

The in-site OJ provides two problems with the same core as HW0:

- softmax-regression: fully implement the training loop—given training data and number of steps T, perform T steps of full-batch gradient descent, and output the final W and final loss. It tests the four-piece set: stable softmax, loss, analytical gradient, and update loop. It is strongly recommended to first use the 2-sample example on this page to check your formulas locally against the answers before submitting.
- logsumexp-softmax: the input values are very large (scores on the order of thousands), specifically testing the numerically stable implementation of “subtract the maximum” and logsumexp. A naive implementation will directly output nan on the in-site test cases and be judged wrong; this problem effectively turns the “numerical stability” section of this page into a must-pass checkpoint.

The official HW0 is its ndarray version: implement the softmax loss and gradient with numpy, pair it with central-difference gradient checking, and then train on a small dataset. The in-site problems and the official assignment are mathematically completely homologous, with different implementation scales; you can start from either side.

## Summary and Self-Check

Key points review:

- softmax regression is the atomic form of deep learning: linear scores $S = XW + b$, probabilities $P = \mathrm{softmax}(S)$, cross-entropy loss, and the gradient descent training loop—none is missing.
- The most important formula is $\partial L/\partial S = (P - Y)/N$; chaining one more step gives $\partial L/\partial W = X^\top(P-Y)/N$, and $\partial L/\partial b$ is averaged over samples. The output layers of all later networks use this same set.
- Two iron rules for numerical stability: softmax first subtracts the row maximum, and the loss uses logsumexp. In float32, $e^{89}$ overflows, and a naive implementation directly gives nan.
- Shape conventions are fixed (samples by rows, $W$ is $D\times C$, $b$ broadcasts along rows); list the shapes before implementing.
- The training loop skeleton is only a dozen or so lines (forward computes loss, backward applies formulas, update), and the learning rate is the only sensitive knob in it: in this example, lr = 0.5 reduces the loss from 0.220095 to 0.180942 in one step, and lr = 25 pushes it to 0.98 in one step; starting from all-zero parameters, 100 steps reduce it to 0.0099 (ln 2 at the all-zero starting point is the baseline loss for binary classification “knowing nothing”). Samples within a batch share parameters, so the loss on a single sample may temporarily increase.

Self-check questions:

- Close the lecture notes and write out the formula for $\partial L/\partial W$, noting the shape of each matrix; then explain why $X^\top$ appears here and whose gradient it accumulates onto whom.
- A sample has one-hot label (0, 1), and the model outputs probabilities (0.9, 0.1). Write its gradient row with respect to the scores, and explain in which direction the scores of the two classes move after one step of gradient descent.
- Why is the result unchanged after softmax subtracts the row maximum? Under float32, what happens if softmax is implemented directly on scores (89, 88)? Also explain why the logsumexp formulation preserves both the loss and the gradient.
