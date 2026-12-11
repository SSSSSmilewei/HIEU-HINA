# 参数学习与 EM 算法

> 本页整理翻译自 CMU 10-708 官方讲义笔记（Spring 2019 Lecture 5《Parameter Estimation in Fully Observed Bayesian Networks》与 Lecture 6《Learning Partially Observed GM and the EM Algorithm》，© CMU 10-708 课程组与 SAILING Lab，仅限学习交流使用）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。

## 学习问题的分类

本讲正式展开「学习」：给定一批**独立同分布**的样本（随机变量的赋值），找出最合理的贝叶斯网络——DAG 与 CPD 都要学。学节点间的有向边（因果关系）叫**结构学习（structural learning）**；在给定结构下学条件概率叫**参数学习（parameter learning）**。关心的场景分：**完全观测** GM（有向、无向）与**部分观测 / 未观测** GM（有向；无向仍是开放研究问题）。常用估计原理：最大似然估计（MLE）、贝叶斯估计、最大条件似然、最大「间隔」、最大熵。本页讲透其中两条主线：完全观测下的 MLE 与贝叶斯估计，以及部分观测下的 EM。

学习与推断的关系要再强调一次：贝叶斯学派要的是模型的后验分布 $p(M \mid D)$——这本身是个推断问题；存在缺失变量时，求点估计也要先推断来补全缺失数据。**学习以推断为子程序**，这条线索贯穿 EM 全程。作为背景，官方讲义还把更简单的学习场景当作构件块：**单节点 GM** 就是密度估计（伯努利、多项、高斯，见下文指数族一节）；**两节点 GM** 是条件密度估计（线性回归、逻辑回归等广义线性模型 GLM）。结构学习方面：树结构有精确的 Chow-Liu 算法（对互信息加权求最大生成树），而一般图上「每个节点至多 $d$ 个父节点（$d \ge 2$）」的结构学习已被证明 NP 难，实践中多用启发式（节点序贪婪搜索、结构 EM 等）。

## 完全观测贝叶斯网络的 MLE

设图 $G$ 已知且固定（来自专家设计，或结构学习的中间产物），数据是 $N$ 条独立同分布的训练样本 $D = \{x_1, \dots, x_N\}$，每条样本 $\mathbf{x}_n = (x_{n,1}, \dots, x_{n,M})$ 给每个节点一个观测值。「完全观测」= 没有缺失值、没有隐变量。要估计的是每个节点的 CPD 参数 $\theta_i$。

### 似然的逐 CPD 分解

完全观测时似然可以彻底拆开。若假设各 CPD 的参数满足**全局参数独立（global parameter independence）**$p(\theta_m \mid G) = \prod_{i=1}^M p(\theta_i \mid G)$，且每个节点内部各父配置下的参数满足**局部参数独立（local parameter independence）**，则由 BN 的因子分解直接得到对数似然的分解：

$$\ell(\theta, D) = \log p(D \mid \theta) = \sum_i \left( \sum_n \log p(x_{n,i} \mid \mathbf{x}_{n,\pi_i}, \theta_i) \right)$$

每个求和项只含一个节点的参数 $\theta_i$，于是**最大化可以逐节点独立完成**：学一个大 BN 等价于学许多个「节点 + 其父节点」的小 BN（链式例：$p(\mathbf{x} \mid \theta) = p(x_1 \mid \theta_1)\, p(x_2 \mid x_1, \theta_2)\, p(x_3 \mid x_1, \theta_3)\, p(x_4 \mid x_2, x_3, \theta_4)$ 就是四个独立的小模型），每个小模型只用自己的局部数据。这是完全观测学习的第一大红利。

### 数值算例：计数即估计

两节点 BN $X \to Y$（全二值），10 条完全观测样本的联合计数 $n(x, y)$ 如下：

| $x$ | $y$ | 计数 |
| --- | --- | --- |
| 1 | 1 | 4 |
| 1 | 0 | 2 |
| 0 | 1 | 1 |
| 0 | 0 | 3 |

