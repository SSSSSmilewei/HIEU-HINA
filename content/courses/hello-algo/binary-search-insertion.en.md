# Finding an insertion point with binary search

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

Binary search can solve many variations of the basic search problem. One is finding where to insert a target element.

## Arrays without duplicates

> **Question**
>
> Given a sorted array `nums` of length $n$ with distinct elements and a value `target`, insert `target` into `nums` while keeping the array sorted. If `target` already occurs in the array, insert the new element to its left. Return the index the new `target` will occupy, as in the example below.

![Sample data for finding an insertion point with binary search](/learn/hello-algo/img/en/searching-binary-search-insertion-example.webp)

To reuse the binary search code from the previous section, we need to answer two questions.

**Question 1**: If the array contains `target`, is its index the insertion index?

The problem asks us to insert `target` to the left of an equal element, so the newly inserted `target` takes the position originally occupied by `target`. Thus, **when the array contains `target`, the insertion index is the index of the existing `target`**.

**Question 2**: If the array does not contain `target`, which index is the insertion point?

Consider how binary search moves its pointers. When `nums[m] < target`, the pointer $i$ moves right. This means $i$ approaches elements greater than or equal to `target`. Similarly, $j$ keeps moving toward elements less than or equal to `target`.

When the search ends, $i$ marks the first element greater than `target`, and $j$ marks the rightmost element less than `target`. Thus, **when the array does not contain `target`, its insertion index is $i$**. The following code implements this logic:

```c
/* Binary search for an insertion point (no duplicates) */
int binarySearchInsertionSimple(int *nums, int numSize, int target) {
    int i = 0, j = numSize - 1; // Initialize the closed interval [0, n-1]
    while (i <= j) {
        int m = i + (j - i) / 2; // Compute the midpoint index m
        if (nums[m] < target) {
            i = m + 1; // Any match must lie in [m+1, j]
        } else if (nums[m] > target) {
            j = m - 1; // Any match must lie in [i, m-1]
        } else {
            return m; // Found target. Return insertion point m
        }
    }
    // Target not found. Return insertion point i
    return i;
}
```

<details><summary>Python</summary>

```python
def binary_search_insertion_simple(nums: list[int], target: int) -> int:
    """Binary search for an insertion point (no duplicates)"""
    i, j = 0, len(nums) - 1  # Initialize the closed interval [0, n-1]
    while i <= j:
        m = (i + j) // 2  # Compute the midpoint index m
        if nums[m] < target:
            i = m + 1  # Any match must lie in [m+1, j]
        elif nums[m] > target:
            j = m - 1  # Any match must lie in [i, m-1]
        else:
            return m  # Found target. Return insertion point m
    # Target not found. Return insertion point i
    return i
```

</details>

## Arrays with duplicates

> **Question**
>
> Now suppose the array in the previous problem may contain duplicates. All other requirements stay the same.

If the array contains several occurrences of `target`, ordinary binary search returns the index of just one `target`. **It cannot tell us how many more occurrences of `target` lie on either side**.

The problem asks us to insert the target before all equal elements, **so we need the index of the leftmost `target` in the array**. The figure below shows an initial approach.

1. Use binary search to find any occurrence of `target`. Call its index $k$.
2. Starting at index $k$, scan to the left and return the index of the leftmost `target`.

![Finding the insertion point among duplicates by linear search](/learn/hello-algo/img/en/searching-binary-search-insertion-naive.webp)

This approach works, but the linear scan gives it $O(n)$ time complexity. It is inefficient when the array contains many occurrences of `target`.

We can instead adapt binary search. As the figure below shows, the overall procedure stays the same. In each iteration, first compute the midpoint index $m$, then compare `target` with `nums[m]`. The comparisons fall into the following cases.

- If `nums[m] < target` or `nums[m] > target`, we have yet to find `target`. Narrow the interval just as in ordinary binary search, **bringing the pointers $i$ and $j$ closer to `target`**.
- If `nums[m] == target`, any remaining elements less than `target` lie in $[i, m - 1]$. Narrow the interval by setting $j = m - 1$, **bringing $j$ closer to elements less than `target`**.

When the loop ends, $i$ points to the leftmost `target`, and $j$ points to the rightmost element less than `target`. **Index $i$ is therefore the insertion point**.

![Steps for finding the insertion point among duplicates by binary search](/learn/hello-algo/img/en/searching-binary-search-insertion-step1.webp)

![binary_search_insertion_step2](/learn/hello-algo/img/en/searching-binary-search-insertion-step2.webp)

![binary_search_insertion_step3](/learn/hello-algo/img/en/searching-binary-search-insertion-step3.webp)

![binary_search_insertion_step4](/learn/hello-algo/img/en/searching-binary-search-insertion-step4.webp)

![binary_search_insertion_step5](/learn/hello-algo/img/en/searching-binary-search-insertion-step5.webp)

![binary_search_insertion_step6](/learn/hello-algo/img/en/searching-binary-search-insertion-step6.webp)

![binary_search_insertion_step7](/learn/hello-algo/img/en/searching-binary-search-insertion-step7.webp)

![binary_search_insertion_step8](/learn/hello-algo/img/en/searching-binary-search-insertion-step8.webp)

In the following code, the `nums[m] > target` and `nums[m] == target` branches do the same thing, so we can combine them.

We can also keep the conditions separate to make the logic clearer and easier to read.

```c
/* Binary search for an insertion point (duplicates allowed) */
int binarySearchInsertion(int *nums, int numSize, int target) {
    int i = 0, j = numSize - 1; // Initialize the closed interval [0, n-1]
    while (i <= j) {
        int m = i + (j - i) / 2; // Compute the midpoint index m
        if (nums[m] < target) {
            i = m + 1; // Any match must lie in [m+1, j]
        } else if (nums[m] > target) {
            j = m - 1; // Any match must lie in [i, m-1]
        } else {
            j = m - 1; // Look in [i, m-1] for the rightmost element less than target
        }
    }
    // Return insertion point i
    return i;
}
```

<details><summary>Python</summary>

```python
def binary_search_insertion(nums: list[int], target: int) -> int:
    """Binary search for an insertion point (duplicates allowed)"""
    i, j = 0, len(nums) - 1  # Initialize the closed interval [0, n-1]
    while i <= j:
        m = (i + j) // 2  # Compute the midpoint index m
        if nums[m] < target:
            i = m + 1  # Any match must lie in [m+1, j]
        elif nums[m] > target:
            j = m - 1  # Any match must lie in [i, m-1]
        else:
            j = m - 1  # Look in [i, m-1] for the rightmost element less than target
    # Return insertion point i
    return i
```

</details>

> **Tip**
>
> The code in this section uses closed intervals throughout. Try implementing a version with a left-closed, right-open interval.

One way to think about binary search is to give each pointer, $i$ and $j$, a goal. The goal may be a specific element such as `target`, or an element in a particular range, such as one with a value below `target`.

As the loop repeatedly halves the interval, $i$ and $j$ approach their respective goals. They eventually find the answer or cross a boundary and stop.
