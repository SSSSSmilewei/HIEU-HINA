# The edit distance problem

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

Edit distance, also called Levenshtein distance, is the fewest edits needed to transform one string into another. It is commonly used in information retrieval and natural language processing to measure the similarity of two sequences.

> **Question**
>
> Given two strings $s$ and $t$, return the minimum number of edits needed to transform $s$ into $t$.
>
> You may insert one character, delete one character, or replace one character with any character. In this problem, each Unicode code point counts as one character. For example, deleting `山` takes one step.

As shown below, changing `kitten` to `sitting` takes 3 edits: 2 replacements and 1 insertion. Changing `hello` to `algo` also takes 3 edits: 2 replacements and 1 deletion.

![Edit distance examples](/learn/hello-algo/img/en/dynamic-programming-edit-distance-example.webp)

**A decision tree provides a natural model for edit distance**. Each node is a string, and each edge represents a decision to make one edit.

As the figure shows, without restrictions each node can have many outgoing edges, one for each possible edit. There are therefore many paths from `hello` to `algo`.

In the decision tree, our goal is the shortest path from node `hello` to node `algo`.

![Modeling edit distance with a decision tree](/learn/hello-algo/img/en/dynamic-programming-edit-distance-decision-tree.webp)

### A dynamic programming approach

**Step 1: Identify the decision at each step and define the state and $dp$ table**

At each step, we choose an edit to apply to string $s$.

To form subproblems, we want each editing decision to reduce the size of the remaining problem. Let $s$ and $t$ have lengths $n$ and $m$, respectively. Consider their final characters $s[n-1]$ and $t[m-1]$.

- If $s[n-1]$ and $t[m-1]$ match, skip both and move on to $s[n-2]$ and $t[m-2]$.
- If $s[n-1]$ and $t[m-1]$ differ, we can insert $t[m-1]$ at the end of $s$, delete $s[n-1]$, or replace it with $t[m-1]$. Each choice leaves fewer characters to match, so the remaining subproblem is smaller.

Each editing decision on $s$ changes which characters in $s$ and $t$ remain to be matched. The state therefore identifies the characters currently under consideration in $s$ and $t$ by their positions $i$ and $j$. Write the state as $[i, j]$.

The subproblem for state $[i, j]$ is **the minimum number of edits to change the first $i$ characters of $s$ into the first $j$ characters of $t$**.

This gives us a two-dimensional $dp$ table of size $(n+1) \times (m+1)$.

**Step 2: Identify optimal substructure and derive the recurrence**

For subproblem $dp[i, j]$, the two prefixes end in $s[i-1]$ and $t[j-1]$. The three possible edits give the cases shown below.

1. Insert $t[j-1]$ after $s[i-1]$. The remaining subproblem is $dp[i, j-1]$.
2. Delete $s[i-1]$. The remaining subproblem is $dp[i-1, j]$.
3. Replace $s[i-1]$ with $t[j-1]$. The remaining subproblem is $dp[i-1, j-1]$.

![State transitions for edit distance](/learn/hello-algo/img/en/dynamic-programming-edit-distance-state-transfer.webp)

The optimal substructure now follows: the minimum edit count $dp[i, j]$ is the smallest of $dp[i, j-1]$, $dp[i-1, j]$, and $dp[i-1, j-1]$, plus $1$ for the current edit. The recurrence is:

$$
dp[i, j] = \min(dp[i, j-1], dp[i-1, j], dp[i-1, j-1]) + 1
$$

**When $s[i-1]$ and $t[j-1]$ match, the current character needs no edit**. In that case the recurrence is:

$$
dp[i, j] = dp[i-1, j-1]
$$

**Step 3: Determine the boundary conditions and the order of computation**

When both strings are empty, the edit count is $0$, so $dp[0, 0] = 0$. When $s$ is empty and $t$ is not, the minimum edit count is the length of $t$, giving the first row $dp[0, j] = j$. When $s$ is nonempty and $t$ is empty, the minimum count is the length of $s$, giving the first column $dp[i, 0] = i$.

The recurrence for $dp[i, j]$ depends on the cells to the left, above, and diagonally above to the left. Two forward loops can therefore fill the entire $dp$ table.

### Implementation

In some languages, we first convert the strings into sequences of Unicode code points so we can index them by character. For example, in JavaScript, pass `Array.from(s)` and `Array.from(t)` to the functions below.

