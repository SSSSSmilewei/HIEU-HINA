# Time complexity

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

Running time gives us a direct, precise measure of an algorithm's efficiency. How might we predict exactly how long a piece of code will take?

1. **Specify the platform**, including the hardware, programming language, and system environment. All of these affect execution speed.
2. **Estimate the time for each kind of operation**. For example, suppose addition `+` takes 1 ns, multiplication `*` takes 10 ns, and a print operation `print()` takes 5 ns.
3. **Count all the operations in the code** and add up their execution times to get the running time.

For example, the following code has input size $n$:

```c
// On a given platform
void algorithm(int n) {
    int a = 2;  // 1 ns
    a = a + 1;  // 1 ns
    a = a * 2;  // 10 ns
    // Loop n times
    for (int i = 0; i < n; i++) {   // 1 ns
        printf("%d", 0);            // 5 ns
    }
}
```

<details><summary>Python</summary>

```python
# On a given platform
def algorithm(n: int):
    a = 2      # 1 ns
    a = a + 1  # 1 ns
    a = a * 2  # 10 ns
    # Loop n times
    for _ in range(n):  # 1 ns
        print(0)        # 5 ns
```

</details>

Using the method above, we get a running time of $(6n + 12)$ ns:

$$
1 + 1 + 10 + (1 + 5) \times n = 6n + 12
$$

In practice, **working out running time this way is neither desirable nor realistic**. First, we want our estimate to apply across platforms, since an algorithm may run on many different machines. Second, finding the execution time of each operation is difficult, which makes the estimate hard to produce.

## How running time grows

Time complexity analysis looks beyond an algorithm's elapsed time to **how that time grows as the input gets larger**.

To make this idea concrete, consider three algorithms, `A`, `B`, and `C`, each with input size $n$:

```c
// Time complexity of algorithm A: constant
void algorithm_A(int n) {
    printf("%d", 0);
}
// Time complexity of algorithm B: linear
void algorithm_B(int n) {
    for (int i = 0; i < n; i++) {
        printf("%d", 0);
    }
}
// Time complexity of algorithm C: constant
void algorithm_C(int n) {
    for (int i = 0; i < 1000000; i++) {
        printf("%d", 0);
    }
}
```

<details><summary>Python</summary>

```python
# Time complexity of algorithm A: constant
def algorithm_A(n: int):
    print(0)
# Time complexity of algorithm B: linear
def algorithm_B(n: int):
    for _ in range(n):
        print(0)
# Time complexity of algorithm C: constant
def algorithm_C(n: int):
    for _ in range(1000000):
        print(0)
```

</details>

The figure below illustrates the time complexity of these three functions.

- Algorithm `A` performs only $1$ print operation. Its running time stays the same as $n$ increases. We say it runs in constant time.
- Algorithm `B` repeats the print operation $n$ times. Its running time grows linearly with $n$, so we say it runs in linear time.
- Algorithm `C` repeats its print operation $1000000$ times. Although it takes a long time, that time is independent of input size $n$. Thus `C` has the same time complexity as `A`: constant time.

![Running time growth for algorithms A, B, and C](/learn/hello-algo/img/en/computational-complexity-time-complexity-simple-example.webp)

How does time complexity analysis compare with calculating running time directly?

- **Time complexity is an effective measure of efficiency**. For example, the running time of algorithm `B` grows linearly. When $n > 1$ it is slower than `A`, and when $n > 1000000$ it is slower than `C`. For sufficiently large $n$, a constant-time algorithm will outperform a linear-time algorithm. This is what a growth trend tells us.
- **Time complexity is easier to estimate**. Neither the platform nor the type of elementary operation changes the growth trend here. We can assign each operation the same unit of time and simply count operations instead of timing them individually. This makes estimation much easier.
- **Time complexity has limitations**. Algorithms `A` and `C` have the same time complexity but very different running times. Similarly, although `B` has higher time complexity than `C`, for small $n$, algorithm `B` clearly outperforms `C`. Time complexity alone often cannot rank algorithms in cases like these. Even with these limitations, complexity analysis remains the most effective and widely used way to assess algorithm efficiency.

## Asymptotic upper bound of a function

Consider the following function with input size $n$:

```c
void algorithm(int n) {
    int a = 1;  // +1
    a = a + 1;  // +1
    a = a * 2;  // +1
    // Loop n times
    for (int i = 0; i < n; i++) {   // +1 (execute i ++ on each iteration)
        printf("%d", 0);            // +1
    }
}
```

<details><summary>Python</summary>

