> These lecture notes were compiled by the HINA Association from the official CMU 15-213/18-213 Fall 2015 slides and *Computer Systems: A Programmer's Perspective* (3rd ed.) for bilingual teaching on this site; concepts and examples are copyrighted by the original course staff and textbook authors, and are used only for non-commercial learning within our school.

## Lecture 19: Dynamic Memory Allocation: Basic Concepts

The previous two lectures painted virtual memory as an address space with "as much as you ask for": a page fault arrives and a page materializes. For a C programmer, though, the everyday memory question is humbler — `malloc` a hundred bytes, `free` them when done; what happens in between? Why does forgetting `free` leak memory, and why does freeing twice crash? This lecture steps down into user space to see how malloc/free, this layer of "manual memory management", satisfies arbitrary request sequences on a stretch of virtual memory called the heap, using a bookkeeping system of its own. First the requirements and the constraints: why dynamic allocation exists, what rules an allocator must obey, and how throughput trades off against utilization; then we build the most primitive design — the implicit free list — erecting one by one the primitives that every allocator shares: headers, boundary tags, placement, splitting, and coalescing. These primitives will be reused verbatim in the next lecture: explicit lists and segregated lists merely reorganize the free blocks, wasting not one bookkeeping field — go slowly and dig into the details here, and it all pays interest later.

### Why Dynamic Allocation

Two motives, and neither can be dodged. First, the sizes of many data structures are known only at run time: you learn a line's length by reading the line, and a table's size by counting connections; C99 variable-length arrays live on the stack, and a big enough one hits the stack top. Second, many objects must outlive the function that created them: stack variables evaporate on return, but a network connection's buffer or a server's session table must survive the call that made it.

```c
void foo(size_t n)
{
    /* size known only at run time: a VLA lives on the stack
       and dies when foo returns */
    int vla[n];

    /* a heap block outlives this call */
    int *p = malloc(n * sizeof(int));
    if (p == NULL) {
        perror("malloc");
        exit(1);
    }

    /* ... use vla and p ... */

    free(p);
}
```

The two styles in the example: `vla` is managed automatically with the stack frame — one return, one pop of the stack pointer, gone; the block `p` points at lives on the heap, its fate owned by the caller — the pointer can be filed in a global table, handed to another thread, or kept for the next call, until somebody explicitly frees it. Every byte of the heap has someone "responsible for returning it on time", and this manual discipline is at once what makes C efficient and what makes it dangerous.

### The Semantics of the malloc Family

Four functions form a small language whose contracts deserve memorizing:

```c
#include <stdlib.h>

void *malloc(size_t size);
void *calloc(size_t nmemb, size_t size);
void *realloc(void *ptr, size_t size);
void free(void *ptr);
```

- malloc returns a pointer to a block of at least size bytes, uninitialized; aligned to 8-byte (x86) or 16-byte (x86-64) boundaries; on failure it returns NULL and sets errno.
- With size 0, malloc may return NULL or a unique pointer that can be safely freed — both implementations are conforming.
- free(p) returns the block to the pool; p must have come from some malloc/realloc; free(NULL) is a defined no-op.
- calloc is the zeroing malloc: nmemb × size, and it fails on multiplication overflow instead of handing back a wrapped-around size.
- realloc resizes an old block: expand in place, shrink in place, or relocate wholesale, preserving min(old, new) bytes; on failure the old block survives untouched.

Two everyday usage points. First, check the return value: the textbook skeleton is always `if (p == NULL) { perror("malloc"); exit(1); }`, with production code choosing its own fallbacks. Second, `free` carries no size — the allocator must reverse-lookup the block's size from the pointer alone, which is the job of the header hidden in front of the block, the main course ahead. Note also where the "16-byte alignment" contract comes from: on x86-64, SSE and friends demand aligned accesses, and the previous unit's "aligned is fast" conclusion is written into malloc's contract as a hard promise.

