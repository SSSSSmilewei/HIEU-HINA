> These lecture notes were compiled by the HINA Association from the CMU 15-213/18-213 Fall 2015 official slides and Computer Systems: A Programmer's Perspective (3rd edition) for bilingual teaching on this site; concepts and examples are the copyright of the original course staff and textbook authors, and are used for on-campus non-commercial study only.

## Lecture 12: Cache Memories

Lecture 11 treated the memory hierarchy as a whole: every level caches the one below it. This lecture opens that black box and focuses on the levels closest to the CPU and most decisive for performance — the CPU cache memories. We will build a bit-level mathematical model of a cache: given its parameters and a stream of memory addresses, you can work out by hand whether each access hits or misses. The model then explains the costs and benefits of direct mapping and associativity, and the trade-offs behind write and replacement policies. Finally, we use it to explain why "merely reordering one loop can double performance", laying the theoretical groundwork for the Cache Lab.

Why does the cache deserve a full lecture of its own? Because it is the one performance lever that programmers can significantly influence — and most often squander. An L1 hit costs about 4 cycles, while main memory costs about 200: one miss buys roughly fifty hits. A hit rate dropping from 98% to 95% — a "mere three points" — can slow a program by three-quarters. Understanding that nonlinearity is the central takeaway of this lecture.

### General Cache Organization: S Sets × E Lines × B Bytes

Any cache can be fully described by four parameters. Addresses are $m$ bits; the cache is divided into $S = 2^s$ sets; each set holds $E$ lines (also called cache lines); each line stores one block of data from the level below, $B = 2^b$ bytes. Besides the data block, each line carries a valid bit (whether the line holds anything meaningful) and a tag (which block of the level below it holds). The total data capacity is $C = S \times E \times B$ (excluding the bookkeeping bits):

$$C = S \times E \times B = 2^s \times E \times 2^b$$

How does hardware decide which set an address belongs to, and which tag to compare? The $m$-bit address is sliced into three fields, from low to high: the block offset, the low $b$ bits, selects the byte within the block — the cache always moves whole blocks, so this field plays no role in lookup; the set index, the middle $s$ bits, directly determines which set the address maps to; the remaining high $t = m - s - b$ bits form the tag, compared against the tags stored in the set's lines to decide "is this block present, and is it this very block".

$$t = m - s - b$$

```text
m-bit address:
+-----------+-------------+----------------+
|  tag (t)  |  index (s)  |  offset (b)    |
+-----------+-------------+----------------+
```

A worked example: a 32-bit address space, $S = 4$ sets ($s = 2$), $E = 1$, $B = 16$ bytes ($b = 4$). Then $t = 32 - 2 - 4 = 26$ tag bits, and the capacity is $C = 4 \times 1 \times 16 = 64$ bytes. A 64-byte cache serves a 4 GB address space — a coverage ratio of $1.5 \times 10^{-8}$ — made possible precisely by the "index to a set, then match the tag" scheme: the set index routes the address, the tag verifies identity.

The complete lookup procedure has three steps. First, the set index selects the one target set. Second, the $E$ lines in the set are compared in parallel, tag by tag, with their valid bits checked. Third, if some line matches and is valid, the access hits, and the block offset picks the byte to read or write; otherwise it misses, the block must be fetched from the level below, and if the set has no free line, a victim must be evicted per the replacement policy. On a hit the data read itself takes only 1–2 cycles; with lookup overhead the total L1 hit costs about 4 cycles. A miss costs the full latency of going further down the hierarchy.

Why slice into three fields instead of comparing whole addresses? The set index already pins down the one set, so only the $t = m - s - b$ tag bits need comparing — "index plus tag" reassembles exactly the full address, no more, no less; the offset is never stored at all. Every bit saved here is SRAM area saved; cache design economizes bits at every step.

Practice with a small case. Let $s = 2$, $b = 4$ ($S = 4$ sets, $B = 16$ bytes) and examine the 16-bit address 0x8214: the low 4 bits are 0100, i.e., block offset 4; the middle 2 bits (address bits 4–5) are 01, i.e., set 1; the top 10 bits are the tag 0x208. Whether it hits depends only on whether set 1 holds a valid line tagged 0x208 — three lookup steps, and the fate of one access is decided.

