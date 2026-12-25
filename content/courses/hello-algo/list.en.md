# Lists

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

A <u>list</u> is an abstract data structure representing an ordered collection of elements. It supports access, updates, insertion, removal, and traversal without requiring the user to manage capacity limits. A list can be implemented with a linked list or an array.

- A linked list naturally serves as a list: we can insert, remove, find, and update elements, and it can grow dynamically as needed.
- An array also supports insertion, removal, lookup, and updates. Its fixed length, however, makes it a list with a length limit.

When a list is backed by an array, **the array's fixed length makes the list less practical**. We usually do not know in advance how much data we will store, so choosing a suitable length is difficult. Too short, and the list may not meet our needs. Too long, and it wastes memory.

We can solve this problem by implementing the list with a <u>dynamic array</u>. It preserves the advantages of an array and can grow while the program is running.

In fact, **many programming languages provide lists backed by dynamic arrays in their standard libraries**. Examples include Python's `list`, Java's `ArrayList`, C++'s `vector`, and C#'s `List`. In the discussion that follows, we use “list” and “dynamic array” interchangeably.

## Common list operations

### Initializing a list

We generally initialize a list in one of two ways: with or without initial values.

```c
// C has no built-in dynamic array
```

<details><summary>Python</summary>

```python
# Initialize the list
# Without initial values
empty_nums: list[int] = []
# With initial values
nums: list[int] = [1, 3, 2, 5, 4]
```

</details>

### Accessing an element

Because the list is backed by an array, accessing or updating an element is efficient and takes $O(1)$ time.

```c
// C has no built-in dynamic array
```

<details><summary>Python</summary>

```python
# Access an element
x: int = nums[1]  # Access the element at index 1

# Update an element
nums[1] = 0  # Set the element at index 1 to 0
```

</details>

### Inserting and removing elements

Unlike a fixed-length array, a list lets us add or remove elements freely. Appending an element takes $O(1)$ time amortized, while insertion and removal still have the same $O(n)$ time complexity as in an array.

```c
// C has no built-in dynamic array
```

<details><summary>Python</summary>

```python
# Clear the list
nums.clear()

# Append an element
nums.append(1)
nums.append(3)
nums.append(2)
nums.append(5)
nums.append(4)

# Insert an element in the middle
nums.insert(3, 6)  # Insert 6 at index 3

# Remove an element
nums.pop(3)  # Remove the element at index 3
```

</details>

### Traversing a list

As with an array, we can traverse a list by index or iterate directly over its elements.

```c
// C has no built-in dynamic array
```

<details><summary>Python</summary>

```python
# Traverse the list by index
count = 0
for i in range(len(nums)):
    count += nums[i]

# Iterate directly over the list elements
for num in nums:
    count += num
```

</details>

### Concatenating lists

Given another list `nums1`, we can append its contents to the end of the original list.

```c
// C has no built-in dynamic array
```

<details><summary>Python</summary>

```python
# Concatenate two lists
nums1 = [6, 8, 7, 10, 9]
nums += nums1  # Append nums1 to nums
```

</details>

### Sorting a list

Once we sort a list, we can apply binary search and two-pointer algorithms, both common in array problems.

```c
// C has no built-in dynamic array
```

<details><summary>Python</summary>

```python
# Sort the list
nums.sort()  # After sorting, the list elements are in ascending order
```

</details>

## Implementing a list

Many languages, including Java, C++, and Python, provide lists. Their implementations are complex and their parameters, such as initial capacity and growth factor, are carefully chosen. You can explore these choices in the source code.

To see how a list works, let's implement a simple one. The design has three main parts.

- **Initial capacity.** Choose a reasonable initial capacity for the array. In this example, we use 10.
- **Element count.** Declare a variable `size` to track the current number of elements and update it whenever an element is inserted or removed. It tells us where the list ends and whether the array needs to grow.
- **Capacity growth.** If the list is full when we insert an element, it needs more space. Create a larger array using the growth factor and move all current elements into it in order. In this example, we double the capacity each time.

