> This page was written by the HINA Association based on the official CMU 15-213 lab handouts (csapp.cs.cmu.edu/3e/labs.html) for bilingual teaching on our platform; the labs belong to and are copyrighted by the original course staff, and are used only for non-commercial learning within our school.

## Lab Notes: mm_malloc and mm_free

Behind the unassuming `malloc(24)` in a C program lies an entire data structure and strategy for managing heap memory. Malloc Lab puts you on the other side of that call: atop a big byte array maintained by `mem_sbrk`, you implement your own `mm_malloc` and `mm_free`. The on-site edition is the simplified first stage of the official lab—the implicit free list allocator: first-fit search plus boundary-tag coalescing of free blocks. The official full version's explicit lists, segregated fits, and throughput contests are outside the judged scope, but once this version makes sense, you hold the core idea of Lecture 9 (dynamic memory allocation), and the little squares in the textbook diagrams start actually moving. It is also the most purely data-structural of the six judged labs: no signals, no system-call timing—just you and a stretch of bytes.

You edit and submit online; the site driver runs fixed scripts against your allocator, checking alignment, overlap, out-of-bounds writes, data preservation, and coalescing behavior, and enforcing a heap-utilization cap. The beauty of this lab is that there is almost no new knowledge—just arithmetic and a list—but one wrong byte is catastrophe. What it tests is engineering discipline: think invariants through first, and be able to draw every step on paper. After this lab, your understanding of 'a pointer is just a byte address with conventions' levels up—header, footer, payload, and block are merely different convention views of the same bytes.

### 1. The Interface and Conventions

