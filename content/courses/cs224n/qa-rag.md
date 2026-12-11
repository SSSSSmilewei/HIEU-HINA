# 问答与检索增强生成

> 本页整理翻译自 Stanford CS224n 官方课程材料（Winter 2023 讲座《Question Answering》幻灯片，John Hewitt 主讲，基于 Chris Manning 与 Danqi Chen 的幻灯片；© 斯坦福 CS224n 课程组，官方声明欢迎使用并致谢）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。

## 什么是问答系统

问答（question answering, QA）的目标，是构建能自动回答人类用自然语言提出的问题的系统。这个任务比深度学习古老得多：最早的问答系统可以追溯到 20 世纪 60 年代（Simmons et al., 1964），靠人工编写的文法与模式匹配。今天，问答已经渗进搜索、语音助手、企业知识库等无数产品，也是大语言模型最典型的应用形态之一。

官方幻灯片从三个维度给问答系统分类：

- 信息源：系统建立在什么材料上——一段文本、全部网页文档、知识库、表格、图片等；
- 问题类型：事实型（factoid）与非事实型、开放域（open-domain）与封闭域（closed-domain）、简单与组合式等；
- 答案类型：一小段文本、一个段落、一个列表、是/否判断等。

神经方法之前的高光时刻，是 2011 年 IBM Watson 在智力竞赛节目 Jeopardy! 上击败人类冠军，流水线四步走：

1. 问题处理；
2. 候选答案生成；
3. 候选答案打分；
4. 置信度合并与排序。

到了深度学习时代，几乎所有最先进的问答系统都建立在端到端训练与预训练语言模型（如 BERT）之上。本页聚焦其中最基础的形态——基于非结构化文本的问答；知识库问答与视觉问答超出本讲范围，但「先定位证据、再组织答案」的骨架是相通的。

## 阅读理解与 SQuAD 数据集

阅读理解（reading comprehension）的设定是：给定一段文章 $P$ 和一个问题 $Q$，输出答案 $A$，记作 (P, Q) → A。官方的第一个例子：文章讲特斯拉的童年与求学，问「What language did Tesla study while in school?」，答案 German 是文中明说的。第二个例子更进一步：给一段卡纳塔克邦各语言使用比例的段落，问「Which linguistic minority is larger, Hindi or Malayalam?」——答案 Hindi，需要把文中的 3.3% 与 1.27% 两个数字拿来比较。

为什么关心阅读理解？官方给出三条理由。其一，它有大量实际应用。其二，它是检验计算机「理解语言」的理想试验场——Wendy Lehnert 在 1977 年的论断：「既然可以针对文本理解的任何方面设计问题，回答问题的能力就是对理解能力最强有力的证明。」其三，很多 NLP 任务都能归约成阅读理解：把信息抽取三元组 (Barack Obama, educated_at, ?) 改写成问题「Where did Barack Obama graduate from?」再配上文章（Levy et al., 2017），语义角色标注同样可以这样改写（He et al., 2015）。

斯坦福问答数据集 SQuAD（Rajpurkar et al., 2016）把这个方向带进了深度学习时代：

- 十万个标注的（文章，问题，答案）三元组——大规模监督数据是训练有效神经模型的关键原料；
- 文章取自英文维基百科，通常 100 到 150 词；
- 问题由众包工人撰写；
- 每个答案都是文章里的一个连续片段（span）——这是个限制，并非所有问题都能这样回答。

SQuAD 多年里都是最受欢迎的阅读理解数据集，如今已「接近解决」：最先进系统的成绩超过了估计的人类水平——当然，底层任务本身并没有解决。

### SQuAD 的评测：精确匹配与 F1

SQuAD 用两个指标打分：精确匹配（exact match, EM，取 0 或 1）与 F1（部分得分）。同一问题常有多个合理答案，所以开发集与测试集为每题收集 3 个金标答案；预测答案先做规范化（去冠词 a/an/the、去标点、小写），再与每个金标分别比较、取最大分，最后对全部题目取平均。指标定义在词级重合上：

$$P = \frac{|\,\text{pred} \cap \text{gold}\,|}{|\text{pred}|}, \qquad R = \frac{|\,\text{pred} \cap \text{gold}\,|}{|\text{gold}|}, \qquad F_1 = \frac{2 P R}{P + R}$$

官方幻灯片的算例（本页用 Python 复算过）：问题「What did Tesla do in December 1878?」的三个金标是 left Graz、left Graz、left Graz and severed all relations with his family，预测是 left Graz and severed。逐词算 F1：与前两个金标 {left, graz} 重合 2 词，精确率 2/4、召回率 2/2，得 0.6667；与第三个金标重合 4 词，精确率 4/4、召回率 4/9，得 0.6154。于是 EM = max{0, 0, 0} = 0，F1 = max{0.67, 0.67, 0.61} = 0.67。估计的人类水平：EM = 82.3，F1 = 91.2。

