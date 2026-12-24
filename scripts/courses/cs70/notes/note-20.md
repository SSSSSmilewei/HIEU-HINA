# 讲次 19：随机变量（二）：期望的线性性与重要分布

> 本页翻译整理自 UC Berkeley CS70 官方讲义（© UC Berkeley Regents，eecs70.org），仅供协会内部非商业学习使用；非官方翻译，原文笔误处附「译注」说明。

## 泊松分布

另一个从抛硬币的考量中自然产生的分布是**泊松分布**。考虑用盖革计数器测量放射性释放：仪器每探测到一次释放就记录一次点击。单位时间内的平均点击数 $\lambda$ 是放射性强度的度量，但在任何一段具体的时间里，实际记录到的点击数不会恰好等于 $\lambda$，而是围绕它按某个分布上下波动——这个分布就是泊松分布。真正令人惊叹的是：仅凭「平均值」这一个数 $\lambda$，就完全决定了「点击数」这个随机变量 $X$ 的概率分布。

**定义 20.1（泊松分布）。** 若随机变量 $X$ 满足

$$\mathbb{P}[X=i] = \frac{\lambda^i}{i!} e^{-\lambda}, \qquad \text{for } i = 0, 1, 2, \ldots$$

则称 $X$ 服从参数为 $\lambda$ 的泊松分布，缩写为 $X \sim \mathrm{Poisson}(\lambda)$。为确认这是一个合法的定义，先来验证上式确实构成一个分布，即所有概率之和为 1。我们有

$$\sum_{i=0}^{\infty} \frac{\lambda^i}{i!} e^{-\lambda} = e^{-\lambda} \sum_{i=0}^{\infty} \frac{\lambda^i}{i!} = e^{-\lambda} \times e^{\lambda} = 1,$$

其中倒数第二步用到了泰勒级数展开 $e^x = 1 + x + x^2/2! + x^3/3! + \cdots$。泊松分布是所谓「稀有事件」广为接受的数学模型，典型的例子有：电话掉线、放射性释放、染色体上的交叉、某种疾病的病例数、每小时的出生人数等。只要事件的发生可以假定是「在一个连续区域（时间或空间）内、以某个常数密度 $\lambda$ 随机地进行」，并且在不相交的子区域内的发生情况相互独立，这个模型就适用。在这些条件下可以证明：单位大小的区域中事件发生的次数恰好服从参数 $\lambda$ 的泊松分布。

**例。** 假设我们写文章时平均每页出现 1 个错字。可以用 $\lambda = 1$ 的泊松随机变量 $X$ 来建模。于是一页恰有 5 个错字的概率是

$$\mathbb{P}[X=5] = \frac{1^5}{5!} e^{-1} = \frac{1}{120e} \approx \frac{1}{326}.$$

现在设这篇文章有 200 页。若假定各页的错字数相互独立，则「至少有一页恰有 5 个错字」的概率为

$$\mathbb{P}[\exists\ \text{a page with exactly 5 typos}] = 1 - \prod_{k=1}^{200} \mathbb{P}[\text{page } k \text{ has} \neq 5 \text{ typos}] = 1 - \prod_{k=1}^{200} \left(1 - \mathbb{P}[\text{page } k \text{ has exactly 5 typos}]\right) = 1 - \left(1 - \frac{1}{120e}\right)^{200} \approx 0.46,$$

其中最后一步用到了前面算出的 $\mathbb{P}[X = 5]$。

### 泊松随机变量的期望

现在来计算泊松随机变量的期望。**定理 20.1。** 对泊松随机变量 $X \sim \mathrm{Poisson}(\lambda)$，有 $\mathbb{E}[X] = \lambda$。

**证明。** 我们可以直接由期望的定义计算 $\mathbb{E}[X]$：