根节点参数与 $Y$ 的 CPD 可以分别估计：$\hat P(X{=}1) = 6/10 = 0.6$；$\hat P(Y{=}1 \mid X{=}1) = 4/6 = 2/3 \approx 0.667$；$\hat P(Y{=}1 \mid X{=}0) = 1/4 = 0.25$（Python 实算）。多项 CPD 的 MLE 就是归一化计数，这不是巧合而是约束优化的必然结论：对计数 $n_k$（$N = \sum_k n_k$），对数似然 $\ell(\theta) = \sum_k n_k \log \theta_k$ 带约束 $\sum_k \theta_k = 1$，拉格朗日函数为

$$\ell^- = \sum_k n_k \log \theta_k + \lambda\left(1 - \sum_k \theta_k\right)$$

对 $\theta_k$ 求导置零得 $n_k / \theta_k = \lambda$，即 $\theta_k = n_k / \lambda$；代回约束得 $\lambda = \sum_k n_k = N$，故 $\hat\theta_k = n_k / N$。**把似然拆到每个 CPD、再把每个 CPD 化成归一化计数——完全观测 BN 的 MLE 连优化器都不用，数一遍表即可。**

### HMM 的监督式 MLE 与零概率问题

完全观测的 HMM（隐状态序列也看得见）参数同样是计数：$a_{ij}^{ML} = \#(\text{从 } i \text{ 转移到 } j) / \#(\text{从 } i \text{ 转移到任意状态})$，$b_{ik}^{ML} = \#(\text{状态 } i \text{ 发射 } k) / \#(\text{状态 } i \text{ 发射任意观测})$；连续观测则按高斯用相应的学习规则。这组参数让训练数据的似然最大，测试时直觉上也应接近真实——MLE 在现实中往往表现不错。**但致命弱点是：训练数据里没出现过的模式会拿到零概率。**官方讲义的赌场例子：训练集中没有任何「公平骰子状态下掷出 4」的样本，于是 $b_{F,4} = 0$——而我们都知道这不真。零概率是「无穷错误」：一旦测试数据命中该模式，模型对它的似然为零，真实分布到模型之间的交叉熵无穷大。这也是过拟合的极端形态：训练集拟合得太死，泛化直接崩掉。标准补救是「伪计数」，见下文。

## 指数族与充分统计量

为什么「计数」就足以支撑全部估计？因为常见的分布都是**指数族（exponential family）**：

$$p_X(x \mid \eta) = h(x) \exp\{\eta^T T(x) - A(\eta)\} = \frac{1}{Z(\eta)} h(x) \exp\{\eta^T T(x)\}$$

其中 $T(x)$ 是**充分统计量（sufficient statistic）**，$A(\eta) = \log Z(\eta)$ 是对数归一化子。伯努利、多项、高斯、泊松、伽马都属于这一族。两条关键性质：

**矩生成性质**：$\partial A(\eta) / \partial \eta$ 给出均值、$\partial^2 A(\eta) / \partial \eta^2$ 给出方差（$T$ 为堆叠向量时取相应偏导）。由二阶导 = 方差 > 0 知 $A$ 凸，矩参数 $\mu$ 与自然参数 $\eta$ 经 $\partial A / \partial \eta = \mu$ 一一对应、可互相反解（$\eta = \psi(\mu)$）——同一分布既可用自然参数也可用矩参数参数化。**MLE = 矩匹配**：对 i.i.d. 数据，

$$\ell(\eta; D) = \sum_n \log h(x_n) + \eta^T \sum_n T(x_n) - N A(\eta)$$

对 $\eta$ 求导置零：

$$\frac{\partial A(\eta)}{\partial \eta} = \frac{1}{N} \sum_n T(x_n)$$

即**让模型充分统计量的期望等于其样本均值，再反解出参数**。多项分布的 $T(x)$ 是 one-hot 计数向量，所以 MLE 是频率；高斯的 $T(x) = (x, xx^T)$，所以样本均值与散布矩阵就是全部所需。**充分性**（Neyman 因子化定理）：$T(x)$ 对 $\theta$ 充分当且仅当 $p(x \mid \theta) = g(T(x), \theta)\, h(x)$ 可分解；此时数据中关于 $\theta$ 的信息全部浓缩在 $T(x)$ 里——贝叶斯视角 $p(\theta \mid T(x), x) = p(\theta \mid T(x))$，频率派视角 $p(x \mid T(x), \theta) = p(x \mid T(x))$。估计所需的统计量一旦凑齐，原始数据即可丢弃；这也解释了后文 EM 为什么只需要「期望充分统计量」。

