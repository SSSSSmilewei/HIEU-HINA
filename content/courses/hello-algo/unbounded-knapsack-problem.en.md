# The unbounded knapsack problem

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

In this section, we'll solve another common knapsack problem, unbounded knapsack, and explore a special case: coin change.

## The unbounded knapsack problem

> **Question**
>
> Given $n$ item types, where type $i$ has weight $wgt[i-1]$ and value $val[i-1]$, and a knapsack of capacity $cap$, **you can take multiple copies of each type**. Find the maximum total value you can pack within the capacity limit. The figure below shows an example.

![Example input for unbounded knapsack](/learn/hello-algo/img/en/dynamic-programming-unbounded-knapsack-example.webp)

### A dynamic programming approach

Unbounded knapsack closely resembles 0-1 knapsack. **The only difference is that a type can be taken any number of times**.

- In 0-1 knapsack, each item is available once. After packing item $i$, we can choose only from the first $i-1$ items.
- In unbounded knapsack, each type has an unlimited supply. After packing item $i$, **we can still choose from the first $i$ types**.

Under these rules, state $[i, c]$ has two possible transitions.

- **Skip item $i$**. As in 0-1 knapsack, the remaining state is $[i-1, c]$.
- **Take item $i$**. Unlike 0-1 knapsack, the remaining state is $[i, c-wgt[i-1]]$.

The recurrence therefore becomes:

$$
dp[i, c] = \max(dp[i-1, c], dp[i, c - wgt[i-1]] + val[i-1])
$$

### Implementation

Comparing the code for the two problems, just one index in the transition changes from $i-1$ to $i$. The rest is identical:

```c
/* Find the maximum */
int myMax(int a, int b) {
    return a > b ? a : b;
}

/* Unbounded knapsack with dynamic programming */
int unboundedKnapsackDP(int wgt[], int val[], int cap, int wgtSize) {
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
                dp[i][c] = myMax(dp[i - 1][c], dp[i][c - wgt[i - 1]] + val[i - 1]);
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
def unbounded_knapsack_dp(wgt: list[int], val: list[int], cap: int) -> int:
    """Unbounded knapsack with dynamic programming"""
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
                dp[i][c] = max(dp[i - 1][c], dp[i][c - wgt[i - 1]] + val[i - 1])
    return dp[n][cap]
```

</details>

### Space optimization

Each state depends on the cells to its left and above it. **After reducing space, traverse each row of the $dp$ table in forward order**.

This is the opposite of the order for 0-1 knapsack. The figure below illustrates the difference.

![Solving unbounded knapsack with a space-optimized dp table](/learn/hello-algo/img/en/dynamic-programming-unbounded-knapsack-dp-comp-step1.webp)

![unbounded_knapsack_dp_comp_step2](/learn/hello-algo/img/en/dynamic-programming-unbounded-knapsack-dp-comp-step2.webp)

![unbounded_knapsack_dp_comp_step3](/learn/hello-algo/img/en/dynamic-programming-unbounded-knapsack-dp-comp-step3.webp)

![unbounded_knapsack_dp_comp_step4](/learn/hello-algo/img/en/dynamic-programming-unbounded-knapsack-dp-comp-step4.webp)

![unbounded_knapsack_dp_comp_step5](/learn/hello-algo/img/en/dynamic-programming-unbounded-knapsack-dp-comp-step5.webp)

![unbounded_knapsack_dp_comp_step6](/learn/hello-algo/img/en/dynamic-programming-unbounded-knapsack-dp-comp-step6.webp)

To implement this, simply remove the first dimension of the array `dp`:

