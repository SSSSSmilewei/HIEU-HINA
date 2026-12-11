> 本页是海纳协会依据 CMU 10-414/714 Deep Learning Systems（dlsyscourse.org，Zico Kolter 与 Tianqi Chen）的官方幻灯片、讲义与 Needle 作业框架整理编写的中文学习笔记，不是官方课程材料；英文对照为机器辅助翻译，如有出入以中文为准。课程资料版权归原作者所有，站内版本仅供本校师生内部非商业学习交流使用，不得对外转载。

## 本讲概览

第 18–19 讲用循环网络（Recurrent Neural Network，RNN）处理变长序列：把网络沿时间展开，用同一组权重逐步消化每个词。这个设计有两个与生俱来的系统缺陷。其一是串行：第 $t$ 步依赖第 $t-1$ 步的隐藏状态，前一步不算完、后一步无法开始，序列维上没有任何并行可言，GPU 的海量线程只能在每个时间步内部小打小闹。其二是路径太长：信息从第 1 个词传到第 $T$ 个词要穿过 $T$ 次循环权重，梯度沿原路回传也要连乘 $T$ 次，谱半径稍有不当就爆炸或消失——上一页（官方第 18–19 讲）讲过的门控结构治得了消失，治不了串行。

第 20–21 讲（本页将两讲合并）给出的答案干脆利落：把循环结构整个扔掉。Transformer 完全不递归，它把「一个词如何从其他词那里收集信息」本身做成一个可微分的算子，即注意力（Attention）。整个模型由注意力、逐位置前馈网络、残差连接与层归一化堆叠而成，序列维处处并行，任意两个词之间只隔一次注意力。

本讲路线：先从「软寻址」的视角建立注意力的数学定义，推导缩放点积注意力（Scaled Dot-Product Attention）公式，并用方差论证讲清分母里的 $\sqrt{d_k}$ 是从哪里来的；随后用一个只有 2 个 token、$d_k = 2$ 的算例把整个前向手算到底。接着讨论自注意力（Self-Attention）的复杂度账单、与 RNN 的逐项对比、多头注意力（Multi-Head Attention）与位置编码（Positional Encoding）。然后把残差、层归一化（Layer Normalization，LayerNorm）的排布与因果掩码拼成完整的 Transformer 块。最后回到 Needle/HW4：形状全表、单头注意力的 Python 前向实现，以及官方第 21 讲 notebook 在 Needle 里搭建完整 Transformer 的结构。

## 注意力机制：把「查字典」变成可微算子

### 查询、键、值：一次软寻址

普通字典的检索是硬性的：一个查询（query）要么精确命中一个键（key）、取回对应的值（value），要么一无所获。「是否命中」是个不可导的开关，没法放进神经网络。注意力做的事，是把这次检索松弛（relax）成可微分的加权平均：查询不必精确匹配任何键，而是与每个键算一个相似度分数；分数经 softmax 归一化成一组和为 1 的权重；最后把所有值按权重加权求和。全程没有分支、没有不可导的操作，可以直接参与反向传播（Backpropagation）——这是注意力能够被端到端训练的根本原因。历史上最早把它用在神经机器翻译里的做法，正是让解码器在每一步生成时对源句做一次这样的软检索，替换掉 RNN 把整句压成一个向量的「硬压缩」。

设一个查询向量 $q \in \mathbb{R}^{d_k}$，序列里有 $T$ 个键 $k_1, \ldots, k_T \in \mathbb{R}^{d_k}$ 与对应的值 $v_1, \ldots, v_T \in \mathbb{R}^{d_v}$（$d_v$ 可以不等于 $d_k$）。三步走：先对每个键打分，再归一化成权重，最后加权求和。

$$e_j = q \cdot k_j$$

$$\alpha_j = \frac{\exp(e_j)}{\sum_{j'=1}^{T} \exp(e_{j'})}$$

