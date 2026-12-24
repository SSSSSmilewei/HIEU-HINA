# 采样与马尔可夫链蒙特卡洛

> 本页整理翻译自 CMU 10-708 官方讲义笔记（Spring 2019 Lecture 13《Approximate Inference: Monte Carlo and Sequential Monte Carlo Methods》与 Lecture 14《Approximate Inference: Markov Chain Monte Carlo》，© CMU 10-708 课程组与 SAILING Lab，仅限学习交流使用）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。

## 为什么要采样：积分、期望与归一化常数

变分推断把推断写成优化问题；本讲换一条路——随机模拟（stochastic simulation）。大量推断任务关心的量，本质上是「对真分布的全部状态配置求和」：边缘概率 $P(x)$、配分函数 $A(\theta)$、任意函数的期望

$$
\mathbb{E}_p[f(x)] = \int f(x)\,p(x)\,dx
$$

这些量往往没有闭式，或积分本身难以直接计算。但若能从 $p(x)$ 里抽出样本，就能用 $N$ 个样本的集合代替分布本身，把积分换算术：

$$
\mathbb{E}_p[f(x)] \approx \frac{1}{N}\sum_{n=1}^{N} f\!\left(x^{(n)}\right)
$$

这就是蒙特卡洛方法的精神：给复杂分布一个「基于样本的表示」（sample-based representation），再用它计算关心的边缘与期望。好消息有两条：这些近似是渐近精确的（$N \to \infty$ 时逼近真值 $\mathbb{E}[f(x)]$），而且对任意分布都通用。它对图模型尤其友好：无向模型的联合密度只已知到配分函数 $Z$（$p(x) = \frac{1}{Z}\prod_c \psi_c(x_c)$），而采样方法大多只需要未归一化密度，$Z$ 可以全程躲开。官方笔记把挑战归成三条：

- 怎么从复杂分布里真正抽出样本？
- 不是所有样本同样有用——如何刻画并利用样本的「重要性」？
- 怎么知道样本已经足够多？

## 蒙特卡洛估计与方差

设 $x^{(1)}, \dots, x^{(N)}$ 独立同分布、服从 $p(x)$。蒙特卡洛估计量就是样本均值，它无偏（$\mathbb{E}[\hat{\mu}_N] = \mathbb{E}_p[f]$），方差按样本数衰减：

$$
\hat{\mu}_N = \frac{1}{N}\sum_{n=1}^{N} f\!\left(x^{(n)}\right), \qquad \mathrm{Var}\!\left(\hat{\mu}_N\right) = \frac{\mathrm{Var}_p[f(x)]}{N}
$$

由中心极限定理，误差以 $\sigma/\sqrt{N}$ 的速度缩小，收敛率本身不随维度恶化（维度只通过 $\mathrm{Var}_p[f]$ 起作用）。小算例（本页每个数字都先在 Python 里实算过）：估计 $\mathbb{E}[e^X]$，$X \sim \mathcal{N}(0, 1)$，真值 $e^{1/2} = 1.6487$；$\mathrm{Var}(e^X) = (e - 1)\,e \approx 4.6708$，标准差约 $2.1612$。取 $N = 10^6$ 时标准误约 $2.1612/1000 = 0.00216$；一次固定种子的实际模拟给出估计 1.6504，落在 95% 区间 $1.6487 \pm 0.0042$ 内。精度每进一位，样本量乘 100——这也是后面几节拼命降方差的动机。

## 从已知分布直接采样：拓扑排序与逆 CDF

如果联合分布本身是显式可生成的——贝叶斯网络直接给出生成过程——最朴素的做法是直接采样（direct sampling）：按拓扑序遍历网络，逐节点用 CPD 和已抽好的父节点取值「填」出整条联合样本；重复很多次后用频率计数回答任意推断问题（条件概率：只在命中条件事件的样本里数频率）。