realloc deserves three named traps of its own. First, writing `p = realloc(p, size)`: on failure it returns NULL while the old block survives, but p has already been overwritten with NULL — the old block is orphaned, a leak; the correct pattern catches the return in a temporary first. Second, after a relocation the old pointer is void: holding both old and new pointers to the same logical data and updating one side is a classic accident. Third, realloc(p, 0) varies by implementation (free the old block and return NULL, or return a unique pointer) — do not bet the program on it. In one sentence: treat realloc as "a possibly-relocating malloc+free combo" and check every return.

Add an ownership rule that saves more projects than API details: every block must have exactly one clearly designated person responsible for freeing it. A data structure owns its nodes — fix the order of "free the node before unlinking it" or after; an interface must state whether the allocator frees or the caller frees; blocks crossing threads need a ledger. Programs with muddled ownership sooner or later land in double-frees and leaks flying together, and untangling it then costs far more than a few lines.

### The Floor Beneath: Where the Heap Comes From

In the previous lecture's address-space diagram, the heap sits above .bss with brk pointing at its top. The kernel's tools are primitive: brk/sbrk move exactly one dial, the heap break — sbrk(k) moves the break up by k bytes and returns the old break; on failure it returns -1; sbrk(0) asks where the break is. The allocator is a software layer built on these calls: buy wholesale from the kernel, sell retail to the program.

```c
#include <unistd.h>

void *sbrk(intptr_t increment);
/* Returns the previous break on success, (void *)-1 on error.
   sbrk(0) reports where the break currently is. */
```

There is also a direction problem: sbrk can shrink too, but only from the top — if the block at the top is still allocated, the heap cannot be returned; so real allocators almost never hand memory back to the kernel, and brk behaves like a warehouse door that opens one way. This is one of the common explanations for a long-running program's resident memory never shrinking. Modern kernels add mmap: large requests (glibc routes anything above 128 KB) go straight to anonymous mappings, returned wholesale with munmap, cleaner than squeezing them out of the brk heap, which serves only small and medium blocks.

The companion lab models this with mem_sbrk: it moves the top of the simulated heap up by the requested bytes, returns the old top, and fails past the limit — the same semantics as the real sbrk, and the only legal channel for "asking the kernel for memory" in the lab. All of malloc/free is then entirely your own code: the kernel knows nothing of blocks or free space, only the break. The division of labor is crisp: the kernel hands out pages, malloc hands out blocks — a page is the minimal unit of physical memory management (previous lecture), a block the minimal rental unit in the application's eyes; all of the allocator's cleverness, and all of its bugs, live in the block-level bookkeeping inside pages.

### The Allocator's Dilemma: Throughput versus Utilization

Given a request sequence $R_0, R_1, \ldots, R_{k}, \ldots$, two rulers grade the allocator. The first is throughput: completed malloc/free operations per second. The official example: 5,000 mallocs and 5,000 frees in 10 seconds rate 1,000 operations per second. The second is peak memory utilization. Let $p_k$ be the aggregate payload — the total number of bytes the application actually requested — after request $k$ completes, and $h_k$ the current heap size (assumed never to shrink); then:

$$U_k = \max_{0 \le i \le k} \frac{p_i}{h_i}$$

Intuitively: utilization measures how many times over the application's requested bytes have stretched the heap, taking the historical worst. The two goals routinely fight: leave generous margins around every block and searches fly (beautiful throughput) while utilization collapses; pack to the byte and utilization climbs while every search and coalesce starts burning time. Allocator design balances the two — and must balance them in total ignorance of what comes next.

For scale, real-world numbers: a mature allocator serves a malloc/free in tens of nanoseconds, throughput in the tens of millions per second; good strategies hold utilization above 90% on typical loads. The Malloc Lab's bar sits in the same neighborhood — only when both numbers pass is a design engineering-grade.

### Fragmentation: The Allocator's Chronic Disease

