# Backtracking

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

![Backtracking](/learn/hello-algo/img/en/chapter-backtracking.webp)

> Like explorers in a maze, we may meet obstacles along the way.
>
> Backtracking lets us retrace our steps and try again until we find the way out into the light.

A <u>backtracking algorithm</u> solves a problem by exhaustive search. Starting from an initial state, it explores possible solutions and records each valid solution it finds. The search can stop when it finds the solution it needs or when it has tried every choice without success.

Backtracking usually explores the solution space using depth-first search. In the chapter on binary trees, we saw three forms of depth-first search: preorder, inorder, and postorder traversal. Let’s build a backtracking problem around preorder traversal to see how the algorithm works.

> **Example 1**
>
> Given a binary tree, find every node with value $7$ and return the list of matching nodes.

Traverse the tree in preorder and check whether the current node’s value is $7$. If it is, add the node’s value to the result list `res`. The figure and code below show the process:

```c
/* Preorder traversal: example 1 */
void preOrder(TreeNode *root) {
    if (root == NULL) {
        return;
    }
    if (root->val == 7) {
        // Record the solution
        res[resSize++] = root;
    }
    preOrder(root->left);
    preOrder(root->right);
}
```

<details><summary>Python</summary>

```python
def pre_order(root: TreeNode):
    """Preorder traversal: example 1"""
    if root is None:
        return
    if root.val == 7:
        # Record the solution
        res.append(root)
    pre_order(root.left)
    pre_order(root.right)
```

</details>

![Searching for nodes during preorder traversal](/learn/hello-algo/img/en/backtracking-preorder-find-nodes.webp)

## Trying a choice and backtracking

**Backtracking gets its name from the way it tries choices and then retraces its steps as it explores the solution space**. Whenever the search reaches a state from which it cannot proceed or produce a valid solution, it undoes the last choice, returns to the previous state, and tries another choice.

In example 1, each node visit is an attempt. A `return` after stepping past a leaf or when going back to a parent is a backtracking step.

However, **backtracking can involve more than returning from a function**. A small extension of example 1 illustrates this point.

> **Example 2**
>
> Find all nodes with value $7$ in a binary tree and **return the paths from the root to those nodes**.

Extend the code from example 1 with a list `path` that tracks the nodes along the current path. When a node has value $7$, copy `path` and append the copy to the result list `res`. Once traversal ends, `res` holds all solutions. Here is the code:

```c
/* Preorder traversal: example 2 */
void preOrder(TreeNode *root) {
    if (root == NULL) {
        return;
    }
    // Try a choice
    path[pathSize++] = root;
    if (root->val == 7) {
        // Record the solution
        for (int i = 0; i < pathSize; ++i) {
            res[resSize][i] = path[i];
        }
        resSize++;
    }
    preOrder(root->left);
    preOrder(root->right);
    // Backtrack
    pathSize--;
}
```

<details><summary>Python</summary>

```python
def pre_order(root: TreeNode):
    """Preorder traversal: example 2"""
    if root is None:
        return
    # Try a choice
    path.append(root)
    if root.val == 7:
        # Record the solution
        res.append(list(path))
    pre_order(root.left)
    pre_order(root.right)
    # Backtrack
    path.pop()
```

</details>

When trying a choice, append the current node to `path` to record the path. Before returning, pop that node from `path` to **restore the state from before the attempt**.

In the figure below, **trying a choice is a step forward and backtracking undoes that step**. The two operations are inverses.

![Trying a choice and backtracking](/learn/hello-algo/img/en/backtracking-preorder-find-paths-step1.webp)

![preorder_find_paths_step2](/learn/hello-algo/img/en/backtracking-preorder-find-paths-step2.webp)

![preorder_find_paths_step3](/learn/hello-algo/img/en/backtracking-preorder-find-paths-step3.webp)

![preorder_find_paths_step4](/learn/hello-algo/img/en/backtracking-preorder-find-paths-step4.webp)

![preorder_find_paths_step5](/learn/hello-algo/img/en/backtracking-preorder-find-paths-step5.webp)

![preorder_find_paths_step6](/learn/hello-algo/img/en/backtracking-preorder-find-paths-step6.webp)

![preorder_find_paths_step7](/learn/hello-algo/img/en/backtracking-preorder-find-paths-step7.webp)

![preorder_find_paths_step8](/learn/hello-algo/img/en/backtracking-preorder-find-paths-step8.webp)

![preorder_find_paths_step9](/learn/hello-algo/img/en/backtracking-preorder-find-paths-step9.webp)

![preorder_find_paths_step10](/learn/hello-algo/img/en/backtracking-preorder-find-paths-step10.webp)

![preorder_find_paths_step11](/learn/hello-algo/img/en/backtracking-preorder-find-paths-step11.webp)

## Pruning

More complex backtracking problems typically have one or more constraints. **These constraints often let us prune the search**.

> **Example 3**
>
> Find all nodes with value $7$ in a binary tree and return the paths from the root to those nodes, **excluding any path that contains a node with value $3$**.

