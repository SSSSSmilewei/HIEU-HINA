# 词向量：从共现计数到 word2vec

> 本页整理翻译自 Stanford CS224n 官方讲义笔记（Winter 2023 版 Note 1《Introduction and Word2Vec》与 2019 版 Note 2《Word Vectors II》，© 斯坦福 CS224n 课程组，官方声明欢迎使用并致谢）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。
## 导论：语言、意义与分布假设

自然语言处理（NLP）是研发能够理解与生成人类语言的自动系统的科学与工程。人类语言是复杂思想、事实与意图的高效载体：能以极小的比特数传递巨大的信息量，能被人类儿童在极少监督下习得，也随时代不断演化。对构建智能系统的我们来说，它既是迷人的研究对象，也是与人类交互的关键模态。深度学习给 NLP 带来的核心突破，始于一个朴素的问题：**怎么把词表示成计算机能算的数？**
一个经典的回答是**分布假设（distributional hypothesis）**：一个词的意义由它周围经常出现的词决定。J. R. Firth 的名言「You shall know a word by the company it keeps」是整门课的出发点：意义（meaning）不来自词典定义，而来自**用法统计**。语言学家 Zellig Harris 早在 1954 年就把「分布相似」与「语义相似」联系了起来。于是「表示意义」变成「把每个词映射成一个实数向量，让语义相近的词在向量空间里彼此靠近」——这就是**词向量（word vector / word embedding）**。这个思想在 2010 年代被证明威力惊人：词向量不仅是 NLP 深度模型的第一块积木，「向量空间里的方向承载语义」更是通向现代大语言模型表示学习的第一步。
最朴素的编码是 one-hot：词表长 $|V|$，每个词是一个仅自己位置为 1 的 $|V|$ 维向量。它有两个致命问题：维度随词表爆炸；任意两个词的向量都正交，无法表达「cat 和 dog 比 cat 和 pencil 更像」。我们需要的是低维（几十到几百维）、稠密、能承载语义相似度的表示，而且**不需要任何人工标注就能从生文本里学出来**——这正是 word2vec 做到的事。
## word2vec：Skip-Gram 与 CBOW

word2vec（Mikolov et al., 2013）的设定极其大胆：不依赖任何标注，直接把词向量当作一个自监督预测任务的参数训练出来。取一个长度为 $T$ 的词序列 $w_1, w_2, \dots, w_T$，两种玩法：**Skip-Gram** 用中心词预测上下文，**CBOW**（Continuous Bag-of-Words）反过来，用上下文词（常取窗口平均）预测中心词。Skip-Gram 对低频词效果更好、也是官方讲义的主线，本页以它为主；CBOW 训练稍快，对高频词更友好。
对每个位置 $t$，取窗口半径 $c$，中心词 $w_t$ 要预测窗口内除自己以外的每个词 $w_{t+j}$（$-c \le j \le c$，$j \ne 0$）。整体目标是最小化平均负对数似然：
$$J(\theta) = -\frac{1}{T}\sum_{t=1}^{T}\sum_{\substack{-c \le j \le c \\ j \ne 0}} \log P(w_{t+j} \mid w_t; \theta)$$

每个词配两个向量：作为中心词时的 $v_w$ 与作为上下文词时的 $u_w$（$v, u \in \mathbb{R}^d$，$d$ 常取 100–500）。预测分布用点积打分再 softmax 归一化：
$$P(o \mid c) = \frac{\exp(u_o^{\top} v_c)}{\sum_{w \in V} \exp(u_w^{\top} v_c)}$$

把 $\partial \log P(o \mid c) / \partial v_c$ 拆成分子、分母两路求导，中间一步会自然出现「softmax 分布本身」：
$$\frac{\partial}{\partial v_c} \log P(o \mid c) = u_o - \frac{\sum_{w \in V} \exp(u_w^{\top} v_c)\, u_w}{\sum_{w \in V} \exp(u_w^{\top} v_c)}$$