Low utilization has two case files: internal and external fragmentation. Internal fragmentation: the block is larger than the payload, and the excess is wasted exclusively on that one block. Three causes:

- The heap's own data structures — headers, footers, links — unavoidable in every block, a smaller fraction of larger blocks.
- Alignment padding — under a 16-byte rule, a 1-byte request still takes 16 bytes.
- Deliberate policy — serving a small request from a big block on purpose, to avoid shredding it.

Internal fragmentation depends only on the pattern of past requests, so it is measurable: block count times average overhead is a decent estimate. External fragmentation is the other case file: enough total free memory exists, but no single contiguous free block fits the new request. The official vignette: `p1 = malloc(4)`, `p2 = malloc(5)`, `p3 = malloc(6)`, then `free(p2)`, then `malloc(6)` — 5 free bytes exist, but no single block reaches 6. Oops. External fragmentation depends on the pattern of future requests, cannot be measured in advance, and can only be prevented by policy — which is why placement deserves its own section.

The two case files also flare up together: tight packing cures external fragmentation but, with blocks crammed and shreds accumulating, raises the internal-overhead share; loose packing does the reverse. Every policy decision in the sections ahead is essentially a prescription balancing these two — judge a policy by one file alone and you will misdiagnose.

### The Constraints an Allocator Must Obey

Rules for both sides, which together add up to "why this problem is hard":

- Applications may issue malloc and free in any order, at any spacing, and a free must target a genuinely allocated block — the allocator knows nothing about the sequence and cannot refuse.
- It must respond immediately: no batching, no reordering, no "come back later".
- It may touch only free memory: not one byte of an allocated block may be modified.
- Blocks must satisfy alignment (8 or 16 bytes on Linux).
- Once allocated, a block must never be moved — compaction is forbidden, because the program holds the old pointer, and moving it would dangle.

Read the constraints backwards and you see how easy other worlds have it: garbage-collected languages may move objects (the runtime rewrites pointers) and may pause (during GC), enabling copying and generational layouts; C's allocator competes under the strictest rules — exactly why it deserves a lecture of its own. One more thread to tie off: free receives only a pointer, so the size must be discoverable, and each block's header must therefore carry its own size. The constraint list is not a scare; every following section answers one of its lines.

### The Implicit Free List: The Most Primitive Design

The heap is organized into blocks, each beginning with a header: one word holding "size + allocated bit". The header alone determines the block's boundaries — follow the size and you can hop from heap start to heap end; no explicit pointers are needed, and all blocks are naturally strung into one line.

```text
          31                     3  2  1  0
header:  |     block size (bytes)   |  | a |    a = 1: allocated
          ---------------------------------------   a = 0: free
         |             payload               |
         |    padding for alignment ...      |
next block starts at (this header + size)
```

The bit-packing trick saves a word: blocks are double-word aligned, so the low 3 bits of the byte size are always 0 — repurpose the lowest bit as the allocated flag: 0 free, 1 allocated; mask it off when reading the size (the official code writes `& -2`). One word carries two essential fields — a classic move in information density. This lecture keeps the slides' word-addressed model: 1 word = 4 bytes, block sizes are multiples of a double word (8 bytes); real machines additionally honor malloc's 16-byte promise, with exactly the same ideas.

A standard small heap snapshot (headers labeled size-in-bytes / allocated bit):

```text
 start of the heap
 | 8/0 | 16/1 | 32/0 | 16/1 | 0/1 |
                                      end-of-heap sentinel
 free blocks unshaded, allocated blocks shaded
```

Read it left to right: an 8-byte free block, a 16-byte allocated one, a 32-byte free one, a 16-byte allocated one, and at the end the 0/1 sentinel — size 0 and "allocated" — which stops traversal loops naturally. This invisible chain of headers is the implicit free list: free blocks are not organized separately, and finding them means walking the whole line block by block. The slides' first-fit search loop shows it at a glance:

```c
p = start;
while ((p < end) &&
       ((*p & 1) ||         /* already allocated */
        (*p <= len)))       /* too small */
    p = p + (*p & -2);      /* goto next block (word addressed) */
```

Start at the heap top, skip the allocated and the too-small, stop at the end; `*p & -2` masks the allocated bit off the size, hopping to the next block in one step. The search cost is proportional to the number of blocks skipped, and that number only grows — the longer the heap, the slower malloc, and the structural defect of the implicit list is written right into this loop.

### Placement Policies: first-fit, next-fit, best-fit

When malloc(k) arrives, a block must be found for it, and which block to take is policy. The three classics:

| Policy | Search | Character |
|---|---|---|
| first-fit | scan from the start, take the first that fits | simple; splinters pile up at the front |
| next-fit | resume scanning where the last search stopped | less retracing; studies report worse fragmentation |
| best-fit | scan everything, take the smallest fit | small fragments; usually slower |

First-fit tends to accumulate ever-smaller splinters at the head of the list (the official term is exactly "splinters"), because small requests always gnaw the big blocks at the front first; next-fit avoids rescanning the front, giving better throughput, but several studies report its fragmentation is often worse; best-fit runs the full scan every time, minimizing fragments at maximum cost in speed. One textbook aside worth remembering: segregated free lists (next lecture) approximate best-fit placement at very low cost — plant the idea here.

### Splitting: What to Do with the Leftover

Having chosen a free block larger than the request, giving the whole block away is wasteful, so the usual move is to split: carve out a new allocated block of the requested size and leave the rest on the chain as a new free block.

```text
free block:  | 6/0 |   6 words of payload   |
addblock(p, 4):
             | 4/1 | 2/0 |  remainder becomes a 2-word free block
```

