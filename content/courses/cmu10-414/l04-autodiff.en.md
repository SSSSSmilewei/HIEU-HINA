> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

This page corresponds to Lectures 4–5, “Automatic Differentiation and Its Implementation” (four class hours). On page 3, we manually derived all the gradients of a two-layer network; but every time the network changes, they must be derived again, which is unsustainable and even less capable of supporting models with millions of parameters. This lecture turns “manual derivation” into an “automatic mechanism”: it gives the formal definition of automatic differentiation (AD), compares forward and reverse modes, and explains why deep learning necessarily chooses reverse mode; then it walks through the complete implementation route of Needle in HW1—from the micrograd-style scalar Value class, to topological sort, and then to the complete backward process; finally, it looks at how this mechanism generalizes from scalars to tensors and grows into the automatic differentiation engine of a real framework.

Let us first make the stance of this lecture clear: the formal identity of backpropagation is reverse-mode automatic differentiation. It is not a trick invented for neural networks, but the inevitable choice of the technique of automatic differentiation in the “multiple-input, single-output” scenario. The standard for finishing this page: given any expression composed of basic operators, you can manually simulate the complete process of reverse mode—building the graph, topological sort, and accumulating adjoints in reverse order—and can explain what error each step prevents. The engine implemented on this page will be directly upgraded to a tensor version in HW2; after finishing this page, when you read the optimizer and module abstractions on pages l05 and l06, you will find that they are merely attaching parts to this engine.

## Comparison of Three Differentiation Methods

There are three ways to “make a machine differentiate” in a computer; only by distinguishing them first can the positioning of automatic differentiation become well-rounded.

### Symbolic Differentiation

Symbolic differentiation performs equivalent transformations on mathematical expressions like a computer algebra system: $\sin$ becomes $\cos$, the product rule is expanded, and the chain rule is substituted layer by layer. It is exact, but has two fatal flaws. The first is expression swell: applying the product rule directly to the product of four linear factors gives a derivative with four terms, each with three factors (this is exactly how the product rule is defined); when the factors are themselves composite functions, the chain rule adds another layer, and the size of intermediate expressions snowballs—even if the final result can be simplified, the process is expensive. Writing it out is more intuitive: let $f(x) = (a_1x+b_1)(a_2x+b_2)(a_3x+b_3)(a_4x+b_4)$; its derivative expanded directly by the product rule is $a_1(a_2x+b_2)(a_3x+b_3)(a_4x+b_4) + a_2(a_1x+b_1)(a_3x+b_3)(a_4x+b_4) + \cdots$, with four terms, each with three factors; taking the derivative once more splits each term into three terms again. The expansion speed of intermediate expressions far exceeds the final simplified result. The second is that it treats programs as mathematical expressions, whereas real programs contain loops, conditional branches, and memory reuse, which are simply outside the domain of classical calculus.

### Numerical Differentiation

Numerical differentiation (Numerical Differentiation) uses finite difference approximation, e.g. $f'(x) \approx [f(x+h) - f(x)]/h$. The implementation is extremely simple, and it is also the tool for gradient reconciliation on page 3. Its drawbacks are equally prominent: accuracy is squeezed from both sides by truncation error and rounding error (large $h$ means large truncation error, small $h$ means rounding error drowns out the difference); the overhead is even more frightening—obtaining the gradient for each parameter requires at least two full forward passes, and a million parameters means millions of forward passes. It is destined to serve only as a "referee", not a "player". Taking $f(x) = x^2$ used on page 3 and doing an actual test in $x=1$ gives an intuitive feel: one-sided difference is best near $h = 10^{-8}$ (error about $10^{-8}$), when $h$ is reduced to $10^{-12}$ the error instead rises to the order of $2\times10^{-4}$—the difference between the two function values is swallowed by floating-point rounding, and the tug-of-war between truncation error and rounding error determines the ceiling of finite difference accuracy.

### Automatic Differentiation

