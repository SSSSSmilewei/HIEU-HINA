# Lecture 2: A Modern Multi-Core Processor

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

Lecture 1 answered "why"; this lecture opens the CPU package and looks inside. A single core is already full of parallelism — pipelines, superscalar issue, and out-of-order execution have been parallelizing behind the programmer's back for decades. Add SIMD vector units, the cache hierarchy, and hardware multithreading, then organize these parts as multiple cores, and you have the full picture of a modern processor. The goal is not to memorize circuit diagrams but to build the machine model needed for performance analysis later — in particular the precise meanings of latency, bandwidth, and the roofline model.

## Parallelism Inside a Single Core Is Already Everywhere

Pipelining splits instruction execution into fetch, decode, execute, memory, and write-back stages so that different instructions overlap in the same cycle; superscalar issue goes further and starts several instructions per cycle; out-of-order execution reorders instructions to fill pipeline bubbles. Together these techniques exploit instruction-level parallelism (ILP), and the hardware does it all automatically — sequential programs enjoy this layer of parallelism without changing anything. But the supply of ILP is capped: dependency chains in real programs limit how many instructions can be in flight, and no amount of hardware width fixes that. After the frequency wall, both raising clocks and mining ILP got harder, so the transistor budget flowed to two forms of explicit parallelism: SIMD vector instructions and multiple cores.

## SIMD: One Instruction, Multiple Data

SIMD means a single instruction applies to multiple data elements at once. An AVX2 register on x86 is 256 bits wide, so one `vaddps` performs 8 single-precision floating-point additions simultaneously (256/32 = 8); AVX-512 doubles that to 16. The price is regular data: contiguous layout, aligned access, and a loop body without messy control flow. Written as a plain C loop, the compiler's auto-vectorizer only covers the simplest cases; to fill the vector width you either write intrinsics by hand or use a language that targets vector units, such as ISPC in Lecture 3.

```c
// Scalar: 8 pairs of additions need 8 add instructions
for (int i = 0; i < 8; i++)
    c[i] = a[i] + b[i];

// AVX2: one 256-bit instruction does 8 single-precision adds (C intrinsics)
__m256 va = _mm256_loadu_ps(a);   // loads 8 floats at once
__m256 vb = _mm256_loadu_ps(b);
_mm256_storeu_ps(c, _mm256_add_ps(va, vb));
```

Vector efficiency comes down to keeping the lanes fed: an 8-wide vector unit is 8 data paths in disguise, and memory traffic that cannot keep up or dense branches will waste that width — an account every vector optimization in this course keeps watching.

## The Cache Hierarchy and Locality

CPUs compute far faster than DRAM responds: an L1 hit costs a few cycles, a DRAM access costs hundreds. The hierarchy of caches (L1/L2/L3) bridges the gap, moving data in 64-byte cache lines. A program's memory access pattern decides whether it sees "L1 latency" or "DRAM latency": the stronger the temporal locality (reuse data soon after touching it) and spatial locality (touch neighboring addresses soon), the higher the hit rate. The classic contrast is traversing a 2-D array row-major versus column-major: the former walks along cache lines; the latter drags in a whole cache line for every element used, wasting bandwidth. Two more measures to keep apart: latency is the round-trip time of one request; bandwidth is the number of bytes moved per second. Caches cut latency and also absorb most bandwidth demand at the upper levels — watch both when analyzing performance.

## Hardware Multithreading

A cache miss stalls for hundreds of cycles while the execution units sit idle. SMT (simultaneous multithreading, sold to consumers as Intel Hyper-Threading) lets one physical core run 2–4 hardware threads, each with its own registers and program counter: when one thread stalls on memory, the core issues instructions from another thread, filling the idle units with someone else's instruction stream — this is "hiding memory latency." SMT does not duplicate the arithmetic units, so the area cost is small and the utilization gain is real — but it hides latency rather than replacing caches: more threads also compete harder for cache capacity and bandwidth. An 8-core chip with 2-way SMT per core shows the operating system 16 logical processors.

## Multiple Cores, Shared Memory

Put several such cores on one die and you have a multi-core processor: private L1/L2 caches per core, shared L3 and DRAM interface. For the programmer, the model fact that matters most: all threads see one address space, so a value written by one thread can be read directly by another — communication hides inside ordinary loads and stores. This raises a new problem: private caches hold copies of the same address, so who keeps them consistent? That is the cache coherence problem, treated in Lecture 10. For now fix the machine model in mind: several superscalar cores, each with private caches, sharing memory, plus a SIMD width and SMT.

## Arithmetic Intensity and the Roofline Model

Given a machine and a program, the performance ceiling is set by whichever of two limits is tighter: compute capacity (floating-point operations per second) or memory capacity (bytes moved from memory per second). The program's side of the ledger is its arithmetic intensity:

$$
AI = \frac{\text{FLOPs}}{\text{bytes}}
$$

that is, how many floating-point operations the program performs per byte moved. Combining program property with machine capability yields the roofline model (from the original Berkeley paper):

$$
P = \min\left(P_{\text{peak}},\ AI \times BW\right)
$$

where $P_{\text{peak}}$ is peak compute and $BW$ is memory bandwidth; the two ceilings cross at $AI^{*} = P_{\text{peak}}/BW$, a machine constant called the machine balance point. As a worked example, let $P_{\text{peak}} = 100$ GFLOP/s and $BW = 10$ GB/s, so the crossover is $AI^{*} = 10$ FLOP/byte. A program with arithmetic intensity 5 tops out at $5 \times 10 = 50$ GFLOP/s — bandwidth-bound, and no extra cores help; a program at intensity 20 tops out at the peak of 100 GFLOP/s — compute-bound, and the optimization target shifts to raising utilization. First read which side of the roof the program sits on, then decide whether to optimize memory or computation; this model is the foundation of the performance analysis in Lectures 5–6.
