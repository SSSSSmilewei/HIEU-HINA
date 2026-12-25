# Bucket sort

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

The sorting algorithms we have seen so far are comparison sorts: they order elements by comparing them with one another. Their worst-case time complexity has a lower bound of $\Omega(n \log n)$. Next we will look at several non-comparison sorts that can run in linear time.

<u>Bucket sort</u> is a classic application of divide and conquer. It divides the data as evenly as possible among a series of ordered buckets, each covering a range of values. It then sorts each bucket separately and combines all the elements in bucket order.

## How the algorithm works

Consider an array of length $n$ whose elements are floating-point numbers in $[0, 1)$. The figure below shows how bucket sort works.

1. Initialize $k$ buckets and distribute the $n$ elements among those $k$ buckets.
2. Sort each bucket separately (here we use the language's built-in sorting function).
3. Combine the results in order, starting with the bucket for the smallest values.

![Bucket sort procedure](/learn/hello-algo/img/en/sorting-bucket-sort-overview.webp)

Here is the code:

```c
/* Bucket sort */
void bucketSort(float nums[], int n) {
    int k = n / 2;                                 // Initialize k = n/2 buckets
    int *sizes = malloc(k * sizeof(int));          // Track the size of each bucket
    float **buckets = malloc(k * sizeof(float *)); // Array of dynamic arrays (buckets)
    // Preallocate enough space for each bucket
    for (int i = 0; i < k; ++i) {
        buckets[i] = (float *)malloc(n * sizeof(float));
        sizes[i] = 0;
    }
    // 1. Distribute the array elements among the buckets
    for (int i = 0; i < n; ++i) {
        int idx = (int)(nums[i] * k);
        buckets[idx][sizes[idx]++] = nums[i];
    }
    // 2. Sort each bucket
    for (int i = 0; i < k; ++i) {
        qsort(buckets[i], sizes[i], sizeof(float), compare);
    }
    // 3. Combine the sorted buckets
    int idx = 0;
    for (int i = 0; i < k; ++i) {
        for (int j = 0; j < sizes[i]; ++j) {
            nums[idx++] = buckets[i][j];
        }
        // Free memory
        free(buckets[i]);
    }
}
```

<details><summary>Python</summary>

```python
def bucket_sort(nums: list[float]):
    """Bucket sort"""
    # Initialize k = n/2 buckets, expecting 2 elements per bucket
    k = len(nums) // 2
    buckets = [[] for _ in range(k)]
    # 1. Distribute the array elements among the buckets
    for num in nums:
        # For inputs in [0, 1), use num * k to map each value to an index in [0, k-1]
        i = int(num * k)
        # Add num to bucket i
        buckets[i].append(num)
    # 2. Sort each bucket
    for bucket in buckets:
        # Use the built-in sort or another sorting algorithm
        bucket.sort()
    # 3. Traverse the buckets to combine the results
    i = 0
    for bucket in buckets:
        for num in bucket:
            nums[i] = num
            i += 1
```

</details>

## Algorithm properties

Bucket sort is well suited to very large datasets. Suppose the input contains one million elements and the system has too little memory to load them all at once. We can distribute the data among 1,000 buckets, sort each bucket separately, and then combine the results.

- **Time complexity: $O(n + k)$**. If the elements are evenly distributed, each bucket holds $\frac{n}{k}$ elements. If sorting one bucket takes $O(\frac{n}{k} \log\frac{n}{k})$ time, sorting all the buckets takes $O(n \log\frac{n}{k})$ time. **As the number of buckets $k$ grows large, this approaches $O(n)$**. Combining the results requires visiting all buckets and elements, which takes $O(n + k)$ time. In the worst case, all the data lands in one bucket, and sorting it takes $O(n^2)$ time.
- **Space complexity: $O(n + k)$, out-of-place**. The algorithm needs extra space for $k$ buckets and a total of $n$ elements.
- Bucket sort is stable if the algorithm used to sort each bucket is stable.

## Distributing the elements evenly

In theory, bucket sort can run in $O(n)$ time. **The challenge is to distribute the elements evenly among the buckets**, since real data often has an uneven distribution. Suppose we want to divide all the products on Taobao evenly among 10 buckets by price. Many products cost less than 100 yuan, and very few cost more than 1,000 yuan. Dividing the price range into 10 equal intervals would give the buckets vastly different numbers of products.

To distribute the products more evenly, first choose rough boundaries and divide the data among 3 buckets. **Then split each crowded bucket into 3 more buckets, repeating until all buckets hold roughly the same number of elements**.

As the figure below shows, this method builds a recursion tree. The aim is to make the counts at the leaves as nearly equal as possible. You need not split the data into 3 buckets every time. Choose a split that suits the data.

![Splitting buckets recursively](/learn/hello-algo/img/en/sorting-scatter-in-buckets-recursively.webp)

If we know the probability distribution of product prices in advance, **we can use it to choose the price boundaries for each bucket**. We do not necessarily need to measure the distribution explicitly. A probability model that reflects the characteristics of the data can approximate it.

In the figure below, we assume that product prices follow a normal distribution. This lets us choose price intervals that distribute the products evenly among the buckets.

![Defining buckets from a probability distribution](/learn/hello-algo/img/en/sorting-scatter-in-buckets-distribution.webp)
