# 讲义 23：集中不等式与大数定律

> 本页翻译整理自 UC Berkeley CS70 官方讲义（© UC Berkeley Regents，eecs70.org），仅供协会内部非商业学习使用；非官方翻译，原文笔误处附「译注」说明。

## 引言：估计硬币的偏差

假设我们有一枚不均匀的硬币，但不知道它的偏差是多少。为了估计这个偏差，我们把硬币抛 $n$ 次，数出正面出现的次数，得到估计量 $\hat{p} = \frac{1}{n}S_n$，其中 $S_n$ 是 $n$ 次抛掷中正面出现的总次数。这个估计好不好？设 $p$ 为硬币真实的偏差，它对我们是未知的。由于 $\mathbb{E}[S_n] = np$，估计量 $\hat{p}$ 的期望总是正确的：$\mathbb{E}[\hat{p}] = \frac{1}{n}\mathbb{E}[S_n] = p$。那么 $n$ 在这里起什么作用？为什么要取很多次观测的平均，而不是只用一次观测？我们将看到：$n$ 越大，估计量 $\hat{p}$ 就越接近目标值 $p$。这正是**大数定律**（Law of Large Numbers）的体现——它与我们的日常经验相符，本讲末尾将给出它的严格证明。

要把 $n$ 取多大，才能保证估计量 $\hat{p}$ 与真实偏差 $p$ 的误差不超过 $\varepsilon$，即 $|\hat{p} - p| \le \varepsilon$？答案是：我们永远无法**绝对**保证 $|\hat{p} - p| \le \varepsilon$。这是因为 $S_n$ 是一个可以取 $0$ 到 $n$ 之间任何整数值的随机变量，于是 $\hat{p} = \frac{1}{n}S_n$ 也是可以取 $0$ 到 $1$ 之间任何值的随机变量。所以无论真实偏差 $p \in (0, 1)$ 是多少，$n$ 次抛掷中都有可能出现 $n$ 个正面（这发生的概率是 $p^n$），此时 $S_n = n$、$\hat{p} = 1$；同样也可能 $n$ 次全是反面（这发生的概率是 $(1-p)^n$），此时 $S_n = 0$、$\hat{p} = 0$。

既然无法要求绝对把握，我们退一步，只要求 $|\hat{p} - p| \le \varepsilon$ 以**置信度** $1-\delta$ 成立，即 $\mathbb{P}[|\hat{p} - p| \le \varepsilon] \ge 1-\delta$。也就是说：有较小的概率 $\delta$ 会犯超过 $\varepsilon$ 的误差，但以至少 $1-\delta$ 的概率，估计会非常接近 $p$。现在可以陈述本讲的结果：要保证 $\mathbb{P}[|\hat{p} - p| \le \varepsilon] \ge 1-\delta$，只要抛 $n$ 次硬币就够了，其中

$$n \ge \frac{1}{4\varepsilon^2\delta}$$

证明这类结果的数学工具叫**切比雪夫不等式**（Chebyshev's Inequality），它定量地给出一个随机变量偏离其期望多远的概率上界。

## 马尔可夫不等式

在讨论切比雪夫不等式之前，先证明一个更简单的界，它只适用于**非负**随机变量（即只取 $\ge 0$ 的值的随机变量）。马尔可夫不等式的直观含义类似「不可能人人得分都高于平均分」：更准确地说（假设得分非负），得分至少达到平均值两倍的人至多占一半。

**定理 23.1（马尔可夫不等式）。** 设 $X$ 是非负随机变量（即对一切 $\omega \in \Omega$ 有 $X(\omega) \ge 0$）且均值有限，则对任意正常数 $c$，

$$\mathbb{P}[X \ge c] \le \frac{\mathbb{E}[X]}{c}$$

**证明一（按取值求和）。** 设 $\mathcal{A}$ 为 $X$ 的取值范围。由期望的定义出发逐项放缩：

$$\mathbb{E}[X] = \sum_{a \in \mathcal{A}} a \cdot \mathbb{P}[X = a] \;\ge\; \sum_{a \ge c} a \cdot \mathbb{P}[X = a] \;\ge\; \sum_{a \ge c} c \cdot \mathbb{P}[X = a] = c\,\mathbb{P}[X \ge c]$$