$$\mathrm{Attn}(q, K, V) = \sum_{j=1}^{T} \alpha_j v_j$$

打分函数并不唯一，文献里出现过用小网络打分的加性注意力（Additive Attention）、双线性形式 $q^\top W k$ 等，但点积有一个压倒性的工程优势：把 $T$ 个查询排成矩阵 $Q \in \mathbb{R}^{T \times d_k}$、$T$ 个键排成 $K \in \mathbb{R}^{T \times d_k}$ 后，全部 $T \times T$ 个分数由一次矩阵乘 $QK^\top$ 一次算完，形状正好落在硬件最擅长的通用矩阵乘（GEMM）上；加性注意力那种逐对过网络的做法无法这样批量。因此现代实现几乎清一色用点积，并加上缩放因子：

$$\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right)V$$

这就是缩放点积注意力（Scaled Dot-Product Attention），也是 Transformer 唯一使用的注意力形式。softmax 沿矩阵的行做：第 $t$ 行是第 $t$ 个查询对全部键的权重分布。分母里的 $\sqrt{d_k}$ 是本讲最重要的细节，值得单开一节。

### 为什么要除以 $\sqrt{d_k}$：方差论证

假设 $q$ 与 $k$ 的各分量相互独立、零均值、单位方差——初始化良好的网络在训练初期大体满足这个假设。考察点积 $q \cdot k = \sum_{i=1}^{d_k} q_i k_i$。由独立性与零均值，每个乘积项的期望为零，方差为 $\mathrm{Var}(q_i k_i) = E[q_i^2]\,E[k_i^2] = 1$；各乘积项之间也相互独立，于是点积的方差按维数累加：

$$\mathrm{Var}\!\left(\sum_{i=1}^{d_k} q_i k_i\right) = \sum_{i=1}^{d_k} \mathrm{Var}(q_i k_i) = \sum_{i=1}^{d_k} E[q_i^2]\,E[k_i^2] = d_k$$

也就是说，点积的标准差是 $\sqrt{d_k}$：维度越大，分数天然越「散」。当 $d_k = 512$ 时标准差约 $22.6$。把两个相差一个标准差的分数（例如 $0$ 与 $22.6$）送进 softmax：

$$\mathrm{softmax}(0,\ 22.6)_2 = \frac{e^{22.6}}{1 + e^{22.6}} \approx 1 - 1.49 \times 10^{-10}$$

得到的几乎是 one-hot 向量。这在推理时未必是坏事，在训练时是灾难：softmax 输出接近 one-hot 时，权重对分数的雅可比 $\partial \alpha_j / \partial e_i = \alpha_j(\delta_{ij} - \alpha_i)$ 的每一项都要么乘着趋于零的 $\alpha_j$、要么乘着趋于零的括号差，整体趋近零矩阵——梯度从注意力这一层断掉，分数再也分不出好坏，训练就卡死了。除以 $\sqrt{d_k}$ 恰好把方差重新拉回 1：

$$\mathrm{Var}\!\left(\frac{q \cdot k}{\sqrt{d_k}}\right) = 1$$

分数落回 softmax 的敏感区，梯度畅通。经实测验证：取 2000 组 $d_k = 512$、分量独立标准正态的 $q, k$，点积样本方差约 515，与理论值 512 一致（采样误差）。即便按现代模型常见的每头维度 $d_k = 64$ 计，不缩放时分数标准差也有 8：两个相差 8 的分数经 softmax 后权重为 $0.99966$ 与 $0.00034$，已经相当尖锐；缩放后同样的分数差除以 8 变成 1，权重回落到 $0.731$ 与 $0.269$，梯度随之恢复。

### 走算例：2 个 token 的注意力前向

把公式落到一个最小的数值例子里：$T = 2$ 个 token，$d_k = d_v = 2$。为了给数字一点含义，把特征维 1 想象成「词性」维、特征维 2 想象成「语义」维。设三个矩阵为

