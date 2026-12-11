> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 6 讲（Kernels, Triton，Percy Liang 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 6 讲：内核与 Triton——FlashAttention 的在线 softmax

上一讲把 GPU 拆成了 SM、warp 与存储层级，这一讲回答「怎么用」。PyTorch 的每个算子背后都是一次内核发射——一段从主机交给 GPU 执行的函数；当框架的默认路径把显存当传菜口、把 $T\times T$ 的中间矩阵写出去再读回来时，亲手写内核就成了把大模型训练推过带宽墙的主要手段。本讲的主角 FlashAttention 是这条路上最漂亮的一战：数学上与标准注意力完全等价，显存却从 $O(T^2)$ 物化降到 $O(T)$。

### 什么是内核：把程序搬到数据旁

内核（kernel）就是你写给 GPU 的一个函数：主机侧一次发射，指定网格里多少个块、每块多少线程，随后成千上万个块铺满 108 个 SM 并行执行。写内核要操心的事上一讲已全部铺垫：数据怎么切块（tiling）、线程怎么分工、访存怎么合并。其中 tiling 是核心动作：把一块数据从 HBM 搬进共享内存（每 SM 192 KB），在近处反复使用，算完再写回——用一次搬运换几十次复用，这是对抗带宽墙的标准姿势。

softmax 这类行内归一化是反面教材：若得分矩阵 $S=QK^{\top}/\sqrt{d}$ 已经整块躺在显存里，归一化要先扫一遍找最大值、再扫一遍求指数和、再扫一遍做除法——三遍全行扫描，HBM 带宽全耗在反复搬同一块数据上。框架的融合算子（如 `torch.softmax`）能把归一化合成一遍，但救不了注意力本身：标准实现先物化 $S$，再物化归一化后的概率矩阵，两张 $T\times T$ 大表进显存转一圈。

### softmax：从两遍到在线一遍

数值稳定的 softmax 要先减去行内最大值再取指数（fp32 下 $e^{88}$ 就溢出）：

$$
\mathrm{softmax}(s)_i = \frac{e^{s_i - m}}{\sum_j e^{s_j - m}}, \qquad m = \max_j s_j
$$

传统实现因此要两遍：第一遍扫全行求 $m$，第二遍才算输出——麻烦不在于多扫一遍，而在于「全行」意味着 $m$ 必须看完所有得分才能确定。在线（online）版本的关键观察是：$m$ 与分母都可以边看边改——每处理完一个块，就把旧的部分和按新最大值重缩放一次，随时能合并任何新块。这就是 FlashAttention 的全部秘密。

### FlashAttention：running max 与 running sum

设已扫过若干块，当前维护三个量：运行最大值 $m$、运行和 $l=\sum e^{s-m}$、未归一化的输出累加器 $\mathrm{acc}=\sum e^{s-m}v$。新块的块内得分为 $s_i$（$i$ 遍历本块各键），递推分三步：

$$
m^{\text{new}} = \max\!\left(m,\; \max_i s_i\right)
$$

$$
l^{\text{new}} = l \cdot e^{\,m - m^{\text{new}}} + \sum_i e^{\,s_i - m^{\text{new}}}
$$

$$
\mathrm{acc}^{\text{new}} = \mathrm{acc} \cdot e^{\,m - m^{\text{new}}} + \sum_i e^{\,s_i - m^{\text{new}}} v_i
$$

旧累加值乘 $e^{m-m^{\text{new}}}$ 完成重缩放；若本块没能刷新最大值，该因子为 1，白乘但无害。所有块扫完后 $o=\mathrm{acc}/l$，一次归一化收尾。整个过程中每个得分分块算完即丢，$T\times T$ 矩阵从未进过显存：注意力显存占用 $O(T)$，结果与标准实现数学上完全一致（只有浮点结合顺序不同）。反向同理，用重算代替存储，省下训练时最贵的那份显存。

### 算例一：一张注意力矩阵有多大

单头、序列长 $T=4096$、fp16 存储，一张 $T\times T$ 得分矩阵的显存开销：

```python
# Single head, fp16: how much device memory does one T x T score matrix take?
T = 4096
bytes_matrix = T * T * 2                    # 2 bytes per fp16 element
print(f"T={T}: {bytes_matrix} B = {bytes_matrix / 2**20:.0f} MiB per head")
n_heads = 32
total = bytes_matrix * n_heads
print(f"32 heads: {total} B = {total / 2**30:.1f} GiB per layer (scores only)")
```

实跑输出：单头 $4096^2\times 2=33554432$ B，即 32 MiB；32 个头一层就是 1.0 GiB——这还只是前向的一张得分表，标准实现还要物化归一化概率矩阵，反向要么再存一遍要么重算。每层每样本都来这么一份，显存立刻爆炸；练手题第 2 题考的就是这个 32 MiB。

### 算例二：单查询在线 softmax 走一遍

取作业 2 第 1 题公开用例的规模：$d=2$、$T=4$、块大小 $B=2$，查询 $q=(1.0,\ 0.5)$，键、值各 4 行。按上面的三步递推逐块走：

