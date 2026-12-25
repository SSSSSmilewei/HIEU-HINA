# 讲次 17：容斥原理与事件组合

> 本页翻译整理自 UC Berkeley CS70 官方讲义（© UC Berkeley Regents，eecs70.org），仅供协会内部非商业学习使用；非官方翻译，原文笔误处附「译注」说明。

## 容斥原理

本节先从概率中暂时抽身，介绍一个重要的结论（定理 18.1）；等下一节回到概率时，它会大有用处。

从简单直观的情形说起。设 $A_1$、$A_2$ 是同一个有限集合 $A$ 的两个子集，我们想数一数 $A_1 \cup A_2$ 里有多少个元素。如果 $A_1$ 与 $A_2$ 不相交，显然 $|A_1 \cup A_2| = |A_1| + |A_2|$；但如果 $A_1$ 与 $A_2$ 有公共元素，这些元素在上面的式子里就被数了两次。为了修正这种重复计数，需要从 $|A_1| + |A_2|$ 中减去 $|A_1 \cap A_2|$，于是得到

$$|A_1 \cup A_2| = |A_1| + |A_2| - |A_1 \cap A_2|.$$

容斥原理把这个概念推广到任意多个子集。

**定理 18.1（容斥原理）。** 设 $A_1, \ldots, A_n$ 是同一个有限集合 $A$ 的任意子集，则

$$|A_1 \cup \cdots \cup A_n| = \sum_{k=1}^{n} (-1)^{k-1} \sum_{\substack{S \subseteq \{1, \ldots, n\}: \\ |S| = k}} \left|\bigcap_{i \in S} A_i\right|. \qquad (1)$$

**注记 1。** (1) 式中的内层求和遍历 $\{1, 2, \ldots, n\}$ 的所有大小为 $k$ 的子集。更明确地，(1) 可以写成

$$|A_1 \cup \cdots \cup A_n| = \sum_{i=1}^{n} |A_i| - \sum_{i<j} |A_i \cap A_j| + \sum_{i<j<k} |A_i \cap A_j \cap A_k| - \sum_{i<j<k<l} |A_i \cap A_j \cap A_k \cap A_l| + \cdots + (-1)^{n-1} |A_1 \cap A_2 \cap \cdots \cap A_n|, \qquad (2)$$

其中 $\sum_{i<j}$ 表示对所有满足 $i < j$ 的 $i, j \in \{1, \ldots, n\}$ 求和，依此类推。

**注记 2。** 证明定理 18.1 的标准做法是对 $n$ 作归纳；这里我们给出一个组合证明。

**证明。** 首先注意，如果 $a \notin A_1 \cup \cdots \cup A_n$，那么 $a \notin A_i$ 对所有 $i \in \{1, \ldots, n\}$ 成立，从而对任何 $S \subseteq \{1, \ldots, n\}$ 都有 $a \notin \bigcap_{i \in S} A_i$，所以 $a$ 根本不会被 (1) 的右边（RHS）数到。接下来证明：如果 $a \in A_1 \cup \cdots \cup A_n$，那么它恰被右边数一次。定义指标集 $M \subseteq \{1, \ldots, n\}$ 为

$$M = \{i \in \{1, \ldots, n\} \mid a \in A_i\};$$

也就是说，$a \in A_i$ 当且仅当 $i \in M$。由于 $a \in A_1 \cup \cdots \cup A_n$，有 $m := |M| \ge 1$。显然，若 $S \nsubseteq M$，则 $a \notin \bigcap_{i \in S} A_i$（因为 $S$ 含有某个不属于 $M$ 的指标 $i$，而 $a \notin A_i$）；而对任何非空子集 $S \subseteq M$ 都有 $a \in \bigcap_{i \in S} A_i$。因此，$a$ 在 (1) 的右边被数到的次数为

$$\sum_{k=1}^{m} (-1)^{k-1} \sum_{\substack{S \subseteq M: \\ |S| = k}} 1 = \sum_{k=1}^{m} (-1)^{k-1} \binom{m}{k} = 1,$$

