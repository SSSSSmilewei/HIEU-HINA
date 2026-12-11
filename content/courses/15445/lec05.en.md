# Lecture #05: B+ Tree Indexes & Concurrent Indexes

> These notes were compiled by the HINA Association from the official CMU 15-445 lecture notes (by Andy Pavlo et al.); the English and Chinese versions are aligned paragraph by paragraph. Official notes © the CMU Database Group; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

A DBMS uses data structures for internal metadata, core data storage, temporary data structures, and the subject of this lecture, the table index. As the official notes observed when discussing hash tables, a hash table supports neither range scans nor look-ups on a partial key, so it cannot always serve as a table index. A table index is a replica of a subset of a table's columns, organized and sorted for efficient access: instead of scanning the whole table, the DBMS consults the index to locate the tuples it needs, and it must keep the table and its indexes logically in sync.

More indexes are not automatically better: they speed up look-ups but consume storage, need maintenance, and add concurrency overhead; choosing the right set of indexes is one of the DBMS's jobs. This lecture is compiled chiefly from official notes lecture #8 (table indexes and the B+ Tree) and lecture #10 (index concurrency control).

## 1 The B+ Tree

A B+ Tree is a self-balancing ordered tree that supports searches, insertions, and deletions in $O(\log n)$ plus sequential access along the leaf chain, optimized for disk-oriented DBMSs that read and write large blocks of data. Almost every modern DBMS that supports order-preserving indexes uses a B+ Tree. Note on terminology: there is a specific structure called a B-Tree, but the term is also used loosely for the whole family. The key difference is that B-Trees store keys and values in all nodes, whereas B+ Trees store values only in leaf nodes. Modern implementations also borrow features from other variants, such as the sibling pointers of the B-link tree.

Formally, a B+ Tree is an $M$-way search tree (where $M$ denotes the maximum number of children per node) with the following properties:

- It is perfectly balanced: every leaf node is at the same depth.
- Every inner node other than the root is at least half full: the number of keys $k$ satisfies $M/2 - 1 \le k \le M - 1$.
- Every inner node with $k$ keys has exactly $k+1$ non-null children.

Every node holds an array of key/value pairs. In leaves, the keys come from the indexed attribute(s), and the array is almost always sorted by key (not required by the definition, but universal in practice). Leaf values take one of two forms: record IDs, pointers to the tuple's location, usually the primary key; or tuple data, where the leaf stores the tuple's actual contents. The first is the common choice and keeps the index separate from the data; the second makes the index carry the data itself.

In inner nodes, the values are pointers to children and the keys act as guide posts: they direct the traversal but do not necessarily represent keys actually stored in the leaves — in principle an inner node may hold a key that exists in no leaf, though by convention inner nodes hold only keys that do exist there. If the index allows NULL keys, the DBMS clusters them in either the first leaf (NULL FIRST) or the last leaf (NULL LAST), per the index specification.

```
            +---------+
            |  5 | 9  |            <- inner node (keys act as guide posts)
            +---------+
            /     |     \
       k < 5   5 <= k < 9   k >= 9
         |        |        |
      +------+ +------+ +-------+
      | 1| 3 | | 6| 7 | | 9| 13 |   <- leaf nodes
      +------+ +------+ +-------+
      |_______ sibling pointers ______|
```

### 1.1 Why a Short, Wide Tree Is Disk-Friendly

A B+ Tree is often described as short and wide: a node holds many keys, so a single inner node has dozens or even a hundred children — the maximum is called the fan-out — and each level down multiplies the key capacity by the fan-out. Two benefits follow. First, the tree is extremely shallow, typically two to four levels, so a look-up touches one page per level. Second, a node occupies exactly one buffer-pool page, so one I/O pulls in hundreds of guide-post keys, amortizing the expensive seek over a large chunk of data. The diagram above restates the official figure in text: the inner node stores only keys 5 and 9 plus three child pointers, and the leaves hold (1,3), (6,7), and (9,13), strung together by sibling pointers.

A toy calculation conveys the scale (illustrative numbers, not official figures): with a fan-out of 100, a tree of height 1 points to 100 leaf pages, height 2 reaches $100^2 = 10{,}000$, and height 3 reaches $100^3 = 1{,}000{,}000$. To cover $10^6$ leaf pages, a binary search tree (fan-out 2) needs about $\log_2 10^6 \approx 20$ levels, i.e., about 20 page accesses; the B+ Tree needs 3. Fetching more per I/O and making fewer trips is exactly the design goal.

### 1.2 Find

To find key $k$: start at the root, locate the interval of $k$ within the current node's key array, follow the matching child pointer downward, and search inside the leaf once reached (see section 1.4 for intra-node search). If the key is absent, the look-up fails. A range scan first locates the leaf holding the start key, then follows sibling pointers rightward to the end key — the leaf chain exists precisely for this kind of sequential access.

