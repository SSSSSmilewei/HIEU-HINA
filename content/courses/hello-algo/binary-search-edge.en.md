# Finding boundaries with binary search

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

## Finding the left boundary

> **Question**
>
> Given a sorted array `nums` of length $n$ that may contain duplicates, return the index of the leftmost occurrence of `target`. If the value is absent, return $-1$.

Recall how binary search finds an insertion point. When the search ends, $i$ points to the leftmost occurrence of `target`. Thus, **finding the insertion point is essentially finding the index of the leftmost occurrence of `target`**.

We can use the insertion-point function to find the left boundary. If the array does not contain `target`, one of two things will happen.

- The insertion index $i$ is out of bounds.
- The element `nums[i]` differs from `target`.

In either case, return $-1$, as shown below:

```c
/* Binary search for an insertion point (duplicates allowed) */
int binarySearchInsertion(int *nums, int numSize, int target) {
    int i = 0, j = numSize - 1; // Initialize the closed interval [0, n-1]
    while (i <= j) {
        int m = i + (j - i) / 2; // Compute the midpoint index m
        if (nums[m] < target) {
            i = m + 1; // Any match must lie in [m+1, j]
        } else {
            j = m - 1; // Look in [i, m-1] for the rightmost element less than target
        }
    }
    // Return insertion point i
    return i;
}

/* Use binary search to find the leftmost occurrence of target */
int binarySearchLeftEdge(int *nums, int numSize, int target) {
    // Equivalent to finding the insertion point for target
    int i = binarySearchInsertion(nums, numSize, target);
    // Target not found. Return -1
    if (i == numSize || nums[i] != target) {
        return -1;
    }
    // Found target. Return index i
    return i;
}
```

<details><summary>Python</summary>

```python
def binary_search_left_edge(nums: list[int], target: int) -> int:
    """Use binary search to find the leftmost occurrence of target"""
    # Equivalent to finding the insertion point for target
    i = binary_search_insertion(nums, target)
    # Target not found. Return -1
    if i == len(nums) or nums[i] != target:
        return -1
    # Found target. Return index i
    return i
```

</details>

## Finding the right boundary

How can we find the rightmost occurrence of `target`? The most direct approach is to change how the pointers narrow the interval when `nums[m] == target`. Try implementing this version yourself.

Here are two shortcuts.

### Reusing the left-boundary search

We can use the function that finds the leftmost occurrence to find the rightmost one: **to locate the rightmost `target`, search for the leftmost `target + 1`**.

As the figure below shows, when the search ends, $i$ points to the leftmost `target + 1` (if present), and $j$ points to the rightmost `target`. **Return $j$ to get the right boundary**.

![Turning a right-boundary search into a left-boundary search](/learn/hello-algo/img/en/searching-binary-search-right-edge-by-left-edge.webp)

The insertion-point function returns $i$. Subtract $1$ from it to obtain $j$:

```c
/* Binary search for an insertion point (duplicates allowed) */
int binarySearchInsertion(int *nums, int numSize, int target) {
    int i = 0, j = numSize - 1; // Initialize the closed interval [0, n-1]
    while (i <= j) {
        int m = i + (j - i) / 2; // Compute the midpoint index m
        if (nums[m] < target) {
            i = m + 1; // Any match must lie in [m+1, j]
        } else {
            j = m - 1; // Look in [i, m-1] for the rightmost element less than target
        }
    }
    // Return insertion point i
    return i;
}

/* Use binary search to find the rightmost occurrence of target */
int binarySearchRightEdge(int *nums, int numSize, int target) {
    // Search for the leftmost occurrence of target + 1
    int i = binarySearchInsertion(nums, numSize, target + 1);
    // j points to the rightmost occurrence of target, and i to the first larger element
    int j = i - 1;
    // Target not found. Return -1
    if (j == -1 || nums[j] != target) {
        return -1;
    }
    // Found target. Return index j
    return j;
}
```

<details><summary>Python</summary>

```python
def binary_search_right_edge(nums: list[int], target: int) -> int:
    """Use binary search to find the rightmost occurrence of target"""
    # Search for the leftmost occurrence of target + 1
    i = binary_search_insertion(nums, target + 1)
    # j points to the rightmost occurrence of target, and i to the first larger element
    j = i - 1
    # Target not found. Return -1
    if j == -1 or nums[j] != target:
        return -1
    # Found target. Return index j
    return j
```

</details>

### Finding a boundary by searching for a value

When the array does not contain `target`, the final positions of $i$ and $j$ mark the first element greater than `target` and the rightmost element less than `target`, respectively.

We can therefore find either boundary by searching for a value we know is absent, as the figure below shows.

- To find the leftmost `target`, search for `target - 0.5` and return the pointer $i$.
- To find the rightmost `target`, search for `target + 0.5` and return the pointer $j$.

![Finding a boundary by searching for a value](/learn/hello-algo/img/en/searching-binary-search-edge-by-element.webp)

The code is omitted here. Keep two details in mind.

- The given array contains only integers, so the equality case cannot arise for these fractional search values.
- Since this method introduces fractional values, change the function's `target` variable to a floating-point type. Python requires no change.
