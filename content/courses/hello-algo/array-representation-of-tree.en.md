# Representing binary trees with arrays

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

In the linked representation of a binary tree, each `TreeNode` node is a unit of storage, and pointers connect the nodes. The previous section introduced basic binary tree operations using this representation.

Can we also represent a binary tree with an array? Yes.

## Representing a perfect binary tree

Start with a simple case: a perfect binary tree. If we store its nodes in an array in level order, each node has a unique array index.

Level order gives us a formula relating parent and child indices: **if a node has index $i$, its left child has index $2i + 1$ and its right child has index $2i + 2$**. The figure below shows how the indices correspond.

![Array representation of a perfect binary tree](/learn/hello-algo/img/en/tree-array-representation-binary-tree.webp)

**The index formulas play the same role as node references (pointers) in the linked representation**. Given any node in the array, we can use the formulas to access its left or right child.

## Representing an arbitrary binary tree

A perfect binary tree is a special case. In general, a binary tree may have many `None` entries at intermediate levels. A level-order traversal skips these `None` entries, so the sequence alone tells us neither how many `None` entries there are nor where they belong. **Several tree shapes can therefore produce the same level-order sequence**.

As the figure below shows, the array representation we used above breaks down for a tree that is not perfect.

![Different binary trees can have the same level-order sequence](/learn/hello-algo/img/en/tree-array-representation-without-empty.webp)

To solve this problem, **we can explicitly include every `None` in the level-order sequence**. As the figure below shows, the sequence then identifies the tree uniquely. Here is an example in code:

```c
/* Array representation of a binary tree */
// Use the largest int value to mark an empty slot, so node values must differ from INT_MAX
int tree[] = {1, 2, 3, 4, INT_MAX, 6, 7, 8, 9, INT_MAX, INT_MAX, 12, INT_MAX, INT_MAX, 15};
```

<details><summary>Python</summary>

```python
# Array representation of a binary tree
# Use None to represent an empty slot
tree = [1, 2, 3, 4, None, 6, 7, 8, 9, None, None, 12, None, None, 15]
```

</details>

![Array representation of an arbitrary binary tree](/learn/hello-algo/img/en/tree-array-representation-with-empty.webp)

**Complete binary trees are especially well suited to array representation**. Recall that in a complete binary tree, `None` entries occur only at the far right of the bottom level, **so all `None` entries come at the end of the level-order sequence**.

That means we can conveniently omit all `None` entries when storing a complete binary tree in an array. The figure below gives an example.

![Array representation of a complete binary tree](/learn/hello-algo/img/en/tree-array-representation-complete-binary-tree.webp)

The following code implements an array-based binary tree with these operations:

- Given a node, get its value, its left or right child, or its parent.
- Get the preorder, inorder, postorder, and level-order traversal sequences.

