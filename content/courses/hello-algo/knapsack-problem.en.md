# The 0-1 knapsack problem

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

Knapsack is a good introduction to dynamic programming and one of its most common problem types. Variants include 0-1 knapsack, unbounded knapsack, and bounded knapsack.

We'll start with the most common variant, 0-1 knapsack.

> **Question**
>
> Given $n$ items, where item $i$ weighs $wgt[i-1]$ and has value $val[i-1]$, and a knapsack of capacity $cap$, find the maximum total value you can pack without exceeding capacity. Each item can be taken at most once.

In the figure below, item numbers $i$ start at $1$, while array indices start at $0$. Thus item $i$ has weight $wgt[i-1]$ and value $val[i-1]$.

![Example input for 0-1 knapsack](/learn/hello-algo/img/en/dynamic-programming-knapsack-example.webp)

We can view 0-1 knapsack as $n$ successive decisions. Each item has two choices, skip or take, so the problem fits a decision tree.

The goal is to maximize the value packed within a capacity limit, making dynamic programming a likely fit.

**Step 1: Identify the decision at each step and define the state and $dp$ table**

Skipping an item leaves the available capacity unchanged. Taking it reduces that capacity. We can therefore define the state by the current item number $i$ and available capacity $c$, written $[i, c]$.

The subproblem for state $[i, c]$ is **the maximum value obtainable from the first $i$ items with a knapsack of capacity $c$**. Denote this value by $dp[i, c]$.

We want $dp[n, cap]$, so we need a two-dimensional $dp$ table of size $(n+1) \times (cap+1)$.

**Step 2: Identify optimal substructure and derive the recurrence**

After deciding on item $i$, we have a subproblem involving the first $i-1$ items. There are two cases.

- **Skip item $i$**. Capacity stays the same, leaving state $[i-1, c]$.
- **Take item $i$**. Capacity decreases by $wgt[i-1]$, value increases by $val[i-1]$, and the remaining state is $[i-1, c-wgt[i-1]]$.

This gives the optimal substructure: **the maximum value $dp[i, c]$ is the larger of the values for skipping item $i$ and taking item $i$**. The recurrence is:

$$
dp[i, c] = \max(dp[i-1, c], dp[i-1, c - wgt[i-1]] + val[i-1])
$$

If the current item's weight $wgt[i - 1]$ exceeds the remaining capacity $c$, we can only skip it.

**Step 3: Determine the boundary conditions and the order of computation**

With no items or a capacity of $0$, the maximum value is $0$. Thus the first column $dp[i, 0]$ and first row $dp[0, c]$ both contain $0$.

The current state $[i, c]$ depends on $[i-1, c]$ directly above and $[i-1, c-wgt[i-1]]$ above and to the left. We can therefore traverse the entire $dp$ table in increasing order with two nested loops.

We'll now implement brute-force search, memoized search, and dynamic programming in that order.

### Method 1: Brute-force search

The search has the following components.

- **Recursive parameters**: the state $[i, c]$.
- **Return value**: the subproblem solution $dp[i, c]$.
- **Base case**: when we run out of items ($i = 0$) or the remaining capacity is $0$, stop recursing and return value $0$.
- **Pruning**: if the current item weighs more than the remaining capacity, we can only skip it.

```c
/* Find the maximum */
int myMax(int a, int b) {
    return a > b ? a : b;
}

/* 0-1 knapsack with brute-force search */
int knapsackDFS(int wgt[], int val[], int i, int c) {
    // Return a value of 0 if all items have been considered or no capacity remains
    if (i == 0 || c == 0) {
        return 0;
    }
    // If the item exceeds the remaining capacity, we can only skip it
    if (wgt[i - 1] > c) {
        return knapsackDFS(wgt, val, i - 1, c);
    }
    // Compute the maximum values for skipping and taking item i
    int no = knapsackDFS(wgt, val, i - 1, c);
    int yes = knapsackDFS(wgt, val, i - 1, c - wgt[i - 1]) + val[i - 1];
    // Return the larger of the two values
    return myMax(no, yes);
}
```

<details><summary>Python</summary>

