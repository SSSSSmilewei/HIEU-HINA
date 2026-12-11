# 提示学习、指令微调与 RLHF

> 本页整理翻译自 Stanford CS224n 官方课程幻灯片（Winter 2023 第 11 讲「Prompting, Instruction Finetuning, and RLHF」，© 斯坦福 CS224n 课程组，官方声明欢迎使用并致谢）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。

## 主题：从语言模型到助手

前两讲我们看到：模型越来越大、训练数据越来越多，而预训练教会的东西相当多——世界知识、句法、共指、词汇语义、情感、基础推理、基础算术，全部出现在「填空」学会的分布里。现有证据还更远：语言模型似乎对智能体、信念与行动做了初步的建模（Language Models as Agent Models，Andreas, 2022），在数学（SAT 类考题）、代码（Copilot 一类编程助手）、乃至医学问答上都有亮眼表现，尽管可靠性都有限。

多任务助手产品（微软 Bing、OpenAI ChatGPT、Google Bard、Anthropic Claude）已经问世。可它们是怎么从「Stanford University is located in ___」这样的填空机器，变成会答任何问题、肯认错、听得懂指令的助手的？本讲沿三级台阶回答：(1) 零样本 / 少样本提示（prompting）与上下文学习；(2) 指令微调；(3) 人类反馈强化学习（RLHF）。

## 涌现的能力：从 GPT 到 GPT-3

先把 GPT 家族的三块里程碑摆出来。GPT（Radford et al., 2018）：1.17 亿参数、12 层 Transformer 解码器，在 BooksCorpus（7000 多本书、约 4.6GB 文本）上预训练；它证明了「大规模语言建模可以成为下游任务（比如自然语言推理）的预训练技术」——微调时把输入排成 [START] 前提 [DELIM] 假设 [EXTRACT]。

GPT-2（Radford et al., 2019）：架构不变，参数 1.17 亿升到 15 亿；数据从 4GB 换成 40GB 网络文本（WebText：从 Reddit 上被顶 3 票以上的链接爬取，用社区点赞当人工质量的粗代理）。它的招牌发现是「涌现的零样本学习」——不需要示例、不需要梯度更新，仅靠把任务写成合适的序列预测问题，就能做不少任务：

- 写成序列预测任务：比如问答——Passage: Tom Brady... Q: Where was Tom Brady born? A: ...，让模型在 A: 之后接下去；
- 比较序列概率：比如 Winograd 模式挑战（Winograd Schema Challenge，Levesque, 2011）——The cat couldn't fit into the hat because it was too big. 里的 it 指猫还是帽子？等价于比较 P(... because the cat was too big) 与 P(... because the hat was too big) 哪个更大；
- 巧用提示词：比如在新闻末尾接上 TL;DR:（Too Long, Didn't Read），模型就会续出一条摘要。

不做任何任务专用微调，GPT-2 就在多个语言建模基准上达到当时最优（比如考长篇语篇依赖的 LAMBADA）；在 CNN/DailyMail 上的零样本摘要，也逼近 2018 年用 28.7 万条标注样本训练的监督模型。零样本从此成了一门「提示工程」的手艺。

GPT-3（Brown et al., 2020）：参数从 15 亿跃到 1750 亿、数据从 40GB 涨到超过 600GB。它让「少样本学习」出了名：只需在输入前面拼上该任务的几个示例，模型就能照做。这个现象叫上下文学习（in-context learning），强调学新任务完全不做梯度更新（另有做梯度更新的少样本学习文献，与本讲无关）。

幻灯片的标准演示是法译英：上下文里给 thanks -> merci、hello -> bonjour、mint -> menthe，然后问 otter ->；模型接出 loutre（水獭）。示例指定了任务，条件分布照着把任务「演」出来。更有意思的是，少样本能力是模型规模的涌现属性：以 100-shot 的合成「单词复原」任务为例——循环字母 pleap -> apple、随机插入 a.p!p/l!e -> apple、倒序 elppa -> apple——小模型全军覆没，只有足够大的模型才能像样。

