> 本页是 MIT 6.006 2020 春季官方讲义（MIT OpenCourseWare；© MIT，CC BY-NC-SA 4.0）的英文原文，由生成管线（pdftotext 加编辑性排版）从官方 PDF 汇编而成，内容未作改写；公式按原始记号以 KaTeX 排版。随页展示的中文翻译由海纳协会机器辅助完成并经抽查，是非官方译文，如有出入以英文原文为准。两者仅供本校内部非商业学习使用，不得对外转载。

# 第 5 讲：线性排序（计数排序、基数排序）

## 回顾

- 比较搜索下界：任何具有 $n$ 个节点的决策树高度为 $\ge \lceil \lg(n+1) \rceil - 1$
- 使用随机访问索引可以更快：一种具有线性分支因子的操作！
- **直接访问数组**很快，但可能使用大量空间（$\Theta(u)$）
- 通过将键空间 $u$ 映射（**哈希**）到 $m = \Theta(n)$ 来解决空间问题
- **哈希表**提供**期望** $O(1)$ 时间的操作，如果是动态的则为**摊还**
- 期望与输入无关：从**全域**哈希族中随机选择哈希函数
- 数据结构概览！
- 上次我们实现了更快的查找。我们也能实现更快的排序吗？

*操作 $O(\cdot)$*

| 数据结构 | `build(X)` | `find(k)` | `insert(x)` / `delete(k)` | `find_min()` / `find_max()` | `find_prev(k)` / `find_next(k)` |
| --- | --- | --- | --- | --- | --- |
| 数组 | $n$ | $n$ | $n$ | $n$ | $n$ |
| 有序数组 | $n \log n$ | $\log n$ | $n$ | $1$ | $\log n$ |
| 直接访问数组 | $u$ | $1$ | $1$ | $u$ | $u$ |
| 哈希表 | $n^{(e)}$ | $1^{(e)}$ | $1^{(a)(e)}$ | $n$ | $n$ |

## 比较排序下界

- 比较模型意味着算法决策树是二叉的（常数分支因子）
- 要求叶子数 $L \ge$ 可能输出数
- 树高下界为 $\Omega(\log L)$，因此最坏情形运行时间为 $\Omega(\log L)$
- 要对 $n$ 个元素的数组排序，输出数为 $n!$ 种排列
- 因此高度下界为 $\log(n!) \ge \log((n/2)^{n/2}) = \Omega(n \log n)$
- 所以归并排序在比较模型中是最优的
- 我们能否利用直接访问数组来更快地排序？

## 直接访问数组排序

- **示例：** [5, 2, 7, 0, 4]
- 假设所有键都是范围 $\{0, \ldots, u - 1\}$ 内的**唯一**非负整数，因此 $n \le u$
- 在 $\Theta(n)$ 时间内将每个项插入大小为 $u$ 的直接访问数组
- 在 $\Theta(u)$ 时间内按它们在直接访问数组中出现的顺序返回项
- 运行时间为 $\Theta(u)$，如果 $u = \Theta(n)$ 则为 $\Theta(n)$。耶！

```python
def direct_access_sort(A):
    "Sort A assuming items have distinct non-negative keys"
    u = 1 + max([x.key for x in A])   # O(n) find maximum key
    D = [None] * u                    # O(u) direct access array
    for x in A:                       # O(n) insert items
        D[x.key] = x
    i = 0
    for key in range(u):              # O(u) read out items in order
        if D[key] is not None:
            A[i] = D[key]
            i += 1
```

- 如果键处于更大的范围，比如 $u = \Omega(n^2) < n^2$，会怎样？
- **想法！** 将每个键 $k$ 表示为元组 $(a, b)$，其中 $k = an + b$ 且 $0 \le b < n$
- 具体地，$a = \lfloor k/n \rfloor < n$ 和 $b = (k \bmod n)$（只是一个以 $n$ 为基的 2 位数！）
- 这是 Python 的内置操作 `(a, b) = divmod(k, n)`
- **示例：** [17, 3, 24, 22, 12] $\Rightarrow$ [(3,2), (0,3), (4,4), (4,2), (2,2)] $\Rightarrow$ [32, 03, 44, 42, 22]($n=5$)
- 我们如何对元组排序？

## 元组排序

