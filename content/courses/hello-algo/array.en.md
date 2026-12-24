# Arrays

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

![Arrays and linked lists](/learn/hello-algo/img/en/chapter-array-and-linkedlist.webp)

> Imagine the world of data structures as a solid brick wall.
>
> The bricks of an array lie in neat rows, each pressed against the next. The bricks of a linked list are scattered, joined by vines that wind freely through the gaps.

An <u>array</u> is a linear data structure that stores elements of the same type in contiguous memory. An element's position in the array is its <u>index</u>. The figure below shows how the elements are indexed and stored.

![An array and its memory layout](/learn/hello-algo/img/en/array-and-linkedlist-array-definition.webp)

## Common array operations

### Initializing an array

Depending on what we need, we can create an array with or without specifying initial values. When no initial values are supplied, most programming languages initialize the elements to $0$:

```c
/* Initialize the array */
int arr[5] = {0}; // { 0, 0, 0, 0, 0 }
int nums[] = {1, 3, 2, 5, 4};
```

<details><summary>Python</summary>

```python
# Initialize the array
arr: list[int] = [0] * 5  # [ 0, 0, 0, 0, 0 ]
nums: list[int] = [1, 3, 2, 5, 4]
```

</details>

### Accessing an element

Because array elements occupy contiguous memory, their addresses are easy to calculate. Given the base address of the array (the address of its first element) and the index of an element, we can use the formula below to calculate that element's address and access it directly.

![Calculating the memory address of an array element](/learn/hello-algo/img/en/array-and-linkedlist-array-memory-location-calculation.webp)

In the figure, the first element has index $0$. That may seem surprising if counting from $1$ feels more natural. The address formula explains why: **an index is essentially an offset from the base address, measured in elements**. The first element's offset is $0$, so its index is naturally $0$.

Array access is efficient. We can access any element at random in $O(1)$ time.

```c
/* Access a random element */
int randomAccess(int *nums, int size) {
    // Pick a random index in [0, size)
    int randomIndex = rand() % size;
    // Get and return the element at that index
    int randomNum = nums[randomIndex];
    return randomNum;
}
```

<details><summary>Python</summary>

```python
def random_access(nums: list[int]) -> int:
    """Access a random element"""
    # Pick a random index in [0, len(nums)-1]
    random_index = random.randint(0, len(nums) - 1)
    # Get and return the element at that index
    random_num = nums[random_index]
    return random_num
```

</details>

### Inserting an element

Array elements sit right next to one another in memory, with no room between them for additional data. To insert an element in the middle, shift the elements from the insertion point onward one position to the right, then write the new element at the desired index, as shown below.

![Inserting an element into an array](/learn/hello-algo/img/en/array-and-linkedlist-array-insert-element.webp)

Because the array has a fixed length, inserting an element this way necessarily “loses” the element previously in its last slot. We will discuss a solution in the section on lists.

```c
/* Insert num at the specified array index */
void insert(int *nums, int size, int num, int index) {
    // Shift the elements from index onward one position to the right
    for (int i = size - 1; i > index; i--) {
        nums[i] = nums[i - 1];
    }
    // Store num at the specified index
    nums[index] = num;
}
```

<details><summary>Python</summary>

```python
def insert(nums: list[int], num: int, index: int):
    """Insert num at the specified array index"""
    # Shift the elements from index onward one position to the right
    for i in range(len(nums) - 1, index, -1):
        nums[i] = nums[i - 1]
    # Store num at the specified index
    nums[index] = num
```

</details>

### Removing an element

Similarly, to remove the element at index $i$, shift every element after $i$ one position to the left, as shown below.

![Removing an element from an array](/learn/hello-algo/img/en/array-and-linkedlist-array-remove-element.webp)

After removal, the value left in the last slot is no longer meaningful, so there is no need to change it explicitly.

```c
/* Remove the element at the specified index */
// Note: stdio.h already uses the name remove
void removeItem(int *nums, int size, int index) {
    // Shift all elements after index one position to the left
    for (int i = index; i < size - 1; i++) {
        nums[i] = nums[i + 1];
    }
}
```

<details><summary>Python</summary>

```python
def remove(nums: list[int], index: int):
    """Remove the element at the specified index"""
    # Shift all elements after index one position to the left
    for i in range(index, len(nums) - 1):
        nums[i] = nums[i + 1]
```

</details>

Insertion and removal in an array have the following drawbacks.