```python
def algorithm(n: int):
    a = 1      # +1
    a = a + 1  # +1
    a = a * 2  # +1
    # Loop n times
    for i in range(n):  # +1
        print(0)        # +1
```

</details>

Let $T(n)$ denote the number of operations as a function of input size $n$. For the function above, the count is:

$$
T(n) = 3 + 2n
$$

The function $T(n)$ is linear, so running time grows linearly and the time complexity is linear.

Linear time complexity is written $O(n)$. This is an example of <u>big-$O$ notation</u>: the $O$ denotes an <u>asymptotic upper bound</u> on $T(n)$.

Analyzing time complexity amounts to finding an asymptotic upper bound on the operation count $T(n)$. This has a precise mathematical definition.

> **Asymptotic upper bound of a function**
>
> If there exist a positive real number $c$ and a real number $n_0$ such that $T(n) \leq c \cdot f(n)$ for every $n > n_0$, then $f(n)$ is an asymptotic upper bound on $T(n)$. We write $T(n) = O(f(n))$.

As the figure shows, we look for a function $f(n)$ such that, as $n$ tends to infinity, $T(n)$ and $f(n)$ have the same order of growth, up to a constant factor $c$.

![Asymptotic upper bound of a function](/learn/hello-algo/img/en/computational-complexity-asymptotic-upper-bound.webp)

## Estimating time complexity

An asymptotic upper bound may feel abstract at first. Start with the estimation procedure. Its mathematical meaning will become clearer with practice.

By definition, once we have identified $f(n)$, we can write the time complexity as $O(f(n))$. How do we find the upper bound $f(n)$? First count the operations, then determine their asymptotic upper bound.

### Step 1: Count the operations

We can go through the code line by line, from top to bottom. Since the constant $c$ in $c \cdot f(n)$ can be arbitrarily large, **we can ignore constant factors and constant terms in the operation count $T(n)$**. This gives us a few shortcuts.

1. **Ignore the constant terms in $T(n)$**. They are independent of $n$, so they do not affect time complexity.
2. **Drop constant factors**. For example, for a loop running $2n$ or $5n + 1$ times, we can simplify the count to $n$. The coefficient of $n$ does not change the time complexity.
3. **Multiply counts for nested loops**. The total number of operations is the product of the outer and inner loop counts. Apply shortcuts `1.` and `2.` to each loop separately.

Let's use these shortcuts to count operations in a function:

```c
void algorithm(int n) {
    int a = 1;  // +0 (shortcut 1)
    a = a + n;  // +0 (shortcut 1)
    // +n (shortcut 2)
    for (int i = 0; i < 5 * n + 1; i++) {
        printf("%d", 0);
    }
    // +n*n (shortcut 3)
    for (int i = 0; i < 2 * n; i++) {
        for (int j = 0; j < n + 1; j++) {
            printf("%d", 0);
        }
    }
}
```

<details><summary>Python</summary>

```python
def algorithm(n: int):
    a = 1      # +0 (shortcut 1)
    a = a + n  # +0 (shortcut 1)
    # +n (shortcut 2)
    for i in range(5 * n + 1):
        print(0)
    # +n*n (shortcut 3)
    for i in range(2 * n):
        for j in range(n + 1):
            print(0)
```

</details>

The formulas below give the full count and the simplified count. Both yield the same time complexity, $O(n^2)$.

$$
\begin{aligned}
T(n) & = 2n(n + 1) + (5n + 1) + 2 & \text{Full count (-.-|||)} \newline
& = 2n^2 + 7n + 3 \newline
T(n) & = n^2 + n & \text{Shortcut count (o.O)}
\end{aligned}
$$

### Step 2: Determine the asymptotic upper bound

**The highest-order term in $T(n)$ determines the time complexity**. As $n$ tends to infinity, this term dominates and we can disregard the others.

The table gives some examples. A few coefficients are deliberately exaggerated to show that even a huge coefficient cannot change the order of growth. As $n$ tends to infinity, those constants cease to matter.

**Table: Operation counts and their time complexities**

| Operation count $T(n)$        | Time complexity $O(f(n))$ |
| ---------------------- | -------------------- |
| $100000$               | $O(1)$               |
| $3n + 2$               | $O(n)$               |
| $2n^2 + 3n + 2$        | $O(n^2)$             |
| $n^3 + 10000n^2$       | $O(n^3)$             |
| $2^n + 10000n^{10000}$ | $O(2^n)$             |

## Common growth rates

For input size $n$, the figure below shows common time complexities in increasing order.

$$
\begin{aligned}
& O(1) < O(\log n) < O(n) < O(n \log n) < O(n^2) < O(2^n) < O(n!) \newline
& \text{constant} < \text{logarithmic} < \text{linear} < \text{linearithmic} < \text{quadratic} < \text{exponential} < \text{factorial}
\end{aligned}
$$