$$\mathbb{E}[X] = \sum_{i=0}^{\infty} i \times \mathbb{P}[X=i] = \sum_{i=1}^{\infty} i \times \frac{\lambda^i}{i!} e^{-\lambda} = \lambda e^{-\lambda} \sum_{i=1}^{\infty} \frac{\lambda^{i-1}}{(i-1)!} = \lambda e^{-\lambda} e^{\lambda} = \lambda.$$

（第二个等号去掉了值为 0 的 $i = 0$ 项；第三个等号提出 $\lambda$，用到 $\lambda^i/i! = \lambda \cdot \lambda^{i-1}/i!$，再用 $i \cdot \lambda^{i-1}/i! = \lambda^{i-1}/(i-1)!$；倒数第二步用了 $e^{\lambda} = \sum_{j=0}^{\infty} \lambda^j/j!$，作代换 $j = i - 1$。）证毕。

泊松分布的图像是一条先单调上升、到达唯一峰值后再单调下降的曲线；对 $\lambda = 1, 2, 5, 20$ 画出的图像都呈现这种形态。峰值的位置尽可能接近期望值，即位于 $i = \lfloor \lambda \rfloor$。

## 泊松分布作为二项分布的极限

与二项分布、几何分布类似，泊松分布同样源自一列抛硬币试验。设我们要建模某网络在一段（比如）1 分钟的时间段内发起呼叫的手机用户数：网络里客户很多，都有可能在这段时间内发起呼叫，但实际发起呼叫的只占极小一部分。在这一场景下，以下两个假设看起来是合理的：

- 在任意足够小的时间区间内，超过 1 位客户同时发起呼叫的概率可以忽略。
- 在不相交时间区间内发起呼叫的事件相互独立。

于是，若把这 1 分钟分成 $n$ 个不相交的区间，该时段内的呼叫数 $X$ 就可以建模为 $\mathrm{Binomial}(n, p)$ 随机变量，其中 $p$ 是长为 $1/n$ 的区间内发起呼叫的概率。那么 $p$ 该取什么？若呼叫以平均每分钟 $\lambda$ 个的速率发起，则 $\mathbb{E}[X] = \lambda$，故 $np = \lambda$，即 $p = \lambda/n$，于是 $X \sim \mathrm{Binomial}(n, \lambda/n)$。下面我们将证明：当 $n$ 趋于无穷时，这个分布收敛到参数 $\lambda$ 的泊松分布。这也解释了泊松分布为什么是「稀有事件」的模型：它统计的是一列极长（$n \to \infty$）的抛硬币试验中的正面次数，而正面的期望个数却是一个有限的小数。

**定理 20.2。** 设 $X \sim \mathrm{Binomial}(n, \lambda/n)$，其中 $\lambda > 0$ 是固定常数。则对每个 $i = 0, 1, 2, \ldots$，当 $n \to \infty$ 时

$$\mathbb{P}[X=i] \longrightarrow \frac{\lambda^i}{i!} e^{-\lambda}.$$

也就是说，$X$ 的概率分布收敛到参数 $\lambda$ 的泊松分布。

**证明。** 固定 $i \in \{0, 1, 2, \ldots\}$，并设 $n \ge i$（反正我们要让 $n \to \infty$）。由于 $X$ 服从参数为 $n$、$p = \lambda/n$ 的二项分布，

$$\mathbb{P}[X=i] = \binom{n}{i} p^i (1-p)^{n-i} = \frac{n!}{i!(n-i)!} \left(\frac{\lambda}{n}\right)^i \left(1-\frac{\lambda}{n}\right)^{n-i}.$$

把各因子整理分成三组：

$$\mathbb{P}[X=i] = \frac{\lambda^i}{i!} \cdot \left(\frac{n!}{(n-i)!} \cdot \frac{1}{n^i}\right) \cdot \left(1-\frac{\lambda}{n}\right)^n \cdot \left(1-\frac{\lambda}{n}\right)^{-i}.$$

对固定的 $i$，第一个括号当 $n \to \infty$ 时趋于 1：

