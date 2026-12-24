# The Tower of Hanoi

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

In merge sort and binary tree construction, we divided the original problem into two subproblems half its size. The Tower of Hanoi uses a different way to divide the problem.

> **Question**
>
> Consider three pegs labeled `A`, `B`, and `C`. Initially, peg `A` holds $n$ disks, arranged from smallest on top to largest on the bottom. Move all $n$ disks to peg `C` in their original order, as shown below. Each move must follow these rules.
>
> 1. Take a disk only from the top of one peg and place it on top of another.
> 2. Move only one disk at a time.
> 3. A smaller disk must always sit above a larger one on the same peg.

![Tower of Hanoi example](/learn/hello-algo/img/en/divide-and-conquer-hanota-example.webp)

**Let $f(i)$ denote the Tower of Hanoi problem of size $i$**. For example, $f(3)$ denotes the problem of moving $3$ disks from `A` to `C`.

### The base cases

For $f(1)$, there is just one disk. Move it directly from `A` to `C`, as shown below.

![Solution for one disk](/learn/hello-algo/img/en/divide-and-conquer-hanota-f1-step1.webp)

![hanota_f1_step2](/learn/hello-algo/img/en/divide-and-conquer-hanota-f1-step2.webp)

For $f(2)$, there are two disks, as shown below. **Because the smaller disk must stay above the larger one, we need peg `B` to complete the transfer**.

1. First, move the smaller disk on top from `A` to `B`.
2. Next, move the larger disk from `A` to `C`.
3. Finally, move the smaller disk from `B` to `C`.

![Solution for two disks](/learn/hello-algo/img/en/divide-and-conquer-hanota-f2-step1.webp)

![hanota_f2_step2](/learn/hello-algo/img/en/divide-and-conquer-hanota-f2-step2.webp)

![hanota_f2_step3](/learn/hello-algo/img/en/divide-and-conquer-hanota-f2-step3.webp)

![hanota_f2_step4](/learn/hello-algo/img/en/divide-and-conquer-hanota-f2-step4.webp)

We can summarize $f(2)$ as follows: **move two disks from `A` to `C` using `B`**. Peg `C` is the destination, and peg `B` is the auxiliary peg.

### Dividing the problem

For $f(3)$, with three disks, the situation is a little more involved.

We already know how to solve $f(1)$ and $f(2)$. Using divide and conquer, **treat the two disks on top of `A` as a unit** and follow the steps below. This moves all three disks from `A` to `C`.

1. Use `B` as the destination and `C` as the auxiliary peg to move two disks from `A` to `B`.
2. One disk remains on `A`. Move it directly from `A` to `C`.
3. Use `C` as the destination and `A` as the auxiliary peg to move two disks from `B` to `C`.

![Solution for three disks](/learn/hello-algo/img/en/divide-and-conquer-hanota-f3-step1.webp)

![hanota_f3_step2](/learn/hello-algo/img/en/divide-and-conquer-hanota-f3-step2.webp)

![hanota_f3_step3](/learn/hello-algo/img/en/divide-and-conquer-hanota-f3-step3.webp)

![hanota_f3_step4](/learn/hello-algo/img/en/divide-and-conquer-hanota-f3-step4.webp)

In effect, **we have split $f(3)$ into two instances of $f(2)$ and one instance of $f(1)$**. Solving the three subproblems in order solves the original problem. Thus, the subproblems can be solved independently and their solutions combined.

This gives us the divide-and-conquer strategy shown below: split $f(n)$ into two instances of $f(n-1)$ and one instance of $f(1)$, then solve the three subproblems in this order.

1. Move $n-1$ disks from `A` to `B` using `C`.
2. Move the remaining $1$ disk directly from `A` to `C`.
3. Move $n-1$ disks from `B` to `C` using `A`.

Both instances of $f(n-1)$ **can be divided recursively in the same way** until we reach the smallest subproblem, $f(1)$. We already know how to solve $f(1)$: it takes just one move.

