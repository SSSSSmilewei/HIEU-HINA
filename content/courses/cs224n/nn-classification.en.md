# Neural Network Classification and Backpropagation

> This page follows the official Stanford CS224n course notes (2019 Note 3, Neural Networks, Backpropagation, and Note 2, Word Vectors II, Section 3) and the Winter 2023 Lecture 3 slides, Neural net learning: Gradients by hand and algorithmically (© the Stanford CS224n course staff; the official policy welcomes use with acknowledgment). The Chinese translation was machine-assisted and human-revised; technical terms, formulas, and code correspond paragraph by paragraph. The English original is authoritative. This unofficial translation is for internal, non-commercial study only.

## From word vectors to classifiers: softmax and cross-entropy

With word vectors from the last lecture in hand, most real NLP tasks can be phrased as classification: label a sentence's sentiment as positive, negative, or neutral; in named-entity recognition (NER) decide which entity class the center word belongs to in a given context — for the input "Jim bought 300 shares of Acme Corp. in 2006" the desired output is "[Jim]_Person bought 300 shares of [Acme Corp.]_Organization in [2006]_Time". The training set is a collection of pairs $\{(x^{(i)}, y^{(i)})\}_{1}^{N}$: $x^{(i)}$ is a $d$-dimensional word vector produced by some embedding technique, and $y^{(i)}$ is a $C$-dimensional one-hot label. The classifier computes the probability that word vector $x$ belongs to class $j$ with a softmax:

$$p(y_j = 1 \mid x) = \frac{\exp(W_{j\cdot}\, x)}{\sum_{c=1}^{C} \exp(W_{c\cdot}\, x)}$$

The training objective is the cross-entropy loss. In information-theoretic terms, the cross-entropy between the true distribution $p$ and the model distribution $q$ is $H(p, q) = -\sum_{j=1}^{C} p_j \log q_j$; when the ground truth $p$ is one-hot with a single 1 at the correct class, only one term survives, $-\log p(y \mid x)$ — "minimize the negative log-probability of the correct class" — which is exactly the loss form you will actually use in PyTorch. Summing the per-example loss over the whole dataset and treating both the weights and the word vectors as trainable parameters $\theta$ gives the full objective. Count the parameters: a linear softmax classifier has $C \cdot d$ weights, and if all $|V|$ word vectors of $d$ dimensions are updated too, the total is $C \cdot d + |V| \cdot d$ — a startlingly large number for such a simple decision boundary, highly prone to overfitting, so a regularization term encoding the Bayesian prior that parameters should be near zero is added:

$$J = -\sum_{i=1}^{N} \log \frac{\exp\left(W_{k(i)\cdot}\, x^{(i)}\right)}{\sum_{c=1}^{C} \exp\left(W_{c\cdot}\, x^{(i)}\right)} + \lambda \sum_{k=1}^{C d + d|V|} \theta_k^2$$

Here $k(i)$ returns the correct-class index for example $x^{(i)}$, and $\lambda$ controls the relative weight of the regularizer. Optimization is (stochastic) gradient descent. Note a key deep-learning commitment: $\theta$ includes the data representation itself — the word vectors are parameters that get trained along with the task.

$$\theta^{(t+1)} = \theta^{(t)} - \alpha\, \nabla_{\theta^{(t)}} J$$

So should pretrained word vectors be retrained on the downstream task? The official notes give a cautionary example: in a two-dimensional space, "Telly", "TV", and "Television" are all classified correctly at first; if the downstream training set contains only the first two, retraining drags those two vectors around and shifts the decision boundary, so "Television" — which appears only in the test set — gets misclassified. Conclusion: with a small training set, do not retrain (it will most likely hurt); only when the training set is large enough to cover most of the vocabulary does retraining stand a chance of helping.

## Window classification: concatenating context into one vector

Classifying from a single word vector rarely works on real language: the same word means different things in different contexts — "to sanction" can mean "to permit" or "to punish" depending on context, and there is no way to tell without looking around it. The actual input is usually a short sequence of words: a window centered on the word of interest with some words on each side. Window size is a tunable hyperparameter, and the rule of thumb in the official notes is that narrower windows do better on syntactic tests while wider windows do better on semantic tests. Window classification concatenates the vectors of all words in the window into one long vector and feeds it to the softmax model of the previous section — simply replace $x^{(i)}$ wholesale with $x_{\text{window}}^{(i)}$, e.g. for a window of two words on each side:

