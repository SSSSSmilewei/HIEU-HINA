# Heap sort

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

> **Tip**
>
> Before reading this section, work through the chapter on heaps.

<u>Heap sort</u> is an efficient sorting algorithm based on the heap data structure. We can implement it with two operations we have already seen: building a heap and removing its root.

1. Build a min-heap from the input array. The smallest element is now at the root.
2. Repeatedly remove the root and record each element as it comes out. The resulting sequence is in ascending order.

This approach works, but it requires an extra array to store the elements removed from the heap. In practice, we usually use a more space-efficient implementation.

## How the algorithm works

For an array of length $n$, heap sort proceeds as shown below.

1. Build a max-heap from the input array. The largest element is now at the root.
2. Swap the root (the first element) with the last element of the heap. This reduces the heap size by $1$ and increases the number of sorted elements by $1$.
3. Sift down from the root to restore the heap property.
4. Repeat steps `2.` and `3.`. After $n - 1$ rounds, the array is sorted.

> **Tip**
>
> Removing the root of a heap also includes steps `2.` and `3.`, with the additional step of popping the element.

![Heap sort steps](/learn/hello-algo/img/en/sorting-heap-sort-step1.webp)

![heap_sort_step2](/learn/hello-algo/img/en/sorting-heap-sort-step2.webp)

![heap_sort_step3](/learn/hello-algo/img/en/sorting-heap-sort-step3.webp)

![heap_sort_step4](/learn/hello-algo/img/en/sorting-heap-sort-step4.webp)

![heap_sort_step5](/learn/hello-algo/img/en/sorting-heap-sort-step5.webp)

![heap_sort_step6](/learn/hello-algo/img/en/sorting-heap-sort-step6.webp)

![heap_sort_step7](/learn/hello-algo/img/en/sorting-heap-sort-step7.webp)

![heap_sort_step8](/learn/hello-algo/img/en/sorting-heap-sort-step8.webp)

![heap_sort_step9](/learn/hello-algo/img/en/sorting-heap-sort-step9.webp)

![heap_sort_step10](/learn/hello-algo/img/en/sorting-heap-sort-step10.webp)

![heap_sort_step11](/learn/hello-algo/img/en/sorting-heap-sort-step11.webp)

![heap_sort_step12](/learn/hello-algo/img/en/sorting-heap-sort-step12.webp)

The implementation uses the same sift-down function, `sift_down()`, as the chapter on heaps. Because the heap shrinks each time we extract its maximum, we add a length parameter $n$ to `sift_down()` to specify the current size of the heap:

```c
/* Sift down from node i in a heap of size n */
void siftDown(int nums[], int n, int i) {
    while (1) {
        // Let ma be the index of the largest of nodes i, l, and r
        int l = 2 * i + 1;
        int r = 2 * i + 2;
        int ma = i;
        if (l < n && nums[l] > nums[ma])
            ma = l;
        if (r < n && nums[r] > nums[ma])
            ma = r;
        // Stop if i is the largest or both child indices l and r are out of bounds
        if (ma == i) {
            break;
        }
        // Swap the two nodes
        int temp = nums[i];
        nums[i] = nums[ma];
        nums[ma] = temp;
        // Continue sifting down
        i = ma;
    }
}

/* Heap sort */
void heapSort(int nums[], int n) {
    // Build the heap by sifting down from each non-leaf node
    for (int i = n / 2 - 1; i >= 0; --i) {
        siftDown(nums, n, i);
    }
    // Extract the maximum from the heap in each of n-1 rounds
    for (int i = n - 1; i > 0; --i) {
        // Swap the root and rightmost leaf (the first and last elements)
        int tmp = nums[0];
        nums[0] = nums[i];
        nums[i] = tmp;
        // Sift down from the root
        siftDown(nums, i, 0);
    }
}
```

<details><summary>Python</summary>

```python
def sift_down(nums: list[int], n: int, i: int):
    """Sift down from node i in a heap of size n"""
    while True:
        # Let ma be the index of the largest of nodes i, l, and r
        l = 2 * i + 1
        r = 2 * i + 2
        ma = i
        if l < n and nums[l] > nums[ma]:
            ma = l
        if r < n and nums[r] > nums[ma]:
            ma = r
        # Stop if i is the largest or both child indices l and r are out of bounds
        if ma == i:
            break
        # Swap the two nodes
        nums[i], nums[ma] = nums[ma], nums[i]
        # Continue sifting down
        i = ma

def heap_sort(nums: list[int]):
    """Heap sort"""
    # Build the heap by sifting down from each non-leaf node
    for i in range(len(nums) // 2 - 1, -1, -1):
        sift_down(nums, len(nums), i)
    # Extract the maximum from the heap in each of n-1 rounds
    for i in range(len(nums) - 1, 0, -1):
        # Swap the root and rightmost leaf (the first and last elements)
        nums[0], nums[i] = nums[i], nums[0]
        # Sift down from the root
        sift_down(nums, i, 0)
```

</details>

## Algorithm properties

- **Time complexity: $O(n \log n)$, nonadaptive**. Building the heap takes $O(n)$ time. Extracting its maximum takes $O(\log n)$ time per round, for a total of $n - 1$ rounds.
- **Space complexity: $O(1)$, in-place**. The few index variables use $O(1)$ space. Swaps and sift-down operations both work directly on the original array.
- **Unstable**. Swapping the root with the last element of the heap can change the relative order of equal elements.
