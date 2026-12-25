# 贝叶斯网络与 d-分离

> 本页整理翻译自 CMU 10-708 官方讲义笔记（Spring 2019 Lecture 2《Bayesian Networks》，© CMU 10-708 课程组与 SAILING Lab，仅限学习交流使用）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。

## 为什么需要贝叶斯网络

第 1 讲把图模型拆成「表示、推断、学习」三个问题；本讲把「表示」做实：表示一组随机变量的联合分布在计算上非常昂贵，因此需要把联合分布紧凑表示的方法论。贝叶斯网络（Bayesian network）用有向无环图（DAG）一箭双雕：哪些联合分布可以沿图因子化；从图结构能读出哪些条件独立（conditional independence）假设。本讲先建立「链式法则沿父节点截断」的因子分解，再给出从图读独立的系统判据——d-分离（d-separation），最后用等价定理把两者缝合起来。
全课通用的记号约定如下（官方笔记照录）：

- 变量：大写英文字母，下标表示维度 $(i, j, k)$，上标表示索引，如 $V_{i, j}^{j}$；
- 变量的取值：小写字母表示某随机变量的一个观测值，如 $v_{i, j}^{j}$；
- 随机变量：带随机性的变量，取值随观测不同而变化；
- 随机向量：加粗大写字母，元素为随机变量（$1 \times n$ 维）；
- 随机矩阵：加粗大写字母，元素为随机变量（$n \times m$ 维）；
- 参数：希腊字母，本身也可视为随机变量。

贝叶斯网络是一个有向图，节点表示随机变量、边表示一个变量对另一个变量的直接影响（directed influence）。它是一种数据结构：为「紧凑地、以因子化方式表示联合分布」提供骨架；为「一组条件独立假设」提供紧凑表示；还可以把图读成自然界执行的生成式采样过程（generative sampling process）——每个变量的取值由一个只依赖其父节点的分布选出，换言之，每个变量都是其父节点的随机函数。
先用最小的例子体会「独立性换参数」。设 $X_1, \dots, X_n$ 各记录一次独立的掷硬币。标准参数化直接存联合分布：$P(X_1 = x_1, \dots, X_n = x_n) = P(X_1 = x_1) \cdots P(X_n = x_n)$，每个 $x_i$ 有两种取值，全表共 $2^n$ 项（由于概率和为 1，独立参数为 $2^n - 1$ 个）；紧凑参数化只需为每次掷硬币存一个正面概率 $\theta_i$，共 $n$ 个参数。$n = 10$ 时就是 1023 对 10——这是「用结构换参数量」的第一课，也是第 1 讲细胞通路例子（8 变量 18 个参数对全表 255 个）的一般版本。
朴素贝叶斯（naive Bayes）把条件概率也用上：实例由类变量 $C \in \{c^1, \dots, c^k\}$（给特征的取值提供先验）与观测特征 $X_1, \dots, X_n$ 组成，模型作强「朴素」条件独立假设 $P(x_i \mid C, x_1, \dots, x_n) = P(x_i \mid C)$——给定类之后特征相互条件独立。于是联合分布分解为：

$$P(C, X_1, \dots, X_n) = P(C) \prod_i P(X_i \mid C)$$

贝叶斯网络是朴素贝叶斯的推广：节点仍是随机变量、边仍承载条件概率语句，但不再强迫「给定类后特征独立」，任何与因果序一致的拓扑都允许——表示力的扩展换来对建模假设的精确控制。

## 作弊赌场：贝叶斯网络的生成式视角

官方笔记用「作弊赌场」的故事演示「图 = 生成过程」。设 $\mathbf{x} = (x_1, \dots, x_T)$ 是骰子观测序列，$x_t \in \{1, \dots, 6\}$；$\mathbf{y} = (y_1, \dots, y_T)$ 记录每次掷骰用的是公平骰还是灌铅骰，$y_t \in \{0, 1\}$。灌铅骰的面分布如下：

| $p(x=1)$ | $p(x=2)$ | $p(x=3)$ | $p(x=4)$ | $p(x=5)$ | $p(x=6)$ |
| --- | --- | --- | --- | --- | --- |
| 0.1 | 0.1 | 0.1 | 0.1 | 0.1 | 0.5 |