To enforce this constraint, **add a pruning step**. When the search encounters a node with value $3$, return immediately and stop exploring that branch. Here is the code:

```c
/* Preorder traversal: example 3 */
void preOrder(TreeNode *root) {
    // Prune
    if (root == NULL || root->val == 3) {
        return;
    }
    // Try a choice
    path[pathSize++] = root;
    if (root->val == 7) {
        // Record the solution
        for (int i = 0; i < pathSize; i++) {
            res[resSize][i] = path[i];
        }
        resSize++;
    }
    preOrder(root->left);
    preOrder(root->right);
    // Backtrack
    pathSize--;
}
```

<details><summary>Python</summary>

```python
def pre_order(root: TreeNode):
    """Preorder traversal: example 3"""
    # Prune
    if root is None or root.val == 3:
        return
    # Try a choice
    path.append(root)
    if root.val == 7:
        # Record the solution
        res.append(list(path))
    pre_order(root.left)
    pre_order(root.right)
    # Backtrack
    path.pop()
```

</details>

The image of pruning a tree fits the operation well. As the figure shows, **we cut off search branches that violate the constraint**. This saves fruitless attempts and makes the search more efficient.

![Pruning branches using constraints](/learn/hello-algo/img/en/backtracking-preorder-find-constrained-paths.webp)

## A backtracking framework

We can make the code more widely applicable by extracting the steps that backtracking problems share: try a choice, undo it, and prune invalid branches.

In the framework below, `state` describes the current state of the problem, and `choices` contains the choices available in that state:

```c
/* Backtracking framework */
void backtrack(State *state, Choice *choices, int numChoices, State *res, int numRes) {
    // Check for a solution
    if (isSolution(state)) {
        // Record the solution
        recordSolution(state, res, numRes);
        // Stop searching
        return;
    }
    // Try each choice
    for (int i = 0; i < numChoices; i++) {
        // Prune: check whether the choice is valid
        if (isValid(state, &choices[i])) {
            // Make a choice and update the state
            makeChoice(state, &choices[i]);
            backtrack(state, choices, numChoices, res, numRes);
            // Backtrack: undo the choice to restore the previous state
            undoChoice(state, &choices[i]);
        }
    }
}
```

<details><summary>Python</summary>

```python
def backtrack(state: State, choices: list[Choice], res: list[State]):
    """Backtracking framework"""
    # Check for a solution
    if is_solution(state):
        # Record the solution
        record_solution(state, res)
        # Stop searching
        return
    # Try each choice
    for choice in choices:
        # Prune: check whether the choice is valid
        if is_valid(state, choice):
            # Make a choice and update the state
            make_choice(state, choice)
            backtrack(state, choices, res)
            # Backtrack: undo the choice to restore the previous state
            undo_choice(state, choice)
```

</details>

We can now use this framework to solve example 3. The state `state` is the current path of nodes, the choices `choices` are the current node’s left and right children, and the result `res` is a list of paths:

```c
/* Check whether the current state is a solution */
bool isSolution(void) {
    return pathSize > 0 && path[pathSize - 1]->val == 7;
}

/* Record the solution */
void recordSolution(void) {
    for (int i = 0; i < pathSize; i++) {
        res[resSize][i] = path[i];
    }
    resSize++;
}

/* Check whether this choice is valid in the current state */
bool isValid(TreeNode *choice) {
    return choice != NULL && choice->val != 3;
}

/* Update the state */
void makeChoice(TreeNode *choice) {
    path[pathSize++] = choice;
}

/* Restore the state */
void undoChoice(void) {
    pathSize--;
}

/* Backtracking: example 3 */
void backtrack(TreeNode *choices[2]) {
    // Check for a solution
    if (isSolution()) {
        // Record the solution
        recordSolution();
    }
    // Try each choice
    for (int i = 0; i < 2; i++) {
        TreeNode *choice = choices[i];
        // Prune: check whether the choice is valid
        if (isValid(choice)) {
            // Make a choice and update the state
            makeChoice(choice);
            // Make the next choice
            TreeNode *nextChoices[2] = {choice->left, choice->right};
            backtrack(nextChoices);
            // Backtrack: undo the choice to restore the previous state
            undoChoice();
        }
    }
}
```

<details><summary>Python</summary>

```python
def is_solution(state: list[TreeNode]) -> bool:
    """Check whether the current state is a solution"""
    return state and state[-1].val == 7

def record_solution(state: list[TreeNode], res: list[list[TreeNode]]):
    """Record the solution"""
    res.append(list(state))

def is_valid(state: list[TreeNode], choice: TreeNode) -> bool:
    """Check whether this choice is valid in the current state"""
    return choice is not None and choice.val != 3

def make_choice(state: list[TreeNode], choice: TreeNode):
    """Update the state"""
    state.append(choice)

def undo_choice(state: list[TreeNode], choice: TreeNode):
    """Restore the state"""
    state.pop()

def backtrack(
    state: list[TreeNode], choices: list[TreeNode], res: list[list[TreeNode]]
):
    """Backtracking: example 3"""
    # Check for a solution
    if is_solution(state):
        # Record the solution
        record_solution(state, res)
    # Try each choice
    for choice in choices:
        # Prune: check whether the choice is valid
        if is_valid(state, choice):
            # Make a choice and update the state
            make_choice(state, choice)
            # Make the next choice
            backtrack(state, [choice.left, choice.right], res)
            # Backtrack: undo the choice to restore the previous state
            undo_choice(state, choice)
```

