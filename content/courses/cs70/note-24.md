# 讲义 24：连续概率分布

> 本页翻译整理自 UC Berkeley CS70 官方讲义（© UC Berkeley Regents，eecs70.org），仅供协会内部非商业学习使用；非官方翻译，原文笔误处附「译注」说明。

## 引言

到目前为止，我们只讨论过离散样本空间 $\Omega$，其中样本点 $\omega \in \Omega$ 的数量要么有限、要么可数无穷（例如整数集）。相应地，我们只能谈论离散随机变量——只能取有限个或可数无穷多个值的随机变量。但在现实生活中，许多希望用概率建模的量是实值的：例如粒子在盒子中的位置、某一事件发生的时刻、陨石的飞行方向等。本讲讨论如何把前面在离散情形中学到的概念推广到连续情形。我们将看到，只要搭好正确的框架，一切都会以自然的方式平移过来。这一框架涉及一些初等微积分，但（就本讲的讨论深度而言）并不可怕。

## 连续均匀概率空间

假设我们转动一个「幸运轮」，并记录指针停在外缘圆周上的位置。设圆周长为 $\ell$ 且轮子无偏，则指针位置应当等可能地取实区间 $[0, \ell]$ 中的任何值（原书脚注 1：稍后会看到，考虑闭区间 $[0, \ell]$ 还是半开区间 $[0, \ell)$ 并无影响）。如何用概率空间为这个实验建模？

不妨先设想对应的离散情形：指针只能停在轮子外缘均匀分布的 $m$ 个位置上（若 $m$ 很大，它在某种意义上已接近连续情形——连续情形可看作 $m \to \infty$ 的极限）。这时我们用下面的离散样本空间与均匀概率建模：

$$\Omega = \left\{0,\ \frac{\ell}{m},\ \frac{2\ell}{m},\ \ldots,\ \frac{(m-1)\ell}{m}\right\}, \qquad \mathbb{P}[\omega] = \frac{1}{m}$$

然而在连续情形，照搬这套做法会碰壁。如果让 $\omega$ 取遍 $[0, \ell]$ 中的所有实数，那么每个 $\mathbb{P}[\omega]$ 该赋什么值？由均匀性，所有 $\omega$ 的概率应当相同；可只要给 $\mathbb{P}[\omega]$ 赋任何正值，由于 $\Omega$ 中有无穷多个点，所有概率之和就会是 $\infty$！于是只能令 $\mathbb{P}[\omega] = 0$ 对一切 $\omega \in \Omega$ 成立。可如果每个样本点的概率都是零，我们就无法给任何事件赋予有意义的概率了。

解决办法是转而考察区间。任取 $[a, b] \subseteq [0, \ell]$（$b > a$）：能否给这个区间赋一个非零的概率？由于 $[0, \ell]$ 上的总概率必须为 1，且我们想要均匀，区间 $[a, b]$ 的概率的合理取值是：

$$\mathbb{P}\big[[a, b]\big] = \frac{\text{length of } [a, b]}{\text{length of } [0, \ell]} = \frac{b-a}{\ell}$$

换句话说，区间的概率与其长度成正比。注意区间是样本空间 $\Omega$ 的子集，因此是事件。与离散概率中我们给样本空间中的**点**赋概率不同，连续概率中我们给某些基本事件（这里是区间）赋概率。那么其他事件的概率呢？指定了区间的概率，也就指定了任何能写成（有限个或可数无穷个）区间不交并的事件 $E = \bigcup_i E_i$ 的概率：$\mathbb{P}[E] = \sum_i \mathbb{P}[E_i]$，与离散情形的做法类似。例如，指针停在轮子第一象限或第三象限的概率是 $\frac{\ell/4}{\ell} + \frac{\ell/4}{\ell} = \frac{1}{2}$。对一切实用目的而言，这样的事件已经够用了。（原书脚注 2：哪些事件能被赋予良定义的概率，其严格处理需要测度论，超出本课程范围。）

## 连续随机变量

