# LSTM、GRU 与 Seq2Seq

> 本页整理翻译自 Stanford CS224n 官方讲义笔记（2019 版 Note 5《Language Models, RNN, GRU and LSTM》后半：LSTM 与 GRU；2019 版 Note 6《Neural Machine Translation, Seq2seq and Attention》的 Seq2Seq 与子词部分）与 Winter 2023 第 6 讲幻灯片《LSTM RNNs and Neural Machine Translation》（© 斯坦福 CS224n 课程组，官方声明欢迎使用并致谢）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。

本页接着上一讲往下走：先把「梯度为什么会消失」从表象推到根源（连乘的雅可比矩阵），再用两套门控单元（LSTM、GRU）把记忆改成加法更新；然后把上一讲的语言模型升级成条件语言模型——编码器–解码器的 Seq2Seq，最后解决大词表问题（BPE 子词）。学完本页，你就能读懂官方幻灯片结尾那句「stacked bidirectional LSTMs with residual connections and self-attention」的前一半。

## 梯度消失的根源：连乘的导数

上一讲看到了表象：普通 RNN 里梯度会指数级缩小或放大，爆炸可以裁剪，消失裁剪不了。这一节把成因讲透，下一节才好理解 LSTM 为什么长成那样。普通 RNN 的隐状态每一步都被**整体重写**：$h_t = \sigma(W^{(hh)} h_{t-1} + W^{(hx)} x_t)$——想要长程传递的信息只能寄居在对 $W^{(hh)}$ 的反复相乘里。取最简的**线性情形**（把非线性换成恒等函数）做推导骨架：

$$\frac{\partial h_t}{\partial h_k} = \prod_{j=k+1}^{t} \frac{\partial h_j}{\partial h_{j-1}} = \prod_{j=k+1}^{t} W^{(hh)} = \left(W^{(hh)}\right)^{t-k}$$

这正是上一讲的连乘，在线性情形下能看得一清二楚：连乘就是**同一个矩阵取幂**。把 $W^{(hh)}$ 按特征向量基分解 $W^{(hh)} = Q\, \mathrm{diag}(\lambda_1, \dots, \lambda_n)\, Q^{-1}$，幂运算就变成每个特征方向独立地按特征值的幂缩放：

$$\left(W^{(hh)}\right)^{t-k} = Q\, \mathrm{diag}\left(\lambda_1^{\,t-k}, \dots, \lambda_n^{\,t-k}\right) Q^{-1}$$

算个 2×2 的数（Python 实算）：$W = \mathrm{diag}(0.9, 1.2)$，初始 $h = (1, 1)$。50 步之后，第一维剩 $0.9^{50} \approx 0.005$，第二维长成 $1.2^{50} \approx 9100$——同一个网络里，一部分方向在消失、另一部分在爆炸。训练信号被大特征值方向绑架，小特征值方向上的参数基本学不到东西。

若所有特征值的绝对值都小于 1，$t - k$ 增大时每个分量都指数级趋于 0——**梯度消失**；若存在大于 1 的特征值，对应分量指数级膨胀——**梯度爆炸**（这是充分条件而非必要条件）。非线性情形结论本质相同，只是证明需要激活导数的范数满足一个与维度相关的足够小的界（大致是 $\beta_h \|W\| < 1$ 的形式）。数值直观（上一讲同款）：因子 0.9 连乘 50 步只剩 $0.9^{50} \approx 0.005$，因子 1.1 连乘 50 步放大到约 117 倍。

后果，用官方的语言模型例子说：训练句「When she tried to print her tickets, she found that the printer was out of toner. She went to the stationery store to buy more toner. It was very overpriced. After installing the toner into the printer, she finally printed her ___」。要从这个训练样例学到东西，RNN-LM 必须把第 7 步的 tickets 与句尾的目标词关联起来；梯度太小，这个依赖就学不到——测试时也就预测不出同类长距依赖。官方给的经验法则（a vague rule-of-thumb）：实践中一个普通 RNN 只能「条件到」约 7 个词之前；换成 LSTM，约 100 步。

