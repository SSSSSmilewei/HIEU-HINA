# 文本生成、评测与幻觉

> 本页整理翻译自 Stanford CS224n 官方课程材料（Winter 2023 讲座《Natural Language Generation》幻灯片，Xiang Lisa Li 主讲，改编自 Antoine Bosselut 与 Chris Manning 的幻灯片；© 斯坦福 CS224n 课程组，官方声明欢迎使用并致谢）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。

## 什么是自然语言生成

自然语言处理有两个侧面：自然语言理解（NLU）与自然语言生成（NLG）。NLG 关注构建「产出流畅、连贯、对人有用的语言输出」的系统，深度学习正是这一代 NLG 系统的引擎。

典型应用：机器翻译（输入源语言句子，产出目标语言译文）；对话与数字助手（输入对话历史，产出回应）；摘要（输入长文档，产出摘要）。更有趣的方向还有创意故事生成、数据到文本（data-to-text，把结构化记录写成句子——例如把 Craig 的橄榄球生涯数据写成 Craig finished his eleven NFL seasons with 8,189 rushing yards and 566 receptions for 4,911 receiving yards）、图像描述生成。而 ChatGPT 就是一个 NLG 系统——通用、能同时胜任许多生成任务，甚至写诗。

## 任务谱系：从封闭式生成到开放式生成

NLG 任务可以在「开放程度」的一条谱系上排开：机器翻译 → 摘要 → 任务型对话 → 闲聊对话 → 故事生成。翻译是最封闭的一端：输入「当局已经宣布今天是节假日。」，参考译文无非「Authorities have announced a national holiday today.」「Authorities have announced that today is a national holiday.」「Today is a national holiday, announced by the authorities.」这几种说法——输出空间不太多样。

到闲聊一端，输入「Hey, how are you?」，「Good! You?」「I just heard an exciting news, do you want to hear it?」「Thx for asking! Barely surviving my hws.」三种回答全都成立——输出空间开始变得多样。再到故事生成，「写一个三只小猪的故事」的合理输出几乎无穷无尽——输出空间极其多样。

官方的定义：开放式生成（open-ended generation）的输出分布仍有很高的自由度；非开放式生成里，输入基本决定了输出。一个形式化的办法是看条件分布的熵。这条谱系是本讲的主线：开放式与非开放式任务，需要不同的解码策略与训练方法。

## 自回归生成模型与它的训练

神经文本生成是自回归的：每个时间步 $t$，模型读入前缀 $y_{<t}$，输出下一个词 $y_t$。模型 $f$ 给出词表 $V$ 上的分数向量 $S = f(y_{<t}, \theta) \in \mathbb{R}^{|V|}$，softmax 归一化成分布：

$$P(y_t = w \mid y_{<t}) = \frac{\exp(S_w)}{\sum_{w' \in V} \exp(S_{w'})}$$

非开放式任务（如机器翻译）通常用编码器-解码器架构：这个自回归模型当解码器，前面再接一个双向编码器读输入；开放式任务（如故事生成）往往就只有这个自回归模型本身。

训练用最大似然、一次一个词：每个时间步预测训练数据里的真实下一个词 $y_t^{*}$，每步都是一个分类问题。

$$\mathcal{L} = -\sum_{t=1}^{N} \log P(y_t^{*} \mid y_{<t}^{*})$$

这套做法叫教师强制（teacher forcing）——因为每一步都把输入重置回金标前缀。推理时，解码算法 $g$ 决定怎么从分布里选词：$y_t = g(P(y_t \mid y_{<t}))$。最「显然」的算法是每步贪心选最高概率的词，但要做好生成有两条主线：改进解码、改进训练（当然还有改进训练数据与模型架构）。

## 解码策略

### 贪心解码与束搜索

贪心解码每步选分布中概率最高的词：

$$y_t = \operatorname*{arg\,max}_{w \in V}\; P(y_t = w \mid y_{<t})$$

束搜索（beam search，第 7 讲机器翻译里讲过）同样以「最大化整句对数概率」为目标，但同时保留 $b$ 个部分候选、每步扩展后只留总分最高的 $b$ 个，探索面更宽。总体上，最大概率解码适合机器翻译、摘要这类低熵任务。

### 开放式生成中，最可能的句子是复读机