![Common time complexities](/learn/hello-algo/img/en/computational-complexity-time-complexity-common-types.webp)

### Constant time $O(1)$

In constant time, the operation count is independent of input size $n$. It stays the same as $n$ changes.

In the following function, the operation count `size` may be large, but it is independent of the input size $n$. The time complexity is therefore still $O(1)$:

```c
/* Constant time */
int constant(int n) {
    int count = 0;
    int size = 100000;
    for (int i = 0; i < size; i++) {
        count++;
    }
    return count;
}
```

<details><summary>Python</summary>

```python
def constant(n: int) -> int:
    """Constant time"""
    count = 0
    size = 100000
    for _ in range(size):
        count += 1
    return count
```

</details>

### Linear time $O(n)$

In linear time, the operation count grows linearly with input size $n$. This often happens in a single loop:

```c
/* Linear time */
int linear(int n) {
    int count = 0;
    for (int i = 0; i < n; i++) {
        count++;
    }
    return count;
}
```

<details><summary>Python</summary>

```python
def linear(n: int) -> int:
    """Linear time"""
    count = 0
    for _ in range(n):
        count += 1
    return count
```

</details>

Traversing an array or a linked list takes $O(n)$ time, where $n$ is the length of the array or list:

```c
/* Linear time (array traversal) */
int arrayTraversal(int *nums, int n) {
    int count = 0;
    // The iteration count is proportional to the array length
    for (int i = 0; i < n; i++) {
        count++;
    }
    return count;
}
```

<details><summary>Python</summary>

```python
def array_traversal(nums: list[int]) -> int:
    """Linear time (array traversal)"""
    count = 0
    # The iteration count is proportional to the array length
    for num in nums:
        count += 1
    return count
```

</details>

Notice that **the meaning of input size $n$ depends on the type of input**. In the first example, the variable $n$ itself gives the size. In the second, the size is the array length $n$.

### Quadratic time $O(n^2)$

In quadratic time, the operation count grows with the square of the input size $n$. This often happens in nested loops. Here the outer loop runs $O(n)$ times, as does the inner loop on each pass, giving an overall time complexity of $O(n^2)$:

```c
/* Quadratic time */
int quadratic(int n) {
    int count = 0;
    // The iteration count grows quadratically with input size n
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            count++;
        }
    }
    return count;
}
```

<details><summary>Python</summary>

```python
def quadratic(n: int) -> int:
    """Quadratic time"""
    count = 0
    # The iteration count grows quadratically with input size n
    for i in range(n):
        for j in range(n):
            count += 1
    return count
```

</details>

The figure compares constant, linear, and quadratic time.

![Constant, linear, and quadratic time complexity](/learn/hello-algo/img/en/computational-complexity-time-complexity-constant-linear-quadratic.webp)

In bubble sort, for example, the outer loop runs $n - 1$ times. The inner loop runs $n-1$, $n-2$, $\dots$, $2$, and $1$ times on successive passes, averaging $n / 2$ iterations. The time complexity is therefore $O((n - 1) n / 2) = O(n^2)$:

```c
/* Quadratic time (bubble sort) */
int bubbleSort(int *nums, int n) {
    int count = 0; // Counter
    // Outer loop: the unsorted range is the closed interval [0, i]
    for (int i = n - 1; i > 0; i--) {
        // Inner loop: swap adjacent elements to move the largest in [0, i] to index i
        for (int j = 0; j < i; j++) {
            if (nums[j] > nums[j + 1]) {
                // Swap nums[j] and nums[j + 1]
                int tmp = nums[j];
                nums[j] = nums[j + 1];
                nums[j + 1] = tmp;
                count += 3; // Swapping two elements takes 3 elementary operations
            }
        }
    }
    return count;
}
```

<details><summary>Python</summary>

```python
def bubble_sort(nums: list[int]) -> int:
    """Quadratic time (bubble sort)"""
    count = 0  # Counter
    # Outer loop: the unsorted range is the closed interval [0, i]
    for i in range(len(nums) - 1, 0, -1):
        # Inner loop: swap adjacent elements to move the largest in [0, i] to index i
        for j in range(i):
            if nums[j] > nums[j + 1]:
                # Swap nums[j] and nums[j + 1]
                tmp: int = nums[j]
                nums[j] = nums[j + 1]
                nums[j + 1] = tmp
                count += 3  # Swapping two elements takes 3 elementary operations
    return count
```

</details>

### Exponential time $O(2^n)$

