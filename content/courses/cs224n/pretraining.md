# 预训练语言模型：BERT、GPT 与 T5

> 本页整理翻译自 Stanford CS224n 官方课程幻灯片（Winter 2023 第 9 讲「Pretraining」，© 斯坦福 CS224n 课程组，官方声明欢迎使用并致谢）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。

## 词结构与子词建模：字节对编码

此前我们见过的模型都坐在一个隐含的词表假设上：从训练集构建一个几万词的固定词表，训练时没见过的词一律映射到同一个 UNK（未知词）符号。这个假设在英文里已经勉强，在许多语言里更站不住：不少语言有复杂的词构（morphology），结果是词的类型更多、每个词出现得更少。课程举的例子是斯瓦希里语动词 ambia（「告诉」）：它有几百种变位，每种都编码时态、语气、确定性、否定、宾语信息等，固定词表加 UNK 根本盖不住这条长尾。

子词建模（subword modeling）是考虑词以下层级结构（词的一部分、字符、字节）的一类方法的总称；现代的主流做法是学出一个「词片段」词表（subword tokens），在训练和测试时把每个词都切成已知子词的序列。字节对编码（byte-pair encoding, BPE）是定义这种词表最简单有效的策略：

- 第一步：初始化词表为单个字符的集合，外加一个词尾符号；
- 第二步：统计语料中出现最多的相邻字符对 (a, b)，把拼接出的 ab 作为新子词加入词表；
- 第三步：把语料中该字符对的出现全部替换成新子词，重复二、三步，直到词表达到目标大小。

BPE 最初是为机器翻译引入 NLP 的（Sennrich et al., 2016）；相似的 WordPiece（Wu et al., 2016）被后来的预训练模型采用。子词切分之后，常见词整个进入词表，罕见词被切成（有时直观、有时不直观的）组成部分；最坏情况下，一个词会被切成和它字符数一样多的子词。固定词表方案与子词方案的对比一目了然：

| 类别 | 词 | 固定词表方案 | 子词切分 |
| --- | --- | --- | --- |
| 常见词 | hat | hat（词表下标） | hat |
| 常见词 | learn | learn（词表下标） | learn |
| 变体 / 错拼 | taaaaasty | UNK | taa## aaa## sty |
| 变体 / 错拼 | laern | UNK | la## ern## |
| 未见过的词 | Transformerify | UNK | Transformer## ify |

## 从静态词向量到上下文表示

回忆课程开头那句格言「You shall know a word by the company it keeps」（J. R. Firth, 1957）：它概括了分布语义学，也催生了 word2vec。但 Firth 在 1935 年还说过更激进的一句话：一个词的完整意义总是依赖上下文的，脱离完整上下文的意义研究不可当真。看句子 I record the record：两个 record 的含义截然不同，而静态词向量给它们的向量一模一样。上下文相关的意义，需要上下文相关的表示。

2017 年前后的「标准配置」是：从预训练词向量出发（词向量本身不带任何上下文），再在下游任务的训练里教会 LSTM 或 Transformer 怎么把上下文织进表示。这带来两个问题：其一，下游任务（比如问答）的训练数据必须足以教会语言里所有上下文层面的规律；其二，网络里的绝大多数参数都是随机初始化的——「怎么表示语言」的知识几乎全部要从任务数据重新学起，又贵又浪费。

第一个有影响力的上下文表示模型 ELMo（Embeddings from Language Models，Peters et al., 2018）把预训练往前推了一步：预训练一个双向 LSTM 语言模型。前向语言模型学习从左侧上下文预测每个词，后向语言模型学习从右侧上下文预测每个词，两者在大语料上联合预训练，目标是两个方向负对数似然之和：

$$
\mathcal{L}_{\text{biLM}}(\theta) = \sum_{t=1}^{T} \Big[\, -\log p\big(w_t \mid w_1, \dots, w_{t-1};\, \overrightarrow{\theta}\,\big) \;-\; \log p\big(w_t \mid w_{t+1}, \dots, w_T;\, \overleftarrow{\theta}\,\big) \Big]
$$

