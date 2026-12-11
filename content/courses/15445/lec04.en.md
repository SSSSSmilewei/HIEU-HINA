# Lecture 4: Hash Tables

> These notes were compiled by the HINA Association from the official CMU 15-445 lecture notes (by Andy Pavlo et al.); the English and Chinese versions are aligned paragraph by paragraph. Official notes © the CMU Database Group; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

A DBMS uses **data structures** everywhere in its internals; many parts of the system depend on them. Some examples:

- **Internal metadata**: data that tracks information about the database and the system state, such as page tables and page directories;
- **Core data storage**: the data structures that store the actual tuples (records) in the database;
- **Temporary data structures**: structures the DBMS builds on the fly while processing a query purely to speed up execution, such as hash tables for joins;
- **Table indices**: auxiliary data structures that help locate specific tuples efficiently.

Two key design decisions arise when implementing data structures in a DBMS:

1. **Data organization**: consider the layout of the data structure and how it affects performance. For example, a structure that is inefficient for in-memory reads due to poor sequential access might perform better in a disk-based DBMS, where sequential performance is more crucial.
2. **Concurrency**: ensure that multiple threads can access the data structure simultaneously without conflicts, while maintaining data integrity and correctness.

A **hash table** implements the associative array abstract data type: it maps keys to values. It provides $O(1)$ operation complexity on average ($O(n)$ in the worst case) and $O(n)$ storage complexity. Note that even with average $O(1)$ complexity, **constant-factor optimizations** matter greatly in the real world. A hash table offers no sequential access with respect to other keys: the order of keys is not preserved, and navigating the elements in any specific sequence is impossible.

A hash table implementation is comprised of two parts:

- A **hash function**, which tells us how to map a large key space into a smaller domain, used to compute an index into an array of buckets or slots;
- A **hashing scheme**, which specifies how to handle key collisions after hashing — balancing the trade-off between allocating a larger hash table to reduce collisions and performing additional operations when collisions do occur.

In a DBMS, the three most typical uses of hash tables are: **aggregation** (grouping, counting and deduplication), **joins** (both sides of a hash join), and **indexes** (mapping keys to record locations).

## Hash Functions

A **hash function** takes any key as its input and returns an integer representation of that key (the "hash"). Its output must be **deterministic**: the same key must always generate the same hash.

Choosing a hash function means weighing two extremes: a function that always returns the same value is very fast but causes constant collisions; a "perfect" hash function avoids collisions entirely but is too slow to compute. The best solution lies in between — fast, yet with a low collision rate.

The DBMS need not use a cryptographically secure hash function (e.g., SHA-256), because we do not need to worry about protecting the contents of keys: these hashes are used only inside the DBMS, so no information is leaked outside the system. In general we care about only two things: speed and collision rate. The current state of the art is Facebook's XXHash3.

## Static Hashing Schemes

A **static hashing scheme** is one where the size of the hash table is fixed and known beforehand. This means that if the DBMS runs out of storage space in the hash table, it has to rebuild a larger hash table from scratch, which is very expensive; typically the new table is twice the size of the original. To reduce the number of wasteful comparisons, it is important to avoid collisions of hashed keys; as a rule of thumb, use twice as many slots as the expected number of elements.

The following assumptions usually do not hold in reality:

1. The number of elements is known ahead of time and fixed;
2. Every key is unique;
3. A perfect hash function guarantees no collisions (if $k_1 \ne k_2$ then $h(k_1) \ne h(k_2)$).

Hence both the hash function and the hashing scheme must be chosen carefully. Static schemes have two pain points: first, once the table is full, the only way out is a full rebuild at twice the size; second, key distributions are rarely uniform — some slots fill up first, and the overflowing entries can only be parked on **overflow pages**, forcing lookups to follow an extra hop and letting the chains grow longer and longer.

### Linear Probe Hashing

**Linear probe hashing** is the most basic hashing scheme, and it is also typically the fastest. It places slots in a **circular buffer** (an array of slots), and the hash function maps keys to slots. On **insertion**, when a collision occurs, the scheme linearly searches the subsequent slots until an open one is found, looping around from the end of the array to the start if necessary.

For **lookups**, check the slot the key hashes to and search linearly until the desired entry is found. If an empty slot is reached, or every slot in the table has been iterated over, the key is not present. Note that this means each slot must store **both the key and the value**, otherwise there is no way to check whether an entry is the desired one.

**Deletion** is the trickiest operation: blindly removing an entry from its slot may prevent future lookups from finding entries that were placed below the now-empty slot. Two solutions exist:

- **Tombstones**: the most common approach. Instead of deleting the entry, replace it with a "tombstone" entry that tells future lookups to keep scanning; insertions can reuse tombstone slots;
- **Movement of adjacent data**: after deleting an entry, shift the data after it to fill the now-empty slot. Care is needed to move only the entries that were originally shifted there by collisions. This is rarely implemented in practice, because it becomes extremely expensive with a large number of keys.

Two approaches exist for storing key/value entries:

- **Fixed-length keys/values**: stored directly within the hash table pages; optionally, the key's hash can be stored alongside for faster comparisons;
- **Variable-length keys/values**: the key/value data goes into a separate temporary table, and the hash table stores the hash as the key plus a record ID pointing to the corresponding entry in the temporary table as the value.

When the same key may be associated with multiple values or tuples, there are two approaches:

- **Separate linked list**: instead of storing the values with the key, store a pointer to a separate storage area holding a linked list of all the values, which may overflow to multiple pages;
- **Redundant keys**: the more common approach — simply store the same key multiple times in the table; everything about linear probing still works.

There are several ways to further optimize this scheme:

- Specialized hash table implementations based on the data type or size of keys, which can differ in how they store data or perform splits. For string keys, for example, shorter strings could be stored in the original hash table and only a pointer or a hash for longer strings;
- Storing metadata in a separate array: for example, keep empty-slot/tombstone information in a packed bitmap as part of the page header or in a separate hash table, which helps avoid looking up deleted keys;
- Maintaining version numbers for the hash table and its slots: allocating memory for a hash table is expensive, so the same memory may be reused repeatedly; to clear out the table and invalidate its entries, increment the table's version counter instead of marking each slot as deleted/empty. A slot whose version mismatches the table version is treated as empty.

Google's absl::flat_hash_map is a state-of-the-art implementation of linear probe hashing.

### Cuckoo Hashing

**Cuckoo hashing** does not use a single table: it maintains **multiple hash tables**, each with its own hash function. The hash functions are the same algorithm (e.g., XXHash, CityHash); they generate different hashes for the same key by using different seed values. On **insertion**, check every table and choose one that has a free slot (if multiple do, compare things like load factor, or more commonly just pick a random table). If no table has a free slot, pick one (typically at random) and evict the old entry, then rehash the old entry into a different table. In rare cases this may end up in a cycle; if so, rebuild all the hash tables with new hash function seeds (less common) or with larger tables (more common). Cuckoo hashing guarantees $O(1)$ lookups and deletions, but insertions may be more expensive. Professor's note: the essence of cuckoo hashing is that multiple hash functions map a key to different slots; in practice it is often implemented with multiple hash functions mapping a key to different slots **in a single table**; and since hashing is not always $O(1)$, cuckoo lookups and deletions may cost more than $O(1)$.

## Dynamic Hashing Schemes

Static schemes require the DBMS to know the number of elements it wants to store; otherwise the table must be rebuilt whenever it needs to grow or shrink. **Dynamic hashing schemes** can resize the hash table on demand without rebuilding the entire table; the schemes perform this resizing in different ways that can either maximize reads or writes.

### Chained Hashing

**Chained hashing** is the most common dynamic hashing scheme: each slot in the hash table maintains a **linked list of buckets**, and keys that hash to the same slot are simply inserted into that slot's list. To look up an element, hash to its bucket and then scan the linked list.

The trouble is that chains can grow long, degrading lookups into full chain scans — which is exactly what the next two schemes, extendible and linear hashing, set out to fix.

### Extendible Hashing

**Extendible hashing** is an improved variant of chained hashing that splits buckets instead of allowing chains to grow indefinitely. It allows **multiple slot locations in the slot array to point to the same bucket**. The key idea of rebalancing is to move bucket entries on split and to increase the number of bits examined to find entries in the hash table. As a result, the DBMS only has to move data within the buckets of the split chain; all other buckets remain untouched.

Extendible hashing maintains a **global depth** and a **local depth** bit count; these determine the number of most significant bits we need to look at to find buckets in the slot array.

$$\text{directory size} = 2^{G}$$

When a bucket is full, the DBMS splits the bucket and re-distributes its elements: if the local depth of the split bucket is less than the global depth, the new bucket is just added to the existing slot array (a few slot entries are re-pointed); otherwise, the DBMS doubles the size of the slot array to accommodate the new bucket and increments the global depth counter.

Consider an example: let the global depth be $G=1$, so the slot array has two slots (prefixes 0 and 1) pointing to bucket X and bucket Y respectively, and both buckets have local depth 1. Keys keep being inserted into bucket X until it overflows:

| Directory slot (hash prefix) | Points to before the split | Points to after the split |
| --- | --- | --- |
| 00 | Bucket X (local depth 1) | Bucket X0 (local depth 2) |
| 01 | Bucket X (local depth 1) | Bucket X1 (local depth 2) |
| 10 | Bucket Y (local depth 1) | Bucket Y (local depth 1) |
| 11 | Bucket Y (local depth 1) | Bucket Y (local depth 1) |

