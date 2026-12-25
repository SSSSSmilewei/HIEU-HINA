# 讲义 21：方差与优惠券收集

> 本页翻译整理自 UC Berkeley CS70 官方讲义（© UC Berkeley Regents，eecs70.org），仅供协会内部非商业学习使用；非官方翻译，原文笔误处附「译注」说明。

## 几何随机变量的应用：优惠券收集

本讲先从几何随机变量的一个经典应用讲起。考虑**优惠券收集问题**：我们想集齐 $n$ 张不同的棒球卡，办法是一盒一盒地买麦片——每个麦片盒子里恰好装有一张卡片，且这张卡片在 $n$ 种之中均匀随机地分布。问：要买到**每张卡片都至少有一张**，平均需要买多少盒？

用 $S_n$ 表示集齐全部 $n$ 张卡片所需购买的盒数。$S_n$ 的分布本身很难直接计算（不妨试试 $n = 3$ 的情形！）。但如果我们只关心期望 $\mathbb{E}[S_n]$，那么借助期望的线性性与刚学过的几何分布，就能轻松把它算出来。

第一步，把 $S_n$ 写成若干更简单的随机变量之和：

$$S_n = X_1 + X_2 + \cdots + X_n$$

其中 $X_i$ 表示「从刚拿到第 $i-1$ 张新卡片那一刻起，直到拿到第 $i$ 张新卡片为止所买的盒数」。请先确认自己确实理解了这个分解为什么成立，再继续往下读。

$X_i$ 的分布长什么样？先看 $X_1$：它是平凡的——开局时手里一张卡都没有，所以第一盒必然带来一张新卡。于是 $\mathbb{P}[X_1 = 1] = 1$，从而 $\mathbb{E}[X_1] = 1$。

再看 $X_2$：每买一盒，拿到旧卡的概率是 $\frac{1}{n}$，拿到新卡的概率是 $\frac{n-1}{n}$。于是可以把买盒子的过程看成掷一枚正面概率 $p = \frac{n-1}{n}$ 的有偏硬币，而 $X_2$ 就是首次掷出正面所需的次数。所以 $X_2$ 服从参数 $p = \frac{n-1}{n}$ 的几何分布，并且

$$\mathbb{E}[X_2] = \frac{n}{n-1}$$

$X_3$ 的情形与 $X_2$ 非常相似，只是此时拿到新卡的概率变成了 $\frac{n-2}{n}$（因为手里已有两张旧卡）。所以 $X_3$ 服从参数 $p = \frac{n-2}{n}$ 的几何分布，并且

$$\mathbb{E}[X_3] = \frac{n}{n-2}$$

依同样的推理：对 $i = 1, 2, \ldots, n$，$X_i$ 服从参数 $p = \frac{n-i+1}{n}$ 的几何分布，于是

$$\mathbb{E}[X_i] = \frac{n}{n-i+1}$$

最后，对 $S_n$ 应用期望的线性性，得到

$$\mathbb{E}[S_n] = \sum_{i=1}^{n} \mathbb{E}[X_i] = \frac{n}{n} + \frac{n}{n-1} + \cdots + \frac{n}{2} + \frac{n}{1} = n \sum_{i=1}^{n} \frac{1}{i}$$

这是 $\mathbb{E}[S_n]$ 的精确表达式。注意到其中的调和和有一个非常好的近似（这也是值得放进你工具箱的小技巧之一）：

$$\sum_{i=1}^{n} \frac{1}{i} \approx \ln n + \gamma_E$$

其中 $\gamma_E = 0.5772\ldots$ 称为**欧拉常数**（Euler's constant）。于是，集齐 $n$ 张卡片平均大约需要买 $n(\ln n + \gamma)$ 盒麦片；即使对相当小的 $n$，这个近似与精确公式也非常接近。例如 $n = 100$ 时，期望约需买 518 盒。

## 随机变量函数的期望

上一讲已经知道，对任意常数 $c$ 有

$$\mathbb{E}[cX] = c\,\mathbb{E}[X]$$

本节考虑随机变量更一般的函数。例如，若已知随机变量 $X$ 的分布，如何计算 $\mathbb{E}[X^2]$？形式化地说：设 $X$ 是样本空间 $\Omega$ 上、分布为 $\mathbb{P}_X$ 的随机变量，$f(\cdot)$ 是定义在 $X$ 的值域上的函数，则 $f(X)$ 是同一个样本空间 $\Omega$ 上的随机变量 $Y$，其中对 $\omega \in \Omega$ 有 $Y(\omega) = f(X(\omega))$。

