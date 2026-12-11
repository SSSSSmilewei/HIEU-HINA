> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 13 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 13: Multiprocessor Programming

### 13.1 Concurrency in the Multicore Era

Recall the boot chain: the firmware loads the operating system, which loads the init program from the initramfs and then pivots to the real root filesystem. From then on the OS keeps providing system calls — fork, execve, mmap, open, ... — and the entire application ecosystem grows on this API: the ISO-standard libc, low-level libraries such as curses and readline, the language supply chains of Python and JavaScript, up to the huge body of applications. System calls also isolate applications from the instruction set: x86, Aarch64, and RISC-V share one and the same ecosystem, and architecture-specific code is a tiny fraction.

Why concurrency at all? Motivation one: a system call may take a long time — disks and networks are slow — and a single-threaded server just waits beside it; handling several requests at once keeps the hardware busy. Motivation two: modern computers are shared-memory multiprocessors, and it would be a waste not to use them. Processes forked apart become "strangers" that can no longer talk through memory, whereas shared-memory threads were decided the day symmetric multiprocessing (SMP) was designed; even after the industry moved to non-uniform memory access (NUMA), the shared-memory programming model had to stay.

```c
void http_server(int fd) {
    while (1) {
        buf = alloc_buf();
        nread = read(fd, buf, 1024);  // syscall: may block for a long time
        handle_request(buf, nread);
    }
}
```

### 13.2 Threads: Extending the State-Machine Model

Patch the state-machine model and it describes shared-memory threads: add a spawn system call that creates a new state machine (a thread); every thread has its own stack but shares all global variables; a transition becomes "pick any thread and execute one of its statements". The course's minimal thread.h is pthreads with subtraction: spawn(fn) creates a thread entering fn that starts running immediately, and join() waits for all threads to finish (returning from main joins by default).

```c
// thread.h -- a minimal thread library (a subset of pthreads)
void spawn(void (*fn)(int tid));   // create a thread; it starts running
void join(void);                   // wait until all spawned threads finish
```

The program below "proves" that globals are really shared: two threads increment x and y respectively while the main thread keeps printing, and both counters climb together. The same experiment verifies that every thread has its own stack — mark the stack addresses each thread has touched and you can measure the approximate range of each stack.

```c
#include <thread.h>

int x = 0, y = 0;

void inc_x() { while (1) { x++; sleep(1); } }
void inc_y() { while (1) { y++; sleep(2); } }

int main() {
    spawn(inc_x);
    spawn(inc_y);
    while (1) {
        printf("x = %d, y = %d\n", x, y);
        fflush(stdout);
    }
}
```

Concurrency and parallelism are two concepts, each with a one-sentence reading in the state-machine model:

| Aspect | Concurrency | Parallelism |
| --- | --- | --- |
| Meaning | logical "simultaneous execution" | physical simultaneous execution |
| Substrate | simulatable on one processor | requires multiple processors |
| State-machine view | each step, one chosen thread executes one statement | every thread executes one statement at the same time |

### 13.3 Losing Determinism: x++ Is Not Atomic

Mathematics prizes determinism: the same input yields one and only one output. Programs are deterministic state machines too: given the same initial state, a program always executes the same instruction sequence — Everything is a state machine. Strictly speaking, the program itself is fully deterministic; what is nondeterministic are system calls (getpid, read, ...) and the initial environment. Shared-memory concurrency breaks this determinism for good: nothing guarantees how fast a thread runs, so a load may or may not observe another thread's fresh store.

```c
#define N 100000000
long sum = 0;

void T_sum() {
    for (int i = 0; i < N; i++) {
        sum++;
    }
}

int main() {
    create(T_sum);
    create(T_sum);
    join();
    printf("sum = %ld\n", sum);
}
```

