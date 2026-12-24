# Hash collisions

> Source: *Hello Algo* by Yudong Jin (krahets) and contributors, official English edition, CC BY-NC-SA 4.0. Reformatted by HINA: only C and Python code are kept, and figures are hosted locally.

As the previous section explained, **a hash function typically has far more possible inputs than outputs**, so collisions are theoretically unavoidable. For example, if the inputs are all integers and the number of possible outputs equals the array capacity, multiple integers must map to the same bucket index.

Collisions can lead to incorrect lookup results, severely limiting the usefulness of our hash table. One solution is to expand the table whenever a collision occurs and keep expanding until the collision disappears. This brute-force approach works, but it is inefficient because resizing requires moving many entries and recomputing their hashes. We can improve efficiency with the following strategies.

1. Change the structure of the table **so it works correctly even when collisions occur**.
2. Expand the table only when necessary, once collisions become a significant problem.

The two main structural approaches are separate chaining and open addressing.

## Separate chaining

In the original table, each bucket holds only one key-value pair. With <u>separate chaining</u>, a linked list replaces the single entry. Each node holds a key-value pair, and all pairs that collide go into the same list. The figure below shows an example.

![Hash table with chaining](/learn/hello-algo/img/en/hashing-hash-table-chaining.webp)

With chaining, hash table operations change as follows.

- **Lookup**. Pass `key` to the hash function to get the bucket index and access the head of its list. Walk the list, comparing each node’s key with `key` to find the target pair.
- **Insertion**. Use the hash function to locate the head of the list, then add a node containing the key-value pair to the list.
- **Deletion**. Use the hash function to reach the head of the list. Walk the list to find the target node and remove it.

Chaining has the following limitations.

- **Higher memory usage**. A linked list needs pointers to link its nodes, so it uses more memory than an array.
- **Slower lookups**. Finding a particular element requires scanning the list linearly.

The following code implements a simple hash table with chaining. Two details are worth noting.

- To simplify the code, we use lists (dynamic arrays) in place of linked lists. The hash table is an array of buckets, each of which is itself a list.
- The implementation includes a method for expanding the table. When the load factor exceeds $\frac{2}{3}$, we increase the capacity to $2$ times its previous value.