- **High time complexity.** Insertion and removal both take $O(n)$ time on average, where $n$ is the array length.
- **Loss of elements.** Because an array's length is fixed, insertion loses any element shifted beyond its bounds.
- **Wasted memory.** We can allocate a longer array and use only its first few slots. Then any trailing values lost during insertion are insignificant, but the unused slots waste memory.

### Traversing an array

Most programming languages let us traverse an array by index or iterate directly over its elements:

```c
/* Traverse the array */
void traverse(int *nums, int size) {
    int count = 0;
    // Traverse the array by index
    for (int i = 0; i < size; i++) {
        count += nums[i];
    }
}
```

<details><summary>Python</summary>

```python
def traverse(nums: list[int]):
    """Traverse the array"""
    count = 0
    # Traverse the array by index
    for i in range(len(nums)):
        count += nums[i]
    # Iterate directly over the array elements
    for num in nums:
        count += num
    # Iterate over indices and elements together
    for i, num in enumerate(nums):
        count += nums[i]
        count += num
```

</details>

### Finding an element

To find a given element, traverse the array and compare each value to the target. When a value matches, report its index.

Because an array is a linear data structure, this search is called a linear search.

```c
/* Find a given element in the array */
int find(int *nums, int size, int target) {
    for (int i = 0; i < size; i++) {
        if (nums[i] == target)
            return i;
    }
    return -1;
}
```

<details><summary>Python</summary>

```python
def find(nums: list[int], target: int) -> int:
    """Find a given element in the array"""
    for i in range(len(nums)):
        if nums[i] == target:
            return i
    return -1
```

</details>

### Growing an array

In a complex system, a program can rarely guarantee that the memory immediately after an array is available, so it cannot safely extend the array in place. In most programming languages, **an array has a fixed length**.

To grow an array, create a larger one and copy the original elements into it in order. This takes $O(n)$ time and can be slow for very large arrays. Here is the code:

```c
/* Extend the array */
int *extend(int *nums, int size, int enlarge) {
    // Initialize an array with the new length
    int *res = (int *)malloc(sizeof(int) * (size + enlarge));
    // Copy all elements from the original array into the new array
    for (int i = 0; i < size; i++) {
        res[i] = nums[i];
    }
    // Initialize the extra space
    for (int i = size; i < size + enlarge; i++) {
        res[i] = 0;
    }
    // Return the new, longer array
    return res;
}
```

<details><summary>Python</summary>

```python
def extend(nums: list[int], enlarge: int) -> list[int]:
    """Extend the array"""
    # Initialize an array with the new length
    res = [0] * (len(nums) + enlarge)
    # Copy all elements from the original array into the new array
    for i in range(len(nums)):
        res[i] = nums[i]
    # Return the new, longer array
    return res
```

</details>

## Advantages and limitations of arrays

An array's elements occupy contiguous memory and have the same type. Knowing these properties in advance lets the system optimize operations on the data.

- **Space efficiency.** An array allocates a contiguous block of memory for its data, without extra structural overhead.
- **Random access.** An array provides access to any element in $O(1)$ time.
- **Cache locality.** When the computer accesses an array element, it also caches nearby data. Later operations on those elements can run faster by using the cache.

Contiguous storage also has limitations.

- **Costly insertion and removal.** When an array holds many elements, inserting or removing one can require shifting many others.
- **Fixed length.** An array's length is fixed at initialization. Growing it requires copying all its data into a new array, which is expensive.
- **Wasted space.** If an array is larger than needed, the extra space goes unused.

## Common uses of arrays

Arrays are a fundamental, widely used data structure. Many algorithms operate on them, and many more complex data structures are built from them.

- **Random access.** To draw random samples, store the data in an array and generate a sequence of random indices to select the samples.
- **Sorting and searching.** Arrays are the most common data structure for sorting and searching. Quicksort, merge sort, and binary search, for example, operate primarily on arrays.
- **Lookup tables.** An array can serve as a lookup table when we need to find an element or its associated value quickly. For example, to map characters to ASCII codes, use the character's ASCII value as the index and store the associated element at that position.
- **Machine learning.** Neural networks rely heavily on linear algebra operations involving vectors, matrices, and tensors, all of which are represented as arrays. Arrays are the most widely used data structure in neural network programming.
- **Implementing data structures.** Arrays can implement stacks, queues, hash tables, heaps, graphs, and more. For example, the adjacency matrix of a graph is a two-dimensional array.
