# Lecture 3: Buffer Pool Management

> These notes were compiled by the HINA Association from the official CMU 15-445 lecture notes (by Andy Pavlo et al.); the English and Chinese versions are aligned paragraph by paragraph. Official notes © the CMU Database Group; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

This course is concerned with **disk-oriented database management systems**: the DBMS's primary storage location is in **persistent storage**, such as a hard disk drive (HDD) or flash storage (SSD), rather than an in-memory DBMS that keeps all of its data in volatile memory. Under the Von Neumann architecture, data must be in memory before we can operate on it (with a few exceptions that run operations directly on persistent storage). Any DBMS that wants to operate on large amounts of data must therefore be able to move data back and forth between disk and memory efficiently, and the component responsible for this is the **buffer pool manager**. Fundamentally, a disk-oriented database must bridge the gap between "data lives on disk (cheap, capacious, survives power loss)" and "the CPU can only operate on data in memory (fast, expensive, volatile)".

At a high level, the buffer pool manager moves physical pages of data back and forth between buffers in main memory and persistent storage. It also acts as a **cache**: it keeps frequently used pages in memory for faster access and evicts unused, "cold" pages back out to storage. Ideally, it should "appear" to the DBMS as if the entire database resides in memory, even when the database is larger than the available memory; the DBMS should not have to worry about how pages are fetched or managed, and only needs valid pointers to memory locations to perform its operations.

When designing the buffer pool, we optimize for two things:

1. **Spatial control** refers to where pages are physically located on disk: the goal is to keep pages that are used together often as physically close together as possible, which can help with prefetching and other optimizations.
2. **Temporal control** refers to when pages are brought into memory and when they are written back out: the goal is to minimize the number of stalls caused by having to read data from disk.

## The Buffer Pool: An In-Memory Cache of Disk Pages

The **buffer pool** is an in-memory cache of pages sitting between memory and disk: in essence, it is a large memory region allocated inside the DBMS to temporarily store pages, organized as an array of **fixed-size frames**, each of which holds exactly one page. When the DBMS requests a page, the buffer pool manager first checks whether the page is already stored in one of the frames; on a miss, the page is read from disk into a free frame. We treat the buffer pool manager as a **write-back cache**, where dirty pages are buffered and not written to disk immediately on mutation; this contrasts with a **write-through cache**, in which any change is immediately propagated to disk.

The DBMS needs buffer pool memory for many different things (just as most programs need memory for different data structures):

- Tuple storage and indexes;
- Sorting and join buffers;
- Query and dictionary caches;
- Maintenance and log buffers.

Depending on the implementation, these do not always have to be backed by disk or the buffer pool manager, and can simply rely on memory allocators such as malloc.

A **page directory** is also maintained on disk: the mapping from **page IDs** to page locations in the database files. All changes to the page directory must be recorded on disk so that the DBMS can find the pages on restart; it is often (but not always) kept in memory as well to minimize latency, since it has to be read before any physical page can be accessed.

### Page Table vs. Page Directory

The **page table** is an in-memory hash table that keeps track of the pages that are currently in memory. It maps page IDs to frame locations in the buffer pool. Because the order of pages in the buffer pool does not necessarily reflect their order on disk, this extra indirection layer makes it possible to locate pages within the pool. The page table also maintains additional metadata per page: a dirty flag and a pin/reference counter.

The **dirty flag** is set by a thread whenever it modifies a page. It tells the storage manager that the page must be written back to disk before it can be evicted.

The **pin/reference counter** tracks the number of threads currently accessing that page (either reading or modifying it). A thread has to increment the counter before it accesses the page. As long as a page's pin count is greater than zero, the storage manager is not allowed to evict it from memory. Pinning does not prevent other transactions from accessing the page concurrently. If the buffer pool is full and no non-pinned page can be evicted, an out-of-memory error is thrown.

The two are easily confused; keep them straight:

| Aspect | Page directory | Page table |
| --- | --- | --- |
| Where it lives | On disk; all changes must be recorded on disk | In memory; no need to store it on disk |
| Mapping it records | Page ID → physical location in the database files | Page ID → copy of the page in a buffer pool frame |
| Purpose | Locating physical pages after a restart | Locating in-memory pages; also carries the dirty flag and pin counter |