其中第一行就是期望的定义；第二个不等号用到 $X$ 非负（对一切 $a \in \mathcal{A}$ 有 $a \ge 0$，故丢掉 $a < c$ 的那些非负项不会使和式变小）；第三个不等号把每个 $a \ge c$ 都换成更小的 $c$。把最后的不等式移项即得结论。

在马尔可夫不等式中取 $c = 2\mathbb{E}[X]$，命题就变成「得分至少是平均值两倍的人至多占一半」；上面的证明与这一观察正好对应。

还可以用**指示函数**（indicator function）$I_{\{\cdot\}}$ 给出更简洁的证明。对任意事件 $\mathcal{E}$，定义

$$I_{\{\mathcal{E}\}} = \begin{cases} 1, & \text{if } \mathcal{E} \text{ is true}, \\ 0, & \text{if } \mathcal{E} \text{ is false} \end{cases}$$

**证明二（指示变量）。** 由于 $X$ 是非负随机变量且 $c > 0$，有

$$X \ge c\,I_{\{X \ge c\}}$$

这是因为当 $X < c$ 时右端为 $0$，而当 $X \ge c$ 时右端为 $c$。对两边取期望：

$$\mathbb{E}[X] \ge c\,\mathbb{E}[I_{\{X \ge c\}}] = c\,\mathbb{P}[X \ge c]$$

其中第一个不等号来自上面的逐点比较，最后的等号用到 $I_{\{X \ge c\}}$ 是指示随机变量（其期望恰好等于事件概率）。移项即得马尔可夫不等式。

### 跷跷板图景

还有一种直观理解马尔可夫不等式的方式：把概率分布想成一个压在支点上的跷跷板（原书配 Figure 1 示意）。设想非负随机变量 $X$ 的概率分布压在位于 $\mu = \mathbb{E}[X]$ 的支点上，我们想给「位于 $k\mu$ 之外的那部分分布」所占的比例找一个上界，即估计 $\mathbb{P}[X \ge k\mu]$。换句话说，要在保持跷跷板平衡的前提下，把尽可能大的质量 $m_2$ 放在 $k\mu$ 处（或更远处）——这个质量就是我们要找的上界。为了让它尽量大，应当把 $k\mu$ 以外的分布质量想象成全部集中在恰好 $k\mu$ 这一点上；同时，为了维持平衡，要在支点左边尽可能远的地方再放一块质量 $m_1$，好让 $m_2$ 尽可能大。由于假定 $X$ 非负，最左只能放到 $0$。

此外，两块质量 $m_1$ 与 $m_2$ 之和必须为 $1$（它们合起来代表全部概率质量）。两质量到支点的距离之比是 $k-1$ 比 $1$，因此在 $k\mu$ 处放单位质量，恰好与在 $0$ 处放 $k-1$ 单位质量相平衡。于是两块质量应分别取为：$0$ 处 $\frac{k-1}{k}$，$k\mu$ 处 $\frac{1}{k}$。这告诉我们 $m_2$ 能取到的最大值是 $\frac{1}{k}$——这正是马尔可夫不等式在 $c = k\mu$ 时给出的界。

### 例子：抛硬币

把一枚均匀硬币抛 $n$ 次，令 $X$ 为正面出现的次数。出现**多于** $\frac{3}{4}n$ 个正面的概率是多少？用马尔可夫不等式给 $\mathbb{P}[X \ge \frac{3}{4}n]$ 一个上界。由于 $X \sim \mathrm{Binomial}(n, \frac{1}{2})$，有 $\mathbb{E}[X] = \frac{n}{2}$，于是

$$\mathbb{P}\!\left[X \ge \tfrac{3}{4}n\right] \le \frac{\mathbb{E}[X]}{\tfrac{3}{4}n} = \frac{n/2}{3n/4} = \frac{2}{3}$$

这个界与 $n$ 无关。它好吗？$\mathbb{P}[X \ge \frac{3}{4}n]$ 的精确值是

$$\mathbb{P}\!\left[X \ge \tfrac{3}{4}n\right] = \sum_{k=\lceil 3n/4 \rceil}^{n} \binom{n}{k}\frac{1}{2^n}$$

$n = 10$ 时约为 $5.5 \times 10^{-2}$，$n = 100$ 时约为 $2.8 \times 10^{-7}$。这些数值表明 $\mathbb{P}[X \ge \frac{3}{4}n]$ 随 $n$ 增大而减小，所以马尔可夫不等式对这个例子给出的上界并不理想。下一节我们看如何得到更好的界。

