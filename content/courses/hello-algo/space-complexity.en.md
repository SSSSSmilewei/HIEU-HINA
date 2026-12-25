# Space complexity

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

<u>Space complexity</u> describes how an algorithm's memory requirements grow with the amount of data. The idea is much like time complexity: replace “running time” with “memory used.”

## Space used by an algorithm

The memory an algorithm uses as it runs falls into three main categories.

- **Input space** stores the algorithm's input data.
- **Temporary space** holds variables, objects, function call contexts, and other data the algorithm uses while running.
- **Output space** stores the algorithm's output data.

We generally count temporary space and output space when analyzing space complexity.

Temporary space can be broken down further into three parts.

- **Temporary data** includes the constants, variables, objects, and other values used during execution.
- **Stack frame space** holds the context of function calls. Each call creates a frame at the top of the stack. The frame is released when the call returns.
- **Instruction space** holds compiled program instructions. In practice, we usually ignore it in our analysis.

When analyzing a program's space complexity, **we usually count temporary data, stack frames, and output data**, as the figure shows.

![Space used by an algorithm](/learn/hello-algo/img/en/computational-complexity-space-types.webp)

Here is the corresponding code:

```c
/* Function */
int func() {
    // Perform some operations...
    return 0;
}

int algorithm(int n) { // Input data
    const int a = 0;   // Temporary data (constant)
    int b = 0;         // Temporary data (variable)
    int c = func();    // Stack frame space (function call)
    return a + b + c;  // Output data
}
```

<details><summary>Python</summary>

```python
class Node:
    """Class"""
    def __init__(self, x: int):
        self.val: int = x              # Node value
        self.next: Node | None = None  # Reference to the next node

def function() -> int:
    """Function"""
    # Perform some operations...
    return 0

def algorithm(n) -> int:  # Input data
    A = 0                 # Temporary data (constant, usually named in uppercase)
    b = 0                 # Temporary data (variable)
    node = Node(0)        # Temporary data (object)
    c = function()        # Stack frame space (function call)
    return A + b + c      # Output data
```

</details>

## Estimating space complexity

We estimate space complexity much as we estimate time complexity. We count the amount of space used in place of the number of operations.

One difference is that **we usually focus only on worst-case space complexity**. Memory is a hard requirement: we must reserve enough of it for every possible input.

In the code below, “worst case” has two meanings.

1. **Consider the most demanding input**. When $n < 10$, the space complexity is $O(1)$. When $n > 10$, however, initializing the array `nums` takes $O(n)$ space, so the worst-case space complexity is $O(n)$.
2. **Consider peak memory use during execution**. For example, before the last line, the program uses $O(1)$ space. When it initializes the array `nums`, it uses $O(n)$ space. Its worst-case space complexity is therefore $O(n)$.

```c
void algorithm(int n) {
    int a = 0;               // O(1)
    int b[10000];            // O(1)
    if (n > 10) {
        int nums[n];         // O(n)
    }
}
```

<details><summary>Python</summary>

```python
def algorithm(n: int):
    a = 0               # O(1)
    b = [0] * 10000     # O(1)
    if n > 10:
        nums = [0] * n  # O(n)
```

</details>

**For recursive functions, remember to count stack frames**. Consider the following code:

```c
int func() {
    // Perform some operations
    return 0;
}
/* The loop uses O(1) space */
void loop(int n) {
    for (int i = 0; i < n; i++) {
        func();
    }
}
/* Recursion uses O(n) space */
void recur(int n) {
    if (n == 1) return;
    recur(n - 1);
}
```

<details><summary>Python</summary>

```python
def function() -> int:
    # Perform some operations
    return 0

def loop(n: int):
    """The loop uses O(1) space"""
    for _ in range(n):
        function()

def recur(n: int):
    """Recursion uses O(n) space"""
    if n == 1:
        return
    return recur(n - 1)
```

</details>

The functions `loop()` and `recur()` both take $O(n)$ time, but their space complexities differ.