```c
/* Find the maximum */
int myMax(int a, int b) {
    return a > b ? a : b;
}

/* Unbounded knapsack with space-optimized dynamic programming */
int unboundedKnapsackDPComp(int wgt[], int val[], int cap, int wgtSize) {
    int n = wgtSize;
    // Initialize the dp table
    int *dp = calloc(cap + 1, sizeof(int));
    // State transition
    for (int i = 1; i <= n; i++) {
        for (int c = 1; c <= cap; c++) {
            if (wgt[i - 1] > c) {
                // Skip item i if its weight exceeds the capacity
                dp[c] = dp[c];
            } else {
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
def unbounded_knapsack_dp_comp(wgt: list[int], val: list[int], cap: int) -> int:
    """Unbounded knapsack with space-optimized dynamic programming"""
    n = len(wgt)
    # Initialize the dp table
    dp = [0] * (cap + 1)
    # State transition
    for i in range(1, n + 1):
        # Iterate in ascending order
        for c in range(1, cap + 1):
            if wgt[i - 1] > c:
                # Skip item i if its weight exceeds the capacity
                dp[c] = dp[c]
            else:
                # Take the larger value from skipping or taking item i
                dp[c] = max(dp[c], dp[c - wgt[i - 1]] + val[i - 1])
    return dp[cap]
```

</details>

## The coin change problem

Knapsack represents a large family of dynamic programming problems with many variants, including coin change.

> **Question**
>
> Given $n$ coin types, where type $i$ has denomination $coins[i - 1]$, and a target amount $amt$, **each denomination can be used repeatedly**. Find the fewest coins that make the target amount. Return $-1$ if the amount cannot be made. The figure below shows an example.

![Example input for coin change](/learn/hello-algo/img/en/dynamic-programming-coin-change-example.webp)

### A dynamic programming approach

**Coin change can be viewed as a special case of unbounded knapsack**. The two problems correspond in the following ways and differ in their goals.

- We can map one problem to the other: items correspond to coins, item weights to denominations, and knapsack capacity to the target amount.
- Their objectives point in opposite directions. Unbounded knapsack maximizes item value, while coin change minimizes coin count.
- Unbounded knapsack asks for a solution within the capacity limit. Coin change requires the target amount exactly.

**Step 1: Identify the decision at each step and define the state and $dp$ table**

The subproblem for state $[i, a]$ is **the fewest coins from the first $i$ types that can make amount $a$**. Write its solution as $dp[i, a]$.

The two-dimensional $dp$ table has dimensions $(n+1) \times (amt+1)$.

**Step 2: Identify optimal substructure and derive the recurrence**

The recurrence differs from unbounded knapsack in two ways.

- We want a minimum, so replace the operator $\max()$ with $\min()$.
- We optimize the number of coins rather than item value, so taking a coin contributes $+1$.

$$
dp[i, a] = \min(dp[i-1, a], dp[i, a - coins[i-1]] + 1)
$$

**Step 3: Determine the boundary conditions and the order of computation**

For target amount $0$, the minimum number of coins is $0$. Thus all entries $dp[i, 0]$ in the first column equal $0$.

With no coins, **no target amount $> 0$ can be made**. Such a state has no valid solution. To let $\min()$ ignore invalid candidates, we could represent them by $+ \infty$, setting the first-row entries $dp[0, a]$ for positive amounts to $+ \infty$.

### Implementation

Most programming languages do not provide an integer value for $+ \infty$. Substituting the largest `int` value can cause overflow in the recurrence's $+ 1$ operation.

Instead, use $amt + 1$ for an invalid solution: making amount $amt$ can require at most $amt$ coins. Before returning, check whether $dp[n, amt]$ equals $amt + 1$. If it does, return $-1$ to indicate the target is unreachable. Here is the code:

```c
/* Find the minimum */
int myMin(int a, int b) {
    return a < b ? a : b;
}

/* Coin change with dynamic programming */
int coinChangeDP(int coins[], int amt, int coinsSize) {
    int n = coinsSize;
    int MAX = amt + 1;
    // Initialize the dp table
    int **dp = malloc((n + 1) * sizeof(int *));
    for (int i = 0; i <= n; i++) {
        dp[i] = calloc(amt + 1, sizeof(int));
    }
    // State transitions for the first row and column
    for (int a = 1; a <= amt; a++) {
        dp[0][a] = MAX;
    }
    // State transitions for the remaining rows and columns
    for (int i = 1; i <= n; i++) {
        for (int a = 1; a <= amt; a++) {
            if (coins[i - 1] > a) {
                // Skip coin i if its value exceeds the target amount
                dp[i][a] = dp[i - 1][a];
            } else {
                // Take the minimum of the counts for skipping and taking coin i
                dp[i][a] = myMin(dp[i - 1][a], dp[i][a - coins[i - 1]] + 1);
            }
        }
    }
    int res = dp[n][amt] != MAX ? dp[n][amt] : -1;
    // Free the memory
    for (int i = 0; i <= n; i++) {
        free(dp[i]);
    }
    free(dp);
    return res;
}
```

