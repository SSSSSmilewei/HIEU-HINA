> 本页是 MIT 6.006 2020 春季官方讲义（MIT OpenCourseWare；© MIT，CC BY-NC-SA 4.0）的英文原文，由生成管线（pdftotext 加编辑性排版）从官方 PDF 汇编而成，内容未作改写；公式按原始记号以 KaTeX 排版。随页展示的中文翻译由海纳协会机器辅助完成并经抽查，是非官方译文，如有出入以英文原文为准。两者仅供本校内部非商业学习使用，不得对外转载。

# 第 13 讲：Dijkstra 算法

## 回顾

- 加权图上的单源最短路
- 之前：针对小正权或 DAG 的 $O(|V| + |E|)$ 时间算法
- 上次：Bellman-Ford，针对带负权的一般图的 $O(|V||E|)$ 时间算法
- 今天：针对带非负边权的一般图更快，即对于 $e \in E$、$w(e) \ge 0$

| 图 | 权 | 名称 | 运行时间 $O(\cdot)$ | 讲次 |
| --- | --- | --- | --- | --- |
| 一般 | 无权 | BFS | $\lvert V\rvert + \lvert E\rvert$ | L09 |
| DAG | 任意 | DAG 松弛 | $\lvert V\rvert + \lvert E\rvert$ | L11 |
| 一般 | 任意 | Bellman-Ford | $\lvert V\rvert \cdot \lvert E\rvert$ | L12 |
| 一般 | 非负 | Dijkstra | $\lvert V\rvert \log \lvert V\rvert + \lvert E\rvert$ | L13（今天！） |

## 非负边权

- 思路！将 BFS 方法推广到加权图：
  - 扩展一个以源点 $s$ 为中心的球
  - 反复先探索较近的顶点，再探索较远的顶点
  - 但如果事先不知道距离，如何探索较近的顶点呢？:(
- 观察 1：如果权非负，则沿最短路的距离单调增加
  - 即，如果顶点 $u$ 出现在从 $s$ 到 $v$ 的一条最短路上，那么 $\delta(s, u) \le \delta(s, v)$
  - 令 $V_x \subset V$ 为从 $s$ 出发在距离 $\le x$ 内可达的顶点子集
  - 如果 $v \in V_x$，那么从 $s$ 到 $v$ 的任意最短路只包含来自 $V_x$ 的顶点
  - 也许可以一次一个顶点地扩展 $V_x$！（但如果权很大，对每个 $x$ 都进行扩展会很慢）
- 观察 2：如果给定顶点按距 $s$ 距离递增的顺序，就能快速求解 SSSP
  - 删除违背此顺序的边（因为它们不可能参与最短路）
  - 如果存在零权边，仍可能有环：反复将其收缩为单个顶点
  - 在 $O(|V| + |E|)$ 时间内使用 DAG 松弛为每个 $v \in V$ 计算 $\delta(s, v)$

## Dijkstra 算法

- 以著名荷兰计算机科学家 Edsger Dijkstra 命名（实际上是 Dÿkstra！）
- 思路！按距源点 $s$ 距离递增的顺序，对每个顶点的边进行松弛
- 思路！使用数据结构高效地按该顺序找到下一个顶点
- 可更改的优先队列 $Q$，作用于带键和唯一 ID 的元素，支持以下操作：

| 操作 | 描述 |
| --- | --- |
| `Q.build(X)` | 用迭代器 `X` 中的元素初始化 `Q` |
| `Q.delete_min()` | 删除键最小的元素 |
| `Q.decrease_key(id, k)` | 找到 ID 为 `id` 的已存储元素，并将其键改为 `k` |

- 通过交叉链接一个优先队列 $Q'$ 和一个将 ID 映射到 $Q'$ 的字典 $D$ 来实现
- 假设顶点 ID 是从 0 到 $|V| - 1$ 的整数，因此可以对 $D$ 使用直接访问数组
- 为简洁起见，称项 $x$ 为元组 `(x.id, x.key)`
- 对所有 $v \in V$ 设置 $d(s, v) = \infty$，然后设置 $d(s, s) = 0$
- 为每个顶点 $v \in V$ 构建可更改优先队列 $Q$，其中包含一个项 $(v, d(s, v))$
- 当 $Q$ 非空时，从 $Q$ 中删除一个具有最小 $d(s, u)$ 的项 $(u, d(s, u))$
  - 对于出边邻接 $\mathit{Adj}^+(u)$ 中的顶点 $v$：
    - 如果 $d(s, v) > d(s, u) + w(u, v)$：
      - 松弛边 $(u, v)$，即设置 $d(s, v) = d(s, u) + w(u, v)$
      - 将 $Q$ 中 $v$ 的键减小到新的估计值 $d(s, v)$
- 在示例上运行 Dijkstra

## 示例

$d(s, v)$：

| 从 $Q$ 中删除 $v$ | $s$ | $a$ | $b$ | $c$ | $d$ |
| --- | --- | --- | --- | --- | --- |
| $s$ | 0 | $\infty$ | $\infty$ | $\infty$ | $\infty$ |
| $c$ | | 10 | $\infty$ | 3 | $\infty$ |
| $d$ | | 7 | 11 | | 5 |
| $a$ | | 7 | 10 | | |
| $b$ | | | 9 | | |
| $\delta(s, v)$ | 0 | 7 | 9 | 3 | 5 |

（图示见官方 PDF 第 3 页）

## 正确性

- 断言：在 Dijkstra 算法结束时，对所有 $v \in V$ 都有 $d(s, v) = \delta(s, v)$
- 证明：
  - 如果松弛将 $d(s, v)$ 设为 $\delta(s, v)$，那么在算法结束时 $d(s, v) = \delta(s, v)$
    - 松弛只能减小估计值 $d(s, v)$
    - 松弛是安全的，即保持每个 $d(s, v)$ 都是到 $v$ 的某条路径的权（或 $\infty$）
  - 只需证明当顶点 $v$ 从 $Q$ 中被删除时，$d(s, v) = \delta(s, v)$
    - 对从 $Q$ 中删除的前 $k$ 个顶点进行归纳证明
    - 基例（$k = 1$）：$s$ 是从 $Q$ 中删除的第一个顶点，并且 $d(s, s) = 0 = \delta(s, s)$
    - 归纳步：假设对 $k < k'$ 成立，考虑从 $Q$ 中删除的第 $k'$ 个顶点 $v'$
    - 考虑从 $s$ 到 $v'$ 的某条最短路 $\pi$，其中 $w(\pi) = \delta(s, v')$
    - 令 $(x, y)$ 为 $\pi$ 中第一条满足 $y$ 不在前 $k' - 1$ 个之中的边（可能是 $y = v'$）
    - 当 $x$ 从 $Q$ 中被删除时，由归纳法有 $d(s, x) = \delta(s, x)$，因此：