关于这个模型可以问三类问题：

- 评估（evaluation）：给定赌场模型，观测序列的似然是多少？
- 解码（decoding）：序列的哪一段出自公平骰、哪一段出自灌铅骰？
- 学习（learning）：灌铅骰有多「灌」？玩家多频繁地从公平骰切到灌铅骰、再切回来？

建模这个问题的自然方式是隐马尔可夫模型（hidden Markov model，HMM）：$x_t$ 是观测变量、$y_t$ 是隐变量；图上 $y$ 排成一条链，每个 $x_t$ 挂在对应的 $y_t$ 之下。隐变量链共享马尔可夫性质（Markov property）：给定现在，过去与未来条件独立——

$$y_{t-1} \perp \{y_{t+1}, \dots, y_T\} \mid y_t$$

这条性质也显式写在图的拓扑里。沿图因子化，联合似然写成

$$
\begin{aligned}
p(\mathbf{x}, \mathbf{y}) &= p(y_1) \prod_{t=1}^{T} p(x_t \mid y_t) \prod_{t=2}^{T} p(y_t \mid y_{t-1}) \\
&= p(y_1)\, p(x_1 \mid y_1)\, p(y_2 \mid y_1)\, p(x_2 \mid y_2) \cdots p(y_T \mid y_{T-1})\, p(x_T \mid y_T) \\
&= p(y_1, \dots, y_T)\; p(x_1, \dots, x_T \mid y_1, \dots, y_T)
\end{aligned}
$$

由此可算两类量：

- 边缘似然：$p(\mathbf{x}) = \sum_{y_1} \cdots \sum_{y_T} p(\mathbf{x}, \mathbf{y})$；
- 隐状态后验：$p(\mathbf{y} \mid \mathbf{x}) = p(\mathbf{x}, \mathbf{y}) / p(\mathbf{x})$。

这就是生成式故事的样板：按拓扑序，每个节点用「给定父节点」的条件分布采样，整条序列的联合似然自动成为局部因子的乘积。评估对应推断（讲义 4 的前向-后向算法）、解码对应 Viterbi（讲义 6）、参数估计对应 EM（讲义 5）——赌场故事会一路陪到期中。

## 因子分解定理

正式陈述：记 $Pa_{X_i}$ 为第 $i$ 个节点的父节点集，$NonDescendants_{X_i}$ 为图中 $X_i$ 的非后代节点集。贝叶斯网络结构 $\mathcal{G}$ 是节点为 $X_1, \dots, X_n$ 的有向无环图，它编码如下局部条件独立假设（local independencies）$I_{\ell}(\mathcal{G})$：每个节点给定其父节点后，与非后代节点条件独立——

$$I_{\ell}(\mathcal{G}) : \{X_i \perp NonDescendants_{X_i} \mid Pa_{X_i} : \forall i\}$$

把链式法则逐项用局部独立性截断：联合分布里 $X_i$ 的条件部分只保留其父节点。对第 1 讲开场的八节点信号通路图（$X_1$、$X_2$ 为根；$X_3 \mid X_1$、$X_4 \mid X_2$、$X_5 \mid X_2$、$X_7 \mid X_6$、$X_6 \mid X_3, X_4$、$X_8 \mid X_5, X_6$）：

$$
\begin{aligned}
P(X_1, \dots, X_8) &= \prod_{i=1}^{8} P(X_i \mid Pa_{X_i}) \\
&= P(X_1) P(X_2) P(X_3 \mid X_1) P(X_4 \mid X_2) P(X_5 \mid X_2) P(X_6 \mid X_3, X_4) P(X_7 \mid X_6) P(X_8 \mid X_5, X_6)
\end{aligned}
$$

任何图模型的规格（specification）都由两部分组成：定性的拓扑（变量之间怎么连）与定量的数值（每个条件分布的参数）。定性假设的来源包括：

- 对因果关系的先验知识；
- 对模块化关系的先验知识；
- 专家评估；
- 从数据中学习；
- 单纯偏好某种架构（例如分层图）。

