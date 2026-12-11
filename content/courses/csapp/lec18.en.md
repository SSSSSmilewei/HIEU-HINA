> These lecture notes were compiled by the HINA Association from the official CMU 15-213/18-213 Fall 2015 slides and *Computer Systems: A Programmer's Perspective* (3rd ed.) for bilingual teaching on this site; concepts and examples are copyrighted by the original course staff and textbook authors, and are used only for non-commercial learning within our school.

## Lecture 18: Virtual Memory: Mechanisms

The previous lecture set up the three roles of virtual memory but treated the page table as a "magic array": index it by VPN and a PTE appears. This lecture supplies the engineering reality: x86-64 uses 48-bit virtual addresses and 4 KB pages, and a single-level page table would be absurdly large; real systems grow four-level page tables on demand and use the TLB to push the memory-access cost of translation back down, and then use the A/D bits, permission bits, and the kernel's address layout to pin every concept of the previous lecture onto concrete data structures and hardware. The centerpiece is a complete worked translation: given a 48-bit hexadecimal address, split the indices, walk the tables, and assemble the physical address — exams and labs all follow this procedure. Terminology and examples align with the Fall 2015 slides and textbook §§9.6–9.8; every number in the worked examples and the practice problem deserves to be recomputed by hand — this lecture has no shortcuts, only a procedure to be drilled until it is automatic.

### Why a Single-Level Page Table Is Impossible

The previous lecture called the page table "an array indexed by VPN", so let us literally price that array. A 48-bit virtual address with 4 KB pages gives a 12-bit page offset and a 36-bit VPN, so a single-level table needs $2^{36}$ entries; at 8 bytes each (64 bits are needed to hold the frame number plus all the flag bits), one table costs:

$$2^{36} \times 8\ \text{B} = 512\ \text{GB}$$

512 GB is one process's page table — every process gets one, so a handful of processes eat all of physical memory, and the table is often larger than the program it serves. The crux: the table must cover the entire address space while a program touches only a droplet of it. The previous lecture computed that a 48-bit virtual space is 256 TB while a typical program touches a few tens of thousands of pages; the overwhelming majority of VPNs are never used, and reserving entries for unused numbers is pure waste — entries that cannot be compressed (frame number and flags are all load-bearing) and cannot be deferred (a single-level table has no "lower level" to owe to).

The two escape routes are also closed. First, shrink the entry? It holds the frame number and flags; nothing squeezes. Second, grow the page to 2 MB: the VPN drops to 30 bits and the table shrinks to 2 GB — still hopeless, and 4 KB pages are the granularity on which demand paging and sharing rest; the price is too high. Put more vividly: $2^{36} = 512^4$ — a single-level table must fill in entries for every number composed of four 9-bit fields, up front. The bill all points the same way: build the table on demand, and pay only for addresses actually used.

A word on where 4 KB comes from: it is an empirical compromise. Bigger pages mean smaller tables and fewer faults, but more internal fragmentation and coarser demand paging; 4 KB has stood in the middle for decades. x86-64 additionally offers 2 MB and 1 GB huge pages for databases and giant arrays whose use is inherently contiguous — a stage re-run of the cache chapter's block-size trade-off; the PS bit in the PTE table below is its switch.

### The Four-Level Page Table: A Tree That Grows on Demand

x86-64 splits the 36-bit VPN into four 9-bit pieces, and with the 12-bit offset that makes exactly 48 bits:

```text
47            39 38          30 29          21 20          12 11             0
+---------------+--------------+--------------+--------------+----------------+
|  VPN1 (9 b)   |  VPN2 (9 b)  |  VPN3 (9 b)  |  VPN4 (9 b)  |  offset (12 b) |
+---------------+--------------+--------------+--------------+----------------+
 \____________________ VPN = 4 x 9 = 36 bits _____________________/
```

The textbook names the four tables L1 through L4, top down: L1 is the top-level page global directory, L2 the page upper directory, L3 the page middle directory, and L4 the page table proper, which finally yields a frame number; the Linux kernel source calls them PGD, PUD, PMD, and PT. Each level's index selects a table; each table is exactly one 4 KB page holding 512 8-byte entries. Top down, each entry governs a shrinking territory: an L1 entry covers 512 GB, an L2 entry 1 GB, an L3 entry 2 MB, and an L4 entry 4 KB. The number 512 keeps reappearing — 512 entries per table, 9 bits per index, a 512× span per level — all courtesy of $2^9$. Only the top-level L1 table must stay resident.

