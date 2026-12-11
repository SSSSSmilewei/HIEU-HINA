> This page is the original English text of the MIT 6.006 Spring 2020 lecture notes (MIT OpenCourseWare; © MIT, CC BY-NC-SA 4.0), assembled from the official OCW PDF by our generation pipeline (pdftotext plus editorial markup) without rewriting the content; formulas are typeset in KaTeX from the original notation. The Chinese translation shown alongside is machine-assisted by the HINA Association and spot-checked; it is unofficial—for any discrepancy the English original is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed.

# Lecture 18: Dynamic Programming, Part 4: Rods, Subset Sum, Pseudopolynomial

## Dynamic Programming Steps (SRTBOT)

1. **Subproblem definition** — subproblem $x \in X$
   - Describe the meaning of a subproblem in words, in terms of parameters
   - Often subsets of input: prefixes, suffixes, contiguous substrings of a sequence
   - Often multiply possible subsets across multiple inputs
   - Often record partial state: add subproblems by incrementing some auxiliary variables
   - Often smaller integers than a given integer (today's focus)
2. **Relate subproblem solutions recursively** — $x(i) = f(x(j), \ldots)$ for one or more $j < i$
   - Identify a question about a subproblem solution that, if you knew the answer to, reduces the subproblem to smaller subproblem(s)
   - Locally brute-force all possible answers to the question
3. **Topological order** to argue relation is acyclic and subproblems form a DAG
4. **Base cases**
   - State solutions for all (reachable) independent subproblems where relation breaks down
5. **Original problem**
   - Show how to compute solution to original problem from solutions to subproblem(s)
   - Possibly use parent pointers to recover actual solution, not just objective function
6. **Time analysis**
   - $\sum_{x \in X} \mathrm{work}(x)$, or if $\mathrm{work}(x) = O(W)$ for all $x \in X$, then $|X| \cdot O(W)$
   - $\mathrm{work}(x)$ measures nonrecursive work in relation; treat recursions as taking $O(1)$ time

## Rod Cutting

- Given a rod of length $L$ and value $v(\ell)$ of rod of length $\ell$ for all $\ell \in \{1, 2, \ldots, L\}$
- **Goal:** cut the rod to maximize the value of cut rod pieces
- **Example:** $L = 7$, $v = [0, 1, 10, 13, 18, 20, 31, 32]$ (indexed by $\ell = 0 \ldots 7$)
- Maybe greedily take most valuable per unit length?
- **Nope!** $\arg\max_\ell v[\ell]/\ell = 6$, and partitioning $[6, 1]$ yields $32$ which is not optimal!
- **Solution:** $v[2] + v[2] + v[3] = 10 + 10 + 13 = 33$
- Maximization problem on value of partition

1. **Subproblems**
   - $x(\ell)$: maximum value obtainable by cutting rod of length $\ell$
   - For $\ell \in \{0, 1, \ldots, L\}$
2. **Relate**
   - First piece has some length $p$ (Guess!)
   - $x(\ell) = \max\{v(p) + x(\ell - p) \mid p \in \{1, \ldots, \ell\}\}$
3. **Topological order**
   - Increasing $\ell$: subproblems $x(\ell)$ depend only on strictly smaller $\ell$, so acyclic
4. **Base**
   - $x(0) = 0$ (length-zero rod has no value!)
5. **Original problem**
   - Maximum value obtainable by cutting rod of length $L$ is $x(L)$
   - Store choices to reconstruct cuts
   - If current rod length $\ell$ and optimal choice is $\ell'$, remainder is piece $p = \ell - \ell'$
   - (maximum-weight path in subproblem DAG!)
6. **Time**
   - Number of subproblems: $L + 1$
   - Work per subproblem: $O(\ell) = O(L)$
   - $O(L^2)$ running time

## Is This Polynomial Time?

- (Strongly) polynomial time means that the running time is bounded above by a constant-degree polynomial in the input size measured in words
- In Rod Cutting, input size is $L + 1$ words (one integer $L$ and $L$ integers in $v$)
- $O(L^2)$ is a constant-degree polynomial in $L + 1$, so **YES**: (strongly) polynomial time

```python
# recursive
x = {}
def cut_rod(l, v):
    if l < 1:   return 0                                        # base case
    if l not in x:                                              # check memo
        for piece in range(1, l + 1):                           # try piece
            x_ = v[piece] + cut_rod(l - piece, v)               # recurrence
            if (l not in x) or (x[l] < x_):                     # update memo
                x[l] = x_
    return x[l]
```

```python
# iterative
def cut_rod(L, v):
    x = [0] * (L + 1)                                           # base case
    for l in range(L + 1):                                      # topological order
        for piece in range(1, l + 1):                           # try piece
            x_ = v[piece] + x[l - piece]                        # recurrence
            if x[l] < x_:                                       # update memo
                x[l] = x_
    return x[L]
```

```python
# iterative with parent pointers
def cut_rod_pieces(L, v):
    x = [0] * (L + 1)                                           # base case
    parent = [None] * (L + 1)                                   # parent pointers
    for l in range(1, L + 1):                                   # topological order
        for piece in range(1, l + 1):                           # try piece
            x_ = v[piece] + x[l - piece]                        # recurrence
            if x[l] < x_:                                       # update memo
                x[l] = x_
                parent[l] = l - piece                           # update parent
    l, pieces = L, []
    while parent[l] is not None:                                # walk back through parents
        piece = l - parent[l]
        pieces.append(piece)
        l = parent[l]
    return pieces
```

## Subset Sum

- **Input:** sequence of $n$ positive integers $A = \{a_0, a_1, \ldots, a_n\}$
- **Output:** is there a subset of $A$ that sums exactly to $T$? (i.e., $\exists A' \subseteq A$ s.t. $\sum_{a \in A'} a = T$?)
- **Example:** $A = (1, 3, 4, 12, 19, 21, 22)$, $T = 47$ allows $A' = \{3, 4, 19, 21\}$
- Optimization problem? Decision problem! Answer is YES or NO, TRUE or FALSE
- In the example, answer is YES. However, answer is NO for some $T$, e.g., $2, 6, 9, 10, 11, \ldots$

