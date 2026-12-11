> These notes were written by the HINA Association from the official materials of Course 2, Week 1 (Neural Networks) of Andrew Ng's Machine Learning Specialization. Course © DeepLearning.AI & Stanford Online (Coursera); this English edition is an unofficial synthesis for internal, non-commercial study use by this association. Formulas and code follow the official course; on any discrepancy, the official version prevails.

## Neural Networks: Neurons, Layers, and Forward Propagation

Logistic regression is a single sigmoid unit: compute one weighted score, squash it to one probability. What a neural network does, stated plainly, is humble: organize many such units into layers, feed each layer's output as the next layer's input, and let increasingly elaborate judgments compose layer by layer. This lecture covers forward propagation only — how a network with parameters in place computes its prediction; how data trains those parameters is Lecture 5. The course opens with a brain analogy (dendrites receiving, axons firing) but immediately caveats it: the analogy is a mnemonic, and engineering neural networks are mathematical objects, not brain simulations.

### The neuron: a weighted unit with an activation

A single neuron is defined word for word like logistic regression: weighted sum of the inputs, plus a bias, passed through an activation function $g$ (the sigmoid throughout this lecture):

$$
a = g(\mathbf{w}\cdot\mathbf{x} + b), \qquad g(z) = \sigma(z) = \frac{1}{1+e^{-z}}
$$

A numeric example (practice item nn-q1): with $w=(1,2)$, $x=(3,1)$, $b=0$, the linear score is $z=1\times 3+2\times 1=5$ and the activation is $a=\sigma(5)=0.9933$ (four decimals; verified in the code block below).

```python
# a single neuron: weighted sum, bias, sigmoid (run and verified)
import math
w, x, b = (1, 2), (3, 1), 0
z = sum(wi * xi for wi, xi in zip(w, x)) + b
print(z)                                   # 5
print(round(1 / (1 + math.exp(-z)), 4))    # 0.9933 (practice item nn-q1)
```

So "a neuron" simply is a logistic regression; there is no additional magic. A network's power comes not from any single unit but from the organization of many. In plain words, each neuron assigns every input dimension a weight of attention, and sets an overall threshold (the bias) for its judgment.

### Demand prediction: organizing neurons into layers

The course's classic example is demand prediction: judging whether a batch of roasted coffee beans is good, using temperature and duration as features. One could learn "temperature plus duration → quality" directly, but the official exposition builds it differently: a hidden layer of two units, each judging only a low-level pattern — "is the temperature in the acceptable range", "is the duration in the acceptable range" — and an output layer that combines the two into "is this batch good". Between layers, features compose: the first layer recognizes the simplest patterns, and each subsequent layer assembles progressively more complex concepts. Image recognition is the same intuition at scale: shallow units see edges, middle layers assemble edges into textures and parts, deep layers assemble parts into whole objects.

The key point is that this division of labor is never specified by hand: what intermediate features the hidden units learn grows out of training on data. That is exactly where neural networks displace the old approach — engineers used to hand-design features (feature engineering); now we supply data and architecture, and the network learns the features itself. That is also why trying to "design" what each hidden unit should recognize is futile.

### Notation and forward propagation

The course notation marks the layer number with a bracketed superscript $[l]$: the input is $a^{[0]}=\mathbf{x}$, the activations of layer $l$ are $a^{[l]}$, and its parameters are $W^{[l]}$ and $b^{[l]}$. Every layer performs the same action — take the previous layer's activations as input, weighted-sum plus bias, then activate:

$$
a^{[l]} = g\!\left(W^{[l]} a^{[l-1]} + b^{[l]}\right)
$$

Fix the shape conventions once and for all: $W^{[l]}$ is an $n_{\text{out}}\times n_{\text{in}}$ matrix — row $j$ is unit $j$'s own weight vector; $b^{[l]}$ has length $n_{\text{out}}$; and $a^{[l]}$ has as many components as the layer has units. Practice item nn-q4 states it precisely: with 4 input features and a hidden layer of 3 units, $W^{[1]}$ is $3\times 4$ and the activation $a^{[1]}$ has 3 components. Forward propagation is nothing more than executing this formula from layer 1 through to the output. Below is the pure-Python version aligned with Assignment 3, Task 1:

```python
# two-layer forward propagation in pure python (assignment 3, task 1)
import math
sigmoid = lambda z: 1 / (1 + math.exp(-z))

def dense(a_in, W, b):                  # W is n_out-by-n_in: one row per unit
    a_out = []
    for j in range(len(W)):            # unit j reads its own row of W
        z = sum(W[j][k] * a_in[k] for k in range(len(a_in))) + b[j]
        a_out.append(sigmoid(z))
    return a_out

def forward(x, W1, b1, W2, b2):         # input -> hidden layer -> output layer
    a1 = dense(x, W1, b1)
    return dense(a1, W2, b2)
```

For ease of parsing, the input file of Assignment 3, Task 1 stores the matrix as "input-dimension by unit-count" — the transpose of this page's $W^{[l]}$ — and the task statement accordingly writes $a^{[1]}=\sigma(W_1^{\top}x+b_1)$. The two layouts are mathematically identical, but read the row and column conventions before writing a line of code; it is pitfall number one below.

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

Complete the 3 problems of [Assignment 3 "Forward Propagation, Backpropagation Gradients, and Softmax Cross-Entropy"](/workspace/ml/a3-neural-networks) in the workspace: two-layer forward propagation (same convention as this page's code block), backpropagation gradients, and softmax cross-entropy. The practice items nn-q1 through nn-q4 on the entry page self-test neuron arithmetic, the necessity of nonlinearity, and the layer/shape notation. This lecture answers only "how to compute"; "how to train" — activation choices, softmax for multi-class, and the Adam optimizer — continues in [Lecture 5: Training Neural Networks](/courses/ml/learn/nn-training). This lecture's entry (video parts and practice questions) is at [Neural Networks](/courses/ml/learn/neural-networks).
