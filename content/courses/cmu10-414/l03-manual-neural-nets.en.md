> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

This page corresponds to Lecture 3, “Manual Neural Networks and Backpropagation” (four class hours). The softmax regression from the previous lecture is a linear model: the score is a linear function of the features, and a set of hyperplanes partitions the feature space. What a linear model can do is very limited—the most classic counterexample is the XOR problem, where no straight line can separate those four points. This lecture takes the first step into deep learning: insert hidden layers and nonlinear activation functions between linear layers to obtain a neural network; at the same time, it adheres to the course’s consistent stance: before using a framework, derive all the gradients of a small network by hand.

Backpropagation is often mythologized in popular narratives; the task of this lecture is to demystify it: it is not some clever search algorithm, but merely the mechanical execution of the chain rule on a computational graph. After completing this page, you should be able to hand-derive the gradients of every parameter of a small network all the way from the forward loss, and verify every number numerically—the phrase “backpropagation is not magic” is the only slogan you need to remember from this lecture.

The lecture route: first go from a single neuron to multilayer composition, explaining clearly why nonlinearity is indispensable and what hidden layers are doing; then draw the expressions as a computational graph, explain the forward and reverse uses of the chain rule, and walk through the reverse process completely on a three-variable example; next give a “gate pattern cheat sheet” to memorize the local gradients of common operators; after that comes the signature of this lecture—a complete worked example of a two-layer network with N=2, D=2, H=2, C=2, computing all the way from the input to all gradients of the four parameters, listing them matrix by matrix and element by element; finally, numerical gradient checking, the last checkpoint for “reconciling” all hand-derived and machine results. All numbers on this page have been verified by actual program computation; be sure to follow along with paper and pen.

## Neurons and Networks

### A Single Neuron

Half of what a single neuron does was seen in the previous lecture: take the inner product of the input, add a bias, and then pass it through a nonlinear function:

$$z = w^\top x + b, \quad a = \sigma(z)$$

$\sigma$ is called an activation function (Activation Function); three common choices are:

| Name | Formula | Derivative |
| --- | --- | --- |
| sigmoid | $\sigma(x) = \dfrac{1}{1+e^{-x}}$ | $\sigma(x)(1-\sigma(x))$ |
| tanh | $\tanh(x)$ | $1 - \tanh^2(x)$ |
| ReLU | $\mathrm{relu}(x) = \max(0, x)$ | 1 when $x>0$, otherwise 0 |

ReLU looks the “crudest,” but it is the default choice in modern networks: its computation requires only one comparison, and in the positive region the derivative is always 1 and does not decay with depth (the derivative of sigmoid is at most 0.25, so as depth increases the gradient gets multiplied smaller and smaller). This phenomenon of “gradients decaying with depth” will appear repeatedly on pages l05 and l12.

### Why nonlinearity is necessary

Consider stacking two “linear layers” with nothing in between: $\tilde x = W_1^\top x$ followed by $s = W_2^\top \tilde x$ is, in combination, $s = (W_1 W_2)^\top x$—the composition of two layers is equivalent to one layer, just the weights multiplied together. Without nonlinearity, a hundred-layer network has exactly the same expressive power as a one-layer network; the depth is stacked in vain. Conversely, as long as nonlinearity is inserted between layers, the composite function begins to do the work of “learn one layer of representation, then transform once more”: the hidden layer moves the input into a new coordinate system, so that the linear classifier in the final layer faces data that have “become separable.”

XOR is the smallest counterexample sample. The four points $(0,0)$ and $(1,1)$ are one class, and $(0,1)$ and $(1,0)$ are the other class, and no straight line can separate them; but adding a two-dimensional hidden layer can separate them—for example, first learn two features “whether the two inputs are the same,” then cut them apart with a straight line. This is exactly the significance of the hidden layer (Hidden Layer): learn a set of intermediate representations that turn inseparable geometry into separable geometry. Theoretically, a single-hidden-layer network can approximate any continuous function as long as it is wide enough (universal approximation theorem), but deep learning practice has found that “deep and narrow” often saves far more parameters than “shallow and wide”—this is the topic of the architecture lectures (starting on page l08).

### Multilayer networks are function composition