对开放式任务，贪心与束搜索会出大问题。官方的经典演示（Holtzman et al., ICLR 2020）：给 GPT-2 一段「科学家在安第斯山脉一个与世隔绝的山谷里，发现了会说流利英语的独角兽」的开头，最大概率解码出的续写是一段煞有介事的「PNAS 论文」腔文字，然后 Universidad Nacional Autónoma de México（UNAM）这个短语开始自我循环：UNAM/Universidad Nacional Autónoma de México/Universidad Nacional Autónoma de México/……

为什么？自放大效应（self-amplification effect）：一个短语一旦出现，模型就越来越爱重复它。把模型变大也治不了——1750 亿参数的语言模型照样复读。更根本的问题在于：对开放式生成，「找最可能的句子」这个目标本身就不合理。人类文本每一步都把高概率集中在少数几个词上、却始终保留着不确定性；把每步的众数连起来，得到的串既不像人写的，也不符合人类文本的不确定性分布。

减少复读的办法，从易到难：启发式——禁止重复 n-gram；换训练目标——unlikelihood objective（Welleck et al., 2020，对已出现过的词加惩罚）、coverage loss（See et al., 2017，防止注意力总盯着同一批词）；换解码目标——对比解码（contrastive decoding，Li et al., 2022）搜索的是「大模型对数概率减去小模型对数概率」最大的串：

$$\mathrm{score}(x) = \log p_{\text{large LM}}(x) - \log p_{\text{small LM}}(x)$$

### 纯采样与温度

「确定性找最优」行不通，那就引入随机性：每步从模型分布里采样。

$$y_t \sim P(y_t = w \mid y_{<t})$$

采样意味着任何词都可能被选中——「He wanted to go to the」后面，restroom、grocery store、airport、bathroom、beach、doctor、hospital、pub、gym 全在候选之列。纯采样的毛病在长尾：自然语言分布是重尾的，绝大多数「明显不对」的词各自概率极小，但合起来概率可观——采样早晚会踩雷。

温度（temperature）给 softmax 加一个超参数 $\tau$，在采样前把分布重新整流：

$$P_t^{(\tau)}(y_t = w) = \frac{\exp(S_w / \tau)}{\sum_{w' \in V} \exp(S_{w'} / \tau)}$$

$\tau > 1$ 分布变平、输出更多样；$\tau < 1$ 分布变尖、输出更保守；温度既可以配采样也可以配束搜索。一个 Python 实算的小例子：设四个词的分数 $S = (2.0,\ 1.2,\ 0.3,\ -0.5)$，三个温度下的分布是：

| 词 | τ=1.0 | τ=0.7 | τ=1.5 |
| --- | --- | --- | --- |
| w1 | 0.5834 | 0.6968 | 0.4768 |
| w2 | 0.2621 | 0.2222 | 0.2797 |
| w3 | 0.1066 | 0.0614 | 0.1535 |
| w4 | 0.0479 | 0.0196 | 0.0900 |

温度从 1.0 降到 0.7，头名词的概率从 0.5834 升到 0.6968，尾部词几乎被压没；升到 1.5 则整体摊平。日常实践里 τ ≈ 0.7 是最常用的折中——既压掉长尾噪声，又别把多样性压死。

### Top-k 采样

纯采样的直接修补是 top-k 采样（Fan et al., 2018；Holtzman et al., 2018）：只在概率最高的 k 个词里采样，其余砍掉。k 常取 50（也可自定）。k 越大输出越多样但风险越高；k 越小越安全但越平庸。

但 top-k 有个与生俱来的尴尬：真实的分布是动态的。有的步分布很平，固定的小 k 会把一堆可行选项砍掉（砍得太快）；有的步分布很尖，固定的大 k 又放进一堆烂选项（砍得太慢）。该留多少词，本就不该是常数。

### 核采样（top-p）

核采样 / nucleus sampling（Holtzman et al., ICLR 2020）把「留多少」交给分布自己：取累计概率达到 p 的最小词集合（核），只在核内归一化采样：

$$V_t^{(p)} = \min\Big\{\, V' \subseteq V \;:\; \sum_{w \in V'} P_t(y_t = w \mid y_{<t}) \ge p \,\Big\}$$

分布平的时候核里词多、分布尖的时候核里词少——等效于让集合大小随分布形状自适应。后续同思路的还有两条：typical sampling（Meister et al., 2022，按分布的熵对分数重加权）、epsilon sampling（Hewitt et al., 2022，给「有效概率」设下限阈值）。