These four parameters $S$, $E$, $B$ describe a cache's "geometry". Beyond the data, each line pays 1 valid bit plus $t$ tag bits of bookkeeping — $S \times E \times (1 + t)$ bits for the whole cache — which is why products advertise "data capacity" and not total bits: the bookkeeping is necessary rent, but nobody advertises it.

### Direct-Mapped Caches (E = 1)

A cache with exactly one line per set is a direct-mapped cache. Its virtue is hardware simplicity: one line per set means comparing against a single tag — the hit decision is fast, and the circuitry is small and power-efficient. Its fatal flaw is conflict: whenever two address blocks map to the same set, they evict each other relentlessly. In particular, all addresses that agree in their set-index bits but differ in their tags pile into the same set — and the larger the address space, the more frequent these collisions.

Drill the hit decision with a minimal address sequence: let $S = 2$, $E = 1$, $B = 16$, and access 0x100, 0x104, 0x200, 0x104 in turn. The first two addresses share one block of set 0: the first access misses and loads it, the second hits; 0x200 also lives in set 0, so it misses and evicts the block just loaded; coming back to 0x104 means missing again — watching your own block get washed away. Four accesses, two hits, two misses, while all addresses together touch only two blocks: that is conflict at the microscopic level.

The classic direct-mapped pile-up is an innocent-looking dot product. Take a cache with $S = 2$ and $B = 16$ bytes (the set index is bit 4 of the address), and two float arrays x[8] and y[8], 32 bytes each, with x at 0x100 and y at 0x200:

```c
float dot(float x[8], float y[8]) {
    float sum = 0.0;
    for (int i = 0; i < 8; i++)
        sum += x[i] * y[i];
    return sum;
}
```

Work out the addresses: x's lower half x[0..3] sits at 0x100 (bit 4 = 0 → set 0), upper half x[4..7] at 0x110 (bit 4 = 1 → set 1); y's lower half sits at 0x200 (set 0), upper half at 0x210 (set 1). The loop alternates x[i] and y[i]. At i = 0: x[0] misses, loading x's lower half into set 0; y[0] misses, loading y's lower half into set 0 — evicting the x half that just arrived. At i = 1, x[1]'s block is already gone, so it misses again and evicts y's half in turn... and so on: all 16 accesses miss, a 0% hit rate. Two arrays far apart in memory happen to map onto the same set; misses of this kind are called conflict misses.

How to fix it? The most direct way is to raise the associativity: with $E = 2$, set 0 can hold both x's and y's lower halves, and the same 16 accesses suffer only 4 cold misses (two per set) with 12 hits — a 75% hit rate. Alternatively, move one array so the two land in different sets, or simply use a bigger cache. Note the two directions of repair: tuning data layout is something a programmer can do; changing cache parameters is something only a hardware designer can do.

The programmer's anti-conflict arsenal has two main weapons: padding — inserting dummy fields into a struct or array so hot data lands in different sets; and rearranging — moving data that is accessed alternately to positions separated by an integer multiple of the cache block. Alas, the compiler will not do this for you: changing layout is a semantically visible change to pointer arithmetic and serialization, so the compiler dares not act on its own — it takes deliberate design by hand.

### Set Associative Caches (E > 1) and Fully Associative Caches

Relaxing the line count to $E > 1$ yields a set associative cache: an address still belongs to exactly one set, but any of the set's E lines may host it. Hit detection must compare against all $E$ tags (done in parallel by hardware), and the set now has both spare capacity and a choice of victims. When the set is full and a new block arrives, the replacement policy decides which line to sacrifice; the most common choice is least recently used (LRU): evict the line untouched for the longest time, justified by locality — a block unused for a long time is unlikely to be needed soon. A tiny $E = 2$ example: with blocks a and b resident and the access sequence c a c b, LRU first evicts a to load c, then brings a back while sacrificing b... When the access pattern cycles through $E+1$ blocks (say 0,1,2,0,1,2,… against $E = 2$), LRU guesses wrong every single time and the cache degenerates into a fully missing thrashing state; raising E to 3 cures it. Such "capacity just one block short" pathologies are a recurring guest in cache analysis.

Strict LRU is not cheap hardware: a faithful implementation timestamps every line or maintains an age order, and the comparison circuitry grows dear with E. So real products often use pseudo-LRU (a handful of bits approximating "who is oldest") or even random replacement — the hit rate gives up only a percent or two while the hardware saves a bundle. Replacement policy is a textbook case of "good enough" engineering.

