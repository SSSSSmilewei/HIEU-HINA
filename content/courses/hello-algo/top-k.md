# Top-k 问题

> 来源：《Hello 算法》，作者 靳宇栋（krahets）及开源社区，中文版原文，许可协议 CC BY-NC-SA 4.0（署名—非商业性使用—相同方式共享）。海纳协会只做了排版转换：代码保留 C 与 Python，图片转存站内。

> **想一想**
>
> 给定一个长度为 $n$ 的无序数组 `nums` 和整数 $k$（$0 \le k \le n$），请返回数组中最大的 $k$ 个元素。

当 $k = 0$ 时，直接返回空结果。对于该问题，我们先介绍两种思路比较直接的解法，再介绍效率更高的堆解法。

## 方法一：遍历选择

我们可以进行下图所示的 $k$ 轮遍历，分别在每轮中提取第 $1$、$2$、$\dots$、$k$ 大的元素，时间复杂度为 $O(nk)$ 。

此方法只适用于 $k \ll n$ 的情况，因为当 $k$ 与 $n$ 比较接近时，其时间复杂度趋向于 $O(n^2)$ ，非常耗时。

![遍历寻找最大的 k 个元素](/learn/hello-algo/img/heap-top-k-traversal.webp)

> **提示**
>
> 当 $k = n$ 时，我们可以得到完整的有序序列，此时等价于“选择排序”算法。

## 方法二：排序

如下图所示，我们可以先对数组 `nums` 进行排序，再返回最右边的 $k$ 个元素，时间复杂度为 $O(n \log n)$ 。

显然，该方法“超额”完成任务了，因为我们只需找出最大的 $k$ 个元素即可，而不需要排序其他元素。

![排序寻找最大的 k 个元素](/learn/hello-algo/img/heap-top-k-sorting.webp)

## 方法三：堆

我们可以基于堆更加高效地解决 Top-k 问题，流程如下图所示。

1. 初始化一个小顶堆，其堆顶元素最小。
2. 先将数组的前 $k$ 个元素依次入堆。
3. 从第 $k + 1$ 个元素开始，若当前元素大于堆顶元素，则将堆顶元素出堆，并将当前元素入堆。
4. 遍历完成后，堆中保存的就是最大的 $k$ 个元素。

![基于堆寻找最大的 k 个元素](/learn/hello-algo/img/heap-top-k-heap-step1.webp)

![top_k_heap_step2](/learn/hello-algo/img/heap-top-k-heap-step2.webp)

![top_k_heap_step3](/learn/hello-algo/img/heap-top-k-heap-step3.webp)

![top_k_heap_step4](/learn/hello-algo/img/heap-top-k-heap-step4.webp)

![top_k_heap_step5](/learn/hello-algo/img/heap-top-k-heap-step5.webp)

![top_k_heap_step6](/learn/hello-algo/img/heap-top-k-heap-step6.webp)

![top_k_heap_step7](/learn/hello-algo/img/heap-top-k-heap-step7.webp)

![top_k_heap_step8](/learn/hello-algo/img/heap-top-k-heap-step8.webp)

![top_k_heap_step9](/learn/hello-algo/img/heap-top-k-heap-step9.webp)

示例代码如下：

```c
/* 元素入堆 */
void pushMinHeap(MaxHeap *maxHeap, int val) {
    // 元素取反
    push(maxHeap, -val);
}

/* 元素出堆 */
int popMinHeap(MaxHeap *maxHeap) {
    // 元素取反
    return -pop(maxHeap);
}

/* 访问堆顶元素 */
int peekMinHeap(MaxHeap *maxHeap) {
    // 元素取反
    return -peek(maxHeap);
}

/* 取出堆中元素 */
int *getMinHeap(MaxHeap *maxHeap) {
    // 将堆中所有元素取反并存入 res 数组
    int *res = (int *)malloc(maxHeap->size * sizeof(int));
    for (int i = 0; i < maxHeap->size; i++) {
        res[i] = -maxHeap->data[i];
    }
    return res;
}

/* 基于堆查找数组中最大的 k 个元素的函数 */
int *topKHeap(int *nums, int sizeNums, int k) {
    if (k == 0)
        return NULL;
    // 初始化小顶堆
    // 请注意：我们将堆中所有元素取反，从而用大顶堆来模拟小顶堆
    MaxHeap *maxHeap = newMaxHeap(nums, 0);
    // 将数组的前 k 个元素入堆
    for (int i = 0; i < k; i++) {
        pushMinHeap(maxHeap, nums[i]);
    }
    // 从第 k+1 个元素开始，保持堆的长度为 k
    for (int i = k; i < sizeNums; i++) {
        // 若当前元素大于堆顶元素，则将堆顶元素出堆、当前元素入堆
        if (nums[i] > peekMinHeap(maxHeap)) {
            popMinHeap(maxHeap);
            pushMinHeap(maxHeap, nums[i]);
        }
    }
    int *res = getMinHeap(maxHeap);
    // 释放内存
    delMaxHeap(maxHeap);
    return res;
}
```

<details><summary>Python</summary>

```python
def top_k_heap(nums: list[int], k: int) -> list[int]:
    """基于堆查找数组中最大的 k 个元素"""
    # 初始化小顶堆
    heap = []
    if k == 0:
        return heap
    # 将数组的前 k 个元素入堆
    for i in range(k):
        heapq.heappush(heap, nums[i])
    # 从第 k+1 个元素开始，保持堆的长度为 k
    for i in range(k, len(nums)):
        # 若当前元素大于堆顶元素，则将堆顶元素出堆、当前元素入堆
        if nums[i] > heap[0]:
            heapq.heappop(heap)
            heapq.heappush(heap, nums[i])
    return heap
```

</details>

当 $k = 0$ 时，直接返回空结果，耗时 $O(1)$ 。当 $k = 1$ 时，只需找出最大值，耗时 $O(n)$ 。当 $k \ge 2$ 时，遍历 $n$ 个元素，堆中最多有 $k$ 个元素，每次入堆或出堆最多耗时 $O(\log k)$ ，因此总时间复杂度为 $O(n \log k)$ 。

另外，该方法适用于动态数据流的使用场景。在不断加入数据时，我们可以持续维护堆内的元素，从而实现最大的 $k$ 个元素的动态更新。
