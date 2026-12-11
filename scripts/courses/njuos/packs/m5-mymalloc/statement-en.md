## Background

`malloc`/`free` is a core component of libc: multiple threads on multiple processors may allocate or free memory at the same time. We want them to run **in parallel** while staying correct (no overlap, aligned, reusable). This problem is adapted from MiniLab M5 of Nanjing University's Operating Systems course (Spring 2026): a multiprocessor-safe memory allocator in a near-freestanding environment.

## Task

Implement these two functions in the starter file `mymalloc.c` (see `mymalloc.h` for the interface):

```c
void *mymalloc(size_t size); // allocation
void  myfree(void *ptr);     // reclamation
```

- The only underlying calls allowed are the official `vmalloc`/`vmfree` (implemented in the read-only `harness.c`, semantics of an mmap/munmap wrapper: `length` is a multiple of 4096, thread-safe, granted pages are never reused by vmalloc itself). Your code should not call other library functions (the judge does not enforce this, but please follow the official spirit — this code could go into a kernel).
- **Correctness**: correct under concurrent allocation/free; blocks returned by `mymalloc` never overlap; return addresses are **8-byte aligned**; freed memory must be reusable; return `NULL` when a request cannot be satisfied; `myfree(NULL)` must not crash.
- **Efficiency**: the driver counts the **cumulative** bytes granted by `vmalloc` (note: returning a free page to `vmalloc` and asking for it again also accumulates). Reuse freed memory sensibly — per-size-class thread-local free lists are the idea behind modern allocators (tcmalloc/jemalloc); "one big lock + walking a list" is correct but slow and fails the official hard tests, which the in-house judge models as a cumulative-page bound.

The driver (read-only `test_mymalloc_hiana.c`) reads one integer from standard input: `1` = correctness (4 resident blocks + 40 rounds of "allocate a batch, verify, free the batch" churn + a half-reuse scenario + big-block test + page bound + a huge request returning NULL), `2` = parallel stress (4 threads × 256 alloc/write/free cycles with full byte verification and the page bound). Each check prints `xxx ok`, or `xxx FAIL`, and the driver exits nonzero on any failure (judged WA).

## Input

One integer on a single line: `1` (correctness) or `2` (parallel stress).

## Output

Several lines of `check ok` (or `FAIL`), ending with `driver-exit ok` (or `FAIL`). Any correct implementation prints **exactly the same** content (independent of addresses and page counts).

## Examples

With input `1` the reference solution prints:

```text
churn ok
pages ok
oom ok
phase1 ok
driver-exit ok
```

## Notes

- The simplest way to remember a block's size is an 8-byte header holding the total block size; `myfree` reads the header to know which free list to push the block onto.
- A thread-local cache (`__thread`) makes the fast path lock-free; `vmalloc`/`vmfree` are themselves thread-safe, so each thread can grab its own pages.
- The official lab uses an inline-assembly `syscall` for `gettid` to bucket per-thread; the judged version accepts `__thread` variables or `pthread_self` alike (not checked).

## Constraints

- Single allocations of 1 B – 12 KB; the parallel phase runs 4 threads × 256 iterations.
- Time limit 4000 ms (compiled with `-pthread`), memory limit 256 MB.
