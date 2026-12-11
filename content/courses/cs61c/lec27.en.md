> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Cache Terminology

### Learning Outcomes

* Explain how caches leverage temporal and spatial locality.
* Trace memory access with caches.
* Get familiar with key cache terminology: cache hit, cache miss, block (cache line), tag.

> **Note:** 🎥 Lecture Video: Locality, Design, and Management
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 24.4 - Caches I: Locality, Design, Management" <https://www.youtube.com/embed/xrCp6DKazuk>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 25.3 - Caches II: Cache Terminology" <https://www.youtube.com/embed/lGp8FK1NW_k>

>

### Principle of Locality

How do we create the illusion of a large memory that we can access fast? From P&H 5.1:

> Just as you did not need to access all the books in the library at once with equal probability, a program does not access all of its code or data at once with equal probability. Otherwise, it would be impossible to make most memory accesses fast and still have large memory in computers, just as it would be impossible for you to fit all the library books on your desk and still find what you wanted quickly.

Caches are the basis of the memory hierarchy. They contain **copies of a subset of data** from main memory.[^earlier]

[^earlier]: This detail was discussed [earlier](#sec-library) but is always worth repeating.

> **Tip:** Principle of locality
>
> A cache works on the principles of **temporal and spatial locality**.
>
> * **Temporal locality**: If an item is referenced, it will tend to be referenced soon.
> * **Spatial locality**: If an item is referenced, items whose addresses are close by will tend to be referenced soon.
>

| Property | Temporal Locality | Spatial Locality |
| :--- | :--- | :--- |
| Idea | If we use it now, chances are that we’ll want to use it again soon. | If we use a piece of memory, chances are we’ll use the neighboring pieces soon. |
| Library Analogy | We keep a book on the desk while we check out another book. | If we check out volume 1 of a reference book, while we’re at it, we’ll also check out volume 2. Libraries put books on the same topic together on the same shelves to increase spatial locality. |
| Memory | If a memory location is referenced, then it will tend to be referenced again soon. Therefore, keep most recently accessed data items closer to the processor. | If a memory location is referenced, the locations with nearby addresses will tend to be referenced soon. Move **blocks** consisting of contiguous words closer to the processor. |

### Key Cache Terminology

From [Wikipedia](https://en.wikipedia.org/wiki/CPU_cache):

> Data is transferred between memory and cache in blocks of fixed size, called cache lines or cache blocks. When a cache line is copied from memory into the cache, a cache entry is created. The cache entry will include the copied data as well as the requested memory location (called a tag).

Memory is **byte-addressable**, meaning each byte in memory has a memory **address**. This is identical to our concept of memory from [earlier](#sec-address-space). Just like memory, caches need to look up data by memory address (see [below](#sec-cache-memory-access)). However, now a cache no longer has access to the entire memory address space because of its limited storage capacity.

Each entry in the cache therefore needs to track (at least) **two** pieces of information:

1. **Cache blocks** (also called **blocks**, or **cache lines**)[^block-vs-line] are the unit of data are copied from memory to the cache. A block is the smallest unit of memory that can be transferred between the main memory and the cache. Copying over a _line_ of data (instead of simply a word, or a byte) helps us take advantage of **spatial locality**.

    Each block has its own entry in the cache.

1. **Tag**: The address(es) associated with data in a block.

    From P&H 5.3: "A **tag** is a field in a table used for a memory hierarchy that contains the address information required to identify whether the associated [line] in the hierarchy corresponds to a requested [word or byte]."

    Each cache entry has its own tag. Each block is therefore associated with one tag.

[^block-vs-line]: The literature is inconsistent on whether to refer to the unit of data transferred between a cache and main memory as a "block" or a "line." You will see both. We will try to stick to "block" where possible, except when quoting sources.

Size-related terminology:

* **Block size** (also called **line size**) is the number of bytes of data stored in this block. Each block in a cache has the same block size. To take advantage of spatial locality, caches usually have a block size larger than one word.
* **Capacity** is the size of a cache, in bytes.

> **Note:** Cache size/capacity
>
> From [Wikipedia](https://en.wikipedia.org/wiki/CPU_cache):
> > The "size" of the cache is the amount of main memory data it can hold. This size can be calculated as the number of bytes stored in each data block times the number of blocks stored in the cache. (The tag, [and other metadata] bits are not included in the size[^practice], although they do affect the physical area of a cache.)
>
> For the Apple M1 chip[^m1-line]:
>
> * The L1 cache is 128 KiB, 8-way [set-associative](#sec-set-associative) with 64-byte blocks.
> * The L2 cache is 12 MiB, 12-way [set-associative](#sec-set-associative) with 128-byte blocks.
>
> [^m1-line]: Source: [GoFetch](https://gofetch.fail/).
>
> [^practice]: See size comparisons in Sadler et al., ICCD 2006. DOI: [10.1109/ICCD.2006.4380862](https://doi.org/10.1109/ICCD.2006.4380862)
>
> For this course, when we say a 32B cache, we mean a cache that can store 32 bytes of **data** from memory, i.e., 32 = (number of blocks) x (line size).
>
> [^metadata]: Tag, valid bit, dirty bit, etc. Discussed in the [next chapter](#sec-fully-associative). 
>

### Memory Access with/without a Cache

When a load or store instruction is accessed, the processor **requests** data at a particular address from the memory hierarchy. In this subsection we contrast how this memory access works—with and without a cache. Toggle between the two cards below.

**[Computer Layout with cache]**

![Von Neumann-style computer layout with processor block connected through read/write signals and address to a cache and then to full memory. The memory block is also connected on the right to a separate input and output through I/O memory interfaces.](https://notes.cs61c.org/content/caches-ii/images/von-neumann-cache.jpg)

*A cache inserted into the basic computer layout from an [earlier section](#sec-architecture-elements).*

**[Computer Layout without cache]**

> The official notes here embed content from another section (#fig-von-neumann); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/caches-ii/>

Consider the load word instruction `lw t0 0(t1)`. Suppose register `t1` holds `0x12F0`, and the word starting at memory address `0x12F0` is `1234`.

**[Memory access with cache]**

Memory access **with cache**:

1. Processor issues address `0x12F0` to cache
1. Cache checks for copy of data with address `0x12F0`

    1. (2a) If **cache hit** (finds match): cache reads `1234`
    2. (2b) If **cache miss** (no match): cache sends address `0x12F0` to Memory

        1. (2b(i)) Memory reads block with `1234` (i.e., block contains data at address `0x12F0`)
        1. (2b(ii)) Memory sends block with `1234` to cache
        1. (2b(iii)) Cache replaces some block to store new block with `1234`
        1. (2b(iv)) Cache reads `1234`
1. Cache sends `1234` to Processor
1. Processor loads `1234` into register `t0`

**[Memory access without cache]**

Memory access **without cache**:

1. Processor issues address `0x12F0` to memory
1. Memory reads `1234` @ address `0x12F0`
1. Memory sends `1234` to Processor
1. Processor loads `1234` into register `t0`

When a cache is in the picture, there are two situations that can occur on a memory access:

* **Cache hit**: The data you were looking for is in the cache. Retrieve the data from the cache and bring it to the processor.
* **Cache miss**: The data you were looking for is not in the cache. Go to a lower layer in the memory hierarchy to find the data, put the data in the cache. Then, bring the data to the processor.

### Cache Temperatures

Our goal for cache design is temporal and spatial locality for a range of workloads. We borrow climate terminology to describe cache performance:

* **Cold**: The cache is "empty".[^empty-analogy]
* **Warming**: The cache is filling with values we will hopefully access again.
* **Warm**: The cache is doing its job, with a fair percentage of hits.
* **Hot**: The cache is doing very well with a high percentage of hits.

[^empty-analogy]: Caches can never truly be "empty." Instead, blocks may sometimes contain garbage data with respect to the currently running program. We discuss this in the [next section](#sec-valid-bit).

### Four Memory Hierarchy Questions

This section is adapted from Patterson and Hennessy. _Computer Architecture: A Quantitative Approach_, Fifth Edition. 2012. Appendix B.

> **Note:** Cache design policies
>
> There are four high-level questions for cache design. We will call three of these **policies**:
>
> 1. **Placement policy**: Where can a block (i.e., line) be placed in the cache? Which cache entry can this block (i.e., line) be associated with?
> 1. **Identification**: How is a block (i.e., line) found if it is in the cache? Identification is closely tied with placement policy.
> 1. **Replacement policy**: Which block (i.e., line) should be replaced on a miss?
> 1. **Write policy**: What happens on a write?

The answers to these questions help us understand the different tradeoffs of caches (and even of other levels of the memory hierarchy, as we will see in a later section). We will ask these four questions with every example. We start by introducing placement policies:

* [Fully Associative Cache](#sec-fully-associative)
* [Set-Associative Cache](#sec-set-associative)
* [Direct Mapped Cache](#sec-direct-mapped)

## Fully Associative Cache

### Learning Outcomes

* Using terminology, describe how to find a block in a fully associative cache: address, tag, and offset.
* Explain why a valid bit is needed for cache design.
* Compare different block replacement policies: LRU, FIFO, and random.
* Compare two write policies: write-through and write-back. Optimize the latter with a dirty bit.
* For a given pattern of memory accesses, identify if each memory access is a cache hit or cache miss.

> **Note**: 🎥 Lecture Video: Fully Associative
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 26.3 - Caches III: Fully Associative Caches"<https://www.youtube.com/embed/-7TxNYUeFng>

>

> **Note**: 🎥 Lecture Video: Block  Replacement
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 25.3 - Caches IV: Block Replacement with Example"<https://www.youtube.com/embed/a-ejTer1Ijg>

>
> Until 7:00. The example assumes familiarity with set associative caches, a placement policy we discuss in a [later section](#sec-set-associative)
>

> **Note:** 🎥 Lecture Video: Writes
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 25.3 - Caches III: Writes, Block Sizes, Misses"<https://www.youtube.com/embed/DiH8xtQeCJA>

>
> Until 13:00
>

> **Note:** 🎥 Lecture Video: Block Size
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 25.3 - Caches III: Writes, Block Sizes, Misses"<https://www.youtube.com/embed/DiH8xtQeCJA>

>
> Until 22:45
>

How do we design a cache? [From earlier](#sec-cache-terminology):

> Here the official notes embed content from another section (#sec-cache-design-policy), which is not duplicated on this site; see the original course notes: <https://notes.cs61c.org/content/caches-ii/>

In this section, we introduce the **fully associative cache** and use it as a means to discuss a detailed example and tradeoffs between replacement policies and write policies.

### Placement policy

> **Note:** _Fully Associative_ placement policy
>
> A block can be placed in any entry of the cache.
>

**Associativity** refers to the possible entries that a particular block of data can be associated with.

### Identification

How do we determine a **cache hit** on a memory address? In other words, how do we know if the data at a specific memory address can be accessed from a block in the cache? From _Computer Organization: A Quantitative Approach_ Appendix B.1:

> Caches have an address tag on each block frame that gives the block address. The tag of every cache block that might contain the desired information is checked to see if it matches the block address from the processor. As a rule, all possible tags are searched in parallel because speed is critical.

There is a lot in this paragraph.[^block-description] We first explore the relationship between a memory address and the tag of a cache entry. We then explain how we determine cache hits.

[^block-description]: Here, "block frame" means the cache entry itself, "block" is the data unit, and "block address" is something that indicates the memory address of the least significant byte of this block. We will more formally define "block address" in the [next section](#sec-block-address).

#### Tag and Offset

We would like to connect the blocks in to the cache shown in fig-fa-intro, which is a 16B fully associative cache with 4B blocks, to the 12-bit memory address in fig-fa-address. We do so by splitting the address into two portions: **tag** and **offset**.

![Cache table showing tag and data for a 16-byte fully associative cache. Each of the four cache lines has a unique tag. Byte 3 of the first cache line is highlighted, showing the result of accessing that tag with an offset of 3.](https://notes.cs61c.org/content/caches-ii/images/fa-intro.png)

*Cache tag and offset in a 16B fully associative cache for 12-bit memory addresses. The bytes in the first entry's block share the same upper 10 bits of their memory addresses: `0b0100001111`, or `0x10F`, which is the tag. The address of the most significant byte in the first block is therefore `0x43F`.*

![Memory address-field split for fully associative cache into only tag and block offset fields. The tag occupies bits 11 through 2, and the offset occupies bits 1 through 0.](https://notes.cs61c.org/content/caches-ii/images/fa-address.png)

*For a fully associative cache, the memory address is split into two fields: the tag and the offset. For the blocks in fig-fa-intro, a 12-bit memory address is split into a 10-bit tag and a 2-bit offset.*

What then, is a **tag**? Recall that all of the bytes in each block of data are from the same area of memory. Their address will share a common set of upper bits. In **fully associative caches** like in fig-fa-intro, all of these upper bits are placed into the **tag** associated with each block.

What about the **offset**? Memory is byte addressable, so each of the bytes in a given block will have different memory addresses. The memory addresses of bytes in a given block will not vary in the upper bits (the tag) but rather in the lowest bits. The **offset** is the portion of the address needed to describe this variation.

> **Tip:** Quick check
>
> Revisit the relationship between the address portions in fig-fa-address and the 16B fully associative cache (with 4B blocks) in fig-fa-intro.
>
> 1. What is the block size, in bytes?
> 1. What is the total data capacity across all blocks, in bytes?
> 1. If our memory space is $2^{12}$ bytes, we have 12-bit addresses. How many bits of this address should be reserved for the offset?
> 1. Still assuming 12-bit addresses, how many bits of this address should be reserved for the tag?

> **Note:** Solution
>
> 1. **4 bytes**. Block size (aka line size) is the number of bytes per block. In fig-fa-intro, each cache entry has a 4-byte "row" of data in its block.
> 1. **16 bytes.** Data capacity is the number of bytes across all blocks. fig-fa-intro shows 4 blocks, each of size 4 bytes.
> 1. The offset identifies the byte offset to access data from a given block. To "index" into each of the 4 bytes in a given block, we need $\log_2{(\text{block size})}$ = **2 bits**.
> 1. Each cache entry's tag associates the data in that block with a particular (set of) addresses. These set of addresses may vary in offsets (lower 2 bits) but will share the same tag. Because we use a 12-bit memory address in our toy example, for this fully associative cache our tags are (\# address bits) - (\# offset bits) = **10 bits**.

> **Note:** More explanation of fig-fa-intro
>
> Consider the addresses of each of the four bytes of the first cache block (with tag `0x10F`):
>
> * Least significant byte (rightmost in first block of fig-fa-intro cache) has byte offset `0b00`. We reconstrruct the memory address by prepending the 10-bit tag `0x10F` to the offset to get `0b01 0000 1111 00`, or `0x43C`.
> * Second least significant byte has offset `0b01`. Prepend the same 10-bit tag `0x10F` to get `0b01 0000 1111 01`, or `0x43D`.
> * Second most significant byte has offset `0b10`. Binary address `0b01 0000 1111 10`, or `0x43E`.
> * Most significant byte (leftmost and highlighted in first block of fig-fa-intro cache) has offset `0b11`. Binary address `0b01 0000 1111 11`, or `0x43F`.
>

#### Valid bit

There must be a way to know that a cache block does not have valid information. For example, when starting up a program, the cache necessarily does not have valid information for the program. The most common procedure is to add an indicator (i.e., **flag**) to the tag to tell if each entry in the cache is valid for this particular program.

The **valid bit** indicates if the tag for the block is valid. If the valid bit is set (`1`), the tag refers to a valid memory address. If it is not set (`0`), we should not match to this tag (even if the tag bits match by chance).

![Cold fully associative cache table with all valid bits unset and all 16 bytes of data empty.](https://notes.cs61c.org/content/caches-ii/images/fa-valid.png)

*A [cold](#sec-cache-temperatures) snapshot of the fully associative cache in fig-fa-intro, where valid bits for all blocks are unset (i.e., set to `0`). We illustrate the valid bit in our tabular visualization as an additional column of metadata.[^valid-hardware]*

[^valid-hardware]: From _Computer Organization: A Quantitative Approach_, Appendix B.1: "...add a _valid bit_ to the tag to say whether or not this entry contains a valid address."

### Walkthrough: Warming up the Fully Associative Cache

The following animation traces through five memory accesses to a 12-bit address space on our 16B fully associative cache with 4B blocks. Assume the cache starts out [cold](#sec-cache-temperatures), like in fig-fa-valid.

> 🎥 Official Lecture Video (YouTube): "Slides walking through a warm up of a fully associative cache from this section. Access [original Google Slides](https://docs.google.com/presentation/d/1NxTminubfgSHzH2S_N7SxTyquI5B4QidA8b6W4mnRlU/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vQU9l8AzNd5IkR1OUoqNtUygI4anobQJsrXgAXObfGH_eoSDy3iCIVqHMtZE8p-TvSI06dUoLIb8Y-z/pubembed?start=false&loop=false>

*Warming up a fully associative cache.*

To keep things simple for now, if we encounter a cache miss, we load the new block from memory into an invalid cache entry. We discuss _block replacement policies_ in [the next section](#sec-cache-replacement-policy).

> **Note:** 1. Load byte @ `0x43F`. Cache miss.
>
> Address `0x43F` in binary: `0b0100 0011 1111`
>
> * Tag: `0b0100001111`, or `0x10F`
> * Offset: `0b11`
>
> 1. **Cache Miss**. No valid tags in the cache match `0x10F`.
> 1. **Access lower level of memory hierarchy**. Load into a selected cache entry a block's worth of data from memory starting @ address  @ `0x43C`. Write the tag `0x10F`. Mark valid bit.
>
>     Spatial locality: Even if we only read in one byte, loading from memory will load the full block (here, 4B), where all bytes of data in the block share the same tag because they are from the same region of memory:
>
>     * Least significant byte in block (offset `0b00`) is @ memory address `0x43C` (`0b0100 0011 1100`)
>     * Most significant byte in block (offset `0b11`) is @ memory address `0x43F` (`0b0100 0011 1111`)
>
> 1. **Read**. Read byte in cache block at offset `0b11` (i.e., most significant byte in block) and return to processor.
>

> **Note:** 2. Load byte @ `0x5E2`. Cache miss.
>
> Address `0x5E2` in binary: `0b0101 1110 0010`
>
> * Tag: `0b0101111000`, or `0x178`
> * Offset: `0b10`
>
> 1. **Cache Miss**. No valid tags in the cache match `0x178`.
> 1. **Access lower level of memory hierarchy**. Load into a selected cache entry a block's worth of data from memory starting @ address `0x5E0` (`0b0101 1110 0000`). Write the tag `0x178`. Mark valid bit.
> 1. **Read**. Read byte in block at offset `0b10` and return to processor.

> **Note:** 3. Load word @ `0x824`. Cache miss.
>
> Address `0x824` in binary: `0b1000 0010 0100`
>
> * Tag: `0b1000001001`, or `0x209`
> * Offset: `0b00`
>
> 1. **Cache Miss**. No valid tags in the cache match `0x209`.
> 1. **Access lower level of memory hierarchy**. Load into a cache entry the four bytes of data starting @ `0x824` (`0b1000 0010 0100`). Write the tag `0x209`. Mark valid bit.
> 1. **Read**. Read **word** in cache block at offset `0b00` and return to processor.

> **Note:** 4. Load byte @ `0x5E0`. Cache hit.
>
> Address `0x5E0` in binary: `0b0101 1110 0000`
>
> * Tag: `0b0101111000`, or `0x178`
> * Offset: `0b00`
>
> 1. **Cache Hit**. The requested tag `0x178` matches a **valid** cache tag.
> 1. **Read**. Read byte in cache block at offset `0b00` and return to processor.

> **Note:** 5. Load byte @ `0x524`. Cache miss.
>
> Address `0x524` in binary: `0b0101 0010 0100`
>
> * Tag: `0b0101001001`, or `0x149`
> * Offset: `0b00`
>
> 1. **Cache Miss**. No valid tags in the cache match `0x149`.
> 1. **Access lower level of memory hierarchy**. Load into a selected cache entry a block's worth of data from memory starting @ address `0x524` (`0b0101 0010 0100`). Write the tag `0x149`. Mark valid bit.
> 1. **Read**. Read byte in cache block at offset `0b00` and return to processor.

Of these **five memory accesses**:

* The first three memory accesses are cache misses, incurring the expensive delay of main memory access.
* The fourth memory access is a cache hit, so no main memory access occurs.
* The last memory access is also a cache miss.

### Replacement Policy

After the previous five memory accesses, our fully associative cache is at capacity (i.e., "full", because all cache entries are valid), as shown in fig-fa-full.

![Fully associative cache state after a sequence of accesses showing all entries occupied. All four rows have their valid bit on and a unique tag.](https://notes.cs61c.org/content/caches-ii/images/fa-full.png)

*After the five memory accesses described [above](#sec-fa-walkthrough), our small fully associative cache is full.*

A **replacement policy** defines how the cache controller determines which block is replaced on a cache miss. For fully associative caches, there are several options for replacement policies.

A natural replacement policy is called **least recently used**, or **LRU** for short. From _Computer Organization: A Quantitative Approach_ Appendix B.1:

> To reduce the chance of throwing out information that will be needed soon, access to blocks are recorded. Relying on the past to predict the future, the block replaced is the one that has been unused for the longest time. LRU relies on a corollary of locality: If recently used blocks are likely to be used again, then a good candidate for disposal is the least recently used block.

> **Tip:** Quick Check
>
> Based on the the five memory access described [above](#sec-fa-walkthrough), which block is the least recently used in fig-fa-full?
>

> **Note:** Solution: Possible LRU implementation
>
> Answer: Block with tag `0x10F`.
>
> One approach is to stare at the memory accesses until you figure it out. Another possible algorithm is to assign a number to each block that tracks access history. On each memory access, reset the number to zero if the tag is valid and matches (or after a cache miss, the updated tag matches), and increment the number if the tag is valid but not matched.The entry with the _highest_ such number[^ties] is the **least** recently used.
>
> [^ties]: Break ties in some reasonable way, e.g., randomly.
>
> 1. Load byte @ `0x43F`. Tag `0x10F` is 0.
> 2. Load byte @ `0x5E2`. Tag `0x10F` is 1, `0x178` is 0.
> 3. Load **word** @ `0x824`. Tag `0x10F` is 2, `0x178` is 1, `0x209` is 0.
> 4. Load byte @ `0x5E0`. Tag `0x10F` is 3, `0x178` is 0, `0x209` is 1.
> 5. Load byte @ `0x524`. Tag `0x10F` is 4, `0x178` is 1, `0x209` is 2, `0x149` is 0.
>
> The tag with the highest number is `0x10F`.

> 🎥 Official Lecture Video (YouTube): "Slides walking through the replacement policy for a fully associative cache in this section. Access [original Google Slides](https://docs.google.com/presentation/d/1vHYBxCYjtFT8vSbVFioz_o1K4T2e0mNykhJ89-yactQ/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vQZlQhRUK7d3f5-2SHQnPPSsyHFmG2xZ5hgEr5p8PyNZLKBl7zVK8UojiqD6OipYsRVa5v7t-ChQjT7/pubembed?start=false&loop=false>

*Fully associative cache with least recently used (LRU) replacement policy.*

> **Note:** 6. Load byte @ `0x972`. Cache miss.
>
> Address `0x972` in binary: `0b1001 0111 0010`
>
> * Tag: `0b1001011100`, or `0x25C`
> * Offset: `0b10`
>
> 1. **Cache Miss**. No valid tags in the cache match `0x25C`.
> 1. **Access lower level of memory hierarchy**. Select the least recently used entry (tag `0x10F`). Replace its block with a block's worth of data from memory starting @ address `0x970` (`0b1001 0111 0000`). Write the tag `0x25C`. Mark valid bit.
> 1. **Read**. Read byte in cache block at offset `0b10` and return to processor.

Common replacement policies:[^lifo]

1. **Least recently used (LRU)**: Select the least recently used block for replacement.
1. **Random**: Select a block randomly for replacement.
1. **First in, first out (FIFO)**: Select the _oldest_ block for replacement (even if the oldest block has been most recently used). A queue (using terminology from Data Structures).

While the implementation of replacement policies is out of the scope of this course, we note the following:

* LRU incurs a significant hardware cost because the cache must track access history.
* FIFO is a reasonable approximation to LRU without adding too much excess hardware.[^fifo]
* Random replacement spreads replacement uniformly across the cache, so this policy works surprisingly fine when a workload has low temporal locality.

[^lifo]: Some of you may be wondering: Why not Most Recently Used (MRU)? Why not last in, first out (LIFO)? While LIFO approximates MRU, both of these policies go entirely against the idea of temporal locality and are consequently a bit silly.

[^fifo]: Again, the implementation of a FIFO replacement policy is out of scope. Read _Computer Organization: A Quantitative Approach_ Appendix B.1 for more details.

| Feature | LRU | FIFO | Random |
| :-- | :-- | :-- | :-- |
| **Description** | Replace the entry that has not been used for the longest time | Replace the oldest block in the set (queue) | Replace a random block |
| **Implementation** | Bit counters for each cache block; see [quick check](#sec-lru-implementation) | FIFO queue or similar approximation | Flip a figurative hardware coin |
| **Advantage** | Temporal locality | Reasonable approximation to LRU | Easy to implement |
| **Disadvantage** | Complicated hardware to keep track of access history | – | Terrible if workload leverages high temporal locality |

### Write Policy

So far, we have only focused on memory **reads** with load instructions. But what about store instructions, which **write** to data in memory?

Recall that cache blocks are **copies** of data in lower levels:

> Here the official notes embed the content of another section (#sec-memory-hierarchy-copy); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/caches-ii/>

With a cache, we need to ensure that our main memory will (eventually) be in sync with our cache if we modify data.
There are two basic options when writing to the cache:

1. **Write-through**: The information is written to both the block in the cache _and_ to the corresponding location in the lower-level main memory.
1. **Write-back**: The information is written only to the cache block. The modified cache block is written to the lower-level main memory **only** when it is replaced.

To implement write-back, we note further that we can only need to write back _modified_ blocks to main memory on replacement. This reduces the miss penalty. To reduce the frequency of writing back blocks on replacement, use a **dirty bit** for each cache entry.

* If the dirty bit is set (`1`), the block has been modified while in the cache. When this block is replaced, on a miss, write back this block to main memory.
* If the dirty bit is not set (`0`), the block has not been modified ("clean"). When this block is replaced on a miss, no write-back is needed, since information identical to the cache is found in the lower-level main memory.

fig-fa-wb animates our fully associative cache with a write-back policy, using the dirty bit

> 🎥 Official Lecture Video (YouTube): "Slides detailing the write policy for a fully associative cache in this section. Access [original Google Slides](https://docs.google.com/presentation/d/15Nz0bRbUMH1EW45UmeayDK5D_D8eLSKCBL-CvlEjvls/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vSBzBoel_J30XSTEfEQJDsk1OjVQ-Jnii6At7ZyqDKed1wADBar24FT5vhoT92bKNfIsKh5XVwz5rqc/pubembed?start=false&loop=false>

*Write back, with dirty bit animation.*

> **Note:** 7. Store byte @ `0x524`. Cache hit.
>
> Address `0x524` in binary: `0b0101 0010 0100`
>
> * Tag: `0b0101001001`, or `0x149`
> * Offset: `0b00`
>
> 1. **Cache Hit**. The requested tag `0x149` matches a **valid** cache tag.
> 1. **Write**. Write byte in cache block at offset `0b00`. Set dirty bit.
>
> In this write-back cache, this memory access does not incur a block replacement (because it was a cache hit). There is therefore no write to memory.

| Feature | Write-through | Write-back |
| :-- | :-- | :-- |
| **Description** | Write to the cache and memory at the same time | Write to the cache. Only write back to memory when the block is replaced. |
| **Implementation** | Easy | More complicated |
| **"Synchronized" with memory?**[^coherency] | Yes | No. Sometimes cache will have the most current copy of data. |
| **Optimization** | – | Include a **dirty bit** to only write back modified blocks. |
| **Hit time for writes** | Each write to a cache block also requires a write to memory. Longer. | Multiple writes within a cache block require only one write to memory (the latter happens only on replacement). Faster. |
| **Miss penalty** | "Read" misses are fast and never result in a write to memory. Shorter. | A "read" miss has variable time, since a write to memory may also be needed if the block to be replaced is dirty. Longer on average. |
| **AMAT** | Longer | Shorter |

[^coherency]: Also known as data coherency, or cache coherency.

Which write policy should we use? It depends on the level of memory hierarchy. We discuss this more later with virtual memory.

Final note: Fortunately, most cache accesses are **reads**, not **writes**. reads dominate cache accesses (all instruction accesses are reads; furthermore, most instructions write to registers, not memory). A block can be read from the cache at the same time that the tag is read and compared. Unfortunately, for writes, modifying a block cannot begin until the tag is checked to see if the address is a hit. Nevertheless, processors do not have to wait for writes to complete and can begin executing other instructions during this time (consider the `MEM` stage of our five-stage pipeline).

### Walkthrough Summary

In this section, we traced through a cache design for a 12-bit address space with the following features:

* Block size: 4B
* Capacity: 16B
* Placement policy: Fully associative
* Replacement policy: Least Recently Used
* Write policy: Write-back

![Complete design table showing an example of a fully associative cache. Each of the four rows in the cache has a valid bit, dirty bit, LRU value, tag, and four data bytes.](https://notes.cs61c.org/content/caches-ii/images/fa-all.png)

*Design of the fully associative cache described in this section's example.*

Cache "metadata":

* Tag: 10 bits
* Valid bit
* LRU hardware (e.g., a counter)
* Dirty bit (to optimize write-back)

#### Block size and performance

In our tiny cache with 4B-sized blocks, reading a word is equivalent to reading the entire block, but in practice blocks are composed of multiple words (e.g., 16 or 32 words per block).

From P&H 5.3: "The use of a bigger block takes advantage of spatial locality: it decreases the miss rate and improves the efficiency of cache hardware by reducing the amount of tag storage relative to the amount of data storage in the cache. Although a larger block size decreases the miss rate, it could also increase the miss penalty. If the miss penalty increases linearly with block size, larger blocks can easily lead to lower performance.

### Fully Associative: Hardware and Performance

Fully associative caches employ the most flexible placement policy, which is also the most costly to implement in hardware. From P&H 5.4:

> To make the search [of a block in a fully associative cache] practical, it is done in parallel with a comparator associated with each entry. These comparators significantly increase the hardware cost, effectively making fully associative placement practical only for caches with small numbers of blocks.

As shown in fig-fa-hardware, the hardware is somewhat straightforward: Obtain the tag from the address (i.e., build a wire bundle for the upper bits), then use one comparator per cache entry to compare the cache entry's tag to the provided tag. OR these comparator results together to determine a cache hit.

![Hardware view emphasizing extra parallel tag comparisons required by fully associative placement. Rectangles depict the cache tag, valid bit, and data.](https://notes.cs61c.org/content/caches-ii/images/fa-hardware.png)

*A fully associative placement increases hardware cost.*

Fully associative caches are not common in modern processors. Because of the additional hardware needed, higher associativity increases not only hardware but also power.[^power] We will see placement policies with lower associativity in the next section that reduce the number of comparators needed _and_ reduce the complexity of each comparator by reducing the width of the cache tag.

[^power]: Read more in _Computer Organization: A Quantitative Appproach_, 5th edition, Section 2.1.

<!--

### Visuals

:::{figure} images/fully-associative-cache-lru.png
:label: fig-fully-associative-cache-lru
:width: 60%
:alt: "Fully associative cache table with least-recently-used replacement metadata."
A fully associative cache with LRU replacement policy.
:::

:::{figure} images/warmed-up-cache-can-still-miss.png
:label: fig-warmed-up-cache-can-still-miss
:width: 60%
:alt: "Example showing that a warmed-up cache can still miss due to replacement and access pattern."
Even a fully warmed-up cache can still produce a miss.
:::

:::{figure} images/fully-associative-lru-write-back.png
:label: fig-fully-associative-lru-write-back
:width: 60%
:alt: "Fully associative cache state using LRU replacement and write-back dirty tracking."
A fully associative cache using LRU replacement and a write-back policy.
:::

:::{figure} images/placement-policies.png
:label: fig-placement-policies
:width: 75%
:alt: "Placement-policy spectrum from fully associative through set-associative to direct-mapped."
The spectrum of cache placement policies from fully associative to direct mapped.
:::
1-->

## Direct Mapped Cache

### Learning Outcomes

* Using address terminology, describe how to find a block in a direct-mapped cache: tag, index, and offset.
* For a given pattern of memory accesses to a direct-mapped cache, identify if each memory access is a cache hit or cache miss.
* Contrast direct-mapped caches with fully associative caches.

> **Note:** 🎥 Lecture Video: Direct Mapped Caches
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 26.1 - Caches II: Direct Mapped"<https://www.youtube.com/embed/wF3Ekt-ZHdg>

>

> **Note:** 🎥 Lecture Video: Direct Mapped Example
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 26.2 - Caches II: Direct Mapped Example"<https://www.youtube.com/embed/-OtUM6j6_xE>

>

In an [earlier section](#sec-fully-associative), we explained why hardware costs make fully associative caches rather uncommon in modern processors. We now introduce the other end of the spectrum policy: a **direct mapped cache**. With this new cache, we consider again the cache design policies and walk through an example.

> Here the official notes embed the content of another section (#sec-cache-design-policy); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/caches-ii/>

### Placement Policy

> **Note:** _Direct Mapped_ placement policy
>
> A block can be placed in exactly one location of the cache.
>

### Identification

Consider our visualization for a 16B, direct-mapped cache with 4B blocks in fig-dm-valid.

![Cold direct-mapped cache table with valid and dirty bits and empty data contents.](https://notes.cs61c.org/content/caches-ii/images/dm-valid.png)

*A [cold](#sec-cache-temperatures) snapshot of a 16B direct-mapped cache with 4B blocks and a dirty bit for write-back.*

On the surface, the direct mapped cache looks very similar to that of our [fully associative cache](#fig-fa-valid). We discuss how the direct mapped placement policy shortens the tag width and impacts the identification procedure to determine a cache hit.

<!-- ## TODO: gotta put in the crazy coloring with indices, etc.-->

#### Tag, Index, and Offset

The mapping of pretty much all direct-mapped caches is simple:

$$
\text{(Block address) modulo (number of blocks in cache)}
$$

Like before direct-mapped caches copy in data from memory at the granularity of **blocks**. We can then translate from **byte address** to **block addresses**.

> **Note:** Block address vs. byte address
>
> By definition, we say that the **block address** is the "index" of a block in memory, if we had chunked memory into blocks, not bytes. In other words, the **block address** of a cache block is the upper bits of the _byte address_ of this block in memory, excluding the lower bits reserved for the byte offset.
>
> We discuss this more in a [later section](#fig-tio-address) after we have covered [set associative caches](#sec-set-associative).

As an example, we can connect the direct-mapped cache in fig-dm-valid to the 12-bit memory address in fig-dm-address.

![Direct-mapped address decomposition into fields: tag at bits 11 through 4, index at bits 3 through 2, and block-offset at bits 1 through 0.](https://notes.cs61c.org/content/caches-ii/images/dm-address.png)

*For a direct-mapped cache, the memory address is split into **three** fields: the tag, the index, and the offset. For the cache in fig-dm-valid, a 12-bit memory address is split into an 8-bit tag, a 2-bit index, and a 2-bit offset.*

* In a direct-mapped cache, the **index** is used to select the block.
* In direct-mapped caches, the **tag** is the upper bits of the address, excluding the bits for the index and the offset. The tag is used to check the cache block.
* As with all caches, the **offset** is the portion of the address needed to describe the byte offset within a block. These are always the lowest bits of the memory byte address.
* The **block address** is the tag concatenated with the index.

> **Tip:** Quick Check
>
> Revisit the relationship between the address portions in fig-dm-address and the 16B direct-mapped cache (with 4B blocks) in fig-dm-valid.
>
> 1. What is the block size, in bytes?
> 1. What is the total data capacity across all blocks, in bytes?
> 1. If our memory space is $2^{12}$ bytes, we have 12-bit addresses. How many bits of this address should be reserved for the offset?
> 1. Still assuming 12-bit addresses, how many bits of this address should be reserved for the index?
> 1. Still assuming 12-bit addresses, how many bits of this address should be reserved for the tag?

> **Note:** Solution
>
> 1. **4 bytes**.
> 1. **16 bytes.** Remember, data capacity.
> 1. The offset is still with respect to the block size. $\log_2{(\text{block size})}$ = **2 bits**.
> 1. The index selects the entry of the cache. To index into each of the 4 entries of this cache, we need $\log_2{(\text{number of blocks})} = **2 bits**.
> 1. The tag, like before, is the upper bits of the address—but now, it is the upper bits that are _not_ captured by the index and the offset. Because we use a 12-bit memory address in our toy example, for this direct-mapped cache our tags are (\# address bits) - (\# index bits) - (\# offset bits) = **8 bits**.

> **Note:** Direct Mapped: Tag, Index, Offset
>
> Direct-mapped caches use the address to determine the **index** of the _only cache entry_ that can be associated with this memory address. Fully associative caches do _not_ split the address into an index portion because blocks can be placed anywhere.

### Replacement Policy

> **Tip:** Quick Check
>
> For direct-mapped caches, what replacement policies can be implemented? Select all that apply.
>
> * **A.** Least Recently Used
> * **B.** Most Recently Used
> * **C.** FIFO
> * **D.** Random
> * **E.** None of the above

> **Note:** Show Answer
>
> **E.** None of the above.
>
> In direct mapped caches, there is only ever one block to replace—the existing block with matching index. LRU, most recently used, FIFO, and Random replacement would violate the placement policy of direct-mapped caches.

### Write Policy

> **Tip:** Quick Check
>
> For direct-mapped caches, what write policies can be implemented?
>
> * **A.** Write-through
> * **B.** Write-back
> * **C.** Both A and B
> * **D.** None of the above

> **Note:** Show Answer
>
> **C**. both A and B.
>
> Direct-mapped _placement_ policy does not impact our choice of _when_ writes to memory happen. Both write-through and write-back policies are possible.

### Walkthrough

The following animation traces through four memory accesses to a 12-bit address space on our 16B direct-mapped cache with 4B blocks. Assume a write-back policy. Assume the cache starts out [cold](#sec-cache-temperatures), like in fig-dm-valid.

> 🎥 Official Lecture Video (YouTube): "Slides walking through the write policy of a direct-mapped cache from this section. Access [original Google Slides](https://docs.google.com/presentation/d/1SIM8fNAVuRooMmNGsFzuiB2MwlKYi_ZPWQrQYEh0dmE/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vSfQ89lj8_qzjh6yX5lGIOVEzC3909wUDUGC5FRbyT060KMbeTBKLFvUIlPyHIkna968TML6yoBnGbe/pubembed?start=false&loop=false>

*Warming up a direct-mapped cache.*

> **Note:** 1. Load byte @ `0xFE2`. Cache miss.
>
> Address `0xFE2` in binary: `0b1111 1110 0010`
>
> * Tag: `0b11111110`, or `0xFE`
> * Index: `0b00`, or `0`
> * Offset: `0b10`
>
> 1. **Cache Miss**. The entry at index `0` has an invalid tag.
> 1. **Access lower level of memory hierarchy**. Load into cache entry `0` a block's worth of data from memory starting @ address `0xFE0` (`0b1111 1110 0000`). Write the tag `0xFE`. Mark valid bit. Unset dirty bit.
> 1. **Read**. Read byte in cache block at offset `0b10` and return to processor.
>

> **Note:** 2. Store byte @ `0x61C`. Cache miss.
>
> Address `0x61C` in binary: `0b0110 0001 1100`
>
> * Tag: `0b01100001`, or `0x61`
> * Index: `0b11`, or `3`
> * Offset: `0b00`
>
> 1. **Cache Miss**. The entry at index `3` has an invalid tag.
> 1. **Access lower level of memory hierarchy**. Load into cache entry `3` a block's worth of data from memory starting @ address `0x61C` (`0b0110 0001 1100`). Write the tag `0x61`. Mark valid bit. Unset dirty bit.
> 1. **Write**. Write byte in cache block at offset `0b00`. Set dirty bit.

> **Note:** 3. Load byte @ `0x61B`. Cache miss.
>
> Address `0x61B` in binary: `0b0110 0001 1011`
>
> * Tag: `0b01100001`, or `0x61`
> * Index: `0b10`, or `2`
> * Offset: `0b11`
>
> 1. **Cache Miss**. The entry at index `2` has an invalid tag.
> 1. **Access lower level of memory hierarchy**. Load into cache entry `2` a block's worth of data from memory starting @ address `0x618` (`0b0110 0001 1000`). Write the tag `0x61`. Mark valid bit. Unset dirty bit.
> 1. **Read**. Read byte in cache block at offset `0b11` and return to processor.
>

> **Note:** 4. Load byte @ `0xCAD`. Cache miss.
>
> Address `0xCAD` in binary: `0b1100 1010 1101`
>
> * Tag: `0b11001010`, or `0xCA`
> * Index: `0b11`, or `3`
> * Offset: `0b01`
>
> 1. **Cache Miss**. While the entry at index `3` is valid, its tag `0x61` does **not** match the provided tag `0xCA`.
> 1. **Access lower level of memory hierarchy**. The existing valid block at cache entry `3` must be replaced. Its dirty bit is set, so write this block to memory and replace it with a block's worth of data from memory starting @ address `0xCAC` (`0b1100 1010 1100`). Write the tag `0xCA`. Mark valid bit. Unset dirty bit.
> 1. **Read**. Read byte in cache block at offset `0b01` and return to processor.
>

Contrast this direct-mapped cache walkthrough with the one for [fully associative caches](#sec-fa-walkthrough):

* Identification of a cache hit occurs by checking **exactly one tag**: the tag at the indexed cache entry.
* Memory accesses 2 and 3 create cache entries in cache entries `3` and `2`, respectively; these cache entries share the same tag. However, the blocks in these entries have different **block addresses**.
* Memory access 4 still incurred a block replacement (and a cache write-back) even though the cache was not filled. The cache entry at index `3` was occupied by a block with a different tag.

### Direct Mapped: Hardware and Performance

Implementing a direct-mapped cache in hardware is much simpler than the fully associative cache.

* Because the block can only be in one location, on a cache hit we need just one comparator to check the tag in the target line (and one mux to get said tag). We no longer need one comparator per cache block/entry.
* Because the index is now used to select the location of the block in the cache, it is not encoded into the bits of the tag. This reduces the width of each tag, thereby reducing the overhead per cache entry.

![Hardware block diagram of a direct-mapped cache. A 32-bit address is broken into tag, index, and offset. Arrows connect the three fields of the address to where they are used in the memory space diagram to depict index selection, tag check, and data output path.](https://notes.cs61c.org/content/caches-ii/images/hardware-direct-mapped-cache.png)

*Hardware implementation of a direct-mapped cache.*

## Set-Associative Cache

### Learning Outcomes

* Using address terminology, describe how to find a block in a set-associative cache: tag, index, and offset.
* For a given pattern of memory accesses to a set-associative cache, identify if each memory access is a cache hit or cache miss.
* Contrast set-associative caches with direct-mapped and fully associative caches.

> **Note**: 🎥 Lecture Video: Set-Associative Caches
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 27.1 - Caches IV: Set-Associative Caches”<https://www.youtube.com/embed/B4XiuH0kdEk>

>

> **Note**: 🎥 Lecture Video: Set-Associative, Line Replacement
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 25.3 - Caches IV: Block Replacement with Example”<https://www.youtube.com/embed/a-ejTer1Ijg>

>
> 7:00 onwards
>

### Placement Policy

> **Note:** _Set Associative_ placement policy
>
> A block can be placed in a restricted set of locations in the cache.
>

A **set** is a group of blocks in the cache. A block is first mapped onto a set, and then the block can be placed anywhere within that set.

A cache is **N-Way Set Associative** if sets of N cache blocks are assigned a unique index. The **associativity** of a cache is therefore the number of slots (i.e., **ways**) assigned to each indexed set. fig-sa-2way-small is a 16-byte, 2-way set-associative cache with 4B blocks.

![Small 2-way set-associative cache table showing set 0 as the first two cache lines and set 1 as the second two cache lines.](https://notes.cs61c.org/content/caches-ii/images/sa-2way-small.png)

*A 16-byte, 2-way set-associative cache with 4B blocks.*

> **Tip:** Quick check
>
> In fig-sa-2way-choice, which mapping represents a 32B **2-way** SA Cache with 4B blocks?
>

![Set-associative cache table with 8 cache lines and 2 sets (labeled A). The example highlights two candidate ways within one indexed set for placement choice (labeled B).](https://notes.cs61c.org/content/caches-ii/images/sa-2way-choice.png)

*A 16-byte, 2-way set-associative cache with 4B blocks.*

>
> * **A.** Two sets of four blocks
> * **B.** Four sets of two blocks
>

> **Note:** Show Answer
>
> **B.** Four sets of two blocks.
>
> * "2-way" means there are **two blocks** per set.
> * If the cache is 32B in capacity with 4B blocks, then there are eight blocks total.
> * If each set has two blocks, then there are **four sets** total.

> **Tip:** Quick Check
> Do blocks in set-associative caches need a valid bit? Do sets in set-associative caches need a valid bit?

> **Note:** Show Answer
>
> In all cache types, the valid bit is used to check if the **tag** of a block is valid (and therefore that the block contains valid data for this program). Since there is one tag per block, all **blocks** need a valid bit. Setting a valid bit at the set level wouldn't tell us if the individual blocks (ways) within the set are valid.

### Identification

Determining a cache hit in a set-associative cache works similarly to the process in direct-mapped caches, because the data can only be stored at one **index**. However, now the index has multiple slots (i.e., **ways**).

As an example, we can connect the 12-bit memory address in fig-sa-2way-address to the set-associative cache in fig-sa-2way-valid (below).

![Memory address split for 2-way set-associative cache into fields: tag at bits 11 through 4, index at bits 3 through 2, and block offset at bits 1 through 0.](https://notes.cs61c.org/content/caches-ii/images/sa-2way-address.png)

*For a set-associative cache, the memory address is split into **three** fields: the tag, the index, and the offset. For the cache in fig-sa-2way-valid, a 12-bit memory address is split into an 8-bit tag, a 2-bit index, and a 2-bit offset.*

Notes:

* In a set-associative cache, the **index** is used to select the **set**.
* In a set-associative cache, the **tag** is the upper bits of the address, excluding the bits for the index and the offset. The tag is used to check the cache block.
* As with all caches, the **offset** is the portion of the address needed to describe the byte offset within a block. These are always the lowest bits of the memory byte address.
* The **block address** is the tag concatenated with the index.
* While this memory address may seem identical to the [address figure](#fig-dm-address) discussed in our [direct-mapped cache section](#sec-direct-mapped), we note that the cache in fig-sa-2way-valid is **twice** as large as the [direct-mapped cache figure](#fig-dm-valid).

### Replacement Policy

> **Tip:** Quick Check
>
> For set-associative caches, what replacement policies can be implemented? Select all that apply.
>
> * **A.** Least Recently Used
> * **B.** Most Recently Used
> * **C.** FIFO
> * **D.** Random
> * **E.** None of the above

> **Note:** Show Answer
>
> **A, B, C, D**.
>
> On a cache miss, set-associative caches must determine which block to replace **within the set**. All replacement policies now occur within each set of blocks.
>
> Like with fully associative caches, most set-associative caches implement LRU, FIFO, or random replacement (within the set). "Most recently used" is possible, but since it contradicts temporal locality, such a policy is not useful in practice.

### Write Policy

> **Tip:** Quick Check
>
> For set-associative caches, what write policies can be implemented?
>
> * **A.** Write-through
> * **B.** Write-back
> * **C.** Both A and B
> * **D.** None of the above

> **Note:** Show Answer
>
> **C**. both A and B.
>
> All cache associativities can support either write-through or write-back policies. Again, _placement_ policy does not impact our choice of _when_ writes to memory happen.

### Walkthrough

The following animation traces through four memory accesses to a 12-bit address space on our 32B, 2-way set-associative cache with 4B blocks. Assume a write-back policy. Assume the cache starts out [cold](#sec-cache-temperatures), like in fig-sa-2way-valid.

![Table showing cold 2-way set-associative cache with 4 sets. Each cache line has a valid and dirty bit.](https://notes.cs61c.org/content/caches-ii/images/sa-2way-valid.png)

*A [cold](#sec-cache-temperatures) snapshot of a 32B, 2-way set-associative cache with 4B blocks and a dirty bit for write-back.*

> 🎥 Official Lecture Video (YouTube): "Slides walking through four memory accesses with a 2-way set associative cache in this section. Access [original Google Slides](https://docs.google.com/presentation/d/1Wi_d703PYdJgahH0bjxTKVvwT6KQ0dCFLZF7q6O0e9o/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vQwW0AI7yiWfn0L5EVQQOVNbs6ke7nQDHkKwM7CHQ-IRMSnOn-88QXC9LCTtORDQmWLXp9wK_Vd_U0b/pubembed?start=false&loop=false>

> **Note:** 1. Load byte @ `0xFE2`. Cache miss.
>
> Address `0xFE2` in binary: `0b1111 1110 0010`
>
> * Tag: `0b11111110`, or `0xFE`
> * Index: `0b00`, or `0`
> * Offset: `0b10`
>
> 1. **Cache Miss**. No valid tags in the set with index `0` match `0xFE`.
> 1. **Access lower level of memory hierarchy**. Replace the least recently used block in the set with index `0` (here, could be either since cache is cold). Load in a block's worth of data from memory starting @ address `0xFE0` (`0b1111 1110 0000`). Write the tag `0xFE`. Mark valid bit. Unset dirty bit.
> 1. **Read**. Read byte in cache block at offset `0b10` and return to processor.
>

> **Note:** 2. Store byte @ `0x61C`. Cache miss.
>
> Address `0x61C` in binary: `0b0110 0001 1100`
>
> * Tag: `0b01100001`, or `0x61`
> * Index: `0b11`, or `3`
> * Offset: `0b00`
>
> 1. **Cache Miss**. No valid tags in the set with index `3` match `0x61`.
> 1. **Access lower level of memory hierarchy**. Replace the least recently used block in the set with index `3` (here, could be either since cache is cold). Load into cache entry `3` a block's worth of data from memory starting @ address `0x61C` (`0b0110 0001 1100`). Write the tag `0x61`. Mark valid bit. Unset dirty bit.
> 1. **Write**. Write byte in cache block at offset `0b00`. Set dirty bit.

> **Note:** 3. Load byte @ `0x61B`. Cache miss.
>
> Address `0x61B` in binary: `0b0110 0001 1011`
>
> * Tag: `0b01100001`, or `0x61`
> * Index: `0b10`, or `2`
> * Offset: `0b11`
>
> 1. **Cache Miss**. No valid tags in the set with index `2` match `0x61`.
> 1. **Access lower level of memory hierarchy**. Replace the least recently used block in the set with index `2` (here, could be either since cache is cold). Load into cache entry `2` a block's worth of data from memory starting @ address `0x618` (`0b0110 0001 1000`). Write the tag `0x61`. Mark valid bit. Unset dirty bit.
> 1. **Read**. Read byte in cache block at offset `0b11` and return to processor.
>

> **Note:** 4. Load byte @ `0xCAD`. Cache miss.
>
> Address `0xCAD` in binary: `0b1100 1010 1101`
>
> * Tag: `0b11001010`, or `0xCA`
> * Index: `0b11`, or `3`
> * Offset: `0b01`
>
> 1. **Cache Miss**. No valid tags in the set with index `3` match `0xCA`.
> 1. **Access lower level of memory hierarchy**. Replace the least recently used block in the set with index `3`; here, it is the **invalid** block. Replace the invalid block with a block's worth of data from memory starting @ address `0xCAC` (`0b1100 1010 1100`). Write the tag `0xCA`. Mark valid bit. Unset dirty bit.
> 1. **Read**. Read byte in cache block at offset `0b01` and return to processor.
>

Contrast this set-associative cache walkthrough with the one for [direct-mapped caches](#sec-dm-walkthrough):

* Identification of a cache hit occurs by checking **M tags** in an M-way set associative cache: each of the tags for the M blocks in the set.
* Memory accesses 2 and 3 create cache entries in cache entries `3` and `2`, respectively; these cache entries share the same tag. However, the blocks in these entries have different **block addresses**.
* Memory access 4 did **not** incur a block replacement/memory write. Because there are two ways in a set, the existing block in the set with index `3` was not replaced. At the end of memory access 4, the set with index `3` is full.

### Associativity: A Discussion

We illustrate in fig-tio-address the relationship between block address, tag, index, and offset.

![Address decomposition table showing memory address in bytes. The block address is split into tag and index, and the remaining part of the address is the block offset. Tag is used to connect cache to memory, index is used to select the cache block for placement in cache, and the byte offset specifies the byte within the cache block.](https://notes.cs61c.org/content/caches-ii/images/tio-address.png)

*A (byte-addressed) memory address can be decomposed into a **block address** and a **block offset**. For direct-mapped caches and set-associative caches, the block address can be further divided into a tag and an index. Fully associative caches have no index field.*

Notes:

* Fully associative caches have no index field; the block address _is_ the tag.
* In direct-mapped caches and set-associative caches, the **index** is the lower bits of the block address used to select the set.
* The tag is compared against every block's tag in the set.
* The **offset** is the address of the desired data within the block.

> **Tip:** Quick check
>
> Using set-associativity terminology, what is a fully associative cache with M blocks?

> **Note:** Show Answer
>
> A fully associative cache can have blocks placed anywhere in the cache. Put another way, an M-block fully associative cache is an **M-way** set-associative cache, where M is the number of blocks in the cache.

> **Tip:** Quick check
>
> Using set-associativity terminology, what is a direct-mapped cache with M blocks?

> **Note:** Show Answer
>
> A direct-mapped cache can have each block placed exactly in one location in the cache. Put another way, an M-block direct-mapped cache is a **one-way** set-associative cache, where M is the number of sets in the cache, and each set has one block.

![Placement-policy spectrum chart from fully-associative cache to direct mapped cache with set-associative cache in between. Fully associative cache is labeled as putting a new block anywhere in the cache. Set-associative cache is labeled as putting a new block in one of N places, called sets. Direct mapped cache is labeled as putting a new block in one specific place.](https://notes.cs61c.org/content/caches-ii/images/placement-policies.png)

*The spectrum of cache placement policies, with set-associative as the in-between approach.*

We are finally ready to revisit the tradeoffs of design choices. Below, placement policy is determined by choice of associativity.

> The official notes embed the content of another section here (#sec-cache-design-policy); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/caches-ii/>

> **Tip:** Set-associative caches
>
> Set-associative caches are a good middle ground for placement policies.
>
> * A small degree of associativity balances the good parts of fully associative caches (i.e., better performance by reducing [conflict misses](#sec-cache-misses)) with good parts of direct-mapped caches (simpler hardware). 8-way set associative caches are used in first-level caches in modern hardware.
> * Higher associativity reduces the [miss rate](#sec-cache-misses); see measurements in a [later section](#sec-higher-associativity).
>

## Summary

### And in Conclusion$\dots$

**Replacement policies**:

* For direct-mapped caches, each block of memory maps to one specific block in our cache. On a cache miss, if there is data present in that cache block, then we must evict the block to make room for our new data.
* For non-direct-mapped caches, we can choose one of multiple cache blocks to place our new data. When our cache is full, we will have to decide which block to evict to make space for the new data. Block Replacement policies decide which block should be replaced.
    * Least recently used (LRU)
    * First-in, first-out (FIFO)
    * Random

> The official notes here embed content from another section (#tab-cache-replacement); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/caches-ii/>

**Write policies**:

> The official notes here embed content from another section (#tab-cache-write); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/caches-ii/>

<!--

### And in Conclusion$\dots$

We use caches to make our access to data faster. When working with main memory (RAM), the
main problem faced is the fact that access to the main memory is very slow. In fact, modern
processors take about 100 instruction cycles or more to access the main memory, meaning
memory accesses become the bottleneck of our programs. Caches help fix this problem for us–
they hold a portion of the data in main memory that we might access again later on. They are
closer to the processor in the memory hierarchy, and thus accessing a cache is much faster than
accessing the main memory.

:::{embed} #fig-von-neumann-cache
:::

As seen above, the access to cache is the middle step between the CPU asking for a memory bit,
and the actual main memory access - if the data is not found in the cache, only then is main
memory accessed. This way unnecessary trips to main memory are avoided. One important detail
is that caches are much smaller in size than main memory - this is why we have to be efficient in
what we hold in caches.

When we are saving data in caches, we need to be as efficient as possible. In order to do this, we
make use of locality. We have two different kinds of locality to consider.

* **Temporal Locality**: If we have accessed a piece of information recently, it is possible that we
will access it again. So, we hold this data in the cache.
* **Spatial Locality**: If we have accessed a memory location recently, it is probable that we will
access the neighboring addresses as well. So, we also keep the neighboring addresses within
the cache. An example is array accesses - if we access the 0th element of an array, it is probable
we will also access the 1st one.

#### Understanding T/I/O

Note that caches hold the data in blocks that have a size equal to the block size of the cache. When
working with caches, we have to be able to break down the memory addresses we work with to
understand where they fit into our caches. There are three fields:

* **Tag**: Used to distinguish different blocks that use the same index.

Number of Tag Bits = (# bits in memory address) - Index Bits - Offset Bits

* **Index**: The set that this piece of memory will be placed in.
Number of Index Bits = log2
(# of Indices)
* **Offset**: The location of the byte in the block.
Number of Offset Bits = log2
(Block Size)

Given these definitions, the following is true:
log2
(memory size) = # memory address bits = # tag bits + # index bits + # offset bits
Another useful equality to remember is:
cache size = block size ∗ num b

#TAG INDEX OFFSET LAYOUT

As seen above, the tag bits are to the left (most significant), the index bits are in the middle, and
the offset bits are to the right (least significant).
-->

### Textbook Readings

P&H 5.1-5.4, 5.8, 5.9, 5.13

### Additional References

* [Cache Flowchart](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/caches.pdf)

Amazing Illustrations by Ketrina (Yim) Thompson: [CS Illustrated](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2009/EECS-2009-79.html) Cache Handouts

* [Cache Basics](https://csillustrated.berkeley.edu/PDFs/posters/cache-1-basics-poster.pdf)
* [Cache Associativity](https://csillustrated.berkeley.edu/PDFs/posters/cache-3-associativity-poster.pdf)
* [Cache Misses](https://csillustrated.berkeley.edu/PDFs/posters/cache-2-misses-poster.pdf)

### Exercises

Check your knowledge!

#### Short Exercises

**Official practice (think for yourself first, then expand the solution to compare)**
**True/False**: We cannot use a 1KB cache in a 32-bit system because it is too small and cannot contain all possible addresses.

<details>
<summary>Solution (official)</summary>

**False.**

</details>

**Official practice (think for yourself first, then expand the solution to compare)**

1. **True/False**: For the same cache size and block size, a 4-way set associative cache will have fewer index bits than a direct-mapped cache.

<details>
<summary>Official Solution</summary>

**True.** A direct-mapped cache needs to index every block of the cache, whereas a 4-way set associative cache needs to index every set of 4 blocks. The 4-way set associative cache will have 2 fewer index bits than the direct-mapped cache.

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

2. **True/False**: Decreasing block size to increase the number of blocks held by the cache improves the program speed for all programs.

<details>
<summary>Official Solution</summary>

**False.** Similar to the previous question, the impact depends on the program. If a program iterates through contiguous memory (like an array), having larger block sizes with fewer blocks may be beneficial as each block contains more contiguous data. For instance, if Cache A has 10 blocks and a block size of 8 bytes while Cache B has 20 block and a block size of 4 bytes, and we loop through an array of 80 characters, Cache A will experience 10 cache misses and 70 hits, while Cache B will have 20 misses and 60 hits.

</details>