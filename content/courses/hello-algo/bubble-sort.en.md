# Bubble sort

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

<u>Bubble sort</u> sorts elements by repeatedly comparing and swapping adjacent pairs. The way elements move resembles bubbles rising from the bottom to the surface, hence the name.

The figure below shows how swaps simulate this movement. Start at the left end of the array and work to the right, comparing each pair of neighbors. If the left element is greater than the right, swap them. By the end of the pass, the largest element has moved to the right end of the array.

![Simulating bubbles rising with adjacent swaps](/learn/hello-algo/img/en/sorting-bubble-operation-step1.webp)

![bubble_operation_step2](/learn/hello-algo/img/en/sorting-bubble-operation-step2.webp)

![bubble_operation_step3](/learn/hello-algo/img/en/sorting-bubble-operation-step3.webp)

![bubble_operation_step4](/learn/hello-algo/img/en/sorting-bubble-operation-step4.webp)

![bubble_operation_step5](/learn/hello-algo/img/en/sorting-bubble-operation-step5.webp)

![bubble_operation_step6](/learn/hello-algo/img/en/sorting-bubble-operation-step6.webp)

![bubble_operation_step7](/learn/hello-algo/img/en/sorting-bubble-operation-step7.webp)

## How the algorithm works

For an array of length $n$, bubble sort proceeds as shown below.

1. First, make a pass over all $n$ elements to **move the largest element into its final position**.
2. Next, make a pass over the remaining $n - 1$ elements to **move the second-largest element into its final position**.
3. Continue in this way. After $n - 1$ passes, **the largest $n - 1$ elements are in their final positions**.
4. The one remaining element must be the smallest. It is already in place, so the entire array is sorted.

![Bubble sort procedure](/learn/hello-algo/img/en/sorting-bubble-sort-overview.webp)

Here is an implementation:

```c
/* Bubble sort */
void bubbleSort(int nums[], int size) {
    // Outer loop: the unsorted range is [0, i]
    for (int i = size - 1; i > 0; i--) {
        // Inner loop: swap the largest element in [0, i] to the right end of the range
        for (int j = 0; j < i; j++) {
            if (nums[j] > nums[j + 1]) {
                int temp = nums[j];
                nums[j] = nums[j + 1];
                nums[j + 1] = temp;
            }
        }
    }
}
```

<details><summary>Python</summary>

```python
def bubble_sort(nums: list[int]):
    """Bubble sort"""
    n = len(nums)
    # Outer loop: the unsorted range is [0, i]
    for i in range(n - 1, 0, -1):
        # Inner loop: swap the largest element in [0, i] to the right end of the range
        for j in range(i):
            if nums[j] > nums[j + 1]:
                # Swap nums[j] and nums[j + 1]
                nums[j], nums[j + 1] = nums[j + 1], nums[j]
```

</details>

## Improving efficiency

If a pass makes no swaps, the array is already sorted and we can return it immediately. We can use a flag, `flag`, to detect this condition and stop as soon as it occurs.

With this optimization, the worst-case and average time complexities are still $O(n^2)$. A fully sorted input achieves the best-case time complexity of $O(n)$.

```c
/* Bubble sort with an early-exit flag*/
void bubbleSortWithFlag(int nums[], int size) {
    // Outer loop: the unsorted range is [0, i]
    for (int i = size - 1; i > 0; i--) {
        bool flag = false;
        // Inner loop: swap the largest element in [0, i] to the right end of the range
        for (int j = 0; j < i; j++) {
            if (nums[j] > nums[j + 1]) {
                int temp = nums[j];
                nums[j] = nums[j + 1];
                nums[j + 1] = temp;
                flag = true;
            }
        }
        if (!flag)
            break;
    }
}
```

<details><summary>Python</summary>

```python
def bubble_sort_with_flag(nums: list[int]):
    """Bubble sort with an early-exit flag"""
    n = len(nums)
    # Outer loop: the unsorted range is [0, i]
    for i in range(n - 1, 0, -1):
        flag = False  # Initialize the flag
        # Inner loop: swap the largest element in [0, i] to the right end of the range
        for j in range(i):
            if nums[j] > nums[j + 1]:
                # Swap nums[j] and nums[j + 1]
                nums[j], nums[j + 1] = nums[j + 1], nums[j]
                flag = True  # Record that a swap occurred
        if not flag:
            break  # Stop if this pass made no swaps
```

</details>

## Algorithm properties

- **Time complexity: $O(n^2)$, adaptive**. The successive passes scan ranges of length $n - 1$, $n - 2$, $\dots$, $2$, and $1$, for a total of $(n - 1) n / 2$. With the `flag` optimization, the best-case time complexity is $O(n)$.
- **Space complexity: $O(1)$, in-place**. The two indices $i$ and $j$ use a constant amount of extra space.
- **Stable**. A bubble sort pass never swaps two equal elements.