「从单个 CPD 里抽一个样本」在计算机上如何落地是概率统计课的标准背景，方法叫逆 CDF 法（inverse CDF / inverse transform sampling）：取 $u \sim \mathrm{Uniform}(0, 1)$，则 $x = F^{-1}(u)$ 服从以 $F$ 为累积分布函数的分布。连续例子：$\mathrm{Exp}(\lambda)$ 的 CDF 为 $F(x) = 1 - e^{-\lambda x}$，反解 $x = -\ln(1 - u)/\lambda$；取 $\lambda = 1.5$、$u = 0.4$，得 $x \approx 0.3406$。离散例子：目标 $\Pr = (0.2, 0.5, 0.3)$，把 $[0, 1)$ 按累积质量切成三段（$[0, 0.2]$、$(0.2, 0.7]$、$(0.7, 1]$），$u = 0.55$ 落第二段抽到状态 2，$u = 0.85$ 落第三段抽到状态 3。贝叶斯网络的 CPD 多为离散表或标准分布，逐节点逆 CDF 即可整网采样。

直接采样的坑（官方笔记）：大模型加稀有事件时，频率计数需要天文数字的样本量，估计严重偏倚；最坏情况某个稀有事件一次都没抽到，看起来「不可能」，条件化直接失效。只要推断涉及条件概率，就得保存海量样本——正是后面几节想绕开的负担。

## 拒绝采样

当目标 $p(x)$ 难以直接抽样时，第一种修正思路是：找一个好抽的提议分布，先抽再扔。整套装置需要四样东西（对应官方笔记）：

- 目标分布（target distribution）$p(x)$：难抽；
- 未归一化密度 $\tilde{p}(x)$：与 $p(x)$ 只差归一化常数（$p(x) = \tilde{p}(x)/Z$），容易逐点计算——会算 $\tilde{p}$ 不等于会抽 $p$；
- 提议分布（proposal distribution）$q(x)$：容易抽（均匀分布、正态分布等）；
- 常数 $k$：使 $k\,q(x) \ge \tilde{p}(x)$ 处处成立，称为比较函数（comparison function）。

流程三步：

1. 从 $q(x)$ 抽 $x_0$；
2. 从 $[0,\, k\,q(x_0)]$ 上的均匀分布抽 $u_0$；
3. 若 $u_0 > \tilde{p}(x_0)$ 则拒绝该样本，否则保留。

后两步合起来等价于以概率 $\frac{\tilde{p}(x_0)}{k\,q(x_0)}$ 接受 $x_0$；几何直觉：在 $k\,q(x)$ 曲线下方均匀撒点，落在 $\tilde{p}$ 上方的全部丢掉。正确性：过程选中特定 $x$ 的密度正比于 $q(x)\cdot\frac{\tilde{p}(x)}{k\,q(x)}$，归一化之后

$$
p_s(x) = \frac{q(x)\,\frac{\tilde{p}(x)}{k\,q(x)}}{\int q(x)\,\frac{\tilde{p}(x)}{k\,q(x)}\,dx} = \frac{\tilde{p}(x)}{\int \tilde{p}(x)\,dx} = p(x)
$$

归一化常数 $Z$ 在分子分母里同时约掉——拒绝采样只需要未归一化密度。坑在提议分布：$q$ 与 $p$ 不像时，即使 $k$ 取到最优，拒绝区域仍然巨大；高维下体积效应急剧放大。官方笔记的例子：同均值 $d$ 维高斯 $P \sim \mathcal{N}(\mu, \sigma_p^2 I)$、$Q \sim \mathcal{N}(\mu, \sigma_q^2 I)$，密度比在原点取最大，最优 $k = (\sigma_q/\sigma_p)^d$，接受率 $= 1/k = (\sigma_p/\sigma_q)^d$。取 $d = 1000$、$\sigma_q$ 只比 $\sigma_p$ 大 $1\%$：接受率 $= (1/1.01)^{1000} \approx 4.8\times 10^{-5} \approx 1/21000$——官方讲义把它记作约 $1/20000$：两个「几乎一样」的分布，在千维空间里的概率质量也几乎不相交。该公式在 $d = 5$、$\sigma_q/\sigma_p = 1.5$ 时经模拟复核（理论 0.1317，实测 0.1321）。补救方向是自适应拒绝采样（adaptive rejection sampling）：用分段函数拼贴身包络，但复杂度上升。

## 重要性采样

换个思路：不扔样本，而是给每个样本配权重。设定：$p(x)$ 难抽但容易评估；$q(x)$ 容易抽，且支住 $p$（$p(x) > 0$ 处必有 $q(x) > 0$）；要算 $\langle f(x) \rangle = \mathbb{E}_p[f(x)]$。