定量部分：离散变量用条件概率表（conditional probability table，CPT）；连续变量用条件概率密度（CPD），例如高斯 $P(X \mid \mathbf{u}) = \mathcal{N}(X;\, \mu(\mathbf{u}), \sigma^2)$。参数量由结构决定：若每个节点至多 $k$ 个父节点、且所有变量最多取 $r$ 个值，则该节点的 CPT 至多 $r^k$ 行、每行 $r - 1$ 个自由参数——参数量随 $k$ 指数增长，而与变量总数无关。八节点通路图合计 18 个参数，对完整联合表的 $2^8 - 1 = 255$ 个；变量越多，节省越指数化。

## 三种局部结构：条件独立的基本单元

共同父节点（common parent，也称共同原因 common cause）：$A \leftarrow B \rightarrow C$，$B$ 同时是 $A$ 与 $C$ 的父节点。固定 $B$ 就把 $A$、$C$「解耦」——「给定基因 $B$ 的水平，基因 $A$ 与 $C$ 的水平独立」，即 $A \perp C \mid B \Rightarrow P(A, C \mid B) = P(A \mid B) P(C \mid B)$。证明只要两行：

$$
\begin{aligned}
P(A, B, C) &= P(B) \, P(A \mid B) \, P(C \mid B) \\
P(A, C \mid B) &= P(A, B, C) / P(B) = P(A \mid B) \, P(C \mid B)
\end{aligned}
$$

链式（cascade，也称因果径 causal trail / 证据径 evidential trail）：$A \rightarrow B \rightarrow C$，或反向的证据链 $A \leftarrow B \leftarrow C$。知道 $B$ 之后，$A$ 对 $C$ 不再有额外的预测价值——「给定基因 $B$ 的水平，基因 $A$ 的水平不再帮助预测基因 $C$ 的水平」。它与共同父节点行为一致：观察中间变量即阻断影响沿径流动。
V 结构（V-structure，也称共同效果 common effect）：$A \rightarrow C \leftarrow B$，箭头汇聚，行为与前两者相反。观察 $C$ 反而把 $A$、$B$「耦合」起来：$P(A, B) = P(A) P(B)$，但 $P(A, B \mid C)$ 不能再分解成两个条件分布的乘积。
课堂例子：闹钟慢了（事件 $A$）与堵车（事件 $B$）本是独立事件，都可能让我上课迟到（事件 $C$）；一旦知道我迟到，两个原因就被耦合——如果已经确认闹钟慢了，堵车对迟到的「解释力」就被分走。用官方笔记的话说，$A$ 可以把 $B$ 「解释掉」（explain away）：$A$ 与 $C$ 相关时，$B$ 也与 $C$ 相关的几率会下降。

## I-map、D-map 与 P-map

把「分布」与「图」的接口形式化。设 $P$ 是 $\mathcal{X}$ 上的分布，定义 $I(P)$ 为 $P$ 中成立的全部形如 $(X \perp Y \mid Z)$ 的独立断言集。

- I-map（independence map）：设 $\mathcal{K}$ 是任一携带独立集 $I(\mathcal{K})$ 的图对象。若 $I(\mathcal{K}) \subseteq I$，称 $\mathcal{K}$ 是独立集 $I$ 的 I-map；取 $I = I(P)$ 时简称 $\mathcal{K}$ 是 $P$ 的 I-map。
- I-map 的含义：$\mathcal{G}$ 作为 $P$ 的 I-map，不会就独立性误导我们——$\mathcal{G}$ 断言的每条独立必须在 $P$ 中成立；反过来，$P$ 可以有 $\mathcal{G}$ 未反映的额外独立。

课堂练习：对两个分布从三张候选图里找 I-map。候选图：图 1 是两个互不相连的点 $X$、$Y$；图 2 是 $X \rightarrow Y$；图 3 是 $X \leftarrow Y$。分布 $P_1$ 的联合表：

| $X \setminus Y$ | $Y = y_1$ | $Y = y_2$ |
| --- | --- | --- |
| $X = x_1$ | 0.48 | 0.12 |
| $X = x_2$ | 0.32 | 0.08 |