### The Buffer Pool Manager Interface

Upper layers (the execution engine, indexes, storage models) use the buffer pool through a fixed interface. Below is a sketch of a typical buffer pool manager's interface; the method names follow the teaching DBMS BusTub:

```cpp
class BufferPoolManager {
 public:
  auto FetchPage(page_id_t page_id) -> Page *;
  auto UnpinPage(page_id_t page_id, bool is_dirty) -> bool;
  auto NewPage(page_id_t *page_id) -> Page *;
  auto DeletePage(page_id_t page_id) -> bool;
  auto FlushPage(page_id_t page_id) -> bool;
};
```

`FetchPage(page_id)`: fetch a page by its ID. If the page is already in the buffer pool (a hit), increment its pin counter and return the frame pointer; on a miss, obtain a frame, read the page from disk into it, register it in the page table, and return.

`UnpinPage(page_id, is_dirty)`: when a thread is done with a page, it must "unpin" it, decrementing the pin counter; only once the counter reaches zero does the page become an eviction candidate again. If the page was modified during use, the dirty flag should be set.

`NewPage` and `DeletePage`: the former allocates a new page — grab a free frame, register the metadata, and return the new page ID; the latter deletes a page from the buffer pool and from disk, failing if the frame is still pinned.

`FlushPage(page_id)`: writes the given page from memory back to disk, to explicitly force memory and disk into sync.

A typical fetch–latch–modify–unpin sequence looks like this:

```cpp
Page *page = bpm->FetchPage(page_id);
page->WLatch();
// critical section: read/write the page contents
page->WUnlatch();
bpm->UnpinPage(page_id, /*is_dirty=*/true);
```

The rules are clear: **fetch and unpin must be paired**; a pinned page is never evicted; when unpinning, state whether the page was dirtied.

On a miss, the buffer pool manager obtains a frame as follows:

1. Check the page table to confirm the miss; a free frame is needed;
2. If there is no free frame, ask the replacement policy for a victim frame (pinned pages are not candidates);
3. If the victim is dirty, write it back to disk first; a clean page is simply dropped;
4. Read the target page from disk into the frame;
5. Register "page ID → frame location" in the page table, set the pin count to 1, and return the page pointer.

## Locks vs. Latches

When discussing how the DBMS protects its internal elements, we must distinguish **locks** from **latches**:

| Aspect | Lock | Latch |
| --- | --- | --- |
| What it protects | The logical contents of the database: tuples, tables, databases | Critical sections of internal data structures: hash tables, regions of memory |
| Level | A high-level, logical primitive | A low-level protection primitive |
| Duration | Held by a transaction until commit or abort | Held only for the duration of a single operation |
| Rollback | Must be able to roll back changes | No rollback needed |
| Typical implementation | Lock manager | Mutexes, conditional variables |

While queries run, the DBMS can expose to the user which locks are being held; latches are purely an internal implementation detail.

### Why Not Just Use the Operating System?

One might ask: since the OS already provides a page cache, why not just use memory-mapped files (mmap) and let the OS manage memory for us? mmap has several serious problems:

1. **Transaction safety**: the OS can flush dirty pages at any time;
2. **I/O stalls**: the DBMS does not know which pages are in memory, and the OS might stall a thread on a page fault;
3. **Error handling**: it is difficult to validate pages; any page access can cause a SIGBUS signal that the DBMS must then handle;
4. **Performance issues**: contention on internal OS data structures, TLB shootdowns.

There are some solutions to some of these problems (madvise, mlock, msync), but using these syscalls to get the OS to behave correctly is just as onerous as managing memory yourself.

The DBMS almost always wants to control these things itself, and can do a better job than the OS:

1. Flushing dirty pages to disk in the correct order;
2. Specialized prefetching;
3. Better buffer replacement policies;
4. Thread/process scheduling.

**The Operating System is not your friend.**

## Buffer Replacement Policies

When the DBMS needs to free up a frame to make room for a new page, it must decide which page to evict from the buffer pool; the rule that makes this decision is the **replacement policy**. The implementation goals of replacement policies are correctness, accuracy, speed, and metadata overhead. Remember: a pinned page cannot be evicted.