ELMo 给词 $w_k$ 的向量不再是单个静态向量：把每一层 LSTM 的前向隐状态 $\overrightarrow{h}_k^{(j)}$ 与后向隐状态 $\overleftarrow{h}_k^{(j)}$ 拼接成 $h_k^{(j)}$，再对全部 $2L+1$ 层（含词嵌入层）做可学习的加权组合：

$$
\text{ELMo}(w_k) = \gamma \sum_{j=0}^{L} s_j\, h_k^{(j)}, \qquad h_k^{(j)} = \big[\, \overrightarrow{h}_k^{(j)} ;\, \overleftarrow{h}_k^{(j)} \,\big]
$$

其中 $s_j$ 是经 softmax 归一化的层权重，$\gamma$ 是按任务可学的标量；下游任务冻结 ELMo，直接把上下文向量喂给任务模型。同一个词第一次拥有随句子变化的向量，「I record the record」的歧义被正确处理。不过 LSTM 的长程建模能力与训练并行度都有限，上下文表示的真正爆发还要等 Transformer 与「预训练整个模型」的思路：现代 NLP 里，网络全部（或几乎全部）参数都由预训练初始化；预训练方法把输入的一部分藏起来，训练模型把它们重建出来。这一招同时收获三样东西：强的语言表示、好的 NLP 模型参数初始化，以及一个可以从中采样的语言概率分布。

幻灯片用一连串「补全填空」来说明重建输入能教会模型什么——一个空，就考出了从句法到常识的一整套知识：

- Stanford University is located in __________, California. —— 世界知识（trivia）
- I put ___ fork down on the table. —— 句法
- The woman walked across the street, checking for traffic over ___ shoulder. —— 共指消解
- I went to the ocean to see the fish, turtles, seals, and _____. —— 词汇语义 / 主题
- Overall, the value I got from the two hours watching it was the sum total of the popcorn and the drink. The movie was ___. —— 情感
- Iroh went into the kitchen to make some tea. Standing next to Iroh, Zuko pondered his destiny. Zuko left the ______. —— 基础推理
- I was thinking about the sequence that goes 1, 1, 2, 3, 5, 8, 13, 21, ____ —— 基础算术（下一项是 34，斐波那契数列的下一项）

## 用语言模型预训练与「预训练—微调」范式

最早的「预训练整个模型」用的正是我们熟悉的语言建模任务（Dai and Le, 2015）：建模 $p_\theta(w_t \mid w_{1:t-1})$，即给定过去上下文后词的概率分布——这个任务的数据取之不尽（至少英文如此）。拿一大段语料，训练一个神经网络（Transformer、LSTM 等）做语言建模，把得到的网络参数存下来。

$$
p_\theta(w_1, w_2, \dots, w_T) = \prod_{t=1}^{T} p_\theta\big(w_t \mid w_1, \dots, w_{t-1}\big)
$$

$$
J_{\text{LM}}(\theta) = -\frac{1}{T} \sum_{t=1}^{T} \log p_\theta\big(w_t \mid w_1, \dots, w_{t-1}\big)
$$

预训练/微调范式（pretraining/finetuning paradigm）把预训练用作下游任务的参数初始化：第一步预训练——大量文本，学通用规律；第二步微调——不多的标注，适配任务。这也是 BERT 时代「预训练一次、微调多次」（pretrain once, finetune many times）的胜出公式。

从「训练神经网络」的视角看，它为什么有效？预训练先近似求解 $\min_\theta \mathcal{L}_{\text{pretrain}}(\theta)$ 得到 $\hat{\theta}$；随后从 $\hat{\theta}$ 出发的微调近似求解 $\min_\theta \mathcal{L}_{\text{finetune}}(\theta)$。可能的原因是：随机梯度下降（SGD）在微调期间（相对地）不会离 $\hat{\theta}$ 太远，于是（一）$\hat{\theta}$ 附近的微调局部极小值可能恰好泛化得很好；（二）微调损失在 $\hat{\theta}$ 附近的梯度可能传播得特别顺畅。预训练把优化送达了一个「既好学、学完又好用」的出发点。

## 三类架构、三种预训练目标

架构决定预训练目标：模型能看什么、不能看什么，决定了哪种自监督任务成立，也决定了它天然的用武之地。本讲把预训练模型分成三族：