未归一化版流程：

1. 从 $q(x)$ 抽 $M$ 个样本 $x^{(m)}$；
2. 计算权重（似然比）$w^{(m)} = \frac{p(x^{(m)})}{q(x^{(m)})}$；
3. 估计 $\langle f(x) \rangle = \frac{1}{M}\sum_m f(x^{(m)})\,w^{(m)}$。

权重是似然比，加起来不必等于 1——「未归一化」的含义。正确性（第三步把积分换成 $q$ 下的期望，样本确实抽自 $q$）：

$$
\langle f(x) \rangle = \int f(x)\,p(x)\,dx = \int f(x)\,\frac{p(x)}{q(x)}\,q(x)\,dx \approx \frac{1}{M}\sum_m f\!\left(x^{(m)}\right)\,\frac{p(x^{(m)})}{q(x^{(m)})} = \frac{1}{M}\sum_m f\!\left(x^{(m)}\right)\,w^{(m)}
$$

估计量无偏；但这不等于「从目标分布抽到了样本」——只是期望算对了。更常见的是连 $p$ 都只知道到常数：$\tilde{p}(x) = \alpha\,p(x)$，典型场景正是条件概率——会算联合 $P(x, e)$，不会算证据 $P(e)$。归一化版流程：

1. 从 $q(x)$ 抽 $M$ 个样本 $x^{(m)}$；
2. 计算比值 $r^{(m)} = \frac{\tilde{p}(x^{(m)})}{q(x^{(m)})}$；
3. 估计 $\langle f(x) \rangle = \frac{\sum_m f(x^{(m)})\,r^{(m)}}{\sum_m r^{(m)}}$。

正确性先看一个期望恒等式（官方笔记的关键步）：$\langle r(x) \rangle_q = \int \frac{\tilde{p}(x)}{q(x)}\,q(x)\,dx = \int \tilde{p}(x)\,dx = \alpha$；再用同一批样本把分子分母同时近似：

$$
\langle f(x) \rangle = \frac{1}{\alpha}\int f(x)\,\frac{\tilde{p}(x)}{q(x)}\,q(x)\,dx = \frac{\int f(x)\,r(x)\,q(x)\,dx}{\int r(x)\,q(x)\,dx} \approx \frac{\sum_m f(x^{(m)})\,r^{(m)}}{\sum_m r^{(m)}} = \sum_m f\!\left(x^{(m)}\right)\,w^{(m)}
$$

归一化权重 $w^{(m)} = r^{(m)} / \sum_m r^{(m)}$ 之和为 1。要点：全程不需要目标分布的归一化常数。小算例（Python 实算）：三状态 $\{1, 2, 3\}$，$\tilde{p} = (1, 2, 3)$，$q$ 均匀。则 $r = (3, 6, 9)$、$\sum r = 18$，权重 $w = (1/6,\, 1/3,\, 1/2)$；估计 $\mathbb{E}_p[X] = 1\cdot\frac{1}{6} + 2\cdot\frac{1}{3} + 3\cdot\frac{1}{2} = \frac{7}{3} \approx 2.3333$，与真值 $\frac{14}{6}$ 一致。顺带验证恒等式：$\langle r \rangle_q = \frac{3 + 6 + 9}{3} = 6 = \int \tilde{p} = \alpha$。

两个版本的取舍（官方笔记）：有限样本下，未归一化版是期望的无偏估计，归一化版有偏；但归一化版的方差在实践中通常更低（自归一化顺手吸收了 $\alpha$ 的估计误差）。坑还是提议分布：$q$ 的尾部比 $p$ 薄时，$p$ 的高概率区可能整个抽不到，权重结构失真；更阴险的是估计可能看起来早已稳定——均值全由低重要性样本算出也能「收敛」，停机条件被假象骗过。两个方向：换重尾提议（浪费大量低重要性样本），或做加权重采样（weighted re-sampling）。

加权重采样把「重要性」直接兑现成下一代样本：