### 1.3 Insert

An insertion first finds the target leaf as in a find, then adds the new entry in sorted order. The official procedure:

- Find the correct leaf node $L$.
- Add the new entry into $L$ in sorted order: if $L$ has enough space, done; otherwise split $L$ into $L$ and $L_2$, redistribute the entries evenly, copy up the middle key, and insert an entry pointing to $L_2$ into the parent.
- To split an inner node, redistribute the entries evenly, but push up the middle key.

The copy-up/push-up distinction confuses everyone at first. When a leaf splits, the middle key is copied into the parent and stays in the leaf — leaves carry the data (record IDs or tuples), so that key cannot be dropped. When an inner node splits, the middle key is pushed up: removed from the splitting node and moved into the parent as a new guide post. If the split reaches the root, a new root is created over the two halves; the tree grows one level and every leaf deepens together, preserving perfect balance.

Example: a full leaf holds $\{1, 2, 3\}$ in order and we insert 4. It splits into $\{1, 2\}$ and $\{3, 4\}$; the middle key 3 is copied up into the parent as a guide post, the parent gains a child pointer to the new right leaf, and the two leaves are linked by sibling pointers so range scans still pass through.

### 1.4 Design Choices

Even for the same abstract structure, implementation parameters significantly affect performance. The official notes discuss four choices:

- Node size: nodes on hard drives are usually megabyte-scale to reduce seeks and amortize disk reads; in-memory databases may use 512-byte pages so the whole page fits in the CPU cache. Workloads matter too: point queries prefer small pages to avoid loading useless data, large sequential scans prefer large pages to reduce fetches.
- Merge threshold: eagerly merging on underflow is not always worthwhile — successive deletes and inserts cause thrashing; delaying merges and batching them reduces the time expensive write latches are held. Postgres keeps small nodes and rebuilds later (leaving the tree temporarily unbalanced); not discussed further here.
- Variable-length keys: four options — pointers (chasing one per key is too slow; only embedded devices use this), variable-length nodes (heavy memory-management overhead), padding (every key padded to the maximum length; wasteful), and key map/indirection (store indexes into a separate key/value dictionary — the mainstream choice, saving space and easing point look-ups).
- Intra-node search: linear scan is simplest, needs no sorted keys, keeps inserts and deletes cheap, but costs $O(n)$ and can be SIMD-vectorized; binary search needs sorted keys, gives $O(\log n)$ look-ups, and pays for sorting on insert; interpolation search estimates a key's position from node metadata (max, min, average) and is fastest, but works only for keys with favorable properties (e.g., integers), so it appears only in academic systems.

### 1.5 Delete

Deletion is the dual of insertion: if a deletion leaves a node less than half full, the tree must be rebalanced. The official procedure:

- Find the correct leaf node $L$ and remove the entry.
- If $L$ is still at least half full, done; otherwise try to redistribute, borrowing from a sibling; if that fails, merge $L$ with the sibling.
- If a merge occurred, also delete the parent's entry pointing to $L$; that may underflow the parent, and the handling propagates upward.

Borrow or merge? If a sibling is rich (more than half full), moving one key over is cheapest; if it is exactly half full, borrowing would underflow it too, so the nodes merge. Merging leaves combines entries with no key lost; merging inner nodes pulls the guide-post key that sat between the merged child pointers back down into the new node (the inverse of push-up). Deletion bookkeeping is fiddlier than insertion, hence the delayed-merging practice above.

### 1.6 Duplicate Keys

Real indexes are often non-unique (an index on age has many people of the same age), so a B+ Tree must cope with duplicate keys. The official notes describe two approaches:

- Append record IDs as part of the key: record IDs are unique, so the composite (search key, record ID) tells duplicates apart.
- Overflow nodes: let a leaf spill duplicate keys into overflow nodes. No redundant information is stored, but the structure is more complex to maintain and modify.

A related optimization is deduplication: in a non-unique index, a leaf may hold the same key repeatedly with different values attached; store the key once, followed by all its associated values.

### 1.7 Common B+ Tree Optimizations

Mature implementations include a set of space and speed optimizations, enumerated in the official notes:

- Prefix compression: keys in the same node tend to share a prefix; store it once at the node head and only the unique tails per slot, e.g., robbed and robot share rob, storing bed and ot.
- Deduplication: leaves of a non-unique index store each repeated key once, followed by all its values (see section 1.6).
- Suffix truncation: inner-node keys are just signposts; store only the shortest prefix that routes probes correctly, not the full key.
- Pointer swizzling: replace buffer-pool page IDs with raw memory pointers to skip latched buffer-pool lookups; when a page is unpinned and becomes an eviction candidate, the swizzled pointer must be converted back to a page ID.
- Bulk insert: building a tree key-by-key causes constant splitting; instead, sort the data, lay it out as a chain of leaves, and build the inner level bottom-up from each leaf's first key. Leaves can be packed tightly to save space or left with slack to postpone splits.
- Write-optimized variants: structures such as the Bε-Tree log changes in internal nodes and propagate them lazily down to the leaves, avoiding expensive splits and merges.

### 1.8 Clustered vs. Unclustered Indexes

A clustered index means the table itself is stored in the sort order specified by the primary key — an ordered heap, or index-organized storage. Some DBMSs always use a clustered index and fabricate a hidden row-id primary key when a table lacks one; others cannot use clustered indexes at all.

With an unclustered index, the ordering belongs to the index, not the data: two adjacent entries may live on pages far apart. Retrieving a batch of tuples through it can cost one random I/O per tuple in the worst case, so fetching $N$ tuples may take $N$ page reads. The remedy is index scan page sorting: collect all the tuple locations first, sort them by page ID, then fetch pages in order so each is read at most once.

In short: a range scan on a clustered index walks the leaf chain with sequential I/O, touching roughly as many pages as the data occupies; the same scan on an unclustered index issues random I/O proportional to the number of matches. The next lecture returns to this: when a query wants rows ordered by the index key, a clustered index lets the DBMS skip the sort entirely.

### 1.9 The B+ Tree in Project 2

BusTub Project 2 asks for a concurrent B+ Tree: search, insert, and delete, plus an index iterator that walks the whole leaf level in order — relying exactly on the sibling pointers. Node pages are read and written through the Project 1 buffer pool manager: pin pages while in use, unpin when done, mark dirty pages. The concurrency checkpoint implements the latch crabbing protocol from the second half of this lecture; the tests hammer the tree from multiple threads, and correct page-level read/write latching is the entire basis of correctness.

## 2 Concurrent Indexes

So far we assumed a single thread touches the data structure. A real DBMS must let multiple threads safely share the same index to use additional CPU cores and hide disk I/O stalls. Some systems adopt a single-threaded model to avoid latching (e.g., Redis); the easiest way to make a single-threaded structure multi-threaded is one big read-write lock, but that is far too coarse. The goal is to hold as few latches, for as short a time, as possible while staying correct.

A concurrency control protocol is how a DBMS ensures "correct" results for concurrent operations on a shared object. Correctness has two levels: logical correctness means a thread reads back the values it expects (a read after a write should return what was written); physical correctness means the object's internal representation is sound, with no pointers leading threads to invalid memory. This lecture cares only about physical correctness; logical correctness is covered in the concurrency control lectures.

### 2.1 Locks vs. Latches

When discussing how a DBMS protects its internals, first distinguish two often-conflated concepts: locks and latches.

| Aspect | Lock | Latch |
|---|---|---|
| Role | Higher-level, logical primitive protecting database contents (tuples, tables, databases) | Low-level primitive protecting critical sections of internal data structures (e.g., pages) |
| Oriented toward | Transactions | Threads |
| Duration | Held for the transaction's entire duration | Held briefly for a simple operation (i.e., a page latch) |
| Deadlocks | Detected and resolved through rollback | Avoided by developer discipline |
| Visibility | Can be exposed to users | Purely internal |

Latches have two modes: READ lets multiple threads read the same item at once — a read latch can be acquired even when others hold it in read mode; WRITE is exclusive — no write latch while any thread holds the latch in any mode, and a write latch blocks new read latches.

### 2.2 Latch Implementations

A latch implementation should have a small footprint and a fast uncontended path, built on the atomic instructions modern CPUs provide, such as compare-and-swap (CAS): compare memory location $M$ with a given value $V$; if equal, atomically install $V'$ in $M$, otherwise fail — the test and the set are indivisible. The official notes compare three implementations:

| Implementation | C++ example | Pros | Cons |
|---|---|---|---|
| Test-and-set spin latch | `std::atomic<T>` | Extremely fast latch/unlatch (a single instruction on x86) | Not scalable nor cache-friendly: under contention, CAS instructions pile up across threads, burning cycles while polling other CPUs' cache lines |
| Blocking OS mutex | `std::mutex` | Simple to use; no extra DBMS code | Managed by the OS, expensive (about 25 ns per lock/unlock) and non-scalable |
| Reader-writer latch | `std::shared_mutex` | Allows concurrent readers | The DBMS must manage read/write queues to avoid starvation; more metadata |

A reader-writer latch builds on the two primitives: it tracks how many threads hold the latch and how many wait in each mode, and maintains reader/writer queues. Different implementations adopt different waiting policies — reader-preferred, writer-preferred, or fair — and behavior varies across operating systems and pthread implementations.

