> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 18 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 18: Parallel Algorithms and Data Structures

### 18.1 Back to sum++

`sum++` is everywhere in concurrent programming — incrementing a shared counter is the smallest and most frequent shared operation. Guard it with a mutex:

```c
void T_sum() {
    mutex_lock(&lk);
    sum++;
    mutex_unlock(&lk);
}
```

`buf[len++] = elem`, `mapping[key] = value` ... these casual little operations all need mutual exclusion under threads. The course ran a controlled quantitative experiment: fix the total number of operations, distribute them over 1, 2, 4, 8, 16 threads, and measure hand-written spinlocks, mutexes and atomic instructions separately, repeating each run, saving the raw data as tables and plotting means with error bars in a notebook. The conclusion is consistent: a mutex buys complete serializability — between release and acquire the threads queue through, only one counting at a time, with writes guaranteed visible; the more processors, the more waiting in line. And it pays for it with poor scalability: performance stops growing with CPUs and threads. How to scale up (a bigger machine) and scale out (more machines) is the subject of this lecture.

### 18.2 Scale Up and Scale Out: Decompose the Problem

Many parallel programs have a natural "job" shape:

```c
mutex_lock(&lk);
job = get();
mutex_unlock(&lk);

job->run();   // mostly thread-local computation
job->done();  // enable other jobs
```

The synchronization condition of `job->run()` is "all predecessors have finished" — a condition variable can wait on it directly; a semaphore needs as many keys as there are predecessors. `job->done()` then "enables" the successor tasks so the threads waiting on them may proceed. The key regularity: **as long as the task's own computation takes far longer than the mutual exclusion, the program scales**. In the extreme, the computation DAG is shallow and wide, and nearly everything runs at once; many problems are born with this shape — the longest-common-subsequence (LCS) dynamic program is an example: each cell depends only on the cell above and the cell to the left, so whole diagonals run in parallel. Turn it around: a program that spends its time in locks cannot scale — lesson one of parallel algorithms is to look at the shape of the computation graph first.

### 18.3 HPC and Embarrassingly Parallel Problems

(Classic) high-performance computing (HPC) uses supercomputers or clusters to solve problems demanding massive computation. It descends from numerically intense scientific computing: simulating physical systems — from the universe down to quantum mechanics, if you have a model you can simulate it; from nuclear-explosion simulation and finite elements it has permeated weather forecasting, aerospace, manufacturing, energy and pharmacy. Today's cryptocurrency mining (proof-of-work) and AI inference are equally mainline HPC workloads — the latter gets two dedicated lectures in this course. The CRAY-1 supercomputer of 1976 — teased as "the world's most expensive love-seat" — delivered hundreds of megaflops at a hundred-plus kilowatts, and any consumer chip today dwarfs it; performance has climbed far more than six orders of magnitude in a few decades. HPC programs share the spatial locality of the physical world: partition the continuum into a grid, and every cell except the boundary computes independently; solving dense linear systems (exactly what the Linpack benchmark used by HPC-China 100 measures) is likewise partitionable; the finite element method then turns nonlinear systems into sparse linear ones via Newton iterations. What is genuinely hard in HPC — networking, power management, fault tolerance, software and toolchains — cannot fit in a lecture, but you are welcome to try it yourself.

One family of problems is even "embarrassingly parallel" — needing almost no synchronization or communication: Monte Carlo simulation, tree search, frame-by-frame video processing. Rendering the Mandelbrot set is the textbook case: whether the iteration orbit of each point of the complex plane stays bounded is fully independent per pixel, so the static partitioning of the computation graph is obvious. The classroom demo mixed OpenMP with our own thread library: OpenMP did the parallel computation, while the thread library merely displayed the partial rendering now and then and printed the picture after all threads finished.

The ecosystem has mature tools: MPI ("message passing libraries") targets multi-machine message passing; OpenMP parallelizes shared memory with compiler pragmas —

```c
#pragma omp parallel num_threads(128)
for (int i = 0; i < 1024; i++) {
}
```

Without the `-fopenmp` option, the compiler simply ignores `#pragma`. That is the "passcode" of the gpt.c lab: in all of llm.c, the parallel-related code is a handful of pragmas plus one conditional include —

```c
#ifdef OMP
#include <omp.h>
#endif
```

This mechanism used to be extremely friendly to non-CS people; today, hand it to an AI Agent for parallelization and tuning — but the performance-observation fundamentals that the sperf lab teaches remain a human skill forever.