## 切比雪夫不等式

我们已经从直观上看到，方差（更准确地说是标准差）度量的是分布相对均值的「散布」程度。现在把这一直观定量化：

**定理 23.2（切比雪夫不等式）。** 设随机变量 $X$ 的期望有限，记 $\mathbb{E}[X] = \mu$，则对任意正常数 $c$，

$$\mathbb{P}[|X-\mu| \ge c] \le \frac{\mathrm{Var}(X)}{c^2}$$

**证明。** 定义 $Y = (X-\mu)^2$，注意 $\mathbb{E}[Y] = \mathbb{E}[(X-\mu)^2] = \mathrm{Var}(X)$。再注意到我们关心的事件 $|X-\mu| \ge c$ 与事件 $Y = (X-\mu)^2 \ge c^2$ 完全相同，因此 $\mathbb{P}[|X-\mu| \ge c] = \mathbb{P}[Y \ge c^2]$。而 $Y$ 显然非负，于是可以应用定理 23.1 的马尔可夫不等式：

$$\mathbb{P}[|X-\mu| \ge c] = \mathbb{P}[Y \ge c^2] \le \frac{\mathbb{E}[Y]}{c^2} = \frac{\mathrm{Var}(X)}{c^2}$$

证明完毕。

停下来体会一下切比雪夫不等式说了什么：偏离均值某个给定幅度 $c$（无论向上还是向下——注意绝对值号）的概率至多是 $\frac{\mathrm{Var}(X)}{c^2}$。正如所料，方差越小，这一偏差概率就越小。切比雪夫不等式有一个直接推论：

**推论 23.1。** 对任何期望 $\mathbb{E}[X] = \mu$ 有限、标准差 $\sigma = \sqrt{\mathrm{Var}(X)}$ 有限的随机变量 $X$ 以及任意常数 $k > 0$，有

$$\mathbb{P}[|X-\mu| \ge k\sigma] \le \frac{1}{k^2}$$

**证明。** 在切比雪夫不等式中代入 $c = k\sigma$ 即可。

例如，偏离均值超过两个标准差（无论哪一侧）的概率至多是 $\frac{1}{4}$。在这个意义上，标准差是分布「宽度」或「散布程度」的一个很好用的工作定义。

在某些特殊场合，确实可以对偏离均值的概率得到更紧的界；但对于只已知均值和方差的一般随机变量，切比雪夫不等式几乎是唯一可用的工具。它的威力正在于：只要随机变量有均值和方差，它就适用。

### 例子：再探抛硬币

回到抛硬币的例子，改用切比雪夫不等式给 $\mathbb{P}[X \ge \frac{3}{4}n]$ 一个上界。回忆 $\mathbb{E}[X] = \frac{n}{2}$，于是

$$\mathbb{P}\!\left[X \ge \tfrac{3}{4}n\right] = \mathbb{P}\!\left[X - \tfrac{n}{2} \ge \tfrac{n}{4}\right] \le \mathbb{P}\!\left[\left|X - \tfrac{n}{2}\right| \ge \tfrac{n}{4}\right] \le \frac{\mathrm{Var}(X)}{(n/4)^2}$$

由于 $X \sim \mathrm{Binomial}(n, \frac{1}{2})$，有 $\mathrm{Var}(X) = n \cdot \frac{1}{2}\left(1 - \frac{1}{2}\right) = \frac{n}{4}$，代入得

$$\mathbb{P}\!\left[X \ge \tfrac{3}{4}n\right] \le \frac{n/4}{(n/4)^2} = \frac{4}{n}$$

这比马尔可夫不等式给出的常数界 $\frac{2}{3}$ 好得多。

## 应用

本节讨论切比雪夫不等式在估计问题上的若干应用。

### 估计硬币的偏差

回到本讲开头的动机问题：估计硬币的偏差。设硬币的真实偏差为 $p$（未知），估计量为 $\hat{p} = \frac{1}{n}S_n$，其中 $S_n$ 是 $n$ 次抛掷中正面的个数。照例把 $S_n$ 写成 $S_n = X_1 + \cdots + X_n$，其中 $X_i = 1$ 当且仅当第 $i$ 次抛出正面，否则 $X_i = 0$，且随机变量 $X_1, \ldots, X_n$ 独立同分布。于是 $\mathbb{E}[X_i] = \mathbb{P}[X_i = 1] = p$，由期望的线性性，

