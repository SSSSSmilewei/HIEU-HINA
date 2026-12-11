# 语言模型与循环神经网络

> 本页整理翻译自 Stanford CS224n 官方讲义笔记（2019 版 Note 5《Language Models, RNN, GRU and LSTM》前半：语言模型与 RNN）与 Winter 2023 第 5 讲幻灯片《Language Models and Recurrent Neural Networks》（© 斯坦福 CS224n 课程组，官方声明欢迎使用并致谢）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。

## 语言建模：预测下一个词的分布

语言建模（language modeling）的任务是预测下一个词：给定一段词序列 $w_1, \dots, w_t$，计算下一个词在词表 $V$ 上的概率分布 $P(w_{t+1} \mid w_1, \dots, w_t)$，其中 $w_{t+1}$ 可以是词表中的任何词。完成这件事的系统就叫**语言模型（language model，LM）**。官方幻灯片把它称作全课最重要的概念——正是它通向 GPT-3 与 ChatGPT。最常举的例子：「the students opened their ___」，合格的答案有 books、laptops、exams、minds 等，模型要给每个候选词一个概率。

用参数化的写法：语言模型是条件分布族 $P(w_{t+1} \mid w_1, \dots, w_t; \theta)$，输出通常记成向量 $\hat{y}^{(t)} \in \mathbb{R}^{|V|}$——$\hat{y}^{(t)}$ 的每个分量是「下一个词等于该词」的概率。本讲先讲非神经的 n-gram 实现，再讲神经实现（固定窗口、RNN），训练与评测指标对两者通用。

换个等价的说法：语言模型是给一段文本赋概率的系统。整段文本的概率按概率的链式法则（chain rule）逐步分解成「每一步预测下一个词」：

$$P(w_1, \dots, w_m) = \prod_{i=1}^{m} P(w_i \mid w_1, \dots, w_{i-1})$$

官方笔记同时给出这串链的「实用近似」：位置越靠后，条件里挂的历史越长，既难存也算不动，于是只条件前面紧邻的 n 个词——这正是 n-gram 模型的出发点。语言模型也正是这样嵌在语音与翻译系统里的：判别一段候选转写或译文像不像人话。官方笔记举的翻译小例：对同一个短语生成候选 {I have, I had, I has, me have, me had}，逐一打分，挑出最像英语的那个。

$$P(w_1, \dots, w_m) = \prod_{i=1}^{m} P(w_i \mid w_1, \dots, w_{i-1}) \approx \prod_{i=1}^{m} P(w_i \mid w_{i-n}, \dots, w_{i-1})$$

为什么值得关心？语言建模是许多 NLP 任务的子组件，尤其是一切涉及「生成文本」或「给文本估概率」的任务：预测输入、语音识别、手写识别、拼写与语法纠错、作者身份识别、机器翻译、摘要、对话……你现在每天都在用语言模型（输入法联想就是一个小 LM）。机器翻译里它负责给候选词序列打分：同一个意思的候选中，"the cat is small" 应当比 "small the is cat" 得分高，"walking home after school" 应当比 "walking house after school" 得分高——语言模型决定哪种词序更像人话。2018 年以来 NLP 的几乎一切都在语言建模之上重建：GPT-3 就是一个语言模型。

## n-gram 语言模型：计数、稀疏与平滑

### 马尔可夫假设与计数估计

深度学习之前，学语言模型的标准答案是 **n-gram 语言模型**。n-gram（n 元组）指 n 个连续词构成的块：对 "the students opened their"，unigram 是 the、students、opened、their；bigram 是 the students、students opened、opened their；trigram 是 the students opened、students opened their；four-gram 是 the students opened their。想法：从大语料里统计各种 n-gram 出现的频率，用频率预测下一个词。

直接对整段历史 $w_1, \dots, w_t$ 建模太贵，于是先做一个**马尔可夫假设（Markov assumption）**：下一个词只依赖它前面紧邻的 n−1 个词。这样每步的条件概率就能用计数比（count ratio）来近似——「n-gram 出现的次数 ÷ (n−1)-gram 出现的次数」：

$$p(w_2 \mid w_1) = \frac{\mathrm{count}(w_1, w_2)}{\mathrm{count}(w_1)}$$