- In its loop, `loop()` makes $n$ calls to `function()`. On each iteration, `function()` returns and releases its frame, so the space complexity remains $O(1)$.
- During execution of `recur()`, there are $n$ active calls to `recur()` at once, using $O(n)$ stack space.

## Common growth rates

For input size $n$, the following figure shows common space complexities in increasing order.

$$
\begin{aligned}
& O(1) < O(\log n) < O(n) < O(n^2) < O(2^n) \newline
& \text{constant} < \text{logarithmic} < \text{linear} < \text{quadratic} < \text{exponential}
\end{aligned}
$$

![Common space complexities](/learn/hello-algo/img/en/computational-complexity-space-complexity-common-types.webp)

### Constant space $O(1)$

Constant space is common when the number of constants, variables, and objects is independent of input size $n$.

Memory used to initialize a variable or call a function within an iteration is released by the next iteration in this example. Space does not accumulate, so the space complexity remains $O(1)$:

```c
/* Function */
int func() {
    // Perform some operations
    return 0;
}

/* Constant space */
void constant(int n) {
    // Constants, variables, and objects use O(1) space
    const int a = 0;
    int b = 0;
    int nums[1000];
    ListNode *node = newListNode(0);
    free(node);
    // Variables in the loop use O(1) space
    for (int i = 0; i < n; i++) {
        int c = 0;
    }
    // Function calls in the loop use O(1) space
    for (int i = 0; i < n; i++) {
        func();
    }
}
```

<details><summary>Python</summary>

```python
def function() -> int:
    """Function"""
    # Perform some operations
    return 0

def constant(n: int):
    """Constant space"""
    # Constants, variables, and objects use O(1) space
    a = 0
    nums = [0] * 10000
    node = ListNode(0)
    # Variables in the loop use O(1) space
    for _ in range(n):
        c = 0
    # Function calls in the loop use O(1) space
    for _ in range(n):
        function()
```

</details>

### Linear space $O(n)$

Linear space is common for arrays, linked lists, stacks, and queues whose element counts are proportional to $n$:

```c
/* Linear space */
void linear(int n) {
    // An array of length n uses O(n) space
    int *nums = malloc(sizeof(int) * n);
    free(nums);

    // A list of length n uses O(n) space
    ListNode **nodes = malloc(sizeof(ListNode *) * n);
    for (int i = 0; i < n; i++) {
        nodes[i] = newListNode(i);
    }
    // Free the memory
    for (int i = 0; i < n; i++) {
        free(nodes[i]);
    }
    free(nodes);

    // A hash table with n entries uses O(n) space
    HashTable *h = NULL;
    for (int i = 0; i < n; i++) {
        HashTable *tmp = malloc(sizeof(HashTable));
        tmp->key = i;
        tmp->val = i;
        HASH_ADD_INT(h, key, tmp);
    }

    // Free the memory
    HashTable *curr, *tmp;
    HASH_ITER(hh, h, curr, tmp) {
        HASH_DEL(h, curr);
        free(curr);
    }
}
```

<details><summary>Python</summary>

```python
def linear(n: int):
    """Linear space"""
    # A list of length n uses O(n) space
    nums = [0] * n
    # A hash table with n entries uses O(n) space
    hmap = dict[int, str]()
    for i in range(n):
        hmap[i] = str(i)
```

</details>

The figure shows a recursion depth of $n$. There are $n$ active calls to `linear_recur()` at once, using $O(n)$ stack space:

```c
/* Linear space (recursive) */
void linearRecur(int n) {
    printf("Recursive call: n = %d\r\n", n);
    if (n == 1)
        return;
    linearRecur(n - 1);
}
```

<details><summary>Python</summary>

```python
def linear_recur(n: int):
    """Linear space (recursive)"""
    print("Recursive call: n =", n)
    if n == 1:
        return
    linear_recur(n - 1)
```

</details>

