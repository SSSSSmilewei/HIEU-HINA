> This lab guide was compiled into prose by the HIANA Association from the official handout of MiniLab M5 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lectures; the handout is an outline and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## [M5] Parallel Memory Allocator mymalloc (In-Site Judging)

### Background and Task

The memory allocator (malloc/free) is a core component of the C standard library: it manages the whole life cycle of dynamic allocation and reclamation at run time. Multiprocessor systems sharpen its challenge: threads running on different processors may issue allocation or free requests at the same time, and we certainly want those operations to proceed in parallel for better overall performance. Meanwhile, the "large chunks" of memory granted from below via mmap must be organized with suitable data structures, and concurrent access to those structures itself demands careful concurrency control — the allocator is a textbook "shared data structure + concurrent access" problem.

This lab puts you in the allocator designer's seat: in a freestanding environment where almost no library functions are available, implement a multiprocessor-safe memory allocator. The same code could become part of a libc implementation, or live inside an operating-system kernel — no longer allocating virtual memory for processes, but physical memory.

### The Official Requirements

Implement the following two functions, mirroring the malloc/free interface:

```c
void *mymalloc(size_t size); // allocate memory
void  myfree(void *ptr);     // free memory
```

At the bottom you may only use the two functions provided by the framework — wrappers of mmap and munmap that request and release memory in large chunks:

```c
void *vmalloc(void *addr, size_t length); // length must be a multiple of 4096
void  vmfree(void *addr, size_t length);
```

`vmalloc` returns a readable, writable region of `length` bytes on success; `vmfree` gives it back. Beyond these, the submitted code must not use any other library function (freestanding) — that near-zero dependency is exactly what qualifies this code for a kernel. Allocation and reclamation must satisfy:

- **Atomicity**: when several processors request allocations or frees simultaneously, every operation must complete correctly. Note that memory allocated on one processor may be freed on another.
- **No overlap**: blocks returned by `mymalloc` must never overlap; each block owns its address range for its entire lifetime.
- **Alignment**: returned addresses must be 8-byte aligned — the low 3 bits are always 0.
- **Reuse**: memory released by `myfree` must support reallocation rather than becoming unreachable "dead memory"; the allocator must accurately track which memory is free and which is allocated.
- **Error handling**: when a request cannot be satisfied (for example, not enough free memory), `mymalloc` returns `NULL`.
- The returned memory need not be initialized (libc's malloc also skips zeroing for performance — a design that has caused security problems); assigning an initial value (say, zero) is of course a harmless idea.

To force dynamic management of heap regions of varying sizes, the official rules also state: the static part of the binary (code, data, and bss in 64-bit mode) must not exceed 1 MiB — the judge runs `size` on it and rejects oversized submissions; the data structures that manage the heap must live in the heap, not in static storage. Only spin-based mutual exclusion is allowed in this lab — no pthreads or other thread libraries — and the framework hands you a spinlock built from atomic operations.

### A Mathematical Definition of Correctness

Let the heap region be a set of pairwise disjoint intervals H, initially empty:

$$H = \{ [\ell_0, r_0),\ [\ell_1, r_1),\ \ldots,\ [\ell_n, r_n) \}$$

For the heap region `H` at any moment, the two operations behave as follows:

- `mymalloc(s)` allocates `s` bytes as an interval `[ℓ, r)` inside the available memory; the new interval must not intersect any interval in `H`; after the allocation the heap becomes `H` together with the new interval; the return value is the left endpoint `ℓ`.
- `myfree(ℓ)` removes an existing interval `[ℓ, r)` from `H`. If `ℓ` is not the left endpoint of any interval, the behavior is undefined — the caller is obliged to free exactly an allocated block.

This definition makes "correct" precise, but the real difficulty lies elsewhere: an allocator that is almost entirely wrong is easy to diagnose; the terrifying case is a single concurrency bug hiding in a corner-case interleaving, surfacing nondeterministically after deployment, when nobody would think to suspect a module written months earlier. Take correctness seriously — sooner or later you will leave the Online Judge behind and build things nobody has built before.

### Hard Tests: Correctness versus Scalability

Being correct alone is not hard: one big lock guarding a serial data structure (for example a balanced tree answering allocations in O(log n)) is a correct multiprocessor allocator. But the official hard tests also demand performance:

- allocations on different processors should proceed in parallel as much as possible, minimizing processors waiting for one another;
- fragmentation must stay within a reasonable bound: "free memory exists but my algorithm cannot find it" is acceptable; failing allocations while the system still has plenty of free memory leads to hard test failure;
- implementations that are too slow (for example a global lock around a free list that is walked linearly) also fail the hard tests.

Correctness and scalability are naturally in tension — that is the point of this lab: we solve it the "systems" way, not by inventing clever algorithms or data structures, but by observing how real programs allocate memory and designing the mechanism around that. Tree-shaped structures (the interval tree of Introduction to Algorithms, for instance) tend to hit bottlenecks under parallelism; modern allocators all choose simpler, more system-flavored approaches.

### Fast/Slow Path: The Core Idea of Modern Allocators

Here is the lab's spoiler: with a decent choice of data structure, the bottleneck is mutual exclusion itself — every thread competing for the same lock, and spinning wastes multiprocessor compute. The main idea of modern malloc/free implementations is to separate the fast path from the slow path (fast/slow path): fast-path allocation completes thread-locally with no locking at all; only when local memory runs out does the allocator enter the slow path and fetch more from the global structure.

A natural implementation buckets blocks by size class: give every block an 8-byte header recording its full size, so `myfree` reads the header and knows which free list to return the block to; keep a per-thread free list for every size class — most allocations and frees touch only the thread's own lists, lock-free by construction; refill from `vmalloc` when a local list runs empty. The framework's spinlock serves the slow path. On the judge, an inline-assembly `gettid` partitions threads:

```c
static inline pid_t gettid(void) {
    pid_t tid;
    __asm__ volatile (
        "syscall"
        : "=a" (tid)
        : "0" (SYS_gettid)
        : "rcx", "r11", "memory"
    );
    return tid;
}
```

### In-Site Judging: Two Phases

The in-site version is adapted from the official lab with the same interface and constraints; the driver selects a phase by reading one integer from standard input:

| Phase | Name | What it checks |
| --- | --- | --- |
| `1` | Correctness | resident blocks, rounds of "allocate a batch — verify — free the batch", half-reuse, big blocks, a cumulative page bound, a huge request returning NULL |
| `2` | Parallel stress | 4 threads × 256 alloc/write/free cycles each, full byte verification plus the page bound |

Efficiency is characterized the way the official hard tests intend: the driver counts the cumulative bytes granted by `vmalloc` (handing a free page back to `vmalloc` and asking again also accumulates), replacing the official timing floor with a page bound — "one big lock + walking a list" is correct but fails on the page count. Each check prints `ok`; any failure is judged WA; every correct implementation prints exactly the same output, independent of the addresses it happened to return. Sizes range from 1 byte to 12 KB per allocation; the time limit is 4000 ms and the memory limit 256 MB. The judging environment matches the official Online Judge (Ubuntu container, single-file gcc build); compile and test locally before submitting.

### Testing and Debugging Advice

malloc/free themselves are not hard — some two hundred lines work well on "normal" workloads; you will soon have a version that passes the smoke tests and runs a randomly generated stream of sequential malloc/free requests with everything green — and then the Online Judge hands you a merciless Wrong Answer. That is when the real diagnosis begins, and a handful of unit tests are nowhere near enough. The hard part is finding the hidden concurrency bugs: randomly generated sequential requests usually prove nothing, so you need a test framework in which you implement categories of tests and run them with one command, plus genuinely concurrent workloads:

- log every allocation and free (address, thread, size), then check the log with a second script for double allocation, use-after-free and other classic memory errors;
- beware the probe effect: logging itself may mask the very bug you are hunting — a clean run with logs does not certify correctness;
- raise the time limit in testkit so stress tests run longer, and vary thread counts and request patterns to cover the "allocated on one processor, freed on another" scenario.

Performance tuning also starts from the workload: optimization without a workload is charlatanism (Premature optimization is the root of all evil). First build a realistic workload that can actually measure performance, then use the mature tooling (trace, profiler) to locate the bottleneck — never guess and patch at random.

### Summary

malloc/free is a classic case of separating mechanism from policy: the allocation interface is minimal, yet it must serve extremely diverse access patterns — and that is what makes the policy hard. "Automatic" has always been the holy grail of system builders — modern language runtimes replace manual freeing with garbage collection, use-after-free and double-free disappear, and memory leaks become far rarer; but automation's performance ultimately cannot serve every workload, and Rust walks back to a point between manual and automatic management. What the right abstraction is may stay open for a long time.

### Where This Lab Sits in the Course

This lab is the practice of Lecture 14 (mutual exclusion) and Lecture 16 (synchronization): implementing a spinlock, delimiting critical sections, and the systems thinking of reducing lock contention. The thread-local storage and fine-grained locking of Lecture 18 are the theoretical backbone of this lab's fast/slow path idea.