The problem is that sum++ is not one instruction but a load, an add, and a store. Two threads that each "read 0, add one, write back 1" turn two increments into a single 1. Assuming every load and store is atomic, three threads looping three times each — what is the minimum of sum? This classroom question is counter-intuitive enough to make you doubt everything, and deciding whether an "impossible state" is actually reachable is a hard combinatorial problem (the lecture's phrasing: trace recovery is NP-Complete).

```text
void T_sum() {                 // assume each load/store is atomic
    for (int i = 0; i < 3; i++) {
        int t = load(sum);     // may read a stale value
        t += 1;
        store(sum, t);         // may overwrite the other thread's store
    }
}
```

Then the "counterfeit Alipay": the balance is 100 yuan; a withdrawal checks the balance and then deducts; two threads withdrawing 100 concurrently may both pass the check and drive the balance negative. Scheduling can strike anywhere at any moment, and humans are bad at reasoning about it; stacked on the undefined behavior of C/C++, it becomes a hotbed of security vulnerabilities — the lecture recalled real incidents such as exchange heists and the item-duplication bug of a classic game. Back in the 1960s people raced to implement mutual exclusion on shared memory; almost every implementation was wrong, and even Dekker's algorithm covered only two threads.

### 13.4 The Collapse of Sequential Illusions: Compilers and Memory Order

The first collapse comes from the compiler. Optimization rests on the assumption "programs are deterministic": semantics-preserving rewrites (inlining, constant propagation, dead-code elimination, ...) hold for sequential programs but not for shared-memory ones. while (!flag); intends to wait for another thread to raise the flag, yet the compiler may optimize the repeated load away; with optimization flags the summing program prints 100000000 at -O1 and 200000000 at -O2 — have an AI read the assembly to see what the loop became.

```text
while (!flag);                         // the compiler may drop the load
while (!flag) {
    asm volatile ("" ::: "memory");    // compiler barrier: force the load
}
int volatile flag;                     // or mark the variable as volatile
```

The second collapse comes from the processor: it "compiles" instructions too — out-of-order execution, dynamic scheduling. The relaxed memory model is all for performance: a store lands in the local cache first and synchronizes to other processors lazily; a load is allowed to read the stale local value. Litmus tests observe such "reordering":

```c
int x = 0, y = 0;

void T_1() {
    x = 1;          // Store(x)
    int t = y;      // Load(y): may read 0 even after T_2 ran
}

void T_2() {
    y = 1;          // Store(y)
    int t = x;      // Load(x): may read 0 even after T_1 ran
}
```

If both threads read 0, a store and a load were reordered. Intel once gave x86 a "strong" memory model — x86-TSO: stores become visible late, yet all stores keep a total order — not strong enough to make concurrent programs easy, heavy enough to drag performance, and a nuisance for ARM machines emulating x86 (Rosetta 2 special-cases it). Such litmus tests are exactly how one reverse-engineers a processor's memory model; Russ Cox's Memory Models series is the place to learn it systematically.

### 13.5 Observing Races with Tools

The stance of this lecture: never take a conclusion for granted — run it yourself. Are globals really shared? The program above is the evidence. Where is each thread's stack? Measure it by marking touched addresses. What did the compiler turn the loop into? Read the assembly with objdump or an online compiler explorer — an AI reads assembly well, too. How do I single-step a multithreaded program in gdb? Read the manual (commands like set scheduler-locking and thread apply all are documented). What is the processor's memory order? Run litmus experiments, repeatedly. With these tools, concurrency stops being unobservable fog and becomes state-transition traces you can watch, reproduce, or prove unreachable.

### 13.6 Takeaways

- The state-machine model plus spawn/join yields the multithreaded model; concurrency is logical simultaneity, parallelism is physical simultaneity;
- Shared memory breaks determinism: x++ is a load/add/store, and two increments can end up as one; concurrency defects have real security costs;
- The compiler and the processor are both rewriters optimizing under the determinism assumption; the relaxed memory model turns "sequential execution" into a fantasy;
- The advice of this course: don't play with shared memory — the next two lectures introduce the engineering tools of mutual exclusion and synchronization.

### 13.7 Reading

- OSTEP Chapters 25 (Dialogue on Concurrency), 26 (Concurrency and Threads), and 27 (Thread API);
- Russ Cox, the Memory Models series (further reading);
- Man pages: pthreads(7), gdb(1) — the tools for observing threads and races.
