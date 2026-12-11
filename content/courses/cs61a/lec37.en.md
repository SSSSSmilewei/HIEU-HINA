# Lecture 37: Designing Functions

> These notes were compiled by 海纳协会 (HINAA) from the official slides "Designing Functions"; they are not a translation of the official notes. The textbook Composing Programs has no section corresponding to this lecture; the related material can be found in Section 1.4, "Designing Functions".

## Steps for Designing Programs

This lecture presents the recipe proposed by the book How to Design Programs:

1. **From problem analysis to a data definition**: figure out what information needs to be represented and how to represent it in the programming language, write the data definition, and illustrate it with examples.
2. **Signature, purpose statement, function header**: state what data the function consumes and what data it produces; answer "what does this function compute" in one sentence; and write a stub first — an empty function that fits the signature.
3. **Function examples**: give a few examples that illustrate the function's purpose.
4. **Function template**: based on the data definition, sketch the general outline of the function. For example, for a function that processes a tree, the template is usually "process the root node, then recurse on each branch".
5. **Function definition**: use the purpose statement and the examples to fill in the template.
6. **Testing**: turn the examples into tests and confirm that the function passes all of them. Tests catch mistakes, and they also help others read the function.

## Application: Converting a Tree into a Dictionary

Implement `as_dict(t)`: `t` is a `Tree` instance whose labels are all distinct. Return a dictionary in which the label of every non-leaf node is a key, and the corresponding value is the list of its children's labels.

```py
def as_dict(t):
    """Return a dictionary containing a key for each non-leaf label in t for which the
    corresponding value is a list of its children's labels.

    >>> as_dict(Tree(3, [Tree(4, [Tree(7), Tree(9, [Tree(1)])]), Tree(2, [Tree(6), Tree(5)])]))
    {3: [4, 2], 4: [7, 9], 9: [1], 2: [6, 5]}
    """
    result = {}
    def f(x):
        if not x.is_leaf():
            s = []
            result[x.label] = s
            for b in x.branches:
                s.append(b.label)
                f(b)
    f(t)
    return result
```

Following the design steps:

- Signature: `as_dict` goes from Tree to a dictionary mapping integers to lists of integers; the helper function `f` goes from Tree to None, and its role is to add key-value pairs into `result`.
- Purpose statement: `f(x)` adds `{x.label: the list of x's children's labels}` into `result`, then recurses on each child.
- Template: process the current node + recurse on each branch.

Note that putting `result[x.label] = s` into the dictionary first and appending elements to `s` afterwards also works, because the dictionary holds the very same list object.

## More Tree Practice (adapted from Problem 3 of the Fall 2015 final exam)

A **path** is a sequence of labels of adjacent nodes, starting at the root and ending at some leaf.

### Counting Paths with a Large Enough Sum

Implement `count_big(t, n)`: return how many paths in `t` have a label sum **greater than or equal to** `n`.

```py
def count_big(t, n):
    """Return the number of paths in t that have a sum larger or equal to n.

    >>> t = Tree(1, [Tree(2), Tree(3, [Tree(4), Tree(5)])])
    >>> count_big(t, 3)
    3
    >>> count_big(t, 6)
    2
    >>> count_big(t, 9)
    1
    """
    if t.is_leaf():
        return one(t.label >= n)
    else:
        return sum([count_big(b, n - t.label) for b in t.branches])

def one(b):
    if b:
        return 1
    else:
        return 0
```

The signature goes from (Tree, int) to the number of paths. The key idea is that the recursion subtracts the current node's label from the required sum.

### Printing Paths with a Large Enough Sum

Implement `print_big(t, n)`: print all the paths whose label sum is greater than or equal to `n`.

```py
def print_big(t, n):
    """Print the paths in t that have a sum larger or equal to n.

    >>> t = Tree(1, [Tree(2), Tree(3, [Tree(4), Tree(5)])])
    >>> print_big(t, 6)
    [1, 3, 4]
    [1, 3, 5]
    """
    def helper(t, p):
        p = p + [t.label]
        if t.is_leaf():
            if sum(p) >= n:
                print(p)
        else:
            for b in t.branches:
                helper(b, p)
    helper(t, [])
```

The helper's signature goes from (Tree, list[int]) to None, and its purpose statement is "given a node and a partial path, extend the path and print it when appropriate". Note that `p = p + [t.label]` creates a new list rather than mutating the original with `p.append(...)`, otherwise the branches would all share the same list.

## In-Class Demonstration: Several Ways to Compute Fibonacci Numbers

The lecture used timing to compare several ways of computing Fibonacci numbers: naive tree recursion (exponential time), iteration (linear time), memoized recursion (linear time), and a closed-form solution based on Binet's formula. The closed-form solution needs exponentiation, which can be sped up further with the fast exponentiation from Lecture 24. The demonstration shows this: one and the same specification can have implementations whose efficiency differs enormously.
