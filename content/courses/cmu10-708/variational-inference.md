# 变分推断：ELBO 与平均场

> 本页整理翻译自 CMU 10-708 官方讲义笔记（Spring 2019 Lecture 11《Kalman Filtering and Topic Models》与 Lecture 12《Theory of Variational Inference: Marginal Polytope, Inner and Outer Approximation》，© CMU 10-708 课程组与 SAILING Lab，仅限学习交流使用）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。
## 为什么需要近似推断

前几讲的精确推断——变量消除、树上的信念传播——复杂度指数于最大消去团的规模；而寻找最优消去顺序本身是 NP-hard，所以精确推断一般也是 NP-hard。现实里更糟：官方笔记给了一个直观的坏消息，把一个 $100 \times 100$ 的二维 Ising 网格转成联结树，树宽达 $100$，会出现 $2^{100}$ 项的团表（一般 $N \times N$ 网格的团表规模高达 $2^N$）。树宽度（treewidth）成了可解与不可解的分水岭。

即便图结构友好，隐变量一多同样崩盘。官方讲义用主题模型（topic model）作动机：要把百万级文档压缩成低维的主题强度表示，用词袋（bag of words）表示文档，生成假设是「先按 Dirichlet 先验抽每个主题的词分布 $\beta$ 与每篇文档的主题比例 $\theta$，再对每个词抽主题指派 $z$、按主题抽词 $w$」。写联合分布很容易（按图因子化）：
$$p(\beta, \theta, z, w) = \prod_{k=1}^{K} p(\beta_k \mid \eta) \prod_{d=1}^{D} p(\theta_d \mid \alpha) \prod_{n=1}^{N} p(z_{d_n} \mid \theta_d)\, p(w_{d_n} \mid z_{d_n}, \beta)$$

但要回答后验 $p(\beta, \theta, z \mid w)$，就必须把所有可能的主题指派求和掉——单个词的主题指派就有 $K$ 种、一篇文档 $N$ 个词、语料 $D$ 篇文档，配置数超指数（super-exponential）增长，精确推断彻底不可行。官方讲义顺带立了一条方法论：先定任务与数据表示，再定模型、推断与学习，而不是拿着心爱的模型去找任务。

出路有两条主线：变分推断把「算后验」变成「在易解分布族上优化一个下界」；马尔可夫链蒙特卡洛（MCMC）把「算期望」变成「采样估计」。本页讲前者，采样与 MCMC 见下一讲。
## 推断即优化：变分的世界观

「变分（variational）」是把关心的量写成某个优化问题的解的统称。官方笔记给了两个熟面孔：Courant-Fischer 定理把最大特征值写成 $\lambda_{\max}(A) = \max_{\|x\|_2 = 1} x^{\top} A x$；解线性方程 $Ax = b$ 等价于最小化二次型 $\frac{1}{2} x^{\top} A x - b^{\top} x$（大规模时用共轭梯度解这个优化问题，而不是显式对 $A$ 求逆）。

落到图模型上，这句话变成：与其「算」配分函数、边缘与后验，不如把推断改写成「在一族分布上最大化某个泛函」。被优化的对象从参数换成了分布本身——这是本页的舞台：近似推断 = 在易解族里找最接近真后验的 $q$。相较于前几讲仅适用于低树宽离散图或特定共轭族（如高斯链）的精确递推，本页处理的是更一般的图模型与近似推断。
## Jensen 不等式

对凹函数 $f$ 与随机变量 $X$ 有 $f(\mathbb{E}[X]) \ge \mathbb{E}[f(X)]$；取 $f = \log$ 即本页要用的形式：
$$\log \mathbb{E}[X] \;\ge\; \mathbb{E}[\log X]$$

一句话证明：凹函数的图像位于任意割线（弦）的上方、任意切线的下方（即 $f(x) \le f(x_0) + f'(x_0)(x - x_0)$，取 $x_0 = \mathbb{E}[X]$ 再两边取期望即得 $\mathbb{E}[f(X)] \le f(\mathbb{E}[X])$）；等号成立当且仅当 $X$ 几乎处处取常数。在本页的用法里，被取期望的量是 $p(x, z)/q(z)$、权重是 $q(z)$——Jensen 直接给出对数似然的一个下界，这就是 ELBO 的来源；而「等号当且仅当 $X$ 为常数」恰好对应「$q$ 等于真后验」的时刻，把下界的松紧与后验逼近的好坏挂上了钩。
## ELBO：下界与 KL 分解

设隐变量 $z$ 的后验不可解，观测为 $x$。任取一个支持集相同的易解分布 $q(z)$，把 $\log p(x)$ 写开并把 $q$ 塞进积分里：
$$\log p(x) = \log \int q(z)\, \frac{p(x, z)}{q(z)}\, dz \;\ge\; \int q(z) \log \frac{p(x, z)}{q(z)}\, dz \;=:\; \mathcal{L}(\theta, \phi;\, x)$$

