# Hash table

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

![Hash table](/learn/hello-algo/img/en/chapter-hashing.webp)

> In the world of computing, a hash table is like a librarian who knows the collection well.
>
> The librarian can work out a book’s call number and quickly find the book.

A <u>hash table</u>, also called a <u>hash map</u>, maps each `key` to its `value` for efficient lookup. Given a `key`, the table can retrieve the corresponding `value` in $O(1)$ time.

The figure below shows $n$ students, each with a name and a student ID. To look up a name by entering the corresponding ID, we can use the hash table shown.

![Abstract representation of a hash table](/learn/hello-algo/img/en/hashing-hash-table-lookup.webp)

Arrays and linked lists also support lookups. The table below compares their efficiency with that of a hash table.

- **Insertion**. Appending an element to the end of the array or linked list takes $O(1)$ time.
- **Lookup**. Since the array or linked list is unordered, finding a match may require scanning all the elements, taking $O(n)$ time.
- **Deletion**. First find the element, then remove it from the array or linked list. This takes $O(n)$ time.

**Table: Comparing element lookup efficiency**

|          | Array   | Linked list   | Hash table |
| -------- | ------ | ------ | ------ |
| Lookup | $O(n)$ | $O(n)$ | $O(1)$ |
| Insertion | $O(1)$ | $O(1)$ | $O(1)$ |
| Deletion | $O(n)$ | $O(n)$ | $O(1)$ |

As the table shows, **insertion, deletion, lookup, and update all take $O(1)$ time in a hash table**, making these operations highly efficient.

## Common hash table operations

Common operations include initializing a hash table, looking up a value, inserting a key-value pair, and deleting a pair. The following code illustrates these operations.

```c
// C does not provide a built-in hash table
```

<details><summary>Python</summary>

```python
# Initialize the hash table
hmap = dict[int, str]()

# Insert a key-value pair
# Insert the pair (key, value) into the hash table
hmap[12836] = "Xiao Ha"
hmap[15937] = "Xiao Luo"
hmap[16750] = "Xiao Suan"
hmap[13276] = "Xiao Fa"
hmap[10583] = "Xiao Ya"

# Look up a value
# Look up key in the hash table to get value
name: str = hmap[15937]

# Remove a key-value pair
# Remove the pair (key, value) from the hash table
hmap.pop(10583)
```

</details>

There are three common ways to iterate over a hash table: visit its key-value pairs, its keys, or its values. The following code shows all three.

```c
// C does not provide a built-in hash table
```

<details><summary>Python</summary>

```python
# Iterate over the hash table
# Iterate over key-value pairs (key->value)
for key, value in hmap.items():
    print(key, "->", value)

# Iterate over keys only
for key in hmap.keys():
    print(key)

# Iterate over values only
for val in hmap.values():
    print(val)
```

</details>

## A simple hash table implementation

Let’s start with the simplest case and **implement a hash table using only an array**. Each slot in the array is called a <u>bucket</u> and can hold one key-value pair. To look up a value, find the bucket for `key` and retrieve `value` from it.

How do we locate the bucket for a given `key`? We use a <u>hash function</u>, which maps a large input space to a smaller output space. In a hash table, the inputs are all possible values of `key`, and the outputs are the buckets (array indices). In other words, given a `key`, **the hash function tells us where the pair for that `key` is stored in the array**.

Given a `key`, the hash function performs two steps.

1. Compute a hash value using a hash algorithm `hash()`.
2. Take the hash value modulo `capacity`, the number of buckets (the array length). This gives the bucket for `key` at array index `index`.

```shell
index = hash(key) % capacity
```

We can then use `index` to access the corresponding bucket and retrieve `value`.

Suppose the array length is `capacity = 100` and the hash algorithm is `hash(key) = key`. Then the hash function is simply `key % 100`. The figure below shows how it works with a student ID as `key` and a name as `value`.

![How a hash function works](/learn/hello-algo/img/en/hashing-hash-function.webp)

The following code implements a simple hash table. We group `key` and `value` into a class called `Pair` to represent a key-value pair.