Choosing E is a trade-off table: E = 1 (direct-mapped) has the fastest decisions and the smallest area, but the most conflicts; E = S (fully associative) virtually eliminates conflict, but the hardware of E-way parallel comparison explodes with size. Set associativity is the engineering sweet spot: mainstream L1 caches use 4–8 ways (to protect hit latency), while L2/L3 use 8–16 ways (trading associativity for fewer conflicts).

Raising associativity relieves conflict but cannot cure capacity: qualitative change comes only when a set's capacity swallows the whole working set. When analyzing a program, first compute "blocks in the working set vs. lines per set (E)" — if the former exceeds the latter, direct-mapped or lightly associative caches are doomed to thrash; this one mental calculation delivers the verdict early.

### Write Policies: Hits and Misses Governed Separately

Reads end in only two outcomes, hit or miss, but writes must answer two separate questions: on a write hit (the block being written is already in the cache), how do changes propagate to the level below? And on a write miss, should the block be brought into the cache first?

Two policies for write hits. Write-through immediately writes every update to the level below as well. The lower level is always current, the design is simple, and multiprocessor coherence is easier; the drawback is that every write hits the lower level, often saturating the bus. Engineering adds a write buffer to batch and forward updates, which relieves but does not cure. Write-back modifies only the cached copy and does not disturb the level below right away; each line carries a dirty bit recording "modified, not yet written back"; when the line is evicted, only lines with dirty bit set are written down. Write-back minimizes write traffic to the lower level and is the mainstream choice for modern CPU caches, at the cost of complex circuitry — and losing the newest data in a power failure.

Two policies for write misses. Write-allocate first loads the block into the cache, then writes (usually paired with write-back); no-write-allocate bypasses the cache and writes straight to the level below (usually paired with write-through). Why these pairings? Write-back must keep blocks resident to amortize their write-back at eviction time; otherwise every small write pays a solo trip to the lower level. Write-through already forwards everything below, so the only gain from loading the block would be "future accesses may hit" — not worthwhile for write-heavy patterns. The two axes give four combinations, but only the two above are common in practice.

Modern processors use "write-back + write-allocate" almost uniformly from L1 to L3: write-back saves lower-level bandwidth, and write-allocate banks on the spatial locality that "a written block is usually read or written again soon". Write-through + no-write-allocate survives in small, simple settings — disk controllers, network cards, and other devices with tiny caches of their own, whose lower level is slow but simple and reliable, and through-purchase buys clarity.

Write-through's write buffer has a pit of its own: when the level below is slow, the buffer fills, and once full the CPU can only stall and wait — that is where write-through's performance ceiling shows. Write-back's victory is grounded in exactly this reality.

The multicore era adds another wrinkle to write policy: each core owns one or two cache levels, and write-back scatters "the newest value" across cores — no core may overwrite a line another core still caches — hence cache coherence protocols (such as MESI) coordinating at the line level. That protocol is the foundation of Lecture 25's multicore programming. The bill for moving from a single-core view to a multicore view is filed here for later payment.

### The Three Sources of Misses: Cold, Capacity, Conflict

Every miss falls into one of three categories, the 3C model. Cold misses (also called compulsory misses): the block is accessed for the very first time and was never in the cache — unavoidable by tuning, and guaranteed when a program starts. Capacity misses: the working set (the set of blocks actively touched within a phase) exceeds the cache's total capacity, so blocks get evicted and are needed again immediately — curable only by shrinking the working set or by blocking. Conflict misses: the cache could hold the working set in total, but mapping collisions crowd blocks into the same sets and evict one another — curable by raising associativity or by re-arranging data layouts.

Three diagnostic questions suffice: has the missed block ever been in the cache (cold)? Would it stay even with full associativity (capacity)? Would a different layout or higher associativity save it (conflict)? The classification points straight at the fix: capacity needs blocking, conflict needs stride changes or padding, and cold misses are essentially a given. The transpose part of the Cache Lab is, in essence, a full course of prescribing for conflict misses.

On multicore machines there is a fourth source: coherence misses — a line is evicted not through this core's own doing, but because another core modified its copy and the protocol requires this core to invalidate. Together they are the 4C model. This lecture analyzes under the single-core model; the fourth C is billed to the multicore topic.