```python
def knapsack_dfs(wgt: list[int], val: list[int], i: int, c: int) -> int:
    """0-1 knapsack with brute-force search"""
    # Return a value of 0 if all items have been considered or no capacity remains
    if i == 0 or c == 0:
        return 0
    # If the item exceeds the remaining capacity, we can only skip it
    if wgt[i - 1] > c:
        return knapsack_dfs(wgt, val, i - 1, c)
    # Compute the maximum values for skipping and taking item i
    no = knapsack_dfs(wgt, val, i - 1, c)
    yes = knapsack_dfs(wgt, val, i - 1, c - wgt[i - 1]) + val[i - 1]
    # Return the larger of the two values
    return max(no, yes)
```

</details>

As the figure shows, each item gives rise to two search branches, skip and take, so the time complexity is $O(2^n)$.

The recursion tree contains overlapping subproblems such as $dp[1, 10]$. Their number grows substantially with more items and larger capacity, especially when many items share a weight.

![Brute-force recursion tree for 0-1 knapsack](/learn/hello-algo/img/en/dynamic-programming-knapsack-dfs.webp)

### Method 2: Memoized search

To solve each overlapping subproblem just once, store its solution in a cache `mem`, where `mem[i][c]` corresponds to $dp[i, c]$.

With memoization, **time complexity depends on the number of subproblems**, giving $O(n \times cap)$. Here is the implementation:

```c
/* Find the maximum */
int myMax(int a, int b) {
    return a > b ? a : b;
}

/* 0-1 knapsack with memoized search */
int knapsackDFSMem(int wgt[], int val[], int memCols, int **mem, int i, int c) {
    // Return a value of 0 if all items have been considered or no capacity remains
    if (i == 0 || c == 0) {
        return 0;
    }
    // Return the cached result if available
    if (mem[i][c] != -1) {
        return mem[i][c];
    }
    // If the item exceeds the remaining capacity, we can only skip it
    if (wgt[i - 1] > c) {
        return knapsackDFSMem(wgt, val, memCols, mem, i - 1, c);
    }
    // Compute the maximum values for skipping and taking item i
    int no = knapsackDFSMem(wgt, val, memCols, mem, i - 1, c);
    int yes = knapsackDFSMem(wgt, val, memCols, mem, i - 1, c - wgt[i - 1]) + val[i - 1];
    // Cache and return the larger of the two values
    mem[i][c] = myMax(no, yes);
    return mem[i][c];
}
```

<details><summary>Python</summary>

```python
def knapsack_dfs_mem(
    wgt: list[int], val: list[int], mem: list[list[int]], i: int, c: int
) -> int:
    """0-1 knapsack with memoized search"""
    # Return a value of 0 if all items have been considered or no capacity remains
    if i == 0 or c == 0:
        return 0
    # Return the cached result if available
    if mem[i][c] != -1:
        return mem[i][c]
    # If the item exceeds the remaining capacity, we can only skip it
    if wgt[i - 1] > c:
        return knapsack_dfs_mem(wgt, val, mem, i - 1, c)
    # Compute the maximum values for skipping and taking item i
    no = knapsack_dfs_mem(wgt, val, mem, i - 1, c)
    yes = knapsack_dfs_mem(wgt, val, mem, i - 1, c - wgt[i - 1]) + val[i - 1]
    # Cache and return the larger of the two values
    mem[i][c] = max(no, yes)
    return mem[i][c]
```

</details>

The figure below shows the branches pruned by memoized search.

![Memoized recursion tree for 0-1 knapsack](/learn/hello-algo/img/en/dynamic-programming-knapsack-dfs-mem.webp)

### Method 3: Dynamic programming

Dynamic programming fills the $dp$ table by applying state transitions, as in the following code:

```c
/* Find the maximum */
int myMax(int a, int b) {
    return a > b ? a : b;
}

/* 0-1 knapsack with dynamic programming */
int knapsackDP(int wgt[], int val[], int cap, int wgtSize) {
    int n = wgtSize;
    // Initialize the dp table
    int **dp = malloc((n + 1) * sizeof(int *));
    for (int i = 0; i <= n; i++) {
        dp[i] = calloc(cap + 1, sizeof(int));
    }
    // State transition
    for (int i = 1; i <= n; i++) {
        for (int c = 1; c <= cap; c++) {
            if (wgt[i - 1] > c) {
                // Skip item i if its weight exceeds the capacity
                dp[i][c] = dp[i - 1][c];
            } else {
                // Take the larger value from skipping or taking item i
                dp[i][c] = myMax(dp[i - 1][c], dp[i - 1][c - wgt[i - 1]] + val[i - 1]);
            }
        }
    }
    int res = dp[n][cap];
    // Free the memory
    for (int i = 0; i <= n; i++) {
        free(dp[i]);
    }
    return res;
}
```

