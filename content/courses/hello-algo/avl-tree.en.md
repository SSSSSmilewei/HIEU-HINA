# AVL trees *

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

As we saw in the section on binary search trees, repeated insertions and deletions can turn a binary search tree into a linked list. When that happens, the time complexity of each operation worsens from $O(\log n)$ to $O(n)$.

In the figure below, just two deletions turn the binary search tree into a linked list.

![An AVL tree degenerates after node deletions](/learn/hello-algo/img/en/tree-avltree-degradation-from-removing-node.webp)

Similarly, inserting two nodes into the perfect binary tree below makes it lean heavily to the left, worsening the time complexity of search.

![An AVL tree degenerates after node insertions](/learn/hello-algo/img/en/tree-avltree-degradation-from-inserting-node.webp)

In 1962, G. M. Adelson-Velsky and E. M. Landis introduced the <u>AVL tree</u> in their paper “An algorithm for the organization of information.” They described operations that prevent the tree from degenerating under repeated insertions and deletions, keeping its operations at $O(\log n)$ time. This makes AVL trees useful when data must be inserted, deleted, searched, and updated frequently.

## AVL tree terminology

An AVL tree is both a binary search tree and a balanced binary tree. It satisfies all the properties of both, making it a <u>balanced binary search tree</u>.

### Node height

AVL operations need the heights of nodes, so we add a `height` variable to the node class:

```c
/* AVL tree node structure */
typedef struct TreeNode {
    int val;
    int height;
    struct TreeNode *left;
    struct TreeNode *right;
} TreeNode;

/* Constructor */
TreeNode *newTreeNode(int val) {
    TreeNode *node;

    node = (TreeNode *)malloc(sizeof(TreeNode));
    node->val = val;
    node->height = 0;
    node->left = NULL;
    node->right = NULL;
    return node;
}
```

<details><summary>Python</summary>

```python
class TreeNode:
    """AVL tree node class"""
    def __init__(self, val: int):
        self.val: int = val                 # Node value
        self.height: int = 0                # Node height
        self.left: TreeNode | None = None   # Left child reference
        self.right: TreeNode | None = None  # Right child reference
```

</details>

A node's height is the distance to its farthest leaf, measured in edges. A leaf has height $0$, and a null node has height $-1$. We will define two helper functions, one to get a node's height and one to update it:

```c
/* Get the node height */
int height(TreeNode *node) {
    // A null node has height -1, and a leaf has height 0
    if (node != NULL) {
        return node->height;
    }
    return -1;
}

/* Update the node height */
void updateHeight(TreeNode *node) {
    int lh = height(node->left);
    int rh = height(node->right);
    // Node height is the height of the taller subtree plus 1
    if (lh > rh) {
        node->height = lh + 1;
    } else {
        node->height = rh + 1;
    }
}
```

<details><summary>Python</summary>

```python
def height(self, node: TreeNode | None) -> int:
    """Get the node height"""
    # A null node has height -1, and a leaf has height 0
    if node is not None:
        return node.height
    return -1

def update_height(self, node: TreeNode | None):
    """Update the node height"""
    # Node height is the height of the taller subtree plus 1
    node.height = max([self.height(node.left), self.height(node.right)]) + 1
```

</details>

### Node balance factor

A node's <u>balance factor</u> is the height of its left subtree minus the height of its right subtree. We define the balance factor of a null node to be $0$. For convenience, we put this calculation in a function too:

```c
/* Get the node height */
int height(TreeNode *node) {
    // A null node has height -1, and a leaf has height 0
    if (node != NULL) {
        return node->height;
    }
    return -1;
}

/* Get the balance factor */
int balanceFactor(TreeNode *node) {
    // A null node has a balance factor of 0
    if (node == NULL) {
        return 0;
    }
    // Balance factor = left subtree height - right subtree height
    return height(node->left) - height(node->right);
}
```

<details><summary>Python</summary>