$$p(w_3 \mid w_1, w_2) = \frac{\mathrm{count}(w_1, w_2, w_3)}{\mathrm{count}(w_1, w_2)}$$

算例（官方 4-gram 例子）：「as the proctor started the clock, the students opened their ___」。窗口只取最后四个词，proctor 的上下文被丢弃。假设语料统计是：三词组 "students opened their" 出现 1000 次，其中 "students opened their books" 400 次、"students opened their exams" 100 次，那么 $P(\text{books} \mid \text{students opened their}) = 400/1000 = 0.4$，$P(\text{exams} \mid \cdots) = 100/1000 = 0.1$。可如果窗口大到能包含 proctor（监考人），模型本该更倾向 exams——窗口不够长，关键证据就被丢掉了。

### 稀疏问题：平滑与回退

计数法的死穴是**稀疏（sparsity）**，官方笔记把它拆成两个问题。稀疏问题 1 出在分子：如果 "students opened their w" 这个四词组在语料里从未出现，那么对任何 $w$ 都有 $P(w \mid \cdots) = 0$——「没见过」不该等于「不可能」。部分解法是**平滑（smoothing）**：给词表里每个词的计数都加一个小 $\delta > 0$；经典的**拉普拉斯（Laplace）加一平滑**取 $\delta = 1$；另有把不同阶 n-gram 的概率按权重混合的**插值（interpolation）**方法，思路与平滑一脉相承。

平滑落到算术上（拉普拉斯加一）：$p_{\text{add-1}}(w_2 \mid w_1) = \frac{\mathrm{count}(w_1, w_2) + 1}{\mathrm{count}(w_1) + |V|}$。算例（Python 实算）：$\mathrm{count}(\text{the, cat}) = 3$、$\mathrm{count}(\text{the}) = 1000$、$|V| = 10000$，则最大似然估计给 $3/1000 = 0.003$，加一平滑给 $4/11000 \approx 0.00036$——相当于把约 8 倍的概率质量匀给了没见过的词，代价是所有见过的词一起被压低。

稀疏问题 2 出在分母：如果 "students opened their" 整个三词组都没出现过，分母为 0，任何 $w$ 的条件概率都算不出来。部分解法是**回退（backoff）**：退而条件更短的历史，比如只看 "opened their"。两条注意：n 越大，两个稀疏问题都越严重；此外还有**存储问题**——模型要存下语料里见过的所有 n-gram 的计数，n 增大或语料增大都会让模型变大。权衡之下，实践中通常 $n \le 5$。

稀疏到底有多稀？数一数（取 $|V| = 50000$，Python 实算）：bigram 的计数表有 $50000^2 = 2.5 \times 10^9$ 个格子，trigram 有 $50000^3 = 1.25 \times 10^{14}$ 个；而 Reuters 语料只有 170 万词，就算每个词都开启一个新的 trigram，也只能填上 $1.7 \times 10^6$ 个格子——覆盖率约 $10^{-8}$ 量级，绝大多数格子永远不会被碰一次。

### 实战尺度：Reuters 三元模型与采样生成

体感一下规模：在 170 万词的 Reuters 新闻语料上，一台笔记本几秒就能建好一个 trigram 语言模型。对前缀 "today the"，模型给出的下一词分布大致是：company 0.153、bank 0.153、price 0.077、italian 0.039、emirate 0.039……分布看着合理，但粒度不足——概率质量集中在少数高频词上，这正是稀疏问题的另一副面孔。

| 条件（前缀） | 下一词分布（节选） |
| --- | --- |
| today the | company 0.153，bank 0.153，price 0.077，italian 0.039，emirate 0.039 |
| today the price | of 0.308，for 0.050，it 0.046，to 0.046，is 0.031 |
| today the price of | the 0.072，18 0.043，oil 0.043，its 0.036，gold 0.018 |

语言模型也能反过来当生成器用：**生成文本**。从当前前缀的分布里采样一个词，接到前缀后面，再对新前缀采样，循环往复。官方幻灯片沿 "today the" 一路采样出 "price"（0.077）、"of"（0.308）、"gold"（0.018），接着写出了整段：