1. **Subproblems**
   - $x(i, t)$ = does any subset of $A[i:]$ sum to $t$?
   - For $i \in \{0, 1, \ldots, n\}$, $t \in \{0, 1, \ldots, T\}$
2. **Relate**
   - **Idea:** is first item $a_i$ in a valid subset $A'$? (Guess!)
   - If yes, then try to sum to $t - A[i]$ using remaining items
   - If no, then try to sum to $t$ using remaining items
   - $x(i, t) = x(i + 1, t - A[i])$ if $t \ge A[i]$, OR $x(i + 1, t)$ always
3. **Topological order**
   - Subproblems $x(i, t)$ only depend on strictly larger $i$, so acyclic
   - Solve in order of decreasing $i$
4. **Base**
   - $x(i, 0) = \mathrm{YES}$ for $i \in \{0, \ldots, n\}$ (space packed exactly!)
   - $x(0, t) = \mathrm{NO}$ for $t \in \{1, \ldots, T\}$ (no more items available to pack)
5. **Original problem**
   - Original problem given by $x(0, T)$
   - **Example:** $A = (3, 4, 3, 1)$, $T = 6$; solution: $A' = (3, 3)$
   - Bottom up: solve all subproblems (example has 35)
   - Top down: solve only reachable subproblems (example, only 14!)
6. **Time**
   - Number of subproblems: $O(nT)$, $O(1)$ work per subproblem, $O(nT)$ time

## Is This Polynomial?

- Input size is $n + 1$: one integer $T$ and $n$ integers in $A$
- Is $O(nT)$ bounded above by a polynomial in $n + 1$? **NO**, not necessarily
- On a $w$-bit Word-RAM, $T \le 2^w$ and $w \ge \lg(n + 1)$, but we don't have an upper bound on $w$
- E.g., $w = n$ is not unreasonable, but then running time is $O(n \cdot 2^n)$, which is exponential

## Pseudopolynomial

- Algorithm has **pseudopolynomial time**: running time is bounded above by a constant-degree polynomial in input size and input integers
- Such algorithms are polynomial in the case that integers are polynomially bounded in input size, i.e., $n^{O(1)}$ (same case that Radix Sort runs in $O(n)$ time)
- Counting sort $O(n + u)$, radix sort $O(n \log_n u)$, direct-access array build $O(n + u)$, and Fibonacci $O(n)$ are all pseudopolynomial algorithms we've seen already
- Radix sort is actually **weakly polynomial** (a notion in between strongly polynomial and pseudopolynomial): bounded above by a constant-degree polynomial in the input size measured in bits, i.e., in the logarithm of the input integers
- Contrast with Rod Cutting, which was polynomial
  - Had pseudopolynomial dependence on $L$
  - But luckily had $L$ input integers too
  - If only given subset of sellable rod lengths (Knapsack Problem, which generalizes Rod Cutting and Subset Sum — see recitation), then algorithm would have been only pseudopolynomial

## Complexity

- Is Subset Sum solvable in polynomial time when integers are not polynomially bounded?
- No if $P \neq NP$. What does that mean? Next lecture!

## Main Features of Dynamic Programs

- Review of examples from lecture
- **Subproblems:**
  - Prefix/suffixes: Bowling, LCS, LIS, Floyd–Warshall, Rod Cutting (coincidentally, really integer subproblems), Subset Sum
  - Substrings: Alternating Coin Game, Arithmetic Parenthesization
  - Multiple sequences: LCS
  - Integers: Fibonacci, Rod Cutting, Subset Sum
    - Pseudopolynomial: Fibonacci, Subset Sum
  - Vertices: DAG shortest paths, Bellman–Ford, Floyd–Warshall
- **Subproblem constraints/expansion:**
  - Nonexpansive constraint: LIS (include first item)
  - $2\times$ expansion: Alternating Coin Game (who goes first?), Arithmetic Parenthesization ($\min/\max$)
  - $\Theta(1)\times$ expansion: Piano Fingering (first finger assignment)
  - $\Theta(n)\times$ expansion: Bellman–Ford (number of edges)
- **Relation:**
  - Branching = number of dependent subproblems in each subproblem
  - $\Theta(1)$ branching: Fibonacci, Bowling, LCS, Alternating Coin Game, Floyd–Warshall, Subset Sum
  - $\Theta(\mathrm{degree})$ branching (source of $|E|$ in running time): DAG shortest paths, Bellman–Ford
  - $\Theta(n)$ branching: LIS, Arithmetic Parenthesization, Rod Cutting
  - Combine multiple solutions (not path in subproblem DAG): Fibonacci, Floyd–Warshall, Arithmetic Parenthesization
- **Original problem:**
  - Combine multiple subproblems: DAG shortest paths, Bellman–Ford, Floyd–Warshall, LIS, Piano Fingering