$$\mathbb{E}[\hat{p}] = \mathbb{E}\!\left[\tfrac{1}{n}S_n\right] = \frac{1}{n}\sum_{i=1}^{n}\mathbb{E}[X_i] = p$$

那 $\hat{p}$ 的方差呢？由于各 $X_i$ 相互独立，$S_n = \sum_{i=1}^{n}X_i$ 的方差等于各方差之和：

$$\mathrm{Var}(\hat{p}) = \mathrm{Var}\!\left(\tfrac{1}{n}S_n\right) = \frac{1}{n^2}\sum_{i=1}^{n}\mathrm{Var}(X_i) = \frac{\sigma^2}{n}$$

其中记 $\sigma^2$ 为每个 $X_i$ 的方差。可以看到，$\hat{p}$ 的方差与 $n$ 成反比。这保证了：样本量 $n$ 越大，估计量明显偏离期望 $p$ 的概率就越小。现在用切比雪夫不等式算一算，要把对真实偏差 $p$ 的估计做到指定精度，$n$ 需要多大。如本讲开头所述，自然的做法是指定两个参数 $\varepsilon, \delta \in (0, 1)$：$\varepsilon$ 控制我们准备容忍的误差，$\delta$ 控制我们对估计所要求的置信度。应用切比雪夫不等式：

$$\mathbb{P}[|\hat{p}-p| \ge \varepsilon] \le \frac{\mathrm{Var}(\hat{p})}{\varepsilon^2} = \frac{\sigma^2}{n\varepsilon^2}$$

要使右端不超过给定的 $\delta$，只需

$$n \ge \frac{\sigma^2}{\varepsilon^2\delta}$$

现在回忆 $\sigma^2 = \mathrm{Var}(X_i)$ 是单个样本 $X_i$ 的方差。由于 $X_i$ 是满足 $\mathbb{P}[X_i = 1] = p$ 的指示随机变量，有 $\sigma^2 = p(1-p)$，于是上式变为 $n \ge \frac{p(1-p)}{\varepsilon^2\delta}$。由于 $p(1-p)$ 在 $p = \frac{1}{2}$ 时取到最大值（用微积分即可证明，原书脚注 1），可以得出：只要 $n$ 满足下式就足够了：

$$n \ge \max_{p}\frac{p(1-p)}{\varepsilon^2\delta} = \frac{1}{4\varepsilon^2\delta}$$

就足够了——这正是本讲开头所声称的结果。

例如，取 $\varepsilon = 0.1$、$\delta = 0.05$，样本量 $n = 500$ 就足以让估计量 $\hat{p}$ 以至少 $95\%$ 的概率与真实值 $p$ 的误差不超过 $0.1$。

再看一个具体的应用：通过抽取一个较小的随机样本，估计美国人口中民主党人的比例 $p$。这可以建模为上面的「估计硬币偏差」问题：每次「抛硬币」对应从全体人口中随机选出一个人，且各次抽取相互独立（原书脚注 2：这里假定「有放回」抽样，即每次都从全体人口中选人，因此有小概率两次选到同一个人）。上面的计算表明：要让估计量 $\hat{p}$ 以至少 $95\%$ 的概率与真值误差不超过 $0.01$，只需抽样 $n = 50000$ 人（原书脚注 3：实际所需样本量比这小得多，后续课程如 CS174 会用更精细的集中不等式改进，但这确实是一个有效的上界）。特别值得注意的是，样本量与人口总规模**无关**！这就是民调为什么只抽样相当少的人，就能对几亿人口准确估计出关心的量。

### 估计一般期望

如果想估计的东西比硬币偏差更复杂一些呢？例如估计美国人的平均财富。这可以建模为：估计一个未知概率分布的期望值。做法与之前完全一样，只是现在 $X_1, X_2, \ldots, X_n$ 改为从未知分布中独立抽取。显然 $\mathbb{E}[X_i] = \mu$ 正是我们要估计的期望。我们对 $\mu$ 的估计量是

$$\hat{\mu} = \frac{1}{n}\sum_{i=1}^{n}X_i$$