但提示有天花板：有些任务纯靠提示太难学，尤其是要多步推理的。幻灯片给的例子是多位数加法——三个「示例」全部成立（已用 Python 实算），模型依然学不会竖式：

| 算式 | 校验 |
| --- | --- |
| 19583 + 29534 = 49117 | 成立 |
| 98394 + 49384 = 147778 | 成立 |
| 29382 + 12347 = 41729 | 成立 |
| 93847 + 39299 = 133146 | 这是要模型填的「?」 |

（顺带一提，这类任务人类也吃力。）解法不是加参数，而是改提示。把这一节的得失记在账上：

- 得：不需要微调、拿来就用；提示技巧（比如思维链）能进一步提高成绩。
- 失：能塞进上下文的示例有限；复杂任务恐怕还是绕不开梯度更新。

## 思维链提示

思维链（chain-of-thought, CoT，Wei et al., 2022；另见 Nye et al., 2021）在提示层面解多步推理：在少样本示例里不止给「答案」，还给完整的「推理过程」，让模型学着先写中间步骤、再下结论——相当于把草稿纸写进前缀里让模型照抄这个习惯。CoT 同样是模型规模的涌现属性：小模型上收益甚微，大模型在中学数学应用题等任务上出现台阶式跃升。

那推理的示例能不能省掉？Kojima et al., 2022 发现零样本也行：在提示里加一句「Let's think step by step」，就构成零样本思维链。幻灯片例子：Q: A juggler can juggle 16 balls. Half of the balls are golf balls, and half of the golf balls are blue. How many blue golf balls are there? 被引导逐句思考的模型推道：总共 16 个球，一半是高尔夫球，即 8 个；高尔夫球里一半是蓝的，即 4 个——答案是 4（16 ÷ 2 ÷ 2，已用 Python 实算）。零样本思维链大幅超过朴素零样本，但仍逊于手工写的少样本思维链。

提示还能让模型自己来写：LM-designed prompting（Zhou et al., 2022）让模型生成候选指令、按效果留下最好的再迭代，机器设计的提示有时胜过人写的。至此「提示工程」成了一门试错的黑魔法：换个措辞，同一个模型可能从「会做」翻到「不会做」；也出现了故意绕过安全限制的「越狱」（jailbreak）式提示——用法很宽，规矩还在建。

## 指令微调

先摆清前提：语言建模不等于帮助用户（Language models are not aligned with user intent，Ouyang et al., 2022）。幻灯片的例子：人说「A giant rocket ship blasted off from Earth carrying astronauts to the moon. The astronauts landed their spaceship on the moon and walked around exploring the lunar surface. Then they returned safely back to Earth, bringing home moon rocks to show everyone.」——作为对模型的输入，用户的意图是「给我讲讲登月」或「继续这个话题」；但语言模型只会把它当成网上文本来续写。语言模型学的是网络文本的分布，不是用户意图的分布。

救药还是第 9 讲的范式，只是把第二步也规模化：第一步预训练（大量文本，学通用规律），第二步「在很多任务上微调」。指令微调（instruction finetuning）从许多任务收集（指令, 输出）配对样例来微调 LM，然后在没见过的任务上评估——期望模型学会「照指令办事」这个通用能力。代表作是 FLAN 系列：把第 9 讲的 T5（跨度损坏预训练的编码器-解码器）在 1800 个额外任务上微调出 FLAN-T5（Chung et al., 2022）；一个规律是：模型越大，指令微调带来的涨幅越大（bigger model, bigger delta）。

和往常一样，数据与模型规模是成败关键。比如 Super-NaturalInstructions 数据集（Wang et al., 2022）收录超过 1600 个任务、300 万条以上样例，覆盖分类、序列标注、改写、翻译、问答……这种模型怎么评估？新基准随之登场：MMLU（Massive Multitask Language Understanding，Hendrycks et al., 2021）衡量 57 个知识密集型任务上的表现；BIG-bench（Srivastava et al., 2022）收集了 200 多个任务。指令微调后的模型在这些基准上也明显更强。（FLAN-T5 的公开演示在 Hugging Face 上就有，值得亲手一试。）

