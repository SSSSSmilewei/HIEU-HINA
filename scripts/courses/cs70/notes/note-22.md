# 讲次 21：方差与协方差（标准化随机变量）

> 本页翻译整理自 UC Berkeley CS70 官方讲义（© UC Berkeley Regents，eecs70.org），仅供协会内部非商业学习使用；非官方翻译，原文笔误处附「译注」说明。

## 标准化随机变量

设随机变量 $X$ 的期望为 $\mathbb{E}[X] = \mu$、标准差为 $\sigma > 0$。则 $X$ 的**标准化版本**定义为

$$\tilde{X} = \frac{X - \mu}{\sigma}$$

举个具体例子体会一下「读法」：设某门考试的成绩均值为 $60$ 分、标准差为 $15$ 分，那么 $75$ 分的标准化值是 $\frac{75 - 60}{15} = 1$，读作「高出均值一个标准差」；$45$ 分则对应 $-1$。可见标准化之后，「离均值多远」不再用原始分数来衡量，而是用「多少个标准差」来衡量，与这门考试原本采用什么记分制无关。

要求 $\sigma > 0$ 是必要的：若 $\sigma = 0$，则 $X$ 以概率 $1$ 恒等于常数 $\mu$，此时除以 $\sigma$ 没有意义——这也正是后文的相关系数只在两个标准差都为正时才有定义的原因。标准化随机变量 $\tilde{X}$ 是 $X$ 经过平移与缩放后的版本，满足

$$\mathbb{E}[\tilde{X}] = \mathbb{E}\Big[\frac{X - \mu}{\sigma}\Big] = \frac{\mathbb{E}[X] - \mu}{\sigma} = 0$$

$$\operatorname{Var}(\tilde{X}) = \operatorname{Var}\Big(\frac{X - \mu}{\sigma}\Big) = \frac{\operatorname{Var}(X)}{\sigma^2} = 1$$

这两个等式都是上一讲方差性质的直接应用：期望的线性性给出 $\mathbb{E}[\tilde{X}]$；而平移不改变方差、缩放 $c$ 倍会使方差乘以 $c^2$（$\operatorname{Var}(cX) = c^2 \operatorname{Var}(X)$），故 $\operatorname{Var}(\tilde{X}) = \frac{1}{\sigma^2}\operatorname{Var}(X) = 1$。换句话说，「标准化」并没有改变随机变量的行为模式，只是换了一把尺子：把「离均值多少个标准差」定成新的度量单位。

注意：标准化随机变量的分布与原随机变量的概率**完全相同**，只是值域（取值的数值标签）经过了重新缩放。确切地说，若 $X$ 的分布是 $\{(a, \mathbb{P}[X = a]) : a \in \mathcal{A}\}$，则 $\tilde{X}$ 的分布是 $\{(\frac{a - \mu}{\sigma}, \mathbb{P}[X = a]) : a \in \mathcal{A}\}$——哪些结果以多大概率发生没有变，变的只是每个结果被贴上的数值。

如果把一组数据看成某个分布的样本，那么把这些数据标准化，在概念上就等价于标准化其背后对应的随机变量模型。标准化给了我们一种**不依赖量纲**（scale-free）的方式来审视数据。例如，想比较两所评分尺度完全不同的学校的考试成绩分布时，先把两边的分数各自标准化，就能方便地做「同口径」的直接比较。标准化也是训练机器学习模型时的常规操作：把数据的各个属性放到同一尺度上，训练所用的数值方法往往会有更好的表现。此外，正如本讲下文将看到的，标准化还能把一个重要概念——两个随机变量的「协方差」——转化为它的无量纲对应物「相关系数」。

## 协方差与相关系数

在上一讲里我们对随机变量 $X, Y$ 证明过下面的公式——它说明「和的方差」并不等于「方差的和」：多出来的交叉项，恰好反映了 $X$ 与 $Y$ 之间的联动程度。

$$\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\big(\mathbb{E}[XY] - \mathbb{E}[X]\mathbb{E}[Y]\big)$$

表达式 $\mathbb{E}[XY] - \mathbb{E}[X]\mathbb{E}[Y]$ 度量了 $X$ 与 $Y$ 之间的关联程度，称为协方差。（在上一讲证明独立随机变量方差可加时，正是独立性把这一项变成了零。）