```c
/* Default hash table size */
#define MAX_SIZE 100

/* Key-value pair: int->string */
typedef struct {
    int key;
    char *val;
} Pair;

/* Collection of key-value pairs */
typedef struct {
    void *set;
    int len;
} MapSet;

/* Array-based hash table */
typedef struct {
    Pair *buckets[MAX_SIZE];
} ArrayHashMap;

/* Constructor */
ArrayHashMap *newArrayHashMap() {
    ArrayHashMap *hmap = malloc(sizeof(ArrayHashMap));
    for (int i=0; i < MAX_SIZE; i++) {
        hmap->buckets[i] = NULL;
    }
    return hmap;
}

/* Destructor */
void delArrayHashMap(ArrayHashMap *hmap) {
    for (int i = 0; i < MAX_SIZE; i++) {
        if (hmap->buckets[i] != NULL) {
            free(hmap->buckets[i]->val);
            free(hmap->buckets[i]);
        }
    }
    free(hmap);
}

/* Hash function */
int hashFunc(int key) {
    int index = key % MAX_SIZE;
    return index;
}

/* Look up a value */
const char *get(const ArrayHashMap *hmap, const int key) {
    int index = hashFunc(key);
    const Pair *Pair = hmap->buckets[index];
    if (Pair == NULL)
        return NULL;
    return Pair->val;
}

/* Insert a key-value pair */
void put(ArrayHashMap *hmap, const int key, const char *val) {
    Pair *pair = malloc(sizeof(Pair));
    pair->key = key;
    pair->val = malloc(strlen(val) + 1);
    strcpy(pair->val, val);

    int index = hashFunc(key);
    hmap->buckets[index] = pair;
}

/* Remove a key-value pair */
void removeItem(ArrayHashMap *hmap, const int key) {
    int index = hashFunc(key);
    free(hmap->buckets[index]->val);
    free(hmap->buckets[index]);
    hmap->buckets[index] = NULL;
}

/* Get all key-value pairs */
void pairSet(ArrayHashMap *hmap, MapSet *set) {
    Pair *entries;
    int i = 0, index = 0;
    int total = 0;
    /* Count the occupied entries */
    for (i = 0; i < MAX_SIZE; i++) {
        if (hmap->buckets[i] != NULL) {
            total++;
        }
    }
    entries = malloc(sizeof(Pair) * total);
    for (i = 0; i < MAX_SIZE; i++) {
        if (hmap->buckets[i] != NULL) {
            entries[index].key = hmap->buckets[i]->key;
            entries[index].val = malloc(strlen(hmap->buckets[i]->val) + 1);
            strcpy(entries[index].val, hmap->buckets[i]->val);
            index++;
        }
    }
    set->set = entries;
    set->len = total;
}

/* Get all keys */
void keySet(ArrayHashMap *hmap, MapSet *set) {
    int *keys;
    int i = 0, index = 0;
    int total = 0;
    /* Count the occupied entries */
    for (i = 0; i < MAX_SIZE; i++) {
        if (hmap->buckets[i] != NULL) {
            total++;
        }
    }
    keys = malloc(total * sizeof(int));
    for (i = 0; i < MAX_SIZE; i++) {
        if (hmap->buckets[i] != NULL) {
            keys[index] = hmap->buckets[i]->key;
            index++;
        }
    }
    set->set = keys;
    set->len = total;
}

/* Get all values */
void valueSet(ArrayHashMap *hmap, MapSet *set) {
    char **vals;
    int i = 0, index = 0;
    int total = 0;
    /* Count the occupied entries */
    for (i = 0; i < MAX_SIZE; i++) {
        if (hmap->buckets[i] != NULL) {
            total++;
        }
    }
    vals = malloc(total * sizeof(char *));
    for (i = 0; i < MAX_SIZE; i++) {
        if (hmap->buckets[i] != NULL) {
            vals[index] = hmap->buckets[i]->val;
            index++;
        }
    }
    set->set = vals;
    set->len = total;
}

/* Print the hash table */
void print(ArrayHashMap *hmap) {
    int i;
    MapSet set;
    pairSet(hmap, &set);
    Pair *entries = (Pair *)set.set;
    for (i = 0; i < set.len; i++) {
        printf("%d -> %s\n", entries[i].key, entries[i].val);
    }
    free(set.set);
}
```

<details><summary>Python</summary>

```python
class ArrayHashMap:
    """Array-based hash table"""

    def __init__(self):
        """Constructor"""
        # Initialize an array with 100 buckets
        self.buckets: list[Pair | None] = [None] * 100

    def hash_func(self, key: int) -> int:
        """Hash function"""
        index = key % 100
        return index

    def get(self, key: int) -> str | None:
        """Look up a value"""
        index: int = self.hash_func(key)
        pair: Pair = self.buckets[index]
        if pair is None:
            return None
        return pair.val

    def put(self, key: int, val: str):
        """Insert or update a pair"""
        pair = Pair(key, val)
        index: int = self.hash_func(key)
        self.buckets[index] = pair

    def remove(self, key: int):
        """Remove a key-value pair"""
        index: int = self.hash_func(key)
        # Set the slot to None to remove the entry
        self.buckets[index] = None

    def entry_set(self) -> list[Pair]:
        """Get all key-value pairs"""
        result: list[Pair] = []
        for pair in self.buckets:
            if pair is not None:
                result.append(pair)
        return result

    def key_set(self) -> list[int]:
        """Get all keys"""
        result = []
        for pair in self.buckets:
            if pair is not None:
                result.append(pair.key)
        return result

    def value_set(self) -> list[str]:
        """Get all values"""
        result = []
        for pair in self.buckets:
            if pair is not None:
                result.append(pair.val)
        return result

    def print(self):
        """Print the hash table"""
        for pair in self.buckets:
            if pair is not None:
                print(pair.key, "->", pair.val)
```

</details>

## Hash collisions and resizing

A hash function maps the input space of all possible `key` values to the output space of array indices. The input space is typically much larger, so **some distinct inputs must map to the same output**.

For the hash function above, inputs `key` with the same last two digits produce the same result. For example, looking up student IDs 12836 and 20336 gives us the following:

```shell
12836 % 100 = 36
20336 % 100 = 36
```

As the figure below shows, both IDs point to the same name, giving an incorrect result. When different inputs produce the same output, we call it a <u>hash collision</u>.

![Example of a hash collision](/learn/hello-algo/img/en/hashing-hash-collision.webp)

The larger the table capacity $n$, the less likely different `key` inputs are to land in the same bucket, so fewer collisions occur. We can therefore **reduce collisions by expanding the hash table**.

In the figure below, the pairs `(136, A)` and `(236, D)` collide before expansion. After expansion, they occupy different buckets.

![Expanding a hash table](/learn/hello-algo/img/en/hashing-hash-table-reshash.webp)

As with growing an array, expanding a hash table takes time because all key-value pairs must move from the old table to the new one. Because `capacity` changes, we must also use the hash function to recompute the position of every pair, adding to the cost. To avoid frequent resizing, programming languages typically reserve sufficient capacity in advance.

An important measure called the <u>load factor</u> is the number of elements in the hash table divided by the number of buckets. It indicates how severe collisions are likely to be and **often determines when to expand the table**. In Java, for example, when the load factor exceeds $0.75$, the system expands the table to $2$ times its previous capacity.