### 重排序

解码出来的串不好怎么办？重排序（re-ranking）：先解码一批候选（常见 10 个），定义一个近似质量的分数，按分数重选。最简单的分数是（低）困惑度——但要小心：复读串的困惑度恰恰极低。重排器可以考察很多性质：风格（Holtzman et al., 2018）、篇章衔接（Gabriel et al., 2021）、蕴含与事实性（Goyal et al., 2020）、逻辑一致性（Lu et al., 2020）等；还要小心校准很差的重排器；多个重排器可以组合使用。

| 策略 | 怎么选下一个词 | 直观 |
| --- | --- | --- |
| 贪心 | 每步取概率最高的词 | 快、确定，容易复读 |
| 束搜索 | 并行维护 b 个部分解，按整句对数概率留优 | 适合低熵任务（翻译、摘要） |
| 纯采样 | 从完整分布里随机采 | 自由，但长尾里藏着烂词 |
| Top-k | 只在 top-k 个词里采 | 砍掉长尾；k 固定，不随分布形状变 |
| 核采样 top-p | 在累计概率 ≥ p 的最小集合里采 | 集合大小随分布自适应 |
| 温度 | 选择前先按 τ 整流分布 | τ<1 更稳、τ>1 更野；可与上各法叠加 |

解码这一节的要点：解码仍是 NLG 的开放难题；不同解码算法是给生成注入不同偏置的手段；过去几年 NLG 最有影响的进展里，相当一部分来自对解码算法简单而有效的改造。

## 训练侧的问题与对策

复读只是症状，病根在训练：最大似然学到的分布模式有问题（diversity issues——MLE 会学坏文本分布的模式）；更深一层是暴露偏差（exposure bias）。

### 暴露偏差

教师强制训练时，模型每步的输入都是人类写的金标上下文；真正生成时，输入却是自己之前解码出来的词——训练与推理吃的东西不一样：

$$\mathcal{L}_{\text{TF}} = -\log P(y_t^{*} \mid y_{<t}^{*}) \qquad \text{vs.} \qquad \mathcal{L}_{\text{gen}} = -\log P(y_{t} \mid \hat{y}_{<t})$$

训练时错一步不要紧——下一步输入立刻重置回金标；生成时错一步却要自己扛到底，模型从没学过「从自己的错误里恢复」。

- 计划采样（scheduled sampling，Bengio et al., 2015）：训练中以概率 p 用模型自己解码的词替代金标作为下一步输入，p 随训练进程增大。实践有效，但训练目标变得古怪；
- DAgger（Ross et al., 2011）：训练中途定期用当前模型生成序列，把这些序列连同修正标签加进训练集——两者本质是同一思路的变体；
- 检索增强（Guu & Hashimoto et al., 2018）：先从人类语料检索一个原型序列（比如一条人写的回复），再学着编辑它（增、删、改）——生成结果更像人话；
- 强化学习：把生成看成马尔可夫决策过程——状态是模型对上下文的表示、动作是可生成的词、策略就是解码器、奖励来自外部打分，用奖励教会模型想要的行为（去学 CS 234）。

### 奖励从哪来：指标、行为与人类偏好

奖励函数最现成的来源就是评测指标：机器翻译用 BLEU（Ranzato et al., 2016；Wu et al., 2016）、摘要用 ROUGE（Paulus et al., 2018；Celikyilmaz et al., 2018）、看图说话用 CIDEr（Rennie et al., 2017）与 SPIDEr（Liu et al., 2017）。但要当心「刷分」：指标只是生成质量的代理。Wu et al.（2016）的教训值得背下来：「即便 RL 精调能拿到更高的 BLEU，人工对翻译质量的印象几乎没变好。」

奖励还可以绑定更具体的行为：图文一致性（Ren et al., 2017）、句子简洁度（Zhang & Lapata, 2017）、时序一致性（Bosselut et al., 2018）、话语礼貌（Tan et al., 2018）、正式度（Gong et al., 2019）。最重的砝码是人类偏好：RLHF——人类对生成文本做偏好排序，从排序学出奖励函数，再强化学习；这是 ChatGPT 背后的技术（Ziegler et al., 2019；Stiennon et al., 2020），详见[讲义 10：提示、指令微调与 RLHF](/courses/cs224n/learn/prompting-rlhf)。

