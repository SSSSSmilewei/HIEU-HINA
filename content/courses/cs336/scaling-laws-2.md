> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 11 讲（Scaling laws，Tatsu Hashimoto 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 11 讲：缩放定律二——μP 超参迁移与学习率调度

第 9 讲把「多大规模的模型配多少数据」变成了可以外推的幂律；本讲解决另一半问题：训练配方本身怎么随规模变。残酷的现实是：学习率这类超参在小模型上调好，直接搬到大模型上大概率不是最优——而在大模型上扫一次学习率的算力，够把小模型从头扫穿几十遍。所以本讲的两条主线都关于「迁移」：μP（maximal update parametrization，最大更新参数化）让超参可以从小模型搬到大模型；WSD 调度让训练可以随时停、随时续，不必把总预算在一开始就写死。

### 为什么超参会随宽度漂移：μP

标准参数化（standard parametrization，SP）下，最优学习率随模型宽度系统性漂移：Tensor Programs V 的开篇实验里，同一族 MLP 从宽度 256 扫到 8192，每条「训练损失—学习率」曲线的最佳点各不相同。直觉原因藏在宽矩阵的「相干性」里：隐藏层权重的一次更新作用到前向传播时，$n$ 个输入维度的贡献符号相同、相干叠加，效果按 $O(n)$ 放大而不是像随机符号那样按 $O(\sqrt{n})$ 抵消；要让每一步的特征更新幅度在不同宽度下保持一致，学习率就必须随宽度按 $1/n$ 缩小。于是「小模型上扫出的最优学习率」到了宽模型上必然偏大或偏小。

μP 的做法是把这套缩放规则显式写进参数化：选定一个便宜的基准宽度 $d_{\text{base}}$，目标宽度 $d$ 相对它的倍数记为

$$
m = \frac{d}{d_{\text{base}}}, \qquad \eta_{\text{hidden}} = \frac{\eta_{\text{base}}}{m}, \qquad \eta_{\text{output}} = \eta_{\text{base}}, \qquad \text{logits} \mapsto \frac{\text{logits}}{m}
$$

以 Adam 为例，完整规则是：隐藏层权重的初始化方差保持 $1/\text{fan\_in}$ 不变（PyTorch 默认已经是它），但学习率除以 $m$；输出层（readout）学习率不动，前向 logits 乘 $1/m$ 抵消宽度增长；词嵌入与偏置的 fan-in 不随宽度变化，保持不变；注意力 logits 用 $1/d_{\text{head}}$ 而非 $1/\sqrt{d_{\text{head}}}$ 缩放。这套规则的整体效果被 Tensor Programs V 反复验证：**在基准宽度上调好的最优超参，μP 下对大宽度近似仍是最优**——宽度 128 网络的最优学习率搬到宽度 8192 依然最优，而 SP 下不成立。

```python
# muP: tune once at base width, then rescale learning rates by width ratio
base_width, base_lr = 256, 1e-3          # tuned once on a cheap proxy model
for width in (256, 1024, 4096):
    m = width / base_width               # width multiplier
    hidden_lr = base_lr / m              # hidden weights: Adam lr scales as 1/m
    print(f"width={width:5d}  m={m:5.0f}  hidden Adam lr={hidden_lr:.2e}")
# width=  256  m=    1  hidden Adam lr=1.00e-03
# width= 1024  m=    4  hidden Adam lr=2.50e-04
# width= 4096  m=   16  hidden Adam lr=6.25e-05
```

实践上直接用微软的 `mup` 库：把输出层换成 `MuReadout`，用 `set_base_shapes` 记录基准形状，再把优化器换成 `mup.optim.MuAdam`——它对每个参数张量按 `globalLR / width_mult()` 自动缩放，`width_mult()` 就是 `fan_in / base_fan_in`。小模型从此成为大模型的「风洞」（wind tunnel）：在风洞里把学习率与标量缩放扫到位，大模型直接起飞。官方仓库的坐标检查（coord check）则在训练几步后核对各层激活与更新的量级是否随宽度稳定，专治 μP 配置写错。

### 学习率调度：cosine 的问题与 WSD

GPT-3、Chinchilla、LLaMA 一脉的标准配方是：先线性 warmup（约占 1%–3% 的步数），再按 cosine 曲线一路衰减到峰值的大约 10%：

$$
\eta(t) = \eta_{\min} + \frac{1}{2}\left(\eta_{\max} - \eta_{\min}\right)\left(1 + \cos\left(\pi \frac{t}{T}\right)\right)
$$

问题出在 $T$ 上——总训练步数被写死在调度里。若训练在计划的一半处中断（算力被征用、发现坏数据、预算被砍），此刻学习率才衰减到一半，损失停在远离收敛的位置；更隐蔽的是，就算没中断，「看看 50% 进度时的模型质量」这类中途比较，也会被还很高的学习率污染。想延长一段 cosine 训练，要么重启调度重训，要么拼接一段新调度——两者都不干净。