## 狄利克雷先验与贝叶斯估计

### 狄利克雷后验与后验均值

多项参数 $\theta$ 的共轭先验是**狄利克雷（Dirichlet）**分布：

$$P(\theta) = C(\alpha) \prod_k \theta_k^{\alpha_k - 1}$$

观测到计数 $\mathbf{n}$ 后，后验仍是狄利克雷：$P(\theta \mid x_1, \dots, x_N) \propto \prod_k \theta_k^{\alpha_k + n_k - 1}$，参数从 $\alpha$ 更新为 $\alpha + \mathbf{n}$——**序列贝叶斯更新**就是「把新批样本的计数直接加进指数」。后验均值为

$$\theta_k = \frac{n_k + \alpha_k}{N + |\alpha|}, \qquad |\alpha| = \sum_k \alpha_k$$

数值例：观测 12 个样本、类别计数 $\mathbf{n} = (3, 2, 7)$，取对称先验 $\alpha = (1, 1, 1)$，后验均值 $\theta = (4, 3, 8) / 15 = (0.267, 0.2, 0.533)$（Python 实算）。若改取后验**众数**（MAP 估计），则是 $\theta_k \propto n_k + \alpha_k - 1$。连续情形同理：已知 $\sigma$ 时 $\mu$ 的共轭先验是正态，后验均值是样本均值与先验均值的凸组合（权重由精度 $N/\sigma^2$ 与 $1/\tau^2$ 决定）、后验精度是先验精度加上每个样本贡献的 $1/\sigma^2$；$(\mu, \sigma^2)$ 联合估计用 Normal-Inverse-Gamma 共轭先验（多元情形用 Normal-Inverse-Wishart）。条件高斯模型（类别标签 + 类条件高斯）里，$\pi_k$ 的贝叶斯估计也是同一形式 $\pi_{k, \text{Bayes}} = (n_k + a_k) / (N + |a|_1)$。

### 伪计数与平滑

零概率问题的标准解法：给所有情形加**伪计数（pseudocounts）**——虚构的「幻觉计数」，让从未见过的情形也分到一点概率，测试时不再出现零。加多少等价于注入多少「信念」：若训练总频次是 100 而给某个情形加 10000 个计数，等于宣称「我坚信它会发生」，会把该情形推到极高的概率；若每个情形只加 1，常见情形的概率只是稍降、**排序不变**（MLE 的分母同加一个数），匀出的小概率正好分给没见过的情形。**加伪计数 = 以带「参数强度」的狄利克雷先验做贝叶斯估计**，把 MLE 平滑成后验均值。数值例（接上节数据）：$X \to Y$ 计数同前，取拉普拉斯伪计数 $\alpha = 1$：$\hat P(Y{=}1 \mid X{=}1) = (4+1)/(6+2) = 5/8 = 0.625$，$\hat P(Y{=}1 \mid X{=}0) = (1+1)/(4+2) = 1/3 \approx 0.333$，$\hat P(X{=}1) = (6+1)/(10+2) = 7/12 \approx 0.583$（Python 实算）。狄利克雷先验的局限：它只能把「偏好」压在全部坐标或单个坐标上，无法同时强调某两个坐标（不同 $\alpha$ 形态的直观图见官方讲义）；想要带协方差结构的先验可用**逻辑正态（logistic normal）先验**——优点是有协方差结构，缺点是与多项似然不再共轭。

## 部分观测的困难