$$x_{\text{window}}^{(i)} = \begin{bmatrix} x^{(i-2)} \\ x^{(i-1)} \\ x^{(i)} \\ x^{(i+1)} \\ x^{(i+2)} \end{bmatrix}$$

During backpropagation, the gradient of the loss with respect to the window vector is likewise one long stacked vector $\delta_{\text{window}}$; an implementation must slice it up and distribute each piece back to the word vector of the corresponding word for the update. A concrete number: with 4-dimensional word vectors and a 5-word window, $x_{\text{window}} \in \mathbb{R}^{20}$ — exactly the input of the dimension walkthrough below.

## Neurons, a single layer, and the forward pass

The decision boundary of a linear softmax classifier is, well, linear, which is not enough on many datasets. Neural networks are a family of classifiers that can draw non-linear decision boundaries, and their basic building block is the neuron: a computational unit that takes an $n$-dimensional input and produces a single scalar activation, parameterized by an $n$-dimensional weight vector $w$ and a bias scalar $b$. The classic choice is the sigmoid (binary logistic regression) unit:

$$a = \frac{1}{1 + \exp\left(-(w^{\top} x + b)\right)}$$

Folding the bias into the weights by appending a constant-1 input, this is equivalently $a = \sigma\left([w^{\top}\ b] \cdot [x\ 1]\right)$. The earliest prototype is the threshold unit of McCulloch & Pitts (1943), $a = \mathbb{1}(Wx > \theta)$ — a step has no slope, so no gradient-based learning is possible, which is why modern units use smooth "squashing" functions instead. Place $m$ such units side by side, all receiving the same input $x$: stack the per-unit weights into a matrix $W \in \mathbb{R}^{m \times n}$ and the biases into a vector $b \in \mathbb{R}^{m}$, then apply the activation elementwise after the linear map:

$$z = Wx + b, \qquad a = \sigma(z) = \sigma(Wx + b)$$

These activations can be read as indicators of whether certain weighted combinations of features are present; later layers combine them to do the classification. Why must it be non-linear? If every layer were a linear map, stacking them would still be linear: $W_1 W_2 x = Wx$, so any depth collapses to one linear layer; inserting non-linearities between layers is what lets the network approximate arbitrarily complex functions.

The feed-forward computation, still with NER: for the sentence "Museums in Paris are amazing", decide whether the center word Paris is a named entity. Just knowing which words occur in the window may not suffice — "Museums being the first word" may matter only if "in is the second word" — and such interactions between words cannot be captured by feeding word vectors straight into a softmax; an intermediate layer must score them first. So take a matrix $U \in \mathbb{R}^{m \times 1}$ that produces one unnormalized score from the activations:

$$s = U^{\top} a = U^{\top} f(Wx + b)$$

The dimension walkthrough of the official notes: with 4-dimensional word vectors and a 5-word window, the input is $x \in \mathbb{R}^{20}$; with 8 sigmoid units in the hidden layer and 1 score as the output, $W \in \mathbb{R}^{8 \times 20}$, $b \in \mathbb{R}^{8}$, $U \in \mathbb{R}^{8 \times 1}$, and $s \in \mathbb{R}$. The stage-wise forward pass is three lines: $z = Wx + b$, $a = \sigma(z)$, $s = U^{\top} a$. All parameters of the network (word vectors included) are trained by gradient descent — computing that gradient is the subject of this page. For a numeric feel first: in this 4-dimensional toy setting $W$ alone has $8 \times 20 = 160$ parameters, and with realistic embedding widths (hundreds of dimensions) the count explodes — precisely why vectorization and regularization are mandatory.

For binary classification ("is the center word a location or not"), the official 2023 slides write the objective directly as the model probability of the correct class: $J = \sigma(s) = 1/(1 + e^{-s})$; maximizing it is equivalent to minimizing $-\log \sigma(s)$. A number: if a window yields $s = 2$, then $J = \sigma(2) \approx 0.8808$ and the corresponding loss is $-\log \sigma(2) \approx 0.1269$. The multiclass version computes $C$ scores for the window and applies a softmax with cross-entropy, as in the first section.