### 其他阅读理解数据集

SQuAD 之后，一批各具特色的问答数据集把任务往更真实的方向推：

- TriviaQA：题目与答案来自智力问答爱好者，再配上从网上独立收集的、包含答案且看似讨论该问题的段落——但没有人核对过段落真能支撑答案，是典型的远距离监督（distant supervision）；
- Natural Questions：问题取自真实的 Google 搜索高频查询，答案来自维基百科段落，可以是子串、yes、no 或「不存在」，经人工核验；
- HotpotQA：为多跳推理设计，要综合维基百科两个页面的信息，例如「Which novel by the author of "Armada" will be adapted as a feature film by Steven Spielberg?」——先想起 Armada 的作者，再答出 Ready Player One。

## 神经阅读理解模型

怎么解 SQuAD？先把问题形式化：输入是文章 $C = (c_1, \dots, c_N)$ 与问题 $Q = (q_1, \dots, q_M)$（词都来自词表 $V$），输出是答案片段的起止位置 $1 \le \text{start} \le \text{end} \le N$——答案必须是文章里的连续片段。典型规模：$N$ 约 100，$M$ 约 15。

2016 到 2018 年的主线是「LSTM + 注意力」家族：Attentive Reader（Hermann et al., 2015）、Stanford Attentive Reader（Chen et al., 2016）、Match-LSTM（Wang et al., 2017）、BiDAF（Seo et al., 2017）、动态协同注意力网络 DCN（Xiong et al., 2017）、DrQA（Chen et al., 2017）、R-Net、ReasoNet……2019 年之后，微调 BERT 类预训练模型成为绝对主流。

### 斯坦福 attentive reader

斯坦福 attentive reader（Stanford Attentive Reader，Chen, Bolton & Manning 2016）证明一个极简架构就能取得当时最好的成绩，后来 DrQA 直接把它用作开放域问答的阅读器。文章与问题分别过双向 LSTM；问题侧先做一次注意力池化，把 $M$ 个问题词压成一个向量：

$$q = \sum_{j=1}^{M} b_j\, q_j, \qquad b_j = \frac{\exp(w \cdot q_j)}{\sum_{j'} \exp(w \cdot q_{j'})}$$

文章侧第 $i$ 个位置再对问题做一次注意力，得到按注意力加权的问题向量表示；最后两个分类头分别给每个位置打「起点分」与「终点分」，softmax 归一化后，训练目标就是让金标起止位置的概率最大：

$$P(\text{start} = i \mid C, Q) = \frac{\exp(s_i^{\text{start}})}{\sum_{j=1}^{N} \exp(s_j^{\text{start}})}, \qquad \mathcal{L} = -\log P(\text{start} = s^{*}) - \log P(\text{end} = e^{*})$$

词向量之外的输入特征也很有讲究（DrQA 的做法）：GloVe 300 维词嵌入；词性与命名实体标签的 one-hot；词的一元频率；「文章词是否出现在问题里」的三个二值特征（原文精确匹配、忽略大小写、词元化）；以及对齐问题嵌入（aligned question embedding，让 car 对上 vehicle 这类同义改写）。官方幻灯片还特别标注：用深层（三层）BiLSTM 编码效果更好。

### BiDAF：双向注意力流

BiDAF（bidirectional attention flow，Seo et al., 2017）把「注意力」这一件武器用足，成为此后多年的标配基线。核心思想：文章与问题之间的注意力应该双向流动——既要「问题到文章」，也要「文章到问题」。第一步先用一个小前馈网络算出 $N \times M$ 的相似度矩阵：

$$S_{ij} = w_{\text{sim}}^{\top}\, [\, c_i;\, q_j;\, c_i \odot q_j \,]$$

然后两个方向各做一次注意力：

$$\tilde{a}_i = \sum_{j=1}^{M} \frac{\exp(S_{ij})}{\sum_{j'} \exp(S_{i j'})}\, q_j, \qquad \tilde{c} = \sum_{i=1}^{N} \frac{\exp(\max_j S_{ij})}{\sum_{i'} \exp(\max_j S_{i' j})}\, c_i$$