检验：$P(X = x_1) = 0.6$、$P(Y = y_1) = 0.8$，而 $P(X = x_1, Y = y_1) = 0.48 = 0.6 \times 0.8$，逐格验证全部相等，故 $I(P_1) = \{X \perp Y\}$。图 1 断言的恰好就是 $X \perp Y$，是 $P_1$ 的 I-map；图 2、图 3 不编码任何独立（空集是任何独立集的子集），同样是 I-map。三张图都是 I-map，图 1 是其中最小的一个——而且 $I(\text{图 1}) = I(P_1)$，图 1 同时也是 $P_1$ 的完美图（P-map，见本节末）。
分布 $P_2$ 的联合表：

| $X \setminus Y$ | $Y = y_1$ | $Y = y_2$ |
| --- | --- | --- |
| $X = x_1$ | 0.26 | 0.34 |
| $X = x_2$ | 0.14 | 0.26 |

四个格子无一等于边缘乘积（如 $0.6 \times 0.4 = 0.24 \ne 0.26$），故 $I(P_2) = \emptyset$。此时只有不断言任何独立的图 2、图 3 是 I-map；图 1 断言的 $X \perp Y$ 在 $P_2$ 中不成立，不是 I-map——但它反而是 $P_2$ 的 D-map（见下）。两个变量的世界里 I-map 判据就是「查表」；变量一多，就需要图上的系统判据——这正是接下来 d-分离的主题。
最小 I-map（minimal I-map）：若 $\mathcal{G}$ 是 $P$ 的 I-map，且删去任何一条边都会使其不再是 I-map，则称 $\mathcal{G}$ 为 $P$ 的最小 I-map。同一分布可以依不同节点排序得到多个最小 I-map；即便拿到了最小 I-map，也远不能保证它刻画了 $P$ 的全部独立结构——最小性只保证「不多断言」，不保证「不漏」。
对偶的 D-map（dependency map）：若 $I(P) \subseteq I(\mathcal{G})$，称 $\mathcal{G}$ 是 $P$ 的 D-map——$P$ 中每条独立都对应图上的一个分离，图不漏掉任何独立。若两个包含同时成立、$I(\mathcal{G}) = I(P)$，称 $\mathcal{G}$ 是 $P$ 的 P-map（perfect map，完美图）：图上的分离与分布的独立严丝合缝。P-map 若存在，则在 I-等价（I-equivalence）意义下唯一——一个分布可以有多个 P-map，但它们相互 I-等价。注意并非每个分布都有有向或无向的 P-map（讲义 3 给出两个方向的反例），所以 I-map、D-map、P-map 是一套必须分清强弱的语言。

## d-分离：从局部结构到全局判据

目标：对每一个按 $\mathcal{G}$ 因子化的分布 $P$，确定哪些条件独立必然成立。教科书判据（定义一）：若 $X$ 与 $Y$ 在「道德化祖先图」（moralized ancestral graph）中被分离，则称它们给定 $Z$ d-分离（d-separated；D 指 directed edges）。构造分两步：祖先图只保留关注节点（$X \cup Y \cup Z$）及其全部祖先；道德化（moralization）把共享同一子节点的父节点两两连边（「联姻」），再把所有边改成无向。之后用普通的无向图分离判定。
这个判据之所以成立，是因为道德化恰好把三种局部结构翻译成同一套无向语言：链式与共同父节点在道德图里是穿过中间节点的普通路径，观察中间节点即断开；V 结构的两个父节点被联姻边直接相连，于是观察子节点后两点之间仍有路径（相关）。「祖先图」的限定则处理「观察碰撞节点的后代」激活 V 结构的情形——把后代链牵回图内。
更常用的等价定义基于活跃路径。先定义径（trail）：若对每个 $i$，$X_i$ 与 $X_{i+1}$ 之间都有边（方向不限），则 $X_1 \rightleftharpoons \cdots \rightleftharpoons X_k$ 构成一条径。两段径 $X \rightleftharpoons Z \rightleftharpoons Y$ 有四种形态，各自决定「影响能否流过」：

- 因果链 $X \rightarrow Z \rightarrow Y$：当且仅当 $Z$ 未被观察时活跃；
- 证据链 $X \leftarrow Z \leftarrow Y$：当且仅当 $Z$ 未被观察时活跃；
- 共同原因 $X \leftarrow Z \rightarrow Y$：当且仅当 $Z$ 未被观察时活跃；
- 共同效果 $X \rightarrow Z \leftarrow Y$：当且仅当 $Z$ 或 $Z$ 的某个后代被观察时活跃。