$$Q = \begin{pmatrix} 2 & 0 \\ 0 & 2 \end{pmatrix},\qquad K = \begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix},\qquad V = \begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix}$$

读法：token 1 的键声明「我在词性维上有值」，token 2 的键声明「我在语义维上有值」；token 1 的查询去找词性，token 2 的查询去找语义。下面的每一步都经 Python 实算复核，本节末尾的实现代码可以直接复现这组数字。

第一步，算分数矩阵 $S = QK^\top$，即所有「查询对键」的点积：

$$S = QK^\top = \begin{pmatrix} 2 & 0 \\ 0 & 2 \end{pmatrix}$$

第二步，除以 $\sqrt{d_k} = \sqrt{2} \approx 1.4142$：

$$\frac{S}{\sqrt{2}} = \begin{pmatrix} 1.4142 & 0 \\ 0 & 1.4142 \end{pmatrix}$$

第三步，逐行 softmax。以第一行为例：$e^{1.4142} = 4.1133$，$e^{0} = 1$，分母 $5.1133$，得权重 $4.1133 / 5.1133 = 0.8044$ 与 $1 / 5.1133 = 0.1956$；第二行同理对称：

$$A = \mathrm{softmax}\!\left(\frac{S}{\sqrt{2}}\right) = \begin{pmatrix} 0.8044 & 0.1956 \\ 0.1956 & 0.8044 \end{pmatrix}$$

每个 token 把约八成的注意力分给了与自己查询方向一致的键。注意权重矩阵的每一行独立归一化，A 一般并不要求对称，本例对称只是分数矩阵恰好为对角的副产品。

第四步，加权求和。第一行输出为 $0.8044 \times (1, 2) + 0.1956 \times (3, 4)$：第一分量 $0.8044 + 0.1956 \times 3 = 1.3911$，第二分量 $0.8044 \times 2 + 0.1956 \times 4 = 2.3911$。两行合并：

$$O = AV = \begin{pmatrix} 1.3911 & 2.3911 \\ 2.6089 & 3.6089 \end{pmatrix}$$

再算一遍不缩放的对照组：softmax 输入直接用 $(2, 0)$，$e^{2} = 7.3891$ 对 $e^{0} = 1$，权重 $(0.8808, 0.1192)$，输出 $(1.2384, 2.2384)$ 与 $(2.7616, 3.7616)$。两相对比：不缩放时 token 把近九成的权重压在自身上，分布明显更「尖」；缩放把差距从 2 压到 1.4142，权重回到温和的八二开。维度只有 2 时差别尚且可见，$d_k$ 越大差别越极端，这正是上一小节方差论证的直观版本。

## 自注意力：同一条序列的三重角色

### 从检索到自注意力

注意力真正有用的形态是自注意力（Self-Attention）：让同一条序列同时充当查询、键、值的来源。设输入 $X \in \mathbb{R}^{T \times d}$，即 $T$ 个 token、每个用 $d$ 维向量表示，通过三个可学习的投影矩阵给序列分配三种角色：

$$Q = XW_Q,\qquad K = XW_K,\qquad V = XW_V$$

其中 $W_Q, W_K \in \mathbb{R}^{d \times d_k}$，$W_V \in \mathbb{R}^{d \times d_v}$。第 $t$ 个 token 的输出是：它用自己的查询「提出问题」，与所有 token 的键（包括自己）逐一比对，再按匹配度把所有 token 的值加权取回。「提出什么问题、拿什么内容去应答」完全由投影矩阵从数据里学出来。一句话概括：自注意力把「一个词应该从上下文收集什么信息」交给两个矩阵乘法去学，而 RNN 是把这件事写死成一个固定权重的循环。

它同时治好了开篇的两大痛点。第一，所有位置的计算是一次 $T \times T \times d_k$ 的矩阵乘，序列维完全并行，正对 GPU 的胃口。第二，任意两个 token 之间都只隔一次注意力，信息最长路径从 $O(T)$ 降到 $O(1)$，梯度不必再穿过 $T$ 层连乘。门控、裁剪这些 RNN 时代的「补丁」在 Transformer 里统统不需要。

