# Maximum capacity problem

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

> **Question**
>
> You are given an array $ht$ in which each element is the height of a vertical board. Any two boards and the space between them form a container.
>
> The container's capacity is its area: height times width. The shorter board sets the height, and the difference between the boards' array indices gives the width.
>
> Choose two boards that form a container of maximum capacity and return that capacity. The figure below shows an example.

![Example data for the maximum capacity problem](/learn/hello-algo/img/en/greedy-max-capacity-example.webp)

Any pair of boards forms a container, **so the state is the pair of board indices, denoted by $[i, j]$**.

Capacity is height times width. The shorter board sets the height, and the difference between the board indices gives the width. Writing the capacity as $cap[i, j]$ gives the formula:

$$
cap[i, j] = \min(ht[i], ht[j]) \times (j - i)
$$

For an array of length $n$, there are $C_n^2 = \frac{n(n - 1)}{2}$ pairs of boards, one for each possible state. The most direct approach is to **try every state** and return the largest capacity. This takes $O(n^2)$ time.

### Choosing a greedy strategy

There is a more efficient solution. Consider a state $[i, j]$ with indices $i < j$ and heights $ht[i] < ht[j]$, as shown below. The board at $i$ is shorter and the one at $j$ is taller.

![Initial state](/learn/hello-algo/img/en/greedy-max-capacity-initial-state.webp)

As the figure below shows, **moving inward from the taller board at $j$ toward the shorter board at $i$ must reduce capacity**.

Moving the pointer at the taller board $j$ reduces the width $j-i$. The shorter board sets the height, so the height can only stay the same (if $i$ is still the shorter board) or decrease (if the new board at $j$ is shorter).

![State after moving inward from the taller board](/learn/hello-algo/img/en/greedy-max-capacity-moving-long-board.webp)

Conversely, **the only move that can increase capacity is to move inward from the shorter board at $i$**. Although the width must decrease, **the height might increase** if the new board at $i$ is taller. In the figure below, for example, moving from the shorter board increases the area.

![State after moving inward from the shorter board](/learn/hello-algo/img/en/greedy-max-capacity-moving-short-board.webp)

This gives us a greedy strategy. Start the two pointers at opposite ends of the container. At each step, move the pointer at the shorter board inward until the pointers meet.

The figure below shows the greedy strategy in action.

1. Start with the pointers $i$ and $j$ at opposite ends of the array.
2. Calculate the capacity $cap[i, j]$ for the current state and update the maximum capacity so far.
3. Compare the heights of boards $i$ and $j$ and move the pointer at the shorter board one position inward.
4. Repeat steps `2.` and `3.` until $i$ and $j$ meet.

![Greedy search for maximum capacity](/learn/hello-algo/img/en/greedy-max-capacity-greedy-step1.webp)

![max_capacity_greedy_step2](/learn/hello-algo/img/en/greedy-max-capacity-greedy-step2.webp)

![max_capacity_greedy_step3](/learn/hello-algo/img/en/greedy-max-capacity-greedy-step3.webp)

![max_capacity_greedy_step4](/learn/hello-algo/img/en/greedy-max-capacity-greedy-step4.webp)

![max_capacity_greedy_step5](/learn/hello-algo/img/en/greedy-max-capacity-greedy-step5.webp)

![max_capacity_greedy_step6](/learn/hello-algo/img/en/greedy-max-capacity-greedy-step6.webp)

![max_capacity_greedy_step7](/learn/hello-algo/img/en/greedy-max-capacity-greedy-step7.webp)

![max_capacity_greedy_step8](/learn/hello-algo/img/en/greedy-max-capacity-greedy-step8.webp)

![max_capacity_greedy_step9](/learn/hello-algo/img/en/greedy-max-capacity-greedy-step9.webp)

### Implementation

The loop runs at most $n$ times, **so the time complexity is $O(n)$**.

The variables $i$, $j$, and $res$ use a constant amount of extra space, **so the space complexity is $O(1)$**.

```c
/* Find the minimum */
int myMin(int a, int b) {
    return a < b ? a : b;
}

/* Find the maximum */
int myMax(int a, int b) {
    return a > b ? a : b;
}

/* Greedy maximum capacity algorithm */
int maxCapacity(int ht[], int htLength) {
    // Start i and j at opposite ends of the array
    int i = 0;
    int j = htLength - 1;
    // The initial maximum capacity is 0
    int res = 0;
    // Make greedy choices until the two pointers meet
    while (i < j) {
        // Update the maximum capacity
        int capacity = myMin(ht[i], ht[j]) * (j - i);
        res = myMax(res, capacity);
        // Move the pointer at the shorter board inward
        if (ht[i] < ht[j]) {
            i++;
        } else {
            j--;
        }
    }
    return res;
}
```

<details><summary>Python</summary>

```python
def max_capacity(ht: list[int]) -> int:
    """Greedy maximum capacity algorithm"""
    # Start i and j at opposite ends of the array
    i, j = 0, len(ht) - 1
    # The initial maximum capacity is 0
    res = 0
    # Make greedy choices until the two pointers meet
    while i < j:
        # Update the maximum capacity
        cap = min(ht[i], ht[j]) * (j - i)
        res = max(res, cap)
        # Move the pointer at the shorter board inward
        if ht[i] < ht[j]:
            i += 1
        else:
            j -= 1
    return res
```

</details>

### Proof of correctness

The greedy search is faster than exhaustive search because each greedy choice skips some states.

For example, in state $cap[i, j]$, the board at $i$ is shorter than the one at $j$. Moving one position inward from the shorter board at $i$ skips the states shown below. **The algorithm can no longer check the capacities of those states**.

$$
cap[i, i+1], cap[i, i+2], \dots, cap[i, j-2], cap[i, j-1]
$$

![States skipped when moving inward from the shorter board](/learn/hello-algo/img/en/greedy-max-capacity-skipped-states.webp)

The **skipped states are exactly the ones we would reach by moving inward from the taller board at $j$**. We have already shown that such a move reduces capacity. None of these states can be optimal, so **skipping them cannot cause us to miss the optimum**.

Moving inward from the shorter board is therefore safe, and the greedy strategy is valid.
