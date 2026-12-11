> 本页是 MIT 6.006 2020 春季官方讲义（MIT OpenCourseWare；© MIT，CC BY-NC-SA 4.0）的英文原文，由生成管线（pdftotext 加编辑性排版）从官方 PDF 汇编而成，内容未作改写；公式按原始记号以 KaTeX 排版。随页展示的中文翻译由海纳协会机器辅助完成并经抽查，是非官方译文，如有出入以英文原文为准。两者仅供本校内部非商业学习使用，不得对外转载。

# 第 3 讲：集合与排序

## 集合接口（L03-L08）

| | 操作 | 描述 |
| --- | --- | --- |
| 容器 | `build(X)` | 给定一个可迭代对象 `X`，用 `X` 中的项构建集合 |
| | `len()` | 返回已存储项的数量 |
| 静态 | `find(k)` | 返回键为 `k` 的已存储项 |
| 动态 | `insert(x)` | 将 `x` 添加到集合（如果已存在键为 `x.key` 的项，则替换该项） |
| | `delete(k)` | 移除并返回键为 `k` 的已存储项 |
| 顺序 | `iter_ord()` | 按键顺序逐个返回已存储项 |
| | `find_min()` | 返回键最小的已存储项 |
| | `find_max()` | 返回键最大的已存储项 |
| | `find_next(k)` | 返回键大于 `k` 且键最小的已存储项 |
| | `find_prev(k)` | 返回键小于 `k` 且键最大的已存储项 |

- 将项以任意顺序存储在数组中可以实现一个（效率不太高的）集合
- 将已存储项按键递增排序可以实现：
  - 更快地查找最小/最大值（位于数组的第一个和最后一个索引处）
  - 通过二分查找更快地查找：$O(\log n)$

*操作 $O(\cdot)$*

| 集合数据结构 | `build(X)` | `find(k)` | `insert(x)` / `delete(k)` | `find_min()` / `find_max()` | `find_prev(k)` / `find_next(k)` |
| --- | --- | --- | --- | --- | --- |
| 数组 | $n$ | $n$ | $n$ | $n$ | $n$ |
| 有序数组 | $n \log n$ | $\log n$ | $n$ | $1$ | $\log n$ |

- 但如何高效地构造一个有序数组？

## 排序

- 给定一个有序数组，我们可以利用二分查找来构建高效的集合数据结构。
- **输入：** 由 $n$ 个数字组成的（静态）数组 $A$
- **输出：** （静态）数组 $B$，它是 $A$ 的一个有序排列
  - **排列：** 包含相同元素但顺序不同的数组
  - **有序：** 对所有 $i \in \{1, \ldots, n\}$ 都有 $B[i - 1] \le B[i]$
- 示例：[8, 2, 4, 9, 3] → [2, 3, 4, 8, 9]
- 如果排序覆盖 $A$（而不是创建一个新数组 $B$，它是 $A$ 的有序版本），则该排序是**破坏性的**
- 如果排序使用 $O(1)$ 的额外空间，则该排序是**原地**的（意味着破坏性：原地 $\subseteq$ 破坏性）

## 排列排序

- $A$ 有 $n!$ 个排列，其中至少有一个是有序的
- 对每个排列，检查其在 $\Theta(n)$ 内是否有序
- 示例： [2, 3, 1] → {[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]}

```python
def permutation_sort(A):                       # O(n!)
    '''Sort A'''
    for B in permutations(A):                  # O(n!)
        if is_sorted(B):                      # O(n)
            return B                          # O(1)
```