$$\frac{n!}{(n-i)!} \cdot \frac{1}{n^i} = \frac{n(n-1)\cdots(n-i+1)}{n^i} = \frac{n}{n} \cdot \frac{n-1}{n} \cdots \frac{n-i+1}{n} \to 1.$$

由于 $\lambda$ 是固定常数，第二个括号当 $n \to \infty$ 时趋于 $e^{-\lambda}$：

$$\left(1-\frac{\lambda}{n}\right)^n \to e^{-\lambda}.$$

由于 $i$ 固定，第三个括号当 $n \to \infty$ 时趋于 1：

$$\left(1-\frac{\lambda}{n}\right)^{-i} \to (1-0)^{-i} = 1.$$

把这三条极限代回上式，得

$$\mathbb{P}[X=i] \to \frac{\lambda^i}{i!} \cdot 1 \cdot e^{-\lambda} \cdot 1 = \frac{\lambda^i}{i!} e^{-\lambda},$$

这正是我们要证的。证毕。

## 多个随机变量与独立性

我们常常对同一样本空间上的多个随机变量感兴趣。例如在抛三枚硬币的样本空间上，可以定义许多随机变量：比如表示正面个数的随机变量 $X$、表示反面个数的随机变量 $Y$、或者表示第一次是否掷出 $H$（正面）的二值随机变量 $Z$。注意对每个样本点，任何随机变量都有确定的取值：例如当 $\omega = \mathrm{HTT}$ 时，$X(\omega) = 1$、$Y(\omega) = 2$、$Z(\omega) = 1$。这再次提醒我们：随机变量本质上只是定义在样本空间上的函数，因此在同一个样本空间上自然可以同时定义许多个随机变量。

分布的概念可以推广为「多个随机变量取值组合」的概率。**定义 20.2（联合分布）。** 两个离散随机变量 $X$ 与 $Y$ 的联合分布是集合 $\{((a, b), \mathbb{P}[X = a, Y = b]) : a \in \mathcal{A}, b \in \mathcal{B}\}$，其中 $\mathcal{A}$ 是 $X$ 的所有可能取值的集合，$\mathcal{B}$ 是 $Y$ 的所有可能取值的集合。

给定 $X$ 与 $Y$ 的联合分布，随机变量 $X$ 自己的分布 $\mathbb{P}[X = a]$ 称为 $X$ 的**边际分布**（marginal distribution）。边际分布可以从联合分布中「恢复」出来：对固定的 $a$，把所有 $\mathbb{P}[X = a, Y = b]$ 沿 $Y$ 的各种取值 $b$ 加起来即可。也就是说，

$$\mathbb{P}[X=a] = \sum_{b\in\mathcal{B}} \mathbb{P}[X=a, Y=b].$$

$Y$ 的边际分布可类似定义。任意一组随机变量 $X_1, \ldots, X_n$（例如 $X_i$ 为 $n$ 次掷骰序列中第 $i$ 次的点数）的联合分布是 $\mathbb{P}[X_1 = a_1, \ldots, X_n = a_n]$，其中 $a_i \in \mathcal{A}_i$，$\mathcal{A}_i$ 是 $X_i$ 的可能取值集；对其他所有变量的取值求和，就得到 $X_i$ 的边际分布。

随机变量的独立性与事件的独立性类似定义。**定义 20.3（独立性）。** 同一概率空间上的随机变量 $X$ 与 $Y$ 称为独立的，若对所有取值 $a$、$b$，事件 $X = a$ 与 $Y = b$ 都独立。等价地，独立随机变量的联合分布可以分解为

$$\mathbb{P}[X=a, Y=b] = \mathbb{P}[X=a]\,\mathbb{P}[Y=b], \qquad \forall a, b.$$

有了联合分布，还可以由条件概率的定义，按下式计算给定 $Y = y$ 时 $X = x$ 的条件概率：

$$\mathbb{P}[X=x \mid Y=y] = \frac{\mathbb{P}[X=x, Y=y]}{\mathbb{P}[Y=y]}.$$