### 复杂度账单与 RNN 对比

天下没有免费的午餐。自注意力每层要算并保存一个 $T \times T$ 的分数矩阵：复杂度 $O(T^2 d)$，训练时这个矩阵（softmax 后的权重）必须完整留在显存里供反向使用，显存开销也是 $O(T^2)$。序列长度翻倍，注意力开销翻四倍——这就是长文档、高分辨率图像序列化等场景中平方项成为瓶颈、进而催生稀疏注意力与线性注意力等后续工作的原因（超出本讲范围）。下表逐项对比两种结构（$T$ 为序列长度、$d$ 为表示维度）：

| 维度 | 循环网络 RNN | 自注意力 |
| --- | --- | --- |
| 每层计算复杂度 | $O(T d^2)$ | $O(T^2 d)$ |
| 序列维串行步数 | $O(T)$，必须逐时间步 | $O(1)$，可整段并行 |
| 两 token 间最大信息路径 | $O(T)$ | $O(1)$ |
| 额外状态 | 逐步隐藏状态 $O(T d)$ | 注意力矩阵 $O(T^2)$ |

哪个更划算取决于 $T$ 与 $d$ 的相对大小：$T$ 远小于 $d$ 时自注意力又快又省；$T$ 超过 $d$ 后平方项开始主导。还要注意 RNN 的 $O(T d^2)$ 里藏着无法并行的 $T$ 次串行核启动，实际墙钟时间的差距比复杂式子本身更悬殊。

### 一个反例：自注意力对 token 顺序无感

把「猫 追 狗」打乱成「狗 追 猫」，自注意力的输出只是把行跟着换了个位置，内容没有任何变化——它是置换等变的（Permutation Equivariant）：交换输入中任意两个 token 的位置，输出中对应两行同样交换。对逐 token 的预测这未必是坏事，但若模型末端沿时间维做平均池化再分类（很多序列分类器的标准做法），这两句话会得到完全相同的表示。位置信息必须从外部注入，这是下一节的课题。

## 多头注意力与位置编码

### 多头注意力：低维子空间的分工

单头注意力只有一种「比对方式」：所有 token 挤在同一个 $d_k$ 维空间里互相打分。多头注意力（Multi-Head Attention）把 $d$ 维表示切成 $h$ 个 $d_k = d/h$ 维的子空间，每个头在自己的子空间里独立做一遍注意力，再把 $h$ 份输出拼接、过统一的输出投影 $W_O$：

$$\mathrm{head}_i = \mathrm{Attention}\!\left(XW_Q^{(i)},\ XW_K^{(i)},\ XW_V^{(i)}\right)$$

$$\mathrm{MultiHead}(X) = \mathrm{Concat}(\mathrm{head}_1, \ldots, \mathrm{head}_h)\,W_O$$

其中 $W_Q^{(i)}, W_K^{(i)}, W_V^{(i)} \in \mathbb{R}^{d \times d/h}$，$W_O \in \mathbb{R}^{d \times d}$。四个角色矩阵合计仍是 $4d^2$ 量级的参数、$T^2 d$ 量级的计算——多头不比单头贵，但每个头可以在自己的低维子空间里专注一种关系：可视化研究里确实能看到有的头盯相邻词、有的盯句法依存、有的做共指。原论文的配置是 $d = 512$、$h = 8$，即每头 $d_k = 64$。

顺便把一个标准 Transformer 块的参数量记在心里（对读代码有用）：注意力投影 $4d^2$，前馈网络 $8d^2$（下一节推导），以 $d = 512$ 计分别是 $1{,}048{,}576$ 与 $2{,}097{,}152$，合计约 315 万参数——前馈网络反而是大头，这与「注意力负责混合 token、前馈负责加工特征」的分工一致。

