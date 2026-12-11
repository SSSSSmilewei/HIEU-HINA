# Lecture 1: Why Parallelism? Why Efficiency?

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

This opening lecture answers two questions that frame the whole course: why must we write parallel programs, and why is "fast" not the whole goal? The first half of the answer is a hardware story told in the original CMU 15-418 slides: around 2004, the free ride from rising clock frequencies came to an end. The second half is about metrics: latency, throughput, and efficiency are three different axes, and "fast" covers only one of them. With these two questions settled, the architecture, programming abstractions, and optimization methods that follow have somewhere to stand.

## The Frequency Wall and the Power Wall

From 1986 to 2002, single-processor performance improved by roughly 50% per year. Three techniques did the work: raising clock frequency, deepening pipelines to exploit instruction-level parallelism, and building ever-larger caches. After 2003 that curve collapsed, and the pivotal change was that clock frequencies stalled at around 3–4 GHz instead of climbing with each new process generation. The reason is power. Dynamic power dissipation is approximately

$$
P_{\text{dyn}} = \alpha C V^{2} f
$$

where $\alpha$ is an activity factor, $C$ is the effective switched capacitance, $V$ is the supply voltage, and $f$ is the clock frequency. Power grows linearly with frequency, but pushing frequency higher usually requires raising the voltage too, so in practice power grows roughly with the cube of $f$. While Dennard scaling held, each process shrink lowered the voltage proportionally, power density stayed flat, and frequency could keep climbing. By the mid-2000s the voltage could no longer be scaled down — leakage current and noise margins set a floor — power density ran away, and cooling and power delivery hit their limits first: the "power wall." With frequency locked, Moore's law did not stop: transistors kept doubling, but architects spent the budget elsewhere: more cores on a chip and wider SIMD units rather than a faster single core. Performance growth now had to come from parallelism.

## Parallelism Is Not Free

The hardware moved; the software did not follow on its own. A sequential program written for one core still uses one core on a 16-core machine and runs at essentially the same speed. The industry called this the end of the free lunch. Performance is no longer automatic: the programmer must explicitly express the program in parallel — splitting the work across execution streams and managing their communication and synchronization. Parallelism also brings problems sequential code never had: races, deadlock, and load imbalance — both correctness and performance have to be relearned. And compilers cannot rescue arbitrary sequential code: decades of research show that automatic parallelization only captures limited, regular patterns. The stance of this course: parallelism is the programmer's responsibility, and good abstractions (ISPC, threads, and task systems in upcoming lectures) exist to make that responsibility lighter.

## Fast Is Not the Same as Efficient: Latency, Throughput, Energy

"Fast" splits into at least two measures. Latency is the time to complete one task end to end; throughput is the number of tasks completed per unit time. The classic analogy: for one traveler crossing an ocean as fast as possible, a supersonic jet wins on latency; for moving a thousand travelers, a jumbo jet wins on throughput. The two are not the same thing and do not always move together — parallel systems usually optimize throughput: many tasks are processed simultaneously, and the latency of any single task can even be longer than on a dedicated fast path.

There is a third axis: efficiency. How much energy, chip area, and money does the same work cost? The multicore era is friendly here: dynamic power scales roughly with $V^2 f$, so spreading the same total work across more cores at a lower frequency and voltage costs less energy, while pushing one core to its frequency limit slams straight into the power wall. The working definition of this course: high performance means high throughput and high efficiency together, not just fast.

## Amdahl's Law

The first quantitative ceiling on parallel benefit is Amdahl's law. Let $f$ be the fraction of a program's running time that must execute sequentially, with the remaining $1-f$ perfectly parallelizable. With $P$ processors, the speedup is bounded by

$$
S \le \frac{1}{f + \dfrac{1-f}{P}}
$$

Plug in numbers to feel the damage of the serial fraction (take $f = 25\%$):

$$
S(4) = \frac{1}{0.25 + 0.75/4} = \frac{1}{0.4375} \approx 2.29
$$

$$
S(100) = \frac{1}{0.25 + 0.75/100} = \frac{1}{0.2575} \approx 3.88
$$

Growing the machine from 4 to 100 cores lifts the bound only from 2.29 to 3.88; as $P \to \infty$, $S \to 1/f = 4$. A single quarter of serial residue caps a hundred cores below a 4× speedup. Two caveats. First, Amdahl's law assumes a fixed problem size (strong scaling); in practice problems often grow with the machine (weak scaling), whose more optimistic arithmetic is Gustafson's law. Second, the bound ignores communication and synchronization costs entirely, so real speedups are lower. Pushing $f$ down is the first priority of every optimization that follows.

## Course Map

- Lecture 2: inside the multi-core processor — pipelines, SIMD, caches, hardware multithreading, and the roofline model.
- Lectures 3–5: programming abstractions and performance — ISPC and SPMD, the four-step recipe, work distribution and scheduling.
- Lectures 6–8: locality and communication, GPUs, and data-parallel thinking.
- Lecture 9: message passing and distributed computing (Spark).
- Lectures 10–13: cache and memory coherence, locks and lock-free programming, transactional memory.
- Lectures 14–15: heterogeneous parallelism, graph processing, and the wrap-up.

Two threads run through the course from this lecture on: looking inward, understanding the machine (architecture sets the ceiling); looking outward, expressing parallelism efficiently (abstractions decide how much of that ceiling you actually collect).