训练侧要点：教师强制至今仍是训练文本生成模型的主力算法；暴露偏差让模型容易失去连贯——要么教会它从自己的坏样本里恢复（计划采样、DAgger），要么干脆不让它生成烂文本（检索 + 编辑）；RL 能让模型学会被人类偏好或指标奖励的行为。

## 困惑度

语言模型本身的内在指标是困惑度（perplexity, PPL）：对测试文本 $W = (w_1, \dots, w_N)$，把模型分配给它的概率取几何平均、再取倒数：

$$\mathrm{PPL}(W) = P(w_1, \dots, w_N)^{-1/N} = \exp\Big(-\frac{1}{N} \sum_{i=1}^{N} \log P(w_i \mid w_{<i})\Big)$$

直观上，PPL 是「每一步模型平均在多少个词之间犹豫」，它等于平均负对数似然的指数、也就是熵的指数。小算例（Python 实算）：三个词的模型概率是 0.7、0.5、0.8，连乘 0.28，PPL = 0.28 的 -1/3 次方 ≈ 1.53——平均每步在约 1.5 个「等效词」间犹豫；对应的每步平均负对数似然为 (-ln 0.7 - ln 0.5 - ln 0.8)/3 ≈ 0.424。

用 PPL 有三条纪律：只在同一数据、同一分词器下可比（换了分词 PPL 就不可比）；PPL 低不直接等于生成好——复读串的 PPL 极低，所以它能用来挑选语言模型、给重排器打分，却当不了生成质量的充分判据；对开放式任务尤其要配合下面的内容指标与人工评估一起看。

## 词重叠指标：BLEU 与 ROUGE

「内容重叠指标」一族（BLEU、ROUGE、METEOR、CIDEr 等）都在度量生成文本与金标文本的词面相似度：快、高效、无处不在。本节用官方幻灯片贯穿始终的一对句子做例子——参考句「They walked to the grocery store.」，生成句「The woman went to the hardware store.」。

### BLEU 的算式

BLEU（机器翻译的标配）由两件东西组成：修正 n-gram 精确率 $p_n$ 与短句惩罚 BP。$p_n$ 统计生成句里的 n-gram 有多少也出现在参考句里，并做截断（clipping：一个 n-gram 的匹配次数不得超过它在参考句中的次数，防止「the the the」刷分）；BP 惩罚过短的输出。BLEU-4 就是 1 到 4 阶修正精确率的几何平均，再乘上 BP：

$$\mathrm{BLEU} = \mathrm{BP} \cdot \exp\Big(\sum_{n=1}^{4} \frac{1}{4} \log p_n\Big), \qquad \mathrm{BP} = \begin{cases} 1 & c > r \\ \exp(1 - r/c) & c \le r \end{cases}$$

其中 c 是生成句长度、r 是参考句长度。一个 Python 实算的最小算例：参考「the cat sat on the red mat」（7 词），生成「the cat sat on the old mat」（7 词）。逐阶修正精确率：p1 = 6/7、p2 = 4/6、p3 = 3/5、p4 = 2/4（只有 old 不在参考里）；c = r = 7，BP = 1，于是 BLEU-4 = (6/7 × 4/6 × 3/5 × 2/4) 的 1/4 次方 ≈ 0.643。

### ROUGE 的算式

ROUGE（摘要的标配）把视角从「精确率」换成「召回」：ROUGE-N 统计参考句中的 n-gram 有多少被生成句覆盖（同样做截断计数）：

$$\mathrm{ROUGE}\text{-}N = \frac{\sum_{S \in \mathrm{Refs}} \sum_{g_n \in S} \mathrm{Count}_{\mathrm{clip}}(g_n)}{\sum_{S \in \mathrm{Refs}} \sum_{g_n \in S} \mathrm{Count}(g_n)}$$

ROUGE-L 换用最长公共子序列（LCS）：按 $R_{\mathrm{lcs}} = \mathrm{LCS}(X, Y)/m$、$P_{\mathrm{lcs}} = \mathrm{LCS}(X, Y)/n$（m、n 是两串长度）合成一个 F 值 $F_{\mathrm{lcs}}$，能容忍词序的小扰动；ROUGE-S 统计允许跳词的 skip-bigram。

### 已知缺陷

词重叠指标的命门：没有任何语义概念。官方幻灯片的名场面——问题「Are you enjoying the CS224N lectures?」的四个回答，词重叠得分是：

