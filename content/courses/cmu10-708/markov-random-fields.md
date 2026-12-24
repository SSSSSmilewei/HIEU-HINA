# 马尔可夫随机场与 Hammersley-Clifford 定理

> 本页整理翻译自 CMU 10-708 官方讲义笔记（Spring 2019 Lecture 3《Undirected Graphical Models》，© CMU 10-708 课程组与 SAILING Lab，仅限学习交流使用）。中文翻译由海纳协会机器辅助完成、经人工修订，技术名词、公式与代码和原文逐段对应，如有出入以英文原文为准。本翻译是非官方译文，仅供本校师生内部非商业学习交流使用。

## 从有向到无向：动机与表示力的边界

上一讲以 I-map 与最小 I-map 收尾；本讲先补一块拼图——从表示的角度，我们希望找到一张精确刻画给定分布 $P$ 独立结构的图 $\mathcal{G}$，这正是学习图模型的动力，也引出完美图（perfect map，P-map）的定义：$\mathcal{G}$ 是独立集 $\mathcal{I}$ 的 P-map，若 $\mathcal{I}(\mathcal{G}) = \mathcal{I}$；$\mathcal{G}$ 是 $P$ 的 P-map，若 $\mathcal{I}(\mathcal{G}) = \mathcal{I}(P)$，即

$$sep_{\mathcal{G}}(X; Z \mid Y) \iff P \models (X \perp Z \mid Y)$$

P-map 若存在，则在 I-等价意义下唯一——一个分布 $P$ 可以有多个 P-map，但全部 I-等价。然而任意的分布未必能得到有向或无向的完美图。官方笔记给出两个方向的反例：其一，四节点环 $A - B - C - D - A$ 上的分布要求恰好两条独立 $A \perp C \mid \{B, D\}$ 与 $B \perp D \mid \{A, C\}$——没有任何 DAG 能不多不少地编码这对结构；其二，V 结构分布（$A \rightarrow C \leftarrow B$）：$A$、$B$ 边缘独立、给定 $C$ 相关——空图会错误地断言 $A \perp B \mid C$，完全图又读不出边缘独立，无向 P-map 不存在。用分布空间的语言：有向族 $\mathcal{D}$ 与无向族 $\mathcal{U}$ 交叠而互不包含（教材的 Venn 图即此意）。
把第二个反例做实（Python 逐数验证）：取 $P(A=1) = 0.5$、$P(B=1) = 0.4$，令 $C = A \oplus B$（异或）。$A$、$B$ 作为独立父节点，边缘独立：$P(A=1, B=1) = 0.2 = 0.5 \times 0.4$；但给定 $C=1$（概率 0.5），$(A, B)$ 只剩 $(1, 0)$ 与 $(0, 1)$ 两种构形，$P(A=1, B=0 \mid C=1) = 0.6$，而独立时它应等于 $P(A=1 \mid C=1) \times P(B=0 \mid C=1) = 0.6 \times 0.6 = 0.36$——给定效果后两原因强相关。「边缘独立 + 条件相关」这种带方向性的结构，无向图表达不了。
于是需要另一类图模型。无向图模型（undirected graphical model，UGM）与 BN 的三点不同（官方概览）：节点对之间只有对称关系，没有从一个变量指向另一个变量的因果效应；模型能表达分布的性质与构形，但不能显式生成样本；每个节点与邻居强相关。典型场景是图像：每个节点是一个图像块，孤立地看一块读不出内容，看它的邻块就知道是水面——块间关系天然对称，整幅图最适合无向的网格模型（grid model）。

## 团与势函数

团（clique）是任意两点之间都有边的子图；极大团（maximal clique）是不被任何更大的完全子图包含的团；不要求极大的团称为子团。每个团可以挂一个势函数（potential function）$\psi$：对团上变量组的每种构形打一个「前概率」（pre-probabilistic）分数。势函数可以相当任意，但必须非负。为什么用团：团的每个成员都参与决定整体势——任何成对关系都被覆盖在某个团里。
两个二值变量的最小例子（本页自定数值）：下表把势函数 $\psi(X_1, X_2)$ 定义在唯一的大团 $\{X_1, X_2\}$ 上。

