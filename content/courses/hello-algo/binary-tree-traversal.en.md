# Binary tree traversal

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

In its linked representation, a tree is built from nodes connected by pointers, much like a linked list. We follow those pointers to visit the nodes one by one. A tree is nonlinear, however, so traversing it is more involved than following a list and calls for a search algorithm.

Common ways to traverse a binary tree include level-order, preorder, inorder, and postorder traversal.

## Level-order traversal

As shown below, <u>level-order traversal</u> visits a binary tree one level at a time from top to bottom, moving from left to right within each level.

Level-order traversal is a <u>breadth-first traversal</u>, also called <u>breadth-first search (BFS)</u>. It expands outward one level at a time.

![Level-order traversal of a binary tree](/learn/hello-algo/img/en/tree-binary-tree-bfs.webp)

### Implementation

Breadth-first traversal usually uses a queue. Its first-in, first-out rule fits the level-by-level progression of the traversal. Here is an implementation:

```c
/* Level-order traversal */
int *levelOrder(TreeNode *root, int *size) {
    /* Auxiliary queue */
    int front, rear;
    int index, *arr;
    TreeNode *node;
    TreeNode **queue;

    /* Auxiliary queue */
    queue = (TreeNode **)malloc(sizeof(TreeNode *) * MAX_SIZE);
    // Queue pointers
    front = 0, rear = 0;
    // Enqueue the root
    queue[rear++] = root;
    // Initialize a list to store the traversal sequence
    /* Auxiliary array */
    arr = (int *)malloc(sizeof(int) * MAX_SIZE);
    // Array pointer
    index = 0;
    while (front < rear) {
        // Dequeue a node
        node = queue[front++];
        // Save the node value
        arr[index++] = node->val;
        if (node->left != NULL) {
            // Enqueue the left child
            queue[rear++] = node->left;
        }
        if (node->right != NULL) {
            // Enqueue the right child
            queue[rear++] = node->right;
        }
    }
    // Update the array length
    *size = index;
    arr = realloc(arr, sizeof(int) * (*size));

    // Free the auxiliary array
    free(queue);
    return arr;
}
```

<details><summary>Python</summary>

```python
def level_order(root: TreeNode | None) -> list[int]:
    """Level-order traversal"""
    # Initialize the queue with the root
    queue: deque[TreeNode] = deque()
    queue.append(root)
    # Initialize a list to store the traversal sequence
    res = []
    while queue:
        node: TreeNode = queue.popleft()  # Dequeue a node
        res.append(node.val)  # Save the node value
        if node.left is not None:
            queue.append(node.left)  # Enqueue the left child
        if node.right is not None:
            queue.append(node.right)  # Enqueue the right child
    return res
```

</details>

### Complexity analysis

- **Time complexity: $O(n)$**. Each node is visited once, taking $O(n)$ time, where $n$ is the number of nodes.
- **Space complexity: $O(n)$**. In the worst case, a perfect binary tree, the queue holds up to $(n + 1) / 2$ nodes at once just before the bottom level is visited, using $O(n)$ space.

## Preorder, inorder, and postorder traversal

Preorder, inorder, and postorder are all forms of <u>depth-first traversal</u>, also called <u>depth-first search (DFS)</u>. Each follows a branch to its end before backtracking to continue.

The figure below illustrates depth-first traversal of a binary tree. **Imagine walking around the entire outline of the tree**. You pass each node at three points, corresponding to preorder, inorder, and postorder.

![Preorder, inorder, and postorder traversal of a binary search tree](/learn/hello-algo/img/en/tree-binary-tree-dfs.webp)

### Implementation

Depth-first search is usually implemented recursively:

```c
/* Postorder traversal */
void postOrder(TreeNode *root, int *size) {
    if (root == NULL)
        return;
    // Visit order: left subtree -> right subtree -> root
    postOrder(root->left, size);
    postOrder(root->right, size);
    arr[(*size)++] = root->val;
}
```

<details><summary>Python</summary>

```python
def post_order(root: TreeNode | None):
    """Postorder traversal"""
    if root is None:
        return
    # Visit order: left subtree -> right subtree -> root
    post_order(root=root.left)
    post_order(root=root.right)
    res.append(root.val)
```

</details>

> **Tip**
>
> Depth-first search can also be implemented iteratively. You may wish to explore that approach on your own.

The figure below traces recursive preorder traversal of a binary tree. It shows two movements in opposite directions: making calls and returning from them.

1. A call starts a new invocation of the method, taking the program to the next node.
2. A return ends the function call, indicating that processing of the current node is complete.

![Recursion in preorder traversal](/learn/hello-algo/img/en/tree-preorder-step1.webp)

![preorder_step2](/learn/hello-algo/img/en/tree-preorder-step2.webp)

![preorder_step3](/learn/hello-algo/img/en/tree-preorder-step3.webp)

![preorder_step4](/learn/hello-algo/img/en/tree-preorder-step4.webp)

![preorder_step5](/learn/hello-algo/img/en/tree-preorder-step5.webp)

![preorder_step6](/learn/hello-algo/img/en/tree-preorder-step6.webp)

![preorder_step7](/learn/hello-algo/img/en/tree-preorder-step7.webp)

![preorder_step8](/learn/hello-algo/img/en/tree-preorder-step8.webp)

![preorder_step9](/learn/hello-algo/img/en/tree-preorder-step9.webp)

![preorder_step10](/learn/hello-algo/img/en/tree-preorder-step10.webp)

![preorder_step11](/learn/hello-algo/img/en/tree-preorder-step11.webp)

### Complexity analysis

- **Time complexity: $O(n)$**. Each node is visited once, taking $O(n)$ time.
- **Space complexity: $O(n)$**. In the worst case, the tree degenerates into a linked list. Recursion reaches depth $n$, and the system uses $O(n)$ space for stack frames.
