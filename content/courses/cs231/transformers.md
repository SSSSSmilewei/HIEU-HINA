> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自斯坦福 CS231n 官方课程讲义（cs231n.github.io，课程组维护；作者 Andrej Karpathy、Justin Johnson、李飞飞等），由抓取脚本自官方仓库原样获取、未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。网站与讲义 © 斯坦福 CS231n 课程组，MIT 许可；原文见 cs231n.github.io，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。

- [Transformer 概述](#overview)
- [为什么使用 Transformer？](#why)
- [多头注意力](#multihead)
- [多头注意力技巧](#tips)
- [Transformer 步骤：编码器-解码器](#steps)

<a name='overview'></a>

### Transformer 概述

在 ["Attention Is All You Need"](https://arxiv.org/abs/1706.03762) 中，Vaswani 等人提出了 Transformer，它引入了并行性，并使模型能够学习长距离依赖——从而帮助解决 RNN 的两个关键问题：训练速度慢以及难以编码长距离依赖。Transformer 具有高度可扩展性和高度并行性，因此可以实现更快的训练、更大的模型，并在视觉和语言任务上取得更好的性能。Transformer 正开始取代 RNN 和 LSTM，并且可能很快也会取代卷积。

<a name='why'></a>

### 为什么使用 Transformer？

- Transformer 非常适合处理长输入序列，因为注意力计算会查看所有输入。相比之下，RNN 难以编码长距离依赖。LSTM 通过使用输入门、输出门和遗忘门，在捕获长距离依赖方面要好得多。
- Transformer 可以处理无序集合，或通过位置编码处理有序序列（使用位置编码为集合添加顺序）。相比之下，RNN/LSTM 期望输入是有序序列。
- Transformer 使用并行计算，所有输入的对齐和注意力分数都可以并行计算。相比之下，RNN/LSTM 使用顺序计算，因为当前时间步的隐藏状态只能在前面的状态计算完成后才能计算，这使它们训练起来通常很慢。

<a name='multihead'></a>

### 多头注意力

让我们回顾注意力单元中的概念，以帮助我们理解 Transformer。
<br>

- **点积注意力：**

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/dotproduct.png" width="80%">
  <div class="figcaption">点积注意力</div>
</div>
<br>
给定查询 q (D,)、值向量 {v_1,...,v_n}，其中 v_i (D,)、键向量 {k_1,...,k_n}，其中 k_i (D,)、注意力权重 a_i，以及输出 c (D,)。
输出是值向量的加权平均。

- **自注意力：** 我们从输入中推导值、键和查询

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/vkq.png" width="80%">
  <div class="figcaption">值、键和查询</div>
</div>
<br>
结合上述两者，我们现在可以为 Transformer 实现多头缩放点积注意力。

- **多头缩放点积注意力：** 我们为每个头 i 学习一个参数矩阵 V_i, K_i, Q_i (DxD)，这
  增加了模型关注输入不同部分的表达能力。我们对之前描述的点积注意力应用缩放项 (1/sqrt(d/h))，以
  减少大幅值向量的影响。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/softmax.png" width="80%">
  <div class="figcaption">多头缩放点积注意力</div>
</div>
<br>
然后我们可以应用 dropout，生成注意力层的输出，最后对注意力操作的输出添加线性变换，这使模型能够学习头之间的关系，从而提高模型的表达能力。

<a name='tips'></a>

### 带中间维度的多头注意力分步解析

多头注意力中涉及很多操作，因此希望这张图能进一步说明
中间步骤，以及每一步之后维度如何变化！

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/multiheadgraph.PNG" width="80%">
  <div class="figcaption">带中间维度的多头注意力分步解析</div>
</div>

### 关于 Permute 和 Reshape 的几点提示：

为了创建多个头，我们将嵌入维度除以头数，并使用 Reshape（例如：Reshape
允许我们从形状 (N x S x D) 变为 (N x S x H x D//H)）。需要注意的是，Reshape 不会改变
数据的顺序。它只是取原始数据，并将其“重塑”为你提供的维度。我们使用
Permute（或可以使用 Transpose）来重新排列数据的维度顺序（例如：Permute 允许我们将
维度从 (N x S x H x D//H) 重新排列为 (N x H x S x D//H)）。注意为什么在最终 MatMul 操作之后、进行 Reshape
之前需要使用 Permute。我们当前的张量形状为 (N x H x S x D//H)，但为了将其重塑为
(N x S x D)，我们需要首先确保 H 和 D//H 维度彼此相邻，因为 reshape
不会改变数据的顺序。因此，我们首先使用 Permute 将维度从 (N x H x S x
D//H) 重新排列为 (N x S x H x D//H)，然后可以使用 reshape 得到形状为  (N x S x D)。

<a name='steps'></a>

### Transformer 步骤：编码器-解码器

### 编码器块

编码器块的作用是将所有图像特征（其中空间特征使用
预训练 CNN 提取）编码为一组上下文向量。输出的上下文向量是输入序列
在高维空间中的表示。我们将编码器定义为 c = T_W(z)，其中 z 是空间 CNN 特征，T_w(.) 是
Transformer 编码器。在“Attention Is All You Need”论文中，使用了一个由 N 个编码器块（N
= 6, D = 512）组成的 Transformer 编码器块。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/encoder.png" width="80%">
  <div class="figcaption">编码器块</div>
</div>
<br>

让我们逐步了解编码器块的步骤！

- 我们首先接收一组输入向量 X（其中每个输入向量例如表示一个单词）
- 然后，我们向输入向量添加位置编码。
- 我们将经过位置编码的向量传入 **多头自注意力层**（其中每个向量关注
  所有其他向量）。该层的输出为我们提供一组上下文向量。
- 在多头自注意力层之后有一个残差连接，它允许我们在不需要时绕过注意力层。
- 然后，我们对输出应用层归一化，以对每个单独的向量进行归一化。
- 然后，我们分别对每个向量应用 MLP。
- 然后，我们还有另一个残差连接。
- 最后对输出进行一次层归一化。
- 最后输出上下文向量集合 C！

### 解码器块

解码器块接收编码器块输出的上下文向量集合 C 和输入向量集合 X，并
输出一组向量 Y，该组向量定义了输出序列。我们将解码器定义为 y_t = T_S(y_{0:t-1},c)，其中 T_D(.) 是 Transformer 解码器。在“Attention Is All You Need”论文中，使用了一个由 N 个解码器
块（N = 6, D = 512）组成的 Transformer 解码器块。

<div class="fig figcenter fighighlight">
  <img src="https://cs231n.github.io/assets/att/decoder.png" width="80%">
  <div class="figcaption">解码器块</div>
</div>
<br>

让我们逐步了解解码器块的步骤！

- 我们接收输入向量集合 X 和上下文向量集合 C（由编码器块输出）
- 然后，我们向输入向量 X 添加位置编码。
- 我们将经过位置编码的向量传入**掩码多头自注意力层**。掩码确保我们只关注先前的输入。
- 在这一层之后有一个残差连接，它允许我们在不需要时绕过注意力层。
- 然后，我们对输出应用层归一化，它对每个单独向量进行归一化。
- 接着，我们将输出传入另一个**多头注意力层**，该层接收由编码器块输出的上下文向量以及层归一化的输出。在这一步中，Key 来自上下文向量集合 C，Value 来自上下文向量集合 C，Query 来自层归一化步骤的输出。
- 然后我们有另一个残差连接。
- 应用另一个层归一化。
- 对每个向量单独应用 MLP。
- 另一个残差连接
- 最后的层归一化
- 最后，我们将输出传入一个全连接层，它产生最终输出向量集合 Y，即输出序列。

### 关于层归一化和 MLP 的补充说明

**层归一化：** 如编码器和解码器块实现中所见，我们在编码器块和解码器块中的残差连接之后使用层归一化。回顾一下，在层归一化中，我们沿特征维度进行归一化（因此我们是在图像特征上应用 LayerNorm）。在这些位置使用层归一化有助于我们防止梯度消失或梯度爆炸问题，帮助稳定网络，并可以减少训练时间。

**MLP：** 编码器和解码器块都包含逐位置的全连接前馈网络，这些网络“分别且相同地应用于每个位置”（Vaswani 等）。线性变换在不同层使用不同的参数。FFN(x) = max(0, xW_1 + b_1)W_2 + b_2。此外，自注意力层和逐点前馈层的组合降低了卷积层所需的复杂度。

### 附加资源

与实现相关的附加资源：

- ["Attention Is All You Need"](https://arxiv.org/abs/1706.03762)