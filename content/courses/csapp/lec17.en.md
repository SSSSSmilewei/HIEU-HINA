> These lecture notes were compiled by the HINA Association from the official CMU 15-213/18-213 Fall 2015 slides and *Computer Systems: A Programmer's Perspective* (3rd ed.) for bilingual teaching on this site; concepts and examples are copyrighted by the original course staff and textbook authors, and are used only for non-commercial learning within our school.

## Lecture 17: Virtual Memory: Concepts

From this lecture on, we enter the most abstract and most rewarding territory of the course: virtual memory (VM). In the earlier lectures, the addresses a program touched seemed to be the addresses of memory itself; in fact, on a modern processor every address the CPU issues is a virtual address that must pass through hardware translation before it reaches DRAM. This indirection layer, completely invisible to programs, solves a whole family of fundamental problems at once: how several programs can safely share one physical memory, how a single program can be larger than physical memory, and how linking and loading can ignore the true shape of physical memory. This lecture builds three complementary mental models — VM as a tool for caching, for memory management, and for protection — and then merges them into the experience of "every process owning a whole machine"; the concrete x86-64 four-level page table and the TLB are left for the next lecture. When you finish, you should be able to answer three questions: what a page table is, why a page fault is not an error, and what each of the three roles solves.

### Physical Addresses and Virtual Addresses

The earliest computers addressed memory with physical addresses (PAs): a program wanting a byte gave its true index in DRAM, and the CPU went straight to main memory with no translation in between. Direct addressing still lives in the simple embedded microcontrollers inside cars, elevators, and digital picture frames — one device, one fixed program, and directness costs nothing. The trouble arrives with multiprogramming: two programs both want memory starting at address 0, so the loader must pick disjoint physical ranges for each; when programs grow or memory runs tight, whole programs must be relocated to make room; and one out-of-bounds write can trample another program's data. Protection, sharing, and dynamic growth are all impossible under physical addressing.

Virtual memory's answer is to let programs live in a different set of numbers. An address space is defined as an ordered set of non-negative integer addresses $\{0, 1, 2, \ldots, N-1\}$ where $N = 2^n$ and $n$ is the number of address bits, addressed by byte. With two sets of numbers come two address spaces: the addresses the CPU generates are virtual addresses (VAs), forming the virtual address space, while main memory is organized by physical address, forming the physical address space. The x86-64 virtual address space nominally spans $2^{64}$ bytes, but implementations translate only the low 48 bits; the size of the physical address space is decided by how much RAM the machine actually holds. Data can reside in either space, byte by byte.

A translation step bridges the two spaces. Inside the CPU chip sits a dedicated piece of hardware, the memory management unit (MMU): it takes the VA the program issued, consults a mapping table built and maintained by the operating system, translates the VA into a PA, and only then accesses DRAM. The whole path is invisible to instructions: the program believes it is reading and writing one contiguous private memory and never notices that every access passes through a translation. Note the division of labor: the operating system fills in the table, the hardware queries it — software sets the rules, hardware runs the process — a classic example of hardware/software cooperation that recurs throughout this course.

### The Page Table: An Array Indexed by VPN

VM does not manage the mapping byte by byte; it slices it into pages: the virtual address space is cut into fixed-size virtual pages (VPs), physical memory into same-sized physical page frames (PPs), and the swap area on disk also stores pages. The page size $P$ is typically 4 KB; a 48-bit VA therefore splits naturally into two parts: the low 12 bits are the page offset, unchanged by translation, and the high 36 bits form the virtual page number (VPN), saying which virtual page this is.

$$\text{VA} = \text{VPN} \cdot P + \text{offset}$$

The mapping information lives in the page table. The page table is simply an array: the index is the VPN, the element is a page table entry (PTE). Each PTE carries at least a valid bit and a field holding either a physical frame number or a disk address. Valid = 1 means the virtual page is resident in DRAM and the field names the frame; valid = 0 means the page is either unallocated or sitting on disk. The page table is a kernel data structure, one per process, resident in physical memory (DRAM). A tiny 8-virtual-page table captures every case:

```text
VPN   Valid   PFN / disk address     state
 0      0     null                    unallocated
 1      1     PP 0                    cached in DRAM
 2      1     PP 4                    cached in DRAM
 3      0     VP 3 on swap disk       on disk, not loaded yet
 4      1     PP 3                    cached in DRAM
 5      0     null                    unallocated
 6      0     VP 6 on swap disk       on disk
 7      1     PP 6                    cached in DRAM
```

Read the table row by row: VPs 1, 2, 4, and 7 are valid, mapping to PP 0, 4, 3, and 6 — those four pages are in DRAM right now; VPs 3 and 6 are invalid but have content on disk, waiting for a page fault to bring them in; VPs 0 and 5 are invalid with empty fields — those two pages were never allocated at all. "Unallocated" and "on disk" are two different kinds of invalid, and the kernel treats them differently.

The table also hides a bargain that is easy to miss: to "allocate" a new page (say the heap is growing), the kernel merely records the PTE as "invalid, empty", using neither DRAM nor disk; only when the program actually writes the page does the kernel supply a physical frame and zero it. Declaring a 100 MB array is nearly free — the real bill arrives with the first write. That is exactly the mechanism behind "allocation on demand" below.

On the translation side: the MMU's table lookup is pure hardware — an array access by index, no searching — and changing the mapping only requires editing the table: to reclaim a page the OS invalidates its PTE, and to share a page between two processes the OS points both of their PTEs at one frame. Table in memory, hardware queries it, software fills it: this division of labor is the foundation of everything that follows.

Finally, get a feel for the sizes: a 48-bit virtual address space is 256 TB, while a typical machine holds only 8 to 128 GB of physical memory — the virtual space is thousands of times larger than physical memory. This "overcommit" works because a program touches astonishingly few pages at any moment: the overwhelming majority of VPNs are never used and need not exist in the page table at all. The sparsity of the virtual space is what lets the next lecture's multi-level page tables save massive amounts of memory.

### Page Faults: The Normal Exit of a Failed Translation

Translation does not always go smoothly. When a PTE is invalid, the MMU does not produce a physical address; instead it raises a page fault exception, the CPU traps into the kernel, and control passes to the kernel's page fault handler. The handler first asks whether the VA falls inside one of the process's legitimate regions; if yes, it repairs the page — brings the page in from disk to some physical frame (evicting a victim first if necessary, writing the victim back to disk if it was modified), marks the PTE valid, and then re-executes the instruction that faulted. This time the translation succeeds and the program continues none the wiser. If the access is illegitimate (out of range or out of permission), no page can be supplied: the kernel sends the process SIGSEGV and the program dies with a segmentation fault. The two branches in brief:

- Legitimate faulting access: the handler brings in the page, updates the PTE, and re-executes the instruction — fully transparent to the program. This is demand paging.
- Illegitimate access: the kernel finds no matching region or a permission mismatch and sends SIGSEGV; the memory boundary of every process is adjudicated here.

How does the kernel decide an access is legitimate? It keeps a "region list" for each process: which address range the code, data, heap, stack, and each shared library occupy, and with which permissions — all registered on the list. The fault handler looks the VA up in that list: inside some region means repair, outside means kill. On Linux the list is implemented as a chain of vm_area_structs; the details belong to the next lecture.

