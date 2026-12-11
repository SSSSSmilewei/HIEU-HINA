# Lecture 3: Parallel Programming Abstractions (ISPC)

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

Good performance comes from two efforts: expressing parallelism correctly, and mapping it onto the machine correctly. This lecture first lays out three views of "programming abstraction," then lands on ISPC, the teaching language of this course — it abstracts "write one program, run it over the data" into the SPMD model, and it strictly separates "what the program says" from "how the machine executes it."

## Three Views of Programming Abstraction

Shared address space: all threads read and write one address space, communication is ordinary reads and writes of shared variables, and synchronization relies on locks and friends — the most natural model on multi-core CPUs, and the protagonist of Lectures 4–5. Message passing: each process owns a private address space, and data exchange must go through explicit send/receive — the standard model of distributed systems, and the intellectual ancestor of Lecture 9's Spark. Data parallel: the program states "apply the same operation to every element of a large data set" as a map-like construct, never manages threads explicitly, and leaves the distribution to the system — ISPC and GPU computing both live here. The three views do not exclude one another; different layers of one application may use different abstractions. Two criteria guide the choice: expressiveness (easy to write correct parallel programs) and portability (not wedded to the implementation of one particular machine).

## ISPC and the SPMD Model

ISPC (Intel SPMD Program Compiler, an open-source Stanford project) is an extension of C. Its core idea is SPMD (Single Program Multiple Data): you write one function body, and at launch the compiler instantiates several program instances that execute concurrently; the group of instances is called a gang. The instance count is not fixed by the programmer: the compiler picks it from the SIMD width of the target machine (8-wide AVX2 yields 8 instances), and code can query it through the built-ins `programCount` and `programIndex`. From the caller's side, an ISPC function (exported with `export`) is called like an ordinary C function, and the call does not return until all instances finish — fork-join semantics, never running in parallel with the caller. Here is the original lecture example sinx (Taylor-series approximation of sine):

```c
// ISPC: Taylor-series approximation of sin(x) — the original lecture example (comments ours)
export void sinx(int N, int terms, float* x, float* result) {
    foreach (i = 0 ... N) {
        float value = 0.f;
        for (int j = 0; j < terms; j++) {
            float sign = (j % 2 == 0) ? 1.0f : -1.0f;
            value += sign * pow(x[i], 2 * j + 1) / factorial(2 * j + 1);
        }
        result[i] = value;
    }
}
```

The point is `foreach`: it asserts that the N iterations are independent and may be distributed arbitrarily; the compiler splits the iterations among the 8 instances of the gang, then overlays the 8 instances in time into one 8-wide SIMD loop. The generated machine code is not 8 threads but a sequence of vector instructions that compute 8 elements at a time. If the body of a `foreach` contains divergent control flow, SIMD handles it with masks — both sides are computed and then filtered per lane, so heavy divergence cuts efficiency.

## foreach: How Iterations Reach Instances

ISPC's `foreach` distributes the iteration space to instances in contiguous chunks: with N=16 and 8 instances, each instance handles 2 consecutive elements (16/8 = 2). An alternative is a hand-written interleaved distribution: `for (int i = programIndex; i < N; i += programCount)` — semantically equivalent, but the distribution is exposed explicitly in the code: a lower level of abstraction and worse portability. This is exactly what makes `foreach` valuable: it states only "what" (each iteration executes exactly once), never "who," leaving the distribution decision to the compiler.

## Tasks and the Abstraction–Implementation Split

The same `foreach` code can run on different implementations: compiled into SIMD instructions executing on one core (the default path), or through ISPC's task abstraction — `launch[count]` starts several tasks, each itself a gang, the runtime spreads the tasks over multiple cores, and `sync` waits for all of them. So "how the program is parallel" is decoupled from "where the parallelism runs": the programmer writes `foreach` against the abstraction, while the compiler and runtime map that abstraction onto vector lanes or multi-core tasks. This is the course's recurring theme of separating abstraction from implementation (interchangeable implementations) — a good abstraction lets the same source remap onto machines of different generations and shapes without rewriting. The test of an abstraction is how far this interchangeability stretches.

## Summary

- Three views: shared address space (communication = reads and writes of shared variables), message passing (communication = explicit send/receive), data parallel (communication hides in the data distribution).
- ISPC/SPMD: the gang width is decided by the compiler from the target machine; `foreach` asserts independence of iterations; `launch`/`sync` provide task-level fork-join.
- Abstraction–implementation split: one body of code compiles to a single-core SIMD version and also spreads over cores via the task system.
- Masks cost: divergent control flow makes SIMD compute both sides — avoid divergence when writing data-parallel code.

The next lecture steps off the "let the compiler do it" path and returns to hand-written parallel programs: the four-step recipe of decompose, assign, orchestrate, map, plus synchronization basics in a shared address space.
