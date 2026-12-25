# The subset sum problem

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

## Distinct input values

> **Question**
>
> Given an array of positive integers `nums` and a positive integer `target`, find all combinations whose elements sum to `target`. The array contains no duplicates, and each element may be chosen multiple times. Return a list of the combinations with no duplicates.

For example, given the set $\{3, 4, 5\}$ and target $9$, the solutions are $\{3, 3, 3\}, \{4, 5\}$. Two details matter here.

- Each element of the input set may be chosen any number of times.
- Order does not matter in a subset. For example, $\{4, 5\}$ and $\{5, 4\}$ represent the same subset.

### Starting from the permutations solution

As with permutations, we can build a subset through a sequence of choices. Update the running sum with each choice. When it equals `target`, record the subset in the result list.

Here, however, **each element may be chosen any number of times**, so there is no need for the Boolean list `selected` to track which elements have been used. A small change to the permutations code gives us a first implementation:

```c
/* Backtracking: subset sum I */
void backtrack(int target, int total, int *choices, int choicesSize) {
    // Record a solution when the subset sums to target
    if (total == target) {
        for (int i = 0; i < stateSize; i++) {
            res[resSize][i] = state[i];
        }
        resColSizes[resSize++] = stateSize;
        return;
    }
    // Try each choice
    for (int i = 0; i < choicesSize; i++) {
        // Prune: skip choices that would take the subset sum over target
        if (total + choices[i] > target) {
            continue;
        }
        // Make a choice and update the running sum total
        state[stateSize++] = choices[i];
        // Make the next choice
        backtrack(target, total + choices[i], choices, choicesSize);
        // Backtrack: undo the choice to restore the previous state
        stateSize--;
    }
}

/* Solve subset sum I (including duplicate subsets) */
void subsetSumINaive(int *nums, int numsSize, int target) {
    resSize = 0; // Initialize the solution count to 0
    backtrack(target, 0, nums, numsSize);
}
```

<details><summary>Python</summary>

```python
def backtrack(
    state: list[int],
    target: int,
    total: int,
    choices: list[int],
    res: list[list[int]],
):
    """Backtracking: subset sum I"""
    # Record a solution when the subset sums to target
    if total == target:
        res.append(list(state))
        return
    # Try each choice
    for i in range(len(choices)):
        # Prune: skip choices that would take the subset sum over target
        if total + choices[i] > target:
            continue
        # Make a choice and update the running sum total
        state.append(choices[i])
        # Make the next choice
        backtrack(state, target, total + choices[i], choices, res)
        # Backtrack: undo the choice to restore the previous state
        state.pop()

def subset_sum_i_naive(nums: list[int], target: int) -> list[list[int]]:
    """Solve subset sum I (including duplicate subsets)"""
    state = []  # State (current subset)
    total = 0  # Subset sum
    res = []  # Results (list of subsets)
    backtrack(state, target, total, nums, res)
    return res
```

</details>

With input array $[3, 4, 5]$ and target $9$, the code produces $[3, 3, 3], [4, 5], [5, 4]$. **It finds all subsets that sum to $9$, but $[4, 5]$ and $[5, 4]$ are duplicates**.

The search distinguishes different selection orders, while a subset has no order. As the figure shows, choosing $4$ and then $5$ follows a different branch from choosing $5$ and then $4$, but both yield the same subset.

![Subset search and pruning when the sum exceeds the target](/learn/hello-algo/img/en/backtracking-subset-sum-i-naive.webp)

One straightforward option is to **remove duplicates from the result list**. This is inefficient for two reasons.

- When the array has many elements, especially when `target` is large, the search generates many duplicate subsets.
- Comparing subsets stored as arrays is expensive. First sort the arrays, then compare them element by element.

### Pruning duplicate subsets

**We can prune duplicates during the search**. As the figure shows, choosing array elements in different orders produces duplicate subsets. Consider the following choices.

1. Choosing $3$ and then $4$ in the first two rounds generates all subsets containing those two elements, denoted by $[3, 4, \dots]$.
2. Later, if the first choice is $4$, **skip $3$ in the second round**. The subsets $[4, 3, \dots]$ would duplicate those generated in step `1.`.

