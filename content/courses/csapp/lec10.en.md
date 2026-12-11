> These lecture notes were written by the Haina Association (INAA) based on the official CMU 15-213/18-213 Fall 2015 slides and the textbook *Computer Systems: A Programmer's Perspective* (3rd edition) for bilingual instruction on this site; concepts and examples are the property of the original course staff and textbook authors, and are used for non-commercial study within our school only.

## Lecture 10: Program Optimization

From Lecture 5 to here, you can read anything the compiler emits; this lecture asks the reverse question: how do you get it to run faster? The answer has three layers. The first is understanding: exactly how conservative the compiler's optimizations are, and why it refuses transformations that look obvious — without understanding its constraints you can only complain about it. The second is technique: code motion, strength reduction, eliminating redundant memory traffic, breaking dependency chains, SIMD — the toolkit of hand optimization distilled over decades. The third is discipline: measure, optimize, measure again; CPE is the ruler, Amdahl is the brake. Every assembly fragment and claim in this lecture was verified with gcc on this machine, with commands given wherever you can reproduce them.

### What the Compiler Can and Cannot Do

An optimizing compiler obeys one iron rule: it must preserve the program's observable behavior for every possible input. It is not unaware that `*dest` is the same every round of your loop — it just cannot prove it. Two mechanisms tie its hands.

The first is aliasing: two different names may refer to the same memory. Consider this function that multiplies an array into *dest:

```c
void combine3(double *d, long n, double *dest)
{
    *dest = 1.0;
    for (long i = 0; i < n; i++)
        *dest = *dest * d[i];
}
```

Real gcc -O2 output:

```asm
combine3:                     # gcc -O2, real output
    movsd   .LC0(%rip), %xmm0
    movsd   %xmm0, (%rdx)     # *dest = 1.0
    testq   %rsi, %rsi
    jle     .L11
    leaq    (%rdi,%rsi,8), %rax
.L13:
    mulsd   (%rdi), %xmm0     # acc *= d[i]
    addq    $8, %rdi
    movsd   %xmm0, (%rdx)     # the store CANNOT be hoisted out of the loop
    cmpq    %rax, %rdi
    jne     .L13
.L11:
    ret
```

Note the movsd %xmm0,(%rdx) inside the loop body: the accumulator clearly lives in %xmm0, yet the compiler stores it back to *dest every round. Why? If the caller happens to pass dest == &d[0], then writing *dest each round rewrites the very element multiplied next — semantics utterly different from dest pointing elsewhere. Since the compiler cannot rule this out, it must conservatively store every round. That one store occupies a store port once per iteration and cuts throughput in half.

The remedy lies in the source: move the accumulator into a local variable and write back once after the loop:

```c
void combine4(double *d, long n, double *dest)
{
    double acc = 1.0;
    for (long i = 0; i < n; i++)
        acc = acc * d[i];
    *dest = acc;
}
```

A local variable's address never escapes, so the compiler can prove acc and d are disjoint, and the whole loop runs out of registers. One line of source beats hoping the compiler gets "clever".

The second mechanism is memory side effects: an ordinary memory write cannot be added, removed, or reordered at will — the program may rely on it to communicate with signal handlers, other threads, even hardware. Function calls likewise: without the callee's body visible, the compiler must assume it can change any global state. Add floating-point arithmetic that cannot be regrouped ((a+b)+c differs from a+(b+c) in floating point), and the three sources of conservatism are complete: aliasing, memory side effects, and FP non-associativity. Understanding them makes the division of labor clear: the compiler handles the mechanical parts (register allocation, instruction scheduling, strength reduction), while crossing the "unprovable" thresholds needs a push from your source code.

