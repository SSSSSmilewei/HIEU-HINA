> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 3 讲（Architectures and hyperparameters，Tatsunori Hashimoto 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 3 讲：架构与超参数

第 2 讲回答「训得起吗」，这一讲回答「怎么搭才训得稳」。2017 年的原始 Transformer 到今天已被改得面目全非：归一化的位置与算法、位置编码、前馈结构、注意力 KV 头的组织，每一处改动都有明确的动机。本页对照「原始配方」与「现代配方」（以 Llama 系列为代表），把四个核心组件——Pre-Norm、RMSNorm、RoPE、SwiGLU——的公式、算例与动机讲透，最后给出 Llama-7B 量级的超参数清单。

### 从原始 Transformer 到现代配方

原始 Transformer（2017）用 Post-Norm 加 LayerNorm、正弦绝对位置编码、两矩阵 ReLU 前馈。今天主流的开源模型（Llama、Qwen、Mistral 等）的配方则是：Pre-Norm 加 RMSNorm（归一化移到子层之前、算法换成均方根归一化）、RoPE 旋转位置编码（把位置编进注意力的 q、k，而不是加在词嵌入上）、SwiGLU 门控前馈（三个矩阵）、分组查询注意力 GQA（多组查询头共享少量 KV 头）。四个改动分别解决深层训练不稳、相对位置与外推、前馈表达力、KV 缓存显存——没有一处是为了时髦。

### Pre-Norm 与 RMSNorm

Post-Norm 把归一化放在残差相加之后（$x \to \mathrm{Norm}(x + f(x))$），层数一深，主干上的信号每过一层就被「冲洗」一次，梯度无法直达浅层，训练对学习率极其敏感、动辄发散。Pre-Norm 把归一化移到子层之前（$x \to x + f(\mathrm{Norm}(x))$），残差主干从此是一条恒等通路：梯度不经过任何变换直达每一层，几十层也能稳定训练；代价是有效深度略减，通常在输出端再补一次归一化。归一化算法本身则从 LayerNorm 换成更便宜的 RMSNorm：不减均值、不设偏置，只按均方根缩放：

$$
\mathrm{RMSNorm}(x) = \frac{x}{\sqrt{\mathrm{mean}(x^2) + \epsilon}} \odot g
$$

算例：$x=(3,4)$、$g=1$ 时，分母为 $\sqrt{(3^2+4^2)/2} = \sqrt{12.5} \approx 3.5355$，输出为 $(0.8485, 1.1314)$。与 LayerNorm 相比，这里少做一次减均值（LayerNorm 要先把中心移到原点），实践上效果几乎不损失，却省下一趟遍历与一整组偏置参数——大批量训练里这笔账不小。

### RoPE 旋转位置编码

正弦绝对位置编码直接加在词嵌入上，注意力得分里纠缠着两个绝对位置，模型要额外费力学「只看相对距离」。RoPE（Rotary Position Embedding，旋转位置编码）把 $d$ 维向量看成 $d/2$ 个二维平面上的点，把第 $m$ 个位置的 $q$ 与 $k$ 在每个平面上按角度 $m\theta_i$ 旋转，频率只依赖平面的序号 $i$：

$$
\theta_i = 10000^{-2i/d}, \qquad R_m^{\top} R_n = R_{n-m}
$$

旋转的正交性带来关键性质：$\langle R_m q, R_n k\rangle = \langle q, R_{n-m} k\rangle$，注意力得分只依赖相对位置 $n - m$（下方代码给出数值验证：间隔同为 2 的两组旋转内积逐位相同）。低序号平面转得快（$\theta_0 = 1$，周期约 $2\pi$），编码近处的精细差异；高序号平面转得慢（$d=4$ 时 $\theta_1 = 0.01$），编码长程结构。超出训练长度直接外推时，旋转角离开训练见过的范围，质量骤降，所以长上下文模型普遍对 RoPE 做位置插值（position interpolation）或改频率基（NTK-aware scaling），把新位置折回训练过的角度区间。