用样本空间的语言，事件「$Y = y$」等价于事件「$X \in f^{-1}(y)$」，其中 $f^{-1}(y)$ 表示集合 $\{x \mid f(x) = y\}$。（当 $f(\cdot)$ 是单射时更简单：「$X = x$」与「$Y = f(x)$」是同一个事件。）

从这个角度看，$Y = f(X)$ 的分布 $\mathbb{P}_Y$ 可以由 $X$ 的分布导出：

$$\mathbb{P}_Y[Y = y] = \sum_{x \,\colon\, f(x) = y} \mathbb{P}_X[X = x]$$

据此可以观察到

$$\mathbb{E}[Y] = \sum_y y\,\mathbb{P}_Y[Y = y] = \sum_y \sum_{x \,\colon\, f(x) = y} y\,\mathbb{P}_X[X = x] = \sum_x f(x)\,\mathbb{P}_X[X = x]$$

第一个等号是期望的定义，第二个等号用的正是上式，最后一个等号则是因为内层求和恰好把每个 $x$ 各计入一次。于是得到如下恒等式：

$$\mathbb{E}[f(X)] = \sum_x f(x)\,\mathbb{P}_X[X = x]$$

用文字表述：计算 $\mathbb{E}[f(X)]$ 时，仍然像计算普通的 $\mathbb{E}[X]$ 那样做同样的加权平均，只是把 $X$ 的取值 $x$ 替换成 $f(x)$。（这个恒等式有时被称为**无意识统计学家定律**（Law of the Unconscious Statistician, LOTUS），因为它实在太有用，人们常常不假思索地使用它。）

下面这个例子以后会反复用到：对任意随机变量 $X$，有 $\mathbb{E}[X^2] = \sum_x x^2\,\mathbb{P}_X[X = x]$。**警告**：$\mathbb{E}[X^2]$ 不等于 $(\mathbb{E}[X])^2$；更一般地，$\mathbb{E}[f(X)]$ 不等于 $f(\mathbb{E}[X])$。

## 随机游走

上一讲讲过：把一枚以概率 $p$ 出正面的有偏硬币掷 $n$ 次，正面个数的期望是 $np$。也就是说，如果把「掷 $n$ 次」这个实验重复很多遍，则平均每遍会得到 $np$ 个正面。但在单独一遍实验中，观察到的正面个数可能是 $0$ 到 $n$ 之间的任何值。那么，关于「实际结果偏离期望多远」我们能说些什么？换句话说，正面个数关于 $np$ 的典型偏差是多少？

为此考虑一个与「把均匀硬币掷 $n$ 次」等价、但更容易想象的场景。设一个粒子从位置 $0$ 出发，在数轴上做一维**随机游走**：每个时间步，粒子各以一半的概率向右或向左移动一步（这类随机游走称为**对称的**），且每一步的移动与其他步相互独立。可以把这些移动看成由一枚均匀硬币的正反面来决定。

粒子 $n$ 步之后的期望位置回到 $0$，但粒子通常会停在离 $0$ 多远的地方？

把向右一步记作 $+1$、向左一步记作 $-1$，则这里的概率空间可以描述为：字母表 $\{\pm 1\}$ 上所有长度为 $n$ 的序列构成的集合，每个序列等可能，概率均为 $\frac{1}{2^n}$。用随机变量 $S_n$ 表示粒子 $n$ 步之后（相对起点 $0$）的位置，则可以写成

$$S_n = X_1 + X_2 + \cdots + X_n$$

其中第 $i$ 步向右时 $X_i = +1$，向左时 $X_i = -1$。$\mathbb{E}[S_n]$ 很容易算：由于 $\mathbb{E}[X_i] = \frac{1}{2} \times 1 + \frac{1}{2} \times (-1) = 0$，由期望的线性性立得 $\mathbb{E}[S_n] = \sum_{i=1}^{n} \mathbb{E}[X_i] = 0$。当然，这个结果没什么信息量，原因在于正、负两个方向的偏差恰好相互抵消。

我们真正想问的是：$\mathbb{E}[|S_n|]$，即粒子到 $0$ 的距离的期望，是多少？由于随机变量 $|S_n|$ 带有绝对值算子，处理起来比较麻烦，我们改而考察随机变量 $S_n^2$。注意它同样把所有偏离 $0$ 的量都变成非负数，因此也是衡量离 $0$ 远近的一个好指标；只不过它度量的是**平方距离**，最后需要再开一次平方根。

