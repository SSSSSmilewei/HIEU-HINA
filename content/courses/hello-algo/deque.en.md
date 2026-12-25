# Deques

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

An ordinary queue allows removal only at the front and insertion only at the rear. A <u>double-ended queue (deque)</u> is more flexible: as shown below, it allows insertion and removal at either end.

![Deque operations](/learn/hello-algo/img/en/stack-and-queue-deque-operations.webp)

## Common deque operations

The table below lists common deque operations. The method names depend on the programming language.

**Table: Time complexity of deque operations**

| Method name         | Description             | Time complexity |
| -------------- | ---------------- | ---------- |
| `push_first()` | Add an element at the front | $O(1)$     |
| `push_last()`  | Add an element at the rear | $O(1)$     |
| `pop_first()`  | Remove the front element     | $O(1)$     |
| `pop_last()`   | Remove the rear element     | $O(1)$     |
| `peek_first()` | Access the front element     | $O(1)$     |
| `peek_last()`  | Access the rear element     | $O(1)$     |

As with an ordinary queue, you can use the deque class your programming language provides:

```c
// C has no built-in deque
```

<details><summary>Python</summary>

```python
from collections import deque

# Initialize the deque
deq: deque[int] = deque()

# Add elements to the deque
deq.append(2)  # Add at the rear
deq.append(5)
deq.append(4)
deq.appendleft(3)  # Add at the front
deq.appendleft(1)

# Peek at the front and rear elements
front: int = deq[0]  # Front element
rear: int = deq[-1]  # Rear element

# Remove elements from both ends
pop_front: int = deq.popleft()  # Remove and return the front element
pop_rear: int = deq.pop()  # Remove and return the rear element

# Get the deque size
size: int = len(deq)

# Check whether the deque is empty
is_empty: bool = len(deq) == 0
```

</details>

## Implementing a deque *

Like an ordinary queue, a deque can use either a linked list or an array as its underlying data structure.

### Doubly linked list implementation

In the previous section, we used a singly linked list for a queue because it makes it easy to remove the head node when dequeueing and to add a new node after the tail when enqueueing.

A deque supports enqueueing and dequeueing at both ends, so it also needs the mirror image of each queue operation. To support these operations, we use a doubly linked list.

As shown below, the head and tail of the doubly linked list serve as the front and rear of the deque. We implement insertion and removal at both ends.

![Enqueueing and dequeueing at either end of a linked list](/learn/hello-algo/img/en/stack-and-queue-linkedlist-deque-step1.webp)

![linkedlist_deque_push_last](/learn/hello-algo/img/en/stack-and-queue-linkedlist-deque-step2-push-last.webp)

![linkedlist_deque_push_first](/learn/hello-algo/img/en/stack-and-queue-linkedlist-deque-step3-push-first.webp)

![linkedlist_deque_pop_last](/learn/hello-algo/img/en/stack-and-queue-linkedlist-deque-step4-pop-last.webp)

![linkedlist_deque_pop_first](/learn/hello-algo/img/en/stack-and-queue-linkedlist-deque-step5-pop-first.webp)

The following code implements the deque:

```c
/* Doubly linked list node */
typedef struct DoublyListNode {
    int val;                     // Node value
    struct DoublyListNode *next; // Next node
    struct DoublyListNode *prev; // Previous node
} DoublyListNode;

/* Constructor */
DoublyListNode *newDoublyListNode(int num) {
    DoublyListNode *new = (DoublyListNode *)malloc(sizeof(DoublyListNode));
    new->val = num;
    new->next = NULL;
    new->prev = NULL;
    return new;
}

/* Destructor */
void delDoublyListNode(DoublyListNode *node) {
    free(node);
}

/* Deque backed by a doubly linked list */
typedef struct {
    DoublyListNode *front, *rear; // front points to the head node and rear to the tail node
    int queSize;                  // Deque size
} LinkedListDeque;

/* Constructor */
LinkedListDeque *newLinkedListDeque() {
    LinkedListDeque *deque = (LinkedListDeque *)malloc(sizeof(LinkedListDeque));
    deque->front = NULL;
    deque->rear = NULL;
    deque->queSize = 0;
    return deque;
}

/* Destructor */
void delLinkedListdeque(LinkedListDeque *deque) {
    // Free all the nodes
    for (int i = 0; i < deque->queSize && deque->front != NULL; i++) {
        DoublyListNode *tmp = deque->front;
        deque->front = deque->front->next;
        free(tmp);
    }
    // Free the deque structure
    free(deque);
}

/* Get the deque size */
int size(LinkedListDeque *deque) {
    return deque->queSize;
}

/* Check whether the deque is empty */
bool empty(LinkedListDeque *deque) {
    return (size(deque) == 0);
}

/* Enqueue an element */
void push(LinkedListDeque *deque, int num, bool isFront) {
    DoublyListNode *node = newDoublyListNode(num);
    // If the list is empty, point both front and rear at node
    if (empty(deque)) {
        deque->front = deque->rear = node;
    }
    // Add at the front
    else if (isFront) {
        // Link node at the head of the list
        deque->front->prev = node;
        node->next = deque->front;
        deque->front = node; // Update the head
    }
    // Add at the rear
    else {
        // Link node at the tail of the list
        deque->rear->next = node;
        node->prev = deque->rear;
        deque->rear = node;
    }
    deque->queSize++; // Update the deque size
}

/* Add an element at the front */
void pushFirst(LinkedListDeque *deque, int num) {
    push(deque, num, true);
}

/* Add an element at the rear */
void pushLast(LinkedListDeque *deque, int num) {
    push(deque, num, false);
}

/* Peek at the front element */
int peekFirst(LinkedListDeque *deque) {
    assert(size(deque) && deque->front);
    return deque->front->val;
}

/* Peek at the rear element */
int peekLast(LinkedListDeque *deque) {
    assert(size(deque) && deque->rear);
    return deque->rear->val;
}

/* Remove and return an element from either end of the deque */
int pop(LinkedListDeque *deque, bool isFront) {
    if (empty(deque))
        return -1;
    int val;
    // When the deque contains one element, the head and tail point to the same node
    if (deque->queSize == 1) {
        val = deque->front->val;
        delDoublyListNode(deque->front); // Both point to the same node, so free it only once
        deque->front = NULL;
        deque->rear = NULL;
    }
    // Remove from the front
    else if (isFront) {
        val = peekFirst(deque); // Save the head node's value
        DoublyListNode *fNext = deque->front->next;
        fNext->prev = NULL;
        deque->front->next = NULL;
        delDoublyListNode(deque->front);
        deque->front = fNext; // Update the head
    }
    // Remove from the rear
    else {
        val = peekLast(deque); // Save the tail node's value
        DoublyListNode *rPrev = deque->rear->prev;
        rPrev->next = NULL;
        deque->rear->prev = NULL;
        delDoublyListNode(deque->rear);
        deque->rear = rPrev; // Update the tail
    }
    deque->queSize--; // Update the deque size
    return val;
}

/* Remove and return the front element */
int popFirst(LinkedListDeque *deque) {
    return pop(deque, true);
}

/* Remove and return the rear element */
int popLast(LinkedListDeque *deque) {
    return pop(deque, false);
}

/* Print the deque */
void printLinkedListDeque(LinkedListDeque *deque) {
    int *arr = malloc(sizeof(int) * deque->queSize);
    // Copy the values from the linked list into an array
    int i;
    DoublyListNode *node;
    for (i = 0, node = deque->front; i < deque->queSize; i++) {
        arr[i] = node->val;
        node = node->next;
    }
    printArray(arr, deque->queSize);
    free(arr);
}
```

<details><summary>Python</summary>