</details>

The problem requires us to keep searching after reaching a node with value $7$, so **remove the `return` statement that follows the step that records a solution**. The figure compares the search with and without `return`.

![Search with and without return](/learn/hello-algo/img/en/backtracking-backtrack-remove-return-or-not.webp)

The framework takes more code than the preorder implementation, but it applies more broadly. In fact, **many backtracking problems fit this framework**. For each problem, define `state` and `choices` and implement the individual methods accordingly.

## Common terms

The table summarizes common backtracking terms and illustrates each one using example 3. These terms will help us describe algorithms more precisely.

**Table: Common backtracking terms**

| Term                   | Definition                                                                       | Example 3                                                               |
| ---------------------- | -------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| Solution         | An answer that satisfies the problem’s conditions. A problem may have one or more solutions.                               | All paths from the root to a node with value $7$ that satisfy the constraint                            |
| Constraint | A condition that limits which solutions are valid. Constraints often help prune the search.                         | The path must contain no node with value $3$                                                 |
| State          | The situation at a particular point in the search, including choices already made                           | The current path of visited nodes, stored in the list `path`                             |
| Attempt        | Exploring the solution space by making an available choice, updating the state, and checking for a solution | Recursively visit the left or right child, add it to `path`, and check whether its value is $7$ |
| Backtracking   | Undoing a previous choice and returning to the preceding state when the current state violates a constraint       | Stop searching and return when the traversal passes a leaf, finishes visiting a node, or encounters a node with value $3$  |
| Pruning        | Using the problem’s properties and constraints to skip unproductive search paths and improve efficiency     | Stop exploring a branch upon reaching a node with value $3$                              |

> **Tip**
>
> Concepts such as problems, solutions, and states also appear in divide and conquer, dynamic programming, and greedy algorithms.

## Advantages and limitations

Backtracking is essentially a depth-first search. It tries possible solutions until it finds one that meets the requirements. It can find every solution and can be highly efficient with well-chosen pruning rules.

For large or complex problems, however, **backtracking may be prohibitively expensive**.

- **Time**: Backtracking often has to explore every possibility in the state space. Its time complexity can be exponential or even factorial.
- **Space**: Recursive calls must preserve the current state, such as the path and auxiliary variables used for pruning. Deep recursion can require considerable space.

Even so, **backtracking remains the best approach for some search and constraint satisfaction problems**. When we cannot predict which choices will lead to a valid solution, we must explore every possibility. The question then becomes **how to make the search more efficient**. Two common approaches follow.

- **Pruning**: Skip paths that cannot produce a solution to save time and space.
- **Heuristic search**: Use a strategy or estimate to explore the most promising paths first.

## Typical backtracking problems

Backtracking can solve many search, constraint satisfaction, and combinatorial optimization problems.

**Search problems** ask for solutions that meet specified conditions.

- Permutations: Given a set, find every possible ordering of its elements.
- Subset sum: Given a set and a target sum, find all subsets whose elements add up to the target.
- Tower of Hanoi: Given three pegs and disks of different sizes, move all disks from one peg to another. Move only one disk at a time and never place a larger disk on a smaller one.

**Constraint satisfaction problems** ask for solutions that satisfy every constraint.

- $n$-queens: On an $n \times n$ board, place $n$ queens so that no two attack each other.
- Sudoku: Fill a $9 \times 9$ grid with the digits $1$ through $9$ so that no digit repeats in any row, column, or $3 \times 3$ box.
- Graph coloring: Given an undirected graph, color its vertices using as few colors as possible while giving adjacent vertices different colors.

**Combinatorial optimization problems** ask for the best combination that satisfies specified conditions.

- 0-1 knapsack: Given items with specified values and weights, choose the items of greatest total value that fit within a knapsack’s weight capacity.
- Traveling salesperson: Find the shortest route in a graph that starts at one vertex, visits every other vertex exactly once, and returns to the start.
- Maximum clique: Given an undirected graph, find its largest complete subgraph, one in which every pair of vertices is connected by an edge.

For many combinatorial optimization problems, other approaches are preferable to backtracking.

- Dynamic programming usually solves the 0-1 knapsack problem more efficiently.
- The traveling salesperson problem is a well-known NP-hard problem. Common approaches include genetic algorithms and ant colony optimization.
- The maximum clique problem is a classic problem in graph theory. Heuristics such as greedy algorithms can be used to tackle it.
