> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Virtual Memory and Pages

### Learning Outcomes

* Explain the two motivations for virtual memory.
* Define virtual memory terminology: virtual address space, physical address space, virtual page number, physical page number, page offset.
* Describe the two key features of virtual memory: address translation and paged memory.
* Explain why protection between processes is needed to allow safe sharing of memory across processes.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 29.1 - Virtual Memory I: Virtual Memory Concepts" <https://www.youtube.com/embed/GxVWKgQsNBU>

>

> **Note**: 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 29.4 - Virtual Memory I: Paged Memory" <https://www.youtube.com/embed/0VQu0e8A8e4>

>

> **Note:** Review the memory hierarchy
>
> We have defined the memory hierarchy across two sections so far:
>
> * [Registers and Memory](/courses/cs61c/learn/lec09#memory-hierarchy): Assumes the CPU (with registers) accesses memory (primary storage) directly.
> * [Memory Hierarchy, Revisited](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-memory-hierarchy): Inserts caches into the hierarchy, between the CPU and memory.
>

In earlier sections, we have seen that caches provide fast access to recently-used portions of a program code and data. The main memory can similarly act as a "cache" for secondary storage, or lower layers of the memory hierarchy like disk (nowadays, SSD). This concept is **virtual memory**: a means of giving each process[^process] the _illusion_ of access to a full memory address space that it has completely for itself.

[^process]: A process is a currently running program.

There are two core components of virtual memory discussed in this unit. We will define the terminology as we go.

* **Translation** between **virtual addresses** and **physical addresses**.
* **Pages** as a memory unit in both virtual and physical address spaces.

### Motivations

There are two major motivations for virtual memory, which was conceived in the 1950s ([Wikipedia](https://en.wikipedia.org/wiki/Virtual_memory)). Historically, Motivation 1 below was more important. Memory has since become relatively cheap, and Motivation 2 is much more relevant today. Toggle between the tabs below.

**[Motivation 1: Limited Memory]**

Virtual memory removes programming burdens of a small, limited amount of main memory. Without virtual memory, we run into situations like fig-physical-mem-too-small.

![](/learn/cs61c/assets/vm-physical-mem-too-small.webp)

*What happens if physical memory is too small?*

In fig-physical-mem-too-small, main memory is 1 GiB = $2^{30}$ bytes, which is smaller than an RV32I's program address space (a 32-bit architecture, meaning $2^{32}$ bytes = 4 GiB of addressable memory). We consider a scenario where we map each of the  lower $2^{30}$ bytes of the address space onto the available $2^{30}$ bytes of physical RAM. However, accesses to higher parts of the address space (addresses above `0x0FFFFFFF`) would crash because they refer to locations that don't exist.

**[Motivation 2: Sharing Memory]**

Virtual memory allows for efficient and safe sharing of memory among several programs. Without virtual memory, we run into situations like fig-two-programs-same-mem.

![Diagram of two separate programs, Program 1 and Program 2, each issuing a memory access to the same address 0x400 in a single shared physical memory, illustrating the risk of one program's data overwriting the other's without virtual memory protection.](/learn/cs61c/assets/vm-two-programs-same-mem.webp)

*How do two programs share the same memory? 

<!-- TODO make these diagrams better. kind of light coloring-->

*

If Program 1 stores your bank account balance @ address `0x400`, and Program 2 stores your video game score @ address `0x400`, we may optimistically hope that getting a high score of 10000 will suddenly overwrite your account balance. Virtual memory provides **protection and isolation** between processes, so that both programs can read and write to overlapping addresses without impacting each other. While getting rich quick sounds awesome, if all processes could access data at shared addresses, they could corrupt other processes and cause crashes.

### Translation: Virtual Addresses and Physical Addresses

This section defines important terminology for virtual memory.

> **Note:** Assume no caches for now
>
> Virtual memory is much easier to understand if we assume there are no caches in the memory hierarchy. This means there are at most two copies of data in the memory hierarchy: in **main memory** (primary storage) and on **disk** (secondary storage). We will reintroduce caches in a [later section](/courses/cs61c/learn/lec37#learning-outcomes-1).
>

![Simplified memory hierarchy diagram showing the CPU connected directly to main memory and disk, with no cache layer drawn in between, to simplify the initial discussion of virtual memory.](/learn/cs61c/assets/vm-ignore-caches-in-hierarchy.webp)

*For now, assume we have no caches between the CPU and memory.*

>

In a [previous section](/courses/cs61c/learn/lec06#words-endianness), we have defined the **address space** as the hypothetical range of addressable memory locations on a particular machine. Now, we update this definition to differentiate between **virtual addresses** and **physical addresses**.

* A **virtual address space** is the address space that a program uses for their memory access instructions (loads, stores, and instruction-fetching). It is the set of addresses that a user program knows about.
* The **physical address space** is the set of addresses that map to actual physical locations in main memory.
* We will call main memory **physical memory** to differentiate it from virtual memory.

Virtual memory means that when run, 32-bit programs will all use the same 4GiB address space (addresses `0x00000000` to `0xFFFFFFFF`), as shown in fig-illusion-of-virtual-address-space. This means that virtual addresses used by separate processes may conflict and overlap (i.e., three separate processes may try to write to the virtual address `0x50000000`).

![Diagram of several separate 32-bit processes, each drawn with its own identical 0x00000000-to-0xFFFFFFFF virtual address space, illustrating that overlapping virtual addresses used by different processes are an illusion resolved by address translation.](/learn/cs61c/assets/vm-illusion-of-virtual-address-space.webp)

*Each 32-bit process uses **virtual addresses** to address a 32-bit **virtual address space**.*

**Address translation** supports protection between processes (Motivation 2). When a process provides a virtual address, a "memory manager"[^memory-manager] translates it into a **physical address**, which can then be used to access the data at a physical location in main memory. In this way, the virtual address `0x50000000` for three separate processes will map to three separate locations in physical memory.

[^memory-manager]: The "memory manager" cloud shown in fig-translate-to-physical-address is implemented with a combination of hardware (memory controller) and software (operating system). We discuss this more in the [next section](#learning-outcomes-2).

Address translation is the key to mapping virtual address spaces from different processes to the singular physical address space provided by physical memory, as shown in fig-translate-to-physical-address.

![](/learn/cs61c/assets/vm-translate-to-physical-address.webp)

***Physical addresses** are used for the **physical address space** available on memory. For a processor to access a location in memory, a memory manager[^memory-manager] translates virtual addresses to physical addresses.*

### Paged Memory

To run programs larger than main memory (Motivation 1), most of the data needed for a program must live somewhere other than main memory. The address space needed to run a program is therefore stored across two layers of the memory hierarchy: **main memory** and **disk**.

Recall Jim Gray's space-time analogy of [locality](/courses/cs61c/learn/lec09#registers). Accessing disk is four orders of magnitude slower than accessing memory (1 ms vs. 100 ns). Any reasonable virtual memory implementation should use main memory to store temporally or spatially local data, then fetch from disk as frequently as possible. Furthermore, when disk access is needed, a sizeable chunk of data is transferred in order to reduce repeated expensive disk accesses.

The concept of **paged memory** dominates. A disk access loads an entire page into memory. The _size_ of a page should be large enough to amortize high access time (i.e., much larger than the ~128 B cache blocks and 4-8 B words). A typical page size ranges from 4-16 KiB.

There is one page size per system; this page size is used to break up both physical memory and virtual memory into pages.

![](/learn/cs61c/assets/vm-paged-memory.webp)

*The virtual address space is broken up into pages. Each virtual page has a **virtual** page number, indexed from low to high.*

The course hive machines have 4 KiB pages, a 48-bit virtual address space,[^why-48-bit] and a 39-bit physical address space.[^why-39-bit]

```bash

$ cat /proc/cpuinfo
processor	: 0
...
address sizes	: 39 bits physical, 48 bits virtual

$ getconf PAGESIZE
4096
```

On the Apple M4 Chip:

```bash
$ sysctl -a | grep virtual    
machdep.virtual_address_size: 47

$ getconf PAGESIZE
16384
```

[^why-39-bit]: Why 39 bits physical? Based on the [Intel specifications](https://www.intel.com/content/www/us/en/products/sku/129948/intel-core-i78700t-processor-12m-cache-up-to-4-00-ghz/specifications.html), course hive machines have 128 GiB of memory, which should mean 34-bit-wide physical addresses. In practice, the physical address space does not always exactly map to the amount of physical memory because of the memory controller. Read more on [Super User](https://superuser.com/questions/944080/why-does-my-cpu-only-support-32gb-ram-when-it-has-39-address-bits).

[^why-48-bit]: Why 48 bits virtual? The course hive machines are Intel x86-64, which should mean 64-bit-wide virtual addresses. Put simply 64-bit is huge, and 48-bit is good enough (address space of 256 TiB). When 64-bit pointers are used, the CPU just reads the lower 48 bits. Read more on [StackOverflow](https://stackoverflow.com/questions/6716946/why-do-x86-64-systems-have-only-a-48-bit-virtual-address-space).

Memory translation maps a Virtual Page Number (VPN) to a Physical Page Number (PPN). fig-vpn-to-ppn illustrates the translation of 32-bit virtual addresses to 48-bit physical addresses, where the page size is 4 KiB ($= 2^{12}$ B).

![](/learn/cs61c/assets/vm-vpn-to-ppn.webp)

*Each VPN maps to a PPN. Virtual pages and physical pages are the same size, so the page offset is the same.*

* A virtual address is decomposed into a **virtual page number (VPN)** and a **page offset**. For a 32-bit virtual address with 4 KiB pages, the VPN is the upper 20 bits and the page offset is the lower 12 bits.
* A physical address is decomposed into a **physical page number (PPN)** and a **page offset**. For a 48-bit physical address with 4 KiB pages, the PPN is the upper 28 bits and the page offset is the lower 12 bits.
* As shown in fig-vpn-to-ppn, the address translation mechanism of virtual memory works regardless of whether physical memory is smaller _or_ larger than the virtual address space capacity.

> **Tip:** Quick Check
>
> Assume a 32-bit machine with 8GiB of RAM and 16KiB pages.
> How many bits would there be for each of the following?
>
> 1. Page offset
> 1. Virtual page number (VPN)
> 1. Physical page number (PPN)
>

> **Note:** Show Answer
>
> 1. Page offset: = $\log_2$(16 KiB) = $\log_2(2^4 \times 2^{10})$ = 14 bits
>
> 1. VPN = 32 - 14 = 18 bits
>
> 1. PPN = $\log_2$(8 GiB) - 14 = $\log_2(2^3 \times 2^{30}) - 14$ = 33 - 14 = 19 bits
>

> **Tip:** Quick Check
>
> Suppose we have a 32-bit virtual address space with 16 GiB DRAM and 4 KiB pages. True or False?
>
> 1. There are $2^{32}$ / $2^{12}$ = $2^{20}$ Virtual Page Numbers.
> 2. There are $2^{4} \times 2^{30} / 2^{12} = 2^{22}$ Physical Page Numbers.
> 3. Virtual addresses are 32-bits, where the bottom 12 bits are used to reference page offset.
> 4. Both the virtual page size and the physical page size are 4 KiB.

> **Note:** Show Answers
>
> 1. True
> 1. True
> 1. True
> 1. True

> **Note:** Pages are the memory unit of virtual memory
>
> On a given machine, virtual pages and physical pages are the **same size**. For a given virtual-physical address mapping, the virtual page number and physical page numbers may be different, but the virtual page offset and physical page offset are **identical**.
>

We discuss this virtual-to-physical address translation in the [next section](#learning-outcomes-1).

## Address Translation

### Learning Outcomes

* Use a pre-populated page table to translate virtual addresses into physical addresses.
* Define a page fault and identify when an address translation scenario triggers a page fault.

> **Note:** Accessing memory
>
> A "memory manager" (see [this section](#learning-outcomes-2)) retrieves data by translating virtual addresses to physical addresses as follows:
>
> 1. A process requests a memory access at a given virtual address (VA).
> 1. Translate the virtual address to the physical address:
>     * Extract virtual page number (VPN) from VA
>     * Access the **page table entry** corresponding to this VPN to look up the corresponding physical page number (PPN).
> 1. Construct the physical address (PA):
>     * If the corresponding page table entry is valid, obtain the PPN from the page table entry and construct the PA by concatenating the PPN and the page offset.
>     * If the corresponding page table entry is **not** valid, trigger a **page fault**. After the page is loaded from disk into memory, repeat this step.
> 1. Access memory at the physical address in memory and return to the process.
>
> The middle two steps are **address translation**. The last step is **data access**.
>

In this section we discuss:

* How to do address translation when the data requested is in memory, i.e., no page fault occurs.
* How to do address translation when the data requested is **not** in memory, i.e., a page fault occurs.

We leave the description of the system performs address translation to [this section](#learning-outcomes-2).

> Here the official notes embed content from another section (#block-page-table); it is not duplicated on this site—see the original course notes: <https://notes.cs61c.org/content/vm/>

We discuss the fine-grained details of page tables in [another section](/courses/cs61c/learn/lec37#learning-outcomes).

### Address Translation, Conceptually

#### Case I: Page Is In Memory

Consider a scenario where a process has a 32-bit virtual address space, and physical memory is 16 KiB and paged into four 4 KiB pages. There are four steps to address translation, as shown by fig-address-translation-i's animation. For now, conceptually, a page table entry is valid if it has a physical page number (PPN) and invalid if it is labeled "disk".

> 🎥 Official Lecture Video (YouTube): "Animation that steps through the enumerated text in this section about address translation . Access [original Google Slides](https://docs.google.com/presentation/d/1GtFuG_Oyo6V_ZrY37R5UM7arrzluN5nnuiUuSus-RLE/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vQOMr3azgvCiLNd6mZyisZqT4gs0-P6I7phPyt7o5KNOE3fJCqPJ-yiyyKixNPxbyMF0CjazcKaAxEH/pubembed?start=false&loop=false>

*Address Translation, Case I: The target page is in memory.*

> **Note:** Explanation for fig-address-translation-i
>
> 1. **Program requests a memory access at a virtual address (VA).** Here, load byte @ address `0xFFFF F004` to register `t0`. The value `0xFFFF F004` is a virtual address (VA).
> 2. **Translate the virtual address to physical address** (i.e., location in memory).
>     * Extract the virtual page number (VPN) from the VA. The lower 12 bits of each address are reserved for the page offset (4 KiB pages = $2^{12}$ B pages), so the VPN is the upper 20 bits of VA, or `0xFFFFF`.
> 3. **Construct the physical address (PA).** The entry associated with VPN `0xFFFFF` has a valid page table entry. Access the entry for the physical page number (PPN, `0x1`) and concatenate it with offset `0x004` to construct physical address `0x1004`.
> 4. **Access memory at the physical address in memory and return to the process.** Here, the byte @ address `0x1004` is read and returned to the process.

This case is predicated on our page table entry being valid. A valid page table entry means that the virtual page has a corresponding physical page number, and therefore the page is in memory. Next, let's explore when the page is _not_ in memory.

#### Case II: Page Fault

We continue our scenario with the same process. Now, suppose that the next memory access triggers a page fault, as shown in fig-address-translation-ii's animation.

> 🎥 Official Lecture Video (YouTube): "Animation that steps through the enumerated text in this section about address translation. Access [original Google Slides](https://docs.google.com/presentation/d/1F5Y4renut4fcXZh05XArHGSJY4t_0QqvAhba5kAW8No/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vTbLQECEMErmE2XPTIZjqwzMUdTYvmZWxYvMa1yvFqvBQ7ZG645I9nZdE2N8S8LLmkNUP16f2174XRQ/pubembed?start=false&loop=false>

*Address Translation, Case II: The target page is not in memory, triggering a page fault. With demand paging, a page fault means the page is fetched from disk.*

> **Note:** Explanation for fig-address-translation-ii
>
> 1. **Program requests a memory access at a virtual address (VA).** Here, load byte @ address `0x6000 0030` to register `t0`. The value `0x6000 0030` is a virtual address (VA).
> 2. **Translate the virtual address to physical address** (i.e., location in memory).
>     * Extract the virtual page number (VPN) from the VA. The lower 12 bits of each address are reserved for the page offset (4 KiB pages = $2^{12}$ B pages), so the VPN is the upper 20 bits of VA, or `0x60000`.
> 3. **Construct the physical address (PA).**
>     * The entry associated with VPN `0x60000` does _not_ have a valid page table entry. An _invalid_ page table entry means that the physical page is not in memory.
>     * Ask the OS to perform an interrupt to request the page from disk (see details in [this section](#learning-outcomes-2)).
>     * Once the page is loaded from disk into memory (about a million cycles later[^jim-gray]), resume the address translation.
>     * The entry associated with VPN `0x60000` (now) has a valid page table entry. Access the entry for the physical page number (PPN, `0x2`) and concatenate it with offset `0x030` to construct physical address `0x2030`.
> 4. **Access memory at the physical address in memory and return to the process.** Here, the byte @ address `0x2030` is read and returned to the process.
>
> [^jim-gray]: Jim Gray's [analogy figure](/courses/cs61c/learn/lec09#registers) for your reference.
>

#### Revisiting the Library Analogy

Let's understand virtual memory using our [library analogy](/courses/cs61c/learn/lec26#learning-outcomes) of the memory hierarchy.

* The book title is like a virtual address, and the [Library of Congress call number](https://ask.loc.gov/faq/396298) is like a physical address. We usually remember a book by its title (VA), and not its call number (PA).
* The card catalog is like a page table, which maps from book title to call number. If we went straight to the bookshelves to find a book number _without_ the call number, we likely wouldn't find the book. So the card catalog (page table) is important.
* The corresponding card entry in the catalog has useful information:
  * Valid bit: Does the book exist in this library? (Is the page in memory?) Or do you need to request a hold and be notified when the book is available in the library? (Trigger a page fault and notify when page is loaded from disk into memory?)
  * Access bit: Can you check out this book, or is it reference-only? (We discuss memory page access rights more in [this section](/courses/cs61c/learn/lec37#learning-outcomes).)

This analogy breaks down slightly because the page table is a **page number** lookup, not an address lookup. But we hope the weak analogy helps.

### Practice

> **Tip:** Quick Check
>
> See [Spring 2025 Lecture 34 Slide 30](https://docs.google.com/presentation/d/1HXo7Adnk8eJZ53UVngsSEhPoneA-H02Qfpn8BjaAs1I/edit?slide=id.g34f3c4927f7_0_15#slide=id.g34f3c4927f7_0_15) for a practice exercise.
>

## The \"Memory Manager\"

### Learning Outcomes

* Explain, at a high-level, the operating system's role in address translation and handling page faults with context switches.
* Define demand paging and explain the starting state of page tables in a system that uses demand paging.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 29.3 - Virtual Memory I: Memory Manager"<https://www.youtube.com/embed/jpMigarDfh4>

>

> **Tip:** About the Operating System
>
> The **operating system (OS)** is likely the single largest piece of software on your system. It loads, manages, and runs programs (i.e., **processes**), providing
>
> 1. Isolation between processes, and
> 1. Interaction between processes and the outside world via I/O devices.
>
> Most of the details of the operating system (OS) are out of scope for this course. Here are the sections that describe the key OS functions you should know:
>
> * [Loader](/courses/cs61c/learn/lec15#loader)
> * [Heap Memory Management](/courses/cs61c/learn/lec05#learning-outcomes-3)
> * [Context Switches](/courses/cs61c/learn/lec32#the-os-thread-context-switch)
> * [Virtual Memory Management](#learning-outcomes-2)
>
> We hope a future version of these course notes will discuss the operating system in more detail. To learn more about the OS, please check out [CS 61C Spring 2025 slides](https://docs.google.com/presentation/d/1sh0iTDWdZiH3dxVoeOs4Yxb4Kt369x80Sj3Y7Nnluwk/edit?usp=drive_link) and [the CS 61C Fall 2020 YouTube playlist](https://youtube.com/playlist?list=PLnvUoC1Ghb7ziIlgNnQ24Gb6HBmLQO4T4&si=fJiBnfbzKuOouZ8F).
>

> **Note:** Text from an [earlier section](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-memory-hierarchy)

> Here the official notes embed the content of another section (#block-hierarchy-management); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/vm/>
>

Virtual memory manages the two levels of the memory hierarchy represented by main memory and disk. The "memory manager" performs translation and data management and is a combination of hardware (in the CPU) and software (the OS).

The "memory manager" satisfies several responsibilities:

1. **Address translation.** Conceptually, each process is mapped to a part of the memory through the translation of its virtual addresses to physical addresses. The parts of memory used by a process are not necessarily contiguous; in practice, they are interleaved and spread throughout DRAM.
2. **Protection and isolation.** Each process has its own dedicated "private" part of memory, maintained by the address mappings stored in its own page table. Runtime errors that occur in one process do not corrupt the memory of another; a user program is prevented from messing with the OS's memory and consequently crashing the system.
3. **Data management between memory and disk.** Disk is usually much larger than DRAM. The memory manager gives the illusion of larger memory by swapping out select pages to disk; such pages are chosen based on some metric of locality, e.g., most recently used.

### Page Fault Exceptions

In the CPU, there is hardware for address translation: a [memory management unit](https://en.wikipedia.org/wiki/Memory_management_unit). This hardware unit splits the virtual address into the virtual page number and offset within the page and accesses the page table. If the page is not currently in memory, the hardware raises a **page fault exception**.[^os-exception]
Upon this page fault exception, control is transferred to the **page fault exception handler**—a supervisor-level OS procedure that performs the following:

* Initiates transfer between memory and disk.
  * If out of memory, first select a page to replace in memory.
  * If needed, write the outgoing page to disk.
  * Load the requested page from disk into memory.
* Perform a **context switch** so that another user process can use the CPU while the disk transfer happens.
* Following the page fault, re-execute the instruction.[^os-interrupt]

[^os-exception]: An **exception** is an OS action caused by an event during the execution of the current process. When an exception is triggered, it must be handled immediately by the OS. Example exceptions include: illegal instructions, divide by zero, write protection violations (i.e., writing to a protected page), and page faults. In the last case, the OS page fault exception handler performs a context switch. In the other cases, the OS kills the process.

[^os-interrupt]: An **interrupt** is an OS action caused by an event external to the current running program. When an interrupt occurs, it is asynchronous to the current process, meaning it does not need to be handled, but should be handled soon. Example exceptions include: key press, disk I/O. A page fault triggers an **exception**; at a high-level, the OS sets a timer on the order of a thousand cycles and performs a context switch. Expiration of the timer triggers an **interrupt**, during which a context switch is performed to switch back to the original process to re-execute the instruction.

> **Note:** Page faults are extremely expensive!
>
> On a page fault, the process cannot continue until the memory access finishes. If the physical page is not in memory, the page must be first fetched from disk and loaded into memory (and the page table must be updated), and _finally_ the instruction can be re-executed to successfully complete the memory access. The (time) cost of disk access [^jim-gray] means that page faults are extremely expensive—on the order of a million cycles.
>
> **Context switches** amortize the cost of page faults across all processes. To keep the CPU busy, the OS performs a context switch and runs another process—while the original process that triggered a page fault "waits." Then, when the page in question is finally loaded into memory, the OS performs another context switch back to the original process.

#### Process Context Switches

Earlier, we described [_thread_ context switches](/courses/cs61c/learn/lec32#the-os-thread-context-switch). To switch between _processes_, update state as follows:

* Save the outgoing process's state: register values, program counter, [page table base register](/courses/cs61c/learn/lec37#implementing-protection-with-virtual-memory), stack pointer, etc.
* Load in the incoming process's state.
* **Update the virtual memory space to the incoming process.** Do this by invalidating memory caches and [the translation lookaside buffer](/courses/cs61c/learn/lec37#the-translation-lookaside-buffer-1).

We don't do the last of these with thread context switches, because threads from the same process share the same virtual address space.

### Demand Paging

As mentioned in an [earlier section](/courses/cs61c/learn/lec15#loader), the OS also performs the **load** part of [CALL](/courses/cs61c/learn/lec15#learning-outcomes)—meaning, the OS loads a program into a new virtual address space and runs it. Upon starting this new process, what is its memory footprint? No matter what, the OS must allocate enough space in memory for a new page table for this process. But what about memory pages corresponding to data and instructions?

Preloading in numerous pages for every new process is wasteful. For example, with tiny programs like "Hello World", most pages are never used, so allocating the full virtual address space to memory at startup (i.e., assign every virtual page to a physical page in memory) seems nonsensical.

In a system that uses **demand paging**,[^demand-paging] a process begins execution with none of its pages in physical memory. In other words, all of its page table entries are invalid. Then, when a page is actually requested, load the page from disk into memory.

![](/learn/cs61c/assets/vm-demand-paging.webp)

*Our VM abstraction allows a program to use the full virtual address space, but some programs use only a tiny amount of memory. **Demand paging** means that new processes have page tables that start with entries that are all invalid.*

Demand paging prevents over-allocating memory to a process (and thereby supports running many processes on a limited amount of memory), but the startup cost is high for new processes.

[^demand-paging]: Read more on Wikipedia about [demand paging](https://en.wikipedia.org/wiki/Demand_paging) and its counterpart, [anticipatory paging](https://en.wikipedia.org/wiki/Memory_paging#Anticipatory_paging).

[^jim-gray]: Jim Gray's [analogy figure](/courses/cs61c/learn/lec09#registers) for your reference.