其中第一个等号用到了「$M$ 的不同 $k$ 元子集恰有 $\binom{m}{k}$ 个」这一事实，第二个等号来自 Note 15 的推论 15.1。

## 事件的组合

在计算机科学的多数概率应用里，我们关心的是诸如 $\mathbb{P}\left[\bigcup_{i=1}^{n} A_i\right]$ 与 $\mathbb{P}\left[\bigcap_{i=1}^{n} A_i\right]$ 这样的量，其中各个 $A_i$ 是简单事件（我们知道或容易计算 $\mathbb{P}[A_i]$）。交 $\bigcap_i A_i$ 对应诸事件 $A_i$ 的逻辑「与」（AND），并 $\bigcup_i A_i$ 对应它们的逻辑「或」（OR）。举例来说，若 $A_i$ 表示某系统发生第 $i$ 类故障这一事件，则 $\bigcup_i A_i$ 就是「系统出故障」这一事件。

一般而言，计算这类组合事件的概率可能相当困难。本节讨论若干可以算出来的情形。先从独立事件开始——对独立事件来说，交的概率非常容易计算。

### 独立事件

**定义 18.1（独立性）。** 同一概率空间中的两个事件 $A$、$B$ 称为**独立的**，若

$$\mathbb{P}[A \cap B] = \mathbb{P}[A] \times \mathbb{P}[B].$$

这一定义背后的直觉如下。设 $\mathbb{P}[B] > 0$，则

$$\mathbb{P}[A \mid B] = \frac{\mathbb{P}[A \cap B]}{\mathbb{P}[B]} = \frac{\mathbb{P}[A] \times \mathbb{P}[B]}{\mathbb{P}[B]} = \mathbb{P}[A].$$

于是独立性的自然含义就是「$A$ 的概率不受 $B$ 是否发生的影响」。（由对称的论证，只要 $\mathbb{P}[A] > 0$，同样有 $\mathbb{P}[B \mid A] = \mathbb{P}[B]$。）对满足 $\mathbb{P}[B] > 0$ 的事件 $A$、$B$ 来说，条件 $\mathbb{P}[A \mid B] = \mathbb{P}[A]$ 实际上与独立性的定义等价。

我们前面提过的一些随机实验就是由独立事件组成的。例如把一枚硬币抛两次，「第一次正面朝上」与「第二次正面朝上」这两个事件相互独立；掷两颗骰子同理——每次试验的结果相互独立。

上述定义可以推广到任意一组有限多个事件：

**定义 18.2（相互独立）。** 称事件 $A_1, \ldots, A_n$ 相互独立，若对每个大小 $|I| \ge 2$ 的子集 $I \subseteq \{1, \ldots, n\}$，都有

$$\mathbb{P}\left[\bigcap_{i \in I} A_i\right] = \prod_{i \in I} \mathbb{P}[A_i]. \qquad (3)$$

相互独立性还有一个等价的定义：

**定义 18.3（相互独立）。** 称事件 $A_1, \ldots, A_n$ 相互独立，若对所有 $B_i \in \{A_i, \overline{A_i}\}$（$i = 1, \ldots, n$），都有

$$\mathbb{P}[B_1 \cap \cdots \cap B_n] = \prod_{i=1}^{n} \mathbb{P}[B_i]. \qquad (4)$$

**注记 1。** 在定义 18.2 中，(3) 必须对 $\{1, \ldots, n\}$ 的每个大小 $|I| \ge 2$ 的子集 $I$ 都成立；$|I| = 0$ 与 $|I| = 1$ 的情形不产生任何约束，因此省略。

**注记 2。** 注意 (3) 对概率分布施加 $2^n - n - 1$ 个约束，而 (4) 定义了 $2^n$ 个约束。事实上可以证明：(4) 所隐含的约束中恰有 $n + 1$ 个是冗余的。

对相互独立的事件 $A_1, \ldots, A_n$，由条件概率的定义不难验证：对任意 $1 \le i \le n$ 和任意不含 $i$ 的子集 $I \subseteq \{1, \ldots, n\} \setminus \{i\}$，都有

$$\mathbb{P}\left[A_i \,\middle|\, \bigcap_{j \in I} A_j\right] = \mathbb{P}[A_i].$$

