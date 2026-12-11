> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 14 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 14: Concurrency Control: Mutual Exclusion

### 14.1 Critical Sections and Invariants

Why does an OS course care about concurrency? In the UNIX fork-execve model, processes do not share memory — but system calls do: the syscall instruction jumps into the operating system, the kernel is "one C program", and the syscall portions of all processes become multiple threads sharing the same kernel data — when two processes read and write the same file, they touch the same object inside the kernel. The operating system is the first truly "serious" large concurrent program.

The lesson of the last lecture: scheduling is uncontrolled, so shared data gets corrupted. Mutual exclusion is the most direct answer: mark the code that touches shared data as a critical section and stop it from running concurrently or in parallel — at least 1 + 1 works again. In the language of invariants: programs rely on properties that "always hold" (balance never negative, list structure consistent); a critical section may break them briefly, as long as no other thread can slip in to observe, and they are restored on exit. If the language simply handed you a make_it_work { ... } block — congratulations, you have reinvented transactional memory (Intel TSX's xbegin/xend is its hardware implementation).

The lock API is the direct product of this abstraction:

```text
lock();      // acquire: enter the critical section
             // ... any code touching shared state, e.g. sum++;
unlock();    // release: leave the critical section
```

Anthropomorphically, a lock is the bathroom stall of a dorm: lock() bolts the door — others cannot come in while I keep using it; unlock() opens it for the next person. Equivalently, there is a key on the table: taking it is acquire, putting it back is release. Nobody stops us from setting up more tables (more keys) and protecting different data with different locks:

```c
mutex_t lock_a = MUTEX_INIT();
mutex_t lock_b = MUTEX_INIT();

mutex_lock(&lock_a); x++; mutex_unlock(&lock_a);
mutex_lock(&lock_b); y++; mutex_unlock(&lock_b);
```

Assume locks are used correctly: the protected code then behaves exactly as if the world stopped and the section ran serialized. But the API is a double-edged sword: pairing lock and unlock is entirely the programmer's job, and you must know what data is shared with whom and when. The linked-list example: nodes carry locks; a traversal locks next before unlocking current; insertion and removal need the three locks of prev, current and next; the memory of a removed node must be reclaimed by the thread holding the last reference — the lab will teach you. Real systems have dozens of locks across a dozen files, and nobody can be sure they remember every pairing; mistyping lock(&l) as lock(&I) (lowercase L as capital i) is a slip you make while laughing at others. The advice of this course: start with one big lock and thorough stress testing; premature optimization is the root of all evil.

The uniprocessor era had one more blunt instrument — disabling interrupts:

```c
disable_interrupt();   // no interrupt can preempt us now
sum++;
enable_interrupt();
```

With interrupts off, this code cannot be preempted; but if the critical section is while (1), the machine is effectively dead. On a multiprocessor, even disabling interrupts on all processors does not stop threads running on other processors — the pure-software road is a dead end.

### 14.2 The Cost of Serializing: Do We Still Want Threads?

If everything serializes, what good are threads? Pessimistic Amdahl's law: if a fraction 1/k of the work is serial, the speedup is at most k — a coarse lock granularity strangles parallelism with your own hands. Optimistic Gustafson's law: the parallel workload grows with the number of processors (T_p < T_∞ + T_1/p), so serializing a small piece is not fatal. Physics sides with parallelism too: the locality principle says influence between objects takes time, so any physical-world simulation is massively parallelizable; embarrassingly parallel tasks are everywhere — a library versus distributed storage, the brain versus deep neural networks, fork-based search over NP-Hard problems.

### 14.3 Peterson: Mutual Exclusion as an Algorithm

With load/store alone, can an algorithm implement mutual exclusion? The 1960s expeditions were almost all lost; Dekker's algorithm (1965) still covered only two threads; Peterson's algorithm (1981) gave the concise two-thread solution. The lecture translates it into the dorm bathroom stall: three variables — your hand, his hand, the door. To enter, do two things in order: raise your flag (write want), paste the note with the other's name on the door (write turn); then keep watching: if the other is not raising a flag, or the name on the door is you, go in; otherwise keep waiting. After leaving, lower your flag; leave the note alone.

```c
// Peterson's algorithm: two threads with ids 0 and 1
int want[2] = { 0, 0 };
int turn;                        // the "name on the door"

void enter(int me) {
    int other = 1 - me;
    want[me] = 1;                // raise my flag
    turn = other;                // paste the other's name on the door
    while (want[other] && turn == other) ;   // watch and wait
}

void leave(int me) {
    want[me] = 0;                // lower my flag
}
```

Intuition: with one flag raised, that thread enters directly; with both flags up, the name on the door decides — the later note covers the earlier one, and whoever's name ends up on the door goes in: it looks like deference, but it is really "the fast hand wins, the slow hand loses". Is it correct? The state space is finite (want, turn, the two program counters), so brute force can verify it and induction can prove it — model checking, honored by the 2007 Turing Award, is exactly "enumerating the state space on a blackboard" delegated to computers. The lecture pressed on with variants: swap the order of flag and note? tear off the note before lowering the flag? swap the two loads? could both starve, or could one side be treated unfairly forever? Hand each variant to a model checker and the answer is immediate.

But the model is not the machine: Peterson assumes loads and stores take effect instantly and instructions run in program order — forgivable in an era without optimizing compilers and multicore CPUs. On real relaxed memory models, naive Peterson is both slow and hard to get right: you need compiler barriers (asm volatile("" ::: "memory") or volatile variables) against optimizing rewrites, and memory barriers (__sync_synchronize(); mfence on x86, dmb ish on ARM, fence rw, rw on RISC-V) for visibility. Implementing mutual exclusion on top of load/store was the wrong direction to begin with.

### 14.4 Spinlocks: Test-and-Set and Atomic Instructions

Computer systems are ours to build, so we may change the rules: when software cannot do it, hardware helps. Mutual exclusion needs nothing more than "a brief stop-the-world" — a single uninterrupted read + modify + write. x86 uses the bus lock (the lock prefix); RISC-V has the A extension with LR/SC; ARM has ldxr/stxr and newer atomic instructions; the idea traces back to MIPS's LL/SC. GCC offers builtins such as __atomic_compare_exchange_n that hide the differences — after ARMv8.1 added new atomic instructions, the right compiler flags get the best performance.

Start from the incorrect attempt:

```c
void lock() {
retry:
    if (can_go == 1) {
        can_go = 0;     // want: test, then set -- but NOT atomic
    } else {
        goto retry;     // spin: busy waiting
    }
}

void unlock() {
    can_go = 1;
}
```

Between the test and the set, another thread may slip in — the same bug as the counterfeit Alipay. Replace it with one atomic instruction and it becomes correct: on x86, compare-and-swap is a single lock-prefixed instruction, so the compare-and-set happens in one breath; a single lock addq $1, (sum) even performs an atomic increment — 1 + 1 finally works. The thread library builds spin_lock/spin_unlock on this. These are the atomic instructions, with test-and-set and compare-and-swap as the two most famous.

```text
// movl $1, %eax              expected: can_go == 1 (free)
// movl $0, %edx              new value: taken
// lock cmpxchgl %edx, (can_go)
```

### 14.5 Mutexes: Let the Operating System Help

Spinlocks have two serious performance problems. First: except for the holder, threads on other processors all spin — "one core in trouble, eight cores watching"; the longer the section, the bigger the waste. Second: if the holder is switched away, the spinners burn their processors for nothing; and applications cannot disable interrupts — the only way to "tell" the operating system is a syscall: on acquire failure mark the thread unrunnable and switch away; on release, wake the waiters. The kernel does the rest: interrupts off plus spinning inside the kernel, where spinlocks only guard very short sections. Linux packaged this "user-space fast path + kernel slow path" as futex (man 7 futex): without contention, user-space atomic instructions settle everything; with contention, the thread traps into the kernel to sleep and be woken.

| Aspect | Spinlock | Mutex |
| --- | --- | --- |
| How to wait | spin (busy waiting) | sleep, yield the processor |
| Holder descheduled | disaster: spinners burn the CPU | harmless: waiters are asleep |
| Typical use | very short kernel sections | ordinary application sections |
| Built on | atomic instructions | atomic instructions + syscalls |

The lecture also demonstrated quantitative research: fix the total number of increments, spread them over 1, 2, 4, 8, 16 threads, repeat each implementation 5 times and average; store raw data as CSV and plot with error bars in a notebook — "did it actually get faster" must be answered by a controlled experiment. Before writing a benchmark, read Systems Benchmarking Crimes.

### 14.6 Takeaways

- Mutual exclusion serializes critical sections to preserve invariants over shared data, at the price of losing concurrency there;
- In practice: start with one big lock, reason about sharing scope and lock pairing, and only then split locks;
- The pure-algorithm road (Dekker, Peterson) is no way out on relaxed memory models; hardware atomic instructions (test-and-set/cmpxchg) plus kernel help (futex) are the engineering answer;
- Serializing a small piece is not fatal: with enough parallel work, Amdahl's law will not kill you.

### 14.7 Reading

- OSTEP Chapter 29 (Locked Data Structures);
- man 7 futex; Ulrich Drepper, Futexes Are Tricky; LWN: A futex overview and update;
- In-site judged problem: the concurrency model checker interleave (attached to Lecture 17) — implement the model checker demonstrated in class yourself.