```c
// Assume val has a maximum length of 100
#define MAX_SIZE 100

/* Key-value pair */
typedef struct {
    int key;
    char val[MAX_SIZE];
} Pair;

/* Linked list node */
typedef struct Node {
    Pair *pair;
    struct Node *next;
} Node;

/* Hash table with chaining */
typedef struct {
    int size;         // Number of key-value pairs
    int capacity;     // Hash table capacity
    double loadThres; // Load factor threshold for resizing
    int extendRatio;  // Growth factor
    Node **buckets;   // Bucket array
} HashMapChaining;

/* Constructor */
HashMapChaining *newHashMapChaining() {
    HashMapChaining *hashMap = (HashMapChaining *)malloc(sizeof(HashMapChaining));
    hashMap->size = 0;
    hashMap->capacity = 4;
    hashMap->loadThres = 2.0 / 3.0;
    hashMap->extendRatio = 2;
    hashMap->buckets = (Node **)malloc(hashMap->capacity * sizeof(Node *));
    for (int i = 0; i < hashMap->capacity; i++) {
        hashMap->buckets[i] = NULL;
    }
    return hashMap;
}

/* Destructor */
void delHashMapChaining(HashMapChaining *hashMap) {
    for (int i = 0; i < hashMap->capacity; i++) {
        Node *cur = hashMap->buckets[i];
        while (cur) {
            Node *tmp = cur;
            cur = cur->next;
            free(tmp->pair);
            free(tmp);
        }
    }
    free(hashMap->buckets);
    free(hashMap);
}

/* Hash function */
int hashFunc(HashMapChaining *hashMap, int key) {
    return key % hashMap->capacity;
}

/* Load factor */
double loadFactor(HashMapChaining *hashMap) {
    return (double)hashMap->size / (double)hashMap->capacity;
}

/* Look up a value */
char *get(HashMapChaining *hashMap, int key) {
    int index = hashFunc(hashMap, key);
    // Scan the bucket and return the corresponding val if key is found
    Node *cur = hashMap->buckets[index];
    while (cur) {
        if (cur->pair->key == key) {
            return cur->pair->val;
        }
        cur = cur->next;
    }
    return ""; // Return an empty string if key is absent
}

/* Insert a key-value pair */
void put(HashMapChaining *hashMap, int key, const char *val);

/* Expand the hash table */
void extend(HashMapChaining *hashMap) {
    // Save the original hash table
    int oldCapacity = hashMap->capacity;
    Node **oldBuckets = hashMap->buckets;
    // Initialize the larger hash table
    hashMap->capacity *= hashMap->extendRatio;
    hashMap->buckets = (Node **)malloc(hashMap->capacity * sizeof(Node *));
    for (int i = 0; i < hashMap->capacity; i++) {
        hashMap->buckets[i] = NULL;
    }
    hashMap->size = 0;
    // Move the key-value pairs from the old table into the new one
    for (int i = 0; i < oldCapacity; i++) {
        Node *cur = oldBuckets[i];
        while (cur) {
            put(hashMap, cur->pair->key, cur->pair->val);
            Node *temp = cur;
            cur = cur->next;
            // Free the memory
            free(temp->pair);
            free(temp);
        }
    }

    free(oldBuckets);
}

/* Insert a key-value pair */
void put(HashMapChaining *hashMap, int key, const char *val) {
    // Expand the table when the load factor exceeds the threshold
    if (loadFactor(hashMap) > hashMap->loadThres) {
        extend(hashMap);
    }
    int index = hashFunc(hashMap, key);
    // Scan the bucket. If the specified key is found, update its val and return
    Node *cur = hashMap->buckets[index];
    while (cur) {
        if (cur->pair->key == key) {
            strcpy(cur->pair->val, val); // If the specified key is found, update its val and return
            return;
        }
        cur = cur->next;
    }
    // If key is absent, insert the pair at the head of the list
    Pair *newPair = (Pair *)malloc(sizeof(Pair));
    newPair->key = key;
    strcpy(newPair->val, val);
    Node *newNode = (Node *)malloc(sizeof(Node));
    newNode->pair = newPair;
    newNode->next = hashMap->buckets[index];
    hashMap->buckets[index] = newNode;
    hashMap->size++;
}

/* Remove a key-value pair */
void removeItem(HashMapChaining *hashMap, int key) {
    int index = hashFunc(hashMap, key);
    Node *cur = hashMap->buckets[index];
    Node *pre = NULL;
    while (cur) {
        if (cur->pair->key == key) {
            // Remove the pair from the list
            if (pre) {
                pre->next = cur->next;
            } else {
                hashMap->buckets[index] = cur->next;
            }
            // Free the memory
            free(cur->pair);
            free(cur);
            hashMap->size--;
            return;
        }
        pre = cur;
        cur = cur->next;
    }
}

/* Print the hash table */
void print(HashMapChaining *hashMap) {
    for (int i = 0; i < hashMap->capacity; i++) {
        Node *cur = hashMap->buckets[i];
        printf("[");
        while (cur) {
            printf("%d -> %s, ", cur->pair->key, cur->pair->val);
            cur = cur->next;
        }
        printf("]\n");
    }
}
```

<details><summary>Python</summary>