注意：所有事件两两独立（所谓 pairwise independence）并不必然推出相互独立。如下例所示，可以构造出三个事件 $A$、$B$、$C$，使得其中任何两个都独立，但三事件 $A$、$B$、$C$ 并不相互独立。

**例子：两两独立但不相互独立。** 把一枚均匀硬币抛两次，令 $A$ 为事件「第一次是 $H$」，$B$ 为事件「第二次是 $H$」，再令 $C$ 为事件「两次结果相同」（同为 $H$ 或同为 $T$）。$A$ 与 $B$ 当然独立；更有趣的是 $A$ 与 $C$ 也独立：已知第一次是 $H$，第二次与第一次相同的概率仍是 $\frac{1}{2}$。换一种说法：$\mathbb{P}[A \cap C] = \frac{1}{4} = \mathbb{P}[A]\,\mathbb{P}[C]$，因为 $A \cap C$ 是「第一次 $H$ 且第二次也是 $H$」。同理 $B$ 与 $C$ 也独立。但另一方面，$A$、$B$、$C$ 并不相互独立：例如已知 $A$、$B$ 都发生，则 $C$ 必然发生（概率为 1）。所以虽然三事件不相互独立，但其中任何两个都独立——即 $A$、$B$、$C$ 两两独立而不相互独立。

### 事件的交

计算相互独立事件的交的概率很容易：按定义把各事件的概率直接相乘即可。那么，对不相互独立的事件，交的概率该怎么算？由条件概率的定义，我们立刻得到下面的**乘法法则**（有时也称链式法则），专门用来计算一组事件的交的概率。

**定理 18.2（乘法法则）。** 对任意事件 $A$、$B$，有

$$\mathbb{P}[A \cap B] = \mathbb{P}[A]\,\mathbb{P}[B \mid A].$$

更一般地，对任意事件 $A_1, \ldots, A_n$，有

$$\mathbb{P}\left[\bigcap_{i=1}^{n} A_i\right] = \mathbb{P}[A_1] \times \mathbb{P}[A_2 \mid A_1] \times \mathbb{P}[A_3 \mid A_1 \cap A_2] \times \cdots \times \mathbb{P}\left[A_n \,\middle|\, \bigcap_{i=1}^{n-1} A_i\right].$$

**证明。** 第一个断言由 $\mathbb{P}[B \mid A]$ 的定义直接得到（它其实是第二个断言在 $n = 2$ 时的特例）。

为证明第二个断言，对 $n$（事件的个数）作归纳。基础情形是 $n = 1$，对应命题 $\mathbb{P}[A] = \mathbb{P}[A]$，显然成立。对任意 $n > 1$，设归纳假设成立：

$$\mathbb{P}\left[\bigcap_{i=1}^{n-1} A_i\right] = \mathbb{P}[A_1] \times \mathbb{P}[A_2 \mid A_1] \times \cdots \times \mathbb{P}\left[A_{n-1} \,\middle|\, \bigcap_{i=1}^{n-2} A_i\right].$$

现在对两个事件 $A_n$ 与 $\bigcap_{i=1}^{n-1} A_i$ 应用条件概率的定义，得

$$\mathbb{P}\left[\bigcap_{i=1}^{n} A_i\right] = \mathbb{P}\left[A_n \cap \left(\bigcap_{i=1}^{n-1} A_i\right)\right] = \mathbb{P}\left[A_n \,\middle|\, \bigcap_{i=1}^{n-1} A_i\right] \times \mathbb{P}\left[\bigcap_{i=1}^{n-1} A_i\right] = \mathbb{P}\left[A_n \,\middle|\, \bigcap_{i=1}^{n-1} A_i\right] \times \mathbb{P}[A_1] \times \mathbb{P}[A_2 \mid A_1] \times \cdots \times \mathbb{P}\left[A_{n-1} \,\middle|\, \bigcap_{i=1}^{n-2} A_i\right],$$

其中最后一行用到了归纳假设。至此归纳完成。

乘法法则在「样本空间可以看作一连串先后进行的选择」时尤其好用。下面几个例子说明这一点。

