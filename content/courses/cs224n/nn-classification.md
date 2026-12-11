# 神经网络分类与反向传播

> 本页整理翻译自 Stanford CS224n 官方讲义笔记（2019 版 Note 3《Neural Networks, Backpropagation》、Note 2《Word Vectors II》第 3 节）与 2023 冬季 Lecture 3 幻灯片《Neural net learning: Gradients by hand and algorithmically》（© 斯坦福 CS224n 课程组，官方声明欢迎使用并致谢）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。

## 从词向量到分类器：softmax 与交叉熵

有了上一讲的词向量，绝大多数 NLP 的真实任务都可以表述成分类问题：给一个句子判断情感是正面、负面还是中性；命名实体识别（named-entity recognition, NER）要判断给定上下文里的中心词属于哪一类实体——输入「Jim bought 300 shares of Acme Corp. in 2006」，期望输出「[Jim]_Person bought 300 shares of [Acme Corp.]_Organization in [2006]_Time」。训练集是成对样本 $\{(x^{(i)}, y^{(i)})\}_{1}^{N}$：$x^{(i)}$ 是某个词向量技术产出的 $d$ 维词向量，$y^{(i)}$ 是 $C$ 维 one-hot 标签。分类器用 softmax 函数计算词向量 $x$ 属于第 $j$ 类的概率：

$$p(y_j = 1 \mid x) = \frac{\exp(W_{j\cdot}\, x)}{\sum_{c=1}^{C} \exp(W_{c\cdot}\, x)}$$

训练目标由交叉熵（cross-entropy）损失给出。按信息论的定义，真实分布 $p$ 与模型分布 $q$ 的交叉熵是 $H(p, q) = -\sum_{j=1}^{C} p_j \log q_j$；当真实分布 $p$ 是只在正确类上取 1 的 one-hot 时，求和只剩一项 $-\log p(y \mid x)$——即「最小化正确类的负对数概率」，这也正是你在 PyTorch 里实际会用的损失形式。把单样本损失对整个数据集求和，并把权重与词向量一并视为待训练参数 $\theta$，就得到完整目标。参数量要数一数：线性 softmax 分类器的权重是 $C \cdot d$ 个，若把词表里 $|V|$ 个 $d$ 维词向量也全部更新，总参数量是 $C \cdot d + |V| \cdot d$——对这么简单的决策边界来说多得惊人，极易过拟合，因此要加正则化项，体现「参数应当接近零」的贝叶斯先验：

$$J = -\sum_{i=1}^{N} \log \frac{\exp\left(W_{k(i)\cdot}\, x^{(i)}\right)}{\sum_{c=1}^{C} \exp\left(W_{c\cdot}\, x^{(i)}\right)} + \lambda \sum_{k=1}^{C d + d|V|} \theta_k^2$$

其中 $k(i)$ 返回样本 $x^{(i)}$ 的正确类下标，$\lambda$ 控制正则项的相对权重。优化用（随机）梯度下降。注意深度学习的一个关键设定：$\theta$ 把数据表示也算在内——词向量本身就是要随任务一起训练的参数。

$$\theta^{(t+1)} = \theta^{(t)} - \alpha\, \nabla_{\theta^{(t)}} J$$

那么预训练词向量到底要不要跟着外层任务重训（retrain）？官方讲义给了一个警告性例子：设二维空间里「Telly」「TV」「Television」三个词本来都能被正确分类；若外层任务的训练集只含前两个词，重训会把这两个词的向量拉走、决策边界随之移动，只出现在测试集里的「Television」就被错分了。结论：训练集小就不要重训（大概率变差）；训练集大到能覆盖词表大部分词时，重训才有机会带来提升。

## 窗口分类：把上下文拼成一个向量