| $\psi(X_1, X_2)$ | $X_2 = 0$ | $X_2 = 1$ |
| --- | --- | --- |
| $X_1 = 0$ | 4 | 1 |
| $X_1 = 1$ | 1 | 4 |

配分常数 $Z = 4 + 1 + 1 + 4 = 10$，归一化后 $P(X_1=0, X_2=0) = 4/10 = 0.4$、$P(X_1 = X_2) = 0.8$：势越大、构形越可能。注意势函数不必是概率——乘积由 $Z$ 兜底归一化即可。
势函数没有概率语义。链 $X - Y - Z$ 上若 $X \perp Z \mid Y$，联合分布按定义必须分解为

$$
\begin{aligned}
p(x, y, z) &= p(y) \, p(x \mid y) \, p(z \mid y) \\
&= p(x, y) \, p(z \mid y) \\
&= p(x \mid y) \, p(y, z)
\end{aligned}
$$

概率（边缘、条件分布）当然可以充当势函数——上式第二行就是一例：把 $\psi(X, Y)$ 配成边缘联合 $p(x, y)$、$\psi(Y, Z)$ 配成条件分布 $p(z \mid y)$。但这样的指派并不唯一（第三行同样合法），而且无法让所有势都取成「同一类」概率对象——官方笔记的结论是：这个图的势函数不可能全部由边缘或条件分布充当。势函数是「乘起来再归一化」的构件，同一分布允许多种势分解，这正是后面「过参数化」话题的引子。

## 吉布斯分布与无向图模型的定义

给定无向图 $H$ 与挂在其团上的非负势函数族 $\psi_c$，若联合分布可以写成势乘积的形式：

$$P(X_1, \dots, X_n) = \frac{1}{Z} \prod_{c \in C} \psi_c(\boldsymbol{x}_c)$$

则称 $P(X_1, \dots, X_n)$ 为 $H$ 上的吉布斯分布（Gibbs distribution）；$Z$ 称为配分函数（partition function）——它把势乘积归一化成概率；大写 $C$ 是全部团的集合，小写 $c$ 指与变量组 $\boldsymbol{x}_c$ 关联的一个团。无向图模型（UGM，亦称马尔可夫随机场 Markov random field，MRF）就是「无向图 $H$ + 正势函数族 $\psi_c$ + 相伴团集」所定义的分布：

$$
\begin{aligned}
P(X_1, \dots, X_n) &= \frac{1}{Z} \prod_{c \in C} \psi_c(\boldsymbol{x}_c) \\
Z &= \sum_{x_1, \dots, x_n} \prod_{c \in C} \psi_c(\boldsymbol{x}_c)
\end{aligned}
$$

注意它就是吉布斯分布。官方算例：四节点图，边 $A - B$、$A - D$、$B - D$、$B - C$、$C - D$，极大团 $\{A, B, D\}$ 与 $\{B, C, D\}$。用极大团参数化：

$$
\begin{aligned}
P'(A, B, C, D) &= \frac{1}{Z} \psi(A, B, D) \, \psi(B, C, D) \\
Z &= \sum_{A, B, C, D} \psi(A, B, D) \, \psi(B, C, D)
\end{aligned}
$$

离散情形只需两张 $2 \times 2 \times 2$ 的三维表（各 8 项），而不必存一张四维联合表。也可以用成对团参数化——五条边各配一张 $2 \times 2$ 表：

$$
\begin{aligned}
P''(A, B, C, D) &= \frac{1}{Z} \psi(A, B) \, \psi(A, D) \, \psi(B, C) \, \psi(B, D) \, \psi(C, D) \\
Z &= \sum_{A, B, C, D} \psi(A, B) \, \psi(A, D) \, \psi(B, C) \, \psi(B, D) \, \psi(C, D)
\end{aligned}
$$

