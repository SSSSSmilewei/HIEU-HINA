# Selection sort

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

<u>Selection sort</u> uses a simple loop. On each pass, it selects the smallest element in the unsorted range and places it at the end of the sorted range.

For an array of length $n$, selection sort proceeds as shown below.

1. Initially, all elements are unsorted, so the unsorted indices span the closed interval $[0, n-1]$.
2. Find the smallest element in $[0, n-1]$ and swap it with the element at index $0$. The first element is now in its final position.
3. Find the smallest element in $[1, n-1]$ and swap it with the element at index $1$. The first two elements are now in their final positions.
4. Continue in the same way. After $n - 1$ rounds of selection and swapping, the first $n - 1$ elements are in their final positions.
5. The only remaining element must be the largest. It is already in place, so the array is sorted.

![Selection sort steps](/learn/hello-algo/img/en/sorting-selection-sort-step1.webp)

![selection_sort_step2](/learn/hello-algo/img/en/sorting-selection-sort-step2.webp)

![selection_sort_step3](/learn/hello-algo/img/en/sorting-selection-sort-step3.webp)

![selection_sort_step4](/learn/hello-algo/img/en/sorting-selection-sort-step4.webp)

![selection_sort_step5](/learn/hello-algo/img/en/sorting-selection-sort-step5.webp)

![selection_sort_step6](/learn/hello-algo/img/en/sorting-selection-sort-step6.webp)

![selection_sort_step7](/learn/hello-algo/img/en/sorting-selection-sort-step7.webp)

![selection_sort_step8](/learn/hello-algo/img/en/sorting-selection-sort-step8.webp)

![selection_sort_step9](/learn/hello-algo/img/en/sorting-selection-sort-step9.webp)

![selection_sort_step10](/learn/hello-algo/img/en/sorting-selection-sort-step10.webp)

![selection_sort_step11](/learn/hello-algo/img/en/sorting-selection-sort-step11.webp)

In the code, $k$ tracks the index of the smallest element in the unsorted range:

```c
/* Selection sort */
void selectionSort(int nums[], int n) {
    // Outer loop: the unsorted range is [i, n-1]
    for (int i = 0; i < n - 1; i++) {
        // Inner loop: find the smallest element in the unsorted range
        int k = i;
        for (int j = i + 1; j < n; j++) {
            if (nums[j] < nums[k])
                k = j; // Record the index of the smallest element
        }
        // Swap the smallest element with the first element of the unsorted range
        int temp = nums[i];
        nums[i] = nums[k];
        nums[k] = temp;
    }
}
```

<details><summary>Python</summary>

```python
def selection_sort(nums: list[int]):
    """Selection sort"""
    n = len(nums)
    # Outer loop: the unsorted range is [i, n-1]
    for i in range(n - 1):
        # Inner loop: find the smallest element in the unsorted range
        k = i
        for j in range(i + 1, n):
            if nums[j] < nums[k]:
                k = j  # Record the index of the smallest element
        # Swap the smallest element with the first element of the unsorted range
        nums[i], nums[k] = nums[k], nums[i]
```

</details>

## Algorithm properties

- **Time complexity: $O(n^2)$, nonadaptive**. The outer loop runs $n - 1$ times. The inner loop runs $n - 1$ times on the first pass and $1$ time on the last. The counts for successive passes are $n - 1$, $n - 2$, $\dots$, $2$, and $1$, adding up to $\frac{n(n - 1)}{2}$.
- **Space complexity: $O(1)$, in-place**. The two indices $i$ and $j$ use a constant amount of extra space.
- **Unstable**. As shown below, a swap can move `nums[i]` to the right of an equal element, reversing their relative order.

![Example of instability in selection sort](/learn/hello-algo/img/en/sorting-selection-sort-instability.webp)