### 正弦位置编码

位置怎么注入？原始 Transformer 用固定的正弦位置编码（Sinusoidal Positional Encoding）：位置 $pos$ 的编码向量第 $2i$ 与 $2i+1$ 个分量为

$$PE_{(pos,\,2i)} = \sin\!\left(\frac{pos}{10000^{2i/d}}\right),\qquad PE_{(pos,\,2i+1)} = \cos\!\left(\frac{pos}{10000^{2i/d}}\right)$$

把维度成对看成「不同频率的钟」：低维分量（$i$ 小）频率高、波长约 $2\pi$，逐位翻转，负责分辨紧邻的位置；高维分量波长大（$d = 512$ 时最长波长约 $5.8 \times 10^4$），近乎平缓的斜坡，负责区分相距很远的位置。位置向量与词向量直接相加（不是拼接），维度不变。以 $d = 4$ 为例，只有两对频率（分母为 $10000^{0/4} = 1$ 与 $10000^{2/4} = 100$），前四个位置的编码数值如下（经实算核对）：

| pos | $\sin(pos)$ | $\cos(pos)$ | $\sin(pos/100)$ | $\cos(pos/100)$ |
| --- | --- | --- | --- | --- |
| 0 | 0 | 1 | 0 | 1 |
| 1 | 0.8415 | 0.5403 | 0.0100 | 0.99995 |
| 2 | 0.9093 | -0.4161 | 0.0200 | 0.99980 |
| 3 | 0.1411 | -0.9900 | 0.0300 | 0.99955 |

正弦编码有一个漂亮的性质：对任意固定偏移 $k$，$PE_{pos+k}$ 都是 $PE_{pos}$ 的固定线性变换——把每对 $(\sin, \cos)$ 看成单位圆上的一次旋转即可理解。也就是说，模型想学「相对位置」关系时，所需的变换不随绝对位置改变；而且编码是确定函数，训练时没见过的长度在推理时同样有定义。

### 可学习位置嵌入

BERT、GPT 等后续模型改用可学习的位置嵌入（Learnable Positional Embedding）：给每个位置下标 $0, 1, \ldots, T_{\max}-1$ 配一个可学习的 $d$ 维向量，像词嵌入一样按位置查表后与词向量相加。它在训练长度范围内表达更灵活，代价是无法自然外推到比训练更长的序列；正弦编码则天然支持任意长度。中等长度任务上两者效果相近，取舍更多是工程口味。现代模型还有旋转位置编码（RoPE）等把相对位置揉进注意力打分的方案，超出本课范围；这里只需记住结论：位置信息必须显式注入，注入方式本身是可替换的设计选择。

## Transformer 块：残差、LayerNorm 与因果掩码

### 前馈网络：4 倍中间扩展

每个 token 经过注意力「收集信息」之后，还要独立地「加工信息」。这一步由逐位置的前馈网络（Feed-Forward Network，FFN）完成：两层线性变换夹一个非线性，中间维度扩到 $4d$ 再压回来：

$$\mathrm{FFN}(x) = W_2\,\sigma(W_1 x + b_1) + b_2,\qquad W_1 \in \mathbb{R}^{d \times 4d},\quad W_2 \in \mathbb{R}^{4d \times d}$$

FFN 对每个时间步独立施用、权重全程共享，不混合 token 之间的信息——混合是注意力的专职，加工是 FFN 的专职。参数量 $2 \times 4d^2 = 8d^2$，是注意力投影的两倍（见前文账单）。原始论文的非线性用 ReLU，GPT 系改用更平滑的 GELU。

### 残差与 LayerNorm 的两种排布

把注意力子层与 FFN 子层各套上残差连接（Residual Connection）与层归一化，就得到一个完整的 Transformer 块。残差为梯度提供恒等通路，LayerNorm 沿特征维把每个 token 的表示拉回标准尺度（呼应归一化那一页（官方第 9 讲）：序列模型每个样本自成一体、批统计不稳，因此用 LayerNorm 而非 BatchNorm）。归一化的公式是

