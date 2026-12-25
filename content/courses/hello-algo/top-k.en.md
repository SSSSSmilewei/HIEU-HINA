# The top-k problem

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

> **Question**
>
> Given an unsorted array `nums` of length $n$ and an integer $k$ with $0 \le k \le n$, return the $k$ largest elements of the array.

If $k = 0$, return an empty result. We begin with two straightforward solutions, then consider a more efficient approach using a heap.

## Method 1: repeated selection

Make $k$ passes over the array, as shown below. On successive passes, extract the elements with descending ranks $1$, $2$, $\dots$, $k$. This takes $O(nk)$ time.

This method is suitable only when $k \ll n$. As $k$ approaches $n$, the time complexity approaches $O(n^2)$, making the method very slow.

![Finding the k largest elements by repeated scans](/learn/hello-algo/img/en/heap-top-k-traversal.webp)

> **Tip**
>
> When $k = n$, the result is a fully sorted sequence. The algorithm is then equivalent to selection sort.

## Method 2: sorting

As the figure shows, we can sort the array `nums` and return the rightmost $k$ elements. This takes $O(n \log n)$ time.

This method does more work than necessary. We only need the $k$ largest elements and have no need to sort the rest.

![Finding the k largest elements by sorting](/learn/hello-algo/img/en/heap-top-k-sorting.webp)

## Method 3: using a heap

A heap can solve the top-k problem more efficiently, as shown in the figure below.

1. Initialize a min-heap, whose root holds its smallest element.
2. Push the first $k$ array elements onto the heap in order.
3. Starting with element number $k + 1$, compare each element with the root. If it is larger, pop the root and push the current element.
4. After the traversal, the heap contains the $k$ largest elements.

![Finding the k largest elements using a heap](/learn/hello-algo/img/en/heap-top-k-heap-step1.webp)

![top_k_heap_step2](/learn/hello-algo/img/en/heap-top-k-heap-step2.webp)

![top_k_heap_step3](/learn/hello-algo/img/en/heap-top-k-heap-step3.webp)

![top_k_heap_step4](/learn/hello-algo/img/en/heap-top-k-heap-step4.webp)

![top_k_heap_step5](/learn/hello-algo/img/en/heap-top-k-heap-step5.webp)

![top_k_heap_step6](/learn/hello-algo/img/en/heap-top-k-heap-step6.webp)

![top_k_heap_step7](/learn/hello-algo/img/en/heap-top-k-heap-step7.webp)

![top_k_heap_step8](/learn/hello-algo/img/en/heap-top-k-heap-step8.webp)

![top_k_heap_step9](/learn/hello-algo/img/en/heap-top-k-heap-step9.webp)

Here is the implementation:

```c
/* Push an element onto the heap */
void pushMinHeap(MaxHeap *maxHeap, int val) {
    // Negate the elements
    push(maxHeap, -val);
}

/* Pop an element from the heap */
int popMinHeap(MaxHeap *maxHeap) {
    // Negate the elements
    return -pop(maxHeap);
}

/* Peek at the root */
int peekMinHeap(MaxHeap *maxHeap) {
    // Negate the elements
    return -peek(maxHeap);
}

/* Retrieve the elements in the heap */
int *getMinHeap(MaxHeap *maxHeap) {
    // Negate each heap element and store it in the res array
    int *res = (int *)malloc(maxHeap->size * sizeof(int));
    for (int i = 0; i < maxHeap->size; i++) {
        res[i] = -maxHeap->data[i];
    }
    return res;
}

/* Find the k largest elements in an array using a heap */
int *topKHeap(int *nums, int sizeNums, int k) {
    if (k == 0)
        return NULL;
    // Initialize a min-heap
    // Negate all values so the max-heap acts as a min-heap
    MaxHeap *maxHeap = newMaxHeap(nums, 0);
    // Push the first k array elements onto the heap
    for (int i = 0; i < k; i++) {
        pushMinHeap(maxHeap, nums[i]);
    }
    // Starting with element k+1, keep the heap size at k
    for (int i = k; i < sizeNums; i++) {
        // If the current element exceeds the root, pop the root and push the current element
        if (nums[i] > peekMinHeap(maxHeap)) {
            popMinHeap(maxHeap);
            pushMinHeap(maxHeap, nums[i]);
        }
    }
    int *res = getMinHeap(maxHeap);
    // Free the memory
    delMaxHeap(maxHeap);
    return res;
}
```

<details><summary>Python</summary>

```python
def top_k_heap(nums: list[int], k: int) -> list[int]:
    """Find the k largest elements in the array using a heap"""
    # Initialize a min-heap
    heap = []
    if k == 0:
        return heap
    # Push the first k array elements onto the heap
    for i in range(k):
        heapq.heappush(heap, nums[i])
    # Starting with element k+1, keep the heap size at k
    for i in range(k, len(nums)):
        # If the current element exceeds the root, pop the root and push the current element
        if nums[i] > heap[0]:
            heapq.heappop(heap)
            heapq.heappush(heap, nums[i])
    return heap
```

</details>

For $k = 0$, we return an empty result in $O(1)$ time. For $k = 1$, finding the maximum takes $O(n)$ time. For $k \ge 2$, we scan all $n$ elements and keep at most $k$ of them in the heap. Each push or pop takes at most $O(\log k)$ time, so the total time complexity is $O(n \log k)$.

This method also works with a data stream. As new values arrive, we can keep updating the heap so that it always contains the $k$ largest elements seen so far.