> today the price of gold per ton , while production of shoe lasts and shoe industry , the bank intervened just after it considered and rejected an imf demand to rebuild depleted european stocks , sept 30 end primary 76 cts a share .

官方评语是「出奇地合语法（surprisingly grammatical）……但不知所云（incoherent）」。只看三个词当然写不出连贯的段落；想建模好语言必须看得更远。可是加大 n 又让稀疏与存储恶化——这个两难正是把语言建模推向神经网络的理由。

## 神经语言模型：固定窗口的尝试

计数法的「降维灾难（curse of dimensionality）」最早由 Bengio et al.（2000/2003）在《A Neural Probabilistic Language Model》里正面攻克——这是第一个大规模的 NLP 深度学习模型：同时学习词的**分布式表示（distributed representation）**，以及用这些表示表达的词序列概率函数。输入是前 n 个词的词向量拼接 $e = [e^{(1)}; e^{(2)}; e^{(3)}; e^{(4)}]$，过一层非线性隐层 $h = f(We + b_1)$，再对词表做 softmax：$\hat{y} = \mathrm{softmax}(Uh + b_2)$。官方笔记给出的完整形式（其式 4）还带一条从输入直连输出的旁路：

$$\hat{y} = \mathrm{softmax}\left(W^{(2)} \tanh(W^{(1)} x + b^{(1)}) + W^{(3)} x + b^{(3)}\right)$$

按官方笔记对这组公式的注解：$W^{(1)}$ 作用在输入词向量上，$W^{(2)}$ 作用在隐层上，$W^{(3)}$ 是词向量直连输出的旁路（原论文图里的虚线箭头）——输入词向量同时被隐层和输出层两处使用，这正是「分布式表示 + 概率函数」联合训练的含义。

相比 n-gram 的进步：没有稀疏问题（相近的上下文通过词向量共享统计强度），也不必存下所有见过的 n-gram。遗留问题依旧扎手：窗口固定且太小；扩大窗口就得扩大 $W$；窗口再大也永远不够大；$x^{(1)}$ 与 $x^{(2)}$ 在 $W$ 里乘的是完全不同的权重列——对输入位置的处理毫无对称性。我们需要一个能处理任意长度输入的神经架构。

## 循环神经网络：同一组权重反复使用

**循环神经网络（recurrent neural network，RNN）**的核心思想只有一句话：**同一组权重 $W$ 反复使用**。每个时间步 $t$，隐状态 $h_t$ 由两路输入决定：上一步的隐状态 $h_{t-1}$（乘循环权重 $W^{(hh)}$）和当前输入 $x_t$（乘输入权重 $W^{(hx)}$），过非线性后写进 $h_t$；输出层再把 $h_t$ 经 $W^{(S)}$ 映到词表做 softmax：

$$h_t = \sigma\left(W^{(hh)} h_{t-1} + W^{(hx)} x_t\right)$$

$$\hat{y}_t = \mathrm{softmax}\left(W^{(S)} h_t\right)$$

各量的维度（按官方笔记）：输入 $x_t \in \mathbb{R}^d$ 是第 $t$ 步的词向量；$W^{(hx)} \in \mathbb{R}^{D_h \times d}$；$W^{(hh)} \in \mathbb{R}^{D_h \times D_h}$；$h_{t-1} \in \mathbb{R}^{D_h}$，其中 $h_0 \in \mathbb{R}^{D_h}$ 是隐状态的初始化向量；$W^{(S)} \in \mathbb{R}^{|V| \times D_h}$，$\hat{y} \in \mathbb{R}^{|V|}$。要点在于 $W^{(hh)}$ 与 $W^{(hx)}$ 在每个时间步**共享**：参数量与输入长度无关——对比 n-gram，模型大小也不随语料增长（1000 维隐层的 $W^{(hh)}$ 就是一个 1000×1000 的矩阵，语料再大也不变）；运行时开销与句长成正比，$k$ 个词的句子要存 $k$ 份隐状态。