At each level, the search tries the choices from left to right. The farther right a branch lies, the more choices are pruned.

1. Choose $3$ and $5$ in the first two rounds to generate subsets $[3, 5, \dots]$.
2. Choose $4$ and $5$ in the first two rounds to generate subsets $[4, 5, \dots]$.
3. If the first choice is $5$, **skip both $3$ and $4$ in the second round**. The subsets $[5, 3, \dots]$ and $[5, 4, \dots]$ would duplicate those described in steps `1.` and `2.`.

![Duplicate subsets from different selection orders](/learn/hello-algo/img/en/backtracking-subset-sum-i-pruning.webp)

In general, for an input array $[x_1, x_2, \dots, x_n]$ and a sequence of choices $[x_{i_1}, x_{i_2}, \dots, x_{i_m}]$, the indices must satisfy $i_1 \leq i_2 \leq \dots \leq i_m$. **Any sequence that violates this condition produces a duplicate and should be pruned**.

### Implementation

To implement this rule, initialize a variable `start` to track where iteration begins. **After choosing $x_{i}$, begin the next round at index $i$**. This ensures that the indices satisfy $i_1 \leq i_2 \leq \dots \leq i_m$ and each subset is unique.

We also make two optimizations.

- Sort `nums` before starting the search. When iterating through the choices, **break out of the loop as soon as a choice takes the subset sum above `target`**. Later elements are larger, so choosing any of them would also take the sum above `target`.
- Drop the running sum variable `total`. Instead, **subtract each chosen value from `target` to track the sum still needed**. Record a solution when `target` reaches $0$.

```c
/* Backtracking: subset sum I */
void backtrack(int target, int *choices, int choicesSize, int start) {
    // Record a solution when the subset sums to target
    if (target == 0) {
        for (int i = 0; i < stateSize; ++i) {
            res[resSize][i] = state[i];
        }
        resColSizes[resSize++] = stateSize;
        return;
    }
    // Try each choice
    // Pruning rule 2: start at start to avoid duplicate subsets
    for (int i = start; i < choicesSize; i++) {
        // Pruning rule 1: break if the subset sum would exceed target
        // The array is sorted, so later elements are at least as large and would also take the sum over target
        if (target - choices[i] < 0) {
            break;
        }
        // Make a choice and update target and start
        state[stateSize] = choices[i];
        stateSize++;
        // Make the next choice
        backtrack(target - choices[i], choices, choicesSize, i);
        // Backtrack: undo the choice to restore the previous state
        stateSize--;
    }
}

/* Solve subset sum I */
void subsetSumI(int *nums, int numsSize, int target) {
    qsort(nums, numsSize, sizeof(int), cmp); // Sort nums
    int start = 0;                           // Starting index
    backtrack(target, nums, numsSize, start);
}
```

<details><summary>Python</summary>

```python
def backtrack(
    state: list[int], target: int, choices: list[int], start: int, res: list[list[int]]
):
    """Backtracking: subset sum I"""
    # Record a solution when the subset sums to target
    if target == 0:
        res.append(list(state))
        return
    # Try each choice
    # Pruning rule 2: start at start to avoid duplicate subsets
    for i in range(start, len(choices)):
        # Pruning rule 1: break if the subset sum would exceed target
        # The array is sorted, so later elements are at least as large and would also take the sum over target
        if target - choices[i] < 0:
            break
        # Make a choice and update target and start
        state.append(choices[i])
        # Make the next choice
        backtrack(state, target - choices[i], choices, i, res)
        # Backtrack: undo the choice to restore the previous state
        state.pop()

def subset_sum_i(nums: list[int], target: int) -> list[list[int]]:
    """Solve subset sum I"""
    state = []  # State (current subset)
    nums.sort()  # Sort nums
    start = 0  # Starting index
    res = []  # Results (list of subsets)
    backtrack(state, target, nums, start, res)
    return res
```

</details>

The figure shows the full backtracking process for input array $[3, 4, 5]$ and target $9$.

![Backtracking for subset sum I](/learn/hello-algo/img/en/backtracking-subset-sum-i.webp)

## Repeated input values