1. 从 $q$ 抽 $N$ 个样本 $X_1, \dots, X_N$；
2. 构造权重 $w^{(m)} = \frac{r^{(m)}}{\sum_m r^{(m)}}$；
3. 以概率 $\{w_1, \dots, w_N\}$ 从 $\{X_1, \dots, X_N\}$ 中回放抽取 $N'$ 个样本（通常 $N' \gg N$）。

效果是放大高重要性样本、稀释低重要性样本——这正是下一节粒子滤波的发动机。

## 序贯蒙特卡洛与粒子滤波

状态空间模型（SSM）要求在线估计隐状态后验 $p(X_t \mid Y_{1:t})$。Kalman 滤波在高维或非高斯转移/观测下难以实施，于是改用「带权样本」表示后验、把加权重采样串成序列——序贯蒙特卡洛（SMC），代表算法是粒子滤波（particle filter）。递推的起点是贝叶斯一步：

$$
p(X_t \mid Y_{1:t}) = \frac{p(X_t \mid Y_{1:t-1})\,p(Y_t \mid X_t)}{\int p(X_t \mid Y_{1:t-1})\,p(Y_t \mid X_t)\,dX_t}
$$

把上一时刻的加权样本当提议：它们近似 $p(X_t \mid Y_{1:t-1})$，新权重只需用观测似然刷新再归一化：

$$
w_t^{(m)} = \frac{p(Y_t \mid X_t^{(m)})}{\sum_{m=1}^M p(Y_t \mid X_t^{(m)})}
$$

这样 $p(X_t \mid Y_{1:t})$ 就表示成「$M$ 个样本 + 权重 $w_t^{(m)}$（和为 1）」。往下一时刻分两步。时间更新（time update）：把一步预测分解成转移概率与旧后验的乘积，再用样本替换旧后验：

$$
p(X_{t+1} \mid Y_{1:t}) = \int p(X_{t+1} \mid X_t)\,p(X_t \mid Y_{1:t})\,dX_t \approx \sum_m w_t^{(m)}\,p(X_{t+1} \mid X_t^{(m)})
$$

右边是混合分布：先以权重 $w^{(m)}$ 选成分 $m$，再从 $p(X_{t+1} \mid X_t^{(m)})$ 里抽一个样本——天然就是一次加权重采样。测量更新（measurement update）：拿到新观测 $Y_{t+1}$ 后重复贝叶斯一步，按观测似然重算权重。两步交替、沿链推进，粒子滤波由此能从 SSM 这类复杂分布里抽样本。

官方笔记最后给出降方差技巧 Rao-Blackwell 化采样：若 $X_p$ 需要采样、而给定 $X_p$ 后对 $X_d$ 的期望可解析算出，就只采样 $X_p$、对 $X_d$ 做精确积分：

$$
\mathbb{E}_{p(X \mid e)}[f(X)] = \int p(x_p \mid e)\,\mathbb{E}_{p(X_d \mid x_p, e)}[f(x_p, x_d)]\,dx_p \approx \frac{1}{M}\sum_m \mathbb{E}_{p(X_d \mid x_p^{(m)}, e)}\!\left[f\!\left(x_p^{(m)}, x_d\right)\right]
$$

其中 $x_p^{(m)} \sim p(x_p \mid e)$。由全方差分解（第二项非负），条件期望估计量的方差不大于原始估计量——解析积掉的部分不再贡献采样噪声。

## 马尔可夫链与细节平衡

回头看败因：直接采样抓不到高维稀有事件，MRF 不知 $Z$ 没法抽；拒绝与重要性采样败在 $q$ 与 $p$ 不像，而构造像 $p$ 的 $q$ 又要求了解 $p$ 的解析形状——真了解就不必采样了。官方笔记的直觉：与其用固定提议 $Q(x')$，不如用随当前状态自适应的 $Q(x' \mid x)$——这就是马尔可夫链蒙特卡洛（MCMC）的出发点。

马尔可夫链是随机变量序列 $x^{(1)}, x^{(2)}, \dots$，满足马尔可夫性（Markov property）：下一个状态只依赖上一个状态——

$$
\Pr\!\left(x^{(n)} = x \,\Big|\, x^{(1)}, \dots, x^{(n-1)}\right) = \Pr\!\left(x^{(n)} = x \,\Big|\, x^{(n-1)}\right)
$$

