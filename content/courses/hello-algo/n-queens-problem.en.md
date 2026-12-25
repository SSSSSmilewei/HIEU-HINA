# The n-queens problem

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

> **Question**
>
> In chess, a queen can attack a piece in the same row, column, or diagonal. Given $n$ queens and an $n \times n$ board, find the arrangements in which no two queens attack each other. When $n = 0$, the empty board is the only solution, since no two queens can attack each other.

As the figure shows, there are two solutions when $n = 4$. In a backtracking search, the $n^2$ squares of the $n \times n$ board constitute the possible choices `choices`. As we place one queen after another, the board changes. Its arrangement at any point is the current state `state`.

![Solutions to the 4-queens problem](/learn/hello-algo/img/en/backtracking-solution-4-queens.webp)

The figure illustrates three constraints: **no two queens may share a row, a column, or a diagonal**. Diagonals run in two directions: main diagonals `\` and secondary diagonals `/`.

![Constraints in the n-queens problem](/learn/hello-algo/img/en/backtracking-n-queens-constraints.webp)

### Placing queens row by row

Both the number of queens and the number of rows equal $n$. It follows that **each row must contain exactly one queen**.

We can therefore place queens row by row, starting at the first row and placing one queen in each row through the last.

The figure shows row-by-row placement for four queens. To save space, it expands just one branch from the first row. Branches that violate a column or diagonal constraint have been pruned.

![Placing queens row by row](/learn/hello-algo/img/en/backtracking-n-queens-placing.webp)

In effect, **placing queens row by row prunes the search** by excluding every branch that would place multiple queens in one row.

### Pruning by column and diagonal

To enforce the column constraint, use a Boolean array `cols` of length $n$ to track which columns already contain queens. Before placing a queen, consult `cols` to skip occupied columns. Update `cols` as the search proceeds and backtracks.

> **Tip**
>
> The matrix starts in the upper-left corner. Row indices increase downward and column indices increase to the right.

How can we enforce the diagonal constraints? Let $(row, col)$ be the row and column indices of a square. Along any main diagonal, subtracting the column index from the row index always gives the same result: **the value of $row - col$ is constant along a main diagonal**.

Thus, if two squares satisfy $row_1 - col_1 = row_2 - col_2$, they lie on the same main diagonal. We can use this property to track which main diagonals contain queens in the array `diags1`, as shown below.

Similarly, **the value of $row + col$ is constant along a secondary diagonal**. The array `diags2` lets us enforce this constraint as well.

![Checking column and diagonal constraints](/learn/hello-algo/img/en/backtracking-n-queens-cols-diagonals.webp)

### Implementation

In a square matrix with $n \ge 1$ rows, $row - col$ ranges over $[-n + 1, n - 1]$, and $row + col$ ranges over $[0, 2n - 2]$. There are $2n - 1$ diagonals in each direction, so `diags1` and `diags2` each need $2n - 1$ flags.

```c
/* Backtracking: n-queens */
void backtrack(int row, int n, char state[MAX_SIZE][MAX_SIZE + 1], Solutions *res,
               bool cols[MAX_SIZE], bool diags1[2 * MAX_SIZE - 1], bool diags2[2 * MAX_SIZE - 1]) {
    // Record the solution once every row has a queen
    if (row == n) {
        // Double the capacity when the result array is full
        if (res->size == res->capacity) {
            res->capacity = res->capacity == 0 ? 4 : res->capacity * 2;
            res->boards = realloc(res->boards, res->capacity * sizeof(char **));
            if (res->boards == NULL)
                exit(EXIT_FAILURE);
        }
        char **board = n == 0 ? NULL : malloc(n * sizeof(char *));
        if (n > 0 && board == NULL)
            exit(EXIT_FAILURE);
        for (int i = 0; i < n; ++i) {
            board[i] = malloc(n + 1);
            if (board[i] == NULL)
                exit(EXIT_FAILURE);
            strcpy(board[i], state[i]);
        }
        res->boards[res->size++] = board;
        return;
    }
    // Try each column
    for (int col = 0; col < n; col++) {
        // Find the two diagonals through this square
        int diag1 = row - col + n - 1;
        int diag2 = row + col;
        // Prune if the column or either diagonal already has a queen
        if (!cols[col] && !diags1[diag1] && !diags2[diag2]) {
            // Try placing a queen on this square
            state[row][col] = 'Q';
            cols[col] = diags1[diag1] = diags2[diag2] = true;
            // Place a queen in the next row
            backtrack(row + 1, n, state, res, cols, diags1, diags2);
            // Backtrack: clear this square
            state[row][col] = '#';
            cols[col] = diags1[diag1] = diags2[diag2] = false;
        }
    }
}

