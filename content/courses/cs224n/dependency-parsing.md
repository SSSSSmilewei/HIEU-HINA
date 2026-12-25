# 依存句法分析

> 本页整理翻译自 Stanford CS224n 官方讲义笔记（2019 版 Note 4《Dependency Parsing》）与 2023 冬季 Lecture 4 幻灯片《Dependency Parsing》（© 斯坦福 CS224n 课程组，官方声明欢迎使用并致谢）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。

## 为什么需要句子结构

人类把词组合成更大的单元来表达复杂的意思，听的人则必须弄清「什么修饰什么、什么挂在什么上」；一个模型要学会正确解释语言，也绕不开句子结构。歧义无处不在，最经典的是介词短语附着（prepositional phrase attachment）歧义：「Scientists count whales from space」里 from space 是「从太空数鲸鱼」还是「数太空来的鲸鱼」？正确的读法只有一种，错误的读法会画出一条从 whales 指向 from space 的弧。这类「附着」决策对象不止介词短语，还有副词短语、分词短语、不定式、并列结构等。

歧义还会相乘。并列辖域（coordination scope）歧义：「Shuttle veteran and longtime NASA executive Fred Gregory appointed to board」，Fred Gregory 到底是「航天飞机老兵兼 NASA 老资历高管」，还是只有「NASA 老资历高管」修饰他？形容词/副词修饰语歧义、动词短语附着歧义也都各有官方幻灯片例句。可能的分析树数量按卡特兰数（Catalan numbers）增长：$C_n = \frac{(2n)!}{(n+1)!\, n!}$，$n = 1, \dots, 5$ 时依次为 $1, 2, 5, 14, 42$——这是在很多「树形」场景都会出现的指数增长序列（多边形的三角剖分数、概率图模型的三角化等）。

依存结构还有直接的应用价值：**沿着依存路径可以抽取语义关系**。官方幻灯片给的实际例子是蛋白质相互作用抽取：句子「The results demonstrated that KaiC rythmically interacts with SasA with KaiA and KaiB」里，从 interacts 出发的依存路径 `nsubj ← interacts → nmod:with → SasA`、再沿 `conj:and` 扩到 KaiA、KaiB，就能把「谁和谁相互作用」挖出来（Erkan et al. EMNLP 2007、Fundel et al. 2007 等工作）。

## 两种句法观：成分结构与依存结构

NLP 里表示句法结构的主流做法有两支。**成分结构（constituency structure）**用短语结构文法（即上下文无关文法，CFG）把词组织成嵌套的成分：词组合成短语（the cuddly cat、by the door），短语再组合成更大的短语（the cuddly cat by the door），一路自底向上。**依存结构（dependency structure）**则直接回答另一个问题：哪些词依存于（修饰、附着于、作为论元属于）哪些词——「Look in the large crate in the kitchen by the door」里每个介词短语挂在哪个词上，就是依存分析要定的事。

依存语法学派把句法结构看作词与词之间的关系：通常是二元的、不对称的「箭头」，称为依存（dependency）；箭头两侧的角色各有名字——头（head，也叫 governor、superior、regent）与依存词（dependent，也叫 modifier、inferior、subordinate）。箭头通常用语法关系命名（主语、介词宾语、同位语等），总体上连成一颗树。

从历史上看，依存是老传统、成分是新发明：依存思想可以追溯到公元前 5 世纪波你尼（Pāṇini）的文法与一千纪的阿拉伯语文学家；成分/上下文无关文法则是 20 世纪的产物（R. S. Wells 1947，随后 Chomsky 等）。现代依存语法通常追溯到 Tesnière（1959），它在 20 世纪的「东方」（俄罗斯、中国……）占主导——因为依存天生适合语序自由、屈折丰富的语言（俄语、拉丁语）。美国计算语言学奠基人之一 David Hays 早在 1962 年就造出了（可能是最早的）依存分析器。

## 依存树：箭头、ROOT 与投影性

