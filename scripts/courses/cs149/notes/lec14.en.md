# Lecture 14: Heterogeneous Parallelism and Domain-Specific Languages

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

With the end of Dennard scaling, transistors keep multiplying while power per unit area stops falling, and chip design is capped by a power budget. Spend the budget where it pays: rather than one big general-purpose core shouldering every workload, hand each workload to the engine that does it most efficiently. This lecture covers the physics and economics of that heterogeneous road, plus the programming companion — domain-specific languages (DSLs), exemplified by Halide for image processing. This page is an unofficial association write-up and no substitute for the lectures.

## Power-Driven Heterogeneity

The first-principles formula of energy efficiency is dynamic energy: one switching event costs roughly

$$
E_{\mathrm{op}} \;\approx\; \alpha\, C\, V^{2}
$$

where α is the activity factor, C the switched capacitance, and V the voltage. All three paths to lower energy are written in the formula: drop the voltage (quadratic effect, the strongest lever, at the price of a slower circuit), shrink the capacitance (narrower datapaths, less control logic), and flip less (skip the fetch, decode, and speculation of a general core, none of which compute for the user). Add that "moving data often costs more than computing" — one off-chip DRAM access burns on the order of a hundred times the energy of one ALU operation — and specialization gains reach orders of magnitude: from a general-purpose core to a GPU throughput core, a fixed-function unit, or a full-custom ASIC, the energy per operation of the same computation can differ by 2–3 orders of magnitude.

Hence dark silicon: with the power budget capped, there are too many transistors to light up — leave part of the die unpowered, or spend the spare area on many low-power specialized units. That is exactly the shape of a phone SoC: big-and-little CPU clusters, a GPU, an ISP/NPU for camera and on-device inference, fixed-function video codec blocks, display and modem engines each in its place; which engine runs which workload is decided by the OS power-performance policy. On the same battery, specialized engines stretch the difference between "standby for a day" and "gaming for an hour".

## The Motivation for Domain-Specific Languages

Specialized engines are hard to program: every accelerator brings its own instructions, memory hierarchy, and parallel model. The DSL bet: encode domain knowledge into the language — what the data looks like (dense grids, sparse graphs, relational tables), which transformations are legal (commutative, reorderable, precision-tradable) — and the compiler can then map, optimize, and verify automatically. The philosophy separates "what to say" from "how to say it": the programmer describes what to compute; compiler and runtime decide how, and the same program maps onto CPUs, GPUs, or custom circuits.

## Halide: Separating Computation from Schedule

Image-processing pipelines are the ideal DSL specimen: chains of pure functions over dense grids (blur, edge detection...), with heavy neighbor reuse; parallelism and locality are both abundant, but their best choices conflict — vectorizing along rows hurts column locality, splitting rows across cores hurts vertical reuse. Halide's answer is to split the algorithm (the per-pixel definition) from the schedule (how the computation is organized) into two layers:

```cpp
Func blur;
Var x, y;
blur(x, y) = (input(x-1,y) + input(x,y) + input(x+1,y)) / 3;

// schedule: 16x16 tiles, vectorize rows, parallelize tile rows
blur.tile(x, y, xo, yo, xi, yi, 16, 16)
    .vectorize(xi)
    .parallel(yo);
blur.compile_jit();
```

Without touching the algorithm, changing only the schedule (tiling, vectorization, parallelism, fusion, reordering stages) swings performance by several multiples across CPUs and GPUs — every pixel's definition is unchanged; what changes is where intermediates live, when they are computed, and in what parallel order. This "same algorithm, different schedule" search space is exactly what Halide's auto-tuning builds on.

## Graph DSLs and the Broader Family

Graph processing has the same design: the language expresses only graph-algorithm primitives like Gather-Apply-Scatter or vertex updates, and the runtime handles active sets, communication, and load imbalance (the Ligra and Green-Marl lineage). The wider family: SQL over relational algebra, TensorFlow-style dataflow graphs over tensor algebra — all instances of "domain structure + semantic restrictions → automatic optimization". The hardware side mirrors it: the TPU's systolic arrays and the GPU's Tensor Cores are domain computation patterns cast directly into circuits — DSLs and accelerators always come in pairs: hardware gives structure to performance, the language gives structure to the programmer.

## The Cost of Hardware/Software Co-Design

Specialization is no free lunch: every new engine demands a language or compiler stack (programmability), a debugging and verification toolchain (correctness), and an ecosystem-maintenance commitment (people and time); accelerators iterate generation by generation, raising portability and longevity questions. The platform question becomes an economics question: is this domain big enough, stable enough, with enough energy payoff? The answer decides whether it grows into an ASIC, a fixed-function block, or retreats back into software on a GPU.

## Summary

- The power wall drives heterogeneity: from general cores to ASICs, energy per operation spans orders of magnitude; dark silicon pushes area into specialized units.
- E ≈ αCV²: lower voltage, lower capacitance, fewer flips; moving data often costs more than computing.
- DSLs encode domain knowledge so the compiler maps and optimizes automatically; Halide separates algorithm from schedule, and different schedules on the same algorithm differ by multiples in performance.
- DSLs and accelerators come in pairs; the price is programmability, verification, and ecosystem — whether it pays is an economics question.

The next lecture turns to the last topics: parallel graph processing, how DRAM really behaves, and a wrap-up that ties the whole course together.