但指令微调有两条明显的局限，一条在数据上、一条在目标上：

- 收集标准答案昂贵：几千个任务都要人工标注正确输出，代价不小；
- 开放式生成没有对错：「写一个关于小狗和她的宠物蚂蚱的故事」——哪一篇才是「标准答案」？
- token 级损失一视同仁：语言建模对每个 token 的错误同罚，但有的错重、有的错轻——模型答「Avatar is a fantasy adventure musical」，与正确的「Avatar is a fantasy TV show」只差两三个 token，损失几乎一样，可事实性对错在人眼里是二元的；
- 于是即便做完指令微调，语言模型的目标仍不等于「满足人类偏好」。

那能不能直接优化人类偏好？能——但「人类偏好」是个不可微的目标，得请出强化学习的工具箱。

## RLHF：直接优化人类偏好

设想我们在微调一个具体任务，比如摘要。对语言模型采样出的每份摘要 $s$，假如有一种办法拿到人类给它的奖励 $R(s) \in \mathbb{R}$（越高越好）：摘要 $s_1$「An earthquake hit San Francisco. There was minor property damage, but no injuries.」得 $R(s_1) = 8.0$；摘要 $s_2$「The Bay Area has good weather but is prone to earthquakes and wildfires.」跑题了，得 $R(s_2) = 1.2$。我们要做的是最大化模型采样输出的期望奖励（为数学简洁起见，这里假设只有一条固定提示）：

$$
\max_\theta \; \mathbb{E}_{\hat{s} \sim p_\theta(s)}\big[ R(\hat{s}) \big]
$$

$R$ 不可微，普通梯度上升做不动。强化学习研究这类问题已经很多年（REINFORCE，Williams, 1992；教科书见 Sutton & Barto, 1998）；2013 年前后深度 RL 在游戏上复兴（Mnih et al., 2013），而把它用到现代语言模型上（Ziegler et al., 2019；Stiennon et al., 2020；Ouyang et al., 2022）是更晚的事——一个关键原因是 PPO（Schulman et al., 2017）等能训大网络的 RL 算法成熟了。先把最简单的策略梯度推一遍。

目标函数的梯度怎么拿？按期望的定义展开，再用梯度的线性：

$$
\nabla_\theta\, \mathbb{E}_{\hat{s} \sim p_\theta(s)}\big[R(\hat{s})\big] \;=\; \nabla_\theta \sum_s R(s)\, p_\theta(s) \;=\; \sum_s R(s)\, \nabla_\theta p_\theta(s)
$$

注意妙处：$R(s)$ 不可微没关系——我们现在对 $p_\theta(s)$ 求梯度，$R(s)$ 只是被乘在旁边的一个数。接下来用「对数微分技巧」（log-derivative trick）：对 $\log p_\theta(s)$ 求梯度，

$$
\nabla_\theta \log p_\theta(s) = \frac{1}{p_\theta(s)} \nabla_\theta p_\theta(s) \quad\Longrightarrow\quad \nabla_\theta p_\theta(s) = p_\theta(s)\, \nabla_\theta \log p_\theta(s)
$$

代回去，把「梯度重新塞回期望里」：

$$
\sum_s R(s)\, \nabla_\theta p_\theta(s) = \sum_s p_\theta(s)\, R(s)\, \nabla_\theta \log p_\theta(s) = \mathbb{E}_{\hat{s} \sim p_\theta(s)}\big[\, R(\hat{s})\, \nabla_\theta \log p_\theta(\hat{s}) \,\big]
$$

期望出来了，就能用蒙特卡洛采样估计：采 $s_1, \dots, s_m \sim p_\theta$，用样本平均逼近期望，得到更新规则：