```python
class HashMapChaining:
    """Hash table with chaining"""

    def __init__(self):
        """Constructor"""
        self.size = 0  # Number of key-value pairs
        self.capacity = 4  # Hash table capacity
        self.load_thres = 2.0 / 3.0  # Load factor threshold for resizing
        self.extend_ratio = 2  # Growth factor
        self.buckets = [[] for _ in range(self.capacity)]  # Bucket array

    def hash_func(self, key: int) -> int:
        """Hash function"""
        return key % self.capacity

    def load_factor(self) -> float:
        """Load factor"""
        return self.size / self.capacity

    def get(self, key: int) -> str | None:
        """Look up a value"""
        index = self.hash_func(key)
        bucket = self.buckets[index]
        # Scan the bucket and return the corresponding val if key is found
        for pair in bucket:
            if pair.key == key:
                return pair.val
        # Return None if key is absent
        return None

    def put(self, key: int, val: str):
        """Insert a key-value pair"""
        # Expand the table when the load factor exceeds the threshold
        if self.load_factor() > self.load_thres:
            self.extend()
        index = self.hash_func(key)
        bucket = self.buckets[index]
        # Scan the bucket. If the specified key is found, update its val and return
        for pair in bucket:
            if pair.key == key:
                pair.val = val
                return
        # If key is absent, append the pair to the end of the list
        pair = Pair(key, val)
        bucket.append(pair)
        self.size += 1

    def remove(self, key: int):
        """Remove a key-value pair"""
        index = self.hash_func(key)
        bucket = self.buckets[index]
        # Scan the bucket and remove the pair
        for pair in bucket:
            if pair.key == key:
                bucket.remove(pair)
                self.size -= 1
                break

    def extend(self):
        """Expand the hash table"""
        # Save the original hash table
        buckets = self.buckets
        # Initialize the larger hash table
        self.capacity *= self.extend_ratio
        self.buckets = [[] for _ in range(self.capacity)]
        self.size = 0
        # Move the key-value pairs from the old table into the new one
        for bucket in buckets:
            for pair in bucket:
                self.put(pair.key, pair.val)

    def print(self):
        """Print the hash table"""
        for bucket in self.buckets:
            res = []
            for pair in bucket:
                res.append(str(pair.key) + " -> " + pair.val)
            print(res)
```

</details>

If a chain grows long, $O(n)$ lookup becomes slow. **We can then replace the linked list with an AVL tree or a red-black tree**, improving lookup time to $O(\log n)$.

## Open addressing

<u>Open addressing</u> handles collisions by probing multiple positions within the table, without introducing another data structure. Common methods include linear probing, quadratic probing, and probing with multiple hash functions.

We will use linear probing to see how a hash table with open addressing works.

### Linear probing

Linear probing searches in fixed-size steps. Its operations differ from those of the basic hash table.

- **Insertion**. Compute the bucket index with the hash function. If the bucket is occupied, scan forward from that position in fixed steps (usually $1$) and insert the element in the first empty bucket.
- **Lookup**. If a collision occurs, scan forward using the same step size. When you find the matching element, return its `value`. If you reach an empty bucket, the element is absent, so return `None`.

The figure below shows how open addressing with linear probing distributes key-value pairs. With this hash function, all `key` inputs with the same last two digits map to the same bucket. Linear probing stores them successively in that bucket and those below it.

![Distribution of key-value pairs with open addressing and linear probing](/learn/hello-algo/img/en/hashing-hash-table-linear-probing.webp)

However, **linear probing tends to create clusters**. The longer a run of occupied slots, the more likely a new key is to collide with an entry in that run. Each collision can extend the run, reinforcing the pattern. Eventually, insertions, deletions, lookups, and updates all slow down.

**We cannot simply remove an element from an open-addressed hash table**. Doing so leaves an empty bucket, `None`, where a linear search will stop. Elements farther along that probe sequence become unreachable, and the program may incorrectly report that they are absent, as the figure below shows.

![How deletion can break lookup with open addressing](/learn/hello-algo/img/en/hashing-hash-table-open-addressing-deletion.webp)

We can solve this problem with <u>lazy deletion</u>. Instead of simply removing the element and emptying its bucket, we **mark the bucket with a constant, `TOMBSTONE`**. Both `None` and `TOMBSTONE` represent available buckets that can hold a new pair. With linear probing, we must continue past `TOMBSTONE` because more pairs may lie farther along the probe sequence.

However, **lazy deletion can make hash table performance degrade faster**. Each deletion leaves a marker. As the number of `TOMBSTONE` markers grows, searches take longer because linear probing may have to skip several `TOMBSTONE` markers to reach the target.

To address this, record the index of the first `TOMBSTONE` encountered while probing. When you find the target, swap it with that `TOMBSTONE`. A lookup or insertion can thus move an element closer to its ideal position, the starting bucket for probing, and speed up later lookups.