<details><summary>Python</summary>

```python
def knapsack_dp(wgt: list[int], val: list[int], cap: int) -> int:
    """0-1 knapsack with dynamic programming"""
    n = len(wgt)
    # Initialize the dp table
    dp = [[0] * (cap + 1) for _ in range(n + 1)]
    # State transition
    for i in range(1, n + 1):
        for c in range(1, cap + 1):
            if wgt[i - 1] > c:
                # Skip item i if its weight exceeds the capacity
                dp[i][c] = dp[i - 1][c]
            else:
                # Take the larger value from skipping or taking item i
                dp[i][c] = max(dp[i - 1][c], dp[i - 1][c - wgt[i - 1]] + val[i - 1])
    return dp[n][cap]
```

</details>

As shown below, the size of the array `dp` determines both time and space complexity, giving $O(n \times cap)$ for each.

![Solving 0-1 knapsack with dynamic programming](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step1.webp)

![knapsack_dp_step2](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step2.webp)

![knapsack_dp_step3](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step3.webp)

![knapsack_dp_step4](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step4.webp)

![knapsack_dp_step5](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step5.webp)

![knapsack_dp_step6](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step6.webp)

![knapsack_dp_step7](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step7.webp)

![knapsack_dp_step8](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step8.webp)

![knapsack_dp_step9](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step9.webp)

![knapsack_dp_step10](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step10.webp)

![knapsack_dp_step11](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step11.webp)

![knapsack_dp_step12](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step12.webp)

![knapsack_dp_step13](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step13.webp)

![knapsack_dp_step14](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-step14.webp)

### Space optimization

Each state depends only on the previous row, so we can alternate between two arrays and reduce space complexity from $O(n \times cap)$ to $O(cap)$.

Can we go further and use just one array? Each state comes from a cell directly above or above and to the left. With one array, when we start row $i$, the array still holds the states from row $i-1$.

- When capacities are processed in increasing order, the previous-row value $dp[i-1, c-wgt[i-1]]$ needed for $dp[i, c]$ may already have been overwritten. This can count the same item more than once.
- Reverse order preserves the old values until they are needed, so the transition works correctly.

The figure shows one array changing from row $i = 1$ to row $i = 2$. Consider how forward and reverse traversal differ.

![Solving 0-1 knapsack with a space-optimized dp table](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-comp-step1.webp)

![knapsack_dp_comp_step2](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-comp-step2.webp)

![knapsack_dp_comp_step3](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-comp-step3.webp)

![knapsack_dp_comp_step4](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-comp-step4.webp)

![knapsack_dp_comp_step5](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-comp-step5.webp)

![knapsack_dp_comp_step6](/learn/hello-algo/img/en/dynamic-programming-knapsack-dp-comp-step6.webp)

In the code, remove the first dimension $i$ from the array `dp` and run the inner loop in reverse:

```c
/* Find the maximum */
int myMax(int a, int b) {
    return a > b ? a : b;
}

/* 0-1 knapsack with space-optimized dynamic programming */
int knapsackDPComp(int wgt[], int val[], int cap, int wgtSize) {
    int n = wgtSize;
    // Initialize the dp table
    int *dp = calloc(cap + 1, sizeof(int));
    // State transition
    for (int i = 1; i <= n; i++) {
        // Iterate in descending order
        for (int c = cap; c >= 1; c--) {
            if (wgt[i - 1] <= c) {
                // Take the larger value from skipping or taking item i
                dp[c] = myMax(dp[c], dp[c - wgt[i - 1]] + val[i - 1]);
            }
        }
    }
    int res = dp[cap];
    // Free the memory
    free(dp);
    return res;
}
```

<details><summary>Python</summary>

```python
def knapsack_dp_comp(wgt: list[int], val: list[int], cap: int) -> int:
    """0-1 knapsack with space-optimized dynamic programming"""
    n = len(wgt)
    # Initialize the dp table
    dp = [0] * (cap + 1)
    # State transition
    for i in range(1, n + 1):
        # Iterate in descending order
        for c in range(cap, 0, -1):
            if wgt[i - 1] > c:
                # Skip item i if its weight exceeds the capacity
                dp[c] = dp[c]
            else:
                # Take the larger value from skipping or taking item i
                dp[c] = max(dp[c], dp[c - wgt[i - 1]] + val[i - 1])
    return dp[cap]
```

</details>
