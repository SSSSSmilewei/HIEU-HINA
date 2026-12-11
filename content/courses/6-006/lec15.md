> 本页是 MIT 6.006 2020 春季官方讲义（MIT OpenCourseWare；© MIT，CC BY-NC-SA 4.0）的英文原文，由生成管线（pdftotext 加编辑性排版）从官方 PDF 汇编而成，内容未作改写；公式按原始记号以 KaTeX 排版。随页展示的中文翻译由海纳协会机器辅助完成并经抽查，是非官方译文，如有出入以英文原文为准。两者仅供本校内部非商业学习使用，不得对外转载。

# 第 15 讲：动态规划（一）：SRTBOT、斐波那契、DAG、保龄球

## 如何解决一个算法问题（复习）

- 归约到你已经知道的问题（使用数据结构或算法）

  | 搜索数据结构 | 排序算法 | 图算法 |
  | --- | --- | --- |
  | 数组 | 插入排序 | 广度优先搜索 |
  | 链表 | 选择排序 | DAG 松弛（DFS + 拓扑） |
  | 动态数组 | 归并排序 | Dijkstra |
  | 有序数组 | 计数排序 | Bellman-Ford |
  | 直接访问数组 | 基数排序 | Johnson |
  | 哈希表 | AVL 排序 | |
  | AVL 树 | 堆排序 | |
  | 二叉堆 | | |

- 设计你自己的递归算法
  - 用常数大小的程序求解任意输入
  - 需要循环或递归，通过归纳法分析
  - 递归函数调用：图中的顶点，若 $B$ 调用 $A$，则从 $A \to B$ 出发有一条有向边
  - 递归调用的依赖图必须无环（如果能够终止）
  - 根据图的形状分类

    | 类别 | 图 |
    | --- | --- |
    | 暴力法 | 星形 |
    | 减治 | 链 |
    | 分治 | 树 |
    | 动态规划 | DAG |
    | 贪心/增量 | 子图 |

  - 困难之处在于用归纳思维构造关于子问题的递推式
  - 如何递归地求解问题（SRT BOT）
    1. 子问题定义
    2. 递归地关联子问题的解
    3. 子问题上的拓扑序（⇒ 子问题 DAG）
    4. 关系的基例
    5. 通过子问题得到原问题的解
    6. 时间分析

## SRT BOT 框架中的归并排序

- 对包含 $n$ 个元素的数组 $A$ 进行归并排序，可以在 SRT BOT 中表示如下：
  - 子问题：$S(i, j)$ = 对 $A[i : j]$ 中元素排序后的数组，其中 $0 \le i \le j \le n$
  - 关系：$S(i, j) = \mathrm{merge}(S(i, m), S(m, j))$，其中 $m = \lfloor (i + j)/2 \rfloor$
  - 拓扑序：递增 $j - i$
  - 基例：$S(i, i+1) = [A[i]]$
  - 原问题：$S(0, n)$
  - 时间：$T(n) = 2T(n/2) + O(n) = O(n \lg n)$
- 在这种情况下，子问题 DAG 是一棵树（分治）

## Fibonacci 数

- 假设我们想计算第 $n$ 个 Fibonacci 数 $F_n$
- 子问题：$F(i)$ = 第 $i$ 个 Fibonacci 数 $F_i$，其中 $i \in \{0, 1, \ldots, n\}$
- 关系：$F(i) = F(i-1) + F(i-2)$（Fibonacci 数的定义）
- 拓扑序：递增 $i$
- 基例：$F(0) = 0$、$F(1) = 1$
- 原问题：$F(n)$

```python
def fib(n):
    if n < 2: return n                           # base case
    return fib(n - 1) + fib(n - 2)               # recurrence
```