回忆在离散情形中，我们通常直接操作随机变量及其分布，而不是直接操作概率空间和事件。最简单的连续随机变量的例子，就是上面幸运轮指针的位置 $X$：它服从 $[0, \ell]$ 上的均匀分布。那么，连续随机变量的分布应该如何精确定义？离散情形中，随机变量 $X$ 的分布由对每个可能取值 $a$ 指定概率 $\mathbb{P}[X = a]$ 来描述；但对指针位置这个随机变量，对每个 $a$ 都有 $\mathbb{P}[X = a] = 0$，于是我们又碰到了与定义概率空间时相同的困难。

解决办法也一样：不指定 $\mathbb{P}[X = a]$，改为对一切区间 $[a, b]$ 指定 $\mathbb{P}[a \le X \le b]$（原书脚注 3：区间端点 $a$、$b$ 是否包含进来无关紧要——因为 $\mathbb{P}[X = a] = \mathbb{P}[X = b] = 0$，故 $\mathbb{P}[a < X < b] = \mathbb{P}[a \le X \le b]$）。要把这件事形式化，需要引入**概率密度函数**（probability density function，简称 density 或 p.d.f.）的概念。

**定义 24.1（概率密度函数）。** 实值随机变量 $X$ 的概率密度函数是满足下列两条性质的函数 $f \colon \mathbb{R} \to \mathbb{R}$：

1. $f$ 非负：对一切 $x \in \mathbb{R}$ 有 $f(x) \ge 0$。
2. $f$ 的总积分等于 1：$\int_{-\infty}^{\infty} f(x)\,\mathrm{d}x = 1$。

则 $X$ 的分布由下式给出：对一切 $a < b$，

$$\mathbb{P}[a \le X \le b] = \int_a^b f(x)\,\mathrm{d}x$$

来细看这个定义。定积分就是曲线 $f$ 在 $a$、$b$ 之间围出的面积，因此 $f$ 的角色类似于我们为展示离散随机变量的分布而画的「直方图」。$f$ 非负这一条件保证每个事件的概率非负；$f$ 的总积分等于 1 这一条件保证它定义了一个合法的概率分布，因为随机变量 $X$ 必须取实数值：

$$\mathbb{P}[X \in \mathbb{R}] = \mathbb{P}[-\infty < X < \infty] = \int_{-\infty}^{\infty} f(x)\,\mathrm{d}x = 1$$

例如，幸运轮随机变量 $X$ 服从 $[0, \ell]$ 上的均匀分布，这意味着 $X$ 的密度 $f$ 在该区间之外取零：对 $x < 0$ 与 $x > \ell$ 有 $f(x) = 0$。在区间 $[0, \ell]$ 内部我们想要分布均匀，于是应取 $f$ 为常数 $f(x) = c$（$0 \le x \le \ell$）。常数 $c$ 由总积分等于 1 的要求确定：

$$1 = \int_{-\infty}^{\infty} f(x)\,\mathrm{d}x = \int_0^{\ell} c\,\mathrm{d}x = c\ell$$

解得 $c = \frac{1}{\ell}$。因此 $[0, \ell]$ 上均匀分布的密度为

$$f(x) = \begin{cases} 1/\ell, & 0 \le x \le \ell, \\ 0, & \text{otherwise} \end{cases}$$

**注记。** 按照上面的「直方图」类比，很容易把 $f(x)$ 当成某种「概率」。但 $f(x)$ 本身并不对应任何事件的概率！特别地，并不要求 $f(x) \le 1$。例如 $[0, \ell]$ 上均匀分布的密度在 $\ell = \frac{1}{2}$ 时为 $f(x) = \frac{1}{1/2} = 2$（$0 \le x \le \frac{1}{2}$），大于 1。要把密度 $f(x)$ 与概率联系起来，需要看 $x$ 附近一个很小的区间 $[x, x+\mathrm{d}x]$：

$$\mathbb{P}[x \le X \le x+\mathrm{d}x] = \int_x^{x+\mathrm{d}x} f(z)\,\mathrm{d}z \approx f(x)\,\mathrm{d}x$$

因此可以把 $f(x)$ 理解为 $x$ 附近的「单位长度概率」（probability per unit length）。

### 累积分布函数

对连续随机变量 $X$，讨论常常从**累积分布函数**（cumulative distribution function，c.d.f.）$F(x) = \mathbb{P}[X \le x]$ 开始。它与 $X$ 的概率密度函数 $f(x)$ 关系密切：