/* Solve the n-queens problem */
char ***nQueens(int n, size_t *returnSize) {
    *returnSize = 0;
    if (n < 0 || n > MAX_SIZE)
        return NULL;
    char state[MAX_SIZE][MAX_SIZE + 1];
    // Set up an n-by-n board with 'Q' for a queen and '#' for an empty square
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            state[i][j] = '#';
        }
        state[i][n] = '\0';
    }
    bool cols[MAX_SIZE] = {false};           // Track occupied columns
    bool diags1[2 * MAX_SIZE - 1] = {false}; // Track occupied main diagonals
    bool diags2[2 * MAX_SIZE - 1] = {false}; // Track occupied secondary diagonals

    Solutions res = {0};
    backtrack(0, n, state, &res, cols, diags1, diags2);
    *returnSize = res.size;
    return res.boards;
}
```

<details><summary>Python</summary>

```python
def backtrack(
    row: int,
    n: int,
    state: list[list[str]],
    res: list[list[list[str]]],
    cols: list[bool],
    diags1: list[bool],
    diags2: list[bool],
):
    """Backtracking: n-queens"""
    # Record the solution once every row has a queen
    if row == n:
        res.append([list(row) for row in state])
        return
    # Try each column
    for col in range(n):
        # Find the two diagonals through this square
        diag1 = row - col + n - 1
        diag2 = row + col
        # Prune if the column or either diagonal already has a queen
        if not cols[col] and not diags1[diag1] and not diags2[diag2]:
            # Try placing a queen on this square
            state[row][col] = "Q"
            cols[col] = diags1[diag1] = diags2[diag2] = True
            # Place a queen in the next row
            backtrack(row + 1, n, state, res, cols, diags1, diags2)
            # Backtrack: clear this square
            state[row][col] = "#"
            cols[col] = diags1[diag1] = diags2[diag2] = False

def n_queens(n: int) -> list[list[list[str]]]:
    """Solve the n-queens problem"""
    # Set up an n-by-n board with 'Q' for a queen and '#' for an empty square
    state = [["#" for _ in range(n)] for _ in range(n)]
    cols = [False] * n  # Track occupied columns
    diags1 = [False] * (2 * n - 1)  # Track occupied main diagonals
    diags2 = [False] * (2 * n - 1)  # Track occupied secondary diagonals
    res = []
    backtrack(0, n, state, res, cols, diags1, diags2)

    return res
```

</details>

We make $n$ placements, one per row. The column constraint leaves $n$, $n-1$, $\dots$, $2$, and $1$ choices in successive rows, taking $O(n!)$ time. To record a solution, we copy the matrix `state` into `res`. Each copy takes $O(n^2)$ time, giving an **overall time complexity of $O(n! \cdot n^2)$**. In practice, diagonal pruning can shrink the search space considerably, so the search often runs faster than this bound suggests.

The array `state` takes $O(n^2)$ space, while `cols`, `diags1`, and `diags2` each take $O(n)$ space. The maximum recursion depth is $n$, requiring $O(n)$ space for stack frames. The **space complexity is therefore $O(n^2)$**.