两种参数化都合法，同一张图容许多种粒度——即便用了细粒度表示，马尔可夫网络仍常常过参数化（overparameterized）：同一个分布对应多组参数；即便定了团结构，比如团 $\{A, B\}$ 与 $\{B, C\}$，$B$ 的信息放在哪个团里也有歧义。规范表示（canonical representation，教材第 4 章）给出自然的消歧：定义在所有非空团上，用类似容斥原理的计算保证每个随机变量恰好计入一次：

$$
\begin{aligned}
P'''(A, B, C, D) = \frac{1}{Z} &\; \psi(A, B, D) \, \psi(B, C, D) \\
\times &\; \psi(A, B) \, \psi(A, D) \, \psi(B, C) \, \psi(B, D) \, \psi(C, D) \\
\times &\; \psi(A) \, \psi(B) \, \psi(C) \, \psi(D)
\end{aligned}
$$

其配分函数为相应乘积在全状态上的求和，与前同形。按问题选表示：极大团省表数、成对团便于逐边设计、规范表示消歧——依关注的问题不同，合适的表示不同。

## 马尔可夫性质：全局、局部与成对

全局马尔可夫性质（global Markov property）：在无向图 $H$ 中，若从 $X$ 中节点到 $Z$ 中节点的每条路径都经过 $Y$ 中节点，则称 $Y$ 分离（separate）$X$ 与 $Z$，记作 $sep_H(X; Z \mid Y)$。分布满足全局马尔可夫性质，即对任意互不相交的 $X, Y, Z$，「$Y$ 分离 $X$、$Z$」蕴含「$X$ 给定 $Y$ 后与 $Z$ 独立」：

$$\mathcal{I}(H) = \{X \perp Z \mid Y : sep_H(X; Z \mid Y)\}$$

局部马尔可夫性质（local Markov property）：每个节点 $X_i$ 的马尔可夫毯（Markov blanket）$MB_{X_i}$ 就是它在图中的直接邻居集（无向图下唯一）。局部独立集为

$$\mathcal{I}_l(H) = \{X_i \perp (\boldsymbol{V} - \{X_i\} - MB_{X_i}) \mid MB_{X_i} : \forall i\}$$

即给定直接邻居后，节点与其余全部节点条件独立。成对马尔可夫性质（pairwise Markov property）更弱：直觉是「两个变量之间没有边，就必须有某种条件独立」——具体要求非相邻的点对在给定其余所有节点后条件独立：

$$\mathcal{I}_P(\mathcal{G}) = \{(X \perp Y \mid \mathcal{X} - \{X, Y\}) : X - Y \notin \mathcal{G}\}$$

例如五节点链 $A - B - C - D - E$：不相邻的 $A$ 与 $E$ 在给定其余节点 $\{B, C, D\}$ 后条件独立。三条性质的关系（官方笔记照录教材命题）：

- 对任何马尔可夫网络 $\mathcal{G}$ 与任何分布 $P$：$P \models \mathcal{I}_l(\mathcal{G})$ 蕴含 $P \models \mathcal{I}_P(\mathcal{G})$（局部 ⇒ 成对）；
- 对任何马尔可夫网络 $\mathcal{G}$ 与任何分布 $P$：$P \models \mathcal{I}(\mathcal{G})$ 蕴含 $P \models \mathcal{I}_l(\mathcal{G})$（全局 ⇒ 局部）；
- 若 $P$ 为正分布（处处严格大于零）且 $P \models \mathcal{I}_P(\mathcal{G})$，则 $P \models \mathcal{I}(\mathcal{G})$（成对 ⇒ 全局，需要正性）。

于是对正分布三条性质等价（官方定理）：$P \models \mathcal{I}_l(\mathcal{G}) \iff P \models \mathcal{I}_P(\mathcal{G}) \iff P \models \mathcal{I}(\mathcal{G})$。正性不可去，而且两个方向的反例可以共用一个分布（下列数值均经 Python 以精确分数逐一验证）。「全等」分布：三点链 $A - B - C$ 上令 $P(0,0,0) = P(1,1,1) = 1/2$、其余构形为 0。反例一（正性对 Hammersley-Clifford 必要）：给定 $B$ 后 $A$、$C$ 都退化为常数，逐格检验 $A \perp C \mid B$ 成立——即该分布满足链上的全局马尔可夫独立；但它不能写成 $\psi(A, B)\, \psi(B, C) / Z$：由 $P(0,0,0)\, P(1,1,1) = 1/4 > 0$ 可推出分解式中四个相关势值都必须为正，于是分解式给出 $P(0,0,1)\, P(1,1,0) > 0$，与实际的 0 矛盾——独立成立、分解失败。反例二（成对推不出局部）：换用图「$A - B$ 加孤立点 $C$」。成对性质只要求 $A \perp C \mid B$ 与 $B \perp C \mid A$，两者在退化条件分布下成立（给定 $B$ 或 $A$ 后，另一变量与 $C$ 都退化为常数）；但局部性质要求 $C$ 与 $\{A, B\}$ 联合边缘独立，而 $P(0,0,0) = 1/2 \ne 1/4 = P(A=0, B=0) \times P(C=0)$。没有正性，三条性质严格分强弱——退化分布就足以充当反例。

## Hammersley-Clifford 定理

现在把上一讲的等价定理翻译到无向图上，分可靠性与完全性两半。可靠性（soundness，「分解 ⇒ 独立」）：设 $P$ 是 $\mathcal{X}$ 上的分布、$\mathcal{G}$ 是 $\mathcal{X}$ 上的马尔可夫网络结构。若 $P$ 是按 $\mathcal{G}$ 分解的吉布斯分布，则 $\mathcal{G}$ 是 $P$ 的 I-map。证明（照官方笔记）：设 $Z$ 在 $\mathcal{G}$ 中分离 $X$ 与 $Y$，要证 $P \models (X \perp Y \mid Z)$。先设 $(X, Y, Z)$ 恰好划分整个变量集。分离意味着没有 $X - Y$ 的直连边，且任何团都完整地落在 $X \cup Z$ 或 $Y \cup Z$ 内——否则那个团会给出一条绕开 $Z$ 的通路。令 $\mathcal{I}_X$、$\mathcal{I}_Y$ 分别为落在 $X \cup Z$、$Y \cup Z$ 内的团的下标集，则

$$
\begin{aligned}
P(X_1, \dots, X_n) &= \frac{1}{Z} \prod_{i \in \mathcal{I}_X} \phi_i(D_i) \prod_{i \in \mathcal{I}_Y} \phi_i(D_i) \\
&= \frac{1}{Z} f(X, Z) \, g(Y, Z)
\end{aligned}
$$

第一个乘积不含 $Y$ 的任何变量，第二个不含 $X$ 的任何变量，于是整个联合可以写成 $\frac{1}{Z} f(X, Z)\, g(Y, Z)$。给定 $Z = z$，右端关于 $X$、$Y$ 分离地分解：对 $Y$ 求和只碰 $g$、对 $X$ 求和只碰 $f$，因此条件分布 $P(X, Y \mid z) = P(X \mid z)\, P(Y \mid z)$，独立成立。若 $X \cup Y \cup Z$ 只是变量集的真子集：令 $U$ 为其余变量，可以把 $U$ 划分成不相交的 $U_1$、$U_2$，使 $Z$ 仍分离 $X \cup U_1$ 与 $Y \cup U_2$；对划分 $(X \cup U_1,\, Y \cup U_2,\, Z)$ 套用上述论证得 $(X \cup U_1) \perp (Y \cup U_2) \mid Z$，再用概率的分解性质收缩掉 $U_1$、$U_2$，即得 $P \models (X \perp Y \mid Z)$。
完全性（completeness，即 Hammersley-Clifford 定理，「独立 ⇒ 分解」）：设 $P$ 是 $\mathcal{X}$ 上的正分布、$\mathcal{G}$ 是 $\mathcal{X}$ 上的马尔可夫网络图。若 $\mathcal{G}$ 是 $P$ 的 I-map，则 $P$ 是按 $\mathcal{G}$ 分解的吉布斯分布。这条定理说明：对正分布，全局独立蕴含按网络结构分解。与可靠性合起来：正分布按马尔可夫网络 $\mathcal{G}$ 分解，当且仅当 $\mathcal{G}$ 是 $P$ 的 I-map——图上的分离与分布的独立严丝合缝。
配分函数 $Z$ 是把势乘积变成概率的归一化常数，一般需要对全部构形求和、无法绕过。精确计算 $Z$（以及各类条件查询）正是讲义 4 变量消除与联结树的主题；规模再大就得换近似——讲义 7–8 的变分推断与采样。MRF「表示得便宜、算起来贵」的代价结构贯穿后半学期。

## 从贝叶斯网络到马尔可夫随机场：moralization

BN 转 MRF 的标准流程叫道德化（moralization），就是 d-分离定义一里那套「联姻」操作搬到整张图上：(1) 把共享同一子节点的父节点两两连边；(2) 去掉所有边的方向。对正分布，道德图是天然的 MRF 骨架：BN 的联合 $\prod_i P(X_i \mid Pa_{X_i})$ 中，每个「家庭」$\{X_i\} \cup Pa_{X_i}$ 在道德图里都是团——把每家的 CPT 乘积整体当作该团的势函数即可。
学生网络实算（数值沿用上一讲）：边 $D \rightarrow G$、$I \rightarrow G$、$I \rightarrow S$、$G \rightarrow L$ 道德化后得到五条无向边——$D - I$（$G$ 的父母联姻）、$D - G$、$I - G$、$I - S$、$G - L$；极大团为 $\{D, I, G\}$、$\{I, S\}$、$\{G, L\}$。取势：

- $\psi(D, I, G) = P(D) \, P(I) \, P(G \mid D, I)$；
- $\psi(I, S) = P(S \mid I)$；
- $\psi(G, L) = P(L \mid G)$。

乘积遍历全部 48 个状态求和得 $Z = 1$（CPT 本身已归一化），且乘积表与 BN 的联合分布逐状态相等（Python 全枚举验证）。
得到什么、失去什么。可靠性方向保证道德图是 I-map：其上的每条分离（如 $L$ 与 $\{D, I, S\}$ 给定 $G$ 分离）都在分布中成立。但 V 结构携带的边缘独立会被联姻边抹掉：BN 里 $D \perp S$ 成立，道德图中 $D - I - S$ 路径畅通，这条独立读不出来了；$A \rightarrow C \leftarrow B$ 道德化成三角形后 $A \perp B$ 同样丢失。所以道德图通常是 I-map 而非 P-map——在这个方向上，「不丢信息」与「可无向表示」不可兼得。反向转换（MRF → BN）更常无解：与「V 结构分布没有无向 P-map」对偶的是「四节点环分布没有有向 P-map」。两族模型的表示力交叠而互不包含，选哪边取决于问题——下一节给出按需选表示的谱系。

## 指数形式与经典无向模型

势函数必须非负，处处手动施加约束并不方便；指数形式把约束自动满足：以实值「能量」函数 $\phi_c(x_c)$ 把势写成 $\Phi_c(x_c) = \exp\{-\phi_c(x_c)\}$，任何实值能量都给出严格正的势。联合分布随之获得可加结构：

$$
p(x) = \frac{1}{Z} \exp\Big\{-\sum_{c \in C} \phi_c(x_c)\Big\} = \frac{1}{Z} \exp\{-H(x)\}, \qquad H(x) = \sum_{c \in C} \phi_c(x_c)
$$

指数里的求和 $H(x)$ 称为自由能（free energy）；这整个形式在物理里叫玻尔兹曼分布（Boltzmann distribution），在统计里叫对数线性模型（log-linear model）。经典模型谱系从这里展开。
玻尔兹曼机（Boltzmann machine，BM）：二值节点上的完全图、边上挂成对势：

$$
\begin{aligned}
p(x_1, x_2, x_3, x_4) &= \frac{1}{Z} \exp\Big\{\sum_{ij} \phi_{ij}(x_i, x_j)\Big\} \\
&= \frac{1}{Z} \exp\Big\{\sum_{ij} \theta_{ij} x_i x_j + \sum_i \alpha_i x_i + C\Big\}
\end{aligned}
$$

完全图上成对能量可整理成二次型 $H(x) = (x - \mu)^T \Theta (x - \mu)$，整个模型可用二次规划求解。
伊辛模型（Ising model）：BM 的稀疏版——节点排成规则拓扑（常见为规则格点）、只连接几何邻居；多值节点的推广称 Potts 模型：

$$p(X) = \frac{1}{Z} \exp\Big\{\sum_{i, j \in N_i} \theta_{ij} X_i X_j + \sum_i \theta_{i0} X_i\Big\}$$

受限玻尔兹曼机（restricted Boltzmann machine，RBM）：BM 的二部图限制——一层隐单元与一层可见单元之间连边、层内不连：

$$p(x, h \mid \theta) = \exp\Big\{\sum_i \theta_i \phi_i(x_i) + \sum_j \theta_j \phi_j(h_j) + \sum_{i,j} \theta_{i,j} \phi_{i,j}(x_i, h_j) - A(\theta)\Big\}$$

RBM 有漂亮的性质：隐单元彼此边缘相关，但给定可见层观测后条件独立——于是 Gibbs 采样可以逐单元迭代推进，推断与学习都吃得动；如果把边改成有向，图里会塞满 V 结构，推断难度陡增。
条件随机场（conditional random field，CRF）：无向版的 HMM——不再建模联合 $p(x, y)$，而是对给定输入 $x$ 直接建模标签 $y$ 的条件分布；它允许任意的输入依赖，标注 $X_i$ 时连「未来」的观测也能看进来：

$$p_\theta(y \mid x) = \frac{1}{Z(\theta, x)} \exp\Big\{\sum_c \theta_c f_c(x, y_c)\Big\}$$

注意 CRF 的配分函数 $Z(\theta, x)$ 依赖输入 $x$——每个输入都要重算一遍，这是判别式的代价。一句话谱系：

- BM：完全图 + 二值成对势，能量为二次型；
- Ising：稀疏/规则拓扑的 BM（Potts 为多值推广），统计物理的招牌模型；
- RBM：二部限制的 BM——层内无连接，Gibbs 采样友好，深度学习的早期积木；
- CRF：条件化的无向模型——判别式建模 $p(y \mid x)$，配分函数随输入变化。

## 总结

本讲的要点：

- 无向图表达对称相关：图像块网格是典型应用；MRF 能紧凑表示分布，但不能显式生成样本——有向、无向两族表示力交叠而互不包含（四节点环没有有向 P-map，V 结构分布没有无向 P-map）；
- 团 / 极大团 / 势函数：势非负、无概率语义、参数化不唯一；吉布斯分布 = 势乘积除以配分函数 $Z$；
- 三种马尔可夫性质：全局 ⇒ 局部 ⇒ 成对恒成立；正分布下三者等价；正性不可去——「全等」分布满足链上全局独立却不分解，也满足「$A - B$ + 孤立 $C$」的成对性质却不满足局部；
- Hammersley-Clifford：正分布按 $\mathcal{G}$ 分解当且仅当 $\mathcal{G}$ 是其 I-map；配分函数 $Z$ 的计算代价是讲义 4–8 的主线；
- moralization：联姻 + 去向；BN 转 MRF 得到 I-map（CPT 乘积即团势，$Z=1$），但 V 结构的边缘独立被抹掉；反向常无解；
- 谱系：BM → Ising（稀疏化）→ RBM（二部化）→ CRF（条件化）。

## 延伸阅读

- 官方讲义笔记 Lecture 3（sailinglab.github.io/pgm-spring-2019/notes/lecture-03/，本页源材料）：[Lecture 3: Undirected Graphical Models](https://sailinglab.github.io/pgm-spring-2019/notes/lecture-03/)；
- Koller & Friedman《Probabilistic Graphical Models》[第 4 章](http://www.cs.cmu.edu/~epxing/Class/10708-17/readings/Ch%204.pdf)（课程指定读物；Hammersley-Clifford 的完整陈述、规范表示与成对马尔可夫性质的细节）。
