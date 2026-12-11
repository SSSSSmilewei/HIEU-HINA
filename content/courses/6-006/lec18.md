> 本页是 MIT 6.006 2020 春季官方讲义（MIT OpenCourseWare；© MIT，CC BY-NC-SA 4.0）的英文原文，由生成管线（pdftotext 加编辑性排版）从官方 PDF 汇编而成，内容未作改写；公式按原始记号以 KaTeX 排版。随页展示的中文翻译由海纳协会机器辅助完成并经抽查，是非官方译文，如有出入以英文原文为准。两者仅供本校内部非商业学习使用，不得对外转载。

# 第 18 讲：动态规划（四）：钢条、子集和、伪多项式

## 动态规划步骤（SRTBOT）

1. **子问题定义** —— 子问题 $x \in X$
   - 用文字、以参数的形式描述子问题的含义
   - 通常是输入的子集：序列的前缀、后缀、连续子串
   - 通常将多个输入上的可能子集相乘
   - 通常记录部分状态：通过递增某些辅助变量来增加子问题
   - 通常比给定整数更小的整数（今天的重点）
2. **递归地关联子问题解** —— $x(i) = f(x(j), \ldots)$，针对一个或多个 $j < i$
   - 找出一个关于子问题解的问题：如果你知道该问题的答案，就能把该子问题归约到更小的子问题
   - 在局部暴力枚举该问题的所有可能答案
3. **拓扑序**，用以论证该关系无环，且子问题构成一个 DAG
4. **基例**
   - 给出所有（可达的）独立子问题的解，在这些子问题处上述关系不再适用
5. **原问题**
   - 说明如何从子问题的解计算原问题的解
   - 可能使用父指针来恢复实际解，而不仅仅是目标函数值
6. **时间分析**
   - $\sum_{x \in X} \mathrm{work}(x)$，或者如果对所有 $x \in X$ 都有 $\mathrm{work}(x) = O(W)$，那么 $|X| \cdot O(W)$
   - $\mathrm{work}(x)$ 度量关系中的非递归工作；将递归视为花费 $O(1)$ 时间

## 钢条切割

- 给定长度为 $L$ 的钢条，以及对于所有 $\ell \in \{1, 2, \ldots, L\}$，长度为 $\ell$ 的钢条的价值 $v(\ell)$
- **目标：** 切割钢条，使切出的钢条段的价值最大
- **示例：** $L = 7$、$v = [0, 1, 10, 13, 18, 20, 31, 32]$（以 $\ell = 0 \ldots 7$ 为索引）
- 也许可以贪心地取单位长度价值最高的？
- **不行！** $\arg\max_\ell v[\ell]/\ell = 6$，而将 $[6, 1]$ 分割会得到 $32$，这并不是最优的！
- **解法：** $v[2] + v[2] + v[3] = 10 + 10 + 13 = 33$
- 关于分割价值的最大化问题

1. **子问题**
   - $x(\ell)$：切割长度为 $\ell$ 的钢条所能获得的最大价值
   - 对于 $\ell \in \{0, 1, \ldots, L\}$
2. **关联**
   - 第一段具有某个长度 $p$（猜测！）
   - $x(\ell) = \max\{v(p) + x(\ell - p) \mid p \in \{1, \ldots, \ell\}\}$
3. **拓扑序**
   - 递增 $\ell$：子问题 $x(\ell)$ 只依赖于严格更小的 $\ell$，因此无环
4. **基例**
   - $x(0) = 0$（长度为零的钢条没有价值！）
5. **原问题**
   - 切割长度为 $L$ 的钢条所能获得的最大价值是 $x(L)$
   - 存储选择以重建切割方案
   - 如果当前钢条长度为 $\ell$，且最优选择为 $\ell'$，则剩余部分是钢条段 $p = \ell - \ell'$
   - （子问题 DAG 中的最大权路径！）
6. **时间**
   - 子问题数量：$L + 1$
   - 每个子问题的工作量：$O(\ell) = O(L)$
   - $O(L^2)$ 运行时间

## 这是多项式时间吗？

- （强）多项式时间意味着运行时间以按字度量的输入规模为变量的常数次多项式为上界
- 在钢条切割中，输入规模为 $L + 1$ 个字（一个整数 $L$，以及 $v$ 中的 $L$ 个整数）
- $O(L^2)$ 是关于 $L + 1$ 的常数次多项式，因此 **是**：（强）多项式时间

```python
# recursive
x = {}
def cut_rod(l, v):
    if l < 1:   return 0                                        # base case
    if l not in x:                                              # check memo
        for piece in range(1, l + 1):                           # try piece
            x_ = v[piece] + cut_rod(l - piece, v)               # recurrence
            if (l not in x) or (x[l] < x_):                     # update memo
                x[l] = x_
    return x[l]
```

```python
# iterative
def cut_rod(L, v):
    x = [0] * (L + 1)                                           # base case
    for l in range(L + 1):                                      # topological order
        for piece in range(1, l + 1):                           # try piece
            x_ = v[piece] + x[l - piece]                        # recurrence
            if x[l] < x_:                                       # update memo
                x[l] = x_
    return x[L]
```

```python
# iterative with parent pointers
def cut_rod_pieces(L, v):
    x = [0] * (L + 1)                                           # base case
    parent = [None] * (L + 1)                                   # parent pointers
    for l in range(1, L + 1):                                   # topological order
        for piece in range(1, l + 1):                           # try piece
            x_ = v[piece] + x[l - piece]                        # recurrence
            if x[l] < x_:                                       # update memo
                x[l] = x_
                parent[l] = l - piece                           # update parent
    l, pieces = L, []
    while parent[l] is not None:                                # walk back through parents
        piece = l - parent[l]
        pieces.append(piece)
        l = parent[l]
    return pieces
```

