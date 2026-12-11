> These lecture notes were compiled by the HINA Association from the official CMU 15-213/18-213 Fall 2015 slides and *Computer Systems: A Programmer's Perspective* (3rd ed.) for bilingual teaching on this site; concepts and examples are copyrighted by the original course staff and textbook authors, and are used only for non-commercial learning within our school.

## Lecture 20: Dynamic Memory Allocation: Advanced Strategies

The previous lecture built the implicit free list and exposed its ceiling: malloc must scan every block on the heap, and $O(\text{blocks})$ linear time is unusable under real workloads. This lecture speeds things up with three moves — the explicit free list cuts "scan all blocks" down to "scan only free blocks"; segregating by size cuts "scan all free blocks" down to "scan one bucket"; deferred coalescing then shortens the hottest free path. With speed in hand, we turn to another world: how a garbage collector frees the programmer from "remembering to free", how Mark & Sweep decides life and death by reachability, and why a GC written for C can only be "conservative". The last section gathers the memory traps this course keeps stepping on, together with valgrind and ASan. The through-line is a single sentence: correctness before speed — however fast the allocator, one wrong block scores zero. The lecture also settles a recurring exam question: given a workload profile, which rung of the spectrum should you choose; by the end you will see that its answer doubles as the shelf display of industrial allocators.

### Explicit Free Lists: String Only the Free Blocks Together

The implicit list's slowness has a precise root: it treats "all blocks" as the search space, even though allocated blocks are useless to malloc. The explicit free list makes one change: string only the free blocks into a doubly linked list — embedding a prev/next pair inside each free block's payload area. Allocation starts at the list head, and every block skipped is a real candidate; free blocks may sit anywhere in the heap, so "logically adjacent" no longer requires "physically adjacent".

```text
Allocated block (same as before)      Free block
  | header: size | a |                 | header: size | a |
  |        payload and padding      |  | next               |
                                       | prev               |
  (boundary tags still used)           | ... free space ... |
                                       | footer: size | a |
```

The beauty is that this pair of pointers costs no "new memory": a free block is by definition one whose payload is unused, so embedding list pointers there is pure salvage; when the block is eventually allocated, the payload returns to the application and the pointer area is overwritten by data — the allocated block's structure does not change by a single byte. The cost is that a free block must reserve two pointer words of capacity (the slides note: 2 extra words per block), the minimum block grows slightly, and internal fragmentation creeps up. Coalescing still relies on boundary tags: prev/next govern membership in the list, while physical neighbors are still recognized by their footers.

The complexity ledger turns a page at once: malloc drops from $O(\text{all blocks})$ to $O(\text{free blocks})$ — the fuller the heap, the more dramatic the gain: on a 95% occupied heap the implicit list walks past twenty blocks to see one free one, while the explicit list lands on a candidate with every step. The cost is that free goes from "clear one bit" to "list removal": unlink from the predecessor and successor, still $O(1)$, but the code genuinely grows. Where a newly freed block goes on the list is the next small decision:

- LIFO (last-in, first-out): every freed block is inserted at the head. Constant time, simplest code; the drawback is that several studies find its fragmentation worse than address-ordered.
- Address-ordered: the list is always sorted by address, low to high. Insertion requires finding the position (a search), but adjacent merges are always "adjacent on the list too", which controls fragmentation best.

Either way, freeing walks the four coalescing cases from the previous lecture plus list maintenance. A worked mini-example separates the two ledgers: the heap is physically |A/1|B/0|C/0|D/1| with list root → B → C. Now free(D): physically, D merges with its predecessor C into one block; on the list, first remove C (B's next now points where C's did), then insert the merged CD at the head, giving root → CD → B. Neither step can be skipped — merging without removing leaves a stale pointer aimed at CD's belly; removing without merging leaves physical strangers side by side. Recognizing "physical merge" and "list removal" as two independent operations is the single most important thing in implementing explicit lists.

Tabulate the list actions for the four cases and check your operation counts against it as you implement:

| Case | Physical merge | List actions (LIFO insertion) |
|---|---|---|
| prev alloc, next alloc | none | insert new block at head: 1 insert |
| prev alloc, next free | absorb next | remove next, insert new block at head: 1 removal 1 insert |
| prev free, next alloc | absorb prev | remove prev, insert new block at head: 1 removal 1 insert |
| both sides free | merge all three | remove prev and next, insert new block at head: 2 removals 1 insert |

