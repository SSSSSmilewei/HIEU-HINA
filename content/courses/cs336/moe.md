> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 4 讲（Attention alternatives and mixture of experts，Tatsunori Hashimoto 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 4 讲：注意力替代方案与专家混合

这一讲顺着两条线索走：「注意力太贵」与「前馈占大头」。序列变长时，标准注意力的计算与显存都按 $T^2$ 增长，于是有了一族替代方案（线性注意力、滑动窗口等，本讲点到为止）；但重头戏是另一条路——不换注意力，而是把占模型约三分之二参数的前馈层稀疏化：每个 token 只进一小部分「专家」，这就是专家混合（Mixture of Experts，MoE），现代大模型在同量算力下扩参数量的主要手段。

### 注意力的替代方案

标准自注意力对每个查询位置都要遍历全部键值，计算量 $O(T^2 d)$，序列一长先爆的就是它。三类缓解手段最常见：线性注意力（linear attention）用特征映射 $\phi$ 代替 softmax，把 $(\phi(Q)\phi(K)^{\top})V$ 按结合律改写成 $\phi(Q)(\phi(K)^{\top}V)$，复杂度从平方降到线性；滑动窗口注意力（sliding-window attention）只让每个位置看邻近 $w$ 个 token；再就是混合布置——大部分层用局部窗口、隔几层放一个全局层，长短期兼得：

$$
\underbrace{O(T^2 d)}_{\text{softmax attention}} \;\longrightarrow\; \underbrace{O(T d^2)}_{\text{linear attention}} \quad \text{or} \quad \underbrace{O(T w d)}_{\text{sliding window}}
$$

代价是表达力：线性注意力是对 softmax 的近似，在需要精确检索的长程任务上仍有差距；滑动窗口天生「健忘」，远距离依赖只能靠层层传递。所以本讲把主要篇幅留给另一条更成熟的省算力路线——不动注意力，稀疏化前馈层。

### 专家混合：把前馈层稀疏化

第 3 讲清点参数时算过：前馈层约占 Transformer 参数的三分之二。专家混合的想法很直接——把每层（或隔几层）的前馈换成 $E$ 个同构「专家」，再配一个小路由器（router）：对每个 token 算一遍各专家的分数，softmax 后取最高的 $k$ 个（top-$k$），token 只进这几个专家，输出按路由权重加权合并：

$$
y = \sum_{i \in \mathrm{TopK}(w)} w_i \cdot \mathrm{FFN}_i(x), \qquad w = \mathrm{softmax}(W_r x)
$$

### 负载均衡：辅助损失与容量因子

路由是「自助」的，而自助路由有正反馈：某个专家初期略强，就分到更多 token，于是练得更强，又吸引更多 token——「赢者通吃」，其余专家闲置，显存与专家容量全部浪费。Switch Transformers 给出标准解法：辅助负载均衡损失，把各专家「被分到的 token 比例 $f_i$」与「路由器给它的平均概率 $P_i$」的乘积加总，惩罚不均衡：

$$
\mathcal{L}_{\mathrm{aux}} = \alpha \cdot n \cdot \sum_{i=1}^{n} f_i \cdot P_i
$$

这一项在均衡时最小、在崩溃时放大：$E=8$、top-2 时，均匀路由（每专家负载 $f_i=1/4$、概率 $P_i=1/8$）给出 $\mathcal{L}_{\mathrm{aux}} = 2\alpha$；全部 token 挤进两个专家（$f_i = P_i = 0.5$）时高达 $8\alpha$——四倍惩罚（下方代码实跑可复算），梯度于是把 token 流量摊平。系数 $\alpha$ 要调：太大伤主任务质量，太小压不住正反馈，Mixtral 取 $\alpha=0.01$。

训练与推理还有一道工程闸门：专家容量。每个专家一批最多接收 capacity = tokens × k / E × CF 个 token（CF 为容量因子），超出的 token 直接丢弃或只走残差。CF 太小丢 token 伤质量，太大又白占显存——丢弃率是 MoE 训练必须盯的仪表盘。

### 稀疏激活：总算例