The 2019 notes also present the max-margin objective: the score of a "true" window must beat that of a "corrupt" one by at least a positive margin. Let $s$ be the score of the true window "Museums in Paris are amazing" and $s_c$ the score of the corrupt window "Not all museums in Paris"; the requirement is $s$ over $s_c$ by at least $\Delta$ (which can be rescaled to $\Delta = 1$ with the other parameters adapting, at no change in performance), otherwise a loss is charged:

$$J = \max(1 + s_c - s,\ 0)$$

Walk through the numbers: with $s = 2$ and $s_c = 1.2$, $J = \max(1 + 1.2 - 2,\, 0) = 0.2 > 0$ — the margin is violated, $\partial J/\partial s = -1$ and $\partial J/\partial s_c = +1$, and gradients flow down each window's forward path; if $s_c \le s - 1$ then $J = 0$, every gradient is zero, and no update happens — "we only care whether the true example wins by the margin; nothing else matters". This objective is most commonly associated with support vector machines (SVMs); see SVM material for functional vs. geometric margins.

## Computation graphs and gate-by-gate backpropagation

Software represents the network equations as a computation graph: source nodes are inputs, interior nodes are operations, and edges pass operation results downstream. One pass in topological order is forward propagation; traversing in reverse to pass gradients back is backpropagation. Backprop is the recursive application of the (generalized, multivariate, matrix-form) chain rule plus one trick: reuse derivatives already computed for higher layers when computing derivatives for lower layers, avoiding duplicated work. The core rule in one sentence: **downstream gradient = upstream gradient × local gradient** — each node first receives the upstream gradient of the loss with respect to its output (the error signal, written $\delta$), multiplies it by the local gradient of its output with respect to each input, and hands each input its downstream gradient; a node with several inputs has one local gradient per input, each multiplied separately.

The classic slide example covers all three gate types at once: $f = (1 + 2) \times \max(2, 0)$. Forward: the add gate computes $1 + 2 = 3$; the max gate computes $\max(2, 0) = 2$; the multiply gate computes $3 \times 2 = 6$. Backward starts from the upstream gradient $1$ at the output, filling in the gates:

| Gate | Upstream gradient | Forward | Local gradients | Downstream gradients |
| --- | --- | --- | --- | --- |
| $\times$ | $1$ | $3 \times 2 = 6$ | $\partial f/\partial 3 = 2$; $\partial f/\partial 2 = 3$ | $1 \times 2 = 2$; $1 \times 3 = 3$ |
| $+$ | $2$ | $1 + 2 = 3$ | $\partial f/\partial 1 = 1$; $\partial f/\partial 2 = 1$ | $2 \times 1 = 2$; $2 \times 1 = 2$ |
| $\max$ | $3$ | $\max(2, 0) = 2$ | $\partial f/\partial 2 = 1$; $\partial f/\partial 0 = 0$ | $3 \times 1 = 3$; $3 \times 0 = 0$ |

