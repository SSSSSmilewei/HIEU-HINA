> These lecture notes were compiled by the HINA Association from the CMU 15-213/18-213 Fall 2015 official slides and Computer Systems: A Programmer's Perspective (3rd edition) for bilingual teaching on this site; concepts and examples are the copyright of the original course staff and textbook authors, and are used for on-campus non-commercial study only.

## Lecture 11: The Memory Hierarchy

Modern computers face two brutal facts at once: processors are astonishingly fast, while storage that is large and inexpensive is astonishingly slow. If every memory access cost hundreds of clock cycles, even the fastest CPU would do nothing but stall. The engineers' answer is not to invent a storage medium that is simultaneously fast, large, and cheap — physics forbids it — but to stack multiple storage technologies into a hierarchy and, together with the regular behavior of programs, manufacture the illusion that memory is fast, big, and cheap all at once. That stacked structure is the subject of this lecture: the memory hierarchy.

This lecture proceeds in three steps. First, we get to know the storage technologies themselves, from the caches beside the registers down to the mechanical disk in the corner of the chassis. Second, we study a property of programs — locality — which answers why a small cache can do the work of a huge memory. Third, we put the two observations together to obtain the full picture of the hierarchy, and land on the programmer's job: writing locality-friendly code.

A word on how to study this lecture: remember orders of magnitude for the numbers (capacity, latency, price), not exact values — they drift year by year; but the relations "how many orders of magnitude faster or cheaper than what" stay stable for decades and are the skeleton of all reasoning. Understand the low-level technologies first, then the behavior of programs; only with both can you see what every design trade-off is "buying with what".

### Speed, Capacity, and Price: Pick Two

The storage-technology dilemma can be stated in one sentence: no medium can be fast, large, and cheap at the same time. SRAM (static random access memory) is the fastest, but each bit needs several transistors, so it has low density and high cost, and can only be made small. DRAM (dynamic random access memory) stores each bit with one capacitor and one transistor, giving high density at moderate cost, but it is roughly ten times slower. Mechanical disks are about three orders of magnitude cheaper per byte than DRAM and reach terabyte capacities, but a single random access costs milliseconds — about five orders of magnitude slower than DRAM. The table below gives order-of-magnitude figures from the Fall 2015 era; absolute numbers change yearly, but the order-of-magnitude relations are stable.

| Technology | Random access latency | Relative cost per byte | Typical capacity |
|---|---|---|---|
| SRAM | 0.5–2.5 ns | highest | KB (caches) |
| DRAM | 50–100 ns | medium | GB (main memory) |
| SSD (flash) | 25–100 µs | lower | 100s of GB–TB |
| Mechanical disk | 5–10 ms | low (~1000x cheaper than DRAM) | TB |

Since fast and cheap cannot coexist, manufacturers deploy technologies by cost-effectiveness: the most expensive SRAM goes into small caches right next to the processor, DRAM becomes main memory, and the cheapest disks provide mass backing storage. Layering alone, however, is not enough — if the data the processor needs right now lives on a slow level, the hierarchy is useless. Fortunately, programs behave in a regular way, which is exactly the topic of the next section.

### A Tour of Storage Technologies: From SRAM to Disk

To understand the temperament of each level, we must first see how each technology physically stores a single bit. The physical mechanism determines its speed, density, and cost — and hence its position in the hierarchy.

#### SRAM: Static Memory

An SRAM storage cell is a six-transistor bistable circuit — the flip-flop known from digital logic. The circuit has two stable states corresponding to 0 and 1; as long as power is applied and nothing disturbs it, it stays in its state indefinitely. Hence the name "static": no refresh is ever required.

SRAM's virtue is speed: access times are on the order of 0.5–2.5 nanoseconds, so it can run nearly in lockstep with the processor core, and it is robust against noise. Its vice is cost and low density: six transistors per bit means far fewer bits per unit of silicon than DRAM. So SRAM is reserved for places where speed justifies expense: the L1, L2, and L3 caches inside a CPU, plus small helpers such as the TLB that caches page-table entries — a few MB at most.