Case three deserves a pause: after merging with the free predecessor, the node representing this stretch of memory was the predecessor's old node — the LIFO approach removes it from its old position, rewrites its size, and re-inserts it at the head, so the invariant "newly freed blocks live at the head" survives unbroken. The contrast with the implicit list is worth recording: allocation goes from "linear in all blocks" to "linear in free blocks", biggest payoff on nearly full heaps; the cost is an extra layer of pointer work on both free and allocate, plus 2 words of pointer space per block. The slides add a note: the explicit list's most common fate is serving as the in-bucket structure for the next section.

### Segregating by Size: segregated free lists

The explicit list squeezed the search space down to the free blocks, but "find a block that fits" still gambles along a linear sequence. Segregated free lists add one index layer: classify blocks by size, and give each size class a list of its own. The official example's classes:

| Size class | Blocks it holds |
|---|---|
| 1–2 words | blocks of 1 to 2 words |
| 3 words | exactly 3 words |
| 4 words | exactly 4 words |
| 5–8 words | 5 to 8 words |
| 9 words and up | ordered from small to large |

Small sizes get one fine-grained bucket each; large sizes commonly bucket by powers of two (16, 32, 64 ...), keeping the bucket count small and the indexing direct. Inside a bucket lives a plain list, or another explicit list, or even a size-ordered red-black tree — segregation is a framework, not a single implementation. Note the bucket spacing must cover the model's minimum block: the official example grades by words in a small model; our boundary-tagged model from Lecture 19 has a 4-word minimum, so the buckets should start at {1–4} and climb by powers of two — the bucketing follows the model.

Allocation becomes table lookup: for an n-byte request, compute its bucket, run first-fit inside that bucket; if the bucket is empty, escalate to the next larger bucket; if every bucket up the chain comes up empty, only then ask the kernel for memory via sbrk, carve out the requested block, and hang the remainder in the largest bucket. Freeing coalesces as usual, then picks the bucket by the merged size — the order must be "coalesce first, then choose the bucket", or adjacent free blocks land in different buckets, blind to each other, and external fragmentation floods back.

Run the Lecture 19 model with buckets {1–4}, {5–8}, {9–16}, {17+} (words). malloc(5): into the {5–8} bucket, first-fit picks an 8-word block — splitting into 5 leaves 3, and 3 words is below the 4-word minimum, so no split: hand over the whole block, swallowing 3 words of internal fragmentation. malloc(4): the {1–4} bucket is empty, escalate to {5–8}, take an 8, split into 4/1 plus 4/0, and file the 4/0 remainder in the {1–4} bucket by its own size. malloc(4) again: the {1–4} bucket happens to hold that very 4/0 — instant hit. The shape of "lookup replacing search" is exactly this: across all three calls, not one irrelevant block was ever scanned.

The official line about "logarithmic time with power-of-two buckets" also comes into focus: the bucket count is proportional to the log of the size range (16 bytes to 16 GB is barely twenty rungs), and one allocation at worst climbs through empty buckets and then scans the few entries of one bucket — the former $O(\log)$, the latter roughly constant, hence the logarithmic total. What actually reassures industry is another property: small requests never escalate — they hit the finest small buckets directly, a constant-length path.

Why do segregated lists win on both fronts? For throughput, each bucket holds few entries, so search is nearly constant — the official wording is "logarithmic time when bucketing by powers of two". For utilization, first-fit inside the target bucket naturally approximates whole-heap best-fit — the promissory note from the last lecture is honored here, and the extreme case "one bucket per block" is exactly best-fit. Add that small requests only ever nibble at small buckets while big blocks are spared the salami treatment, and both fragmentation types are held in check at once. Oversized requests get their own lane: anything above the threshold goes straight to an anonymous mmap, skipping the buckets (glibc and the textbook case both do this), and the whole segment is returned to the kernel when done. Segregated lists are thus the shared answer of textbooks and industry.

### Deferred Coalescing: Book First, Settle Later

Coalescing is good but not free: on the hottest free path, every call inspects neighbors, rewrites header and footer, and touches the list. Deferred coalescing says: on free, merely hang the block back on the list; postpone actual merging until it "absolutely must happen". The official trigger points:

- On allocation failure: before malloc gives up and asks the kernel, it sweeps the list once — adjacent free blocks accumulated in the meantime are merged in one housecleaning.
- When fragmentation crosses a threshold: track the degree of external fragmentation (say, failure counts or free-block counts), and trigger a full merge when the line is crossed.