活跃径（active trail，定义 3.6）：径 $X_1 \rightleftharpoons \cdots \rightleftharpoons X_n$ 给定观测集 $Z$ 活跃，当且仅当径上每个 V 结构 $X_{i-1} \rightarrow X_i \leftarrow X_{i+1}$ 处，$X_i$ 或其某个后代落在 $Z$ 中，且径上其余节点都不在 $Z$ 中——更长的径要传递影响，其内部的每段两段径都必须允许流动。d-分离（定义 3.7）：对节点集 $X, Y, Z$，若给定 $Z$ 不存在连接 $X$ 中节点与 $Y$ 中节点的活跃径，则称 $X$、$Y$ 给定 $Z$ d-分离，记作 $dsep_{\mathcal{G}}(X; Y \mid Z)$。图 $\mathcal{G}$ 的全局独立集就是全部 d-分离断言：

$$I(\mathcal{G}) : \{X \perp Z \mid Y : dsep_{\mathcal{G}}(X; Z \mid Y)\}$$

贝叶斯球（Bayes-ball）算法把「影响流动」画成弹球：给观察变量涂黑（shading），球从 $X$ 出发沿边弹跳。规则浓缩成一句：未观察的非碰撞节点让球自由通过或反弹，已观察的非碰撞节点把球挡下，碰撞节点恰好相反——只有它（或其后代）被观察时球才能在那里「拐弯」。$X$ 给定 $Y$ 与 $Z$ d-分离，当且仅当按上述规则无法把球从 $X$ 弹到 $Z$。三种基本结构就是贝叶斯球的三条局部规则。
完整算例（官方课堂例）：四变量小图，边集 $\{x_1 \rightarrow x_3,\ x_1 \rightarrow x_4,\ x_2 \rightarrow x_3\}$——$x_1$ 同时是 $x_3$、$x_4$ 的父节点，$x_2$ 与 $x_1$ 在 $x_3$ 处汇合成 V 结构。图中只有两类活跃结构：共同原因 $x_3 \leftarrow x_1 \rightarrow x_4$（不观察 $x_1$ 时活跃）与共同效果 $x_2 \rightarrow x_3 \leftarrow x_1$（观察 $x_3$ 时才活跃）。找独立断言时枚举所有长度大于 1 的径（节点与它的父节点谈不上独立）：

- 径 $x_2 \rightleftharpoons x_3 \rightleftharpoons x_1$：V 结构，只要不观察 $x_3$ 就被阻断，得 $(x_2 \perp x_1)$、$(x_2 \perp x_1 \mid x_4)$；
- 径 $x_3 \rightleftharpoons x_1 \rightleftharpoons x_4$：共同原因，观察 $x_1$ 即阻断，得 $(x_3 \perp x_4 \mid x_1)$、$(x_3 \perp x_4 \mid \{x_1, x_2\})$。

- 长度为 3 的径只有 $x_2 \rightleftharpoons x_3 \rightleftharpoons x_1 \rightleftharpoons x_4$ 一条，同时穿过两种结构：不观察 $x_3$ 时被 V 结构阻断（得 $(x_2 \perp x_4)$、$(x_2 \perp x_4 \mid x_1)$），观察 $x_1$ 时被共同原因阻断（得 $(x_2 \perp x_4 \mid \{x_1, x_3\})$）——两种阻断机制得到同一组断言。

反过来确认没有被漏判的依赖：给定 $\{x_3\}$ 时 $x_2$ 与 $x_4$ 反而相关（V 结构被激活）；$x_3$ 与 $x_4$ 边缘相关（共同原因活跃）。汇总全部断言（本页所有图上断言均经 d-分离程序逐条复核）：

$$
\begin{aligned}
I(\mathcal{G}) = \{& (x_2 \perp x_1), (x_2 \perp x_1 \mid x_4), \\
& (x_3 \perp x_4 \mid x_1), (x_3 \perp x_4 \mid \{x_1, x_2\}), \\
& (x_2 \perp x_4), (x_2 \perp x_4 \mid x_1), (x_2 \perp x_4 \mid \{x_1, x_3\}), \\
& (x_2 \perp \{x_1, x_4\}) \}
\end{aligned}
$$