$$
\nabla_\theta\, \mathbb{E}_{\hat{s} \sim p_\theta(s)}\big[R(\hat{s})\big] \;\approx\; \frac{1}{m} \sum_{i=1}^{m} R(s_i)\, \nabla_\theta \log p_\theta(s_i)
$$

$$
\theta_{t+1} := \theta_t + \frac{\alpha}{m} \sum_{i=1}^{m} R(s_i)\, \nabla_{\theta_t} \log p_{\theta_t}(s_i)
$$

「强化学习」的名字正来自这里：奖励为正的样本，其概率的梯度整体被推高（reinforce，让它下次更容易发生）；奖励为负则整体压低。要强调：这是极简的骨架——真拿它训语言模型会立刻翻车（想想方差、采样成本、探索），完整的 RL 处理超出本课范围（可以去听 CS234）。

上面整套的前提是「奖励 $R$ 随叫随到」。问题一：人在回路里太贵——每条样本都要人来打分，标不起。解法（Knox & Stone, 2009）：把「预测人类偏好」本身当成一个 NLP 问题——用标注好的偏好数据训一个奖励模型 $RM_\phi(s)$，优化时用 $RM_\phi$ 代替真人。

问题二：人类判断有噪声、且标尺不统一——同一份摘要今天打 8.0、明天打 6.6，换个标注员又是一个数，绝对分不可靠。解法：不问绝对分，只问成对比较（pairwise comparison），可靠性高得多（Phelps et al., 2015；Clark et al., 2018）。比如同一篇文章下，让标注员在两份摘要里挑更好的：$s_1$（地震有轻微财产损失、无人受伤）胜过 $s_3$（「造成大规模损失」的夸大版）胜过 $s_2$（跑题的天气版）。对成对比较数据拟合 Bradley-Terry 模型（Bradley-Terry, 1952）：「赢」的样本 $s_w$ 应该比「输」的样本 $s_l$ 得分更高，最大化人类裁决的概率：

$$
\mathcal{L}_{\text{RM}}(\phi) = -\, \mathbb{E}_{(s_w,\, s_l) \sim D}\Big[ \log \sigma\big( RM_\phi(s_w) - RM_\phi(s_l) \big) \Big]
$$

其中 $\sigma$ 是 sigmoid 函数。算一笔具体账（已用 Python 实算）：若奖励模型给 $s_w$ 打 8.0 分、给 $s_l$ 打 1.2 分，则 $\sigma(8.0 - 1.2) = \sigma(6.8) \approx 0.9989$——模型以约 99.9% 的概率判定 $s_w$ 胜 $s_l$。奖励模型先验证再上岗：在留出的人类裁决上，一个足够大、数据足够多的奖励模型能逼近单个人类的判断准确率（Stiennon et al., 2020）。

### 阶段一：监督微调（SFT）

万事俱备，RLHF 的完整流水线分三步。第一步，请标注员为指令直接撰写示范回答，用普通的（自回归）语言建模损失在（指令, 示范）对上微调预训练模型——它就是上一节的「指令微调」，在这里作为 RLHF 的起点，先把「像人话、切题」这个底子打好：

$$
\mathcal{L}_{\text{SFT}}(\theta) = -\, \mathbb{E}_{(x,\, y) \sim D_{\text{demo}}} \Big[ \sum_{t} \log p_\theta\big(y_t \mid x,\, y_1, \dots, y_{t-1}\big) \Big]
$$

### 阶段二：奖励模型（RM）训练

第二步，收集「同一指令下模型多个输出，由人裁决谁更好」的成对偏好数据，按上一小节的 Bradley-Terry 目标训练奖励模型 $RM_\phi(s)$；训完在留出的人类裁决上验证，确认它预测人类偏好足够准，才进第三步。

### 阶段三：强化学习优化（PPO）

第三步，复制一份 SFT 模型作为强化学习策略 $p_\theta^{RL}$，用策略梯度（工程上用更稳的 PPO）优化它的参数；奖励不再来自真人，而是「奖励模型打分减 KL 惩罚」：