### 18.4 Parallel Counting: Sloppy Counters and Thread-Local Storage

In HPC, `sum++` is never the bottleneck — the problems are huge and the counting rare. But operating-system kernels, databases, game servers and high-frequency trading systems perform oceans of tiny data-structure operations; no critical section is too small to matter at that frequency. For `sum++` we do not actually need strict sequential consistency: allow reads to see a "not-too-stale" old value, as long as the counter is eventually consistent:

```c
int sum_local[MAX_TID];
void T_sum(int tid) {
    if (++sum_local[tid] == 100) {
        mutex_lock(&lk);
        sum += sum_local[tid];  // "Sloppy" counter
        mutex_unlock(&lk);
        sum_local[tid] = 0;
    }
}
```

Each thread accumulates in its own slot and takes the global lock only when a batch is full, merging its accumulation into the global counter — global-lock contention shrinks in proportion to the batch size. That is exactly the fast/slow path idea landing on a data structure: the fast path is lock-free, the slow path pays the lock; the thread-local free lists of the M5 lab are the very same idea.

The `int sum_local[]` in the code is inelegant — the language designers did not like it either. C++11 and C23 introduced the `thread_local` keyword: every thread automatically gets its own copy, of any type, with an optional initializer:

```c
thread_local int sum_local;

void T_sum() {
    thread_local int t;  // Compile error
    sum_local++;  // each thread has its own sum_local
}
```

Note the course thread library is C: there, `thread_local` may only decorate objects of static storage duration — a non-static declaration inside a function is a compile error. Under the hood, thread-local variables live in the .tdata/.tbss sections (their size is fixed at compile time), and x86-64 uses the fs segment register as the TLS base — the same line of code touches a different address in every thread:

```c
int x;  // x(%rip)   -- global

void foo() {
    int y;  // y(%rsp)  -- stack
}

thread_local int z;  // z(%fs)   -- TLS
```

Compiler and runtime cooperate to spare us the global "thread id → storage" map; thread-local variables with initializers must be initialized on every thread creation, which is more involved than it looks.

### 18.5 Parallel Data Structures: Splitting the Lock

Data structures (array, list, tree, graph, ...) are inherently "scattered" in storage: nodes sit all over memory, so access has natural locality — reading or writing part of a structure rarely needs to lock the whole thing. The key idea is **splitting the lock**:

- if an atomic instruction suffices, do not take a lock — the M5 Online Judge can "cheat" with exactly this;
- read-mostly data takes reader/writer locks (pthread_rwlock_t, for example);
- segment- or element-wise locking: hash tables lock per bucket, linked lists can lock per node.

The hash table is the perfect example: hash(key) maps the key to an array index where the value lives, giving O(1) insert, delete and lookup — a natural fit for per-bucket locks (even a reader/writer lock per bucket). But open addressing brings real trouble under concurrency: concurrent lookups, deletions and traversals interfere with one another; tombstone management gets messier; and resize "destroys" the existing array. The simple fix blocks all concurrent access while resizing (as if resize held the write lock) — but then every operation must take both the bucket lock and the resize lock, and as Lecture 17 showed, that is a deadlock nursery; the sophisticated fixes are obscure enough to be unmaintainable. Keep your respect for library functions: the container you call in one line hides countless correctness-versus-performance trade-offs.

The finer you split the locks, the higher the parallelism — and the higher the code complexity, deadlock risk and space overhead. Take a linked list: per-node locking lets several threads traverse different stretches of the list at once, but each step forward must hold two adjacent locks, the lock count explodes with the node count, and a wrong order is an ABBA deadlock on the spot. Fully lock-free data structures rely on atomic-instruction retry loops to guarantee progress, and their correctness arguments are harder still. There is no free lunch between performance and complexity: optimization without a workload is charlatanism — understand the real load's characteristics first, then choose lock granularity. That is why "parallel algorithms" and "parallel data structures" share one lecture.

### 18.6 Takeaways

Concurrent programming must be not only correct but fast. Mutexes guarantee correctness, but full serializability caps scalability. The key to parallel performance is eliminating unnecessary synchronization: exploit the spatial locality of the problem for massive parallelism, use thread-local storage to remove sharing, and shrink critical sections with fine-grained locks and atomic instructions. The ultimate principle stays the same: understanding the characteristics of the real workload is the first step of any performance optimization.