画箭头的方向各家习惯不同：Tesnière 让箭头从**头指向依存词**，本页沿用这一约定。每个词恰好是一个节点的依存词——为此通常加一个假想的 ROOT 节点作整树的根，ROOT 本身不算句子里的词。约束有两条：只有一个词依存于 ROOT；不要出现 A → B、B → A 这类环。满足这些条件后依存图就是一颗（连通、无环、单根的）树。看官方例句「Bills on ports and immigration were submitted by Senator Brownback, Republican of Kansas」：submitted 是整句的核心动词（挂在 ROOT 下），Bills 以被动主语 nsubj:pass 依存于它，were 是 aux，「by Senator Brownback」以 obl 挂上；介词 on、by、of 以 case 挂在各自名词下，and 以 cc 连接、immigration 以 conj 与 ports 并列，Republican 以 appos 与 Brownback 同位、Kansas 以 nmod 挂在 Republican 下——箭头上的类型标签（nsubj:pass、aux、obl、case、cc、conj、appos、nmod、flat 等）正是通用依存（Universal Dependencies）风格的关系名。

**投影性（projectivity）**：把词按原句顺序排开、所有弧画在词上方，若没有交叉弧，这个分析就是投影的。由 CFG 树导出的依存必然投影；绝大多数句法结构确实如此，但依存理论通常允许**非投影**结构来处理移位的成分——像「Who did Bill buy the coffee from yesterday?」这类句子里，不画交叉弧就表达不对语义，所以依存理论不能把非投影一刀切掉。

## 树库：标注数据的价值

分析器要从数据里学。树库（treebank）就是人工标注了句法结构的大规模语料：从 Brown 语料（1967，1979 年加词性标注）、Lancaster-IBM 树库到 Penn Treebank（Marcus et al. 1993），再到跨语言统一的 Universal Dependencies。一开始，造树库看起来比手写文法又慢又没用；但树库给你四样东西：**劳动的复用性**（在其上可以造许多分析器、标注器，也是语言学研究的资源）、**覆盖面**（真实的广度语料，而不只是几条直觉例句）、**频率与分布信息**、以及**评测基准**（NLP 系统有据可评）。本页讲的统计式分析器正是「在树库上学习」的产物。

那么分析一个句子时，到底哪些信息在帮我们决定「谁挂谁」？官方讲义列了四条**依存条件偏好**：双词亲和（bilexical affinities，discussion 依存 issues 这种搭配可信）；依存距离（大多数依存都连接近邻词）；中间介入成分（依存很少跨过中间的动词或标点）；头的配价（valency，一个头通常两侧各带几个依存词）。

## 依存分析的四种方法

给依存分析建模的方法主要有四类：**动态规划**——Eisner（1996）给出把「头在两端」的项组合起来的巧妙算法，复杂度 $O(n^3)$；**图算法**——把每个候选依存独立打分，对句子求最小生成树（MST），McDonald et al.（2005）的 MSTParser 用在线学习（MIRA）打分，复杂度 $O(n^2)$，神经图方法 Dozat & Manning（2017）的双仿射打分器非常成功；**约束满足**——逐条消去违反硬约束的边（Karlsson 1990 等）；**转移式分析（transition-based parsing）**——贪婪地靠好的分类器选择每步附着动作，Nivre 的 MaltParser 一系，效果好且快。本页主线是第四类。

## arc-standard 转移系统

转移式依存分析（Nivre 2003 提出，与当时的其他方法截然不同）建立在一台状态机上：**学习**问题是从带依存树标注的句子集诱导出一个能根据转移历史预测下一步转移的模型；**分析**问题是给定模型，为输入句子构造最优转移序列；多数转移式系统不使用形式文法。状态对句子 $S = w_0 w_1 \dots w_n$（$w_0$ 是 ROOT）定义为三元组 $c = (\sigma, \beta, A)$：栈 $\sigma$（约定写法栈顶在右，初始只有 ROOT）、缓冲区 $\beta$（写法队头在左，初始装着整句）、依存弧集合 $A$（初始为空）；初始状态 $c_0 = ([w_0]_{\sigma}, [w_1, \dots, w_n]_{\beta}, \varnothing)$，缓冲区清空即进入终止状态。三种转移（栈写法 $\sigma \mid w_i \mid w_j$ 表示 $w_j$ 在栈顶、$w_i$ 次之；$r$ 是弧上的关系标签）：

