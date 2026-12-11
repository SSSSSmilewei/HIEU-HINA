> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 16 讲（Post-training - RLVR，Tatsu Hashimoto 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 16 讲：对齐二——RLVR 与 GRPO

上一讲的 RLHF 有个软肋：奖励是学出来的代理，策略钻它的空子只是时间问题。但有一类任务的对错可以机器裁决——数学题有标准答案，代码有单元测试。RLVR（可验证奖励强化学习）用规则判分器替换奖励模型，把「奖励模型的偏差」换成「判分器的漏洞」，判分无争议、可大规模并行。DeepSeek-R1 用纯 RLVR 从基础模型训出强推理模型，把这个范式推上舞台。本讲从最朴素的策略梯度讲起，经 PPO 到省掉一半显存的 GRPO。

### 可验证奖励：让规则当裁判

数学任务的判分器做答案比对：从模型输出里抽取最终答案（如 `\boxed{}` 里的内容），归一化后与标准答案字符串比对，比对一致奖励 1、否则 0。代码任务的判分器直接运行单测：隐藏测试全过奖励 1，挂掉任意一个奖励 0。奖励是二值的 $r(y) \in \{0, 1\}$，没有打分噪声，也没有「训奖励模型」这一环；数万道题可以同时开跑，天然适配大规模并行。

### 策略梯度：REINFORCE

把「答一道题」看成一局游戏：从策略 $\pi_\theta(\cdot \mid x)$ 采样一个完整回答 $y$，判分器给出奖励 $R(y)$。策略梯度定理给出最朴素的梯度估计：

$$
\nabla_\theta J(\theta) = \mathbb{E}_{y \sim \pi_\theta(\cdot \mid x)}\!\left[R(y)\, \nabla_\theta \log \pi_\theta(y \mid x)\right]
$$

直觉：以奖励为权重调整采到样本的对数概率——奖励高的样本上调，奖励低的下调。REINFORCE 的方差很大：二值奖励在样本间剧烈抖动，必须减去一个基线（baseline）降方差。PPO 用一个价值网络当基线，而 GRPO 用「同题一组采样的均值」当基线——这正是两者的分水岭。

### 从 PPO 到 GRPO

PPO 在 REINFORCE 上加了两件事。一是截断的重要性采样目标：把新旧策略的采样比率 $\rho_t$ 截断在 $1 \pm \epsilon$ 内，限制单步更新幅度，防止一步走太远把策略带崩。二是价值网络（critic）：逐 token 估计基线与优势，把整题的 0/1 奖励按 token 分摊功劳：

$$
J_{\mathrm{PPO}}(\theta) = \mathbb{E}_{t}\!\left[\min\!\left(\rho_t \hat{A}_t,\ \mathrm{clip}(\rho_t,\, 1-\epsilon,\, 1+\epsilon)\, \hat{A}_t\right)\right], \quad \rho_t = \frac{\pi_\theta(y_t \mid y_{<t})}{\pi_{\mathrm{old}}(y_t \mid y_{<t})}
$$

critic 的代价不小：它和策略一样大，显存翻倍，且和策略一样难训。GRPO（Group Relative Policy Optimization）干脆去掉价值网络：对同一个 prompt 采 $G$ 个回答，用**组内**统计当基线——优势不再是「critic 估值与奖励之差」，而是组内标准化后的奖励：

$$
\hat{A}_i = \frac{r_i - \mathrm{mean}(\{r_1, \dots, r_G\})}{\mathrm{std}(\{r_1, \dots, r_G\})}
$$

站内练手题 rlvr-q3 与作业 5 的 grpo-advantage 都围绕这组数：8 个采样的奖励是 $[1,1,0,0,0,0,0,0]$（两个答对、六个答错）。两种口径实跑如下：

```python
# GRPO advantage on one group: G=8 samples, reward 1 if the answer is correct
rewards = [1, 1, 0, 0, 0, 0, 0, 0]
G = len(rewards)
mean = sum(rewards) / G                          # group mean = 0.25
var = sum((r - mean) ** 2 for r in rewards) / G  # population variance
std = var ** 0.5                                 # = 0.4330

print("centered  :", rewards[0] - mean)                     # minus-mean variant
print("normalized:", round((rewards[0] - mean) / std, 4))   # full (r - mean) / std
```

组均值是 0.25：按「减组均值」口径，答对样本的优势是 0.75、答错的是 $-0.25$（这正是练手题的答案）；再除以总体标准差 0.4330，答对样本的完整 GRPO 优势约为 1.7321。去掉 critic 省下近一半显存与算力；代价是全组都答对或都答错时优势全零，这组采样不产生梯度——实现上通常直接跳过，把算力留给有区分度的 prompt。

### DeepSeek-R1 的涌现行为

DeepSeek-R1-Zero 做了个干净的实验：跳过 SFT，直接对基础模型跑 RLVR。训练中出现了没人教过的行为：回答越来越长；中途冒出「等等，我重新想想」式的自我反思；模型会推翻自己的中间步骤从头再算（所谓「aha 时刻」）。推理长度与正确率同步上升——「多想一会儿」本身成了被学出来的策略，而不是被注入的规则。R1 在此之上加入冷启动数据与多阶段训练。这一段是本讲最响的结论：可验证奖励足够锋利时，强化学习不只把模型对齐，还能长出新能力。

### 常见坑

- **判分器被 hack**：模型学会在输出里复述题目自带的答案、或塞进各种答案串骗子串匹配；判分器必须严格抽取（如只认 `\boxed{}` 或独立成行的最终答案），并对答案泄漏做防御。
- **熵坍缩**：策略迅速收缩到单一解题模板，探索停止，正确率卡住；要监控 rollout 熵，必要时加熵奖励或温度干预。
- **RL 提示与测试集泄漏**：训练提示直接取自基准测试集（把 MATH 测试题当训练题），成绩虚高且完全失真；RL 前必须对提示做去污染。
- **答案抽取脆弱**：判分靠「The answer is X」这类正则，模型换个说法就被误判，奖励噪声大；抽取规则要和训练提示里的格式约束配套。
- **全对/全错组白算**：组内奖励全 1 或全 0 时优势全零，整组前向采样不产生任何梯度；要么跳过，要么加大 $G$ 提高组内出现区分度的概率。

### 动手与自查

到作业台完成[作业 5：Alignment](/workspace/cs336/a5-alignment)的 grpo-advantage 题：组内优势与最简单的策略梯度损失。本条目练手题（[讲义 16 页面](/courses/cs336/learn/rlvr)）检查你是否读懂了本页：RLVR 的奖励从哪来、GRPO 与 PPO 的关键区别、0.75 这个优势怎么算出来。