消失/爆炸不是 RNN 独有的病：链式法则的连乘在前馈网络、卷积网络里同样作祟，层数一深，低层就学得极慢。深度视觉网络的解法是**把梯度通路接直**：残差连接（ResNet 的 skip connection——恒等连接默认保信息，深网因此好训得多）、稠密连接（DenseNet——每层直连后面所有层）、高速路连接（HighwayNet——仿 LSTM 的门控恒等通路）。RNN 尤其不稳，因为它是**同一个 $W$ 被反复相乘**（Bengio et al. 1994）。爆炸可以裁剪了事；消失要动架构——能不能给网络一块「另立账户、只做加法、不被重写」的记忆？这正是 LSTM 的出发点。

把「病与药」整理成一张表，后文都按这张表展开：

| 病 | 药 | 出场处 |
| --- | --- | --- |
| 梯度爆炸 | 梯度裁剪（方向不变、步长变小） | 上一讲 |
| 梯度消失 | 门控 + 加法记忆（LSTM / GRU） | 本页 |
| 梯度消失 | 残差 / 稠密 / 高速连接 | 深层前馈与卷积网络 |
| 远距依赖 | 更直接的线性通路：注意力等 | 下一讲起 |

## LSTM：可读、可擦、可写的细胞状态

**长短期记忆网络（Long Short-Term Memory，LSTM）**由 Hochreiter 与 Schmidhuber 在 1997 年提出，就是冲着梯度消失来的；现代形态的关键零件——**忘记门**——来自 Gers et al. (2000)《Learning to Forget》；直到 Graves 约 2006 年的工作（同期他还发明了语音识别的 CTC）才被认可，2013 年 Hinton 把它带进 Google 后才真正流行。结构上：每个时间步 $t$ 有**隐状态** $h_t$ 和**细胞状态（cell state）** $c_t$，都是 $n$ 维向量。细胞存长期信息；LSTM 对细胞做三种操作——读（read）、擦（erase）、写（write）——概念上像计算机的 RAM。三种操作各配一个**门（gate）**：门也是 $n$ 维向量，每个元素取值 0（全关）到 1（全开），且由当前上下文动态算出。全套方程：

实战战果与退场：2013–2015 年，LSTM 在手写识别、语音识别、机器翻译、句法分析、图像描述、语言建模等任务上接连拿下当时的最优结果，一度成为绝大多数 NLP 任务的主导架构；2019 年起 Transformer 全面接管。官方用 WMT 评测报告的词频说明换岗速度：2014 年 0 个 NMT 系统；2016 年 "RNN" 被提到 44 次且这些系统获胜；2019 年 "RNN" 只剩 7 次，"Transformer" 有 105 次。

$$i_t = \sigma(W^{(i)} x_t + U^{(i)} h_{t-1})$$

$$f_t = \sigma(W^{(f)} x_t + U^{(f)} h_{t-1})$$

$$o_t = \sigma(W^{(o)} x_t + U^{(o)} h_{t-1})$$

$$\tilde{c}_t = \tanh(W^{(c)} x_t + U^{(c)} h_{t-1})$$

$$c_t = f_t \circ c_{t-1} + i_t \circ \tilde{c}_t$$

$$h_t = o_t \circ \tanh(c_t)$$

读方程的顺序：前四行说明输入门、忘记门、输出门与候选新记忆都由同一对输入 $(x_t, h_{t-1})$ 经各自独立的权重矩阵算出；第五行是细胞的加法更新；第六行决定暴露多少。LSTM 要学的参数就是四套矩阵 $\{W^{(\ast)}, U^{(\ast)}\}$（$\ast \in \{i, f, o, c\}$），训练仍走上一讲那套反向传播。

$\sigma$ 是 sigmoid（三个门的取值都落在 0–1），$\circ$ 是逐元素（Hadamard）积。官方笔记把这套方程拆成五个阶段来读：

