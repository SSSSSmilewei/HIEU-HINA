# Queues

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

A <u>queue</u> is a linear data structure that follows the first-in, first-out rule. Picture a line of people: newcomers join at the back, and people leave one at a time from the front.

The two ends of a queue are called the front and the rear, as shown below. Adding an element at the rear is called enqueueing, and removing the element at the front is called dequeueing.

![The first-in, first-out rule for queues](/learn/hello-algo/img/en/stack-and-queue-queue-operations.webp)

## Common queue operations

The table below lists common queue operations. Method names vary across programming languages. Here we use the same names as for stacks.

**Table: Time complexity of queue operations**

| Method name   | Description                         | Time complexity |
| -------- | ---------------------------- | ---------- |
| `push()` | Enqueue an element by adding it at the rear | $O(1)$     |
| `pop()`  | Dequeue the front element                 | $O(1)$     |
| `peek()` | Access the front element                 | $O(1)$     |

You can use the queue class your programming language provides:

```c
// C has no built-in queue
```

<details><summary>Python</summary>

```python
from collections import deque

# Initialize the queue
# In Python, the double-ended queue class deque is commonly used as a FIFO queue
# queue.Queue() creates a dedicated queue, but it is less convenient here, so we do not recommend it
que: deque[int] = deque()

# Enqueue elements
que.append(1)
que.append(3)
que.append(2)
que.append(5)
que.append(4)

# Peek at the front element
front: int = que[0]

# Dequeue an element
pop: int = que.popleft()

# Get the queue size
size: int = len(que)

# Check whether the queue is empty
is_empty: bool = len(que) == 0
```

</details>

## Implementing a queue

A queue needs a data structure that lets us add elements at one end and remove them from the other. Both linked lists and arrays meet this requirement.

### Linked list implementation

As shown below, we can use the head of a linked list as the front of the queue and the tail as the rear. We add nodes only at the rear and remove them only from the front.

![Enqueueing and dequeueing with a linked list](/learn/hello-algo/img/en/stack-and-queue-linkedlist-queue-step1.webp)

![linkedlist_queue_push](/learn/hello-algo/img/en/stack-and-queue-linkedlist-queue-step2-push.webp)

![linkedlist_queue_pop](/learn/hello-algo/img/en/stack-and-queue-linkedlist-queue-step3-pop.webp)

The following code implements a queue with a linked list:

```c
/* Queue backed by a linked list */
typedef struct {
    ListNode *front, *rear;
    int queSize;
} LinkedListQueue;

/* Constructor */
LinkedListQueue *newLinkedListQueue() {
    LinkedListQueue *queue = (LinkedListQueue *)malloc(sizeof(LinkedListQueue));
    queue->front = NULL;
    queue->rear = NULL;
    queue->queSize = 0;
    return queue;
}

/* Destructor */
void delLinkedListQueue(LinkedListQueue *queue) {
    // Free all the nodes
    while (queue->front != NULL) {
        ListNode *tmp = queue->front;
        queue->front = queue->front->next;
        free(tmp);
    }
    // Free the queue structure
    free(queue);
}

/* Get the queue size */
int size(LinkedListQueue *queue) {
    return queue->queSize;
}

/* Check whether the queue is empty */
bool empty(LinkedListQueue *queue) {
    return (size(queue) == 0);
}

/* Enqueue an element */
void push(LinkedListQueue *queue, int num) {
    // Add node at the tail
    ListNode *node = newListNode(num);
    // If the queue is empty, point both the head and tail at the new node
    if (queue->front == NULL) {
        queue->front = node;
        queue->rear = node;
    }
    // If the queue has elements, link the new node after the tail
    else {
        queue->rear->next = node;
        queue->rear = node;
    }
    queue->queSize++;
}

/* Peek at the front element */
int peek(LinkedListQueue *queue) {
    assert(size(queue) && queue->front);
    return queue->front->val;
}

/* Remove and return the front element */
int pop(LinkedListQueue *queue) {
    int num = peek(queue);
    ListNode *tmp = queue->front;
    queue->front = queue->front->next;
    free(tmp);
    queue->queSize--;
    return num;
}

/* Print the queue */
void printLinkedListQueue(LinkedListQueue *queue) {
    int *arr = malloc(sizeof(int) * queue->queSize);
    // Copy the values from the linked list into an array
    int i;
    ListNode *node;
    for (i = 0, node = queue->front; i < queue->queSize; i++) {
        arr[i] = node->val;
        node = node->next;
    }
    printArray(arr, queue->queSize);
    free(arr);
}
```