> **Question**
>
> Given an array of positive integers `nums` and a positive integer `target`, find all combinations whose elements sum to `target`. **The input may contain duplicate values, and each element may be chosen only once**. Return a list of the combinations with no duplicates.

This time, **the input array may contain duplicate values**, which introduces another problem. For example, with array $[4, \hat{4}, 5]$ and target $9$, the existing code produces $[4, 5], [\hat{4}, 5]$, a duplicate subset.

**Duplicates arise when we try equal values more than once in a round**. In the figure below, two of the three choices in the first round have value $4$, producing identical branches and duplicate subsets. The two copies of $4$ in the second round likewise produce duplicates.

![Duplicate subsets from equal elements](/learn/hello-algo/img/en/backtracking-subset-sum-ii-repeat.webp)

### Pruning equal values

To solve this problem, **try each distinct value only once in a given round**. The sorted array makes this simple: equal values are adjacent. If the current element equals its left neighbor already tried in this round, skip it.

The problem also **allows each array element to be chosen only once**. We can use `start` to enforce this constraint too. After choosing $x_{i}$, start the next round at index $i + 1$ and move forward. This prevents both duplicate subsets and repeated use of an element.

### Implementation

```c
/* Backtracking: subset sum II */
void backtrack(int target, int *choices, int choicesSize, int start) {
    // Record a solution when the subset sums to target
    if (target == 0) {
        for (int i = 0; i < stateSize; i++) {
            res[resSize][i] = state[i];
        }
        resColSizes[resSize++] = stateSize;
        return;
    }
    // Try each choice
    // Pruning rule 2: start at start to avoid duplicate subsets
    // Pruning rule 3: start at start to avoid reusing the same element
    for (int i = start; i < choicesSize; i++) {
        // Pruning rule 1: skip choices that would take the sum over target
        if (target - choices[i] < 0) {
            continue;
        }
        // Pruning rule 4: skip a value equal to its left neighbor, since its search branch is a duplicate
        if (i > start && choices[i] == choices[i - 1]) {
            continue;
        }
        // Make a choice and update target and start
        state[stateSize] = choices[i];
        stateSize++;
        // Make the next choice
        backtrack(target - choices[i], choices, choicesSize, i + 1);
        // Backtrack: undo the choice to restore the previous state
        stateSize--;
    }
}

/* Solve subset sum II */
void subsetSumII(int *nums, int numsSize, int target) {
    // Sort nums
    qsort(nums, numsSize, sizeof(int), cmp);
    // Start backtracking
    backtrack(target, nums, numsSize, 0);
}
```

<details><summary>Python</summary>

```python
def backtrack(
    state: list[int], target: int, choices: list[int], start: int, res: list[list[int]]
):
    """Backtracking: subset sum II"""
    # Record a solution when the subset sums to target
    if target == 0:
        res.append(list(state))
        return
    # Try each choice
    # Pruning rule 2: start at start to avoid duplicate subsets
    # Pruning rule 3: start at start to avoid reusing the same element
    for i in range(start, len(choices)):
        # Pruning rule 1: break if the subset sum would exceed target
        # The array is sorted, so later elements are at least as large and would also take the sum over target
        if target - choices[i] < 0:
            break
        # Pruning rule 4: skip a value equal to its left neighbor, since its search branch is a duplicate
        if i > start and choices[i] == choices[i - 1]:
            continue
        # Make a choice and update target and start
        state.append(choices[i])
        # Make the next choice
        backtrack(state, target - choices[i], choices, i + 1, res)
        # Backtrack: undo the choice to restore the previous state
        state.pop()

def subset_sum_ii(nums: list[int], target: int) -> list[list[int]]:
    """Solve subset sum II"""
    state = []  # State (current subset)
    nums.sort()  # Sort nums
    start = 0  # Starting index
    res = []  # Results (list of subsets)
    backtrack(state, target, nums, start, res)
    return res
```

</details>

The figure traces the search for array $[4, 4, 5]$ and target $9$, with four pruning rules. Follow the figure alongside the code comments to see how the search proceeds and where each rule applies.

![Backtracking for subset sum II](/learn/hello-algo/img/en/backtracking-subset-sum-ii.webp)