```python
# Worked example: single-query online softmax, d=2, T=4, block size B=2
import math
q  = [1.0, 0.5]
K  = [[1, 0], [0, 1], [1, 1], [0, 0]]
V  = [[1, 0], [0, 1], [0, 0], [1, 1]]
m, l, acc = -math.inf, 0.0, [0.0, 0.0]
for j in range(0, 4, 2):                              # stream key/value blocks
    s = [sum(q[i]*k[i] for i in range(2)) / math.sqrt(2) for k in K[j:j+2]]
    m_new = max(m, max(s))                            # running max
    a = 0.0 if m == -math.inf else math.exp(m - m_new)
    l  = l*a + sum(math.exp(si - m_new) for si in s)  # rescale, then add
    acc = [c*a for c in acc]
    for i, si in enumerate(s):
        e = math.exp(si - m_new)                      # stable exponentials
        acc = [acc[c] + e*V[j+i][c] for c in range(2)]
    m = m_new
    print(f"block: m = {m:.6f}, l = {l:.6f}")
print("o = " + " ".join(f"{c/l:.6f}" for c in acc))
```

实跑输出：第 1 块后 $m=0.707107$、$l=1.702189$；第 2 块先把旧和乘 $e^{0.707107-1.060660}=0.702189$ 重缩放再累加，得 $m=1.060660$、$l=2.541484$；最终 $o=(0.412521,\ 0.330238)$。作业 2 第 1 题要求输出的正是每块的运行统计与最终向量——这两个 $m$、$l$ 就是判题用例第一行的标准答案。

### Triton：块级编程模型

写 CUDA 要直面线程、共享内存与同步原语；Triton 把抽象层抬到「块」一级：一个用 Python 语法写、被 `@triton.jit` 装饰的内核程序（program）假装自己拥有一个块大小的张量，编译器负责把它铺到 warp、寄存器与共享内存上。单查询在线 softmax 的 Triton 伪码，与上一个算例、作业 2 第 1 题完全同口径：

```python
# Triton-style pseudocode: one program per query row, stream K/V in blocks
@triton.jit
def flash_attn_kernel(Q, K, V, O, T, B: tl.constexpr):
    row = tl.program_id(0)                       # one program per query row
    q = tl.load(Q + row * d + tl.arange(0, d))   # this row's query vector
    m = -float("inf"); l = 0.0; acc = tl.zeros([d], tl.float32)
    for j in range(0, T, B):                     # stream key/value blocks
        k_block = tl.load(...)                   # B x d tile of K
        v_block = tl.load(...)                   # B x d tile of V
        s = tl.dot(q, tl.trans(k_block)) / sqrt(d)   # block scores
        m_new = tl.maximum(m, tl.max(s))            # running max
        a = tl.exp(m - m_new)                       # rescale factor
        p = tl.exp(s - m_new)                       # stable exponentials
        l = l * a + tl.sum(p)                       # running sum
        acc = acc * a + tl.dot(p, v_block)          # unnormalized output
        m = m_new
    tl.store(O + row * d + tl.arange(0, d), acc / l)   # normalize once
```

伪码里的 `tl.dot` 走张量核心，块大小 $B$ 是编译期常量，决定共享内存用量与 GPU 上的并行度。真实的 FlashAttention2 内核还要处理多头、因果掩码与反向，但灵魂就是这三行递推。

### 常见坑

- **忘除 $\sqrt{d}$**：得分不带 $1/\sqrt{d}$ 缩放，点积幅度随特征维增大，softmax 饱和成 one-hot、梯度消失——这是实现注意力时最常见的低级错误。
- **不减最大值直接取指数**：fp32 下 $e^{88}$ 就溢出，长序列上得分轻易过百；维护 running max 不是数值美化，是能不能算出数的问题。
- **原子加法的不确定序**：多块往同一位置累加时若用 atomic add，浮点加法不满足结合律，每次运行的结合顺序不同，结果逐位漂移；要求逐位复现的场合要改成确定性的分块归约。
- **把 FlashAttention 当成近似**：它只重排了「先算哪块、何时缩放」，与朴素 softmax 数学上完全等价；它赢在显存与带宽，不在精度取舍。
- **两遍 softmax 反复读全行**：分块已经把行搬进共享内存，却仍回 HBM 找最大值；写内核前先数清楚每个字节被搬运几次。
- **块大小乱选**：$B$ 太小，循环与发射开销吃掉收益；太大，共享内存装不下、驻留 warp 变少；$B$ 必须整除 $T$，作业 2 的题面保证了这一点。

### 动手与自查

到作业台完成[作业 2 第 1 题「FlashAttention 的在线 softmax」](/workspace/cs336/a2-systems)：实现单查询的分块递推，输出每块的运行统计与最终向量，公开与隐藏用例全过即算完成；同一作业包的第 2、3 题把显存与并行的量级核算写成程序。然后回[本讲条目](/courses/cs336/learn/kernels)过三道练手题自查：FlashAttention 的核心思想、32 MiB 的来历、必须随分块维护的两个统计量。