Thus a multilayer network is function composition, with each layer carrying its own parameters:

$$f(x) = f_L(f_{L-1}(\cdots f_1(x)\cdots))$$

The two-layer version used for the worked example in this lecture:

$$h = \mathrm{relu}(XW_1 + b_1), \quad S = hW_2 + b_2$$

softmax and cross-entropy remain unchanged from the previous lecture. Let's count the number of parameters: $W_1$ is $D\times H$, $b_1$ is $H$-dimensional, $W_2$ is $H\times C$, $b_2$ is $C$-dimensional. In the worked example, $D=H=C=2$, for a total of $2\times2+2+2\times2+2 = 12$ parameters; scaled up to the handwritten digit dataset (input 784 dimensions, hidden layer 128, output 10 classes), the parameter count is $(784\times128+128)+(128\times10+10) = 100480+1290 = 101770$—a concrete version of the statement “deep learning has massive numbers of parameters.” We also counted the forward computation: each layer is one matrix multiplication, $X$ ($N\times D$) times $W_1$ ($D\times H$) is $NDH$ multiply-adds, $h$ ($N\times H$) times $W_2$ ($H\times C$) is $NHC$; in the worked example, that is $8+8=16$ multiply-adds. This dependence of parameter count and computation on shapes is a basic skill for evaluating network cost later.

The structure has become more complex, but the training loop is still “forward, backward, update”; all the new complexity is concentrated in “backward”: how gradients pass back through these composite structures to every parameter. This is the problem that backpropagation solves.

## Computational Graph and Chain Rule

### Drawing Expressions as Graphs

Before taking derivatives, first break the expression into a sequence of basic operators and draw it as a directed acyclic graph (DAG)—a computational graph. The computational graph is not a new invention; it is just a graphical representation of the “program execution trace”: however the program computes the result step by step, the graph grows step by step in the same way. Let's use an example that runs through this lecture and the next:

$$f = (x \cdot y + z)\cdot z$$

Split into three intermediate nodes and four operations:

- $u = x \cdot y$: inputs are $x$ and $y$;
- $v = u + z$: inputs are $u$ and $z$;
- $f = v \cdot z$: inputs are $v$ and $z$.

Note that $z$ is used by two paths (first added into $v$, then multiplied into $f$); it is the only multi-use node in this graph—keep this in mind, it has a role during the backward pass.

### Two Uses of the Chain Rule

If variable $v$ is computed from $u_1, \ldots, u_k$, and what is ultimately needed is the partial derivatives of $f$ with respect to each input, the chain rule says: the gradient received by $u_i$ equals the sum of contributions from all “downstream paths through $v$”. There are two directions of execution:

- Forward mode: start from the input side and compute $\partial f/\partial x$ all the way through along with the forward pass. Each pass can only obtain the gradient for one input; with $D$ inputs, you need to sweep $D$ times.
- Reverse mode: first perform the normal forward pass, computing and storing every intermediate value; then start from the output side and propagate $\bar v = \partial f/\partial v$ backward along the edges. After one pass, all input gradients are in hand.

The situation in deep learning is: there are often millions of parameters, while the output is just a single scalar loss. Forward mode would require a million sweeps, whereas reverse mode finishes in one pass—this is why backpropagation is fast. The next page (l04) will formally define these two modes; here, we first walk through the reverse process smoothly on an example.

### Reverse-mode worked example: obtaining all three partial derivatives in one pass

Take $x = 2,\ y = 3,\ z = 4$. Forward pass:

$$u = xy = 6, \quad v = u + z = 10, \quad f = v\cdot z = 40$$

The reverse pass starts from $\bar f = 1$ and propagates back gate by gate (please verify every number with a calculator):

- $f = v\cdot z$ is a multiplication gate; each input receives “the other input’s value multiplied by the upstream gradient”: $\bar v = 1\times z = 4$; $z$ receives $1\times v = 10$ from this path.
- $v = u + z$ is an addition gate, and the gradient is passed through unchanged: $\bar u = \bar v = 4$; $z$ receives another $4$ from this path. Accumulating to $\bar z = 10 + 4 = 14$.
- $u = x\cdot y$ is another multiplication gate: $\bar x = \bar u \cdot y = 4\times3 = 12$; $\bar y = \bar u \cdot x = 4\times2 = 8$.

