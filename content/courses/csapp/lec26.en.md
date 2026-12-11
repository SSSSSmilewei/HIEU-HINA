> These lecture notes were prepared by the HINA Association based on the official CMU 15-213/18-213 Fall 2015 slides and Computer Systems: A Programmer's Perspective (3rd edition) for bilingual teaching on this site; concepts and worked examples are copyrighted by the original course staff and the textbook authors, and are used for non-commercial learning within our school only.

## Lecture 26: Thread-Level Parallelism (Elective)

The previous two lectures settled whether concurrent programs are correct; this one switches dimensions and asks whether they are fast. Modern CPUs draw their parallel capacity from hardware: multiple cores, hyper-threading, layers of cache. This lecture explains that hardware, uses Amdahl's law to compute the ceiling on parallel gains, exposes false sharing as the performance assassin, and looks at why the measured speedup curve for parallel summation flattens after four cores. Finally, it gathers the whole course under the theme of "abstraction and translation" and offers a roadmap for what to study next. This lecture is elective and has no lab, but its concepts reappear throughout every later systems course — it is also the course's closing chapter.

### Multicore and Hyper-Threading: How Hardware Parallelizes

Around 2005 the road of harvesting performance through clock frequency ran out: power and heat worsen super-linearly (dynamic power grows roughly with the square of frequency and voltage, and raising frequency usually means raising voltage too), chips could no longer afford it, and single-core annual speedups slid from "doubling" to single-digit percentages. Vendors turned to multicore: fabricating several complete CPU cores onto one die so that several instruction streams truly execute at once — when one core stopped getting faster, add more cores. The typical organization: each core owns private L1 (split instruction/data) and L2 caches, the L3 (last-level cache, LLC) is shared by all cores, and below sits unified memory. Caches closer to the core are faster and smaller, and the shared L3 lets cores exchange data without actually touching memory.

| Level | Ownership | Order of magnitude |
| --- | --- | --- |
| L1 | Private per core (separate I and D) | A few cycles, tens of KB |
| L2 | Private per core | A dozen-odd cycles, hundreds of KB |
| L3 | Shared by all cores | Tens of cycles, a few MB to tens of MB |
| Memory | Shared by all | A hundred-plus cycles and up |

