# 讲次 24：正态分布与中心极限定理

> 本页翻译整理自 UC Berkeley CS70 官方讲义（© UC Berkeley Regents，eecs70.org），仅供协会内部非商业学习使用；非官方翻译，原文笔误处附「译注」说明。

## 正态分布

我们要讨论的另一种连续分布，也是应用中到目前为止最常见的一种，称为**正态分布**（normal distribution），又叫**高斯分布**（Gaussian distribution）。它有两个参数 $\mu$ 与 $\sigma^2$，分别是该分布的均值与方差。

**定义 25.1（正态分布）。** 对任意 $\mu \in \mathbb{R}$ 与 $\sigma > 0$，若连续随机变量 $X$ 的概率密度函数（p.d.f.）为

$$f(x) = \frac{1}{\sqrt{2\pi\sigma^2}}\, e^{-(x-\mu)^2/(2\sigma^2)}$$

则称 $X$ 为参数 $\mu$ 与 $\sigma^2$ 的**正态随机变量**，记作 $X \sim N(\mu, \sigma^2)$。在特例 $\mu = 0$、$\sigma = 1$ 下，称 $X$ 服从**标准正态分布**。先来检验这确实是概率密度函数的合法定义。由定义式显然有 $f(x) \ge 0$；再验证概率的积分等于 1（我们把这一恒等式记作 (1)）：

$$\int_{-\infty}^{\infty} f(x)\,\mathrm{d}x = \frac{1}{\sqrt{2\pi\sigma^2}} \int_{-\infty}^{\infty} e^{-(x-\mu)^2/(2\sigma^2)}\,\mathrm{d}x = 1$$

这一积分为 1 的事实是（多元）积分学中的标准练习（译注：原文此处将 “multivariable” 误拼作 “mutivariable”，系官方原文拼写笔误，本页按正确拼写处理），也可以在任何一本概率教材或网上查到该结果。

密度函数 $f$ 的图像是经典的「钟形曲线」：中心在（并关于）$x = \mu$，「宽度」由 $\sigma$ 决定。官方讲义图 1 画出了若干组不同 $\mu$、$\sigma^2$ 取值下的正态密度曲线，可以看到它们的形状非常相似。事实上，正态分布关于平移与缩放有一个非常好的性质。

**引理 25.1。** 若 $X \sim N(\mu, \sigma^2)$，则 $Y = \dfrac{X-\mu}{\sigma} \sim N(0, 1)$；等价地，若 $Y \sim N(0, 1)$，则 $X = \sigma Y + \mu \sim N(\mu, \sigma^2)$。

**证明。** 设 $X \sim N(\mu, \sigma^2)$，我们来计算 $Y = \dfrac{X-\mu}{\sigma}$ 的分布：

$$\mathbb{P}[a \le Y \le b] = \mathbb{P}[\sigma a + \mu \le X \le \sigma b + \mu] = \frac{1}{\sqrt{2\pi\sigma^2}} \int_{\sigma a + \mu}^{\sigma b + \mu} e^{-(x-\mu)^2/(2\sigma^2)}\,\mathrm{d}x = \frac{1}{\sqrt{2\pi}} \int_a^b e^{-y^2/2}\,\mathrm{d}y$$

其中最后一步是对积分做换元 $x = \sigma y + \mu$。于是 $Y$ 确实服从标准正态分布。注意 $Y$ 只是把 $X$ 平移原点到 $\mu$、再按 $\sigma$ 缩放的结果。$\blacksquare$

### 正态随机变量的均值与方差

现在计算正态随机变量的期望与方差。

**定理 25.1。** 对 $X \sim N(\mu, \sigma^2)$：

$$\mathbb{E}[X] = \mu, \qquad \operatorname{Var}(X) = \sigma^2$$

**证明。** 先考虑特例 $X \sim N(0, 1)$。按定义，其期望为

$$\mathbb{E}[X] = \int_{-\infty}^{\infty} x f(x)\,\mathrm{d}x = \frac{1}{\sqrt{2\pi}} \int_{-\infty}^{\infty} x e^{-x^2/2}\,\mathrm{d}x = \frac{1}{\sqrt{2\pi}} \left(\int_{-\infty}^{0} x e^{-x^2/2}\,\mathrm{d}x + \int_{0}^{\infty} x e^{-x^2/2}\,\mathrm{d}x\right) = 0$$