### LRU: Least Recently Used

**LRU** (Least Recently Used) maintains a timestamp of when each page was last accessed, and evicts the page with the oldest timestamp. For example, given the access order A, B, C, A, the last-access times are A@4, B@2, C@3, and the victim is B. To reduce the search time on eviction, the timestamps can be stored in a separate data structure, such as a queue that keeps pages in sorted order.

However, keeping such a data structure sorted and storing large timestamps has a prohibitive overhead — exactly the cost the CLOCK policy below is designed to avoid.

### CLOCK

The **CLOCK** policy is an approximation of LRU that needs no separate timestamp per page. Each page is given a **reference bit**, set to 1 whenever the page is accessed (some implementations allow an actual reference counter greater than 1). Pages are arranged in a circular buffer with a "clock hand". When an eviction is requested, sweep the hand: if the current page's bit is 1, set it to zero; if it is 0, evict that page, bring the new page in its place, and move the hand forward. The clock also remembers its position between evictions.

Restated in words from the figure in the official notes: five frames arranged in a circle; page 1 has just been referenced and set to 1; the state of the frames before the sweep is:

| Frame | Reference bit before the sweep | What the clock hand does |
| --- | --- | --- |
| Page 1 | 1 | Clear to 0, hand moves on |
| Page 2 | 1 | Clear to 0, hand moves on |
| Page 3 | 1 | Clear to 0, hand moves on |
| Page 4 | 1 | Clear to 0, hand moves on |
| Page 5 | 0 | Evict page 5; place the new page in this frame |

This sweep gives pages 1 through 4 a pass, and the hand finally finds its victim at page 5, whose reference bit is 0 — **recently touched pages get a "second chance"**, which is exactly how CLOCK avoids per-page timestamps.

### Problems with LRU and CLOCK

LRU and CLOCK are both susceptible to **sequential flooding**: the buffer pool's contents are polluted by a sequential scan. Because a sequential scan reads many pages quickly, the buffer pool fills up, and pages from other queries get evicted on account of their earlier timestamps. In this scenario, the most recent timestamp is exactly the wrong thing to act on.

LRU also ignores access **frequency**: a page that is frequently accessed over time should not be evicted just because it was not touched recently.

### LRU-K