WSD（warmup-stable-decay）把「何时收尾」从调度里解耦出来：短 warmup 爬到峰值 $\eta_{\max}$，随后**稳定段**恒定保持峰值、想训多长训多长；要出最终模型时，最后追加一小段**衰减段**（MiniCPM 的实验结论：10% 的步数就够）把学习率压到 $\eta_{\min}$，损失迅速落到收敛包络上。稳定段任何时刻停下拿到的 checkpoint 都只「差一次衰减」：继续训练是它，衰减收尾也是它。MiniCPM 正是冲着「预训练 token 数不预先写死、中间 checkpoint 可复用、支持持续训练与领域适配」设计 WSD 的。

```python
# Cosine vs WSD schedule values (eta_max=3e-4, eta_min=3e-5, 3% warmup, 10% decay)
import math

def cosine(f, eta_max=3e-4, eta_min=3e-5):
    return eta_min + 0.5 * (eta_max - eta_min) * (1 + math.cos(math.pi * f))

def wsd(f, warm=0.03, decay=0.10, eta_max=3e-4, eta_min=3e-5):
    if f < warm:                                            # warmup: linear to peak
        return eta_max * f / warm
    if f <= 1 - decay:                                      # stable: hold peak, stop/resume freely
        return eta_max
    return eta_min + (eta_max - eta_min) * (1 - f) / decay  # final short decay

for f in (0.0, 0.25, 0.5, 0.9, 1.0):
    print(f"t/T={f:4.2f}  cosine={cosine(f):.2e}  wsd={wsd(f):.2e}")
# t/T=0.00  cosine=3.00e-04  wsd=0.00e+00
# t/T=0.25  cosine=2.60e-04  wsd=3.00e-04
# t/T=0.50  cosine=1.65e-04  wsd=3.00e-04
# t/T=0.90  cosine=3.66e-05  wsd=3.00e-04
# t/T=1.00  cosine=3.00e-05  wsd=3.00e-05
```

对照这组数值能看清差别：cosine 在 $t/T=0.5$ 处已掉到 $1.65\times 10^{-4}$（约半峰值），中途停下时损失远未收敛；WSD 到 $t/T=0.9$ 还稳在峰值 $3.0\times 10^{-4}$，最后 10% 才一步衰减到底。两条曲线在 $t/T=1$ 处殊途同归：WSD 稳定段的损失略高于同进度的 cosine，衰减段把这口气补回来，最终损失打平。

### 权重平均与 EMA

衰减段的本质，是让参数在低学习率下把噪声方向平均掉、只留下净位移。这提示一个更便宜的近似：把稳定段末端的若干相邻 checkpoint 直接算术平均（checkpoint averaging），一步不训，常常就能拿到接近「已完成衰减」的收益。EMA（exponential moving average）是它的在线版本：训练全程维护一份滑动平均权重 $\theta_{\text{ema}} \leftarrow \beta\,\theta_{\text{ema}} + (1-\beta)\,\theta$（$\beta$ 取 0.999 量级），评估与部署时用 EMA 权重代替当前权重。这一招在扩散模型里是标配，思想可追溯到 Polyak 平均：优化末期参数在最优解附近震荡，均值比任何单点都更靠近真值。

### 常见坑

- **代理模型没调齐就迁移**：μP 迁移的前提是基准宽度上的超参真的扫到位，且两代模型的深度、词表、数据管线一致；拿一个没调好的小模型当风洞，大模型会把误差原样放大。
- **只改学习率不算 μP**：μP 是一套联动规则——隐藏层学习率除 $m$、输出层 logits 乘 $1/m$、注意力用 $1/d_{\text{head}}$，缺一项迁移就失效；coord check 就是用来抓这种半吊子实现的。
- **cosine 中途截断**：调度把 $T$ 写死，跑到一半停下时学习率悬在半空、损失不收敛；要么一开始就用 WSD，要么把「可能延长」纳入调度设计。
- **SP 下直接搬超参跨规模**：没有 μP 缩放时，不同宽度的最优学习率根本不同，把一亿五千万参数模型的最优学习率原样塞给七十亿参数的模型，等于放弃扫参。
- **把 WSD 衰减段当成可有可无**：稳定段末的 checkpoint 不衰减就上线，损失比收敛值高一截；MiniCPM 的经验是最后 10% 步数的衰减不可省。

### 动手与自查

到作业台完成[作业 3 第 3 题「缩放定律的幂律拟合」](/workspace/cs336/a3-scaling)：把各规模的最终损失最小二乘拟合成 $L(N,D)$ 幂律——你拟合的那条曲线，正是本讲所有调参实验最终要压低的量。然后回到[本讲条目](/courses/cs336/learn/scaling-laws-2)做练手题自查：μP 迁移的是哪类超参、WSD 相对 cosine 买到了什么灵活性，两题都答对再进入下一讲。