A pair of terms you will use when debugging: faults are major or minor. A major fault must do disk I/O because the page truly lives on disk; a minor fault finds the content already in memory with the PTE simply not wired up yet (a mapped file page already in the page cache, or a zero page within arm's reach) and is far cheaper. The `time` command and `/proc/self/stat` count the two separately — a standard first stop when a program runs slower than expected.

Set expectations correctly: a page fault is not a disaster but VM's regular data path — DRAM is, after all, only "a cache for disk", and a cache miss must be repaired. This is one of the three roles of this lecture, and the cache chapter's conclusion applies with double force: even a 1-in-1000 fault rate dominates performance, because one fault pays a millisecond-scale disk access while one DRAM access costs tens of nanoseconds — five orders of magnitude apart.

String the whole flow together with the 8-page table above: the program touches VP 3; its PTE is invalid and points to disk, so a fault fires. The kernel picks VP 4 as the victim (it occupies PP 3), writes VP 4 back to disk, and invalidates PTE 4; it then loads VP 3 into PP 3 and marks PTE 3 valid. The handler returns, the CPU re-executes the faulting instruction, and this time PTE 3 is valid and the PA assembles cleanly. One fault has quietly rearranged the page table and DRAM occupancy, while the program merely notices that this access took a little longer.

### The Full Translation: PTBR, Five Steps of a Hit, Seven Steps of a Fault

How does the MMU find the page table in the first place? The OS places the current process's page table base in a dedicated register — the page table base register (PTBR; on x86-64 it is CR3). The address of a PTE in memory (the PTEA) is assembled as "PTBR + VPN × bytes per PTE"; a context switch swaps the PTBR and the entire page table changes hands. Unpacking one translation, a hit takes five steps:

- 1. The CPU hands the VA to the MMU.
- 2. The MMU assembles the PTE's address (PTEA) from the PTBR and the VPN.
- 3. The PTE is fetched from cache/memory.
- 4. The PTE is valid: the frame number is extracted and concatenated with the offset into a PA.
- 5. The PA is used to access cache/memory, and the data word returns to the CPU.

A fault must invite the kernel in, and takes seven steps:

- 1. The CPU hands the VA to the MMU.
- 2–3. The MMU fetches the PTE.
- 4. The valid bit is 0, so the MMU raises the page fault exception.
- 5. The handler selects a victim page, writing it to disk first if dirty.
- 6. The new page is brought in and the PTE in memory is updated.
- 7. The handler returns to the original process, the faulting instruction restarts, and the access now follows the hit path.

Notice step 3: fetching the PTE is itself a memory access — a PTE is an ordinary memory word that goes through the cache like any other. Translation is not free, which is exactly why the TLB (Translation Lookaside Buffer) exists: caching recently used PTEs inside the MMU spares those extra memory accesses on a hit. The TLB's structure and parameters open the next lecture; for now the hook is set.

### Role 1: A Tool for Caching

Making the metaphor precise: the entire virtual address space is conceptually an N-byte array stored on disk, and DRAM is merely one level of cache in front of it; the cache blocks are the pages ($P = 2^p$ bytes, typically 4 KB), and the region of disk holding non-resident pages is the swap space. At any moment every virtual page is in exactly one of three states: unallocated (not even on disk), cached (in DRAM), or uncached (on disk, waiting).

The parameters of this cache differ completely from an SRAM cache; the cost structure dictates the design. DRAM is about 10× slower than SRAM — acceptable — but disk is about 10,000× slower than DRAM, so the miss cost is enormous, and every parameter turns aggressive: blocks are large (4 KB, or 4 MB huge pages on some systems, to amortize the fixed cost of each fault); the organization is fully associative (any VP into any PP, to accommodate arbitrary layouts); the replacement algorithm is sophisticated but implemented in software (anything too complex and open-ended cannot go into hardware); and the write policy is write-back rather than write-through, because plumbing every write straight to disk would ruin any system. The two flows:

- Hit: CPU issues VA → MMU reads the PTE → valid → PA assembled → DRAM accessed. Pure hardware, no kernel involvement.
- Fault: PTE invalid → exception into the kernel → handler picks a victim (written back if dirty) → target page brought in, PTE updated → instruction re-executes, now as a hit.

On replacement, "true LRU" would timestamp every access, which is far too expensive at this level. Practice approximates: hardware supplies an accessed bit (A bit) in each PTE, set automatically by the MMU when the page is touched; the kernel periodically scans, treats pages whose A bit has stayed 0 as eviction candidates, and clears the bit to restart the clock. Whether to write back falls to the dirty bit (D bit): a modified page must be written to disk before eviction, an unmodified one can simply be dropped — write-back made concrete. These two bits are the hardware's free-of-charge notes to the operating system, and they are the entire information supply of the replacement algorithm.

What makes it all work, once again, is locality: at any moment a program repeatedly touches only a small cluster of active virtual pages, its working set. A doubly nested loop scanning slices of rows of a big array has a working set of just a few data pages plus code and stack. If the working set fits in physical memory, compulsory misses give way to steady hits and the program flows; if the total working sets exceed physical memory, pages shuttle between DRAM and disk and performance collapses — thrashing. "VM looks wasteful yet works" is locality, and nothing else.

### Role 2: A Tool for Memory Management

Switch perspectives: VM hands every process its own linear address space, so a process sees memory as one straight line starting at 0, while the mapping function cuts that line to pieces and scatters them over arbitrary physical frames. This "contiguous on the virtual side, scattered on the physical side" indirection spares the operating system a whole class of chores.

Start with allocation. Every virtual page may map to any physical frame, and the same virtual page may move between frames over time — physical memory is scheduled page by page, and contiguity is never required. A program mallocs a 1 GB buffer: the OS need not find 1 GB of contiguous physical memory (often impossible anyway) and need not fill 1 GB immediately; it registers the region, pages arrive fault by fault, and unwritten pages may even share a single read-only zero page until they are truly written. Linking and loading simplify too: every program starts its code, data, and heap from the same addresses (on x86-64 Linux the read-only segment starts at 0x400000), so the linker never picks per-program base addresses and programs may safely share one set of address assumptions; execve merely builds a batch of PTEs marked invalid for .text/.data, and the actual copying happens demand-paged.

Uninitialized data saves another notch: the .bss pages occupy no disk space at all — the first access hands the program a zeroed page (zero-fill on demand). Stack and heap growth are equally automatic: their pages are unmapped at first and repaired by faults as the stack pushes or brk advances. And when many processes run the same libc: one set of code frames lives in physical memory, and every process maps its virtual pages onto it — "sharing" becomes an ordinary page-table setting, not a special mechanism needing special care.

Copy-on-write (COW) extends the same idea and is the mechanism that makes Lecture 14's fork semantics real: fork does not copy the data pages; instead parent and child PTEs both point at the same frames marked read-only; the first write by either side raises a protection fault, and only then does the kernel copy out an independent frame and mark the writer's PTE writable. fork is therefore fast and cheap — in the classic fork-then-exec sequence, data "copied" and instantly discarded never actually moves. Details wait for the next lecture and textbook §9.5; the intuition to bank now is that the page table lets "copying" be deferred until the moment somebody actually writes.

### Role 3: A Tool for Protection

Beyond the valid bit, PTEs carry permission bits: the SUP bit marks kernel-only pages (supervisor), the R/W bit governs reading and writing, and the EXEC bit governs instruction fetch. The MMU checks them on every translation: a user process touching a SUP=1 page, writing an R/W=0 page, or executing from an EXEC=0 page raises a protection fault for the kernel to judge. The common combinations:

| SUP | R | W | X | User process access | Kernel access |
|---|---|---|---|---|---|
| 0 | 1 | 0 | 1 | readable/executable; a write faults | allowed |
| 0 | 1 | 1 | 1 | allowed | allowed |
| 1 | 0 | 0 | 1 | always faults | allowed |
| 1 | 1 | 1 | 0 | always faults | allowed |

These little flags build the whole system's isolation: the boundary between processes is "that mapping simply does not exist in my page table"; the boundary of the kernel is the SUP bit; the boundary of read-only code is the R/W bit. Every trespass surfaces the same way — a protection fault handed to the kernel, usually ending in SIGSEGV. This also explains a daily observation: why do two different programs print eerily similar variable addresses? Because each process's page table starts from the same layout while mapping its own physical memory — similar addresses, unrelated contents. Look back and you will see that precisely because each process owns one page table, caching, management, and protection all hold per process; the three roles are not three features but three uses of the same table.

### The Address Space as the Process Sees It

To the process, VM delivers one contiguous, private, pre-zoned address space — from low addresses to high, roughly fixed:

```text
   kernel virtual memory (SUP=1, invisible to user code)
   ------------------------------------------------------ kernel/user split
   user stack (grows down)                    <- %rsp
   memory-mapped region (shared libraries)     <- grows down
   ... free ...
   run-time heap (malloc)                      <- brk, grows up
   read/write segment (.data, .bss)
   read-only segment (.init, .text, .rodata)
0x400000
0
```

Walk it bottom-up, in the textbook's terms: starting at 0x400000 sits the executable's read-only segment (.init, .text, .rodata), then the read-write segment (.data, .bss); above brk grows the run-time heap, managed by malloc — the protagonist of Lectures 19 and 20; the middle holds the shared-library and mmap region, growing downward, where the dynamic linker places libc and friends; near the top sits the user stack, created at run time, growing downward, with %rsp pointing into it; above the split line lies kernel territory, invisible and untouchable. The heap malloc "manages" is just one stretch of this space taken over by the allocator, and the confidence that this space stretches "as far as you ask" comes precisely from the previous section's on-demand allocation and zero-fill.

Seeing beats reading: `cat /proc/self/maps` (or `pmap PID` for any process) prints this very layout — one contiguous region per line, annotated with the address range, permissions, and the mapped object (executable, libc, or anonymous memory). It will be a workhorse in the Cache Lab and Malloc Lab and is one of the highest-frequency observation windows of this course.

So every program has the same experience: code starts at 0x400000, the stack touches the sky, and memory stretches as far as it wants. One physical machine is sliced among tens of processes, and each believes it owns the whole machine — "virtual memory gives every program its own private machine." The experience is not an illusion but a contract: linkers, debuggers, and profilers all rely on the layout's stability, and the program never once needs to know the physical memory's true shape.

### The Kernel Is in the Game Too

One easily missed loop closes the story: the kernel's own code and data also live in the address space (the top of the user region, on SUP=1 pages), and the kernel's memory accesses pass through the same MMU and page tables — the kernel is merely the "user" with higher privileges who may rewrite everyone's page tables at will. "The page table constrains every program" and "the kernel manages the page tables" are not in conflict: the hardware executes the mechanism impartially, the kernel writes the rules, and the kernel itself lives inside them. x86-64 Linux reserves the top 16 bits of the address space for the kernel region — user pointers can never reach it. That self-restraint is the full closing of the loop in VM's protection story.

### Three Common Misconceptions

Three easy mistakes are listed below; each deserves a self-asked "why":

- "Virtual memory is a pure software mechanism" — wrong. Translation is performed by the hardware MMU on every instruction in real time; only page faults enter the kernel, and the software (the OS) fills tables and hands down rulings.
- "Enough RAM means no page faults" — wrong. Zero-fill pages and demand-loaded file pages are built on faults; without the fault mechanism, execve would have to copy the entire program into memory before it starts.
- "The address malloc returns is a physical address" — wrong. `printf("%p", p)` prints a virtual address; the same number in two processes points at completely different physical locations — the next lecture's worked translation will make this tangible.
- "Swap is only used when memory runs out" — not quite. Linux proactively moves long-quiet pages (an idle daemon's data segment, say) out to swap, handing the freed DRAM to the page cache and active programs; non-zero swap usage in `free` output is the norm, not an alarm.

### Summary

- The CPU issues virtual addresses and the MMU translates them through the page table; the page table is an array indexed by VPN whose elements are PTEs (valid bit, frame number/disk address, permission bits), resident in DRAM, OS-maintained, one per process.
- Faults are the regular path: legitimate accesses are repaired and re-executed; illegitimate ones end in SIGSEGV; major versus minor faults differ by whether disk I/O is needed.
- Five steps of a hit, seven of a fault: the MMU translates via the PTBR, and fetching the PTE itself costs a memory access — hence the TLB.
- VM as a tool for DRAM-caching-disk: 4 KB pages, fully associative, approximate LRU, write-back; the A/D bits are the hardware's entire information gift to the replacement algorithm.
- VM as a tool for memory management: allocation on demand, zero-fill, uniform load addresses, shared pages, copy-on-write — allocation, linking, loading, and fork all simplify.
- VM as a tool for protection: the SUP/R/W/X bits build process isolation and the kernel boundary; the three roles are three uses of one table.
- Locality is the whole reason VM is efficient: fitting working sets flow, overflowing ones thrash; the process sees one contiguous private address space as if it owned the machine, while the kernel is both the mechanism's maintainer and one of its subjects.