识别出右边的分式正是 $\sum_w P(w \mid c) u_w$——按当前模型概率对所有上下文向量取的期望——就得到最终的紧凑形式：
$$\frac{\partial}{\partial v_c} \log P(o \mid c) = u_o - \sum_{w \in V} P(w \mid c)\, u_w$$

这个梯度有清晰的语义：**观测减期望（observed minus expected）**。第一项把真实上下文词 $o$ 的向量拉向中心词；第二项把按当前概率加权的「平均上下文」推开。训练 word2vec 就是每个词反复经历「被真实邻居拉近、被平均邻居推开」。对上下文向量的梯度同理：对真实上下文词 $u_o$ 得 $\frac{\partial \log P(o \mid c)}{\partial u_o} = (1 - P(o \mid c))\, v_c$，对其他词 $w \ne o$ 的 $u_w$ 得 $-P(w \mid c)\, v_c$。作业 1 的第 3 题会让你亲手实现这个前向与梯度——用负采样版本的损失。
### 负采样：让 softmax 负担得起

上面 softmax 的分母要对整个词表 $|V|$（几十万到百万级）求和，每步梯度的代价是 $O(|V| d)$，在真实语料上完全不可行。两个工程解法：分层 softmax（用 Huffman 树把归一化拆成路径上的二分类）与**负采样**（negative sampling）。负采样把「预测整个词表的多分类」改写成「一个二分类」：真实的 $(c, o)$ 对是正例，再从噪声分布 $P_n(w)$ 里抽 $K$ 个负例词 $w_k$，目标是：
$$J_{\text{neg}} = -\log \sigma(u_o^{\top} v_c) - \sum_{k=1}^{K} \mathbb{E}_{w_k \sim P_n(w)} \log \sigma(-u_{w_k}^{\top} v_c)$$

其中 $\sigma(x) = 1/(1+e^{-x})$ 是 logistic 函数，导数为 $\sigma'(x) = \sigma(x)(1-\sigma(x))$。直觉：正例对要让点积大（$\sigma(u_o^{\top} v_c) \to 1$），负例对要让点积小（$\sigma(-u_{w_k}^{\top} v_c) \to 1$）。这样每步代价从 $O(|V|)$ 降到 $O(K+1)$（$K$ 常取 5–20），词向量质量几乎不受影响。噪声分布常用 $P_n(w) \propto \text{freq}(w)^{0.75}$ 的**平滑词频**：压一点高频词、给低频词更多被采到的机会。
训练层面还有三个官方讲义点名的细节：**高频词下采样**（按概率丢弃 $\text{freq}(w)$ 过高的词，公式 $1 - \sqrt{t / f(w)}$，阈值 $t$ 常取 $10^{-5}$）；**动态窗口**（实际窗口在每个位置从 1 到 $c$ 均匀抽，让近邻权重大）；**学习率**从 0.025 起线性衰减到 0。这些细节不改变目标函数，却显著影响成品质量。
## 计数方法：共现矩阵与 SVD

在 word2vec 之前，主流做法是「先数再降维」。第一步构造**共现矩阵** $X \in \mathbb{R}^{|V| \times N}$：行是词，列可以是文档（词-文档矩阵，信息检索里的 LSA 就是它的 SVD），也可以是上下文词（**窗口共现**：统计词 $j$ 落在词 $i$ 窗口内的次数，窗口可按距离加权）。看一个最小例子：语料「i like deep learning i like nlp i enjoy flying」，窗口半径 1（对称、不计自身），对部分词的共现计数是：
|  | deep | i | like | learning | nlp |
| --- | --- | --- | --- | --- | --- |
| deep | 0 | 0 | 1 | 1 | 0 |
| i | 0 | 0 | 2 | 1 | 1 |
| like | 1 | 2 | 0 | 0 | 1 |
| learning | 1 | 1 | 0 | 0 | 0 |
| nlp | 0 | 1 | 1 | 0 | 0 |
计数矩阵条目巨大且长尾（绝大多数格是 0，少数高频词占满尾部质量），通常先再加权：取 $\log(1 + X_{ij})$ 压动态范围，或把计数换成**正逐点互信息 PPMI**——互信息度量「共现次数比独立假设多出多少」，取正部是为了不让从未共现的词对贡献负值：
$$\text{PMI}(i, j) = \log \frac{P(i, j)}{P(i)\,P(j)}, \qquad \text{PPMI}(i, j) = \max(0, \ \text{PMI}(i, j))$$