- **新记忆生成（new memory generation）**：$\tilde{c}_t$ 把新词 $x_t$ 与旧隐状态 $h_{t-1}$ 综合成「在上下文过去的眼光下，这个新词的摘要」。
- **输入门（input gate）** $i_t$：新记忆生成阶段并不检查新词值不值得记，输入门补上这一问——由 $x_t$ 与 $h_{t-1}$ 判断输入是否值得保留，用来给新记忆放行。
- **忘记门（forget gate）** $f_t$：不管新词，只评估**过去的**细胞状态 $c_{t-1}$ 对当前记忆的计算还有没有用。
- **最终记忆生成**：按 $f_t$ 遗忘旧细胞、按 $i_t$ 放行新记忆，两个结果相加得到 $c_t$。
- **输出门/暴露门（output/exposure gate）** $o_t$：GRU 里没有的门，把「细胞里存了什么」与「隐状态暴露什么」分开——隐状态参与 LSTM 每一个门的计算，不必把 $c_t$ 全部亮出去；$o_t$ 决定 $\tanh(c_t)$ 的哪些部分进入 $h_t$。

四种极端门控组合下细胞状态的行为（$\circ$ 为逐元素积，同一维上讨论）：

| 门控情形 | 细胞行为 |
| --- | --- |
| $f_t = 1, i_t = 0$ | $c_t = c_{t-1}$：原样保存 |
| $f_t = 0, i_t = 1$ | $c_t = \tilde{c}_t$：完全改写为新记忆 |
| $f_t = 1, i_t = 1$ | $c_t = c_{t-1} + \tilde{c}_t$：累加 |
| $f_t = 0, i_t = 0$ | $c_t = 0$：清空 |

为什么这就治好了消失？关键就在 $c_t$ 更新式里那个**加号**：细胞状态是「加法式」更新，不是每步被矩阵重写。若某一维的忘记门 $f_t = 1$、输入门 $i_t = 0$，则该维的 $c_t = c_{t-1}$，信息**原样长期保存**；梯度沿加法通路回传时逐元素乘 $f_t$，不再被同一个矩阵反复相乘。普通 RNN 得「学会」一组恰好能保信息的 $W^{(hh)}$，LSTM 默认就能保。实践效果：能记住的跨度从约 7 步提升到约 100 步。数值小例（标量细胞）：$c_{t-1} = 2$，候选新记忆 $\tilde{c}_t = 1$，$f_t = 0.9$，$i_t = 0.2$，则 $c_t = 0.9 \times 2 + 0.2 \times 1 = 2.0$；若 $f_t = 1$、$i_t = 0$，则 $c_t = c_{t-1} = 2$ 纹丝不动。

再从梯度角度把这个「+」看穿：$c_t = f_t \circ c_{t-1} + i_t \circ \tilde{c}_t$ 里，$c_{t-1}$ 所在加法槽位的偏导数恰好是 $\mathrm{diag}(f_t)$——梯度沿细胞通路回传时逐元素乘 $f_t$，门保持在 1 附近就不衰减；而普通 RNN 的对应槽位乘的是整个矩阵 $W^{(hh)}$，正是前面算过的 $(\beta_W \beta_h)^{t-k}$ 连乘。

## GRU：两个门的简化

**门控循环单元（Gated Recurrent Unit，GRU）**与 LSTM 同一思想——更复杂的激活单元让 RNN 有更持久的记忆、更容易抓长距依赖——但结构更省。方程（官方笔记版）：

$$z_t = \sigma(W^{(z)} x_t + U^{(z)} h_{t-1})$$

$$r_t = \sigma(W^{(r)} x_t + U^{(r)} h_{t-1})$$

$$\tilde{h}_t = \tanh(r_t \circ U h_{t-1} + W x_t)$$

$$h_t = (1 - z_t) \circ \tilde{h}_t + z_t \circ h_{t-1}$$

官方笔记的四阶段解读：

- **新记忆生成**：$\tilde{h}_t$ 把新输入词 $x_t$ 与旧隐状态 $h_{t-1}$ 综合成新记忆。
- **重置门（reset gate）** $r_t$：决定旧隐状态 $h_{t-1}$ 对新记忆 $\tilde{h}_t$ 多重要；若旧状态与眼下无关，重置门可以把它整个抹掉。
- **更新门（update gate）** $z_t$：决定旧隐状态原样向前传多少——$z_t \approx 1$ 时 $h_t$ 几乎照抄 $h_{t-1}$；$z_t \approx 0$ 时几乎全部换成新记忆 $\tilde{h}_t$。
- **隐状态**：$h_t$ 在更新门的调配下混合新旧。

数值小例（Python 实算）：$z_t = 0.7$、$h_{t-1} = 1$、$\tilde{h}_t = 2$，则 $h_t = (1 - 0.7) \times 2 + 0.7 \times 1 = 1.3$——七分旧、三分新。