The starting point of automatic differentiation is a simple observation: no matter how complex a program is, it is composed of basic operators (addition, multiplication, matrix multiplication, activation functions, ...); the derivative of each basic operator is a known small formula (the gate-mode quick reference table on page 3); therefore gradients can be mechanically composed along the program's execution trace using the chain rule—accurate to machine precision, at a cost only a constant factor of the forward pass. It does not perform symbolic transformation (no expression blow-up), nor approximation (it is not numerical differentiation): it is program transformation (Program Transformation), and however the original program computes, the derivative is computed backward along the structure.

| Method | Accuracy | Overhead (D inputs) | Main problem |
| --- | --- | --- | --- |
| Symbolic differentiation | Exact | One-time transformation | Expression blow-up; cannot handle loops and branches |
| Numerical differentiation | Truncation and rounding error | 1 partial derivative per 2 forward passes | Unusable for large models; only fit as a reconciliation tool |
| Automatic differentiation | Exact (machine precision) | All partial derivatives in one backward pass | Requires building a graph and saving intermediate values |

The three methods are not mutually exclusive: the framework in this course uses automatic differentiation internally, while numerical differentiation in unit tests is responsible for reconciling automatic differentiation—this is exactly what the gradient check on page 3 does.

## Forward Mode and Reverse Mode

Automatic differentiation has two "propagation directions"; first let us clarify the definitions, then see why deep learning chooses only one of them.

### Forward Mode: Dual Numbers

The core data structure of forward mode is the dual number: each number carries a pair $(v, \dot v)$—the value $v$ and the associated derivative $\dot v$. The operation rules are exactly the differentiation rules themselves:

$$(a+b)' = a' + b', \quad (a\cdot b)' = a'b + ab'$$

The implementation takes only a dozen or so lines:

```python
class Dual:
    def __init__(self, val, dot):
        self.val = val    # 值
        self.dot = dot    # 伴随导数

    def __add__(self, other):
        return Dual(self.val + other.val, self.dot + other.dot)

    def __mul__(self, other):
        return Dual(self.val * other.val,
                    self.dot * other.val + self.val * other.dot)
```

Usage: to compute $\partial f/\partial x$, initialize $x$ to $\mathrm{Dual}(x, 1)$ and the remaining variables to $\mathrm{Dual}(v, 0)$—the 1 assigned to a given variable is called the seed—then perform the forward pass as usual. Using the example $f = (xy + z)\cdot z$ from page 3 to verify at $(2, 3, 4)$, place the seed on $x$:

```python
x = Dual(2, 1)
y = Dual(3, 0)
z = Dual(4, 0)
f = (x * y + z) * z
print(f.val, f.dot)    # 40 12 —— ∂f/∂x = 12
```

Test by running each of the three seeds once:

| Seed | Forward value $f$ | Derivative $\dot f$ | Meaning |
| --- | --- | --- | --- |
| $\dot x = 1$ | 40 | 12 | $\partial f/\partial x$ |
| $\dot y = 1$ | 40 | 8 | $\partial f/\partial y$ |
| $\dot z = 1$ | 40 | 14 | $\partial f/\partial z$ |

This is exactly consistent with the hand derivation on page 3. The conclusion is also laid out here: forward mode scans one input per pass, so $D$ inputs require $D$ passes—not cost-effective for programs with “many inputs.”

Two background remarks. First, dual numbers are not an artificially invented notation: they are equivalent to extending the number field by an infinitesimal $\varepsilon$, stipulating $\varepsilon^2 = 0$, so that $(a + a'\varepsilon)(b + b'\varepsilon) = ab + (a'b + ab')\varepsilon$, and the multiplication rule above holds automatically. Second, forward mode also has its home turf: when there are few inputs and many outputs (for example, sensitivity analysis with respect to only one or two parameters), one forward pass obtains the derivatives of these few parameters with respect to all outputs. Deep learning happens to stand on its opposite side, so forward mode is rarely used, but the symmetric structure in which “the two modes each handle one end” must be remembered.

### Reverse Mode: Adjoint Backpropagation

Reverse mode consists of two stages: first perform the normal forward pass, computing and storing the value of each intermediate node; then walk backward from the output. For each node $v$, define its adjoint $\bar v = \partial f/\partial v$, which accumulates according to the following rule:

$$\bar{v} = \sum_{w \,\in\, \mathrm{succ}(v)} \bar{w}\,\frac{\partial w}{\partial v}$$

where $\mathrm{succ}(v)$ is the set of all nodes that “used $v$.” Starting from $\bar f = 1$ and flowing backward along the graph, in one complete pass, every node—including all inputs and parameters—obtains its own gradient. For the same example, one reverse pass yields $(12, 8, 14)$; the work that forward mode would need three passes to do is completed in one pass.

The cost difference between the two modes can be stated in one sentence: the number of passes for forward mode equals the number of inputs, and the number of passes for reverse mode equals the number of outputs (plus the storage for saving the entire graph). The situation in deep learning is: the output is a scalar loss, and the inputs are a million parameters—reverse mode captures them all in one reverse pass, while forward mode would have to scan a million times. This is the entire reason for “backpropagation is reverse-mode automatic differentiation”: it is not mysticism, but arithmetic comparing the numbers of inputs and outputs.

The cost must also be remembered truthfully: reverse mode must store the entire computational graph along with intermediate values until the reverse pass ends, and storage grows linearly with depth. For small networks this is unnoticeable; when training large models, this “activation memory” is the major part of the GPU memory bill, and techniques such as “activation checkpointing” (trading recomputation for storage) and “gradient accumulation” are all bargaining with this bill; page l10 works it out in detail.

## Computational graph implementation (Needle/HW1 route)

Now let's turn reverse mode into code. The first step of HW1 is a micrograd-style scalar automatic differentiation engine: each number is a Value object, and operator overloading automatically builds the graph. Full implementation (two operators: addition and multiplication):

```python
class Value:
    def __init__(self, data, _children=()):
        self.data = data                  # 前向值
        self.grad = 0.0                   # 伴随梯度的累计器
        self._backward = lambda: None     # 本结点的局部反向函数
        self._prev = set(_children)      # 产生本结点的输入结点

    def __add__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data + other.data, (self, other))

        def _backward():
            self.grad += out.grad         # 加法门：原样转发
            other.grad += out.grad
        out._backward = _backward
        return out

    def __mul__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data * other.data, (self, other))

        def _backward():
            self.grad += other.data * out.grad    # 乘法门：乘对方的值
            other.grad += self.data * out.grad
        out._backward = _backward
        return out

    def backward(self):
        topo, visited = [], set()
        def build(v):
            if v not in visited:
                visited.add(v)
                for child in v._prev:
                    build(child)
                topo.append(v)            # 后序：v 排在所有输入之后
        build(self)
        self.grad = 1.0                   # dL/dL = 1
        for node in reversed(topo):
            node._backward()
```

Run the example from page 3:

```python
x = Value(2.0)
y = Value(3.0)
z = Value(4.0)
f = (x * y + z) * z
f.backward()
print(f.data, x.grad, y.grad, z.grad)
```

Actual output:

```text
40.0 12.0 8.0 14.0
```

It matches the hand derivation digit by digit. Let's go through the five design points one by one:

First, each operator node records three things: the value, the set of input nodes, and the local backward function. The graph is built at the same time as forward execution, and the graph's "edges" are _prev. Second, _backward is a closure that is defined when the output node is created and captures out itself; when triggered, it reads out.grad and, following the gate pattern, distributes the local gradients to the inputs. Third, the distribution uses += rather than =: $z$ is used by two paths in the example (added into $v$ and multiplied into $f$), and the two contributions 10 and 4 must be accumulated to 14—this inconspicuous accumulating assignment is exactly the implementation of the page 3 rule "gradients of variables used multiple times are added." Fourth, the backward() flow has three beats: topological sort, set the output node's grad to 1, and trigger _backward node by node in reverse topological order; the order ensures that when a node is triggered, all its consumers have already accumulated gradients into its grad. Fifth, the _backward of leaf nodes (Value directly created by the user) is a placeholder empty function; they only receive gradients and do not propagate them outward.