$\Pr(x^{(n)} = x \mid x^{(n-1)})$ 称为转移核（transition kernel）。我们只讨论齐次（homogeneous）链——核 $T(x' \mid x)$ 不随时间变化。注意 $x^{(i)}$ 可以是向量：图模型里它是「第 $t$ 步全部变量的整体取值」。分析链要换一副眼镜：系统不是「处于一个状态」，而是「状态上有一个分布」$\pi^{(t)}(x)$，转移核作用于整个分布：

$$
\pi^{(t+1)}(x') = \sum_x \pi^{(t)}(x)\,T(x' \mid x)
$$

平稳分布（stationary distribution）$\pi(x)$ 定义为在转移核下保持不变：$\pi(x') = \sum_x \pi(x)\,T(x' \mid x)$ 对所有 $x'$ 成立——初始取 $\pi$ 则永远停在 $\pi$ 上。两条性质保证「无论从哪出发都收敛到唯一平稳分布」：

- 不可约（irreducible）：任何状态都能在有限步内以正概率到达任何其他状态——状态空间没有孤岛；
- 非周期（aperiodic）：任何状态在任意时刻都可能回到自身——没有「必须隔偶数步才能回家」的循环。

两者合成遍历性（ergodic / regular）：不可约且非周期的链从任意初始分布出发都收敛到同一平稳分布 $\pi_{st}$；好的 MCMC 算法都必须遍历，否则总存在某个初始化永不收敛。更强的工具是可逆性：若存在分布 $\pi(x)$ 使概率流逐点平衡

$$
\pi(x')\,T(x \mid x') = \pi(x)\,T(x' \mid x)
$$

则称链可逆（reversible），该条件即细节平衡（detailed balance）：$x' \to x$ 与 $x \to x'$ 的概率流处处相等。可逆的链必有平稳分布，证明只需两边对 $x$ 求和（官方笔记）：

$$
\begin{aligned}
\pi(x')\,T(x \mid x') &= \pi(x)\,T(x' \mid x)\\
\sum_x \pi(x')\,T(x \mid x') &= \sum_x \pi(x)\,T(x' \mid x)\\
\pi(x')\,\sum_x T(x \mid x') &= \sum_x \pi(x)\,T(x' \mid x)\\
\pi(x') &= \sum_x \pi(x)\,T(x' \mid x)
\end{aligned}
$$

最后一行正是平稳分布的定义。设计 MCMC 的标准套路由此定型：选一个方便的提议，再用接受/拒绝把合成转移核修成满足细节平衡、平稳分布恰为目标 $P(x)$——下一节的 Metropolis-Hastings 是最经典的实现。

## Metropolis-Hastings 算法

MH 的每一轮两步：

1. 从提议分布 $Q(x' \mid x)$ 抽一个候选 $x'$（$x$ 是上一个样本）；
2. 以概率 $A(x' \mid x)$ 接受 $x'$（成为新样本），否则留在原地 $x$。

接受概率取

$$
A(x' \mid x) = \min\!\left(1,\;\frac{P(x')\,Q(x \mid x')}{P(x)\,Q(x' \mid x)}\right)
$$

$A$ 可以读成「重要性权重之比」：候选权重 $P(x')/Q(x' \mid x)$ 除以当前状态权重 $P(x)/Q(x \mid x')$。公式只需要密度比 $P(x')/P(x)$，归一化常数不必已知——这正是 MCMC 对 MRF 友好的根本原因。官方保证：足够多轮之后，样本将来自真分布 $P(x)$。

为什么成立：候选由 $Q$ 抽出、再以 $A$ 接受，向 $x'$ 的实际转移概率是 $T(x' \mid x) = Q(x' \mid x)\,A(x' \mid x)$（被拒时留在原地）。要证细节平衡，先注意：若 $A(x' \mid x) < 1$，则 $\frac{P(x')\,Q(x \mid x')}{P(x)\,Q(x' \mid x)} < 1$，从而其倒数 $\frac{P(x)\,Q(x' \mid x)}{P(x')\,Q(x \mid x')} > 1$，反向接受率必为 $A(x \mid x') = 1$；设此情形，按定义展开：

$$
P(x)\,Q(x' \mid x)\,A(x' \mid x) = P(x')\,Q(x \mid x') = P(x')\,Q(x \mid x')\,A(x \mid x')
$$

第一个等号移项 $A(x' \mid x)$ 的定义式，第二个等号补上 $A(x \mid x') = 1$。取 $\pi = P$，这正是细节平衡 $\pi(x)\,T(x' \mid x) = \pi(x')\,T(x \mid x')$——MH 的平稳分布就是目标，链最终收敛到真分布。

二态小算例（数字 Python 实算）。目标 $P(0) = 0.3$、$P(1) = 0.7$，提议规则「翻转到另一状态」：$Q(x' \mid x) = 1$（$x' \neq x$）。两个方向的接受率

$$
A(1 \mid 0) = \min\!\left(1,\;\frac{0.7}{0.3}\right) = 1, \qquad A(0 \mid 1) = \min\!\left(1,\;\frac{0.3}{0.7}\right) = \frac{3}{7} \approx 0.4286
$$

于是转移核 $T(1 \mid 0) = 1$、$T(0 \mid 1) = 3/7$、$T(1 \mid 1) = 4/7$。平稳性验证：$\pi(0) = 0.7 \times \frac{3}{7} = 0.3$，$\pi(1) = 0.3 + 0.7 \times \frac{4}{7} = 0.7$；细节平衡 $\pi(0)\,T(1 \mid 0) = \pi(1)\,T(0 \mid 1) = 0.3$。模拟 200000 步：状态频率 $(0.3004,\, 0.6996)$，总接受率 0.6008，与理论值 $0.3 + 0.3 = 0.6$ 吻合。「向高密度走全收、向低密度走抽签」就是 MH 的全部直觉。

告诫（官方笔记）：MH 保证最终收敛，但不保证「何时」；链开头有预热期（burn-in），样本要丢弃，何时停是一门艺术（下节给诊断）。另外 $Q$ 的形状决定脚程——太窄挪不动，太宽总被拒。

## Gibbs 采样

Gibbs 采样是 MCMC 的特例：每轮只更新图模型里的一个变量，按顺序轮过去。假设整体联合 $P(\mathbf{x})$ 太复杂、而全条件分布（full conditional）$P(x_i \mid x_{-i})$ 容易抽（$x_{-i}$ 是除 $x_i$ 外的全部变量）。算法：

1. 取模型变量 $x_1, \dots, x_n$，给它们赋初始值；
2. 选定一个变量顺序（固定的，或每轮随机的）；
3. 按顺序对每个 $x_i$：从全条件 $P(x_i \mid x_{-i})$ 抽 $x_i^{(t)}$，并立刻用新值替换（后面变量的条件以新值为准）；
4. 重复直到收敛。

全条件不必对整张图计算——回忆马尔可夫毯（Markov blanket）：$P(x_i \mid x_{-i}) = P(x_i \mid \mathrm{MB}(x_i))$。贝叶斯网络里 $x_i$ 的毯子是父节点、子节点、子节点的其他父节点；马尔可夫随机场里是直接邻居。全条件只看毯内——这就是 Gibbs 高效的原因。

两变量版（官方笔记的二维示意）：从 $\mathbf{x}^{(t)}$ 出发，固定 $x_2^{(t)}$ 从 $P(x_1 \mid x_2^{(t)})$ 抽 $x_1^{(t+1)}$，再固定 $x_1^{(t+1)}$ 从 $P(x_2 \mid x_1^{(t+1)})$ 抽 $x_2^{(t+1)}$，一次迭代完成。数值演示（Python 实算）：边缘 $\mathcal{N}(0, 1)$、相关 $\rho = 0.8$ 的二元高斯，全条件 $x_1 \mid x_2 \sim \mathcal{N}(0.8\,x_2,\; 0.36)$（条件方差 $1 - \rho^2$）。跑 200000 次迭代：样本方差 1.0034、1.0049，相关系数 0.8005——平稳分布正是目标。

Gibbs 为什么成立：把它看成 MH，提议分布取「只动第 $i$ 个变量、其余不动，新值从全条件里抽」：$Q(x_i', \mathbf{x}_{-i} \mid x_i, \mathbf{x}_{-i}) = P(x_i' \mid \mathbf{x}_{-i})$。代入 MH 接受率，把联合拆成 $P(\mathbf{x}_{-i})\,P(x_i \mid \mathbf{x}_{-i})$，分子分母相消：

$$
\begin{aligned}
A\!\left(x_i', \mathbf{x}_{-i} \mid x_i, \mathbf{x}_{-i}\right) &= \min\!\left(1,\;\frac{P(x_i', \mathbf{x}_{-i})\,P(x_i \mid \mathbf{x}_{-i})}{P(x_i, \mathbf{x}_{-i})\,P(x_i' \mid \mathbf{x}_{-i})}\right)\\
&= \min\!\left(1,\;\frac{P(x_i' \mid \mathbf{x}_{-i})\,P(\mathbf{x}_{-i})\,P(x_i \mid \mathbf{x}_{-i})}{P(x_i \mid \mathbf{x}_{-i})\,P(\mathbf{x}_{-i})\,P(x_i' \mid \mathbf{x}_{-i})}\right)\\
&= \min(1,\, 1) = 1
\end{aligned}
$$

提议就是全条件，接受率恒为 1、从不出废样本；代价是接受率高通常意味着挪动小、探索慢——官方笔记提醒「高接受率往往伴随慢探索」。

坍缩 Gibbs（collapsed Gibbs sampling）在抽全条件前先把一部分变量边缘化掉：三个变量 $A, B, C$，普通 Gibbs 依次抽 $P(A \mid B, C)$、$P(B \mid A, C)$、$P(C \mid A, B)$，collapsed 版可把 $B$ 积掉、只抽 $P(A \mid C)$ 与 $P(C \mid A)$。代表应用是主题模型（LDA）：先积掉话题 $\mathbf{B}$ 与话题向量 $\boldsymbol{\pi}$，再逐词位从「话题-词」与「文档-话题」两组 Dirichlet-多项式计数比的乘积里抽话题指派，做普通 Gibbs。

## 混合与收敛诊断

提议分布的取舍是「窄与宽」：窄提议（低方差）接受率高但挪得小，摸遍 $P(x)$ 要很久；宽提议探索快但拒绝多。好提议让远方候选也有足够接受率。经验数值（官方笔记引用的文献结论）：

| 场景 | 建议接受率 |
| --- | --- |
| 一般提议（Müller 1991） | 约 0.5 |
| 高斯目标 + 高斯提议，$D = 1$ | 约 0.45 |
| 高斯目标 + 高斯提议，$D \to \infty$ | 约 0.23 |

其次盯自相关：链的相邻样本天生相关（下一刻的提议由上一刻决定），自相关函数 $R_x(k) = \frac{\sum_{t=1}^{n-k}(x_t - \bar{x})(x_{t+k} - \bar{x})}{\sum_{t=1}^{n-k}(x_t - \bar{x})^2}$ 的一阶值 $R_x(1)$ 给出样本量膨胀因子（sample size inflation factor, SSIF）$s_x = \frac{1 + R_x(1)}{1 - R_x(1)}$，有效样本量约为 $n/s_x$。例（Python 实算）：$R_x(1) = 0.6$ 时 $s_x = 4$，10000 个样本的有效样本量只剩 2500——我们要低自相关的提议。

何时停预热：实操开多条链，画「样本值-时间」轨迹——几条链充分混合（well-mixed）、彼此穿插，大概率已收敛；纠缠不清就继续烧。高维模型看不了每个变量，就改画完整对数似然-时间曲线：先爬升、后走平。官方笔记原话：何时停预热是一门艺术。

## Hamiltonian 蒙特卡洛与朗之万动力学：概览

朴素 MCMC 的共同病灶是随机游走：提议不问方向。把目标分布的梯度装进提议，最优雅的载体是物理里的哈密顿动力学（Hamiltonian dynamics）：给位置 $x$（要采样的变量）配动量 $p$，定义总能量

$$
H(p, x) = U(x) + K(p)
$$

其中 $U(x)$ 是势能（贝叶斯场景 $U(x) = -\log[\pi(x)\,L(x \mid D)]$，先验乘似然的负对数）；$K(p) = \sum_i \frac{p_i^2}{2 m_i}$ 是动能。哈密顿方程

$$
\frac{d x_i}{d t} = \frac{\partial H}{\partial p_i}, \qquad \frac{d p_i}{d t} = -\frac{\partial H}{\partial x_i}
$$

让 $(x, p)$ 沿 $H$ 的等值面前进。把联合分布取为

$$
P_H(x, p) = \frac{\exp\!\left(-U(x) - K(p)\right)}{Z_H}
$$

则边缘正好是目标 $p(x) \propto \exp(-U(x))$——采样 $x$ 等价于在扩大后的相空间 $(x, p)$ 里采样，动量只是辅助变量。数值积分最朴素的是欧拉法，按梯度各走一步：$p_i(t + \epsilon) = p_i(t) - \epsilon\,\frac{\partial U}{\partial x_i}(x(t))$、$x_i(t + \epsilon) = x_i(t) + \epsilon\,\frac{p_i(t)}{m_i}$；更受用的是蛙跳法（leapfrog）：$p$ 与 $x$ 交替各走半步，避免欧拉法的过冲与欠冲：

$$
p_i\!\left(t + \tfrac{\epsilon}{2}\right) = p_i(t) - \tfrac{\epsilon}{2}\,\frac{\partial U}{\partial x_i}(x(t)), \qquad x_i(t + \epsilon) = x_i(t) + \epsilon\,\frac{p_i(t + \epsilon/2)}{m_i}, \qquad p_i(t + \epsilon) = p_i\!\left(t + \tfrac{\epsilon}{2}\right) - \tfrac{\epsilon}{2}\,\frac{\partial U}{\partial x_i}(x(t + \epsilon))
$$

沿动力学积分若干步后，按总哈密顿量的变化 $\Delta H$ 做一次接受/拒绝（官方笔记：「基于哈密顿量的变化建立接受/拒绝准则」），把离散化误差兜在 Metropolis 层里，平稳分布不变。朗之万动力学（Langevin dynamics）则是 HMC 的单步近似（含二阶修正项）：

$$
x_i^{*} = x_i - \frac{\epsilon^2}{2}\,\frac{\partial U}{\partial x_i}(x) + \epsilon\,p_i, \qquad p_i^{*} = p_i - \frac{\epsilon}{2}\,\frac{\partial U}{\partial x_i}(x) - \frac{\epsilon}{2}\,\frac{\partial U}{\partial x_i}(x^{*})
$$

收尾四条（官方结论）：哈密顿量把「损失函数的梯度」与「状态的变化」联系起来；HMC 用定向提议换来更高接受率与更好混合；随机化变体改进大数据场景；HMC 不能用于离散变量——没有梯度可言。

## 总结

本讲要点：

- 采样把积分/期望换成样本均值：渐近精确、任意分布通用，且大多只需要未归一化密度——$Z$ 全程不用算。
- 误差定价：$\mathrm{Var}(\hat{\mu}_N) = \mathrm{Var}_p[f]/N$，精度每进一位样本乘百。
- 静态提议三板斧：逆 CDF/直接采样（显式生成过程即可整网采样）；拒绝采样（高维灾难：$(1/1.01)^{1000} \approx 1/20000$）；重要性采样（权重 $r = \tilde{p}/q$、自归一化免 $Z$），粒子滤波将其序贯化。
- MCMC 用自适应提议 $Q(x' \mid x)$；细节平衡 $\pi(x')\,T(x \mid x') = \pi(x)\,T(x' \mid x)$ 保证 $\pi$ 是平稳分布；MH 接受率 $\min(1, \frac{P(x')\,Q(x \mid x')}{P(x)\,Q(x' \mid x)})$ 只需要密度比。
- Gibbs 是「全条件提议」的 MH：接受率恒为 1，全条件只看马尔可夫毯；代价是高接受率往往伴随慢探索。
- 实操：丢弃预热样本；接受率瞄准约 0.5（高斯高维约 0.23）；看自相关（SSIF）与多链轨迹；HMC/朗之万定向探索，离散变量不适用。

## 延伸阅读

- Neal：《[MCMC using Hamiltonian dynamics](https://arxiv.org/pdf/1206.1901.pdf)》（英文）。
- MacKay：《[Information Theory, Inference, and Learning Algorithms](http://www.inference.phy.cam.ac.uk/itprnn/book.pdf)》Ch. 29（课程指定读物，英文）。