The gate intuitions (the slides' own words): the add gate "distributes" the upstream gradient to each summand; the max gate "routes" the upstream gradient — all of it to the larger input, zero to the smaller; the multiply gate "switches" the upstream gradient — multiplying it by the value of the other input on its way through. If a node's output feeds several downstream nodes (outward branches), the arriving downstream gradients must be **summed**. In this example the four leaf inputs end up with final gradients: the $1$ into the add gate gets $2$, the $2$ into the add gate gets $2$, the $2$ into the max gate gets $3$, and the $0$ gets $0$ — verified exactly by numerically differentiating each leaf with centered differences (see the self-check note at the end of this page).

Efficiency-wise you cannot "run backward from scratch once per parameter" — that re-computes shared paths explosively; the correct approach is one backward traversal that computes all parameter gradients at once, caching each node's $\delta$ along the way (this is exactly the $\delta^{(k)}$ recursion of the hand derivation below). Done correctly, backprop has the same big-O complexity as one forward pass. Modern deep-learning frameworks (PyTorch, TensorFlow) infer this whole gradient flow automatically via automatic differentiation: for each node type the author only hand-writes "how to compute the forward output" and "given the gradient of the output, how to compute the gradients of the inputs".

## Matrix calculus: the shape rule and the outer-product formula

First nail down the word "gradient". For a scalar function $f(x) = x^3$ the gradient is the derivative $f'(x) = 3x^2$, meaning "how much does the output move if the input moves a bit": the two numbers from the official slides are, at $x = 1$ the slope is 3 and $1.01^3 = 1.030301$; at $x = 4$ the slope is 48 and $4.01^3 = 64.481201$. For a function with one output and $n$ inputs the gradient is the vector of $n$ partial derivatives; with $m$ outputs and $n$ inputs it generalizes to the Jacobian matrix — the $m \times n$ matrix of partials, and the multivariate chain rule is just multiplying the Jacobians along the way. An elementwise activation $f$ applied to an $n$-dimensional vector ($n$ outputs, $n$ inputs) has a diagonal Jacobian $\mathrm{diag}(f'(z_1), \dots, f'(z_n))$ — which is where the elementwise product $\circ$ in backprop comes from.

Now derive the full gradient for this page's network $s = U^{\top} f(Wx + b)$ by hand. Break the equation into three simple pieces: $z = Wx + b$, $a = f(z)$, $s = U^{\top} a$; write each Jacobian and multiply per the chain rule, writing $\delta_z$ for the upstream gradient arriving at $z$. Given the gradient with respect to the score at the output (a scalar; the 2023 slides compute $\partial s/\partial(\cdot)$ for simplicity, and the true loss's upstream gradient just multiplies in front), the piece-by-piece results are:

$$\delta_z = f'(z) \circ U, \qquad \frac{\partial s}{\partial U} = a, \qquad \frac{\partial s}{\partial b} = \delta_z, \qquad \frac{\partial s}{\partial W} = \delta_z\, x^{\top}, \qquad \frac{\partial s}{\partial x} = W^{\top} \delta_z$$

