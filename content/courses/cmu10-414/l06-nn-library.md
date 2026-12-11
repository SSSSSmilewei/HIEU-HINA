> 本页是海纳协会依据 CMU 10-414/714 Deep Learning Systems（dlsyscourse.org，Zico Kolter 与 Tianqi Chen）的官方幻灯片、讲义与 Needle 作业框架整理编写的中文学习笔记，不是官方课程材料；英文对照为机器辅助翻译，如有出入以中文为准。课程资料版权归原作者所有，站内版本仅供本校师生内部非商业学习交流使用，不得对外转载。

## 本讲概览

上一讲结束时，我们已经有了张量与自动微分：任何参数、任何损失，都能写成表达式并求出梯度。但那时的「模型」只是一堆零散的张量运算——参数列表要自己维护，更新要自己写循环，换个网络结构要把代码推倒重来。这一讲回答的问题是：把散落的张量操作收编成一个「像 PyTorch 的库」，需要哪些抽象？官方第 7–8 讲（神经网络库的设计与实现）给出的答案就是四件套：模块（Module）与参数（Parameter）负责表达网络结构，损失（Loss）负责表达目标，优化器（Optimizer）负责更新参数，数据加载器（DataLoader）负责喂数据。

这四件套的接口都不大，但设计上的取舍值得细看。Module 基类只有十几行，核心是「子模块与参数自动登记、自动收集」；Linear 这类层只需要声明形状、写一个 forward；SoftmaxLoss 这类损失被实现成普通算子，梯度由自动微分自动接上；Optimizer 持有参数列表，把上一讲的 SGD、动量、Adam 变成可替换的类。本页的代码全部按 Needle（本课作业框架）的风格给出，与官方第 8 讲 notebook 的结构一致；学完本页，官方作业 HW2 的骨架就齐了。页内数字例子依旧小到可以手算复核。

评价这套抽象的标准有三条：组合性——任意层能像积木一样嵌套，参数自动收集；自动微分无缝——所有层、损失、甚至数据管道产出的都是同一类张量，训练循环里没有一处手写梯度；可替换性——优化器、损失、数据集都只是接口约定，换实现不用改模型代码。四件套加起来不过两三百行代码，却把「训练一个模型」压缩成十几行的模板，这就是框架抽象的回报。

## Module 抽象

### Parameter：先给「可训练」打个标记

框架首先要区分两类张量：要被梯度更新的权重，和中间结果、输入数据。Needle 的做法极简：定义一个 `Tensor` 的空子类。

```python
class Parameter(Tensor):
    pass
```

这个类不加任何字段，作用就是「打标记」：`parameters()` 收集参数时用 `isinstance` 判断，是 `Parameter` 的才收。相比用变量名约定（比如叫 `self.weight`）或手动维护参数清单，类型标记可靠且通用——任何层里任何名字的张量，只要被包成 `Parameter`，就会被当作可训练参数。

### Module 基类：登记与收集

模块（Module）是所有层与模型的基类。它不存任何字段，全部魔法在 `parameters()`：递归扫描 `self.__dict__`（实例属性字典），遇到 `Parameter` 就收集，遇到子 `Module` 就递归进去，遇到字典或列表也递归处理。官方第 8 讲 notebook 的实现核心如下：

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

这样设计的好处叫组合性（composability）：任何 Module 可以把别的 Module 当属性嵌进去，参数自动被收集，不需要手工登记。官方 notebook 用一个「乘加」小模块演示（它计算 $y = x \cdot s + b$）：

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

`MultiPathScaleAdd().parameters()` 会自动返回四个参数（两条路径各一组 $s$、$b$，按声明顺序排列），`forward` 里只是普通的表达式复合。收集过程完全自动：调用者不需要知道模型内部有几层，新增子模块也不需要改任何登记代码。注意两点：其一，`__call__` 转发到 `forward`，所以「模型可以像函数一样被调用」，将来要给前向加钩子（hook）、缓存等逻辑，都只需要改 `__call__` 一处；其二，真实框架的 Module 还带着一个 `training` 布尔字段与 `train()`/`eval()` 两个方法：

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

训练与推理行为不同的层（下一讲的 BatchNorm、Dropout）在 `forward` 里读 `self.training` 决定走哪条路径；`sub_modules()` 的递归扫描逻辑与 `parameters()` 同构。参数被收集成一份列表后，交给谁用？交给优化器。

## Layer 与 Loss

### Linear：形状约定先写死

最常用的层是线性层（linear layer，也叫全连接层、仿射层），它就是 $y = xW + b$。形状约定必须一开始就写死：输入 $x \in \mathbb{R}^{N \times D}$（$N$ 个样本、每个 $D$ 维），权重 $W \in \mathbb{R}^{D \times M}$，偏置 $b \in \mathbb{R}^{M}$（广播到每一行），输出 $y \in \mathbb{R}^{N \times M}$。