Multicore raises a new question: the same data may hold copies in the private caches of several cores. The cache coherence protocol keeps all cores "seeing the same value" at the same address. The most-used family is MESI, which tags every cache line with one of four states: M (Modified, exclusive to this core and dirty, memory is stale), E (Exclusive, exclusive and clean), S (Shared, several cores hold copies matching memory), I (Invalid, this core's copy is void). States migrate with events: core A reads a line and gets E; core B reads it too and both drop to S; core A wants to write, so it first broadcasts an invalidation that knocks B's copy to I and promotes itself to M; when B reads again it finds the line invalid and fetches the new value over the inter-core channel. Writing a line in S state necessarily triggers a round of invalidate/acquire messages; this coherence traffic is the tax parallel programs cannot see but cannot dodge, and the next section shows what its explosion looks like.

Hyper-threading (simultaneous multi-threading, SMT) is the other parallel trick: one physical core carries two sets of architectural state — its own registers and program counter — presenting two logical cores. When one thread stalls on memory (or a long-latency pipeline instruction), the core immediately switches to executing the other thread's instructions, hiding the wait. Note that the resources remain shared: execution units, L1/L2 — two threads together usually win only 20%–30% more throughput, never double. When the task manager shows more "logical processors" than "physical cores," the extra ones are hyper-threads. A practical aside: hyper-threading helps memory-latency-sensitive workloads (frequent misses, low cache hit rates) most, and is nearly invisible to compute-bound ones; some HPC clusters simply switch it off in the firmware for more predictable performance.

### Concurrency versus Parallelism

Concurrency is a logical property: several flows of control overlap in time — taking turns on a single core counts. Parallelism is a physical property: several flows of control truly execute at the same instant — hardware units must exist. Kitchen analogy: one cook alternating between two dishes is concurrency; two cooks each at their own stove is parallelism.

For the programmer: concurrency determines how the program is written (how to split tasks, how to synchronize — the previous lecture), while parallelism determines how fast it runs (how many truly-simultaneous units the hardware provides). The two are independent: a concurrent program must still be correct on a single core, and a serial program on eight cores does not get faster by itself. Check with course examples: the block-summed parallel summation of Lecture 25 is both concurrent (several flows) and parallel (reaping the benefit on multiple cores); a browser's UI thread and download thread are a concurrent design, but on a single-core phone they merely take turns — correctness comes from synchronization, not from core count.

### Amdahl's Law

Parallel gains have a mathematical ceiling. Suppose a fraction α of the work parallelizes perfectly and the remaining 1 − α is serial; give the parallel part a k-fold hardware speedup, and the overall speedup is:

$$S = \frac{1}{(1-\alpha) + \frac{\alpha}{k}}$$

Run the numbers twice. First: 10% serial (α = 0.9), four cores (k = 4): S = 1/(0.1 + 0.225) ≈ 3.08, decent; but push k to infinity — infinitely many cores — and S = 1/0.1 = 10, full stop. The serial part is the narrow neck: 10% serial caps the overall speedup at 10 forever, no matter how many cores you buy. The second account is colder: if only half the program parallelizes (α = 0.5), infinitely many cores still buy exactly 2× — the first 50% of parallelization pays handsomely, the second 50% is mathematically not worth much. To reach a speedup of 9 or more, the serial fraction must drop below 11% — every step of parallelization magnifies the weight of what remains serial (initialization, merging results, the locks themselves).

The engineering moral is direct: profile first, find the serial segment, and attack the biggest bottleneck instead of blindly adding threads. A related notion is scaling: fix the problem size and vary only core count (strong scaling, capped by Amdahl), or grow the problem with the core count and watch throughput (weak scaling, often far more optimistic). State which one you measured before reporting parallel results.

### False Sharing

The coherence protocol invalidates copies at the granularity of a cache line (64 bytes in this course). So when two threads each write "their own" variables, if the two land on the same line, every write invalidates the other side's line, and the other side's next read must fetch it again — two unrelated hot variables fighting, the line ping-ponging between cores, coherence traffic exploding, performance collapsing. That is false sharing: variables that do not share in the program share in the cache line:

```c
/* two counters that (probably) share one 64-byte cache line */
long thread0_count, thread1_count;           /* false sharing! */

/* padded: each counter gets its own cache line */
struct aligned_counter {
    long value;
    char pad[56];                             /* 8 bytes + 56 = 64 */
} __attribute__((aligned(64)));
struct aligned_counter c0, c1;               /* no false sharing */
```

The cure is to keep hot variables off the same line: pad neighboring hot spots apart, or use alignas(64)/alignment attributes to give each variable a line of its own. If Lecture 25's parallel sum had merged by "each thread accumulating into global array slot [tid]," adjacent slots would sit exactly on the same cache line — switching to block-summed privates with each slot aligned to 64 bytes removes that knife. One easily misjudged detail: per-thread stacks do not false-share — different threads' stacks live in different memory regions, cached in different cores, out of each other's way; the real trap is adjacent fields in global or heap memory written by several threads, such as each thread updating its own element of a struct array. False sharing is the "perfectly correct program, mysteriously halved performance" problem — suspect it first when the symptom appears; Linux's perf tool family even locates coherence contention by cache line, pointing at the offending line of memory directly.

### Measurements: The Parallel Summation Curve

Put the block-summed parallel sum of Lecture 25 on a real four-core machine (eight logical cores with hyper-threading), and the typical speedup shape is: 1 for a single thread; near-linear at 2 and 4 threads; flat beyond the physical core count, often sagging with even more threads. The values below sketch that shape; absolute numbers vary by machine:

| Threads (illustrative) | Speedup |
| --- | --- |
| 1 | 1.0 |
| 2 | 1.9 |
| 4 | 3.1 |
| 8 | 3.0 |
| 16 | 2.7 |

The measurement itself has rules: pin threads to fixed cores so the scheduler stops shuffling them (thread affinity), repeat each configuration many times and take the median to tame jitter, and first make sure time is not going to malloc or page faults — measure the noise before measuring the parallelism, or the shape of the curve is fiction.

The flattening comes from three ceilings stacked: first, the serial merge and lock segments — Amdahl's law collecting its tax; second, coherence traffic rising with core count (false sharing amplifies it into a plunge); third, memory bandwidth saturation — all cores rushing memory at once, and the bus gives out first. That last layer is the memory wall: over the past two decades core counts doubled generation after generation while memory bandwidth barely moved — processors ever faster, storage ever further behind. Hardware answers with multi-channel memory and ever-deeper cache hierarchies, and newer directions pile memory in 3D stacks (HBM) or "move compute next to the data"; the software arsenal is unchanged: raise cache hit rates (the locality of Lectures 11–12), reduce shared writes, and keep each core's data far apart. Large multiprocessor servers add another layer: NUMA (non-uniform memory access) — memory belongs to particular sockets, and "remote" memory travels over inter-socket links — placing a thread and the data it touches on the same socket is basic hygiene on big machines.

### Course Summary

The course's throughline in one sentence: a computer system is a chain of "abstraction plus translation." The C programs we write are translated by the compiler into ISA-level instructions (Lectures 5–9); the processor translates the ISA again into the micro-operations it actually executes (the pipelines and performance of Lectures 4 and 10); caches make "absurdly slow, enormous memory" behave statistically like fast storage (Lectures 11–12); virtual memory gives every process "its own large, sparse memory" (Lectures 17–20); processes and signals let every program believe it owns the CPU (Lectures 14–15); files and sockets abstract networks and disks into readable/writable byte streams (Lectures 16 and 21–22); threads and synchronization pack several flows of execution into one address space (Lectures 23–25); and today's hardware parallelism multiplies it all by the core count. Every layer hides complexity behind a well-defined interface, and every layer is worth lifting the lid on — this course has been lifting lids one by one.

- From bits and two's complement to floating point (Lectures 2–4): the foundation under everything above.
- From assembly to buffer overflow (Lectures 5–9): what programs really look like on the machine.
- Optimization and the memory hierarchy (Lectures 10–12): locality is the key to performance.
- Linking, exceptional control flow, system-level I/O (Lectures 13–16): how a program becomes a process and meets the outside world.
- Virtual memory and dynamic allocation (Lectures 17–20): addresses are abstractions, allocation is engineering.
- Networking and concurrency (Lectures 21–25): connecting machines, multiplying flows of execution.

For what to study next: to go deeper into operating systems, scheduling, and how concurrency primitives are implemented, take an OS course (schedulers and kernel lock implementations are the sequel to Lectures 23–25; at CMU, 15-410); for instruction sets, microarchitecture, and coherence hardware, take computer architecture (e.g., 18-447); for how compilers generate those instruction sequences from Lecture 5, take compilers (e.g., 15-411); to continue the parallel line — multicore programming, GPUs, distribution — take parallel and distributed computing (e.g., 15-418); for why the protocol stack is designed the way it is, take computer networking. The "machine's-eye view" of CS:APP is the common ticket to all of them.

When leaving this course, beyond the checklist of facts, the transferable instincts are worth carrying: being able to translate a piece of C into its assembly and memory behavior in your head (see an array, know its cache behavior); when a bizarre bug appears, suspecting "the system layer" first instead of blaming gremlins — interrogating the machine with gdb, valgrind, strace; and writing concurrent code with reverence for "every interleaving," reasoning with invariants rather than intuition. These three matter more than any single section of content — and they are closest to the point of the course.

### Summary

- Multicore puts several complete cores on one die: L1/L2 private, L3 shared; MESI's four states keep per-core copies coherent — invalidate before writing, fetch on read — and coherence traffic is the invisible tax.
- Hyper-threading gives one core two architectural states to hide memory stalls by switching threads; resources stay shared — two threads are not two cores.
- Concurrency is logical overlap (fine on one core), parallelism is physical simultaneity (needs hardware); synchronization keeps the former correct, the latter decides speed.
- Amdahl's law: S = 1/((1−α) + α/k) — the serial fraction caps everything; 10% serial never beats 10×; hunt the serial bottleneck before adding cores.
- False sharing: distinct variables on one cache line, each write invalidating a line, traffic exploding; isolate hot variables on separate 64-byte lines — adjacent global or heap fields are the real disaster zone.
- The speedup curve flattens under the triple weight of Amdahl's serial segment, coherence traffic, and the memory wall; pin cores, repeat and take medians for trustworthy curves; locality remains the last weapon.
- The course in one view: every system layer is "abstraction plus translation," and operating systems, architecture, compilers, and networking are the four directions in which the view extends.