- `permutation_sort` 分析：
  - 通过分情况分析证明正确：尝试所有可能性（Brute Force）
  - 运行时间：$\Omega(n! \cdot n)$，这是 **指数级** :(

## 求解递推式

- **代入法：** 猜测一个解，用代表性函数替换，递推式成立
- **递归树：** 画一棵表示递归调用的树，并对各节点处的计算求和
- **主定理：** 一个用于求解许多递推式的公式（R03）

## 选择排序

- 在前缀 `A[:i + 1]` 中找到一个最大的数，并将其交换到 `A[i]`
- 递归地对前缀 `A[:i]` 排序
- 示例： [8, 2, 4, 9, 3], [8, 2, 4, 3, 9], [3, 2, 4, 8, 9], [3, 2, 4, 8, 9], [2, 3, 4, 8, 9]

```python
def selection_sort(A, i = None):              # T(i)
    '''Sort A[:i + 1]'''
    if i is None: i = len(A) - 1              # O(1)
    if i > 0:                                 # O(1)
        j = prefix_max(A, i)                  # S(i)
        A[i], A[j] = A[j], A[i]               # O(1)
        selection_sort(A, i - 1)              # T(i - 1)

def prefix_max(A, i):                         # S(i)
    '''Return index of maximum in A[:i + 1]'''
    if i > 0:                                 # O(1)
        j = prefix_max(A, i - 1)              # S(i - 1)
        if A[i] < A[j]:                       # O(1)
            return j                          # O(1)
    return i                                  # O(1)
```

- `prefix_max` 分析：
  - 基例：对于 $i = 0$，数组只有一个元素，因此最大值的索引为 $i$
  - 归纳：假设对 $i$ 正确，最大值要么是 `A[:i]` 的最大值，要么是 `A[i]` 的最大值，在任一情形下都返回正确的索引。
  - $S(1) = \Theta(1)$，$S(n) = S(n - 1) + \Theta(1)$
    - 代入法：$S(n) = \Theta(n)$，$cn = \Theta(1) + c(n - 1) \implies 1 = \Theta(1)$
    - 递推树：由 $n$ 个节点组成的链，每个节点的工作量为 $\Theta(1)$，$\sum_{i=0}^{n-1} 1 = \Theta(n)$
- `selection_sort` 分析：
  - 基例：对于 $i = 0$，数组只有一个元素，因此已排序
  - 归纳：假设对 $i$ 正确，排序输出的最后一个数就是数组中的最大数，而算法将一个最大数放在那里；于是由归纳假设，`A[:i]` 已排序
  - $T(1) = \Theta(1)$，$T(n) = T(n - 1) + \Theta(n)$
    - 代入法：$T(n) = \Theta(n^2)$，$cn^2 = \Theta(n) + c(n - 1)^2 \implies c(2n - 1) = \Theta(n)$
    - 递推树：由 $n$ 个节点组成的链，每个节点的工作量为 $\Theta(i)$，$\sum_{i=0}^{n-1} i = \Theta(n^2)$

## 插入排序

- 递归排序前缀 `A[:i]`
- 在假设前缀 `A[:i]` 已排序的前提下，通过反复交换来排序前缀 `A[:i + 1]`
- 示例：[8, 2, 4, 9, 3], [2, 8, 4, 9, 3], [2, 4, 8, 9, 3], [2, 4, 8, 9, 3], [2, 3, 4, 8, 9]

```python
def insertion_sort(A, i = None):              # T(i)
    '''Sort A[:i + 1]'''
    if i is None: i = len(A) - 1              # O(1)
    if i > 0:                                 # O(1)
        insertion_sort(A, i - 1)              # T(i - 1)
        insert_last(A, i)                     # S(i)

def insert_last(A, i):                        # S(i)
    '''Sort A[:i + 1] assuming sorted A[:i]'''
    if i > 0 and A[i] < A[i - 1]:             # O(1)
        A[i], A[i - 1] = A[i - 1], A[i]       # O(1)
        insert_last(A, i - 1)                 # S(i - 1)
```

- `insert_last` 分析：
  - 基例：对于 $i = 0$，数组只有一个元素，因此已排序
  - 归纳：假设对 $i$ 正确，如果 `A[i] >= A[i - 1]`，则数组已排序；否则，交换最后两个元素使我们能够通过归纳假设排序 `A[:i]`
  - $S(1) = \Theta(1)$，$S(n) = S(n - 1) + \Theta(1) \implies S(n) = \Theta(n)$
- `insertion_sort` 分析：
  - 基例：对于 $i = 0$，数组只有一个元素，因此已排序
  - 归纳：假设对 $i$ 正确，算法通过归纳假设排序 `A[:i]`，然后如上面所证明，`insert_last` 正确地排序其余部分
  - $T(1) = \Theta(1)$，$T(n) = T(n - 1) + \Theta(n) \implies T(n) = \Theta(n^2)$

## 归并排序

- 递归排序前半部分和后半部分（可假设长度为 2 的幂）
- 将已排序的两半合并为一个有序列表（双指针算法）
- 示例：[7, 1, 5, 6, 2, 4, 9, 3], [1, 7, 5, 6, 2, 4, 3, 9], [1, 5, 6, 7, 2, 3, 4, 9], [1, 2, 3, 4, 5, 6, 7, 9]

```python
def merge_sort(A, a = 0, b = None):                   # T(b - a = n)
    '''Sort A[a:b]'''
    if b is None: b = len(A)                         # O(1)
    if 1 < b - a:                                    # O(1)
        c = (a + b + 1) // 2                         # O(1)
        merge_sort(A, a, c)                          # T(n / 2)
        merge_sort(A, c, b)                          # T(n / 2)
        L, R = A[a:c], A[c:b]                        # O(n)
        merge(L, R, A, len(L), len(R), a, b)         # S(n)

def merge(L, R, A, i, j, a, b):                      # S(b - a = n)
    '''Merge sorted L[:i] and R[:j] into A[a:b]'''
    if a < b:                                        # O(1)
        if (j <= 0) or (i > 0 and L[i - 1] > R[j - 1]): # O(1)
            A[b - 1] = L[i - 1]                       # O(1)
            i = i - 1                                 # O(1)
        else:                                        # O(1)
            A[b - 1] = R[j - 1]                       # O(1)
            j = j - 1                                 # O(1)
        merge(L, R, A, i, j, a, b - 1)                # S(n - 1)
```

- `merge` 分析：
  - 基例：对于 $n = 0$，数组为空，因此空真成立
  - 归纳：假设对 $n$ 正确，$A[r]$ 中的项必须是 $L$ 和 $R$ 的剩余前缀中的最大数，并且由于它们已排序，取末尾项中的最大者即可；剩余部分由归纳法归并
  - $S(0) = \Theta(1)$，$S(n) = S(n - 1) + \Theta(1) \implies S(n) = \Theta(n)$
- `merge_sort` 分析：
  - 基例：对于 $n = 1$，数组只有一个元素，因此已排序
  - 归纳：假设对 $k < n$ 正确，算法通过归纳法对较小的两半排序，然后 `merge` 如上所证归并为有序数组。
  - $T(1) = \Theta(1)$，$T(n) = 2T(n/2) + \Theta(n)$
    - 代入法：猜测 $T(n) = \Theta(n \log n)$ $cn \log n = \Theta(n) + 2c(n/2) \log(n/2) \implies cn \log(2) = \Theta(n)$
    - 递推树：深度为 $\log_2 n$、叶子数为 $n$ 的完全二叉树，第 $i$ 层有 $2^i$ 个节点，每个节点的工作量为 $O(n/2^i)$，总计：$\sum_{i=0}^{\log_2 n} (2^i)(n/2^i) = \sum_{i=0}^{\log_2 n} n = \Theta(n \log n)$