![A divide-and-conquer strategy for the Tower of Hanoi](/learn/hello-algo/img/en/divide-and-conquer-hanota-divide-and-conquer.webp)

### Implementation

The recursive function `dfs(i, src, buf, tar)` moves the top $i$ disks from peg `src` to the destination `tar` using auxiliary peg `buf`:

```c
/* Move one disk */
void move(int *src, int *srcSize, int *tar, int *tarSize) {
    // Take a disk from the top of src
    int pan = src[*srcSize - 1];
    src[*srcSize - 1] = 0;
    (*srcSize)--;
    // Place the disk on top of tar
    tar[*tarSize] = pan;
    (*tarSize)++;
}

/* Solve Tower of Hanoi subproblem f(i) */
void dfs(int i, int *src, int *srcSize, int *buf, int *bufSize, int *tar, int *tarSize) {
    // If there are no disks to move, return immediately
    if (i <= 0) {
        return;
    }
    // If only one disk needs to be moved, move it directly from src to tar
    if (i == 1) {
        move(src, srcSize, tar, tarSize);
        return;
    }
    // Subproblem f(i-1): move the top i-1 disks from src to buf using tar
    dfs(i - 1, src, srcSize, tar, tarSize, buf, bufSize);
    // Subproblem f(1): move the top disk from src to tar
    move(src, srcSize, tar, tarSize);
    // Subproblem f(i-1): move the top i-1 disks from buf to tar using src
    dfs(i - 1, buf, bufSize, src, srcSize, tar, tarSize);
}

/* Solve the Tower of Hanoi */
void solveHanota(int *A, int *ASize, int *B, int *BSize, int *C, int *CSize) {
    // Move the top n disks from A to C using B
    dfs(*ASize, A, ASize, B, BSize, C, CSize);
}
```

<details><summary>Python</summary>

```python
def move(src: list[int], tar: list[int]):
    """Move one disk"""
    # Take a disk from the top of src
    pan = src.pop()
    # Place the disk on top of tar
    tar.append(pan)

def dfs(i: int, src: list[int], buf: list[int], tar: list[int]):
    """Solve Tower of Hanoi subproblem f(i)"""
    # If there are no disks to move, return immediately
    if i <= 0:
        return
    # If only one disk needs to be moved, move it directly from src to tar
    if i == 1:
        move(src, tar)
        return
    # Subproblem f(i-1): move the top i-1 disks from src to buf using tar
    dfs(i - 1, src, tar, buf)
    # Subproblem f(1): move the top disk from src to tar
    move(src, tar)
    # Subproblem f(i-1): move the top i-1 disks from buf to tar using src
    dfs(i - 1, buf, src, tar)

def solve_hanota(A: list[int], B: list[int], C: list[int]):
    """Solve the Tower of Hanoi"""
    n = len(A)
    # Move the top n disks from A to C using B
    dfs(n, A, B, C)
```

</details>

The figure shows the Tower of Hanoi recursion tree, which has height $n$. Each node represents a subproblem. Solving the puzzle for $n$ disks takes $2^n-1$ moves, and the recursion depth is $n$. **The time complexity is therefore $O(2^n)$ and the space complexity is $O(n)$**.

![Recursion tree for the Tower of Hanoi](/learn/hello-algo/img/en/divide-and-conquer-hanota-recursive-tree.webp)

> The Tower of Hanoi comes from an old legend. In a temple in ancient India, monks had three tall diamond pegs and $64$ gold disks of different sizes. They kept moving the disks, believing the world would end the moment they placed the last disk correctly.
>
> Even at one move per second, the monks would need about $2^{64} \approx 1.84×10^{19}$ seconds to finish. That works out to roughly 585 billion years ($5850$ × 10⁸ years), far longer than the estimated age of the universe. Even if the legend is true, we need hardly worry about the end of the world.