The following code implements an open-addressed hash table with linear probing and lazy deletion. To make fuller use of the available space, we treat the table as a circular array: when probing passes the last slot, it continues at the first.

A lookup makes at most one pass around the table, even if every slot holds a deletion marker. If the key is absent and the search encountered any deleted slots, insertion reuses the first one.

```c
/* Hash table with open addressing */
typedef struct {
    int key;
    char *val;
} Pair;

/* Hash table with open addressing */
typedef struct {
    int size;         // Number of key-value pairs
    int capacity;     // Hash table capacity
    double loadThres; // Load factor threshold for resizing
    int extendRatio;  // Growth factor
    Pair **buckets;   // Bucket array
    Pair *TOMBSTONE;  // Deletion marker
} HashMapOpenAddressing;

// Function declarations
void extend(HashMapOpenAddressing *hashMap);

/* Constructor */
HashMapOpenAddressing *newHashMapOpenAddressing() {
    HashMapOpenAddressing *hashMap = (HashMapOpenAddressing *)malloc(sizeof(HashMapOpenAddressing));
    hashMap->size = 0;
    hashMap->capacity = 4;
    hashMap->loadThres = 2.0 / 3.0;
    hashMap->extendRatio = 2;
    hashMap->buckets = (Pair **)calloc(hashMap->capacity, sizeof(Pair *));
    hashMap->TOMBSTONE = (Pair *)malloc(sizeof(Pair));
    hashMap->TOMBSTONE->key = -1;
    hashMap->TOMBSTONE->val = "-1";

    return hashMap;
}

/* Destructor */
void delHashMapOpenAddressing(HashMapOpenAddressing *hashMap) {
    for (int i = 0; i < hashMap->capacity; i++) {
        Pair *pair = hashMap->buckets[i];
        if (pair != NULL && pair != hashMap->TOMBSTONE) {
            free(pair->val);
            free(pair);
        }
    }
    free(hashMap->buckets);
    free(hashMap->TOMBSTONE);
    free(hashMap);
}

/* Hash function */
int hashFunc(HashMapOpenAddressing *hashMap, int key) {
    return key % hashMap->capacity;
}

/* Load factor */
double loadFactor(HashMapOpenAddressing *hashMap) {
    return (double)hashMap->size / (double)hashMap->capacity;
}

/* Find the bucket index for key */
int findBucket(HashMapOpenAddressing *hashMap, int key) {
    int index = hashFunc(hashMap, key);
    int firstTombstone = -1;
    for (int i = 0; i < hashMap->capacity; i++) {
        Pair *bucket = hashMap->buckets[index];
        if (bucket == NULL) {
            break;
        }
        // Record the first deletion marker encountered
        if (bucket == hashMap->TOMBSTONE) {
            if (firstTombstone == -1) {
                firstTombstone = index;
            }
        } else if (bucket->key == key) {
            // If a deletion marker was found earlier, move the pair to that index
            if (firstTombstone != -1) {
                hashMap->buckets[firstTombstone] = bucket;
                hashMap->buckets[index] = hashMap->TOMBSTONE;
                return firstTombstone; // Return the new bucket index
            }
            return index; // Return the bucket index
        }
        // Compute the next bucket index, wrapping to the start at the end
        index = (index + 1) % hashMap->capacity;
    }
    // If key is absent, return the index for insertion
    return firstTombstone == -1 ? index : firstTombstone;
}

/* Look up a value */
char *get(HashMapOpenAddressing *hashMap, int key) {
    // Find the bucket index for key
    int index = findBucket(hashMap, key);
    // If the pair is found, return its val
    if (hashMap->buckets[index] != NULL && hashMap->buckets[index] != hashMap->TOMBSTONE) {
        return hashMap->buckets[index]->val;
    }
    // If the pair is absent, return an empty string
    return "";
}

/* Insert a key-value pair */
void put(HashMapOpenAddressing *hashMap, int key, char *val) {
    // Expand the table when the load factor exceeds the threshold
    if (loadFactor(hashMap) > hashMap->loadThres) {
        extend(hashMap);
    }
    // Find the bucket index for key
    int index = findBucket(hashMap, key);
    // If the pair is found, overwrite val and return
    if (hashMap->buckets[index] != NULL && hashMap->buckets[index] != hashMap->TOMBSTONE) {
        free(hashMap->buckets[index]->val);
        hashMap->buckets[index]->val = (char *)malloc(strlen(val) + 1);
        strcpy(hashMap->buckets[index]->val, val);
        hashMap->buckets[index]->val[strlen(val)] = '\0';
        return;
    }
    // If the pair is absent, insert it
    Pair *pair = (Pair *)malloc(sizeof(Pair));
    pair->key = key;
    pair->val = (char *)malloc(strlen(val) + 1);
    strcpy(pair->val, val);
    pair->val[strlen(val)] = '\0';

    hashMap->buckets[index] = pair;
    hashMap->size++;
}

/* Remove a key-value pair */
void removeItem(HashMapOpenAddressing *hashMap, int key) {
    // Find the bucket index for key
    int index = findBucket(hashMap, key);
    // If the pair is found, replace it with a deletion marker
    if (hashMap->buckets[index] != NULL && hashMap->buckets[index] != hashMap->TOMBSTONE) {
        Pair *pair = hashMap->buckets[index];
        free(pair->val);
        free(pair);
        hashMap->buckets[index] = hashMap->TOMBSTONE;
        hashMap->size--;
    }
}

/* Expand the hash table */
void extend(HashMapOpenAddressing *hashMap) {
    // Save the original hash table
    Pair **bucketsTmp = hashMap->buckets;
    int oldCapacity = hashMap->capacity;
    // Initialize the larger hash table
    hashMap->capacity *= hashMap->extendRatio;
    hashMap->buckets = (Pair **)calloc(hashMap->capacity, sizeof(Pair *));
    hashMap->size = 0;
    // Move the key-value pairs from the old table into the new one
    for (int i = 0; i < oldCapacity; i++) {
        Pair *pair = bucketsTmp[i];
        if (pair != NULL && pair != hashMap->TOMBSTONE) {
            put(hashMap, pair->key, pair->val);
            free(pair->val);
            free(pair);
        }
    }
    free(bucketsTmp);
}

/* Print the hash table */
void print(HashMapOpenAddressing *hashMap) {
    for (int i = 0; i < hashMap->capacity; i++) {
        Pair *pair = hashMap->buckets[i];
        if (pair == NULL) {
            printf("NULL\n");
        } else if (pair == hashMap->TOMBSTONE) {
            printf("TOMBSTONE\n");
        } else {
            printf("%d -> %s\n", pair->key, pair->val);
        }
    }
}
```