## 等价定理与 d-分离的可靠性

贯穿全课的等价定理（Equivalence Theorem）的有向版：对图 $\mathcal{G}$，令 $D_1$ 为满足 $I(\mathcal{G})$ 的分布族、$D_2$ 为按 $\mathcal{G}$ 因子化的分布族，则 $D_1 \equiv D_2$。因子化即联合分布写成

$$P(X) = \prod_{i=1:d} P(X_i \mid X_{\pi_i})$$

其中 $X_{\pi_i}$ 是按拓扑序排在 $X_i$ 之前的父节点集。两个方向合起来读：图上的分离性质翻译成变量间的独立性质；反之，凡从图上读出的条件独立都必须被它代表的分布真正满足。可靠性（soundness）：若 $P$ 按 $\mathcal{G}$ 因子化，则 $I(\mathcal{G}) \subseteq I(P)$——d-分离判出的每条独立都被 $P$ 满足，图不会「多断言」。
「完全性」（completeness）要小心陈述。断言「$P$ 中成立的独立必被 d-分离发现」并不总对：按 $\mathcal{G}$ 因子化的分布仍可带有图结构之外的额外独立。官方反例：设 $A$、$B$ 本是两个独立变量，DAG $A \rightarrow B$ 不编码任何独立（$I(G) = \emptyset$），因而是这对变量任何分布的 I-map——空集是任何独立集的子集。但把 CPT 配成与 $A$ 无关，例如 $P(A=1) = 0.4$、$P(B=1 \mid A=0) = P(B=1 \mid A=1) = 0.7$，则 $P(B=1) = 0.7$ 与 $A$ 无关，$A \perp B$ 在 $P$ 中成立——这条独立是 d-分离从图上读不出来的。
教材用两个定理把「几乎」补严：(1) 若 $X$、$Y$ 给定 $Z$ 在 $\mathcal{G}$ 中不被 d-分离，则存在某个按 $\mathcal{G}$ 因子化的分布，使 $X$、$Y$ 给定 $Z$ 相关；(2) 对几乎所有按 $\mathcal{G}$ 因子化的分布——参数空间中除一个零测集外——$I(P) = I(\mathcal{G})$。所以 d-分离对因子化分布族的刻画是「对几乎所有分布恰好」。

## 学生网络：一个完整的算例

教材的经典算例（Koller & Friedman 第 3 章「学生网络」；下表数值为本页自定，便于手算）：课程难度 $D$（难/不难）、学生智力 $I$（高/不高）、成绩等级 $G$（$g_1$ 优 / $g_2$ 良 / $g_3$ 差）、统考成绩 $S$（高/不高）、推荐信 $L$（好/不好）；边：$D \rightarrow G$、$I \rightarrow G$、$I \rightarrow S$、$G \rightarrow L$。条件概率表如下：

| $D$ | $I$ | $P(g_1 \mid D, I)$ | $P(g_2 \mid D, I)$ | $P(g_3 \mid D, I)$ |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0.3 | 0.4 | 0.3 |
| 0 | 1 | 0.9 | 0.08 | 0.02 |
| 1 | 0 | 0.05 | 0.25 | 0.7 |
| 1 | 1 | 0.5 | 0.4 | 0.1 |

| 分布 | 参数值 |
| --- | --- |
| $P(D=1)$ | 0.4 |
| $P(I=1)$ | 0.3 |
| $P(S=1 \mid I=0)$ | 0.05 |
| $P(S=1 \mid I=1)$ | 0.8 |
| $P(L=1 \mid g_1)$ | 0.9 |
| $P(L=1 \mid g_2)$ | 0.6 |
| $P(L=1 \mid g_3)$ | 0.1 |

