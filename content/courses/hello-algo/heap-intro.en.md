# Heap

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

![Heaps](/learn/hello-algo/img/en/chapter-heap.webp)

> Heaps are like mountain ranges, their peaks rising in tiers of different shapes.
>
> The summits stand at different heights, and the highest is always the first to catch the eye.

A <u>heap</u> is a complete binary tree that satisfies an ordering rule. The two main types are shown below.

- <u>Min-heap</u>: For every parent-child pair, the parent's value $\leq$ the child's value.
- <u>Max-heap</u>: For every parent-child pair, the parent's value $\geq$ the child's value.

![Min-heaps and max-heaps](/learn/hello-algo/img/en/heap-min-heap-and-max-heap.webp)

As a special case of a complete binary tree, a heap has the following properties.

- The bottom level fills from left to right. Every other level is full.
- The root of the tree is the top of the heap. The rightmost node on the bottom level is the last element of the heap.
- In a max-heap the root holds the maximum value, and in a min-heap it holds the minimum.

## Common heap operations

Many programming languages provide a <u>priority queue</u>, an abstract data structure that orders queue elements by priority.

**Heaps commonly implement priority queues. A max-heap acts as a priority queue whose elements are removed from largest to smallest**. From the user's perspective, we can treat a priority queue and a heap as equivalent here. This book uses the term “heap” for both.

The table below lists common heap operations. Method names depend on the programming language.

**Table: Efficiency of heap operations**

| Method name      | Description                                             | Time complexity  |
| ----------- | ------------------------------------------------ | ----------- |
| `push()`    | Push an element onto the heap                                         | $O(\log n)$ |
| `pop()`     | Pop the root                                     | $O(\log n)$ |
| `peek()`    | Access the root element (the maximum in a max-heap or the minimum in a min-heap) | $O(1)$      |
| `size()`    | Get the number of elements in the heap                                 | $O(1)$      |
| `isEmpty()` | Check whether the heap is empty                                   | $O(1)$      |

In practice, we can use the heap or priority queue class supplied by the programming language.

Much as a sort can be set to ascending or descending order, we can switch between a min-heap and a max-heap by setting a `flag` or changing the `Comparator`, as shown below.

```c
// C has no built-in Heap class
```

<details><summary>Python</summary>

```python
# Initialize a min-heap
min_heap, flag = [], 1
# Initialize a max-heap
max_heap, flag = [], -1

# The Python heapq module implements a min-heap by default
# Negate each element before pushing it to reverse the ordering and implement a max-heap
# In this example, flag = 1 selects a min-heap and flag = -1 selects a max-heap

# Push an element onto the heap
heapq.heappush(max_heap, flag * 1)
heapq.heappush(max_heap, flag * 3)
heapq.heappush(max_heap, flag * 2)
heapq.heappush(max_heap, flag * 5)
heapq.heappush(max_heap, flag * 4)

# Get the root element
peek: int = flag * max_heap[0]  # 5

# Pop the root
# The elements come off the heap in descending order
val = flag * heapq.heappop(max_heap)  # 5
val = flag * heapq.heappop(max_heap)  # 4
val = flag * heapq.heappop(max_heap)  # 3
val = flag * heapq.heappop(max_heap)  # 2
val = flag * heapq.heappop(max_heap)  # 1

# Get the heap size
size: int = len(max_heap)

# Check whether the heap is empty
is_empty: bool = not max_heap

# Build a heap from the input list
# The time complexity is O(n), rather than O(nlogn)
min_heap: list[int] = [1, 3, 2, 5, 4]
heapq.heapify(min_heap)
```

</details>

## Implementing a heap

We implement a max-heap below. To turn it into a min-heap, reverse all value comparisons, for example by replacing $\geq$ with $\leq$. Try implementing this version yourself.

### Heap storage and representation

As we saw in the chapter on binary trees, arrays are well suited to complete binary trees. A heap is a complete binary tree, **so we will store it in an array**.

In an array representation of a binary tree, each element holds a node value, and its index gives the node's position in the tree. **Index formulas take the place of node pointers**.