多于两个随机变量的相互独立可类似定义。独立随机变量的一类重要例子是相互独立事件的指示随机变量：若 $I_i$ 表示第 $i$ 次掷币出现 $H$（正面）的指示随机变量，则 $I_1, \ldots, I_n$ 是相互独立的随机变量。这个例子也引出了常用术语「独立同分布」（i.i.d.）随机变量组：$\{I_1, \ldots, I_n\}$ 就是一组 i.i.d. 的指示随机变量。

## 独立泊松随机变量之和

随着 $\lambda$ 增大，$\mathrm{Poisson}(\lambda)$ 分布变得越来越对称，越来越像一条「钟形曲线」。我们将在后面的讲义中看到，这一现象与下面这条关于独立泊松随机变量之和的重要事实密切相关。**定理 20.3。** 设 $X \sim \mathrm{Poisson}(\lambda)$ 与 $Y \sim \mathrm{Poisson}(\mu)$ 是相互独立的泊松随机变量，则 $X + Y \sim \mathrm{Poisson}(\lambda + \mu)$。

**证明。** 对所有 $k = 0, 1, 2, \ldots$，

$$\mathbb{P}[X+Y=k] = \sum_{j=0}^{k} \mathbb{P}[X=j, Y=k-j] = \sum_{j=0}^{k} \mathbb{P}[X=j]\,\mathbb{P}[Y=k-j] = \sum_{j=0}^{k} \frac{\lambda^j e^{-\lambda}}{j!} \cdot \frac{\mu^{k-j} e^{-\mu}}{(k-j)!} = e^{-(\lambda+\mu)} \cdot \frac{1}{k!} \sum_{j=0}^{k} \binom{k}{j} \lambda^j \mu^{k-j} = e^{-(\lambda+\mu)} \frac{(\lambda+\mu)^k}{k!},$$

其中第二个等号来自独立性，最后一个等号用到了二项式定理。证毕。

由归纳法可得：若 $X_1, X_2, \ldots, X_n$ 是相互独立的泊松随机变量，参数分别为 $\lambda_1, \lambda_2, \ldots, \lambda_n$，则

$$X_1 + X_2 + \cdots + X_n \sim \mathrm{Poisson}(\lambda_1 + \lambda_2 + \cdots + \lambda_n).$$

## 期望的线性性

到目前为止，我们计算期望用的都是蛮力：写出整个分布，再把所有可能取值的贡献一项项加起来。期望的真正威力在于：在许多实际例子中，期望可以用一个简单的捷径轻松得多地计算出来。这个捷径就是下面的定理。

**定理 20.4。** 对同一概率空间上的任意两个随机变量 $X$ 与 $Y$，有

$$\mathbb{E}[X+Y] = \mathbb{E}[X] + \mathbb{E}[Y].$$

并且对任意常数 $c$，有

$$\mathbb{E}[cX] = c\,\mathbb{E}[X].$$

**证明。** 先把期望的定义改写成更方便的形式。回忆 $\mathbb{E}[X] = \sum_{a\in\mathcal{A}} a \times \mathbb{P}[X = a]$。考察这个求和中的某一项 $a \times \mathbb{P}[X = a]$：按定义，$\mathbb{P}[X = a]$ 是所有满足 $X(\omega) = a$ 的样本点 $\omega$ 的 $\mathbb{P}[\omega]$ 之和；而我们又知道，每个样本点 $\omega \in \Omega$ 恰好属于事件 $X = a$ 中的一个。这意味着期望的定义可以展开写成更冗长的等价形式

$$\mathbb{E}[X] = \sum_{\omega\in\Omega} X(\omega) \times \mathbb{P}[\omega].$$

这个等价定义会让眼前的证明容易得多（不过在具体计算时通常不如原定义方便）。把它应用到 $\mathbb{E}[X+Y]$：