下面证明：$n$ 步之后粒子离起点的期望平方距离等于 $n$。

**命题 21.1。** 对上式定义的随机变量 $S_n$，有 $\mathbb{E}[S_n^2] = n$。

**证明。** 把 $S_n = X_1 + X_2 + \cdots + X_n$ 代入并展开平方：

$$\mathbb{E}[S_n^2] = \mathbb{E}\big[(X_1 + X_2 + \cdots + X_n)^2\big] = \mathbb{E}\Big[\sum_{i=1}^{n} X_i^2 + 2\sum_{i<j} X_i X_j\Big] = \sum_{i=1}^{n} \mathbb{E}[X_i^2] + 2\sum_{i<j} \mathbb{E}[X_i X_j]$$

最后一个等号用了期望的线性性。接下来要算的是 $\mathbb{E}[X_i^2]$ 与 $i \ne j$ 时的 $\mathbb{E}[X_i X_j]$。由于 $X_i$ 只能取值 $\pm 1$，显然 $X_i^2 = 1$ 恒成立，故 $\mathbb{E}[X_i^2] = 1$。至于 $i \ne j$ 时的 $\mathbb{E}[X_i X_j]$：注意当 $X_i = X_j = +1$ 或 $X_i = X_j = -1$ 时 $X_i X_j = +1$，其余情形 $X_i X_j = -1$。于是

$$\mathbb{P}[X_i X_j = 1] = \mathbb{P}[(X_i = X_j = +1) \lor (X_i = X_j = -1)] = \mathbb{P}[X_i = X_j = +1] + \mathbb{P}[X_i = X_j = -1] = \mathbb{P}[X_i = +1] \times \mathbb{P}[X_j = +1] + \mathbb{P}[X_i = -1] \times \mathbb{P}[X_j = -1] = \frac{1}{4} + \frac{1}{4} = \frac{1}{2}$$

其中第二个等号是因为事件「$X_i = X_j = +1$」与「$X_i = X_j = -1$」互斥，第三个等号是因为事件 $X_i = +1$ 与 $X_j = +1$ 相互独立（事件 $X_i = -1$ 与 $X_j = -1$ 同理）。由于 $X_i X_j$ 另一个可能的取值只有 $-1$，必有 $\mathbb{P}[X_i X_j = -1] = \frac{1}{2}$，从而 $\mathbb{E}[X_i X_j] = \frac{1}{2} - \frac{1}{2} = 0$。（注：课程后面会看到利用 $X_i, X_j$ 的独立性直接计算 $\mathbb{E}[X_i X_j]$ 的简便方法。）

最后，把 $\mathbb{E}[X_i^2] = 1$ 与 $i \ne j$ 时的 $\mathbb{E}[X_i X_j] = 0$ 代回上式，得

$$\mathbb{E}[S_n^2] = \sum_{i=1}^{n} 1 + 2 \times 0 = n$$

命题得证。

于是，在对称随机游走的例子里，粒子离 $0$ 的期望平方距离是 $n$。一种解读是：$n$ 步之后粒子与 $0$ 的距离「大约」是 $\sqrt{n}$。不过这里必须小心：我们**不能**据此直接论证 $\mathbb{E}[|S_n|] = \sqrt{\mathbb{E}[S_n^2]} = \sqrt{n}$（为什么不行？）。课程稍后会讲到如何由 $\mathbb{E}[S_n^2]$ 严格推出关于 $|S_n|$ 的结论。眼下，请先同意把 $\mathbb{E}[S_n^2]$ 当作刻画随机变量 $S_n$「散布程度」的一个直观度量。

对更一般的、期望 $\mathbb{E}[X] = \mu$ 的随机变量 $X$，我们真正感兴趣的量是 $\mathbb{E}[(X - \mu)^2]$，即**到均值的期望平方距离**。在上面的对称随机游走中 $\mathbb{E}[S_n] = \mu = 0$，所以 $\mathbb{E}[(S_n - \mu)^2]$ 恰好退化成 $\mathbb{E}[S_n^2]$。

## 方差

**定义 21.1（方差）。** 设随机变量 $X$ 的期望为 $\mathbb{E}[X] = \mu$，则 $X$ 的**方差**定义为

$$\operatorname{Var}(X) = \mathbb{E}\big[(X - \mu)^2\big]$$