许多重要模型含**隐变量（latent / hidden / unobserved variable）**。设隐的三个理由（官方讲义）：其一，**抽象或虚构的量**——为简化数据生成过程而设，如语音识别的音素、混合模型的成分标签；其二，**真实存在但难以或不可能测量**的量——恒星温度、疾病病因、演化祖先；其三，**漏测**的量——传感器故障导致缺样本。离散隐变量用来把数据**聚类 / 划分**成子群；连续隐变量（因子）用来**降维**（因子分析等）。典型部分观测模型：语音识别的 HMM（观测是带噪语音，音素序列隐）、生物演化的贝叶斯网络（祖先物种已不可测）、高斯混合模型（成分标签隐）。

完全观测时，对数似然按 CPD 拆成局部项，比如 $\ell_c(\theta; x, z) = \log p(x, z \mid \theta) = \log p(z \mid \theta_z) + \log p(x \mid z, \theta_x)$。一旦 $z$ 不可见，似然必须把 $z$ 边缘化：

$$\ell(\theta; x) = \log p(x \mid \theta) = \log \sum_z p(x, z \mid \theta) = \log \sum_z p(z \mid \theta_z)\, p(x \mid z, \theta_x)$$

**对数套住了求和**，三条好性质同时失去：不再可分解（所有参数经边缘化耦合在一起）、一般不再有闭式解、不再单峰（多峰，收敛到哪个峰由初值决定）。部分观测 GM 的学习由此「实质性地更难」——这正是引入 EM 的动因。

## EM 算法：期望-最大化两步

**期望-最大化（Expectation-Maximization, EM）算法**处理隐变量模型的思路：把难题拆成两件容易的事交替做——

1. **E 步（Expectation step）**：用当前参数 $\theta^{(t)}$ 与观测 $x$ 推断隐变量的后验 $p(z \mid x, \theta^{(t)})$，算出隐变量充分统计量的期望——例如混合模型里样本属于各成分的期望计数，即「责任」$\tau_n^{k(t)}$；
2. **M 步（Maximization step）**：把这些期望当成「补全了的数据」，像完全观测的 MLE 一样，最大化**期望完全对数似然**来更新参数。

对照三个对数似然的定义：**完全对数似然**是 $x, z$ 都可见时的 $\ell_c(\theta; x, z) = \log p(x, z \mid \theta)$，可分解、可独立优化；**不完全对数似然**是真实目标 $\ell(\theta; x) = \log \sum_z p(x, z \mid \theta)$；对任意分布 $q(z \mid x)$ 定义**期望完全对数似然**：

$$\langle \ell_c(\theta; x, z) \rangle_q = \sum_z q(z \mid x, \theta)\, \log p(x, z \mid \theta) = \mathbb{E}_{q(z \mid x, \theta)}[\log p(x, z \mid \theta)]$$

EM 就是反复执行：

$$q^{(t+1)} = \arg\max_q F(q, \theta^{(t)}), \qquad \theta^{(t+1)} = \arg\max_\theta \langle \ell_c(\theta) \rangle_{q^{(t+1)}}$$

它与完全观测的 MLE **同构**，唯一的区别是把硬计数换成期望计数——一般表述里，是把缺失变量替换成其**期望充分统计量**。E 步「补全」、M 步「再估计」，来回交替直到收敛。

## ELBO 视角：EM 是自由能上的坐标上升

为什么交替优化 E、M 两步就能爬似然？因为 EM 实际在对似然的一个下界做**坐标上升**。对任意 $q(z \mid x)$，用重要性采样的改写与 Jensen 不等式（$\log \mathbb{E}[x] \ge \mathbb{E}[\log x]$）：

$$\begin{aligned}
\ell(\theta; x) &= \log \sum_z \frac{q(z \mid x)}{q(z \mid x)}\, p(x, z \mid \theta) \\
&= \log \sum_z q(z \mid x)\, \frac{p(x, z \mid \theta)}{q(z \mid x)} \\
&\ge \sum_z q(z \mid x) \log \frac{p(x, z \mid \theta)}{q(z \mid x)} \\
&= \underbrace{\mathbb{E}_q[\log p(x, z \mid \theta)]}_{\langle \ell_c \rangle_q} + \underbrace{\mathbb{E}_q[-\log q(z \mid x)]}_{H_q}
\end{aligned}$$