与 LSTM 对照：GRU 没有独立的细胞状态（记忆与隐状态合一）、没有输出门，参数更少、训练更快；$h_t = (1 - z_t) \circ \tilde{h}_t + z_t \circ h_{t-1}$ 同样是「加法式」更新，梯度通路同样直。二者在大量任务上表现相当，选择常凭算力与口味；官方作业与讲义都以 LSTM 为主力。门控参数（$W$、$U$ 及各带上标 $(r)$、$(z)$ 的矩阵）仍走同一套反向传播训练。

数一数要学的循环矩阵套数（每套含输入侧 $W$ 与循环侧 $U$；Python 实算）：普通 RNN 2 套（$W^{(hh)}$、$W^{(hx)}$），GRU 3 套（更新门、重置门、新记忆），LSTM 4 套（$i$、$f$、$o$、$c$）。同维度下 GRU 比 LSTM 省四分之一的循环参数、比普通 RNN 多一半——更持久的记忆不是白来的。

至于 LSTM 的输出门为何在 GRU 里消失了：LSTM 用输出门把「细胞存了什么」与「隐状态暴露什么」分开；GRU 干脆让隐状态本身就是记忆——既然不分离，也就不需要这道门。两套设计殊途同归：都把「记忆的更新」做成加法。

从梯度角度，GRU 与 LSTM 同构：$h_t = (1 - z_t) \circ \tilde{h}_t + z_t \circ h_{t-1}$ 里，$h_{t-1}$ 所在加法槽位的偏导数恰好是 $\mathrm{diag}(z_t)$——更新门保持在 1 附近，信息与梯度都直通。

| | LSTM | GRU |
| --- | --- | --- |
| 门 | 输入门、忘记门、输出门（3 个） | 更新门、重置门（2 个） |
| 记忆载体 | 独立细胞状态 $c_t$，加法更新 | 隐状态即记忆，混合更新 |
| 输出门 | 有：细胞内容与隐状态暴露分离 | 无 |
| 参数量 | 更多 | 更少、更快 |
| 长距保持 | 约 100 步量级 | 与 LSTM 相当 |

## 双向与多层 RNN

### 双向 RNN

动机（官方例子）：情感分类「the movie was terribly exciting」。只读左边的单向 RNN 在 terribly 处的隐状态只含左上下文（the movie was）——按惯例 terribly 该是贬义；但右邻的 exciting 才把它的语义从否定翻成肯定。位置 $t$ 的**上下文表示（contextual representation）**应当左右兼顾。

机制：两条**权重各自独立**的 RNN，一条从 $x_1$ 正向读到 $x_T$，一条从 $x_T$ 反向读回 $x_1$；双向 RNN 在位置 $t$ 的隐状态定义为两条隐状态的拼接 $h_t = [\overrightarrow{h}_t; \overleftarrow{h}_t]$，它概括了位置 $t$ 周围的过去与未来，直接交给网络的后续部分：

$$\overrightarrow{h}_t = f\left(\overrightarrow{W} x_t + \overrightarrow{V} \overrightarrow{h}_{t-1} + \overrightarrow{b}\right)$$

$$\overleftarrow{h}_t = f\left(\overleftarrow{W} x_t + \overleftarrow{V} \overleftarrow{h}_{t+1} + \overleftarrow{b}\right)$$

$$\hat{y}_t = g\left(U h_t + c\right) = g\left(U [\overrightarrow{h}_t; \overleftarrow{h}_t] + c\right)$$

代价是内存与参数翻倍（两套 $W$、$V$、$b$）。使用有前提：**必须能拿到完整输入序列**。所以双向 RNN **不适用于语言建模**（LM 每步只有左边可见）；而任何「编码」场景——命名实体识别、问答、翻译的编码器——默认都该用上；BERT 里的 B 就是 bidirectional。

顺带一提（官方笔记 notes06 的说法）：双向编码器传给解码器的「最终隐状态」也按左右两个方向拼接 $[h^{(f)}; h^{(b)}]$——所以本页第五节的 seq2seq 编码器随手就能换成双向的，这正是官方扩展 IV。

