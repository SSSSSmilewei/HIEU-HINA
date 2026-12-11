# Lecture 11: Memory Consistency

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

Lecture 10 settled how the cached copies of a single address stay consistent across cores; shared-memory programming still faces a much wider ordering question: when a program reads and writes **several different addresses**, in what order do the other processors observe those operations? That is the memory consistency problem of this lecture. We first separate the two easily confused notions of coherence and consistency, develop sequential consistency (SC) as the reference model, then examine why real processors only promise weaker models, and how C++ expresses those constraints in code with atomics and memory orders. Like every page of this course, this is an unofficial association write-up and no substitute for the lectures.

## First Things First: Coherence vs. Consistency

Cache coherence is a **per-location** property: for a single address, the cached copies in all cores eventually agree, writes never "split" (no core ever re-reads a value older than a write it has already seen), and everyone agrees on the relative order of operations to that one address. Every promise it makes is confined to a single address; it says nothing about ordering across addresses.

A memory consistency model is instead the architecture/software contract about the **whole memory**: wherever an operation lands, the model fixes the global order in which all processors' accesses appear to occur. It is an interface contract written into the ISA manual — write buffers, out-of-order execution, and compiler optimizations all perturb the actual order, and the model bounds which perturbations are legal. A mnemonic to keep straight: **coherence governs one address; consistency governs the global order across addresses**.

## Sequential Consistency

The most intuitive reference model is Lamport's sequential consistency (SC): there exists one global total order that lines up all memory operations, every processor's own program order is preserved inside that order, and every observed execution must be equivalent to some sequential execution in such an order. Formally:

$$
\exists\, <_{\mathrm{global}} \;\; \text{(a total order of all memory ops)} \;\; \text{s.t.} \;\; <_{\mathrm{po}}^{\,(i)} \subseteq <_{\mathrm{global}} \;\; \text{for every processor } i
$$

The mental picture: all cores connect to memory through a single switch that lets one access through at a time, instantly visible to everyone. SC does not require operations to literally queue up; it requires that execution looks as if they did, and that each core's own loads and stores always appear in the order the program wrote them.

## The Classic Example: flag and data

The most common synchronization pattern in shared-memory code is "write the data, then raise a flag": the producer stores the result into data, then changes flag from 0 to 1; the consumer spins until flag becomes 1, then reads data. Both variables are plain ints:

```cpp
int data = 0;
int flag = 0;

// Thread A (producer)                  // Thread B (consumer)
data = 42;                              while (flag == 0) { /* spin */ }
flag = 1;                               printf("%d\n", data);
```

Under SC there is a famous guarantee: if B's loop exits (so B observed flag == 1), the subsequent read of data **must** return 42. Writing the reasoning as a total order: A's program order gives `W(data) < W(flag)`; B observing the 1 means `W(flag) < R(flag)` in the total order; B's program order gives `R(flag) < R(data)`. Chaining them yields `W(data) < W(flag) < R(flag) < R(data)`, so B must read 42.

On real relaxed hardware the guarantee disappears: on the producer side a write buffer can make W(flag) visible before W(data); on the consumer side out-of-order or speculative execution can pull the read of data earlier; B may print 0. Notice that **per-location coherence is intact** — the writes to flag and to data are all eventually seen — and what broke is the ordering across addresses. Even a perfectly correct MESI-style protocol is no substitute for a memory consistency model: the two govern different questions, and with only the former this program is still wrong.

## Relaxed and Release Consistency

Why do processors abandon SC? For performance: write buffers let later stores go first, loads need not wait for earlier unrelated stores to drain, and adjacent writes can merge. Such microarchitectural tricks keep the memory pipeline full, at the price of no longer preserving order between ordinary accesses. Real ISAs are therefore weaker than SC: x86 implements the stronger TSO (loads and stores rarely reorder, but a load may move ahead of a store), while ARM and POWER are weaker still — ordinary loads and stores may move almost freely, and only instructions carrying fence semantics are held in order.

Release consistency offers a practical compromise: ordinary loads/stores are treated as freely reorderable, and two kinds of synchronization points are provided — **acquire** (taking a lock, waiting on a flag) forbids later accesses from moving before it, and **release** (releasing a lock, raising a flag) forbids earlier accesses from moving after it. Ordinary operations between synchronization points may fly around; the synchronization points fence the boundary. A correct lock implementation comes with this pair of barriers built in, so a properly locked critical section never observes the reordering.

$$
\text{store}_{\mathrm{rel}}(f)=1 \;\;\xrightarrow{\;\text{syncs-with}\;}\;\; \text{load}_{\mathrm{acq}}(f)=1 \;\;\Longrightarrow\;\; \text{store}(d) \prec \text{load}(d)
$$

Read the formula as: a release store and an acquire load that reads the new value create a "syncs-with" edge, and everything before the release becomes visible to everything after the acquire. Back to the flag example: as long as the flag store is a release and the flag load is an acquire, the SC-style reasoning holds again — seeing the flag implies seeing the data.

## The Compiler Reorders Too: volatile Is Not Enough

Consistency models constrain the **hardware**; there is a second reordering layer in the compiler — it can hoist the read of data out of the loop into a register, merge unrelated stores, and reorder freely, as long as single-threaded semantics are unchanged. Adding hardware fences does not stop the compiler.

C/C++ volatile only promises that accesses to the volatile object are not elided, not merged, and are issued in program order: it provides no atomicity, emits no hardware barriers, and constrains no other variable's reordering, so it cannot stop data races. The correct tool for cross-thread synchronization is std::atomic with an explicit memory order.

## C++ Atomics and Memory Orders

Since C++11, std::atomic plus memory_order expresses all three concerns — atomicity, compiler constraints, hardware fencing — at once:

```cpp
int data = 0;
std::atomic<int> flag{0};

// Thread A (producer)                  // Thread B (consumer)
data = 42;
flag.store(1, std::memory_order_release);
                                        while (flag.load(std::memory_order_acquire) == 0) { }
                                        printf("%d\n", data);   // guaranteed 42
```

memory_order_relaxed guarantees atomicity but no ordering; acquire/release are used in pairs as described above; the default memory_order_seq_cst additionally gives all seq_cst atomics one shared global total order, effectively restoring SC for those operations alone. Practical advice: prefer locks when they work; in lock-free code start with the default seq_cst for correctness, and only after measuring downgrade the specific spots you understand to acquire/release.

## Summary

- Coherence governs per-location visibility and order; consistency governs the global order across all addresses; neither substitutes for the other.
- Sequential consistency means a global total order that preserves every program order; under SC, seeing the flag implies seeing the data.
- Real processors are weaker than SC for performance: ordinary accesses reorder, and acquire/release or fences draw the boundaries; locks come with the barriers built in.
- The compiler reorders as well, and volatile does not fix synchronization; across threads use std::atomic with explicit memory orders.

The next lecture puts locks themselves under the microscope: how a lock is implemented, how to split locks finer, and what thinking price lock-free programming charges when you drop locks entirely.