**例子：抛硬币。** 把一枚均匀硬币抛三次，令 $A$ 为事件「三次全是正面」，则 $A = A_1 \cap A_2 \cap A_3$，其中 $A_i$ 为「第 $i$ 次正面朝上」。我们有

$$\mathbb{P}[A] = \mathbb{P}[A_1] \times \mathbb{P}[A_2 \mid A_1] \times \mathbb{P}[A_3 \mid A_1 \cap A_2] = \mathbb{P}[A_1] \times \mathbb{P}[A_2] \times \mathbb{P}[A_3] = \frac{1}{2} \times \frac{1}{2} \times \frac{1}{2} = \frac{1}{8}.$$

第二行用到了各次投掷相互独立这一事实。当然，从上一讲对概率空间的定义出发，我们早就知道 $\mathbb{P}[A] = \frac{1}{8}$；这个计算的另一种解读是：它反过来为我们的定义做了辩护，说明该定义与「各次抛硬币相互独立」的假设相一致。如果硬币是偏置的、正面概率为 $p$，那么再用独立性可得

$$\mathbb{P}[A] = \mathbb{P}[A_1] \times \mathbb{P}[A_2] \times \mathbb{P}[A_3] = p^3.$$

更一般地，任何恰好含 $k$ 次正面、$n - k$ 次反面的 $n$ 次投掷序列，概率都是 $p^k (1 - p)^{n-k}$。事实上，这正是我们当初那样定义概率空间的原因：我们把样本点的概率定义成这个样子，正是为了让各次投掷表现得相互独立。

**例子：重访蒙提霍尔。** 回忆上一讲的蒙提霍尔问题：三扇门，奖品在任一扇门后的概率都是 $\frac{1}{3}$，另外两扇门后是山羊；选手随机选一扇门，主持人打开另外两扇门之一、露出一只山羊。在这种场景下如何计算事件的交？比如，「选手选 1 号门、奖品在 2 号门、主持人开 3 号门」的概率是多少？

令 $C_i$ 为事件「选手选 $i$ 号门」，$P_i$ 为事件「奖品在 $i$ 号门后」，$H_i$ 为事件「主持人开 $i$ 号门」。由乘法法则，

$$\mathbb{P}[C_1 \cap P_2 \cap H_3] = \mathbb{P}[C_1] \times \mathbb{P}[P_2 \mid C_1] \times \mathbb{P}[H_3 \mid C_1 \cap P_2].$$

$\mathbb{P}[C_1] = \frac{1}{3}$，因为选手是随机选门的；$\mathbb{P}[P_2 \mid C_1]$ 仍是 $\frac{1}{3}$，因为两者独立；在 $C_1$ 与 $P_2$ 都发生的条件下，主持人开 3 号门的概率是 1：主持人不能开 1 号门（选手已选），也不能开 2 号门（主持人必须露出山羊、而不是奖品）。因此

$$\mathbb{P}[C_1 \cap P_2 \cap H_3] = \frac{1}{3} \times \frac{1}{3} \times 1 = \frac{1}{9}.$$

注意在这个场景里必须使用条件概率：如果简单地把三个事件各自的概率相乘，会得到 $\frac{1}{27}$，因为 $\mathbb{P}[H_3]$ 同样是 $\frac{1}{3}$（想想为什么？）。

如果换一种问法：「选手选 1 号门、奖品在 1 号门、主持人开 3 号门」的概率是多少？方法与上面相同，但最终答案不同，留作习题（见习题 3）。

再注意 $\mathbb{P}[H_3 \mid C_1] = \frac{1}{2}$（见习题 4），于是 $\mathbb{P}[C_1 \cap H_3] = \mathbb{P}[C_1]\,\mathbb{P}[H_3 \mid C_1] = \frac{1}{3} \times \frac{1}{2} = \frac{1}{6}$，从而

$$\mathbb{P}[P_2 \mid C_1 \cap H_3] = \frac{\mathbb{P}[C_1 \cap P_2 \cap H_3]}{\mathbb{P}[C_1 \cap H_3]} = \frac{1/9}{1/6} = \frac{2}{3},$$