哪些任务能吃到双向的红利，一张表说清（判断标准就一条：算第 $t$ 步时能不能看到完整输入）：

| 任务 | 能否双向 | 原因 |
| --- | --- | --- |
| 语言建模 | 不能 | 生成时只有左上下文 |
| 词性标注 / NER | 能 | 整句可见，标签要参考右邻 |
| 翻译 / QA 的编码器 | 能 | 源句整句可见（官方扩展 IV） |
| 翻译的解码器 | 不能 | 自回归生成，目标句右侧未写 |
| 情感分类 | 能 | 整句可见 |

### 多层（堆叠）RNN

RNN 在时间维上已经「深」，还可以在层数维再加深度：叠 $L$ 层 RNN，第 $i$ 层每个时间步的输入是第 $i-1$ 层同位置的隐状态，各层又有自己沿时间的循环权重：

$$\overrightarrow{h}_t^{(i)} = f\left(\overrightarrow{W}^{(i)} h_t^{(i-1)} + \overrightarrow{V}^{(i)} \overrightarrow{h}_{t-1}^{(i)} + b^{(i)}\right)$$

$$\overleftarrow{h}_t^{(i)} = f\left(\overleftarrow{W}^{(i)} h_t^{(i-1)} + \overleftarrow{V}^{(i)} \overleftarrow{h}_{t+1}^{(i)} + b^{(i)}\right)$$

$$\hat{y}_t = g\left(U [\overrightarrow{h}_t^{(L)}; \overleftarrow{h}_t^{(L)}] + c\right)$$

低层算低级特征、高层算高级特征。经验数字（Britz et al. 2017 对 NMT 的大规模扫参）：编码器 2–4 层最好，解码器 4 层最好；2 层常比 1 层好一大截，3 层比 2 层略好；想再深（如 8 层）就要靠跳跃/稠密连接才训得动。高性能 RNN 通常多层，但远不如卷积或前馈网络深；到了 Transformer 时代，同类网络 12–24 层是常态。

双向与多层还能叠成「深双向 RNN」（官方笔记的构图）：第一层读词向量；往上每层的每个时间步收到三路输入——同层上一步的隐状态、上一层同位置的左向隐状态与右向隐状态；顶层左右隐状态拼接后交给输出层。

## Seq2Seq：编码器–解码器即条件语言模型

### 从统计翻译到神经翻译

机器翻译（machine translation，MT）把源语言的句子 $x$ 翻成目标语言的句子 $y$。官方幻灯片的开场例子是卢梭《社会契约论》的名句：法语「L'homme est né libre, et partout il est dans les fers」→ 英语「Man is born free, but everywhere he is in chains」。

有一大类 NLP 任务的**输出本身是序列**且长度可变：翻译（源语句到目标语句）、对话（话轮到回应）、摘要（长文到短文）。统计机器翻译（SMT）时代，翻译被按贝叶斯公式拆成两个独立训练的组件：**翻译模型** $P(x \mid y)$ 管「怎么翻才保真（fidelity）」，用平行语料学；**语言模型** $P(y)$ 管「怎么说才像话（fluency）」，用单语语料学：

$$\underset{y}{\arg\max}\; P(y \mid x) = \underset{y}{\arg\max}\; P(x \mid y)\, P(y)$$

词级 SMT 连语序都对不准；短语级（phrase-based）SMT 能处理更复杂的句法，是 seq2seq 之前的主流，但系统极其复杂——几百个工程细节、大量特征工程、短语表要逐个语言对维护，长距依赖依然难抓。**神经机器翻译（NMT）**用**一个端到端的神经网络**替换整条流水线：上下文利用更好、输出更流畅、短语相似性利用更好；不用逐个优化子组件，也不必为每个语言对重造一遍轮子。2014 年第一篇 seq2seq 论文发表，2016 年 Google 翻译从 SMT 切换到 NMT，2018 年人人跟进——SMT 时代几百名工程师多年的系统，被几个工程师几个月训出的网络超越，官方称之为 NLP 深度学习的第一个大胜利。代价是：NMT 更难解释、更难控制（没法方便地塞进规则，安全上要留心）。

把两代系统的优缺点对着看（官方幻灯片的口径）：