<details><summary>Python</summary>

```python
def coin_change_dp(coins: list[int], amt: int) -> int:
    """Coin change with dynamic programming"""
    n = len(coins)
    MAX = amt + 1
    # Initialize the dp table
    dp = [[0] * (amt + 1) for _ in range(n + 1)]
    # State transitions for the first row and column
    for a in range(1, amt + 1):
        dp[0][a] = MAX
    # State transitions for the remaining rows and columns
    for i in range(1, n + 1):
        for a in range(1, amt + 1):
            if coins[i - 1] > a:
                # Skip coin i if its value exceeds the target amount
                dp[i][a] = dp[i - 1][a]
            else:
                # Take the minimum of the counts for skipping and taking coin i
                dp[i][a] = min(dp[i - 1][a], dp[i][a - coins[i - 1]] + 1)
    return dp[n][amt] if dp[n][amt] != MAX else -1
```

</details>

The figure below traces dynamic programming for coin change. It closely resembles unbounded knapsack.

![Solving coin change with dynamic programming](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step1.webp)

![coin_change_dp_step2](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step2.webp)

![coin_change_dp_step3](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step3.webp)

![coin_change_dp_step4](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step4.webp)

![coin_change_dp_step5](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step5.webp)

![coin_change_dp_step6](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step6.webp)

![coin_change_dp_step7](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step7.webp)

![coin_change_dp_step8](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step8.webp)

![coin_change_dp_step9](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step9.webp)

![coin_change_dp_step10](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step10.webp)

![coin_change_dp_step11](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step11.webp)

![coin_change_dp_step12](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step12.webp)

![coin_change_dp_step13](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step13.webp)

![coin_change_dp_step14](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step14.webp)

![coin_change_dp_step15](/learn/hello-algo/img/en/dynamic-programming-coin-change-dp-step15.webp)

### Space optimization

Coin change uses the same space optimization as unbounded knapsack:

```c
/* Find the minimum */
int myMin(int a, int b) {
    return a < b ? a : b;
}

/* Coin change with space-optimized dynamic programming */
int coinChangeDPComp(int coins[], int amt, int coinsSize) {
    int n = coinsSize;
    int MAX = amt + 1;
    // Initialize the dp table
    int *dp = malloc((amt + 1) * sizeof(int));
    for (int j = 1; j <= amt; j++) {
        dp[j] = MAX;
    } 
    dp[0] = 0;

    // State transition
    for (int i = 1; i <= n; i++) {
        for (int a = 1; a <= amt; a++) {
            if (coins[i - 1] > a) {
                // Skip coin i if its value exceeds the target amount
                dp[a] = dp[a];
            } else {
                // Take the minimum of the counts for skipping and taking coin i
                dp[a] = myMin(dp[a], dp[a - coins[i - 1]] + 1);
            }
        }
    }
    int res = dp[amt] != MAX ? dp[amt] : -1;
    // Free the memory
    free(dp);
    return res;
}
```

<details><summary>Python</summary>

```python
def coin_change_dp_comp(coins: list[int], amt: int) -> int:
    """Coin change with space-optimized dynamic programming"""
    n = len(coins)
    MAX = amt + 1
    # Initialize the dp table
    dp = [MAX] * (amt + 1)
    dp[0] = 0
    # State transition
    for i in range(1, n + 1):
        # Iterate in ascending order
        for a in range(1, amt + 1):
            if coins[i - 1] > a:
                # Skip coin i if its value exceeds the target amount
                dp[a] = dp[a]
            else:
                # Take the minimum of the counts for skipping and taking coin i
                dp[a] = min(dp[a], dp[a - coins[i - 1]] + 1)
    return dp[amt] if dp[amt] != MAX else -1
```

</details>

## Coin change II

> **Question**
>
> Given $n$ denominations, where type $i$ has value $coins[i - 1]$, and a target amount $amt$, each denomination can be used repeatedly. **How many coin combinations make the target amount?** The figure below shows an example.