Whether it pays depends on the workload: if allocation failures are already rare (malloc nearly always hits), deferral reduces most frees to one list insertion, and the coalescing cost is amortized into rare events. The other way around — frequent allocation failures with the working set pressed against the heap ceiling — means paying a housecleaning on nearly every order, and deferral loses. Deferred coalescing pairs naturally with LIFO insertion: a burst of frees piles up near the head, and one housecleaning merges them with the surrounding old free blocks in passing. It is usually a "finishing touch" layer — build correct immediate coalescing first, then consider deferring it.

### The Spectrum of Strategies: From Implicit to Segregated

Line the two lectures' designs up as a spectrum and the trade-offs stand out:

| Design | malloc cost | free cost | Fragmentation control | Workload fit |
|---|---|---|---|---|
| Implicit list | $O(\text{all blocks})$ | $O(1)$ | depends on placement | small heaps, teaching |
| Explicit list | $O(\text{free blocks})$ | $O(1)$ incl. removal | LIFO poor, address-ordered good | general |
| Segregated lists | near $O(1)$ / log | $O(1)$ | approximates best-fit | high throughput, big heaps |

The Malloc Lab's grading traces fall into several kinds: throughput-leaning (masses of small blocks streaming in and out), utilization-leaning (long-running programs with steady occupancy), and mixed stress (alternating sizes, random frees). Each strategy has its strengths — the implicit list need not look bad on short traces, and segregated lists can still stumble on pathologically sparse workloads. The lab hands you exactly this open problem: find your own spot on the spectrum under the scoring formula. Hints stop here — every rung of the spectrum is "faster but more bookkeeping" than the one below, and the concrete implementation choices are yours.

Self-testing need not wait for the grader: run three toy workloads — "masses of small allocations streaming through" measures throughput, "fill the heap then free at random" measures fragmentation, "alternating sizes freed at random" measures the mix; lay the three numbers on the spectrum and see for yourself which rung your implementation sits on and whether the short board is throughput or utilization. When tuning, fix the shortest board — polishing a long board lifts the score not at all.

One detour back to reality: glibc's malloc walks this same spectrum — tcache, fastbins, small/large bins, an entire "bucket by size, one manager per bucket" apparatus, plus a dose of deferred coalescing. After these two lectures, its source reads like a reunion of old friends.

### Garbage Collection: Let the Runtime free for You

The premise behind flawless manual freeing — the program always remembers where every block went — is precisely the one most likely to fail. Garbage collection (GC) hands the responsibility to the runtime: the application only mallocs/news, the collector decides when a block dies, and the criterion is reachability — "can the program still possibly use this block". The official mini-example says it in one glance:

```c
void foo()
{
    int *p = malloc(128);
    return;   /* the block pointed to by p is now garbage */
}
```

After foo returns, no pointer anywhere refers to the 128-byte block and the program can never reach it — it is garbage; yet C's rules require foo itself to remember to free, and forgetting leaks. Languages with GC (Python, Ruby, Java, Lisp, ML ...) have the runtime sweep such blocks periodically; C/C++ also has "conservative" collector libraries you can link against, with limited powers — the why comes shortly.

GC is a family tree, each classic algorithm with a lineage: mark-sweep (McCarthy 1960) moves nothing — this lecture's protagonist; reference counting (Collins 1960) tracks "how many pointers point at this block" per block and collects at zero, but cannot break reference cycles; copying collection (Minsky 1963) moves live blocks wholesale to the other half of memory, compacting as a bonus; generational collectors (Lieberman & Hewitt 1983) exploit the observation that "most blocks die young" and focus reclamation on recently allocated regions. The one we unpack is mark-sweep, because it is the design that bolts directly on top of plain malloc/free.

For a collector to work, it must first trust three assumptions about pointers: the memory manager can tell pointers from non-pointers; every pointer points to the start of a block; pointers are never hidden away (say, cast to an int for storage and cast back later). GC language specifications guarantee the first two, while C's arbitrary pointer arithmetic breaks all three — the root reason GC for C can only be "conservative".

### Reachability and Mark & Sweep

View memory as a directed graph: each allocated block is a node, each pointer to a field inside a block is an edge; locations outside the heap that may hold heap pointers are the roots — registers, the stack, the globals area. A block is reachable if and only if some root has a path to it; unreachable blocks can never be touched by the program and are garbage. Mark & Sweep runs in two phases:

```text
Mark phase: depth-first from the roots
   for each root pointer r: mark(r)

mark(p):
   if p is not a pointer:        do nothing
   if mark bit of p is set:     do nothing (already visited)
   set mark bit of p
   for every word w in block p: mark(w)

Sweep phase: one pass over the whole heap
   for each block b (found by walking sizes):
       if mark bit set:      clear it   (still reachable, keep)
       else if allocated:    free(b)    (garbage)
```