Result: $\partial f/\partial x = 12$, $\partial f/\partial y = 8$, $\partial f/\partial z = 14$. Verified by two independent routes. First, expand the function analytically $f = xyz + z^2$, differentiate term by term: $\partial f/\partial x = yz = 12$, $\partial f/\partial y = xz = 8$, $\partial f/\partial z = xy + 2z = 6+8 = 14$, fully consistent. Second, central difference (step size $10^{-6}$) gives $(12.000000,\ 8.000000,\ 14.000000)$, consistent.

The origin of $\bar z = 14$ is worth a closer look: $z$ participates in two paths; reverse mode adds the contributions of the two paths, and $10$ plus $4$ gives $14$. This is not a coincidence of this example but a general rule: however many times a variable is used, its gradient must be accumulated that many times. When implementing automatic differentiation on the next page, this rule will become a plain line of accumulation assignment; for now, just remember the phenomenon.

One more detail to note: backpropagation uses not only gradients but also the intermediate values stored during the forward pass—the multiplication gate needs to multiply the “other operand’s value” into the gradient, and the ReLU gate needs to look at the sign of the forward input to decide whether to pass it through or cut it off. Therefore, reverse mode must keep the forward pass’s intermediate results until backpropagation ends. This “trading storage for computation” cost is imperceptible in small graphs, but in deep networks it turns into a GPU memory bill, and the l04 and l10 pages will come back to settle this bill.

## Gate Mode Quick Reference

The backpropagation scene is all about "gates": a basic operator node receives the upstream gradient $\bar f$ and distributes it to each input according to its own local rule. Memorize the five most commonly used gates, and your manual derivation speed will double:

| Gate | Forward | Local gradient rule | One-line example |
| --- | --- | --- | --- |
| Addition gate $f=a+b$ | $a+b$ | Gradient is forwarded unchanged to both inputs | Upstream gradient 10: $a$ gets 10, $b$ gets 10 |
| Multiplication gate $f=a\cdot b$ | $ab$ | Each input receives "the other's value" multiplied by the upstream gradient (swapped) | $a=2, b=3$, upstream 1: $a$ gets 3, $b$ gets 2 |
| max gate $f=\max(a,b)$ | The larger one | Gradient goes entirely to the larger one | $\max(2,3)=3$, upstream 1: $b$ gets 1, $a$ gets 0 |
| sigmoid gate | $\sigma(z)$ | $\bar z = \sigma(z)(1-\sigma(z))\,\bar f$ | $z=0$: $\sigma=0.5$, coefficient 0.25, upstream 1 gets 0.25 |
| ReLU gate | $\max(0,z)$ | $z>0$ is forwarded unchanged, otherwise zeroed (mask) | $z=2$: forwarded; $z=-1$: zeroed |

Three engineering notes. First, to whom the gradient is assigned when the max gate ties at $a=b$ is mathematically undefined; frameworks conventionally give it to the first one (or split it evenly), which does not affect training in practice. Second, the derivative of ReLU at $z=0$ is also undefined; the engineering convention is to take 0, which is what both PyTorch and Needle do; the truncated unit in the worked example happens to demonstrate the mask behavior. Third, the addition gate is a "distributor", the multiplication gate is a "swapper", and the ReLU gate is a "switch" — these nicknames help with on-the-spot recall.

The significance of the gate pattern goes beyond hand derivation: in automatic differentiation frameworks, the content of each operator’s backward function is exactly this table. “Automatic differentiation” involves no magic; it simply has the machine look up this table on its behalf and accumulate the results according to the rule that “gradients of variables used multiple times are summed.”