只用单个词向量做分类在真实语言里几乎行不通：同一个词在不同语境意思不同——「to sanction」视语境可以是「批准」也可以是「处罚」，不看上下文无从判断。实际输入通常是一段连续词，即以中心词为中心、前后各取若干词的窗口（window）；窗口大小是可调超参数，官方讲义的经验法则是窄窗口在句法测试上表现更好，宽窗口在语义测试上表现更好。窗口分类（window classification）把窗口里每个词的向量纵向拼接成一个长向量，再喂给上一节的 softmax 模型——把 $x^{(i)}$ 整体替换成 $x_{\text{window}}^{(i)}$ 即可，例如前后各两个词的窗口：

$$x_{\text{window}}^{(i)} = \begin{bmatrix} x^{(i-2)} \\ x^{(i-1)} \\ x^{(i)} \\ x^{(i+1)} \\ x^{(i+2)} \end{bmatrix}$$

反向传播时，损失对窗口向量的梯度同样是一个纵向拼接的长向量 $\delta_{\text{window}}$；实现时要把它切开、把各段分发（distribute）回窗口内每个词各自的词向量去更新。带数字的例子：设词向量 4 维、窗口取 5 个词，则 $x_{\text{window}} \in \mathbb{R}^{20}$——这正是下文官方维度算例的输入。

## 神经元、单层网络与前向计算

softmax 线性分类器的决策边界是线性的，很多数据集上不够用。神经网络（neural network）是一族能画出非线性决策边界的分类器，基本积木是神经元（neuron）：一个接收 $n$ 维输入、产出一个标量激活值（activation）的计算单元，由 $n$ 维权重向量 $w$ 与偏置（bias）标量 $b$ 参数化。最经典的选择是 sigmoid（二元 logistic 回归）单元：

$$a = \frac{1}{1 + \exp\left(-(w^{\top} x + b)\right)}$$

把偏置并进权重、输入端补一个恒为 1 的分量，上式可等价写成 $a = \sigma\left([w^{\top}\ b] \cdot [x\ 1]\right)$。最早的原型是 McCulloch & Pitts 在 1943 年提出的阈值单元 $a = \mathbb{1}(Wx > \theta)$——阶跃函数没有斜率，做不了基于梯度的学习，所以现代单元都换成光滑的「挤压」函数。把 $m$ 个这样的单元并排接收同一个输入 $x$：各单元的权重堆成矩阵 $W \in \mathbb{R}^{m \times n}$、偏置堆成向量 $b \in \mathbb{R}^{m}$，先线性组合再逐元素过激活函数：

$$z = Wx + b, \qquad a = \sigma(z) = \sigma(Wx + b)$$

这些激活值可以理解为「某种加权特征组合是否存在」的指示器，后续层再把它们组合起来完成分类。为什么必须非线性？若每层只做线性变换，多层叠起来仍是线性：$W_1 W_2 x = Wx$，再深也只等价于一层线性模型；每层之间插入非线性，网络才能逼近任意复杂的函数。

前向计算（feed-forward computation）仍以 NER 为例：句子「Museums in Paris are amazing」，要判断中心词 Paris 是不是命名实体。光看窗口里出现哪些词可能不够——「Museums 是第一个词」这件事也许只有在「in 是第二个词」时才有判别价值，这类词间交互无法靠「词向量直接进 softmax」捕捉，需要先让一个中间层打分。于是再取矩阵 $U \in \mathbb{R}^{m \times 1}$，从激活值产出一个未归一化的分数：

$$s = U^{\top} a = U^{\top} f(Wx + b)$$

官方讲义的维度算例：词向量 4 维、窗口取 5 个词，则输入 $x \in \mathbb{R}^{20}$；隐藏层用 8 个 sigmoid 单元、输出 1 个分数，则 $W \in \mathbb{R}^{8 \times 20}$、$b \in \mathbb{R}^{8}$、$U \in \mathbb{R}^{8 \times 1}$、$s \in \mathbb{R}$。逐段前向计算就是三行：$z = Wx + b$，$a = \sigma(z)$，$s = U^{\top} a$。整个网络（连词向量一起）的参数都靠梯度下降训练，梯度怎么算是本页的主题；先给一个带数字的直观感受：这类 4 维玩具设置下 $W$ 有 $8 \times 20 = 160$ 个参数，真实词向量维度（几百维）下参数量随之暴涨，这正是必须向量化与正则化的原因。

