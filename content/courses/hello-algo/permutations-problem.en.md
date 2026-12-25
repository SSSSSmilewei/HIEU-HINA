# The permutations problem

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

Generating permutations is a classic application of backtracking. Given a collection such as an array or a string, find all possible orderings of its elements.

The table shows several input arrays and all their permutations.

**Table: Examples of permutations**

| Input array    | All permutations                                                           |
| :---------- | :----------------------------------------------------------------- |
| $[1]$       | $[1]$                                                              |
| $[1, 2]$    | $[1, 2], [2, 1]$                                                   |
| $[1, 2, 3]$ | $[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]$ |

## Distinct elements

> **Question**
>
> Given an integer array with no duplicate elements, return all possible permutations.

In backtracking, **each permutation is the result of a sequence of choices**. For the input array $[1, 2, 3]$, choosing $1$ first, $3$ next, and $2$ last gives the permutation $[1, 3, 2]$. Backtracking undoes a choice so we can try another.

In the code, the candidates `choices` are all the elements of the input array, and the state `state` contains the elements chosen so far. Each element may be chosen only once, so **all elements in `state` must be distinct**.

We can unfold the search into a recursion tree, as shown below. Each node represents the current state `state`. Starting at the root, three rounds of choices take us to a leaf, and each leaf corresponds to one permutation.

![Recursion tree for permutations](/learn/hello-algo/img/en/backtracking-permutations-i.webp)

### Pruning repeated choices

To choose each element only once, use a Boolean array `selected`. Its entry `selected[i]` indicates whether `choices[i]` has already been chosen. We can then prune as follows.

- After choosing `choices[i]`, set `selected[i]` to $\text{True}$ to mark it as used.
- While iterating through `choices`, skip any element already chosen, pruning its branch.

Suppose we choose 1 first, 3 second, and 2 third, as shown below. In the second round, prune the branch for 1. In the third round, prune the branches for both 1 and 3.

![Pruning during permutation generation](/learn/hello-algo/img/en/backtracking-permutations-i-pruning.webp)

As the figure shows, pruning reduces the size of the search space from $O(n^n)$ to $O(n!)$.

### Implementation

We can now fill in the backtracking framework. To keep the code short, we put its operations directly in `backtrack()` instead of defining each as a separate function:

```c
/* Backtracking: permutations I */
void backtrack(int *state, int stateSize, int *choices, int choicesSize, bool *selected, int **res, int *resSize) {
    // Record a solution when the state contains all the elements
    if (stateSize == choicesSize) {
        res[*resSize] = (int *)malloc(choicesSize * sizeof(int));
        for (int i = 0; i < choicesSize; i++) {
            res[*resSize][i] = state[i];
        }
        (*resSize)++;
        return;
    }
    // Try each choice
    for (int i = 0; i < choicesSize; i++) {
        int choice = choices[i];
        // Prune: skip elements already in use
        if (!selected[i]) {
            // Make a choice and update the state
            selected[i] = true;
            state[stateSize] = choice;
            // Make the next choice
            backtrack(state, stateSize + 1, choices, choicesSize, selected, res, resSize);
            // Backtrack: undo the choice to restore the previous state
            selected[i] = false;
        }
    }
}

/* Permutations I */
int **permutationsI(int *nums, int numsSize, int *returnSize) {
    int *state = (int *)malloc(numsSize * sizeof(int));
    bool *selected = (bool *)malloc(numsSize * sizeof(bool));
    for (int i = 0; i < numsSize; i++) {
        selected[i] = false;
    }
    int **res = (int **)malloc(MAX_SIZE * sizeof(int *));
    *returnSize = 0;

    backtrack(state, 0, nums, numsSize, selected, res, returnSize);

    free(state);
    free(selected);

    return res;
}
```

<details><summary>Python</summary>

```python
def backtrack(
    state: list[int], choices: list[int], selected: list[bool], res: list[list[int]]
):
    """Backtracking: permutations I"""
    # Record a solution when the state contains all the elements
    if len(state) == len(choices):
        res.append(list(state))
        return
    # Try each choice
    for i, choice in enumerate(choices):
        # Prune: skip elements already in use
        if not selected[i]:
            # Make a choice and update the state
            selected[i] = True
            state.append(choice)
            # Make the next choice
            backtrack(state, choices, selected, res)
            # Backtrack: undo the choice to restore the previous state
            selected[i] = False
            state.pop()

def permutations_i(nums: list[int]) -> list[list[int]]:
    """Permutations I"""
    res = []
    backtrack(state=[], choices=nums, selected=[False] * len(nums), res=res)
    return res
```

</details>

## Repeated values

> **Question**
>
> Given an integer array **that may contain duplicate values**, return all distinct permutations.