### SwiGLU 前馈与注意力变体

原始前馈是「升维—ReLU—降维」两个矩阵；现代配方换带门控的 SwiGLU：升维算两份，一份过 SiLU 激活当「门」，一份保持线性当「内容」，逐元素相乘后再降维——共三个矩阵：

$$
\mathrm{FFN}_{\mathrm{SwiGLU}}(x) = W_2\left(\mathrm{SiLU}(W_1 x) \odot W_3 x\right), \qquad \mathrm{SiLU}(x) = x\,\sigma(x)
$$

注意力的 Query、Key、Value 头组织同样在演进：多头注意力（MHA）每个头各有一套 KV；多查询注意力（MQA）所有查询头共享一套 KV，KV 缓存直接按头数缩小，但质量略降；分组查询注意力（GQA）取折中——若干查询头一组共享一套 KV（Llama-2-70B 是 64 个查询头共享 8 组 KV）。更激进的 MLA（Multi-head Latent Attention，DeepSeek 系列）把 KV 压进低秩潜空间再按需还原。KV 缓存是推理显存的大头（第 10 讲细算），这条演进线的动机全在显存与带宽。

### 超参数一览（Llama-7B 量级）

- 隐藏宽度 $d=4096$；32 个注意力头、每头维度 128
- 层数 $L=32$；模型加宽时层数通常只温和增长
- SwiGLU 前馈隐维 $h = 11008 \approx \tfrac{8}{3}d$（三矩阵多一份升维，压到 $\tfrac{8}{3}d$ 才与两矩阵 $4d$ 的参数量相当）
- 词表 $V=32000$；嵌入与输出头不共享权重，合计 $2Vd \approx 0.26\ \mathrm{B}$
- Llama-2-7B 用完整多头注意力（32 组 KV）；70B 才降到 GQA 的 8 组 KV 头；Llama-3 起全系 GQA
- 按上表逐项清点约 $6.7\ \mathrm{B}$ 参数——第 2 讲的核算器正是这样数出来的

### 代码算例：纯 Python 的 Pre-Norm 单层前向

```python
# One pre-norm Transformer layer in pure Python: RMSNorm + RoPE attention + SwiGLU.
import math

seed = 42
def rnd():                       # deterministic pseudo-random weights -> reproducible demo
    global seed
    seed = (1103515245 * seed + 12345) % (2 ** 31)
    return seed / 2 ** 30 - 1.0

def mat(r, c):
    return [[rnd() for _ in range(c)] for _ in range(r)]

def lin(W, x):
    return [sum(w * v for w, v in zip(row, x)) for row in W]

def rmsnorm(x, eps=1e-6):        # x / sqrt(mean(x^2) + eps), elementwise gain omitted
    rms = math.sqrt(sum(v * v for v in x) / len(x) + eps)
    return [v / rms for v in x]

def rope(x, pos):                # rotate each (even, odd) pair by pos * theta_i
    out = list(x)
    for i in range(len(x) // 2):
        ang = pos * 10000 ** (-2 * i / len(x))
        c, s = math.cos(ang), math.sin(ang)
        out[2 * i] = c * x[2 * i] - s * x[2 * i + 1]
        out[2 * i + 1] = s * x[2 * i] + c * x[2 * i + 1]
    return out

def softmax(z):
    e = [math.exp(v - max(z)) for v in z]
    return [v / sum(e) for v in e]

def silu(v):
    return v / (1 + math.exp(-v))

def swiglu(x, W1, W2, W3):       # W2(silu(W1 x) * W3 x): gate branch times up branch
    hidden = [a * b for a, b in zip(map(silu, lin(W1, x)), lin(W3, x))]
    return lin(W2, hidden)

dot = lambda a, b: sum(u * v for u, v in zip(a, b))

# --- check 1: RMSNorm of (3, 4) divides by sqrt(mean(x^2)) = sqrt(12.5) ---
print("rmsnorm((3, 4))   =", [round(v, 4) for v in rmsnorm([3.0, 4.0])])

# --- check 2: <R_m q, R_n k> depends only on the gap m - n ---
q, k = [1.0, 2.0, 3.0, 4.0], [0.5, -1.0, 2.0, 0.3]
print("dot(R_3 q, R_1 k) =", round(dot(rope(q, 3), rope(k, 1)), 6))
print("dot(R_7 q, R_5 k) =", round(dot(rope(q, 7), rope(k, 5)), 6))

# --- one pre-norm layer forward over T tokens (single head, causal) ---
d, T, nff = 8, 4, 16
Wq, Wk, Wv, Wo = mat(d, d), mat(d, d), mat(d, d), mat(d, d)
W1, W2, W3 = mat(nff, d), mat(d, nff), mat(nff, d)
tokens = [lin(mat(d, d), [rnd() for _ in range(d)]) for _ in range(T)]

x = list(tokens)
xn = [rmsnorm(t) for t in x]                    # normalize BEFORE the block: pre-norm
qs = [rope(lin(Wq, t), i) for i, t in enumerate(xn)]
ks = [rope(lin(Wk, t), i) for i, t in enumerate(xn)]
vs = [lin(Wv, t) for t in xn]
att = []
for i in range(T):                              # causal: attend to positions 0..i only
    w = softmax([dot(qs[i], ks[j]) for j in range(i + 1)])
    att.append([sum(wj * vs[j][c] for j, wj in enumerate(w)) for c in range(d)])
x = [[a + o for a, o in zip(t, lin(Wo, att[i]))] for i, t in enumerate(x)]   # residual 1
xn = [rmsnorm(t) for t in x]
x = [[a + f for a, f in zip(t, swiglu(n, W1, W2, W3))] for t, n in zip(x, xn)]
print("layer out [0]     =", [round(v, 4) for v in x[0]])
print("layer out [T-1]   =", [round(v, 4) for v in x[-1]])
```