$$\begin{aligned} \text{SHIFT:} && \sigma,\ w_i \mid \beta,\ A &\to \sigma \mid w_i,\ \beta,\ A \\ \text{LEFT-ARC}_r: && \sigma \mid w_i \mid w_j,\ \beta,\ A &\to \sigma \mid w_j,\ \beta,\ A \cup \{r(w_j \to w_i)\} \\ \text{RIGHT-ARC}_r: && \sigma \mid w_i \mid w_j,\ \beta,\ A &\to \sigma \mid w_i,\ \beta,\ A \cup \{r(w_i \to w_j)\} \end{aligned}$$

前置条件：SHIFT 要求缓冲区非空；LEFT-ARC 与 RIGHT-ARC 都要求栈至少有两项，且 LEFT-ARC 的次栈顶不能是 ROOT（ROOT 不能当依存词）。类型版转移系统里每步的候选数是关系种类数的两倍加一（$|R| \times 2 + 1$），不带标签就是 3 个动作。

### 逐步算例：「I ate fish」（Python 模拟实算）

注意：下表每一步都是「正确」的转移，但分析器面对状态时必须自己**推断或搜索**出该走哪步——这正是下一节分类器要学的东西。先用 Python 把转移系统本身走一遍：

```python
def arc_standard(sentence, actions):
    # Simulate the arc-standard transition system.
    # sentence: list of words; actions: ("shift",) | ("left", r) | ("right", r)
    sigma, beta, arcs = ["ROOT"], list(sentence), []
    trace = [(list(sigma), list(beta), [])]
    for act in actions:
        if act[0] == "shift":              # buffer front -> stack top
            sigma.append(beta.pop(0))
        elif act[0] == "left":              # top is head, second is dependent
            arcs.append((sigma[-1], act[1], sigma[-2]))
            sigma.pop(-2)
        else:                               # second is head, top is dependent
            arcs.append((sigma[-2], act[1], sigma[-1]))
            sigma.pop()
        trace.append((list(sigma), list(beta), list(arcs)))
    return arcs, trace

words = ["I", "ate", "fish"]
acts = [("shift",), ("shift",), ("left", "nsubj"),
        ("shift",), ("right", "obj"), ("right", "root")]
arcs, trace = arc_standard(words, acts)
```

下表就是这段代码实跑出来的逐状态轨迹（栈顶在右、缓冲区队头在左）：

| 步 | 动作 | 栈 σ | 缓冲区 β | 弧集 A |
| --- | --- | --- | --- | --- |
| 0 | 初始 | [ROOT] | [I, ate, fish] | $\varnothing$ |
| 1 | SHIFT | [ROOT, I] | [ate, fish] | $\varnothing$ |
| 2 | SHIFT | [ROOT, I, ate] | [fish] | $\varnothing$ |
| 3 | LEFT-ARC nsubj | [ROOT, ate] | [fish] | nsubj(ate → I) |
| 4 | SHIFT | [ROOT, ate, fish] | [] | nsubj(ate → I) |
| 5 | RIGHT-ARC obj | [ROOT, ate] | [] | nsubj(ate → I), obj(ate → fish) |
| 6 | RIGHT-ARC root | [ROOT] | [] | nsubj(ate → I), obj(ate → fish), root(ROOT → ate) |

最终弧集 $A = \{\text{nsubj}(\text{ate} \to \text{I}),\ \text{obj}(\text{ate} \to \text{fish}),\ \text{root}(\text{ROOT} \to \text{ate})\}$：ate 是整句的头，I 是它的主语、fish 是它的宾语。两个观察：3 个词的句子走了 6 步——每词至多进栈一次、出栈一次，总步数线性于句长，这是转移式分析快的原因；每一步面对的动作空间极小（不带标签只有 3 个候选），这让「每步一个分类器」变得可行。

## 神经依存分析器（Chen & Manning 2014）

在 Chen & Manning 之前，转移式分析器的打分靠人工设计的指示特征（indicator features）：把「栈顶词是不是 X、缓冲区首词词性是不是 Y」这类模板做成稀疏 0/1 向量。官方幻灯片点了它的三个毛病：**稀疏**（维度 $10^6$ 到 $10^7$，基本是正交的 one-hot 拼接）、**不完备**（模板列举不全，词组合绝大多数从未共现）、**计算贵**（特征抽取占掉 95% 以上的分析时间）。