Here enters the **shape convention**: the gradient of a parameter must have the same shape as the parameter itself — the gradient of $W \in \mathbb{R}^{m \times n}$ is $m \times n$. This sometimes disagrees with the Jacobian form (a Jacobian's rows count outputs and columns count parameters, which makes the chain-rule products convenient but the shape awkward for SGD updates). The slides offer two workflows: derive in Jacobian form to the end and transpose once at the end to match the parameter's shape; or follow the shape convention throughout, using "the dimensions must line up" to decide where transposes go — a handy check is that the error $\delta$ arriving at a hidden layer has that hidden layer's dimensionality. Where do the transposes come from? The hacky but useful answer is "whatever makes the dimensions work"; the full explanation: in $z_i = \sum_j W_{ij} x_j$ each $W_{ij}$ influences one output along exactly one path, so $\partial J/\partial W_{ij} = \delta_i x_j$, and $\delta_i x_j$ is precisely the $(i, j)$ entry of the outer product $\delta x^{\top}$ — the combination "every input line feeds every output line" naturally produces an outer product.

A numeric verification of the outer-product rule: take $J = u^{\top} (Wx)$ with $u = (0.5, -0.5)^{\top}$, $x = (1, 2)^{\top}$, $W = \begin{bmatrix} 0.1 & 0.2 \\ 0.3 & 0.4 \end{bmatrix}$. Then $\delta = u$ and the analytic gradient is $\delta x^{\top} = \begin{bmatrix} 0.5 & 1 \\ -0.5 & -1 \end{bmatrix}$; differentiating each of the 4 entries numerically with centered differences at $e = 10^{-6}$ agrees exactly.

Generalize to many layers: write $\delta^{(k)}$ for the backpropagated error at the input $z^{(k)}$ of layer $k$'s neurons, with $W^{(k)}$ the transfer matrix carrying layer $k$'s output to layer $k+1$'s input ($W^{(1)} = W$, $W^{(2)} = U$). The 2019 notes derive the single-weight case via the "error sharing" view: the single weight $W_{ij}^{(k)}$ affects only the input $z_i^{(k+1)}$ of neuron $i$ in layer $k+1$, and walking the path "$z_i \to a_i \to$ share $\to z_j \to a_j$" multiplying local gradients gives $\partial J/\partial W_{ij}^{(k)} = \delta_i^{(k+1)} a_j^{(k)}$; a bias is mathematically equivalent to a weight whose input is always 1, so the bias gradient is simply that neuron's $\delta$. Stack into matrices and a whole layer's gradient fits on one line:

$$\nabla_{W^{(k)}} J = \delta^{(k+1)} \left(a^{(k)}\right)^{\top}, \qquad \frac{\partial J}{\partial b^{(k+1)}} = \delta^{(k+1)}, \qquad \delta^{(k)} = f'\!\left(z^{(k)}\right) \circ \left( W^{(k)\top} \delta^{(k+1)} \right)$$

Two points on vectorized implementation: first, matrix operations in scientific libraries such as NumPy/SciPy are dramatically faster than elementwise Python loops, so in practice you must vectorize; second, $\delta^{(k)}$ depends only on $\delta^{(k+1)}$ — during the backward pass, save $\delta^{(k+1)}$ and use it to derive $\delta^{(k)}$, then $\delta^{(k-1)}$, and so on — one forward pass plus one backward pass completes the whole update. This recursive reuse is exactly what makes backpropagation computationally affordable.

## Training practice: gradient checks, activation functions, and optimizers

### Numerical gradient checking

A wrong analytic gradient still "runs" — it just quietly hurts results — so numerical gradient checking is the safety net: perturb the $i$-th element of the parameter vector by $\pm e$ (with $e$ typically $10^{-5}$), run one forward pass each, and approximate that element's gradient with the centered difference:

$$f'(\theta_i) \approx \frac{J\left(\theta^{(i+)}\right) - J\left(\theta^{(i-)}\right)}{2e}$$

Taylor's theorem shows the centered difference has error proportional to $e^2$, more accurate and stable than the one-sided difference (perturbing only in the positive direction, with larger error) — the intuition is that estimating a slope at a point requires looking at the function on both sides of it. Numbers: for $f(x) = x^3$ at $x = 2$, $e = 10^{-5}$, the analytic gradient is 12, the centered difference gives 12.0000000002, and the one-sided difference gives 12.00006. If it is so accurate, why not train with it? Compute does not allow it: each parameter element costs two forward passes, a network of a million parameters would need two million forward passes per iteration, and SGD runs for thousands of iterations; hence numerical gradients are never used for training, only to sanity-check analytic gradients — in the old days of writing everything by hand this was the key test, and today it mainly validates custom layers. The reference implementation from the official notes (perturb per parameter, and always restore):

```python
def eval_numerical_gradient(f, x):
    """A naive implementation of numerical gradient of f at x.
    - f: a function that takes a single argument
    - x: the point (numpy array) to evaluate the gradient at
    """
    fx = f(x)                      # evaluate function value at original point
    grad = np.zeros(x.shape)
    h = 0.00001
    it = np.nditer(x, flags=["multi_index"], op_flags=["readwrite"])
    while not it.finished:
        ix = it.multi_index
        old_value = x[ix]
        x[ix] = old_value + h      # increment by h
        fxh = f(x)                 # evaluate f(x + h)
        x[ix] = old_value - h      # decrement by h
        fxh2 = f(x)                # evaluate f(x - h)
        x[ix] = old_value          # restore the original value (very important!)
        grad[ix] = (fxh - fxh2) / (2 * h)   # the slope
        it.iternext()
    return grad
```

### Activation functions

Beyond sigmoid, practice has a whole shelf of non-linear units (the $f$ of the previous section) that can be swapped in wholesale; their definitions and derivatives are (all substitutable for the sigmoid):

$$\sigma(z) = \frac{1}{1 + \exp(-z)}, \qquad \sigma'(z) = \sigma(z)\left(1 - \sigma(z)\right)$$

$$\tanh(z) = \frac{\exp(z) - \exp(-z)}{\exp(z) + \exp(-z)} = 2\sigma(2z) - 1, \qquad \tanh'(z) = 1 - \tanh^2(z)$$

$$\mathrm{hardtanh}(z) = \max(-1, \min(z, 1)), \qquad \mathrm{softsign}(z) = \frac{z}{1 + |z|}, \qquad \mathrm{ReLU}(z) = \max(z, 0)$$

$$\mathrm{leaky}(z) = \max(z, k \cdot z),\ \ 0 < k < 1$$

The practical wisdom (official 2023 slides): sigmoid has range $(0, 1)$, saturates at both ends (derivative shrinks to zero), and passes gradients poorly in deep networks; tanh is "a rescaled and shifted sigmoid" (twice as steep, range $(-1, 1)$) and in practice often converges faster than sigmoid; hard tanh and soft sign are cheaper or less easily saturated alternatives. The ReLU (Rectified Linear Unit) does not saturate even for large $z$, gives good gradient backflow, trains quickly, and was hugely successful in computer vision — these days, for deep networks, the first thing to try is ReLU; its negative "dead zone" (no error propagates for non-positive inputs) is mitigated by leaky ReLU. Newer smooth gated-linear units such as GELU and Swish ($\mathrm{swish}(x) = x \cdot \mathrm{logistic}(x)$) are standard in the Transformer family (BERT, RoBERTa, etc.). logistic/sigmoid has not retired: it still lives wherever a score must become a probability, like the output end of $J = \sigma(s)$ above.

### Regularization, initialization, and optimizers

Neural networks have many parameters and overfit easily (near-perfect training scores, poor generalization — the "high-variance problem"). The standard countermeasure is L2 regularization (weight decay): append the squared Frobenius norm of each weight matrix to the loss, $J_R = J + \lambda \sum_i \|W^{(i)}\|_F^2$, where $\|W\|_F = \sqrt{\sum_{i,j} W_{ij}^2}$ is the square root of the sum of squared entries. The quadratic penalty pushes weights down during optimization, reducing model flexibility and thereby overfitting; too large a $\lambda$ crushes all weights toward zero and nothing is learned, too small and overfitting returns — it must be tuned. Bias terms are not regularized — worth pondering why (hint: a bias shifts the decision boundary without amplifying any input). L1 regularization (sum of absolute values) induces sparsity and is used less often. Dropout is another weapon: during training, each forward/backward pass randomly zeroes a subset of each layer's neurons with probability $1 - p$ (backprop only flows through survivors), while testing uses the full network — intuitively it trains exponentially many smaller networks at once and averages their predictions; one subtlety is that the expected output during testing should match training, so test-time outputs are scaled by the keep probability.

Initialization matters too: all-zero weights make neurons symmetric and unlearnable; "small random numbers around zero" is a workable start, and Xavier initialization (Glorot & Bengio 2010) is more refined — sample from a uniform distribution determined by the matrix's fan-in (number of input units, $n^{(l)}$) and fan-out (number of output units, $n^{(l+1)}$), with biases at zero:

$$W \sim U\left[-\sqrt{\frac{6}{n^{(l)} + n^{(l+1)}}},\ \sqrt{\frac{6}{n^{(l)} + n^{(l+1)}}}\right]$$

The goal is to keep the variance of activations and of backpropagated gradients roughly constant across layers — with poor initialization the gradient variances (a proxy for information) shrink layer by layer during backprop. For the earlier $W \in \mathbb{R}^{8 \times 20}$ example the sampling bound is $\pm\sqrt{6/28} \approx \pm 0.463$. A quick word on data preprocessing: mean subtraction (statistics computed on the training set only, then subtracted from train/validation/test alike), per-feature normalization by standard deviation (so features have comparable scales), and whitening (SVD-based decorrelation with unit variance, less commonly used).

The learning rate $\alpha$ sets how far parameters move each step: too large and the updates overshoot and the loss diverges (on non-convex models the outcome is unpredictable), too small and convergence crawls or gets stuck in local minima — a hyperparameter to tune. Since training pays for many iterations, a family of improvements exists: scaling the learning rate by fan-in (Collobert's approach, a factor of $1/\sqrt{\text{fan-in}}$); annealing — multiply the learning rate by a decay factor every $n$ iterations, or exponential decay $\alpha(t) = \alpha_0 e^{-kt}$, or $\alpha(t) = \alpha_0 \tau / \max(t, \tau)$ (with $\alpha_0$ the initial rate and $\tau$ the time when decay begins); and momentum — borrowing velocity from physics, accumulating past updates into the current step:

```python
# Standard momentum update on parameters x
v = mu * v - alpha * grad_x
x += v
```

Beyond that lie adaptive optimizers. AdaGrad augments SGD with a per-parameter learning rate: parameters with a scarce history of updates take bigger steps, formally $\theta_{t,i} = \theta_{t-1,i} - \frac{\alpha}{\sqrt{\sum_{\tau=1}^{t} g_{\tau,i}^2}}\, g_{t,i}$ where $g_{t,i} = \partial J_t / \partial \theta_{t,i}$ — the smaller the RMS of the gradient history, the larger the learning rate. RMSProp replaces the running sum of squares with a moving average, so updates no longer shrink monotonically; Adam adds momentum-like first and second moment estimates on top of RMSProp and is a common default today:

```python
# AdaGrad-style update (gradient dx, parameter vector x)
cache += dx**2
x += -learning_rate * dx / np.sqrt(cache + 1e-8)

# RMSProp: moving average of squared gradients
cache = decay_rate * cache + (1 - decay_rate) * dx**2
x += -learning_rate * dx / (np.sqrt(cache) + eps)

# Adam: RMSProp plus momentum-like moment estimates
m = beta1 * m + (1 - beta1) * dx
v = beta2 * v + (1 - beta2) * dx**2
x += -learning_rate * m / (np.sqrt(v) + eps)
```

## Summary

The takeaways of this lecture:

- Most NLP tasks are classification: word vectors (window-concatenated $x_{\text{window}} \in \mathbb{R}^{(2c+1)d}$) → linear layer → softmax, with cross-entropy loss plus L2 regularization; word vectors can be retrained with the task, but a small training set risks dragging test-only words across the boundary.
- A neuron is a linear map plus a non-linear squash; purely linear layers stay linear no matter the depth ($W_1 W_2 x = Wx$), while non-linearities let the network approximate arbitrary functions; dimension walkthrough: 4-dim vectors × 5-word window → $x \in \mathbb{R}^{20}$, $W \in \mathbb{R}^{8 \times 20}$, $s \in \mathbb{R}$.
- Backpropagation = recursively applying the chain rule along the computation graph: downstream = upstream × local; the add gate distributes, the max gate routes, the multiply gate switches; gradients sum at outward branches; one backward pass computes all gradients, caching $\delta$ along the way.
- Shape convention: a gradient has the shape of its parameter; $\partial J/\partial W = \delta x^{\top}$ (outer product), the bias gradient is just $\delta$, and the error recursion is $\delta^{(k)} = f'(z^{(k)}) \circ (W^{(k)\top} \delta^{(k+1)})$.
- Numerical gradient checking uses centered differences (error $O(e^2)$) and only validates analytic gradients; for deep networks, try ReLU first for activations; initialize with Xavier; optimizers range from SGD+momentum through AdaGrad, RMSProp, and Adam.

## Further reading

- CS224n official matrix-calculus supplement: [gradient-notes.pdf](https://web.stanford.edu/class/archive/cs/cs224n/cs224n.1234/readings/gradient-notes.pdf) (the complete hand derivation, expanding this page's matrix-calculus section).
- Karpathy: [Yes you should understand backprop](https://medium.com/@karpathy/yes-you-should-understand-backprop-e2f06eab496b) (on the syllabus; why you should understand backprop even though frameworks do it for you).
- Glorot & Bengio: [Understanding the difficulty of training deep feedforward neural networks](http://proceedings.mlr.press/v9/glorot10a/glorot10a.pdf) (the origin of Xavier initialization).
- Srivastava et al.: [Dropout: A Simple Way to Prevent Neural Networks from Overfitting](https://jmlr.org/papers/v15/srivastava14a.html).
- The official Note 3 also discusses handling word-sense ambiguity and the introduction of RNN language models, omitted here; read the original for those.
