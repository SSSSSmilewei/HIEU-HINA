> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 2 讲（PyTorch, resource accounting，Percy Liang 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 2 讲：PyTorch 与资源核算

这一讲把「训练大模型」变成一道算术应用题：在写下第一行训练代码之前，先用两笔账判断方案能不能成——一笔是算力，看要做多少次浮点运算；一笔是显存，看要在设备上装下多少字节。官方讲座用可执行幻灯片当场跑 PyTorch 来印证这些估算，本页抽掉框架细节，只保留每次开新训练前都该先算的三个量：训练总浮点运算数（FLOPs）、训练状态显存，以及判断算子快慢的算术强度。

### 训练前先算账：FLOPs 经验公式

FLOPs 的估算可以粗糙得出奇地准：前向传播中，每个参数对每个 token 恰好做一次乘法加一次加法，即每参数每 token 约 2 次浮点运算，所以 $N$ 个参数过一遍 $D$ 个 token 的前向约为 $2ND$。反向传播要算两条链路——每个权重自身的梯度，以及传回给前一层的输入梯度——所以反向约为前向的 2 倍（$4ND$）。训练一遍合计：

$$
C_{\mathrm{train}} \approx \underbrace{2ND}_{\text{forward}} + \underbrace{4ND}_{\text{backward}} = 6ND
$$

代入课程反复使用的算例：$N=10^9$、$D=10^9$，训练总量约 $6\times 10^{18}$ FLOPs。换成 8 张 A100（bf16 峰值 312 TFLOPS）、模型算力利用率（MFU）按 50% 计，每秒实际完成 $8\times 312\times 0.5 = 1248$ TFLOPs，跑完约 $4808$ 秒——一个多小时。把规模抬上去（例如 $N=6.7\times 10^9$、$D=3\times 10^{11}$），同一公式直接给出「112 天」的答案，见下方代码算例。

这里的 MFU（Model FLOPs Utilization，模型算力利用率）等于实际每秒完成的 FLOPs 除以峰值算力，是衡量训练效率的第一指标。$312\ \mathrm{TFLOPS}$ 是打满张量核心的理想值；真实的大模型训练一般只做到 30%–60%，做预算时按这个区间估时间，而不是按峰值。

### 显存核算：权重、梯度与优化器状态

显存按「每个参数摊多少字节」来算。混合精度训练中，权重与梯度用 bf16 存（各 2 字节），AdamW 的完整状态则用 fp32 存：主权重（master weights）、一阶动量 $m_t$ 与二阶方差 $v_t$ 各 4 字节。三类合计：

$$
\underbrace{2}_{\text{bf16 weights}} + \underbrace{2}_{\text{bf16 grads}} + \underbrace{4+4+4}_{\text{AdamW fp32 states}} = 16\ \text{bytes/param}
$$

于是 $7\times 10^9$ 参数的模型，仅「权重 + 梯度 + 优化器状态」就要 $7\times 10^9 \times 16\ \mathrm{B} = 112\ \mathrm{GB} \approx 104.3\ \mathrm{GiB}$；若只做 bf16 推理，权重一份 $7\times 10^9\times 2/2^{30} \approx 13.0\ \mathrm{GiB}$。速记口径：bf16 下 $10^9$ 参数约合 2 GiB 权重，完整训练状态再乘 8。

第四类是激活值显存：前向每层的中间结果都要留给反向传播用，随批大小 × 序列长度线性增长，长上下文实验最先爆显存的就是它。梯度检查点（activation checkpointing）让反向传播时重算前向，把这部分显存压到近对数级，代价约为三分之一的前向计算量。

### 算术强度与 Roofline 模型

同一个算子，有的卡在计算、有的卡在搬数据，区分二者的是算术强度（arithmetic intensity）：每读写 1 字节显存所完成的 FLOPs 数。Roofline 模型断言，算子能达到的每秒运算量是两条上限中的较小者——峰值算力，或显存带宽乘以算术强度：

$$
P_{\mathrm{attainable}} = \min\left(P_{\mathrm{peak}},\ \beta \cdot I\right), \qquad I = \frac{\mathrm{FLOPs}}{\mathrm{bytes}}
$$

以 A100 为例：bf16 峰值 $312\ \mathrm{TFLOPS}$、HBM 带宽约 $1.555\ \mathrm{TB/s}$，屋脊点（分界强度）为 $312\times 10^{12} / 1.555\times 10^{12} \approx 200\ \mathrm{FLOP/byte}$。逐元素加法对 $n$ 个 bf16 数做 $n$ 次加法、读写约 $6n$ 字节，$I\approx 0.17$，远远落在屋顶左侧，带宽受限；而 $4096^3$ 的矩阵乘 $I\approx 2n^3/6n^2 = n/3\approx 1365$，稳稳计算受限。大模型训练里的大矩阵乘本来就住在屋顶右侧，逐元素操作全在左侧——这正是第 6 讲内核融合要解决的问题。

