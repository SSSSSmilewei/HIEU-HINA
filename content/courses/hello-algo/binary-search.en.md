# Binary search

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

![Searching](/learn/hello-algo/img/en/chapter-searching.webp)

> A search is a journey into the unknown. We may have to explore every corner of an unfamiliar place, or we may spot our target right away.
>
> Each step of the journey could bring an unexpected answer.

<u>Binary search</u> is an efficient search algorithm based on divide and conquer. It uses the sorted order of the data to halve the search range at each iteration until it finds the target or the interval is empty.

> **Question**
>
> Given an array `nums` of length $n$ with distinct elements in ascending order, find and return the index of `target`. If the array does not contain the target, return $-1$. The figure below shows an example.

![Sample data for binary search](/learn/hello-algo/img/en/searching-binary-search-example.webp)

As the figure below shows, initialize pointers $i = 0$ and $j = n - 1$ at the first and last elements of the array. They define the search interval $[0, n - 1]$. The square brackets denote a closed interval, which includes both endpoints.

Repeat the following two steps.

1. Compute the midpoint index $m = \lfloor {(i + j) / 2} \rfloor$, where $\lfloor \: \rfloor$ means rounding down.
2. Compare `nums[m]` with `target`. There are three cases.
    1. If `nums[m] < target`, any match for `target` must be in $[m + 1, j]$, so set $i = m + 1$.
    2. If `nums[m] > target`, any match for `target` must be in $[i, m - 1]$, so set $j = m - 1$.
    3. If `nums[m] = target`, we have found `target`. Return index $m$.

If the array does not contain the target, the search interval eventually becomes empty. Return $-1$.

![Steps of binary search](/learn/hello-algo/img/en/searching-binary-search-step1.webp)

![binary_search_step2](/learn/hello-algo/img/en/searching-binary-search-step2.webp)

![binary_search_step3](/learn/hello-algo/img/en/searching-binary-search-step3.webp)

![binary_search_step4](/learn/hello-algo/img/en/searching-binary-search-step4.webp)

![binary_search_step5](/learn/hello-algo/img/en/searching-binary-search-step5.webp)

![binary_search_step6](/learn/hello-algo/img/en/searching-binary-search-step6.webp)

![binary_search_step7](/learn/hello-algo/img/en/searching-binary-search-step7.webp)

Since $i$ and $j$ both have type `int`, **their sum $i + j$ may exceed the range of `int`**. To avoid integer overflow, we usually compute the midpoint as $m = \lfloor {i + (j - i) / 2} \rfloor$.

The following code implements the search:

```c
/* Binary search on a closed interval */
int binarySearch(int *nums, int len, int target) {
    // Initialize the closed interval [0, n-1] with i at the first element and j at the last
    int i = 0, j = len - 1;
    // Stop when the search interval is empty (i > j)
    while (i <= j) {
        int m = i + (j - i) / 2; // Compute the midpoint index m
        if (nums[m] < target)    // Any match must lie in [m+1, j]
            i = m + 1;
        else if (nums[m] > target) // Any match must lie in [i, m-1]
            j = m - 1;
        else // Found the target. Return its index
            return m;
    }
    // Target not found. Return -1
    return -1;
}
```

<details><summary>Python</summary>

```python
def binary_search(nums: list[int], target: int) -> int:
    """Binary search on a closed interval"""
    # Initialize the closed interval [0, n-1] with i at the first element and j at the last
    i, j = 0, len(nums) - 1
    # Stop when the search interval is empty (i > j)
    while i <= j:
        # Python integers can grow as large as memory allows, so overflow is not a concern here
        m = (i + j) // 2  # Compute the midpoint index m
        if nums[m] < target:
            i = m + 1  # Any match must lie in [m+1, j]
        elif nums[m] > target:
            j = m - 1  # Any match must lie in [i, m-1]
        else:
            return m  # Found the target. Return its index
    return -1  # Target not found. Return -1
```

</details>

**Time complexity: $O(\log n)$**. Each iteration halves the interval, so the loop takes $\log_2 n$ iterations.

**Space complexity: $O(1)$**. The pointers $i$ and $j$ take up a constant amount of space.

## Representing the search interval

Another common convention is a left-closed, right-open interval such as $[0, n)$. It includes its left endpoint and excludes its right endpoint. With this convention, $[i, j)$ is empty when $i = j$.

We can use this convention to implement binary search with the same behavior:

```c
/* Binary search on a left-closed, right-open interval */
int binarySearchLCRO(int *nums, int len, int target) {
    // Initialize [0, n) with i at the first element and j one past the last
    int i = 0, j = len;
    // Stop when the search interval is empty (i = j)
    while (i < j) {
        int m = i + (j - i) / 2; // Compute the midpoint index m
        if (nums[m] < target)    // Any match must lie in [m+1, j)
            i = m + 1;
        else if (nums[m] > target) // Any match must lie in [i, m)
            j = m;
        else // Found the target. Return its index
            return m;
    }
    // Target not found. Return -1
    return -1;
}
```

<details><summary>Python</summary>

```python
def binary_search_lcro(nums: list[int], target: int) -> int:
    """Binary search on a left-closed, right-open interval"""
    # Initialize [0, n) with i at the first element and j one past the last
    i, j = 0, len(nums)
    # Stop when the search interval is empty (i = j)
    while i < j:
        m = (i + j) // 2  # Compute the midpoint index m
        if nums[m] < target:
            i = m + 1  # Any match must lie in [m+1, j)
        elif nums[m] > target:
            j = m  # Any match must lie in [i, m)
        else:
            return m  # Found the target. Return its index
    return -1  # Target not found. Return -1
```

</details>

As the figure below shows, the choice of interval changes how we initialize binary search, test the loop condition, and narrow the interval.

A closed interval includes both endpoints, so the updates that narrow the interval using $i$ and $j$ are symmetric. This makes mistakes less likely, which is why **we generally recommend the closed-interval convention**.

![Two ways to define the search interval](/learn/hello-algo/img/en/searching-binary-search-ranges.webp)

## Advantages and limitations

Binary search is efficient in both time and space.

- Binary search is fast. Its logarithmic time complexity gives it a substantial advantage on large datasets. For example, with $n = 2^{20}$ elements, linear search takes $2^{20} = 1048576$ iterations, while binary search needs only $\log_2 2^{20} = 20$.
- Binary search needs no additional storage for the data. It uses less space than methods that require an auxiliary structure, such as hash lookup.

Binary search has several limitations to consider.

- Binary search requires sorted data. If the input is unsorted, sorting it just to run a search costs more than it saves. Sorting algorithms typically take $O(n \log n)$ time, more than either linear or binary search. Frequent insertions are also expensive: keeping the array sorted requires inserting each element at a particular position, which takes $O(n)$ time.
- Binary search applies only to arrays. It needs to jump between nonconsecutive elements. Those jumps are inefficient in a linked list, making binary search a poor fit for linked lists and structures built on them.
- Linear search performs better on small inputs. Each iteration of linear search requires just one test. An iteration of binary search requires one addition, one division, one to three tests, and one more addition or subtraction, for a total of four to six basic operations. When $n$ is small, linear search is therefore faster.