One improvement is **LRU-K**, which tracks the history of the last K references as timestamps and computes the interval between subsequent accesses; this history is used to predict the next time a page will be accessed. Its core idea is to look at the "K-th most recent access backward": not how long ago the last access was (LRU's view), but how long ago the K-th-to-last access was.

$$d_k(P, t_{\mathrm{now}}) = t_{\mathrm{now}} - a_k(P)$$

where $a_k(P)$ is the time of the k-th most recent access to page $P$. LRU-K evicts the page with the largest $d_k$: the greater the backward K-th access distance, the sparser the page's access pattern, and the further away its next access is predicted to be. Pages with fewer than K accesses are typically evicted first-in, first-out. BusTub's Project 1 asks you to implement an LRU-K replacer — the first time this course turns lecture theory into real database code.

Let the current time be $t_{\mathrm{now}} = 10$ and $K = 2$; compare pages P and Q:

| Page | Last three access times | Time since last access (LRU's view) | Backward 2nd access distance (LRU-2's view) |
| --- | --- | --- | --- |
| P | 1, 2, 10 | 0 | 8 |
| Q | 7, 8, 9 | 1 | 2 |

Under LRU, Q should be evicted (its last access is older); under LRU-2, P should be evicted (8 > 2). P's pattern is "long gaps with occasional accesses"; Q's is "steady, back-to-back accesses", predicting that Q will be used again sooner — keeping Q and evicting P fits the interval-based prediction, and that is exactly where LRU-K beats LRU.

LRU-K's costs are just as clear: it must store K timestamps per page, a higher overhead, and it must also maintain an in-memory cache of recently evicted pages to prevent thrashing and retain some history for freshly evicted pages.

An approximation of LRU-2 uses two linked lists and only evicts from the old list: when a page is accessed and is already in the old list, move it to the front of the young list; otherwise put it at the front of the old list.

Two further ideas:

1. **Localization per query**: the DBMS chooses which pages to evict on a per-query or per-transaction basis, minimizing the pollution of the buffer pool by each query;
2. **Priority hints**: transactions tell the buffer pool whether a page is important or not, based on the context of each page during query execution.

### Dirty Pages and Background Writing

Pages/frames track a dirty flag marking pages that have been modified by the DBMS. Eviction comes in two flavors. The **fast path** is when the page is not dirty: the buffer pool manager can simply drop it. The **slow path** is when the page is dirty: the manager must write the changes back to disk to keep memory and disk in sync.

One way to avoid paying the write-out cost at eviction time is **background writing**: the DBMS periodically walks the page table and writes dirty pages to disk. Once a dirty page is safely written, the DBMS can either evict the page or just unset the dirty flag.

## Disk I/O and the OS Cache

The OS and the hardware try to maximize disk bandwidth by reordering and batching I/O requests, but they do not know which requests are more important than others. The DBMS maintains internal queue(s) to track page read/write requests from the entire system; the priority of these tasks is determined by several factors:

- Sequential vs. random I/O;
- Critical-path task vs. background task;
- Table vs. index vs. log vs. ephemeral data;
- Transaction information;
- User-based SLAs.

The OS does not know any of this and is going to get in the way. Most disk operations go through the OS API; unless explicitly told otherwise, the OS maintains its own filesystem cache (aka page/buffer cache). Most DBMSs use **Direct I/O** (via the O_DIRECT flag) to bypass the OS's cache, avoiding redundant copies of pages and having to manage two eviction policies. PostgreSQL is an example of a database system that uses the OS's page cache.

Side note: fsync has silent errors by default and, on error, marks the page as clean.

Once more: **the Operating System is not your friend.**

## Buffer Pool Optimizations

### Multiple Buffer Pools

The DBMS can maintain multiple buffer pools for different purposes (i.e., a per-database buffer pool or a per-page-type buffer pool); each pool can then adopt local policies tailored to the data stored inside it. This helps reduce latch contention and improve locality. Two approaches map desired pages to a specific buffer pool. **Object IDs** extend the record IDs with an object identifier, and a mapping from objects to specific buffer pools is maintained via these object IDs — finer-grained control over pool allocations, at the cost of storage overhead. **Hashing** hashes the page ID to select which buffer pool to access — a more general, more uniform approach.

### Pre-fetching

The DBMS can also pre-fetch pages based on the query plan: while the first set of pages is still being processed, the second set is already on its way into the buffer pool. The most common form is sequential detection: once the access pattern shows sequentiality, the upcoming pages are read in batches. This is routine when a sequential scan accesses many pages, and a buffer pool manager can also prefetch leaf pages of a tree index to speed up index scans. Note that the prefetched page need not be the next physical page on disk, but the next logical page in the leaf scan.

### Scan Sharing (Synchronized Scans)

Query cursors can reuse data retrieved from storage or operator computations: multiple queries can attach to a single cursor that scans a table. If a query starts a scan and there is already another active scan, the DBMS attaches the second query's cursor to the existing one and keeps track of where the second query joined, so that the scan can be finished for it once the cursor reaches the end of the data structure. This satisfies correctness because the order of scans is not guaranteed by a DBMS, and it is often useful when a table is scanned frequently. Note: **continuous scan sharing** is an academic prototype that constantly runs a sequential scan for certain tables, letting queries hop on and off — but it is very wasteful and costly when paying per I/O.

### Buffer Pool Bypass

With **buffer pool bypass**, the sequential scan operator does not store the fetched pages in the buffer pool, avoiding that overhead; the memory is instead local to the running query. This works well when an operator needs to read a large sequence of pages that are contiguous on disk and will not be used again. Buffer pool bypass can also be used for temporary data (sorting, joins).

## Conclusion

In managing memory, the DBMS can almost always do better than the OS, because it can leverage the semantics of the query plan to make better decisions:

- Which pages to evict;
- How to allocate;
- What to pre-fetch.

The Operating System is not your friend. In the next lecture we turn to the most heavily used in-memory data structure in the buffer pool: hash tables.