第一式是「文章到问题」（C2Q）：给每个文章位置一个按相关性加权的问题向量；第二式是「问题到文章」（Q2C）：把「与问题最相关的文章词」聚合为一个查询感知的文章向量。两者与逐元素乘积拼接成每个位置的特征 $[\, c_i;\, \tilde{a}_i;\, c_i \odot \tilde{a}_i;\, c_i \odot \tilde{c} \,]$，交给上层建模网络与输出层。官方幻灯片配的注意力可视化图，能直观看到这种「问题词 ↔ 文章证据」的对齐结构。

### 神经模型到底学会了什么

Chen、Bolton 与 Manning（2016）按难度把 SQuAD 的题目分类：简单题（片段直接匹配）占 13%，改写题（识别同义改写）占 41%，部分抽取题占 19%，跨句综合题占 2%，难题/标注错误占 25%。在简单题与改写题上，传统特征分类器与神经模型成绩接近；到部分抽取、跨句综合的题目，神经模型才真正拉开差距；而最难的一类，谁都不行。可见注意力式模型的收益主要来自「把问题与文章证据对齐」这一步。

### 2017 年初的单模型成绩单

| 模型 | F1 |
| --- | --- |
| 逻辑回归（基线） | 51.0 |
| Fine-Grained Gating（卡内基梅隆大学） | 73.3 |
| Match-LSTM（新加坡管理大学） | 73.7 |
| DCN（Salesforce） | 75.9 |
| BiDAF（华盛顿大学 & Allen 研究所） | 77.3 |
| Multi-Perspective Matching（IBM） | 78.7 |
| ReasoNet（微软雷德蒙） | 79.4 |
| DrQA（Chen et al., 2017） | 79.4 |
| R-Net（微软亚洲） | 79.7 |
| Google Brain / CMU（2018 年 2 月） | 88.0 |
| 人类水平 | 91.2 |
| 预训练 + 微调模型（2021 年前后） | >93.0 |

从 51 分到 80 分靠注意力架构；2018 年初的 88 分已经带着预训练词向量的红利；93 分以上的一代，靠的是下一节的主角——预训练语言模型。

## BERT 与预训练时代

BERT 是在大规模语料（维基百科 + BooksCorpus）上预训练的深层双向 Transformer 编码器，两个预训练目标：掩码语言模型（MLM）与下一句预测（NSP）。BERT-base 有 12 层、1.1 亿参数；BERT-large 有 24 层、3.3 亿参数。

用于阅读理解时，问题作为片段 A、文章作为片段 B 拼接送入，答案就是预测片段 B 中的两个端点：

$$P(\text{start} = i) = \frac{\exp(w_s^{\top} h_i)}{\sum_{j} \exp(w_s^{\top} h_j)}$$

其中 $h_i$ 是 BERT 输出的文章第 $i$ 个词的隐向量。全部 BERT 参数（例如 1.1 亿）连同新增的端点分类参数（768 × 2 = 1536）一起端到端微调，效果极好；SQuAD 也从此成为检验预训练模型的标准考场。开发集成绩（人类水平为估计值）：

| 模型 | F1 | EM |
| --- | --- | --- |
| 人类水平 | 91.2 | 82.3 |
| BiDAF | 77.3 | 67.7 |
| BERT-base | 88.5 | 80.8 |
| BERT-large | 90.9 | 84.1 |
| XLNet | 94.5 | 89.0 |
| RoBERTa | 94.6 | 88.9 |
| ALBERT | 94.8 | 89.3 |

BiDAF 与 BERT 类模型的对比：参数量差两个数量级（约 250 万对 1.1 亿/3.3 亿）；骨架一个是双向 LSTM、一个是 Transformer（无循环、易于并行）；BiDAF 只从 GloVe 起步、其余参数全靠监督数据学习，BERT 则带着海量文本学来的参数进入微调。预训练显然是决定性的改变，但它很贵——于是有了下一个问题：能不能设计更适合抽取式问答的预训练目标？

### SpanBERT：为片段预测设计的预训练

SpanBERT（Joshi & Chen et al., 2020）给出两个思路：其一，掩码时不再随机散掩 15% 的词，而是掩掉连续的词片段；其二，只用片段的两个端点去预测片段内的全部被掩词——把整个片段的信息压缩进端点，恰好就是抽取式问答要做的「从端点找回片段」。

官方幻灯片的对比图显示：在 SQuAD 1.1、SQuAD 2.0、NewsQA、TriviaQA、SearchQA、HotpotQA、Natural Questions 七个抽取式问答数据集上，SpanBERT 全面、稳定地超过对应的 BERT 基线；SQuAD 1.1 上 F1 达到 94.6，对自训 BERT 的 92.6。

### 阅读理解被解决了吗？