沿用上面的小语料可以把 PPMI 算出数来：窗口共现对共 18 个，词频为 i:3、like:2、其余各 1。对 $(\text{like}, \text{i})$，共现 2 次，$\text{PMI} = \log \frac{2/18}{(2/10)(3/10)} \approx 0.616$；对 $(\text{deep}, \text{like})$，共现 1 次，$\text{PMI} \approx 1.022$；对 $(\text{learning}, \text{deep})$，$\text{PMI} \approx 1.715$。低频词对得到更高的互信息——这正是 PPMI 相对原始计数的纠偏：高频词共现很多但**并不比独立假设多出多少**，而低频词的一次共现信息量更大。

第二步用**奇异值分解（SVD）**降维：把 $X$ 分解为 $X = U \Sigma V^{\top}$，奇异值按从大到小排在 $\Sigma$ 的对角线上，取 $U$ 的前 $k$ 列（乘上 $\Sigma_{1:k}^{1/2}$）作为 $k$ 维词向量。SVD 是对所有秩-$k$ 矩阵里线性重构误差最小的近似（Eckart–Young 定理）。一个常用的等价视角：对对称化的 $X X^{\top}$ 做特征分解，前 $k$ 个主特征向量方向就是前 $k$ 个左奇异向量——这正是作业 1 第 1 题要你用**幂迭代**从零实现的东西：从随机向量出发反复乘 $M = X X^{\top}$ 并归一化，方向收敛到最大特征向量；用「减掉已收敛方向的投影」（deflation）再迭代就能拿到第二个。它是 SVD 词向量的最小可运行版本。
计数法的其他常见修正（官方 Note 2 的「hacks」）：高频功能词（the、of）在窗口计数里乘 $\alpha < 1$ 降权或直接截断；PPMI 比 raw count 更常与 SVD 搭配；关联度量的选择（cosine 距离搭配什么矩阵）对下游效果影响不小。整体上，计数法「一次算完、可解释、天然对称」，预测法「增量训练、能扩到超大语料」——GloVe 正是两者的桥梁。
## GloVe：计数与预测的折中

word2vec 这类**预测法**从局部窗口学，SVD 这类**计数法**用全局统计，2014 年前两边各说各话。GloVe（Global Vectors，Pennington、Socher & Manning——斯坦福同门）把两者统一：让词向量的点积直接拟合全局共现计数的对数，目标是对所有非零共现对的加权平方误差：
$$J = \sum_{i,j=1}^{|V|} f(X_{ij}) \left( w_i^{\top} \tilde{w}_j + b_i + \tilde{b}_j - \log X_{ij} \right)^2$$

其中 $w_i$、$\tilde{w}_j$ 分别是词与上下文向量，$b$ 是偏置。权重函数 $f$ 的三条设计约束：共现为 0 的对直接跳过（$f(0) = 0$，信息无从谈起）；高频对不能无限主导（$f(x)$ 在超过阈值后封顶）；低频对也不该全丢（$f$ 在小 $x$ 处保持小的正值）。$X_{ij}$ 用的是**全语料**的窗口计数，而不是局部小批——这是它与 word2vec 的本质区别，也是「计数」的回归。GloVe 预训练向量至今仍是许多任务的默认基线。
## 词向量怎么评估

