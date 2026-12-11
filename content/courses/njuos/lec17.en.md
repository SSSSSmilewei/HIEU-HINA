> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 17 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 17: Concurrency Bugs and How to Survive Them

### 17.1 Why Concurrent Programming Is Hard

First take stock of the toolbox so far: humans and the physical world (spawn, join), tables and keys (lock, unlock), waiting on global synchronization conditions (wait, broadcast), tables with many keys (P, V). The toolbox is complete, yet concurrent programming remains hard, because human beings are sequential creatures by nature: the first programs we meet execute in order, so we easily hallucinate sequential execution — as if statements happened one by one as written. "Understanding all behaviors of a concurrent program" is NP-hard, and testing cannot exhaust all possible interleavings.

Since humans are good at categorizing, learn from real mistakes. This lecture sorts concurrency defects into four classes — deadlocks, data races, atomicity violations and order violations — and then lays out defensive responses: from lock ordering to dynamic checkers to model checking that enumerates everything.

### 17.2 Deadlocks

The classic definition: a deadlock is a state in which each member of a group is waiting for another member, including itself, to take action. It really happens in production systems, in two typical shapes.

**AA-deadlock**: one thread locks the same non-reentrant mutex twice; the second lock waits forever — for itself. It looks silly; you think you would never write that? You will. The complexity of real systems awaits you: nested function calls and recursion, hidden control flow (callbacks, signal handlers, interrupts) all make it easy to acquire the same lock again without noticing.

**ABBA-deadlock**: take dining philosophers, each grabbing the left fork then the right:

```c
void T_philosopher() {
    mutex_lock(&avail[lhs]);
    mutex_lock(&avail[rhs]);
    // ...
}
```

When everyone holds a left fork, a circular wait forms and all threads block forever. Anyone who has done the labs knows how easily this gets written; real code has seen countless such tragedies.

### 17.3 Deadlock Conditions, Lock Ordering and lockdep

A 1971 study distilled deadlock into four necessary conditions. Keep the "key" metaphor:

- **Mutual exclusion**: a key can be held by only one person, and you must hold it to proceed;
- **Wait-for**: whoever holds a key wants more keys;
- **No preemption**: you cannot snatch someone else's key;
- **Circular chain**: a cycle forms.

"Necessary" means breaking any one of them prevents deadlock. Going through the list: breaking mutual exclusion redefines "lock" itself — a thorough redesign, for example switching to send/receive with a scheduler thread; breaking wait-for allows "one big lock" (correct but slow) or transactional memory (extremely hard to build); breaking no preemption again needs rollback — transactional memory once more; the seemingly most practical break is the circular chain — lock ordering: number every lock in the system and always acquire them in ascending order. The proof sketch: at any moment, the thread holding the highest-numbered lock can always proceed, so no cycle can form. The method is also easy to check with tooling.

In practice, lock ordering still costs. The Linux kernel's Unreliable Guide to Locking puts it bluntly: textbooks tell you "always lock in the same order and you will never deadlock"; practice tells you this does not scale — when I create a new lock, I do not understand enough of the kernel to know where it fits in the hierarchy of some five thousand locks. The best locks are encapsulated: never exposed in headers, never held across calls into non-trivial outside functions. LockDoc (EuroSys 2019) measured something equally sobering: of the variables with a documented locking rule, only 53 percent were actually accessed with the required locks held.

So the engineering answer is defensive programming — assume the worst, trust no programmer, including yourself: projects mandate RAII-style encapsulation and an explicit lock ordering; and then tools check at run time. lockdep intercepts `pthread_mutex_lock`/`pthread_mutex_unlock` with LD_PRELOAD, records "held lock → newly requested lock" as directed edges, and maintains the lock-dependency graph; before each acquisition it checks for cycles — the moment A → B and B → A coexist, it reports a potential ABBA deadlock. In theory it may condemn the odd innocent program (say, A → B, then a spawn, then B → A), but such a style is an enormous mental burden anyway; the error is protection:

```bash
LD_PRELOAD=./locktrace.so ./a.out | python3 check.py
```

### 17.4 No Locks, No Deadlock? — Data Races

Drop the locks and the deadlocks go away — but what you get instead is worse. A data race means different threads access the same memory simultaneously, and at least one access is a write. The "Alipay transfer" is the classic: two threads run `if (balance >= amount) { balance -= amount; }`, both pass the balance check, and the account goes negative. A smaller example is `sum++` — not even one instruction, but a read, a modify and a write that two threads may interleave freely. More subtly, the C/C++ standards define a data race as undefined behavior: if you race, it is your fault; the Java memory model instead tries to enumerate the permitted behaviors of a race — different philosophies, same conclusion: data races must be eliminated.

The overwhelming majority of races you will meet are variations of two cases:

- **Wrong lock**: two threads guard the same shared variable but lock different locks — everyone is well-behaved, and the protection is fake;
- **Forgotten lock**: one thread dutifully locks A, the other does as it pleases.

```c
void T_1() { mutex_lock(&A); sum++; mutex_unlock(&A); }
void T_2() { mutex_lock(&B); sum++; mutex_unlock(&B); }
```

```c
void T_1() { mutex_lock(&A); sum++; mutex_unlock(&A); }
void T_2() { sum++; }
```

Do not laugh. Real systems are far messier: "memory" can be anything in the address space — globals, heap objects, the stack; an "access" can happen in any code — yours, someone else's library, an assembly line you never read, possibly even a `ret` instruction. One of the most glorious bugs in the history of this very OS course even led directly to the invention of Read-Copy-Update.

### 17.5 Defensive Programming: ThreadSanitizer and Auditable Traces