| 回答 | 词重叠得分 | 人工判断 |
| --- | --- | --- |
| Heck yes! | 0.61 | 正确 |
| Yes! | 0.25 | 正确 |
| Yup. | 0 | 正确（假阴性） |
| Heck no! | 0.67 | 错误（假阳性） |

「Yup.」完全正确却得 0 分（假阴性），「Heck no!」意思完全相反却是最高分（假阳性）——因为 Heck、yes 两个词面撞上了参考答案。再者，这族指标在机器翻译上本就不理想，任务越开放越糟：摘要更差（输出越长越难量），对话差得多，故事生成差得更多——而长序列还可能让你误以为分数不错。对开放式生成，词重叠指标基本失效。

## 基于模型的指标

既然词面重叠不懂语义，就用学到的表示来算语义相似度。词级：Embedding Average（Liu et al., 2016）、Vector Extrema（Liu et al., 2016）、MEANT（Lo, 2017）、YISI（Lo, 2019）、词移动距离 Word Mover's Distance（Kusner et al., 2015）；上下文级：BERTScore（Zhang et al., 2020）用 BERT 上下文嵌入，把生成句与参考句的词按余弦相似度做软匹配——不再有 n-gram 瓶颈，嵌入预训练、距离度量固定。

再往外走：句子级 Sentence Movers Similarity（Clark et al., 2019，把词移动距离搬到句嵌入上）；回归式 BLEURT（Sellam et al., 2020，在 BERT 上训练回归器，直接输出「候选文本在多大程度上通顺并传达了参考文本的意思」）；分布级 MAUVE（Pillutla et al., 2022，在量化嵌入空间里计算生成文本分布与人类文本分布的信息散度——面向「没有唯一参考答案」的开放式生成）。模型级指标与人工判断的相关性更高，但行为不可解释。

那怎么评测一个评测指标？官方答案：看它与人工评估的相关性（Liu et al., 2016）——人工判断才是金标准。

## 人工评估与单位测试

### 人工评估

自动指标够不着的地方，最终要靠人。人工评估是文本生成系统最重要的评测形式，也是开发新自动指标的金标准——新指标必须与人工评估强相关。可以总体打分，也可以按维度评：

- 流利度（fluency）
- 连贯性 / 一致性（coherence / consistency）
- 事实性与正确性（factuality and correctness）
- 常识（commonsense）
- 风格 / 正式度（style / formality）
- 语法性（grammaticality）
- 典型性（typicality）
- 冗余度（redundancy）

注意：不同实验的人工分数不可直接横向比较——即使它们声称评的是同一维度。人工评估也远不完美：慢、贵，结果不稳定、不可复现；标注员可能不合逻辑、误解题目；而且人评的是精确率不是召回（只会评你给他看的样本）。

### 单位测试与行为测试

软件工程的经验可以直接搬过来：像测程序一样测模型（CheckList，Ribeiro et al., 2020）。三类测试：最小功能测试（MFT，单独验证一种能力，比如否定句回答是否翻车）；不变性测试（INV，扰动不该改变输出，比如换人名地名）；方向期望测试（DIR，扰动应该按预期方向改变输出，比如加否定词）。上一讲义引用的 CheckList 实验里，在 SQuAD 上训练的 BERT-large 面对这类系统性扰动照样大面积出错——平均分高不等于行为正确。

从人类反馈还能学出「自动裁判」：ADEM（Lowe et al., 2017）从人类判断学一个对话系统评分模型；HUSE（Hashimoto et al., 2019）衡量模型输出分布与人类参考分布的相似度；也有把评测做成交互的：让人和模型多轮互动，在互动中评所有维度（Lee et al., 2022）。

评测一节的要点：
- 内容重叠指标是好的起点，但单靠它们不够；
- 模型级指标与人工判断更相关，但行为不可解释；
- 人工判断至关重要——但人自己就不稳定；
- 很多时候，最好的裁判是你自己：亲眼看模型生成的大样本、别只盯着数字，并且把你构建的系统的输出大样本公开发布。

## 幻觉：检测与缓解

官方幻灯片在伦理一节展示了当下 NLG 系统的真实伤口：ChatGPT 被严格过滤以避免生成有害内容，但越狱仍然存在；而即便是最规矩的回答，事实性错误照样发生。这类流畅、自信、却与事实或来源不符的输出，就是幻觉（hallucination）。

