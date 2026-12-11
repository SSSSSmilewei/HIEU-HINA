> These notes were written by the HINA Association from the official materials of Course 2, Week 1 (Neural Networks) of Andrew Ng's Machine Learning Specialization. Course © DeepLearning.AI & Stanford Online (Coursera); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Formulas and code follow the official course; on any discrepancy, the official version prevails.

## Neural Networks: Neurons, Layers, and Forward Propagation

Logistic regression is a single sigmoid unit: compute one weighted score, squash it to one probability. What a neural network does, stated plainly, is humble: organize many such units into layers, feed each layer's output as the next layer's input, and let increasingly elaborate judgments compose layer by layer. This lecture covers forward propagation only — how a network with parameters in place computes its prediction; how data trains those parameters is Lecture 5. The course opens with a brain analogy (dendrites receiving, axons firing) but immediately caveats it: the analogy is a mnemonic, and engineering neural networks are mathematical objects, not brain simulations.

### The neuron: a weighted unit with an activation

A single neuron is defined word for word like logistic regression: weighted sum of the inputs, plus a bias, passed through an activation function $g$ (the sigmoid throughout this lecture):

$$
a = g(\mathbf{w}\cdot\mathbf{x} + b), \qquad g(z) = \sigma(z) = \frac{1}{1+e^{-z}}
$$

A numeric example: with $w=(2,-1)$, $x=(1,1)$, $b=1$, the linear score is $z=2\times 1+(-1)\times 1+1=2$ and the activation is $a=\sigma(2)=0.8808$ (four decimals; verified in the code block below).

```python
# a single neuron: weighted sum, bias, sigmoid (run and verified)
import math
w, x, b = (2, -1), (1, 1), 1
z = sum(wi * xi for wi, xi in zip(w, x)) + b
print(z)                                   # 2
print(round(1 / (1 + math.exp(-z)), 4))    # 0.8808
```

So "a neuron" simply is a logistic regression; there is no additional magic. A network's power comes not from any single unit but from the organization of many. In plain words, each neuron assigns every input dimension a weight of attention, and sets an overall threshold (the bias) for its judgment.

### Demand prediction and coffee roasting: organizing neurons into layers

The course first builds intuition with **T-shirt demand prediction**: given price, shipping cost, marketing, and material quality, hidden units automatically learn intermediate concepts such as affordability, awareness, and perceived quality, which the output layer combines to predict whether the T-shirt becomes a top seller. The subsequent **coffee roasting** lab then feeds two features (roasting temperature and duration) into a 3-unit hidden layer whose units learn to flag three failure regions — too cold, too short, and too hot or long — before the output layer judges whether the roast is good. Across layers, features compose hierarchically: image recognition is the same intuition at scale, where shallow units detect edges, middle layers assemble textures and parts, and deep layers recognize whole objects.

The key point is that this division of labor is never specified by hand: what intermediate features the hidden units learn grows out of training on data. That is exactly where neural networks displace the old approach — engineers used to hand-design features (feature engineering); now we supply data and architecture, and the network learns the features itself. That is also why trying to "design" what each hidden unit should recognize is futile.

### Notation and forward propagation

The course notation marks the layer number with a bracketed superscript $[l]$: the input is $a^{[0]}=\mathbf{x}$, the activations of layer $l$ are $a^{[l]}$, and its parameters are $W^{[l]}$ and $b^{[l]}$. Every layer performs the same action — take the previous layer's activations as input, weighted-sum plus bias, then activate:

$$
a^{[l]} = g\!\left(W^{[l]} a^{[l-1]} + b^{[l]}\right)
$$

Fix the shape conventions once and for all: textbook derivations often write $W^{[l]}$ as $n_{\text{out}}\times n_{\text{in}}$ (one row per unit) so $a^{[l]} = g(W^{[l]} a^{[l-1]} + b^{[l]})$, whereas TensorFlow and on-site Assignment 3 store weights as $n_{\text{in}}\times n_{\text{out}}$ (one column per unit), writing $a^{[l]} = g((W^{[l]})^{\top} a^{[l-1]} + b^{[l]})$. In either layout, both $b^{[l]}$ and the activation vector $a^{[l]}$ have length $n_{\text{out}}$. Following Assignment 3's $n_{\text{in}}\times n_{\text{out}}$ layout, two-layer forward propagation works as follows:

```text
# conceptual steps for two-layer forward propagation (W shaped n_in x n_out)
layer_forward(a_in, W, b):
    for each output unit j = 1..n_out:
        z_j  <-  sum_{i=1..n_in} W[i, j] * a_in[i] + b[j]
        a_j  <-  sigmoid(z_j)          # use stable branch when z_j << 0
    return a

network_forward(x, W1, b1, W2, b2):
    a1  <-  layer_forward(x,  W1, b1)
    a2  <-  layer_forward(a1, W2, b2)
    return a1, a2
```

Both transpose layouts are mathematically identical: the textbook layout ($n_{\text{out}}\times n_{\text{in}}$, rows = units) matches column-vector left multiplication $Wx+b$, while TensorFlow and code ($n_{\text{in}}\times n_{\text{out}}$, columns = units) match batched row-vector multiplication $XW+b$. Confirm the problem's row and column convention before writing code — it is pitfall number one below.

### Why nonlinear activations are non-negotiable

What happens if the activation is dropped (or is the identity) at every layer? Unroll the linear parts of two layers:

$$
W^{[2]}\left(W^{[1]}\mathbf{x} + b^{[1]}\right) + b^{[2]} = \left(W^{[2]}W^{[1]}\right)\mathbf{x} + \left(W^{[2]}b^{[1]} + b^{[2]}\right)
$$

The right-hand side is still one linear transformation: linear upon linear remains linear, and no amount of stacking buys anything beyond a single layer — precisely the point of practice item nn-q2. Nonlinear activation is what makes depth meaningful. Hidden layers historically defaulted to the sigmoid; modern networks mostly use ReLU (non-saturating with a constant gradient of 1 on the positive side — Lecture 5 and practice item nn-q3); the output layer follows the task: sigmoid for binary classification, softmax for multi-class.

### TensorFlow: how industry writes it

The same week's labs also demonstrate the industrial style: in TensorFlow's tf.keras, a Sequential model chains Dense layers, each specified by its unit count and activation function; calling model(X) runs forward propagation for a whole batch in one line, and the framework initializes the weights. This site's assignment workspace is a pure-Python sandbox (standard library only), so Assignment 3 uses the hand-computed dense/forward above. Both compute the same mathematics — understand by hand "what the framework is actually computing" first, then move on to vectorization and automatic differentiation; the order matters.

### Common pitfalls

- **Transposing the shapes**: in the official convention $W^{[l]}$ is $n_{\text{out}}\times n_{\text{in}}$ (rows = units), while the input file of Assignment 3 stores the transpose (rows = inputs). Confirm which axis is which before coding, and catch a $3\times 4$-versus-$4\times 3$ mix-up at reading time, not during debugging.
- **Forgetting the activation**: drop the $g$ inside a layer and the network instantly collapses into a single linear map (see the derivation above); it still runs, but the loss refuses to descend — silent failures are the hardest to find.
- **Treating the output layer as a hidden one**: for binary classification the output layer is one sigmoid unit and stops there; do not append layers after it, and do not feed its probability back in as a "feature".
- **Mangling the superscripts**: $a^{[0]}$ is the input $\mathbf{x}$ itself; the first hidden layer's output is $a^{[1]}$. Bracketed superscripts index layers, while the parenthesized superscript $(i)$ is the sample index — two separate notations.
- **Misreading the "division of labor"**: in the coffee example, the "temperature unit" and "duration unit" emerge from training; they are not hand-written rules. Hard-coding the example's weights into your network will not make it learn.

### Practice and self-check

Complete the 3 problems of [Assignment 3 "Forward Propagation, Backpropagation Gradients, and Softmax Cross-Entropy"](/workspace/ml/a3-neural-networks) in the workspace: two-layer forward propagation (note the $n_{\text{in}}\times n_{\text{out}}$ weight layout), backpropagation gradients, and softmax cross-entropy. The practice items nn-q1 through nn-q4 on the entry page self-test neuron arithmetic, the necessity of nonlinearity, and the layer/shape notation. This lecture answers only "how to compute"; "how to train" — activation choices, softmax for multi-class, and the Adam optimizer — continues in [Lecture 5: Training Neural Networks](/courses/ml/learn/nn-training). This lecture's entry (video parts and practice questions) is at [Neural Networks](/courses/ml/learn/neural-networks).