<details><summary>Python</summary>

```python
class HashMapOpenAddressing:
    """Hash table with open addressing"""

    def __init__(self):
        """Constructor"""
        self.size = 0  # Number of key-value pairs
        self.capacity = 4  # Hash table capacity
        self.load_thres = 2.0 / 3.0  # Load factor threshold for resizing
        self.extend_ratio = 2  # Growth factor
        self.buckets: list[Pair | None] = [None] * self.capacity  # Bucket array
        self.TOMBSTONE = Pair(-1, "-1")  # Deletion marker

    def hash_func(self, key: int) -> int:
        """Hash function"""
        return key % self.capacity

    def load_factor(self) -> float:
        """Load factor"""
        return self.size / self.capacity

    def find_bucket(self, key: int) -> int:
        """Find the bucket index for key"""
        index = self.hash_func(key)
        first_tombstone = -1
        for _ in range(self.capacity):
            bucket = self.buckets[index]
            if bucket is None:
                break
            # Record the first deletion marker encountered
            if bucket is self.TOMBSTONE:
                if first_tombstone == -1:
                    first_tombstone = index
            # If key is found, return its bucket index
            elif bucket.key == key:
                # If a deletion marker was found earlier, move the pair to that index
                if first_tombstone != -1:
                    self.buckets[first_tombstone] = bucket
                    self.buckets[index] = self.TOMBSTONE
                    return first_tombstone  # Return the new bucket index
                return index  # Return the bucket index
            # Compute the next bucket index, wrapping to the start at the end
            index = (index + 1) % self.capacity
        # If key is absent, return the index for insertion
        return index if first_tombstone == -1 else first_tombstone

    def get(self, key: int) -> str:
        """Look up a value"""
        # Find the bucket index for key
        index = self.find_bucket(key)
        # If the pair is found, return its val
        if self.buckets[index] not in [None, self.TOMBSTONE]:
            return self.buckets[index].val
        # Return None if the pair is absent
        return None

    def put(self, key: int, val: str):
        """Insert a key-value pair"""
        # Expand the table when the load factor exceeds the threshold
        if self.load_factor() > self.load_thres:
            self.extend()
        # Find the bucket index for key
        index = self.find_bucket(key)
        # If the pair is found, overwrite val and return
        if self.buckets[index] not in [None, self.TOMBSTONE]:
            self.buckets[index].val = val
            return
        # If the pair is absent, insert it
        self.buckets[index] = Pair(key, val)
        self.size += 1

    def remove(self, key: int):
        """Remove a key-value pair"""
        # Find the bucket index for key
        index = self.find_bucket(key)
        # If the pair is found, replace it with a deletion marker
        if self.buckets[index] not in [None, self.TOMBSTONE]:
            self.buckets[index] = self.TOMBSTONE
            self.size -= 1

    def extend(self):
        """Expand the hash table"""
        # Save the original hash table
        buckets_tmp = self.buckets
        # Initialize the larger hash table
        self.capacity *= self.extend_ratio
        self.buckets = [None] * self.capacity
        self.size = 0
        # Move the key-value pairs from the old table into the new one
        for pair in buckets_tmp:
            if pair not in [None, self.TOMBSTONE]:
                self.put(pair.key, pair.val)

    def print(self):
        """Print the hash table"""
        for pair in self.buckets:
            if pair is None:
                print("None")
            elif pair is self.TOMBSTONE:
                print("TOMBSTONE")
            else:
                print(pair.key, "->", pair.val)
```

