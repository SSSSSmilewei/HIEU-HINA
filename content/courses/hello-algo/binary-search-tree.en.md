# Binary search tree

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

As the figure below shows, a <u>binary search tree</u> satisfies the following conditions.

1. At the root, every value in the left subtree $<$ the root value $<$ every value in the right subtree.
2. The left and right subtrees of every node are themselves binary search trees, so they too satisfy condition `1.`.

![Binary search tree](/learn/hello-algo/img/en/tree-binary-search-tree.webp)

## Binary search tree operations

We implement the tree as a `BinarySearchTree` class with a member variable `root` that points to the root.

### Search for a node

Given a target value `num`, we can use the search tree property to find it. As shown below, start a node reference `cur` at the root `root` and repeatedly compare the current value `cur.val` with `num`.

- If `cur.val < num`, the target belongs in the right subtree of `cur`, so set `cur = cur.right`.
- If `cur.val > num`, the target belongs in the left subtree of `cur`, so set `cur = cur.left`.
- If `cur.val = num`, we have found the target. Exit the loop and return the node.

![Searching for a node in a binary search tree](/learn/hello-algo/img/en/tree-bst-search-step1.webp)

![bst_search_step2](/learn/hello-algo/img/en/tree-bst-search-step2.webp)

![bst_search_step3](/learn/hello-algo/img/en/tree-bst-search-step3.webp)

![bst_search_step4](/learn/hello-algo/img/en/tree-bst-search-step4.webp)

Searching a binary search tree uses the same principle as binary search: each round eliminates half the possibilities. The tree height bounds the number of iterations, and a balanced tree takes $O(\log n)$ time. Here is an implementation:

```c
/* Search for a node */
TreeNode *search(BinarySearchTree *bst, int num) {
    TreeNode *cur = bst->root;
    // Stop the search after passing a leaf
    while (cur != NULL) {
        if (cur->val < num) {
            // The target is in the right subtree of cur
            cur = cur->right;
        } else if (cur->val > num) {
            // The target is in the left subtree of cur
            cur = cur->left;
        } else {
            // The target was found, so exit the loop
            break;
        }
    }
    // Return the target node
    return cur;
}
```

<details><summary>Python</summary>

```python
def search(self, num: int) -> TreeNode | None:
    """Search for a node"""
    cur = self._root
    # Stop the search after passing a leaf
    while cur is not None:
        # The target is in the right subtree of cur
        if cur.val < num:
            cur = cur.right
        # The target is in the left subtree of cur
        elif cur.val > num:
            cur = cur.left
        # The target was found, so exit the loop
        else:
            break
    return cur
```

</details>

### Insert a node

To insert a value `num` while preserving the ordering “left subtree < root < right subtree,” follow the steps shown below.

1. **Find the insertion position**. As in a search, start at the root and compare each node's value with `num` to decide which way to go. Stop when you pass a leaf and reach `None`.
2. **Insert the node at that position**. Create a node with value `num` and put it in the position occupied by `None`.

![Inserting a node into a binary search tree](/learn/hello-algo/img/en/tree-bst-insert.webp)

Keep two points in mind when implementing insertion.

- Duplicate values would violate our definition of a binary search tree. If the value is already in the tree, return without inserting a node.
- Use `pre` to remember the node from the previous iteration. When you reach `None`, you will still have the parent reference you need to attach the new node.

```c
/* Insert a node */
void insert(BinarySearchTree *bst, int num) {
    // If the tree is empty, initialize the root
    if (bst->root == NULL) {
        bst->root = newTreeNode(num);
        return;
    }
    TreeNode *cur = bst->root, *pre = NULL;
    // Stop the search after passing a leaf
    while (cur != NULL) {
        // Return if a duplicate is found
        if (cur->val == num) {
            return;
        }
        pre = cur;
        if (cur->val < num) {
            // The insertion position is in the right subtree of cur
            cur = cur->right;
        } else {
            // The insertion position is in the left subtree of cur
            cur = cur->left;
        }
    }
    // Insert a node
    TreeNode *node = newTreeNode(num);
    if (pre->val < num) {
        pre->right = node;
    } else {
        pre->left = node;
    }
}
```

<details><summary>Python</summary>

```python
def insert(self, num: int):
    """Insert a node"""
    # If the tree is empty, initialize the root
    if self._root is None:
        self._root = TreeNode(num)
        return
    # Stop the search after passing a leaf
    cur, pre = self._root, None
    while cur is not None:
        # Return if a duplicate is found
        if cur.val == num:
            return
        pre = cur
        # The insertion position is in the right subtree of cur
        if cur.val < num:
            cur = cur.right
        # The insertion position is in the left subtree of cur
        else:
            cur = cur.left
    # Insert a node
    node = TreeNode(num)
    if pre.val < num:
        pre.right = node
    else:
        pre.left = node
```

</details>

Like search, insertion takes $O(\log n)$ time.

### Delete a node

First find the target in the binary tree, then delete it. As with insertion, deletion must preserve the ordering “left subtree < root < right subtree.” How we delete the target depends on whether it has zero, one, or two children.

As shown below, a node of degree $0$ is a leaf and can be deleted directly.

![Deleting a node of degree 0 from a binary search tree](/learn/hello-algo/img/en/tree-bst-remove-case1.webp)

As shown below, a node of degree $1$ can simply be replaced by its only child.

![Deleting a node of degree 1 from a binary search tree](/learn/hello-algo/img/en/tree-bst-remove-case2.webp)

