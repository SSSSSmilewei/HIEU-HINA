# Using hashing to speed up a search

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

In algorithm problems, **replacing a linear search with a hash lookup often reduces time complexity**. Let’s work through an example.

> **Question**
>
> Given an integer array `nums` and a target value `target`, find two elements whose sum equals `target` and return their array indices. Any one solution will do.

## Linear search: Trading time for space

One approach is to check every possible pair. As the figure below shows, use two nested loops to test whether the two integers add up to `target`. If they do, return their indices.

![Solving two sum with linear search](/learn/hello-algo/img/en/searching-two-sum-brute-force.webp)

The following code implements the search:

```c
/* Method 1: Brute-force enumeration */
int *twoSumBruteForce(int *nums, int numsSize, int target, int *returnSize) {
    for (int i = 0; i < numsSize; ++i) {
        for (int j = i + 1; j < numsSize; ++j) {
            if (nums[i] + nums[j] == target) {
                int *res = malloc(sizeof(int) * 2);
                res[0] = i, res[1] = j;
                *returnSize = 2;
                return res;
            }
        }
    }
    *returnSize = 0;
    return NULL;
}
```

<details><summary>Python</summary>

```python
def two_sum_brute_force(nums: list[int], target: int) -> list[int]:
    """Method 1: Brute-force enumeration"""
    # Two nested loops take O(n^2) time
    for i in range(len(nums) - 1):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return [i, j]
    return []
```

</details>

This method takes $O(n^2)$ time and $O(1)$ space. It can be very slow on large inputs.

## Hash lookup: Trading space for time

Use a hash table with array elements as keys and their indices as values. Scan the array, performing the steps shown below at each iteration.

1. Check whether `target - nums[i]` is in the hash table. If it is, return the indices of the two elements immediately.
2. Add an entry with `nums[i]` as its key and index `i` as its value.

![Solving two sum with an auxiliary hash table](/learn/hello-algo/img/en/searching-two-sum-hashtable-step1.webp)

![two_sum_hashtable_step2](/learn/hello-algo/img/en/searching-two-sum-hashtable-step2.webp)

![two_sum_hashtable_step3](/learn/hello-algo/img/en/searching-two-sum-hashtable-step3.webp)

The implementation needs just one loop:

```c
/* Look up a hash table entry */
HashTable *find(HashTable *h, int key) {
    HashTable *tmp;
    HASH_FIND_INT(h, &key, tmp);
    return tmp;
}

/* Insert a hash table entry */
void insert(HashTable **h, int key, int val) {
    HashTable *t = find(*h, key);
    if (t == NULL) {
        HashTable *tmp = malloc(sizeof(HashTable));
        tmp->key = key, tmp->val = val;
        HASH_ADD_INT(*h, key, tmp);
    } else {
        t->val = val;
    }
}

/* Method 2: Auxiliary hash table */
int *twoSumHashTable(int *nums, int numsSize, int target, int *returnSize) {
    HashTable *hashtable = NULL;
    for (int i = 0; i < numsSize; i++) {
        HashTable *t = find(hashtable, target - nums[i]);
        if (t != NULL) {
            int *res = malloc(sizeof(int) * 2);
            res[0] = t->val, res[1] = i;
            *returnSize = 2;
            return res;
        }
        insert(&hashtable, nums[i], i);
    }
    *returnSize = 0;
    return NULL;
}
```

<details><summary>Python</summary>

```python
def two_sum_hash_table(nums: list[int], target: int) -> list[int]:
    """Method 2: Auxiliary hash table"""
    # The auxiliary hash table uses O(n) space
    dic = {}
    # A single loop takes O(n) time
    for i in range(len(nums)):
        if target - nums[i] in dic:
            return [dic[target - nums[i]], i]
        dic[nums[i]] = i
    return []
```

</details>

Hash lookup reduces the time complexity from $O(n^2)$ to $O(n)$, making the algorithm substantially faster.

The auxiliary hash table brings the space complexity to $O(n)$. **Even so, this method strikes a better balance between time and space, making it the optimal solution for this problem**.