二分类（比如「中心词是不是地名」）时，官方 2023 幻灯片直接把目标写成「正确类的模型概率」：$J = \sigma(s) = 1/(1 + e^{-s})$，最大化它等价于最小化 $-\log \sigma(s)$。给个数字：若某窗口算出 $s = 2$，则 $J = \sigma(2) \approx 0.8808$，对应损失 $-\log \sigma(2) \approx 0.1269$。多分类则对窗口算出 $C$ 个分数再接 softmax 与交叉熵，同第一节。

2019 版讲义还讲了最大间隔（max-margin）目标：要求「真」窗口的分数比「坏」窗口高出至少一个正间隔。设正确窗口「Museums in Paris are amazing」的分数为 $s$，「污染」窗口「Not all museums in Paris」的分数为 $s_c$，目标是 $s$ 比 $s_c$ 高出至少 $\Delta$（可整体缩放令 $\Delta = 1$，其余参数自适应、性能不变），否则计损：

$$J = \max(1 + s_c - s,\ 0)$$

带数字走一遍：$s = 2$、$s_c = 1.2$ 时 $J = \max(1 + 1.2 - 2,\, 0) = 0.2 > 0$，间隔未满足，$\partial J/\partial s = -1$、$\partial J/\partial s_c = +1$，梯度流向两个窗口各自的前向通路；若 $s_c \le s - 1$ 则 $J = 0$、所有梯度为零、参数不更新——「只关心真样本是否赢够间隔，其余都不管」。这个目标函数最常与支持向量机（SVM）联系在一起，函数间隔与几何间隔的讨论可参考 SVM 材料。

## 计算图与逐门反向传播

软件把网络方程表示成计算图（computation graph）：源节点是输入，内部节点是运算，边把运算结果传给下游；按拓扑序算一遍是前向传播（forward propagation），反序回传梯度是反向传播（backpropagation）。反向传播就是对（广义、多元、矩阵形式的）链式法则的递归应用，外加一个技巧：复用为高层算过的导数来算低层的导数，避免重复计算。核心规则一句话：**下游梯度 = 上游梯度 × 本地梯度**——每个节点先拿到「损失对该节点输出」的上游梯度（error signal，记作 $\delta$），乘上「节点输出对每个输入」的本地梯度，得到传给各输入的下游梯度；节点有多个输入时，对每个输入各有一条本地梯度，分别相乘。

官方幻灯片的经典例题把三种门一次讲全：$f = (1 + 2) \times \max(2, 0)$。前向：加法门算 $1 + 2 = 3$；最大门算 $\max(2, 0) = 2$；乘法门算 $3 \times 2 = 6$。反向从输出处的上游梯度 $1$ 开始，逐门填表：

| 门 | 上游梯度 | 前向计算 | 本地梯度 | 传下去的梯度 |
| --- | --- | --- | --- | --- |
| $\times$ | $1$ | $3 \times 2 = 6$ | $\partial f/\partial 3 = 2$；$\partial f/\partial 2 = 3$ | $1 \times 2 = 2$；$1 \times 3 = 3$ |
| $+$ | $2$ | $1 + 2 = 3$ | $\partial f/\partial 1 = 1$；$\partial f/\partial 2 = 1$ | $2 \times 1 = 2$；$2 \times 1 = 2$ |
| $\max$ | $3$ | $\max(2, 0) = 2$ | $\partial f/\partial 2 = 1$；$\partial f/\partial 0 = 0$ | $3 \times 1 = 3$；$3 \times 0 = 0$ |