| 架构 | 上下文可见性 | 预训练目标 | 代表模型 | 天然用武之地 |
| --- | --- | --- | --- | --- |
| 编码器 | 双向，能看未来词 | 掩码语言模型 | BERT | 句子 / 文本分类、序列标注 |
| 编码器-解码器 | 编码器双向，解码器从左到右 | 跨度损坏（去噪） | T5 | 文本到文本的转换（翻译、摘要、问答） |
| 解码器 | 从左到右单向 | 自回归语言建模 | GPT 系列 | 自由生成、对话、上下文学习 |

本页剩下的部分就沿这三条线走：先讲编码器（BERT），再讲编码器-解码器（T5），最后讲解码器（GPT，连同它引出的上下文学习与 scaling 问题）。解码器的预训练最朴素——就是上面写出的语言建模目标；真正需要动脑筋的，是「看得见未来」的编码器与编码器-解码器怎么预训练。

## BERT：掩码语言模型与下一句预测

编码器拿得到双向上下文、能看见未来词，所以压根没法做语言建模——未来会把答案漏出来。Devlin et al., 2018（Devlin et al., 2018）的提案是掩码语言模型（Masked LM）：把输入里随机约 15% 的 token「掩掉」，让模型把它们预测回来。记被掩码版输入为 $\tilde{x}$，我们学的是 $p_\theta(x_i \mid \tilde{x})$，损失只加在被掩掉的位置上：

$$
h_1, \dots, h_T = \text{Encoder}_\theta\big(\tilde{x}_1, \dots, \tilde{x}_T\big)
$$

$$
\mathcal{L}_{\text{MLM}}(\theta) = -\sum_{i \in M} \log \frac{\exp\big(h_i^{\top} e_{x_i}\big)}{\sum_{w \in V} \exp\big(h_i^{\top} e_w\big)}
$$

其中 $M$ 是被掩位置集合，$e_w$ 是词 $w$ 的输出嵌入。BERT 对被选中 token 的处理刻意不是「一律换成 [MASK]」：选中的 15% 里，80% 换成 [MASK]，10% 换成一个随机 token，10% 保留原词（但照样要预测它）。算个具体账（已用 Python 实算）：输入 200 个 token 时约选中 30 个，其中 24 个变成 [MASK]、3 个换成随机词、3 个保持原样。这么设计的动机：若被掩位置永远显示 [MASK]，模型就会偷懒、不好好给非掩码词建强表示——而微调时的输入里根本见不到 [MASK]。80/10/10 的配方让每个位置都被有效监督。

掩码语言模型之外，BERT 的预训练输入是两段连续文本，模型还要预测第二段是否真的接在第一段之后、还是随机采样来的——这就是下一句预测（next sentence prediction, NSP）。后来的工作（Liu et al., 2019，即 RoBERTa）认为这个 NSP 并不必要：去掉它、单纯训练更久，效果不降反升。NSP 与 MLM 之争只是预训练目标之争的注脚，真正的权重在数据与算力。

BERT 的输入格式是 [CLS] 句子A [SEP] 句子B [SEP]。[CLS] 与文本内容无关，它只负责把整个序列的信息汇总成一个向量：微调时通常取 [CLS] 顶层隐状态，接一个随机初始化的线性层 $y \sim A h_{[\text{CLS}]} + b$，用交叉熵把整个网络一起训好。[SEP] 分隔句子A与句子B，天然支持句对任务（复述识别、自然语言推理等）。任何有固定标签空间的任务，都能翻成「单句 / 句对 + [CLS] 分类」的形式。

两个公开的模型卡：BERT-base，12 层、768 维隐状态、12 个注意力头、1.1 亿参数；BERT-large，24 层、1024 维、16 个头、3.4 亿参数。预训练数据：BooksCorpus（8 亿词）与英文维基百科（25 亿词）。预训练很贵，单张 GPU 不现实——BERT 用 64 颗 TPU 芯片一共训了 4 天；微调在单张 GPU 上可行又常见，「预训练一次、微调多次」。微调后的 BERT 在一大片任务上刷新当时的最优结果：QQP（Quora 复述问题）、QNLI（问答文本上的推理）、SST-2（情感分析）、CoLA（语法可接受性）、STS-B（语义相似度）、MRPC（微软复写语料）、RTE（小规模自然语言推理）。