$$F(x) = \mathbb{P}[X \le x] = \int_{-\infty}^{x} f(z)\,\mathrm{d}z$$

因此，可以用 c.d.f. $F(x)$ 来描述随机变量 $X$，再由它得到概率密度函数：

$$f(x) = \frac{\mathrm{d}F(x)}{\mathrm{d}x}$$

要与离散概率建立联系，可以把连续随机变量 $X$ 近似为「落在实直线上可数无穷多个长度为 $\mathrm{d}x$ 的区间之一」的概率集合，即概率 $\mathbb{P}[x_k < X \le x_k + \mathrm{d}x]$（$x_k = k\,\mathrm{d}x$，$k \in \mathbb{Z}$）。在这一视角下 $\mathbb{P}[X \le x_i] = \sum_{j \le i} \mathbb{P}[x_j < X \le x_j + \mathrm{d}x]$，与概率密度函数 $f(x)$ 联系起来就是：

$$F(x_i) = \mathbb{P}[X \le x_i] \approx \sum_{j \le i} f(x_j)\,\mathrm{d}x$$

到这里微积分登场了：上式右边正是黎曼和。令 $\mathrm{d}x$ 趋于零取极限，就得到前面的积分表达式。

### 期望与方差

与离散情形类似，连续随机变量的期望定义如下。

**定义 24.2（期望）。** 连续随机变量 $X$（密度为 $f$）的期望为

$$\mathbb{E}[X] = \int_{-\infty}^{\infty} x f(x)\,\mathrm{d}x$$

积分在这里扮演了离散公式 $\mathbb{E}[X] = \sum_a a\,\mathbb{P}[X = a]$ 中求和的角色。类似地，方差定义如下。

**定义 24.3（方差）。** 连续随机变量 $X$（密度为 $f$）的方差为

$$\mathrm{Var}(X) = \mathbb{E}\!\left[(X-\mathbb{E}[X])^2\right] = \int_{-\infty}^{\infty} x^2 f(x)\,\mathrm{d}x - \left(\int_{-\infty}^{\infty} x f(x)\,\mathrm{d}x\right)^2$$

### 例子：[0, ℓ] 上的均匀分布

设 $X$ 是 $[0, \ell]$ 上的均匀随机变量。直观上，它的期望应为中点 $\frac{\ell}{2}$。用定义计算验证：

$$\mathbb{E}[X] = \int_0^{\ell} x\cdot\frac{1}{\ell}\,\mathrm{d}x = \left.\frac{x^2}{2\ell}\right|_0^{\ell} = \frac{\ell}{2}$$

与直观一致。再利用方差的定义以及 $\mathbb{E}[X] = \frac{\ell}{2}$ 计算方差：

$$\mathrm{Var}(X) = \int_0^{\ell} \frac{x^2}{\ell}\,\mathrm{d}x - \left(\frac{\ell}{2}\right)^2 = \left.\frac{x^3}{3\ell}\right|_0^{\ell} - \frac{\ell^2}{4} = \frac{\ell^2}{3} - \frac{\ell^2}{4} = \frac{\ell^2}{12}$$

这里的因子 $\frac{1}{12}$ 不太直观，但方差与 $\ell^2$ 成正比并不出人意料。与离散的对应分布一样，均匀分布的方差较大。

### 联合密度

回忆离散随机变量 $X$、$Y$ 的联合分布由所有可能取值 $a$、$c$ 的概率 $\mathbb{P}[X = a,\ Y = c]$ 刻画。类似地，若 $X$、$Y$ 是连续随机变量，其联合分布由所有 $a \le b$、$c \le d$ 的概率 $\mathbb{P}[a \le X \le b,\ c \le Y \le d]$ 刻画。而且，正如 $X$ 的分布可以用密度函数刻画，$X$ 与 $Y$ 的联合分布也可以用它们的**联合密度**刻画。

**定义 24.4（联合密度）。** 随机变量 $X$ 与 $Y$ 的联合密度函数是满足下列两条性质的函数 $f \colon \mathbb{R}^2 \to \mathbb{R}$：

1. $f$ 非负：对一切 $x, y \in \mathbb{R}$ 有 $f(x, y) \ge 0$。
2. $f$ 的总二重积分等于 1：$\int_{-\infty}^{\infty}\!\int_{-\infty}^{\infty} f(x,y)\,\mathrm{d}x\,\mathrm{d}y = 1$。