Following the same pattern, you can add more operators; each addition is a pair of “forward + local gradient”: subtraction $f = a - b$ passes $a$ through unchanged and negates $b$; division $f = a/b$ multiplies $a$ by $1/b$ and multiplies $b$ by $-a/b^2$; sigmoid multiplies $a$ by $\sigma(a)(1-\sigma(a))$; ReLU multiplies $a$ by $\mathbb{1}[a > 0]$. Attach them to the Value class, and any expression composed of these operators can be automatically differentiated—what HW1 requires is essentially to fill out this operator table and then connect it to the nn module.

The actual structure of Needle in HW1 is the object-oriented version of this mechanism, paraphrased as follows: each operator is an Op class, with the interface compute() (forward) and gradient() (given the upstream adjoint, returns a list of "local gradients distributed to each input"); each Tensor records the op and inputs that produced it; the backpropagation function first performs a topological sort, then starts from the output and hands each non-leaf node's adjoint to its op to distribute. The Value class and the Op class are mathematically completely equivalent—one uses closures, the other uses virtual functions; which one to choose is a matter of engineering taste. Real frameworks (PyTorch, JAX) all take the Op route, because it elevates the "operator" into a registrable, extensible first-class citizen: adding a new operator is just implementing a new Op class.

Note two practical pitfalls first. First, grad is not automatically zeroed: calling backward() twice in a row accumulates the gradient twice; in a real training loop, the optimizer's zero_grad() is responsible for zeroing it—this is where the opt.zero_grad() line in the training loop on page 1 comes from. Second, build on this page is recursive; Python's default recursion depth is about one thousand levels, so expressions with particularly long chains will overflow the stack; industrial implementations switch to an iterative version with an explicit stack, for the same reason.

## Topological Sort

### Why sorting is necessary

The correctness of backpropagation depends on an ordering fact: when the _backward of node $v$ is triggered, its adjoint $\bar v$ must already be fully accumulated—that is, all nodes that use $v$ must have been processed. Reverse topological order guarantees exactly this: topological order means "inputs always come before their users," and walking it backward means "users are always processed before their definers." Can we skip sorting and simply walk backward in creation order? Not necessarily: the construction order of an expression is not necessarily a valid topological order, and when variables are reused (first create $f = v\cdot z$, then later create other nodes that use $v$), out-of-order traversal can trigger too early and miss contributions. Topological sort eliminates this ordering risk once and for all.

### Implementation of DFS postorder

The standard approach is to perform a post-order depth-first search (Depth-First Search, DFS) on the output nodes: only after recursively visiting all inputs does a node add itself to the list. Pseudocode:

```text
函数 topo_sort(root):
    visited ← 空集合
    order ← 空列表
    函数 dfs(v):
        若 v ∈ visited: 返回
        把 v 加入 visited
        对 v 的每个输入 child: dfs(child)
        把 v 追加到 order      ← 后序：v 排在全部输入之后
    dfs(root)
    返回 order
```

Three properties. First, each node is added to the list exactly once—the visited set removes duplicates, even if a node is shared by multiple paths. Second, reading the order forward gives a valid forward evaluation order, and reading it in reverse (reversed) gives the backpropagation order. Third, a valid topological order is not unique, and any one is correct: the Value class on this page stores _prev in a set, so traversal order is not guaranteed, nor does it need to be.

Take the example and walk through reverse-order triggering (one possible topological order, with nodes from input to output being $x, y, u, z, v, f$). The reverse order is $f, v, z, u, y, x$, triggering in sequence: the multiplication gate of $f$ sets $\bar v$ to $z\cdot\bar f = 4$ and records $v\cdot\bar f = 10$ for $z$; the addition gate of $v$ sets $\bar u$ to 4 and records another 4 for $z$ (accumulating to 14); $z$ is a leaf node, only receiving and not sending; the multiplication gate of $u$ records $y\cdot\bar u = 12$ for $x$ and records $x\cdot\bar u = 8$ for $y$; $x$ and $y$ finish up. The entire process is consistent with the measured output. This concrete picture of “reverse-order triggering” is all the work of the three-line loop in backward().