$$\mathrm{LN}(x) = \gamma \odot \frac{x - \mu(x)}{\sqrt{\sigma^2(x) + \epsilon}} + \beta$$

其中 $\mu(x)$、$\sigma^2(x)$ 沿特征维计算，$\gamma$、$\beta$ 是逐特征的可学习缩放与平移。残差与 LN 的相对位置有两种排布。Post-LN（原始 Transformer）：归一化在残差相加之后：

$$x \leftarrow \mathrm{LN}\!\left(x + \mathrm{Attn}(x)\right),\qquad x \leftarrow \mathrm{LN}\!\left(x + \mathrm{FFN}(x)\right)$$

Pre-LN（GPT-2 以来的主流）：归一化搬进子层入口：

$$x \leftarrow x + \mathrm{Attn}\!\left(\mathrm{LN}(x)\right),\qquad x \leftarrow x + \mathrm{FFN}\!\left(\mathrm{LN}(x)\right)$$

差别在梯度回传的路径上。Pre-LN 从最顶层输出到底层输入存在一条纯恒等通路，梯度可以不经过任何归一化的缩放直达底层，深层堆叠训练稳定；Post-LN 的每层输出都被归一化重新定标，梯度必须穿过 LN，堆深之后要靠精细的初始化和学习率暖启动（warmup）才训得动——著名的「Post-LN Transformer 不暖启动就发散」说的就是这件事。工程默认已经倒向 Pre-LN，但两种结构在文献里都常见，读代码时第一件事就是看 LN 放哪儿。

### 因果掩码：不许看未来

用 Transformer 训练语言模型时，第 $t$ 个位置的预测只许依赖前 $t$ 个 token；若放任它看后面的 token，监督信号自己就泄了底。做法非常简单：打分矩阵在 softmax 之前加一个上三角为 $-\infty$ 的因果掩码（Causal Mask）：

$$M = \begin{pmatrix} 0 & -\infty & -\infty \\ 0 & 0 & -\infty \\ 0 & 0 & 0 \end{pmatrix},\qquad A = \mathrm{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}} + M\right)$$

因为 $e^{-\infty} = 0$，被掩掉的位置在 softmax 里权重正好为零，归一化自动只在可见位置之间分配。注意掩码是加法不是乘法：softmax 之前用乘法会把 $-\infty$ 的问题弄复杂，用加法把「不可见」表达成一个绝对小的分数即可。

用本讲前面的 2 token 算例套一遍因果掩码。掩码后第一行只允许看 token 1，softmax 输入变成 $(1.4142, -\infty)$，权重退化为 $(1, 0)$，输出恰好是 token 1 自己的值 $(1, 2)$；第二行本来就看得到全部，仍是 $(0.1956, 0.8044)$：

$$A_{\mathrm{mask}} = \begin{pmatrix} 1 & 0 \\ 0.1956 & 0.8044 \end{pmatrix},\qquad O_{\mathrm{mask}} = A_{\mathrm{mask}} V = \begin{pmatrix} 1 & 2 \\ 2.6089 & 3.6089 \end{pmatrix}$$

语言建模必须开掩码；做分类、编码这类「看完整句再判断」的任务则可以双向看，掩码不必加。

### 编码器-解码器与解码器-only

原始 Transformer 为机器翻译设计，是编码器-解码器（Encoder-Decoder）结构：编码器双向阅读源句（自注意力无掩码），解码器生成目标句（自注意力带因果掩码），并通过交叉注意力（Cross-Attention）把解码器的查询接到编码器输出的键值上——Q 来自解码器、K 与 V 来自编码器，数学仍是同一个公式，只是 Q 和 K/V 不同源。后来的主流是两个更简的变体：GPT 系是纯解码器（Decoder-Only），一条因果掩码自注意力栈直接做下一词预测；BERT、ViT 是纯编码器（Encoder-Only），双向注意力后接任务头。三者的注意力数学完全相同，差别只在掩码与信息流向。

