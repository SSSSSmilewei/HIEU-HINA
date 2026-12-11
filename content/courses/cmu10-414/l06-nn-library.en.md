> This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## Lecture Overview

By the end of the previous lecture, we already had tensors and automatic differentiation: any parameter and any loss could be written as an expression and its gradient computed. But at that point the “model” was just a pile of scattered tensor operations—the parameter list had to be maintained by hand, updates required writing loops yourself, and changing the network architecture meant tearing down and rewriting the code. The question this lecture answers is: what abstractions are needed to organize scattered tensor operations into a “PyTorch-like library”? The answer given in official Lectures 7–8 (Design and Implementation of a Neural Network Library) is the four-piece set: Module and Parameter are responsible for expressing the network structure, Loss is responsible for expressing the objective, Optimizer is responsible for updating parameters, and DataLoader is responsible for feeding data.

The interfaces of these four components are all small, but the design trade-offs are worth examining closely. The Module base class is only a dozen or so lines; its core is “automatic registration and automatic collection of submodules and parameters”; layers such as Linear only need to declare shapes and write a forward; losses such as SoftmaxLoss are implemented as ordinary operators, with gradients connected automatically by automatic differentiation; Optimizer holds a parameter list and turns the SGD, momentum, and Adam from the previous lecture into replaceable classes. All code on this page is given in the style of Needle (the course homework framework), consistent with the structure of the official Lecture 8 notebook; after finishing this page, the skeleton of official homework HW2 is complete. The numerical examples on this page are still small enough to verify by hand.

There are three criteria for evaluating this set of abstractions: composability—arbitrary layers can be nested like building blocks, with parameters collected automatically; seamless automatic differentiation—all layers, losses, and even data pipeline outputs are the same kind of tensor, and there is not a single hand-written gradient in the training loop; replaceability—optimizers, losses, and datasets are merely interface contracts, and swapping implementations requires no changes to model code. The four components together amount to only two or three hundred lines of code, yet they compress “training a model” into a dozen-line template; this is the payoff of framework abstraction.

## Module Abstraction

### Parameter: First Mark “Trainable”

A framework must first distinguish two kinds of tensors: weights that are to be updated by gradients, and intermediate results and input data. Needle’s approach is extremely simple: define an empty subclass of `Tensor`.

```python
class Parameter(Tensor):
    pass
```

This class adds no fields; its role is simply to “mark”: when `parameters()` collects parameters, it uses `isinstance` to check and only collects those that are `Parameter`. Compared with variable-name conventions (for example, naming it `self.weight`) or manually maintaining a parameter list, a type marker is reliable and general—any tensor with any name in any layer, as long as it is wrapped as `Parameter`, will be treated as a trainable parameter.

### Module base class: registration and collection

Module is the base class for all layers and models. It stores no fields; all the magic is in `parameters()`: recursively scan `self.__dict__` (the instance attribute dictionary), collect when encountering `Parameter`, recurse into it when encountering a child `Module`, and also handle dictionaries or lists recursively. The core of the implementation in the official Lecture 8 notebook is as follows:

```python
class Module:
    def parameters(self):
        return _get_params(self.__dict__)   # 扫描本模块的所有实例属性

    def __call__(self, *args, **kwargs):
        return self.forward(*args, **kwargs)  # 调用模型即前向


def _get_params(value):
    if isinstance(value, Parameter):      # 情形一：参数，直接收集
        return [value]
    if isinstance(value, dict):           # 情形二：属性字典，逐项递归
        params = []
        for v in value.values():
            params += _get_params(v)
        return params
    if isinstance(value, Module):         # 情形三：子模块，递归收集
        return value.parameters()
    return []                             # 其余（普通张量、数据等）忽略
```

The benefit of this design is called composability: any Module can embed other Modules as attributes, and the parameters are collected automatically without manual registration. The official notebook demonstrates this with a small “multiply-add” module (it computes $y = x \cdot s + b$):