三个门的直觉（官方幻灯片的原话）：加法门「分发」（distributes）上游梯度给每个加数；最大门「路由」（routes）上游梯度——全部给较大的输入、较小的拿零；乘法门「交换」（switches）上游梯度——乘上另一路输入的值转交过去。若一个节点的输出喂给了多个下游节点（外向分支），它收到的各路下游梯度要**相加**。这个例子里 4 个叶子输入的最终梯度分别是：加法路的 $1$ 得 $2$、加法路的 $2$ 得 $2$、最大门的 $2$ 得 $3$、最大门的 $0$ 得 $0$——用中心差分对四个叶子逐一数值求导，结果完全一致（Python 实算见本页末尾的自查说明）。

效率上不能「每个参数从头各跑一遍反向」——那会把公共路径重复算爆；正确做法是一次反向遍历同时算出所有参数的梯度，沿途把每个节点收到的 $\delta$ 存下来复用（这正对应下节手推时的 $\delta^{(k)}$ 递归）。正确实现下，反向传播与一次前向传播的大 O 复杂度相同。现代深度学习框架（PyTorch、TensorFlow）的自动求导（automatic differentiation）就是从符号表达式自动推断这套梯度流：每种节点只需要作者手写「前向怎么算、给定了对输出的梯度后对输入的梯度怎么算」这两件事。

## 矩阵微积分：形状规则与外积公式

先把「梯度」这个词钉牢。一元函数 $f(x) = x^3$ 的梯度就是导数 $f'(x) = 3x^2$，含义是「输入动一点，输出动多少」：官方幻灯片给的两个数字，$x = 1$ 处斜率 3，$1.01^3 = 1.030301$；$x = 4$ 处斜率 48，$4.01^3 = 64.481201$。一个输出、$n$ 个输入的函数，梯度是 $n$ 维偏导数向量；$m$ 个输出、$n$ 个输入时推广为雅可比矩阵（Jacobian）——$m \times n$ 的偏导数矩阵，多元链式法则就是沿途把雅可比相乘。逐元素激活函数 $f$ 作用在 $n$ 维向量上（$n$ 出 $n$ 入），其雅可比是对角矩阵 $\mathrm{diag}(f'(z_1), \dots, f'(z_n))$——反向传播里逐元素乘 $\circ$ 的由来就在这里。

现在给本页的网络 $s = U^{\top} f(Wx + b)$ 手推全梯度。把方程拆成三段简单运算：$z = Wx + b$、$a = f(z)$、$s = U^{\top} a$，逐段写雅可比、按链式法则相乘；记 $\delta_z$ 为到达 $z$ 的上游梯度。设输出端对分数的梯度 $\partial J/\partial s$ 已知（标量；2023 幻灯片为简单起见先算 $\partial s/\partial(\cdot)$，真实损失的上游梯度乘在前面即可），逐段结果是：

$$\delta_z = f'(z) \circ U, \qquad \frac{\partial s}{\partial U} = a, \qquad \frac{\partial s}{\partial b} = \delta_z, \qquad \frac{\partial s}{\partial W} = \delta_z\, x^{\top}, \qquad \frac{\partial s}{\partial x} = W^{\top} \delta_z$$

这里出现**形状约定（shape convention）**：梯度的形状必须与参数本身相同——$W \in \mathbb{R}^{m \times n}$ 的梯度就是 $m \times n$。它有时与雅可比形式打架（雅可比的行数是输出数、列数是参数个数，连乘方便，但形状不便于直接做 SGD 更新）。官方幻灯片给两条实操路线：先用雅可比形式推到底、最后一步转置成参数形状；或全程按形状约定走，靠「维度凑得齐」判断哪里要转置——到达某隐藏层的误差 $\delta$ 与该隐藏层维度相同，这是个好记的检验。转置从哪来？糙但管用的答案是「让维度凑齐」，严格解释是：$z_i = \sum_j W_{ij} x_j$ 里每个 $W_{ij}$ 只经一条路径影响一个输出，$\partial J/\partial W_{ij} = \delta_i x_j$，而 $\delta_i x_j$ 恰是外积 $\delta x^{\top}$ 的 $(i, j)$ 元——「每条输入线连到每条输出线」的组合天然生成外积。