Cold misses have one exception-flavored topic: prefetching can pre-digest them — upon recognizing a sequential stream, the hardware prefetcher pulls in the next block ahead of time, and the compiler can insert prefetch instructions by hand. Modern CPU prefetchers even learn fixed strides — one more dividend of "sequential is faster".

### Real Processor Cache Parameters

Now, real machines. A modern x86-64 processor splits L1 in two: the L1 instruction cache (i-cache) feeds only instruction fetch, and the L1 data cache (d-cache) feeds only data accesses; L2 and L3 are unified (holding both). L1 is private to each core; L3 is shared by all cores. The table shows the typical L1-to-L3 parameters of the Intel Core i7 (Nehalem architecture) cited in the Fall 2015 lecture; the cache block size is uniformly 64 bytes:

| Level | Capacity | Associativity E | Typical hit latency |
|---|---|---|---|
| L1 i-cache | 32 KB | 4-way | ~4 cycles |
| L1 d-cache | 32 KB | 8-way | ~4 cycles |
| L2 unified cache | 256 KB | 8-way | ~10 cycles |
| L3 unified cache (shared) | 8 MB | 16-way | ~40 cycles |

Why separate instruction and data caches? First, the two fetch streams proceed in parallel without queueing behind each other. Second, their access patterns differ: instruction fetch is almost purely sequential with superb spatial locality, while data accesses come in every shape — separation lets capacity, associativity, and replacement policy be tuned independently. Moreover, the write path lives almost entirely on the data side, so write traffic never pollutes the instruction cache.

Check the table against our general model: the 32 KB, 8-way, 64-byte L1 d-cache gives $C = 2^{15}$ bytes, $B = 2^6$, $E = 8$, so the set count is $S = C / (E \times B) = 2^{15} / (2^3 \times 2^6) = 2^6 = 64$ sets and $s = 6$; of a 64-bit address, the low 6 bits are the block offset, the next 6 the set index, and the remaining 52 bits are all tag. The same arithmetic runs in reverse: hand us any machine's cache parameters, and we can derive its address partition — which is exactly what the Cache Lab simulator csim does.

Checking your own machine's parameters is easy too: Linux lists each level's size and ways_of_associativity under /sys/devices/system/cpu/cpu0/cache/; lscpu summarizes them all at once. Cache specs matter when buying a CPU — with frequency equal, doubling L3 often yields double-digit percentage gains for large-working-set programs.

The generational drift of cache parameters is worth a note too: over a decade, L1 has stayed at 32–64 KB — hit latency is a hard constraint, and capacity dares not swell; L2 has grown from 256 KB to 1–2 MB, and L3 from a few MB to tens of MB. The rule is clear: the lower the level, the easier it is to trade process dividends for capacity. And one small formula for reading cache specs: sets × associativity = the ceiling of blocks the cache can hold at once; in the Cache Lab, compare the working set's block count against it, and you know at once whether it is "mostly fits" or "doomed not to fit" — instant orientation.

### The Impact of Caches on Program Performance: Counting Hits

With the theory in place, the most practical question: what does "cache friendly" code look like? First convert "performance" into a computable quantity — the average memory access time (AMAT):

$$\text{AMAT} = \text{HitTime} + \text{MissRate} \times \text{MissPenalty}$$

Plug in realistic numbers: L1 hits in 4 cycles, miss rate 2%, and a miss spends about 200 further cycles fetching from main memory — AMAT = 4 + 0.02 × 200 = 8 cycles. If locality degrades and the miss rate climbs to 5%: AMAT = 4 + 0.05 × 200 = 14 cycles — 75% slower overall. Two percentage points of miss rate buy three-quarters of a slowdown: exactly the nonlinearity announced at the top of this lecture. Read the sentence backwards and you get this lecture's optimization rule: better to beat down the miss rate first than to shave instruction counts.

Now let hand arithmetic show how decisively access order shapes the hit rate. Take a $4 \times 4$ int matrix a[4][4] (64 bytes total) and a toy cache with exactly 1 set, 1 line ($S = 1$, $E = 1$), 16 bytes per line ($B = 16$ — exactly one row of 4 ints).