则 $X$ 与 $Y$ 的联合分布由下式给出：对一切 $a \le b$、$c \le d$，

$$\mathbb{P}[a \le X \le b,\ c \le Y \le d] = \int_c^d\!\int_a^b f(x,y)\,\mathrm{d}x\,\mathrm{d}y$$

与 (2) 式类似，通过 $(x, y)$ 附近一个很小的方块 $[x, x+\mathrm{d}x] \times [y, y+\mathrm{d}y]$，可以把联合密度 $f(x, y)$ 与概率联系起来：

$$\mathbb{P}[x \le X \le x+\mathrm{d}x,\ y \le Y \le y+\mathrm{d}y] = \int_y^{y+\mathrm{d}y}\!\int_x^{x+\mathrm{d}x} f(u,v)\,\mathrm{d}u\,\mathrm{d}v \approx f(x,y)\,\mathrm{d}x\,\mathrm{d}y$$

因此可以把 $f(x, y)$ 理解为 $(x, y)$ 附近的「单位面积概率」（probability per unit area）。与离散随机变量的联合分布一样，可以为连续随机变量定义**边际密度**与**条件密度**。

### 边际密度与条件密度

**定义 24.5（边际密度与条件密度）。** 设 $X$、$Y$ 的联合密度函数为 $f_{X,Y}(x,y)$。$X$ 的边际密度函数为

$$f_X(x) = \int_{-\infty}^{\infty} f(x,y)\,\mathrm{d}y$$

类似地，$Y$ 的边际密度函数为

$$f_Y(y) = \int_{-\infty}^{\infty} f(x,y)\,\mathrm{d}x$$

而条件密度函数 $f_{Y|X}(x,y)$ 定义为：在事件 $X = x$ 的条件下 $Y$ 的密度，即

$$f_{Y|X}(x,y) = \frac{f_{X,Y}(x,y)}{f_X(x)}$$

上面的积分把 $X$、$Y$ 的联合密度「积掉一个变量」，得到只关于 $X$（或 $Y$）的密度函数；条件密度函数 $f_{Y|X}(x,y)$ 则是在事件 $X = x$ 条件下 $Y$ 的密度函数。回忆事件 $B$ 在 $A$ 条件下的概率为 $\mathbb{P}[B \mid A] = \frac{\mathbb{P}[A \cap B]}{\mathbb{P}[A]}$。对连续随机变量 $X$、$Y$，事件 $B$ 对应 $Y \in [y, y+\mathrm{d}y]$，事件 $A$ 对应 $X \in [x, x+\mathrm{d}x]$。用 (4) 式代入 $\mathbb{P}[A \cap B] \approx f_{X,Y}(x,y)\,\mathrm{d}x\,\mathrm{d}y$ 与 $\mathbb{P}[A] \approx f_X(x)\,\mathrm{d}x$，得

$$\mathbb{P}[Y \in [y, y+\mathrm{d}y] \mid X \in [x, x+\mathrm{d}x]] \approx \frac{f_{X,Y}(x,y)\,\mathrm{d}x\,\mathrm{d}y}{f_X(x)\,\mathrm{d}x} = \frac{f_{X,Y}(x,y)}{f_X(x)}\,\mathrm{d}y$$

两边除以 $\mathrm{d}y$ 就得到 $Y$ 在 $X$ 条件下的条件密度；这一步可以用极限严格化。

### 独立性

回忆两个离散随机变量 $X$、$Y$ 称为独立，是指对一切可能取值 $a$、$c$，事件 $X = a$ 与 $Y = c$ 都独立。连续随机变量有类似的定义。

**定义 24.6（连续随机变量的独立性）。** 两个连续随机变量 $X$、$Y$ 独立，是指对一切 $a \le b$、$c \le d$，事件 $a \le X \le b$ 与 $c \le Y \le d$ 都独立：

$$\mathbb{P}[a \le X \le b,\ c \le Y \le d] = \mathbb{P}[a \le X \le b]\cdot\mathbb{P}[c \le Y \le d]$$

