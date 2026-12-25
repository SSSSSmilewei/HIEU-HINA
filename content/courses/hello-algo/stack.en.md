# Stacks

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

![Stacks and queues](/learn/hello-algo/img/en/chapter-stack-and-queue.webp)

> Picture cats piled on top of one another for a stack, and cats standing in line for a queue.
>
> A stack follows the last-in, first-out rule, and a queue follows the first-in, first-out rule.

A <u>stack</u> is a linear data structure that follows the last-in, first-out rule.

Imagine a stack of plates on a table. If you can move only one plate at a time, to reach the bottom plate you must first remove each plate above it in turn. Replace the plates with elements such as integers, characters, or objects, and you have a stack.

As shown below, the two ends are called the top and the bottom of the stack. Adding an element to the top is called pushing, and removing the top element is called popping.

![The last-in, first-out rule for stacks](/learn/hello-algo/img/en/stack-and-queue-stack-operations.webp)

## Common stack operations

The table below lists common stack operations. Method names depend on the programming language. Here we use the familiar names `push()`, `pop()`, and `peek()`.

**Table: Time complexity of stack operations**

| Method     | Description                   | Time complexity |
| -------- | ---------------------- | ---------- |
| `push()` | Push an element onto the top | $O(1)$     |
| `pop()`  | Pop the top element           | $O(1)$     |
| `peek()` | Access the top element           | $O(1)$     |

You can usually use the stack class your programming language provides. If the language has no dedicated stack class, you can use an array or a linked list as a stack and simply ignore operations that fall outside the stack interface.

```c
// C has no built-in stack
```

<details><summary>Python</summary>

```python
# Initialize the stack
# Python has no built-in stack class, so use a list as a stack
stack: list[int] = []

# Push elements onto the stack
stack.append(1)
stack.append(3)
stack.append(2)
stack.append(5)
stack.append(4)

# Peek at the top element
peek: int = stack[-1]

# Pop the top element
pop: int = stack.pop()

# Get the stack size
size: int = len(stack)

# Check whether the stack is empty
is_empty: bool = len(stack) == 0
```

</details>

## Implementing a stack

To see how a stack works, let’s implement a stack class ourselves.

The last-in, first-out rule allows us to add or remove elements only at the top. Arrays and linked lists allow insertion and removal at any position, so **we can think of a stack as a restricted array or linked list**. By hiding the operations a stack does not use, we can give the array or linked list the behavior of a stack.

### Linked list implementation

In a linked-list stack, we can use the head node as the top and the tail node as the bottom.

To push, insert the element at the head of the list, as shown below. This is called head insertion. To pop, simply remove the head node.

![Pushing and popping with a linked list](/learn/hello-algo/img/en/stack-and-queue-linkedlist-stack-step1.webp)

![linkedlist_stack_push](/learn/hello-algo/img/en/stack-and-queue-linkedlist-stack-step2-push.webp)

![linkedlist_stack_pop](/learn/hello-algo/img/en/stack-and-queue-linkedlist-stack-step3-pop.webp)

The following code implements a stack with a linked list:

```c
/* Stack backed by a linked list */
typedef struct {
    ListNode *top; // Use the head node as the top of the stack
    int size;      // Stack size
} LinkedListStack;

/* Constructor */
LinkedListStack *newLinkedListStack() {
    LinkedListStack *s = malloc(sizeof(LinkedListStack));
    s->top = NULL;
    s->size = 0;
    return s;
}

/* Destructor */
void delLinkedListStack(LinkedListStack *s) {
    while (s->top) {
        ListNode *n = s->top->next;
        free(s->top);
        s->top = n;
    }
    free(s);
}

/* Get the stack size */
int size(LinkedListStack *s) {
    return s->size;
}

/* Check whether the stack is empty */
bool isEmpty(LinkedListStack *s) {
    return size(s) == 0;
}

/* Push an element onto the stack */
void push(LinkedListStack *s, int num) {
    ListNode *node = (ListNode *)malloc(sizeof(ListNode));
    node->next = s->top; // Link the new node to the current top
    node->val = num;     // Set the value of the new node
    s->top = node;       // Update the top of the stack
    s->size++;           // Update the stack size
}

/* Peek at the top element */
int peek(LinkedListStack *s) {
    if (s->size == 0) {
        printf("Stack is empty\n");
        return INT_MAX;
    }
    return s->top->val;
}

/* Remove and return the top element */
int pop(LinkedListStack *s) {
    int val = peek(s);
    ListNode *tmp = s->top;
    s->top = s->top->next;
    // Free the allocated memory
    free(tmp);
    s->size--;
    return val;
}
```

<details><summary>Python</summary>