运行它：`rmsnorm((3, 4))` 打出 `[0.8485, 1.1314]`，正是上文手算的结果；间隔同为 2 的两组旋转内积都打出 `5.862195`，逐位相同，验证了 RoPE 的相对位置不变性；随后单层前向（归一化、注意、相加；再归一化、SwiGLU、相加）在 4 个 token 上算出输出。两处 `x = x + f(Norm(x))` 就是 Pre-Norm 的全部——归一化被挪出残差主干，主干上只剩加法。

### 常见坑

- **Post-Norm 深层不稳**：把 2017 配方直接堆到几十层，训练对学习率极其敏感、动辄发散；要么换 Pre-Norm，要么准备好精细的 warmup 与学习率调参。
- **RoPE 直接外推**：把训练 4K 的模型直接喂 32K 上下文，旋转角离开训练见过的范围，质量骤降；先做位置插值或 NTK 改频率基。
- **共享权重只算一次**：嵌入与输出头共享（weight tying）时，参数只计一份 $Vd$；清点时重复计一次，核算与复现全乱。
- **SwiGLU 忘压隐维**：三矩阵比两矩阵多一份升维，隐维不压到约 $\tfrac{8}{3}d$（11008 就是 $\tfrac{8}{3}\times 4096$ 向上取整到 256 的倍数），参数量就悄悄多出一截。
- **GQA 省的不是权重**：MQA/GQA 省的是 KV 缓存与带宽（推理端显存），注意力投影的权重参数并没有少；指望它瘦身参数量会扑空。

### 动手与自查

到作业台完成[作业 1 第 2 题「RMSNorm 与 SwiGLU 前向」](/workspace/cs336/a1-basics)与[第 3 题「RoPE 旋转位置编码」](/workspace/cs336/a1-basics)：把本页的三个公式逐个写成向量化实现并与 PyTorch 参考对拍，全部用例通过即算完成。本条目的练手题检查你是否读懂了本页：现代模型的归一化组合、RoPE 的核心性质、RMSNorm 分母的算例、SwiGLU 的门控结构。需要复习时回到讲义页[架构](/courses/cs336/learn/architecture)，对照中英双语细读。