#### DRAM: Dynamic Memory

A DRAM storage cell is a capacitor plus an access transistor: charge on the capacitor means 1, no charge means 0. The problem is that the capacitor leaks — its charge drains away within tens of milliseconds — so it must be periodically read and rewritten to restore the charge. This operation is called refresh, and it is where the "dynamic" in DRAM comes from. Refresh is performed automatically by the memory controller, one row at a time, cycling through all rows roughly every 64 milliseconds.

DRAM bits are organized as a two-dimensional array. An access first reads a whole row (several thousand bits) into the chip's row buffer, then selects the wanted columns from it; consequently, consecutive accesses within the same row are faster than scattered ones. DRAM access time is on the order of 50–100 nanoseconds. Compared with SRAM it is an order of magnitude slower, but with just one capacitor and one transistor per bit it is far denser and one to two orders of magnitude cheaper per byte — which is why it plays main memory: main memory must hold the entire program's code and data, so capacity wins, and speed is patched up by caches. Modern main memory is synchronous DRAM (SDRAM and its DDR generations): the chip is synchronized with the memory clock and transfers a whole row in bursts. These details are beyond this course, but the property "sequential is faster" holds throughout.

A natural question: since SRAM is fast, why not build main memory from SRAM, or grow the caches to several GB? The answer is an economic one. SRAM costs tens to a hundred times more per byte than DRAM and is an order of magnitude less dense: 32 KB of L1 is trivial, but buying GB-scale SRAM main memory at the same rate would push the machine's price into the absurd, with power and wiring exploding alongside. Every level of the hierarchy is the outcome of haggling over "how much speed does one more yuan of spending buy" — budgets are always finite, and the right move is to spend where the hit rate pays best.

There is also a physical limit that is easy to miss: the faster the memory, the less capacity fits per unit area and the higher the power per byte, and past some size the lookup circuitry's own delay starts to rise — capacity and speed trade against each other within a single process node. This is the root reason processors build three cache levels (small, medium, large) instead of one giant cache: each level uses a different grade of SRAM and picks its own balance point among speed, size, and cost.

#### Mechanical Disks

A mechanical disk (rotational disk, hard disk drive) stores data magnetically. The basic anatomy: one or more platters are mounted on a spindle driven at a constant rotational speed — commonly 7200 RPM, 10000 RPM, or 15000 RPM. Each platter surface is coated with magnetic material and logically divided into concentric rings called tracks; tracks are cut into arcs called sectors. A sector is the unit of read/write, typically 512 bytes or 4 KB, and each sector carries a header (identifier and address) plus error-correcting code (ECC) at its tail, with protective gaps between sectors. A read/write head floats above each surface, and all heads are mounted on a single actuator that moves them together; the set of tracks at the same radius across all surfaces forms a cylinder.

A disk access is a sequence of three phases: seek time, while the actuator swings the heads over the target track — on average about 4–9 milliseconds, the longest and least compressible of the three; rotational latency, while the platter spins until the target sector passes under the head — half a revolution on average; and transfer time, while the head actually reads or writes the sector's bits. Summing the three:

$$T_{\text{access}} = T_{\text{seek}} + T_{\text{rotate}} + T_{\text{transfer}}$$

Work a full example: a 7200 RPM disk with an average seek time of 5 ms reads a random 4 KB sector; the disk bandwidth is about 150 MB/s. One revolution takes 60/7200 ≈ 8.33 ms, so the average rotational latency is 8.33/2 ≈ 4.17 ms; transfer time = 4 KB ÷ 150 MB/s ≈ 0.026 ms. The total access time is about 5 + 4.17 + 0.026 ≈ 9.2 ms.

The example hides an important corollary: of the 9.2 ms, transfer accounts for only 0.026 ms — under three parts in a thousand; the rest is the "mechanical tax" of seeking and rotating. Reading 4 bytes thus costs nearly the same as reading 4 KB, so reading more is cheaper per byte: reading 1 MB sequentially takes about 1 MB ÷ 150 MB/s ≈ 6.7 ms of transfer, plus the one-time 9.2 ms approach — about 15.9 ms in all, or roughly 0.016 ms per KB — the mechanical cost amortized away by two orders of magnitude. This is the economic root of the operating system accessing disk in blocks, even whole pages (4 KB).