| | 优点 | 缺点 |
| --- | --- | --- |
| NMT | 更流畅、上下文与短语相似性利用更好；单一端到端网络；无需特征工程，各语言对同一套方法 | 更难解释、更难调试；难以嵌入规则与红线（安全顾虑） |
| SMT | 可解释、可控、可插规则 | 几百个子部件逐个调优；特征工程与短语表逐语言对维护 |

### 编码器与解码器

**序列到序列（sequence-to-sequence，seq2seq）**框架（Sutskever et al. 2014，首次用于英法翻译）由两个 RNN 组成，因此也叫**编码器–解码器模型（encoder-decoder）**。**编码器（encoder）**读入整个输入序列，把它压缩成一个**定长的上下文向量（context vector）**——取编码器最后的隐状态；**解码器（decoder）**把这个向量当作「种子」：用它初始化自己的隐状态，然后像语言模型一样一步步生成输出序列。

说精确些：seq2seq 是一个**条件语言模型（conditional language model）**。说是语言模型，因为解码器在每个位置预测目标句的下一个词；说是「条件」，因为预测还以源句 $x$ 为条件：

$$P(y_1, \dots, y_m \mid x) = \prod_{i=1}^{m} P\left(y_i \mid y_1, \dots, y_{i-1}, x\right)$$

训练目标就是对平行语料的平均对数似然（官方笔记的式 26），也即把每句的逐步交叉熵加起来再平均：

$$\max_{\theta}\; \frac{1}{N} \sum_{n=1}^{N} \log p_\theta\left(y^{(n)} \mid x^{(n)}\right)$$

最朴素的版本（官方笔记的 RNN 翻译模型）：编码器就是前几讲的那个 RNN，读入源句；解码器形状相同，但不再读入词、只靠循环传递，每步对词表做 softmax：

$$h_t = \phi(h_{t-1}, x_t) = f\left(W^{(hh)} h_{t-1} + W^{(hx)} x_t\right)$$

$$h_t = \phi(h_{t-1}) = f\left(W^{(hh)} h_{t-1}\right)$$

$$y_t = \mathrm{softmax}\left(W^{(S)} h_t\right)$$

编码器一侧官方笔记还有两句交代：把任意长度的序列压进一个定长向量本来就吃力（翻译这种难任务尤其如此），所以编码器通常是**堆叠 LSTM**——多层摞起来提升编码容量，最终层的最终隐状态作为上下文向量 $C$ 交给解码器。

生成怎么启动与推进：输入句尾放一个结束记号（EOS），解码器先收到一个「开始生成」的信号（有的版本用 START/GO 记号），跑出一步、经 softmax 选出第一个输出词，再把**这个词本身当作下一步的输入**喂回去，循环往复——这是测试时的行为。官方德→英例子：il a m'entarté → he hit me with a pie；笔记里的短语对 Echt dicke Kiste → Awesome sauce。再走一遍完整流程（notes06）：把 "what is your name" 的四个词向量交给堆叠 LSTM **倒序**读入，编码成上下文向量——「向对方询问姓名」这个意思的向量空间表示；用它初始化另一个堆叠 LSTM 的第一层，跑一步、softmax、选出第一个输出词、喂回网络，如此解码出整句 "comment t'appelles tu"。反向传播时，编码器的权重学会「把句子编码成更好的向量空间」，解码器的权重学会「在给定上下文向量下生成通顺且相关的句子」。

解码滚动的伪代码（START/END 为起止记号，argmax 也可换成采样）：

```text
h = encoder_final_state, w = START
while w != END:
    h = f(W_hh * h + W_hx * E[w])
    y_hat = softmax(W_s * h)
    w = argmax(y_hat)
```

训练与测试分工明确：训练时用平行语料，损失是预测序列的交叉熵（教师强制：解码器每步吃语料里的真实前词），编码器与解码器**作为一个系统端到端反向传播**，共同学出同一种上下文向量表示；测试时解码器吃自己上一步的输出。解码时如何搜索较优的输出序列——贪心、束搜索（beam search）——以及 BLEU 评测，是下一讲的主题。

条件语言模型同样用逐步交叉熵来训练和观察（Python 实算）：比如解码器在目标句的五个位置给真实词的概率是 0.3、0.5、0.2、0.25、0.4，则平均交叉熵约 1.676 比特/词，该句困惑度 $2^{1.676} \approx 3.20$——训练就是把它往 1 压。