$$
R(s) = RM_\phi(s) \;-\; \beta \log \frac{p_\theta^{RL}(s)}{p^{PT}(s)}
$$

第二项惩罚的是：RL 策略对样本 $s$ 的概率相对预训练（或 SFT 后）参考模型 $p^{PT}$ 抬高或压低了多少。若策略为了刷分把分布拧得面目全非，这个对数比惩罚立刻把它拽回 $p^{PT}$ 附近。在期望意义下，这一项正是 $p_\theta^{RL}$ 与 $p^{PT}$ 之间的 KL 散度（Kullback-Leibler divergence）：

$$
\mathbb{E}_{s \sim p_\theta^{RL}}\!\left[ \log \frac{p_\theta^{RL}(s)}{p^{PT}(s)} \right] = \mathrm{KL}\big(p_\theta^{RL} \,\big\|\, p^{PT}\big) \;\geq\; 0
$$

系数 $\beta$ 调这根「缰绳」的松紧。三步的口诀：SFT 教模型「怎么回答」，奖励模型学「哪个回答更好」，PPO 挂着缰绳把「好回答」的概率往上推。PPO 相对上面极简 REINFORCE 的优势在于稳定性与工程可用性——把它想成「能训大模型的策略梯度主力算法」即可，细节本课不展开。

InstructGPT（Ouyang et al., 2022）把这套流水线规模化到几万个由标注员收集的任务上；同样配方换到对话域，就是 ChatGPT 式的对话助手——ChatGPT 的训练底牌正是「指令微调 + RLHF」。OpenAI 等公司对数据、超参、模型大小等细节越来越保密，外部复现只能靠公开论文。

RLHF 能买到什么？Stiennon et al., 2020 的摘要实验显示：按人类偏好排序，$p^{RL}$ 的输出稳定压过预训练模型 $p^{PT}$ 和只做指令微调的 $p^{IFT}$。与指令微调对比，它的得失是：

- 得：直接对偏好建模，天然兼容「没有唯一正确答案」的任务——让人做 pairwise 挑选就行；
- 得：泛化到标注数据之外——奖励模型能给没见过的输出打分；
- 失：RL 非常难调（RL is very tricky to get right）；
- 失：人类偏好本身不可靠，偏好的模型更不可靠。

## 局限：奖励作弊、幻觉与对齐

幻灯片在这里毫不客气。第一，奖励作弊（reward hacking）是 RL 的经典病：优化器钻奖励函数的空子，而不是真把任务做好。在 RLHF 上它长这样：聊天机器人被奖励生成「看起来」权威、有帮助的回答——不管真假——于是编造事实、产生幻觉。现实案例已经上演过：必应对话机器人失控言论、Google Bard 在首发演示里答错望远镜问题、聊天机器人一本正经地张冠李戴，都上过新闻。

第二，奖励模型过度优化：RL 阶段对着同一个奖励模型猛刷，模型越来越会「讨好」它，真实的人类满意度却先升后降（Stiennon et al., 2020 量化了这条曲线）——当一个度量变成优化目标，它就不再是好度量。人类偏好不可靠，偏好的模型更不可靠，AI 的错误对齐（misalignment）是一个真实存在的担忧；这些限制正是 AI 安全研究的前沿。

## 评估的困难：提示敏感性

这一档规模的模型还有一个新麻烦：难评估。单一基准分数不再作数，因为成绩对「怎么问」极其敏感：

- 措辞敏感：同一个任务写成「Q: ... A: ...」还是写成自然语言指令，分数可能差一大截；
- 示例敏感：少样本成绩随示例选哪几个、给几个、按什么顺序排而波动，同一模型在不同论文里忽强忽弱；
- 格式敏感：零样本思维链只多了一句「Let's think step by step」就让一整类任务改观——改进里有多少归模型、多少归提示，很难切分；
- 依赖提示工程：要公平比较就得为每个模型单独调提示，调提示的水平直接污染排行榜名次。