Put 9.2 ms on the processor's clock: at 3 GHz, that is about 27.57 million idle cycles — enough to execute tens of millions of instructions. A disk access differs from an L1 cache access by more than six orders of magnitude. This chasm explains two things: why disk access must be done in blocks (spending 9.2 ms just to fetch 4 KB, the operating system grabs several KB to several MB at a time, for instance whole 4 KB pages), and why the whole optimization philosophy after Lecture 12 is "avoid touching the slow levels at all costs".

#### SSDs and Flash Memory

A solid-state drive (SSD) has no moving parts; its bits live in flash memory. A flash bit is stored by a floating-gate transistor: the gate is wrapped in insulator, and charge trapped inside persists for years — making flash both a semiconductor and non-volatile storage. Its organization differs sharply from a disk: reads and writes happen per page (2–4 KB), but erasure must erase a much larger block (tens to hundreds of KB) wholesale, and each erase block has a limited lifetime (on the order of a hundred thousand cycles) after which it is dead forever. Hence every SSD carries a controller that runs the flash translation layer (FTL), translating logical addresses to physical pages, performing wear leveling (spreading write pressure across all blocks), and keeping spare blocks to substitute for worn-out ones.

On performance and positioning: a random read from an SSD takes tens to a hundred microseconds — no mechanical seek, two orders of magnitude faster than a disk; sequential bandwidth reaches hundreds of MB/s and beyond; random writes lag behind random reads because of the erase-before-write rule. Price per byte sits above mechanical disk and far below DRAM. In the hierarchy, SSDs and mechanical disks occupy the same level: both are bigger and cheaper than DRAM yet slower and persistent — the local third level of storage — with the SSD as the "fast but pricier" understudy, ideal as a cache in front of disks or as a high-speed work area.

### Random vs. Sequential Access: Orders of Magnitude Apart

For a mechanical disk, the order in which you access data is nearly as important as what you access. Sequential reads: the head barely moves, the platter sweeps past at constant speed, and data streams back at full bandwidth — 100–150 MB/s. Random reads: every 4 KB request pays the full seek-plus-rotation cost, roughly 10 ms each, so the disk completes only about 100–200 random accesses per second (IOPS), an effective bandwidth of about 4 KB × 200/s ≈ 0.8 MB/s. The two differ by a factor of 150–200: the same disk is a 150 MB/s river for someone who reads sequentially and a 0.8 MB/s drip for someone who reads randomly.

This chasm runs through the entire hierarchy with diminishing magnitude: two orders of magnitude on disks, within one order of magnitude on SSDs (consecutive within a page vs. scattered pages), and smallest on DRAM, though even there the row buffer favors consecutive accesses. The lower the level, the more sequentiality is worth. It also explains a large body of engineering practice: databases append writes to a sequential log file, file systems preallocate contiguous disk blocks for large files, and log-structured storage converts random writes into sequential ones wholesale — all harvesting the same dividend. The takeaway for programmers is direct: when processing large volumes of data, advance through addresses in order and avoid jumping back and forth across a file or a large array.

To weigh the chasm with your own hands, system tools are enough: writing the same file with dd or fio in sequential versus random mode shows throughputs two orders of magnitude apart; on an NVMe SSD the gap shrinks by an order of magnitude but remains clearly visible. New hardware has not canceled the rule — it has only resized it — every level of storage is "sequential-friendly".

### Locality: The Programmer's Gift to the Hardware

For the hierarchy to work, one premise is needed: the data the processor wants right now tends to be concentrated among recently used items and their neighbors. Programs do behave this way, and the empirical rule is called the principle of locality, in two forms. Temporal locality: information just accessed is likely to be accessed again very soon. Spatial locality: information near the just-accessed address is likely to be accessed soon. Combined, the two mean that at any moment a program really needs only a small "hot region" of its address space — park that region in the small, fast upper level, and the slow levels are barely disturbed.

