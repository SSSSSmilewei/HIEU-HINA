# Radix sort

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

The previous section introduced counting sort, which works well when the number of elements $n$ is large but the range of values $m$ is small. Suppose we need to sort $n = 10^6$ student IDs, each $8$ digits long. The range of values, $m = 10^8$, is so large that counting sort would require a great deal of memory. Radix sort avoids this problem.

<u>Radix sort</u> shares counting sort's basic idea of using counts to order elements. It also takes advantage of place value: sorting by one digit at a time, in succession, produces the final sorted order.

## How the algorithm works

For the student IDs, number the digits from $1$ at the least significant end to $8$ at the most significant end. The figure below shows how radix sort proceeds.

1. Initialize the digit position $k = 1$.
2. Apply counting sort to digit $k$ of the student IDs. The IDs are now in ascending order by digit $k$.
3. Increase $k$ by $1$ and return to step `2.`. Stop after sorting by every digit.

![Radix sort procedure](/learn/hello-algo/img/en/sorting-radix-sort-overview.webp)

Let's look at the implementation. For a base-$d$ number $x$, we can obtain digit $k$, denoted by $x_k$, with the following formula:

$$
x_k = \lfloor\frac{x}{d^{k-1}}\rfloor \bmod d
$$

Here $\lfloor a \rfloor$ rounds the floating-point number $a$ down to an integer, and $\bmod \: d$ takes the remainder after division by $d$. For the student IDs, $d = 10$ and $k \in [1, 8]$.

We also need to adapt counting sort slightly so that it sorts numbers by digit $k$:

```c
/* Get digit k of num, where exp = 10^(k-1) */
int digit(int num, int exp) {
    // Passing exp instead of k avoids repeating the costly exponentiation here
    return (num / exp) % 10;
}

/* Counting sort by digit k of each element in nums */
void countingSortDigit(int nums[], int size, int exp) {
    // Decimal digits range from 0 to 9, so the bucket array needs 10 entries
    int *counter = (int *)malloc((sizeof(int) * 10));
    memset(counter, 0, sizeof(int) * 10); // Initialize to 0 so the memory can be freed later
    // Count the occurrences of digits 0 through 9
    for (int i = 0; i < size; i++) {
        // Let d be digit k of nums[i]
        int d = digit(nums[i], exp);
        // Count this occurrence of digit d
        counter[d]++;
    }
    // Compute prefix sums to convert counts into array positions
    for (int i = 1; i < 10; i++) {
        counter[i] += counter[i - 1];
    }
    // Traverse backward and use the bucket counts to place each element in res
    int *res = (int *)malloc(sizeof(int) * size);
    for (int i = size - 1; i >= 0; i--) {
        int d = digit(nums[i], exp);
        int j = counter[d] - 1; // Get the array index j for d
        res[j] = nums[i];       // Place the current element at index j
        counter[d]--;           // Decrement the count for d by 1
    }
    // Copy the result back into nums
    for (int i = 0; i < size; i++) {
        nums[i] = res[i];
    }
    // Free memory
    free(res);
    free(counter);
}

/* Radix sort */
void radixSort(int nums[], int size) {
    // Find the largest element to determine the maximum number of digits
    int max = INT32_MIN;
    for (int i = 0; i < size; i++) {
        if (nums[i] > max) {
            max = nums[i];
        }
    }
    // Work from the least significant digit to the most significant
    for (int exp = 1; max >= exp; exp *= 10)
        // Apply counting sort to the array elements by digit k
        // k = 1 -> exp = 1
        // k = 2 -> exp = 10
        // Here exp = 10^(k-1)
        countingSortDigit(nums, size, exp);
}
```

<details><summary>Python</summary>

```python
def digit(num: int, exp: int) -> int:
    """Get digit k of num, where exp = 10^(k-1)"""
    # Passing exp instead of k avoids repeating the costly exponentiation here
    return (num // exp) % 10

def counting_sort_digit(nums: list[int], exp: int):
    """Counting sort by digit k of each element in nums"""
    # Decimal digits range from 0 to 9, so the bucket array needs 10 entries
    counter = [0] * 10
    n = len(nums)
    # Count the occurrences of digits 0 through 9
    for i in range(n):
        d = digit(nums[i], exp)  # Let d be digit k of nums[i]
        counter[d] += 1  # Count this occurrence of digit d
    # Compute prefix sums to convert counts into array positions
    for i in range(1, 10):
        counter[i] += counter[i - 1]
    # Traverse backward and use the bucket counts to place each element in res
    res = [0] * n
    for i in range(n - 1, -1, -1):
        d = digit(nums[i], exp)
        j = counter[d] - 1  # Get the array index j for d
        res[j] = nums[i]  # Place the current element at index j
        counter[d] -= 1  # Decrement the count for d by 1
    # Copy the result back into nums
    for i in range(n):
        nums[i] = res[i]

def radix_sort(nums: list[int]):
    """Radix sort"""
    # Find the largest element to determine the maximum number of digits
    m = max(nums)
    # Work from the least significant digit to the most significant
    exp = 1
    while exp <= m:
        # Apply counting sort to the array elements by digit k
        # k = 1 -> exp = 1
        # k = 2 -> exp = 10
        # Here exp = 10^(k-1)
        counting_sort_digit(nums, exp)
        exp *= 10
```

</details>

> **Why start with the least significant digit?**
>
> Each pass takes precedence over the one before it. For example, if the first pass orders two elements as $a < b$ but the second orders them as $a > b$, the second order prevails. Since more significant digits have higher priority, sort by the less significant digits first.

## Algorithm properties

Compared with counting sort, radix sort handles a larger range of values, **provided that the data can be represented with a fixed number of digits and that this number is not too large**. For example, floating-point numbers are a poor fit here because their digit count $k$ can be so large that the time complexity satisfies $O(nk) \gg O(n^2)$.

- **Time complexity: $O(nk)$, nonadaptive**. Suppose there are $n$ elements in base $d$, each with at most $k$ digits. Counting sort takes $O(n + d)$ time for one digit, so sorting by all $k$ digits takes $O((n + d)k)$ time. Typically, $d$ and $k$ are both small and the time complexity approaches $O(n)$.
- **Space complexity: $O(n + d)$, out-of-place**. As in counting sort, radix sort uses an array `res` of length $n$ and an array `counter` of length $d$.
- **Stable**. If the counting sort used for each digit is stable, radix sort is stable too. If counting sort is unstable, radix sort may produce an incorrect result.