$$\mathbb{E}[X+Y] = \sum_{\omega\in\Omega} (X+Y)(\omega) \times \mathbb{P}[\omega] = \sum_{\omega\in\Omega} \left(X(\omega) + Y(\omega)\right) \times \mathbb{P}[\omega] = \sum_{\omega\in\Omega} X(\omega) \times \mathbb{P}[\omega] + \sum_{\omega\in\Omega} Y(\omega) \times \mathbb{P}[\omega] = \mathbb{E}[X] + \mathbb{E}[Y],$$

最后一步两次用到了上面的等价定义。第一个等式证毕；第二个等式（$\mathbb{E}[cX] = c\,\mathbb{E}[X]$）的证明更简单，留作练习。证毕。

定理 20.4 非常强大：它说明随机变量之和的期望等于期望之和，而且**对随机变量之间不作任何假设**。我们可以用它得出诸如 $\mathbb{E}[3X - 5Y] = 3\mathbb{E}[X] - 5\mathbb{E}[Y]$ 的结论，完全不管 $X$ 与 $Y$ 是否独立。这一重要性质称为**期望的线性性**。

**重要警告。** 定理 20.4 并不断言 $\mathbb{E}[XY] = \mathbb{E}[X]\mathbb{E}[Y]$，也不断言 $\mathbb{E}[1/X] = 1/\mathbb{E}[X]$ 之类。这些命题一般并不成立；只有随机变量的和、差与常数倍才有这么好的性质。

### 线性性的应用

下面看定理 20.4 的一些应用实例。

**1. 再看两枚骰子。** 这里给出计算 $\mathbb{E}[X]$（$X$ 为两枚骰子点数之和）省力得多的办法。注意 $X = Y_1 + Y_2$，其中 $Y_i$ 是第 $i$ 枚骰子的点数，而我们已知 $\mathbb{E}[Y_1] = \mathbb{E}[Y_2] = 7/2$。由定理 20.4，$\mathbb{E}[X] = \mathbb{E}[Y_1] + \mathbb{E}[Y_2] = 7$。

**2. 再看轮盘。** 设把轮盘游戏玩 $n \ge 1$ 局，$X_n$ 为总净赢额，则 $X_n = Y_1 + Y_2 + \cdots + Y_n$，其中 $Y_i$ 是第 $i$ 局的净赢额。前面已经算得 $\mathbb{E}[Y_i] = -1/19$。因此由定理 20.4，$\mathbb{E}[X_n] = n \times (-1/19) = -n/19$。当 $n = 1000$ 时，$\mathbb{E}[X_n] = -1000/19 \approx -53$：玩 1000 局，平均要输约 53 美元。

**3. 置换的不动点。** 回到有任意 $n$ 位学生的作业置换问题，设 $X_n$ 为拿回自己作业的学生数（等价地，即不动点的个数）。想利用定理 20.4，就要把 $X_n$ 写成简单随机变量之和。由于 $X_n$ 统计的是「某件事发生的次数」，我们可以用下面这个很有用的技巧把它写成和式：

$$X_n = I_1 + I_2 + \cdots + I_n, \qquad I_i = \begin{cases} 1, & \text{if student } i \text{ gets their own homework}, \\ 0, & \text{otherwise.} \end{cases}$$

请花一点时间想一想这个等式。注意所有 $I_i$ 都是随机变量——那么含随机变量的等式是什么意思？我们的意思是：在每个样本点 $\omega$ 处都有 $X_n(\omega) = I_1(\omega) + I_2(\omega) + \cdots + I_n(\omega)$。为什么成立？像 $I_i$ 这样的伯努利随机变量称为对应事件（此处即「学生 $i$ 拿回自己的作业」）的**指示随机变量**。指示随机变量的期望特别好算：

$$\mathbb{E}[I_i] = (0\times\mathbb{P}[I_i=0]) + (1\times\mathbb{P}[I_i=1]) = \mathbb{P}[I_i=1].$$