mark walks the graph depth-first, with the mark bit stored in each block's header (the bit Lecture 18 noted was "reserved for the operating system" finally earns its keep); sweep walks from the heap start block by block following size fields — exactly an implicit-list traversal — freeing unmarked allocated blocks in place. One engineering note: recursive mark over a million-node list would blow the C stack, so real implementations iterate with an explicit stack, or park mark bits in a standalone bitmap and leave block headers untouched. The whole scheme bolts directly onto malloc/free: malloc as usual, run a round when memory runs low — elegant mechanics, at the price of a full-program pause. And do not forget: GC is not a replacement for virtual memory but a user-space mechanism built atop the allocator — the blocks sweep frees go back to the heap's free lists; the bookkeeping that never retires is still malloc's own.

That "full-program pause" deserves its own weighing: Mark & Sweep is a stop-the-world design — all application threads freeze during collection, and the bigger the heap and the more roots, the longer the pause — irrelevant to throughput batch jobs, but a perceptible stutter to interactive programs. Industry therefore grew two further branches: incremental collection (slicing the mark work into application execution) and concurrent collection (collector truly running alongside the application), at the price of exploding implementation complexity and the need for read/write barriers. We will not unpack them; do remember this evaluation axis: a GC's pause-time profile is as hard a selection criterion as its space overhead.

Doing GC in C, the trouble starts at mark's first step: is_ptr cannot truly "distinguish pointers". The conservative collector's compromise: any word that looks like a heap address — whether a genuine pointer or a lookalike — is treated as one, and the block it points into is marked reachable. Two consequences. First, false retention: an integer on the stack that happens to land inside some block saves a block that is actually garbage; a conservative GC therefore "does not guarantee collecting all garbage", only that it "never collects a live block". Second, pointers into the middle of a block make locating the block start a problem — the official answer is a balanced binary tree registering every allocated block (sorted by block start address), so any incoming address finds its owning block in $O(\log n)$, with the tree pointers stored in the block header. False retention is only waste; wrongful collection is an accident — this trade-off line belongs in your engineering notebook.

### The C Programmer's Memory-Trap Checklist

The memory incidents this course's labs keep reliving, as a checklist — each item an original from the official slides; read it once before writing code and once after; a blunt remark to go with it: in the data-structure labs, more points are lost to these eight items than to algorithm design:

- Dereferencing bad pointers: `scanf("%d", val)` missing the address-of — val's value is used as a pointer and written through, landing wherever it happens to point.
- Reading uninitialized memory: heap contents are undefined and malloc does not promise zeroed blocks — `y[i] += ...` with y not first zeroed adds garbage.
- Overwriting memory — three classic variants: allocating the wrong size (`int **p = malloc(N*sizeof(int))` should be `sizeof(int *)`); off-by-one (loop condition `i <= N` writes one cell too many); unbounded `gets(s)` — the birthplace of buffer-overflow exploits.
- Misunderstanding pointer arithmetic: `p += sizeof(int)` jumps four elements — pointer arithmetic already counts in units of "size of the pointed-to type", so manually multiplying by sizeof doubles the leap.
- Referencing nonexistent variables: `int *foo() { int val; return &val; }` — returning the address of a stack local makes it a wild address the moment the function returns.
- Freeing blocks multiple times: free(x) then free(x) again — the second free most likely corrupts "the new block that happens to reuse that address", and y's malloc is a common victim.
- Referencing freed blocks: reading or writing x after free(x) — use-after-free: if the address has been reallocated, writing through x modifies someone else's new block; if not, you are stomping released heap memory.
- Failing to free: malloc with no free — a slow chronic poison; sneakier still is "freeing only half": free(head) while every node in the rest of the list is forgotten.

The three overwrite variants each get their official listing; the bug hides in plain sight in each column:

```c
int **p = malloc(N * sizeof(int));       /* wrong: should be sizeof(int *) */
for (i = 0; i <= N; i++)                 /* off-by-one: should be i < N */
    p[i] = malloc(M * sizeof(int));

char s[8];
gets(s);                                 /* no length check whatsoever */

int *search(int *p, int val)
{
    while (*p && *p != val)
        p += sizeof(int);                /* wrong: p++ steps one int */
    return p;
}
```

Three tools for the hunt, one sentence each: gdb excels at catching wild-pointer crashes in the act but cannot see overflows or leaks; valgrind is a runtime binary translator that checks every memory reference as it happens — bad pointers, out-of-bounds writes, use-after-free, leaks, all reported — at the cost of a roughly tenfold slowdown; AddressSanitizer (ASan, `gcc -fsanitize=address`) compiles the checking into your code and crashes you on the spot at the first bad access, with far smaller speed loss — the modern default. glibc's own `MALLOC_CHECK_=3` catches some double frees and works as a lightweight fuse.