$$y = xW + b$$

用一个小矩阵把前向走一遍：取

$$x = \begin{pmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{pmatrix}, \quad W = \begin{pmatrix} 1 & 0 \\ 0 & 1 \\ 1 & 1 \end{pmatrix}, \quad b = (1, -1)$$

逐项算：第一行 $y_{11} = 1 \times 1 + 2 \times 0 + 3 \times 1 + 1 = 5$，$y_{12} = 1 \times 0 + 2 \times 1 + 3 \times 1 - 1 = 4$；第二行 $y_{21} = 4 + 0 + 6 + 1 = 11$，$y_{22} = 0 + 5 + 6 - 1 = 10$。所以

$$y = xW + b = \begin{pmatrix} 5 & 4 \\ 11 & 10 \end{pmatrix}$$

用两行 Python（`X @ W + b`）可以立刻复核这四个数。有了形状约定，Linear 的实现就只是「初始化参数 + 一个 forward」：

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

激活函数层是「无参数模块」的代表：ReLU 的实现只是把算子包一层——

```python
class ReLU(Module):
    def forward(self, x):
        return ops.relu(x)
```

`parameters()` 扫描它的属性一无所获，返回空列表；嵌得再深也不影响收集。有参数的层与无参数的层共用同一个基类，`Sequential` 才能把两者排进同一条流水线。回到 Linear，还有一个广播细节要说：偏置 $b$ 的形状是 $(M,)$ 或 $(1, M)$，加到 $(N, M)$ 上时沿第 0 维复制——这正是上一讲说的广播细注意点：形状约定错了，自动微分的梯度形状也会跟着错。

### SoftmaxLoss：损失也是算子

分类训练的标准损失是 softmax 交叉熵（推导见 softmax 回归一讲）。这里强调实现：直接按定义 $p_i = e^{s_i} / \sum_j e^{s_j}$ 算会数值溢出，必须用数值稳定写法。等式对任意常数 $c$ 成立：

$$\mathrm{softmax}(s)_i = \frac{e^{s_i - c}}{\sum_j e^{s_j - c}}$$

取 $c = \max_j s_j$，所有指数的输入都小于等于零，永远不会溢出。对交叉熵更进一步：不要先算概率再取对数，直接用 log-sum-exp：

$$\mathrm{log\,sum\,exp}(s) = c + \log \sum_j e^{s_j - c}, \qquad \mathrm{log\,softmax}(s)_i = s_i - \mathrm{log\,sum\,exp}(s)$$

官方 notebook 用一个具体例子说明为什么稳定写法是默认项：对得分 $s = (1000, 10000, 100)$（float32）直接算 $e^{s_i}$，三个指数全部溢出成无穷大，归一化时无穷除以无穷得到 `nan`；稳定写法先减去行最大值 10000，指数输入变成 $(-9000, 0, -9900)$，$e$ 的幂全部落在 $(0, 1]$ 内，概率干净地算出 $(0, 1, 0)$——最大得分拿走全部概率，符合直觉。float32 能表示的最大数约 $3.4 \times 10^{38}$，而 $e^{100}$ 已经超过它，所以「看起来不吓人」的得分照样会炸，稳定写法没有任何可选的余地。

Needle 风格的 `SoftmaxLoss`：

```python
class SoftmaxLoss(Module):
    def forward(self, logits, y_true):
        m = ops.logsumexp(logits, axes=1)         # (N,1)：每行的 logsumexp，内部先减行最大值
        log_z = logits - m.broadcast_to(logits.shape)  # log_softmax，数值稳定
        batch_size = logits.shape[0]
        picked = log_z * init.one_hot(batch_size, ...)  # 取出每个样本正确类的对数概率
        return ops.sum(picked) * (-1.0 / batch_size)    # 平均交叉熵：标量 Tensor
```

（官方作业里「取每个样本第 $y_i$ 类」一步由一个 one-hot 乘法算子完成；思想就是把「挑下标」变成可微的乘法。）

为什么损失也做成模块？看官方 notebook 里的 `L2Loss`：两行——`z = x + (-1) * y; return z * z`。因为损失函数输出一个标量 `Tensor`、参与计算图，对它调 `backward()` 就能让梯度自动流回模型参数，「损失」和「模型」在自动微分眼里没有任何区别。这是本课框架设计里最省事的一步：不需要为损失写专门的梯度接口。

## Optimizer 抽象

优化器（optimizer）持有一份参数列表，把「更新规则」封装成类。基类只有两个动作：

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

`reset_grad` 不是可有可无的礼貌：自动微分框架里梯度是在 `.grad` 字段上累积的，跨步不清零，上一步的梯度会被再加一遍。官方 notebook 用的是 `reset_grad` 这个名字，PyTorch 里叫 `zero_grad`，动作相同。

具体实现只需覆写 `step`。SGD（不带与带动量两种写法，公式与上一讲一致）：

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

Adam（公式与上一讲完全一致）：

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

注意更新写的都是 `w.data = w.data ...`，这是官方 notebook 特意演示的坑：如果写成 `w = w + (-lr) * grad`，每次更新都会在计算图上再挂一段历史，几步之后图越滚越大，显存与速度都崩掉；写 `.data` 是在对「脱离计算图的裸数组」做原地更新。`w.grad` 也取的是已算好的梯度张量，更新本身不再记录进图。官方 notebook 特意演示了反面写法的后果：若写 `w = w + (-lr) * grad`，每步更新都会在计算图上挂出新结点，`w.op`、`w.inputs[0].op`、`w.inputs[0].inputs[0].op`……历史越串越长，既拖慢反向传播，内存占用还随训练步数线性上涨；`w.data` 与 `w` 共享同一份底层数组但不记录梯度，是「原地更新参数」的标准姿势。

用一个两步走算例把「损失→梯度→更新」串起来：模型 $\hat{y} = w \cdot x + b$（`ScaleAdd` 的特例），初始 $w = 3$、$b = 1$；样本 $x = 2$、目标 $t = 4$；损失 $L = (\hat{y} - t)^2$；SGD 学习率 $0.1$。第一步：前向 $\hat{y} = 3 \times 2 + 1 = 7$，$L = 9$；反向按链式法则 $\partial L/\partial w = 2(\hat{y}-t)\,x = 2 \times 3 \times 2 = 12$，$\partial L/\partial b = 2(\hat{y}-t) = 6$；更新 $w \leftarrow 3 - 0.1 \times 12 = 1.8$，$b \leftarrow 1 - 0.1 \times 6 = 0.4$。第二步：$\hat{y} = 1.8 \times 2 + 0.4 = 4$，误差为零，$L = 0$，梯度也为零——问题恰好线性可解，一步到位。这个例子规模虽小，但已经包含了训练循环里除数据加载之外的每一个要素。还要注意优化器与模型之间的边界：优化器只认参数列表，不认模型结构。这意味着同一个优化器可以训练任何 Module，也可以只拿一部分参数去训练——把某个子模块的 `parameters()` 单独传给优化器，就是迁移学习里「冻结主干、只调分类头」的标准做法。

## DataLoader 与数据集

模型与优化器都就位后，还差数据从哪来。Needle（对应官方作业 HW2）里数据的路径是两层：数据集（dataset）负责「第 $i$ 个样本是什么」，数据加载器（DataLoader）负责「怎么成批地迭代」。

```python
class NDArrayDataset:
    def __init__(self, *arrays):
        self.arrays = arrays          # 例如 (X, y)：X 形状 (N, D)，y 形状 (N,)

    def __getitem__(self, i):
        return tuple(a[i] for a in self.arrays)   # 第 i 个样本的每个组成部分

    def __len__(self):
        return len(self.arrays[0])
```

`NDArrayDataset` 接受任意多个数组，唯一的要求是它们在第 0 维上对齐：每个数组的第 0 维都是样本数 $N$。这叫「批张量第 0 维对齐」——`__getitem__(i)` 用同一个下标 $i$ 去切每个数组，切批时也用同一组下标去切，样本与其标签就永远不会错位。以 MNIST 分类为例：`X` 是形状 $(60000, 784)$ 的展平像素矩阵，`y` 是形状 $(60000,)$ 的整数标签，两者第 0 维严格相等；`batch_size=128` 时每个批次得到 $(128, 784)$ 与 $(128,)$ 的一对张量。这个约定和模型侧「输入矩阵第 0 维是样本维」的约定是同一件事的两面。

DataLoader 在数据集之上做三件事：按 `batch_size` 把下标切成段；需要时打乱（shuffle）下标顺序；迭代时产出「批」而不是单个样本：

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

训练与验证的划分用 `random_split(dataset, ratio)` 完成：按给定比例（例如训练 8、验证 2）把下标随机分成两组，各包成一个子数据集，两边的类分布大致保持一致。这样「留出一部分数据不参与训练」就有了统一入口，后面早停（early stopping）等技巧都建立在验证集之上：

```python
train_set, valid_set = nn.random_split(dataset, (8, 2))   # 按比例随机划分
train_loader = nn.DataLoader(train_set, batch_size=128, shuffle=True)
valid_loader = nn.DataLoader(valid_set, batch_size=128, shuffle=False)
```

验证集的 DataLoader 通常不洗牌：验证只关心平均损失，顺序无关紧要，而固定的顺序让结果可复现。

## 完整训练循环

四件套齐了，标准的训练循环就是把它们按固定次序接起来。下面这份模板与官方 HW2 notebook 的结构一致，只是把变量名换成中文注释更直白的写法：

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

每一轮内层循环的五步动作次序是刚性的：先清梯度再反向，先反向再更新，顺序错了梯度就不属于这一步。每个 epoch 结束时再跑一遍验证循环，模式与动作都换掉：

```python
model.eval()                                   # 推理模式
total, count = 0.0, 0
for X_batch, y_batch in valid_loader:
    logits = model(X_batch)                    # 只前向，不反向
    total += loss_fn(logits, y_batch).numpy()[0] * X_batch.shape[0]
    count += X_batch.shape[0]
valid_loss = total / count                     # 整个验证集的平均损失
```

验证不更新参数，所以没有 `reset_grad` 与 `step`；`eval` 模式会关闭 Dropout、让 BatchNorm 改用移动平均（下一讲展开）。把每个 epoch 的 `valid_loss` 记下来，就是判断「该不该早停、学习率调多少」的依据。排错时同样靠这两个数字：训练损失不降，先检查本页五步的调用次序，再回到上一讲的排查顺序查学习率；训练损失降而验证损失不降，是过拟合的信号，对策在下一讲。

再看两个循环里没写出来的细节。其一，`nn.Sequential` 本身也是一个 Module，它按顺序把子模块存进列表属性，`forward` 就是依次调用——这正体现了「Module 嵌套 Module、参数自动收集」的设计。其二，样本从 `DataLoader` 出来是 `Tensor`（在真实框架里还要考虑 CPU 到 GPU 的搬运，本课 HW2 先用 CPU 版），所以从取数据到损失，整条链路都在同一个自动微分系统里，训练循环里没有任何手写梯度。

最后把 Needle 的四件套与 PyTorch 的对应关系列出来——本课自己搭的库几乎就是 PyTorch 的简化版，学完可以直接上手 PyTorch：

| Needle | PyTorch | 说明 |
| --- | --- | --- |
| `nn.Module` / `nn.Parameter` | `torch.nn.Module` / `torch.nn.Parameter` | 递归收集参数的机制同构 |
| `nn.Linear` | `torch.nn.Linear` | Needle 用 $xW$，PyTorch 内部是 $xA^\top$ |
| `nn.SoftmaxLoss` | `torch.nn.CrossEntropyLoss` | 都吃 logits，内部做稳定 log-softmax |
| `nn.SGD` / `nn.Adam` | `torch.optim.SGD` / `torch.optim.Adam` | Adam 公式见上一讲 |
| `NDArrayDataset` / `DataLoader` | `TensorDataset` / `DataLoader` | 批迭代与洗牌 |
| `optimizer.reset_grad()` | `optimizer.zero_grad()` | 名字不同，动作相同 |

## 小结与自查

要点回顾：

- 四件套分工：Module/Parameter 表达结构并自动收集参数；Loss 做成普通算子、让自动微分接管梯度；Optimizer 持参数列表实现更新规则；DataLoader 按批喂数据。
- `Module.parameters()` 递归扫描实例属性，组合模型（嵌套、Sequential）不用手工登记参数；`__call__` 转发到 `forward`，模型像函数一样可调用。
- Linear 的形状约定：$x \in \mathbb{R}^{N \times D}$、$W \in \mathbb{R}^{D \times M}$、$b \in \mathbb{R}^{M}$，输出 $(N, M)$；softmax 损失必须用减最大值或 log-sum-exp 的数值稳定写法。
- 更新参数写 `w.data = w.data ...` 原地更新，避免把优化步骤记录进计算图；每步先 `reset_grad` 清梯度再 `backward` 再 `step`。
- 训练循环五步：取批、清梯度、前向算损失、反向、更新；验证循环只前向，并切换 `eval` 模式。官方作业 HW2 按同样的顺序把库补完整：先 NDArray 后端与算子，再初始化、优化器，最后 DataLoader 与批训练，本页的四件套就是 HW2 的骨架。

自查问题：

1. 把本页的 $x$、$W$、$b$ 数值例子代进 `Linear` 的 `forward`，手算输出矩阵的四个元素，再用两行 NumPy 复核。
2. 如果删掉训练循环里的 `reset_grad`，训练会发生什么？如果写成 `w = w + (-lr) * w.grad`，又会发生什么？
3. 设计一个 `Sequential` 的实现：它如何让 `parameters()` 自动收集所有子层的参数？写出关键的 `__init__` 与 `forward`。
