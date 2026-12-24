> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自斯坦福 CS231n 官方课程讲义（cs231n.github.io，课程组维护；作者 Andrej Karpathy、Justin Johnson、李飞飞等），由抓取脚本自官方仓库原样获取、未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。网站与讲义 © 斯坦福 CS231n 课程组，MIT 许可；原文见 cs231n.github.io，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。

- [动机](#motivation)
- [通用注意力层](#attention)
    - [操作](#operations)
- [自注意力](#self)
    - [掩码自注意力层](#masked)
    - [多头自注意力层](#multihead)
- [总结](#summary)
- [额外参考文献](#resources)

## 注意力

在前面的章节中，我们讨论了现代深度学习的一些基本主力模型，例如卷积神经网络和循环神经网络。本节将专门介绍另一种层——注意力层——它构成了现代计算机视觉和 NLP 应用的新基本构件。

<a name='motivation'></a>

### 动机

为了引出注意力层，让我们看一个示例应用——图像描述，并看看在那里使用普通 CNN 和 RNN 会有什么问题。

下图展示了在给定图像上应用此类网络以生成描述的流程。它首先使用预训练的 CNN 特征提取器对图像进行总结，得到一个图像特征向量 $c = h_0$。然后应用循环网络在每一步反复生成词元。经过五个时间步后，图像描述模型得到句子：“surfer riding on wave”。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/captioning.png" width="80%">
</div>

这里的问题是什么？请注意，模型完全依赖上下文向量 $c$ 来生成说明文字——它想说的关于图像的一切都必须压缩在这个向量中。如果我们想非常具体地描述图像的每一个细微细节，例如冲浪者衬衫的颜色、海浪的朝向，那该怎么办？显然，有限长度的向量无法编码所有这类可能性，尤其是当期望的词元数量达到数百或数千的量级时。

注意力层的核心思想借鉴了人类的视觉注意力系统：当我们这样的人面对一个视觉场景并试图理解该场景的某个特定区域时，我们会把目光集中在该区域。注意力层模拟这一过程，并在生成描述图像的词语时 *关注* 图像的不同部分。

在引入注意力之后，展示图像说明流水线的类似示意图如下。主要区别是什么？我们加入了两个额外的矩阵：一个用于 *对齐分数*，另一个用于 *注意力*；并在不同步骤拥有 *不同的上下文向量* $c_i$。在每一步，模型使用多层感知机来处理当前隐藏向量 $h_i$ 和输入图像特征，生成形状为 $H \times W$ 的对齐分数矩阵。这个分数矩阵随后被送入 softmax 层，转换为权重之和为一的注意力矩阵。注意力矩阵中的权重接下来与图像特征逐元素相乘，使模型能够以不同方式关注图像的区域。整个过程是可微的，并使模型能够选择自己的注意力权重。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/captioning-attention.png" width="60%">
</div>

<a name='attention'></a>

### 通用注意力层

上一节详细介绍了注意力层在图像说明中的应用，接下来我们将给出注意力层更通用、更具原则性的表述，使其脱离图像说明和循环网络的语境。在一般设置下，注意力层是一个具有输入向量和输出向量以及五个主要操作的层。下面的示意图展示了这些内容。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/attention.png" width="70%">
  <div class="figcaption">左：通用注意力层。右：自注意力层。</div>
</div>

如图所示，注意力层的输入包含输入向量 $X$ 和查询向量 $Q$。输入向量，
$X$，形状为 $N \times D_x$，而查询向量 $Q$ 的形状为 $M \times D_k$。在图像
描述示例中，输入向量是图像特征，而查询向量是循环
网络的隐藏状态。注意力层的输出是向量 $Y$，其形状为 $M \times D_k$，位于顶部。

注意力操作的主体部分在中间以彩色网格展示，并包含两大类
操作：线性键值映射；以及我们之前在图像描述示例中看到的对齐与关注操作。

<a name='operations'></a>

#### 操作

**线性键变换和值变换。** 这些操作是线性变换，将输入向量 $X$ 转换为两组替代向量：

- 键向量 $K$：这些向量通过线性方程 $K = X W_k$ 获得，其中 $W_k$ 是
  形状为 $D_x \times D_k$ 的可学习权重矩阵，将输入向量维度 $D_x$ 转换为键
  维度 $D_k$。所得的键与查询向量具有相同的维度，以便进行对齐。
- 值向量 $V$：类似地，推导这些向量的方程是线性规则 $V = X W_v$，
  其中 $W_v$ 的形状为 $D_x \times D_v$。值向量与输出向量具有相同的维度。

通过在输入之上应用这些全连接层，注意力模型获得了额外的表达能力。

**对齐。** 注意力层的核心是两个基本操作：对齐和注意力。在对齐
步骤中，虽然可以使用更复杂的函数，但实践者通常选择向量之间的简单函数：键向量与查询向量之间的成对
点积。

此外，对于维度更大的向量，点积中会有更多项相乘并求和，这通常意味着更大的方差。模长更大的向量会为最终的 softmax 计算贡献更多权重，而许多项通常只获得较低的注意力。为解决这个问题，通常会引入一个缩放因子，即
$\sqrt{D_x}$ 的倒数，以减小对齐分数。这种缩放过程会减弱大模长项的影响，从而使得到的注意力权重分布更分散。对齐计算可以总结为以下公式：

$$ e_{i,j} = \frac{q_j \cdot x_i}{\sqrt{D_x}} $$

**注意力。** 注意力矩阵是通过对对齐矩阵按列应用 softmax 函数得到的。

$$ \mathbf{a} = \text{softmax}(\mathbf{e}) $$

输出向量最终通过注意力矩阵与输入向量相乘计算得到：

$$ y_j = \sum_{i} a_{i,j} x_i $$

<a name='self'></a>

### 自注意力

虽然我们在上面解释了通用的注意力层，但自注意力层指的是这样一种特殊情况：与键向量和值向量类似，查询向量 $Q$ 也表示为输入向量的线性变换：
$Q = X W_q$ 其中 $W_q$ 的形状为 $D_x \times D_k$。通过将查询向量表示为输入的线性函数，注意力层是自包含的。这一点在上图右侧进行了说明。

**排列不变性。** 值得注意的是，自注意力层对输入向量的顺序不变：如果我们对输入向量施加一个排列，输出将以完全相同的方式被排列。下图对此进行了说明。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/permutation.png" width="55%">
  <div class="figcaption">自注意力层的排列不变性。</div>
</div>

**位置编码。** 虽然自注意力层对输入的顺序不敏感，但实际应用通常需要某种顺序概念。例如，在自然语言序列中，单词的相对顺序常常在区分整个句子的含义方面起着关键作用。这就有必要将位置编码组件纳入自注意力模块，以使模型能够确定其输入的位置。该组件需要满足若干要求：

- 位置编码在每个时间步都应当是*唯一的*。
- 任意两个连续编码之间的*距离*应当相同。
- 位置编码函数应当能够泛化到任意*长*序列。
- 该函数应当是*确定性的*。

虽然存在许多满足上述标准的函数，但一种常用方法使用正弦和余弦值的混合。具体而言，编码函数如下所示：

$$
p(t) = [\sin(w_1 \cdot t), \cos(w_1 \cdot t), \sin(w_2 \cdot t), \cos(w_2 \cdot t), \cdots, \sin(w_{d/2} \cdot t), \cos(w_{d/2} \cdot t)]
$$

其中频率 $w_k = \frac{1}{10000^{2k/d}}$。这个函数编码了什么？下图是对同一现象在二进制域中的
直观解释：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/position-binary.png" width="50%">
</div>

频率 $w_k$ 是变化的，用于表示输入的相对位置，其思路与二进制情形中的 0 和
1 类似。在实践中，位置编码组件会将额外信息拼接到输入
向量上，然后再将它们传入自注意力模块：

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/position.png" width="15%">
</div>

**一般注意力与自注意力的比较**。一般注意力层可以访问三组
向量：键、值和查询向量。相比之下，自注意力层完全是自封闭的，而是
将这三组向量参数化为输入的线性函数。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/comparison.png" width="60%">
</div>

<a name='masked'></a>

#### 掩码自注意力层

虽然位置编码层整合了一些位置信息，但在更关键的应用中，可能
有必要向模型注入更清晰的相对输入顺序概念，并防止它*前瞻*到
未来向量。为此，创建了*掩码*自注意力层：它显式地将对齐矩阵的下三角部分
设置为负无穷值，以便在模型处理较早向量时忽略相应的未来向量。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/masked.png" width="30%">
</div>

<a name='multihead'></a>

#### 多头自注意力层

增加模型表达能力的另一种可能性是利用 *多头* 注意力的概念。多头注意力不是使用单个自注意力层，而是利用多个并行的注意力层。在某些情况下，为了保持总计算量，键和值的维度 $D_k, D_v$ 可以相应减小。使用多个注意力头的好处是让模型能够关注输入向量的不同方面。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/multihead.png" width="60%">
</div>

<a name='summary'></a>

### 总结

总结本节，

- 我们介绍并引入了一个在深度学习中很受欢迎的新层，即 **注意力** 层。
- 我们介绍了它的一般形式，并特别研究了 **对齐与关注** 操作的细节。
- 然后我们专门讨论了 **自注意力** 层的情况。
- 我们了解到自注意力层对输入向量具有 **排列不变性**。
- 为了保留一些位置信息，自注意力层使用 **位置编码** 函数。
- 此外，我们还研究了原始自注意力层的两种扩展：**掩码** 注意力层和
  **多头** 注意力。前者阻止模型向前看，后者则用于
  增加其表达能力。

<a name='resources'></a>

### 附加资源

- [Show, Attend and Tell: Neural Image Caption Generation with Visual Attention](http://proceedings.mlr.press/v37/xuc15.pdf)
  展示了注意力层在图像描述生成中的应用。
- [Women also Snowboard: Overcoming Bias in Captioning Models](https://arxiv.org/pdf/1803.09797.pdf) 利用
  注意力层检测图像描述模型中的性别偏见。
- [Neural Machine Translation by Jointly Learning to Align and Translate](https://arxiv.org/pdf/1409.0473.pdf) 将
  注意力应用于自然语言翻译。
- [Attention is All You Need](https://arxiv.org/pdf/1706.03762.pdf) 是基于注意力的
  Transformer 的开创性论文，席卷了视觉和 NLP 社区。