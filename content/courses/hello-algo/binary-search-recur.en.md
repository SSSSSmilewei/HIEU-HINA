# Divide-and-conquer search

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

As we have seen, search algorithms fall into two broad categories.

- **Brute-force search** traverses the data structure and takes $O(n)$ time.
- **Adaptive search** exploits the way the data is organized or uses prior information. It can take as little as $O(\log n)$ or even $O(1)$ time.

In fact, **search algorithms that run in $O(\log n)$ time commonly use divide and conquer**. Examples include binary search and searches in trees.

- At each step, binary search reduces the problem of searching an array to that of searching one half of it. This continues until the search interval is empty or the target is found.
- Trees illustrate divide and conquer. In data structures such as binary search trees, AVL trees, and heaps, the various operations all take $O(\log n)$ time.

Here is how binary search uses divide and conquer.

- **The problem can be divided**. Comparing the middle element with the target recursively reduces a search of the whole array to a search of one half.
- **The subproblems are independent**. Each round of binary search handles just one subproblem, independently of the others.
- **There are no subproblem results to combine**. Binary search looks for a single element. Solving the remaining subproblem also solves the original problem.

Divide and conquer speeds up search because a brute-force scan rules out only one candidate per step, **whereas divide-and-conquer search can rule out half the candidates at once**.

### Implementing binary search with divide and conquer

In an earlier chapter, we implemented binary search iteratively. Now we will implement it recursively using divide and conquer.

> **Question**
>
> Given a sorted array `nums` of length $n$ with distinct elements, find `target`.

Let $f(i, j)$ denote the subproblem of searching the closed interval $[i, j]$.

Start with the original problem $f(0, n-1)$ and perform binary search as follows.

1. Compute the midpoint $m$ of the search interval $[i, j]$ and use it to rule out half the interval.
2. Recursively solve the subproblem on the remaining half, either $f(i, m-1)$ or $f(m+1, j)$.
3. Repeat steps `1.` and `2.` until you find `target` or the interval is empty, then return.

The figure traces this divide-and-conquer search for $6$ in an array.

![Divide and conquer in binary search](/learn/hello-algo/img/en/divide-and-conquer-binary-search-recur.webp)

The implementation defines a recursive function `dfs()` to solve $f(i, j)$:

```c
/* Binary search: problem f(i, j) */
int dfs(int nums[], int target, int i, int j) {
    // An empty interval contains no target, so return -1
    if (i > j) {
        return -1;
    }
    // Compute the middle index m
    int m = (i + j) / 2;
    if (nums[m] < target) {
        // Recursively solve f(m+1, j)
        return dfs(nums, target, m + 1, j);
    } else if (nums[m] > target) {
        // Recursively solve f(i, m-1)
        return dfs(nums, target, i, m - 1);
    } else {
        // Target found: return its index
        return m;
    }
}

/* Binary search */
int binarySearch(int nums[], int target, int numsSize) {
    int n = numsSize;
    // Solve f(0, n-1)
    return dfs(nums, target, 0, n - 1);
}
```

<details><summary>Python</summary>

```python
def dfs(nums: list[int], target: int, i: int, j: int) -> int:
    """Binary search: problem f(i, j)"""
    # An empty interval contains no target, so return -1
    if i > j:
        return -1
    # Compute the middle index m
    m = (i + j) // 2
    if nums[m] < target:
        # Recursively solve f(m+1, j)
        return dfs(nums, target, m + 1, j)
    elif nums[m] > target:
        # Recursively solve f(i, m-1)
        return dfs(nums, target, i, m - 1)
    else:
        # Target found: return its index
        return m

def binary_search(nums: list[int], target: int) -> int:
    """Binary search"""
    n = len(nums)
    # Solve f(0, n-1)
    return dfs(nums, target, 0, n - 1)
```

</details>