```python
class LinkedListDeque:
    """Deque backed by a doubly linked list."""

    def __init__(self):
        """Initialize the deque."""
        self._front: ListNode | None = None  # Head node (_front)
        self._rear: ListNode | None = None  # Tail node (_rear)
        self._size: int = 0  # Deque size

    def size(self) -> int:
        """Get the deque size."""
        return self._size

    def is_empty(self) -> bool:
        """Check whether the deque is empty."""
        return self._size == 0

    def push(self, num: int, is_front: bool):
        """Add an element at either end."""
        node = ListNode(num)
        # If the list is empty, point both _front and _rear at node
        if self.is_empty():
            self._front = self._rear = node
        # Add at the front
        elif is_front:
            # Link node at the head of the list
            self._front.prev = node
            node.next = self._front
            self._front = node  # Update the head
        # Add at the rear
        else:
            # Link node at the tail of the list
            self._rear.next = node
            node.prev = self._rear
            self._rear = node  # Update the tail
        self._size += 1  # Update the deque size

    def push_first(self, num: int):
        """Add an element at the front."""
        self.push(num, True)

    def push_last(self, num: int):
        """Add an element at the rear."""
        self.push(num, False)

    def pop(self, is_front: bool) -> int:
        """Remove an element from either end."""
        if self.is_empty():
            raise IndexError("Deque is empty")
        # When the deque contains one element, the head and tail point to the same node
        if self._size == 1:
            val: int = self._front.val
            self._front = None
            self._rear = None
        # Remove from the front
        elif is_front:
            val: int = self._front.val  # Save the head node's value
            # Remove the head node
            fnext: ListNode | None = self._front.next
            fnext.prev = None
            self._front.next = None
            self._front = fnext  # Update the head
        # Remove from the rear
        else:
            val: int = self._rear.val  # Save the tail node's value
            # Remove the tail node
            rprev: ListNode | None = self._rear.prev
            rprev.next = None
            self._rear.prev = None
            self._rear = rprev  # Update the tail
        self._size -= 1  # Update the deque size
        return val

    def pop_first(self) -> int:
        """Remove and return the front element."""
        return self.pop(True)

    def pop_last(self) -> int:
        """Remove and return the rear element."""
        return self.pop(False)

    def peek_first(self) -> int:
        """Peek at the front element."""
        if self.is_empty():
            raise IndexError("Deque is empty")
        return self._front.val

    def peek_last(self) -> int:
        """Peek at the rear element."""
        if self.is_empty():
            raise IndexError("Deque is empty")
        return self._rear.val

    def to_array(self) -> list[int]:
        """Return a list for printing."""
        node = self._front
        res = [0] * self.size()
        for i in range(self.size()):
            res[i] = node.val
            node = node.next
        return res
```

</details>

### Array implementation

As with an array-based queue, we can use a circular array to implement a deque, as shown below.

![Enqueueing and dequeueing at either end of an array-based deque](/learn/hello-algo/img/en/stack-and-queue-array-deque-step1.webp)

![array_deque_push_last](/learn/hello-algo/img/en/stack-and-queue-array-deque-step2-push-last.webp)

![array_deque_push_first](/learn/hello-algo/img/en/stack-and-queue-array-deque-step3-push-first.webp)

![array_deque_pop_last](/learn/hello-algo/img/en/stack-and-queue-array-deque-step4-pop-last.webp)

![array_deque_pop_first](/learn/hello-algo/img/en/stack-and-queue-array-deque-step5-pop-first.webp)

Starting with the queue implementation, we need only add methods to enqueue at the front and dequeue from the rear:

```c
/* Deque backed by a circular array */
typedef struct {
    int *nums;       // Array that stores the deque elements
    int front;       // Index of the front element
    int queSize;     // Number of elements in the deque
    int queCapacity; // Deque capacity
} ArrayDeque;

/* Constructor */
ArrayDeque *newArrayDeque(int capacity) {
    ArrayDeque *deque = (ArrayDeque *)malloc(sizeof(ArrayDeque));
    // Initialize the array
    deque->queCapacity = capacity;
    deque->nums = (int *)malloc(sizeof(int) * deque->queCapacity);
    deque->front = deque->queSize = 0;
    return deque;
}

/* Destructor */
void delArrayDeque(ArrayDeque *deque) {
    free(deque->nums);
    free(deque);
}

/* Get the deque capacity */
int capacity(ArrayDeque *deque) {
    return deque->queCapacity;
}

/* Get the deque size */
int size(ArrayDeque *deque) {
    return deque->queSize;
}

/* Check whether the deque is empty */
bool empty(ArrayDeque *deque) {
    return deque->queSize == 0;
}

/* Compute the circular array index */
int dequeIndex(ArrayDeque *deque, int i) {
    // Use the remainder to wrap indices around the array
    // When i goes past the end, wrap it back to the start
    // When i goes before the start, wrap it around to the end
    return ((i + capacity(deque)) % capacity(deque));
}

/* Add an element at the front */
void pushFirst(ArrayDeque *deque, int num) {
    if (deque->queSize == capacity(deque)) {
        printf("Deque is full\r\n");
        return;
    }
    // Move the front index one slot to the left
    // Use the remainder to wrap front to the end if it goes before the start
    deque->front = dequeIndex(deque, deque->front - 1);
    // Add num at the front
    deque->nums[deque->front] = num;
    deque->queSize++;
}

/* Add an element at the rear */
void pushLast(ArrayDeque *deque, int num) {
    if (deque->queSize == capacity(deque)) {
        printf("Deque is full\r\n");
        return;
    }
    // Compute the index one slot past the rear element
    int rear = dequeIndex(deque, deque->front + deque->queSize);
    // Add num at the rear
    deque->nums[rear] = num;
    deque->queSize++;
}

/* Peek at the front element */
int peekFirst(ArrayDeque *deque) {
    // Cannot access an element in an empty deque
    assert(empty(deque) == 0);
    return deque->nums[deque->front];
}

/* Peek at the rear element */
int peekLast(ArrayDeque *deque) {
    // Cannot access an element in an empty deque
    assert(empty(deque) == 0);
    int last = dequeIndex(deque, deque->front + deque->queSize - 1);
    return deque->nums[last];
}

/* Remove and return the front element */
int popFirst(ArrayDeque *deque) {
    int num = peekFirst(deque);
    // Advance the front index by one
    deque->front = dequeIndex(deque, deque->front + 1);
    deque->queSize--;
    return num;
}

/* Remove and return the rear element */
int popLast(ArrayDeque *deque) {
    int num = peekLast(deque);
    deque->queSize--;
    return num;
}

/* Return an array for printing */
int *toArray(ArrayDeque *deque, int *queSize) {
    *queSize = deque->queSize;
    int *res = (int *)calloc(deque->queSize, sizeof(int));
    int j = deque->front;
    for (int i = 0; i < deque->queSize; i++) {
        res[i] = deque->nums[j % deque->queCapacity];
        j++;
    }
    return res;
}
```