Cycle checking: a valid computational graph must be a directed acyclic graph, and a cycle causes an error. The engineering approach is to distinguish two kinds of nodes in DFS, “finished visiting” and “currently visiting”; if DFS encounters a node that is still on the recursion stack, that is a cycle. Graphs in automatic differentiation frameworks are naturally acyclic: each node is created from “already existing” nodes, and the arrow of time is one-way.

One more note: DFS post-order is not the only topological sorting algorithm. Another route is Kahn’s algorithm—count the in-degree of each node, repeatedly remove nodes “whose inputs are all already in the sequence,” and each time one is removed, decrement the in-degree of its consumers. Both algorithms produce equally valid topological orders; the DFS version is more convenient to implement recursively, and both Needle and the Value class on this page choose it.

### Structure of the official find_topo_sort and compute_gradient_of_graph

In the official HW1 skeleton, the division of labor between the two functions is as follows (structural paraphrase). find_topo_sort accepts a collection of output nodes, performs the above post-order DFS on them one by one, shares a single visited set, and returns the merged topological order. After compute_gradient_of_graph obtains the topological order, it proceeds as follows:

```text
函数 compute_gradient_of_graph(output):
    order ← find_topo_sort([output])
    伴随列表(output) ← [1]                ← 约定 dL/dL = 1
    按逆拓扑序遍历 node:
        若 node 是叶结点: 跳过            ← 叶子没有 op，只收梯度
        partials ← node.op.gradient(伴随(node), node)
        对（输入, 局部梯度）逐对:
            把局部梯度追加到 伴随列表(输入)   ← 先攒着
    对每个结点:
        node.grad ← 对伴随列表(node) 求和   ← 最后统一求和
```

The difference from the Value class's successive += lies only in engineering organization: the official implementation first stores the "multiple contributions to the same node" in a list and sums them uniformly at the end (sum_node_list), whereas the Value class accumulates immediately each time—mathematically both are the same statement: "for a variable used multiple times, the gradients are added." The list version is more tolerant of contributions with different shapes (scenarios where broadcasting and batching coexist), and can handle shapes uniformly when summing.

## From scalars to tensors

The Value engine works only on "scalar expressions," but the rules extend unchanged to tensors: each tensor operator likewise implements forward and backward, except that the "local gradient" changes from a number to a matrix operation. The shape rules are actually a very short table:

| Operator | Forward | Backward (dY is the upstream adjoint) |
| --- | --- | --- |
| Matrix multiplication | $Z = XW$ | $\partial L/\partial X = (\partial L/\partial Z)W^\top$; $\partial L/\partial W = X^\top(\partial L/\partial Z)$ |
| Elementwise (add, multiply, activation) | Compute directly with the same shape | Pass through directly with the same shape (for multiplication, multiply by the other operand's value; for activation, apply the derivative) |
| Broadcast add (bias added to each row) | $X + b$ copied along rows | $\partial L/\partial b$ summed along the broadcast dimension |
| Reduction sum | $z = \sum X$ | $\partial L/\partial X$ = expand $\bar z$ to the original shape |
| Mean | $z = \mathrm{mean}(X)$ | Same as above, then divide by the number of elements |

Pair the broadcast row with a minimal worked example: $X = \begin{bmatrix} 1 \\ 2 \end{bmatrix}$, $b = (0.5)$, forward $z = X + b = \begin{bmatrix} 1.5 \\ 2.5 \end{bmatrix}$ ($b$ is copied to every row); let the upstream adjoint be $\bar z = \begin{bmatrix} 0.3 \\ 0.7 \end{bmatrix}$, then $\partial L/\partial X = (0.3,\ 0.7)$ passes through unchanged, while $\partial L/\partial b = 0.3 + 0.7 = 1.0$—summed along the broadcast row dimension. The $\partial L/\partial b_2$ in the worked example on page 3 (the column sum of $G$) is exactly an instance of this rule. Also run a minimal example for the reduction row: $X = \begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix}$, forward $z = \sum X = 10$; with upstream adjoint $\bar z = 1$, then $\partial L/\partial X$ is just spreading 1 across the original shape $\begin{bmatrix} 1 & 1 \\ 1 & 1 \end{bmatrix}$—a literal demonstration that "the backward of sum is broadcast."