The scalar gate is easy to memorize; the matrix gate needs one more sentence of shape intuition. Below we formally derive the matrix multiplication gate once (the second and third steps of the worked example use exactly this). Let $S = hW_2$, i.e., $S_{nc} = \sum_d h_{nd}(W_2)_{dc}$. When differentiating with respect to $h_{nd}$, $h_{nd}$ affects the scores of all classes in row $n$, so we need to sum over $c$: $(\partial L/\partial h)_{nd} = \sum_c G_{nc}(W_2)_{dc} = (GW_2^\top)_{nd}$; when differentiating with respect to $(W_2)_{dc}$, it affects the scores of class $c$ for all samples, so we need to sum over $n$: $(\partial L/\partial W_2)_{dc} = \sum_n h_{nd}G_{nc} = (h^\top G)_{dc}$. The positions of both transposes are determined by “which index the summation occurs over”—this is more reliable than memorizing a mnemonic: the mnemonic is “transpose matches the shape,” while the principle is “sum along the dimension where it is used.”

## Complete worked example: two-layer network

This is the signature example of this lecture; all numbers have been verified by program (products are computed at full precision and then displayed to 6 decimal places; when recalculating with the rounded values in the table, the last digit may differ by 0.000001). The model and loss follow the previous lecture:

$$h = \mathrm{relu}(XW_1 + b_1), \quad S = hW_2 + b_2, \quad L = -\frac{1}{N}\sum_{n=1}^{N}\log p_{n, y_n}$$

The dimensions are minimal but complete: number of samples N=2, feature dimension D=2, hidden dimension H=2, number of classes C=2. There are ten quantities to compute in total: forward $Z_1$, $h$, $S$, $P$, $L$, and backward $G$, $\partial L/\partial W_2$, $\partial L/\partial b_2$, $\partial L/\partial W_1$, $\partial L/\partial b_1$. Choosing N=2 is not to save effort: a single sample cannot show the effect of batch averaging (dividing by N), nor can it show the gradient conflict when two samples share parameters; two samples are the smallest reproducible size. The data and parameters were deliberately chosen as easy-to-compute numbers such as 1, 2, and 0.5:

$$X = \begin{bmatrix} 1 & 2 \\ 2 & 1 \end{bmatrix}, \quad W_1 = \begin{bmatrix} 1 & 0.5 \\ 0.5 & -0.5 \end{bmatrix}, \quad b_1 = (0, 0)$$

$$W_2 = \begin{bmatrix} 1 & 0.5 \\ 0.5 & 2 \end{bmatrix}, \quad b_2 = (0, 0), \quad y = (0, 1)$$

### Forward: four matrices

The first affine layer $Z_1 = XW_1 + b_1$, term by term: $z_{11} = 1\times1+2\times0.5 = 2$, $z_{12} = 1\times0.5+2\times(-0.5) = -0.5$, $z_{21} = 2\times1+1\times0.5 = 2.5$, $z_{22} = 2\times0.5+1\times(-0.5) = 0.5$:

$$Z_1 = \begin{bmatrix} 2 & -0.5 \\ 2.5 & 0.5 \end{bmatrix}$$

ReLU element-wise truncation:

$$h = \mathrm{relu}(Z_1) = \begin{bmatrix} 2 & 0 \\ 2.5 & 0.5 \end{bmatrix}$$

Warning $h_{12} = 0$: $z_{12} = -0.5 < 0$ is truncated; this position is a dead end—when going backward, observe how it cuts off the gradient.

Second affine layer $S = hW_2 + b_2$, term by term: $s_{11} = 2\times1+0\times0.5 = 2$, $s_{12} = 2\times0.5+0\times2 = 1$, $s_{21} = 2.5\times1+0.5\times0.5 = 2.75$, $s_{22} = 2.5\times0.5+0.5\times2 = 2.25$:

$$S = \begin{bmatrix} 2 & 1 \\ 2.75 & 2.25 \end{bmatrix}$$

softmax (the probabilities of the two classes depend only on the score difference): sample 1 has difference 1, probability $(0.731059,\ 0.268941)$; sample 2 has difference 0.5, probability $(0.622459,\ 0.377541)$:

$$P = \begin{bmatrix} 0.731059 & 0.268941 \\ 0.622459 & 0.377541 \end{bmatrix}$$

Loss: sample 1's correct class is 0, probability 0.731059, answered correctly; sample 2's correct class is 1, probability 0.377541, answered incorrectly (the model bet on class 0). $\ell_1 = -\ln 0.731059 = 0.313262$, $\ell_2 = -\ln 0.377541 = 0.974077$:

$$L = \frac{0.313262 + 0.974077}{2} = 0.643669$$

As a quick check, use the closed-form for the two-class case (covered in the previous lecture $\ell = \ln(1+e^{s_{\text{wrong}}-s_{\text{right}}})$): sample 1 is $\ln(1+e^{-1}) = 0.313262$, sample 2 is $\ln(1+e^{0.5}) = 0.974077$. They match; the forward pass is correct.

### Backward: traversing all five gates

Step 1, the score gradient $G = \partial L/\partial S = (P - Y)/N$, the combined softmax plus cross-entropy gate (the conclusion from the previous lecture):

$$G = \frac{1}{2}\left(P - \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}\right) = \begin{bmatrix} -0.134471 & 0.134471 \\ 0.311230 & -0.311230 \end{bmatrix}$$

Step 2, the second-layer parameters (matrix multiplication gate plus addition gate; shape rule: $\partial L/\partial W_2 = h^\top G$ and $\partial L/\partial b_2$ are the column sums of $G$):

$$\frac{\partial L}{\partial W_2} = h^\top G = \begin{bmatrix} 2 & 2.5 \\ 0 & 0.5 \end{bmatrix}\begin{bmatrix} -0.134471 & 0.134471 \\ 0.311230 & -0.311230 \end{bmatrix} = \begin{bmatrix} 0.509133 & -0.509133 \\ 0.155615 & -0.155615 \end{bmatrix}$$

Term by term: at $(1,1)$ $2\times(-0.134471)+2.5\times0.311230 = 0.509133$; at $(1,2)$ $2\times0.134471+2.5\times(-0.311230) = -0.509133$; at $(2,1)$ $0\times(-0.134471)+0.5\times0.311230 = 0.155615$; at $(2,2)$ take the negative symmetrically.

$$\frac{\partial L}{\partial b_2} = \begin{bmatrix} -0.134471+0.311230 \\ 0.134471-0.311230 \end{bmatrix} = \begin{bmatrix} 0.176759 \\ -0.176759 \end{bmatrix}$$

Step 3, hidden-layer gradients (the other half of the matrix multiplication gate: $\partial L/\partial h = GW_2^\top$):

$$\frac{\partial L}{\partial h} = \begin{bmatrix} -0.134471 & 0.134471 \\ 0.311230 & -0.311230 \end{bmatrix}\begin{bmatrix} 1 & 0.5 \\ 0.5 & 2 \end{bmatrix} = \begin{bmatrix} -0.067235 & 0.201706 \\ 0.155615 & -0.466844 \end{bmatrix}$$

Term by term: at $(1,1)$, $-0.134471\times1+0.134471\times0.5 = -0.067235$; at $(1,2)$, $-0.134471\times0.5+0.134471\times2 = 0.201706$; at $(2,1)$, $0.311230\times1+(-0.311230)\times0.5 = 0.155615$; at $(2,2)$, $0.311230\times0.5+(-0.311230)\times2 = -0.466844$.

Step 4, ReLU gate (mask $M = \mathbb{1}[Z_1 > 0] = \begin{bmatrix} 1 & 0 \\ 1 & 1 \end{bmatrix}$, element-wise multiplication):

$$\frac{\partial L}{\partial Z_1} = \frac{\partial L}{\partial h} \odot M = \begin{bmatrix} -0.067235 & 0 \\ 0.155615 & -0.466844 \end{bmatrix}$$

That path of $h_{12}$ originally brought back 0.201706, but was cut to 0 by the mask—because $z_{12} = -0.5 < 0$, this unit is dead for sample 1. This “dead unit” also foreshadows one thing: the gradient contribution of sample 1 to the 2nd column of $W_1$ and the 2nd component of $b_1$ is zero, as will be seen in the numbers later.

Step 5, first-layer parameters ($Z_1 = XW_1 + b_1$, same as the matrix multiplication gate):

$$\frac{\partial L}{\partial W_1} = X^\top \frac{\partial L}{\partial Z_1} = \begin{bmatrix} 1 & 2 \\ 2 & 1 \end{bmatrix}\begin{bmatrix} -0.067235 & 0 \\ 0.155615 & -0.466844 \end{bmatrix} = \begin{bmatrix} 0.243994 & -0.933689 \\ 0.021144 & -0.466844 \end{bmatrix}$$