落到 RNN 语言模型的画法上（官方笔记的图 5）：one-hot 的 $x_t$ 先经词嵌入层 $E$ 变成 $e^{(t)}$，隐状态从 $h_0$ 起步，一路算到句尾，每个位置都对词表做一次 softmax。整套输入可以远长于固定窗口的 4–5 个词。官方图里的记号略有出入——$W^{(hh)}$ 记作 $W_h$、$W^{(hx)}$ 记作 $W_e$、$W^{(S)}$ 记作 $U$——一回事。

循环前向的数值小例（Python 实算）：取标量隐状态、$h_t = \tanh(0.5\, h_{t-1} + x_t)$，$h_0 = 0$，输入 $x_1 = 1$、$x_2 = 0$。则 $h_1 = \tanh(1) \approx 0.7616$；$h_2 = \tanh(0.5 \times 0.7616) \approx 0.3634$。这个两行小例说清两件事：$x_2 = 0$ 的那一步，隐状态仍然带着 $x_1$ 的余温——这就是「循环」的意义；同时信号每步都在变弱——这是梯度消失的前向伏笔。

- 优点：能处理任意长度的输入序列；模型大小不随输入序列变长而增大；第 $t$ 步的计算（理论上）可以利用许多步之前的信息；每个时间步用同一组权重，对输入的处理天然对称。
- 缺点：循环计算是串行的，无法并行，训练慢；实践中很难真正利用很多步之前的信息——梯度消失与梯度爆炸问题，见后文。

| | n-gram 语言模型 | 固定窗口神经 LM | RNN 语言模型 |
| --- | --- | --- | --- |
| 上下文窗口 | $n-1$ 个词，实际 $n \le 5$ | 固定小窗口 | 理论上无限长 |
| 模型大小 | 存所有 n-gram 计数，随语料增长 | $W$ 随窗口增大 | 固定，与输入长度无关 |
| 稀疏性 | 严重：未见即概率 0 | 无 | 无 |
| 位置处理对称性 | 无此概念 | 各位置权重完全不同 | 每步同一组权重 |
| 主要短板 | 窗口小、存储大 | 窗口小、$W$ 膨胀 | 串行慢、远距依赖难学 |

别把 RNN 和语言模型划等号：RNN 是一族「逐步读入任意长度序列、每步共享权重、可在每步或末尾输出」的架构，语言建模只是它的用途之一。其他经典用途：**序列标注**（词性标注、命名实体识别——每步输出一个标签）；**句子分类**（如情感分类——把句子编码成向量再接分类器，句子编码可用最后一步的隐状态，通常更好用的是所有时间步隐状态的逐元素 max 或 mean）；**编码器模块**（问答、机器翻译等更大系统里把问题或源句编码成向量）。还有**条件语言模型（conditional language model）**：把别的信号（比如语音特征）作为条件接进 RNN-LM 来生成文本——这正是下一讲 Seq2Seq 的伏笔。

官方幻灯片给条件语言模型画了个雏形：语音识别里，声学信号先提出候选，RNN-LM 在「文本历史 + 声学条件」下继续生成——输入一段音频，输出「what's the weather」。语言模型不再只条件于前词，还条件于别的模态；把「别的模态」换成「源句的编码」，就得到下一讲的 seq2seq。

## 训练 RNN 语言模型：交叉熵、教师强制与困惑度

训练流程：把大语料（词序列）喂给 RNN-LM，每个位置 $t$ 都算出输出分布 $\hat{y}^{(t)}$，即给定前文预测下一个词的分布；每个位置的损失是预测分布与真实下一词（one-hot 向量 $y^{(t)}$）之间的**交叉熵（cross entropy）**：

$$J^{(t)}(\theta) = -\sum_{j=1}^{|V|} y_{t,j} \log \hat{y}_{t,j}$$

$$J = \frac{1}{T} \sum_{t=1}^{T} J^{(t)}(\theta) = -\frac{1}{T} \sum_{t=1}^{T} \sum_{j=1}^{|V|} y_{t,j} \log \hat{y}_{t,j}$$