<details><summary>Python</summary>

```python
class LinkedListQueue:
    """Queue backed by a linked list."""

    def __init__(self):
        """Initialize the queue."""
        self._front: ListNode | None = None  # Head node (_front)
        self._rear: ListNode | None = None  # Tail node (_rear)
        self._size: int = 0

    def size(self) -> int:
        """Get the queue size."""
        return self._size

    def is_empty(self) -> bool:
        """Check whether the queue is empty."""
        return self._size == 0

    def push(self, num: int):
        """Enqueue an element."""
        # Add a node containing num after the tail
        node = ListNode(num)
        # If the queue is empty, point both the head and tail at the new node
        if self._front is None:
            self._front = node
            self._rear = node
        # If the queue has elements, link the new node after the tail
        else:
            self._rear.next = node
            self._rear = node
        self._size += 1

    def pop(self) -> int:
        """Remove and return the front element."""
        num = self.peek()
        # Remove the head node
        self._front = self._front.next
        self._size -= 1
        return num

    def peek(self) -> int:
        """Peek at the front element."""
        if self.is_empty():
            raise IndexError("Queue is empty")
        return self._front.val

    def to_list(self) -> list[int]:
        """Convert to a list for printing."""
        queue = []
        temp = self._front
        while temp:
            queue.append(temp.val)
            temp = temp.next
        return queue
```

</details>

### Array implementation

Removing the first element of an array takes $O(n)$ time, which would make dequeueing inefficient. We can avoid this cost by changing how we keep track of the front.

Let `front` hold the index of the front element and `size` track the number of elements in the queue. With `rear = front + size`, the resulting index `rear` points one slot past the last element.

With this design, **the queue elements occupy the closed interval `[front, rear - 1]` in the array**. The figure below shows how the operations work.

- To enqueue, store the new element at index `rear` and increase `size` by 1.
- To dequeue, simply increase `front` by 1 and decrease `size` by 1.

Enqueueing and dequeueing each take a fixed number of steps without shifting any elements, so both run in $O(1)$ time.

![Enqueueing and dequeueing with an array](/learn/hello-algo/img/en/stack-and-queue-array-queue-step1.webp)

![array_queue_push](/learn/hello-algo/img/en/stack-and-queue-array-queue-step2-push.webp)

![array_queue_pop](/learn/hello-algo/img/en/stack-and-queue-array-queue-step3-pop.webp)

There is a catch. As we repeatedly enqueue and dequeue, `front` and `rear` move to the right. **Once they reach the end of the array, they can go no farther**. To solve this problem, we can treat the array as a circular array whose ends connect.

In a circular array, whenever `front` or `rear` goes past the end, it wraps around to the beginning and continues from there. The following code uses the remainder operation to implement this wraparound:

```c
/* Queue backed by a circular array */
typedef struct {
    int *nums;       // Array that stores the queue elements
    int front;       // Index of the front element
    int queSize;     // Number of elements currently in the queue
    int queCapacity; // Queue capacity
} ArrayQueue;

/* Constructor */
ArrayQueue *newArrayQueue(int capacity) {
    ArrayQueue *queue = (ArrayQueue *)malloc(sizeof(ArrayQueue));
    // Initialize the array
    queue->queCapacity = capacity;
    queue->nums = (int *)malloc(sizeof(int) * queue->queCapacity);
    queue->front = queue->queSize = 0;
    return queue;
}

/* Destructor */
void delArrayQueue(ArrayQueue *queue) {
    free(queue->nums);
    free(queue);
}

/* Get the queue capacity */
int capacity(ArrayQueue *queue) {
    return queue->queCapacity;
}

/* Get the queue size */
int size(ArrayQueue *queue) {
    return queue->queSize;
}

/* Check whether the queue is empty */
bool empty(ArrayQueue *queue) {
    return queue->queSize == 0;
}

/* Peek at the front element */
int peek(ArrayQueue *queue) {
    assert(size(queue) != 0);
    return queue->nums[queue->front];
}

/* Enqueue an element */
void push(ArrayQueue *queue, int num) {
    if (size(queue) == capacity(queue)) {
        printf("Queue is full\r\n");
        return;
    }
    // Compute the index one slot past the rear element
    // Use the remainder to wrap rear back to the start of the array
    int rear = (queue->front + queue->queSize) % queue->queCapacity;
    // Add num at the rear
    queue->nums[rear] = num;
    queue->queSize++;
}

/* Remove and return the front element */
int pop(ArrayQueue *queue) {
    int num = peek(queue);
    // Advance the front index by one, wrapping to the start if it passes the end
    queue->front = (queue->front + 1) % queue->queCapacity;
    queue->queSize--;
    return num;
}

/* Return an array for printing */
int *toArray(ArrayQueue *queue, int *queSize) {
    *queSize = queue->queSize;
    int *res = (int *)calloc(queue->queSize, sizeof(int));
    int j = queue->front;
    for (int i = 0; i < queue->queSize; i++) {
        res[i] = queue->nums[j % queue->queCapacity];
        j++;
    }
    return res;
}
```

<details><summary>Python</summary>

```python
class ArrayQueue:
    """Queue backed by a circular array."""

    def __init__(self, size: int):
        """Initialize the queue."""
        self._nums: list[int] = [0] * size  # Array that stores the queue elements
        self._front: int = 0  # Index of the front element
        self._size: int = 0  # Queue size

    def capacity(self) -> int:
        """Get the queue capacity."""
        return len(self._nums)

    def size(self) -> int:
        """Get the queue size."""
        return self._size

    def is_empty(self) -> bool:
        """Check whether the queue is empty."""
        return self._size == 0

    def push(self, num: int):
        """Enqueue an element."""
        if self._size == self.capacity():
            raise IndexError("Queue is full")
        # Compute the index one slot past the rear element
        # Use the remainder to wrap rear back to the start of the array
        rear: int = (self._front + self._size) % self.capacity()
        # Add num at the rear
        self._nums[rear] = num
        self._size += 1

    def pop(self) -> int:
        """Remove and return the front element."""
        num: int = self.peek()
        # Advance the front index by one, wrapping to the start if it passes the end
        self._front = (self._front + 1) % self.capacity()
        self._size -= 1
        return num

    def peek(self) -> int:
        """Peek at the front element."""
        if self.is_empty():
            raise IndexError("Queue is empty")
        return self._nums[self._front]

    def to_list(self) -> list[int]:
        """Return a list for printing."""
        res = [0] * self.size()
        j: int = self._front
        for i in range(self.size()):
            res[i] = self._nums[(j % self.capacity())]
            j += 1
        return res
```

</details>

This queue still has a fixed capacity. We can let it grow by replacing the underlying array with a dynamic array. If you’re interested, try implementing this yourself.

The trade-offs between these two implementations are the same as for stacks.

## Common uses of queues

- **Orders on Taobao**. When a shopper places an order, it joins a queue. The system then processes orders in the order they arrived. During the Singles’ Day shopping festival, huge numbers of orders arrive in a short time, making high concurrency a major challenge for engineers.
- **Tasks waiting their turn**. A queue keeps tasks in order wherever they need to be handled on a first-come, first-served basis. Examples include print jobs and orders waiting to be served at a restaurant.