- 项的键是等长元组，即项 `x.key` = $(x.k_1, x.k_2, x.k_2, \ldots)$
- 希望按**字典序**对所有条目排序，因此第一个键 $k_1$ 是最高有效位
- 如何排序？**想法！** 使用其他**辅助排序算法**分别对每个键排序
- （就像在电子表格中按多列对行排序）
- 按什么顺序对它们排序？从最低有效位到最高有效位！
- **练习：** [3**2**, 0**3**, 4**4**, 4**2**, 2**2**] $\Longrightarrow$ **[42, 22, 32, 03, 44]** $\Longrightarrow$ [03, 22, 32, 42, 44]($n=5$)
- **想法！** 使用元组排序配合**辅助直接访问数组排序**来对元组 $(a, b)$ 排序
- **问题！** 许多整数可能具有相同的 $a$ 或 $b$ 值，即使输入键互不相同
- 需要一种允许**重复键**且保持输入顺序的排序
- 希望排序是**稳定的：** 重复键在输出中出现的顺序与输入相同
- 直接访问数组排序甚至无法对含有重复键的数组排序！
- 我们能否修改直接访问数组排序，使其以稳定的方式容纳多个键？

## 计数排序

- 不在每个数组索引处存储单个项，而是存储一条链，就像哈希一样！
- 为了稳定性，链数据结构应记住项被添加的顺序
- 使用维护插入顺序的**序列**数据结构
- 要插入项 $x$，将其插入到索引 `x.key` 处链的末尾
- 然后为了排序，按序列顺序遍历所有链，逐个返回项

```python
def counting_sort(A):
    "Sort A assuming items have non-negative keys"
    u = 1 + max([x.key for x in A])   # O(n) find maximum key
    D = [[] for i in range(u)]        # O(u) direct access array of chains
    for x in A:                       # O(n) insert into chain at x.key
        D[x.key].append(x)
    i = 0
    for chain in D:                   # O(u) read out items in order
        for x in chain:
            A[i] = x
            i += 1
```

## 基数排序

- **思路！** 如果 $u < n^2$，使用带**辅助计数排序**的元组排序来排序元组 $(a, b)$
- 先排序最低有效键 $b$，再排序最高有效键 $a$
- 稳定性确保之前的排序结果保持有序
- 该算法的运行时间为 $O(2n) = O(n)$。太棒了！
- 如果每个键都 < $n^c$（对某个正数 $c = \log_n(u)$），则每个键在以 $n$ 为基时最多有 $c$ 位
- 一个 $c$ 位数可以在 $O(c)$ 时间内写成一个 $c$ 元素元组
- 我们在 $O(n)$ 时间内对 $c$ 个基为 $n$ 的数字分别排序
- 因此，带**辅助计数排序**的元组排序总运行时间为 $O(cn)$
- 如果 $c$ 是常数，即每个键都是 $\le n^c$，则该排序是线性的 $O(n)$！

```python
def radix_sort(A):
    "Sort A assuming items have non-negative keys"
    n = len(A)
    u = 1 + max([x.key for x in A])             # O(n) find maximum key
    c = 1 + (u.bit_length() // n.bit_length())
    class Obj: pass
    D = [Obj() for a in A]
    for i in range(n):                          # O(nc) make digit tuples
        D[i].digits = []
        D[i].item = A[i]
        high = A[i].key
        for j in range(c):                      # O(c) make digit tuple
            high, low = divmod(high, n)
            D[i].digits.append(low)
    for i in range(c):                          # O(nc) sort each digit
        for j in range(n):                      # O(n) assign key i to tuples
            D[j].key = D[j].digits[i]
        counting_sort(D)                        # O(n) sort on digit i
    for i in range(n):                          # O(n) output to A
        A[i] = D[i].item
```

| 算法 | 时间 $O(\cdot)$ | 原地？ | 稳定？ | 备注 |
| --- | --- | --- | --- | --- |
| 插入排序 | $n^2$ | 是 | 是 | 对于 k-邻近情形为 $O(nk)$ |
| 选择排序 | $n^2$ | 是 | 否 | $O(n)$ 次交换 |
| 归并排序 | $n \log n$ | 否 | 是 | 稳定，比较次数最优 |
| 计数排序 | $n+u$ | 否 | 是 | 当 $u = O(n)$ 时为 $O(n)$ |
| 基数排序 | $n + n\log_n(u)$ | 否 | 是 | 当 $u = O(n^c)$ 时为 $O(n)$ |