![Linear space used by recursion](/learn/hello-algo/img/en/computational-complexity-space-complexity-recursive-linear.webp)

### Quadratic space $O(n^2)$

Quadratic space is common for matrices and graphs when the number of entries grows quadratically with $n$:

```c
/* Quadratic space */
void quadratic(int n) {
    // A two-dimensional list uses O(n^2) space
    int **numMatrix = malloc(sizeof(int *) * n);
    for (int i = 0; i < n; i++) {
        int *tmp = malloc(sizeof(int) * n);
        for (int j = 0; j < n; j++) {
            tmp[j] = 0;
        }
        numMatrix[i] = tmp;
    }

    // Free the memory
    for (int i = 0; i < n; i++) {
        free(numMatrix[i]);
    }
    free(numMatrix);
}
```

<details><summary>Python</summary>

```python
def quadratic(n: int):
    """Quadratic space"""
    # A two-dimensional list uses O(n^2) space
    num_matrix = [[0] * n for _ in range(n)]
```

</details>

In the figure below, the recursion has depth $n$. Each call initializes an array, with lengths $n$, $n-1$, $\dots$, $2$, and $1$, respectively. Their average length is approximately $n / 2$, so the total space used is $O(n^2)$:

```c
/* Quadratic space (recursive) */
int quadraticRecur(int n) {
    if (n <= 0)
        return 0;
    int *nums = malloc(sizeof(int) * n);
    printf("Recursive call: n = %d, length of nums = %d\r\n", n, n);
    int res = quadraticRecur(n - 1);
    free(nums);
    return res;
}
```

<details><summary>Python</summary>

```python
def quadratic_recur(n: int) -> int:
    """Quadratic space (recursive)"""
    if n <= 0:
        return 0
    # The successive lengths of nums are n, n-1, ..., 2, 1
    nums = [0] * n
    return quadratic_recur(n - 1)
```

</details>

![Quadratic space used by recursion](/learn/hello-algo/img/en/computational-complexity-space-complexity-recursive-quadratic.webp)

### Exponential space $O(2^n)$

Exponential space arises in binary trees. The perfect binary tree in the following figure has $n$ levels and $2^n - 1$ nodes, so it uses $O(2^n)$ space:

```c
/* Exponential space (build a perfect binary tree) */
TreeNode *buildTree(int n) {
    if (n == 0)
        return NULL;
    TreeNode *root = newTreeNode(0);
    root->left = buildTree(n - 1);
    root->right = buildTree(n - 1);
    return root;
}
```

<details><summary>Python</summary>

```python
def build_tree(n: int) -> TreeNode | None:
    """Exponential space (build a perfect binary tree)"""
    if n == 0:
        return None
    root = TreeNode(0)
    root.left = build_tree(n - 1)
    root.right = build_tree(n - 1)
    return root
```

</details>

![Exponential space used by a perfect binary tree](/learn/hello-algo/img/en/computational-complexity-space-complexity-exponential.webp)

### Logarithmic space $O(\log n)$

Logarithmic space is common in divide-and-conquer algorithms. For example, merge sort starts with an array of length $n$ and splits each array in half at its midpoint on each round of recursion. The resulting recursion tree has height $\log n$, so its call stack uses $O(\log n)$ space.

As another example, consider converting a number to a string. A positive integer $n$ has $\lfloor \log_{10} n \rfloor + 1$ digits. The corresponding string has length $\lfloor \log_{10} n \rfloor + 1$, so the space complexity is $O(\log_{10} n + 1) = O(\log n)$.

## Time–space trade-offs

Ideally, we would optimize both the time and space complexity of an algorithm. In practice, improving both at once is often difficult.

**Reducing time complexity often comes at the cost of higher space complexity, and vice versa**. Using more memory to make an algorithm faster is called trading space for time. The reverse is trading time for space.

The choice depends on which resource matters more. In most situations, time is more valuable, so trading space for time is more common. With very large data sets, however, keeping space complexity under control is also important.