The starter code provides four entry points plus a set of conventions (concrete constants follow this page and the judge's checks):

- `mm_init`: initialize the heap—set up the boundary-tag scheme and return 0. The judge calls it first.
- `mm_malloc(size)`: return a payload pointer of at least `size` bytes; the pointer is 8-byte (doubleword) aligned; allocated payloads must not overlap.
- `mm_free(ptr)`: return a previously allocated block, coalescing with adjacent free blocks as soon as possible (immediate coalescing).
- Heap extension: when the heap runs out, grow upward with `mem_sbrk(bytes)`, which returns the old top; all your blocks live inside this array.
- Red lines: no calling the system `malloc`/`free`/`calloc`/`realloc` (the judge scans statically), and no 'hoarding'—extending without ever freeing.

The minimum-size convention: a block consists of at least a header, a payload, and a footer, the header and footer being the boundary tags. Header and footer are 8 bytes each—16 bytes of boundary-tag overhead in total; the payload is rounded to 8 bytes and holds at least 8, so the **minimum block is 24 bytes (header 8 + payload 8 + footer 8)**. Header and footer each store 'block size | allocated bit', the size including the tags themselves and rounded to 8 bytes. The on-site starter code ships **no macros**: pin these constants down yourself with the textbook macro family from Lecture 20 (`PACK`/`GET`/`PUT`), at the top of your implementation, instead of scattering magic numbers.

First meet the stage: the official malloc lab replaces the real kernel with a simulation layer called memlib—`mem_sbrk(n)` raises the 'top' of a big byte array by n bytes and returns the old top, while helpers like `mem_heap_hi()` query the bounds. The site keeps the same model: the heap your allocator manages is just a segment inside that byte array, so 'extending the heap' degrades from a system call to an addition, which is what lets the judge run full scripts in the browser.

### 2. Heap Layout and the Block Structure

Your blocks stack from low to high across the heap. Two sentinels are worth memorizing: a special 'prologue block' at the start of the heap (permanently allocated, never coalesced) and an 'epilogue block' at the end (a size-zero allocated marker)—with them, 'the previous block' and 'the next block' are always defined, sparing the coalescing logic a pile of boundary special cases. Each block looks like this (`bp` is the pointer `mm_malloc` returns; it aims at the payload, not the header):

```text
                    bp
                    v
+--------+-----------------------+--------+
| header |       payload . . .   | footer |   allocated block
+--------+-----------------------+--------+
   size|1                              size|1

+--------+-----------------------+--------+
| header |   (reusable space)    | footer |   free block
+--------+-----------------------+--------+
   size|0                              size|0

header at bp - 8;  footer at bp - 8 + size;  next block at bp - 8 + size + 8
```

The header hides everything you need: shift right by 3 to get the block size (low bits are flags), and 'header 8 bytes + size' walks to the next block—the entire implicit list is traversed by this one arithmetic step. The footer exists for a single reason: it lets `mm_free` find the previous block's header in O(1) ('current footer address − previous size = previous header'), hence the name boundary tag.

Note what this design does not have: no structs, no 'block objects'—a block is just 'a run of bytes with agreed tag meanings'. All access happens through macros plus pointer arithmetic: `PACK` fuses size and flag into one word, `GET`/`PUT` read and write a word, and addresses for the header, footer, and next block all derive from the payload pointer. Name your macros after the textbook conventions in Lecture 20; the value of macros is fixing 'arithmetic that is easy to get wrong' in exactly one place.

Keep the two fragmentations apart: internal fragmentation is the part 'given to you but unused'—produced by 8-byte rounding and by not splitting big blocks, a 'tax of the allocation policy'; external fragmentation is 'plenty of free memory exists, yet no contiguous run is big enough'—produced by not coalescing or by careless splitting, a 'tax of the placement policy'. The trio of implicit list + first fit + immediate coalescing trades some internal fragmentation for controllable external fragmentation—the golden configuration of the teaching version.

Why first fit rather than best fit (searching for the smallest block that fits)? Best fit leaves piles of scraps 'too small for anyone', worsening external fragmentation; first fit is simple, fast, and behaves robustly under immediate coalescing. Its known ailment is debris piling up at low addresses—which is why some implementations continue searching from the last hit (next fit). The on-site judge is designed around first-fit semantics, so use it.

### 3. mm_malloc: Walking the First Fit

The whole idea of `mm_malloc(size)` fits in one spoken sentence: 'walk from the heap start to the end, take the first free block that fits; if the remainder could form a minimum block, split it off; if nothing fits along the way, extend the heap with `mem_sbrk`'. Unrolled into steps:

1. Convert the request into a block requirement: round the payload up to 8-byte alignment, add the boundary tags, and you have the target block size; lift to the minimum block if below it.
2. Starting after the prologue, walk the implicit list: skip allocated blocks; select the first free block that is big enough.
3. On a hit, examine 'remainder = block size − target': if it is at least a minimum block, split into 'allocated + free', rewriting the free half's header and footer; otherwise hand out the whole block (internal fragmentation is a gift to the future). Either way, mark the chosen block's tags allocated.
4. Reaching the epilogue without a hit means extending: `mem_sbrk(target size)`, tag the new memory, and return it as the new block—don't forget that the old epilogue becomes the new block's header and a fresh epilogue goes on the new heap top.
5. Return the payload pointer (header address + 8).

Two details people underestimate. First, 'rounding up' is not rounding to nearest: 8-byte alignment means a 1-byte payload and an 8-byte payload occupy the same block. Second, 'epilogue becomes header' during extension is the most common crash point—the epilogue already sits at a legitimate header position, the new block grows out of it, and many people miss that continuity and break the list right there.

### 4. mm_free: Boundary Tags and the Four Coalescing Cases

After `mm_free` receives the payload pointer it does exactly two things: mark itself free, then look at the neighbors—the same neighbors that were obstacles a second ago are now merger candidates. Whether to merge is decided by the allocation bits of the previous and next blocks—four cases in all:

| Case | Previous | Next | What to do |
| --- | --- | --- | --- |
| 1 | allocated | allocated | No merge; just write your own header and footer |
| 2 | allocated | free | Merge with the next block: write the combined size once into the new header (at the old free block's header) |
| 3 | free | allocated | Merge with the previous block: write the combined size into the previous header, refresh its footer |
| 4 | free | free | Take both: fuse three blocks into one—touch the header once and the footer once |

Cases three and four find the previous block in O(1) purely thanks to the footer: step back 'previous size' from the current header and you land on the previous header. The coalescing principle is 'touch the two ends, not the middle': a free block's interior needs no initialization—write the tags right and the block is legal. After merging, run the invariant through your head: at any instant, no two adjacent blocks on the list may both be free (under immediate coalescing)—that invariant is the theory behind the judge's 'coalescing behavior' check.

### 5. Following a Script on Paper (a Walkthrough)

A judging script is at heart a sequence of 'allocate / free / verify' operations, where verify includes reading payloads back and recomputing heap sizes. Take three commands and draw the heap's evolution on paper (write size and flag in each cell); your implementation should match cell for cell:

```text
mm_init():
  [prologue][epilogue]

a = mm_malloc(1):       payload 1 -> block 16 (tags + 8B payload)
  [prologue][ a:16|1 ][epilogue]

b = mm_malloc(20):      payload 20 -> block 32 (16 tags + 16... round to 8)
  [prologue][ a:16|1 ][ b:32|1 ][epilogue]

mm_free(a):  next(b) allocated, prev(prologue) allocated -> case 1
  [prologue][ a:16|0 ][ b:32|1 ][epilogue]

c = mm_malloc(40):      a(16) too small, extend the heap
  [prologue][ a:16|0 ][ b:32|1 ][ c:48|1 ][epilogue]
```

One more step: when `mm_free(b)` runs, the previous block a is free and the next block c is allocated—case three, fusing a and b into a 48-byte free block; a subsequent `mm_malloc(30)` (block demand 48) reuses that whole block without extending the heap. The judge's 'coalescing behavior' and 'utilization' checks test exactly this chain. If the paper walkthrough is right, whatever remains wrong in code is a typo; if the paper is wrong, do not touch the code yet. Make the evolution diagram a habit: after finishing each function, replay a three-command script in your head and check whether every cell's tags were updated correctly.

### 6. On-Site Judging

The driver exercises your allocator with fixed scripts, checking item by item:

- Alignment: every `mm_malloc` return pointer is 8-byte aligned.
- No overlap: the payload ranges of any two live allocations never intersect (the driver books every returned pointer).
- Bounds and data preservation: the driver writes patterns into payloads and reads them back later—miswritten tags or trampled neighbors break the pattern at once.
- Coalescing behavior: scripts include sequences like 'allocate a, b, c → free b, a, c in that order → request one big block'; with correct immediate coalescing the big request must succeed without extending the heap.
- A utilization cap: after the script finishes, peak heap utilization is checked—implementations that only extend and never merge, drowning in fragmentation, exceed the cap.
- No allocating via system calls; violators score zero.

The definition of 'utilization' deserves precision: peak utilization is the maximum live payload over the whole script divided by the maximum heap size, i.e., $U = P_{max} / H_{max}$—the higher the better. Three behaviors hurt it: extending the heap without coalescing the tail, handing out whole oversized blocks without splitting, and delaying coalescing after a free. The combination of first fit, immediate coalescing, and 'merge the tail before extending' usually clears the site's cap.

Strongly consider implementing an `mm_check` self-audit macro (the judge never runs it, but it saves your debugging time): with `VERBOSE` on, it prints the whole implicit list and verifies that each block's header/footer sizes agree, the flags are legal, and no two adjacent blocks are free. The textbook-style move is a macro you switch off before submitting. The most common root cause of judge timeouts here is a first-fit scan written as an infinite loop (misread tags, the walk never ends)—`mm_check` catches that locally, early. Its three checks—tags agree, flags legal, no adjacent free pairs—mirror the judge's bounds, data-preservation, and coalescing checks: a pocket-sized judge.

### 7. Common Pitfalls

- The size field forgetting to include the tags themselves: one walk step is off by 16 bytes and the list breaks at the first block.
- Wrong masking: extracting the size without stripping the flag bits, or adding the allocated bit into your sums.
- Splitting a remainder smaller than a minimum block anyway: a 'ghost block' the traversal dies on.
- `mm_free` forgetting case four (both neighbors free), or returning after merging only one side.
- After merging, forgetting to refresh the far end's footer (cases three and four most often).
- Not handling `mem_sbrk` returning -1: extending fails and you write anyway.
- `mm_init` forgetting to plant the prologue and epilogue: the very first `mm_malloc` runs off the heap.
- Pointer arithmetic with `int*`: steps of 4 bytes instead of 1—treat heap pointers as `char*` for arithmetic, cast when reading.
- 'Forgetting to subtract the tags': mixing 'payload size' and 'block size'—each is used in a different place and they differ by 16.
- After free, leaving stale flags in the old header/footer: the next merge mistakes the block for an allocated neighbor.
- Not recognizing the epilogue on the walk (size zero, permanently allocated) and writing the loop's stop condition as 'until NULL'—the implicit list has no NULL terminator; the stop condition is the epilogue's flag.
- Treating `mem_sbrk`'s return as a user-ready pointer: it returns the old heap top—you must still write the block's tags yourself and compute the payload pointer before handing it out.

### 8. Self-Check Checklist

- `mm_init` → twenty consecutive `mm_malloc`s → all freed → one big `mm_malloc`: the big block must reuse the coalesced space without extending.
- `mm_check` stays green after every operation: tags agree, no adjacent free pairs, sizes add up.
- Boundary requests of 1, 7, 8, and 9 bytes each exercised the rounding.
- Each of the four coalescing cases verified by a hand-built minimal script.
- The extension path tested for real (request one huge block) and the `mem_sbrk` return value used correctly.
- The judge's coalescing sequence (the a, b, c drill) passes locally before submitting on-site.

The official writeup `malloclab.pdf` and the self-study handout are in this lab item's resources; the official `mdriver` and trace files are the full-version experience, not required for on-site judging. Coalescing with the four cases, boundary tags, and immediate merging are the ground-level intuitions every real allocator—including the glibc malloc you use daily—still builds on; they just upgrade the implicit list to an explicit one, turning the scan cost from O(n) into O(number of free blocks). After this version, the next station is the 'explicit free list'—threading the free blocks into a doubly-linked list inside themselves so first fit no longer scans past allocated blocks; it is also the mainstream route to high scores in the official full version.
