# Linked lists

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

Programs share memory, and in a complex system, free space may be scattered throughout it. An array needs contiguous storage, and a sufficiently large contiguous block may be unavailable for a very large array. This is where the flexibility of a linked list pays off.

A <u>linked list</u> is a linear data structure in which each element is a node object. References connect the nodes. A reference records the address of the next node, letting us reach it from the current one.

With this design, nodes can be scattered throughout memory. Their addresses do not need to be contiguous.

![A linked list and its memory layout](/learn/hello-algo/img/en/array-and-linkedlist-linkedlist-definition.webp)

As the figure shows, a linked list is made up of <u>node</u> objects. Each node contains two pieces of data: its value and a reference to the next node.

- The first node is called the head, and the last node is called the tail.
- The tail points to nothing, represented by `null` in Java, `nullptr` in C++, and `None` in Python.
- In languages that support pointers, such as C, C++, Go, and Rust, the links described above as references can be expressed as pointers.

As the following code shows, a `ListNode` node stores an extra reference (pointer) alongside its value. For the same amount of data, **a linked list therefore occupies more memory than an array**.

```c
/* Linked list node structure */
typedef struct ListNode {
    int val;               // Node value
    struct ListNode *next; // Pointer to the next node
} ListNode;

/* Constructor that initializes a new node */
ListNode *newListNode(int val) {
    ListNode *node;
    node = (ListNode *)malloc(sizeof(ListNode));
    node->val = val;
    node->next = NULL;
    return node;
}
```

<details><summary>Python</summary>

```python
class ListNode:
    """Linked list node class"""

    def __init__(self, val: int):
        self.val: int = val  # Node value
        self.next: ListNode | None = None  # Reference to the next node
```

</details>

## Common linked list operations

### Initializing a linked list

Building a linked list takes two steps. First initialize the individual nodes, then set up the references between them. Once the list is initialized, we can visit every node in order by starting at the head and following the `next` references.

```c
/* Initialize the linked list 1 -> 3 -> 2 -> 5 -> 4 */
// Initialize the nodes
ListNode *n0 = newListNode(1);
ListNode *n1 = newListNode(3);
ListNode *n2 = newListNode(2);
ListNode *n3 = newListNode(5);
ListNode *n4 = newListNode(4);
// Link the nodes together
n0->next = n1;
n1->next = n2;
n2->next = n3;
n3->next = n4;
```

<details><summary>Python</summary>

```python
# Initialize the linked list 1 -> 3 -> 2 -> 5 -> 4
# Initialize the nodes
n0 = ListNode(1)
n1 = ListNode(3)
n2 = ListNode(2)
n3 = ListNode(5)
n4 = ListNode(4)
# Link the nodes together
n0.next = n1
n1.next = n2
n2.next = n3
n3.next = n4
```

</details>

A single variable represents an entire array. For example, the array `nums` contains elements such as `nums[0]` and `nums[1]`. A linked list, however, consists of independent node objects. **We usually refer to the whole list by its head node**. For example, we can call the list in the preceding code the list `n0`.

### Inserting a node

Inserting a node into a linked list is straightforward. To insert a new node `P` between adjacent nodes `n0` and `n1` as shown below, **change just two node references (pointers)**. This takes $O(1)$ time.

In comparison, inserting an element into an array takes $O(n)$ time and is less efficient for large amounts of data.

![Inserting a node into a linked list](/learn/hello-algo/img/en/array-and-linkedlist-linkedlist-insert-node.webp)

```c
/* Insert node P after node n0 in the linked list */
void insert(ListNode *n0, ListNode *P) {
    ListNode *n1 = n0->next;
    P->next = n1;
    n0->next = P;
}
```

<details><summary>Python</summary>

```python
def insert(n0: ListNode, P: ListNode):
    """Insert node P after node n0 in the linked list"""
    n1 = n0.next
    P.next = n1
    n0.next = P
```

</details>

### Removing a node

Removing a node is straightforward as well. As the figure shows, **only one node reference (pointer) needs to change**.

After removal, node `P` still points to `n1`. However, traversing the list can no longer reach `P`, so `P` no longer belongs to the list.

![Removing a node from a linked list](/learn/hello-algo/img/en/array-and-linkedlist-linkedlist-remove-node.webp)

```c
/* Remove the node immediately after n0 in the linked list */
// Note: stdio.h already uses the name remove
void removeItem(ListNode *n0) {
    if (!n0->next)
        return;
    // n0 -> P -> n1
    ListNode *P = n0->next;
    ListNode *n1 = P->next;
    n0->next = n1;
    // Free memory
    free(P);
}
```

<details><summary>Python</summary>

```python
def remove(n0: ListNode):
    """Remove the node immediately after n0 in the linked list"""
    if not n0.next:
        return
    # n0 -> P -> n1
    P = n0.next
    n1 = P.next
    n0.next = n1
```

</details>

### Accessing a node

**Accessing a node by position in a linked list is relatively slow**. As we saw in the previous section, any array element can be accessed in $O(1)$ time. In a linked list, the program must start at the head and visit nodes one by one until it reaches the desired node. Reaching the $i$-th node thus takes $i - 1$ iterations, for a time complexity of $O(n)$.