```python
def height(self, node: TreeNode | None) -> int:
    """Get the node height"""
    # A null node has height -1, and a leaf has height 0
    if node is not None:
        return node.height
    return -1

def balance_factor(self, node: TreeNode | None) -> int:
    """Get the balance factor"""
    # A null node has a balance factor of 0
    if node is None:
        return 0
    # Balance factor = left subtree height - right subtree height
    return self.height(node.left) - self.height(node.right)
```

</details>

> **Tip**
>
> If $f$ denotes the balance factor, every node in an AVL tree satisfies $-1 \le f \le 1$.

## AVL tree rotations

The defining operation of an AVL tree is the rotation. It restores balance at a node without changing the inorder sequence of the tree. In other words, **rotation preserves the binary search tree property while bringing the tree back into balance**.

A node is unbalanced if the absolute value of its balance factor is $> 1$. Depending on the shape of the imbalance, we use one of four rotations: right, left, right-left, or left-right. Let's look at each in turn.

### Rotate right

In the figure below, each node's balance factor appears beneath it. Working from the bottom up, node 3 is the first unbalanced node. Focus on the subtree rooted there. Call that node `node` and its left child `child`, and perform a right rotation. The subtree regains balance and still satisfies the binary search tree property.

![Steps in a right rotation](/learn/hello-algo/img/en/tree-avltree-right-rotate-step1.webp)

![avltree_right_rotate_step2](/learn/hello-algo/img/en/tree-avltree-right-rotate-step2.webp)

![avltree_right_rotate_step3](/learn/hello-algo/img/en/tree-avltree-right-rotate-step3.webp)

![avltree_right_rotate_step4](/learn/hello-algo/img/en/tree-avltree-right-rotate-step4.webp)

As shown below, if `child` has a right child (called `grand_child`), the right rotation needs one more step: make `grand_child` the left child of `node`.

![Right rotation with grand_child](/learn/hello-algo/img/en/tree-avltree-right-rotate-with-grandchild.webp)

“Rotate right” describes what the movement looks like. To implement it, we update node pointers as follows:

```c
/* Right rotation */
TreeNode *rightRotate(TreeNode *node) {
    TreeNode *child, *grandChild;
    child = node->left;
    grandChild = child->right;
    // Rotate node to the right around child
    child->right = node;
    node->left = grandChild;
    // Update the node height
    updateHeight(node);
    updateHeight(child);
    // Return the root of the rotated subtree
    return child;
}
```

<details><summary>Python</summary>

```python
def right_rotate(self, node: TreeNode | None) -> TreeNode | None:
    """Right rotation"""
    child = node.left
    grand_child = child.right
    # Rotate node to the right around child
    child.right = node
    node.left = grand_child
    # Update the node height
    self.update_height(node)
    self.update_height(child)
    # Return the root of the rotated subtree
    return child
```

</details>

### Rotate left

The mirror image of the unbalanced tree above calls for a left rotation, as shown below.

![Left rotation](/learn/hello-algo/img/en/tree-avltree-left-rotate.webp)

Similarly, if `child` has a left child (called `grand_child`), the left rotation needs one more step: make `grand_child` the right child of `node`, as shown below.

![Left rotation with grand_child](/learn/hello-algo/img/en/tree-avltree-left-rotate-with-grandchild.webp)

**Right and left rotations are mirror images of each other, as are the imbalances they correct**. To obtain the code for a left rotation, replace each `left` in the right rotation code with `right` and each `right` with `left`:

```c
/* Left rotation */
TreeNode *leftRotate(TreeNode *node) {
    TreeNode *child, *grandChild;
    child = node->right;
    grandChild = child->left;
    // Rotate node to the left around child
    child->left = node;
    node->right = grandChild;
    // Update the node height
    updateHeight(node);
    updateHeight(child);
    // Return the root of the rotated subtree
    return child;
}
```

