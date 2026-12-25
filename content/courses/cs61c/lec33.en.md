> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Data Races, Critical Sections

### Learning Outcomes

* Define a data race.
* Specify critical sections in OpenMP to synchronize threads.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 35.1 - Thread-Level Parallelism III: Hardware Synchronization" <https://www.youtube.com/embed/tJ9dqPYGb4E>

<!-- TODO: find timestamps and break up this section.
atomic operations
RISC-V critical section
openMP critical section
openMP locks
openMP for loop
deadlock
openMP timing
-->

As discussed [earlier](/courses/cs61c/learn/lec32#thread-state), threads operate under a shared memory model, where different threads can read from and write to the same locations in memory.

Consider the below program. What are possible values of `x` after running this program with **four** OpenMP threads?

```c

#include <stdio.h>
#include <omp.h>
int main() {
  int x = 0;                        /* shared variable */
  #pragma omp parallel
  {
    x += 1;
  }
}
```

### Data Race

Two memory accesses form a **data race** if:

* They are from different threads to the same location;
* At least one is a write; and
* They occur one after another.

In our multi-thread execution model, instructions from different threads have their execution **interleaved** in time, thus causing data races.[^data-hazard]

[^data-hazard]: A data race is **not** a [_data hazard_](/courses/cs61c/learn/lec24#learning-outcomes). While _data hazards_ result from instruction-level parallelism on a pipelined processor architecture, **data races** can occur even on single-cycle processors. **Data races** result from not determining instruction execution order _between_ threads—i.e., which thread accesses memory first.

Let us translate the parallel section of our [example code](#learning-outcomes) into the three RISC-V instructions below. With four OpenMP threads, there are four sets of three instructions to execute. Each thread accesses the same variable `x` in (shared) memory but has its copy of register `t0` used in arithmetic, resulting in the data race.

```bash
lw t0 0(sp)   # x @ sp
addi t0 t0 1
sw t0 0(sp)
```

Because of the many possibilities of interleaving the execution of these twelve instructions, the final value of `x` is not always the same.[^correctness] Consider the cases below.

[^correctness]: Formally, a multithreaded program is only considered correct if ANY interlacing of threads yield the same result. Our [example code](#learning-outcomes) is an incorrect program. For those curious, there are $8!/(2!)^4 = 2520$ different possible orders of load and store instruction pairs (or 105 orders if we consider that all threads are identical).

**[Case 1]**

Case 1: All threads run sequentially.

| Thread | Instruction | `x` memory access |
| :-- | :-- | :-- | 
| 1 | load | read `x`: 0 |
| 1 | store | write `x`: 1 |
| 2 | load | read `x`: 1 |
| 2 | store | write `x`: 2 |
| 3 | load | read `x`: 2 |
| 3 | store | write `x`: 3 |
| 4 | load | read `x`: 3 |
| 4 | store | write `x`: 4 |

Final value of `x`: 4

**[Case 2]**

Case 2: Threads "perfectly" interleaved.

| Thread | Instruction | `x` memory access |
| :-- | :-- | :-- | 
| 1 | load | read `x`: 0 |
| 2 | load | read `x`: 0 |
| 3 | load | read `x`: 0 |
| 4 | load | read `x`: 0 |
| 1 | store | write `x`: 1 |
| 2 | store | write `x`: 1 |
| 3 | store | write `x`: 1 |
| 4 | store | write `x`: 1 |

Final value of `x`: 1

**[Case 3]**

Case 3: Thread 1's store is last.

| Thread | Instruction | `x` memory access |
| :-- | :-- | :-- | 
| 1 | load | read `x`: 0 |
| 2 | load | read `x`: 0 |
| 2 | store | write `x`: 1 |
| 3 | load | read `x`: 1 |
| 3 | store | write `x`: 2 |
| 4 | load | read `x`: 2 |
| 4 | store | write `x`: 3 |
| 1 | store | write `x`: 1 |

Final value of `x`: 1

### Critical Sections in OpenMP

To enforce multithreaded program correctness, we often need to **synchronize** threads, i.e., coordinate their execution.
Most commonly, we must identify when one thread is finished writing so that it is safe for another to read.

> **Note:** Synchronization
>
> The hardest part of multithreading is understanding and maintaining program correctness[^correctness] by synchronizing threads.
>

Synchronization can be specified in user-level routines, i.e., in higher-level languages. A **critical section** is a segment of code that must be executed by a single thread at a time, thereby enforcing synchronization. Once a thread enters a critical section, it can safely execute all code in that critical section, knowing that it is the _only_ thread that can execute that section at that time.

We discuss two OpenMP synchronization constructs:

* `#pragma omp critical`: Creates a critical section within a parallel code segment. [OpenMP docs](https://www.openmp.org/spec-html/5.0/openmpsu89.html)
* `#pragma omp barrier`: Forces all threads to wait until all threads have hit the barrier. [OpenMP docs](https://www.openmp.org/spec-html/5.0/openmpsu90.html)

Returning to our [example code](#learning-outcomes), we can specify a critical section and prevent any data races:

```c

#include <stdio.h>
#include <omp.h>
int main() {
  int x = 0;                        /* shared variable */
  #pragma omp parallel
  {
    #pragma omp critical    
    {
      x += 1;
    }
  }
}
```

> **Note:** Amdahl's Law
>
> Note that a correct program is one where threads execute a given critical section sequentially. However, in our [modified code](#critical-sections-in-openmp) the entire program is now one big critical section! We have effectively have designed a serial program. If critical sections are too large, Amdahl's Law cuts down any gains due to performance.
>
> Ultimately, OpenMP is most useful for worksharing, e.g., with `for` loops. There are better options for programs that work on a large amount of shared memory.

### Data Race Examples

#### OpenMP Hello World: Add

> **Tip:** Quick Check
>
> Suppose we modify our [OpenMP Hello World](/courses/cs61c/learn/lec32#openmp-hello-world) to the [below code](#openmp-hello-world-add). When we run the program with 12 OpenMP threads, will the values of `x` be printed in order? Why or why not?
>

```c

#include <stdio.h>
#include <omp.h>
int main() {
  int x = 0;                        /* shared variable */
  #pragma omp parallel
  {
    int tid = omp_get_thread_num(); /* private variable */
    #pragma omp critical    
    {
      x++;
    }
    printf("Hello World from thread = %d, x = %d\n", tid, x);

    #pragma omp barrier
    if (tid == 0) {
      printf("Number of threads = %d\n", omp_get_num_threads());
    }
  }
}
```

> **Note:** Show Answer
>
> No; it varies. One output run:

```bash
Hello World from thread = 11, x = 10
Hello World from thread = 01, x = 1
Hello World from thread = 06, x = 11
Hello World from thread = 07, x = 7
Hello World from thread = 09, x = 8
Hello World from thread = 03, x = 9
Hello World from thread = 04, x = 5
Hello World from thread = 10, x = 3
Hello World from thread = 08, x = 2
Hello World from thread = 00, x = 12
Number of threads = 12
Hello World from thread = 02, x = 6
Hello World from thread = 05, x = 4
Final value of x: 12
```

>
> Because Line 10 is in a critical section, `x`'s value is updated correctly. However, Line 12's `printf` is _not_ part of the critical section, and a thread with a larger value of `x` can print before a thread with a smaller value.  
>

> **Tip:** Quick Check
>
> Consider the DGEMM OpenMP code discussed in an [earlier section](/courses/cs61c/learn/lec32#learning-outcomes-3):
>

> Here the official notes embed content from another section (#code-dgemm-openmp); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/parallel-tlp/>
>
> Why is there no specified critical section, even though each (work-sharing) thread updates elements of `C`?

> **Note:** Show Answer
>
> First, review the definition of [data race](#data-race). 
>
> Consider all of the memory accesses in the innermost loop (i.e., for all values of `j` and `k`), assuming that two different threads run the `i = 0` and `i = 1` iterations, respectively. Below, we explain that none of these memory accesses will cause races:
>
> * The variable `sum` is declared within the parallel section; it is not shared across threads.
> * Read element $A_{ik}$: No data race, because neither thread's access is a write.
> * Read element $B_{kj}$: No data race, because neither thread's access is a write.
> * Write element $C_{ij}$: No data race. While both threads' accesses are writes, the elements $C_{0j}$ and $C_{1j}$ are different, so writes are to different locations.[^cache-coherency]
>
> [^cache-coherency]: If caches are in the memory hierarchy, it is likely that the two threads will each have their own copy of the same block of `C` in their respective cache. So while there is no data race, these copies will be "out of sync." Read more about **cache coherency** in a [later section](#learning-outcomes-1).
>
> We present the above argument without loss of generality, meaning that it applies for all possible work-sharing configurations in the [DGEMM OpenMP code](/courses/cs61c/learn/lec32#dgemm-11-openmp-dgemm)
>

## Cache Coherence

### Learning Outcomes

* Illustrate a shared memory multiprocessor architecture with caches.
* Define cache coherence misses.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 35.2 - Thread-Level Parallelism III: Shared Memory and Caches"<https://www.youtube.com/embed/zSONGMSsMgM>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 35.3 - Thread-Level Parallelism III: Cache Coherency"<https://www.youtube.com/embed/tf3rSHDsevM>

>

### Shared memory multiprocessor (SMP)

Recall that in our [multicore processor architecture](/courses/cs61c/learn/lec32#learning-outcomes) we assume a shared memory model to enable multithreaded processing. This model is called a **shared memory multiprocessor** (SMP), which assume a single physical address space across all processors.[^sap]

[^sap]: Given the shared address space, a more accurate term for shared memory multiprocessor might be shared-_address_ multiprocessor. You may also see the term symmetric multiprocessor, but we digress.

Given our understanding of the [memory hierarchy](/courses/cs61c/learn/lec09#memory-hierarchy) and Jim Gray's space-time analogy of [locality](/courses/cs61c/learn/lec09#registers), memory is a performance bottleneck even with one processor. Shared memory multiprocessors use caches to reduce bandwidths on main memory, as shown in fig-smp.

![Shared memory multiprocessor diagram: several cores or sockets connect through a bus to a unified physical memory and optionally a shared last-level cache. One physical address space visible to all processors.](/learn/cs61c/assets/parallel-tlp-smp.webp)

*Shared-memory Multiprocessor (SMP) with multiple cores and a single, coherent memory.*

Notes about fig-smp:

* Each CPU has its own cache(s), e.g., an L1 cache.
* All CPUs communicate with each other and memory through a communication **bus**.
* One bank of memory (DRAM) is shared by all CPUs.

### Cache Coherence Problem

In a [different section](#learning-outcomes-2), we discuss how threads running on multiple processors can use locks to synchronize access to shared data across processors. In this section, we discuss an additional problem that arises when we introduce caching: **cache coherence**.

Consider three example memory accesses on a dual-core system. Assume the word `20` is initially in memory @ address `0x5000` , and we perform three memory accesses:

1. CPU 1 **reads** word @ address `0x5000`.
1. CPU 2 **reads** word @ address `0x5000`.
1. CPU 1 **writes** word `40` @ address `0x5000`

fig-cache-coherence-1 shows that accesses 1 and 2, which are reads, trigger compulsory cache misses in both CPU 1's and CPU 2's caches. The two caches must request the corresponding block from memory, via the communication bus. Each processor gets a copy of this block (and therefore a copy of the word @ address `0x5000`) and stores the block on their own cache.

![Visual description of a dual-core SMP system. The SMP system diagram illustrates several cores or sockets connect through a shared bus to a unified physical memory and to I/O. There are four directed arrows between each CPU's cache and the shared memory unit to show the bus access for the two memory accesses: (1) CPU 1 **reads** word @ address `0x5000`, and (2) CPU 2 **reads** word @ address `0x5000`. One set of arrows is labeled request (cache via bus to memory); the other set is labeled response (memory via bus to cache). Each CPU cache has a copy of the word `20` at memory address `0x5000`.](/learn/cs61c/assets/parallel-tlp-cache-coherence-1.webp)

*CPU 1 and CPU 2 both read a word @ address `0x5000`. If both caches are cold, these two memory accesses are compulsory cache misses, and the value must be retrieved from shared memory via the shared bus.*

The issue is revealed with fig-cache-coherence-2, which illustrates access 3, which is a write. When CPU 1 performed a write, CPU 1’s cache was up-to-date, but CPU 2’s cache is now stale, and it doesn’t know.

![Dual-core SMP system, continued. Next, CPU 1 performs a memory write to word `40` @ address `0x5000`. Now, CPU 1's cache has a copy of the word `40` at memory address `0x5000`, but CPU 2's cache still has the word `20` at memory address `0x5000`.](/learn/cs61c/assets/parallel-tlp-cache-coherence-2.webp)

*CPU 1 performs a memory write to word `40` @ address `0x5000`. In a non-cache coherent system, CPU 1 and CPU 2 now have different copies of the same region of memory.*

The last access in our example illustrates that this system is **not cache coherent**. From [Wikipedia](https://en.wikipedia.org/wiki/Cache_coherence):

> In a cache coherent system, if multiple clients have a cached copy of the same region of a shared memory resource, all copies are the same.

P&H defines cache coherence as the aspect that defines _what values_ can be returned by a read. There must be a way of enforcing the "coherency" implied by the phrase: "all copies are the same." We do so using an additional type of cache miss.

### Coherence Miss

> **Note:** Review [cache misses](/courses/cs61c/learn/lec28#learning-outcomes)
>
> So far, we have discussed three types of cache misses: compulsory miss, capacity miss, and conflict miss.

To enforce cache coherence, we introduce a _fourth_ type of cache miss: a **coherence miss**, e.g., a communication miss caused by writes to shared data made by other processors.

Such misses are commonly part of **cache coherence protocols**, which are means of maintaining coherence for multiple processors. For example, a protocol can ensure that a processor has "exclusive access" to a data item by invalidating copies in other caches on a write. Subsequently, a processor that reads (or writes) to an invalidated copy then misses in the cache; this miss is categorized as a coherence miss.

### Snooping Protocols

> **Warning:** This section is out of scope
>
> For more information, read P&H 5.10.
>

One version of the _write invalidate_ cache coherence protocol described above is a **snooping protocol**. When any processor accesses memory, use the bus to "snoop"[^snoop] and notify other processors.

[^snoop]: From [Merriam-Webster](https://www.merriam-webster.com/dictionary/snoop): to look or pry especially in a sneaking or meddlesome manner.

Each cache controller “snoops” for write transactions on the common bus.
On another processor's block request to the bus, check if one's own cache has a copy.

* If a copy exists, and the request is a read, do nothing.
* If a copy exists and the request is a write, then invalidate one's own cache's copy.
* If a copy does not exist, do nothing.

This snooping protocol permits many processors to have copies of data that are only read, and permits a processor that is writing to have an exclusive copy of the data (because other copies are invalidated).

#### Details

> **Note:** This section is really out of scope
>
> For more information, take an advanced computer architecture course.
>

**MOESI** is a full cache coherence protocol that describes the states in other cache protocols: Modified Owned Exclusive Shared Invalid.

For each block in a cache, track state:

* **Shared**:  up-to-date data, other caches may have a copy
* **Modified**: up-to-date data, changed (dirty), no other cache has a copy, OK to write, memory out-of-date (i.e., write back)
* **Invalid**: not in cache (from before: valid flag)

Two enhancements:

* **Exclusive**: up-to-date data, no other cache has a copy, OK to write, memory up-to-date. Avoids writing to memory if block replaced, and supplies data on read instead of going to memory.

* **Owner**:  up-to-date data, other caches may have a copy (they must be in Shared state). This cache is one of several with a valid copy of the cache line, but has the exclusive right to make changes to it. It must broadcast those changes to all other caches sharing the line. The introduction of owned state allows dirty sharing of data, i.e., a modified cache block can be moved around various caches without updating main memory. The cache line may be changed to the Modified state after invalidating all shared copies, or changed to the Shared state by writing the modifications back to main memory. Owned cache lines must respond to a snoop request with data.

UC Berkeley has explored various snooping[^snoopy] protocols; see an advanced computer architecture course for more information.

[^snoopy]: Sometimes you will see snooping protocols called Snoopy Protocols and snooping buses called Snoopy Buses, like the [Peanuts](https://en.wikipedia.org/wiki/Peanuts) character. [source](https://people.eecs.berkeley.edu/~pattrsn/252F96/Lecture18.pdf)

## Locks, Atomic Instructions

### Learning Outcomes

* Motivate why locks are needed to implement synchronization of accesses to shared memory/state.
* Use the Dining Philosophers Problem to motivate when deadlock occurs.
* Describe the behavior of atomic instructions in assembly, e.g., atomic memory operations.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 34.4 - Thread-Level Parallelism II: Synchronization”<https://www.youtube.com/embed/Eumrdr9Oqys>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 35.1 - Thread-Level Parallelism III: Hardware Synchronization”<https://www.youtube.com/embed/tJ9dqPYGb4E>

<!-- TODO: find timestamps and break up this section.
atomic operations
RISC-V critical section
openMP critical section
openMP locks
openMP for loop
deadlock
openMP timing
-->

The core challenge to synchronization is contesting over **shared resources**, e.g., a specific location in memory, an I/O device, or (in general) some state. Critical sections specify sections of codes that must be exclusively accessed by at most one single thread at any given time. In practice, this exclusive access to a section of assembly instructions thereby enables exclusive access to shared state. But what might these "exclusive access" assembly instructions look like?

In this section, we first introduce the concept of **locks**[^spinlocks], which is a conceptual mechanism to implement exclusive access to shared state. Then, we describe some **atomic** assembly instructions in RISC-V.

[^spinlocks]: Specifically, we will describe a [spinlock](https://en.wikipedia.org/wiki/Spinlock). See an operating systems course for other synchronization primitives, like semaphores.

### Analogy: Buying Milk

You and your roommate want to agree on how to buy milk. Both of you will use the same procedure. Assume a shared fridge.

**Approach 1**: The below approach will not work. For example, what if you get home while your roommate is out buying milk? Once you buy milk, you will have two milk cartons in the fridge!

```c
if milk not in fridge:
  buy milk at store
  put milk in fridge
```

**Approach 2**: A reasonable next step is to leave a sticky note on the fridge when we step out to buy milk. Even with this shared note message system, we can still run into two milk cartons in the fridge. Click the tabs below to see how.

**[Code]**

```c

if note not on fridge:
  if milk not in fridge:
    put note on fridge
    buy milk at store
    put milk in fridge
    take note off fridge
```

**[Access Pattern]**

| Step | You | Roommate |
| :--- | :--- | :--- |
| 1 | `if note not on fridge:` | |
| 2 | &nbsp;&nbsp;`if milk not in fridge:` | |
| 3 | | `if note not on fridge:`|
| 4 | | &nbsp;&nbsp;`if milk not in fridge:` |
| 5 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`put note on fridge` | |
| 6 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`put note on fridge` |
| 7 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`buy milk at store` | |
| 8 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`put milk in fridge` | |
| 9 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`take note off fridge` | |
| 10 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`buy milk at store` |
| 11 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`put milk in fridge` |
| 12 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`take note off fridge` |

We could continue down this path—adding more messages and more notes—but these solutions do not address the key problem: that your roommate can insert themselves in-between you checking the fridge and you buying milk.

### Locks

One solution is to use a **lock** to grant a thread (here, you or your roommate) exclusive access to a shared resource. Each thread (well, you or your roommate) can try to "acquire" the lock, but only one thread can have the lock at a given time.

Formally, there are two operations with a lock:[^spinlock]

* **Acquire**: Try to acquire the lock. If successful, keep going. Otherwise, wait a bit and try again later.
* **Release**: Unlock the lock and continue (only works if we originally had the lock).

You have seen the notion of a lock before in public bathroom stalls. One person enters the stall (the shared resource) and locks the door ("acquires" the lock). Others wait until that person unlocks the door ("releases" the lock) to indicate the stall is available.

**Attempt 3**: With locks, we can successfully implement a milk-buying procedure where there is at most one milk carton in the fridge at any given time. Click the tabs below to see how.

**[Code]**

```c

acquire fridgelock
  if milk not in fridge:
    buy milk at store
    put milk in fridge
release fridgelock
```

**[Access Pattern]**

| Step | You | Roommate |
| :--- | :--- | :--- |
| 1 | `acquire fridgelock` |
| 2 | | `acquire fridgelock // wait` |
| 3 | &nbsp;&nbsp;`if milk not in fridge:` | |
| 4 | &nbsp;&nbsp;&nbsp;&nbsp;`buy milk at store` | |
| 5 | &nbsp;&nbsp;&nbsp;&nbsp;`put milk in fridge` | |
| 6 | `release fridgelock` | |
| 7 | | &nbsp;&nbsp;`if milk not in fridge:` |
| 8 | | &nbsp;&nbsp;&nbsp;&nbsp;`buy milk at store` |
| 9 | | &nbsp;&nbsp;&nbsp;&nbsp;`put milk in fridge` |
| 10 | | `release fridgelock` |

#### Deadlock

Introducing locks introduces a new problem: **deadlock**. **Deadlock** is a system state in which no progress is possible because everything is locked waiting for something else.

![Photograph or stylized aerial diagram of vehicles gridlocked at an intersection, each lane waiting on another in a cycle so no car can proceed—mirroring circular wait in locking. Caption ties the visual metaphor to threads holding locks while waiting on peers.](/learn/cs61c/assets/parallel-tlp-traffic-jam.webp)

*A classic deadlock is a traffic jam, where no car can move because every car is blocked by another. Image source: [Reddit](https://www.reddit.com/r/pics/comments/6qulze/traffic_deadlock/)*

A classic CS example, the **dining philosophers problem**, illustrates how deadlock can occur.[^djikstra] Suppose there is a special spaghetti that must be eaten with two forks (one left fork, one right fork). Each philosopher can only think OR eat. 
Consider a proposal in which each philosopher is instructed to behave as follows:

[^djikstra]: The Dining Philosophers Problem was first posed by Edsger Dijkstra in 1965. [Wikipedia](https://en.wikipedia.org/wiki/Dining_philosophers_problem)

* think unless the left fork is available; when it is, pick it up;
* think unless the right fork is available; when it is, pick it up;
* when both forks are held, eat for a fixed amount of time;
* put the left fork down;
* put the right fork down;
* repeat from the beginning.

![An illustration of the dining philosophers problem.](/learn/cs61c/assets/parallel-tlp-dining-philosophers.webp)

*In the problem, each philosopher has a bowl of spaghetti and can reach the two forks on either side of them. [Wikipedia](https://commons.wikimedia.org/wiki/File:Dining_philosophers_diagram.jpg)*

This proposed algorithm can lead to deadlock. Suppose that all philosophers grab their left fork "at the same time" (that is, immediately after one-another). All are stuck waiting for the right fork and will be stuck thinking forever.

To avoid deadlock in multithreaded programs, we must ensure that multiple threads cannot interleave multiple shared memory accesses in a way that "locks out" a way forward, because one thread has acquired one lock and is waiting to acquire a second lock, but the second lock has already been acquired by a second thread that is waiting to acquire the first lock. 

> **Note:** Locks are tricky
>
> Locks are a **means** of implementing synchronization of shared resources across threads. Instead of working with locks directly, we suggest specifying critical sections in a higher-level language. While critical sections do not entirely prevent deadlock, they are a higher-level abstraction that clusters together exclusive access to shared state.
>
> For those absolutely curious, OpenMP has a lock directive. See the [OpenMP documentation](https://www.openmp.org/spec-html/5.0/openmpse31.html). Or take an Operating Systems course!
>

#### Naive implementation: Lock

With our current set of instructions, any lock implementation can still cause a data race when threads are interleaved.

Consider a "lock" in shared memory @ `0x55550000`. Let a value `0` at this address mean the lock is unlocked (open), and `1` mean the lock is locked (closed). Suppose that we use register `t0` to check the lock state, and we use `t1` to temporarily store the immediate to write to the lock in memory.

Suppose we write the `acquire` and `release` procedures using RISC-V assembly instructions. Click the tabs below to see how both threads may think they have acquired the singular lock:

**[Code]**

```bash

# acquire
      li   t1 1
try:  lw   t0 0(s0)
      bnez t0 try
lock: sw   t1 0(s0)

...
# release
      sw   x0 0(s0)

```

**[Access Pattern]**

| Step | Thread 1 | Thread 2 |
| :--- | :--- | :--- |
| 1 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`li t1, 1` | |
| 2 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`li t1, 1` |
| 3 | &nbsp;&nbsp;`try: lw t0, 0(s0)` | |
| 4 | | &nbsp;&nbsp;`try: lw t0, 0(s0)` |
| 5 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`bnez t0, try` | |
| 6 | | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`bnez t0, try` |
| 7 | `lock: sw t1, 0(s0)` | |
| 8 | | `lock: sw t1, 0(s0)` |

Unfortunately, this `acquire` implementation effectively recreates the "sticky note" [Approach 2](#analogy-buying-milk) from our milk analogy!

> **Note:** Interleaving memory access
>
> The issue stems from the "gap" between the two memory accesses needed to **acquire** the lock:
>
> * "Test": memory read to check the status of the lock with `lw`
> * "Set": memory write to update the status of the lock with `sw`
>
> Any reasonable lock implementation must prevent **any interleaved access** between these memory accesses. The two memory accesses must appear to have happened **atomically**.

### Atomic Instructions

To implement locks and other synchronization primitives, we need lower-level support at the assembly level. This hardware support must prevent an interloper (e.g., another thread) from changing values between the necessary memory accesses in a lock.[^nb] RISC-V and other ISAs support **atomic instructions** for memory read and memory write.

[^nb]: Note that such assembly-level support regardless if a system is uniprocessor or multicore, because OS interrupts will trigger thread context switches.

**Atomic instructions** are instructions where all other instructions must seem to happen strictly before or after the atomic instruction's operation.

Atomic instructions on the surface are composites of existing instructions, e.g., a read and write to a single memory location. However, to implement this read-write _atomically_, the hardware must be designed to not allow any other access to that memory location between that read and write.

These are two common approaches to implementing locks,[^spinlocks] both of which are supported with RISC-V extensions:

* Single atomic instruction: single instruction swaps register with memory, e.g., `amoswap` or compare-and-swap. [RISC-V Zaamo extension](https://github.com/riscv/riscv-zaamo-zalrsc)
* Pair of instructions are effectively atomic, e.g., load-reserved, store-conditional. [RISC-V Zalrsc extension](https://github.com/riscv/riscv-zaamo-zalrsc)

The implementation of these extension instructions is out of scope.

#### (Zaamo) Lock Implementation with Atomic Swap

The Zaamo extension implements **atomic memory operations** (**AMOs**),  which atomically perform an operation on an operand in memory and set the destination register to the original memory value. 

RISC-V AMOs are R-Type instructions with the format `amoinst rd rs2 (rs1)` that do the following:

* take the value pointed to by `rs1` and load it into `rd`
* apply the operation to that value with the contents in `rs2`
* store the result back to where `rs1` is pointed to

RISC-V supports these atomic instructions with: swap, add, and/or/xor, min/max, min/max unsigned.

An AMO lock implementation works as follows. On `acquire`, if the lock state was previously also 1, then another thread has the lock, so we "spin" and try again until lock state was previously 0.

```bash

# acquire
        li             t0 1
try:    amoswap.w.aq   t0 t0 (s0)
        bnez           t0 try
locked: # already locked now

# release
unlock: amoswap.w.rl  x0 x0 (s0)
```

The code above looks very similar to our [naive implementation](#naive-implementation-lock), but now we use AMOs in place of `lw` and `sw`.

A single atomic memory swap operation is hard to implement because it requires both memory read and write in a single instruction.
We know from building the datapath that this is not only difficult but also inefficient, potentially leading to a slower clocked system.

#### (Zalrsc) Lock Implementation with Load-Reserved/Store-Conditional

An alternative approach to atomic instruction uses a pair of instructions (one read, one write) that are effectively atomic. To do so, we assume a different definition of success. If the _pair_ executes successfully, then nothing else has changed the value between the instruction pairs.

We discuss one common atomic instruction pair:

* `lr rd (rs1)`: Load reserved. Take the value pointed to by `rs1` and load it into `rd`. Add a reservation somewhere.
* `sc rd rs2 (rs1)`: Store conditional.
  * If the reservation is still valid, store the contents in `rs2` into the location pointed to by `rs1`. Then set the status in `rd` to `0` (success).
  * If the reservation is invalid (i.e., value pointed to by `rs1` has changed), do not store anything and set the status in rd to nonzero (failure)

A load-reserved/store-conditional lock implementation works as follows:

```bash
# acquire
        li   t2  1
try:    lr   t1 (s1)
        bne  t1 x0 try
        sc   t0 t2 (s1)
        bnez t0 try
locked: # do nothing
...

# release
unlock: sw x0 0(s1)
```