这个定义对独立随机变量的联合密度说明了什么？用 (4) 式把联合密度与概率联系起来，对很小的 $\mathrm{d}x$、$\mathrm{d}y$：

$$f(x,y)\,\mathrm{d}x\,\mathrm{d}y \approx \mathbb{P}[x \le X \le x+\mathrm{d}x]\cdot\mathbb{P}[y \le Y \le y+\mathrm{d}y] \approx f_X(x)\,\mathrm{d}x \cdot f_Y(y)\,\mathrm{d}y = f_X(x)f_Y(y)\,\mathrm{d}x\,\mathrm{d}y$$

其中 $f_X$、$f_Y$ 分别是 $X$、$Y$ 的（边际）密度。于是得到下面的结果。

**定理 24.1。** 独立随机变量 $X$、$Y$ 的联合密度等于边际密度的乘积：

$$f(x,y) = f_X(x)f_Y(y) \quad \text{for all } x, y \in \mathbb{R}$$

**练习（原书）。** 证明：若 $X$、$Y$ 独立，则 $f_{Y|X}(x,y) = f_Y(y)$。

### 全概率公式

有了条件密度，就可以像离散概率一样定义全概率公式。回忆离散概率中对事件 $A$ 的全概率公式：

$$\mathbb{P}[A] = \sum_x \mathbb{P}[A \mid X = x]\,\mathbb{P}[X = x]$$

换成连续随机变量，全概率公式定义为

$$\mathbb{P}[A] = \int_{-\infty}^{\infty} \mathbb{P}[A \mid X = x]\,f_X(x)\,\mathrm{d}x$$

现在设事件 $A$ 为 $y \le Y \le y+\mathrm{d}y$，其中 $Y$ 是另一个连续随机变量。回忆概率 $\mathbb{P}[y \le Y \le y+\mathrm{d}y]$ 可近似为 $f_Y(y)\,\mathrm{d}y$；条件概率 $\mathbb{P}[y \le Y \le y+\mathrm{d}y \mid X = x]$ 类似地可近似为 $f_{Y|X}(x,y)\,\mathrm{d}y$。于是

$$f_Y(y)\,\mathrm{d}y \approx \int_{-\infty}^{\infty} \left(f_{Y|X}(x,y)\,\mathrm{d}y\right) f_X(x)\,\mathrm{d}x$$

两边除以 $\mathrm{d}y$：

$$f_Y(y) = \int_{-\infty}^{\infty} f_{Y|X}(x,y)\,f_X(x)\,\mathrm{d}x$$

这就是离散情形全概率公式在连续情形的对应物。注意它也可以看作利用条件密度的定义来计算边际密度：

$$f_Y(y) = \int_{-\infty}^{\infty} f_{X,Y}(x,y)\,\mathrm{d}x = \int_{-\infty}^{\infty} f_{Y|X}(x,y)\,f_X(x)\,\mathrm{d}x$$

## 指数分布

我们已经见过一种重要的连续分布——均匀分布。本节和下一讲将再介绍两种：指数分布与正态（高斯）分布。这三种分布覆盖了应用中出现的绝大多数连续随机变量。

指数分布是我们已经学过的几何分布的连续版本。回忆几何分布描述「抛硬币直到第一次出现正面所需的次数」，它只有一个参数 $p$——硬币偏向正面的概率。当然，在真实应用中，我们通常不是在等硬币抛出正面，而是在等一个系统失效、一个闹钟响起、一次实验成功，等等。

在这类应用中，我们面对的往往不是离散事件或离散时间，而是**连续时间**：比如等一个苹果从树上掉下来——它可能在任意时刻掉落，而不必等到离散时钟的某个刻度。这种情形自然地由指数分布来建模。

**定义 24.7（指数分布）。** 对 $\lambda > 0$，密度为

$$f(x) = \begin{cases} \lambda e^{-\lambda x}, & x \ge 0, \\ 0, & \text{otherwise} \end{cases}$$

的连续随机变量 $X$ 称为参数 $\lambda$ 的指数随机变量，记作 $X \sim \mathrm{Exp}(\lambda)$。按定义 $f(x)$ 非负；此外可以验证它满足总积分等于 1 的要求：