参数量：$P(D)$、$P(I)$ 各 1 个；$P(G \mid D, I)$ 四行、每行 2 个自由参数，共 8 个；$P(S \mid I)$ 有 2 个；$P(L \mid G)$ 因 $G$ 取 3 个值，有 3 个——合计 15 个；完整联合表有 $2 \times 2 \times 3 \times 2 \times 2 = 48$ 个状态、47 个自由参数。
边缘与条件（下列数值均经 Python 以精确分数逐一算出并复核）：$P(G = g_1) = 0.362$、$P(G = g_2) = 0.3004$、$P(G = g_3) = 0.3376$；推荐信为好的概率 $P(L=1) = 0.5398$；看到一封好推荐信后，学生聪明的后验 $P(I=1 \mid L=1) = 0.4424$，从先验 $0.3$ 显著上调。
解释消除（explaining away）的数值版本：只看到成绩差时 $P(I=1 \mid G=g_3) = 0.0462$；若进一步知道考试难（$D=1$），则 $P(I=1 \mid G=g_3, D=1) = 0.0577$——「题难」分走了「成绩差」对智力的指控。反过来 $P(D=1 \mid G=g_3) = 0.6161$：看到成绩差，「题难」的后验也从先验 $0.4$ 显著上调。碰撞结构 $D \rightarrow G \leftarrow I$ 上，给定 $G$ 后两个原因此消彼长。
图判据在同一网络上逐条验证（d-分离程序与精确分数的数值条件独立检验双重复核）：$D \perp I$、$D \perp S$、$D \perp L \mid G$、$S \perp L \mid G$、$L \perp I \mid G$ 都成立；观察 $G$ 后 $D$ 与 $S$ 变得相关（碰撞激活）；只观察推荐信 $L$——$G$ 的后代——同样激活 $D$ 与 $S$ 的相关；$S$ 与 $L$ 边缘相关、但给定 $G$ 后独立。读图的直觉：$G$ 处的 V 结构是全图的「总开关」，动它一个，全局相关结构跟着变。
把网络用于真实世界还有三步工程（教材 Box 3.C 的要点）：选变量（可观测、值域明确，必要时引入隐变量换取观测变量的条件独立）；按因果序选结构（变量取够以近似真实的因果链）；为事件配概率（数据采集不易，但小误差影响有限；对设成零概率的事件与事件概率的相对量级要格外小心）。做完这些，模型既足够有用、又不至于复杂到没法推断——推断的代价是讲义 4 的主题，学生网络正是那边变量消除算法的跑马场。

## 总结

本讲的要点：

- 贝叶斯网络把联合分布写成 $\prod_i P(X_i \mid Pa_{X_i})$：链式法则沿父节点截断，参数量随父节点个数指数增长、随变量总数只按节点数线性累积（八变量通路 18 个对全表 255 个）；
- 三种局部结构：共同父节点与链式——观察中间变量即阻断影响；V 结构相反——观察效果变量反而激活原因间的相关（explain away）；
- I-map 要求 $I(\mathcal{G}) \subseteq I(P)$（图不断言假独立）；D-map 对偶（图不漏掉真独立）；P-map 相等且在 I-等价意义下唯一；最小 I-map 依节点序不唯一，也不保证刻画全部结构；
- d-分离 = 道德化祖先图上的分离 = 无活跃径连接 = 贝叶斯球不可达；$I(\mathcal{G})$ 就是全部 d-分离断言；
- 等价定理：满足 $I(\mathcal{G})$ 的分布族等于按 $\mathcal{G}$ 因子化的分布族；可靠性总成立，完全性对几乎所有分布成立；
- 学生网络：15 个参数对完整表的 47 个；$P(L=1) = 0.5398$；解释消除让 $P(I=1 \mid G=g_3)$ 从 0.0462 升到 0.0577（已知题难时）。

## 延伸阅读

- 官方讲义笔记 Lecture 2（sailinglab.github.io/pgm-spring-2019/notes/lecture-02/，本页源材料）：[Lecture 2: Bayesian Networks](https://sailinglab.github.io/pgm-spring-2019/notes/lecture-02/)；
- Koller & Friedman《Probabilistic Graphical Models》[第 3 章](https://www.cs.cmu.edu/~epxing/Class/10708-17/readings/Ch%203.pdf)（课程指定读物；d-分离的可靠性/完全性证明与知识工程细节）；
- Jordan《[Graphical Models](https://www.cs.cmu.edu/~epxing/Class/10708-17/reading/graphical_model_Jordan.pdf)》综述（第 1 讲已列；其第 2–3 节对应本讲与下一讲）。