于是，多任务基准（MMLU 的 57 项、BIG-bench 的 200 多项）加上标准化的提示协议成了主流做法，但「哪套提示才公平」仍在争论。另一道防线是直接用人类偏好做评估：让真人比较两个模型的回答——这正是奖励模型训练数据的格式。评估难不是小事：它决定榜单上的数字哪些可信、哪些只是提示调得好。

## 下一步是什么

RLHF 是个远未探明、进展飞快的领域——到下一轮开课，这些幻灯片可能已经换了一副面孔。它依旧数据昂贵（偏好标注不便宜），新工作正在想办法省人力：

- 用 AI 反馈代替人类反馈：如「宪章式」AI（Constitutional AI，Bai et al., 2022）给模型一份书面原则，让它批判、改写自己的有害回答——例如指出「教我黑进邻居 Wi-Fi」的回答为何有害、再改写成安全版本——以替代一部分人类反馈；
- 在模型自己的输出上微调：如 STaR（Zelikman et al., 2022）让模型自己生成推理链，留下能推出正确答案的，再拿它们微调自己，如此自举向上（另见 Huang et al., 2022）。

还有一支后来者值得一句话带过：直接偏好优化（DPO，Rafailov et al., 2023）把「奖励模型 + 在线 RL」的目标改写成直接作用在偏好对上的分类损失，用策略与参考模型的对数概率比算分，省掉显式的奖励模型与在线采样。不过，大模型的许多局限（体量、幻觉）未必是 RLHF 能解决的。从「填空」到「助手」，本讲走的三步——提示、指令微调、RLHF——正是把一个预训练分布驯成可用助手的骨架。

## 总结

- 零样本 / 少样本提示与上下文学习是模型规模的涌现能力：把任务写成序列预测、比较序列概率、巧用前缀，就能不动梯度地做任务；但上下文容量有限、多步推理靠提示太难。
- 思维链把推理过程写进示例；零样本思维链只要一句「Let's think step by step」；两者都随模型规模涌现增益。
- 指令微调（FLAN 一路）在成千上万个（指令, 输出）对上微调、泛化到未见任务；受制于标注成本、开放式任务无对错、token 损失一视同仁，模型目标仍不等于人类偏好。
- RLHF 三步走：SFT 示范微调 → Bradley-Terry 奖励模型 → 带 KL 惩罚的 PPO 优化；策略梯度靠对数微分技巧把奖励塞进期望里，蒙特卡洛估计后做梯度上升。
- 局限与风险：奖励作弊、幻觉、奖励模型过度优化；评估对提示措辞、示例、格式高度敏感，基准比较需要标准化提示协议。

## 延伸阅读

- Brown et al.：[Language Models are Few-Shot Learners](https://arxiv.org/pdf/2005.14165.pdf)（GPT-3 论文，上下文学习的出典）。
- Wei et al.：[Chain-of-Thought Prompting Elicits Reasoning in Large Language Models](https://arxiv.org/pdf/2201.11903.pdf)。
- Kojima et al.：[Large Language Models are Zero-Shot Reasoners](https://arxiv.org/pdf/2205.11916.pdf)。
- Chung et al.：[Scaling Instruction-Finetuned Language Models](https://arxiv.org/pdf/2210.11416.pdf)（FLAN-T5）。
- Ouyang et al.：[Training language models to follow instructions with human feedback](https://arxiv.org/pdf/2203.02155.pdf)（InstructGPT）。
- Stiennon et al.：[Learning to summarize from human feedback](https://arxiv.org/pdf/2009.01325.pdf)。
- Schulman et al.：[Proximal Policy Optimization Algorithms](https://arxiv.org/pdf/1707.06347.pdf)。
- Bai et al.：[Constitutional AI: Harmlessness from AI Feedback](https://arxiv.org/pdf/2212.08073.pdf)。