Row-major summation: the access order is a[0][0]…a[0][3], a[1][0]…a[1][3], and so on. Row 0's four ints share block 0: the first access misses (loading the block), the following three hit inside that line; one miss is paid per row. Total: 16 accesses, 4 misses, 12 hits — a 75% hit rate. Column-major summation: the order is a[0][0], a[1][0], a[2][0], a[3][0], a[0][1]... These four elements live in four different blocks, and with only one cache line, every step must first evict the block just loaded and then load the next — 16 accesses, 16 misses, a 0% hit rate. Identical instruction count, identical arithmetic, and only the loop nesting swapped: the hit rate collapses from 75% to 0% — the entire mechanism behind the gap between sum_array_rows and sum_array_cols from Lecture 11. Real caches are far larger, so column-major is not wiped out entirely, but row-major always wins; with 64-byte lines and int arrays, sequential access pays one miss every 16 elements.

The second classic contrast: array of structs (AoS) or struct of arrays (SoA)? Suppose we maintain 1000 2-D points, and the hottest loop repeatedly updates every point's x coordinate:

```c
struct point { int x; int y; };   /* AoS: array of structs */
struct point pts[1000];
for (int i = 0; i < 1000; i++)
    pts[i].x += 1;
```

```c
struct points { int x[1000]; int y[1000]; };   /* SoA: struct of arrays */
struct points p;
for (int i = 0; i < 1000; i++)
    p.x[i] += 1;
```

The AoS layout interleaves x and y: each 64-byte cache line holds 8 points (16 ints), but only half of them are useful for the x update — the other half carries irrelevant y's, halving the effective bandwidth. SoA groups like fields into contiguous arrays, so every cache line is fully useful during the x update, doubling the useful data carried per access. Conversely, if the loop always touches x and y together (a dot product, say), AoS wins because both fields in a line are hot. The conclusion is not to pick one blindly but to lay out data by access pattern: whichever fields a loop touches together should live together.

Against capacity and conflict misses, the strongest general-purpose weapon is blocking: chop the traversal of a large array into chunks sized so the current working set fits in the cache, keep accesses inside a chunk contiguous, and avoid revisiting other chunks. Computing matrix multiplication by sub-blocks, and transposing 32×32 matrices through 8×8 tiles in the Cache Lab, are both blocking in action. Blocking does not change asymptotic complexity; it changes the temporal locality of accesses — the single highest-yield trick in this course's performance story.

Plot the miss rate as a surface over "stride × working-set size" and you get the course's famous memory mountain: with stride 1 and a working set smaller than L2, the terrain is flat (miss rate near zero); past L3, the mountain collapses as the stride grows. Read the mountain horizontally first (stride), then vertically (capacity); it condenses every conclusion of this lecture into one picture and shows plainly why "sequential access plus a small working set" always stands on the peak.

Finally nail the three performance rules together: AMAT teaches the accounting — every 1% of miss rate is cycles in real money; the hand-worked examples teach the mechanism — loop order decides the in-block stride; the memory mountain teaches the map — stride and working set decide which ridge you stand on. Beyond the Cache Lab, perf and valgrind's cachegrind quantify the cache behavior of real programs; both are worth one hands-on run.

### The Illusion and the Truth: The Invisible Level

Finally, let us step back. The instruction set has no instruction called "consult the cache"; C has no syntax mentioning it; compilers do not explicitly model it in their optimizations — the cache is a level invisible to both compiler and program. Precisely because it is invisible, hardware designers are free to grow it and raise its associativity from generation to generation without telling anyone; and precisely because it is invisible, a program cannot command it, only write to its temperament via locality. The programmer's job is thus pure: keep hot loops tight, keep accesses sequential, keep data layouts tidy, block when necessary — once the hit rate rises, the hierarchy cashes it in as performance automatically.

The Cache Lab drills this craft twice. First you write a cache simulator in C that replays a valgrind-format address trace, with configurable S, E, B and statistics for hits/misses/evictions; then you optimize three matrix transposes with blocking to drive misses below thresholds. The simulator rehearses this lecture's address-partition and hit-decision model; the transpose rehearses conflict analysis and blocking. Pass both, and the cache holds no mystery for you.

The final yardstick of cache effectiveness is program time: the IPC (instructions per cycle) reported by perf stat is the best thermometer — cache-friendly code runs with a high IPC, and when the cache is sick the CPU spends most cycles waiting on memory. After finishing the Cache Lab, measure your own transpose with it; the numbers will speak.

## Official Materials and Corresponding Textbook Sections

This lecture covers textbook section 6.4 (cache memories), section 6.5 (writing cache-friendly code), and the start of 6.6; section 9.5 (caches during virtual-address translation) makes good further reading.