$$\begin{aligned}
d(s, y) &\le \delta(s, x) + w(x, y) && \text{relaxed edge } (x, y) \text{ when removed } x \\
&= \delta(s, y) && \text{subpaths of shortest paths are shortest paths} \\
&\le \delta(s, v') && \text{non-negative edge weights} \\
&\le d(s, v') && \text{relaxation is safe} \\
&\le d(s, y) && v' \text{ is vertex with minimum } d(s, v') \text{ in } Q
\end{aligned}$$

    - 因此 $d(s, v') = \delta(s, v')$，符合要求

## 运行时间

- 统计可更改优先队列 $Q$ 上的操作次数，假设它包含 $n$ 个元素：

| 操作 | 时间 | Dijkstra 中的出现次数 |
| --- | --- | --- |
| `Q.build(X)` ($n = \lvert X\rvert$) | $B_n$ | 1 |
| `Q.delete_min()` | $M_n$ | $\lvert V\rvert$ |
| `Q.decrease_key(id, k)` | $D_n$ | $\lvert E\rvert$ |

- 总运行时间为 $O(B_{|V|} + |V| \cdot M_{|V|} + |E| \cdot D_{|V|})$
- 假设对图进行剪枝，只搜索从源点可达的顶点，因此 $|V| = O(|E|)$

| 优先队列 $Q'$（作用于 $n$ 个元素） | `build(X)` | `delete_min()` | `decrease_key(id, k)` | Dijkstra $O(\cdot)$（$n = \lvert V\rvert = O(\lvert E\rvert)$） |
| --- | --- | --- | --- | --- |
| 数组 | $n$ | $n$ | $1$ | $\lvert V\rvert^2$ |
| 二叉堆 | $n$ | $\log n_{(a)}$ | $\log n$ | $\lvert E\rvert \log \lvert V\rvert$ |
| 斐波那契堆 | $n$ | $\log n_{(a)}$ | $1_{(a)}$ | $\lvert E\rvert + \lvert V\rvert \log \lvert V\rvert$ |

- 如果图是稠密的，即 $|E| = \Theta(|V|^2)$，则使用数组作为 $Q'$ 会得到 $O(|V|^2)$ 时间
- 如果图是稀疏的，即 $|E| = \Theta(|V|)$，则使用二叉堆作为 $Q'$ 会得到 $O(|V| \log |V|)$ 时间
- 斐波那契堆在理论上对所有情形都很好，但在实践中使用不多
- 我们不会在 6.006 中讨论斐波那契堆（详见 6.854 或 CLRS 第 19 章）
- 在理论问题中使用时，应假设 Dijkstra 的运行时间为 $O(|E| + |V| \log |V|)$

## 总结：带权单源最短路

| 图 | 权 | 名称 | 运行时间 $O(\cdot)$ |
| --- | --- | --- | --- |
| 一般 | 无权 | BFS | $\lvert V\rvert + \lvert E\rvert$ |
| DAG | 任意 | DAG 松弛 | $\lvert V\rvert + \lvert E\rvert$ |
| 一般 | 非负 | Dijkstra | $\lvert V\rvert \log \lvert V\rvert + \lvert E\rvert$ |
| 一般 | 任意 | Bellman-Ford | $\lvert V\rvert \cdot \lvert E\rvert$ |

- 那么全源最短路呢？
- 运行 SSSP 算法 $|V|$ 次实际上相当不错，因为输出规模为 $O(|V|^2)$
- 对于带负权的一般图，可以做到比 $|V| \cdot O(|V| \cdot |E|)$ 更好（下次讲！）