逐位置看（语料 the students opened their exams …）：第 1 步的损失就是模型给 "students" 的负对数概率，第 2 步是 "opened"，第 3 步是 "their"，第 4 步是 "exams"……$y^{(t)}$ 是 one-hot 时，$J^{(t)} = -\log \hat{y}^{(t)}$ 恰是真实词上的负对数概率。注意训练时每个位置的输入都是语料里的**真实**词、不是模型自己采样的词——这叫**教师强制（teacher forcing）**；整句各步损失相加即句级损失。全语料一次性算损失与梯度在内存上不可行，实践按随机梯度下降（SGD）的规矩来：把一句（实际是一批句子）当一个 minibatch，算损失与梯度、更新权重，再换下一批。

句级损失的算例（Python 实算）：模型在 the students opened their exams 上给四个真实词的概率分别是 0.4、0.3、0.2、0.1，则逐词信息量为 1.322、1.737、2.322、3.322 比特，句级平均 $J \approx 2.176$ 比特/词，困惑度 $\mathrm{PPL} = 2^{2.176} \approx 4.52$——训练要做的就是把这个数压下去。

### 困惑度：语言模型的标准指标

语言模型的标准评测指标是**困惑度（perplexity，PPL）**：模型对测试语料的「按词数归一化的逆概率」。它与上面的损失直接挂钩——等于平均每词交叉熵的 2 的幂（官方笔记的式 9）：

$$\mathrm{PPL} = 2^{J}$$

$$\mathrm{PPL} = \left(\prod_{t=1}^{T} \frac{1}{P(w_t \mid w_1, \dots, w_{t-1})}\right)^{1/T}$$

换算口径要留意：$J$ 里的对数取 2 为底（单位比特）时，$\mathrm{PPL} = 2^{J}$；若公式里用自然对数，同一关系写成 $\mathrm{PPL} = e^{J}$。直觉：困惑度可以读成「模型在每个位置相当于在多少个等概率候选之间犹豫」，越低越好。算例 1：模型每步都给真实词 0.4 的概率，则每词交叉熵 $-\log_2 0.4 \approx 1.322$ 比特，$\mathrm{PPL} = 2^{1.322} = 2.5 = 1/0.4$。算例 2（沿用上面 Reuters 的采样链）：三个位置的预测概率 0.077、0.308、0.018，逐词信息量约 3.699、1.699、5.796 比特，平均 $J \approx 3.731$ 比特/词，$\mathrm{PPL} = 2^{3.731} \approx 13.28$。算例 3：若模型把概率均匀撒在 $|V|$ 个词上，$\mathrm{PPL} = |V|$——均匀模型毫无信息量。历史上 RNN 把语言模型的困惑度显著压到 n-gram 之下（Facebook 的十亿词语言模型实验：从 n-gram 到越来越复杂的 RNN，困惑度逐级下降）。

从定义到 $2^J$ 的推导一行写完：$\mathrm{PPL} = \left(\prod_t 1/P(w_t \mid \cdots)\right)^{1/T} = 2^{\frac{1}{T} \sum_t \left(-\log_2 P(w_t \mid \cdots)\right)} = 2^{J}$——「逆概率的几何平均」与「平均比特数的 2 的幂」是同一件事的两种读法。把上面几个算例排成表：

| 模型行为 | 每词交叉熵 $J$ | 困惑度 |
| --- | --- | --- |
| 每步都给真实词 0.4 | 1.322 比特 | 2.5 |
| Reuters 采样链（0.077 / 0.308 / 0.018） | 3.731 比特 | 13.28 |
| 均匀撒在 $|V| = 50000$ 上 | 15.61 比特 | 50000 |

同一条 Reuters 链换自然对数再验一遍（Python 实算）：$J_{\ln} \approx 2.586$ 奈特/词，$\mathrm{PPL} = e^{2.586} \approx 13.28$——与比特口径殊途同归。

### 采样生成：让 RNN 写文本

与 n-gram 完全一样，RNN 语言模型也能靠反复采样生成文本（官方说法 generating rollouts）：从句首记号 BOS 开始，每步从 $\hat{y}^{(t)}$ 里采样一个词，把采样到的词当作下一步的输入，直到采样出句末记号 EOS。官方幻灯片的小例子：

| 步骤 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| 输入 | BOS | my | favorite | season | is | spring |
| 采样输出 | my | favorite | season | is | spring | EOS |

写成伪代码（BOS/EOS 即句首、句末记号）：

