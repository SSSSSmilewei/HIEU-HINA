> This page was written by the HINA Association based on the xv6 kernel sources (kernel/vm.c, kernel/kalloc.c, kernel/bio.c, MIT license) and book chapters 3, 9, and 13; the on-site judging drivers were produced by the HINA Association, for non-commercial learning within our school only.

## Lab Notes: Pull xv6's Core Data Structures Out and Write Them Yourself

The scariest part of reading kernel code is swallowing it whole: dozens of intertwined functions per file, with no way to tell which stretch is the soul. This on-site lab **peels out** the three most representative xv6 data structures, strips away locking and hardware noise, and leaves just the mechanism—so you implement each one in the browser and get judged byte-for-byte. The three structures map to three book chapters:

### 1. walk: the Sv39 Three-Level Page-Table Walk (Book Chapter 3)

This corresponds to `walk()` in `kernel/vm.c`—one of the most-called functions in the whole kernel. You implement the three-level traversal over the judging driver's "fake physical memory" array: pull the VPN2/VPN1/VPN0 indices, test PTE validity, and let the `alloc` argument decide whether an unmapped level allocates a fresh page table or returns NULL. The driver hand-builds page tables for you to walk through, and also starts you from an empty root table—checking that your freshly allocated pages are zeroed and that the PTE bit packing follows RISC-V Sv39's `(pte >> 10) << 12` convention.

After this problem, `vm.c` reads differently: `walkaddr`, `mappages`, and the whole `uvm*` family are just wrappers around it.

### 2. kalloc: the Free-List Page Allocator (Book Chapter 9)

This corresponds to `kernel/kalloc.c`—a textbook exercise in minimalism: a free page **is its own list node** (`struct run` embedded at the page head); `kinit` chains a whole region together, `kalloc` pops the head, `kfree` pushes the head while filling the page with junk bytes (0x01/0x05) to catch dangling pointers. The judging driver verifies four things: LIFO order, exactly-once coverage of every page, junk-fill content, and the rejection of out-of-range or misaligned pointers (xv6 panics here; the site returns an error instead).

The lesson is the taste of "managing all physical memory in 12 lines": no metadata, no counters, no bitmaps.

### 3. bcache: the LRU Block Cache (Book Chapter 13)

This corresponds to `bget`/`brelse` in `kernel/bio.c`—the foundation of file-system performance. The on-site version drops the locks (a single-threaded script) but keeps the full replacement semantics: a hit does not look at refcounts (the contents stay cached), and a miss picks the **oldest-timestamp** buffer among those with zero refcount. The driver plays a fixed access sequence against a global clock and compares your choices step by step—one wrong eviction gives you away.

Once this is done, the bcache contention in the lock lab reduces to just "add the locks".

### 4. Judging and Suggested Order

- The three problems are independent; each compiles your file together with a read-only driver whose output is compared byte-for-byte.
- Suggested order: kalloc (easiest, builds confidence) → bcache → walk (finest bit arithmetic).
- Three-level hints per problem; grind for 20 minutes before opening level one.
- Next challenge: add pthread mutexes to bcache for a thread-safe version—that is CSAPP concurrency-lab difficulty.

### 5. Differences from the Real Kernel

| On-site version | Real xv6 kernel | Why simplified |
| --- | --- | --- |
| Fake physical memory array `pm[]` | Real page frames + the SATP register | The judging sandbox has no RISC-V hardware |
| No locks (bcache runs a single-threaded script) | One sleeplock per buffer | Separate mechanism from locking; learn mechanism first |
| kfree returns -1 on bad pointers | panic | Web judging must not explode |
| walk carries no permission bits or physical mapping | mappages handles those | This problem drills traversal and allocation only |