最后一步是因为函数 $e^{-x^2/2}$ 关于 $x = 0$ 对称，所以两个积分只差一个符号。对方差，有

$$\operatorname{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2 = \frac{1}{\sqrt{2\pi}} \int_{-\infty}^{\infty} x^2 e^{-x^2/2}\,\mathrm{d}x = \frac{1}{\sqrt{2\pi}} \left(-x e^{-x^2/2} \Big|_{-\infty}^{\infty} + \int_{-\infty}^{\infty} e^{-x^2/2}\,\mathrm{d}x\right) = \frac{1}{\sqrt{2\pi}} \int_{-\infty}^{\infty} e^{-x^2/2}\,\mathrm{d}x = 1$$

这里第一行用到了 $\mathbb{E}[X] = 0$；第二行用分部积分；最后一行用了 (1) 式在 $\mu = 0$、$\sigma = 1$ 时的特例。所以标准正态分布的期望为 $\mathbb{E}[X] = 0 = \mu$、方差为 $\operatorname{Var}(X) = 1 = \sigma^2$。

再考虑一般情形 $X \sim N(\mu, \sigma^2)$。由引理 25.1，$Y = \dfrac{X-\mu}{\sigma}$ 是标准正态随机变量，所以如上所证 $\mathbb{E}[Y] = 0$、$\operatorname{Var}(Y) = 1$。于是可以从 $Y$ 的期望与方差直接读出 $X$ 的期望与方差。对期望，由线性性得

$$0 = \mathbb{E}[Y] = \mathbb{E}\!\left[\frac{X-\mu}{\sigma}\right] = \frac{\mathbb{E}[X]-\mu}{\sigma}$$

从而 $\mathbb{E}[X] = \mu$。对方差有

$$1 = \operatorname{Var}(Y) = \operatorname{Var}\!\left(\frac{X-\mu}{\sigma}\right) = \frac{\operatorname{Var}(X)}{\sigma^2}$$

从而 $\operatorname{Var}(X) = \sigma^2$。$\blacksquare$

结论就是：正态分布的期望是 $\mu$、方差是 $\sigma^2$。这也解释了参数记号 $\mu$ 与 $\sigma^2$ 的由来。

方差是 $\sigma^2$（从而标准差是 $\sigma$）也印证了前面的说法：$\sigma$ 决定正态分布的「宽度」。具体地，由切比雪夫不等式，分布的一个固定比例落在期望 $\mu$ 距离（比如）$2\sigma$ 的范围之内。

**注记。** 上述分析表明：只需简单的原点平移与缩放，就能把任何正态分布归结为标准正态。因此做正态分布的计算时，对标准正态做一遍就够了。正因如此，教材与网上的数学公式手册通常只收录标准正态密度的数值表；由此，任何正态随机变量 $X \sim N(\mu, \sigma^2)$ 的对应信息都可以从公式

$$\mathbb{P}[X \le a] = \mathbb{P}\!\left[Y \le \frac{a-\mu}{\sigma}\right]$$

读出，其中 $Y$ 是标准正态随机变量。

正态分布在自然科学与社会科学中无处不在，因为它是「对同一随机变量做大量独立观测再取平均」这类汇总数据的标准模型（比如伯克利蚊子的体重，或某次物理实验的结果）。众所周知，这类平均数据倾向于围绕均值呈「钟形」聚集，且观测次数越多，这一定性对应越精确。这一现象的理论解释就是**中心极限定理**，我们将在第 2 节讨论。

### 独立正态随机变量之和

正态分布的一个重要性质是：**独立正态随机变量的和仍然服从正态分布**。先看简单情形：$X$ 与 $Y$ 是独立的标准正态随机变量。此时结论由 $(X, Y)$ 联合分布的**旋转对称性**得出；一般情形则由引理 25.1 的平移缩放性质推出。

**定理 25.2。** 设 $X \sim N(0, 1)$ 与 $Y \sim N(0, 1)$ 是独立的标准正态随机变量，$a, b \in \mathbb{R}$ 是常数。则 $Z = aX + bY \sim N(0, a^2 + b^2)$。

**证明。** 由 $X$ 与 $Y$ 独立，$(X, Y)$ 的联合密度就是边缘密度的乘积：

$$f(x, y) = f(x) \cdot f(y) = \frac{1}{2\pi} e^{-(x^2+y^2)/2}$$

关键的观察是 $f(x, y)$ 关于原点**旋转对称**：$f(x, y)$ 只依赖于 $x^2 + y^2$，也就是点 $(x, y)$ 到原点 $(0, 0)$ 的距离（见官方讲义图 2 的三维示意图）。

因此对平面 $\mathbb{R}^2$ 上绕原点的任意旋转 $T$，有 $f(T(x, y)) = f(x, y)$，从而对任意集合 $A \subseteq \mathbb{R}^2$ 有（记作 (2)）

$$\mathbb{P}[(X,Y) \in A] = \mathbb{P}[(X,Y) \in T(A)]$$

其中 $T$ 是 $\mathbb{R}^2$ 的一个旋转。现在任取 $t \in \mathbb{R}$，有

$$\mathbb{P}[Z \le t] = \mathbb{P}[aX + bY \le t] = \mathbb{P}[(X,Y) \in A]$$

其中 $A$ 是半平面 $\{(x, y) \mid ax + by \le t\}$。边界直线 $ax + by = t$ 到原点的距离为 $d = \dfrac{t}{\sqrt{a^2+b^2}}$。于是（如官方讲义图 3 所示）集合 $A$ 可以旋转成集合

$$T(A) = \left\{(x, y) \mid x \le \frac{t}{\sqrt{a^2+b^2}}\right\}$$

由 (2)，这一旋转不改变概率：

$$\mathbb{P}[Z \le t] = \mathbb{P}[(X,Y) \in A] = \mathbb{P}[(X,Y) \in T(A)] = \mathbb{P}\!\left[X \le \frac{t}{\sqrt{a^2+b^2}}\right] = \mathbb{P}\big[\sqrt{a^2+b^2}\,X \le t\big]$$

由于上式对一切 $t \in \mathbb{R}$ 成立，我们断定 $Z$ 与 $\sqrt{a^2+b^2}\,X$ 同分布。$X$ 服从标准正态分布，故由引理 25.1，$\sqrt{a^2+b^2}\,X$ 服从均值 0、方差 $a^2+b^2$ 的正态分布。于是 $Z = aX + bY$ 也服从均值 0、方差 $a^2+b^2$ 的正态分布。$\blacksquare$

一般情形由引理 25.1 与定理 25.2 立即得出。

**推论 25.1。** 设 $X \sim N(\mu_X, \sigma_X^2)$ 与 $Y \sim N(\mu_Y, \sigma_Y^2)$ 是独立的正态随机变量。则对任意常数 $a, b \in \mathbb{R}$，随机变量 $Z = aX + bY$ 仍服从正态分布，均值为 $\mu = a\mu_X + b\mu_Y$，方差为 $\sigma^2 = a^2\sigma_X^2 + b^2\sigma_Y^2$。

**证明。** 由引理 25.1，$Z_1 = \dfrac{X - \mu_X}{\sigma_X}$ 与 $Z_2 = \dfrac{Y - \mu_Y}{\sigma_Y}$ 是独立的标准正态随机变量。于是可以写

$$Z = aX + bY = a(\mu_X + \sigma_X Z_1) + b(\mu_Y + \sigma_Y Z_2) = (a\mu_X + b\mu_Y) + (a\sigma_X Z_1 + b\sigma_Y Z_2)$$

由定理 25.2，$Z' = a\sigma_X Z_1 + b\sigma_Y Z_2$ 服从正态分布，均值为 0、方差为 $\sigma^2 = a^2\sigma_X^2 + b^2\sigma_Y^2$。由于 $\mu = a\mu_X + b\mu_Y$ 是常数，由引理 25.1，$Z = \mu + Z'$ 是均值为 $\mu$、方差为 $\sigma^2$ 的正态随机变量，得证。$\blacksquare$

## 中心极限定理

回忆前面讲义中对 i.i.d. 随机变量序列 $\{X_i\}$ 的**大数定律**：它说的是，样本平均值 $\dfrac{S_n}{n}$（其中 $S_n = \sum_{i=1}^{n} X_i$）偏离均值的任何偏差 $\varepsilon > 0$——无论多小——的概率，都随平均值中观测数 $n \to \infty$ 而趋于 0。也就是说，只要把 $n$ 取得足够大，任何给定偏差出现的概率都可以压到任意小。

实际上我们能说的远比大数定律强：样本平均值 $\dfrac{S_n}{n}$ 的分布，在 $n$ 足够大时，看起来就像一个均值为 $\mu$、方差为 $\dfrac{\sigma^2}{n}$ 的正态分布。（当然，我们早就知道 $\dfrac{S_n}{n}$ 的均值与方差正是这两个数；关键在于**分布本身变成了正态分布**！）标准差随 $n$ 减小（确切地说，按 $\dfrac{\sigma}{\sqrt{n}}$ 的速度）意味着分布收缩成 $\mu$ 处的一个尖峰。

回忆上一节：正态分布的密度是以均值 $\mu$ 为中心的对称钟形曲线，其高度与宽度由标准差 $\sigma$ 决定。具体地：在均值 $x = \mu$ 处的高度是 $\dfrac{1}{\sqrt{2\pi\sigma^2}} \approx \dfrac{0.4}{\sigma}$；50% 的质量落在均值两侧宽 $0.67\sigma$ 的区间内，99.7% 落在两侧宽 $3\sigma$ 的区间内。（注意：要取到正确的尺度，偏差是按 $\sigma$ 而不是 $\sigma^2$ 的量级来衡量的。）

为了把中心极限定理表述精确（使极限分布是一个固定的、不随 $n$ 变化的分布），我们把 $\dfrac{S_n}{n}$ 标准化为

$$\frac{S_n/n - \mu}{\sigma/\sqrt{n}} = \frac{S_n - n\mu}{\sigma\sqrt{n}}$$

中心极限定理于是说：$\dfrac{S_n - n\mu}{\sigma\sqrt{n}}$ 的分布收敛到标准正态分布。

**定理 25.3（中心极限定理）。** 设 $X_1, X_2, \ldots$ 是一列 i.i.d. 随机变量，具有公共的有限期望 $\mathbb{E}[X_i] = \mu$ 与有限方差 $\operatorname{Var}(X_i) = \sigma^2$。令 $S_n = \sum_{i=1}^{n} X_i$。则 $\dfrac{S_n - n\mu}{\sigma\sqrt{n}}$ 的分布随 $n \to \infty$ 收敛到 $N(0, 1)$。换言之，对任意常数 $c \in \mathbb{R}$：

$$\mathbb{P}\!\left[\frac{S_n - n\mu}{\sigma\sqrt{n}} \le c\right] \to \frac{1}{\sqrt{2\pi}} \int_{-\infty}^{c} e^{-x^2/2}\,\mathrm{d}x \qquad \text{as } n \to \infty$$

中心极限定理是一个非常惊人的事实。它说的是：对**任意**随机变量 $X$ 做 $n$ 次观测再取平均，平均值的分布就是以 $\mu = \mathbb{E}[X]$ 为中心的钟形曲线。随着 $n$ 增大，$X$ 原分布的一切痕迹都消失了：所有分布——无论多复杂——被平均之后看起来都像正态分布。原分布唯一的影响通过方差 $\sigma^2$ 体现：它决定了给定 $n$ 时曲线的宽度，从而决定了曲线收缩为尖峰的速度。

中心极限定理直接告诉我们：平均化的数据趋向于呈正态，即使产生它的分布本身并不是正态。由于现实生活中我们处理的许多数据都是平均的结果（平均财富、平均身高、平均气温等），我们如此频繁地遇到正态分布并不奇怪。而连（比如说）一个群体的身高本身也趋于服从正态分布，其实还有更深一层的理由：一个人的身高实际上也是许多因素（营养、环境、各种遗传因素等）平均的结果，所以至少在直觉上，我们就应期望它服从正态分布。

## 附加内容：布丰投针

这里给出连续随机变量的一个简单而有趣的应用：分析一个估计 $\pi$ 值的经典程序。这就是**布丰投针问题**（Buffon's needle problem），得名于它 18 世纪的发明者乔治-路易·勒克莱尔，即布丰伯爵（Georges-Louis Leclerc, Comte de Buffon）。如官方讲义图 4 所示：给定一枚长为 $\ell$ 的针，以及一块画有若干条水平线的板，相邻水平线的间距为 $\ell$。实验是把针随机地投到板上，观察它是否压到其中一条线。下面将看到（假设投掷完全随机）这一事件的概率恰好是 $2/\pi$。这意味着：把实验重复很多次并记录针压线的投掷占比，大数定律告诉我们，这会给出 $2/\pi$（从而也是 $\pi$）的一个良好估计；而且可以像前面讲义中处理其他估计问题那样，用切比雪夫不等式确定要达到指定的精度与置信度需要投多少次。

### 对联合密度函数积分

为了分析这个实验，先看其中涉及哪些随机变量。注意针落地的位置由两个随机变量完全确定：针的**中点**到最近水平线的竖直距离 $Y$，以及针与竖直方向的夹角 $\Theta$。随机变量 $Y$ 的取值范围是 $0$ 到 $\ell/2$，$\Theta$ 的取值范围是 $-\pi/2$ 到 $\pi/2$。由于假设投掷完全随机，可以认为二者的联合分布密度 $f(y, \theta)$ 在矩形 $[0, \ell/2] \times [-\pi/2, \pi/2]$ 上均匀。这个矩形的面积是 $\dfrac{\pi\ell}{2}$，故密度应为

$$f(y, \theta) = \begin{cases} \dfrac{2}{\pi\ell}, & (y, \theta) \in [0, \ell/2] \times [-\pi/2, \pi/2] \\ 0, & \text{otherwise} \end{cases}$$

（我们把这一密度记作 (3)。）等价地说，$Y$ 与 $\Theta$ 是相互独立的随机变量，各自在自己的区间上均匀分布。为检验答案，验证这个密度在所有可能取值上的积分确为 1：

$$\int_{-\infty}^{\infty}\int_{-\infty}^{\infty} f(y, \theta)\,\mathrm{d}y\,\mathrm{d}\theta = \int_{-\pi/2}^{\pi/2}\int_{0}^{\ell/2} \frac{2}{\pi\ell}\,\mathrm{d}y\,\mathrm{d}\theta = \int_{-\pi/2}^{\pi/2} \frac{2y}{\pi\ell}\Big|_0^{\ell/2}\,\mathrm{d}\theta = \int_{-\pi/2}^{\pi/2} \frac{1}{\pi}\,\mathrm{d}\theta = \frac{1}{\pi} \cdot \pi = 1$$

有了联合分布之后，我们计算的不再是曲线 $f(x)$ 下方的面积，而是「曲面」$f(y, \theta)$ 下方的体积。

令 $E$ 表示针压到线这一事件。如何用 $Y$ 与 $\Theta$ 的取值表达该事件？由初等几何，针的端点到针中点的竖直距离是 $\dfrac{\ell}{2}\cos\Theta$，所以针压线当且仅当 $Y \le \dfrac{\ell}{2}\cos\Theta$。于是有

$$\mathbb{P}[E] = \mathbb{P}\!\left[Y \le \frac{\ell}{2}\cos\Theta\right] = \int_{-\pi/2}^{\pi/2}\int_{0}^{(\ell/2)\cos\theta} f(y, \theta)\,\mathrm{d}y\,\mathrm{d}\theta$$

代入 (3) 的密度 $f(y, \theta)$ 并积分，得

$$\mathbb{P}[E] = \int_{-\pi/2}^{\pi/2}\int_{0}^{(\ell/2)\cos\theta} \frac{2}{\pi\ell}\,\mathrm{d}y\,\mathrm{d}\theta = \int_{-\pi/2}^{\pi/2} \frac{2y}{\pi\ell}\Big|_0^{(\ell/2)\cos\theta}\,\mathrm{d}\theta = \frac{1}{\pi} \int_{-\pi/2}^{\pi/2} \cos\theta\,\mathrm{d}\theta = \frac{1}{\pi} \sin\theta\Big|_{-\pi/2}^{\pi/2} = \frac{2}{\pi}$$

这正是本节开头所断言的结论！