The optimization levels divide the labor roughly as follows: -O0 does nothing (for debugging); -O1 does basic cleanup (dead-code elimination, control-flow simplification) — what we used in earlier lectures for readable assembly; -O2 turns on every "safe" optimization plus inlining and is the release default; -O3 stacks on aggressive strategies (the auto-vectorization in this lecture's SIMD section is its work). The higher the level, the farther the assembly drifts from the source — which is exactly why one reads assembly at -O0/-O1 but discusses performance at -O2/-O3.

### The General Optimization Toolkit

Tool one: code motion — lift expressions out of loops when each round recomputes the same value. The most notorious counterexample is a library call inside the loop condition:

```c
extern size_t my_strlen(const char *s);

long copy_slow(const char *s, char *out)
{
    long n = 0;
    for (long i = 0; i < (long)my_strlen(s); i++)
        out[n++] = s[i];
    return n;
}
```

Real gcc -O2 output (loop head):

```asm
.L2:
    movq    %rbp, %rdi
    call    my_strlen        # called EVERY iteration: cannot be hoisted
    cmpq    %rbx, %rax
    jg      .L3
```

my_strlen is an external function whose body is invisible, so the compiler cannot prove it returns the same value each round and must re-call it — copying a 10,000-character string scans it 10,000 times, inflating the cost from O(n) to an absurd O(n²). The fix is one line:

```c
long copy_fast(const char *s, char *out)
{
    long len = (long)my_strlen(s);   /* hoisted: called once */
    long n = 0;
    for (long i = 0; i < len; i++)
        out[n++] = s[i];
    return n;
}
```

(For functions the compiler knows as built-ins, like strlen and memcpy, it hoists on its own — hence the deliberately opaque external function here. Real-world vec_length, hash functions, and config lookups are all opaque.)

Tool two: strength reduction — replace expensive operations with cheap ones. Multiplying or dividing by powers of two becomes shifts, verified on this machine:

```asm
    salq    $4, %rax      # x * 16
    sarq    $2, %rax      # x / 4  (for x >= 0; signed division adds a fixup)
```

Multiplying by 16 compiles to a 4-bit left shift; dividing by 4 to a right shift (with a fixup when signed). Multiplication by odd constants skips the multiplier too: x*33 becomes (x<<5)+x. The compiler does all of this for you — you never write it by hand, but you should recognize it as its work when reading disassembly.

Tool three: eliminating redundant memory traffic — the combine3-to-combine4 change was the full demonstration. Tool four: common subexpression elimination — compute once, store in a temporary; compilers do this well within one expression, but across statements a source-level temporary remains the safest. The toolkit's shared trait: none of it changes the algorithm or the semantics; it just scrapes the programmer's laziness out of the loop.

### A Complete Case: Lowercasing

Put the toolkit to work on a complete example. Task: convert the uppercase letters of a string to lowercase. The two textbook versions differ by one line:

```c
extern size_t my_strlen(const char *s);   /* opaque, like a real library */

void lower1(char *s)
{
    for (long i = 0; i < (long)my_strlen(s); i++)
        if (s[i] >= 'A' && s[i] <= 'Z')
            s[i] -= 'A' - 'a';
}

void lower2(char *s)
{
    long len = (long)my_strlen(s);        /* hoisted: called once */
    for (long i = 0; i < len; i++)
        if (s[i] >= 'A' && s[i] <= 'Z')
            s[i] -= 'A' - 'a';
}
```

lower1 re-calls my_strlen every round, turning O(n) work into O(n²); lower2 merely hoists it. Measured on this machine (a 200,000-character string, gcc -O2):

```bash
$ ./lower
lower2: 0.00 s      # the hoisted version
lower1: 7.94 s      # strlen re-scanned every iteration
```

Same machine, same algorithm, same optimization level — one line apart, and the gulf is 0 seconds versus 8, a ratio well past ten thousand. That is the weight of code motion, and the weight of "you never know until you measure": the two versions read nearly identically, yet the profiler tears them apart. The problem has a general name: O(n) work hidden inside a loop condition (or subscript, or hash lookup, or regex match), silently twisting a linear algorithm into a quadratic one. Build a reflex for writing loops: for every call and expression in the condition, ask "same result as last round?" — if yes, hoist it.

### Measuring: CPE

Optimization needs a ruler first. Measuring in seconds mixes in clock frequency and background noise, so systems people count Cycles Per Element (CPE): measure execution cycles across input lengths n and fit a line —

$$T(n) = C_0 + \text{CPE} \cdot n$$

The slope CPE is the implementation's true per-element cost; the intercept C_0 is fixed overhead. Three measurement rules: make n large enough that fixed overhead is negligible; repeat and take the median to filter scheduler jitter; read cycles from performance counters (perf stat or the rdtsc instruction) rather than wall-clock time. Everything below is stated in CPE: combine4's floating-point multiply CPE is 5.01, meaning 5 cycles consumed per array element — why it is 5, and how far it can be pushed, is exactly the next section's subject.

### Instruction-Level Parallelism and Dependency Chains

A modern CPU issues 4+ instructions per cycle with out-of-order execution: the hardware itself hunts for independent operations to advance in parallel. But one program structure resists all that hardware — the dependency chain:

$$\text{CPE} \ge \frac{L}{K}$$

combine4's body is acc = acc * d[i]: the next multiply must await the previous multiply's result — multiplications chained head to tail into a serial chain. Each link's latency L is the minimum per-round cost. CSAPP's benchmark latency table (Haswell generation):

| Operation | Latency (cycles) |
| --- | --- |
| Integer add | 1 |
| Integer multiply | 3 |
| Floating-point add | 3 |
| Floating-point multiply | 5 |

The numbers line up: FP multiply latency 5, and combine4's FP multiply CPE measures 5.01 — performance is pinned to the latency by the dependency chain, irrelevant of SIMD or issue width. Integer addition has latency 1, which is why the integer-add version of combine4 already approaches one cycle per element.

The chain-breaking device is loop unrolling combined with multiple accumulators: K accumulators split one chain into K independent short chains that the hardware advances simultaneously, lowering the theoretical CPE floor to L/K. Unrolling by two with two accumulators:

```c
void combine6_2x2(double *d, long n, double *dest)
{
    long limit = n - 1;
    double acc0 = 1.0, acc1 = 1.0;
    long i;
    for (i = 0; i < limit; i += 2) {
        acc0 = acc0 * d[i];
        acc1 = acc1 * d[i + 1];
    }
    for (; i < n; i++)
        acc0 = acc0 * d[i];
    *dest = acc0 * acc1;
}
```

acc0 and acc1 each feed their own chain and never wait for each other. gcc -O2 performs a "2×1 unroll" of combine4 on its own (two multiplies per iteration, still one chain):

```asm
.L17:
    mulsd   (%rdi), %xmm0     # acc *= d[i]
    addq    $16, %rdi
    mulsd   -8(%rdi), %xmm0   # acc *= d[i+1]   (2x1 unrolling)
    cmpq    %rax, %rdi
    jne     .L17
```

Note that unrolling alone only trims loop overhead; the real speedup comes from "unroll K ways with K accumulators" (K×K unrolling). CSAPP's measured FP-multiply CPE progression on the benchmark machine:

| Version | Structure | FP multiply CPE (measured) | Versus the latency floor L/K |
| --- | --- | --- | --- |
| combine4 | 1 accumulator | 5.01 | hugging L/1 = 5.0 |
| 2×2 unrolled | 2 accumulators | 2.51 | hugging L/2 = 2.5 |
| 10×10 unrolled | 10 accumulators | 0.54 | just above L/10 = 0.5, resting on throughput |

After closing in on the theoretical floor 5/10 = 0.5, the curve settles on the multiplier's issue throughput (one multiply port per cycle). That is the terminal form of this optimization: latency stops being the bottleneck, throughput becomes the new ceiling, and piling on accumulators only hits the wall.

### SIMD Vectors

The same trick — one instruction, several jobs — has a hardware-level version: SIMD (Single Instruction, Multiple Data) vector instructions. A 128-bit XMM register holds 2 doubles or 4 ints, and one mulpd multiplies both lanes at once. gcc -O3 on this machine auto-vectorized the earlier scale function (real output):

```asm
.L4:                          # gcc -O3 auto-vectorization, real output
    movupd  (%rax), %xmm1    # load 2 doubles at once
    addq    $16, %rax
    mulpd   %xmm2, %xmm1     # multiply both lanes in parallel
    movups  %xmm1, -16(%rax) # store 2 doubles
    cmpq    %rdx, %rax
    jne     .L4
```

Each iteration handles two elements, halving the CPE outright; AVX's 256-bit registers do four doubles, AVX-512 eight. At -O3 the compiler auto-vectorizes loops that are "dependency-free, contiguous, well-aligned", but reductions (folding into a single value like combine), cross-iteration dependencies, and fancy indexing make it give up — yet another case of "write regular source and the machine gets a chance". Hand-written SIMD (intrinsics) is daily routine for image, audio/video, and AI frameworks, but for ordinary programs, "keeping your loops legible to -O3" has the best cost-benefit ratio.

### memory-bound versus compute-bound

Deep into optimization you meet the watershed: is the program compute-bound (limited by arithmetic) or memory-bound (limited by data movement)? The test is mental arithmetic: compute the operations and bytes per element, compare each against the machine's per-cycle arithmetic and its bandwidth — whichever saturates first is the bottleneck. The combine family and vector scaling are classic compute-bound; K-accumulators and SIMD all work. Programs that stride chaotically through large arrays, or move a cache line per single operation, are memory-bound — optimizing arithmetic is pointless there; the data layout and access pattern must change (row-major order from Lecture 8, cache hits from Lectures 11 and 12). This sets the discipline for hand optimization: measure first, classify the bottleneck, then act; "optimizing" the wrong bottleneck is applying a bandage where it doesn't hurt.

### Profilers: gprof and perf

Measurement doesn't end with timing the whole program — you need to know where the time goes. That job belongs to profilers. The classic tool gprof works in three steps (requires -pg):

```bash
$ gcc -O2 -pg prog.c -o prog
$ ./prog              # produces gmon.out
$ gprof prog gmon.out # per-function time and call graph
```

Modern Linux's perf is lighter, requiring no recompilation, just sampling:

```bash
$ perf stat ./prog               # total cycles, instructions, IPC, branch rates
$ perf record ./prog && perf report   # hotspots by function and source line
```

There is only one posture for reading the report: optimize the one or two hottest functions and leave the rest alone. The mathematics behind that rule is next.

### Amdahl's Law, Revisited

Speed up part of a program by a factor k — how much does the whole improve? If that part originally accounts for a fraction α:

$$S = \frac{1}{(1-\alpha) + \alpha / k}$$

Two numbers to build intuition: accelerating a 90% hotspot by 3× yields overall 1/(0.1+0.3) = 2.5×; accelerating the same part to infinity yields at most 10× — dragged down by the remaining 10%. Amdahl's law imposes two disciplines: first, no matter how beautifully you optimize cold code, the whole barely moves — profiler first; second, the speedup ceiling of the whole machine is set by the unoptimized part, so "saving the program purely by tuning" is mathematically impossible. It also explains why K×K unrolling stops around 10 accumulators: once the multiply fraction shrinks, the load and loop overhead fractions loom, and grinding the same link yields vanishing returns — Amdahl's brake engages.

### Summary

- Compilers must stay conservative for all inputs: aliasing (combine3's in-loop store), memory side effects, and FP non-associativity are the three reasons they seem "dumb"; crossing the proof threshold takes source-level rewrites (local accumulators).
- -O1 cleans up, -O2 turns on full safe optimization, -O3 adds auto-vectorization; read assembly at -O0/-O1, discuss performance at -O2/-O3.
- Three hand tools: hoist loop invariants (the strlen example), strength reduction (shifts for multiply/divide), temporaries to kill redundant memory traffic and common subexpressions.
- Measure in CPE: the slope of T(n) = C₀ + CPE·n; read cycles with perf stat / rdtsc.
- Dependency chains set the floor CPE ≥ L/K: FP multiply L=5 gives 5.01 with one accumulator; K×K unrolling with K accumulators measured down to 0.54 (throughput-capped).
- SIMD does many elements per instruction: -O3 auto-vectorizes regular loops; reductions, dependencies, and fancy indexing are excluded.
- Classify compute-bound versus memory-bound before acting; the memory-bound cure is data layout, not arithmetic tricks.
- gprof / perf find the hotspots, Amdahl's law sets the ceiling: always optimize the largest fraction.

The official course pairs this lecture with the Performance Lab (not listed separately on this site), whose problems ask you to optimize a few image kernels with exactly this lecture's mindset; the real exercise is not the puzzles but the loop of "measure, locate, rewrite, re-measure" itself. The next lecture begins the memory hierarchy: why "closer to the CPU is faster and pricier", and how the economics of that physics lands on every line of your code.