Beyond the checklist, two cheap engineering habits: first, set the pointer to NULL immediately after freeing — free(NULL) is a no-op, so a double free gets no chance, and a later wild dereference crashes on the spot at NULL instead of silently overflowing; second, write the comment "who frees this" on the same line as the allocation — Lecture 19's ownership rule, made concrete in half a line of code. The checklist has a second use: when reviewing someone else's memory code, the eight items are a ready-made checklist — walking them one by one beats "feels fine".

### Four Self-Quiz Questions

Answer before reading; all four hide in this lecture's text — getting them all without looking means the lecture has landed:

- Q: With an explicit list plus LIFO, freeing a block whose neighbors on both sides are free — how many list actions? A: remove the predecessor, remove the successor, insert the merged block at the head — two removals and one insertion; boundary tags handle the physics, list pointers the logic.
- Q: In a segregated-list free, does coalescing happen before or after choosing the bucket? A: After — coalesce first, then hang the merged block in the bucket its new size maps to; choosing first would scatter adjacent free blocks into two buckets, each blind to the other.
- Q: Why does a conservative GC prefer false retention over wrongful collection? A: is_ptr cannot disprove a "pointer-looking word"; collecting a reachable block destroys live data, while false retention only wastes memory for a while — a one-sided risk decides the trade.
- Q: Under what workload does an explicit-list malloc degrade worst? A: Large requests — escalating through empty buckets while the target bucket holds mostly small blocks drives the scan toward $O(\text{free blocks})$; precisely why segregated lists add in-bucket ordering or route oversized requests to mmap.

### Correctness Before Speed

Every trick across these two lectures — bit packing, boundary tags, explicit lists, segregation, deferred coalescing — rests on one premise: every bookkeeping entry is correct. Any wrong entry in an allocator is not merely "a bit slow": a miswritten header corrupts the heap on the spot; a missing footer feeds the next merge poison; reversed list pointers hand malloc a live block as if it were free. The engineering order is therefore fixed: first make the implicit list fully correct on small traces, then talk about optimization — the Malloc Lab's checker will show you what that order is worth. Debugging follows the same discipline: run the consistency checker first for structural errors, then valgrind and ASan for usage errors, and only then bring in the profiler for speed — with the order inverted you will "optimize" for half a day over a pile of wrong data and mistake the wreckage for a hotspot. After these two lectures, the industry proverb reads differently: make it right, then make it fast; a slow correct program is salvageable, a fast wrong one is worth nothing.

### Summary

- Explicit free lists embed prev/next in free-block payloads: the pointers are free salvage and allocated blocks keep their structure; malloc drops to $O(\text{free blocks})$, free gains a list removal; LIFO versus address-ordered insertion, and physical merging and list removal are two independent operations, neither skippable.
- Segregated lists hang one list per size class: fine-grained for small sizes, powers of two for large, spacing covering the minimum block; allocation is table lookup with escalation, remainders return to their own bucket, and frees coalesce before choosing the bucket; first-fit per bucket approximates whole-heap best-fit, winning throughput and utilization together, while oversized requests detour to mmap.
- Deferred coalescing postpones the settlement to allocation failure or a fragmentation threshold: a finishing touch on friendly workloads, a tax on hostile ones, and a natural partner of LIFO insertion.
- The strategy spectrum: implicit $O(\text{all blocks})$ → explicit $O(\text{free blocks})$ → segregated near $O(1)$, one more layer of bookkeeping per rung; the Malloc Lab's open problem is finding your spot on the spectrum, and glibc's tcache/bins is the industrial edition of the same answer.
- Garbage collection rules life and death by reachability: roots are registers/stack/globals, Mark depth-first sets bits, Sweep walks the heap by sizes and frees the unmarked; the classic family also includes reference counting (defeated by cycles), copying collection (compacts as it goes), and generational collection (banks on "die young"); C's indistinguishable pointers make its GC conservative — prefer false retention, never wrongful collection.
- The eight-item trap checklist — wild pointers, uninitialized reads, three overwrite variants, pointer-arithmetic confusion, returning stack addresses, double frees, use-after-free, leaks (including half-frees); gdb for the scene of the crash, valgrind thorough but slow, ASan fast and fierce; NULL after free, and name the owner of every free.
- Correctness before speed: a wrong entry in an allocator is corruption, not slowness — right first, then fast.