本例中，$\mathbb{P}[I_i = 1]$ 就是「学生 $i$ 拿回自己的作业」的概率，等于 $1/n$。对这个和式应用定理 20.4，得

$$\mathbb{E}[X_n] = \mathbb{E}[I_1] + \mathbb{E}[I_2] + \cdots + \mathbb{E}[I_n] = n \times \frac{1}{n} = 1.$$

所以，无论班级有多少人，拿回自己作业的学生人数的期望都是 1：$n$ 件物品的随机置换中，不动点个数的期望永远是 1，与 $n$ 无关！

**4. 抛硬币。** 把均匀硬币抛 $n \ge 1$ 次，设随机变量 $X_n$ 为观察到的正面次数。同前例一样，为了利用定理 20.4，写

$$X_n = I_1 + I_2 + \cdots + I_n,$$

其中 $I_i$ 是第 $i$ 次掷出 $H$（正面）的指示随机变量。由于硬币均匀，$\mathbb{E}[I_i] = \mathbb{P}[I_i = 1] = 1/2$。由定理 20.4 得

$$\mathbb{E}[X_n] = \sum_{i=1}^{n} \frac{1}{2} = \frac{n}{2}.$$

更一般地，抛一枚以概率 $p$ 出现 $H$（正面）的偏硬币 $n$ 次，$\mathbb{E}[X_n] = np$（请自行验证）。也就是说，二项随机变量 $X \sim \mathrm{Bin}(n, p)$ 的期望等于 $np$。若直接从期望定义和二项随机变量的分布出发来算，会繁琐得多（虽然可行）。

**5. 球与箱子。** 把 $m$ 个球独立地扔进 $n$ 个箱子。设随机变量 $X$ 为落入 1 号箱的球数。$X$ 的行为与 $m$ 次 $\mathbb{P}[H] = 1/n$ 的偏硬币抛掷中的正面数完全相同（为什么？），于是由上例得 $\mathbb{E}[X] = m/n$。特别地，当 $m = n$ 时，每个箱子里的期望球数都是 1。若想直接从 $X$ 的分布出发计算，会陷入一团含二项系数的乱麻。

同一样本空间上还有一个例子。设随机变量 $Y_n$ 为空箱的个数。$Y_n$ 的分布令人望而生畏（可以试着写一写 $m = n = 3$ 的情形找找感觉），但用定理 20.4 计算 $\mathbb{E}[Y_n]$ 却很容易。同前两例，写

$$Y_n = I_1 + I_2 + \cdots + I_n,$$

其中 $I_i$ 是事件「箱 $i$ 为空」的指示随机变量。指示随机变量的期望容易求：$\mathbb{E}[I_i] = \mathbb{P}[I_i = 1] = (1 - 1/n)^m$，这正是「箱 $i$ 为空」的概率。对上式应用定理 20.4，得

$$\mathbb{E}[Y_n] = \sum_{i=1}^{n} \mathbb{E}[I_i] = n\left(1-\frac{1}{n}\right)^m,$$

一个轻而易举导出的简单公式。看它在 $m = n$（球数与箱数相同）时的表现：此时 $\mathbb{E}[Y_n] = n(1-1/n)^n$，而量 $(1-1/n)^n$ 对足够大的 $n$ 可以用数 $1/e$ 近似。于是对大 $n$ 有

$$\mathbb{E}[Y_n] \approx \frac{n}{e} \approx 0.368\,n.$$

结论是：把（比如）1000 个球扔进 1000 个箱子，空箱数的期望约为 368。（附注：对任意常数 $c$，标准事实是 $(1+c/n)^n \to e^c$（$n \to \infty$）；上面用的正是 $c = -1$ 的特例。这个近似即使对相当小的 $n$ 也非常好：$n = 20$ 时 $(1-1/n)^n \approx 0.358$，与 $1/e \approx 0.368$ 已很接近，且 $n$ 越大越准。）