## 子集和




- **输入：** $n$ 个正整数组成的序列 $A = \{a_0, a_1, \ldots, a_n\}$
- **输出：** 是否存在 $A$ 的子集恰好求和为 $T$？（即 $\exists A' \subseteq A$ 使得 $\sum_{a \in A'} a = T$？）
- **例子：** $A = (1, 3, 4, 12, 19, 21, 22)$、$T = 47$ 允许取 $A' = \{3, 4, 19, 21\}$
- 这是优化问题吗？是判定问题！答案就是 YES 或 NO、TRUE 或 FALSE
- 上例的答案是 YES。但对某些 $T$ 答案是 NO，例如 $2, 6, 9, 10, 11, \ldots$

1. **子问题**
   - $x(i, t)$ = $A[i:]$ 的某个子集是否能恰好求和为 $t$？
   - 对 $i \in \{0, 1, \ldots, n\}$、$t \in \{0, 1, \ldots, T\}$
2. **递推**
   - **思路：** 第一个物品 $a_i$ 在不在某个合法子集 $A'$ 里？（猜！）
   - 在，则用剩余物品去凑 $t - A[i]$
   - 不在，则用剩余物品去凑 $t$
   - $x(i, t) = $ 若 $t \ge A[i]$ 取 $x(i + 1, t - A[i])$，或恒可取 $x(i + 1, t)$
3. **求解顺序**
   - 子问题 $x(i, t)$ 只依赖严格更大的 $i$，故无环
   - 按 $i$ 递减序求解
4. **基例**
   - 对 $i \in \{0, \ldots, n\}$ 有 $x(i, 0) = \mathrm{YES}$（空间恰好装满！）
   - 对 $t \in \{1, \ldots, T\}$ 有 $x(0, t) = \mathrm{NO}$（没有物品可装了）
5. **原问题**
   - 原问题由 $x(0, T)$ 给出
   - **例子：** $A = (3, 4, 3, 1)$、$T = 6$；解：$A' = (3, 3)$
   - 自底向上：解出全部子问题（例中共 35 个）
   - 自顶向下：只解可达的子问题（例中只有 14 个！）
6. **时间**
   - 子问题数 $O(nT)$，每个 $O(1)$ 工作量，共 $O(nT)$ 时间

## 这是多项式吗？

- 输入规模是 $n + 1$：一个整数 $T$ 和 $A$ 中的 $n$ 个整数
- $O(nT)$ 是否被 $n + 1$ 中的多项式从上界约束？**不**，不一定
- 在 $w$ 位 Word-RAM 上，$T \le 2^w$ 和 $w \ge \lg(n + 1)$，但我们没有 $w$ 的上界
- 例如，$w = n$ 并非不合理，但此时运行时间是 $O(n \cdot 2^n)$，这是指数级的

## 伪多项式

- 若算法具有**伪多项式时间**：其运行时间以「输入规模与输入整数的数值」为变量的常数次多项式为上界
- 当输入整数的数值不超过输入规模的多项式界（即 $n^{O(1)}$）时，这类算法就是多项式时间的（这也正是基数排序能以 $O(n)$ 运行的情形）
- 计数排序 $O(n + u)$、基数排序 $O(n \log_n u)$、直接访问数组构建 $O(n + u)$、以及 Fibonacci 的 $O(n)$，都是我们已经见过的伪多项式算法
- 基数排序其实是**弱多项式**（介于强多项式与伪多项式之间的概念）：运行时间以按**位**度量的输入规模（即输入整数的对数）为变量的常数次多项式为上界
- 与钢条切割对照——它是多项式时间的
  - 对 $L$ 确有伪多项式依赖
  - 但幸运的是输入里同样有 $L$ 个整数
  - 若只给出可售长度的一个子集（背包问题——它是钢条切割与子集和的推广，见研习课），算法就只是伪多项式的了




## 复杂度

- 当整数不是多项式有界时，子集和是否可在多项式时间内求解？
- 如果 $P \neq NP$，则不能。这意味着什么？下节课！

## 动态规划的主要特征

- 回顾课堂中的示例
- **子问题：**
  - 前缀/后缀：Bowling、LCS、LIS、Floyd–Warshall、钢条切割（巧合的是，它们实际上是整数子问题）、子集和
  - 子串：交替硬币游戏、算术括号化
  - 多个序列：LCS
  - 整数：Fibonacci、钢条切割、子集和
    - 伪多项式：Fibonacci、子集和
  - 顶点：DAG 最短路、Bellman–Ford、Floyd–Warshall
- **子问题约束/扩展：**
  - 非扩展约束：LIS（包含第一个元素）
  - $2\times$ 扩展：交替硬币游戏（谁先走？）、算术括号化（$\min/\max$）
  - $\Theta(1)\times$ 扩展：钢琴指法（首次手指分配）
  - $\Theta(n)\times$ 扩展：Bellman–Ford（边数）
- **关系：**
  - 分支数 = 每个子问题所依赖的子问题数量
  - $\Theta(1)$ 分支：Fibonacci、Bowling、LCS、交替硬币游戏、Floyd–Warshall、子集和
  - $\Theta(\mathrm{degree})$ 分支（运行时间中 $|E|$ 的来源）：DAG 最短路、Bellman–Ford
  - $\Theta(n)$ 分支：LIS、算术括号化、钢条切割
  - 合并多个解（不是子问题 DAG 中的路径）：Fibonacci、Floyd–Warshall、算术括号化
- **原问题：**
  - 合并多个子问题：DAG 最短路、Bellman–Ford、Floyd–Warshall、LIS、钢琴指法
