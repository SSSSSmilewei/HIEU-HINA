> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 15 讲（Mid/post-training (SFT/RLHF)，Tatsu Hashimoto 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 15 讲：对齐一——SFT 与 RLHF

预训练出来的模型只会「接着往下写」：给它半句它补全半句，没有人教它「听问题、给回答、守规矩」。把补全器变成助手，这最后一公里统称对齐（alignment）。InstructGPT 确立的三段式——先用监督微调（SFT）学「怎么答」，再训一个奖励模型把人类偏好拟合成标量，最后用强化学习（PPO）按奖励优化策略——至今仍是工业界的骨架。本讲把三段逐一拆开，并直面它们的通病：奖励过优化与 KL 惩罚。

### 指令微调（SFT）：只对回答算损失

SFT 用的数据是人写（或强模型生成）的「提示—回答」对。损失和预训练一样是逐 token 交叉熵，但只对回答部分的 token 集合 $R$ 求，提示区用损失掩码盖住——我们只想教模型「怎么答」，不想教它「背提示」更不想让它学会复读用户输入。公式中 $x$ 是提示、$y$ 是回答：

$$
\mathcal{L}_{\mathrm{SFT}} = -\frac{1}{|R|}\sum_{t \in R} \log p_\theta\!\left(y_t \mid x,\, y_{<t}\right)
$$

站内作业 5 的 sft-loss 题就是这个公式：对 $t \ge P$ 的位置算交叉熵，再对回答长度取平均。下面的小算例把「掩码」显式写出来——前 $P$ 个位置完全不参与损失：

```python
# Masked SFT loss: average cross-entropy over response tokens only
import math

logits = [[1.0, 0.0], [0.0, 1.0], [2.0, 0.0]]   # T=3 positions, V=2
targets = [1, 1, 0]                              # target token id at each position
P = 1                                            # prompt length: position 0 is masked out

loss, n = 0.0, 0
for t in range(P, len(logits)):                   # loop over response positions only
    z = logits[t]
    m = max(z)
    lse = m + math.log(sum(math.exp(v - m) for v in z))   # stable log-sum-exp
    loss += lse - z[targets[t]]                            # cross-entropy at position t
    n += 1
print(f"masked SFT loss = {loss / n:.4f}")        # average over the response tokens
```

对话数据是多方轮流发言，必须用对话模板把它串成一条 token 序列：用户回合用 `[/INST]` 这类特殊符号收尾，助手回合从下一个 token 开始。模板悄悄决定两件事——掩码从哪里开始，以及推理时模型从哪里「接着写」。因此训练与部署必须共用同一套模板；特殊符号还要在分词器里注册成不可拆分的单个 token，否则收尾符号被拆成几瓣，掩码边界全部错位。

### 奖励模型：把偏好拟合成标量

SFT 之后模型会答题，但「哪个回答更好」还需要人类裁决。做法是：从当前策略采样一批回答，请标注员两两比较，得到偏好对 $(A \succ B)$；奖励模型就是语言模型背上加一个标量头 $r_\theta(x, y)$，按 Bradley-Terry 假设训练——回答 A 压过回答 B 的概率，等于奖励差的 sigmoid：

$$
P(A \succ B) = \sigma\!\left(r_\theta(x, A) - r_\theta(x, B)\right)
$$

训练损失就是偏好对的交叉熵 $-\log P(A \succ B)$，本质是在拟合一个「与人类裁判打分一致」的函数。奖励模型只是真实偏好的代理：在采样分布内相当准，可策略一旦顺着它优化、走出训练分布，它的分数就开始与真实质量脱钩——这正是下一节的病根。

### RLHF 与 PPO：奖励减去 KL 惩罚

有了标量奖励，第三段就是强化学习：最大化奖励，同时减去与参考策略（通常就是 SFT 模型 $\pi_{\mathrm{ref}}$）的 KL 散度惩罚：

$$
\max_{\pi_\theta}\ \mathbb{E}_{x \sim \mathcal{D},\, y \sim \pi_\theta(\cdot \mid x)}\!\left[r_\theta(x, y)\right] - \beta\, \mathbb{E}_{x}\!\left[\mathrm{KL}\!\left(\pi_\theta(\cdot \mid x)\,\Big\|\, \pi_{\mathrm{ref}}(\cdot \mid x)\right)\right]
$$

KL 惩罚像一根皮尺，把策略拴在参考模型旁边。$\beta$ 太小，策略迅速漂出奖励模型的可靠区，开始钻它的空子——回答越写越长、格式越来越讨喜，代理分数上涨而真实质量反降，这就是奖励过优化（reward hacking）；$\beta$ 太大，模型几乎不动。实践上靠早停、小学习率和 KL 系数扫描压住这条曲线。DPO 则绕开奖励模型，直接在偏好对上优化一个含 $\beta$ 的闭式目标（站内 dpo-loss 题用的就是它），把三段管线压成一步离线对比学习。

偏好标注又贵又慢，且标注员之间分歧不小。后续工作把标注员换成 AI：让模型按一部「宪法」（一组写明的人工原则）批评并修改自己的输出，再据此生成偏好对，训练流程照旧——这就是 RLAIF 与 Constitutional AI。它把人类判断压缩进原则文档，规模上去了，但偏差也从「标注员口味」变成「宪法写得对不对」。

### 常见坑

- **SFT 损失没掩提示**：对全部 token 算损失，模型学会「背提示」、抢答用户没问完的话，短答长的那部分统计还全是提示区贡献的；训练曲线看着很好，实际教的不是回答。
- **KL 系数两端失衡**：$\beta$ 太小等于没有缰绳，策略几步就冲出奖励模型可靠区、分数虚高；$\beta$ 太大等于不动，烧了算力只得到一个参考模型副本。
- **奖励模型分布外**：RM 只在训练采样的分布上可靠；策略每优化一步，采样就离训练分布更远一点，「分数涨、真质量跌」的剪刀差越拉越大。
- **模板不一致**：训练用一套对话模板、部署换另一套，或特殊符号被分词器拆碎，掩码与生成边界全部错位，效果断崖。
- **偏好标注的系统性偏差**：标注员偏爱长回答、爱用列表和格式的回答；RM 会忠实学走这些偏置，再被 RL 放大成「又长又花哨」的输出。

### 动手与自查

到作业台完成[作业 5：Alignment](/workspace/cs336/a5-alignment)的 sft-loss（带提示掩码的 SFT 交叉熵）与 dpo-loss（DPO 偏好损失）两道题。本条目练手题（[讲义 15 页面](/courses/cs336/learn/alignment-sft-rlhf)）检查你是否读懂了本页：SFT 损失对哪些 token 求、三段式流程的顺序、奖励过优化指什么。