### 五个官方扩展与「条件 = 瓶颈」

朴素 RNN 翻译模型不够强，官方笔记列了五个扩展（后来个个成了 NMT 标配）：

- 扩展 I：编码器与解码器用**各自独立的 RNN 权重**，两个模块解耦、各自学得更准。
- 扩展 II：解码器每步吃**三个输入**——上一步隐状态（标准做法）、编码器的最后隐状态 $c$、上一个预测输出词 $y_{t-1}$，即 $h_t = \phi(h_{t-1}, c, y_{t-1})$。
- 扩展 III：**多层堆叠** RNN——容量更高（当然需要更大的语料喂饱）。
- 扩展 IV：**双向编码器**。
- 扩展 V：**倒序读入源句**——训练 A B C → X Y 改成 C B A → X Y：直觉是 A 最可能译成 X，倒序让它们在序列上邻接，配合梯度消失的现实，能明显降低输出短语的错误率。

注意输入输出长度无须相关：任意长度的输入都进得去、任意长度的输出都出得来。但 seq2seq 在**很长的输入上失效**——把任意长度的句子压进一个固定大小的向量，本身就吃力（条件成了瓶颈，官方幻灯片语：Conditioning = Bottleneck）；这是官方作业 4 里训练长句时你会亲身碰到的墙，也是下一讲注意力机制的靶子。作业联动：官方作业 4（站内条目「作业 3：机器翻译」）的骨架就是本页的编码器-解码器，外加字符级编码器与 char-CNN 解码器处理未知词——即本页最后一节混合模型思想的作业化。

下一讲的靶子，官方笔记先给出现象：人听 "the ball is on the field" 时并不会给六个词同等注意——ball、on、field 才是要点；同理，译文的开头词多半对应源句的开头，结尾词对应结尾。让解码器每一步都能回看编码器的全部隐状态、按相关性加权取用——这就是注意力机制，替代「整句压成一个向量」，长句翻译的质量随之不再下滑。

## 子词模型：BPE 与开放词表

大词表让 softmax 按词表大小收费；朴素截断词表会把所有低频词都换成 UNK，翻译里的专有名词与数字最受伤。官方笔记讨论了三条路线：其一是给 softmax 提速（NCE 负采样、分层 softmax——见本站词向量一讲；只省训练期，测试期仍要全词表）；其二是**复制机制**（pointer network：用注意力分布直接指向源句并复制，Gulcehre et al. 2016；Google GNMT 的评语是规模一大就不稳，且有时音译比复制更合适）；其三最主流——**把单位切小：子词模型**。

**字节对编码（Byte Pair Encoding，BPE；Sennrich et al. 2016）**原本是个压缩算法，作者把它改造成分词算法：从字符表出发，每轮把语料中**最高频的相邻对**合并成一个新单元，循环直到词表达到阈值。从此任何词——包括测试时没见过的词——都能表示成子词序列，这就是**开放词表（open vocabulary）**翻译。官方例子（语料：low 5 次、lower 2 次、newest 6 次、widest 3 次）：

| 轮次 | 选中的最高频相邻对 | 频次 | 新单元 |
| --- | --- | --- | --- |
| 1 | (e, s) | 9 | es |
| 2 | (es, t) | 9 | est |

数一数（Python 实算）：newest（n e w e s t）与 widest（w i d e s t）的每次出现里各含一个相邻对 (e, s)，共 6 + 3 = 9 次——第一轮合并出 es；此后 es 与 t 相邻也是 9 次，第二轮合并出 est。同频的还有 (s, t)（同为 9 次）等，并列时按实现约定的次序取，官方图示取的是 (e, s)。实际工程里还要给词加词尾标记（如 newest 记作 n e w e s t 后跟词尾符），训练与测试可以分别或联合建词表；用这套子词切分直接训练 Bahdanau 式 seq2seq 的系统，拿了 WMT 2016 的头名。