Suppose the input is $[1, 1, 2]$. To distinguish the two copies of $1$, we write the second $1$ as $\hat{1}$.

As the figure shows, half the permutations generated by our previous method are duplicates.

![Duplicate permutations](/learn/hello-algo/img/en/backtracking-permutations-ii.webp)

How can we eliminate duplicate permutations? One straightforward approach is to deduplicate the results with a hash set. But **branches that generate duplicate permutations do unnecessary work. We can identify and prune them early** to improve efficiency.

### Pruning equal values

In the figure below, choosing $1$ or $\hat{1}$ in the first round produces exactly the same permutations. We can therefore prune $\hat{1}$.

Similarly, after choosing $2$ in the first round, choosing $1$ or $\hat{1}$ in the second round produces duplicate branches, so prune $\hat{1}$ in that round as well.

Our goal is to **try only one of several equal elements in any given round**.

![Pruning duplicate permutations](/learn/hello-algo/img/en/backtracking-permutations-ii-pruning.webp)

### Implementation

Extend the previous implementation with a fresh hash set `duplicated` in each round. Use it to track the values already tried in that round and prune duplicates:

```c
/* Backtracking: permutations II */
void backtrack(int *state, int stateSize, int *choices, int choicesSize, bool *selected, int **res, int *resSize) {
    // Record a solution when the state contains all the elements
    if (stateSize == choicesSize) {
        res[*resSize] = (int *)malloc(choicesSize * sizeof(int));
        for (int i = 0; i < choicesSize; i++) {
            res[*resSize][i] = state[i];
        }
        (*resSize)++;
        return;
    }
    // Try each choice
    bool duplicated[MAX_SIZE] = {false};
    for (int i = 0; i < choicesSize; i++) {
        int choice = choices[i];
        // Skip elements already in use and values already tried at this level
        if (!selected[i] && !duplicated[choice]) {
            // Make a choice and update the state
            duplicated[choice] = true; // Track values already tried
            selected[i] = true;
            state[stateSize] = choice;
            // Make the next choice
            backtrack(state, stateSize + 1, choices, choicesSize, selected, res, resSize);
            // Backtrack: undo the choice to restore the previous state
            selected[i] = false;
        }
    }
}

/* Permutations II */
int **permutationsII(int *nums, int numsSize, int *returnSize) {
    int *state = (int *)malloc(numsSize * sizeof(int));
    bool *selected = (bool *)malloc(numsSize * sizeof(bool));
    for (int i = 0; i < numsSize; i++) {
        selected[i] = false;
    }
    int **res = (int **)malloc(MAX_SIZE * sizeof(int *));
    *returnSize = 0;

    backtrack(state, 0, nums, numsSize, selected, res, returnSize);

    free(state);
    free(selected);

    return res;
}
```

<details><summary>Python</summary>

```python
def backtrack(
    state: list[int], choices: list[int], selected: list[bool], res: list[list[int]]
):
    """Backtracking: permutations II"""
    # Record a solution when the state contains all the elements
    if len(state) == len(choices):
        res.append(list(state))
        return
    # Try each choice
    duplicated = set[int]()
    for i, choice in enumerate(choices):
        # Skip elements already in use and values already tried at this level
        if not selected[i] and choice not in duplicated:
            # Make a choice and update the state
            duplicated.add(choice)  # Track values already tried
            selected[i] = True
            state.append(choice)
            # Make the next choice
            backtrack(state, choices, selected, res)
            # Backtrack: undo the choice to restore the previous state
            selected[i] = False
            state.pop()

def permutations_ii(nums: list[int]) -> list[list[int]]:
    """Permutations II"""
    res = []
    backtrack(state=[], choices=nums, selected=[False] * len(nums), res=res)
    return res
```

</details>

Assuming distinct values, $n$ elements have $n!$ permutations (factorial). Recording each result requires copying a list of length $n$, which takes $O(n)$ time. **The time complexity is therefore $O(n!n)$**.

The maximum recursion depth is $n$, so stack frames take $O(n)$ space. The array `selected` takes $O(n)$ space. At most $n$ instances of `duplicated` coexist, using $O(n^2)$ space. **The space complexity is therefore $O(n^2)$**.

### Comparing the two pruning rules

Both `selected` and `duplicated` help prune the search, but they serve different purposes.

- **Pruning repeated choices**: The entire search shares one `selected`. It tracks the elements in the current state and prevents the same element from appearing twice in `state`.
- **Pruning equal values**: Each round (each call to `backtrack`) has its own `duplicated`. It tracks values already tried in that round’s `for` loop, so equal elements are tried only once.

The figure shows where each pruning rule applies. Each node represents a choice, and the choices along a path from the root to a leaf form a permutation.

![Where the two pruning rules apply](/learn/hello-algo/img/en/backtracking-permutations-ii-pruning-summary.webp)