<details><summary>Python</summary>

```python
def left_rotate(self, node: TreeNode | None) -> TreeNode | None:
    """Left rotation"""
    child = node.right
    grand_child = child.left
    # Rotate node to the left around child
    child.left = node
    node.right = grand_child
    # Update the node height
    self.update_height(node)
    self.update_height(child)
    # Return the root of the rotated subtree
    return child
```

</details>

### Rotate left, then right

For unbalanced node 3 in the figure below, neither a single left rotation nor a single right rotation will balance the subtree. First rotate `child` to the left, then rotate `node` to the right.

![Left rotation followed by right rotation](/learn/hello-algo/img/en/tree-avltree-left-right-rotate.webp)

### Rotate right, then left

In the mirror image of the preceding case, shown below, first rotate `child` to the right, then rotate `node` to the left.

![Right rotation followed by left rotation](/learn/hello-algo/img/en/tree-avltree-right-left-rotate.webp)

### Choosing a rotation

The four imbalances below correspond to the examples above. From left to right, they require a right rotation, a left-right rotation, a right-left rotation, and a left rotation.

![Four rotation cases in an AVL tree](/learn/hello-algo/img/en/tree-avltree-rotation-cases.webp)

As the table shows, we can identify the case by checking the balance factor of the unbalanced node and the sign of the balance factor of its child on the taller side.

**Table: Conditions for choosing among the four rotations**

| Balance factor of the unbalanced node | Balance factor of the child | Rotation to use |
| ------------------ | ---------------- | ---------------- |
| $> 1$ (left-heavy tree)   | $\geq 0$         | Rotate right             |
| $> 1$ (left-heavy tree)   | $<0$             | Rotate left, then right     |
| $< -1$ (right-heavy tree)  | $\leq 0$         | Rotate left             |
| $< -1$ (right-heavy tree)  | $>0$             | Rotate right, then left     |

For convenience, we put the rotation logic in a function. **This function handles each kind of imbalance and restores balance at the affected node**. Here is the code:

```c
/* Rebalance the subtree by rotating it */
TreeNode *rotate(TreeNode *node) {
    // Get the balance factor of node
    int bf = balanceFactor(node);
    // Left-heavy tree
    if (bf > 1) {
        if (balanceFactor(node->left) >= 0) {
            // Rotate right
            return rightRotate(node);
        } else {
            // Rotate left, then right
            node->left = leftRotate(node->left);
            return rightRotate(node);
        }
    }
    // Right-heavy tree
    if (bf < -1) {
        if (balanceFactor(node->right) <= 0) {
            // Rotate left
            return leftRotate(node);
        } else {
            // Rotate right, then left
            node->right = rightRotate(node->right);
            return leftRotate(node);
        }
    }
    // The tree is balanced, so return without rotating
    return node;
}
```

<details><summary>Python</summary>

```python
def rotate(self, node: TreeNode | None) -> TreeNode | None:
    """Rebalance the subtree by rotating it"""
    # Get the balance factor of node
    balance_factor = self.balance_factor(node)
    # Left-heavy tree
    if balance_factor > 1:
        if self.balance_factor(node.left) >= 0:
            # Rotate right
            return self.right_rotate(node)
        else:
            # Rotate left, then right
            node.left = self.left_rotate(node.left)
            return self.right_rotate(node)
    # Right-heavy tree
    elif balance_factor < -1:
        if self.balance_factor(node.right) <= 0:
            # Rotate left
            return self.left_rotate(node)
        else:
            # Rotate right, then left
            node.right = self.right_rotate(node.right)
            return self.left_rotate(node)
    # The tree is balanced, so return without rotating
    return node
```

</details>

## Common AVL tree operations

### Insert a node

Inserting a node into an AVL tree works much like inserting one into a binary search tree. The difference is that after insertion, nodes along the path from the new node to the root may be unbalanced. **Starting at the new node, we work upward and apply rotations to rebalance every affected node**. Here is the code:

```c
/* Insert a node recursively (helper function) */
TreeNode *insertHelper(TreeNode *node, int val) {
    if (node == NULL) {
        return newTreeNode(val);
    }
    /* 1. Find the insertion position and insert the node */
    if (val < node->val) {
        node->left = insertHelper(node->left, val);
    } else if (val > node->val) {
        node->right = insertHelper(node->right, val);
    } else {
        // Return without inserting a duplicate
        return node;
    }
    // Update the node height
    updateHeight(node);
    /* 2. Rebalance the subtree by rotating it */
    node = rotate(node);
    // Return the root of the subtree
    return node;
}
```

<details><summary>Python</summary>

```python
def insert_helper(self, node: TreeNode | None, val: int) -> TreeNode:
    """Insert a node recursively (helper method)"""
    if node is None:
        return TreeNode(val)
    # 1. Find the insertion position and insert the node
    if val < node.val:
        node.left = self.insert_helper(node.left, val)
    elif val > node.val:
        node.right = self.insert_helper(node.right, val)
    else:
        # Return without inserting a duplicate
        return node
    # Update the node height
    self.update_height(node)
    # 2. Rebalance the subtree by rotating it
    return self.rotate(node)
```

</details>

### Delete a node

Similarly, we extend binary search tree deletion by applying rotations from the bottom up to rebalance every affected node. Here is the code:

```c
/* Delete a node recursively (helper function) */
TreeNode *removeHelper(TreeNode *node, int val) {
    TreeNode *child, *grandChild;
    if (node == NULL) {
        return NULL;
    }
    /* 1. Find the node and delete it */
    if (val < node->val) {
        node->left = removeHelper(node->left, val);
    } else if (val > node->val) {
        node->right = removeHelper(node->right, val);
    } else {
        if (node->left == NULL || node->right == NULL) {
            child = node->left;
            if (node->right != NULL) {
                child = node->right;
            }
            // No children: delete node and return
            if (child == NULL) {
                return NULL;
            } else {
                // One child: delete node
                node = child;
            }
        } else {
            // Two children: delete the inorder successor and use it to replace the current node
            TreeNode *temp = node->right;
            while (temp->left != NULL) {
                temp = temp->left;
            }
            int tempVal = temp->val;
            node->right = removeHelper(node->right, temp->val);
            node->val = tempVal;
        }
    }
    // Update the node height
    updateHeight(node);
    /* 2. Rebalance the subtree by rotating it */
    node = rotate(node);
    // Return the root of the subtree
    return node;
}
```

<details><summary>Python</summary>

```python
def remove_helper(self, node: TreeNode | None, val: int) -> TreeNode | None:
    """Delete a node recursively (helper method)"""
    if node is None:
        return None
    # 1. Find the node and delete it
    if val < node.val:
        node.left = self.remove_helper(node.left, val)
    elif val > node.val:
        node.right = self.remove_helper(node.right, val)
    else:
        if node.left is None or node.right is None:
            child = node.left or node.right
            # No children: delete node and return
            if child is None:
                return None
            # One child: delete node
            else:
                node = child
        else:
            # Two children: delete the inorder successor and use it to replace the current node
            temp = node.right
            while temp.left is not None:
                temp = temp.left
            node.right = self.remove_helper(node.right, temp.val)
            node.val = temp.val
    # Update the node height
    self.update_height(node)
    # 2. Rebalance the subtree by rotating it
    return self.rotate(node)
```

</details>

### Search for a node

Searching an AVL tree works exactly like searching a binary search tree.

## Typical applications of AVL trees

- Organizing and storing large amounts of data when searches are frequent and insertions and deletions are infrequent.
- Building database indexes.
- A red-black tree is another common balanced binary search tree. It has looser balance requirements than an AVL tree, needs fewer rotations for insertions and deletions, and on average performs those operations more efficiently.
