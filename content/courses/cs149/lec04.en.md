# Lecture 4: Parallel Programming Basics

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

Lecture 3 handed the distribution decisions to an abstraction (the compiler does it behind `foreach`). This lecture goes the other way and opens up the original recipe for hand-writing parallel programs — what each of the four steps decompose, assign, orchestrate, map is about, and how to keep synchronization correct in a shared address space.

## The Recipe: Decompose, Assign, Orchestrate, Map

Decompose: cut the program's work into tasks. Granularity is the key: too coarse starves the cores, too fine lets scheduling overhead eat the gains; the rule of thumb is noticeably more tasks than cores, each task big enough to be worth it. Assign: give tasks to threads while chasing three goals at once — load balance, data locality, and low communication — of which the latter two often pull against each other. Orchestrate: structure the threads' data accesses and synchronization: when to lock, when to merge partial results, in what order to communicate. Map: place threads onto concrete execution contexts (which core, pinned or floating) — a step usually delegated to the operating system or the runtime. The four steps are not a waterfall: every decision in decomposition and assignment shapes the communication volume, which in turn constrains the orchestration choices.

Division of labor matters too: decomposition and assignment are usually explicit programmer decisions (or delegated to libraries and compilers), while mapping is mostly the system's job. The higher the abstraction level (say ISPC's `foreach`), the more of the four steps the system takes over — that is what "abstraction" concretely means in parallel programming.

## Data Parallelism and Task Parallelism

The two most common forms of decomposition. Data parallelism: one operation applied to every element of a large data set, with elements independent of each other — Lecture 3's sinx is the canonical example; partitioning the data is partitioning the work. Task parallelism: the program is cut into threads or stages that do different things, classically as a pipeline: download, decompress, and playback form three pipeline stages, each stage's output feeding the next; the data flowing between stages is the communication, and the pipeline's depth determines how much work overlaps. Real programs mix both: a data-parallel main body with a task-parallel pipeline embedded inside.

## Synchronization Basics: Atomicity, Mutual Exclusion, Critical Sections

In a shared address space, communication is "reading and writing shared variables," and the trouble is that reads and writes from multiple threads interleave. Take the humblest statement `sum += local`: it is a read-modify-write, three steps, not atomic. Two threads executing it at the same time may both read the old value, each add its own contribution, and write back one after the other — the later write clobbers the earlier one, an update vanishes (lost update), and the result is too small. Three terms to keep straight: atomicity (an operation happens completely or not at all, with no intermediate state observable by others); mutual exclusion (at most one thread inside a given region at any moment); critical section (the region accessing shared resources that must run under exclusion). The standard engineering answer is a mutex wrapping the critical section; locks are built on atomic instructions (test-and-set, compare-and-swap), and their implementation and pitfalls are Lecture 12's subject. The array-sum example shows the canonical "local first, merge later" pattern:

```cpp
// P-thread array sum: each thread computes a local partial sum, then merges under a lock (sketch)
float local = 0.f;
for (int i = lo; i < hi; ++i)      // local sum over this thread's range: private data only
    local += x[i];
pthread_mutex_lock(&sum_lock);     // enter the critical section
sum += local;                      // the read-modify-write, protected by the mutex
pthread_mutex_unlock(&sum_lock);   // leave the critical section
```

The expensive bulk of the summation runs fully parallel and free of synchronization; only the merge enters the critical section. With 1000 numbers and 8 threads, the merge is just adding 8 partial sums serially — 7 additions in total (P−1 = 7, verified by a quick script) — so the serial fraction f of Amdahl's law is squeezed very small. Threads are organized in one of two styles: fork-join (the main thread creates children and waits for all of them at the join, forming a tree) and SPMD (all threads run the same program, aligning phases with barriers). The two are equivalent in power; compilers and runtimes (including ISPC's `launch`/`sync`) present the fork-join view.

## Dependency Graphs and Minimizing Communication

Draw tasks and their dependencies as a directed graph: nodes are tasks, and edges are "produces data before" ordering constraints. Execution must respect the topological order, while any dependency-free subgraph can run in parallel — the width of the task graph is the most intuitive source of parallelism. Communication volume (the bytes that must flow between threads) is decided jointly by decomposition and assignment: put tasks that exchange data into the same thread, and the communication vanishes into local variables. The classic grid-simulation move is to partition in blocks: each thread exchanges data only along the boundaries with neighboring blocks, so communication grows with the perimeter rather than the area. The design goal is always: load-balanced first, then communication as little and as local as possible.

## Summary

- The four steps: decomposition fixes granularity; assignment trades off balance, locality, and communication; orchestration handles synchronization and merging; mapping is the system's job.
- Data parallelism partitions by element; task parallelism partitions by function (pipelines are the representative).
- Read-modify-write is not atomic — interleaving loses updates; with the atomicity/exclusion/critical-section triptych, wrap the smallest possible critical region in a lock.
- "Local first, merge later" plus fork-join/SPMD is the standard skeleton of shared-memory programming.

The next lecture puts performance on top of this skeleton: when load imbalance and synchronization overhead start to dominate, how should the work be distributed and scheduled?