Cell division is a familiar example of exponential growth. Start with $1$ cell. After one round of division there are $2$ cells, after two rounds there are $4$, and after $n$ rounds there are $2^n$.

The figure and code below simulate cell division in $O(2^n)$ time. The input $n$ is the number of rounds of division. The return value `count` is the total number of individual divisions.

```c
/* Exponential time (iterative) */
int exponential(int n) {
    int count = 0;
    int bas = 1;
    // Each cell divides in two per round, giving 1, 2, 4, 8, ..., 2^(n-1)
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < bas; j++) {
            count++;
        }
        bas *= 2;
    }
    // count = 1 + 2 + 4 + 8 + .. + 2^(n-1) = 2^n - 1
    return count;
}
```

<details><summary>Python</summary>

```python
def exponential(n: int) -> int:
    """Exponential time (iterative)"""
    count = 0
    base = 1
    # Each cell divides in two per round, giving 1, 2, 4, 8, ..., 2^(n-1)
    for _ in range(n):
        for _ in range(base):
            count += 1
        base *= 2
    # count = 1 + 2 + 4 + 8 + .. + 2^(n-1) = 2^n - 1
    return count
```

</details>

![Exponential time complexity](/learn/hello-algo/img/en/computational-complexity-time-complexity-exponential.webp)

Exponential time often arises in recursive algorithms. For example, the following function branches in two at each recursive step, stopping after $n$ levels:

```c
/* Exponential time (recursive) */
int expRecur(int n) {
    if (n == 1)
        return 1;
    return expRecur(n - 1) + expRecur(n - 1) + 1;
}
```

<details><summary>Python</summary>

```python
def exp_recur(n: int) -> int:
    """Exponential time (recursive)"""
    if n == 1:
        return 1
    return exp_recur(n - 1) + exp_recur(n - 1) + 1
```

</details>

Exponential growth is very fast. It is common in exhaustive methods such as brute-force search and backtracking. For large inputs, exponential time is prohibitive. Such problems usually call for an approach such as dynamic programming or a greedy algorithm.

### Logarithmic time $O(\log n)$

Logarithmic growth is the reverse side of exponential growth. Suppose the input size is $n$ and each iteration halves what remains. The number of iterations is $\log_2 n$, the inverse function of $2^n$.

The figure and code below illustrate repeated halving. The time complexity is $O(\log_2 n)$, usually written $O(\log n)$:

```c
/* Logarithmic time (iterative) */
int logarithmic(int n) {
    int count = 0;
    while (n > 1) {
        n = n / 2;
        count++;
    }
    return count;
}
```

<details><summary>Python</summary>

```python
def logarithmic(n: int) -> int:
    """Logarithmic time (iterative)"""
    count = 0
    while n > 1:
        n = n / 2
        count += 1
    return count
```

</details>

![Logarithmic time complexity](/learn/hello-algo/img/en/computational-complexity-time-complexity-logarithmic.webp)

Like exponential time, logarithmic time often occurs in recursive functions. The following code produces a recursion tree of height $\log_2 n$:

```c
/* Logarithmic time (recursive) */
int logRecur(int n) {
    if (n <= 1)
        return 0;
    return logRecur(n / 2) + 1;
}
```

<details><summary>Python</summary>

```python
def log_recur(n: int) -> int:
    """Logarithmic time (recursive)"""
    if n <= 1:
        return 0
    return log_recur(n / 2) + 1
```

</details>

Logarithmic time is common in divide-and-conquer algorithms that split problems into smaller, simpler pieces. It grows slowly and is an attractive time complexity, second only to constant time among the common growth rates.

> **What is the base of the logarithm in $O(\log n)$?**
>
> More precisely, dividing the size by $m$ at each step gives time complexity $O(\log_m n)$. The change-of-base formula shows why using a different base gives the same time complexity:
>
> $$
> O(\log_m n) = O(\log_k n / \log_k m) = O(\log_k n)
> $$
>
> In other words, we can change the base $m$ without affecting complexity. We usually omit the base $m$ and write logarithmic time as $O(\log n)$.

### Linearithmic time $O(n \log n)$

Linearithmic time often arises in nested loops where the two loop counts have orders $O(\log n)$ and $O(n)$. Here is the corresponding code:

```c
/* Linearithmic time */
int linearLogRecur(int n) {
    if (n <= 1)
        return 1;
    int count = linearLogRecur(n / 2) + linearLogRecur(n / 2);
    for (int i = 0; i < n; i++) {
        count++;
    }
    return count;
}
```

<details><summary>Python</summary>