$$\int_{-\infty}^{\infty} f(x)\,\mathrm{d}x = \int_0^{\infty} \lambda e^{-\lambda x}\,\mathrm{d}x = \left.-e^{-\lambda x}\right|_0^{\infty} = 1$$

所以 $f(x)$ 确实是合法的概率密度函数。原书 Figure 1 画出了 $\lambda = 0.5, 1, 2$ 时指数分布的密度曲线：密度随 $x$ 递减；$\lambda$ 越大，衰减越快，概率质量越集中在 $0$ 附近。

### 指数随机变量的期望与方差

现在计算 $X \sim \mathrm{Exp}(\lambda)$ 的期望与方差。

**定理 24.2。** 设 $X$ 是参数 $\lambda > 0$ 的指数随机变量，则

$$\mathbb{E}[X] = \frac{1}{\lambda}, \qquad \mathrm{Var}(X) = \frac{1}{\lambda^2}$$

**证明。** 用分部积分计算期望：

$$\mathbb{E}[X] = \int_{-\infty}^{\infty} x f(x)\,\mathrm{d}x = \int_0^{\infty} \lambda x e^{-\lambda x}\,\mathrm{d}x = \left.-x e^{-\lambda x}\right|_0^{\infty} + \int_0^{\infty} e^{-\lambda x}\,\mathrm{d}x = 0 + \left.\frac{-e^{-\lambda x}}{\lambda}\right|_0^{\infty} = \frac{1}{\lambda}$$

计算方差前，先用分部积分求 $\mathbb{E}[X^2]$：

$$\mathbb{E}[X^2] = \int_{-\infty}^{\infty} x^2 f(x)\,\mathrm{d}x = \int_0^{\infty} \lambda x^2 e^{-\lambda x}\,\mathrm{d}x = \left.-x^2 e^{-\lambda x}\right|_0^{\infty} + 2\int_0^{\infty} x e^{-\lambda x}\,\mathrm{d}x = 0 + \frac{2}{\lambda}\,\mathbb{E}[X] = \frac{2}{\lambda^2}$$

于是方差为

$$\mathrm{Var}(X) = \mathbb{E}[X^2] - \left(\mathbb{E}[X]\right)^2 = \frac{2}{\lambda^2} - \frac{1}{\lambda^2} = \frac{1}{\lambda^2}$$

得证。

### 作为几何分布的连续时间类比

与几何分布一样，指数分布只有一个参数 $\lambda$，它刻画事件发生的「速率」。注意指数分布满足：对任意 $t \ge 0$，

$$\mathbb{P}[X > t] = \int_t^{\infty} \lambda e^{-\lambda x}\,\mathrm{d}x = \left.-e^{-\lambda x}\right|_t^{\infty} = e^{-\lambda t}$$

换句话说，「等待事件发生的时间超过 $t$」的概率是 $e^{-\lambda t}$——一个以速率 $\lambda$ 指数衰减的量。现在考虑一个离散时间设定：每 $\delta$ 秒做一次试验（$\delta$ 很小——实际上我们将令 $\delta \to 0$ 使时间「连续化」），成功概率为 $p = \lambda\delta$。让成功概率与 $\delta$ 成正比是有道理的：它对应「单位时间内的成功率固定」这一自然假设，这个固定的率就是 $\lambda = p/\delta$。在离散设定中，直到首次成功的试验次数服从参数 $p$ 的几何分布；于是若令随机变量 $Y$ 表示首次成功所需的**时间**（秒），则对任意整数 $k \ge 0$ 有

$$\mathbb{P}[Y > k\delta] = (1-p)^k = (1-\lambda\delta)^k$$

因而对任意 $t > 0$，

$$\mathbb{P}[Y > t] = (1-\lambda\delta)^{t/\delta} \approx e^{-\lambda t}$$

最后的近似在固定 $\lambda$、$t$ 并令 $\delta \to 0$ 时成立（这里忽略了把 $t/\delta$ 取整的细节，反正我们只取近似）。与指数分布的尾概率公式比较可见，这个分布与参数 $\lambda$ 的指数分布形式相同。因此可以把指数分布看作几何分布的连续时间类比：参数 $p$（每次试验的成功概率）换成了参数 $\lambda$（单位时间的成功概率）。不过要注意，$\lambda$ 并不受「不超过 1」的限制。