SQuAD 上超过人类，不等于阅读理解被解决。三个反例：其一，对抗样本——Jia 与 Liang（2017）在文章后面加一句「貌似合理但无关」的干扰句，模型成绩大幅下滑；其二，跨数据集不泛化——在单个数据集上训练的模型，换到别的数据集成绩一落千丈（Sen & Saffari, 2020）；其三，行为测试——用 CheckList（Ribeiro et al., 2020）做系统性扰动（换个名字、加个否定），在 SQuAD 上训练的 BERT-large 照样大面积出错。平均分超过人类，离「真正理解」还很远。

## 开放域问答与检索-阅读两段式

开放域问答（open-domain QA）不再假设给定了文章：手里只有一个大文档集合（比如整部英文维基百科），不知道答案藏在哪，却要对任何领域的问题给出答案。这比阅读理解难得多，也实用得多——对照的是只处理特定领域（医疗、技术支持）的封闭域系统。

DrQA（Chen et al., 2017）把问题拆成两段：

$$f(\mathcal{D}, Q) \to \{P_1, \dots, P_K\}, \qquad g\big(Q, \{P_1, \dots, P_K\}\big) \to A$$

检索器 $f$ 从文档集合 $\mathcal{D}$ 里为问题 $Q$ 选出 $K$ 个候选段落（$K$ 预先定好，例如 100），阅读器 $g$ 把「问题 + 候选段落」变成答案——后者正是前面讲过的阅读理解问题。DrQA 的分工：检索器是标准的 TF-IDF 信息检索稀疏模型（一个固定模块）；阅读器是神经阅读理解模型，在 SQuAD 与其他远距离监督数据上训练——远距离监督指手里只有 (Q, A) 对，靠「包含答案的段落当正例」自动配出 $P$，得到 (P, Q, A)。官方演示：问「How many of Warsaw's inhabitants spoke Polish in 1933?」，检索器召回华沙词条的段落，阅读器抽出 833,500。

## 从稀疏检索到稠密检索

DrQA 的 TF-IDF 是稀疏检索的代表：文档表示成「词 → 权重」的稀疏向量，靠倒排索引做词面精确匹配。它快、稳、免训练，但命门是词表失配——问 vehicle 检索不到 car。稠密检索换一种表示：用 BERT 分别把问题与段落编码成稠密向量，相似度就是点积。两条路线的对照：

| | 稀疏检索（TF-IDF / BM25） | 稠密检索（双编码器 / DPR） |
| --- | --- | --- |
| 表示 | 词表上的稀疏权重向量 | BERT 级稠密向量 |
| 匹配信号 | 词面精确匹配与词频加权 | 语义相似度，同义改写可命中 |
| 索引 | 倒排索引，免训练 | 最近邻索引，需编码全部语料 |
| 弱点 | 词表失配、读不懂改写 | 需要训练与编码开销 |
| 里程碑 | DrQA 的固定检索器 | DPR 及后续稠密检索 |

稠密检索的难点在规模：英文维基百科切出的段落约有 2100 万个，要把它们全部编码、建最近邻索引，还要把编码器训得准。DPR（dense passage retrieval，Karpukhin et al., 2020）的关键发现：不需要人工标注「问题-段落」对，直接用现成的问答对训练双编码器——正例段落 $p^{+}$ 取自包含答案的段落（远距离监督），负例取自同一训练批的其他段落（in-batch negatives）与 BM25 检索的强负例，目标是对比学习式的 softmax：

$$\mathcal{L} = -\log \frac{\exp\big(\mathrm{sim}(q, p^{+})\big)}{\exp\big(\mathrm{sim}(q, p^{+})\big) + \sum_{i=1}^{m} \exp\big(\mathrm{sim}(q, p_i^{-})\big)}, \qquad \mathrm{sim}(q, p) = E_Q(q)^{\top} E_P(p)$$

用一个三段落的迷你算例看清这行公式（本页用 Python 实算）：设问题与正例段落的点积为 2.0，与两个负例段落的点积分别为 0.5 与 -1.0，则正例的 softmax 概率是 exp(2.0) / (exp(2.0) + exp(0.5) + exp(-1.0)) = 7.389 / 9.406 ≈ 0.786。对比学习训练就是不断把这一个概率推向 1。官方的结论：可训练的（基于 BERT 的）稠密检索器大幅超过传统信息检索模型。

## 生成式开放域问答与 RAG

下一步的演化是「抽取」让位于「生成」。Izacard 与 Grave（2020）的 Fusion-in-Decoder（FID = DPR + T5）显示：把检索到的段落交给生成式模型、直接生成答案，比逐段抽取更好。同时还有两条「省掉一段」的极端路线：短语索引——把维基百科约 600 亿个短语全部编码成稠密向量，推理时只做最近邻搜索，连阅读模型都不用（Seo et al., 2019；Lee et al., 2020）；闭卷问答——大语言模型把知识压进参数，不带显式检索器也能答对不少开放域问题（Roberts et al., 2020）。