```python
class LinkedListStack:
    """Stack backed by a linked list."""

    def __init__(self):
        """Initialize the stack."""
        self._peek: ListNode | None = None
        self._size: int = 0

    def size(self) -> int:
        """Get the stack size."""
        return self._size

    def is_empty(self) -> bool:
        """Check whether the stack is empty."""
        return self._size == 0

    def push(self, val: int):
        """Push an element onto the stack."""
        node = ListNode(val)
        node.next = self._peek
        self._peek = node
        self._size += 1

    def pop(self) -> int:
        """Remove and return the top element."""
        num = self.peek()
        self._peek = self._peek.next
        self._size -= 1
        return num

    def peek(self) -> int:
        """Peek at the top element."""
        if self.is_empty():
            raise IndexError("Stack is empty")
        return self._peek.val

    def to_list(self) -> list[int]:
        """Convert to a list for printing."""
        arr = []
        node = self._peek
        while node:
            arr.append(node.val)
            node = node.next
        arr.reverse()
        return arr
```

</details>

### Array implementation

In an array-based stack, we can use the end of the array as the top. As shown below, a push adds an element at the end, and a pop removes the last element. Both take $O(1)$ time.

![Pushing and popping with an array](/learn/hello-algo/img/en/stack-and-queue-array-stack-step1.webp)

![array_stack_push](/learn/hello-algo/img/en/stack-and-queue-array-stack-step2-push.webp)

![array_stack_pop](/learn/hello-algo/img/en/stack-and-queue-array-stack-step3-pop.webp)

As more and more elements are pushed, the stack may outgrow its array. A dynamic array handles resizing for us, as in the following example:

```c
#define MAX_SIZE 5000

/* Array-backed stack */
typedef struct {
    int *data;
    int size;
} ArrayStack;

/* Constructor */
ArrayStack *newArrayStack() {
    ArrayStack *stack = malloc(sizeof(ArrayStack));
    // Allocate a large array up front to avoid resizing
    stack->data = malloc(sizeof(int) * MAX_SIZE);
    stack->size = 0;
    return stack;
}

/* Destructor */
void delArrayStack(ArrayStack *stack) {
    free(stack->data);
    free(stack);
}

/* Get the stack size */
int size(ArrayStack *stack) {
    return stack->size;
}

/* Check whether the stack is empty */
bool isEmpty(ArrayStack *stack) {
    return stack->size == 0;
}

/* Push an element onto the stack */
void push(ArrayStack *stack, int num) {
    if (stack->size == MAX_SIZE) {
        printf("Stack is full\n");
        return;
    }
    stack->data[stack->size] = num;
    stack->size++;
}

/* Peek at the top element */
int peek(ArrayStack *stack) {
    if (stack->size == 0) {
        printf("Stack is empty\n");
        return INT_MAX;
    }
    return stack->data[stack->size - 1];
}

/* Remove and return the top element */
int pop(ArrayStack *stack) {
    int val = peek(stack);
    stack->size--;
    return val;
}
```

<details><summary>Python</summary>

```python
class ArrayStack:
    """Array-backed stack."""

    def __init__(self):
        """Initialize the stack."""
        self._stack: list[int] = []

    def size(self) -> int:
        """Get the stack size."""
        return len(self._stack)

    def is_empty(self) -> bool:
        """Check whether the stack is empty."""
        return self.size() == 0

    def push(self, item: int):
        """Push an element onto the stack."""
        self._stack.append(item)

    def pop(self) -> int:
        """Remove and return the top element."""
        if self.is_empty():
            raise IndexError("Stack is empty")
        return self._stack.pop()

    def peek(self) -> int:
        """Peek at the top element."""
        if self.is_empty():
            raise IndexError("Stack is empty")
        return self._stack[-1]

    def to_list(self) -> list[int]:
        """Return the backing list for printing."""
        return self._stack
```

</details>

## Comparing the two implementations

**Supported operations**

Both implementations support every operation in the definition of a stack. An array also supports random access, but that falls outside the stack interface and is generally unused here.

**Time efficiency**

In an array-based stack, pushes and pops use preallocated, contiguous memory. This gives them good cache locality and makes them fast. However, pushing an element beyond the array’s capacity triggers a resize, so that particular push takes $O(n)$ time.

A linked list grows one node at a time and avoids the slowdown of resizing an array. However, a push needs to initialize a node object and update pointers, which makes it comparatively slow. If the element being pushed is already a node object, we can skip initialization and make the push faster.

For pushes and pops involving primitive types such as `int` or `double`, we can draw the following conclusions.

- An array-based stack slows down when it resizes, but resizing is infrequent, so its operations are faster on average.
- A linked-list stack offers more consistent operation times.

**Space efficiency**

When a list is initialized, the system allocates an initial capacity that may exceed what the list actually needs. Later, it typically grows by a fixed factor, for example by doubling, which can again leave capacity unused. As a result, **an array-based stack may waste some space**.

A linked list node, however, also needs to store a pointer, so **each node takes up more space than an array element**.

Which implementation uses less memory depends on the circumstances.

## Common uses of stacks

- **Back and forward in a browser, undo and redo in software**. Whenever you open a new page, the browser pushes the previous page onto a stack. Going back pops that page off the stack so you can return to it. In this approach, supporting both back and forward requires two stacks working together.
- **Program memory management**. Each time a function is called, the system pushes a stack frame that records the function’s context. In a recursive function, the system pushes a frame for each successive call and pops the frames as the calls return.