带数字验证外积规则：取 $J = u^{\top} (Wx)$，$u = (0.5, -0.5)^{\top}$、$x = (1, 2)^{\top}$、$W = \begin{bmatrix} 0.1 & 0.2 \\ 0.3 & 0.4 \end{bmatrix}$。$\delta = u$，解析梯度 $\delta x^{\top} = \begin{bmatrix} 0.5 & 1 \\ -0.5 & -1 \end{bmatrix}$；用 $e = 10^{-6}$ 的中心差分对 $W$ 的 4 个元素逐一数值求导，结果逐位一致。

推广到多层网络：把第 $k$ 层神经元输入 $z^{(k)}$ 处的回传误差记作 $\delta^{(k)}$，$W^{(k)}$ 是把第 $k$ 层输出送到第 $k+1$ 层输入的转移矩阵（$W^{(1)} = W$、$W^{(2)} = U$）。2019 讲义用「误差分摊」视角单点推导过：单个权重 $W_{ij}^{(k)}$ 只影响第 $k+1$ 层第 $i$ 个神经元的输入 $z_i^{(k+1)}$，沿「$z_i \to a_i \to$ 分摊 $\to z_j \to a_j$」的路径逐段乘本地梯度，得到 $\partial J/\partial W_{ij}^{(k)} = \delta_i^{(k+1)} a_j^{(k)}$；偏置在数学上等价于「输入恒为 1 的权重」，所以偏置梯度就是该神经元的 $\delta$。堆成矩阵，整层梯度一行写完：

$$\nabla_{W^{(k)}} J = \delta^{(k+1)} \left(a^{(k)}\right)^{\top}, \qquad \frac{\partial J}{\partial b^{(k+1)}} = \delta^{(k+1)}, \qquad \delta^{(k)} = f'\!\left(z^{(k)}\right) \circ \left( W^{(k)\top} \delta^{(k+1)} \right)$$

向量化的实现要点有二：其一，NumPy/SciPy 这类科学计算库的矩阵运算远快于 Python 层面的逐元素循环，实践必须向量化；其二，$\delta^{(k)}$ 只依赖 $\delta^{(k+1)}$，反向时把 $\delta^{(k+1)}$ 存下来即可继续推出 $\delta^{(k)}$、再推 $\delta^{(k-1)}$……一次前向加一次反向完成整次更新——正是这种递归复用让反向传播在计算上可行。

## 训练实践：梯度检查、激活函数与优化器

### 数值梯度检查

解析梯度写错了网络照样能跑、只是结果悄悄变差，所以需要数值梯度检查（gradient check）兜底：对参数向量的第 $i$ 个元素做 $\pm e$ 扰动各跑一次前向（$e$ 常取 $10^{-5}$），中心差分（centered difference）近似该元素的梯度：

$$f'(\theta_i) \approx \frac{J\left(\theta^{(i+)}\right) - J\left(\theta^{(i-)}\right)}{2e}$$

由泰勒展开可证中心差分的误差正比于 $e^2$，比单侧差分（只往正方向扰动，误差更大）更精确稳定——直觉是要估计一点的斜率，得看它左右两边的行为。带数字对比：$f(x) = x^3$ 在 $x = 2$、$e = 10^{-5}$ 下，解析梯度 12，中心差分得 12.0000000002，单侧差分得 12.00006。既然这么准，为什么不直接用它训练？算力不允许：每求一个参数元素的梯度就要两次前向传播，百万参数的网络每个迭代步要两百万次前向，而 SGD 要迭代成千上万步；所以数值梯度从不用于训练，只用来抽查解析梯度的正确性——早年全部手写的时代它是关键测试，如今主要用于验证自定义层。官方笔记的参考实现（逐参数扰动、最后务必还原）：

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

### 激活函数

sigmoid 之外，实践中还有一排可以整族替换的非线性单元（即上一节里的 $f$），各自的定义与导数如下（可整体替换 sigmoid 使用）：