There is a useful checking trick: write down the shape of each local gradient; when it does not match the shape of the corresponding input, it is most likely that the transpose or the summation dimension is wrong. But a reminder: the mnemonic is a heuristic; when unsure, return to elementwise derivation (the derivation of the matrix multiplication gate on page 3 is a model).

This is the division of labor for Needle's next two assignments. HW2 implements forward/backward in pairs for all tensor operators in the library (matrix multiplication, elementwise, reduction, broadcasting), upgrading the automatic differentiation engine from a "scalar toy" to a "library that can run real networks"; HW3 then lowers each operator's compute and (when necessary) gradient to the C++ and CUDA backends, replacing the same set of interfaces with performance-oriented implementations. Looking back then, the entire secret of a deep learning framework's automatic differentiation engine is: the operators' backward table + topological sort + one backward pass.

## Connection to In-Site Exercises

- autodiff-engine: Given a directed acyclic graph composed of a multi-operator expression, implement “build the graph + compute all leaf-node gradients in one reverse pass.” The assessment points are exactly the core of this page: the order of backpropagation (a node is triggered only after its gradients are fully collected, which topological sort guarantees) and the accumulation rule for nodes used multiple times.
- mlp-backprop: Run one complete forward and backward pass for a multilayer perceptron (MLP) of arbitrary depth, and output the parameter gradients of each layer. This is equivalent to parameterizing the depth and width of the signature example on page 3—just apply the shape rules of “matrix multiplication gate + activation gate” layer by layer; when done, use central differences to reconcile the result, which is a direct reuse of the verification code on page 3.

Neither problem requires building a complete framework: the input to autodiff-engine is a DAG already assembled from operators, and it trains the three steps of “build the graph, sort, reverse”; mlp-backprop only requires the numerical correctness of one forward and backward pass. This precisely separates and trains the two core difficulties of HW1. The official HW1 corresponds to Needle’s python directory: implement ops (the compute and gradient of each operator), autodiff (find_topo_sort and compute_gradient_of_graph), and the prototype of the nn module (Parameter, Module, Tanh, etc.), and finally build from scratch, in a few dozen lines of code, an expression engine capable of automatic differentiation and verify it on a small task. The two in-site problems are its condensed version, and the official assignment is its full version; the mathematical core is exactly the same.

## Summary and Self-Check

Key points review:

- Automatic differentiation is program transformation plus mechanical chain rule: exact and efficient; numerical differentiation is only fit to serve as a reconciliation tool, and symbolic differentiation is choked by expression blow-up.
- Forward mode (dual numbers and seeds) sweeps one input per pass; reverse mode (adjoint backpropagation) sweeps one output per pass. The shape of deep learning—“millions of inputs, one output”—determines that reverse mode must win—the formal identity of backpropagation is reverse-mode automatic differentiation.
- The three essentials of the Value class: record inputs, attach a local reverse closure, and accumulate gradients with +=; backward() has three beats: topological sort, set the output adjoint to 1, and trigger in reverse order.
- Topological sort guarantees “trigger only after adjoints are fully collected”; DFS postorder suffices, and the valid order is not unique; the graph must be acyclic, and a cycle raises an error. The official implementation replaces successive += with “contribution list + sum at the end,” which is mathematically equivalent.
- The tensor version merely replaces local gradients with shape rules: matrix multiplication pairs with transpose, broadcasting pairs with summation, and reduction pairs with broadcasting. The gate table on page 3 + the sorting on this page + one reverse pass, taken together, are the entirety of framework automatic differentiation.

Self-check questions:

- Using the idea of the Value engine, manually simulate the reverse pass of $f = (a\cdot b + c)\cdot c$ at $(1, 2, 3)$: write down the adjoint of each node, and how much each of the two contributions of $c$ used by two paths is, and what the total is.
- What would be computed incorrectly if the += used for Value.grad accumulation were changed to =? Construct a concrete expression to explain which trigger is wrong.
- Why does reverse mode need to first store the intermediate values of the entire graph? If they are not stored and are recomputed during the reverse pass, what would the cost structure become? What countermeasures are there in large-model training (Tip: page l10 of this site)?