```python
class ScaleAdd(Module):
    def __init__(self, init_s=1, init_b=0):
        self.s = Parameter([init_s], dtype="float32")  # 在 __init__ 里登记参数
        self.b = Parameter([init_b], dtype="float32")

    def forward(self, x):
        return x * self.s + self.b


class MultiPathScaleAdd(Module):
    def __init__(self):
        self.path0 = ScaleAdd()   # 子模块作为属性，自动被 parameters() 收集
        self.path1 = ScaleAdd()

    def forward(self, x):
        return self.path0(x) + self.path1(x)
```

`MultiPathScaleAdd().parameters()` automatically returns four parameters (one set of $s$ and $b$ for each of the two paths, arranged in declaration order), and `forward` is just ordinary expression composition. The collection process is fully automatic: callers do not need to know how many layers are inside the model, and adding a new submodule does not require changing any registration code. Note two points: first, `__call__` forwards to `forward`, so “the model can be called like a function”; in the future, to add hooks, caching, and other logic to the forward pass, only `__call__` needs to be changed in one place; second, a real framework’s Module also carries a boolean field `training` and two methods `train()`/`eval()`:

```python
def train(self):
    self.training = True                  # 本模块进入训练模式
    for m in self.sub_modules():
        m.training = True                 # 递归设置所有子模块


def eval(self):
    self.training = False
    for m in self.sub_modules():
        m.training = False
```

Layers whose behavior differs between training and inference (BatchNorm and Dropout in the next lecture) read `self.training` inside `forward` to decide which path to take; the recursive scanning logic of `sub_modules()` is isomorphic to that of `parameters()`. After the parameters are collected into a list, who uses it? The optimizer.

## Layer and Loss

### Linear: Fix the Shape Convention Up Front

The most commonly used layer is the linear layer (also called a fully connected layer or affine layer), which is exactly $y = xW + b$. The shape convention must be fixed from the start: input $x \in \mathbb{R}^{N \times D}$ ($N$ samples, each with $D$ dimensions), weight $W \in \mathbb{R}^{D \times M}$, bias $b \in \mathbb{R}^{M}$ (broadcast to each row), output $y \in \mathbb{R}^{N \times M}$.

$$y = xW + b$$

Walk through the forward pass with a small matrix: take

