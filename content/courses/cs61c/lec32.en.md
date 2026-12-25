> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## MIMD Architectures

### Learning Outcomes

* Identify the key components of a multicore processor: cores that execute streams of instructions independently but share memory.
* Know that in a multicore processor, cores have separate L1/L2 caches but often share an L3 cache.
* Give examples of different parallel computing systems, e.g., multicore, datacenter, supercomputer.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 33.1 - Thread-Level Parallelism I: Parallel Computer Architectures”<https://www.youtube.com/embed/iPRzpX4MKj8>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 33.2 - Thread-Level Parallelism I: Multicore”<https://www.youtube.com/embed/Fern5BEcdlg>

>

One of the goals of this course is to teach you how to program a computer well enough to increase performance. We recommend reviewing the [Iron Law of Processor Performance](/courses/cs61c/learn/lec23#learning-outcomes-3), which identifies the different components to reducing program execution time:

> Here the official notes embed content from another section (#eq-iron-law); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/parallel-tlp/>

To improve performance, we could design our architecture as follows:

1. **Increase clock rate**, $f_s$, thereby reducing the time per cycle. If you were a computer engineer building a system, the first thing you might do to increase performance is change the "heart rate" by turning the crank on the clock speed.

    For today's technology, we've reached the practical maximum—about 5GHz for general-purpose computers. We have essentially stopped there because of power dissipation and the **power wall**, i.e., we simply cannot keep these chips cool enough to go much faster. See fig-moores-multicore.
1. **Lower CPI**, or cycles per instruction. Since we cannot increase the speed at which we complete single instructions, we look at completing multiple instructions in the same cycle. We have briefly discussed **instruction-level parallelism**[^ilp]; in this unit, we have also introduced [SIMD architectures](/courses/cs61c/learn/lec31#learning-outcomes-1), where one instruction operates on multiple streams of data. SIMD can be seen as one way of completing multiple instructions in one cycle.

1. **Perform multiple tasks simultaneously**. Beyond the iron law, we could leverage **multiple CPUs** to execute related or unrelated tasks (see [below](#multicore-processor-use-cases)).

1. **Do all of the above**: High clock frequency, SIMD, and multiple parallel tasks.

[^ilp]: ILP architectures: [Superscalar processors](/courses/cs61c/learn/lec23#learning-outcomes-4) have CPI < 1. Pipelining will not increase CPI but will drastically increase clock speed.

![Multi-line time-series chart titled 50 Years of Microprocessor Data comparing transistor counts, single-thread performance, clock frequency, and core counts over decades, sourced from Karl Rupp microprocessor trend data.](/learn/cs61c/assets/parallel-tlp-moores-multicore.webp)

*50 Years of Microprocessor Data. Source: [Karl Rupp: 42 Years of Microprocessor Trend Data](https://www.karlrupp.net/2018/02/42-years-of-microprocessor-trend-data/), 2018. [GitHub source](https://github.com/karlrupp/microprocessor-trend-data/tree/master/50yrs).*

In this section, we discuss how to divide a single program and its data into a parallel space. We introduce two closely related concepts:

* (This section) **Multicore** systems, where a system has multiple processors (i.e., **cores**) that can run simultaneously; and
* (Next section) **Multiple threads**, i.e., where a program has multiple streams of instructions that can run simultaneously.

Let's not get ahead of ourselves. Let's focus just on the **hardware** for now: multicore.

> The official notes here embed content from another section (#fig-great-idea-new-school); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/parallel-tlp/>

### Multicore Processors

In this course, we will focus on **multicore machines** located in our phones, watches and computers. A **multicore processor** contains multiple processors ("**cores**") in a single integrated circuit. The Apple A14 chip used in iPads and iPhones in the early 2020s is one such multicore system. In the figure below, we see that each core is labeled a CPU (central processing unit).

> The official notes here embed content from another section (#fig-apple-a14); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/parallel-tlp/>

#### Multicore processor use cases

There are two common uses of a multicore processor:

* **Partition work** of a single task between several cores. For example, each core performs part of a big matrix multiplication. We focus on this application in this course.
* **Job-level parallelism**, where cores work on unrelated problems and there is minimal to no communication between processes running on different cores. For example, HTTP web requests are distributed across different cores, and one core runs Google Slides while another runs Twitch.[^cs162]

[^cs162]: To explore job-level parallelism (also known as **process-level parallelism**), check out our upper-division Operating Systems course.

#### Multicore Execution Model

There are two components to a **multicore execution model** (sometimes known as the multiprocessor execution model):

1. Each processor (core) executes a **stream of instructions**, or **thread**, independently from other processors (cores). We discuss threads in [a later section](#learning-outcomes-1).

    * Each core has its own datapath: PC, registers, ALU, etc.
    * Each core has its own set of higher-level caches: L1 and L2 caches.
1. **Shared memory model**: All processors (cores) access the same shared memory. We discuss cache coherency in a [later section](/courses/cs61c/learn/lec33#learning-outcomes-1).

    * All cores share primary memory (DRAM) and sometimes the L3 cache.
    * Advantages: Processors (cores) can coordinate and communicate by storing to/loading from common locations in shared memory.  There can also be just one DRAM unit on the chip.
    * Disadvantages: Communication between processors must use the slower DRAM medium; recalling our [latency analogy](/courses/cs61c/learn/lec09#registers), this bottleneck is like "going to Sacramento" on each inter-core communication. Synchronization between cores[^synchronization] enforces some serialization of execution, and [Amdahl's Law](/courses/cs61c/learn/lec30#learning-outcomes) will eventually be the downfall of any multicore performance gain.

[^synchronization]: Synchronization is when multiple threads of execution (often on different cores)try to coordinate how to read/write to the same spot at the same time. As we will see in a [later section](/courses/cs61c/learn/lec33#data-race), synchronization enforces some serialization of execution.

[^multicore-terminology]: (Pedantic footnote) A microprocessor is a processor on a single integrated circuit. A multiprocessor is the described execution model [above](#multicore-execution-model). A **multicore processor** should therefore really be called a "multiprocessor microprocessor", but nowadays most people use the former as the the latter has naming redundancy. Why is multiprocessor terminology so confusing? Because many related ideas for parallel processing were pursued concurrently, and all of them are now used.

This model is illustrated in fig-multicore-model. Processor 0 and Processor 1 are the two cores in this two-core multicore processor.

![Closer view of a multicore processor floorplan: two or more labeled cores, private L1 caches, shared last-level cache or system agent, and clock or power domains as simplified boxes. Inter-core communication paths illustrate hardware threads sharing silicon versus separate chips.](/learn/cs61c/assets/parallel-tlp-multicore-model.webp)

*The multicore processor execution model enforces a shared memory model.*

> **Note:** Show Explanation of fig-multicore-model
>
> * Each core has its own datapath, along with its own control unit, its own program counter, and its own register file. Each core can therefore operate fully autonomously; one can perform an `add` while the other performs a `sub` instruction using completely separate registers.
> * The two cores access the same memory (i.e., we do not double the memory hardware requirement).[^vm] This is the **shared memory model.**
> * The two cores also access the same I/O interface.
>
> [^vm]:  We did not illustrate caches in fig-multicore-model, but each core would have its own L1 and L2 caches. We discuss [virtual memory](/courses/cs61c/learn/lec36#learning-outcomes) in a later section.

This chapter explores design of a multicore system:

1. How many processors (cores) should be supported in this multiprocessor?

    * Depends on the target workload.
    * Most systems: Multiple "best available single core within constraints"
    * Power-critical systems (e.g., phones): "some of the best available single cores" and "some of the most power efficient single cores", both on the same chip. The Apple M4 chip for 2026 MacBooks is designed this way:[^apple-m4]

```bash
$ sysctl -a | grep "physicalcpu:"
hw.perflevel0.physicalcpu: 4
hw.perflevel1.physicalcpu: 6
hw.physicalcpu: 10
```

1. How do different processors (cores) share data? Via a shared-memory multiprocessor, as discussed [above](#multicore-execution-model).

1. How do different processors coordinate/communicate? We will discuss this more when we cover [synchronization](/courses/cs61c/learn/lec33#learning-outcomes-2). At a high-level:

    * Shared variables in memory and load/store instructions
    * Coordinated access to shared data through synchronization primitives (e.g., locks) that restrict access to one processor at a time

[^apple-m4]: Read more about Apple's performance and efficiency cores on [Wikipedia](https://en.wikipedia.org/wiki/Apple_M4) and the 2024 Apple press release, ["Apple introduces M4 Pro and M4 Max"](https://www.apple.com/newsroom/2024/10/apple-introduces-m4-pro-and-m4-max/).

### More Parallel Computing Systems

Parallelism exists at different scales—beyond the multicore systems we discuss in this course.

Historically, **parallel computing systems** primarily referred to **distributed computing systems** where multiple machines were wired via Ethernet to work on pieces of a pre-divided job. Nowadays, distributed computing systems refer to **supercomputers** and **datacenters**. The former are massive server racks found in national labs and crunch through floating-point data for climate simulations, neural networks and more.[^savio] The latter are the systems that power our cloud computing frameworks today.

[^savio]: Read about the [Savio supercomputer](https://research-it.berkeley.edu/services-projects/high-performance-computing-savio) at UC Berkeley.


![Wide interior photograph of a Google data center aisle with rows of server racks, cable trays, and overhead lighting in Council Bluffs, Iowa.](/learn/cs61c/assets/parallel-tlp-datacenter-google.webp)

*Google Datacenter, in Council Bluffs, Iowa. [Google Europe Blog 2012](https://europe.googleblog.com/2012/10/googles-data-centres-inside-look.html), [Data Center Photo Gallery](https://datacenters.google/discover-more/photo-gallery/).*


To learn more about **warehouse-scale computing**, check out the bonus lectures in this course.

## Threads

### Learning Outcomes

* Define thread, program, and process.
* Differentiate between software thread and hardware threads.
* Explain how (and why!) the OS performs context switches.
* Explain at a high-level how single-core processors can run multithreaded programs, and how multicore processors can speed up execution of such programs.


> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 33.3 - Thread-Level Parallelism I: Threads" <https://www.youtube.com/embed/86m2GDIlcxA>

>


A **thread** (short for a **thread of execution**) is a single stream of instructions. A **process** is an instance of a currently running program. A process is composed of a single thread's execution, or multiple threads, which execute **concurrently**.

Threads are an easy way to describe/think about parallelism, but their implementation is quite complicated and out of the scope of this course. Nevertheless, we describe some details that will help you understand the **thread model of execution**.

### Thread model of execution

#### Thread state

Each thread maintains state as shown in fig-single-multi-thread:

* Values of its own registers (including stack pointer)
* Value of its own program counter (PC)
* Shared memory (heap, global variables) with other threads


![Side-by-side process diagrams: left process box encloses one thread of execution with a single stack and register context; right process box encloses several threads each with its own stack pointer region but shared code and heap segments. Annotations highlight what is duplicated versus shared.](/learn/cs61c/assets/parallel-tlp-single-v-multi-thread.webp)

*Single-threaded process vs. multi-threaded process.*


#### Fork-Join Model

We assume that multi-threaded processes run using the **fork-join model** in fig-fork-join:


![Fork-join timeline: a main thread proceeds serially, then a fork point fans out into several parallel child segments that execute concurrently, each with its own labeled interval, before a join barrier resynchronizes all paths back to a single continuation on the main thread. Vertical synchronization lines mark fork and join events.](/learn/cs61c/assets/parallel-tlp-fork-join-model.webp)

*Fork-join model over time with multiple parallel tasks off the main thread. **Top**: Parallel Task I is composed of concurrent threads A, B, C; Task II is composed of A, B, C, and D; Task III is composed of A, B. **Bottom**: Main Thread forks into the three threads for Parallel Task I, then joins, then forks into the four threads for Parallel Task II, then joins, then forks into the two threads for Parallel Task III, then joins and finishes execution.*


* The "main thread" executes sequentially until the first parallel task region.
* **Fork**: When the first parallel task region is encountered, the main thread then creates a team of parallel subthreads, which execute to completion.
* **Join**: When subthreads complete their parallel task region, they synchronize and terminate, leaving only the main thread. The main thread then executes sequentially until it needs to fork another parallel task region.


> **Note:** Multi-threaded programs can run on single-core _and_ multi-core systems!
>
> A thread is simply a single stream of instructions that must be executed sequentially to perform some task. Up until now, we have effectively called this a "program" or "process." Given the above definition, it is therefore possible to execute a multi-threaded program on **both multi-core and single-core architectures.**
>
> Revisiting our terminology from an [earlier section](/courses/cs61c/learn/lec31#learning-outcomes):
>

> The official notes embed another section here (#tab-hw-sw-parallelism); not duplicated on this site—see the original notes: <https://notes.cs61c.org/content/parallel-tlp/>
>
> Threads enable **concurrent** execution of different parts of a process. Multicore systems enable **parallel** execution of multiple threads.
>


### A Warning about Threads

From UC Berkeley Professor Emeritus Edward Lee:

> Although threads seem to be a small step from sequential
computation, in fact, they represent a huge step. They discard the most essential and appealing properties of sequential computation: understandability, predictability, and determinism. Threads, as a model of computation, are wildly nondeterministic, and the job of the programmer becomes one of pruning that nondeterminism.
>
> -- "The Problem with Threads." Edward Lee[^lee]

[^lee]: Edward A. Lee. "The Problem with Threads."
[Technical Report No. UCB/EECS-2006-1](http://www.eecs.berkeley.edu/Pubs/TechRpts/2006/EECS-2006-1.html). January 2006.
See also: _Computer_ 39, 5 (May 2006), 33–42. [DOI](https://doi.org/10.1109/MC.2006.180)

As we will see over the next few sections, thread-level programming is **hard**.

### Executing Threads on Hardware

We are so sorry,[^note-terminology] but we will introduce one more set of terms to describe how threading works in hardware:

* A **software thread** is one of the threads that composes a multi-thread process. When we colloquially say "thread," we are usually referring to a software thread.
* Each core provides one (or more) **hardware threads** that actively execute instructions.
* An **active thread** is a software thread that is currently mapped to a hardware thread and executing. All software threads that are not active wait until they are able to execute.

[^note-terminology]: From an [earlier section](/courses/cs61c/learn/lec31#learning-outcomes): "Because of the abrupt shift in processor design towards parallelism, there are a LOT of closely related terms when it comes to parallelism."

A special program called the **Operating System** "multiplexes"[^multiplex] multiple software threads onto the available hardware threads. With the OS's help, a single-core CPU can "concurrently" execute many threads by time-sharing the processor between the threads, as shown in fig-process-v-time-threads.

[^multiplex]: To **multiplex** means to combine multiple channels into one shared channel (e.g., [MUX](/courses/cs61c/learn/lec19#learning-outcomes)). In this case, think of multiplexing as a way that multiple software threads can "time share" the same hardware thread.


![Stacked timeline comparing one process containing a single thread against another process expanded into multiple threads of control. Vertical time lines show program counters advancing; the multithreaded version duplicates instruction pointer tracks or shows concurrent bursts inside one address space.](/learn/cs61c/assets/parallel-tlp-process-v-time-threads.webp)

*Process over time when executing multiple threads on a single-core CPU.*


### The OS: Thread Context Switch


> The official notes embed another section here (#sec-os-overview); not duplicated on this site—see the original notes: <https://notes.cs61c.org/content/parallel-tlp/>

On most modern computers, the number of active threads is much larger than the number of available cores, so most (software) threads are idle at any given time. The OS is responsible for (among other tasks) managing which threads get run on which CPU via a process called **context switching**.

The OS performs a **thread context switch** for two main reasons:

* Switch out blocked threads (e.g., cache miss, user input, network access, disk access). The OS switches to another thread to avoid stalling the CPU for an extended amount of time.
* Timer (e.g., switch active thread every 1 ms). The OS switches to another thread to allow multiple threads to execute concurrently, even when hardware threads are limited.


> **Note:** The OS enables thread concurrency
> The OS uses context switching to give the illusion of many active, concurrently executing threads.


To switch to a different thread in the process, the OS does the following:

1. Removes the old software thread from the hardware thread by interrupting its execution. Save the old software thread's state, e.g., register values (including PC value) and stack pointer to memory. Because threads in the same process share memory, we keep any memory tables.[^vm]
1. Start executing a different software thread. Load its state into the hardware thread's registers (including the thread's PC value). Then, run the hardware thread by reading the value of the PC (which is the address of the next instruction of the newly active thread).

[^vm]: We use the term "memory tables" colloquially here to refer to all extra information to speed up memory access needed for this particular process. We mean caches and [virtual memory page tables](/courses/cs61c/learn/lec36#learning-outcomes).

The OS can also perform context switches to multiplex different processes. We leave the description of process context switches to a [later section](/courses/cs61c/learn/lec36#process-context-switches)

### Hardware Multithreading

Up until now we have maintained that **one core** has **one hardware thread** running on it. Some architectures can support **hardware multithreading**—when we run *m*ultiple hardware threads* on the same core.

* **Logical CPUs**: Effectively, the number of hardware threads.
* **Physical CPUs** are the true number of hardware cores, where each core could potentially have multiple logical CPUs due to multithreading.

Intel chips use hardware multithreading[^intel], whereas many modern Apple chips do not. The below `lscpu` command[^hive-lscpu] run on our course hive machines tells us that we have six physical cores and two threads per core for a total of 12 logical CPUs.

```bash

$ lscpu
CPU(s):                   12
  On-line CPU(s) list:    0-11
Vendor ID:                GenuineIntel
  Model name:             Intel(R) Core(TM) 
                          i7-8700T CPU @ 2.40GHz
    CPU family:           6
    Model:                158
    Thread(s) per core:   2
    Core(s) per socket:   6
    Socket(s):            1
```

[^intel]: Intel uses yet another term to describe hardware multithreading: hyperthreading. Woo terminology!!

[^hive-lscpu]: `lscpu` also lists the extensions available on this machine: `pu vme de pse tsc msr pae mce cx8 apic sep mtrr pge mca cmov pat pse36 clflush dts acpi mmx fxsr sse sse2 ss ht tm pbe syscall nx pdpe1gb rdtscp lm constant_tsc art arch_perfmon pebs bts rep_good nopl xtopology nonstop_tsc cpuid aperfmperf pni pclmulqdq dtes64 monitor ds_cpl vmx smx est tm2 ssse3 sdbg fma cx16 xtpr pdcm pcid sse4_1 sse4_2 x2a pic movbe popcnt tsc_deadline_timer aes xsave avx f16c rdrand lahf_lm abm 3dnowprefetch cpuid_fault epb pti ssbd ibrs ibpb stibp tpr_shadow flexpriority ept vpid ept_ad fsgsbase tsc_adjust bmi1 avx2 smep bmi2 erms invpcid mpx rdseed adx smap clflushopt intel_pt xsaveopt xsavec xgetbv1 xsaves dtherm ida arat pln pts hwp hwp_notify hwp_act_window hwp_epp vnmimd_clear flush_l1d arch_capabilities ibpb_exit_to_user`

> **Note:** Hardware multithreading is out of scope
>
> Hardware multithreading is out of scope for this course. Just know that it exists so that you can understand your computer's specifications. Watch the lecture video for more information.
>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 33.4 - Thread-Level Parallelism I: Multithreading" <https://www.youtube.com/embed/_ZL8Z81yI5w>

>

Briefly—the hardware multithreading model is in fig-hardware-multithreading. Here, each core can run multiple threads at the same time. The two hardware threads share resources like the cache, the ALU unit, etc., but have separate state (PC, registers, etc.) This design leverages "Moore's Law" because transistors are aplenty.

![Block diagram of a core exposing multiple hardware thread contexts with separate PCs and register files while sharing execution units and caches, illustrating simultaneous multithreading or hyper-threading style overlap.](/learn/cs61c/assets/parallel-tlp-hardware-multithreading.webp)

*Hardware multithreading: multiple threads *active* in the same processor.*

Hardware multithreading reduces the overhead of a context switch. When the active hardware thread encounters a cache miss, the other hardware thread can be swapped in quickly and run until the data for the original hardware thread is available.

## OpenMP

### Learning Outcomes

* Define an OpenMP thread.
* Write C code that leverages OpenMP parallelization with the pragma `#pragma omp parallel`.
* Write C code that leverages OpenMP for-loop worksharing with the pragma `#pragma omp parallel for`. Explain what worksharing means.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 34.2 - Thread-Level Parallelism II: OpenMP" <https://www.youtube.com/embed/--GhW3gvalE>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 34.1 - Thread-Level Parallelism II: Parallel Programming Languages" <https://www.youtube.com/embed/vyTwKNWKpLw>

>

**OpenMP** stands for "Open Multi-Processing" and is an API[^api] with language extensions for C, C++, and Fortran. OpenMP enables **multi-threaded, shared memory parallelism** with the [fork-join model](https://notes.cs61c.org/content/parallel-I/parallel-I-multithreading#fig-fork-join).

[^api]: Application Programming Interface

OpenMP is a portable, standardized API supported on many compilers, including GCC. We can write parallel programs in high-level code then compile easily:

* Include the `<omp.h>` library in your C code: `#include <omp.h>`
* Provide an additional flag to your `gcc` compiler: `gcc -fopenmp foo.c`

In C, OpenMP uses compiler directives called **pragmas**. Pragmas are a [C preprocessor mechanism](/courses/cs61c/learn/lec03#c-preprocessor-macros-define) provided for language extension.[^pragmas] OpenMP uses this mechanism because compilers that don't recognize a pragma are supposed to ignore them, meaning that C code with embedded OpenMP pragmas can still feasibly compile and run on a sequential computer.

[^pragmas]: Commonly implemented pragmas not covered in this course: structure packing, symbol aliasing, floating point exception modes.

### OpenMP Hello World

OpenMP C program: `hello_world.c`

```c

#include <stdio.h>
#include <omp.h>
int main() {
  /* Fork team of threads with private variable tid */
  #pragma omp parallel
  {
    int tid = omp_get_thread_num(); /* get thread id */
    printf("Hello World from thread = %d\n", tid);
    /* Only main thread does this */
    if (tid == 0) {
      printf("Number of threads = %d\n",
             omp_get_num_threads());
    }
  } /* All threads join main and terminate */
  return 0;
}
```

Output:

```bash
$ ./hello_world
Hello World from thread = 0
Number of threads = 12
Hello World from thread = 2
Hello World from thread = 7
Hello World from thread = 1
Hello World from thread = 9
Hello World from thread = 5
Hello World from thread = 8
Hello World from thread = 3
Hello World from thread = 11
Hello World from thread = 10
Hello World from thread = 4
Hello World from thread = 6
```

In the above code, the main thread forks into a team of parallel subthreads. Each subthread executes the parallel region (delineated by the `parallel` directive) concurrently, before control returns to the main thread.

### OpenMP Constructs

#### Parallel region

A **parallel region** is a code section executed in parallel and is delineated by the `parallel` construct. In the [above code](#openmp-hello-world), the parallel region spans Lines 6 to 14.

#### OpenMP Thread

OpenMP creates as many **software threads** as specified in the environment variable `OMP_NUM_THREADS`. During execution, each OpenMP (software) thread is multiplexed onto the available hardware threads.

To specify the number of threads, use `omp_set_num_threads(x);` outside the parallel region. Otherwise, by default, the number of OpenMP threads is set to the maximum number of hardware threads on the machine. We saw [earlier](#hardware-multithreading) that the course hive machines have 12 hardware threads.

| OpenMP Intrinsic | Description |
| :--- | :--- |
| `omp_set_num_threads(x);` | Set number of threads to x. |
| `num_th = omp_get_num_threads();` | Get number of threads. |
| `tid = omp_get_thread_num();` | Get Thread ID number. |

It is certainly possible to specify more OpenMP threads than hardware threads. There are likely other concurrent tasks running on the same machine. If your OpenMP parallel regions has significant I/O or memory accesses, multiplexing is somewhat inevitable. Be wary of too much context switching on a shared machine: during peak times, timing OpenMP programs may inadvertently measure shared machine workload, and not the benchmark target. Read more about OpenMP timing when we build our [OpenMP DGEMM benchmark](#learning-outcomes-3)

#### Shared and Private Variables

OpenMP has both shared and private variables.

* **Shared variables**, where all threads read/write the same variable. Shared variables are those declared outside of the parallel region, heap-allocated variables, and static variables.
* **Private variables**, where each thread has its own copy of the variable. Private variables are those declared inside the parallel region; they will be allocated to the thread's own stack frame (review thread state in [this section](#thread-state)).

```c
  int var1, var2;
  char *var3 = malloc(…);
  #pragma omp parallel private(var2)
  {
    int var4;
    // var1 shared (default)
    // var2 private
    // var3 shared (heap)
    // var4 private (thread’s stack)
    …
  }
```

### OpenMP Worksharing with `for`

In our [hello world example](#openmp-hello-world), the parallel region work was replicated across all OpenMP threads. In practice, we may want to write multi-threaded programs for **worksharing**, where we _split/partition_ and _distribute_ the work across OpenMP threads.

The OpenMP `for` construct can be associated with a parallel region's `for` loop within a parallel region. Given this construct, the run-time system determines which chunk of loop iterations to assign to each thread. At a high-level, the code

```c
#include <omp.h>

omp_set_num_threads(4);
#pragma omp parallel for
for (int i=0; i<100; i++) { 
    ...
}
```

will generate four subthreads:

1. `for (int i=0; i<25; i++) { … }`
1. `for (int i=25; i<50; i++) { … }`
1. `for (int i=50; i<75; i++) { … }`
1. `for (int i=75; i<100; i++) { … }`

The above example of the `#pragma omp parallel for` directive is sufficient for most workloads in this class. For those curious, there are two directives at play:

* `#pragma omp parallel` declares a parallel region
* `#pragma omp for` declares a worksharing for-loop within a parallel region

If a parallel region is one giant `for` loop, we can combine the two declarations with `#pragma omp parallel for`. For those curious, check out the [related example](#example-3-more-on-the-for-directive).

### Beyond OpenMP

There is no universal solution to parallel programming. OpenMP assumes a fork-join model, though different models are needed for different applications. tab-tlp-pros-cons lists the benefits of the OpenMP parallel programming model.

| Assumption | Pros | Cons |
| :-- | :-- | :-- |
| Threads are an explicit programming model with full programmer control over parallelization | - Compiler directives are simple and easy to use <br/> - Legacy serial code does not need to be rewritten | - Compiler must support OpenMP (e.g. gcc 4.2)<br/> -Amdahl's law is gonna get you after not too many cores |
| Multiple threads operate in a shared memory environment. | - Reduces memory requirements<br/>- Programmer need not worry (that much) about data placement | - Code can only be run in shared memory environments<br/> -Synchronizing use of shared resources is hard |

Parallel programming needs can be very-problem specific—scientific computing, machine learning, web servers, I/O-heavy applications, etc. As a result, other models—e.g, message passing for process-level parallelism, with concurrent independent tasks—may be needed.

> **Note:** Show some parallel programming languages
>
> * ActorScript
> * Ada
> * Afnix
> * Alef
> * Alice
> * APL
> * Axum
> * Chapel
> * Cilk
> * Clean
> * Clojure
> * Concurrent C
> * Concurrent Haskell
> * Concurrent ML
> * Concurrent Pascal
> * CUDA
> * Curry
> * E
> * Eiffel
> * Erlang
> * Fortran 90
> * Go
> * Io
> * Janus
> * Java
> * JoCaml
> * Join
> * Joule
> * Joyce
> * LabVIEW
> * Limbo
> * Linda
> * Modula-3
> * MultiLisp
> * Occam
> * occam-π
> * Orc
> * Oz
> * Pict
> * Reia
> * SALSA
> * Scala
> * SISAL
> * SR
> * Stackless Python
> * SuperPascal
> * VHDL
> * XC

## DGEMM: MIMD with OpenMP

### Learning Outcomes

* Compare threaded matrix multiplication with sequential programs.
* Compare performance using different `gcc` optimization flags: `-O0`, `-O2`, `-O3`.

This section is the final and largest step in our incremental performance journey of adapting DGEMM to the underlying hardware of our course hive machines. we use OpenMP to write threaded code that can utilize multiple cores.

Before continuing, we recommend reviewing:

* [DGEMM benchmark](/courses/cs61c/learn/lec30#demo-information)
* [Performance optimizations](/courses/cs61c/learn/lec30#learning-outcomes-3) on a sequential program
* [DGEMM on a SIMD architecture](/courses/cs61c/learn/lec31#learning-outcomes-2)

> The official notes here embed content from another section (#fig-dgemm), which is not reproduced on this site; see the original course notes: <https://notes.cs61c.org/content/parallel-tlp/>

> **Tip:** DGEMM Benchmark with MIMD
>
> Updated benchmark:
>
> * GCC: no optimization (flag `-O0`) unless otherwise stated
> * Matrix dimensions: 512 by 512 (the precise matrices may vary by program)
> * Timing library: `<openmp.h>` (not `<time.h>`)
> * Machine: Course hive machines (6-core, 12 hardware threads)
> * Intel SIMD extension: AVX (256-bit-wide registers packing **four** double-precision floating point values)
>
> See lecture for example benchmark code. The benchmark will be hosted on the course notes in a future semester.

**Timing** With non-threaded programs, we used the C standard library `<time.h>` to measure program time. However, on Linux, `clock()` measures CPU time across all threads, which will lead to an overall **over**-estimate. In the programs below, we will use `omp_get_wtime()` to get the **wall time** from the main thread; this time will be consistent within the main thread but not across threads. Read more on the [OpenMP docs.](https://www.openmp.org/spec-html/5.0/openmpsu160.html).

**[OpenMP Timing]**

```c
#include <omp.h>
int main() {
  ...

  double start = omp_get_wtime();
  matrix_d_t* C = dgemm(A, B); // threaded
  double end = omp_get_wtime();

  // execution time in seconds
  double delta_time = end - start;
  ...
}
```

**[<time.h> Timing]**

> The official notes here embed content from another section (#code-time-h), which is not reproduced on this site; see the original course notes: <https://notes.cs61c.org/content/parallel-tlp/>

### DGEMM 11: OpenMP DGEMM

In the [below code](#dgemm-11-openmp-dgemm), line 5 is the single insertion that makes this code run on multiple processors. Line 5, `#pragma omp parallel for`, is an OpenMP pragma  that tells the compiler to use multiple threads in the outermost loop. The resulting compiled program spreads the work of the outermost loop across the 12 threads on the course hive machines. For a 512 x 512 matrix multiplication, each thread then processes about 42 iterations of the loop.

**[DGEMM, MIMD]**

```c

matrix_d_t *dgemm_openmp(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols != B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);

  #pragma omp parallel for
  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j++) {
      double sum = 0;
      for (int k = 0; k < A->ncols; k++) {
        sum += A->data[i*A->ncols+k]*B->data[k*B->ncols+j];
      }
      C->data[i*C->ncols+j] = sum;
    }
  }
  return C;
}

```

**[DGEMM (original)]**

> The official notes here embed content from another section (#code-dgemm); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/parallel-tlp/>

Even with no `gcc` compiler optimizations, our threaded OpenMP DGEMM is now _blazingly_ fast compared to all optimizations we tried earlier _and even compared to NumPy_:

```bash
C                  0.768672 seconds
python NumPy:      0.000964 seconds
registers:         0.277462 seconds
simd,naive:        0.416584 seconds
openmp:            0.131526 seconds
```

### DGEMM 12: OpenMP Tiled SIMD DGEMM

This is our final program optimization. Recall what we said [earlier](/courses/cs61c/learn/lec31#learning-outcomes):

> The official notes here embed content from another section (#sec-spmd); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/parallel-tlp/>

The [below code](#dgemm-12-openmp-tiled-simd-dgemm) combines our core optimizations:

* Use Intel Intrinsics to leverage SIMD for floating point operations.
* Use cache blocking to tile computation of multiple elements of C simultaneously.
* Use OpenMP to spread the outermost loop across all threads.

**[DGEMM, OpenMP Tiled SIMD]**

```c

static inline void matmul_simd_tile(int si, int sj, int sk,
                 matrix_d_t *A, matrix_d_t *B, matrix_d_t *C) {
    for (int i = si; i < si + BLOCKSIZE; i++) {
        for (int j = sj; j < sj + BLOCKSIZE; j+=4) { // 4 doubles at a time
            avx256_t v_C = avx_load(C->data+i*C->ncols+j);

            for (int k = sk; k < sk + BLOCKSIZE; k++) {
                avx256_t s_A = avx_set_num(A->data[(i*A->ncols)+k]);
                avx256_t v_B = avx_load(B->data+k*B->ncols+j);
                v_C = avx_mul_add(s_A, v_B, v_C);
            }
            avx_store(C->data+i*C->ncols+j, v_C);
        }
    }
}
matrix_d_t *dgemm_openmp_simd_block(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  #pragma omp parallel for
  for (int sj = 0; sj < B->ncols; sj += BLOCKSIZE) {
      for (int si = 0; si < A->nrows; si += BLOCKSIZE) {
            for (int sk = 0; sk < A->ncols; sk+= BLOCKSIZE) {
                matmul_simd_tile(si, sj, sk, A, B, C);
            }
    }
  }
  return C;
}

```

**[DGEMM Tiled SIMD]**

> The official notes embed the content of another section here (#code-dgemm-simd-tile); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/parallel-tlp/>

**[AVX intrinsics]**

> The official notes embed the content of another section here (#code-dgemm-avx); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/parallel-tlp/>

Combining Intel SIMD Intrinsics and OpenMP gives us our fastest matrix multiplication yet:

```bash
C                  0.768672 seconds
python NumPy:      0.000964 seconds
registers:         0.277462 seconds
simd,naive:        0.416584 seconds
openmp:            0.131526 seconds
openmp,simd,tiled: 0.069595 seconds
```

### DGEMM 13: GCC Optimizations

Again, let's compile using different `gcc` optimization flags in tab-dgemm-gcc-mimd. With certain optimization flags, SIMD runs somewhat comparably. But in general, the OpenMP threaded versions run fast; this performance gain with minimal code edits is extra appealing.

*Threaded DGEMM runtime (in seconds) with different optimization flags.*

|  |  |  |  |  |
|---|---|---|---|---|
| Program | `-O0` | `-O1` | `-O2` | `-O3` |
| [DGEMM](/courses/cs61c/learn/lec30#the-dgemm-code-benchmark) (original) | 0.768672 | 0.197168 | 0.197538 | 0.193889 |
| [DGEMM, naive SIMD](/courses/cs61c/learn/lec31#dgemm-simd-code) | 0.416584 | 0.048405 | 0.049970 | 0.049045 |
| [DGEMM tile SIMD](/courses/cs61c/learn/lec31#dgemm-simd-code) | 0.356344 | 0.033386 | 0.035177 | 0.037030 |
| [DGEMM, threaded](#dgemm-11-openmp-dgemm) | 0.131526 | 0.050824 | 0.039006 | 0.046711 |
| [DGEMM, threaded, tile SIMD](#dgemm-12-openmp-tiled-simd-dgemm) | 0.069595 | 0.012494 | 0.012640 | 0.013847 |

## OpenMP Examples

### Example 1: Arrays

OpenMP C program: `for.c`

```c
#include <stdio.h>
#include <omp.h>
int main() {
  omp_set_num_threads(4);
  int a[] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9};
  const int N = sizeof(a)/sizeof(int);

  #pragma omp parallel for
  for (int i = 0; i < N; i++) {
    printf("thread %d, i = %2d\n", omp_get_thread_num(), i);
    a[i] = a[i] + 10 * omp_get_thread_num();
  }

  for (int i = 0; i < N; i++) {
    printf("%02d ", a[i]);
  }
  printf("\n");
  return 0;
}
```

Output:

```bash
$ gcc -fopenmp -o for for.c
$ ./for
thread 0, i =  0
thread 1, i =  3
thread 2, i =  6
thread 3, i =  8
thread 0, i =  1
thread 1, i =  4
thread 2, i =  7
thread 3, i =  9
thread 0, i =  2
thread 1, i =  5
00 01 02 13 14 15 26 27 38 39 
```

### Example 2: Computing $\pi$

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 34.3 - Thread-Level Parallelism II: Computing Pi" <https://www.youtube.com/embed/bqdaOK9mHeU>

>

We can compute $\pi$ with numerical integration[^compute-pi]:

$$\pi = \int_0^1 \frac{4.0}{1+x^2} dx$$

[^compute-pi]: Review calculus (e.g., [wikipedia](https://en.wikipedia.org/wiki/Pi)), or trust me. Briefly: a unit circle satisfies the Cartesian coordinate equation $x^2 + y^2 = 1$. The arc length of the top-half of the circle is $\pi = \int_{-1}^1 \frac{dx}{\sqrt{1 - x^2}}$. Use calculus rules to get $\pi = \int_0^1 \frac{4}{1+x^2} dx$.

We can use Riemann's sum to approximate the integral as a sum of $N$ rectangles:

$$\pi \approx \sum_{i=0}^N F(x_i) \Delta x,$$

where the $i$-th rectangle has width $\Delta x$ and height $F(x_i) = \frac{4}{1+x^2}$ at the middle of interval $i$.

> 🎥 Official Lecture Video (YouTube): "Slides associated with the code in this section. Access [original Google Slides](https://docs.google.com/presentation/d/1XyhToa61fNXXBWOOerjT5AgiJs_-iLQI/edit?usp=sharing&ouid=113745915748997113650&rtpof=true&sd=true)" <https://docs.google.com/presentation/d/e/2PACX-1vQj4u8ExC2O8m288BGtkBQzM8SE0bj8TQDCTo9a06ZGIZ-fFBP2y4CDS9Ih_3U0hw/pubembed?start=false&loop=false>

*Slides version of the code below, with some additional diagrams.*

**[Sequential Pi]**

```c
#include <stdio.h>

int main(void) {
  const long num_steps = 10;
  double step = 1.0/((double) num_steps);
  double sum = 0.0;
  for (int i = 0; i < num_steps; i++) {
    double x = (i + 0.5) * step;
    sum += 4.0 * step/(1.0 + x*x);
  }
  printf("pi = %6.12f\n", sum);

  return 0;
}
```

Output:

```bash
pi = 3.142425985001
```

Resembles $\pi$, but not very accurate. Let’s increase `num_steps` and parallelize.

**[Parallelize 1]**

```c
#include <stdio.h>
#include <omp.h>

int main(void) {
  const long num_steps = 10;
  double step = 1.0/((double) num_steps);
  double sum = 0.0;
  #pragma omp parallel for
  for (int i = 0; i < num_steps; i++) {
    double x = (i + 0.5) * step;
    sum += 4.0 * step/(1.0 + x*x);
  }
  printf("pi = %6.12f\n", sum);

  return 0;
}
```

Problem: Each thread needs access to the shared variable `sum`. But multiple threads updating `sum` concurrently causes a [data race](/courses/cs61c/learn/lec33#learning-outcomes)!

**[Parallelize 2]**

Compute a `sum` array, chunked into components of the Riemann's Sum. Then, add up the elements of the `sum` array.

```c
#include <stdio.h>
#include <omp.h>

int main(void) {
  const int NUM_THREADS = 4;
  omp_set_num_threads(NUM_THREADS);

  double sum[NUM_THREADS];
  for (int tid = 0; tid < NUM_THREADS; tid++) {
    sum[tid] = 0;
  }

  const long num_steps = 10;
  double step = 1.0/((double) num_steps);
  #pragma omp parallel
  {
    int tid = omp_get_thread_num();
    for (int i = tid; i < num_steps; i+= NUM_THREADS) {
      double x = (i + 0.5) * step;
      sum[tid] += 4.0 * step/(1.0 + x*x);
      printf("i = %3d, tid = %3d\n", i, tid);
    }
  }

  double pi = 0;
  for (int tid = 0; tid < NUM_THREADS; tid++) {
    pi += sum[tid];
  }
  printf("pi = %6.12f\n", pi);

  return 0;
}
```

Output:

```bash
$ ./pi
i =  1,  tid =  1
i =  0,  tid =  0
i =  2,  tid =  2
i =  3,  tid =  3
i =  5,  tid =  1
i =  4,  tid =  0
i =  6,  tid =  2
i =  7,  tid =  3
i =  9,  tid =  1
i =  8,  tid =  0
pi = 3.142425985001
```

**[Parallelize 3: Scale Up]**

Scale up: `num_steps` = 10{sup}`6`

```c
#include <stdio.h>
#include <omp.h>

int main(void) {
  const int NUM_THREADS = 4;
  omp_set_num_threads(NUM_THREADS);

  double sum[NUM_THREADS];
  for (int tid = 0; tid < NUM_THREADS; tid++) {
    sum[tid] = 0;
  }

  const long num_steps = 1000000;
  double step = 1.0/((double) num_steps);
  #pragma omp parallel
  {
    int tid = omp_get_thread_num();
    for (int i = tid; i < num_steps; i+= NUM_THREADS) {
      double x = (i + 0.5) * step;
      sum[tid] += 4.0 * step/(1.0 + x*x);
      // printf("i = %3d, tid = %3d\n", i, tid);
    }
  }

  double pi = 0;
  for (int tid = 0; tid < NUM_THREADS; tid++) {
    pi += sum[tid];
  }
  printf("pi = %6.12f\n", pi);

  return 0;
}
```

Output:

```bash
$ ./pi
pi = 3.141592653590
```

Verify how many digits are correct!

<!-- tab-set -->

This example is adapted from the OpenMP "Hands On Tutorial" from SC08.[^openmp-sc08] View the original [slides PDF](https://www.openmp.org/wp-content/uploads/omp-hands-on-SC08.pdf).
[^openmp-sc08]: Tim Mattson and Larry Meadows, SC08 OpenMP "Hands On Tutorial." 2008. [Access on OpenMP website](https://www.openmp.org/uncategorized/sc08-openmp-hands-on-tutorial-available/)

### Example 3: More on the `for` Directive

This section expands on the OpenMP directive `for` described in an [earlier section](#openmp-worksharing-with-for). Consider the below program, which uses a loop to assign elements of a giant heap-allocated array:

```c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  for (int i = 0; i < LENGTH; i++) {
      arr[i] = ...;
  }
}
```

Toggle between the cards below to compare different parallelizations of this program. Assume that `OMP_NUM_THREADS` on this machine is 12.

**[Code 1]**

```c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel
  {
    for(int i = 0; i < LENGTH; i++) {
      arr[i] = ...;
    }
  }
}
```

**[Code 2]**

```c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel
  {
    int tid = omp_get_thread_num();
    int num_threads = omp_get_num_threads();
    for(int i = tid; i < LENGTH; i+= num_threads) {
      arr[i] = ...;
    }
  }
}
```

**[Code 3]**

```c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel
  {
    int tid = omp_get_thread_num();
    int num_threads = omp_get_num_threads();
    int thread_start = tid * LENGTH / num_threads;
    int thread_end = (tid+1)*LENGTH / num_threads;
    for(int i = thread_start; i < thread_end; i++) {
      arr[i] = ...;
    }
  }
}
```

**[Code 4]**

```c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel
  {
    #pragma omp for
    for(int i = 0; i < LENGTH; i++) {
      arr[i] = ...;
    }
  }
}
```

**[Code 5]**

```c
#define LENGTH (1 << 27)
int main(void) {
  char *arr = malloc(sizeof(char) * LENGTH);
  #pragma omp parallel for
  for(int i = 0; i < LENGTH; i++) {
    arr[i] = ...;
  }
}
```

<!-- tab-set-->





<!-- GOT TO HERE

make two different tab sets, which are synced-->

**[Explanation 1]**

Duplicates work. The for-loop is repeated 12 times, so each array element is assigned 12 times.

**[Explanation 2]**

"Interweaves" array access between threads. If there are 12 OpenMP threads, then thread 0 accesses elements 0, 12, 24, etc.; thread 1 accesses elements 1, 13, 25, etc. Potentially wasteful memory access pattern.

**[Explanation 3]**

"Chunks" array sections by thread. If there are 12 OpenMP threads, then thread 0 accesses elements 0 through `LENGTH/12 - 1`; thread 1 elements `LENGTH/12` through element `2*LENGTH/12`, etc. Same as Code 4 and Code 5.

**[Explanation 4]**

Same as Code 3 and Code 5. Here, the `#pragma omp for` directive specifies loop work-sharing, which is then planned via OpenMP.

**[Explanation 5]**

Same as Code 3 and Code 4. Like Code 4, the loop work-sharing is planned via OpenMP, though the code is more readable because of the combined directive `#pragma omp parallel for`.

<!-- tab-set-->