神经分析器的第一场胜利来自**分布式表示**：把词、词性（POS）标签、依存关系标签都表示成 $d$ 维稠密向量（词向量 + 两个小 embedding 表），相似的东西靠近——复数名词 NNS 的向量应该靠近单数 NN，数值修饰 nummod 应该靠近形容词修饰 amod。第二场胜利来自**非线性分类器**：朴素贝叶斯、SVM、logistic 回归乃至 softmax 分类器都只给线性决策边界，而前馈网络能用多层学出复杂的非线性边界（上一讲的内容）。

特征怎么取？对当前配置 $c = (\sigma, \beta, A)$，官方笔记的例子取：$S_{\text{word}}$——栈顶 3 个词 $s_1, s_2, s_3$、缓冲区前 3 个词 $b_1, b_2, b_3$，$s_1, s_2$ 的最左/次左、最右/次右子节点 $lc_1, lc_2, rc_1, rc_2$，以及最左的最左、最右的最右（孙辈）$lc_1(lc_1(s_i)), rc_1(rc_1(s_i))$，共 $6 + 8 + 4 = 18$ 个词位；$S_{\text{tag}}$——对应的 18 个 POS 标签；$S_{\text{label}}$——除栈/缓冲那 6 个词位以外子节点上的关系标签，共 $18 - 6 = 12$ 个。不存在的元素（栈/缓冲不够长、子节点还没建出来）用专门的 Null 词元占位。三组特征各查一个嵌入矩阵：$E_w \in \mathbb{R}^{d \times N_w}$（$N_w$ 是词表大小）、$E_t \in \mathbb{R}^{d \times N_t}$、$E_l \in \mathbb{R}^{d \times N_l}$，取出后拼接成输入 $[x^w, x^t, x^l]$。

网络本体就是上一讲的窗口分类器换了个输入：一个隐藏层把拼接向量重新表示，再接一个维度等于候选转移数的 softmax 输出层。2019 笔记的公式用三次方作非线性，2023 幻灯片画的是 ReLU 加二仿射，两者同构：

$$h = \left( W_1^w x^w + W_1^t x^t + W_1^l x^l + b_1 \right)^{3}, \qquad p = \mathrm{softmax}(W_2 h)$$

隐藏层的意义是**把输入重新表示**——在中间向量空间里挪到线性 softmax 一刀能切开的位置。训练用交叉熵损失，误差一路反向传播到三组嵌入向量（词向量也在学），这就是「神经打分器」的全貌：每一步配置进网络、$3$（或 $|R| \times 2 + 1$）个候选出概率、贪心选概率最高且合法的动作，直到缓冲区清空。因为贪婪、无搜索，速度极快。

效果（英语、Stanford Dependencies 上的官方数字）——稠密特征 + 非线性分类器同时拿到了更高的精度和快两个数量级的速度：

| 分析器 | UAS | LAS | 句/秒 |
| --- | --- | --- | --- |
| MaltParser | 89.8 | 87.2 | 469 |
| MSTParser | 91.4 | 88.1 | 10 |
| TurboParser | 92.3 | 89.6 | 8 |
| Chen & Manning 2014 | 92.0 | 89.7 | 654 |

这里的 **UAS（unlabeled attachment score，无标签附着分）**只看头找得对不对：头正确的词数除以总词数；**LAS（labeled attachment score，带标签附着分）**要求头和关系标签都对。本站的作业 2（依存句法转移与神经窗口分类器）拆分实现了这套系统的核心算法：第 1 题实现 arc-standard 转移系统的状态推进，第 2 题实现单隐藏层神经窗口分类器的前向传播与反向梯度计算。

后续发展：Google 把这条线做大做深——更大更深的网络、束搜索（beam search，每步保留 k 个好前缀）、对整条转移序列的全局 CRF 式推断，2016 年的 SyntaxNet（「Parsey McParseFace」）一度号称「世界上最准的分析器」；图方法一侧，Dozat & Manning（2017）的双仿射神经图分析器拿到最高分。官方幻灯片的对比数字（PTB WSJ SD 3.3）：

| 方法 | UAS | LAS |
| --- | --- | --- |
| Chen & Manning 2014 | 92.0 | 89.7 |
| Weiss et al. 2015 | 93.99 | 92.05 |
| Andor et al. 2016 | 94.61 | 92.79 |
| Dozat & Manning 2017 | 95.74 | 94.08 |

