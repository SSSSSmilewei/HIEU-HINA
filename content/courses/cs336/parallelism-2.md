> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 8 讲（Parallelism，Tatsu Hashimoto 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 8 讲：张量与流水线并行

上一讲的数据并行有个隐含前提：每卡装得下完整模型。参数一大前提就塌了，于是这一讲讲两种「切开模型」的并行：张量并行（tensor parallelism，TP）把层内的大矩阵乘分给多卡；流水线并行（pipeline parallelism，PP）把堆叠的层切成流水级，一级一组卡。加上外层的数据并行，就是 3D 并行。

### 张量并行：把矩阵乘切开

Megatron-LM 的切法朴素而精确：注意力的 QKV 投影沿输出维度按**列**切、输出投影沿输入维度按**行**切；MLP 的第一个矩阵按列切、第二个按行切。按列切：各卡拿同一份输入、各算一部分列，直接拼接无须通信；按行切：各卡只有部分和，必须跨卡加和——这个「加和」就是一次 all-reduce：

$$
\underbrace{Y = [\,X A^{(1)} \;\cdots\; X A^{(t)}\,]}_{\text{column split: outputs concatenate, no communication}} \qquad
\underbrace{Y = \sum_{i=1}^{t} X^{(i)} A^{(i)}}_{\text{row split: partial sums need an AllReduce}}
$$

两种切法成对使用，通信点恰好落在每层的两处出口：注意力与 MLP，即**前向 2 次 all-reduce，反向再各来一次**；通信量正比于层数，压在关键路径上。用真实配置掂一掂它有多重：

```python
# Per-micro-batch all-reduce traffic of Megatron-style tensor parallelism
b, s, d = 8, 2048, 4096        # micro-batch, sequence length, hidden dimension
msg = b * s * d * 2             # one bf16 activation block: 2 bytes per element
per_layer = 4 * msg             # 2 all-reduces forward (attn + MLP) + 2 backward
total = per_layer * 80          # an 80-layer transformer
print(f"{msg / 1e6:.1f} MB per all-reduce")
print(f"{total / 1e9:.1f} GB per micro-batch over 80 layers")
print(f"NVLink at 600 GB/s: {total / 600e9 * 1e3:.1f} ms")
print(f"NIC at 25 GB/s:     {total / 25e9:.2f} s  ({600 / 25:.0f}x slower)")
```

实跑输出：一次 all-reduce 消息 134.2 MB，80 层累计 42.9 GB；NVLink（600 GB/s）上花 71.6 ms，25 GB/s 的跨机网卡上要 1.72 s——慢 24 倍。结论：**TP 度要缩在高带宽域内**（单机 8 卡 NVLink 组），跨机做 TP 等于把关键路径换成网线。

### 流水线并行：micro-batch 与空泡

TP 扩不动了就换切法：把模型按层切成 $p$ 段（流水级），每段一组卡，相邻级间只点对点传激活，块大频率低，适合跨机。一个 batch 再切成 $m$ 个 micro-batch 依次流入。流水线天生有「填充」与「排空」：开头最后一级在等第一个 micro-batch 走完全程，结尾第一级在等最后一个反向回去，这段集体空转就是**空泡**（bubble）。每步总时长近似 $m+p-1$ 份 micro-batch 时间，只有 $m$ 份在干活：

$$
\text{bubble fraction} = \frac{p - 1}{m + p - 1}
$$

空泡只由 $p$ 与 $m$ 的相对大小决定——级数越多，越要拿更多 micro-batch 去填：

```python
# Pipeline bubble fraction (p - 1) / (m + p - 1) with p = 8 stages
p = 8
for m in (8, 16, 56):
    frac = (p - 1) / (m + p - 1)
    print(f"m = {m:2d}: bubble = {frac * 100:.1f}%")
```

实跑输出：$p=8$ 时 $m=8$ 空泡占 46.7%，$m=16$ 降到 30.4%，$m=56$ 只剩 11.1%——练手题 par2-q2 要的正是这个数。加大 micro-batch 数是摊薄空泡的第一手段，所以流水线训练的 batch 都切得很碎。

### 1F1B 调度：把激活显存压下来

朴素 GPipe 要把全部 $m$ 个 micro-batch 的前向做完才从最后一个开始反向，最繁忙级上驻留 $m$ 份激活，峰值显存随 $m$ 线性涨——空泡公式逼你加 $m$，显存不让你加。1F1B（one-forward-one-backward）解开死结：填满后转为「一前向、一反向」交替，最早进来的 micro-batch 最先反向、释放激活，每卡驻留从 $m$ 份降到约 $p$ 份，空泡不变、显存骤减。Megatron 与 DeepSpeed 默认都用它。

### 3D 组合：数据 × 张量 × 流水线

真实训练是三层嵌套：外层数据并行复制整个「TP×PP 组合」，PP 跨机切层，单机内 TP 切矩阵。三层并行度之间只有一个约束：

$$
d_{\mathrm{dp}} \times d_{\mathrm{tp}} \times d_{\mathrm{pp}} = \#\mathrm{GPUs}
$$

安排看「通信性格」：TP 的 all-reduce 又大又频繁，锁死在 NVLink 域内（$d_{\mathrm{tp}}=8$ 常见）；PP 只在相邻级间传激活，块大频率低，适合跨机；DP 每步只同步一次梯度，量小、可与计算重叠，放最外层随便扩。64 卡可排成 $d_{\mathrm{tp}}=8 \times d_{\mathrm{pp}}=4 \times d_{\mathrm{dp}}=2$：TP 缩在机内，PP 跨 4 台机，DP 复制两份。乘积必须恰好等于卡数，多一分少一分都排不出合法拓扑。

### 常见坑

- **TP 跨机**：$d_{\mathrm{tp}}=16$ 摊到两台机，每层 4 次 all-reduce 全走 25 GB/s 网卡，通信比计算还慢；TP 缩回 NVLink 域内，跨机交给 PP。
- **micro-batch 太少**：$p=8$ 却只切 $m=8$ 个，空泡 46.7%，近半吞吐蒸发；加 $m$ 之前先用空泡公式算一遍。
- **并行度乘积不等于卡数**：$d_{\mathrm{dp}} \times d_{\mathrm{tp}} \times d_{\mathrm{pp}}$ 凑不上总数，启动要么报错要么静默退化成错拓扑；把这个乘法写死在启动脚本里。
- **流水级按层数切而不是按算力切**：嵌入与输出投影所在段超载，最慢一级拖着整条流水线；按算力配平，必要时挪半层。
- **TP 度不整除注意力头数**：只有 8 个头就上不了 $d_{\mathrm{tp}}=16$，头切不开；TP 度必须整除头数，常见头数也把上限压在 8。

### 动手与自查

到作业台完成[作业 2 第 3 题「并行策略的显存与空泡计算」](/workspace/cs336/a2-systems)：把空泡公式与显存核算写成代码，四组用例（含隐藏）全过即可。条目页（[张量并行、流水线并行与 3D 组合](/courses/cs336/learn/parallelism-2)）的练手题检查你是否读懂了本页：TP 每层几次 all-reduce、空泡公式怎么代、3D 并行谁住机内谁跨机。