The implementation skeleton (the slides' word-addressed model, sizes in words):

```c
void addblock(ptr p, int len)
{
    int newsize = ((len + 1) >> 1) << 1;   /* round up to even */
    int oldsize = *p & -2;                  /* mask out low bit */
    *p = newsize | 1;                       /* set new length + allocated bit */
    if (newsize < oldsize)
        *(p + newsize) = oldsize - newsize; /* header of the remainder */
}
```

Four lines, four duties: round the requested words up to even (double-word alignment), read the old size from the header (alloc bit masked), write the new size with the allocated bit set, and if anything is left, write a fresh header for the remainder. A worked example gathers all three constraints: a 9-word free block, a 3-word request. The request rounds to 4; the remainder is 9−4=5 words — odd, violating double-word alignment, and rounding it to 6 would need 4+6=10 > 9, impossible; so the only legal deal is to give the whole block: 9/1, swallowing 5 words of internal fragmentation. Round-to-even, minimum block size, and bounds, all decided together — that is the whole of splitting policy; the slides deliberately leave the "give the whole block" branch to the reader, and this example is its condition.

Two details deserve a pause. First, which end to carve? The slides place the new allocated block at the low end with the remainder above; both choices exist in practice, the point being not to leave too small a remainder. Second, how small is too small? Once boundary tags (next section) enter, the minimum legal block is 4 words: header 1, payload 2, footer 1 — header plus footer already take 2 words, and one more word of payload still cannot complete a double word; so check before splitting: if the remainder falls below the minimum, do not split — give the whole block and trade a little internal fragmentation for a clean list. That is what "policy" means here: every decision trades one kind of fragmentation for another.

### Freeing and Coalescing

The simplest free implementation is one line: clear the allocated bit in the header, and the block instantly rejoins the allocatable ranks. But stopping there lets the heap fragment fast — adjacent free blocks kept separate ledgers, and whole swaths of usable memory get sliced into mutually blind portions.

```text
heap:  | 4/1 | 4/1 | 4/1 | 2/1 | 2/1 |
free(p) on the middle 4/1 block:
heap:  | 4/1 | 4/0 | 4/1 | 2/1 | 2/1 |
malloc(5):  4 free words here, 2 free words there --
            enough in total, but no single block fits. Oops!
```

The official name is false fragmentation: 6 free words exist (a 4-word block plus a 2-word block), yet malloc(5) finds no single block that fits. The cure is coalescing: on release, look at the neighbors and merge adjacent free blocks into one before putting the block back. Merging with the next block is easy — follow the header size to the next block and read its allocated bit:

```c
void free_block(ptr p)
{
    *p = *p & -2;          /* clear allocated flag */
    next = p + *p;         /* find next block */
    if ((*next & 1) == 0)
        *p = *p + *next;   /* absorb the next block if free */
}
```

Merging with the previous block is hard — standing on the current block, how do you know the previous block's size? Walking back from the heap start costs $O(\text{blocks})$, and paying that on every free is clearly unacceptable.

### Boundary Tags: Letting Coalescing Look Backward

The answer is disarmingly plain: copy the header once more at the end of the block — the boundary tag (Knuth, 1973), also called the footer. To merge backward, step back one word from the current block's header and you read the previous block's footer: size and allocated bit at a glance, all the previous block's information in $O(1)$.

```text
          | header: size | a |
          |        payload and padding        |
          | footer: size | a |   <- copy of the header word
```

On freeing a block, examine both neighbors' allocated bits; four cases:

- Case 1: allocated on both sides — clear your own bit; nothing to merge.
- Case 2: previous allocated, next free — merge with the next: rewrite your header, erase the next header.
- Case 3: previous free, next allocated — merge with the previous: rewrite the previous header, erase your own.
- Case 4: free on both sides — merge all three: rewrite the previous header, erase yours and the next.

Whatever the case, the writes are one header plus one footer, constant time; and header and footer must be maintained in pairs — change the size, write both places; skip the footer and the next backward merge reads a stale size, corrupting the heap on the spot. The elegance has a price: 4 extra footer bytes per block, internal fragmentation up. The slides close with a question — does every block really need the footer? The answer: only free blocks do. Backward merging only ever happens when the previous block is free, and free blocks always carry footers; allocated blocks need not be looked at backward, so their footers can go — the price being one more header bit recording "is the previous block allocated". The optimization rhymes with every move in this lecture: compress information to exactly what is used, no more.

### A Complete Walkthrough: malloc(12) and the free That Follows

All gears are acquainted; start the machine. The heap is the snapshot above, |8/0|16/1|32/0|16/1|0/1| (headers in bytes/allocated bit), and the application requests malloc(12) — in bytes, the new block must hold a 12-byte payload plus a 4-byte header, 16 bytes minimum:

```text
malloc(12): scan  8/0 (too small) -> 16/1 (allocated) -> 32/0 (fits!)
  split at 32/0:
  | 8/0 | 16/1 | 16/1 | 16/0 | 16/1 | 0/1 |
                  ^ returned block   ^ remainder

free(returned block): next block 16/0 is free -> merge forward
  prev block 16/1 is allocated -> no backward merge
  | 8/0 | 16/1 | 32/0 | 16/1 | 0/1 |
```

Walkthrough step one is placement: first-fit scans from the top — 8/0 does not fit (8 < 16), 16/1 is allocated and skipped, 32/0 fits, selected. Step two is splitting: carve the new 16/1 block; the pointer returned to the application points just past its header, of which the application knows nothing; the remaining 16/0 stays on the chain — 16 is a multiple of a double word and passes the minimum-block gate, both gates open. The heap becomes |8/0|16/1|16/1|16/0|16/1|0/1|. Look at the boundary from the other side: for malloc(28), the new block needs 32 bytes, exactly filling the block; the remainder would be zero, so the rule says do not split — hand over the whole block.

A thought experiment for contrast: the same request under best-fit still selects that 32/0 (it is the only block that fits), same result; but if the heap also held a 20/0, best-fit would take it while first-fit never even looks — the policies diverge only when multiple blocks fit, and the cost of the divergence is where fragments end up distributed in the heap. This observation is also one of the seeds of next lecture's segregated lists: pre-sort the "candidates that fit" by size, and the divergence no longer needs to be recomputed per request.

Then the application frees the block it just received, and coalescing takes the stage. Check the neighbors: the previous 16/1 is allocated, no backward merge; the next 16/0 is free — absorb its size, rewrite your own header as 32/0, and the heap returns to |8/0|16/1|32/0|16/1|0/1|, identical to the start. A complete "place — split — free — coalesce" cycle has run; every step was a primitive from earlier sections, but seen end to end, the implicit list stands complete as a machine.

### The Implicit List's Ceiling

Close the account for this design: malloc is a linear $O(\text{blocks})$ search — the more blocks on the heap, the slower, worst case scanning the entire chain; free with boundary tags is $O(1)$, beyond reproach. No production allocator uses an implicit list for general malloc, defeated precisely by the linear allocation time; but the lecture was not wasted — bit-packed headers, splitting, coalescing, and boundary tags are the shared foundation of every design that follows, and not one of them gets torn down and rebuilt.

Beyond the paper model, spend five minutes with a real heap: `malloc(100)` and immediately print the returned address, malloc several times in a row and read the gaps — your allocator's headers and alignment are hiding in those gaps; then watch the brk segment with `pmap` and see exactly when "asking for memory" actually went to the kernel. Finally, link this lecture back to the previous two: malloc manages blocks, the kernel manages pages — when brk advances, the new pages are either already mapped or supplied on demand by a page fault; the time of one malloc has two layers: the allocator's bookkeeping, plus the occasional page fault. Waste also has three layers to account for: internal fragmentation inside blocks, under-utilization inside pages, and external fragmentation across a heap that totals enough but never contiguous — keep the three ledgers separate and utilization becomes discussable. The next lecture cuts where it hurts — searching is too slow: organize free blocks into explicit lists, bucket them by size, and bring malloc down from "scan the whole heap" to "scan one bucket".

### Summary

- Two motives for dynamic allocation: sizes known only at run time, and lifetimes beyond the creating scope; stack and heap divide the labor accordingly, and free's manual discipline is at once C's efficiency and its danger.
- malloc family semantics: uninitialized, 16-byte aligned, NULL + errno on failure, free(NULL) a no-op, malloc(0) may legally return NULL or a unique pointer, realloc may relocate and never loses the old block on failure, calloc zeroes and guards against multiplication overflow.
- Beneath it only brk/sbrk/mmap: the kernel hands out pages, malloc hands out blocks; mem_sbrk is the lab's only legal channel for memory; brk is effectively one-way.
- Two rulers: throughput (operations/second) and peak utilization $U_k = \max p_i/h_i$; they conflict by nature and must be balanced in ignorance of the sequence — a real allocator's passing grade is tens of nanoseconds per operation with 90%-class utilization.
- Fragmentation, internal and external: internal is waste inside blocks (overhead/alignment/policy), decided by the past, measurable; external is "enough total, no single block big enough", decided by the future, preventable only.
- The implicit list strings the heap with headers (size + allocated bit, bit-packed): the first-fit loop shows its linear fate at a glance; placement offers first/next/best; splitting must round, respect the minimum block, and avoid tiny remainders (the 9-words-for-3 worked example gathers all three constraints); freeing must coalesce; boundary tags make backward merging $O(1)$, four cases with one header and one footer each, and only free blocks truly need footers.
- The walkthrough strings the primitives into a machine: malloc(12) does "place — split" on |8/0|16/1|32/0|16/1|0/1|, free does a case-2 merge, and the heap returns exactly to its start; push that circle through by hand and explain where best-fit would turn, and this lecture has landed.
- The ceiling: malloc $O(\text{blocks})$, free $O(1)$ — the next lecture starts cutting here.
