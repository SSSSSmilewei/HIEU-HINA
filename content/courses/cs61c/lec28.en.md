> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Cache Misses

### Learning Outcomes

* Define the three types of cache misses: compulsory miss, capacity miss, and conflict miss.
* Explain how conflict miss helps evaluate our cache associativity.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 26.2 - Caches III: Writes, Block Sizes, Misses" <https://www.youtube.com/embed/DiH8xtQeCJA>

>

The classical approach to improving cache behavior is to reduce **miss rates**.

To gain better insights into the causes of misses, we first categorize misses into three categories:

* **Compulsory Miss**: Caused by the first access to a line that has never been in the cache. The very first access to a block _cannot_ be in the cache, so the block must be brought in. Also called cold-start misses or first-reference misses.
* **Capacity Miss**: Caused when the cache cannot contain all the lines needed during the execution of a program. Occur when lines were in the cache, replaced, and later retrieved.
* **Conflict Miss**: Multiple lines compete for the same location in the cache, even when the cache has not reached full capacity. These misses are also called _collision_ misses.

### Categorizing Misses

To categorize misses, we can first run an address trace against a set of caches, then perform the following steps[^thanks-kubi]:

1. First, consider an infinite-size, fully-associative cache. For every miss that occurs now, consider it a **compulsory miss**.

1. Next, consider a finite-sized cache (of the size you want to examine) with full-associativity. Every miss that is not in #1 is a **capacity miss**.

1. Finally, consider a finite-size cache with finite-associativity. All of the remaining misses that are not #1 or #2 are **conflict misses**.

    Conflict misses occur only with **set-associative** or **direct-mapped** caches. Conflict misses are those that occur going from fully associative to, say, 8-way associative, 4-way associative, and so on.

[^thanks-kubi]: Thanks Professor Kubiatowicz for this algorithm.

> **Note:** Non-compulsory misses
>
> In this class, we will only distinguish between compulsory and non-compulsory misses. **Non-compulsory misses** are defined as misses that are not compulsory, i.e., **capacity miss** or **conflict miss**.
>
> You are still required to know the definition of capacity/conflict misses, but you will not be required to classify any specific non-compulsory miss into one of these two subcategories. We will see the nuances of why at the end of this section.
>

> **Tip:** Quick Check 1
>
> Which of the three miss types can occur with fully associative caches?

> **Note:** Show Answer
>
> * Compulsory misses
> * Capacity misses

> **Tip:** Quick Check 2
>
> Which of the three miss types can occur with direct-mapped caches?

> **Note:** Show Answer
>
> * Compulsory misses
> * Capacity misses
> * Conflict misses
>

A slightly more precise definition of **conflict misses** is therefore:

> Misses that would not occur if the cache was fully-associative and had LRU replacement, (with all other noncompulsory misses being capacity).