右侧整体定义为**自由能（free energy）** $F(q, \theta) = \langle \ell_c(\theta; x, z) \rangle_q + H_q \le \ell(\theta; x)$，是似然的下界（**ELBO**：证据下界）。EM 是对 $F$ 做 MM 式的两步坐标上升：

- **E 步**：固定 $\theta$，$q^{(t+1)} = \arg\max_q F(q, \theta^{(t)})$。最优解恰是后验 $q(z \mid x) = p(z \mid x, \theta^{(t)})$——代回验证：由贝叶斯法则 $p(x, z \mid \theta^{(t)}) = p(x \mid \theta^{(t)})\, p(z \mid x, \theta^{(t)})$，

$$F(p(z \mid x, \theta^{(t)}), \theta^{(t)}) = \sum_z p(z \mid x, \theta^{(t)}) \log \frac{p(x \mid \theta^{(t)})\, p(z \mid x, \theta^{(t)})}{p(z \mid x, \theta^{(t)})} = \sum_z p(z \mid x, \theta^{(t)}) \log p(x \mid \theta^{(t)}) = \ell(\theta^{(t)}; x)$$

此时**下界取等、收紧贴住似然**。

- **M 步**：固定 $q$，$\theta^{(t+1)} = \arg\max_\theta F(q^{(t+1)}, \theta) = \arg\max_\theta \langle \ell_c(\theta) \rangle_{q^{(t+1)}}$——熵项 $H_q$ 不含 $\theta$，优化时只需管第一项。

于是每轮结束都有 $\ell(\theta^{(t+1)}; x) \ge F(q^{(t+1)}, \theta^{(t+1)}) \ge F(q^{(t+1)}, \theta^{(t)}) = \ell(\theta^{(t)}; x)$：**EM 的每轮迭代保证不降低似然**（单调收敛性，证明到此）。E 步「收紧下界」、M 步「顶着下界爬」，这就是「EM 是 ELBO 上坐标上升」的全部含义。当真实后验难以计算时，换一个易于优化的 $q$ 族继续爬 ELBO——这就是讲义 7 变分推断的入口。

## 高斯混合模型的 EM 完整推导

### 模型与完全观测的解

**高斯混合模型（GMM）**：设数据 $x_n \in \mathbb{R}^D$（$n = 1, \dots, N$）由 $K$ 个高斯成分生成；引入隐指示变量 $z_n \in \{1, \dots, K\}$（one-hot 向量 $z_n^k$）：

$$p(z_n) = \prod_k \pi_k^{z_n^k}, \qquad p(x_n \mid z_n^k = 1) = \mathcal{N}(x_n \mid \mu_k, \Sigma_k), \qquad p(x_n) = \sum_{k=1}^K \pi_k\, \mathcal{N}(x_n \mid \mu_k, \Sigma_k)$$

其中混合比例 $0 \le \pi_k \le 1$、$\sum_k \pi_k = 1$。若成分标签**完全可见**（完全观测 GMM），完全对数似然按样本与成分彻底拆开，每个参数可独立解出：$\hat\pi_k = \frac{1}{N} \sum_n z_n^k = n_k / N$（第 $k$ 类样本占比）；$\hat\mu_k = \frac{\sum_n z_n^k x_n}{\sum_n z_n^k}$（第 $k$ 类样本均值）；协方差同理。正是第 2 节条件高斯 MLE 的翻版。

### E 步：责任 γ

$z$ 不可见时，对当前的 $(\pi^{(t)}, \mu^{(t)}, \Sigma^{(t)})$ 做 E 步：算第 $n$ 个样本属于第 $k$ 个成分的后验，称**责任（responsibility）**：

$$\tau_n^{k(t)} = \langle z_n^k \rangle = p(z_n^k = 1 \mid x_n, \theta^{(t)}) = \frac{\pi_k^{(t)}\, \mathcal{N}(x_n \mid \mu_k^{(t)}, \Sigma_k^{(t)})}{\sum_{i=1}^K \pi_i^{(t)}\, \mathcal{N}(x_n \mid \mu_i^{(t)}, \Sigma_i^{(t)})}$$