Reading the table: bucket X splits into X0 and X1, and its keys are divided by the next bit of their hash values. Because X's local depth (1) had caught up with the global depth (1), the slot array doubles from 2 to 4 and the global depth rises to 2. Bucket Y is untouched — it is simply pointed to by both slots 10 and 11 now. "A split touches only one chain" is precisely the selling point of extendible hashing.

If bucket X0, pointed to by prefix 00, overflows again: its local depth (2) has caught up with the global depth (2), so the directory doubles again to 8 slots (global depth 3); X0 splits into two buckets with local depth 3, pointed to by prefixes 000 and 001 respectively, while the remaining slots are re-pointed to copies of the original buckets.

### Linear Hashing

The idea of **linear hashing**: when a bucket overflows, the scheme does **not** split that bucket immediately. Instead it maintains a **split pointer** that keeps track of the next bucket to split. No matter which bucket overflowed, the DBMS always splits the bucket at the pointer. The overflow criterion — what counts as "overflow" and when a split is triggered — is left up to the implementation.

Each split does three things:

1. Whenever any bucket overflows, split the bucket at the pointer's location; add a new slot entry and a new hash function, and apply the new function to rehash the keys in the split bucket;
2. If the original hash function maps a key to a slot that the split pointer has already passed, apply the new hash function to determine the key's actual location;
3. When the pointer reaches the very last slot, delete the original hash function and move the pointer back to the beginning.

If the highest bucket below the split pointer becomes empty, the DBMS can also remove that bucket and move the split pointer in reverse, thereby shrinking the hash table.

Consider an example: start with 4 buckets (numbered 0–3), hash function $h_1(k) = k \bmod 4$, and split pointer sp=0. Bucket 0 holds the keys 4, 8, 12, 16 (all leave remainder 0 when divided by 4); now bucket 3 overflows (say a fifth key arrives). Linear hashing does not touch bucket 3: it splits bucket 0 instead, adds bucket 4, enables a second hash function, and rehashes the keys of bucket 0 —

$$h_1(k) = k \bmod 4, \qquad h_2(k) = k \bmod 8$$

The rehash results: 8 and 16 still leave remainder 0 when divided by 8, so they stay in bucket 0; 4 and 12 leave remainder 4, so they move to the new bucket 4. The pointer advances to 1. On lookup, if $h_1(k) < \mathrm{sp}$ (the slot has already been split), use $h_2$ to locate the key. Bucket 3's overflow has not been resolved at all — it has to wait until the pointer reaches it; that is both the cost and the discipline of linear hashing.

| Bucket | Before the split | After the split |
| --- | --- | --- |
| 0 | 4, 8, 12, 16 | 8, 16 |
| 4 (new) | — | 4, 12 |

## Collision Handling and Scheme Comparison

As for "what to do after a collision", the schemes in this lecture fall into two families. **Chained**: colliding keys are gathered into one bucket chain; the upside is graceful overflow and a simple implementation, the cost is an extra pointer and pointer-chasing per entry. **Open addressing**: colliding keys are folded into other slots of the table according to a rule — linear probing scans forward for a free slot, cuckoo hashing bounces keys between multiple tables; this saves pointers and is cache-friendly, but deletion is awkward (tombstones are needed) and performance degrades badly at high load.

No hashing scheme is universally optimal; the table below summarizes the key differences between the five schemes of this lecture:

| Scheme | Type | Collision handling | How it grows |
| --- | --- | --- | --- |
| Linear probing | Static | Open addressing: probe forward slot by slot | Full rebuild, typically doubling |
| Cuckoo | Static | Evict old keys back and forth across tables | Rebuild with new seeds or bigger tables |
| Chained | Dynamic | One bucket chain per slot | Chains grow/shrink on demand, no rebuild |
| Extendible | Dynamic | Split buckets on overflow | Directory doubles, buckets split |
| Linear hashing | Dynamic | Split buckets on overflow | Split pointer advances, growing bucket by bucket |

Which scheme to pick depends on the load, the key distribution, the degree of concurrency, and whether the structure is temporary or persistent — a simple linear-probing table often suffices for a temporary table private to one query, while highly concurrent, persistent structures lean toward the bucket-splitting dynamic schemes.

## Conclusion

A hash table = hash function + hashing scheme: the former governs the speed and collision rate of turning keys into integers; the latter governs the static and dynamic strategies for "what to do after a collision". Hash tables are everywhere in a DBMS — the page table from the previous lecture is itself one. Hash tables are unbeatable for exact-match lookups, but they inherently preserve no order; for range queries and sequential scans, another family of index structures is needed — trees.