其平方根 $\sigma(X) = \sqrt{\operatorname{Var}(X)}$ 称为 $X$ 的**标准差**。对方差开平方根，目的是让标准差与随机变量本身处于同一量纲、同一「尺度」上。既然方差与标准差只差一个平方，用哪一个其实无关紧要——总能从一个算出另一个；我们通常使用方差。

在上面的随机游走例子里，命题 21.1 给出 $\operatorname{Var}(S_n) = n$，标准差为 $\sigma(S_n) = \sqrt{n}$。下面的观察提供了计算方差的另一种方式，有时算起来更简单。

**定理 21.1。** 设随机变量 $X$ 的期望为 $\mathbb{E}[X] = \mu$，则 $\operatorname{Var}(X) = \mathbb{E}[X^2] - \mu^2$。

**证明。** 从方差的定义出发：

$$\operatorname{Var}(X) = \mathbb{E}\big[(X - \mu)^2\big] = \mathbb{E}[X^2 - 2\mu X + \mu^2] = \mathbb{E}[X^2] - 2\mu\,\mathbb{E}[X] + \mu^2 = \mathbb{E}[X^2] - \mu^2$$

其中第三个等号用了期望的线性性；注意由于 $\mu = \mathbb{E}[X]$ 是常数，有 $\mathbb{E}[\mu X] = \mu\,\mathbb{E}[X] = \mu^2$ 与 $\mathbb{E}[\mu^2] = \mu^2$。

另一个日后会派上用场的重要性质是：对任意随机变量 $X$ 与常数 $c$，有

$$\operatorname{Var}(cX) = c^2 \operatorname{Var}(X)$$

验证是直接的，留作本讲末尾的习题 1。

## 方差计算举例

下面来看几个计算方差的例子。

### 例一：公平骰子

设 $X$ 是掷一枚均匀骰子得到的点数。上一讲已经算过 $\mathbb{E}[X] = \frac{7}{2}$，于是只须再算 $\mathbb{E}[X^2]$，这是个常规计算：

$$\mathbb{E}[X^2] = \frac{1}{6}(1^2 + 2^2 + 3^2 + 4^2 + 5^2 + 6^2) = \frac{91}{6}$$

于是由定理 21.1，