![Example input for coin change II](/learn/hello-algo/img/en/dynamic-programming-coin-change-ii-example.webp)

### A dynamic programming approach

Here we count combinations, so the subproblem becomes **the number of combinations of the first $i$ denominations that make amount $a$**. The $dp$ table is still a two-dimensional matrix of size $(n+1) \times (amt + 1)$.

The number of combinations for a state is the sum of the counts for skipping and taking the current coin. The recurrence is:

$$
dp[i, a] = dp[i-1, a] + dp[i, a - coins[i-1]]
$$

When the target amount is $0$, taking no coins makes it exactly. Initialize all entries $dp[i, 0]$ in the first column to $1$. With no coins, no target amount $>0$ can be made, so all first-row entries $dp[0, a]$ for positive amounts equal $0$.

### Implementation

```c
/* Coin change II with dynamic programming */
int coinChangeIIDP(int coins[], int amt, int coinsSize) {
    int n = coinsSize;
    // Initialize the dp table
    int **dp = malloc((n + 1) * sizeof(int *));
    for (int i = 0; i <= n; i++) {
        dp[i] = calloc(amt + 1, sizeof(int));
    }
    // Initialize the first column
    for (int i = 0; i <= n; i++) {
        dp[i][0] = 1;
    }
    // State transition
    for (int i = 1; i <= n; i++) {
        for (int a = 1; a <= amt; a++) {
            if (coins[i - 1] > a) {
                // Skip coin i if its value exceeds the target amount
                dp[i][a] = dp[i - 1][a];
            } else {
                // Add the counts for skipping and taking coin i
                dp[i][a] = dp[i - 1][a] + dp[i][a - coins[i - 1]];
            }
        }
    }
    int res = dp[n][amt];
    // Free the memory
    for (int i = 0; i <= n; i++) {
        free(dp[i]);
    }
    free(dp);
    return res;
}
```

<details><summary>Python</summary>

```python
def coin_change_ii_dp(coins: list[int], amt: int) -> int:
    """Coin change II with dynamic programming"""
    n = len(coins)
    # Initialize the dp table
    dp = [[0] * (amt + 1) for _ in range(n + 1)]
    # Initialize the first column
    for i in range(n + 1):
        dp[i][0] = 1
    # State transition
    for i in range(1, n + 1):
        for a in range(1, amt + 1):
            if coins[i - 1] > a:
                # Skip coin i if its value exceeds the target amount
                dp[i][a] = dp[i - 1][a]
            else:
                # Add the counts for skipping and taking coin i
                dp[i][a] = dp[i - 1][a] + dp[i][a - coins[i - 1]]
    return dp[n][amt]
```

</details>

### Space optimization

Use the same space optimization by removing the coin dimension:

```c
/* Coin change II with space-optimized dynamic programming */
int coinChangeIIDPComp(int coins[], int amt, int coinsSize) {
    int n = coinsSize;
    // Initialize the dp table
    int *dp = calloc(amt + 1, sizeof(int));
    dp[0] = 1;
    // State transition
    for (int i = 1; i <= n; i++) {
        for (int a = 1; a <= amt; a++) {
            if (coins[i - 1] > a) {
                // Skip coin i if its value exceeds the target amount
                dp[a] = dp[a];
            } else {
                // Add the counts for skipping and taking coin i
                dp[a] = dp[a] + dp[a - coins[i - 1]];
            }
        }
    }
    int res = dp[amt];
    // Free the memory
    free(dp);
    return res;
}
```

<details><summary>Python</summary>

```python
def coin_change_ii_dp_comp(coins: list[int], amt: int) -> int:
    """Coin change II with space-optimized dynamic programming"""
    n = len(coins)
    # Initialize the dp table
    dp = [0] * (amt + 1)
    dp[0] = 1
    # State transition
    for i in range(1, n + 1):
        # Iterate in ascending order
        for a in range(1, amt + 1):
            if coins[i - 1] > a:
                # Skip coin i if its value exceeds the target amount
                dp[a] = dp[a]
            else:
                # Add the counts for skipping and taking coin i
                dp[a] = dp[a] + dp[a - coins[i - 1]]
    return dp[amt]
```

</details>