这正是上一讲同一结论的一个更形式的推导。

**例子：扑克牌型。** 用乘法法则换一种方式计算「同花」（flush）的概率。它等于 $4 \times \mathbb{P}[A]$，其中 $A$ 是「红桃同花」这一事件。直觉上这很清楚，因为共有四种花色；其形式上的理由见下一小节。把 $A$ 写成 $A = \bigcap_{i=1}^{5} A_i$，其中 $A_i$ 为「第 $i$ 张摸到的牌是红桃」。于是

$$\mathbb{P}[A] = \mathbb{P}[A_1] \times \mathbb{P}[A_2 \mid A_1] \times \cdots \times \mathbb{P}\left[A_5 \,\middle|\, \bigcap_{i=1}^{4} A_i\right].$$

显然 $\mathbb{P}[A_1] = \frac{13}{52} = \frac{1}{4}$。那么 $\mathbb{P}[A_2 \mid A_1]$ 呢？在 $A_1$（第一张是红桃）的条件下，第二张牌只剩 51 种可能，其中 12 张是红桃，故 $\mathbb{P}[A_2 \mid A_1] = \frac{12}{51}$。同理 $\mathbb{P}[A_3 \mid A_1 \cap A_2] = \frac{11}{50}$，依此类推。于是

$$4 \times \mathbb{P}[A] = 4 \times \frac{13}{52} \times \frac{12}{51} \times \frac{11}{50} \times \frac{10}{49} \times \frac{9}{48},$$

这与上一讲算出的分数完全一致。至此，对许多样本空间我们都有了两种计算概率的方法。把这两种方法都留在手边很有用：既可以互相校验答案，也因为有些时候其中一种方法会比另一种顺手。

### 事件的并

设想你在拉斯维加斯发现了一种新赌局，规则如下：你在 1 到 6 之间选一个数；接着掷出三颗骰子；只要你的数出现在至少一颗骰子上，你就获胜。

赌场声称你的胜率是 50%，理由如下：令 $A$ 为事件「你获胜」，则 $A = A_1 \cup A_2 \cup A_3$，其中 $A_i$ 为「你的数出现在第 $i$ 颗骰子上」。显然每个 $\mathbb{P}[A_i] = \frac{1}{6}$，于是他们宣称

$$\mathbb{P}[A] = \mathbb{P}[A_1 \cup A_2 \cup A_3] = \mathbb{P}[A_1] + \mathbb{P}[A_2] + \mathbb{P}[A_3] = 3 \times \frac{1}{6} = \frac{1}{2}.$$

这个计算对吗？假设赌场改掷六颗骰子，还是只要你的数至少出现一次你就获胜，那么同样的算法会给出你以概率 $6 \times \frac{1}{6} = 1$ 获胜——必胜！骰子再多就更加荒谬了。

问题出在事件 $A_i$ 并不互斥：有些样本点同时落在多个 $A_i$ 里（运气好的话，你的数可能同时出现在两颗甚至三颗骰子上）。直接把 $\mathbb{P}[A_i]$ 加起来，会把某些样本点数不止一次。

好在我们在本讲开头已经学过容斥原理，正好用来处理这种局面。定理 18.1 的证明表明：每个 $\omega \notin A_1 \cup \cdots \cup A_n$ 都不会被容斥公式数到，而每个 $\omega \in A_1 \cup \cdots \cup A_n$ 恰被公式数一次。于是，把容斥公式中（带符号）相加的 $\left|\bigcap_{i \in S} A_i\right|$ 换成概率 $\mathbb{P}\left[\bigcap_{i \in S} A_i\right]$，就得到计算 $\mathbb{P}[A_1 \cup \cdots \cup A_n]$ 的有用公式：

**定理 18.3（容斥原理，概率版）。** 设 $A_1, \ldots, A_n$ 是某个概率空间中的事件（$n \ge 2$），则

$$\mathbb{P}[A_1 \cup \cdots \cup A_n] = \sum_{k=1}^{n} (-1)^{k-1} \sum_{\substack{S \subseteq \{1, \ldots, n\}: \\ |S| = k}} \mathbb{P}\left[\bigcap_{i \in S} A_i\right]. \qquad (5)$$