$$\sigma(z) = \frac{1}{1 + \exp(-z)}, \qquad \sigma'(z) = \sigma(z)\left(1 - \sigma(z)\right)$$

$$\tanh(z) = \frac{\exp(z) - \exp(-z)}{\exp(z) + \exp(-z)} = 2\sigma(2z) - 1, \qquad \tanh'(z) = 1 - \tanh^2(z)$$

$$\mathrm{hardtanh}(z) = \max(-1, \min(z, 1)), \qquad \mathrm{softsign}(z) = \frac{z}{1 + |z|}, \qquad \mathrm{ReLU}(z) = \max(z, 0)$$

$$\mathrm{leaky}(z) = \max(z, k \cdot z),\ \ 0 < k < 1$$

取舍经验（官方 2023 幻灯片）：sigmoid 值域 $(0, 1)$、两端饱和（导数趋零）、深层网络里梯度回传差；tanh 是「放大平移过的 sigmoid」（斜率翻倍、值域 $(-1, 1)$），实践中常比 sigmoid 收敛更快；hard tanh 与 soft sign 是更便宜或更不易饱和的替代品。ReLU（Rectified Linear Unit）对大 $z$ 不饱和、梯度回流畅通、训练快、在计算机视觉里大获成功——如今搭深层网络，第一反应先试 ReLU；它的负半区「死区」（输入非正就完全不回传误差）由 leaky ReLU 缓解。更新的光滑门控线性单元如 GELU、Swish（$\mathrm{swish}(x) = x \cdot \mathrm{logistic}(x)$）常用于 Transformer 一族（BERT、RoBERTa 等）。logistic/sigmoid 并未退役：需要把分数变成概率的输出端（如上一节的 $J = \sigma(s)$）仍然用它。

### 正则化、初始化与优化器

神经网络参数多，极易过拟合（训练集近乎完美、未见数据拉胯的「高方差问题」）。标准对策是 L2 正则化（权重衰减）：在损失上追加各权重矩阵的 Frobenius 范数平方项 $J_R = J + \lambda \sum_i \|W^{(i)}\|_F^2$，其中 $\|W\|_F = \sqrt{\sum_{i,j} W_{ij}^2}$ 是矩阵元素平方和的平方根。二次型惩罚在优化中压小权重、降低模型灵活度从而抑制过拟合；$\lambda$ 太大权重全被压到零附近、什么都学不到，太小又回到过拟合，必须调参。偏置项不参与正则——可以想想为什么（提示：偏置只平移决策边界，不放大输入）。L1 正则（绝对值求和）会带来参数稀疏，实践中用得较少。dropout 是另一件武器：训练时每个前向/反向中以概率 $1 - p$ 随机把每层一部分神经元置零（反向只穿过幸存者），测试时用全网络——直观上相当于同时训练指数多个小网络再对预测取平均；一个关键细节是训练与测试的期望输出要一致，测试时需按保持概率对输出做缩放。

初始化同样要讲究：全部置零会让所有神经元对称、学不动；「围绕零的小随机数」是能用的起点，而 Xavier 初始化（Glorot & Bengio 2010）给出更精细的方案——按该矩阵的扇入（fan-in，输入单元数 $n^{(l)}$）与扇出（fan-out，输出单元数 $n^{(l+1)}$）从均匀分布采样，偏置置零：

$$W \sim U\left[-\sqrt{\frac{6}{n^{(l)} + n^{(l+1)}}},\ \sqrt{\frac{6}{n^{(l)} + n^{(l+1)}}}\right]$$

目标是让各层激活的方差与回传梯度的方差大致守恒——初始化不当时，梯度方差（信息的代理）会随反向逐层衰减。对上一节 $W \in \mathbb{R}^{8 \times 20}$ 的例子，采样边界是 $\pm\sqrt{6/28} \approx \pm 0.463$。数据预处理的三件套顺带一提：减均值（只用训练集统计量、训练/验证/测试三集都减）、按标准差归一化（让各特征量级相当）、白化（用 SVD 去相关并把方差归一，较少使用）。

