# Discussion 8: BSTs, 2-3 Trees, LLRBs

> This page is the original English text of the official CS 61B Spring 2026 Discussion 8 worksheet "BSTs, 2-3 Trees, LLRBs" and its official solutions (the two PDFs linked from this course item), provided by the HIANA platform for bilingual reading. Code is kept verbatim.

## Problem 1: Binary Search Trees

### (a)

We implement a binary search tree with the following methods:

```java
// Inserts an item into the binary search tree.
public void insert(T item) {
    // Implementation has been omitted
}

// Deletes an item from the binary search tree.
public void delete(T item) {
    // Implementation has been omitted
}
```

Draw the binary search tree that results from the following operations. Assume we start from an empty tree.

```text
insert(5)
insert(7)
insert(10)
insert(6)
insert(3)
insert(1)
insert(4)
delete(10)
delete(7)
```

### (b)

Given the following binary search tree:

```text
             17
            /  \
          13    18
         /  \
        9    14
       / \
      7   10
```

Suppose we delete the root node. Which node(s) can we replace 17 with as the new root node?

### (c)

Suppose we create a BST by inserting the nodes V0, V1, …, Vn, where Vi is strictly smaller than Vi+1, in order. That is, we first insert V0, then V1, and so on. What is the runtime to find an element in this BST in the worst case, where N is the number of nodes?

## Problem 2: 2-3 Trees and LLRBs

### (a)

Draw what the following 2-3 tree would look like after inserting 18, 38, 12, 13, and 20.

```text
                  8
        4|6               14
   3    5    7       10      15
```

### (b)

Now, convert the resulting 2-3 tree to a left-leaning red-black tree.

### (c)

Suppose we create a 2-3 tree by inserting the nodes V0, V1, …, Vn, where Vi is strictly smaller than Vi+1, in order. That is, we first insert V0, then V1, and so on. What is the runtime to find an element in this 2-3 tree in the worst case, where N is the number of nodes?

### (d)

Now, insert 9 into the LLRB Tree below. Describe where you would insert this node, and what balancing operations (rotateLeft, rotateRight, colorSwap) you'd take to balance the tree after insertion. Assume that in the given LLRB, dotted links between nodes are red and solid links between nodes are black.

```text
            7
           / \
          3   10
         / \    \
        1   5    8
(red links: 7-3, 10-8; all other links black)
```

> **Translator's note**: in the original PDF, red links are drawn with dotted strokes. Since text extraction cannot preserve line styles, the red links are listed at the bottom of each LLRB diagram in this page.

### (e)

If a 2-3 tree has depth H (that is, the leaves are at distance H from the root), what is the maximum number of comparisons done in the corresponding red-black tree to find whether a certain key is present in the tree?

## Problem 3: LLRB Insertions

Given the LLRB below, perform the following insertions and draw the final state of the LLRB. In addition, for each insertion, write the balancing operations needed in the correct order (rotateRight, rotateLeft, or colorFlip). If no balancing operations are needed, write “Nothing”. Assume that the link between 5 and 3 is red and all other links are black at the start.

```text
        5
       / \
      3   9
     / \
    1   4
(red link: 5-3; all other links black)
```

### (a)

1. Insert 7
2. Insert 6
3. Insert 2
4. Insert 8
5. Insert 8.5
6. Final state

### (b)

Convert the final LLRB to its corresponding 2-3 Tree.

## Solutions

### Problem 1 (a)

```text
        5
       / \
      3   6
     / \
    1   4
```

> **Translator's note**: the official solutions give this answer as a figure (raster image); the tree above is transcribed from that figure.

### Problem 1 (b)

Upon deleting the root node, we can promote either the node containing 14 or 18 as our new root node. When choosing a new root node, as per BST properties, the new root must be greater than all nodes on the left subtree and less than all nodes on the right subtree (this is the working behind Hibbard Deletion from lecture).

### Problem 1 (c)

The runtime for a search on this BST is Θ(N). This is essentially a linked list, where in the worst case the item being searched for is at the very end of the list.

### Problem 2 (a)