右边定义为证据下界（evidence lower bound, ELBO）——「证据」指观测到的 $x$。再用一步代数把 gap 显式写出来，得到本页最重要的分解：$\log p(x)$ 等于 ELBO 加上一个 KL 散度：
$$\log p(x) = \mathcal{L}(\theta, \phi;\, x) + \mathrm{KL}\big(q(z)\,\big\|\,p(z \mid x)\big)$$

完整推导：把 ELBO 拆成两项，再用 $\log p(x, z) = \log p(z \mid x) + \log p(x)$：
$$\mathcal{L} = \mathbb{E}_q[\log p(x, z)] - \mathbb{E}_q[\log q(z)] = \log p(x) - \mathrm{KL}\big(q(z)\,\big\|\,p(z \mid x)\big)$$

移项即得上式。三个读法：其一，ELBO 是 $\log p(x)$ 的下界，KL 项就是 gap，恒非负；其二，固定 $\theta$ 对 $q$ 最大化 ELBO，等价于最小化 $\mathrm{KL}(q \,\|\, p(z \mid x))$——当 $q$ 恰为真后验时 KL 为零、界取紧；其三，换个记号，负 ELBO 也叫自由能 $F(\theta, \phi) = -\log p(x) + \mathrm{KL}(q \,\|\, p(z \mid x))$，最大化 $\mathcal{L}$ 与最小化 $F$ 是同一件事，官方笔记的关系式 $\mathcal{L} = -F$ 说的正是这层。
## 平均场族：完全因子化

优化要限定在易解族里做。最常用的是平均场（mean-field）族——完全因子化（fully factorized）：
$$q(z) = \prod_{i=1}^{M} q_i(z_i)$$

官方笔记在主题模型里的写法是 $Q(\beta, \theta, z) = \prod_k Q(\beta_k) \prod_d Q(\theta_d) \prod_n Q(z_{d_n})$：每个隐变量分到一个独立因子。收益：任何边缘查询直接读单个因子——求和号可以穿进乘积，其余因子自动归一化为 1，边际化不再需要积分，官方笔记强调这比贝叶斯网络的「条件分布因子化」还要省事。代价：真后验几乎从不在族内，$q$ 永远无法复现变量之间的相关性——近似误差不可消除（irreducible approximation error），tractability 是用精度买的。
## 坐标上升：最优更新式与完整流程

在平均场族里最大化 ELBO 的标准解法是坐标上升（coordinate ascent）：一次只更新一个因子、其余冻结。把 ELBO 里与 $q_i$ 有关的项单独整理出来——$\log p(x, z)$ 中与 $z_i$ 有关的项在 $q_{-i}$ 下取期望，再加 $q_i$ 自己的熵，其余全是常数：
$$\mathcal{L} = \mathbb{E}_{q_i}\Big[\, \mathbb{E}_{q_{-i}}\big[\log p(x, z)\big] \,\Big] + H(q_i) + \text{const}$$

对 $q_i$ 求泛函导数（配归一化的拉格朗日乘子）并令其为零，得最优坐标更新式：
$$q_i^{*}(z_i) \;\propto\; \exp\Big( \mathbb{E}_{q_{-i}}\big[\log p(x, z)\big] \Big)$$

读法：把 $\log p$ 中与 $z_i$ 相连的所有因子在「其余变量的当前信念」下平均，指数化后归一化。若 $p$ 属于指数族，$q_i$ 更新后仍落在同一指数族内——这正是共轭的价值。完整的坐标上升平均场变分推断流程：
- 初始化全部因子（如均匀分布，或带随机扰动以避开对称鞍点）；
- 循环：按固定或随机顺序，对每个 $i$ 用上式更新 $q_i$，其余因子保持不变；
- 每轮计算 ELBO 监控进展，相邻两轮变化小于容差即停止，返回 $q$ 与 ELBO 值。

一个必须记住的警告：平均场约束把可行集压成边际多面体的非凸子集，目标非凸——坐标上升只收敛到局部最优，且对初值敏感（官方讲义的结论：对有限状态空间，平均场优化总是非凸的）。官方讲义用 2 节点 Ising 模型给出几何图像：平均场可行集 $\mathcal{M}_F(G) = \{\tau : \tau_{12} = \tau_1 \tau_2\}$ 沿对角线切开是一条抛物线，严格内含于边际多面体、且非凸。

