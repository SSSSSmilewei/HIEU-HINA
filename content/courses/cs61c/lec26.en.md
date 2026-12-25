> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Library Analogy

### Learning Outcomes

* Build a working library analogy for memory caches.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 24.2 - Caches I: Library Analogy”<https://www.youtube.com/embed/Daj8eXa1mA0>

>

In this chapter, we focus on the concept of **memory** and discuss how memory design is critical to computer performance. In the figure below, we focus on how the two components **cache** and **memory** interact.

> The official notes here embed content from another section (#fig-great-idea-new-school); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/caches-intro/>

To jog your memory (hehe), let’s revisit the computer organization diagram from [a much earlier section](/courses/cs61c/learn/lec09#learning-outcomes-1). As we will see in this chapter, the real situation is more complex than this diagram; we want to insert **cache** somewhere. But how?

> The official notes embed content from another section here (#fig-von-neumann); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/caches-intro/>

### The Library: A Memory Analogy

To understand caches, a good analogy is helpful.[^ok-boomer] Let's revisit the old-school way of finding a book in a large library.

[^ok-boomer]: We know that most libraries today have electronic catalogs, and searching is just some kind of internet search using appropriately mapped keys and tables. Our analogy considers the era before electronic catalogs—the card catalog, where you had to turn a giant card wheel to find a book's location (in linear time).

Suppose you are a Cal student and you want to find a book in the Main Library, or rather the [Main Stacks](https://www.lib.berkeley.edu/visit/main-stacks). Your search has two phases:

1. **Look up the large card catalog**. The library catalog[^ok-boomer] is a huge catalog that maps book titles/authors to call numbers (for example, the [Dewey Decimal Classification](https://en.wikipedia.org/wiki/Dewey_Decimal_Classification)).
2. **Check out the book**. Make a round trip, walk to the Main Stacks, retrieve the desired book, check it out with the librarian, and walk back to your desk.

#### Why Is Large-Capacity Storage Slow?

A larger library exacerbates both kinds of latency: a large library has a huge catalog, making lookup time longer. In addition, a large library physically holds more books, so you have to walk farther on your round trip to retrieve a book.

Just as the library is a huge “storage” for all books on campus, electronic memory has the same problem. Memory latency is also exacerbated by the technology used (e.g., SRAM, DRAM, and disk, see [the additional subsection below](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-storage)).

> **Tip:** The goal of the memory hierarchy.
> We want a **large** and **fast** memory. Although this is impossible in theory, in practice we want to create the **illusion** that we can access a large-capacity memory as quickly as we access a very small memory. On the surface, we must appear to be accessing a truly large memory—as large as we can physically achieve—but at a speed as fast as the smallest component—registers. Can we achieve this? Let's take a look.

### The Library (Continued): Book Reports and Desks

How do you use library books to write a report? In practice[^ok-boomer-2], you will try to minimize the number of round trips to the main stacks as follows:

[^ok-boomer-2]: In today's practice, you most likely also won't go to a physical library, but will use the available electronic library resources. But please play along with our setup here. Assume your first step is to go to the library.

1. Search the catalog and find a book.
1. Check out the book from the main stacks (i.e., complete the round-trip walk)
1. Put the book on your desk. You find a desk inside the library, near the main stacks.
1. If you need more books, repeat this process and add a new book to your desk. This is the process of **locality**: for now, do not return the previous books, because you may need them again soon.

Assume there is a certain limit to the number of books you can spread out and open on your desk—say, ten.[^librarian] In a few cases, you need the 11th or 12th book, and you can go get it, but most of the time, your data “working set” is very efficient. The time it takes you to reach out and get a book on your desk is far shorter than the time it takes you to go to the main stacks and read that book. If your desk is smaller (such as those in HP Auditorium or Wheeler auditorium), you cannot keep as many books locally on your desk, and you will have to make round trips to the main stacks more frequently.

[^librarian]: Assume the librarian comes over and says you cannot stack books, or something like that.

The key part of this analogy is your **desk**, which is located inside the library, near the main stacks but not in the main stacks. The desk is your **memory cache**: it is a local, fast, and _smaller_ way to access the books you need immediately. The main stacks are **main memory**—they hold all possible books, but retrieving books from there incurs a higher cost. The set of ten books on your desk is enough to reasonably write most of the report, even though ten books make up only 0.00001% of the collection in the main stacks (and all UC Berkeley libraries).

> **Warning:** The cache contains copies of data from main memory
>
> This library analogy has a caveat: unlike books in a library, the memory cache operates on **copies** from main memory. We will revisit this caveat when we formally define a memory cache.

## Revisiting the Memory Hierarchy

### Learning Outcomes

* Define the key components of the memory hierarchy: processor, cache, memory, disk.

> **Note:** 🎥 Lecture video: Memory Hierarchy
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 24.3 - Caches I: Memory Hierarchy" <https://www.youtube.com/embed/7Lk5UacJeYA>

>

<!-- :::{figure} images/principle-of-locality-memory-hierarchy-pyramid.png
:label: fig-principle-of-locality-memory-hierarchy-pyramid-2
:width: 50%
:alt: "Pyramid-style memory hierarchy diagram from smallest fastest level near the CPU to largest slowest storage, illustrating temporal and spatial locality across registers, caches, DRAM, and disk."
The memory hierarchy.
::: -->

> **Warning:** Review the memory hierarchy
>
> Review our current assumptions about [memory](/courses/cs61c/learn/lec09#memory-hierarchy): assume there is a processor, registers, and memory.
>

> Ideally, one would want to have an unlimited memory capacity, so that any particular … word would be immediately available. … We … have to admit that it is possible to construct a memory hierarchy in which each level has a larger capacity than the previous level but is slower to access.
> 
> — “Preliminary Discussion of the Logical Design of an Electronic Computing Instrument” (1946)

### The Memory Wall

Although hardware performance continues to improve, there remains a persistent and ever-widening gap between improvements in processor hardware and improvements in memory/device interconnect (that is, the **processor-DRAM gap**, or simply the **memory gap**).[^att] The “**memory wall**”[^wulf-mckee] imposes a significant limit on the performance of many modern workloads, especially in the field of AI.[^arxiv]

[^wulf-mckee]: Wm A. Wulf, Sally A. McKee. "Hitting the Memory Wall: Implications of the Obvious." ACM SIGARCH 1994. DOI: [10.1145/216585.216588](https://dl.acm.org/doi/10.1145/216585.216588)
[^att]:  Maurice Wilkes. "The memory gap and the future of high performance memories." ACM SIGARCH 2001. DOI: [10.1145/373574.373576](https://dl.acm.org/doi/abs/10.1145/373574.373576)
[^arxiv]: Amir Gholami et al. "AI and Memory Wall." IEEE Micro Journal 2024. Extended version available on arXiv.DOI: [10.1109/MM.2024.3373763](https://doi.org/10.1109/MM.2024.3373763), [arXiV:2403.14123](https://arxiv.org/abs/2403.14123)

![Time-series graph showing the widening performance gap between processor speed and DRAM access speed over the 30 years from 1980 to 2010.](/learn/cs61c/assets/caches-intro-graph-processor-dram-gap.webp)

*The performance gap between DRAM and CPU.*

By designing a **memory hierarchy**, we can take advantage of a small amount of high-speed hardware without greatly increasing the architectural cost or sacrificing data and storage capacity.

### The Memory Hierarchy Revisited

Previously, we assumed the memory hierarchy had only **two** levels: registers (on the CPU) and memory (DRAM is relatively close, but on a separate chip). Now we continue with the previous [discussion](/courses/cs61c/learn/lec09#memory-hierarchy) about the memory hierarchy.

Here the official notes embed content from another section (#fig-3-memory-hierarchy); it is not duplicated on this site. See the original course notes:<https://notes.cs61c.org/content/caches-intro/>

The mismatch between processor and memory speeds (i.e., the “cautious tango” described [earlier](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-memory-hierarchy)) motivates us to add a new level: **memory cache**, or cache for short. The cache is usually located on the same chip as the CPU and fits into the memory hierarchy as follows:

* **Size**: Smaller than memory, but definitely larger than the 32 registers on our RISC-V processor.
* **Speed**: Uses hardware that is much faster than DRAM (used for main memory) but slower than registers.
* **Cost**: Uses more expensive hardware than DRAM.

Below main memory there are additional levels: **disk** is a huge level (literally huge).

> **Tip**: The levels of the memory hierarchy contain copies of data in lower levels
> Just as the cache contains a **copy** of some data in main memory, main memory contains a **copy** of data on disk. Different levels use different methods to “synchronize” these copies.

+++ {"label": "block-hierarchy-management"}
Data moves between different levels of the memory hierarchy in different ways:

* **Registers and memory**: Managed by the compiler. Load and store instructions move data in and out.
* **Cache and memory**: Managed by cache controller hardware. We will describe the high-level operation but leave the implementation to a later course.
* **Memory and disk**: Managed by the operating system and special hardware through [virtual memory](/courses/cs61c/learn/lec36#learning-outcomes), a concept we will discuss later. It is also managed by the programmer/user through files and file streams.
+++

To summarize, what we are after is the illusion of “very large and fast memory”:

* We make memory **fast** by using a hierarchy, in which higher levels use faster, smaller, and more expensive hardware and are physically closer to the processor.
* We make memory **large** by exploiting the principle of **locality**: “cache” the “right” data in higher levels and delegate the storage of more data to lower levels. The lowest level contains all available data (though nowadays we do not go all the way down to disk, but stop at SSD).

If needed, we review [Jim Gray’s analogy](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-memory-hierarchy), which concerns the time to access data in registers, cache, main memory, and disk.

> Here the official notes embed content from another section (#fig-3-locality); it is not reproduced on this site, see the original course notes: <https://notes.cs61c.org/content/caches-intro/>

### Multilevel Cache

You may have noticed that the [memory hierarchy diagram](/courses/cs61c/learn/lec09#memory-hierarchy) contains multiple caches labeled Level 1, Level 2, and Level 3. A computer can have multiple caches, where each cache is a **copy** of data from a lower level in the memory hierarchy.

Consider Apple’s A14 Bionic chip, which we introduced [earlier](/courses/cs61c/learn/lec16#learning-outcomes):

> Here the official notes embed content from another section (#fig-apple-a14); it is not reproduced on this site, see the original course notes: <https://notes.cs61c.org/content/caches-intro/>

The L2 cache is located on the integrated circuit, usually adjacent to the CPU. The System Level Cache labeled in the figure is most likely an L3 cache, shared by multiple CPU cores.[^system-level-cache]

[^system-level-cache]: In this course, we do not discuss L3 caches much. See [Wikipedia](https://en.wikipedia.org/wiki/CPU_cache).

> **Tip**: IMEM and DMEM are caches!
>
> The L1 cache is usually embedded as two parts: **L1i** (instruction memory) and **L1d** (data memory). They are **exactly** the IMEM and DMEM blocks on our [RISC-V datapath](/courses/cs61c/learn/lec20#learning-outcomes-1)!

1. **L1 cache** (L1$[^cash-money]): usually embedded directly on the CPU, so it is not labeled in the figure above.  
    * Size: tens or hundreds of [KiB](/courses/cs61c/learn/lec07#learning-outcomes-3).
    * Hit time (see [Cache terminology](/courses/cs61c/learn/lec27#learning-outcomes)): completed within one clock cycle or less.
    * Miss rate (see [Cache terminology](/courses/cs61c/learn/lec27#learning-outcomes)): 1-5%
2. **L2 cache** (L2$): located on the integrated circuit, usually adjacent to the CPU.
    * Size: tens or hundreds of MiB.
    * Hit time: a few clock cycles
    * Miss rate: 10-20%

[^cash-money]: The notation of using `$` to represent a cache is a Berkeley innovation. Not me :-)

#### Demo

To view the sizes of different components in the memory hierarchy on a Linux-based machine, we can use `df` and `sysctl`. The following commands were run on a Mac OS X machine.

To determine the **disk size**, use `df`. By default, it displays in blocks (for example, lines); use the `-h` option for IEC prefixes (binary), and use the `-H` option for decimal prefixes.

```bash
$ df -h
Filesystem        Size    Used   Avail Capacity iused ifree %iused  Mounted on
/dev/disk3s1s1   460Gi    17Gi    38Gi    31%    427k  395M    0%   /
devfs            215Ki   215Ki     0Bi   100%     744     0  100%   /dev
...
$ df -H 
Filesystem        Size    Used   Avail Capacity iused ifree %iused  Mounted on
/dev/disk3s1s1    494G     18G     40G    31%    427k  395M    0%   /
devfs             220k    220k      0B   100%     744     0  100%   /dev
...
```

To determine the **cache size** and **memory size**, use `sysctl`. Since this command lists all properties of the system kernel, we will pipe the output to `grep` to get what we need. The default units for memory and cache are bytes.

```bash
$ sysctl -a | grep hw.memsize
hw.memsize: 25769803776
hw.memsize_usable: 25143640064
$ sysctl -a | grep "hw.l.*size"
hw.l1icachesize: 131072
hw.l1dcachesize: 65536
hw.l2cachesize: 4194304
```

**Official exercise (think it through yourself first, then expand the solution to compare)**

In the demo above, what is the L2 cache size in bytes?

* **A.** 2 MB
* **B.** 2 MiB
* **C.** 4 MB
* **D.** 4 MiB
* **E.** 4 GB
* **F.** 4 GiB
* **G.** Other

<details>
<summary>Official Solution</summary>


**D**.

$$
\begin{aligned}
4194304 \text{ B} &= 2^{(\log_2{4194304})} \text{ B} = 2^{22} \text{ B} \\
&= 4 \cdot 2^{20} \text{ B} = 4 \text{ MiB}
\end{aligned}
$$

</details>

### Storage

> **Warning**: This content is not within the exam scope, but...
>
> Understanding this section helps you understand your computer.

> **Note**: 🎥 Lecture video: Storage
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 28.1 - OS & Virtual Memory Intro: Intro”<https://www.youtube.com/embed/wyIVDnsG8g0>

>

> **Note**: 🎥 Lecture video: Actual CPU
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 27.4 - Caches IV: Actual CPUs”<https://www.youtube.com/embed/isEHXkkPtE4>

>

> **Note**: 🎥 Lecture video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 29.2 - Virtual Memory I: Physical Memory and Storage”<https://www.youtube.com/embed/MJwBmN8L2Lo>

>

> 🎥 Official lecture video (YouTube): “Slides that explain storage and the memory hierarchy step by step. Visit [original Google Slides](https://docs.google.com/presentation/d/1dzVr8fWAnCVh8wSvONkBmx_bPnelngBnay_Mark2vT0/edit?usp=sharing)”<https://docs.google.com/presentation/d/e/2PACX-1vR4TRAAB71WlQqQUetxcAhTBdq7QfT0xqjMlLU-qT0OH5GTiGZEUPqLNrroMw6Dg2ERrOyPfnJHIu2y/pubembed?start=false&loop=false>

A written version is coming soon, but not that soon. For now, please first learn about the following technologies:

* Caches use SRAM (Static Random Access Memory).
* Main storage is memory. The technology used is DRAM (Dynamic Random Access Memory), commonly called RAM.
* Secondary storage is disk. The technology used is SSD (Solid State Drive), although magnetic disks (hard drives) were also common in the past.

## Average Memory Access Time (AMAT)

### Learning Outcomes

* Define hit rate, hit time, miss rate, and miss penalty.
* Use the Average Memory Access Time (AMAT) formula to compare multilevel cache designs.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 27.3 - Caches IV: Average Memory Access Time (AMAT)" <https://www.youtube.com/embed/pCZUG0TzwjE>

>

Since performance is the main reason for adopting a memory hierarchy, it is very important to measure the time required to handle a hit or a miss. Therefore, we define the following terms in tab-cache-terminology:

| Access outcome | Rate | Time |
| :-- | :-- | :-- |
| **Cache hit** | **Hit rate**: the fraction of accesses that hit in the cache. | **Hit time**: the time (latency) to access the cache memory, including the time needed to determine whether the access is a hit or a miss. |
| **Cache miss** | **Miss rate**: 1 - hit rate. | **Miss penalty**: the time required to replace a line with the corresponding line from a lower level in the memory hierarchy. |

Because the cache is smaller and built from faster storage components, the hit time will be much less than the miss penalty, and the miss penalty includes the time required to access the next level in the hierarchy.

### Average Memory Access Time

The time to access data on both hits and misses affects performance. Designers sometimes use **average memory access time** (AMAT) to compare cache designs. From P&H 5.4:

> Average memory access time is the average time to access memory while accounting for both hits and misses and their different access frequencies.

$$

\text{AMAT} = \text{Hit Time} + \text{Miss Rate} \times \text{Miss Penalty}
$$

This course will use the following assumptions:

* On a **cache miss**, the total time to retrieve data is the hit time **plus** the miss penalty.
* The miss rate of a lower-level cache (e.g., L2) is the fraction of misses in a higher-level cache (e.g., L1) that _also_ miss in that lower-level cache.

**Official Exercises (think it through on your own first, then expand the solution to check your answer)**

Consider the memory hierarchy design in fig-amat-l1-only:

![A rectangle representing a CPU with an L1 cache and a processor. Blue arrows show the processor accessing the L1 cache and returning from the L1 cache on a hit. A second rectangle on the right represents DRAM, which connects to the L1 cache inside the CPU via a green access arrow when there is an L1 cache miss, including a return arrow that incurs a miss penalty because the access goes outside the CPU box.](/learn/cs61c/assets/caches-intro-amat-l1-only.webp)

*A memory hierarchy containing only one L1 cache.*

Cache performance attributes:

* L1 hit time = 1 cycle
* L1 miss rate = 5%
* L1 miss penalty = 200 cycles

What is the average memory access time (AMAT) in cycles?

<details>
<summary>Official Solution</summary>


Using formula eq-amat:

$$
\begin{aligned}
\text{AMAT} &= \text{L1 Hit Time} + \text{L1 Miss Rate} \times \text{L1 Miss Penalty} \\
&= 1 + 0.05 \cdot 200 \\
&= 11 \text{ cycles} \\
\end{aligned}
$$

When a miss penalty is incurred, we _still incur the round-trip hit time_. fig-amat-l1-only-tree illustrates these two cases.


![Probability tree for L1-cache-only, including the AMAT calculation and cycle costs for both hit and miss branches.](/learn/cs61c/assets/caches-intro-amat-l1-only-tree.webp)

*Single-level cache performance analysis. In 95% of cases, we incur a 1-cycle delay for accessing the L1 cache. In 5% of cases, we incur a 201-cycle delay (for accessing the L1 cache and accessing memory).*



</details>

**Official Practice (think it through yourself first, then expand the solution to compare)**

Now, consider inserting an L2 cache into the hierarchy, as shown in fig-amat-l1-l2:

![Two-level memory hierarchy diagram, containing rectangles representing a CPU with an internal L1 cache, an L2 cache, and main memory (DRAM). Access arrows show: between the processor and L1 cache, the L1 cache is accessed with L1 hit time; between L1 and L2 cache, the L2 cache is accessed with L2 hit time; between DRAM and L2 cache, DRAM is accessed with miss penalty.](/learn/cs61c/assets/caches-intro-amat-l1-l2.webp)

*Memory hierarchy with an L1 cache and an L2 cache.*

Cache performance properties:

* L1 hit time = 1 cycle
* L1 miss rate = 5%
* L2 hit time = 5 cycles
* L2 miss rate = 15%
* L2 miss penalty = 200 cycles

What is the average memory access time (AMAT) in cycles?

<details>
<summary>Official solution</summary>


Based on [AMAT assumptions](#average-memory-access-time), the L2 cache miss rate is the fraction of L1 cache misses that _also_ miss in the L2 cache.

We can apply formula eq-amat recursively:

$$
\begin{aligned}
\text{AMAT} &= \text{L1 Hit Time} + \text{L1 Miss Rate} \times \text{L1 Average Miss Penalty} \\
&= \text{L1 Hit Time} + \text{L1 Miss Rate} \times \bigl(\text{L2 Hit Time} + \text{L2 Miss Rate} \times \text{L2 Miss Penalty}\bigr) \\
&= \text{L1 Hit Time} + \text{L1 Miss Rate} \times \bigl(5 + 0.15 \cdot 200\bigr) \\
&= 1 + 0.05 \cdot 35 \\
&= 2.75 \text{ cycles} \\
\end{aligned}
$$

Now, the L1 miss penalty includes both L2 hits and L2 misses, as shown in fig-amat-l1-l2-tree.


![Two-level AMAT probability tree, first branching on L1 hit-miss with a 95% hit rate, then branching on L2 hit-miss with an 85% hit rate. The tree also calculates the latency incurred by accessing the caches.](/learn/cs61c/assets/caches-intro-amat-l1-l2-tree.webp)

*Two-level cache performance analysis. In 95% of cases, we incur a latency of 1 cycle for accessing the L1 cache. In 5% of cases, we miss in the L1 cache. In this L1 miss case, in 85% of cases we incur a latency of 6 cycles (for accessing the L1 and L2 caches). In 15% of cases we incur a latency of 206 cycles (for accessing the L1 cache, L2 cache, and memory).*


</details>

The L1 and L2 cache design is **4 times** as fast as the L1-only cache design!

> **Tip**: Why is the miss rate of L2\$ (usually) higher than the miss rate of L1\$?
>
> The L2 cache often only receives the “difficult” memory accesses (i.e., accesses that miss in the L1 cache).[^mem-access-patterns] In other words, the L1 cache handles most memory access patterns for data with temporal locality. The L2 cache provides better spatial locality to reduce the miss rate. However, since L1 cache data is a subset of L2 cache data, if the memory access pattern jumps among many different addresses, the L2 cache will still miss.
>
> [^mem-access-patterns]: Hashemi et al. "Learning Memory Access Patterns." 2018 [arXiV:1803.02329](https://arxiv.org/abs/1803.02329)
>

### Preview: Cache Optimization

We mentioned that AMAT is used to compare cache designs. The key performance factor for AMAT is the **miss rate**. This can be measured across multiple program benchmarks, each with a different memory access pattern.

In this section, we saw a method to optimize cache performance by introducing **multilevel caches** to reduce the miss penalty.

In this chapter, we will introduce the key principles of cache design. Then, keeping these design principles in mind, we revisit the basic optimization techniques used to improve cache performance.

<!--

To optimize cache performance:

1. Introduce multilevel caches to reduce miss penalty. We just saw this.
1. Get a larger cache. This is limited by cost and physical technology capabilities. Furthermore, bigger caches are slower. We would love for higher caches (like L1 cache) to have a hit time of less than the cycle time.
1. Place lines of the cache in a way that maximizes temporal and spatial locality as needed for the average program.
    1. Larger cache line size to reduce miss rate, but can increase the miss penalty.
    1. Higher associativity to reduce miss rate, but can increase hit time.¡ 

The last group of techniques is the core of **cache design** and placement policies. Up next!
-->

## Summary

### Conclusion$\dots$

#### AMAT (Average Memory Access Time)

Recall that AMAT stands for Average Memory Access Time. This is one way to measure the performance of a cache system. The formula for AMAT is:

$\text{AMAT} = (\text{Hit Time}) + (\text{Miss Rate}) * (\text{Miss Penalty})$

<!--
In a multi-level memory hierarchies (e.g. multi-level caches), we can separate miss rates into two types that we consider for each level.

* **Global**: Calculated as the number of accesses that missed at that level divided by the total number of accesses **to the memory system**.
* **Local**: Calculated as the number of accesses that missed at that level divided by the total number of accesses **to that memory level**.
-->

### Textbook Reading

P&H 5.1-5.4, 5.8, 5.9, 5.13

### Other Reference Materials

* [Cache Flowchart](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/caches.pdf)

Beautiful illustrations by Ketrina (Yim) Thompson: [CS Illustrated](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2009/EECS-2009-79.html) cache lecture notes

* [Cache Basics](https://csillustrated.berkeley.edu/PDFs/posters/cache-1-basics-poster.pdf)
* [Cache Associativity](https://csillustrated.berkeley.edu/PDFs/posters/cache-3-associativity-poster.pdf)
* [Cache Misses](https://csillustrated.berkeley.edu/PDFs/posters/cache-2-misses-poster.pdf)

### Exercises

**Official exercise (think it through yourself first, then expand the solution to compare)**
**True or false**: If a piece of data exists in both the cache and memory, reading it from the cache is faster than reading it from memory.

<details>
<summary>Official Solution</summary>

**Correct.** The cache is smaller and faster than memory.

</details>