$$\operatorname{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2 = \frac{91}{6} - \frac{49}{4} = \frac{35}{12}$$

### 例二：均匀分布

更一般地，设 $X$ 是集合 $\{1, \ldots, n\}$ 上的均匀随机变量，记作 $X \sim \operatorname{Uniform}\{1, \ldots, n\}$，即 $X$ 以等概率 $\frac{1}{n}$ 取值 $1, \ldots, n$。其均值、方差与标准差分别为：

$$\mathbb{E}[X] = \frac{n+1}{2}, \qquad \operatorname{Var}(X) = \frac{n^2-1}{12}, \qquad \sigma(X) = \sqrt{\frac{n^2-1}{12}}$$

请作为习题自行验证。（提示：$\sum_{i=1}^{n} i = \frac{n(n+1)}{2}$，$\sum_{i=1}^{n} i^2 = \frac{n(n+1)(2n+1)}{6}$。）

### 例三：置换的不动点

设 $X_n$ 是 $n$ 个元素的随机置换中不动点的个数（也就是在「发作业」的例子里，全班 $n$ 位学生的作业打乱后发回、恰好拿到自己那份作业的人数）。上一讲已经证明 $\mathbb{E}[X_n] = 1$，与 $n$ 无关。为计算 $\mathbb{E}[X_n^2]$，写 $X_n = I_1 + I_2 + \cdots + I_n$，其中 $I_i = 1$ 表示 $i$ 是不动点，否则 $I_i = 0$。照例有

$$\mathbb{E}[X_n^2] = \sum_{i=1}^{n} \mathbb{E}[I_i^2] + 2\sum_{i<j} \mathbb{E}[I_i I_j]$$

由于 $I_i$ 是指示随机变量，有 $\mathbb{E}[I_i^2] = \mathbb{P}[I_i = 1] = \frac{1}{n}$。对 $i < j$，由于 $I_i$ 与 $I_j$ 都是指示变量，乘积 $I_i I_j$ 仍是指示变量，于是可以按下式计算 $\mathbb{E}[I_i I_j]$：

$$\mathbb{E}[I_i I_j] = \mathbb{P}[I_i I_j = 1] = \mathbb{P}[I_i = 1 \wedge I_j = 1] = \mathbb{P}[\text{both } i \text{ and } j \text{ are fixed points}] = \frac{1}{n(n-1)}$$

请务必弄懂最后一步：在均匀随机置换中，「$i$ 与 $j$ 都是不动点」意味着 $i$、$j$ 两个位置都保持原位，这样的置换有 $(n-2)!$ 个，占全体 $n!$ 个的比例恰为 $\frac{1}{n(n-1)}$。把它代回上式：

$$\mathbb{E}[X_n^2] = n \times \frac{1}{n} + 2\binom{n}{2} \times \frac{1}{n(n-1)} = 1 + 1 = 2$$

于是 $\operatorname{Var}(X_n) = \mathbb{E}[X_n^2] - (\mathbb{E}[X_n])^2 = 2 - 1 = 1$。也就是说，方差与均值都等于 $1$；而且与均值一样，方差同样与 $n$ 无关。直观上，这意味着即便物品数 $n$ 非常大，出现大量不动点的可能性也很小。

### 例四：几何随机变量的方差

**定理 21.2。** 对 $X \sim \operatorname{Geometric}(p)$，有 $\operatorname{Var}(X) = \frac{1-p}{p^2}$。

**证明。** 利用公式

$$\operatorname{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2 = \mathbb{E}[X^2] - \frac{1}{p^2}$$

于是只须计算 $\mathbb{E}[X^2]$，可以用一个微积分技巧完成。从恒等式

$$\sum_{i=0}^{\infty} (1-p)^i = \frac{1}{p}$$

出发，对 $p$ 求导，得

$$\sum_{i=1}^{\infty} i(1-p)^{i-1} = \frac{1}{p^2}$$

这里去掉了 $i = 0$ 的首项，因为它的导数为零；并把两边同时乘了 $-1$。（顺带一提，上式恰好给出 $\mathbb{E}[X] = \frac{1}{p}$ 的另一种证明，为什么？）现在再把上式两边乘以 $(1-p)$ 并再求导一次，得

$$\sum_{i=1}^{\infty} i^2 (1-p)^{i-1} = \frac{2-p}{p^3}$$

由于上式左边恰好等于 $\frac{1}{p}\mathbb{E}[X^2]$，于是

$$\mathbb{E}[X^2] = \frac{2-p}{p^2}$$

代回方差的公式：

$$\operatorname{Var}(X) = \frac{2-p}{p^2} - \frac{1}{p^2} = \frac{1-p}{p^2}$$

得证。

### 例五：泊松随机变量的方差

**定理 21.3。** 对泊松随机变量 $X \sim \operatorname{Poisson}(\lambda)$，有 $\operatorname{Var}(X) = \lambda$。

**证明。** 之前的讲义已经证明 $\mathbb{E}[X] = \lambda$。下面这样计算 $\mathbb{E}[X^2]$：

$$\mathbb{E}[X^2] = \sum_{i=0}^{\infty} i^2 \times \mathbb{P}[X = i] = \sum_{i=1}^{\infty} i^2\,\frac{\lambda^i e^{-\lambda}}{i!} = \lambda e^{-\lambda} \sum_{i=1}^{\infty} i\,\frac{\lambda^{i-1}}{(i-1)!} = \lambda e^{-\lambda} \Big[\sum_{i=2}^{\infty} \frac{\lambda^{i-1}}{(i-2)!} + \sum_{i=1}^{\infty} \frac{\lambda^{i-1}}{(i-1)!}\Big] = \lambda e^{-\lambda}\big[\lambda e^{\lambda} + e^{\lambda}\big] = \lambda^2 + \lambda$$

（第一个求和号后我们直接去掉了 $i = 0$ 的项，因为它等于 $0$；中间一步把 $i$ 改写成 $(i-1) + 1$；最后一步两次用到 $e^{\lambda} = \sum_{j=0}^{\infty} \frac{\lambda^j}{j!}$，一次取 $j = i-1$，一次取 $j = i-2$。）于是

$$\operatorname{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2 = \lambda^2 + \lambda - \lambda^2 = \lambda$$

得证。

## 独立随机变量之和

关于方差，最重要且最有用的结论之一是：若随机变量 $X$ 是相互独立的随机变量之和，即 $X = X_1 + \cdots + X_n$，则它的方差等于各随机变量的方差之和。特别地，若各 $X_i$ 同分布，则 $\operatorname{Var}(X) = \sum_{i=1}^{n} \operatorname{Var}(X_i) = n \cdot \operatorname{Var}(X_1)$，标准差为 $\sigma(X) = \sqrt{n} \cdot \sigma(X_1)$。对比期望：$\mathbb{E}[X] = n \cdot \mathbb{E}[X_1]$。直观上这意味着：$X$ 的平均水平按 $n$ 成比例增长，而分布的「散布」只按 $\sqrt{n}$ 成比例增长，远小于 $n$。换言之，$X$ 的分布倾向于**集中在均值附近**。

现在把这些想法严格化。首先是一个基础结论：两个独立随机变量乘积的期望，等于它们期望的乘积。

**定理 21.4。** 若 $X, Y$ 相互独立，则 $\mathbb{E}[XY] = \mathbb{E}[X]\,\mathbb{E}[Y]$。

**证明。** 我们有

$$\mathbb{E}[XY] = \sum_a \sum_b ab \times \mathbb{P}[X = a, Y = b] = \sum_a \sum_b ab \times \mathbb{P}[X = a] \times \mathbb{P}[Y = b] = \Big(\sum_a a \times \mathbb{P}[X = a]\Big) \times \Big(\sum_b b \times \mathbb{P}[Y = b]\Big) = \mathbb{E}[X] \times \mathbb{E}[Y]$$

其中第二行关键地用到了独立性。证毕。借助该定理，立刻得到「独立随机变量之和的方差等于方差之和」这一漂亮性质。

**定理 21.5。** 若 $X, Y$ 相互独立，则

$$\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y)$$

**证明。** 由定理 21.1 的替代公式与期望的线性性：

$$\operatorname{Var}(X + Y) = \mathbb{E}\big[(X + Y)^2\big] - \big(\mathbb{E}[X + Y]\big)^2 = \mathbb{E}[X^2] + \mathbb{E}[Y^2] + 2\,\mathbb{E}[XY] - (\mathbb{E}[X] + \mathbb{E}[Y])^2 = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\big(\mathbb{E}[XY] - \mathbb{E}[X]\,\mathbb{E}[Y]\big)$$

由于 $X, Y$ 独立，定理 21.4 表明上式最后一项为零。证毕。

必须牢记：当 $X, Y$ **不**独立时，上面两个结论一般都不成立。一个简单的例子：即便对取值于 $\{0, 1\}$、$\mathbb{P}[X = 1] = p$ 的随机变量 $X$，$\mathbb{E}[X^2] = p$ 也并不等于 $(\mathbb{E}[X])^2 = p^2$（毕竟 $X$ 和它自己当然不独立！）。这与期望的线性性形成鲜明对比：随机变量之和的期望永远等于期望之和，完全不需要独立性。

### 例六：二项分布的方差

回到本讲开头引出问题的场景：连掷 $n$ 次硬币。设 $X_n$ 是掷一枚以概率 $p$ 出正面的有偏硬币 $n$ 次得到的正面总数（即 $X_n \sim \operatorname{Binomial}(n, p)$）。照例写 $X_n = I_1 + I_2 + \cdots + I_n$，其中第 $i$ 次掷出 $H$（正面）时 $I_i = 1$，否则 $I_i = 0$。

已经知道 $\mathbb{E}[X_n] = \sum_{i=1}^{n} \mathbb{E}[I_i] = np$。每个指示变量的方差也可以直接算出来：

$$\operatorname{Var}(I_i) = \mathbb{E}[I_i^2] - (\mathbb{E}[I_i])^2 = p - p^2 = p(1 - p)$$

由于各 $I_i$ 相互独立，由定理 21.5 得

$$\operatorname{Var}(X_n) = \sum_{i=1}^{n} \operatorname{Var}(I_i) = np(1 - p)$$

以均匀硬币（$p = \frac{1}{2}$）为例：掷 $n$ 次的正面数期望为 $\frac{n}{2}$，标准差为 $\sqrt{\frac{n}{4}} = \frac{\sqrt{n}}{2}$。注意正面数的最大可能取值是 $n$，而当 $n$ 很大时，标准差远小于这个最大值。对比例二中的均匀分布随机变量：其标准差 $\sigma(X) = \sqrt{\frac{n^2 - 1}{12}} \approx \frac{n}{\sqrt{12}}$（$n$ 大时）与最大取值 $n$ 同阶。从这个意义上说，二项分布随机变量的散布远小于均匀分布随机变量的散布。

## 习题

1. 对任意随机变量 $X$ 与常数 $c$，证明 $\operatorname{Var}(cX) = c^2 \operatorname{Var}(X)$。
2. 设 $X \sim \operatorname{Uniform}\{1, \ldots, n\}$，证明 $\mathbb{E}[X]$ 与 $\operatorname{Var}(X)$ 如例二所示。
