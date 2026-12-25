> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 10 讲（Inference，Percy Liang 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 10 讲：推理

模型练完，余生与服务的成本几乎全在推理上。这一讲给自回归解码算账：生成一个 token 为什么要把权重全读一遍、KV 缓存省掉什么，以及 continuous batching、PagedAttention、投机解码各把哪格账算平。

### 自回归解码：逐 token 的生成循环

推理是个循环：序列过一遍模型，采下一个 token，拼回去再来。处理整段提示的一步叫 **prefill**：$T$ 个位置并行算，大矩阵乘、强度高，GPU 喂得饱。之后每步只添一个 token，叫 **decode**：每参数约 2 FLOPs，却要把全部权重读一遍——约 1 FLOP/字节，被带宽按住。拿 7B 模型量一量：

```python
# Decode vs prefill arithmetic intensity (FLOPs per byte moved) for a 7B model
N = 7e9                       # parameters
w_bytes = 2 * N               # bf16 weights, read once per decode step
flops_decode = 2 * N           # one new token: ~2 forward FLOPs per parameter
print(f"decode, batch 1: {flops_decode / w_bytes:.0f} FLOP/byte")
T = 2048
print(f"prefill, T={T}:      ~{T * 2 * N / w_bytes:.0f} FLOP/byte (weights amortized over T tokens)")
print(f"A100 ridge point:    {312e12 / 1.55e12:.0f} FLOP/byte")
```

实跑输出：decode 每步约 1 FLOP/字节，prefill 约 2048，A100 分水岭（算力÷带宽）约 200。prefill 计算受限、decode 带宽受限，推理引擎的设计都围绕这个不对称。

### KV 缓存：别再算第二遍

decode 每步添 1 个 token，注意力却要与全部历史位置交互；最笨的做法是每步重新前向前文，$T$ 个 token 的计算重复 $T$ 次，平方爆炸。KV 缓存把每层历史位置的 K、V 存下来：新 token 只算 q、k、v，与缓存拼起来做一次注意力，重复计算降到每步 O(1)。代价是显存：

$$
\text{KV cache bytes} = 2 \cdot L \cdot T \cdot n_h \cdot d_h \cdot \text{bytes per element}
$$

系数 2 是 K、V 两份；$L$ 层数、$T$ 序列长、$n_h$ 头数、$d_h$ 每头维度，算一笔账：

```python
# KV cache size: 2 * layers * tokens * heads * head_dim * bytes per element
L, n_h, d_h, T, elem_bytes = 32, 8, 64, 2048, 2     # fp16: 2 bytes per element
kv_bytes = 2 * L * T * n_h * d_h * elem_bytes       # one K and one V per layer/head
per_token = 2 * L * n_h * d_h * elem_bytes
print(f"{per_token / 1024:.0f} KiB per token")
print(f"{kv_bytes / 2**20:.0f} MiB for T = {T}, batch 1")
print(f"{40 * 2**30 / kv_bytes:.0f} concurrent sequences fit in 40 GiB")
```

实跑输出：每 token 64 KiB，2048 token 的单条序列 128 MiB（练手题 inf-q1）；给缓存留 40 GiB，一张卡能并发 320 条。长上下文的显存大头常不是权重，是线性增长的 KV 缓存。

### 吞吐、延迟与 continuous batching

单条解码流的运算强度约为 1；但把 $B$ 条序列放在同一批里解码时，权重只读一遍、却做 $B$ 组乘法，强度升到约 $B$ FLOP/字节——逐 token 的矩阵向量乘积攒成了矩阵乘，带宽开销不变，多出的 FLOPs 等于白送。因此服务吞吐是靠 batching 堆出来的：批越大，每秒产出的 token 越多，直到撞上算力受限的一侧为止。

麻烦在变长：序列长短不一、生成完就退出，静态 batching 要等整批全完才腾位置。continuous batching 每步调度：新请求插进空位，完成的立刻出队，batch 始终满员。上限不只看显存，还看延迟预算：每步时间随 batch 涨，过线就得限流。

### PagedAttention：给 KV 缓存分页

按最大序列长度连续预留 KV 空间，会重现操作系统教科书里的两种碎片：预留过长用不满是内部碎片，空闲块不连续是外部碎片，旧式系统因此浪费过半缓存。

vLLM 的 PagedAttention 把 KV 缓存当虚拟内存管：固定大小的页、块表索引映射，序列变长就多拿一页，结束就整页归还，碎片近乎归零。配上 continuous batching，同样的卡并发请求数成倍提升。

### 投机解码：小模型起草，大模型批改

decode 慢在串行：每步 1 个 token，大模型读完全部权重却只做一点算术。投机解码让每步多走几格：小模型（draft）先连出 $\gamma$ 个候选——参数少、读得少；大模型（target）把这 $\gamma$ 个位置连同上一个已确认 token 一次并行验证，prefill 式矩阵乘，效率高。逐位接受/重采：最长可接受前缀直接采纳，第一个没过的位置按大模型自身分布重采，输出分布因此与亲自解码完全一致——免费加速。按每 token 平均接受率 $\alpha$ 计，每轮平均产出：

$$
\mathbb{E}[\text{tokens per verification step}] = \frac{1 - \alpha^{\gamma+1}}{1 - \alpha}
$$

```python
# Expected tokens emitted per verification step at acceptance rate alpha
alpha, gamma = 0.8, 4        # draft proposes gamma tokens each round
expected = (1 - alpha ** (gamma + 1)) / (1 - alpha)
print(f"E[tokens per step] = {expected:.2f}")
print(f"~{expected:.2f}x fewer target forward passes per generated token")
```

实跑输出：$\alpha=0.8$、$\gamma=4$ 时每轮平均产出 3.36 个 token，省的是大模型的串行步数；起草慢或接受率低则整轮白跑，先测接受率。

### 常见坑

- **贪心与采样当同一个**：贪心永远 argmax，采样才谈温度；评测默认贪心、线上默认采样，对不上先查这里，贪心还容易复读。
- **KV 缓存量化过头**：fp8 砍半缓存，长上下文下误差积累、质量掉分；按目标长度实测再上线。
- **拿 decode 的 MFU 当效率指标**：decode 天生带宽受限，MFU 低是物理不是工程烂；该看带宽利用率与每秒 token。
- **prefill 与 decode 混部挤兑**：一个吃计算、一个吃带宽，混批互相拖累；生产常分开调度。

### 动手与自查

到作业台完成[作业 2 第 2 题「训练显存核算器」](/workspace/cs336/a2-systems)：同一套「字节数 = 形状 × 每元素字节数」的功夫，本页把它搬到推理侧。条目页（[推理：KV 缓存、采样与投机解码](/courses/cs336/learn/inference)）的练手题检查你读懂了本页没有：KV 缓存怎么算、decode 的瓶颈、PagedAttention 解决什么。