The walk works like this: the CR3 register holds the physical address of the L1 table → index it by VPN1 to get the L2 table's address → index that by VPN2 for the L3 table's address → and so on until an L4 entry yields the frame number, which concatenates with the page offset into the physical address. There is no searching and no comparing anywhere — just four array indexing steps — which is why translation circuits are fast and simple. The beauty is "unused means absent": if an L1 entry is invalid (P=0), the entire subtree beneath it — up to 511 deeper table pages — need not exist. Table-building turns from "fill every entry" into "grow by 512 GB branches": the kernel allocates the next-level table page only when a program actually touches that branch, and most processes ever need only a handful of tables.

Each process owns its own L1 table, and a context switch simply swaps CR3. Every table page is ordinary memory protected by the previous lecture's permission bits: kernel table pages sit in U/S=0 pages, out of even read range of user code — the page table is itself protected by the page table, and that self-reference is why the protection is trustworthy.

### What Is in a Page Table Entry

An x86-64 PTE is 64 bits. The significant fields, in Core i7's real format (textbook §9.6):

| Bits | Name | Meaning |
|---|---|---|
| 0 | P (present) | is the page (or child table) in physical memory |
| 1 | R/W | 0 read-only, 1 writable |
| 2 | U/S | 0 kernel-only, 1 user-accessible |
| 3–4 | PWT, PCD | cache-policy hint bits for this page |
| 5 | A (accessed) | set by hardware on access, cleared by software |
| 6 | D (dirty) | set by hardware on write, cleared by software |
| 7 | PS | huge-page flag |
| 8 | G (global) | global page: survives process switches |
| 9–11 | — | free for the operating system |
| 12–51 | frame base | high 40 bits of the physical page/subtable base (forces 4 KB alignment) |
| 63 | XD (NX) | 1 forbids instruction fetch from the page |

The A and D bits are the hardware's log entries for the operating system: the MMU sets A on every translating access and D on every write; the OS periodically scans, clears, and restarts the clock. The previous lecture's "approximate LRU" and "write back only if dirty" draw all their information from these two bits. Permissions inherit down the tree: an L1 entry with U/S=0 locks user mode out of the whole subtree — one entry polices 512 GB, which is what makes protection cheap.

The PS bit is meaningful only at the L3 and L2 levels: set to 1, the entry stops pointing to a next-level table and instead maps a 2 MB (or 1 GB) page directly — huge pages. For inherently contiguous blocks like databases and giant arrays, huge pages cut both table entries and TLB entries by an order of magnitude; Linux's transparent huge pages (THP) do this automatically. The price is coarser granularity and more internal fragmentation — the same old ledger again. The top bit, XD (Execute Disable, i.e., NX), disables execution for the whole subtree: with data pages non-executable, instructions injected onto the stack or heap can never be fetched — one of the key defenses against buffer overflow attacks (Lecture 9). When P=0, the bits above 12 are handed back to the OS, commonly holding the page's disk address (its swap slot).

### The Translation Flow: TLB Hits and Misses

The four-level table rescues memory but wounds speed: in the worst case the walk above costs four extra memory reads before the real access — one access inflates into five. The rescue is the TLB (Translation Lookaside Buffer): a small SRAM cache inside the MMU holding recently used, complete PTEs. On a TLB hit:

- 1. The CPU hands the VA to the MMU.
- 2. The MMU looks up the VPN in the TLB, hits, and recovers the complete PTE.
- 3. The frame number concatenates with the page offset into a PA.
- 4. The PA accesses the L1 cache/memory. Zero extra memory accesses overall.

On a TLB miss, the four-level tables finally earn their keep:

- 1. Look up the VPN in the TLB; miss.
- 2. Walk the four levels, up to 4 extra memory accesses.
- 3. Recover the final PTE.
- 4. Install the PTE into the TLB (simple LRU within the set).
- 5. Access the L1 cache/memory with the PA.

One TLB miss costs "4 page-table accesses + 1 real data access", but every subsequent access within the same page is free — and programs adore reusing pages: instruction fetch is sequential, arrays are scanned in order, the stack pointer camps on one or two pages. As long as the TLB holds the program's active page set, the hit rate is astonishingly high; the slides' typical figure is over 99%. Conversely, when the TLB cannot hold the working set, pages rotate out of the TLB and performance collapses on the spot — essentially a miniature of the previous lecture's thrashing, and the reason big programs must care about "touching fewer pages".