为什么会有幻觉？本讲的每块拼图都有份：最大似然只奖励「像人话」，不惩罚「不忠实」；教师强制让模型从没见过自己的错误；解码的自放大效应偏爱重复而自信的套路；把世界知识压进参数，就注定会过期、无法审计、无法引用。

检测思路四条主线：接地检查（grounding check）——用自然语言推断 / 蕴含模型逐条验证「输出能否被来源文本（或检索到的证据）蕴含」，摘要与问答里叫忠实度（faithfulness）评估；采样自洽性——同一问题采样多个回答，看关键事实是否稳定；要求引用，再逐条核对引用是否真的支撑论断；校准——让模型「知道自己不知道」，不确定时拒答。

缓解同样四板斧：接地（grounding）——把生成锚定在检索到或给定的文本上，摘要的忠实性约束、开放域问答的 RAG（上一讲义）都是这个思路，证据摆在眼前，编造空间就小；引用（citation / attribution）——要求每条断言给出可核查的出处，RAG 这类检索式系统天然支持，纯参数化的闭卷模型做不到；训练侧——用 RLHF、事实性奖励、忠实度约束把「不编造」变成被奖励的行为；解码与重排——事实性 / 蕴含重排器把「听起来对」往「查得证」拉。

同一节伦理里还要记住：NLG 系统会继承语言语料里的有害偏见——被提示时会复述负面刻板印象（Sheng et al., 2019）；对抗触发词（universal adversarial triggers，Wallace et al., 2019）只用几个字符就能引爆极毒内容；看似无害的普通提示也可能退化出毒性文本（Gehman et al., 2020）。发布前想清楚你在建什么：输出是否无害、对触发词是否稳健、用户会怎么和它互动（Zellers et al., 2019）。

## 总结

本讲的要点：
- NLG 任务按开放程度排成谱系：翻译 → 摘要 → 任务对话 → 闲聊 → 故事生成；开放式与非开放式任务需要不同的解码与训练。
- 最大概率解码适合低熵任务；开放式生成里贪心 / 束搜索会复读（自放大效应），换训练目标（unlikelihood、coverage）或解码目标（对比解码）可缓解。
- 解码谱系：贪心、束搜索、纯采样、温度整流、top-k、核采样 top-p（核大小随分布自适应）、typical / epsilon 采样、重排序。
- 暴露偏差：训练吃金标、推理吃自己的输出；解法有计划采样、DAgger、检索 + 编辑、强化学习（奖励可来自指标、行为或 RLHF 的人类偏好）。
- 困惑度 = 概率几何平均的倒数 = 平均负对数似然的指数；只在同数据、同分词下可比；低 PPL 不等于生成好。
- BLEU = 修正 n-gram 精确率的几何平均 × 短句惩罚；ROUGE 面向召回；都没有语义概念，任务越开放越失效。
- 模型级指标（BERTScore、BLEURT、MAUVE）更贴近人工判断；人工评估是金标准但贵且不稳定；单位测试（CheckList）像测软件一样测模型行为。
- 幻觉：检测靠接地检查、自洽性、引用核对、拒答校准；缓解靠 grounding、引用、RLHF、事实性重排。

## 延伸阅读

- Holtzman et al.：[The Curious Case of Neural Text Degeneration](https://arxiv.org/pdf/1904.09751.pdf)（复读、自放大与核采样的出处）。
- Fan et al.：[Hierarchical Neural Story Generation](https://arxiv.org/pdf/1805.04833.pdf)（top-k 采样）。
- Welleck et al.：[Neural Text Generation with Unlikelihood Training](https://arxiv.org/pdf/1908.04319.pdf)（unlikelihood 目标）。
- Liu et al.：[How NOT To Evaluate Your Dialogue System](https://arxiv.org/pdf/1603.08023.pdf)（词重叠指标在对话上的失败与人工评估金标准）。
- Zhang et al.：[BERTScore: Evaluating Text Generation with BERT](https://arxiv.org/pdf/1904.09675.pdf)（BERTScore）。
- Pillutla et al.：[MAUVE: Measuring the Gap Between Neural Text and Human Text using Divergence Frontiers](https://arxiv.org/pdf/2102.01434.pdf)（MAUVE）。
- Ribeiro et al.：[Beyond Accuracy: Behavioral Testing of NLP Models with CheckList](https://arxiv.org/pdf/2005.04118.pdf)（行为 / 单位测试）。
