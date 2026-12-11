> 本页讲义由海纳协会依据吴恩达《机器学习专项》第二门课第二周（Neural network training / Multiclass classification / Additional layers）的官方课程内容编写：课程 © DeepLearning.AI & Stanford Online（Coursera），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P 见本条目链接。公式与代码和官方课程一致，如有出入以官方为准。

## 训练细节：激活函数、多分类 Softmax 与 Adam 优化器

上一讲把网络「搭」了出来，这一讲解决怎么「训」。官方把训练拆成固定的四步循环，再补上三块拼图：隐藏层的激活函数、多分类输出层（Softmax）与 Adam 优化器。凑齐之后，你就能独立训练一个多分类网络。

### 训练的四步循环

无论框架还是手写，训练都在重复同样的四步：

- **前向传播**：从输入 $x$ 逐层计算激活 $a^{[l]} = g(W^{[l]} a^{[l-1]} + b^{[l]})$，得到本批预测。
- **计算损失**：把预测与标签代入损失函数（分类交叉熵、回归平方误差），得到「有多差」的数。
- **反向传播**：从输出层往回逐层求导，得到损失对每个参数的梯度。
- **更新参数**：按 $w \leftarrow w - \alpha\,\partial J/\partial w$ 挪一小步，回到第一步，直到损失不再下降。

框架里 `compile` 指定损失与优化器、`fit` 跑循环。作业 3 前两题要求你绕开框架，用纯 Python 把前向与反向亲手写一遍。

### 激活函数：隐藏层与输出层分开选

隐藏层的默认答案是 ReLU。sigmoid 两端饱和——导数 $g(z)(1-g(z))$ 最大不过 $0.25$，$z$ 稍偏就几乎为 0——网络一深，梯度层层打折（梯度消失）。ReLU 正区间导数恒为 $1$、不饱和，计算只要一次比较：

$$
\mathrm{sigmoid}(z) = \frac{1}{1 + e^{-z}}, \qquad \mathrm{ReLU}(z) = \max(0, z)
$$

输出层则是「任务说了算」，没有统一默认：

- **二分类（是/否）**：1 个单元，用 sigmoid，输出一个概率。
- **多分类（$C \ge 3$ 类）**：$C$ 个单元，用 softmax，输出一整条概率分布（练手题 nt-q4）。
- **回归（连续值）**：1 个单元，不加激活（线性输出），取值不受限。

### Softmax 输出层与交叉熵

二分类只要一个概率；多分类需要 $C$ 个输出且加起来为 1。softmax 把得分 $z_i$ 归一化成概率分布：

$$
a_i = \frac{e^{z_i}}{\sum_{j=1}^{C} e^{z_j}}, \qquad i = 1, \dots, C, \qquad \sum_{i=1}^{C} a_i = 1
$$

直接照公式实现有个隐患：$z$ 稍大（如 600）$e^{z}$ 就上溢成 inf。工程写法先减最大得分再取指数——分子分母同乘 $e^{-\max z}$，数学上完全等价，指数参数非正（练手题 nt-q3）。

多分类用交叉熵损失，只取真实类那一项；它对得分 $z_i$ 的梯度有极简形式：

$$
L = -\log a_y, \qquad \frac{\partial L}{\partial z_i} = a_i - \mathbb{1}[i = y]
$$

softmax 与交叉熵一起求导时，激活函数自身的导数项恰好抵消，剩下「预测概率减 one-hot」：真实类减 1、其余原样（常把概率记作 $p$）。梯度各分量之和恒为 0，可自查。计算流程的伪代码如下：

```text
# conceptual steps for stable softmax, cross-entropy, and logit gradient
stable_softmax(z):
    m  <-  max_j z_j                      # shift by max so exp() never overflows
    e  <-  [ exp(z_j - m)  for j = 1..C ]
    p  <-  [ e_j / sum(e)  for j = 1..C ]
    return p

cross_entropy_and_grad(p, y):
    loss   <-  -log( p[y] )               # only the true class enters the loss
    grad_i <-  p[i] - (1 if i == y else 0)
    return loss, grad                     # sum(grad) == 0 always
```

### 一个数值例子

拿 $z = (3, 1)$、真实类 $y = 0$ 手算一遍：先减去最大值 $3$ 得 $(0, -2)$，指数项为 $e^{0} = 1$ 与 $e^{-2} \approx 0.1353$，分母合计 $1.1353$，所以 $a_0 = 0.8808$、$a_1 = 0.1192$；交叉熵损失 $-\log 0.8808 \approx 0.1269$；对 logit 的梯度为 $(0.8808 - 1,\ 0.1192) = (-0.1192,\ 0.1192)$，两分量之和恰好为 0。作业 3 第 3 题按此公式判题（浮点容差 $10^{-6}$）。

### Adam：一阶动量定向、二阶动量定步长

梯度下降对每个参数用同一个 $\alpha$，但不同参数需要不同步长，很难一次选对。Adam 给每个参数维护两个随时间平滑的动量：

$$
v \leftarrow \beta_1 v + (1 - \beta_1)\frac{\partial J}{\partial w}, \qquad s \leftarrow \beta_2 s + (1 - \beta_2)\left(\frac{\partial J}{\partial w}\right)^{2}
$$

一阶动量 $v$（近期梯度的加权平均）定**方向**——震荡分量互相抵消，像下坡的惯性；二阶动量 $s$（近期梯度平方的加权平均）定**步长**——梯度大的参数步子变小、小的放大。两个动量从 0 起步、初期被低估，更新时要做偏置修正：

$$
w \leftarrow w - \alpha\,\frac{v / (1 - \beta_1^{t})}{\sqrt{s / (1 - \beta_2^{t})} + \varepsilon}
$$

官方默认 $\beta_1 = 0.9$、$\beta_2 = 0.999$、$\varepsilon$ 取极小值；$\alpha$ 从 $10^{-3}$ 起步对很多问题都能工作（练手题 nt-q2）。Adam 对学习率不挑，但「不挑」不等于「不用调」，收敛慢时仍按数量级上下试。

### 常见坑

- **softmax 不减最大值**：得分稍大就上溢成 inf、损失 NaN；先减 max 是零成本保险，数学上等价。
- **输出层激活选错**：二分类配线性输出、多分类只放一个单元、回归套 softmax——输出层、损失函数、任务三者必须配套。
- **隐藏层整层 sigmoid**：两端饱和、导数最大只有 $0.25$，深层网络梯度迅速消失；隐藏层默认 ReLU。
- **把 Adam 当万能药**：它降低了对学习率的敏感度，但从不调整 $\alpha$ 依旧会卡收敛；$10^{-3}$ 是起点不是终点。
- **手推梯度多乘一项**：softmax 配交叉熵，logit 梯度就是「预测减 one-hot」；再乘 $a_i(1-a_i)$ 之类就错了。

### 动手与自查

到作业台完成[作业 3「前向传播、反向传播与 Softmax」](/workspace/ml/a3-neural-networks)的 3 道题：两层网络前向传播、反向传播梯度、稳定 Softmax 与交叉熵梯度。本条目的练手题检查激活函数选型、softmax 数值稳定性与 Adam；做完再看[讲义 6：模型评估](/courses/ml/learn/model-evaluation)，用没见过的数据检验训练成果。