**定义 22.1（协方差）。** 随机变量 $X$ 与 $Y$ 的协方差记作 $\operatorname{cov}(X, Y)$，定义为

$$\operatorname{cov}(X, Y) = \mathbb{E}\big[(X - \mu_X)(Y - \mu_Y)\big] = \mathbb{E}[XY] - \mathbb{E}[X]\mathbb{E}[Y]$$

其中 $\mu_X = \mathbb{E}[X]$，$\mu_Y = \mathbb{E}[Y]$。**习题：** 请验证 $\operatorname{cov}(X, Y)$ 的这两种表达式确实相等（展开乘积并使用期望的线性性即可）。两种形式各有分工：前者（偏差乘积的期望）解释了协方差「度量 $X$、$Y$ 如何一起偏离各自均值」的含义；后者（乘积的期望减期望的乘积）通常更容易计算，与上一讲 $\operatorname{Var}(X) = \mathbb{E}[X^2] - \mu^2$ 的两种形式如出一辙。

关于方差与协方差，有下列值得牢记的重要事实：

1. $\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{cov}(X, Y)$：和的方差里，除了方差之和还多出一个交叉项。
2. 若 $X, Y$ 相互独立，则 $\operatorname{cov}(X, Y) = 0$；但**反之不成立**——协方差为零只说明不存在线性关联，并不保证独立。
3. $\operatorname{cov}(X, X) = \operatorname{Var}(X)$：方差是协方差在两个变量相同时的特例。
4. $\operatorname{cov}(aX + b, cX + d) = ac\operatorname{cov}(X, X) = ac\operatorname{Var}(X)$：平移不改变协方差，缩放系数则相乘。
5. 协方差是**双线性的**：对任意随机变量组 $\{X_1, \ldots, X_n\}$、$\{Y_1, \ldots, Y_m\}$ 与固定常数 $\{a_1, \ldots, a_n\}$、$\{b_1, \ldots, b_m\}$，有 $\operatorname{cov}\big(\sum_{i=1}^{n} a_i X_i, \sum_{j=1}^{m} b_j Y_j\big) = \sum_{i=1}^{n} \sum_{j=1}^{m} a_i b_j \operatorname{cov}(X_i, Y_j)$。展开「和与差的方差」时，这条性质极为常用。

值得把性质 2 的「逆命题不成立」说得更具体一些。例如：设 $X$ 以等概率取 $-1, 0, 1$，令 $Y = X^2$。则 $\mathbb{E}[X] = 0$，$\mathbb{E}[XY] = \mathbb{E}[X^3] = 0$，故 $\operatorname{cov}(X, Y) = 0$；然而 $Y$ 由 $X$ 完全决定（知道 $X$ 就知道 $Y$），二者显然不独立。可见「协方差为零」这个条件对非线性关联毫无察觉——协方差与相关系数度量的都是**线性**关联，而不是一切依赖关系。

$\operatorname{cov}(X, Y)$ 的**符号**（正或负）是有信息量的：它告诉我们 $X$ 与 $Y$ 倾向于同向变动还是反向变动。但它的**数值大小**却难以解读——协方差会随 $X$、$Y$ 的单位缩放而缩放，脱离量纲就无从判断「关联到底有多强」。一个不受量纲影响、因而更容易解读的统计量是相关系数。

**定义 22.2（相关系数）。** 设随机变量 $X, Y$ 满足 $\sigma(X) > 0$ 与 $\sigma(Y) > 0$，则 $X$ 与 $Y$ 的相关系数定义为

$$\operatorname{Corr}(X, Y) = \frac{\operatorname{cov}(X, Y)}{\sigma(X)\sigma(Y)}$$

可以把它粗略地理解为「先把 $X$、$Y$ 各自标准化，再取协方差」，因此它继承了协方差的符号，同时摆脱了量纲。相关系数比协方差更有用，原因在于：如下定理所示，它永远落在 $-1$ 与 $+1$ 之间，于是不同问题算出的相关系数之间才有了可比性。

**定理 22.1。** 对任意满足 $\sigma(X) > 0$、$\sigma(Y) > 0$ 的随机变量 $X, Y$，有

$$-1 \le \operatorname{Corr}(X, Y) \le +1$$

证明的思路：把 $X, Y$ 都换成标准化随机变量，问题就化为研究 $\tilde{X}\tilde{Y}$——一个均值为 $0$、绝对值不超过 $1$ 的量。