#### Locality of Data References

Consider a pair of programs that differ only in loop order. Both sum an $N \times N$ array of ints:

```c
int sum_array_rows(int a[N][N]) {
    int i, j, sum = 0;
    for (i = 0; i < N; i++)
        for (j = 0; j < N; j++)
            sum += a[i][j];
    return sum;
}
```

```c
int sum_array_cols(int a[N][N]) {
    int i, j, sum = 0;
    for (j = 0; j < N; j++)
        for (i = 0; i < N; i++)
            sum += a[i][j];
    return sum;
}
```

The first version walks in row-major order: the inner loop touches $a[i][j], a[i][j+1], a[i][j+2],\dots$, advancing 4 bytes at a time, streaming through contiguous memory — spatial locality at its best. The second version walks in column-major order: the inner loop strides $4N$ bytes, hopping from one row of the array to the next on every access — spatial locality at its worst. The two have identical algorithmic complexity and almost identical instruction counts, yet their measured runtimes can differ by factors of several to dozens, entirely because of the storage hierarchy: the row version "walks along" inside the cache, while the column version needs the whole array to fit in the cache to avoid misses; when it does not fit, the program keeps dropping down to main memory or even disk. Lecture 12 will count the hit-rate gap precisely.

#### Locality of Instruction Fetches

It is easy to overlook that instructions (instruction fetches) also live in memory, also travel through the hierarchy, and also obey locality. Temporal locality of fetches comes from loops: a loop body executes over and over, and its few dozen instructions can simply sit in the cache. Spatial locality comes from sequential execution: code is laid out by address and fetched one instruction after the next, and branch targets also cluster nearby. At the code level the lesson is: compact loop structures, and avoiding hot paths written as long chains of tiny scattered functions (modern compilers help with inlining and interprocedural optimization, but the structure must cooperate), give good instruction locality for free. The fact that instruction fetches and data fetches each get their own slice of cache is a topic for Lecture 12.

Putting it together, a few rules of thumb for locality-friendly code:

- concentrate optimization on the hottest loops: a program's time is nearly always dominated by a few inner loops, so locality transformations should start there;
- the smaller the stride the better, 1 being ideal; a stride of 0 means repeatedly using the same datum, which rides on temporal locality;
- traverse multi-dimensional arrays in row-major order instead of leaping through them with big strides;
- keep frequently reused values in registers whenever possible — exactly what code motion from Lecture 10 does.

Given a program, one can quantify its locality by plotting the reference sequence (frequency of repeats, stride between neighbors) — exams often analyze it this way; in practice, code by these intuitions first and then verify with performance counters and profilers.

Turning the grading into concrete numbers: let a be an array of 16 ints with cache blocks of 4 ints each; the four reference sequences below earn their ratings, and readers can verify each by counting block hits:

| Reference sequence | Access pattern | Temporal locality | Spatial locality |
|---|---|---|---|
| a[0], a[1], …, a[15] | sequential scan | none | excellent |
| a[0], a[4], a[0], a[4], … | alternating two far addresses | strong | none |
| a[15], a[14], …, a[0] | reverse scan | none | good |
| random indices | uniformly random | none | none |

Two small conclusions hide in the table. First, sequential and reverse scans have equally good spatial locality — hardware does not care about direction, only whether addresses are consecutive. Second, when alternating between two far-apart addresses, the hit rate is saved by temporal locality (the two blocks take turns in the cache, and all is well as long as the cache can hold both); only uniformly random access loses on both fronts, and its sole remedy is a bigger cache.

### The Memory Hierarchy: Backing Up Fast Storage with Slow Storage