它来自期望完全对数似然（把完全对数似然里的 $z$ 换成其后验期望）：

$$\langle \ell_c(\theta) \rangle = \sum_n \sum_k \tau_n^{k(t)} \log \pi_k - \frac{1}{2} \sum_n \sum_k \tau_n^{k(t)} \left( (x_n - \mu_k)^T \Sigma_k^{-1} (x_n - \mu_k) + \log |\Sigma_k| + C \right)$$

### M 步：π、μ、Σ 的更新公式

对 $\langle \ell_c \rangle$ 分别求导置零（$\pi$ 带约束 $\sum_k \pi_k = 1$，用拉格朗日乘子，推导与第 2 节完全同型），得三组更新公式：

$$\pi_k^{(t+1)} = \frac{1}{N} \sum_n \tau_n^{k(t)} = \frac{\langle n_k \rangle}{N}, \qquad \mu_k^{(t+1)} = \frac{\sum_n \tau_n^{k(t)} x_n}{\sum_n \tau_n^{k(t)}}, \qquad \Sigma_k^{(t+1)} = \frac{\sum_n \tau_n^{k(t)} (x_n - \mu_k^{(t+1)})(x_n - \mu_k^{(t+1)})^T}{\sum_n \tau_n^{k(t)}}$$

记 $N_k = \sum_n \tau_n^{k(t)}$（第 $k$ 成分的期望样本量）：$\pi_k$ 是责任的均值；$\mu_k$ 是按责任加权的样本均值（求导 $\sum_n \tau_n^k \Sigma_k^{-1}(x_n - \mu_k) = 0$ 即得）；$\Sigma_k$ 是按责任加权的、对新均数的加权平均散布。**三组更新与完全观测 MLE 逐字同构，硬计数 $z_n^k$ 换成软计数 $\tau_n^{k}$——这就是「EM 与 MLE 同构」的具体含义。**

### 数值算例：一轮完整的 EM

一维两成分 GMM，数据 $x = \{0, 1, 5, 6\}$（$N = 4$），初始 $\pi = (0.5, 0.5)$、$\mu = (0, 4)$、$\sigma^2 = (1, 1)$（本节所有数字均经 Python 实算）。

E 步：等先验、等方差时，两个高斯密度的公因子相消，责任可写成 sigmoid 形式：

$$\tau_n^1 = \frac{1}{1 + \exp\left(-\frac{(x_n - \mu_1)^2 - (x_n - \mu_2)^2}{2 \sigma^2}\right)}$$

逐样本计算：

| $x_n$ | $\tau_n^1$ | $\tau_n^2$ |
| --- | --- | --- |
| 0 | 0.999665 | 0.000335 |
| 1 | 0.982014 | 0.017986 |
| 5 | 0.000006 | 0.999994 |
| 6 | 0.000000 | 1.000000 |

（$x_n = 6$ 的 $\tau^1$ 约为 $1.1 \times 10^{-7}$，表中按 6 位小数记 0.000000。）

M 步：期望样本量 $N_1 = 1.981685$、$N_2 = 2.018315$，按更新公式得

$$\pi^{(1)} = (0.495421, \ 0.504579), \qquad \mu^{(1)} = (0.495561, \ 5.458986), \qquad \sigma^{2(1)} = (0.250044, \ 0.431532)$$

数据对数似然从 $\ell^{(0)} = -9.429851$ 升到 $\ell^{(1)} = -5.805111$——每轮不降似然，实算验证。继续迭代，参数收敛到 $\pi = (0.5, 0.5)$、$\mu = (0.5, 5.5)$、$\sigma^2 = (0.25, 0.25)$：把 $\{0, 1\}$ 与 $\{5, 6\}$ 各归一类，每类内方差 $0.25$，符合直觉。

### 与 K-Means 的关系