**证明。** 记 $\mathbb{E}[X] = \mu_X$、$\mathbb{E}[Y] = \mu_Y$，并按第 1 节定义 $\tilde{X} = \frac{X - \mu_X}{\sigma(X)}$、$\tilde{Y} = \frac{Y - \mu_Y}{\sigma(Y)}$。由第 1 节的计算，$\mathbb{E}[\tilde{X}^2] = \mathbb{E}[\tilde{Y}^2] = 1$。完全平方是非负的，于是对 $\tilde{X} - \tilde{Y}$ 与 $\tilde{X} + \tilde{Y}$ 分别有

$$0 \le \mathbb{E}\big[(\tilde{X} - \tilde{Y})^2\big] = \mathbb{E}[\tilde{X}^2] + \mathbb{E}[\tilde{Y}^2] - 2\,\mathbb{E}[\tilde{X}\tilde{Y}] = 2 - 2\,\mathbb{E}[\tilde{X}\tilde{Y}]$$

$$0 \le \mathbb{E}\big[(\tilde{X} + \tilde{Y})^2\big] = \mathbb{E}[\tilde{X}^2] + \mathbb{E}[\tilde{Y}^2] + 2\,\mathbb{E}[\tilde{X}\tilde{Y}] = 2 + 2\,\mathbb{E}[\tilde{X}\tilde{Y}]$$

两式分别给出 $\mathbb{E}[\tilde{X}\tilde{Y}] \le 1$ 与 $\mathbb{E}[\tilde{X}\tilde{Y}] \ge -1$，合并即得 $-1 \le \mathbb{E}[\tilde{X}\tilde{Y}] \le +1$。另一方面，把相关系数的定义展开：

$$\operatorname{Corr}(X, Y) = \frac{\operatorname{cov}(X, Y)}{\sigma(X)\sigma(Y)} = \frac{\mathbb{E}\big[(X - \mu_X)(Y - \mu_Y)\big]}{\sigma(X)\sigma(Y)} = \mathbb{E}[\tilde{X}\tilde{Y}]$$

两相比较，即得 $-1 \le \operatorname{Corr}(X, Y) \le +1$。证毕。

上述证明还揭示了相关系数取到边界值 $\pm 1$ 的含义。$\operatorname{Corr}(X, Y) = +1$ 当且仅当 $\mathbb{E}[(\tilde{X} - \tilde{Y})^2] = 0$；而一个非负随机变量的期望为零，意味着它本身以概率 $1$ 等于零，故以概率 $1$ 有 $\tilde{X} = \tilde{Y}$。类似地，$\operatorname{Corr}(X, Y) = -1$ 当且仅当 $\mathbb{E}[(\tilde{X} + \tilde{Y})^2] = 0$，即以概率 $1$ 有 $\tilde{X} = -\tilde{Y}$。翻译回原始的随机变量 $X, Y$，这意味着：若 $\operatorname{Corr}(X, Y) = \pm 1$，则存在常数 $a$ 与 $b$，使得以概率 $1$ 有

$$Y = aX + b$$

其中当 $\operatorname{Corr}(X, Y) = +1$ 时 $a > 0$，当 $\operatorname{Corr}(X, Y) = -1$ 时 $a < 0$。（$a, b$ 的值由 $\mu_X, \mu_Y, \sigma(X), \sigma(Y)$ 决定；特别地，按 $\operatorname{Corr}(X, Y) = \pm 1$ 分别有 $a = \pm\frac{\sigma(Y)}{\sigma(X)}$。）也就是说，此时 $X$ 与 $Y$ 顶多相差一个缩放因子与一个平移——这正是「完全线性相关」的含义。这也解释了相关系数为何不受单位换算影响：把 $X$ 的单位换成 $X' = cX$（$c > 0$），协方差按 $c$ 缩放，标准差也按 $c$ 缩放，比值纹丝不动。

反过来，只要 $X$ 与 $Y$ 不是这种完全的线性关系，相关系数就严格落在 $(-1, 1)$ 之内；其绝对值越接近 $1$，两个随机变量就越接近于满足某个线性关系。结合第 1 节的观点：相关系数本质上就是标准化随机变量 $\tilde{X}$ 与 $\tilde{Y}$ 的协方差（也是它们的乘积期望），「标准化」这一步把关联强度放到了一个对所有随机变量都统一的 $[-1, 1]$ 尺度上。