(5) 的右边可以展开写成

$$\mathbb{P}\left[\bigcup_{i=1}^{n} A_i\right] = \sum_{i=1}^{n} \mathbb{P}[A_i] - \sum_{i<j} \mathbb{P}[A_i \cap A_j] + \sum_{i<j<k} \mathbb{P}[A_i \cap A_j \cap A_k] - \cdots + (-1)^{n-1} \mathbb{P}[A_1 \cap A_2 \cap \cdots \cap A_n],$$

其中 $\sum_{i<j}$ 表示对所有满足 $i < j$ 的 $i, j \in \{1, \ldots, n\}$ 求和，依此类推。也就是说，要计算 $\mathbb{P}\left[\bigcup_i A_i\right]$：先把各事件的概率 $\mathbb{P}[A_i]$ 加起来，再减去所有两两交的概率，再加回所有三元交的概率，如此交替下去。读者不妨画一张文氏图，在 $n = 3$ 的情形验证这个公式；也不妨模仿上面乘法法则的证明，用归纳法证明一般的 $n$。

用 (5) 式，拉斯维加斯新赌局中「走运获胜」的概率为

$$\mathbb{P}[A_1 \cup A_2 \cup A_3] = \mathbb{P}[A_1] + \mathbb{P}[A_2] + \mathbb{P}[A_3] - \mathbb{P}[A_1 \cap A_2] - \mathbb{P}[A_1 \cap A_3] - \mathbb{P}[A_2 \cap A_3] + \mathbb{P}[A_1 \cap A_2 \cap A_3].$$

这里妙处在于：各事件 $A_i$ 相互独立（任何一颗骰子的结果都不依赖于其他骰子），所以 $\mathbb{P}[A_i \cap A_j] = \mathbb{P}[A_i]\,\mathbb{P}[A_j] = \left(\frac{1}{6}\right)^2 = \frac{1}{36}$，同理 $\mathbb{P}[A_1 \cap A_2 \cap A_3] = \left(\frac{1}{6}\right)^3 = \frac{1}{216}$。于是

$$\mathbb{P}[A_1 \cup A_2 \cup A_3] = \left(3 \times \frac{1}{6}\right) - \left(3 \times \frac{1}{36}\right) + \frac{1}{216} = \frac{91}{216} \approx 0.42.$$

你的实际胜率比赌场宣称的低了不少！

当 $n$ 很大（即我们关心很多个事件的并）时，容斥公式基本没法用：它要求计算每一个非空子集对应交的概率，而非空子集共有 $2^n - 1$ 个！有时只取公式的前几项、丢掉剩下的就够了：注意对前 $k$ 项求和，$k$ 为奇数时给出高估，$k$ 为偶数时给出低估，而且这两个估计都随 $k$ 增大而越来越好。

不过在许多情形下，只看第一项就能走很远：

**（互斥事件）** 若事件 $A_1, \ldots, A_n$ 互斥（即对所有 $i \neq j$，$A_i \cap A_j = \emptyset$），则

$$\mathbb{P}\left[\bigcup_{i=1}^{n} A_i\right] = \sum_{i=1}^{n} \mathbb{P}[A_i].$$

（这一事实我们在前面的例子里已经用过多次，例如断言「同花的概率是红桃同花的四倍」——显然不同花色的同花是互斥事件。）

**（并的界，union bound）** 设 $A_1, \ldots, A_n$ 是某个概率空间中的事件，则对所有 $n \in \mathbb{Z}^+$，

$$\mathbb{P}\left[\bigcup_{i=1}^{n} A_i\right] \le \sum_{i=1}^{n} \mathbb{P}[A_i]. \qquad (6)$$

它无非是说：把各 $\mathbb{P}[A_i]$ 加起来只会高估并的概率。这个界看似粗糙，但以后我们会看到如何在计算机科学的例子中有效地使用它。

## 习题

**习题 1。** 用归纳法证明定理 18.1。