```c
/* List class */
typedef struct {
    int *arr;        // Array that stores the list elements
    int capacity;    // List capacity
    int size;        // List size
    int extendRatio; // Factor by which the list capacity grows
} MyList;

void extendCapacity(MyList *nums);

/* Constructor */
MyList *newMyList() {
    MyList *nums = malloc(sizeof(MyList));
    nums->capacity = 10;
    nums->arr = malloc(sizeof(int) * nums->capacity);
    nums->size = 0;
    nums->extendRatio = 2;
    return nums;
}

/* Destructor */
void delMyList(MyList *nums) {
    free(nums->arr);
    free(nums);
}

/* Get the list length */
int size(MyList *nums) {
    return nums->size;
}

/* Get the list capacity */
int capacity(MyList *nums) {
    return nums->capacity;
}

/* Access an element */
int get(MyList *nums, int index) {
    assert(index >= 0 && index < nums->size);
    return nums->arr[index];
}

/* Update an element */
void set(MyList *nums, int index, int num) {
    assert(index >= 0 && index < nums->size);
    nums->arr[index] = num;
}

/* Append an element */
void add(MyList *nums, int num) {
    if (size(nums) == capacity(nums)) {
        extendCapacity(nums); // Increase capacity
    }
    nums->arr[size(nums)] = num;
    nums->size++;
}

/* Insert an element in the middle */
void insert(MyList *nums, int index, int num) {
    assert(index >= 0 && index < size(nums));
    // Increase capacity when the elements would no longer fit
    if (size(nums) == capacity(nums)) {
        extendCapacity(nums); // Increase capacity
    }
    for (int i = size(nums); i > index; --i) {
        nums->arr[i] = nums->arr[i - 1];
    }
    nums->arr[index] = num;
    nums->size++;
}

/* Remove an element */
// Note: stdio.h already uses the name remove
int removeItem(MyList *nums, int index) {
    assert(index >= 0 && index < size(nums));
    int num = nums->arr[index];
    for (int i = index; i < size(nums) - 1; i++) {
        nums->arr[i] = nums->arr[i + 1];
    }
    nums->size--;
    return num;
}

/* Increase the list capacity */
void extendCapacity(MyList *nums) {
    // Allocate space first
    int newCapacity = capacity(nums) * nums->extendRatio;
    int *extend = (int *)malloc(sizeof(int) * newCapacity);
    int *temp = nums->arr;

    // Copy the old data into the new space
    for (int i = 0; i < size(nums); i++)
        extend[i] = nums->arr[i];

    // Free the old storage
    free(temp);

    // Use the new storage
    nums->arr = extend;
    nums->capacity = newCapacity;
}

/* Convert the list to an array for printing */
int *toArray(MyList *nums) {
    return nums->arr;
}
```

<details><summary>Python</summary>

```python
class MyList:
    """List class"""

    def __init__(self):
        """Constructor"""
        self._capacity: int = 10  # List capacity
        self._arr: list[int] = [0] * self._capacity  # Array that stores the list elements
        self._size: int = 0  # List length (current number of elements)
        self._extend_ratio: int = 2  # Factor by which the list capacity grows

    def size(self) -> int:
        """Get the list length (current number of elements)"""
        return self._size

    def capacity(self) -> int:
        """Get the list capacity"""
        return self._capacity

    def get(self, index: int) -> int:
        """Access an element"""
        # Throw an exception if the index is out of bounds, here and below
        if index < 0 or index >= self._size:
            raise IndexError("Index out of bounds")
        return self._arr[index]

    def set(self, num: int, index: int):
        """Update an element"""
        if index < 0 or index >= self._size:
            raise IndexError("Index out of bounds")
        self._arr[index] = num

    def add(self, num: int):
        """Append an element"""
        # Increase capacity when the elements would no longer fit
        if self.size() == self.capacity():
            self.extend_capacity()
        self._arr[self._size] = num
        self._size += 1

    def insert(self, num: int, index: int):
        """Insert an element in the middle"""
        if index < 0 or index >= self._size:
            raise IndexError("Index out of bounds")
        # Increase capacity when the elements would no longer fit
        if self._size == self.capacity():
            self.extend_capacity()
        # Shift the elements from index onward one position to the right
        for j in range(self._size - 1, index - 1, -1):
            self._arr[j + 1] = self._arr[j]
        self._arr[index] = num
        # Update the element count
        self._size += 1

    def remove(self, index: int) -> int:
        """Remove an element"""
        if index < 0 or index >= self._size:
            raise IndexError("Index out of bounds")
        num = self._arr[index]
        # Shift the elements after index one position to the left
        for j in range(index, self._size - 1):
            self._arr[j] = self._arr[j + 1]
        # Update the element count
        self._size -= 1
        # Return the removed element
        return num

    def extend_capacity(self):
        """Increase the list capacity"""
        # Create an array _extend_ratio times as long and copy the original array into it
        self._arr = self._arr + [0] * self.capacity() * (self._extend_ratio - 1)
        # Update the list capacity
        self._capacity = len(self._arr)

    def to_array(self) -> list[int]:
        """Return the list up to its current length"""
        return self._arr[: self._size]
```

</details>