(In this example $X$ happens to be symmetric, so $X^\top = X$.) Entry by entry: at $(1,1)$, $1\times(-0.067235)+2\times0.155615 = 0.243994$; at $(1,2)$, $1\times0+2\times(-0.466844) = -0.933689$—the second column receives only sample 2's contribution $2\times(-0.466844)$ because sample 1's part was zeroed out by the dead ReLU unit, matching our preview in Step 4; at $(2,1)$, $2\times(-0.067235)+1\times0.155615 = 0.021144$; at $(2,2)$, $2\times0+1\times(-0.466844) = -0.466844$.

$$\frac{\partial L}{\partial b_1} = \begin{bmatrix} -0.067235+0.155615 \\ 0+(-0.466844) \end{bmatrix} = \begin{bmatrix} 0.088379 \\ -0.466844 \end{bmatrix}$$

The gradients for all four parameters are fully in place. Full reconciliation checklist throughout:

| Quantity | Value |
| --- | --- |
| $\partial L/\partial W_2$ | $\begin{bmatrix} 0.509133 & -0.509133 \\ 0.155615 & -0.155615 \end{bmatrix}$ |
| $\partial L/\partial b_2$ | $(0.176759,\ -0.176759)$ |
| $\partial L/\partial W_1$ | $\begin{bmatrix} 0.243994 & -0.933689 \\ 0.021144 & -0.466844 \end{bmatrix}$ |
| $\partial L/\partial b_1$ | $(0.088379,\ -0.466844)$ |

Looking back, the entire backward pass uses only five kinds of gates: softmax plus cross-entropy (giving $p-y$), matrix multiplication (transpose), addition (forwarding), ReLU (mask), and division by N (scaling). Switch to a deeper, wider network, and there is not one extra rule—this is the entire meaning of “backpropagation is not magic.”

## Numerical gradient checking

### Central differences: an implementation-independent referee

Manually derived gradients (as well as gradients automatically computed by the framework in the future) require a verification method that does not depend on their own implementation: numerical gradient checking (Gradient Check). The core is central difference (Central Difference):

$$f'(x) \approx \frac{f(x+h) - f(x-h)}{2h}$$

It is more accurate than the one-sided difference $[f(x+h)-f(x)]/h$: the truncation error drops from $O(h)$ to $O(h^2)$. Using $f(x) = x^2$ measured at $x=1$ and $h = 10^{-5}$: the one-sided difference gives 2.000010000, with error $1.0\times10^{-5}$ (exactly $O(h)$); the central difference gives 2.000000000, with error $2\times10^{-12}$ ($O(h^2)$, to machine precision). They differ by six orders of magnitude—this is why cross-checking must use central differences.

### Complete verification code and measured results

Check all gradients in the worked example using central differences:

```python
import numpy as np

def forward_loss(W1, b1, W2, b2, X, y):
    h = np.maximum(X @ W1 + b1, 0)
    s = h @ W2 + b2
    m = s.max(axis=1, keepdims=True)              # 数值稳定：减行最大值
    lse = m + np.log(np.exp(s - m).sum(axis=1, keepdims=True))
    return (lse.reshape(len(y)) - s[np.arange(len(y)), y]).mean()

def analytic_grads(W1, b1, W2, b2, X, y):
    n = len(y)
    z1 = X @ W1 + b1
    h = np.maximum(z1, 0)
    s = h @ W2 + b2
    m = s.max(axis=1, keepdims=True)
    p = np.exp(s - m)
    p = p / p.sum(axis=1, keepdims=True)
    g = p
    g[np.arange(n), y] -= 1.0
    g = g / n                                     # G = (P - Y) / N
    dh = g @ W2.T
    dz1 = dh * (z1 > 0)                           # ReLU 掩码
    return X.T @ dz1, dz1.sum(axis=0), h.T @ g, g.sum(axis=0)

def numeric_grad(loss_fn, param, h=1e-5):
    g = np.zeros_like(param)
    it = np.nditer(param, flags=["multi_index"])
    while not it.finished:
        i = it.multi_index
        old = param[i]
        param[i] = old + h
        fp = loss_fn()
        param[i] = old - h
        fm = loss_fn()
        param[i] = old
        g[i] = (fp - fm) / (2 * h)
        it.iternext()
    return g

X = np.array([[1., 2.], [2., 1.]])
y = np.array([0, 1])
W1 = np.array([[1., 0.5], [0.5, -0.5]])
b1 = np.zeros(2)
W2 = np.array([[1., 0.5], [0.5, 2.]])
b2 = np.zeros(2)
loss_fn = lambda: forward_loss(W1, b1, W2, b2, X, y)
ana = analytic_grads(W1, b1, W2, b2, X, y)
for name, a, arr in (("dW1", 0, W1), ("db1", 1, b1), ("dW2", 2, W2), ("db2", 3, b2)):
    num = numeric_grad(loss_fn, arr)
    rel = np.abs(num - ana[a]) / (np.abs(num) + np.abs(ana[a]) + 1e-12)
    print(name, "max rel err = %.2e" % rel.max())
```