## 实现：Needle/HW4 路线

### 形状全表：(T, N, D) 到 (T, N, H)

HW4 沿用 RNN 作业的输入约定：形状为 $(T, N, D)$——时间步在最前、批居中、特征殿后。注意力前向的难点全在形状走位：批内要做 $T \times T$ 的打分，必须先把批维提到最前。下表列出单头注意力前向的每一步（$H$ 为单头维度；多头即对每个头各走一遍表，最后在特征维拼接）：

| 步骤 | 表达式 | 形状 |
| --- | --- | --- |
| 输入 | $X$ | $(T, N, D)$ |
| 查询投影 | $Q = XW_Q$ | $(T, N, H)$ |
| 键投影 | $K = XW_K$ | $(T, N, H)$ |
| 值投影 | $V = XW_V$ | $(T, N, H)$ |
| 轴变换（批前置） | $Q' = Q.\mathrm{transpose}(1,0,2)$ 等 | $(N, T, H)$ |
| 打分并缩放 | $S = Q'K'^\top / \sqrt{H}$ | $(N, T, T)$ |
| 因果掩码 | $S \leftarrow S + M$ | $(N, T, T)$ |
| 权重 | $A = \mathrm{softmax}(S)$（逐行） | $(N, T, T)$ |
| 加权取值 | $O = AV'$ | $(N, T, H)$ |
| 轴变换（回原序） | $Y = O.\mathrm{transpose}(1,0,2)$ | $(T, N, H)$ |

Needle 的 Linear 只吃二维输入，投影前后需要 reshape：$(T, N, D)$ 先摊平成 $(TN, D)$，乘完再折回 $(T, N, H)$；批内的 $T \times T$ 矩阵乘要么用框架支持的批量 matmul，要么把 $N$ 折进批维。反向传播不需要手写——打分的转置、softmax 的雅可比、两步矩阵乘的梯度都由 Needle 的自动微分引擎沿计算图自动完成，这正是官方第 4–5 讲搭的基础设施在序列模型上的回报。

### 单头注意力前向代码

下面给出 NumPy 记法的等价实现，接口遵循 HW4 注意力前向的形状约定，读者可在任何环境直接运行核对（文首算例即由它复算）：

```python
import numpy as np

def softmax_lastdim(x):
    # 数值稳定：每行先减去最大值，防止 exp 上溢
    x = x - x.max(axis=-1, keepdims=True)
    e = np.exp(x)
    return e / e.sum(axis=-1, keepdims=True)

def single_head_attention(x, wq, wk, wv, causal=True):
    """单头自注意力前向。
    x 形状 (T, N, D)；wq / wk / wv 形状 (D, H)。
    返回输出 (T, N, H) 与注意力权重 (N, T, T)；
    Needle 中对应 reshape / transpose / matmul / softmax 的组合。
    """
    T, N, _ = x.shape
    H = wq.shape[1]
    q = x @ wq                                # (T, N, H) 三份投影
    k = x @ wk
    v = x @ wv
    qt = q.transpose(1, 0, 2)                 # (N, T, H) 批维换到最前
    kt = k.transpose(1, 0, 2)
    vt = v.transpose(1, 0, 2)
    scores = qt @ kt.transpose(0, 2, 1)       # (N, T, T) 批内打分
    scores = scores / np.sqrt(H)              # 除以根号 d_k
    if causal:
        # 因果掩码：上三角（未来）置 -inf，softmax 后权重恰为 0
        mask = np.triu(np.full((T, T), -np.inf), k=1)
        scores = scores + mask
    weights = softmax_lastdim(scores)         # (N, T, T) 逐行归一化
    out = weights @ vt                        # (N, T, H) 加权取值
    return out.transpose(1, 0, 2), weights     # (T, N, H), (N, T, T)
```