[^wrl]: Norman P. Jouppi. "WRL Technical Note TN-53: Reducing Compulsory and Capacity Misses." August 1990. [Source](https://bitsavers.org/pdf/dec/tech_reports/WRL-TN-53.pdf)

We will see in the next section that this definition does not precisely hold water for specific memory accesses, but it is sufficient to categorize conflict miss _rates_ in general.

### Conflict misses, in detail

This section is useful if you are still confused about the difference between the two non-compulsory misses: capacity misses and conflict misses. However, the precise details of the example are out of scope.

#### Example

Let's compare the hit patterns of a few cache types.
The below diagram shows the hit/miss pattern of various caches when run on a [Matrix Multiply](/courses/cs61c/learn/lec29#learning-outcomes) Example.

1. FA 1M (Fully Associative, 1 million blocks. This is our "infinite" cache with as many hits as possible)
1. FA 4 blocks (Fully Associative)
1. 2SA 4 blocks (Set Associative)
1. DM 4 blocks (Direct Mapped)

fig-cache-pedantic-misses illustrates each memory access as columns going from left to right. Each column is a hit or a miss in each of the four caches.

![Cache-access sequence graphic marking misses in red and hits in white to contrast miss categories for fully associative cache with 1M blocks, fully associative cache with 4 blocks, 2-way-set-associative cache with 4 blocks, and direct mapped cache with 4 blocks.](/learn/cs61c/assets/caches-iii-cache-pedantic-misses.webp)

*Cache misses are in red, and cache hits are transparent (in white).*

As we go through each of the three cache misses by definition, we realize there is a "fourth" category of misses that we have not covered. See the animation below.

> 🎥 Official Lecture Video (YouTube): "Slides walking through conflict misses for cache in this section. Access [original Google Slides](https://docs.google.com/presentation/d/1nL8eIuc16BVBKdSvs-z3B5huPgI5AHZy3s6wT7nfu4A/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vR259Lvwi0mq_JUcQbeLD7oLLF-ZvFn1PBihG3YMV09mwtIhw0U08XBnmQXHDced7-vGWrc9RTXOc8B/pubembed?start=false&loop=false>

Our current definition of conflict misses assumes that all misses in equivalent FA cache also cause misses in lower associativities. As we see in our example, sometimes we get "conflict hits" because a block that would have been replaced ends up staying in the cache longer. This behavior depends on the chosen replacement policy and the precise ordering of memory accesses.

#### In practice: Conflict miss rates

In practice, computer architects **do not** look at every single instruction to analyze the type of miss. This is expensive and seems unnecessary. Rather, memory access performance is analyzed as aggregate **miss rates** against program benchmarks.

Define the **conflict miss rate** as the total measured miss rate, minus the miss rate due to compulsory misses, minus the fully associative LRU non-compulsory miss rate.

This is the definition that most benchmarkers use for several reasons:

* It is easy to calculate.
* The definition hinges not on the misses of any given memory access, but rather the aggregate misses incurred on our program benchmark across different cache designs.
* This definition truly characterizes what we care about: **how associativity impacts cache performance** via cache misses: not a miss because of cold caches, neither a miss because we maxed out associativity.

For some examples, see our section on [cache optimizations](#learning-outcomes-1).

#### Possible redefinition

This section is out of scope. If we truly wanted to be precise about misses, we _could_ discuss a second definition of conflict misses by memory access:

Define a conflict miss as a miss that would not have happened if the cache was fully associative under at least one "consistent" replacement policy. Define a "consistent" replacement policy as one that keeps all the data in the lower-associativity cache, i.e., any replacement policy such that the data in the fully associative cache is a superset of the data in our target cache. This definition guarantees that we don't have "conflict hits", but also tends to classify misses more as capacity misses than as conflict misses. 

In practice, this second definition is not used. Again, in performance we care more about **average** runtime and **overall** categories of misses. So the first definition is the one you should take away should you strive to evaluate memory access performance.

## Cache Optimizations

### Learning Outcomes

* Consider how to reduce the miss rate and miss penalty components of the average memory access time formula.
* Consider tradeoffs with cache optimizations: block size, cache size, associativity, and multilevel caches.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 26.2 - Caches III: Writes, Block Sizes, Misses"<https://www.youtube.com/embed/DiH8xtQeCJA>

>

The average memory access time formula gives us a framework to present cache optimizations for improving cache performance:

> The official notes here embed content from another section (#eq-amat), which is not duplicated on this site; see the original course notes: <https://notes.cs61c.org/content/caches-iii/>

We can organize basic cache optimizations into how it impacts each of the three terms in this equation:

* Reducing the miss rate
* Reducing the miss penalty
* Reducing the hit time

The cache optimization techniques in this chapter improve performance in one of the above categories, but often come at the cost of hurting other categories. tab-cache-optimizations summaries the complexity and performance benefits.

| Technique | Hit Time | Miss Penalty | Miss rate |
| :-- | :-- | :-- | :-- |
| Larger block size | | – | + |
| Larger cache size | – | | + |
| Higher associativity | – | | + |
| Multilevel caches | | + | |
| Avoiding address translation during cache indexing[^later] | + | | |

[^later]: Read about virtual memory. Coming soon.

We first note that of the [cache design policies](/courses/cs61c/learn/lec27#four-memory-hierarchy-questions), the [replacement policy](/courses/cs61c/learn/lec27#replacement-policy) and [write policy](/courses/cs61c/learn/lec27#write-policy) are not considered common cache optimizations. Rather, in practice caches are almost always designed with LRU (or FIFO) and write-back policies; the other alternatives are not considered reasonable. We thus focus our discussion in this section on other design principles and cache size/capacity.

### Larger Block Size

Larger blocks take advantage of spatial locality and so will reduce compulsory misses. At the same time, larger blocks may be costly for a few reasons, as shown in fig-figurative-block-size:

* **Miss penalty**: With larger blocks, there is more to read from memory on a compulsory miss (and write to memory upon replacement). Larger blocks will increase the miss penalty.
* **Miss rate**: Initially, larger blocks will reduce miss rate because they improve **spatial locality**. Larger blocks reduce the number of blocks in the cache, so larger blocks may increase conflict misses and even capacity misses if the cache is small. Put another way, having fewer blocks can compromise **temporal locality** and (at some inflection point) increase the miss rate.
* **AMAT**: Because AMAT incorporates both of these components, increasing the block size past a certain point can _increase_ AMAT.

![Three conceptual trend graphs compare miss penalty, miss rate, and AMAT versus block size. The miss-penalty graph rises with block size, the miss-rate graph decreases at first and then increases for larger blocks, and the AMAT graph decreases initially before rising again.](/learn/cs61c/assets/caches-iii-figurative-block-size.webp)

*While larger blocks can initially reduce miss rate because they improve spatial locality, they also reduce the number of blocks in the cache and can compromise temporal locality. Past a certain point, average memory access time will increase with larger block size.*

fig-data-block-size shows the miss rate tradeoff in more detail, as measured on an early 2000s benchmark.

![Empirical miss-rate versus block-size plot for multiple cache sizes. The plot compares 1KB, 8KB, 16KB, 64KB, and 256KB caches. Each trend line decreases as block size increases from 16 bytes to 64 bytes, but then increases as the block size increases further from 64 bytes to 256 bytes.](/learn/cs61c/assets/caches-iii-data-block-size.webp)

*Miss rate versus block size for four different caches. Note that miss rate actually goes up if the block size is too large relative to the cache size. Adjusted version of Figure B.10 from _Computer Organization: A Quantitative Approach.*

### Larger Cache Size

From _Computer Organization: A Quantitative Approach_, Appendix B.3:

> The obvious way to reduce capacity misses [in fig-data-associativity] is to increase capacity of the cache. The obvious drawback is potentially longer hit time and higher cost and power. This technique has been especially popular in off-chip caches.

In fig-data-associativity, we see that as cache size increases, miss rate decreases for all cache associativities.

As a modern example, the M1 chip has an L2 cache sized to 12 MiB—significantly larger than its L1 cache with 128 KiB.[^apple-m1]

### Higher Associativity

As discussed [earlier](#learning-outcomes), higher associativity reduces the miss rate by reducing compulsory misses.

_Computer Organization: A Quantitative Approach_ measures miss rate on caches of different sizes and different associativities, as shown in fig-data-associativity. The direct-mapped cache (1-way set associative) has the highest miss rate across cache sizes.

![Total miss-rate versus cache size plot for varying cache associativities. All trend lines decrease in miss rate as cache size increases in KB.](/learn/cs61c/assets/caches-iii-data-associativity.webp)

*Total miss rate for each size cache, by associativity. Note that together, compulsory misses and capacity misses (dashed lines) are by definition the miss rate of a fully associative cache. Adjusted version of Figure B.9 from _Computer Organization: A Quantitative Approach_.*

Also as discussed earlier, [fully associative caches](/courses/cs61c/learn/lec27#learning-outcomes-1) complicate hardware and can therefore increase hit time. Nevertheless, in modern processors, L1 caches have reasonable associativity, e.g., 4-way or 8-way.[^associativity] [^apple-m1]

[^associativity]: I don't have an exact source for this, but here are some snippets: _Computer Organization: A Quantitative Approach_ says, "In many recent processors, designers have opted for more associativity rather than larger caches" (Section 2.2). The section further mentions that the ARM Cortex-A8 (2005) uses four-way set associative caches.

[^apple-m1]: Yu et al. (SEC 2023) Table 1 reports that the Apple M1 chip P(erformance)-core has has an 8-way, 128-KiB (64B blocks, 256 sets) L1 data cache and 12-way, 12-MiB (128B blocks, 8192 sets) 16-way L2 caches. [presentation](https://www.usenix.org/conference/usenixsecurity23/presentation/yu-jiyong), [paper](https://www.usenix.org/system/files/usenixsecurity23-yu-jiyong.pdf).

### Multilevel Caches

> **Note:** Review our [AMAT section](/courses/cs61c/learn/lec26#average-memory-access-time)
>
> In this previous section, we analyze how adding an L2 cache improves AMAT by reducing average miss penalty.

We note that implementing multilevel caches costs hardware space (see an [earlier section](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-multi-level-caches) of the cache space on the [Apple A14 Bionic Chip](/courses/cs61c/learn/lec16#learning-outcomes). When we introduced [key cache terminology](/courses/cs61c/learn/lec27#learning-outcomes), we also noted in a footnote that the Apple M1 chip has differently sized blocks for the L1 cache and L2 cache. This also complicates hardware. Nevertheless, multilevel caches are widely used in modern processors that handle a wide variety of applications.

### Other techniques

Other techniques certainly exist but are beyond the scope of this course–or at least, our coverage of the topic at present. Two additional techniques are addressed in _Computer Organization: A Quantitative Approach, B.3":

1. **Avoiding address translation when indexing the cache.** We discuss this later[^later] when we introduce virtual memory. This approach reduces hit time and is widely used.
2. (out of scope) Giving read misses priority over writes. If a read miss occurs that would also cause a memory write (i.e., a dirty block must be written back to the cache), implement a write buffer. This way, on a read miss, copy the dirty block to a write buffer, then read memory, _then_ write memory from the buffer.