```python
def linear_log_recur(n: int) -> int:
    """Linearithmic time"""
    if n <= 1:
        return 1
    # Split in two, halving the subproblem size
    count = linear_log_recur(n // 2) + linear_log_recur(n // 2)
    # The current subproblem takes n operations
    for _ in range(n):
        count += 1
    return count
```

</details>

The figure shows another way linearithmic time arises. Each level of the binary tree accounts for $n$ operations, and the tree has $\log_2 n + 1$ levels. This gives a time complexity of $O(n \log n)$.

![Linearithmic time complexity](/learn/hello-algo/img/en/computational-complexity-time-complexity-logarithmic-linear.webp)

Widely used sorting algorithms such as quicksort, merge sort, and heapsort typically take $O(n \log n)$ time.

### Factorial time $O(n!)$

Factorial growth arises when we enumerate permutations. Given $n$ distinct elements, the number of possible orderings is:

$$
n! = n \times (n - 1) \times (n - 2) \times \dots \times 2 \times 1
$$

This count is usually computed recursively. In the figure and code below, there are $n$ choices at the first level, then $n - 1$ branches from each choice at the second, and so on. Branching stops at level $n$:

```c
/* Factorial time (recursive) */
int factorialRecur(int n) {
    if (n == 0)
        return 1;
    int count = 0;
    for (int i = 0; i < n; i++) {
        count += factorialRecur(n - 1);
    }
    return count;
}
```

<details><summary>Python</summary>

```python
def factorial_recur(n: int) -> int:
    """Factorial time (recursive)"""
    if n == 0:
        return 1
    count = 0
    # Split one problem into n subproblems
    for _ in range(n):
        count += factorial_recur(n - 1)
    return count
```

</details>

![Factorial time complexity](/learn/hello-algo/img/en/computational-complexity-time-complexity-factorial.webp)

Since $n! > 2^n$ for every $n \geq 4$, factorial growth is even faster than exponential growth and is also prohibitive for large $n$.

## Worst-case, best-case, and average-case time complexity

**An algorithm's time efficiency often depends on the distribution of its inputs**. Suppose we are given an array `nums` of length $n$. The array `nums` contains each number from $1$ through $n$ exactly once, in random order. Our task is to return the index of $1$. Consider these cases.

- When `nums = [?, ?, ..., 1]`, the last element is $1$ and we must traverse the whole array. **The worst-case time complexity is $O(n)$**.
- When `nums = [1, ?, ?, ...]`, the first element is $1$. We can stop immediately, regardless of the array length. **The best-case time complexity is $\Omega(1)$**.

Worst-case time complexity corresponds here to an asymptotic upper bound, expressed in big-$O$ notation. Correspondingly, the best case gives an asymptotic lower bound, expressed in $\Omega$ notation:

```c
/* Find the index of 1 in the array nums */
int findOne(int *nums, int n) {
    for (int i = 0; i < n; i++) {
        // Best case: 1 is the first element, so the search takes O(1) time
        // Worst case: 1 is the last element, so the search takes O(n) time
        if (nums[i] == 1)
            return i;
    }
    return -1;
}
```

<details><summary>Python</summary>

```python
def find_one(nums: list[int]) -> int:
    """Find the index of 1 in the array nums"""
    for i in range(len(nums)):
        # Best case: 1 is the first element, so the search takes O(1) time
        # Worst case: 1 is the last element, so the search takes O(n) time
        if nums[i] == 1:
            return i
    return -1
```

</details>

We rarely use best-case time complexity in practice. The best case usually has a very low probability, so it can give a misleading impression. **Worst-case time complexity is more useful because it gives us a bound we can count on** when choosing an algorithm.

In the example above, only particular input arrangements yield the best and worst cases. These arrangements may be unlikely, so neither case necessarily represents the algorithm's usual efficiency. **Average-case time complexity describes efficiency on random inputs**. Here we express it in $\Theta$ notation.

For some algorithms, the average case under a random input distribution is easy to estimate. In the shuffled array above, $1$ is equally likely to appear at any index. The loop therefore runs about half the array length, $n / 2$, on average, giving an average-case time complexity of $\Theta(n / 2) = \Theta(n)$.

For more complex algorithms, finding the average time complexity is often difficult because the overall mathematical expectation under the input distribution is hard to calculate. In such cases we usually evaluate the algorithm by its worst-case time complexity.

> **Why do we so rarely see $\Theta$ notation?**
>
> Perhaps because big-$O$ is so easy to say, we often use it when discussing average-case time complexity. Strictly speaking, this usage lacks precision. In this book and other material, read a statement such as “average time complexity $O(n)$” as $\Theta(n)$ in this context.