</details>

### Quadratic probing

Like linear probing, quadratic probing is a common open addressing strategy. After a collision, the offsets are the squares of the probe numbers, $1, 4, 9, \dots$ steps, rather than fixed increments.

Quadratic probing offers the following advantages.

- Using offsets equal to the squares of the probe numbers helps alleviate the clustering associated with linear probing.
- Probing farther away for empty slots can help distribute entries more evenly.

Quadratic probing also has limitations.

- Clustering can still occur: some slots are more likely to fill than others.
- Because the offsets grow quadratically, the probes may not cover the entire table. Even if an empty bucket exists, the sequence may never reach it.

### Probing with multiple hash functions

As the name suggests, this method probes using multiple hash functions $f_1(x)$, $f_2(x)$, $f_3(x)$, $\dots$.

- **Insertion**. If $f_1(x)$ produces a collision, try $f_2(x)$, and continue through the functions until you find an empty slot and insert the element there.
- **Lookup**. Try the hash functions in the same order and return the element when you find it. If you reach an empty slot or exhaust all the functions, the element is absent, so return `None`.

Compared with linear probing, using multiple hash functions is less prone to clustering, but computing the additional hashes takes extra work.

> **Tip**
>
> The same deletion problem applies to all three open addressing strategies: linear probing, quadratic probing, and probing with multiple hash functions. Simply clearing a deleted slot can break lookups.

## Implementation choices in programming languages

Programming languages use different strategies to implement hash tables. Here are a few examples.

- Python uses open addressing. Its dictionary, `dict`, uses a pseudorandom probe sequence.
- Java uses chaining. Since JDK 1.8, when the array in a `HashMap` has a length of at least 64 and a chain reaches length 8, the chain is converted to a red-black tree to speed up lookups.
- Starting with Go 1.24, the built-in `map` uses open addressing based on Swiss Table by default. Go 1.23 and earlier use chaining: each bucket holds up to 8 key-value pairs and links to an overflow bucket when it fills up.