用它复算本讲开头的 2 token 算例（把 $Q, K, V$ 看作由输入 $X$ 与三个投影矩阵产生）：

```python
x  = np.array([[[1., 0.]], [[0., 1.]]])      # (T=2, N=1, D=2) 两个 one-hot token
wq = np.array([[2., 0.], [0., 2.]])          # 投影后 Q = [[2,0],[0,2]]
wk = np.array([[1., 0.], [0., 1.]])          # 投影后 K = [[1,0],[0,1]]
wv = np.array([[1., 2.], [3., 4.]])          # 投影后 V = [[1,2],[3,4]]
out, w = single_head_attention(x, wq, wk, wv, causal=False)
print(np.round(w[0], 4))
print(np.round(out[:, 0], 4))
```

运行输出为

```text
[[0.8044 0.1956]
 [0.1956 0.8044]]
[[1.3911 2.3911]
 [2.6089 3.6089]]
```

与手算的权重矩阵、输出矩阵逐项一致；把 causal 置为 True 即得掩码版的权重 $\begin{pmatrix} 1 & 0 \\ 0.1956 & 0.8044 \end{pmatrix}$ 与输出 $\begin{pmatrix} 1 & 2 \\ 2.6089 & 3.6089 \end{pmatrix}$。

### 官方 notebook 的完整 Transformer

第 21 讲的 notebook 把这些组件在 Needle 里拼成可训练的完整模型，结构转述如下（细节以官方 notebook 为准）：嵌入层（含位置编码）把 token 下标变成向量，堆叠若干个「因果自注意力 + 前馈网络」子层（各带残差与 LayerNorm），末端沿时间维汇聚后接线性分类头；训练循环与 HW2 以来的写法完全一致——前向算损失、backward 求梯度、optimizer 一步更新。注意力在其中只是一个普通 Module：框架抽象搭得好，新结构就只是旧算子的新组合，这是本课反复验证的结论在 Transformer 上的再次兑现。

## 小结与自查

要点回顾：

- 注意力是 softmax 加权的软寻址：$\mathrm{softmax}(QK^\top/\sqrt{d_k})V$。除以 $\sqrt{d_k}$ 把点积方差从 $d_k$ 拉回 1，防止 softmax 饱和成 one-hot、把梯度掐死。
- 自注意力让同一条序列同时充当 Q、K、V：序列维完全并行、任意两 token 间路径长度 $O(1)$；代价是 $O(T^2)$ 的计算与显存。
- 自注意力对 token 顺序天然无感，位置信息必须由位置编码显式注入；多头注意力在 $h$ 个低维子空间并行做注意力，各头分工学不同的关系。
- Transformer 块 = 残差 + LayerNorm + 注意力 + FFN：LN 在残差后是 Post-LN、在子层入口是 Pre-LN，后者梯度有恒等通路、深堆叠更稳；语言建模要加 $-\infty$ 上三角因果掩码。
- 实现的关键是形状走位：$(T, N, D)$ 投影到 $(T, N, H)$，换轴成 $(N, T, H)$，批内打分得 $(N, T, T)$，加权取值再换回 $(T, N, H)$；反向传播交给自动微分。

自查问题：

1. 在 2 token 算例中，把 token 1 的查询改成 $(0, 2)$（改去找语义而不是词性），保持其余不变。请手算新的分数矩阵与掩码版的权重、输出（答案可用本页代码自行核对）。
2. Pre-LN 为什么比 Post-LN 更容易训练深层 Transformer？请从输出层到底层的梯度回传路径出发，说清「恒等通路」具体指什么。
3. 自注意力每层复杂度 $O(T^2 d)$、RNN 是 $O(T d^2)$。设 $T = 1024$、$d = 512$，哪个更贵？若任务换成 $T = 64$ 的短句分类呢？