数值算例（2 节点 Ising，以下数字全部 Python 实算）：$p(z_1, z_2) \propto \exp(0.2 z_1 + 0.5 z_2 + 0.8 z_1 z_2)$，$z_i \in \{0, 1\}$。平均场 $q = q_1 q_2$ 只有两个自由度 $m_i = q_i(z_i = 1)$，坐标更新为 $m_1 \leftarrow \sigma(0.2 + 0.8 m_2)$、$m_2 \leftarrow \sigma(0.5 + 0.8 m_1)$（$\sigma$ 为 logistic 函数），从 $m_1 = m_2 = 0.5$ 出发（此处 ELBO 界的是 $\log Z$）：
| 轮次 | $m_1$ | $m_2$ | ELBO |
| --- | --- | --- | --- |
| 0 | 0.5000 | 0.5000 | 1.9363 |
| 1 | 0.6457 | 0.7343 | 2.1046 |
| 2 | 0.6873 | 0.7407 | 2.1086 |
| 3 | 0.6884 | 0.7409 | 2.1086 |
| 4 | 0.6884 | 0.7409 | 2.1086 |

对照精确值：$Z = 8.3518$、$\log Z = 2.1225$，精确边缘 $P(z_1 = 1) = 0.6829$、$P(z_2 = 1) = 0.7340$。平均场四轮收敛到 $m_1 = 0.6884$、$m_2 = 0.7409$，KL gap $= \log Z - \mathcal{L} = 0.0138 > 0$——下界永远够不到 $\log Z$。两个细节值得细看：平均场把两个边缘都推得比真值更极端（$0.6884 > 0.6829$、$0.7409 > 0.7340$）；而联合 $q(1, 1) = m_1 m_2 = 0.5101$，低于精确 $P(1, 1) = 0.5366$——$q$ 无法表达 $z_1, z_2$ 的正相关，只能靠把边缘推向极端来补偿，这正是「不可消除误差」的具体形状。
## 与 EM 的关系：E 步是隐变量上的变分推断

讲义 5 的 EM 正是对完全数据对数似然用了一次 Jensen：$\log p(x \mid \theta) \ge \mathbb{E}_q[\log p(x, z \mid \theta)] - \mathbb{E}_q[\log q(z)] = \mathcal{L}$。E 步取 $q(z) = p(z \mid x, \theta)$：这一步本质上是「在全体分布族里最大化 ELBO」的变分推断，此时 KL 项为零、界取紧；M 步固定 $q$、对 $\theta$ 最大化 ELBO。所以 EM 可以读成「对 $q$ 的（精确）推断」与「对 $\theta$ 的优化」交替进行。

E 步不可解时，把精确后验换成平均场近似，就得到变分 EM（variational EM）：E 步用坐标上升跑变分推断，KL 不再为零、但在族内被压到最小；M 步照旧用期望充分统计量更新参数。HMM 的 Baum-Welch 是「E 步可以精确」的幸运特例（前向-后向给出精确 $\gamma$），主题模型 LDA 的变分 EM 则是「E 步必须近似」的教科书案例。EM 的单调性——每轮似然不减——正是 VI 单调性的直接推论：每一步都在抬高同一个下界。
## Loopy BP 与 Bethe 近似

树上信念传播精确，且每条边只有两个消息。把同样的更新规则直接套到带环的图上，就是循环信念传播（loopy belief propagation）：消息不再有「先收齐再发」的次序约束，而是反复迭代直至稳定：
$$M_{i \to j}(x_j) \;\propto\; \sum_{x_i} \psi_{ij}(x_i, x_j)\, \psi_i(x_i) \prod_{k \in N(i) \setminus j} M_{k \to i}(x_i)$$

官方笔记记录的经验事实是：多数情况它收敛，近似边缘接近暴力求和的真值；有时则在多个答案之间振荡、不收敛。为什么这种「越界使用」大体上工作？Bethe 近似给出理论解释。变分原理把对数配分函数精确地写成「能量减去熵对偶」的优化：
$$A(\theta) = \sup_{\mu \in \mathcal{M}} \big\{ \theta^{\top} \mu - A^{*}(\mu) \big\}$$

它有两处难啃：可行集——边际多面体（marginal polytope）$\mathcal{M}$——难以刻画；目标里的 $-A^{*}(\mu)$（负熵）没有显式形式。Bethe 近似各换一个替身：可行集换成只要求局部一致的伪边缘集合 $\mathbb{L}(G)$（树结构时两者相等，一般图 $\mathcal{M} \subset \mathbb{L}(G)$）；熵换成树上的显式表达——节点熵之和减去边上互信息之和：
$$H_{\text{Bethe}}(\tau) = \sum_{s \in V} H_s(\tau_s) - \sum_{(s,t) \in E} I_{st}(\tau_{st})$$