As the figure shows, for a node at index $i$, the left child is at $2i + 1$, the right child is at $2i + 2$, and the parent is at $(i - 1) / 2$ (using floor division). An out-of-bounds index indicates an empty position or a missing node.

![Heap representation and storage](/learn/hello-algo/img/en/heap-representation-of-heap.webp)

We can put the index formulas in functions for later use.

```c
/* Get the parent index */
int parent(MaxHeap *maxHeap, int i) {
    return (i - 1) / 2; // Round down
}
```

<details><summary>Python</summary>

```python
def parent(self, i: int) -> int:
    """Get the parent index"""
    return (i - 1) // 2  # Floor division
```

</details>

### Peek at the root

The root element of the heap is the root of the binary tree and the first element of the list.

```c
/* Peek at the root */
int peek(MaxHeap *maxHeap) {
    return maxHeap->data[0];
}
```

<details><summary>Python</summary>

```python
def peek(self) -> int:
    """Peek at the root"""
    return self.max_heap[0]
```

</details>

### Push an element onto the heap

To insert `val`, first append it to the end of the heap. Since `val` may be larger than other elements, the heap property may no longer hold. **We need to repair the nodes along the path from the inserted node to the root**. Restoring the heap property is called <u>heapifying</u>.

Starting at the inserted node, **sift up from the bottom**. As shown below, compare the inserted node with its parent. If the inserted node is larger, swap them. Repeat up the tree until there is no parent left to check or no swap is needed.

![Steps for pushing an element onto a heap](/learn/hello-algo/img/en/heap-heap-push-step1.webp)

![heap_push_step2](/learn/hello-algo/img/en/heap-heap-push-step2.webp)

![heap_push_step3](/learn/hello-algo/img/en/heap-heap-push-step3.webp)

![heap_push_step4](/learn/hello-algo/img/en/heap-heap-push-step4.webp)

![heap_push_step5](/learn/hello-algo/img/en/heap-heap-push-step5.webp)

![heap_push_step6](/learn/hello-algo/img/en/heap-heap-push-step6.webp)

![heap_push_step7](/learn/hello-algo/img/en/heap-heap-push-step7.webp)

![heap_push_step8](/learn/hello-algo/img/en/heap-heap-push-step8.webp)

![heap_push_step9](/learn/hello-algo/img/en/heap-heap-push-step9.webp)

With $n$ nodes, the tree has height $O(\log n)$. Sifting therefore takes at most $O(\log n)$ iterations, and **pushing an element onto a heap takes $O(\log n)$ time**. The code follows.

```c
/* Swap elements */
void swap(MaxHeap *maxHeap, int i, int j) {
    int temp = maxHeap->data[i];
    maxHeap->data[i] = maxHeap->data[j];
    maxHeap->data[j] = temp;
}

/* Sift up from node i */
void siftUp(MaxHeap *maxHeap, int i) {
    while (true) {
        // Get the parent of node i
        int p = parent(maxHeap, i);
        // Stop sifting at the root or when the node already satisfies the heap property
        if (p < 0 || maxHeap->data[i] <= maxHeap->data[p]) {
            break;
        }
        // Swap the two nodes
        swap(maxHeap, i, p);
        // Continue sifting up
        i = p;
    }
}
```

<details><summary>Python</summary>

```python
def swap(self, i: int, j: int):
    """Swap elements"""
    self.max_heap[i], self.max_heap[j] = self.max_heap[j], self.max_heap[i]

def sift_up(self, i: int):
    """Sift up from node i"""
    while True:
        # Get the parent of node i
        p = self.parent(i)
        # Stop sifting at the root or when the node already satisfies the heap property
        if p < 0 or self.max_heap[i] <= self.max_heap[p]:
            break
        # Swap the two nodes
        self.swap(i, p)
        # Continue sifting up
        i = p
```

</details>

### Pop the root

The heap root is the root of the binary tree and the first element of the list. Removing the first element directly would change every remaining node's index and make the heap hard to repair. To minimize index changes, use the following steps.

1. Swap the root with the last element (the rightmost leaf).
2. Remove the last element from the list. After the swap, this is the original root.
3. Starting at the root, **sift down toward the leaves**.