学习率 $\alpha$ 决定参数每步走多远：太大会过冲、损失发散（非凸模型上后果不可预测），太小收敛慢或陷进局部极小，是要调的超参数。训练贵在迭代次数多，于是有一族改进：按扇入缩放学习率（Collobert 的做法，乘 $1/\sqrt{\text{fan-in}}$）；退火（annealing）——每 $n$ 步把学习率乘一个衰减因子、指数衰减 $\alpha(t) = \alpha_0 e^{-kt}$、或 $\alpha(t) = \alpha_0 \tau / \max(t, \tau)$（$\alpha_0$ 初始学习率、$\tau$ 开始衰减的时间）；以及动量（momentum）——借物理里的速度概念，把历史更新累进当前步：

```python
# Standard momentum update on parameters x
v = mu * v - alpha * grad_x
x += v
```

再往前是自适应优化器。AdaGrad 在 SGD 基础上让每个参数拥有自己的学习率：历史梯度稀少的参数步子更大，形式上 $\theta_{t,i} = \theta_{t-1,i} - \frac{\alpha}{\sqrt{\sum_{\tau=1}^{t} g_{\tau,i}^2}}\, g_{t,i}$，其中 $g_{t,i} = \partial J_t / \partial \theta_{t,i}$——历史梯度均方根越小，学习率越大。RMSProp 把「历史平方和」换成滑动平均，更新不再单调变小；Adam 再在 RMSProp 上加动量式的一阶、二阶矩估计，是如今的常用默认：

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

## 总结

本讲的要点：

- 大多数 NLP 任务是分类：词向量（窗口拼接 $x_{\text{window}} \in \mathbb{R}^{(2c+1)d}$）→ 线性层 → softmax，交叉熵损失加 L2 正则；词向量可随任务重训，但小训练集有把测试词拉错的风险。
- 神经元 = 线性变换加非线性挤压；纯线性多层仍是线性（$W_1 W_2 x = Wx$），非线性让网络逼近任意函数；维度算例：4 维词向量 × 5 词窗口 → $x \in \mathbb{R}^{20}$、$W \in \mathbb{R}^{8 \times 20}$、$s \in \mathbb{R}$。
- 反向传播 = 沿计算图递归用链式法则：下游梯度 = 上游 × 本地；加法门分发、最大门路由、乘法门交换；外向分支的梯度相加；一次反向算出全部梯度、沿途缓存 $\delta$。
- 形状约定：梯度与参数同形；$\partial J/\partial W = \delta x^{\top}$（外积）、偏置梯度就是 $\delta$、误差递归 $\delta^{(k)} = f'(z^{(k)}) \circ (W^{(k)\top} \delta^{(k+1)})$。
- 数值梯度检查用中心差分（误差 $O(e^2)$），只用来验证解析梯度；激活函数深层网络首选 ReLU；初始化用 Xavier；优化器从 SGD+动量到 AdaGrad、RMSProp、Adam。

## 延伸阅读

- CS224n 官方矩阵微积分补充笔记：[gradient-notes.pdf](https://web.stanford.edu/class/archive/cs/cs224n/cs224n.1234/readings/gradient-notes.pdf)（手推矩阵梯度的完整推导，本页矩阵微积分一节的展开版）。
- Karpathy：[Yes you should understand backprop](https://medium.com/@karpathy/yes-you-should-understand-backprop-e2f06eab496b)（官方大纲指定阅读，讲为什么框架替你求导了还要懂细节）。
- Glorot & Bengio：[Understanding the difficulty of training deep feedforward neural networks](http://proceedings.mlr.press/v9/glorot10a/glorot10a.pdf)（Xavier 初始化的出处）。
- Srivastava et al.：[Dropout: A Simple Way to Prevent Neural Networks from Overfitting](https://jmlr.org/papers/v15/srivastava14a.html)。
- 官方 Note 3 还讨论了词向量歧义处理与 RNN 语言模型的引入，本页未展开，可直接读原文。