<details><summary>Python</summary>

```python
class ArrayDeque:
    """Deque backed by a circular array."""

    def __init__(self, capacity: int):
        """Initialize the deque."""
        self._nums: list[int] = [0] * capacity
        self._front: int = 0
        self._size: int = 0

    def capacity(self) -> int:
        """Get the deque capacity."""
        return len(self._nums)

    def size(self) -> int:
        """Get the deque size."""
        return self._size

    def is_empty(self) -> bool:
        """Check whether the deque is empty."""
        return self._size == 0

    def index(self, i: int) -> int:
        """Compute the circular array index."""
        # Use the remainder to wrap indices around the array
        # When i goes past the end, wrap it back to the start
        # When i goes before the start, wrap it around to the end
        return (i + self.capacity()) % self.capacity()

    def push_first(self, num: int):
        """Add an element at the front."""
        if self._size == self.capacity():
            print("Deque is full")
            return
        # Move the front index one slot to the left
        # Use the remainder to wrap front to the end if it goes before the start
        self._front = self.index(self._front - 1)
        # Add num at the front
        self._nums[self._front] = num
        self._size += 1

    def push_last(self, num: int):
        """Add an element at the rear."""
        if self._size == self.capacity():
            print("Deque is full")
            return
        # Compute the index one slot past the rear element
        rear = self.index(self._front + self._size)
        # Add num at the rear
        self._nums[rear] = num
        self._size += 1

    def pop_first(self) -> int:
        """Remove and return the front element."""
        num = self.peek_first()
        # Advance the front index by one
        self._front = self.index(self._front + 1)
        self._size -= 1
        return num

    def pop_last(self) -> int:
        """Remove and return the rear element."""
        num = self.peek_last()
        self._size -= 1
        return num

    def peek_first(self) -> int:
        """Peek at the front element."""
        if self.is_empty():
            raise IndexError("Deque is empty")
        return self._nums[self._front]

    def peek_last(self) -> int:
        """Peek at the rear element."""
        if self.is_empty():
            raise IndexError("Deque is empty")
        # Compute the index of the rear element
        last = self.index(self._front + self._size - 1)
        return self._nums[last]

    def to_array(self) -> list[int]:
        """Return a list for printing."""
        # Copy only the elements currently in the deque
        res = []
        for i in range(self._size):
            res.append(self._nums[self.index(self._front + i)])
        return res
```

</details>

## Uses of deques

A deque supports the behavior of both a stack and a queue, so **it can serve all the same purposes while offering more flexibility**.

Software typically uses a stack for undo: the system uses `push` to add each change to the stack, then uses `pop` to undo it. Because system resources are limited, software often caps the number of undo steps it keeps, for example at $50$. When the stack grows beyond $50$ steps, the software needs to remove the oldest step from the bottom of the stack (the front of the queue). **A stack does not support this operation, so we need a deque in its place**. Undo still follows the last-in, first-out rule. The deque gives us the flexibility to handle the additional operation.