As the figure below shows, **sifting down moves in the opposite direction from sifting up**. Compare the root with its children and swap with the larger child if necessary. Repeat at the new position until there are no more children or no swap is needed.

![Steps for popping the root of a heap](/learn/hello-algo/img/en/heap-heap-pop-step1.webp)

![heap_pop_step2](/learn/hello-algo/img/en/heap-heap-pop-step2.webp)

![heap_pop_step3](/learn/hello-algo/img/en/heap-heap-pop-step3.webp)

![heap_pop_step4](/learn/hello-algo/img/en/heap-heap-pop-step4.webp)

![heap_pop_step5](/learn/hello-algo/img/en/heap-heap-pop-step5.webp)

![heap_pop_step6](/learn/hello-algo/img/en/heap-heap-pop-step6.webp)

![heap_pop_step7](/learn/hello-algo/img/en/heap-heap-pop-step7.webp)

![heap_pop_step8](/learn/hello-algo/img/en/heap-heap-pop-step8.webp)

![heap_pop_step9](/learn/hello-algo/img/en/heap-heap-pop-step9.webp)

![heap_pop_step10](/learn/hello-algo/img/en/heap-heap-pop-step10.webp)

As with insertion, popping the root takes $O(\log n)$ time. The code follows.

```c
/* Get the left child index */
int left(MaxHeap *maxHeap, int i) {
    return 2 * i + 1;
}

/* Get the right child index */
int right(MaxHeap *maxHeap, int i) {
    return 2 * i + 2;
}

/* Swap elements */
void swap(MaxHeap *maxHeap, int i, int j) {
    int temp = maxHeap->data[i];
    maxHeap->data[i] = maxHeap->data[j];
    maxHeap->data[j] = temp;
}

/* Get the heap size */
int size(MaxHeap *maxHeap) {
    return maxHeap->size;
}

/* Sift down from node i */
void siftDown(MaxHeap *maxHeap, int i) {
    while (true) {
        // Store the index of the largest of nodes i, l, and r in max
        int l = left(maxHeap, i);
        int r = right(maxHeap, i);
        int max = i;
        if (l < size(maxHeap) && maxHeap->data[l] > maxHeap->data[max]) {
            max = l;
        }
        if (r < size(maxHeap) && maxHeap->data[r] > maxHeap->data[max]) {
            max = r;
        }
        // Stop if i is already largest or both child indices l and r are out of bounds
        if (max == i) {
            break;
        }
        // Swap the two nodes
        swap(maxHeap, i, max);
        // Continue sifting down
        i = max;
    }
}
```

<details><summary>Python</summary>

```python
def left(self, i: int) -> int:
    """Get the left child index"""
    return 2 * i + 1

def right(self, i: int) -> int:
    """Get the right child index"""
    return 2 * i + 2

def swap(self, i: int, j: int):
    """Swap elements"""
    self.max_heap[i], self.max_heap[j] = self.max_heap[j], self.max_heap[i]

def size(self) -> int:
    """Get the heap size"""
    return len(self.max_heap)

def sift_down(self, i: int):
    """Sift down from node i"""
    while True:
        # Store the index of the largest of nodes i, l, and r in ma
        l, r, ma = self.left(i), self.right(i), i
        if l < self.size() and self.max_heap[l] > self.max_heap[ma]:
            ma = l
        if r < self.size() and self.max_heap[r] > self.max_heap[ma]:
            ma = r
        # Stop if i is already largest or both child indices l and r are out of bounds
        if ma == i:
            break
        # Swap the two nodes
        self.swap(i, ma)
        # Continue sifting down
        i = ma
```

</details>

## Common applications of heaps

- **Priority queues**: A heap is usually the first choice for implementing a priority queue. Enqueueing and dequeueing each take $O(\log n)$ time, and building the heap takes $O(n)$. All three operations are efficient.
- **Heapsort**: Given a collection of values, build a heap and repeatedly pop its root to obtain the values in sorted order. In practice, we usually use a more elegant implementation, described in the section on heapsort.
- **Finding the $k$ largest elements**: This classic algorithm problem also arises in practice, for example when selecting the ten most popular news stories for Weibo's trending list or the ten best-selling products.