MoE 的账要分两本记：总参数量决定显存与部署成本，激活参数量决定每个 token 的计算量。总算例：总参数 46B、8 个等规模专家、top-2 路由——每专家 46/8 = 5.75B，每个 token 激活 2 个专家即 11.5B（下方代码可复算）。Mixtral 8×7B 是同款算术：专家部分约 11.75B，加上全程常驻的注意力与嵌入参数，论文口径每个 token 约激活 13B。部署侧一句话：专家并行（expert parallelism）把不同专家切到不同设备，token 经 all-to-all 通信送到所选专家所在的卡上。

```python
# Top-2 MoE routing, load-balancing loss, and sparse-activation accounting.
import math

def softmax(z):
    e = [math.exp(v - max(z)) for v in z]
    return [v / sum(e) for v in e]

def aux_loss(picked_lists, prob_lists, E, alpha=0.01):
    # Switch-style balancing loss: alpha * E * sum_i f_i * P_i
    # f_i = fraction of expert slots taken by expert i, P_i = mean router prob of i
    T = len(picked_lists)
    f = [sum(i in picked for picked in picked_lists) / T for i in range(E)]
    P = [sum(p[i] for p in prob_lists) / T for i in range(E)]
    return alpha * E * sum(fi * pi for fi, pi in zip(f, P))

E, T = 8, 1000
# balanced: round-robin top-2 routing, uniform router probabilities
picked_b = [[t % E, (t + 1) % E] for t in range(T)]
probs_b = [[1 / E] * E for _ in range(T)]
# collapsed: every token routes to the same two experts, router fully confident
picked_s = [[0, 1] for _ in range(T)]
probs_s = [[0.5, 0.5] + [0.0] * (E - 2) for _ in range(T)]
print(f"balanced aux loss  = {aux_loss(picked_b, probs_b, E):.4f}   (alpha = 0.01)")
print(f"collapsed aux loss = {aux_loss(picked_s, probs_s, E):.4f}   -> 4x penalty")

# sparse activation: total 46B, 8 equal experts, top-2 experts per token
total, n_experts, topk = 46e9, 8, 2
per_expert = total / n_experts
print(f"per expert  = {per_expert/1e9:.2f} B, activated = {per_expert*topk/1e9:.2f} B")
print(f"Mixtral:    expert part = {47/8*2:.2f} B, plus always-on attention -> ~13B active")
```

代码先算均衡与崩溃两种路由的辅助损失（0.0200 对 0.0800，四倍关系），再核对 46B ÷ 8 × 2 = 11.5B 的激活账。结论浓缩成一句：MoE 用 46B 的显存存知识、按 11.5B 的算力跑前向——这就是它「同样训练算力、更多参数」的全部秘密。

### 常见坑

- **赢者通吃**：不加辅助损失，路由正反馈很快把 token 集中到少数专家，其余专家闲置浪费；监控各专家负载分布是 MoE 训练的例行检查。
- **路由训练不稳定**：top-k 的离散选择本身不可导，梯度只能借 softmax 概率回传；$\alpha$ 太大主损失被辅助损失绑架、太小均衡失效，要按训练曲线调。
- **推理批量小时反而慢**：每个 token 只激活 2/8 个专家，但全部 46B 权重都得驻留显存；并发小时每读一字节权重只算一点点，纯带宽受限——MoE 要靠大批量摊薄，小并发场景可能跑不过同激活量的稠密模型。
- **token 丢弃是静默的质量黑洞**：容量因子一压，溢出 token 被悄悄丢掉，损失曲线看不出异常，下游质量却掉了；训练日志必须盯丢弃率。
- **总参数与激活参数分开报**：46B MoE 的算力像 11.5B 稠密模型，显存、权重加载与部署成本却按 46B 计；容量规划与对外报告都要两本账一起算。

### 动手与自查

到作业台完成[作业 1 第 2 题「RMSNorm 与 SwiGLU 前向」](/workspace/cs336/a1-basics)：把题中的稠密前馈 `FFN(x) = W2(SiLU(W1x) * W3x)` 复制八份、再加一个 top-2 路由器，就是本页 MoE 层的全部骨架。本条目的练手题检查你是否读懂了本页：46B、8 专家、top-2 路由的激活参数量，以及辅助负载均衡损失的动机。需要复习时回到讲义页[专家混合](/courses/cs336/learn/moe)，对照中英双语细读。