**内在评估（intrinsic）**不训练下游模型，直接考向量本身：与人工词相似度打分表算相关性（WordSim-353 这类）；**词类比（word analogy）**：给定 $a : b :: c : ?$，取 $\arg\max_d \cos(d,\; b - a + c)$（排除 $a, b, c$ 自身）；top-$k$ 最近邻人工抽查。类比任务是 word2vec 论文的招牌实验：向量空间里 $\text{king} - \text{man} + \text{woman} \approx \text{queen}$，性别、时态、首都-国家等关系各自对应一个近似**线性方向**——「语义关系 = 向量空间里的平移」是词向量最著名的性质。官方笔记还指出：一词多义时，高频词的向量是多个词义向量的**线性叠加**（superposition），这也是为什么一个静态向量撑不住所有义项。
**外在评估（extrinsic）**把词向量喂给真实任务（命名实体识别、情感分类、问答），用最终指标说话。两层结论要一起看：内在分数高不保证下游更好（向量可能只学会了句法相似）；外在评估贵、慢，但才是最终标准。作业 1 的第 2 题让你实现余弦相似度、top-$k$ 最近邻与类比运算——内在评估的最小实现。
| 评估层次 | 典型做法 | 优点 | 局限 |
| --- | --- | --- | --- |
| 内在 | 相似度表、类比、最近邻 | 快、无需标注下游数据 | 与真实收益可能脱节 |
| 外在 | NER / 情感 / 问答端到端指标 | 直接衡量实用价值 | 慢、受下游模型影响 |
有了词向量，下一个自然的想法是让**一小段连续词（窗口）整体获得一个表示**，再接一个分类器——比如判断句子里哪个词是命名实体。做法是把窗口内每个词的向量拼接（或平均）成特征 $x \in \mathbb{R}^{(2c+1)d}$，过一层线性变换加 softmax 做分类。这是下一讲「神经网络分类」的起点，也是官方作业 A3 里神经依存分析器的骨架：分析器在每一步把栈和缓冲上的几个词向量拼起来，交给一个前馈网络决定下一个转移。

## 总结

本讲的要点：
- 分布假设：意义来自用法统计；词向量把词映射进低维稠密空间，one-hot 不承载任何相似度结构。
- word2vec 用「中心词预测上下文」的自监督目标训练词向量，Skip-Gram 的梯度是「观测减期望」。
- softmax 归一化按词表线性收费，负采样把它降为 $O(K+1)$ 的二分类，配平滑词频噪声分布。
- 计数路线：窗口共现矩阵（常配 PPMI 与对数压缩）+ SVD 取前 $k$ 个奇异方向，Eckart–Young 保证最优线性重构。
- GloVe 让点积拟合全局共现计数的对数，统一了计数与预测两条路线。
- 评估分内在（相似度、类比）与外在（真实任务）两层；多义词向量近似是词义向量的线性叠加。
## 延伸阅读

- Mikolov et al.：[Efficient Estimation of Word Representations in Vector Space](https://arxiv.org/pdf/1301.3781.pdf)（word2vec 原始论文）。
- Mikolov et al.：[Distributed Representations of Words and Phrases and their Compositionality](https://papers.nips.cc/paper/5021-distributed-representations-of-words-and-phrases-and-their-compositionality.pdf)（负采样论文）。
- Pennington, Socher & Manning：[GloVe: Global Vectors for Word Representation](https://nlp.stanford.edu/pubs/glove.pdf)。
- Levy & Goldberg：[Neural Word Embedding as Implicit Matrix Factorization](https://www.aclweb.org/anthology/N14-1823.pdf)（证明 Skip-Gram 负采样隐式分解 PMI 矩阵，计数与预测殊途同归的数学基础）。
- 官方 Note 2 还有词义与稀疏编码的讨论，本页未展开，可直接读原文。