```text
h = h_0, words = [BOS]
while True:
    y_hat = softmax(W_S * h)
    w = sample(y_hat)
    if w == EOS: break
    words.append(w)
    h = sigma(W_hh * h + W_hx * E[w])
```

在什么文本上训练，就能生成什么风格的文本。官方展示过四个「找乐子」的例子：奥巴马演讲、哈利波特、菜谱，以及一个**字符级（character-level）** RNN-LM（预测下一个字符）生成的油漆色号。这些例子既说明 RNN-LM 学到了局部语法与风格，也暴露了它长距一致性的短板——而这正是下面两节的主题。

把训练与生成放在一起看，每步输入的来源不同，这是初学者最容易混的一点：

| 阶段 | 每步输入来源 | 用途 |
| --- | --- | --- |
| 训练 | 语料里的真实前词（教师强制） | 算损失、反向传播 |
| 生成/测试 | 模型自己上一步的输出（采样或 argmax） | 滚动生成文本 |

### 训练常识速览：正则化、dropout 与工程细节

官方幻灯片在本讲开头还补了一组训练常识。第一是过拟合的形状：模型「功率」越大，训练误差一路降，测试误差却先降后升——经典视角叫「防过拟合」；官方课程的新口径是：我们要的正是这种大模型，目标是训练损失低、泛化也好，手段是正则化。L2 正则把 $\lambda \|\theta\|^2$ 加进损失，压住过大的权重。

第二是 **dropout**（Srivastava et al., 2012/2014）：训练时对每个神经元的输入按概率 $p$（常取 0.5）随机置 0，测试时把权重乘以 $1 - p$ 折算（通常输入层只丢约 15% 或不丢）。直觉是防「特征合谋」（feature co-adaptation）：一个特征不能只在某些别的特征在场时才有用；在单层网络里，它相当于介于朴素贝叶斯（各特征权重独立定）与逻辑回归（所有权重在彼此在场时一起定）之间的中间态，也可以看成一种模型 bagging（ensemble）。

第三是工程细节。**向量化**：同样的计算，写成 Python for 循环要 639 µs，拼成矩阵一次乘只要 53.8 µs（官方幻灯片的数据，快约 12 倍）；GPU 上收益 1–2 个数量级。**参数初始化**：权重要用小的随机值而不是全零（全零对称、学不出分工）；隐层偏置初始化为 0；Xavier 初始化让方差随扇入、扇出调。**优化器**：朴素 SGD 常常就够用，但要手调学习率（比如每 k 轮减半）；图省事可用按参数自适应的优化器——Adagrad（爱「早停」）、RMSprop、Adam（稳妥起点，初始学习率约 0.001）、AdamW、NAdamW（对词向量与速度更友好）。

## 沿时间反向传播（BPTT）与梯度裁剪

### 对重复出现的权重，梯度求和

RNN 的 $W$ 在每个时间步都出现一次。按多元链式法则，**对重复权重的梯度，等于它每次出现处梯度之和**。总误差先按时间步累加：

$$\frac{\partial E}{\partial W} = \sum_{t=1}^{T} \frac{\partial E_t}{\partial W}$$

把 $T = 3$ 的计算图展开写直白：$J$ 由 $\hat{y}_3$ 算出，$\hat{y}_3$ 只依赖 $h_3$；$h_3$ 依赖 $(h_2, x_3)$、$h_2$ 依赖 $(h_1, x_2)$、$h_1$ 依赖 $(h_0, x_1)$——$W$ 在三处各出现一次：

$$J \leftarrow \hat{y}_3 \leftarrow h_3, \qquad h_3 \leftarrow (h_2, x_3), \qquad h_2 \leftarrow (h_1, x_2), \qquad h_1 \leftarrow (h_0, x_1)$$

于是 $\partial J / \partial W$ 是三条路径之和：一步路径（$h_3 \to W$）、两步路径（$h_3 \to h_2 \to W$）、三步路径（$h_3 \to h_2 \to h_1 \to W$）。最长的那条里就有 $\partial h_3 / \partial h_1$ 型的连乘——下面专门算它。