把「检索」与「生成」正式组装成一个联合概率模型的是 RAG（retrieval-augmented generation，Lewis et al., 2020）：对输入 $x$，先由检索器（参数 $\eta$）给出候选文档 $z$ 的分布，再由生成器（参数 $\theta$）在「输入 + 文档」条件下生成输出 $y$，并对 top-K 个文档做边际化：

$$p(y \mid x) = \sum_{z \,\in\, \text{top-}K(p_\eta)} p_\eta(z \mid x)\, p_\theta(y \mid x, z), \qquad p_\eta(z \mid x) \propto \exp\big(d_\eta(x)^{\top} d_\eta(z)\big)$$

检索器沿用 DPR 式双编码器，生成器常用 BART 一类预训练序列到序列模型。按边际化发生的位置分两档：RAG-Sequence 假设整个输出序列共用同一个候选文档，按序列边际化；RAG-Token 允许每生成一个词换一个文档。与把知识全压进参数相比，RAG 的知识显式放在外部文档里：随语料更新即时生效、容量不受参数量限制，而且——答案可以被归因到具体文档，让人能核查。

### 幻觉与归因

官方幻灯片用一页真实演示收尾：给接了网页搜索的大语言模型问答系统，提一个「某人最高被引论文」的问题，回答看起来完全合理——但 (1) 那并不是他最高被引的论文，(2) 那篇论文的被引量也并不高；更糟的是它附上的网页引用同样帮不上忙，支撑不了这个说法。这就是幻觉（hallucination）：模型流畅、自信，内容却与事实或来源不符，而「带链接」不等于「有依据」。

对策就两条腿：一是把生成接地（grounding）到检索到的证据上——RAG 这类结构强迫生成器看着文档说话，检索质量与生成忠实度可以分别度量、分别改进；二是要求归因（attribution / citation）——让每条断言都能追溯到具体来源，检索式系统天然支持逐句核查，纯参数化的闭卷模型做不到。再配合基于蕴含的一致性校验与人工抽查，才可能把「看起来对」变成「查得证」。下一讲把同样的道理推广到所有文本生成任务的评测。

## 总结

本讲的要点：
- 问答按信息源、问题类型、答案类型分类；阅读理解 (P, Q) → A 是最基本形态，SQuAD 用 EM 与 F1 评测，F1 按词级重合对多个金标取最大。
- 注意力式阅读理解（Stanford Attentive Reader、BiDAF）先对齐「问题词 ↔ 文章证据」，再预测答案端点；微调 BERT 之后，SQuAD 超过估计的人类水平。
- 平均分超过人类不等于解决：对抗样本、跨数据集泛化、行为测试都能戳破。
- 开放域问答 = 检索 + 阅读两段式（DrQA：TF-IDF 检索器 + 神经阅读器 + 远距离监督）。
- 稀疏检索靠词面匹配、败于词表失配；DPR 双编码器用问答对做对比学习，稠密检索大幅超过传统信息检索。
- 生成式问答与 RAG 把两段合成一个联合模型 $p(y \mid x) = \sum_z p_\eta(z \mid x)\, p_\theta(y \mid x, z)$：知识外置、可更新、可归因。
- 幻觉是大语言模型问答的致命威胁；grounding 与引用归因是当前的应对主线。

## 延伸阅读

- Rajpurkar et al.：[SQuAD: 100,000+ Questions for Machine Comprehension of Text](https://arxiv.org/pdf/1606.05250.pdf)（SQuAD 数据集论文）。
- Seo et al.：[Bidirectional Attention Flow for Machine Comprehension](https://arxiv.org/pdf/1611.01603.pdf)（BiDAF 论文）。
- Chen et al.：[Reading Wikipedia to Answer Open-domain Questions](https://arxiv.org/pdf/1704.00051.pdf)（DrQA 检索-阅读框架）。
- Karpukhin et al.：[Dense Passage Retrieval for Open-Domain Question Answering](https://arxiv.org/pdf/2004.04906.pdf)（DPR 双编码器与对比学习目标）。
- Lewis et al.：[Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/pdf/2005.11401.pdf)（RAG 联合模型）。
- Ribeiro et al.：[Beyond Accuracy: Behavioral Testing of NLP Models with CheckList](https://arxiv.org/pdf/2005.04118.pdf)（行为测试，阅读理解「未解决」的证据）。