```c
/* Find the minimum */
int myMin(int a, int b) {
    return a < b ? a : b;
}

/* Edit distance with dynamic programming */
int editDistanceDP(const uint32_t *s, const uint32_t *t, int n, int m) {
    int **dp = malloc((n + 1) * sizeof(int *));
    for (int i = 0; i <= n; i++) {
        dp[i] = calloc(m + 1, sizeof(int));
    }
    // State transitions for the first row and column
    for (int i = 1; i <= n; i++) {
        dp[i][0] = i;
    }
    for (int j = 1; j <= m; j++) {
        dp[0][j] = j;
    }
    // State transitions for the remaining rows and columns
    for (int i = 1; i <= n; i++) {
        for (int j = 1; j <= m; j++) {
            if (s[i - 1] == t[j - 1]) {
                // Skip both characters if they match
                dp[i][j] = dp[i - 1][j - 1];
            } else {
                // Minimum edits = 1 + the smallest remaining edit count after an insertion, deletion, or replacement
                dp[i][j] = myMin(myMin(dp[i][j - 1], dp[i - 1][j]), dp[i - 1][j - 1]) + 1;
            }
        }
    }
    int res = dp[n][m];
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
def edit_distance_dp(s: str, t: str) -> int:
    """Edit distance with dynamic programming"""
    n, m = len(s), len(t)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    # State transitions for the first row and column
    for i in range(1, n + 1):
        dp[i][0] = i
    for j in range(1, m + 1):
        dp[0][j] = j
    # State transitions for the remaining rows and columns
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if s[i - 1] == t[j - 1]:
                # Skip both characters if they match
                dp[i][j] = dp[i - 1][j - 1]
            else:
                # Minimum edits = 1 + the smallest remaining edit count after an insertion, deletion, or replacement
                dp[i][j] = min(dp[i][j - 1], dp[i - 1][j], dp[i - 1][j - 1]) + 1
    return dp[n][m]
```

</details>

As shown below, state transitions for edit distance closely resemble those for knapsack: both fill a two-dimensional grid.

![Computing edit distance with dynamic programming](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step1.webp)

![edit_distance_dp_step2](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step2.webp)

![edit_distance_dp_step3](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step3.webp)

![edit_distance_dp_step4](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step4.webp)

![edit_distance_dp_step5](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step5.webp)

![edit_distance_dp_step6](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step6.webp)

![edit_distance_dp_step7](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step7.webp)

![edit_distance_dp_step8](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step8.webp)

![edit_distance_dp_step9](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step9.webp)

![edit_distance_dp_step10](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step10.webp)

![edit_distance_dp_step11](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step11.webp)

![edit_distance_dp_step12](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step12.webp)

![edit_distance_dp_step13](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step13.webp)

![edit_distance_dp_step14](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step14.webp)

![edit_distance_dp_step15](/learn/hello-algo/img/en/dynamic-programming-edit-distance-dp-step15.webp)

### Space optimization

State $dp[i,j]$ depends on $dp[i-1, j]$ above, $dp[i, j-1]$ to the left, and $dp[i-1, j-1]$ at the upper left. With one row of storage, forward traversal loses the upper-left value $dp[i-1, j-1]$, while reverse traversal cannot compute $dp[i, j-1]$ in time. Neither order works on its own.

Save the upper-left value $dp[i-1, j-1]$ in a variable `leftup`. That leaves only the left and upper entries to track in the row, just as in unbounded knapsack, so we can traverse forward:

```c
/* Find the minimum */
int myMin(int a, int b) {
    return a < b ? a : b;
}

/* Edit distance with space-optimized dynamic programming */
int editDistanceDPComp(const uint32_t *s, const uint32_t *t, int n, int m) {
    int *dp = calloc(m + 1, sizeof(int));
    // State transitions for the first row
    for (int j = 1; j <= m; j++) {
        dp[j] = j;
    }
    // State transitions for the remaining rows
    for (int i = 1; i <= n; i++) {
        // State transitions for the first column
        int leftup = dp[0]; // Save dp[i-1, j-1] temporarily
        dp[0] = i;
        // State transitions for the remaining columns
        for (int j = 1; j <= m; j++) {
            int temp = dp[j];
            if (s[i - 1] == t[j - 1]) {
                // Skip both characters if they match
                dp[j] = leftup;
            } else {
                // Minimum edits = 1 + the smallest remaining edit count after an insertion, deletion, or replacement
                dp[j] = myMin(myMin(dp[j - 1], dp[j]), leftup) + 1;
            }
            leftup = temp; // Update the saved value to hold dp[i-1, j-1] for the next iteration
        }
    }
    int res = dp[m];
    // Free the memory
    free(dp);
    return res;
}
```

<details><summary>Python</summary>

```python
def edit_distance_dp_comp(s: str, t: str) -> int:
    """Edit distance with space-optimized dynamic programming"""
    n, m = len(s), len(t)
    dp = [0] * (m + 1)
    # State transitions for the first row
    for j in range(1, m + 1):
        dp[j] = j
    # State transitions for the remaining rows
    for i in range(1, n + 1):
        # State transitions for the first column
        leftup = dp[0]  # Save dp[i-1, j-1] temporarily
        dp[0] += 1
        # State transitions for the remaining columns
        for j in range(1, m + 1):
            temp = dp[j]
            if s[i - 1] == t[j - 1]:
                # Skip both characters if they match
                dp[j] = leftup
            else:
                # Minimum edits = 1 + the smallest remaining edit count after an insertion, deletion, or replacement
                dp[j] = min(dp[j - 1], dp[j], leftup) + 1
            leftup = temp  # Update the saved value to hold dp[i-1, j-1] for the next iteration
    return dp[m]
```

</details>
