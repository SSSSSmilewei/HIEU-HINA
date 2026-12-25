# Merge sort

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

<u>Merge sort</u> uses divide and conquer. It has two phases, dividing and merging, as shown below.

1. **Divide**. Recursively split the array at its midpoint, reducing the problem of sorting a long array to sorting shorter arrays.
2. **Merge**. When the subarrays have length 1, stop dividing and begin merging. Repeatedly combine two shorter sorted arrays into a longer sorted array until the entire array is sorted.

![The divide and merge phases of merge sort](/learn/hello-algo/img/en/sorting-merge-sort-overview.webp)

## How the algorithm works

As shown below, the divide phase works from the top down, recursively splitting each array at its midpoint into two subarrays.

1. Find the midpoint `mid` and recursively divide the left subarray (the closed interval `[left, mid]`) and the right subarray (the closed interval `[mid + 1, right]`).
2. Repeat step `1.` recursively until the subarray has length 1.

The merge phase works from the bottom up, combining the left and right subarrays into one sorted array. The first merges start with subarrays of length 1, so both inputs to every merge are already sorted.

![Merge sort steps](/learn/hello-algo/img/en/sorting-merge-sort-step1.webp)

![merge_sort_step2](/learn/hello-algo/img/en/sorting-merge-sort-step2.webp)

![merge_sort_step3](/learn/hello-algo/img/en/sorting-merge-sort-step3.webp)

![merge_sort_step4](/learn/hello-algo/img/en/sorting-merge-sort-step4.webp)

![merge_sort_step5](/learn/hello-algo/img/en/sorting-merge-sort-step5.webp)

![merge_sort_step6](/learn/hello-algo/img/en/sorting-merge-sort-step6.webp)

![merge_sort_step7](/learn/hello-algo/img/en/sorting-merge-sort-step7.webp)

![merge_sort_step8](/learn/hello-algo/img/en/sorting-merge-sort-step8.webp)

![merge_sort_step9](/learn/hello-algo/img/en/sorting-merge-sort-step9.webp)

![merge_sort_step10](/learn/hello-algo/img/en/sorting-merge-sort-step10.webp)

Merge sort follows the same recursive order as a postorder traversal of a binary tree.

- **Postorder traversal**. Recurse on the left subtree, then the right subtree, and finally process the root.
- **Merge sort**. Recurse on the left subarray, then the right subarray, and finally merge the two.

The code below implements merge sort. Notice that the range being merged in `nums` is `[left, right]`, while the corresponding range in `tmp` is `[0, right - left]`.

```c
/* Merge the left and right subarrays */
void merge(int *nums, int left, int mid, int right) {
    // The left subarray spans [left, mid] and the right spans [mid+1, right]
    // Create a temporary array tmp for the merged result
    int tmpSize = right - left + 1;
    int *tmp = (int *)malloc(tmpSize * sizeof(int));
    // Initialize the starting indices of the left and right subarrays
    int i = left, j = mid + 1, k = 0;
    // While both subarrays have elements left, compare their front elements and copy the smaller one to the temporary array
    while (i <= mid && j <= right) {
        if (nums[i] <= nums[j]) {
            tmp[k++] = nums[i++];
        } else {
            tmp[k++] = nums[j++];
        }
    }
    // Copy any remaining elements from either subarray to the temporary array
    while (i <= mid) {
        tmp[k++] = nums[i++];
    }
    while (j <= right) {
        tmp[k++] = nums[j++];
    }
    // Copy tmp back into the corresponding range of nums
    for (k = 0; k < tmpSize; ++k) {
        nums[left + k] = tmp[k];
    }
    // Free memory
    free(tmp);
}

/* Merge sort */
void mergeSort(int *nums, int left, int right) {
    // Base case
    if (left >= right)
        return; // Stop recursing when the subarray has length 1
    // Divide
    int mid = left + (right - left) / 2;    // Find the midpoint
    mergeSort(nums, left, mid);      // Recurse on the left subarray
    mergeSort(nums, mid + 1, right); // Recurse on the right subarray
    // Merge
    merge(nums, left, mid, right);
}
```

<details><summary>Python</summary>

```python
def merge(nums: list[int], left: int, mid: int, right: int):
    """Merge the left and right subarrays"""
    # The left subarray spans [left, mid] and the right spans [mid+1, right]
    # Create a temporary array tmp for the merged result
    tmp = [0] * (right - left + 1)
    # Initialize the starting indices of the left and right subarrays
    i, j, k = left, mid + 1, 0
    # While both subarrays have elements left, compare their front elements and copy the smaller one to the temporary array
    while i <= mid and j <= right:
        if nums[i] <= nums[j]:
            tmp[k] = nums[i]
            i += 1
        else:
            tmp[k] = nums[j]
            j += 1
        k += 1
    # Copy any remaining elements from either subarray to the temporary array
    while i <= mid:
        tmp[k] = nums[i]
        i += 1
        k += 1
    while j <= right:
        tmp[k] = nums[j]
        j += 1
        k += 1
    # Copy tmp back into the corresponding range of nums
    for k in range(0, len(tmp)):
        nums[left + k] = tmp[k]

def merge_sort(nums: list[int], left: int, right: int):
    """Merge sort"""
    # Base case
    if left >= right:
        return  # Stop recursing when the subarray has length 1
    # Divide
    mid = (left + right) // 2 # Find the midpoint
    merge_sort(nums, left, mid)  # Recurse on the left subarray
    merge_sort(nums, mid + 1, right)  # Recurse on the right subarray
    # Merge
    merge(nums, left, mid, right)
```

</details>

## Algorithm properties

- **Time complexity: $O(n \log n)$, nonadaptive**. Dividing the array produces a recursion tree of height $\log n$. Merging takes a total of $n$ operations per level, giving an overall time complexity of $O(n \log n)$.
- **Space complexity: $O(n)$, out-of-place**. The recursion depth is $\log n$, so the stack frames take $O(\log n)$ space. Merging requires an auxiliary array that uses $O(n)$ extra space.
- **Stable**. Merging preserves the relative order of equal elements.

## Sorting a linked list

Merge sort has a particular advantage over other algorithms when sorting a linked list: **it can sort the list in $O(1)$ extra space**.

- **Divide**. We can split the list iteratively, avoiding the stack frames that recursion would require.
- **Merge**. Inserting or removing nodes only requires changing references (pointers). We can therefore merge two short sorted lists into one longer sorted list without allocating another list.

The implementation details are more involved. Interested readers can explore them further.