We cannot simply remove a node of degree $2$. We need a replacement. To preserve the ordering “left subtree $<$ root $<$ right subtree,” **we can use either the smallest node in the right subtree or the largest node in the left subtree**.

Suppose we choose the smallest node in the right subtree, which comes next in inorder traversal. The figure below shows the deletion.

1. Find the node immediately after the target in the inorder sequence and call it `tmp`.
2. Use the value of `tmp` to overwrite the target's value, and recursively delete node `tmp` from the tree.

![Deleting a node of degree 2 from a binary search tree](/learn/hello-algo/img/en/tree-bst-remove-case3-step1.webp)

![bst_remove_case3_step2](/learn/hello-algo/img/en/tree-bst-remove-case3-step2.webp)

![bst_remove_case3_step3](/learn/hello-algo/img/en/tree-bst-remove-case3-step3.webp)

![bst_remove_case3_step4](/learn/hello-algo/img/en/tree-bst-remove-case3-step4.webp)

Deletion also takes $O(\log n)$ time. Finding the target takes $O(\log n)$ time, and finding its inorder successor takes $O(\log n)$ time. Here is an implementation:

```c
/* Delete a node */
// Including stdio.h prevents us from using the name remove here
void removeItem(BinarySearchTree *bst, int num) {
    // Return immediately if the tree is empty
    if (bst->root == NULL)
        return;
    TreeNode *cur = bst->root, *pre = NULL;
    // Stop the search after passing a leaf
    while (cur != NULL) {
        // The node to delete was found, so exit the loop
        if (cur->val == num)
            break;
        pre = cur;
        if (cur->val < num) {
            // The node to delete is in the right subtree of root
            cur = cur->right;
        } else {
            // The node to delete is in the left subtree of root
            cur = cur->left;
        }
    }
    // Return if the node to delete does not exist
    if (cur == NULL)
        return;
    // Check whether the node to delete has children
    if (cur->left == NULL || cur->right == NULL) {
        /* Number of children = 0 or 1 */
        // With no children, child = nullptr. With one child, child is that child.
        TreeNode *child = cur->left != NULL ? cur->left : cur->right;
        // Delete node cur
        if (pre == NULL) {
            bst->root = child;
        } else if (pre->left == cur) {
            pre->left = child;
        } else {
            pre->right = child;
        }
        // Free memory
        free(cur);
    } else {
        /* Number of children = 2 */
        // Get the inorder successor of cur
        TreeNode *tmp = cur->right;
        while (tmp->left != NULL) {
            tmp = tmp->left;
        }
        int tmpVal = tmp->val;
        // Recursively delete node tmp
        removeItem(bst, tmp->val);
        // Replace the value of cur with that of tmp
        cur->val = tmpVal;
    }
}
```

<details><summary>Python</summary>

```python
def remove(self, num: int):
    """Delete a node"""
    # Return immediately if the tree is empty
    if self._root is None:
        return
    # Stop the search after passing a leaf
    cur, pre = self._root, None
    while cur is not None:
        # The node to delete was found, so exit the loop
        if cur.val == num:
            break
        pre = cur
        # The node to delete is in the right subtree of cur
        if cur.val < num:
            cur = cur.right
        # The node to delete is in the left subtree of cur
        else:
            cur = cur.left
    # Return if the node to delete does not exist
    if cur is None:
        return

    # Number of children = 0 or 1
    if cur.left is None or cur.right is None:
        # With no children, child = null. With one child, child is that child.
        child = cur.left or cur.right
        # Delete node cur
        if cur != self._root:
            if pre.left == cur:
                pre.left = child
            else:
                pre.right = child
        else:
            # If deleting the root, assign a new root
            self._root = child
    # Number of children = 2
    else:
        # Get the inorder successor of cur
        tmp: TreeNode = cur.right
        while tmp.left is not None:
            tmp = tmp.left
        # Recursively delete node tmp
        self.remove(tmp.val)
        # Replace the value of cur with that of tmp
        cur.val = tmp.val
```

</details>

### Inorder traversal yields sorted values

As the figure below shows, inorder traversal visits a binary tree in the order “left $\rightarrow$ root $\rightarrow$ right,” while a binary search tree satisfies “left child $<$ root $<$ right child.”

An inorder traversal of a binary search tree therefore always visits the next smallest node. This gives us an important property: **the inorder sequence of a binary search tree is in ascending order**.

This property lets us obtain sorted data from a binary search tree in just $O(n)$ time, without a separate sorting step.

![Inorder sequence of a binary search tree](/learn/hello-algo/img/en/tree-bst-inorder-traversal.webp)

## Efficiency of binary search trees

Suppose we want to store a collection of values in either an array or a binary search tree. In the table below, the search tree operations all take logarithmic time, giving consistent, efficient performance. An array is more efficient only when additions are frequent and searches and deletions are infrequent.

**Table: Efficiency of arrays and search trees**

|          | Unsorted array | Binary search tree  |
| -------- | -------- | ----------- |
| Find an element | $O(n)$   | $O(\log n)$ |
| Insert an element | $O(1)$   | $O(\log n)$ |
| Delete an element | $O(n)$   | $O(\log n)$ |

Ideally, a binary search tree is balanced, so we can find any node within $\log n$ iterations.

Repeated insertions and deletions, however, can turn a binary search tree into a linked list, as shown below. The time complexity of its operations then worsens to $O(n)$.

![A binary search tree degenerates into a chain](/learn/hello-algo/img/en/tree-bst-degradation.webp)

## Common applications of binary search trees

- Multilevel indexes that support efficient searches, insertions, and deletions.
- The underlying data structure for certain search algorithms.
- Storing streaming data in sorted order.