Feel the weight of the TLB in numbers. Suppose the TLB lookup takes 1 cycle and a miss costs about 100 extra cycles (four accesses through the cache hierarchy); at a 99% hit rate the average translation overhead is 1 + 0.01×100 = 2 cycles — nearly invisible; at 90% it becomes 1 + 0.1×100 = 11 cycles, and L1's few cycles are instantly swallowed. The gap between 1% and 10% miss rates is the gap between "fast" and "unusable" — the previous lecture's verdict on page-fault rates, replayed in miniature at the TLB level.

### A Complete Worked Translation

Fix the notation before touching numbers: as above, this example follows the textbook — L1 is the top-level page global directory, and VPN1–VPN4 are the four 9-bit indices, high to low. Setup: 48-bit VA, 4 KB pages; the current process's CR3 points to the L1 table at physical address 0x08000; the tables and the target address are:

```text
Virtual address: 0x090d0ac789a0     (48-bit VA, 4 KB pages)
CR3 -> L1 page global directory at PA 0x08000

VPN1 = 0x12 = 18      VPN2 = 0x34 = 52
VPN3 = 0x56 = 86      VPN4 = 0x78 = 120      offset = 0x9a0

L1 table [0x12] = 0x0357001   -> L2 table at PA 0x357000
L2 table [0x34] = 0x01f2001   -> L3 table at PA 0x1f2000
L3 table [0x56] = 0x00a5001   -> L4 table at PA 0x0a5000
L4 table [0x78] = 0x06c7007   -> present=1, R/W=1, U/S=1, frame 0x6c7
```

Do not memorize the conclusion — take it apart by hand, step by step. First write the 36 VPN bits as four 9-bit chunks, then walk the tables:

```text
Step 1: split the VA.
  0x090d0ac789a0 -> VPN = 0x090d0ac78, offset = 0x9a0 (low 12 bits)

Step 2: split the 36-bit VPN into four 9-bit indices.
  VPN  = 0000 1001 0000 1101 0000 1010 1100 0111 1000
  VPN1 = 000010010 = 0x12
  VPN2 = 000110100 = 0x34
  VPN3 = 001010110 = 0x56
  VPN4 = 001111000 = 0x78

Step 3: walk the four tables.
  PTEA = 0x08000  + 0x12*8 = 0x08090  -> PTE 0x0357001 -> 0x357000
  PTEA = 0x357000 + 0x34*8 = 0x3571A0 -> PTE 0x01f2001 -> 0x1f2000
  PTEA = 0x1f2000 + 0x56*8 = 0x1f22B0 -> PTE 0x00a5001 -> 0x0a5000
  PTEA = 0x0a5000 + 0x78*8 = 0x0a53C0 -> PTE 0x06c7007

Step 4: assemble the physical address.
  PTE 0x06c7007: P=1, R/W=1, U/S=1, frame = 0x6c7
  PA = (0x6c7 << 12) | 0x9a0 = 0x6c7000 + 0x9a0 = 0x6c79a0
```

Conclusion: physical address 0x6c79a0. Recheck the two classic pitfalls. First, the page offset 0x9a0 appears only in the final assembly and rides through the translation untouched. Second, the low bits of the intermediate entries (0x0357001, say) are flags: the next table's address must be the entry with the low 12 bits cleared — using the raw entry value as an address is the most common mistake; and the final entry 0x06c7007 has low bits 111, exactly P=1, R/W=1, U/S=1: the page is in memory, writable, and user-accessible, so the access proceeds.

Two variations to finish by hand. If the L4 entry at this position reads 0x06c7005, the low bits 101 mean P=1, R/W=0, U/S=1 — reads pass, writes raise a protection fault (copy-on-write begins at exactly this fault). If VPN4 changes to 0x79, we simply read entry 0x79 of the same L4 table: the three upper tables are reused as-is, because the entire 2 MB region served by one L4 table shares one walk path.

Replay it through the TLB's eyes: if this page was accessed before, the mapping for VPN 0x090d0ac78 already sits in the TLB, so this access — and every address inside the same page, such as 0x090d0ac789b8 (same VPN, different offset) — hits directly and the four-level tables are never disturbed. The point to internalize: the TLB turns "translate every instruction" into "translate every page once"; each additional same-page access wins one more free pass on the earlier four-level walk.

### Hands-On Practice: A Second Translation

The best way to learn a mechanism is to dismantle another address by hand. The exercise below leaves the blanks to you: fill them with pen and paper first, then check each square against the answer. It tests exactly what the worked example tested — cut the 12-bit offset, split the 36-bit VPN into four equal parts, clear the low 12 bits of each intermediate entry to find the next table, and read both the frame number and the permissions from the final entry:

```text
Practice: translate VA 0x03af24b6c8e1 (48-bit, 4 KB pages, 4-level tables)

  VPN   = 0x__________        offset = 0x____
  VPN1  = 0x____              VPN2   = 0x____
  VPN3  = 0x____              VPN4   = 0x____

  CR3 -> L1 table at PA 0x10000
  L1 table [VPN1] = 0x0abc001   -> L2 table at PA 0x________
  L2 table [VPN2] = 0x0de0001   -> L3 table at PA 0x________
  L3 table [VPN3] = 0x0901001   -> L4 table at PA 0x________
  L4 table [VPN4] = 0x0234007   -> frame 0x____,   PA = 0x__________
```

The answers, square by square:

```text
Answers:
  VPN   = 0x03af24b6c   offset = 0x8e1
  VPN1  = 0x07   VPN2 = 0xbc   VPN3 = 0x125   VPN4 = 0x16c
  L2 table at PA 0xabc000
  L3 table at PA 0x0de000
  L4 table at PA 0x901000
  frame 0x234,  PA = 0x234000 + 0x8e1 = 0x2348e1
```

Put the two worked problems side by side and the pattern surfaces: the offset is always the low 3 hexadecimal digits; the four VPN chunks are 9 bits each, and writing the full 36-bit binary before regrouping into hex is the least error-prone; intermediate entries get their low 12 bits cleared, the final entry gives the frame — four mechanical steps, and mechanical is precisely what makes it dependable.

You can practice on a real machine too: armed with `/proc/self/maps` from Lecture 16 and gdb, take any address at the top of your own process's stack and dismantle it — nine times out of ten VPN1 is 0, because user addresses all live in the low 256 GB half; then ask yourself "is this page's mapping in the TLB right now?", and every link of this lecture snaps into one line.

### TLB Structure and Typical Parameters

TLBs are set-associative: part of the VPN selects the set, the remaining bits form the tag, and the lines of the set compare in parallel — structurally identical to a cache from the cache chapter, except the cached object is a PTE; if you can read one, you can read the other. For Core i7 (textbook data):

| TLB | Capacity | Organization |
|---|---|---|
| L1 instruction TLB (i-TLB) | 128 entries | 4-way set associative |
| L1 data TLB (d-TLB) | 64 entries | 4-way set associative |
| L2 unified TLB | 512 entries | 4-way set associative |

Instructions and data get separate L1 TLBs because instruction fetch and data access are parallel paths that cannot queue behind one TLB. Altogether a few hundred entries — how dare that claim a 99%-plus hit rate? Locality again: instruction fetch naturally loops within a few pages, and data accesses come in clusters. The famous counterexample: column-major traversal of a big array changes pages every step, and TLB misses explode together with cache misses — the other half of Cache Lab's "row-major beats column-major" is "blocking for the TLB".

Put the set-associative numbers on the table. Take the d-TLB: 64 entries, 4 ways → 64 ÷ 4 = 16 sets → the set index TLBI takes the low 4 bits of the VPN and the remaining 32 bits are the tag TLBT. Rehearse with the worked example's VPN 0x090d0ac78: the low 4 bits are 1000, selecting set 8; the high 32 bits 0x090d0ac7 serve as the tag. A lookup first selects set 8 of the 16, then the 4 entries of the set compare their tags in parallel, and a hit yields the PPN. The i-TLB likewise: 128 entries, 4 ways → 32 sets → a 5-bit index. It is fully isomorphic to the cache chapter's $S$, $E$, $B$ notation, except each "block" holds one PTE.

Why not fully associative? With only a few dozen entries, the hardware cost is affordable; but set-associative keeps the compare circuitry small and fast — comparing 4 entries in each of 16 sets beats comparing all 64 at once on timing. Instruction fetch and data access cannot wait; the TLB is designed to produce a result in 1 cycle, so it prefers a few conflict misses over losing that speed. The design echoes the cache chapter's "balance sets against associativity".

### The Space Ledger of the Multi-Level Table

Back to the opening question: how much does the four-level table actually save? Do the arithmetic. Mapping one full contiguous 1 GB region takes one L2 table and 512 L4-level table pages (each covering 2 MB), plus the upper entries — about 513 table pages in all:

$$\frac{513 \times 4\ \text{KB}}{1\ \text{GB}} \approx 0.2\%$$