**讨论。** 基础情形 $n = 2$ 就是两集合容斥式 $|A_1 \cup A_2| = |A_1| + |A_2| - |A_1 \cap A_2|$。归纳步骤：记 $B = A_1 \cup \cdots \cup A_{n-1}$ 并对 $B$ 用归纳假设；再对两个集合 $B$ 与 $A_n$ 用两集合容斥式 $|B \cup A_n| = |B| + |A_n| - |B \cap A_n|$，其中 $B \cap A_n = \bigcup_{i<n} (A_i \cap A_n)$，把各项展开整理后，交错和的结构保持不变，即得 (1)。

**习题 2。** 证明相互独立的定义 18.2 与定义 18.3 等价。

**讨论。** 先证 (4) 推出 (3)：对给定的 $I$，把 (4) 中 $I$ 以外事件的补选择逐项求和（每个和为 $\mathbb{P}[A_j] + \mathbb{P}[\overline{A_j}] = 1$），剩下 $I$ 内的交恰好化为 (3)。再证 (3) 推出 (4)：先证一个引理——在 (3) 成立时，把任一事件 $A_j$ 换成补事件 $\overline{A_j}$ 后 (3) 仍成立（对含 $j$ 的子集 $I$，用 $\mathbb{P}[\bigcap_{i \in I \setminus \{j\}} A_i \cap \overline{A_j}] = \mathbb{P}[\bigcap_{i \in I \setminus \{j\}} A_i] - \mathbb{P}[\bigcap_{i \in I} A_i] = \prod_{i \ne j} \mathbb{P}[A_i] \cdot (1 - \mathbb{P}[A_j])$，两处都用 (3)）。于是可以把事件逐个换成补事件，对取补的事件个数作归纳，就得到 (4) 对全部 $2^n$ 种选择成立。

**习题 3。** 在蒙提霍尔问题中求 $\mathbb{P}[C_1 \cap P_1 \cap H_3]$。

**讨论。** 由乘法法则，$\mathbb{P}[C_1 \cap P_1 \cap H_3] = \mathbb{P}[C_1] \times \mathbb{P}[P_1 \mid C_1] \times \mathbb{P}[H_3 \mid C_1 \cap P_1]$。前两项都是 $\frac{1}{3}$；此时 2 号门与 3 号门后都是山羊，主持人等可能地任开其一，故 $\mathbb{P}[H_3 \mid C_1 \cap P_1] = \frac{1}{2}$。因此 $\mathbb{P}[C_1 \cap P_1 \cap H_3] = \frac{1}{3} \times \frac{1}{3} \times \frac{1}{2} = \frac{1}{18}$。

**习题 4。** 在蒙提霍尔问题中证明 $\mathbb{P}[H_3 \mid C_1] = \frac{1}{2}$。

**讨论。** 已知选手选了 1 号门，奖品等可能地在三扇门后，用全概率法则分三种情况：奖品在 1 号门后（概率 $\frac{1}{3}$）时主持人等可能开 2 号或 3 号门，因此 $H_3$ 的条件概率是 $\frac{1}{2}$；奖品在 2 号门后（概率 $\frac{1}{3}$）时主持人只能开 3 号门，条件概率是 1；奖品在 3 号门后（概率 $\frac{1}{3}$）时主持人只能开 2 号门，条件概率是 0。故 $\mathbb{P}[H_3 \mid C_1] = \frac{1}{3} \times \frac{1}{2} + \frac{1}{3} \times 1 + \frac{1}{3} \times 0 = \frac{1}{2}$。

**习题 5。** 证明 (6) 式的并的界。

**讨论。** 对 $n$ 作归纳。$n = 1$ 时取等号，平凡成立。归纳步骤：记 $B = A_1 \cup \cdots \cup A_{n-1}$，由两事件的容斥式 $\mathbb{P}[B \cup A_n] = \mathbb{P}[B] + \mathbb{P}[A_n] - \mathbb{P}[B \cap A_n] \le \mathbb{P}[B] + \mathbb{P}[A_n]$，再用归纳假设 $\mathbb{P}[B] \le \sum_{i<n} \mathbb{P}[A_i]$ 即得。