```c
/* Array-based binary tree structure */
typedef struct {
    int *tree;
    int size;
} ArrayBinaryTree;

/* Constructor */
ArrayBinaryTree *newArrayBinaryTree(int *arr, int arrSize) {
    ArrayBinaryTree *abt = (ArrayBinaryTree *)malloc(sizeof(ArrayBinaryTree));
    abt->tree = malloc(sizeof(int) * arrSize);
    memcpy(abt->tree, arr, sizeof(int) * arrSize);
    abt->size = arrSize;
    return abt;
}

/* Destructor */
void delArrayBinaryTree(ArrayBinaryTree *abt) {
    free(abt->tree);
    free(abt);
}

/* List capacity */
int size(ArrayBinaryTree *abt) {
    return abt->size;
}

/* Get the value of the node at index i */
int val(ArrayBinaryTree *abt, int i) {
    // If the index is out of bounds, return INT_MAX to indicate an empty slot
    if (i < 0 || i >= size(abt))
        return INT_MAX;
    return abt->tree[i];
}

/* Get the index of the left child of the node at index i */
int left(int i) {
    return 2 * i + 1;
}

/* Get the index of the right child of the node at index i */
int right(int i) {
    return 2 * i + 2;
}

/* Get the index of the parent of the node at index i */
int parent(int i) {
    return (i - 1) / 2;
}

/* Level-order traversal */
int *levelOrder(ArrayBinaryTree *abt, int *returnSize) {
    int *res = (int *)malloc(sizeof(int) * size(abt));
    int index = 0;
    // Iterate directly over the array
    for (int i = 0; i < size(abt); i++) {
        if (val(abt, i) != INT_MAX)
            res[index++] = val(abt, i);
    }
    *returnSize = index;
    return res;
}

/* Depth-first traversal */
void dfs(ArrayBinaryTree *abt, int i, char *order, int *res, int *index) {
    // Return if the slot is empty
    if (val(abt, i) == INT_MAX)
        return;
    // Preorder traversal
    if (strcmp(order, "pre") == 0)
        res[(*index)++] = val(abt, i);
    dfs(abt, left(i), order, res, index);
    // Inorder traversal
    if (strcmp(order, "in") == 0)
        res[(*index)++] = val(abt, i);
    dfs(abt, right(i), order, res, index);
    // Postorder traversal
    if (strcmp(order, "post") == 0)
        res[(*index)++] = val(abt, i);
}

/* Preorder traversal */
int *preOrder(ArrayBinaryTree *abt, int *returnSize) {
    int *res = (int *)malloc(sizeof(int) * size(abt));
    int index = 0;
    dfs(abt, 0, "pre", res, &index);
    *returnSize = index;
    return res;
}

/* Inorder traversal */
int *inOrder(ArrayBinaryTree *abt, int *returnSize) {
    int *res = (int *)malloc(sizeof(int) * size(abt));
    int index = 0;
    dfs(abt, 0, "in", res, &index);
    *returnSize = index;
    return res;
}

/* Postorder traversal */
int *postOrder(ArrayBinaryTree *abt, int *returnSize) {
    int *res = (int *)malloc(sizeof(int) * size(abt));
    int index = 0;
    dfs(abt, 0, "post", res, &index);
    *returnSize = index;
    return res;
}
```

<details><summary>Python</summary>

```python
class ArrayBinaryTree:
    """Array-based binary tree class"""

    def __init__(self, arr: list[int | None]):
        """Constructor"""
        self._tree = list(arr)

    def size(self):
        """List capacity"""
        return len(self._tree)

    def val(self, i: int) -> int | None:
        """Get the value of the node at index i"""
        # If the index is out of bounds, return None to indicate an empty slot
        if i < 0 or i >= self.size():
            return None
        return self._tree[i]

    def left(self, i: int) -> int | None:
        """Get the index of the left child of the node at index i"""
        return 2 * i + 1

    def right(self, i: int) -> int | None:
        """Get the index of the right child of the node at index i"""
        return 2 * i + 2

    def parent(self, i: int) -> int | None:
        """Get the index of the parent of the node at index i"""
        return (i - 1) // 2

    def level_order(self) -> list[int]:
        """Level-order traversal"""
        self.res = []
        # Iterate directly over the array
        for i in range(self.size()):
            if self.val(i) is not None:
                self.res.append(self.val(i))
        return self.res

    def dfs(self, i: int, order: str):
        """Depth-first traversal"""
        if self.val(i) is None:
            return
        # Preorder traversal
        if order == "pre":
            self.res.append(self.val(i))
        self.dfs(self.left(i), order)
        # Inorder traversal
        if order == "in":
            self.res.append(self.val(i))
        self.dfs(self.right(i), order)
        # Postorder traversal
        if order == "post":
            self.res.append(self.val(i))

    def pre_order(self) -> list[int]:
        """Preorder traversal"""
        self.res = []
        self.dfs(0, order="pre")
        return self.res

    def in_order(self) -> list[int]:
        """Inorder traversal"""
        self.res = []
        self.dfs(0, order="in")
        return self.res

    def post_order(self) -> list[int]:
        """Postorder traversal"""
        self.res = []
        self.dfs(0, order="post")
        return self.res
```

</details>

## Advantages and limitations

The array representation of a binary tree has several advantages.

- Arrays occupy contiguous memory. This makes them cache-friendly and allows fast access and traversal.
- There are no pointers to store, which saves space.
- Nodes support random access.

The array representation also has some limitations.

- Arrays need contiguous memory, which makes them unsuitable for very large trees.
- Adding and removing nodes requires array insertions and deletions, which are relatively inefficient.
- If a binary tree contains many `None` entries, only a small fraction of the array holds node data, so space utilization is low.