$$x = \begin{pmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{pmatrix}, \quad W = \begin{pmatrix} 1 & 0 \\ 0 & 1 \\ 1 & 1 \end{pmatrix}, \quad b = (1, -1)$$

Compute entry by entry: first row $y_{11} = 1 \times 1 + 2 \times 0 + 3 \times 1 + 1 = 5$, $y_{12} = 1 \times 0 + 2 \times 1 + 3 \times 1 - 1 = 4$; second row $y_{21} = 4 + 0 + 6 + 1 = 11$, $y_{22} = 0 + 5 + 6 - 1 = 10$. So

$$y = xW + b = \begin{pmatrix} 5 & 4 \\ 11 & 10 \end{pmatrix}$$

Two lines of Python (`X @ W + b`) can immediately verify these four numbers. With the shape convention in place, the implementation of Linear is just “initialize parameters + one forward”:

```python
class Linear(Module):
    def __init__(self, in_features, out_features, bias=True, **kwargs):
        self.in_features, self.out_features = in_features, out_features
        self.weight = Parameter(init.kaiming_uniform(in_features, out_features, **kwargs))
        if bias:
            self.bias = Parameter(init.kaiming_uniform(out_features, 1, **kwargs))

    def forward(self, x):
        out = ops.matmul(x, self.weight)      # (N, D) @ (D, M) -> (N, M)
        if self.bias:
            return out + self.bias.broadcast_to(out.shape)
        return out
```

The activation function layer is the representative of a “parameter-free module”: the implementation of ReLU just wraps the operator in one layer—

```python
class ReLU(Module):
    def forward(self, x):
        return ops.relu(x)
```

`parameters()` scans its attributes and finds nothing, returning an empty list; no matter how deeply nested, it does not affect collection. Parameterized layers and parameter-free layers share the same base class, so `Sequential` can arrange both into the same pipeline. Back to Linear, there is another broadcasting detail to mention: the bias $b$ has shape $(M,)$ or $(1, M)$, and when added to $(N, M)$ it is copied along dimension 0—this is exactly the broadcasting detail point mentioned in the previous lecture: if the shape convention is wrong, the gradient shape of automatic differentiation will also be wrong accordingly.

### SoftmaxLoss: the loss is also an operator

The standard loss for classification training is softmax cross-entropy (for the derivation, see the softmax regression lecture). Here we emphasize the implementation: computing directly according to the definition $p_i = e^{s_i} / \sum_j e^{s_j}$ will cause numerical overflow, so a numerically stable formulation must be used. The equality holds for any constant $c$:

$$\mathrm{softmax}(s)_i = \frac{e^{s_i - c}}{\sum_j e^{s_j - c}}$$

Take $c = \max_j s_j$, all inputs to the exponentials are less than or equal to zero, so it will never overflow. For cross-entropy, go one step further: do not compute probabilities first and then take the logarithm; directly use log-sum-exp:

$$\mathrm{log\,sum\,exp}(s) = c + \log \sum_j e^{s_j - c}, \qquad \mathrm{log\,softmax}(s)_i = s_i - \mathrm{log\,sum\,exp}(s)$$

The official notebook uses a concrete example to explain why the stable formulation is the default choice: for scores $s = (1000, 10000, 100)$ (float32), computing $e^{s_i}$ directly makes all three exponentials overflow to infinity, and during normalization infinity divided by infinity yields `nan`; the stable formulation first subtracts the row maximum 10000, so the exponential inputs become $(-9000, 0, -9900)$, all powers of $e$ fall within $(0, 1]$, and the probabilities are cleanly computed as $(0, 1, 0)$—the maximum score takes all the probability, which matches intuition. The largest number representable by float32 is about $3.4 \times 10^{38}$, while $e^{100}$ already exceeds it, so scores that “don’t look scary” will still blow up, and the stable formulation is not optional in any way.

Needle-style `SoftmaxLoss`:

```python
class SoftmaxLoss(Module):
    def forward(self, logits, y_true):
        m = ops.logsumexp(logits, axes=1)         # (N,1)：每行的 logsumexp，内部先减行最大值
        log_z = logits - m.broadcast_to(logits.shape)  # log_softmax，数值稳定
        batch_size = logits.shape[0]
        picked = log_z * init.one_hot(batch_size, ...)  # 取出每个样本正确类的对数概率
        return ops.sum(picked) * (-1.0 / batch_size)    # 平均交叉熵：标量 Tensor
```

(In the official assignment, the step of “taking the $y_i$-th class of each sample” is performed by a one-hot multiplication operator; the idea is to turn “picking an index” into differentiable multiplication.)

Why is the loss also made a module? Look at `L2Loss` in the official notebook: two lines—`z = x + (-1) * y; return z * z`. Because the loss function outputs a scalar `Tensor` and participates in the computational graph, calling `backward()` on it lets gradients automatically flow back to the model parameters; in the eyes of automatic differentiation, there is no difference between the “loss” and the “model.” This is the most effortless step in this course’s framework design: there is no need to write a dedicated gradient interface for the loss.

## Optimizer abstraction

The optimizer holds a parameter list and encapsulates the “update rule” into a class. The base class has only two actions:

```python
class Optimizer:
    def __init__(self, params):
        self.params = params          # 来自 model.parameters()

    def reset_grad(self):
        for p in self.params:         # 每步更新前清空梯度
            p.grad = None

    def step(self):
        raise NotImplementedError()   # 更新规则由子类实现
```

`reset_grad` is not an optional courtesy: in automatic differentiation frameworks, gradients accumulate on the `.grad` field; if not zeroed across steps, the previous step’s gradients will be added again. The official notebook uses the name `reset_grad`, while in PyTorch it is called `zero_grad`; the action is the same.

Concrete implementations only need to override `step`. SGD (two forms, without and with momentum; formulas are consistent with the previous lecture):

```python
class SGD(Optimizer):
    def __init__(self, params, lr=0.01, momentum=0.0):
        super().__init__(params)
        self.lr, self.momentum = lr, momentum
        self.velocities = [ndl.zeros_like(p) for p in self.params]

    def step(self):
        for w, v in zip(self.params, self.velocities):
            v.data = self.momentum * v.data + w.grad    # v = rho * v + g
            w.data = w.data - self.lr * v.data          # w = w - alpha * v
```

Adam (formulas exactly the same as the previous lecture):

```python
class Adam(Optimizer):
    def __init__(self, params, lr=0.001, beta1=0.9, beta2=0.999, eps=1e-8):
        super().__init__(params)
        self.lr, self.beta1, self.beta2, self.eps = lr, beta1, beta2, eps
        self.m = [ndl.zeros_like(p) for p in self.params]
        self.v = [ndl.zeros_like(p) for p in self.params]
        self.t = 0

    def step(self):
        self.t += 1
        for w, m, v in zip(self.params, self.m, self.v):
            m.data = self.beta1 * m.data + w.grad            # 一阶矩
            v.data = self.beta2 * v.data + w.grad * w.grad   # 二阶矩
            m_hat = m.data / (1 - self.beta1 ** self.t)      # 偏差修正
            v_hat = v.data / (1 - self.beta2 ** self.t)
            w.data = w.data - self.lr * m_hat / (v_hat ** 0.5 + self.eps)
```

Note that the updates are all written as `w.data = w.data ...`; this is a pitfall deliberately demonstrated by the official notebook: if written as `w = w + (-lr) * grad`, each update attaches another segment of history to the computational graph, and after a few steps the graph grows larger and larger, causing both GPU memory and speed to collapse; writing `.data` performs an in-place update on a “bare array detached from the computational graph.” `w.grad` also takes the already-computed gradient tensor, and the update itself is no longer recorded into the graph. The official notebook deliberately demonstrates the consequences of the opposite way of writing: if written as `w = w + (-lr) * grad`, each update step attaches a new node to the computational graph, `w.op`, `w.inputs[0].op`, `w.inputs[0].inputs[0].op`… the history chain grows longer and longer, which both slows down backpropagation and makes memory usage grow linearly with the number of training steps; `w.data` and `w` share the same underlying array but do not record gradients, which is the standard way to “update parameters in place.”

Use a two-step worked example to connect "loss → gradient → update": model $\hat{y} = w \cdot x + b$ (a special case of `ScaleAdd`), initial $w = 3$, $b = 1$; sample $x = 2$, target $t = 4$; loss $L = (\hat{y} - t)^2$; SGD learning rate $0.1$. First step: forward $\hat{y} = 3 \times 2 + 1 = 7$, $L = 9$; backward according to the chain rule $\partial L/\partial w = 2(\hat{y}-t)\,x = 2 \times 3 \times 2 = 12$, $\partial L/\partial b = 2(\hat{y}-t) = 6$; update $w \leftarrow 3 - 0.1 \times 12 = 1.8$, $b \leftarrow 1 - 0.1 \times 6 = 0.4$. Second step: $\hat{y} = 1.8 \times 2 + 0.4 = 4$, the error is zero, $L = 0$, and the gradient is also zero—the problem happens to be linearly solvable, solved in one step. Although this example is small in scale, it already contains every element in the training loop except data loading. Also note the boundary between the optimizer and the model: the optimizer only recognizes the parameter list, not the model structure. This means the same optimizer can train any Module, and can also train with only a subset of the parameters—passing a submodule's `parameters()` separately to the optimizer is the standard practice in transfer learning of "freeze the backbone and only tune the classification head".

## DataLoader and datasets

Once the model and optimizer are in place, the only remaining question is where the data comes from. In Needle (corresponding to the official assignment HW2), the data path has two layers: the dataset is responsible for "what the $i$-th sample is," and the DataLoader is responsible for "how to iterate in batches."

```python
class NDArrayDataset:
    def __init__(self, *arrays):
        self.arrays = arrays          # 例如 (X, y)：X 形状 (N, D)，y 形状 (N,)

    def __getitem__(self, i):
        return tuple(a[i] for a in self.arrays)   # 第 i 个样本的每个组成部分

    def __len__(self):
        return len(self.arrays[0])
```

`NDArrayDataset` accepts any number of arrays; the only requirement is that they are aligned on dimension 0: the 0th dimension of each array is the number of samples $N$. This is called “batch tensor dimension-0 alignment”—`__getitem__(i)` uses the same index $i$ to slice each array, and when slicing batches it also uses the same set of indices to slice, so samples and their labels will never be misaligned. Take MNIST classification as an example: `X` is a flattened pixel matrix of shape $(60000, 784)$, `y` is integer labels of shape $(60000,)$, and their 0th dimensions are strictly equal; during `batch_size=128`, each batch yields a pair of tensors $(128, 784)$ and $(128,)$. This convention and the model-side convention that “the 0th dimension of the input matrix is the sample dimension” are two sides of the same thing.

DataLoader does three things on top of a dataset: split the indices into segments according to `batch_size`; shuffle the index order when needed; and yield "batches" rather than individual samples during iteration:

```python
class DataLoader:
    def __init__(self, dataset, batch_size, shuffle=False):
        self.dataset, self.batch_size = dataset, batch_size
        self.shuffle = shuffle

    def __iter__(self):
        idx = np.arange(len(self.dataset))          # 所有样本下标
        if self.shuffle:
            np.random.shuffle(idx)                  # 每个 epoch 重新洗牌
        for start in range(0, len(idx), self.batch_size):
            batch_idx = idx[start:start + self.batch_size]
            yield self.dataset[batch_idx]           # fancy indexing 一次切出一批
```

The training/validation split is done with `random_split(dataset, ratio)`: randomly divide the indices into two groups according to a given ratio (e.g., 8 for training and 2 for validation), wrap each into a sub-dataset, and keep the class distributions on both sides roughly consistent. This gives a unified entry point for "holding out part of the data from training"; later techniques such as early stopping are all built on the validation set:

```python
train_set, valid_set = nn.random_split(dataset, (8, 2))   # 按比例随机划分
train_loader = nn.DataLoader(train_set, batch_size=128, shuffle=True)
valid_loader = nn.DataLoader(valid_set, batch_size=128, shuffle=False)
```

The validation set's DataLoader usually does not shuffle: validation only cares about the average loss, so order does not matter, and a fixed order makes results reproducible.

## Complete Training Loop

With the four-piece set complete, the standard training loop simply connects them in a fixed order. The template below is consistent with the structure of the official HW2 notebook, except that the variable names are changed to a more straightforward style in the Chinese comments:

```python
train_set, valid_set = nn.random_split(nn.NDArrayDataset(X, y), (8, 2))
train_loader = nn.DataLoader(train_set, batch_size=128, shuffle=True)

model = nn.Sequential(nn.Linear(784, 100), nn.ReLU(), nn.Linear(100, 10))
loss_fn = nn.SoftmaxLoss()
optimizer = nn.Adam(model.parameters(), lr=1e-3)

for epoch in range(num_epochs):
    model.train()                                   # 训练模式（影响 BatchNorm/Dropout）
    for X_batch, y_batch in train_loader:           # 1. 取一批样本
        optimizer.reset_grad()                      # 2. 清空上一步残留的梯度
        logits = model(X_batch)                     # 3. 前向：批矩阵算出预测
        loss = loss_fn(logits, y_batch)             #    计算标量损失
        loss.backward()                             # 4. 反向：梯度自动流到每个参数
        optimizer.step()                            # 5. 更新：按优化器规则走一步
```

The order of the five actions in each round of the inner loop is rigid: clear the gradients before backpropagation, and backpropagate before updating; if the order is wrong, the gradients will not belong to this step. At the end of each epoch, run the validation loop once more, with both the mode and the actions switched:

```python
model.eval()                                   # 推理模式
total, count = 0.0, 0
for X_batch, y_batch in valid_loader:
    logits = model(X_batch)                    # 只前向，不反向
    total += loss_fn(logits, y_batch).numpy()[0] * X_batch.shape[0]
    count += X_batch.shape[0]
valid_loss = total / count                     # 整个验证集的平均损失
```

Validation does not update parameters, so there is no `reset_grad` and `step`; `eval` mode turns off Dropout and makes BatchNorm use moving averages (expanded in the next lecture). Recording `valid_loss` for each epoch is the basis for deciding “whether to early stop and how much to adjust the learning rate.” Troubleshooting also relies on these two numbers: if training loss does not decrease, first check the call order of the five steps on this page, then return to the troubleshooting order from the previous lecture to check the learning rate; if training loss decreases but validation loss does not, it is a signal of overfitting, and the countermeasures are in the next lecture.

Let’s look at two details not written out in the two loops. First, `nn.Sequential` itself is also a Module; it stores submodules in a list attribute in order, and `forward` just calls them in sequence—this exactly reflects the design of “Module nesting Module and automatic parameter collection.” Second, samples coming out of `DataLoader` are `Tensor` (in a real framework, CPU-to-GPU transfer also needs to be considered; this course’s HW2 uses the CPU version first), so from data fetching to loss, the entire chain is in the same automatic differentiation system, and there is no hand-written gradient anywhere in the training loop.

Finally, list the correspondence between Needle’s four-piece set and PyTorch—the library built in this course is almost a simplified version of PyTorch, so after finishing you can directly start using PyTorch:

| Needle | PyTorch | Description |
| --- | --- | --- |
| `nn.Module` / `nn.Parameter` | `torch.nn.Module` / `torch.nn.Parameter` | The mechanism for recursively collecting parameters is isomorphic |
| `nn.Linear` | `torch.nn.Linear` | Needle uses $xW$; PyTorch internally uses $xA^\top$ |
| `nn.SoftmaxLoss` | `torch.nn.CrossEntropyLoss` | Both take logits and internally perform numerically stable log-softmax |
| `nn.SGD` / `nn.Adam` | `torch.optim.SGD` / `torch.optim.Adam` | Adam formula is in the previous lecture |
| `NDArrayDataset` / `DataLoader` | `TensorDataset` / `DataLoader` | Batch iteration and shuffling |
| `optimizer.reset_grad()` | `optimizer.zero_grad()` | Different names, same action |

## Summary and Self-Check

Key points review:

- Division of labor among the four-piece set: Module/Parameter expresses structure and automatically collects parameters; Loss is made an ordinary operator, letting automatic differentiation take over gradients; Optimizer holds the parameter list and implements the update rule; DataLoader feeds data in batches.
- `Module.parameters()` recursively scans instance attributes, so composite models (nested, Sequential) do not need manual parameter registration; `__call__` forwards to `forward`, making the model callable like a function.
- Linear’s shape convention: $x \in \mathbb{R}^{N \times D}$, $W \in \mathbb{R}^{D \times M}$, $b \in \mathbb{R}^{M}$, with output $(N, M)$; the softmax loss must use a numerically stable formulation that subtracts the maximum or uses log-sum-exp.
- Write parameter updates as in-place updates with `w.data = w.data ...`, avoiding recording the optimization step into the computational graph; at each step, first `reset_grad` to clear gradients, then `backward`, then `step`.
- The training loop has five steps: fetch a batch, clear gradients, forward-compute the loss, backward, update; the validation loop only does forward and switches to `eval` mode. The official assignment HW2 completes the library in the same order: first the NDArray backend and operators, then initialization and optimizer, and finally DataLoader and batch training; the four-piece set on this page is the skeleton of HW2.

Self-check questions:

1. Plug the numerical examples of $x$, $W$, and $b$ on this page into the `forward` of `Linear`, manually compute the four elements of the output matrix, and then double-check with two lines of NumPy.
2. If `reset_grad` in the training loop is removed, what will happen to training? If it is written as `w = w + (-lr) * w.grad`, what will happen then?
3. Design an implementation of `Sequential`: how does it enable `parameters()` to automatically collect the parameters of all sublayers? Write out the key `__init__` and `forward`.