Adding 18:

```text
                  8
        4|6                 14
   3    5    7       10      15|18
```

Adding 38:

```text
                  8
        4|6                 14|18
   3    5    7      10    15    38
```

Adding 12:

```text
                  8
        4|6                 14|18
   3    5    7     10|12    15   38
```

Adding 13:

```text
              8|14
       4|6        12        18
   3   5   7    10  13    15   38
```

Adding 20:

```text
              8|14
       4|6        12              18
   3   5   7    10  13     15   20|38
```

### Problem 2 (b)

```text
                 14
               /    \
              8      18
             / \    /  \
            6   12 15   38
           / \  / \     /
          4   7 10 13  20
         / \
        3   5
(red links: 8-14, 4-6, 20-38; all other links black)
```

### Problem 2 (c)

Θ(log N). The purpose of a 2-3 tree is to ensure a “bushy” structure to improve the runtime of binary search. The worst-case height of a 2-3 tree is log2(N + 1) − 1, which is a logarithmic function of N. Theta-bounding this, we can simplify to Θ(log N).

### Problem 2 (d)

Remember that we always insert elements as leaf nodes with red links, so after initial insertion, the tree looks like:

```text
            7
           / \
          3   10
         / \    \
        1   5    8
                   \
                    9
(red links: 7-3, 10-8, 8-9; all other links black)
```

Now there is a right-leaning red link, so we will have to rotateLeft(8):

```text
            7
           / \
          3   10
         / \    \
        1   5    9
                /
               8
(red links: 7-3, 10-9, 9-8; all other links black)
```

With the previous rotation, we now have two consecutive red left links, which makes our tree unbalanced. To fix, we rotateRight(10):

```text
            7
           / \
          3   9
         / \ / \
        1  5 8  10
(red links: 7-3, 9-8, 9-10; all other links black)
```

Next, we have red links on both the left and the right, which can be fixed with a colorFlip(9):

```text
            7
           / \
          3   9
         / \ / \
        1  5 8  10
(red links: 7-3, 7-9; all other links black)
```

Finally, we still have red links on both the left and the right, which can be fixed with a colorFlip(7):

```text
            7
           / \
          3   9
         / \ / \
        1  5 8  10
(all links black)
```

### Problem 2 (e)

2H + 2 comparisons. The maximum number of comparisons occur from a root to leaf path with the most nodes. Because the height of the tree is H, we know that there is a path down the leaf-leaning red-black tree that consists of at most H black links, for black links in the left-leaning red-black tree are the links that add to the height of the corresponding 2-3 tree. This means that there are H + 1 nodes on the path from the root to the leaf, since there is one less link than nodes.

In the worst case, in the 2-3 tree representation, this path can consist entirely of nodes with two items, meaning in the left-leaning red-black tree representation, each black link is followed by a red link. This doubles the amount of nodes on this path from the root to the leaf.

This example will represent our longest path, which is 2H + 2 nodes long, meaning we make at most 2H + 2 comparisons in the left-leaning red-black tree.

> **Translator's note**: the original text reads “leaf-leaning” in the first paragraph, evidently a typo for “left-leaning”; it is kept as-is here.

### Problem 3 (a)

Solution: For a visualization of the process, see [here](https://docs.google.com/presentation/d/1uWEnm4L2cNTmFNeT4qqATHWRA9tbYbcV78uJRFIZtqw/edit##slide=id.g8336e82847_0_2584).

1. Insert 7: Nothing.
2. Insert 6: rotateRight(9), colorFlip(7), colorFlip(5).
3. Insert 2: rotateLeft(1).
4. Insert 8: Nothing.
5. Insert 8.5: rotateLeft(8), rotateRight(9), colorFlip(8.5), rotateLeft(7).
6. Final state:

```text
            5
          /   \
         3     8.5
        / \   /  \
       2   4 7    9
      /     / \
     1     6   8
(red links: 2-1, 7-8.5; all other links black)
```

### Problem 3 (b)

```text
                 5
       3               7|8.5
   1|2     4       6     8     9
```