样本量 $n$ 适当选取。与之前完全相同的计算给出 $\mathbb{E}[\hat{\mu}] = \mu$、$\mathrm{Var}(\hat{\mu}) = \frac{\sigma^2}{n}$，其中 $\sigma^2 = \mathrm{Var}(X_i)$。（回忆：我们对各 $X_i$ 用到的只有「独立同分布」——其实只需期望与方差相同就够了：为什么？）不过这一次，由于对均值 $\mu$ 没有任何先验上界，更合理的做法是把 $\varepsilon$ 设为**相对误差**：我们希望求出估计量 $\hat{\mu}$，使

$$\mathbb{P}[|\hat{\mu}-\mu| \ge \varepsilon\mu] \le \delta$$

把上式中的 $\varepsilon$ 换成 $\varepsilon\mu$ 再套用之前的结论，样本量 $n$ 只需满足

$$n \ge \frac{\sigma^2}{\mu^2}\times\frac{1}{\varepsilon^2\delta}$$

这里 $\varepsilon$ 与 $1-\delta$ 分别是想要的相对误差与置信度。当然，式中出现的另外两个量 $\mu$ 与 $\sigma^2$ 我们并不知道。实践中会用 $\mu$ 的一个下界和 $\sigma^2$ 的一个上界（就像抛硬币问题中对 $p(1-p)$ 用上界那样）代入计算，这样得到的样本量就一定足够大。

例如在平均财富问题中，大概可以安全地假定 $\mu$ 至少为两万美元（很可能更多）。但由于存在非常富有的人（比如比尔·盖茨），方差 $\sigma^2$ 必须取得非常大。确实，如果 3.25 亿人口中至少有一个人的财富达到 500 亿美元，那么在 $\mu$ 相对较小的假设下，方差至少约为 $\frac{(50 \times 10^9)^2}{325 \times 10^6} \approx 7.7 \times 10^{12}$。简单的均匀抽样绕不开这个困难：财富分布的高度不均意味着方差天然巨大；要抽到极其富有的人，需要天文数字般的样本量；而如果样本里没有这类人，估计值又会严重偏低。

## 大数定律

前几节的估计方法建立在一个我们日常生活中习以为常的原则之上，即**大数定律**（Law of Large Numbers，LLN）。它断言：如果对某个随机变量观测很多次并取平均，那么这个平均值会收敛到一个定值——当然，这个值就是该随机变量的期望。换言之，取平均能抹平较大的起伏，而且平均的次数越多，抹平得越彻底。

**定理 23.3（大数定律）。** 设 $X_1, X_2, \ldots$ 是独立同分布（independent and identically distributed，i.i.d.）随机变量序列，对所有 $i$ 具有共同有限期望 $\mathbb{E}[X_i] = \mu$，则部分和 $S_n = X_1 + X_2 + \cdots + X_n$ 满足：对任意（无论多小的）$\varepsilon > 0$，

$$\mathbb{P}\!\left[\left|\tfrac{1}{n}S_n - \mu\right| \ge \varepsilon\right] \to 0 \quad \text{as } n \to \infty$$

**证明。** 记各随机变量的公共方差为 $\mathrm{Var}(X_i) = \sigma^2$，并假设 $\sigma^2$ 有限（原书脚注 4：若 $\sigma^2$ 不有限，大数定律仍然成立，但证明需要更高级的数学工具）。在这一（相当温和的）假设下，大数定律是定理 23.2 的直接推论。由于 $X_1, X_2, \ldots$ 是独立同分布随机变量，且 $\mathbb{E}[X_i] = \mu$、$\mathrm{Var}(X_i) = \sigma^2$，有 $\mathbb{E}[\frac{1}{n}S_n] = \mu$、$\mathrm{Var}(\frac{1}{n}S_n) = \frac{\sigma^2}{n}$，于是由切比雪夫不等式，

$$\mathbb{P}\!\left[\left|\tfrac{1}{n}S_n-\mu\right| \ge \varepsilon\right] \le \frac{\mathrm{Var}\!\left(\tfrac{1}{n}S_n\right)}{\varepsilon^2} = \frac{\sigma^2}{n\varepsilon^2} \to 0 \quad \text{as } n \to \infty$$

注意大数定律说的是：无论偏离均值多少——哪怕 $\varepsilon$ 极小——偏差的概率都随观测次数 $n$ 趋于无穷而趋于 $0$。因此，只要把 $n$ 取得足够大，就能把任意给定偏差出现的概率压到任意小。