Measured output:

```text
dW1 max rel err = 3.66e-10
db1 max rel err = 6.67e-11
dW2 max rel err = 1.11e-11
db2 max rel err = 3.53e-11
```

Every hand-derived gradient matches the numerical referee, with a maximum relative error on the order of $10^{-10}$.

### Key Engineering Practice Points

- Threshold: a maximum relative error on the order of $10^{-7}$ is excellent; within $10^{-5}$ is acceptable; exceeding $10^{-3}$ definitely indicates an implementation error.
- $h$ cannot be too small: around $h = 10^{-5}$ is the sweet spot; when taking $10^{-12}$, the difference between $f(x+h)$ and $f(x-h)$ is swallowed by floating-point rounding, and the error instead explodes.
- Use float64 for checking: float32 precision cannot support verification at the $10^{-7}$ level.
- Check parameter by parameter: biases are small and simple in shape; check biases first, then weights, to narrow the battlefield.
- Timing: any "backpropagation implementation" must pass gradient checking before delivery. Such bugs do not throw exceptions; they only make training quietly slower or diverge; numerical checking is almost the only reliable verification tool. Official HW0 and HW1 both have this step built in, and the mlp-backprop problem on the site also uses numerical verification as the grading basis.

## Summary and Self-Check

Review of key points:

- Nonlinear activation is indispensable: a composition of linear functions is still linear, and stacking depth is useless; the point of hidden layers is to learn a separable intermediate representation (XOR is the smallest counterexample).
- Backpropagation is just the mechanical execution of the chain rule on the computational graph. Five gates—softmax plus cross-entropy, matrix multiplication, addition, ReLU, scaling—are enough to hand-derive any two-layer network; deeper and wider networks still use only these five.
- The signature worked example is worth recalculating by hand: N=2, D=2, H=2, C=2; the four forward matrices and six backward quantities can all be verified term by term; a dead ReLU cuts off the gradient ($z_{12} = -0.5$ makes the contribution of sample 1 to the second column of $W_1$ and the second component of $b_1$ zero).
- Gradients of variables used multiple times must be accumulated ($\bar z = 10 + 4 = 14$); this is the core mechanism of reverse mode.
- Before delivering any reverse implementation, use central differences for verification: the example in this lecture measured a maximum relative error on the order of $10^{-10}$; a threshold exceeding $10^{-3}$ definitely indicates a bug. Central differences are six orders of magnitude more accurate than one-sided differences (measured with $f=x^2$).

Self-check questions:

- Without looking at the lecture notes, write out the complete expression for the two-layer network $\partial L/\partial W_1$, and note which gate is used at each step and the shape of each matrix.
- Change $W_2$ in the worked example to $\begin{bmatrix} 1 & 0.5 \\ 0 & 2 \end{bmatrix}$ (change the (2,1) entry of $W_2$ from 0.5 to 0); which forward quantities will change? Will $\partial L/\partial b_2$ change? Calculate it by hand.
- Why should numerical gradient checking use central differences instead of one-sided differences? Why is taking $h$ as $10^{-12}$ actually worse? If checking is always done only in float32, how small a relative error can you expect?