```c
/* Access the linked list node at the specified index */
ListNode *access(ListNode *head, int index) {
    for (int i = 0; i < index; i++) {
        if (head == NULL)
            return NULL;
        head = head->next;
    }
    return head;
}
```

<details><summary>Python</summary>

```python
def access(head: ListNode, index: int) -> ListNode | None:
    """Access the linked list node at the specified index"""
    for _ in range(index):
        if not head:
            return None
        head = head.next
    return head
```

</details>

### Finding a node

Traverse the list to find a node whose value is `target` and report its index. This is another linear search. Here is the code:

```c
/* Find the first node with value target in the linked list */
int find(ListNode *head, int target) {
    int index = 0;
    while (head) {
        if (head->val == target)
            return index;
        head = head->next;
        index++;
    }
    return -1;
}
```

<details><summary>Python</summary>

```python
def find(head: ListNode, target: int) -> int:
    """Find the first node with value target in the linked list"""
    index = 0
    while head:
        if head.val == target:
            return index
        head = head.next
        index += 1
    return -1
```

</details>

## Arrays vs. linked lists

The table below compares the properties of arrays and linked lists and the efficiency of their operations. Their contrasting storage strategies lead to different strengths and weaknesses.

**Table: Comparing the efficiency of arrays and linked lists**

|          | Arrays                           | Linked lists           |
| -------- | ------------------------------ | -------------- |
| Storage layout | Contiguous memory                   | Noncontiguous memory   |
| Capacity growth | Fixed length                     | Can grow as needed     |
| Memory efficiency | Less memory per element, but unused slots can waste space | More memory per element |
| Accessing an element | $O(1)$                         | $O(n)$         |
| Adding an element | $O(n)$                         | $O(1)$         |
| Removing an element | $O(n)$                         | $O(1)$         |

## Common types of linked lists

The figure below shows three common types of linked lists.

- **Singly linked list.** This is the list introduced above. Each node contains a value and a reference to the next node. The first node is the head, and the last node is the tail. The tail points to `None`.
- **Circular linked list.** Point the tail of a singly linked list back to its head to form a circular linked list. Any node in the circle can serve as the head.
- **Doubly linked list.** Unlike a singly linked list, a doubly linked list records references in both directions. Each node holds a reference (pointer) to its successor (the next node) and to its predecessor (the previous node). This allows more flexible traversal in either direction, at the cost of additional memory.

```c
/* Doubly linked list node */
typedef struct DoublyListNode {
    int val;                     // Node value
    struct DoublyListNode *next; // Pointer to the next node
    struct DoublyListNode *prev; // Pointer to the previous node
} DoublyListNode;

/* Constructor */
DoublyListNode *newDoublyListNode(int num) {
    DoublyListNode *new = (DoublyListNode *)malloc(sizeof(DoublyListNode));
    new->val = num;
    new->next = NULL;
    new->prev = NULL;
    return new;
}
```

<details><summary>Python</summary>

```python
class ListNode:
    """Doubly linked list node"""

    def __init__(self, val: int):
        """Constructor"""
        self.val: int = val  # Node value
        self.next: ListNode | None = None  # Reference to the next node
        self.prev: ListNode | None = None  # Reference to the previous node
```

</details>

![Common types of linked lists](/learn/hello-algo/img/en/array-and-linkedlist-linkedlist-common-types.webp)

## Common uses of linked lists

Singly linked lists are often used to implement stacks, queues, hash tables, and graphs.

- **Stacks and queues.** Inserting and removing at the same end of a linked list gives last-in, first-out behavior, as in a stack. Inserting at one end and removing at the other gives first-in, first-out behavior, as in a queue.
- **Hash tables.** Separate chaining is a common way to resolve hash collisions. It stores all elements that collide in the same linked list.
- **Graphs.** An adjacency list is a common representation of a graph. Each vertex has an associated list whose elements represent the other vertices connected to it.

Doubly linked lists are useful when we need quick access to both the previous and the next element.

- **Advanced data structures.** In red-black trees and B-trees, for example, we need to access a node's parent. A node can store a reference back to its parent, much like a backward link in a doubly linked list.
- **Browser history.** When a user clicks Forward or Back, the browser needs to know which page comes next or came before in the browsing history. A doubly linked list makes these operations straightforward.
- **LRU cache eviction.** A least recently used (LRU) eviction algorithm needs to locate the least recently used data quickly and to add and remove nodes efficiently. A doubly linked list is well suited to these operations.

Circular linked lists are useful when operations repeat in cycles, as in operating system resource scheduling.

- **Round-robin scheduling.** In this common CPU scheduling algorithm, the operating system cycles through a set of processes. Each process gets a time slice. When it expires, the CPU switches to the next process. A circular linked list can implement this rotation.
- **Data buffers.** Some buffers use circular linked lists. For instance, an audio or video player might divide its data stream into buffer blocks and place them in a circular linked list for seamless playback.