| 相邻对 | low（×5） | lower（×2） | newest（×6） | widest（×3） | 合计 |
| --- | --- | --- | --- | --- | --- |
| (e, s) | 0 | 0 | 6 | 3 | 9 |
| (s, t) | 0 | 0 | 6 | 3 | 9 |
| (w, e) | 0 | 2 | 6 | 0 | 8 |
| (l, o) | 5 | 2 | 0 | 0 | 7 |
| (o, w) | 5 | 2 | 0 | 0 | 7 |

继续合并下去：es、est 进词表后，newest 拆成 n-e-w-est、widest 拆成 w-i-d-est；low 与 lower 贡献的 (l, o)、(o, w)（各 5 + 2 = 7 次）会轮到最高频。BPE 就这样把「常用字对 → 常用子词 → 常用词」一层层焊进词表，词表大小由合并轮数（阈值）控制。官方笔记另一节给的数量级感：把有效输出词表从 50 万缩到 3 万–5 万，softmax 开销约省 10 倍——子词切分正是把「小而通用」的词表做出来的主流手段。

同方向的其他做法（官方笔记）：**字符级模型**（Ling et al. 2015：不存词嵌入，把词的字符嵌入序列喂进 biLSTM，用前向、后向终态做仿射变换拼出词向量 $e_w = W_f H_f + W_b H_b + b$；CNN 字符模型见第 13 讲）；**混合词-字符 NMT**（Luong et al. 2016）：以词级翻译为骨干，源端给稀有词用字符级 LSTM 算表示，目标端另配一个字符级解码器，在词级输出 UNK 时负责恢复正确的词形——比纯字符级快且好训，又永远不产生未知词。作业联动：官方作业 4 的编码器-解码器正是字符级与词级的混合体。

## 总结

本讲要点：

- 消失/爆炸的根源是同一个 $W$ 的连乘：线性情形即矩阵幂，按特征值的幂逐方向缩放；裁剪治爆炸，消失要改架构。
- LSTM 用独立的细胞状态与三个门（输入、忘记、输出）：$c_t = f_t \circ c_{t-1} + i_t \circ \tilde{c}_t$ 的加法更新保住梯度，记忆跨度从约 7 步提到约 100 步。
- GRU 用更新门与重置门做两门简化：无独立细胞状态、无输出门，参数更省，效果与 LSTM 相当。
- 双向 RNN 拼接左右两个方向的隐状态，但要求整句可见——不适用于语言建模与自回归解码；多层 RNN 常取 2–4 层。
- seq2seq 等于编码器（把源句压成上下文向量）加解码器（条件语言模型），训练目标是平行语料的平均对数似然，端到端反向传播。
- 长句上「条件即瓶颈」——整句压一个向量撑不住，这是下一讲注意力机制的靶子。
- BPE 用高频合并构造子词词表，实现开放词表；字符级与混合模型给未知词兜底。
- 站内作业联动：官方作业 4（机器翻译）要你亲手搭本页的编码器–解码器，并处理未知词——字符级与子词正来自本页最后一节。

## 延伸阅读

- Hochreiter 与 Schmidhuber：[Long Short-Term Memory](https://www.bioinf.jku.at/publications/older/2604.pdf)（1997，LSTM 原始论文）。
- Gers、Schmidhuber 与 Cummins：[Learning to Forget](https://dl.acm.org/doi/10.1162/089976600300015015)（2000，忘记门）。
- Olah：[Understanding LSTM Networks](http://colah.github.io/posts/2015-08-Understanding-LSTMs/)（本讲 LSTM 图解的出处）。
- Sutskever et al.：[Sequence to Sequence Learning with Neural Networks](https://arxiv.org/pdf/1409.3215.pdf)（seq2seq 原始论文）。
- Cho et al.：[Learning Phrase Representations using RNN Encoder-Decoder](https://arxiv.org/pdf/1406.1078.pdf)（GRU 原始论文）。
- Sennrich et al.：[Neural Machine Translation of Rare Words with Subword Units](https://arxiv.org/pdf/1508.07909.pdf)（BPE 用于 NMT）。
- Luong & Manning：[Achieving Open Vocabulary Neural Machine Translation with Hybrid Word-Character Models](https://arxiv.org/pdf/1604.00788.pdf)（混合词-字符模型）。
- Britz et al.：[Massive Exploration of Neural Machine Translation Architectures](https://arxiv.org/pdf/1703.03906.pdf)（层数与超参的大扫荡）。
