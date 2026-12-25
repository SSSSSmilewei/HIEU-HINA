> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Page Table Design

### Learning Outcomes

* Describe virtual memory system design: placement policy, replacement policy, and write policy.
* Describe how virtual memory implements protection.
* Describe status bits tracked for page table entries.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 29.5 - Virtual Memory I: Page Faults"<https://www.youtube.com/embed/Rc73MpGzZuM>

>

### Virtual Memory System Design

Recall that when we introduced caches in an [earlier section](/courses/cs61c/learn/lec27#learning-outcomes), we extensively discussed design tradeoffs. Physical memory is just another layer of the memory hierarchy—where now, memory is a "cache" for disk. We therefore revisit the design questions below, now for our virtual memory system:

> **Note:** Virtual Memory design policies
>
> We update the [cache design questions](/courses/cs61c/learn/lec27#four-memory-hierarchy-questions) below with the terminology for virtual memory.
>
> 1. **Placement policy**: Where can a {del}`block` _page_ be placed in {del}`the cache` _memory_? Which {del}`cache entry` _physical page number_ can this {del}`block` _page_ be associated with?
> 1. **Identification**: How is a {del}`block` _page_ found if it is in {del}`the cache` _memory_? {del}`Identification is closely tied with placement policy.`
> 1. **Replacement policy**: Which {del}`block` _page_ should be replaced on a {del}`miss` _page fault_?
> 1. **Write policy**: What happens on a write?

> **Note:** Minimize page faults
>
> We can calculate a "miss rate" for virtual memory: the rate of page faults per memory access. The most expensive cost to a page fault is time: the cost of one disk access.
>
> The overarching goal of virtual memory design is to minimize page faults.
>

> **Tip:** Try It Yourself
>
> Review design tradeoffs for caches:
>
> * [Associativity](/courses/cs61c/learn/lec27#associativity-a-discussion) (placement policy)
> * [Replacement policy](/courses/cs61c/learn/lec27#replacement-policy)
> * [Write policy](/courses/cs61c/learn/lec27#write-policy)
>
> Then, expand the explanations below.
>

> **Note:** Page Placement Policy
> Most virtual memory systems opt for minimizing this cost and thus allow pages to be placed _anywhere_ in main memory.
>
> Using the terminology of [cache associativity](/courses/cs61c/learn/lec27#associativity-a-discussion), this page placement strategy is fully associative. The cost of this policy is minimal compared to the cost of a page fault because (1) disk access dominates the penalty of time, and (2) the placement algorithm is determined in software, not hardware (see the ["memory manager"](/courses/cs61c/learn/lec36#learning-outcomes-2)).
>

> **Note:** Page Identification
>
> A page's location is determined by accessing the page table for the physical page number. See the two cases discussed in this section.

> **Note:** Page Replacement Policy
> Almost all virtual memory systems try to replace the **least recently used (LRU)**[^lru] page to maximize temporal locality. As mentioned earlier, the overriding guideline is to minimize page faults. Relative to the cost of a page fault, the cost of software and hardware to maintaining data for least recently used pages is small.
>
> [^lru]: To be precise, from _Computer Architecture_, Appendix B: "many processors provide a _use bit_ or _reference bit_, which is logically set whenever a page is accessed. ... The operating system periodically clears the use bits and later records them so it can determine which pages were touched during a time period. By keeping track in this way, the operating system can select a page that is among the least recently reference."

> **Note:** Write Policy
>
> The write strategy for virtual memory systems is always **write-back**. We probably sound like a broken {del}`disk` record at this point, but just once more for good measure: disk accesses are _expensive_. Write-through policies, which access disk on every write, are infeasible.
>

### Page Table Details

In this section, we expand on the brief description of the page table from an [earlier section](/courses/cs61c/learn/lec36#learning-outcomes-1) on address translation:

> **Note:** Page Tables, in Brief
>
> A page table keeps tracks of the VPN-to-PPN mappings for a given process. There is one page table per process.
>
> * Each entry in a page table corresponds to a virtual page number (VPN) for this process.
> * If a page is in memory, the entry is valid and has the corresponding physical page number. Otherwise, it may have garbage, and accessing this entry should trigger a page fault.
>
> In this course, the number of entries in a process's page table is equivalent to the total number of virtual pages for the process.[^hierarchical-pt]
>
> [^hierarchical-pt]: We assume a single-level page table hierarchy in this course. In practice, multi-level (hierarchical) page tables are used to reduce the size of the page table. Read more in the [extra section](#hierarchical-page-tables).

Consider the page table layout in fig-page-table. The page table is effectively "one giant array" with **one entry per virtual page number**. A **valid** entry means that the page is in memory, and each valid entry has a physical page number that can be used to construct a physical address on memory access. Each entry also has status bits, which we discuss below.

![](/learn/cs61c/assets/vm-page-table.webp)

*Each process has a page table.*

> **Note:** Page Table Sizes
>
> In this course, the number of entries in a process's page table is equivalent to the total number of virtual pages for the process.
>

> **Tip**: Quick Check
>
> **True or False?** A page table is a type of cache.


> **Note:** Show Answer
>
> **False**. A page table is a lookup table, **not** a cache.
>
> Recall from an [earlier section](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-memory-hierarchy) that caches contain **copies of a subset of data** from a lower layer of the memory hierarchy. A page table does not satisfy this definition for multiple reasons.
>
> * An entry in the page table contains an **address** translation; it does **not** contain (program) data.
> * There is one entry in the page table for every single virtual page number. The page table is the set of possible translations itself; it is not a strict subset.
>

> **Tip:** Quick Check
>
> Suppose that a process has a 32-bit address space. If pages are 16 KiB in size, and page table entries are 4 B (i.e., to store a physical page number and status bits):
>
> 1. What is the total size of the page table?
> 1. If the L1 cache is 128 KiB, can the page table fit in the cache?
>

> **Note:** Show Answer
>
> 1. If pages are 16 KiB = $2^{4}2^{10}$ B in size, then the virtual page number and page offset occupy the upper 18 bits and lower 14 bits, respectively, of the virtual address.
>
>     Our assumption in this course is that there is one page table entry for each and every virtual page number. The total page table size is then $2^{18} \cdot 4 B$ = $2^{20}$ B = 1 MiB.
>
> 1. The page table is too big, so it cannot fit in the cache. The page table must be stored in memory!

> **Note:** Page Table Sizes, in Practice
>
> The size of a page table can be quite costly. In our previous example, a 1 MiB page table would occupy 64 pages of size 16 KiB—even if the process is just starting out and no data pages have been loaded!
>
> In practice, **multi-level (hierarchical) page tables** are used to reduce the size of the page table. Read more in the [extra section](#hierarchical-page-tables).

### Implementing Protection with Virtual Memory

Each running process has a dedicated page table. In fig-page-table-process-share, there are three processes that are currently running (either currently running on the processor, or waiting to be run and completed). Each process has a separate page table, and each valid page table entry maps a virtual page from the process to a physical page in memory.

![](/learn/cs61c/assets/vm-page-table-process-share.webp)

*Three processes each have a page table, where valid entries in the page table map to different pages in physical memory. Processes can share physical pages using a [write protection](#write-protection-bit) mechanism.*

Remember that a key motivation for virtual memory is to allow **safe** sharing of a single main memory by multiple processes. We highlight key mechanisms of memory protection:[^wiki]

1. The flexible placement policy of virtual memory systems means that physical pages allocated to a process do not have to be allocated in order on memory. The mapping is intentionally determined by the "memory manager" (i.e., [OS](/courses/cs61c/learn/lec36#learning-outcomes-2)), which organizes page tables so that all virtual pages that should _not_ be shared between processes are mapped to disjoint physical pages.
1. We also see in fig-page-table-process-share that some processes can share physical pages. The [write protection bit](#write-protection-bit) (write access bit) in page table entries can enable limited sharing of data between two processes.
1. Portions of physical memory can be marked as _protected_ address space, accessible only by the supervisor mode of the [OS](/courses/cs61c/learn/lec36#learning-outcomes-2). Page tables are placed in this protected address space to ensure that user processes cannot modify any page tables (including its own).

[^wiki]: Read more about memory protection on [Wikipedia](https://en.wikipedia.org/wiki/Memory_protection).

> **Note:** There is one page table per process
>
> Multiple page tables can be stored in memory (in protected address space), but only one process can run on a core at any given time. To determine the current page table, the CPU has a special register called the **page table base register**[^rv-sptbr-satp] that stores the starting physical address of the current process's page table.
>
> [^rv-sptbr-satp]: In earlier versions of RISC-V, the page table base register was called the SPTBR ("S" for "Supervisor"). V1.10 updates the name to SATP (Supervisor Address Translation and Protection). See [Volume II: RISC-V Privileged ISA Specification](https://docs.riscv.org/reference/isa/priv/priv-preface.html).
>

### Status Bits

Page table status bits (1) implement various choices in virtual memory design, and (2) provide process isolation.

#### Valid Bit

Page table entries track a **valid bit** to indicate if the page is in memory (DRAM) or only on disk. On each memory access, first check if page table entry is valid.

* If the valid bit is **set** (on), then the page is in memory. The entry's physical page number can be read and used in address translation.
* If the valid bit is **not set** (off), then the page is on disk. A [page fault exception](/courses/cs61c/learn/lec36#learning-outcomes-2) is triggered. After some time, the page is copied from disk into memory. Because the page is now in physical memory, the corresponding page table entry (for the page's virtual page number) is updated with the physical page number and valid bit set.

#### Dirty Bit

Virtual systems implement a write-back policy, and most do so by tracking a dirty bit. When a page is replaced, check the dirty bit in its page table entry.

* If the dirty bit is **set**, write the outgoing page back to disk.
* If the dirty bit is **not set**, do not perform a disk write.

In a [demand paging](/courses/cs61c/learn/lec36#demand-paging) system, newly created page tables have all valid bits unset (off).

#### Write Protection Bit

Address translation is a feature that allows multiple programs to easily share memory, e.g., if they have the same `<stdlib.h>` library code. To do so, direct two processes to the same physical page by setting the corresponding entry in each page table.

An example is shown in fig-page-table-process-share. The first entry in the orange page table and the last entry in the green page table share entries. In this way, the two processes can have different virtual page numbers for the same physical page in memory.

The **write protection bit**, also known as **write access bit**, can protect a page from being written. This enables processes to share information in a limited way. From P&H 5.7: "To allow another process, say, P1, to read a page owned by process P2, P2 would ask the OS to create a page table entry for a virtual page in P1's address space that points to the same physical page that P2 wants to share. The OS could use the write protection bit to prevent P1 from writing the data, if that was P2's wish." Common write-protection applications are library code, system data, etc.

If a process violates the write protection policy by attempting to write to a protected page, an OS exception is triggered. Read more about the "memory manager" in [this section](/courses/cs61c/learn/lec36#learning-outcomes-2).

### Hierarchical Page Tables

> **Note:** This content is not tested
>
> Watch the lecture video below. See CS 152 and CS 162 for more details, or these [Cornell CS4410 Summer 2017 lecture notes](https://www.cs.cornell.edu/courses/cs4410/2017su/):
>
> * [Hierarchical page tables](https://www.cs.cornell.edu/courses/cs4410/2017su/lectures/lec11-pagetable.html), where we page the page table
> * [Inverted page tables](https://www.cs.cornell.edu/courses/cs4410/2017su/lectures/lec12-ipt.html). The name is a bit of a misnomer, but each entry corresponds to a physical page location (and thereby the size of the inverted page table is the total possible number of physical pages in memory). Hash the virtual page number and process ID to determine the possible set of physical pages.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 30.1 - Virtual Memory II: Hierarchical Page Tables"<https://www.youtube.com/embed/GProRp1gjj0>

>

## The Translation Lookaside Buffer

### Learning Outcomes

* Identify the two accesses to memory hierarchy systems in virtual memory systems: address translation and data access.
* Describe the TLB and its use. List reasonable parameters for the TLB.
* Define a page table walk.
* Compare address translation performance with the TLB.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 30.2 - Virtual Memory II: Translation Lookaside Buffers (TLB)"<https://www.youtube.com/embed/FAonDF1VgUQ>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 30.3 - Virtual Memory II: TLBs in Datapath" <https://www.youtube.com/embed/eVIsejli9hU>

>

Consider the [address translation](/courses/cs61c/learn/lec36#learning-outcomes-1) discussed in an [earlier section](/courses/cs61c/learn/lec36#learning-outcomes-1). If we have a 1-MiB page table and a 128-KiB L1 cache, the page table must be stored in memory, not in the cache.

> **Note:** Accessing the memory hierarchy
>
> With virtual memory, a single load (or store) instruction requires **two accesses** to the memory hierarchy:
>
> 1. **Address translation**. Translate the virtual address to a physical address by looking up the corresponding physical page number.
>
> 1. **Data access**: Read (or write) the physical page in main memory.
>
> **Designing for performance**: A good design of a virtual memory system should be fast (~1 clock cycle) and space efficient. Every instruction/data access needs address translation.
>

### Page Table Walks

At present, we must perform a **page table walk**, meaning we must access the page table to get the physical page number for address translation.[^page-table-walk] Remember that the current process's page table is located in main memory. Because page tables are located in memory (fig-page-table-process-access), then we must access main memory **twice**. This takes several hundred cycles!

[^page-table-walk]: The "walk" terminology makes more sense with hierarchical page tables, where multiple levels of page tables are accessed on each address translation. Hierarchical page tables are out of scope for this course.

![](/learn/cs61c/assets/vm-page-table-process-access.webp)

*In address translation, there can be two access to memory on every load or store instruction.*

To minimize performance penalty, we have two options for speed-up that leverage the **cache**:

1. **Address translation**: Use a cache for frequently or recently used page table entries.
1. **Data access**: Copy blocks from main memory to the cache.

To address the latter, see our unit on [caches](/courses/cs61c/learn/lec27#learning-outcomes) and our [next section](#learning-outcomes-2). To address the former, in this section we introduce the **translation lookaside buffer**.

### The Translation Lookaside Buffer

The **translation lookaside buffer** (TLB), or **translation buffer**,  caches address translations, i.e., VPN-PPN mappings. It is usually separate hardware from memory caches and (like memory caches) is stored close to the CPU.

As shown in fig-tlb-page-table, the TLB stores a subset of address translations for the current process's page table. The TLB leverages locality and stores recently accessed translations.

![](/learn/cs61c/assets/vm-tlb-page-table.webp)

*The Translation Lookaside Buffer (TLB) stores a subset of address translations.*

> **Tip**: Quick Check
>
> **True or False?** The TLB is a type of cache.
>

> **Note:** Show Explanation
>
> **True**. The TLB is (conceptually) a cache because it stores a **subset** of information located in a lower level of the memory hierarchy. Here, the information a TLB stores is a subset of VPN-PPN translations in the page table (unlike memory caches, which store a subset of data in main memory).
>

The **TLB Reach** is the number of virtual addresses can get immediately translated by the TLB. In other words, it is the size of the largest possible (disjoint) virtual address space that can be determined by the given entries in the TLB:

$$
\text{TLB reach} = \text{\# TLB entries} \times \text{Page size}
$$

If the TLB "hits," then no page table walk occurs, meaning we avoid accessing memory on address translation. Common TLB design:

* 32-128 entries
* [Fully associative](/courses/cs61c/learn/lec27#placement-policy), [^tlb-tio] which increases TLB reach by minimizing conflicting entries.
* FIFO or random replacement policy

[^tlb-tio]: In this course, we will assume that the TLB is fully associative. However, in practice, some TLB designs are set associative. In these cases, a Virtual Page Number is split into a TLB tag and a TLB index: the latter is used to determine the index of set; the former is used to determine a matching way within the set. This low-associativity TLB design can support other optimizations in address translation; see P&H _Computer Architecture_ and later courses for details.

> **Note:** One TLB per core
>
> There is just one TLB per core ("the" TLB), but there is one page table per process. Recall that multiple processes can run concurrently via OS [context switches](/courses/cs61c/learn/lec32#the-os-thread-context-switch). How can the TLB be efficiently used by different processes?
>
> **Simple**: When the OS performs a context switch to run a different process, the OS flushes all of the TLB by invalidating its entries. This approach keeps the TLB hardware simple. However, after a context switch, the currently running process will need to repopulate the TLB, which will incur misses due to address translation.
>
> **More complicated**: The TLB could also keep track of the process ID (PID) corresponding to each TLB entry. During address translation, both the process ID and the virtual page number must be checked against the corresponding values in a TLB entry. This complicates hardware. However, fewer TLB misses may be incurred on a process context switch, since the TLB no longer flushed.

### Address Translation with the TLB

We have now introduced one type of "cache" into our virtual memory system: the TLB. This efficiency speeds up address translation, which is the first of the two accesses to the memory hierarchy.

Let us focus on the performance of the address translation by considering the toy scenario in fig-tlb-case0-setup. Note that there is **no memory cache**, i.e., all data accesses must go to memory.

![](/learn/cs61c/assets/vm-tlb-case0-setup.webp)

*Memory hierarchy layout for this scenario. The page tables and a subset of pages for both processes (firefox and intellij) are stored in memory. Other pages are on disk. There is a TLB. There is no memory cache.*

Firefox, the currently active process, requests data @ address `0x00004ABC`:

* The virtual page number (VPN) associated with this virtual address is `4`.
* The physical page number (PPN) is `0x8C121D`.
* The physical address of the data is `0x8C121DABC` on the page with base address `0x8C121D000`.
* The data is orange (assume orange fits in, say, a memory word).

Let us compare three cases for translating the requested virtual address.[^tlb-case0] Toggle the tabs.

[^tlb-case0]: The TLB in our scenario keeps track of the PID corresponding to each TLB entry. In fig-tlb-case1-tlb-hit and related figures, the grayed out entry has the PID of intellij; other entries all have the PID of firefox (the currently running process).

**[Case 1: TLB Hit]**

1. The requested VPN is in the TLB (e.g., it was recently accessed), so we retrieve the PPN from the TLB entry and translate the resulting physical address.

Address translation accesses just the TLB and is close to instant, [on the order](/courses/cs61c/learn/lec09#registers) of a clock cycle.

![](/learn/cs61c/assets/vm-tlb-case1-tlb-hit.webp)

*Case 1 is the best-case scenario: A TLB hit. Because the corresponding physical page is available in the TLB, no memory access is needed for address translation.*

**[Case 2: TLB Miss, Page in Memory]**

1. The requested VPN is not in the TLB, so we perform a **page table walk** to access the current process's page table.
1. The page table entry for VPN 4 is accessed; it is valid, so we retrieve the PPN from the page table entry and translate the resulting physical address.
1. Before moving to the data access step, update the TLB. The page table entry for VPN 4 is inserted into the TLB (replacing an older entry) and marked with the current process PID.

Address translation accesses the TLB and memory and therefore takes [on the order](/courses/cs61c/learn/lec09#registers) of a hundred clock cycles.

![](/learn/cs61c/assets/vm-tlb-case2-tlb-miss.webp)

*Case 2 is a slightly worse scenario: A TLB miss. However, because the physical page is in memory, the page table entry is valid. Access to main memory is needed for address translation.*

![](/learn/cs61c/assets/vm-tlb-case2-pt-walk.webp)

*Case 2: Before moving to the data access step, update the TLB with the most recent translation (this one).*

**[Case 3: Page Fault]**

1. The requested VPN is not in the TLB, so we perform a **page table walk** to access the current process's page table.
1. The page table entry for VPN 4 is accessed; it is **not valid**. Trigger a **page fault exception**.
1. The OS intervenes and requests the page from disk. It also performs a context switch to another process while this process waits.
1. The page is loaded from disk into a physical page in memory. The page table entry for VPN 4 is updated with the PPN of the newly updated physical page, and mark the entry valid.
1. The page table entry for VPN 4 is accessed; it is valid, so we retrieve the PPN from the page table entry and translate the resulting physical address.
1. Before moving to the data access step, update the TLB. The page table entry for VPN 4 is inserted into the TLB (replacing an older entry) and marked with the current process PID.[^detail]

[^detail]: Imagine that during the context switch, the other process does not update any pages in the TLB. This is unlikely, but our toy scenario is contrived for simplicity.

Address translation accesses the TLB, memory, and disk and therefore takes [on the order](/courses/cs61c/learn/lec09#registers) of a thousand clock cycles.

![](/learn/cs61c/assets/vm-tlb-case3-page-fault.webp)

*Case 3 is the worst-case scenario: A page fault. The physical page is not in memory, the page table walk does not yield a valid page table entry, and disk access is needed for address translation.*

![](/learn/cs61c/assets/vm-tlb-case3-update.webp)

*Case 3: When the disk is copied in from memory, the corresponding page table entry will be updated with the translation. Before moving to the data access step, update the TLB with the most recent translation (this one).*

| Case | Performance | TLB | Page Table (in Memory) | Disk |
| :-- | :--- | :--- | :--- | :--- |
| 1 | Best (~1 cycle, TLB) | Hit ✅ | Not visited | Not visited |
| 2 | Worse (~100 cycles, memory) | Miss ❌ | Hit (Page Table Entry Valid) ✅ | Not visited |
| 3 | Worst (~1000 cycles, disk) | Miss ❌ | Miss (Page Fault) ❌ | Visited ✅ |

> **Tip:** Quick Check
>
> **True or False**: On a TLB "hit", the data is definitely in main memory.
>

> **Note:** Show Answer
>
> **True**. Remember: The TLB caches recent page table entries. If the entry is valid in the TLB, it **must also** be valid in the page table, and the data must therefore be in memory.
>

Finally, let's put it all together by including memory caches to speed up data access. Let's go!

## Putting It All Together

### Learning Outcomes

* Compare and contrast the terminology of caches and virtual memory.
* Trace the steps of memory hierarchy access when we assume physically indexed, physically tagged caches.
* Use AMAT to motivate why designing systems for extremely low page fault rate is so performance-critical.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 30.4 - Virtual Memory II: VM Performance"<https://www.youtube.com/embed/TO_oTALe3KM>

>

We are finally, _finally_ ready to consider access to the full memory hierarchy. How does this memory hierarchy improve performance?

![](/learn/cs61c/assets/vm-memory-hierarchy-full.webp)

*The full memory hierarchy. Now, we consider access to memory caches, main memory (primary storage), and disk (secondary storage).*

### Virtual Memory and Caches

Virtual memory and caches are tricky to work with together because they do not use the same terminology, nor are they implemented similarly. Virtual memory was a historic concept created out of the limitations of tiny memory; the concept came before caches, which were built to make performance fast. Nevertheless, they are both layers in the memory hierarchy.

To compare virtual memory to caches, let us consider a horizontal view of the memory hierarchy shown in fig-memory-hierarchy-horizontal.

![](/learn/cs61c/assets/vm-memory-hierarchy-horizontal.webp)

*Layers of the hierarchy on the left are closer to the CPU and access is faster; as we move right, modules get further from the CPU and access is much slower.*

**Terminology: Memory units**. Blocks, pages, words, bytes are all units in the memory hierarchy.  In fig-memory-hierarchy-horizontal above:

* **Caches** copy _blocks_ (or lines) from main memory. On [modern systems](/courses/cs61c/learn/lec27#key-cache-terminology), blocks are 64B or 128B.
* **Memory** is organized into _pages_. These pages are copied from disk. On [modern](/courses/cs61c/learn/lec36#paged-memory) [systems](/courses/cs61c/learn/lec36#paged-memory), pages are 4-16 KiB.

**Copies of data**. Remember what we learned when we first explored other layers of the memory hierarchy in a [previous section](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-memory-hierarchy-copy):

> Here the official notes embed content from another section (#sec-memory-hierarchy-copy); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/vm/>

* **Caches** are a quick-access copy of data in main memory.
* **Main memory** is a "quick"-access copy of data on disk.
* In fig-memory-hierarchy-copy, 

![](/learn/cs61c/assets/vm-memory-hierarchy-copy.webp)

*The 🙂 data in the L1 cache is also available in a block of the L2 cache, on a physical page of main memory, and on a disk page.*

Recall from an [earlier section](#learning-outcomes), page tables **do not have data**; they help translate addresses and facilitate [demand paging](/courses/cs61c/learn/lec36#demand-paging). 

![](/learn/cs61c/assets/vm-memory-hierarchy-pt.webp)

*With demand paging, pages on disk are loaded into memory only when needed by the process. The location of each page is tracked by status bits the page table—here, the valid bit in each page table entry, combined with the physical page number (if the valid bit is set).*

The full comparison of these two parts of the memory hierarchy is in tab-vm-vs-caches.

| Feature | Caches | Virtual Memory |
| :--- | :--- | :--- |
| **In memory hierarchy** | Caches ↔ Memory | Memory ↔ Disk |
| **Memory unit** | Line or Block (~64 bytes) | Page (~4096 bytes) |
| **Miss** | Cache Miss | Page Fault |
| **Associativity** | Direct-mapped, N-way set associative, fully associative | "Fully associative" (location determined by OS) |
| **Replacement policy** | Least-recently-used (LRU) or random | LRU (most common), FIFO, or random |
| **Write policy** | Write-through or write-back | Write-back |

tab-vm-vs-caches above does not include terminology for the TLB, which is our cache for address translations. To differentiate misses in the TLB from those in memory caches, we use the terminology: TLB hit, TLB miss.

### Physically Indexed, Physically Tagged Caches

We would love to put everything together: memory caches, TLB, page tables, disks—you name it! But what order do we put things in? Consider the following questions as you look at fig-pipt-cloud:

* Can a cache hold the requested data if the corresponding page is not in main memory?
* When should we translate virtual addresses?
* On a memory reference, what should we access first?

![](/learn/cs61c/assets/vm-pipt-cloud.webp)

*Putting it all together: what is the order in which we access things? This scenario assumes one layer of caches.*

Other more complicated designs exist, but in this class we assume **physically indexed, physically tagged (PIPT) caches**. In fig-pipt, the fully associative TLB uses the virtual page number to construct its tag, [^tlb-tio]. By contrast, the memory cache uses the physical address to construct its tag and index, and the cache is indexed via this physical index. Note that page offset and block offsets are different sizes, because blocks are smaller than pages.

[^tlb-tio]: In low-associativity TLBs, the virtual page number is split into the TLB tag and the TLB index; then, the TLB is indexed by this "virtual index."

![](/learn/cs61c/assets/vm-pipt.webp)

*Physically indexed, physically tagged caches.*

A PIPT cache design determines the order of access as shown in fig-pipt-full:

1. **Address translation**: First translate virtual address to physical address.
2. **Data access**: Use the physical address to access the data in the memory hierarchy.

![](/learn/cs61c/assets/vm-pipt-full.webp)

*With PIPT caches, address translation happens first. This memory scenario assumes one layer of caches.*

> **Note:** Explanation of fig-pipt-full:
>
> A process requests a data at a given virtual address (VA).
>
> **Address translation**: Translate the virtual address to the physical address.
>
> 1. Access the **translation lookaside buffer** (done by the memory manager) to see if the corresponding virtual page number was recently translated.
>     * On a TLB hit: (See next step.)
>     * On a TLB miss:
>       * Do a **page table walk** to access the page table in memory.
>       * If there is a **page fault** because the corresponding page table entry is invalid, load the page from disk.
>       * At some point, write the correct address translation from this page table entry to the TLB.
> 1. Construct the physical address using the physical page number from the corresponding TLB entry.
>
> **Data access**: Access data at the physical address in the memory hierarchy and return to the process.
>
> 1. Access the **cache** to see if the data with this physical address is a block in the cache. For set-associative and direct-mapped caches, split the physical address into a physical tag, physical index, and block offset.[^pipt]
>     * On a cache hit: (See next step.)
>     * On a cache miss: Go to memory. See the footnote for multi-level caches.[^multi-level]
> 1. Access **memory** to copy the block into the cache.
> 1. Return the requested data to the process.
>
> [^pipt]: Often, the physical index and tag comprise the physical page number.
>
> [^multi-level]: If there are multiple levels of caches, treat them all as part of the "Cache" block in fig-pipt-full and assume they are all physically indexed, physically tagged. If there is a miss in a higher-level cache, go to a lower level of cache. If the lowest-level cache misses, then go to memory and get a block for the lowest-level cache, then copy the block to the second-lowest-level cache, etc.
>

### Revisiting AMAT: Impact of Paging

> **Note:** Review AMAT
>
> Review our section on [Average Memory Access Time](/courses/cs61c/learn/lec26#average-memory-access-time).
>

At a high-level, see tab-amat-cache-vm.

| Feature | Cache | Virtual Memory |
| :-- | :-- | :-- |
| Unit | Block (32-64 B) | Page (4-16 KiB) |
| Miss rate | 1% to 20% | 0.001% |
| Hit time | ≈ 1 cycle | ≈ 100 cycles |
| Miss penalty | ≈ 100 cycles | ≈ 5M cycles |

Let's compute AMAT for a specific example. Suppose we have the following parameters (with no TLB):

* L1 cache: Hit time 1 cycle, hit rate 95%
* L2 cache: Hit time 10 cycles, hit rate 60% (of L1 misses)
* DRAM: Hit time 200 cycles, with some hit rate
* Disk: 20,000,000 clock cycles.

Note that for a 2 GHz clock, 200 cycles is 100 ns, and 20,000,000 cycles is 10 ms.

Suppose we only have DRAM and never access disk. Average memory access time in this case is $AMAT_{no}$ below:

$$
\begin{aligned}
AMAT_{no} &= 1 + 0.05 \times (\text{L1 miss penalty}) \\
&= 1 + 0.05 \times (10 + 0.40 \times (\text{L2 miss penalty})) \\
&= 1 + 0.05 \times 10 + 0.05 \times 0.40 \times 200 \\
&= 5.5 \text{ clock cycles}
\end{aligned}
$$

With paging, i.e., disk access, define a rate $R$ that is our "hit rate" to memory. Equivalently, $1-R$ is our probability of a page fault. AMAT becomes:

$$
\begin{aligned}
AMAT &= 1 + 0.05 \times 10 + 0.05 \times 0.40 \times (200 + (1 - R) \times 20,000,000) \\
&= AMAT_{no} + (0.05 \times 0.40 \times (1 - R) \times 20,000,000)
\end{aligned}
$$

The second factor is a performance cost proportional to the performance of our demand paging system. We mentioned above in tab-amat-cache-vm that a miss rate for VM is 0.001%. This is our page fault rate, $1 - R$. $1 - R$ = 0.001% = 0.00001 seems like a tiny rate, but we can see quickly how AMAT explodes with higher rates:

* $R = 99.9999\%$:
  $$ AMAT = 5.5+(0.02 \times (.000001) \times 20,000,000)
  = 5.9 \text{ cycles}$$
* $R = 99.9\%$:
  $$ AMAT = 5.5+(0.02 \times (.001) \times 20,000,000)
  = 405.5 \text{ cycles}$$
* $R = 99\%$:
  $$ AMAT = 5.5+(0.02 \times (.01) \times 20,000,000)
  = 4005.5 \text{ cycles}$$

The last of these is about 680 times slower than the first of these. That's really, really, REALLY slow...!

Given this analysis, we hope we have convinced you how **costly** page faults are, and why switching to software with the OS to determine page placement and replacement in memory is well worth it.

That wraps up virtual memory and our exploration of the memory hierarchy! Congratulations!!!

## Summary

### And in Conclusion$\dots$

### Textbook Readings

P&H 4.6, 4.7, 4.8

### Additional References