### 2.3 What Makes Concurrent B+ Trees Hard

Latching a B+ Tree must prevent two kinds of trouble, both of which break physical correctness:

- Multiple threads modifying the contents of the same node at the same time.
- One thread traversing the tree while another splits or merges nodes.

The second case is the nasty one: thread A has just obtained from a parent a pointer to child C and is about to access it, while thread B splits or merges C — A's pointer may already be stale, or the node may no longer contain the key it needs; without protection, A can land on a freed or rearranged page and read invalid memory. The brute-force fix — one latch on the whole tree — serializes everything. What we want is to latch only the path in use at any moment and let the rest run in parallel, which is exactly what latch crabbing does.

### 2.4 Latch Crabbing

Latch crabbing (also called latch coupling) lets multiple threads traverse and modify a B+ Tree safely at the same time. The name comes from how a thread moves: like a crab, it always holds an adjacent pair of nodes — grab the child first, let go of the parent once it is safe. The basic steps:

- Acquire the latch on the parent.
- Acquire the latch on the child.
- Release the parent's latch if the child is deemed safe. A safe node is one that will not split, merge, or redistribute when updated: for insertion, the node is not full; for deletion, the node is more than half full.

Reads modify nothing, so the safety condition never applies to them. The protocol comes in a read flavor and a write flavor:

- Find: from the root downward, repeatedly acquire a read latch on the child and release the read latch on the parent, until a leaf is reached. A thread holds read latches on at most two adjacent levels; read latches do not conflict, so many finds descend in parallel.
- Insert/Delete: from the root downward, acquire write latches as needed; once the child is latched, check whether it is safe, and if so release the latches on all its ancestors. Unsafe nodes stay latched — they (or the path through them) may split or merge and must be kept around to modify on the way back.

The release order does not matter for correctness but matters for performance: release the latches higher in the tree first — a latch near the root guards the gateway to a larger portion of the leaves, and holding it blocks more traffic.

### 2.5 Optimistic Latch Crabbing

The basic protocol's bottleneck: every insert/delete takes a write latch from the root, and write latches exclude each other — all writers queue at the root and the tree's writes are serialized there. In reality splits and merges are rare, and most insertions trigger no structural change. So be optimistic: assume the root-to-leaf path is safe, crab down with read latches exactly as in a find, and upgrade to a write latch only on the leaf; if the leaf is not safe, release everything and restart with the original write-latch protocol. Under read-mostly workloads almost every operation finishes in one pass, the root's read latch allows concurrent holders, and throughput improves dramatically.

### 2.6 Leaf Scans and Deadlocks

All the protocols above acquire latches top-down: a thread only requests latches at or below its position, so no cycle of mutual waiting can form and deadlocks are impossible. Horizontal scanning along the leaf level breaks this guarantee: thread 1 walks the sibling pointers left to right, latching leaf after leaf, while thread 2 deletes and needs the very leaf thread 1 holds — the two can wait for each other in both directions at once. Index latches support neither deadlock detection nor avoidance; the only way out is coding discipline:

- Acquiring a sibling latch must support a no-wait mode: if unavailable, fail immediately instead of queueing; the B+ Tree code must cope with failed acquisitions.
- The failing thread abandons its operation: it releases all held latches, optionally waits briefly (scaled to the work already done), and restarts from the beginning.
- If a leaf-scanning thread keeps failing under heavy contention, the higher-level system scheduler should notice and schedule other threads out of the way; such machinery does not belong inside the data structure.

### 2.7 A Word on the B-link Tree

The sibling pointers of modern B+ Trees come from the B-link tree (due to Lehman and Yao), whose full idea goes one step further: every node stores, besides its sibling pointer, a high key — the upper bound of the keys the node and its subtree cover. If a reader descends into a node and finds its target key above the high key, it knows the node just split and the right half moved away; one hop along the sibling pointer suffices. Waiting becomes "one extra hop," and readers and writers stop blocking each other during splits and merges. It is one ancestor of today's highly concurrent B+ Trees; the course project reaches the same physical correctness with the plainer latch-crabbing discipline.

## 3 Summary

This lecture took the B+ Tree from structure to concurrency: its multi-way, short-and-wide, node-as-page design presses random I/O down to tree-height trips; insertion relies on splits and copy-up, deletion on borrowing and merging; the leaf chain powers range scans; clustered indexes spare sequential traversal from random I/O. For concurrency, physical correctness comes from page latches — shared for reads, exclusive for writes; latch crabbing keeps each path holding only what it must, and optimistic crabbing defers write latches to the leaf. The next lecture turns to the first query-execution algorithms: sorting and aggregation.