Data races are harder to catch than deadlocks, so the defenses escalate: since two `sum++` far apart in time already justify an alarm, record every lock/unlock and every load/store, and check whether two threads with no happens-before relation read and write the same variable — the precise definition of a happens-before race, and the working principle of ThreadSanitizer (TSan).

But tools are not omnipotent: triggering a happens-before race still requires a particular thread schedule — the program must actually run into that interleaving before the alarm can ring. That is the essence of why concurrency bugs are so hard to reproduce. Today you can also treat the program itself as the analysis object: let QEMU trace every memory access in user mode, or align the entire execution onto a timeline, annotate every call with "what it did", and hand the trace to an AI to audit which events look like they should not have been interrupted, which orders look wrong. Making the trace auditable is the more fundamental defensive programming of the Agentic AI era — analytical skills once held by a precious few are now available to everyone, but the instinct to demand and to audit a trace remains your own.

### 17.6 The Concurrency Bug That Killed: Therac-25

Concurrency bugs do not merely crash programs. The event-driven concurrency bug of the Therac-25 radiation therapy machine (1985–1987) killed at least six patients — one of the heaviest cases in software history. The machine offered two beam modes: electron (low energy) and X-ray (high energy); in the X-ray mode a beam flattener must be in place, or the electron beam irradiates the patient at a dangerous dose. The software guarded the invariant with assertions:

```text
assert mode in [Electron(Low), XRay(High)]
assert beam_flattener in [On, Off]
assert not (mode == XRay(High) and beam_flattener == Off)
```

The fatal operator sequence: select X-ray (high) mode; the machine starts moving the beam flattener, which takes about 8 seconds; before it completes, the operator switches back to electron (low) mode (safe, takes effect immediately), then quickly back to X-ray (high) mode — the assertion fires (the panel shows Malfunction 54), the operator reflexively presses Continue, and the un-flattened high-energy beam hits the patient.

Contrast the earlier Therac-20: the same invariant was enforced by a hardware interlock; a violating operation halted the machine until a manual restart, and the software bug could cost at most downtime. Therac-25 replaced hardware safety with "software definition", and the tragedy followed. Even the post-mortem software fix was incomplete — sending a command in the exact window when a counter overflowed let the machine skip setting up some beam accessories; the final remedy was an independent hardware safety circuit that shut the machine down on an overdose. The safety question of the "software-defined" era deserves every system builder's reflection: the "bottom-line safety" of autonomous driving and embodied intelligence is getting ever harder.

The case also leaves a footnote about sequential creatures: we are too used to function returns being naturally synchronous and functions being all-or-nothing atomic; a mode switch "takes effect in the future", yet our muscle memory says "immediately". Pure functions without side effects have no concurrency problems — and every step of a real system has side effects.

### 17.7 Lock Everything and Races Are Gone? — Atomicity and Order Violations

So if we lock all shared state, are we safe? A famous empirical study (ASPLOS 2008, Most Influential Paper Award) collected 105 real concurrency bugs from MySQL, Apache, Mozilla and OpenOffice, and concluded: 97 percent of the non-deadlock bugs were atomicity violations (AV) or order violations (OV) — humans are indeed sequential creatures.

- **Atomicity violation**: a code sequence that should complete atomically gets "forcefully interleaved" by another thread. Even locking each piece separately — eliminating the data race — does not help: the item-duplication bug of Diablo I and Therac-25's "move flattener + set state" both belong here. A sneakier variant is TOCTTOU (time-of-check to time-of-use): the operating system's state is shared state too, and nobody suspected that "check then use" on system calls could crash;
- **Order violation**: events that should happen in a prescribed order happen reversed. The canonical example is a concurrent use-after-free — the accessing thread runs before the freeing thread; even without a free, speculative execution on modern CPUs manufactures the same class of problems (the GhostRace finding).

The shared root of both is that we understand concurrent programs through the simplified "sequential blocks" model, while real thread schedules never promise that model. The response is again defensive: declare which sequences must run "together" and which events must happen "in order", then turn the conventions into machine-checkable constraints with tools and audits.

### 17.8 Model Checking: Enumerating Interleavings

Tests and dynamic tools all depend on the program actually running into the interleaving — and concurrency bugs are notoriously hard to reproduce. Flip the perspective: regard the concurrent program as a state machine where every scheduling choice is a transition edge; then, starting from the initial state, systematically enumerate all possible instruction interleavings and traverse every reachable state, exactly once. For questions like "can this assertion be violated" or "is a deadlock reachable", enumeration yields a definite answer — that is (bounded) model checking, and the tool demonstrated in this lecture's classroom. Small, bounded programs can be exhausted completely — precisely the corner that unit tests cover worst.

The in-site bonus problem attached to this lecture, "model checker interleave", asks you to build exactly this tool: read a tiny concurrent program, enumerate all possible interleavings, and output the number of reachable states, the possible final values of every shared variable, whether a deadlock is reachable, and whether the assertion can be violated.

### 17.9 Takeaways

- Humans are sequential creatures who understand concurrent programs through the simplified "sequential blocks" model — hence data races, atomicity violations and order violations;
- A data race is undefined behavior in C/C++, extremely dangerous — avoid it with all your might;
- Each defect class has its countermeasure: lock ordering and lockdep for deadlocks, ThreadSanitizer for races, explicit atomicity/order conventions plus auditable traces as the backstop for AV and OV;
- "Hard to reproduce" is no excuse for inaction: model checking trades enumeration for definite answers.

### 17.10 Reading

- Operating Systems: Three Easy Pieces (OSTEP), Chapter 32 (Concurrency Bugs);
- The official slides and the recorded lecture are linked from the course item; the in-site bonus problem "model checker interleave" is linked from this lecture's assignment entry.