但预训练编码器也有明确的边界：如果你的任务要生成序列，请改用预训练解码器。BERT 一类编码器不能自然地支撑自回归的逐词生成——掩码目标从不把「下一个词」与「已生成的词」绑定，推理时需要的生成动力学在预训练里从未被练习过。摘要、对话、自由生成是解码器的地盘。

你会见到很多 BERT 变体（RoBERTa、SpanBERT 等），两条公认有效的改进：RoBERTa——主要就是训得更久、去掉下一句预测；它的结论是：更多算力、更多数据，即使完全不改 Transformer 编码器本身，也能让预训练更好。SpanBERT——掩掉连续的整段 span 而不是零散位置，造出更难也更有用的预训练任务，逼模型学习整个片段上的表示，而不是只做单 token 的「听写」。

## 使用预训练模型的三种方式：微调、探针、提示

完全微调（full finetuning）解锁全部预训练参数，连同新加的任务头一起在下游数据上更新整个网络——效果最好，但显存开销大（要存整套梯度和优化器状态）。参数高效微调（parameter-efficient finetuning）一族则做受约束的适配：前缀微调（Prefix-Tuning，Li & Liang, 2021）在输入前拼一段可学习的前缀参数、冻结全部预训练参数，前缀被模型当作真实词一样处理；它的好处是推理时批里每个元素甚至可以跑各自不同的「微调过的模型」。

低秩适配（LoRA，Hu et al., 2021）学的是微调前后权重矩阵之间的低秩「差值」，比前缀微调更好学：

$$
W' = W + AB, \qquad W \in \mathbb{R}^{d \times d},\;\; A \in \mathbb{R}^{d \times k},\;\; B \in \mathbb{R}^{k \times d},\;\; k \ll d
$$

只更新 $A$ 和 $B$，$W$ 保持冻结；$k$ 远小于 $d$，可训练参数量骤降一两个数量级，部署时 $W + AB$ 还能折叠回同一个矩阵形状。

探针（probing）回答另一类问题：预训练到底在模型里装了什么？做法是冻结全部预训练参数，把某一层的表示喂给一个很小的探针模型（通常是线性分类器），只训练探针。若线性探针能从该层表示里读出某个属性（词的词性、句子的情感极性），说明该属性（至少线性地）编码在这层表示里。不过要小心：探针越强，越容易把「探针自己的学习能力」误当成「预训练表示的能力」，所以可靠的结论通常要报告多种探针强度下的结果。

提示（prompting）则完全不碰参数：用输入文本本身告诉模型该做什么——给几个示例或一句任务说明，让预训练概率分布接着往下走。它成本最低（推理即可）但对提示写法最敏感，本站下一页「提示学习、指令微调与 RLHF」整页都在讲它。三种用法的差别在于监督信号落在哪：微调把监督落进参数的梯度更新，探针把监督落进读取表示的小分类器，提示把监督落进输入文本本身。

| 用法 | 更新的参数 | 开销 | 典型问题 |
| --- | --- | --- | --- |
| 完全微调 | 全部参数 | 高（吃显存） | 这个任务上它能做多好？ |
| 参数高效微调 | 前缀或低秩差值 | 中 | 一套预训练权重怎么适配多任务？ |
| 探针 | 只训练小探针 | 低 | 表示里编码了什么？ |
| 提示 | 不更新任何参数 | 最低（推理即可） | 输入文本指定了什么任务？ |

## GPT：自回归预训练、scaling 与上下文学习

2018 年的 GPT（Radford et al., 2018）第一次证明了大规模预训练解码器可行：12 层 Transformer 解码器、1.17 亿参数、768 维隐状态、3072 维前馈隐层，BPE 编码 4 万次合并，在 BooksCorpus（7000 多本不同的书，长连续文本利于学长程依赖）上预训练。一个冷知识：缩写「GPT」从未出现在原始论文里，它既可能是 Generative PreTraining 也可能是 Generative Pretrained Transformer 的缩写。

微调解码器时怎么排布输入？以自然语言推理为例：前提「The man is in the doorway」、假设「The person is near the door」大致被排成 [START] 前提 [DELIM] 假设 [EXTRACT] 这样的 token 序列，线性分类器加在 [EXTRACT] 的表示上。另一种做法：在最后一个词的隐状态上训分类器 $y \sim A h_T + b$——其中 $A$、$b$ 随机初始化、要从头学，梯度穿过整个网络回传。