注意图方法要对每个词对所有候选头打分——一句 $n$ 词有 $n^2$ 条候选依存，所以又快又准的双仿射图分析器仍比转移式慢。

## 评估：UAS 与 LAS 的算例

用官方幻灯片的迷你算例把 UAS/LAS 算出数来。句子「ROOT She saw the video lecture」，按位置编号 0–5；金标（gold）与某分析器的输出如下（每行：词、其头的位置、关系标签）：

| 词 | 金标头 | 金标标签 | 输出头 | 输出标签 |
| --- | --- | --- | --- | --- |
| She | 2 | nsubj | 2 | nsubj |
| saw | 0 | root | 0 | root |
| the | 5 | det | 4 | det |
| video | 5 | nn | 5 | nsubj |
| lecture | 2 | obj | 2 | ccomp |

逐词核对头：She 对（2）、saw 对（0）、the 错（金标 5、输出 4）、video 对（5）、lecture 对（2）——UAS $= 4/5 = 80\%$。再核对标签：只有 She（nsubj）和 saw（root）头和标签全对，video 的标签 nsubj ≠ 金标 nn，lecture 的 ccomp ≠ obj——LAS $= 2/5 = 40\%$。这正是 UAS 与 LAS 的分工：一个量「挂对了没」，一个量「连关系也说对了没」。

## 非投影结构怎么办

本页的 arc-standard 只能产出投影树。要处理非投影依存，官方讲义列了五条出路：

- 直接认输：接受非投影弧上的损失，只要任务不敏感就行。
- 换形式化：只用能投影表示的依存框架（CFG 只允许投影结构，把违反投影性的头「提升」掉）。
- 后处理：先跑投影分析器，再用后处理器识别并重挂非投影弧。
- 加转移：给系统加 SWAP 这类额外转移（类比冒泡排序），任何非投影结构都能覆盖。
- 换机制：改用不依赖投影约束的图方法（MSTParser、Dozat & Manning 2017）。

## 总结

本讲的要点：

- 句子结构非学不可：介词短语附着、并列辖域、修饰语附着等歧义随句长按卡特兰数级增长；依存路径还是抽取语义关系的实用工具。
- 成分结构（CFG、嵌套短语）与依存结构（词与词的有向箭头）是两种句法观；箭头从头指向依存词、加假 ROOT 使每个词恰好依存于一个节点；投影性约束下弧不交叉，移位成分需要非投影。
- 树库带来复用性、覆盖面、频率信息与评测基准；四类分析方法：动态规划（Eisner $O(n^3)$）、图/MST（$O(n^2)$，神经双仿射最成功）、约束满足、转移式（贪婪、线性时间）。
- arc-standard：状态 $(\sigma, \beta, A)$，SHIFT/LEFT-ARC/RIGHT-ARC 三种转移及其前置条件；「I ate fish」六步走完，步数线性于句长。
- 神经打分器（Chen & Manning 2014）：栈/缓冲/子节点的词、POS、标签三类特征嵌入拼接 → 前馈 + softmax 逐转移打分，稠密表示解决稀疏、不完备、计算贵三害；UAS 92.0、每秒 654 句，同时赢精度与速度。
- UAS 只看头、LAS 头和标签都对；迷你算例：5 词句子头对 4 个 → UAS 80%，头标签全对 2 个 → LAS 40%。

## 延伸阅读

- Chen & Manning：[A Fast and Accurate Dependency Parser using Neural Networks](https://nlp.stanford.edu/pubs/chen_manning_EMNLP2014.pdf)（EMNLP 2014，本页神经分析器的出处）。
- Kuebler, McDonald & Nivre：[Dependency Parsing](https://link.springer.com/book/10.1007/978-3-031-02127-3)（Synthesis Lectures，官方笔记指定的教科书）。
- Dozat & Manning：[Deep Biaffine Attention for Neural Dependency Parsing](https://arxiv.org/abs/1611.01304)（神经图分析器的代表）。
- Nivre et al.：MaltParser 系列论文（2008），转移式分析器的工程化。
- [Universal Dependencies](https://universaldependencies.org/)（跨语言统一的依存树库与关系标注规范）。