And the worst case? A program scattered one page here, one page there, each page alone on its own branch: mapping one 4 KB page can require an L1, L2, L3, and L4 table page — 16 KB of tables serving 4 KB of data, a 4× overhead. But that pathological spread only occurs in deliberately constructed patterns (random hash buckets, sparse guard pages); real programs lay out code, stack, heap, and libraries in contiguous bands whose upper-level entries are heavily shared.

The conclusion: a single-level table demands 512 GB resident; a four-level table pays only for branches in use — 0.2%-scale for contiguous use, capped at 16 KB per scattered page. Add the sharing of table pages themselves (processes sharing libc point their entries at the same frames), and you see why no real machine chooses a single-level table.

### Context Switches and the TLB

The TLB is a per-process mapping cache — process A's VPN translations are meaningless to process B, and misapplication is dangerous. The traditional approach: a context switch changes CR3 and flushes the entire TLB, and the new process warms up from zero. The flush itself is cheap (one instruction); the consequences are not: a long run of TLB misses after every switch, a real tax on systems that switch processes frequently.

The modern approach tags TLB entries with a process label — the address space identifier (ASID), whose x86-64 implementation is called PCID (12 bits). Tagged entries survive switches; the kernel evicts only entries whose tags match, and with the global bit (G, commonly on kernel code pages) resident mappings survive across processes. The textbook's old "flush on every switch" has become "avoid flushing whenever possible".

When is a flush still mandatory? Whenever the kernel itself edits a page table — munmap reclaiming a page, mprotect changing permissions, COW producing an independent page — cached old PTEs become stale intelligence, and the kernel must invalidate the affected TLB entries at once (x86 offers both a single-entry invalidate and a full flush). On multicore machines add one more wrinkle: when one core edits a table, other cores may still hold old entries, so the editor broadcasts inter-processor interrupts and invalidates core by core — the TLB shootdown, whose broadcast cost is one more reason kernels avoid remapping when they can. In short, "the kernel keeps the TLB fresh": ASID saves inter-process switching costs, never the responsibility for coherence.

### Page Tables and Caches: The Interaction

Only after translation can the cache be accessed: L1 is indexed and tagged by physical address (physically indexed, physically tagged), so a stretch of physical memory has exactly one identity in every process's eyes and aliases cannot arise. The price: the TLB sits on the critical path of every L1 access — an L1 hit is only a few cycles, and any translation slack makes the whole pipeline wait.

Core i7 hides that latency with a clever arrangement — "virtually indexed, physically tagged": L1's set-index bits fall inside the low 12 page-offset bits (identical in virtual and physical addresses), so the set lookup proceeds in parallel using the VA's index bits while the TLB computes the physical tag; on a TLB hit the tag arrives just in time, one compare finishes the job, and translation time is hidden inside L1's access time. For this to work, L1's capacity and associativity are tuned precisely — 32 KB, 8 ways: 8 lines × 64 B per set = 512 B, 64 sets, 6 index bits, comfortably under 12. That is the hidden story of why L1 caches always come in numbers like "32 KB, 8-way".

Finally, chain the two mechanisms into one complete load: the instruction issues a VA → TLB hit yields the PPN → the PA splits into CT/CI/CO → L1 is read by CI and compared by CT, a hit returns the data, a miss walks down to L2/L3/DRAM with no translation involved; only a true page fault detours into the kernel. Every formula from the cache chapter holds unchanged — the only difference is that the input is now the translated address.

### The Kernel's Address Space

```text
0xffffffffffffffff  +--- kernel space: kernel code & data, page-table
                     |    pages, per-process task/mm structs & kernel
                     |    stacks, direct map of physical memory
0xffff800000000000  +--- start of the kernel region (canonical)
       ...           |
0x00007fffffffffff  +--- top of user space (user stack lives below)
                     |    user stack, mmap/shared libs, heap, .bss, .data, .text
0x0000000000400000  |
0x0000000000000000  +--- null page (never mapped)
```

x86-64 canonical addresses copy bit 47 upward: user addresses run from 0x0000000000000000 to 0x00007fffffffffff, kernel addresses from 0xffff800000000000 to 0xffffffffffffffff — the top 16 bits all 1 are the kernel's house numbers. The previous lecture's "the top 16 bits belong to the kernel" lands here: user pointers cannot manufacture a canonical address starting 0xffff; even a hand-crafted one meets U/S=0 entries and faults in user mode.