解码器天生适合生成：微调时直接沿用预训练好的 $p_\theta(w_t \mid w_{1:t-1})$ 来生成（输出投影 $A, b$ 本身就是语言模型的一部分、已经预训练过），因此在输出词表与语体都类似预训练数据的任务上得心应手——对话（上下文 = 对话历史）、摘要（上下文 = 文档）。GPT-2 是放大版的 GPT（15 亿参数），训练数据也更多（约 40GB 的网络文本，WebText），采样出的自然语言已经相当可信。

GPT-3（Brown et al., 2020）是规模的又一次跃迁：1750 亿参数、超过 600GB 数据。它让「上下文学习」（in-context learning）这个新用法出了名：非常大的语言模型不做任何梯度更新，仅凭你在上下文里给的示例，就似乎完成了某种学习——上下文里的示例指定了要做的任务，条件分布在一定程度上照着示例把任务「演」出来。幻灯片的法译英例子：上下文里放好 thanks -> merci、hello -> bonjour、mint -> menthe，再问 otter ->，模型接出 loutre（水獭）。

GPT-3 的 scaling 账值得背下来：1750 亿参数、3000 亿 token 训练文本；粗略地，训练一个大 Transformer 的开销随「参数量 × token 数」增长——$175 \times 10^9$ 乘 $300 \times 10^9$ 约 $5.25 \times 10^{22}$（已用 Python 实算）。OpenAI 选的参数-token 配比是最优吗？后来的工作说不是：同样算力下更均衡的参数/数据配比（约 700 亿参数的模型）能胜过大得多的 GPT-3——「大」要用在刀刃上才算数。

幻灯片给这一段起名「超大模型与上下文学习」，并在这里给思维链（chain-of-thought，Wei et al., 2023）埋了伏笔：前缀不仅可以充当任务说明书，还可以当「草稿纸」（scratch pad）——让模型先写推理的中间步骤、再给最终答案，多步推理任务的正确率明显上升。这是一种不需要梯度更新的纯提示技巧，下一页展开。

## T5：把一切任务统一为文本到文本

编码器-解码器两头都要：编码器读入输入、享受双向上下文；解码器从左到右生成。预训练的第一种选择是「带前缀的语言建模」：把输入的前缀 $w_1, \dots, w_T$ 交给编码器、不预测它，解码器自回归地补出其余部分——编码器侧受益于双向上下文，解码器侧用语言建模训练整个模型：

$$
h_1, \dots, h_T = \text{Encoder}\big(w_1, \dots, w_T\big), \qquad h_i = \text{Decoder}\big(w_1, \dots, w_{i-1};\; h_1, \dots, h_T\big), \quad i > T
$$

$$
y_i \sim A h_i + b, \qquad i > T
$$

Raffel et al., 2018（Raffel et al., 2018）发现效果最好的是跨度损坏（span corruption）：把输入里不同长度的 span 换成互不相同的占位符，让解码器输出的正是被删掉的那些 span。这个去噪目标在文本预处理里实现，解码器一侧看起来仍是语言建模。他们发现：对他们的任务，编码器-解码器好于解码器，跨度损坏（去噪）好于纯语言建模。这个模型就是 T5（Text-to-Text Transfer Transformer）。

T5 的思想贡献是把所有任务统一进同一个接口——文本进、文本出：翻译、摘要、问答、分类，统统排成「指令 + 输入」到「文本输出」的形式。T5 发布了从 2.2 亿到 110 亿参数的系列模型，最大的 T5 有 110 亿参数。一个迷人的性质：T5 能被微调来回答五花八门的问题、从参数里检索知识——在 NQ（Natural Questions）、WQ（WebQuestions）、TQA（Trivia QA，均取开放式版本）这类问答基准上，模型越大，闭卷答题的正确率越高——预训练把世界知识装进了参数。

## 预训练教会了什么、目标之间的取舍

回到本页开头的填空题：预训练究竟教了什么？越来越多的证据表明，预训练模型学到了语言统计性质的一大类东西——世界知识、句法、共指、词汇语义、情感、基础推理、基础算术。斐波那契那个例子值得单说：模型通常能填出 34（数列的下一项），但这更像「续出一段像样的序列」，而不是真的掌握了斐波那契递推——模型并没有学会斐波那契数列。还要看到，预训练学的不全是好东西：模型也会学到、并可能放大种族主义、性别歧视等各种坏偏见，可解释性一讲会展开。