最小化 Bethe 自由能的拉格朗日驻点条件，经变量代换 $\lambda = \log(\text{消息})$ 后恰好就是 BP 方程——loopy BP 的不动点正是 Bethe 变分问题的驻点。代价有三：熵只是树形近似、可行域是非凸的外界，所以 BP 不保证收敛、收敛也未必全局最优，$A_{\text{Bethe}}$ 更不保证是 $A$ 的下界。经验上它常常又快又准。

官方讲义的全局图景：平均场 = 非凸内界 + 精确熵形式；信念传播/Bethe = 多面体外界 + 非凸 Bethe 熵近似；Kikuchi 及其变体 = 更紧的外界与更好的熵近似。内与外，是同一变分原理的两个近似方向。
## 随机变分推断：SVI

ELBO 对数据点可加：$\mathcal{L} = \sum_{n=1}^{N} \mathcal{L}_n$。全量坐标上升每轮要扫全部 $N$ 个点——大数据下不可承受。随机变分推断（stochastic variational inference, SVI）把全数据期望换成无偏采样估计：每次只抽一个小批（甚至单个数据点），按子样本算出 ELBO 梯度的无偏估计（对指数族共轭模型可写成自然参数上的自然梯度），再配 Robbins-Monro 递减步长 $\rho_t$（$\sum_t \rho_t = \infty$、$\sum_t \rho_t^2 < \infty$）沿噪声方向爬坡——条件保证收敛到（局部）最优，代价是轨迹带噪。

定位与后续：变分推断给出「把推断当优化」的下界视角，SVI 把这套优化扩到海量与流式数据（官方讲义指定的 Wainwright & Jordan 综述正是它的理论底座）；再往后，把 $q(z;\, \phi(x))$ 换成以 $x$ 为输入的神经网络、对推断做摊销（amortization），就是讲义 9 的 VAE。站内作业 4 的平均场 ELBO 推导是这套流程的纸面预演。
## 总结

本讲的要点：
- 精确推断受树宽度与隐变量数所限（主题模型的配置空间超指数），近似推断是现实出路：变分走优化、MCMC 走采样。
- 变分 = 把关心的量写成优化问题的解；推断问题改写成「在分布族上最大化泛函」。
- Jensen 不等式（$\log \mathbb{E}[X] \ge \mathbb{E}[\log X]$，等号当且仅当 $X$ 常数）给出 $\log p(x)$ 的下界。
- ELBO 分解：$\log p(x) = \mathcal{L} + \mathrm{KL}(q \,\|\, p(z \mid x))$；优化 $q$ 就是压 KL，$q$ 取真后验时界紧；$\mathcal{L} = -F$（自由能）。
- 平均场 $q = \prod_i q_i$：边际查询免积分，代价是相关性被切断、误差不可消除。
- 坐标更新 $q_i \propto \exp(\mathbb{E}_{q_{-i}}[\log p])$，逐因子迭代、ELBO 单调上升；非凸，只到局部最优。算例：2 节点 Ising 收敛到 $m = (0.6884, 0.7409)$，gap $= 0.0138$。
- EM 的 E 步就是隐变量上的（精确）变分推断；E 步不可解时用平均场得变分 EM；EM 单调性是 VI 单调性的推论。
- Loopy BP = 在非凸外界 $\mathbb{L}(G)$ 上最小化 Bethe 自由能，不动点即驻点；平均场是内界方向，BP 是外界方向。
- SVI 用小批量无偏梯度 + Robbins-Monro 步长把 VI 扩到海量数据，是 VAE 摊销推断的直接前身。
## 延伸阅读

- Wainwright & Jordan：《[Graphical Models, Exponential Families, and Variational Inference](https://people.eecs.berkeley.edu/~wainwrig/Papers/WaiJor08_FTML.pdf)》（课程指定综述，Sec. 3–4 是本页变分原理与两种近似的原始出处）。
- Blei, Ng & Jordan：《[Latent Dirichlet Allocation](https://www.cs.columbia.edu/~blei/papers/bleiNG2003.pdf)》（主题模型与变分 EM 的原始论文，官方讲义反复引用）。
- Yedidia, Freeman & Weiss：《[Understanding Belief Propagation and Its Generalizations](https://www.merl.com/publications/docs/TR2001-22.pdf)》（Bethe 近似与 Kikuchi 聚类，官方讲义指定）。
- Hoffman, Blei, Wang & Paisley：《[Stochastic Variational Inference](https://www.cs.columbia.edu/~blei/papers/HoffmanBleiWangPaisley2013-JMLR.pdf)》（SVI 原始论文，JMLR 2013）。
- 官方讲义笔记：[Lecture 11](https://sailinglab.github.io/pgm-spring-2019/notes/lecture-11/) 与 [Lecture 12](https://sailinglab.github.io/pgm-spring-2019/notes/lecture-12/)（英文原文）。