### 代码算例：纯 Python 的「能不能训得起」核算器

```python
# A "can we afford it?" calculator for a GPT-style model -- pure Python, no framework.
def count_params(vocab, d, layers, ffn_hidden):
    emb = 2 * vocab * d                        # input embedding + output head (no tying)
    attn = 4 * d * d                           # Wq, Wk, Wv, Wo
    ffn = 3 * d * ffn_hidden                   # SwiGLU: W1, W2, W3
    return emb + layers * (attn + ffn)

N = count_params(vocab=32000, d=4096, layers=32, ffn_hidden=11008)  # Llama-7B-ish
D = 300_000_000_000                            # 300B training tokens
train_flops = 6 * N * D
print(f"params            = {N/1e9:.2f} B")
print(f"train FLOPs 6ND   = {train_flops:.3e}")

peak, mfu, gpus = 312e12, 0.5, 8               # A100 bf16 peak, assumed MFU, device count
days = train_flops / (gpus * peak * mfu) / 86400
print(f"wall-clock        = {days:.0f} days on {gpus} x A100 @ {mfu:.0%} MFU")

print(f"bf16 weights      = {N * 2 / 2**30:.1f} GiB")
print(f"training states   = {N * 16 / 2**30:.1f} GiB  (weights + grads + AdamW)")

# roofline: big GEMM is compute-bound, elementwise add is bandwidth-bound
beta = 1555e9                                  # A100 40GB HBM bandwidth, bytes/s
ridge = peak / beta
print(f"ridge point       = {ridge:.0f} FLOP/byte")
n = 4096
print(f"GEMM intensity    = {2*n**3 / (3*n*n*2):.0f} FLOP/byte (compute-bound)")
print(f"add  intensity    = {n / (3*n*2):.2f} FLOP/byte (bandwidth-bound)")
```

这份核算器把 Llama-7B 量级的配置（词表 32000、$d=4096$、32 层、SwiGLU 隐维 11008）数出 $6.74\ \mathrm{B}$ 参数，再一次算清全账：训练 3000 亿 token 需要 $1.213\times 10^{22}$ FLOPs，8 张 A100 按 50% MFU 要跑约 112 天——这正是真实 7B 预训练要用上千张卡的原因；训练状态显存约 100.4 GiB，单张 80 GB 的卡连状态都装不下，并行与分片（第 7、8 讲）不是可选项。屋脊点 201、矩阵乘 1365、逐元素 0.17 三个打印值同时验证了上面的 roofline 分析。

### 常见坑

- **忘算嵌入与输出头**：参数量不等于「层数乘注意力加前馈」；词表 $V$、维度 $d$ 下，嵌入与输出头合计 $2Vd$（权重不共享时各占 $Vd$）。$V=32000$、$d=4096$ 时就是约 0.26B 参数，小模型里占比更惊人。堆层数之前先把这张参数表数完整。
- **GB 与 GiB 混淆**：硬件宣传用 $10^9$ 进位的 GB，算显存要用 $2^{30}$ 进位的 GiB：80 GB 的卡实际是 74.5 GiB，7B bf16 权重是 13.0 GiB。这 7% 的差距在大预算里就是一整张卡。
- **MFU 不是峰值**：「卡有 312 TFLOPS」不等于「每秒真做了 312 万亿次运算」；实测 MFU 一般在 30%–60%，估时间必须按实际利用率。
- **反向只算一遍**：把训练总量记成 $4ND$（前向 2 加反向 2）会低估三分之一——反向约为前向的 2 倍，合计 $6ND$。
- **激活显存漏算**：权重加状态算完觉得「装得下」，一开长序列就可能被激活值撑爆；先按批大小 × 序列长度 × 层数估一遍，再决定要不要开梯度检查点。

### 动手与自查

到作业台完成[作业 1 第 5 题「AdamW 优化器逐步更新」](/workspace/cs336/a1-basics)：亲手维护 fp32 主权重、动量与方差三份状态，就会明白训练显存里那 12 字节/参数花在了哪里。本条目的练手题检查你是否读懂了本页：$6ND$ 的算例数值、bf16 权重的 GiB 换算、反向与前向的倍数关系、算术强度的定义。需要复习时回到讲义页[资源核算](/courses/cs336/learn/resource-accounting)，对照中英双语细读。