把三种预训练目标摆在一起，各自的代价一目了然：

- 自回归语言建模：预训练与用法完全一致——练什么、考什么，每个 token 都有一份监督信号；但每个位置只能看见左侧上下文，与需要双向理解的任务错位，做分类还得靠 [START]/[DELIM]/[EXTRACT] 这类特殊输入排版。
- 掩码语言模型：编码器获得双向理解，天然贴合分类与标注；但只有 15% 的位置有监督信号，[MASK] 标记在微调输入中永远见不到（训练与用法错位），而且无法自回归生成。
- 跨度损坏：编码器看见完整的损坏输入，解码器练习生成被挖掉的 span，监督密度与生成练习两者兼得；代价是要上编码器-解码器架构、外加一条负责挖空的预处理流水线。

| 预训练目标 | 架构 | 优点 | 代价 |
| --- | --- | --- | --- |
| 自回归语言建模 | 解码器 | 练什么考什么，监督最密 | 只能单向，做分类要特殊排版 |
| 掩码语言模型 | 编码器 | 双向理解，天然贴分类 | 仅 15% 位置有监督，生成弱 |
| 跨度损坏 | 编码器-解码器 | 理解生成兼顾，难度可调 | 架构更大，要做预处理 |

一句话收束本讲：解码器在生成上一骑绝尘，如今最大的预训练模型全是解码器；编码器仍是理解类任务最顺手的选择；编码器-解码器（T5）提供了统一的文本到文本接口。选哪个，取决于任务、数据与算力。官方作业 5（站内模块三的作业条目）的微调部分考的正是本讲内容——去亲手体会「预训练一次、微调多次」。

## 总结

- 子词建模解决新词与错拼的长尾：BPE 从高频字符对出发自底向上造词片段表，没见过的词也能用已知碎片拼出来。
- 静态词向量装不下语境：ELMo 预训练双向 LSTM 给出上下文向量；「全部参数预训练、靠重建被掩输入学习」在 Transformer 时代全面铺开。
- 预训练=参数初始化：微调期间 SGD 相对贴着预训练解附近走，附近的极小值泛化好、梯度传播顺。
- BERT 用掩码语言模型（80/10/10 配方）加下一句预测，[CLS] 上接分类头微调；RoBERTa 证明训得更久、去掉 NSP 更划算。
- 三种用法各就其位：完全/参数高效微调（前缀、LoRA）改参数，探针冻结编码器只训小探针，提示不动参数、靠输入指定任务。
- GPT 系列自回归预训练从 1.17 亿一路 scaling 到 1750 亿；GPT-3 让上下文学习出了名；训练开销大致随参数量×token 数增长，参数与数据的配比要算着花。
- T5 把一切任务统一为文本到文本，用跨度损坏预训练；模型越大，参数里带的世界知识越多。
- 预训练教会的不只是句法：还有知识、推理、算术，也包括偏见；目标（自回归/掩码/跨度损坏）的取舍由架构与用法决定。

## 延伸阅读

- Devlin et al.：[BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding](https://arxiv.org/pdf/1810.04805.pdf)（BERT 原始论文）。
- Radford et al.：[Improving Language Understanding by Generative Pre-Training](https://s3.amazonaws.com/openai-assets/research-covers/language-unsupervised/language_understanding_paper.pdf)（GPT-1）。
- Radford et al.：[Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf)（GPT-2）。
- Brown et al.：[Language Models are Few-Shot Learners](https://arxiv.org/pdf/2005.14165.pdf)（GPT-3）。
- Raffel et al.：[Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer](https://arxiv.org/pdf/1910.10683.pdf)（T5）。
- Liu et al.：[RoBERTa: A Robustly Optimized BERT Pretraining Approach](https://arxiv.org/pdf/1907.11692.pdf)。
- Peters et al.：[Deep Contextualized Word Representations](https://arxiv.org/pdf/1802.05365.pdf)（ELMo）。
- Hu et al.：[LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/pdf/2106.09685.pdf)。
