# Reconstructing a binary tree

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

> **Question**
>
> Given a binary tree’s preorder traversal `preorder` and inorder traversal `inorder`, reconstruct the tree and return its root. Assume all nodes have distinct values, as in the figure below.

![Example data for reconstructing a binary tree](/learn/hello-algo/img/en/divide-and-conquer-build-tree-example.webp)

### Does the problem suit divide and conquer?

Reconstructing a binary tree from `preorder` and `inorder` is a classic divide-and-conquer problem.

- **The problem can be divided**. Initialize the root and split the remaining work into two subproblems: building the left and right subtrees. Apply the same split recursively to each subtree until the subproblem is an empty subtree.
- **The subproblems are independent**. The left and right subtrees share no nodes. Building the left subtree requires only its segments of the inorder and preorder traversals. The same holds for the right subtree.
- **The subproblem solutions can be combined**. Once we have built the left and right subtrees, attach them to the root to obtain the solution to the original problem.

### Separating the subtrees

We know that divide and conquer applies, but **how can we identify the left and right subtrees in the preorder traversal `preorder` and inorder traversal `inorder`**?

By definition, both `preorder` and `inorder` consist of three parts.

- Preorder: `[ root | left subtree | right subtree ]`. For the tree above, this gives `[ 3 | 9 | 2 1 7 ]`.
- Inorder: `[ left subtree | root | right subtree ]`. For the tree above, this gives `[ 9 | 3 | 1 2 7 ]`.

Using the data above, follow the steps in the next figure to split the traversals.

1. The first element of the preorder traversal, 3, is the root value.
2. Find the index of root 3 in `inorder`. Use this index to split `inorder` into `[ 9 | 3 | 1 2 7 ]`.
3. The split in `inorder` tells us that the left subtree has one node and the right subtree has three. We can therefore split `preorder` into `[ 3 | 9 | 2 1 7 ]`.

![Separating subtrees in preorder and inorder traversals](/learn/hello-algo/img/en/divide-and-conquer-build-tree-preorder-inorder-division.webp)

### Representing subtree ranges with variables

The split gives us **the index ranges for the root and both subtrees in `preorder` and `inorder`**. A few index variables are enough to describe those ranges.

- Let $i$ be the index of the current tree’s root in `preorder`.
- Let $m$ be the index of the current tree’s root in `inorder`.
- Let $[l, r]$ be the index range of the current tree in `inorder`.

As the table shows, these variables identify the root’s index in `preorder` and each subtree’s index range in `inorder`.

**Table: Root and subtree indices in preorder and inorder traversals**

|        | Root index in `preorder` | Subtree index range in `inorder` |
| ------ | ---------------------------- | ----------------------------- |
| Current tree | $i$                          | $[l, r]$                      |
| Left subtree | $i + 1$                      | $[l, m-1]$                    |
| Right subtree | $i + 1 + (m - l)$            | $[m+1, r]$                    |

In the index for the root of the right subtree, $(m-l)$ is the number of nodes in the left subtree. The figure illustrates this offset.

![Index ranges for the root and its left and right subtrees](/learn/hello-algo/img/en/divide-and-conquer-build-tree-division-pointers.webp)

### Implementation

To look up $m$ efficiently, use a hash table `hmap` that maps each element of `inorder` to its index:

```c
/* Build a binary tree using divide and conquer */
TreeNode *dfs(int *preorder, int *inorderMap, int i, int l, int r, int size) {
    // Stop when the subtree interval is empty
    if (r - l < 0)
        return NULL;
    // Initialize the root
    TreeNode *root = (TreeNode *)malloc(sizeof(TreeNode));
    root->val = preorder[i];
    root->left = NULL;
    root->right = NULL;
    // Look up m to separate the left and right subtrees
    int m = inorderMap[preorder[i]];
    // Subproblem: build the left subtree
    root->left = dfs(preorder, inorderMap, i + 1, l, m - 1, size);
    // Subproblem: build the right subtree
    root->right = dfs(preorder, inorderMap, i + 1 + m - l, m + 1, r, size);
    // Return the root
    return root;
}

/* Build a binary tree */
TreeNode *buildTree(int *preorder, int preorderSize, int *inorder, int inorderSize) {
    // Map each inorder value to its index in a hash table
    int *inorderMap = (int *)malloc(sizeof(int) * MAX_SIZE);
    for (int i = 0; i < inorderSize; i++) {
        inorderMap[inorder[i]] = i;
    }
    TreeNode *root = dfs(preorder, inorderMap, 0, 0, inorderSize - 1, inorderSize);
    free(inorderMap);
    return root;
}
```

<details><summary>Python</summary>

```python
def dfs(
    preorder: list[int],
    inorder_map: dict[int, int],
    i: int,
    l: int,
    r: int,
) -> TreeNode | None:
    """Build a binary tree using divide and conquer"""
    # Stop when the subtree interval is empty
    if r - l < 0:
        return None
    # Initialize the root
    root = TreeNode(preorder[i])
    # Look up m to separate the left and right subtrees
    m = inorder_map[preorder[i]]
    # Subproblem: build the left subtree
    root.left = dfs(preorder, inorder_map, i + 1, l, m - 1)
    # Subproblem: build the right subtree
    root.right = dfs(preorder, inorder_map, i + 1 + m - l, m + 1, r)
    # Return the root
    return root

def build_tree(preorder: list[int], inorder: list[int]) -> TreeNode | None:
    """Build a binary tree"""
    # Map each inorder value to its index in a hash table
    inorder_map = {val: i for i, val in enumerate(inorder)}
    root = dfs(preorder, inorder_map, 0, 0, len(inorder) - 1)
    return root
```

</details>

The figure shows how recursion builds the binary tree. Each node is created as its call descends, and each edge (reference) is established as a call returns.

![Recursive construction of a binary tree](/learn/hello-algo/img/en/divide-and-conquer-built-tree-step1.webp)

![built_tree_step2](/learn/hello-algo/img/en/divide-and-conquer-built-tree-step2.webp)

![built_tree_step3](/learn/hello-algo/img/en/divide-and-conquer-built-tree-step3.webp)

![built_tree_step4](/learn/hello-algo/img/en/divide-and-conquer-built-tree-step4.webp)

![built_tree_step5](/learn/hello-algo/img/en/divide-and-conquer-built-tree-step5.webp)

![built_tree_step6](/learn/hello-algo/img/en/divide-and-conquer-built-tree-step6.webp)

![built_tree_step7](/learn/hello-algo/img/en/divide-and-conquer-built-tree-step7.webp)

![built_tree_step8](/learn/hello-algo/img/en/divide-and-conquer-built-tree-step8.webp)

![built_tree_step9](/learn/hello-algo/img/en/divide-and-conquer-built-tree-step9.webp)

The figure below shows how each recursive call splits the preorder traversal `preorder` and the inorder traversal `inorder`.

![How each recursive call splits its input](/learn/hello-algo/img/en/divide-and-conquer-built-tree-overall.webp)

Let $n$ be the number of nodes. Initializing one node in a call to `dfs()` takes $O(1)$ time. **The overall time complexity is therefore $O(n)$**.

The hash table maps values in `inorder` to indices and takes $O(n)$ space. In the worst case, the binary tree degenerates into a linked list. The recursion depth reaches $n$, requiring $O(n)$ space for stack frames. **The overall space complexity is therefore $O(n)$**.
