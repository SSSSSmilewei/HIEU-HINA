> These notes were written by the HINA Association from the official materials of Course 2, Weeks 2–3 (Neural network training / Multiclass classification / Additional layers) of Andrew Ng's Machine Learning Specialization. Course © DeepLearning.AI & Stanford Online (Coursera); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Formulas and code follow the official course; on any discrepancy, the official version prevails.

## Training Details: Activation Functions, Multiclass Softmax, and the Adam Optimizer

The previous lecture built the network; this one trains it. The course breaks training into a fixed four-step loop, then adds three more pieces: the hidden layers' activation function, the multiclass output layer (softmax), and the Adam optimizer. With these pieces in place you can train a multiclass network on your own.

### The four-step training loop

Framework or not, training a neural network repeats the same four steps:

- **Forward propagation**: compute the layer activations $a^{[l]} = g(W^{[l]} a^{[l-1]} + b^{[l]})$ from the input $x$ to obtain the batch's predictions.
- **Compute the loss**: feed predictions and labels into the loss function (cross-entropy for classification, squared error for regression) to obtain one "how wrong" number.
- **Backpropagation**: working backward from the output layer, differentiate layer by layer to get the loss's gradient w.r.t. every parameter.
- **Update the parameters**: take a small step $w \leftarrow w - \alpha\,\partial J/\partial w$, return to step one, and repeat until the loss stops falling.

In the framework, `compile` names the loss and the optimizer, and `fit` runs the loop. The first two problems of Assignment 3 ask you to bypass the framework and write the forward and backward passes by hand in pure Python.

### Activation functions: hidden and output layers are chosen separately

For hidden layers, ReLU is the default answer. Sigmoid saturates on both sides — the derivative $g(z)(1-g(z))$ never exceeds $0.25$ and nearly vanishes once $z$ strays from the origin — so in deep networks the gradient is discounted layer after layer (vanishing gradients). ReLU's derivative is exactly $1$ on the positive half, never saturates, and costs a single comparison:

$$
\mathrm{sigmoid}(z) = \frac{1}{1 + e^{-z}}, \qquad \mathrm{ReLU}(z) = \max(0, z)
$$

The output layer, by contrast, is dictated by the task; there is no universal default:

- **Binary classification (yes/no)**: one unit with sigmoid, emitting a single probability.
- **Multiclass ($C \ge 3$ classes)**: $C$ units with softmax, emitting a full probability distribution (quiz nt-q4).
- **Regression (continuous targets)**: one unit with no activation (linear output), so the predictions are unbounded.

### The softmax output layer and cross-entropy

Binary classification needs a single probability; multiclass needs $C$ outputs, and they should add up to 1. Softmax turns the output scores $z_i$ into a probability distribution:

$$
a_i = \frac{e^{z_i}}{\sum_{j=1}^{C} e^{z_j}}, \qquad i = 1, \dots, C, \qquad \sum_{i=1}^{C} a_i = 1
$$

Implementing the formula directly hides a hazard: for a large score (say 600), $e^{z}$ overflows to inf. The engineering fix subtracts the maximum score before exponentiating — multiplying numerator and denominator by $e^{-\max z}$ changes nothing mathematically, and every exponent stays non-positive (quiz nt-q3).

The multiclass loss is cross-entropy, keeping only the true class's term; its gradient w.r.t. the scores $z_i$ collapses to a simple form:

$$
L = -\log a_y, \qquad \frac{\partial L}{\partial z_i} = a_i - \mathbb{1}[i = y]
$$

When softmax and cross-entropy are differentiated together, the activation's own derivative cancels, leaving "predicted probability minus one-hot": subtract 1 at the true class, keep the rest as-is (the code calls the probability vector $p$). The gradient's components always sum to 0, a handy self-check. Problem 3 of Assignment 3 asks for exactly this trio — the stable softmax, the cross-entropy, and the logit gradient:

```python
# numerically stable softmax, cross-entropy loss, and the logit gradient
import math

def softmax(z):
    zmax = max(z)                        # subtract the max: exp() never overflows
    e = [math.exp(v - zmax) for v in z]
    return [ev / sum(e) for ev in e]

z, y = [2.0, 1.0], 0                     # two-class logits, true class is 0
p = softmax(z)                           # -> [0.7311, 0.2689]
loss = -math.log(p[y])                   # cross-entropy: keep the true class only
grad = [pi - (1.0 if i == y else 0.0) for i, pi in enumerate(p)]
print([round(v, 4) for v in p])          # [0.7311, 0.2689]
print(round(loss, 4))                    # 0.3133
print([round(v, 4) for v in grad])       # [-0.2689, 0.2689]; components sum to 0
```

### A numeric example

Work $z = (2, 1)$ with true class $y = 0$ by hand: the numerators are $e^{2} = 7.389$ and $e^{1} = 2.718$, the denominator totals $10.107$, so $a_1 = 0.7311$ and $a_2 = 0.2689$ (quiz nt-q1); the loss is $-\log 0.7311 = 0.3133$; the gradient is $(0.7311 - 1,\ 0.2689) = (-0.2689,\ 0.2689)$, whose two components sum to exactly 0. Problem 3 of Assignment 3 is judged on the same convention, floats within a $10^{-4}$ tolerance.

### Adam: first momentum sets the direction, second sets the step size

Gradient descent applies one $\alpha$ to every parameter, yet different parameters need different steps, so a single choice is hard to get right. Adam (Adaptive Moment Estimation) maintains two time-smoothed momenta per parameter:

$$
v \leftarrow \beta_1 v + (1 - \beta_1)\frac{\partial J}{\partial w}, \qquad s \leftarrow \beta_2 s + (1 - \beta_2)\left(\frac{\partial J}{\partial w}\right)^{2}
$$

The first momentum $v$ (a weighted average of recent gradients) sets the **direction** — oscillating components cancel, like inertia rolling downhill. The second momentum $s$ (an average of recent squared gradients) sets the **step size** — parameters with large gradients automatically slow down, small ones speed up. Both momenta start at 0 and are underestimated early on, so the update applies a bias correction:

$$
w \leftarrow w - \alpha\,\frac{v / (1 - \beta_1^{t})}{\sqrt{s / (1 - \beta_2^{t})} + \varepsilon}
$$

The official defaults are $\beta_1 = 0.9$, $\beta_2 = 0.999$, and a tiny $\varepsilon$; a learning rate $\alpha$ starting from $10^{-3}$ works across many problems (quiz nt-q2). Adam is far less picky about the learning rate, but "less picky" is not "never tuned": when training crawls, still step through orders of magnitude.

### Common pitfalls

- **Softmax without subtracting the max**: a modest score overflows to inf and the loss turns NaN; subtracting the max is mathematically equivalent, zero-cost insurance.
- **Wrong output activation**: linear output for binary classification, a single unit for multiclass, or softmax on a regression head — the output layer, the loss, and the task must match one another.
- **Sigmoid throughout the hidden layers**: two-sided saturation caps the derivative at $0.25$ and gradients vanish in deep networks; default to ReLU.
- **Treating Adam as a cure-all**: it lowers sensitivity to the learning rate, but never adjusting $\alpha$ still stalls training; $10^{-3}$ is a starting point, not a destination.
- **Multiplying in extra factors when deriving the gradient**: for softmax with cross-entropy, the gradient w.r.t. the logits is exactly "prediction minus one-hot"; inserting $a_i(1-a_i)$-type terms is wrong.

### Practice and self-check

Complete the 3 problems of [Assignment 3 "Forward Propagation, Backpropagation, and Softmax"](/workspace/ml/a3-neural-networks) in the workspace: two-layer forward propagation, backpropagation gradients, and stable softmax with cross-entropy. The comprehension questions on this item test activation choices, softmax numerical stability, and Adam's momenta; afterwards, read [Lecture 6: Model Evaluation](/courses/ml/learn/model-evaluation) and let data the model has never seen settle how good it is.