Assembling everything above — storage technologies ranked by speed, plus programs with locality — yields the memory hierarchy. From top to bottom: processor registers, L1 cache, L2 cache, L3 cache, main memory (DRAM), disk (SSD and mechanical on the same level), and, at the outermost edge, remote storage (another machine's disks reached over the network). Typical capacities and latencies per level:

| Level | Typical capacity | Latency (cycles) | Latency (order of time) |
|---|---|---|---|
| Registers | ~1 KB | 0 | — |
| L1 cache | 32–256 KB | ~4 | ~1 ns |
| L2 cache | 128 KB–1 MB | ~10 | ~4 ns |
| L3 cache (shared) | 4–32 MB | ~40 | ~15 ns |
| Main memory (DRAM) | 4–64 GB | ~200 | ~80 ns |
| Disk | TB | ~100 million | ~10 ms |
| Remote storage (network) | "unlimited" | 100 million+ | tens of ms |

The unifying idea of the hierarchy is a single sentence: each level keeps a copy of the small part of the level below that is "being used now and likely soon". The fast, small level uses the slower, cheaper level below as its backup. When registers run out, the data in L1 is a copy of a slice of main memory; main memory in turn acts as a cache for the disk (the heart of virtual memory, Lecture 17); and disks cache data from remote servers (browser caches and CDNs work the same way). Note that "cache" here is a general concept, not a term reserved for CPU caches: with respect to its next-lower level, every level plays the role of a cache.

Who manages each level differs: registers and L1–L3 are managed by hardware, fully transparent to programs and compilers; the shuffling between main memory and disk is done by the operating system together with hardware (virtual memory); and between disk and remote machines, by software (network protocols, distributed caches). Whatever the manager, the recipe is the same: move data up from the lower level in blocks, record where it sits, and when space runs out, evict according to "least recently used goes first". Whether these caches hit depends on whether the data layout matches the program's locality — and data layout is precisely what the programmer can influence.

The size of the "blocks" moved between levels also differs: registers and L1 exchange words (a few bytes), caches and main memory exchange cache lines (typically 64 bytes), main memory and disk exchange pages (4 KB), and the network exchanges packets (roughly 1–1.5 KB). Choosing the block size is the same trade-off again: the bigger the block, the thinner the fixed cost of each transfer is spread, and the fuller the spatial-locality dividend; but blocks that are too big punish poorly local behavior — a huge chunk gets dragged in that will never be used. Hence lower levels use bigger blocks: each visit to a slow level is expensive, so it pays to carry more per trip; fast levels prefer fine-grained traffic.

There is also often an upward active channel between levels: modern caches carry hardware prefetchers that recognize sequential streams and pull in the next block ahead of time, some even learning fixed strides. This amounts to the hardware automating part of the locality dividend for you — but it rewards regularity only: prefetchers are powerless against leaping, irregular accesses.

Why does the scheme work at all? Because of locality: at any moment the program's hot region is far smaller than the whole address space, so the tiny upper-level caches hit the overwhelming majority of the time, the processor is served by fast small levels, and slow levels are disturbed only on the occasional miss. On average the system presents the double illusion of "speed close to the fastest level, capacity close to the largest level" — exactly the "fast, big, and cheap" we wanted at the start of this lecture.

### Summary and the Programmer's Job

Starting from physics, this lecture explained why the hierarchy must exist (no medium is fast, big, and cheap) and why it can work (programs have locality). For the programmer, the practical meaning condenses into three points. First, the hierarchy is transparent to you: no instruction can directly "operate the cache", and the compiler cannot see it either. Second, you still hold the one lever — locality: access order, data layout, and loop structure all directly change the hit rate at every level. Third, the lever pays extremely well: for the same algorithm, switching an inner loop to sequential access or packing data into compact arrays routinely doubles or better the performance — without a single line of assembly.

Putting the three together gives the programmer's job description: write locality-friendly programs and let the hardware's hierarchy run out the speed for you. The next lecture descends into the cache itself: how an address is sliced into three fields, how direct mapping and associativity decide hits, how write and replacement policies cooperate — and how to count hits and misses by hand, the entire foundation of the Cache Lab.

## Official Materials and Corresponding Textbook Sections

This lecture covers textbook sections 6.1–6.3: storage technologies (6.1), locality (6.2), and the memory hierarchy (6.3); the cache mechanics of section 6.4 are left to Lecture 12.