Why does the kernel share one page table with users, living in the upper half, instead of keeping a separate address space? Because sharing means a system call needs no CR3 change and no TLB refill — half of Lecture 8's promise that "trapping into the kernel is cheap" is redeemed right here; interrupts likewise find the kernel's mappings always in place. With a separate table, every trap and every return would flush the TLB, multiplying the cost of system calls.

What lives in the kernel region? Kernel code and data, every process's page-table pages, the per-process task/mm structs and kernel stacks, and a large direct map of physical memory. Note the division: some content differs per process (kernel stacks, page tables) and a CR3 switch suffices; some is shared identically by all processes (kernel code, the direct map) and is pinned in the TLB by the G bit. User programs never see this region — not because it is hidden deep, but because every entry says U/S=0. Why must the direct map exist? The kernel must be able to touch any frame — paging pages around, zeroing, copying page tables all work by physical address directly, and the linear map spares it the "map first, then touch" detour.

Linux also organizes each process's user space as a chain of "areas": every vm_area_struct records one contiguous range's bounds, permissions, and backing object. The fault handler takes the VA, finds its area in the chain, and chooses one of three endings: no area contains it — SIGSEGV; the page belongs to an area but is not resident — a normal fault, repaired; a permission clash (writing a read-only page) — a protection exception, which Linux uniformly reports as a segmentation fault. That three-way diagram in the textbook is the birth certificate of every segfault.

### Translation Symbols at a Glance

The textbook and slides use a whole family of abbreviations; half have appeared already. The complete cheat sheet, useful for exams and for reading manuals:

- VPN: the virtual page number, the high $n - p$ bits of the VA; here further split into VPN1–VPN4.
- VPO: the virtual page offset, unchanged by translation; equal to PPO.
- PPN: the physical page number, the frame field of the final PTE.
- PTEA: the (physical) address of the PTE itself, assembled from PTBR and VPN.
- PTBR: the page table base register — CR3 on x86-64.
- TLBT: the TLB tag — the VPN bits other than the set index.
- TLBI: the TLB set index.
- CT, CI, CO: the cache tag, set index, and block offset — used per the cache chapter's rules after translation.

### Four Frequent Mistakes When Splitting Addresses

The four places paper translations most often go off the road — read them before starting, and self-check against them afterward:

- Using an entry as an address: an intermediate entry (0x0abc001, say) must have its low 12 bits cleared before it is the next table's physical address; let the flag bits in and the address flies away.
- Cutting the offset at the wrong position: the page offset is the low 3 hex digits, 12 binary bits; one bit high or low and everything after is wrong.
- Reversing the levels: VPN1 through VPN4 run from the high bits down; CR3 points at the L1 table and the L4 table yields the frame — reversed, you walk somebody else's table.
- Computing but never checking permissions: assembling a PA does not authorize the access — confirm P=1 first, then confirm that R/W and U/S allow this access type.

### Summary

- 48-bit VA plus 4 KB pages gives a 36-bit VPN; a single-level table needs $2^{36}$ entries and 512 GB resident — impossible — with $512^4$ entries mostly standing guard over unused addresses.
- The four-level table splits the VPN into 4×9 bits, 512 entries and one 4 KB page per level; entries govern 512 GB, 1 GB, 2 MB, 4 KB; unused branches do not exist, and a context switch is a CR3 change.
- The key PTE fields: P, R/W, U/S, A, D, PS, XD, and the 40-bit frame base; A/D feed replacement and write-back, permissions inherit down the tree, XD strips executability from data pages, and PS switches on huge pages.
- Translation flow: a TLB hit costs zero extra accesses; a miss walks the four levels (up to 4 accesses) and refills the TLB; the worked example dismantles 0x090d0ac789a0 down to physical address 0x6c79a0.
- The TLB is a set-associative PTE cache: L1 i-TLB 128 entries, d-TLB 64 entries, L2 unified 512 entries (Core i7); the 99%-plus hit rate rides on locality, and every point of hit rate lost shows up immediately in average cycles.
- The space ledger: contiguous mapping costs about 0.2%, scattered pages cap at 16 KB per 4 KB; context switches avoid full flushes via ASID/PCID and the global bit, while the kernel still invalidates after editing tables (with multicore broadcasts); physically tagged L1 plus the "virtually indexed, physically tagged" parallel arrangement hides the TLB off the critical path.
- Dismantling addresses must be mechanical and reliable: cut the offset, split into four, clear the low bits level by level, check permissions at the last — the worked example 0x6c79a0 and the practice 0x2348e1 are templates of the whole procedure; after finishing, self-check the four frequent mistakes (entry as address, offset mis-cut, levels reversed, permissions unchecked).