GMM 的 EM 是 K-Means 的「软化版」。K-Means 的目标 $J = \sum_n \sum_k r_{nk} \| x_n - \mu_k \|^2$（$r_{nk} \in \{0, 1\}$ 硬分配），同样非凸、同样交替优化：「E 步」固定 $\mu_k$ 取硬分配 $r_{nk} = \mathbb{1}[k = \arg\min_j \| x_n - \mu_j \|^2]$；「M 步」固定 $r$ 解 $\partial J / \partial \mu_k = 2 \sum_n r_{nk} (x_n - \mu_k) = 0$，得 $\mu_k = \frac{\sum_n r_{nk} x_n}{\sum_n r_{nk}}$。每轮 $J$ 单调下降、算法保证收敛（未必全局最优）。GMM 的 EM 把 0/1 硬责任换成 $[0, 1]$ 的后验软责任——「软分配」。

## EM 的性质与变体

**优点**（官方讲义）：无需学习率 / 步长；E、M 两步常可有解析解；自动满足参数约束（如 $\sum_k \pi_k = 1$，离散与连续优化可分开）；低维时非常快；每轮保证不降似然。

**缺点**：会陷入局部最优——两个子问题各自凸，不保证交替求解到达全局最优；接近收敛时可能比共轭梯度法慢（每轮两个子问题都从头解，不继承上一轮的解）；E 步的推断本身可能代价高；本质仍是 ML / MAP 方法。**变体**：**部分隐变量**——部分样本带标签、部分缺失，E 步只补缺的，M 步在完整数据加期望数据上优化；**稀疏 EM**——责任近似为零的样本不再重算，维护活跃集定期刷新；**广义（不完整）EM**——M 步难以精确求解时，做一个「至少改善一点」的不精确 M 步（如梯度步），单调性依然保持。HMM 的 EM 就是 Baum-Welch 算法（E 步用前向-后向），见下一讲义页；混合专家（mixture of experts）把 EM 用于条件模型 $p(y \mid x)$ 也是同一配方。

## 总结

- 学习问题分**结构 / 参数**、**完全 / 部分观测**两个正交维度；估计原理有 MLE、贝叶斯、最大条件似然、最大间隔、最大熵；学习以推断为子程序。
- 完全观测 BN + 参数全局 / 局部独立 $\Rightarrow$ 对数似然逐 CPD 分解 $\Rightarrow$ 每个 CPD 独立做 MLE；多项 CPD 的 MLE 是归一化计数（拉格朗日推导）；HMM 监督式 MLE 同理，但没见过的模式拿零概率——「无穷错误」，需要平滑。
- 指数族：$p = h \exp\{\eta^T T(x) - A(\eta)\}$；MLE = 充分统计量矩匹配；Neyman 因子化给出充分性——统计量之外的数据可丢，EM 只需要期望充分统计量。
- 狄利克雷共轭先验：后验 $\mathrm{Dir}(\alpha + \mathbf{n})$、后验均值 $(n_k + \alpha_k)/(N + |\alpha|)$；伪计数 = 平滑 = 带先验强度的贝叶斯估计。
- 部分观测：$\log \sum_z$ 把参数耦合起来——不可分解、无闭式、多峰；学习实质性地更难。
- EM：E 步算隐变量后验 / 期望充分统计量，M 步按完全观测 MLE 更新；自由能 $F(q, \theta) = \langle \ell_c \rangle_q + H_q$ 是似然下界，E 步把它收紧到取等、M 步顶着下界爬——坐标上升，每轮似然单调不降。
- GMM：E 步责任 $\tau$，M 步 $\pi_k = N_k/N$ 与 $\mu_k$、$\Sigma_k$ 的加权更新；与完全观测 MLE 同构（硬计数换软计数）；K-Means 是其硬分配极限。

## 延伸阅读

- Jordan《An Introduction to Probabilistic Graphical Models》第 11 章：隐变量学习与 EM（官方讲义指定）。
- Koller & Friedman《Probabilistic Graphical Models》第 19.1–19.4 节：部分观测学习与 EM。
- Borman《The EM Algorithm》（短教程）；Neal & Hinton《A View of the EM Algorithm》：EM 变体与 $F$ 函数视角。
- 站内作业 3「HMM 前向-后向、Viterbi 与高斯混合 EM」：把本页的 EM 落成可运行的代码。