- 分治意味着递归调用树（画出树）
- 时间：$T(n) = T(n-1) + T(n-2) + O(1) > 2T(n-2)$，$T(n) = \Omega(2^{n/2})$ 指数级…… :(
- 子问题 $F(k)$ 被计算了不止一次！（$F(n-k)$ 次）
- 我们能避免这种浪费吗？

## 复用子问题解

- 将子问题依赖关系画成 DAG
- 要求解，可以：
  - 自顶向下：在备忘录中记录子问题解并复用（递归 + 记忆化）
  - 自底向上：按拓扑排序顺序求解子问题（通常通过循环）
- 对于 Fibonacci，有 $n + 1$ 个子问题（顶点）和 $< 2n$ 个依赖关系（边）
- 计算所需时间则为 $O(n)$ 次加法

```python
# recursive solution (top down)
def fib(n):
    memo = {}
    def F(i):
        if i < 2: return i                         # base cases
        if i not in memo:                          # check memo
            memo[i] = F(i - 1) + F(i - 2)          # relation
        return memo[i]
    return F(n)                                    # original
```

```python
# iterative solution (bottom up)
def fib(n):
    F = {}
    F[0], F[1] = 0, 1                              # base cases
    for i in range(2, n + 1):                      # topological order
        F[i] = F[i - 1] + F[i - 2]                 # relation
    return F[n]                                    # original
```

- 一个微妙之处是 Fibonacci 数会增长到 $\Theta(n)$ 位长，可能达到 $\gg$ 个字长 $w$
- 每次加法花费 $O(\lceil n/w \rceil)$ 时间
- 因此总代价为 $O(n\lceil n/w \rceil) = O(n + n^2/w)$ 时间

## 动态规划

- Richard Bellman 创造的奇怪名称
  - 想要政府资助，需要一个酷炫名称来掩饰自己在做数学！
  - 更新（动态）一个计划或日程（program）
- 递归解的存在意味着子问题可分解¹
- 递归算法意味着一个计算图
- 如果子问题依赖重叠（DAG，入度 > 1），就是动态规划
- “递归但复用”（自顶向下：记录并查找子问题解）
- “小心的暴力求解”（自底向上：按顺序做每个子问题）
- 常用于计数/优化问题：几乎显然正确的递推式

¹ 这个性质通常称为最优子结构。它是递归的性质，而不仅仅是动态规划的性质

## 如何递归地解决问题（SRT BOT）

1. 子问题定义 —— 子问题 $x \in X$
   - 用文字描述子问题的含义，以参数表示
   - 通常是输入的子集：序列的前缀、后缀、连续子串
   - 通常记录部分状态：通过递增某些辅助变量来添加子问题
2. 递归地关联子问题解 —— 对一个或多个 $j < i$ 的 $x(i) = f(x(j), \ldots)$
3. 拓扑序以论证关系无环且子问题构成 DAG
4. 基例
   - 给出所有（可达的）独立子问题的解，在这些子问题中关系不再适用
5. 原问题
   - 展示如何从子问题的解计算原问题的解
   - 可能使用父指针来恢复实际解，而不仅仅是目标函数
6. 时间分析
   - $\sum\limits_{x \in X} \mathrm{work}(x)$，或者如果对所有 $x \in X$ 有 $\mathrm{work}(x) = O(W)$，则 $|X| \cdot O(W)$
   - $\mathrm{work}(x)$ 度量关系中的非递归工作；将递归视为花费 $O(1)$ 时间

## DAG 最短路

- 回顾 DAG SSSP 问题：给定一个 DAG $G$ 和顶点 $s$，对所有 $v \in V$ 计算 $\delta(s, v)$
- 子问题：对所有 $v \in V$ 的 $\delta(s, v)$
- 关系：$\delta(s, v) = \min\{\delta(s, u) + w(u, v) \mid u \in \mathit{Adj}^-(v)\} \cup \{\infty\}$
- 拓扑序：$G$ 的拓扑序
- 基例：$\delta(s, s) = 0$
- 原问题：所有子问题
- 时间：$\sum\limits_{v \in V} O(1 + |\mathit{Adj}^-(v)|) = O(|V| + |E|)$
- DAG 松弛计算出的最小值与该动态规划相同，只是
  - 逐步进行（如果新值 < min，则通过边松弛更新 min），并且
  - 从 $u$ 和 $\mathit{Adj}^+(u)$ 的角度，而不是从 $v$ 和 $\mathit{Adj}^-(v)$ 的角度

## 保龄球

- 给定 $n$ 个标记为 $0, 1, \ldots, n - 1$ 的球瓶
- 球瓶 $i$ 的值为 $v_i$
- 与球瓶大小相近的球可以击中
  - 1 个球瓶 $i$，此时得到 $v_i$ 分
  - 2 个相邻球瓶 $i$ 和 $i + 1$，此时得到 $v_i \cdot v_{i+1}$ 分
- 一旦球瓶被击中，就不能再次被击中（被移除）
- 问题：投掷零个或多个球以最大化总得分
- 示例：$[-1, 1, 1, 1, 9, 9, 3, -3, -5, 2, 2]$

## 保龄球算法

- 让我们从一个更熟悉的分治算法开始：
  - 子问题：$B(i, j)$ = 仅从球瓶 $i, i+1, \ldots, j-1$ 开始的最大得分，对于 $0 \le i \le j \le n$
  - 关系：
    - $m = \lfloor (i + j)/2 \rfloor$
    - 要么同时击中 $m$ 和 $m + 1$，要么不击中
    - $B(i, j) = \max\{v_m \cdot v_{m+1} + B(i, m) + B(m+2, j),\ B(i, m+1) + B(m+1, j)\}$
  - 拓扑序：递增 $j - i$
  - 基例：$B(i, i) = 0$、$B(i, i+1) = \max\{v_i, 0\}$
  - 原问题：$B(0, n)$
  - 时间：$T(n) = 4T(n/2) + O(1) = O(n^2)$
- 该算法可行，但不是很快速，而且不易推广（例如，允许一个更大的球一次击中三个球）
- 动态规划算法：使用后缀
  - 子问题：$B(i)$ = 仅从球瓶 $i, i+1, \ldots, n-1$ 开始的最大得分，对于 $0 \le i \le n$
  - 关系：
    - 对第一个球瓶（原球瓶 $i$）可能发生的情况进行局部暴力枚举：跳过球瓶、击中一个球瓶、击中两个球瓶
    - 归约到更小的后缀并递归，要么 $B(i+1)$，要么 $B(i+2)$
    - $B(i) = \max\{B(i+1),\ v_i + B(i+1),\ v_i \cdot v_{i+1} + B(i+2)\}$
  - 拓扑序：递减 $i$（对于 $i = n, n-1, \ldots, 0$）
  - 基例：$B(n) = B(n+1) = 0$
  - 原问题：$B(0)$
  - 时间：（假设使用记忆化）
    - $\Theta(n)$ 个子问题 · 每个子问题 $\Theta(1)$ 工作
    - $\Theta(n)$ 总时间
- 快速且易于推广！
- 等价于子问题 DAG 中的最大权路径：

（图示见官方 PDF 第 6 页）

## 保龄球代码

- 将 SRT BOT 规范转换为代码是自动/直接的
- 以下是上述保龄球动态规划的结果：

```python
# recursive solution (top down)
def bowl(v):
    memo = {}
    def B(i):
        if i >= len(v): return 0                   # base cases
        if i not in memo:                          # check memo
            memo[i] = max(B(i+1),                  # relation: skip pin i
                v[i] + B(i+1),                     # OR bowl pin i separately
                v[i] * v[i+1] + B(i+2))            # OR bowl pins i and i+1 together
        return memo[i]
    return B(0)                                    # original
```

```python
# iterative solution (bottom up)
def bowl(v):
    B = {}
    B[len(v)] = 0                                  # base cases
    B[len(v)+1] = 0
    for i in reversed(range(len(v))):              # topological order
        B[i] = max(B[i+1],                         # relation: skip pin i
             v[i] + B(i+1),                        # OR bowl pin i separately
             v[i] * v[i+1] + B(i+2))               # OR bowl pins i and i+1 together
    return B[0]                                    # original
```

## 如何关联子问题解

- 我们为定义子问题解之间的关系所遵循的一般方法：
  - 找出一个关于子问题解的问题，如果你知道该问题的答案，就会归约到“更小”的子问题
    - 在保龄球的情形中，问题是“我们如何投掷前几个球瓶？”
  - 然后通过对所有可能答案进行尝试并取最优，来局部暴力求解该问题
    - 在保龄球的情形中，我们取最大值，因为问题要求最大化
  - 或者，我们可以认为是在正确猜测该问题的答案，并直接递归；但随后我们实际上会检查所有可能的猜测，并返回“最优”者
- 效率的关键在于该问题具有少量（多项式数量）的可能答案，因此暴力求解不会太昂贵
- 通常（但并非总是）计算该关系的非递归工作等于我们尝试的答案数量