其中每个时间步的误差沿链式法则展开，跨过「第 $k$ 步隐状态 → 第 $t$ 步输出」的整条路径；对所有更早的 $k$ 再求和：

$$\frac{\partial E_t}{\partial W} = \sum_{k=1}^{t} \frac{\partial E_t}{\partial y_t} \frac{\partial y_t}{\partial h_t} \frac{\partial h_t}{\partial h_k} \frac{\partial h_k}{\partial W}$$

跨步雅可比 $\partial h_t / \partial h_k$ 是区间 $[k, t]$ 内每步雅可比的**连乘**——对区间里所有隐层反复用链式法则（$h \in \mathbb{R}^{D_n}$ 时每个因子是一个雅可比矩阵）：

$$\frac{\partial h_t}{\partial h_k} = \prod_{j=k+1}^{t} \frac{\partial h_j}{\partial h_{j-1}} = \prod_{j=k+1}^{t} W^{\top} \, \mathrm{diag}\left[f'(h_{j-1})\right]$$

把连乘算成数（沿用上面标量小例 $h_t = \tanh(0.5\, h_{t-1} + x_t)$，Python 实算）：$f'(h) = 1 - h^2$，故 $f'(h_1) = 1 - 0.7616^2 \approx 0.4200$、$f'(h_2) = 1 - 0.3634^2 \approx 0.8679$；$\partial h_3 / \partial h_1 = (0.5 \times 0.4200) \times (0.5 \times 0.8679) \approx 0.091$——只隔两步，梯度就掉了约一个数量级。间隔越长，掉得越狠；这正是下一小节那条指数界的样子。

从 $i = t$ 一路反传到 $0$、边走边累加梯度——这个算法叫**沿时间反向传播（backpropagation through time，BPTT）**（Werbos 1988 及其他人）。实践中出于效率常做**截断**：只回传约 20 个时间步（truncated BPTT）。

### 连乘为什么会消失、会爆炸

每个因子的范数有上界：$\|W\| \le \beta_W$，$\|\mathrm{diag}[f'(h)]\| \le \beta_h$（sigmoid 非线性的导数范数至多为 1，更紧的逐点界是 $\sigma'(x) \le 0.25$）。于是跨步雅可比的范数被指数式夹住：

$$\left\| \frac{\partial h_j}{\partial h_{j-1}} \right\| \le \beta_W \beta_h$$

$$\left\| \frac{\partial h_t}{\partial h_k} \right\| \le \prod_{j=k+1}^{t} \left\| \frac{\partial h_j}{\partial h_{j-1}} \right\| \le \left(\beta_W \beta_h\right)^{t-k}$$

若 $\beta_W \beta_h < 1$，$t - k$ 一大，$(\beta_W \beta_h)^{t-k}$ 指数级趋 0——远处传来的梯度信号被压到听不见，权重实际只按近处效应更新；若 $\beta_W \beta_h > 1$，则指数级放大，一步更新直接把参数打飞。给个数量级（下表数字用 Python 实算）：

| 间隔 $t-k$ | 因子上界 0.9：$0.9^{\,t-k}$ | 因子上界 1.1：$1.1^{\,t-k}$ |
| --- | --- | --- |
| 10 | 0.3487 | 2.5937 |
| 20 | 0.1216 | 6.7275 |
| 50 | 0.0052 | 117.39 |

官方笔记的对照句：句 1「Jane walked into the room. John walked in too. Jane said hi to ___」；句 2 是同样开头结尾、中间塞了一大段无关叙述。两句都该预测 John——第二个出场的人，且出现在很多步之前。实践里普通 RNN 更容易答对短句：反向传播时早期时间步的梯度贡献沿途衰减，长句里 John 的信号传不到。爆炸（overflow、NaN）在运行时立刻暴露；**消失却是静默的**——你分不清「数据里本来没有这种依赖」和「依赖存在、但模型学不到」。

### 梯度裁剪：爆炸的工程解

爆炸的解法简单而有效：**梯度裁剪（gradient clipping）**——Mikolov 最早提出的启发式，Pascanu et al. (2013) 给出系统分析。若梯度的范数超过阈值，就按比例缩回阈值以内：**方向不变、步长变小**。

```text
g_hat = dE/dW
if norm(g_hat) >= threshold:
    g_hat = (threshold / norm(g_hat)) * g_hat
```

算例：梯度 $g = (6, 8)$，$\|g\| = 10$，阈值取 5。$10 \ge 5$，缩放系数 $5/10 = 0.5$，裁剪后 $g = (3, 4)$，范数恰好 5，方向与原梯度完全一致。几何直觉（Pascanu 的误差曲面图）：小 RNN 的误差曲面上有高曲率的「墙」，不裁剪的 SGD 撞上墙会被弹到曲面另一头的远处（实线轨迹），裁剪后则贴着墙回到原梯度景观附近（虚线轨迹）。官方总结：**记得裁剪很重要，但爆炸是容易解决的问题**；真正的硬骨头是消失——普通 RNN 的隐状态每步都被整体重写，信息难以长期保存。官方笔记给过两个直接缓解：把 $W^{(hh)}$ 初始化成单位矩阵、用 ReLU 代替 sigmoid（导数取 0 或 1，梯度回传不再被压扁）。根治手段是给网络一块「只做加法、不被重写」的独立记忆——下一讲的 LSTM。

站内作业联动：下一页的编码器–解码器、官方作业 4（站内条目「作业 3：机器翻译」）的训练循环，用的正是本页这套组合——教师强制喂真实前词、逐步交叉熵、逐批反向传播、裁剪防爆。把 BPTT 与裁剪想明白，你才看得懂作业里那条训练曲线为什么抖、该调什么。

## 总结

本讲要点：

- 语言建模就是「预测下一个词」，整段文本的概率由链式法则分解成逐步的条件概率；GPT-3 就是一个语言模型。
- n-gram LM 用马尔可夫假设加计数比：稀疏（未见即 0，靠平滑与回退缓解）与存储两大问题，决定了实践中 $n \le 5$。
- 固定窗口神经 LM（Bengio 2003）消掉稀疏，但窗口太小、权重不对称；RNN 用「同一组权重反复使用」换来任意长度输入与固定参数量。
- 训练是逐步交叉熵加教师强制，按句级 minibatch 做 SGD；评测看困惑度，$\mathrm{PPL} = 2^{J}$，即平均每词比特数的 2 的幂，越低越好。
- BPTT 对重复出现的权重求和；跨步雅可比的连乘被 $(\beta_W \beta_h)^{t-k}$ 夹住——小于 1 消失、大于 1 爆炸。
- 爆炸用梯度裁剪解决（方向不变、步长变小）；消失要改架构——给网络一块只做加法的独立记忆，那是下一讲的 LSTM 与本页之外更深的思想（残差、注意力）的起点。

## 延伸阅读

- Bengio et al.：[A Neural Probabilistic Language Model](https://www.jmlr.org/papers/volume3/bengio03a/bengio03a.pdf)（神经语言模型开山之作）。
- Mikolov et al.：[Recurrent neural network based language model](https://www.fit.vutbr.cz/research/groups/speech/publi/2010/mikolov_interspeech2010_IS100722.pdf)（RNN-LM 的起点，也是梯度裁剪首次出现的地方）。
- Pascanu et al.：[On the difficulty of training Recurrent Neural Networks](http://proceedings.mlr.press/v28/pascanu13.pdf)（梯度爆炸/消失与裁剪的系统分析）。
- Karpathy：[The Unreasonable Effectiveness of Recurrent Neural Networks](https://karpathy.github.io/2015/05/21/rnn-effectiveness/)（RNN-LM 生成文本的经典博客）。
- Jozefowicz et al.：[An Empirical Exploration of Recurrent Network Architectures](https://proceedings.mlr.press/v37/jozefowicz15.pdf)（上百种 RNN 单元的消融：LSTM 与 GRU 谁更好）。
- Jurafsky & Martin：[Speech and Language Processing，n-gram 语言模型一章](https://web.stanford.edu/~jurafsky/slp3/3.pdf)（官方参考教材的对应章节）。
- Facebook AI：[Building an efficient neural language model over a billion words](https://research.fb.com/building-an-efficient-neural-language-model-over-a-billion-words/)（n-gram 到 RNN 困惑度逐级改善的出处）。
