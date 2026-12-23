> This section was originally marked as a placeholder in the PKU Compilers Practice online documentation (`pku-minic/online-doc`, CC BY-NC-SA 4.0). It has been authored by the HINA Association as an in-site bilingual roadmap for students who have finished Lv1–Lv9 and want to dive deeper into compilers and language implementation. For internal non-commercial learning only; do not redistribute.

# Lv9+.6. Going Further

Having come this far, you have built a working compiler from scratch that translates full SysY into executable RISC-V assembly, and explored dataflow analysis, SSA form, mid-end optimization, and register allocation in the optional chapters. Finishing this lab is not the end—it is the threshold of **Programming Languages and Compiler Systems (PL & Compilers)**. The roadmap below highlights four rewarding directions to explore next, along with classic books and open-source codebases.

## 1. Deepen Mid-End Optimization and SSA Design

The Koopa IR you used in the main track already gives you basic blocks, control-flow graphs, and an LLVM-like structure. If you enjoy teaching a compiler to turn slow code into fast code automatically, follow this progression:

1. **Dominator trees and full SSA construction**: Implement the Lengauer–Tarjan dominator algorithm and dominance frontiers, write a real `Mem2Reg` pass that promotes stack-allocated `alloc`/`load`/`store` variables into SSA values with $\phi$ nodes, and combine it with **Sparse Conditional Constant Propagation (SCCP)** and **Aggressive Dead Code Elimination (ADCE)** to see how cleanly SSA unlocks analysis.
2. **Classic scalar and loop optimizations**: Global Value Numbering (GVN), Common Subexpression Elimination (CSE), Loop-Invariant Code Motion (LICM), induction-variable simplification, and function inlining. Benchmark each pass on your SysY performance suite and measure the cycle reduction directly.
3. **Industrial frameworks (LLVM and MLIR)**: Work through the official *Kaleidoscope* tutorial and build a custom LLVM pass; if AI compilers or heterogeneous accelerators excite you, move on to **MLIR** (Multi-Level Intermediate Representation) to study dialects and progressive lowering.

## 2. Master High-Quality Back Ends and Code Generation

Moving from "correct assembly" to "compact, fast assembly rivaling `clang -O2`" opens up a rich back-end engineering landscape:

- **Instruction selection**: Upgrade from direct one-to-one lowering to tree-pattern matching (Maximal Munch / BURS) or DAG selection to exploit RISC-V immediate offsets, fused idioms, and addressing modes.
- **Register allocation**: Contrast the **Linear Scan** allocator you practiced on-site (favored in JITs for compile speed) with classic **Graph Coloring (Iterated Register Coalescing by George & Appel)**, adding liveness analysis, spill-cost heuristics, and move coalescing.
- **Instruction scheduling and peephole passes**: Eliminate redundant `mv` or back-to-back `sw`/`lw` reloads, and study how superscalar out-of-order pipelines respond to branch predictability and instruction-level parallelism (ILP).

## 3. Extend Language Features and Runtime Systems

Pushing your SysY compiler a step further naturally introduces the core ideas of **programming language design and runtimes**:

- **Richer type systems**: Add structs (`struct`), floating-point numbers (RISC-V F/D extensions), pointer arithmetic, generics (monomorphization vs. type erasure), or algebraic data types (ADTs) with pattern matching.
- **Closures and first-class functions**: Explore how nested functions capturing outer locals lower to machine code via closure conversion and heap-allocated environments.
- **Garbage collection (GC) and JIT compilation**: Implement a compact mark-sweep or copying collector, or build a bytecode VM to trace the evolution from interpreter to baseline JIT to optimizing JIT.

## 4. Recommended Books and Open-Source Projects

| Category | Resource | Stage & Highlights |
| --- | --- | --- |
| Intuition & craft | *Crafting Interpreters* (Robert Nystrom, free online) | Walks through both a tree-walk interpreter and a C bytecode VM with crystal-clear prose; ideal for solidifying front-end and runtime intuition. |
| Modern practice | *Modern Compiler Implementation* (the Tiger Book, Andrew Appel) | Hands-on engineering focus; the chapters on graph-coloring register allocation and SSA are classics. |
| Optimization & back end | *Engineering a Compiler* (Cooper & Torczon) | Well-structured coverage of dataflow analysis, SSA, instruction selection, scheduling, and register allocation—closest to modern compiler engineering. |
| Theoretical reference | *Compilers: Principles, Techniques, and Tools* (the Dragon Book, Aho et al.) | Authoritative reference on formal grammars, LR/LALR parsing, and type systems—best kept on your desk as a reference manual. |
| Codebases to read | `chibicc` (Rui Ueyama), `tinycc`, `Cranelift`, `LLVM` | `chibicc` implements a full C11 compiler in a few thousand lines of C whose commit history reads like a live textbook; `Cranelift` is a clean modern Rust code-generation back end. |

Wishing you an exciting journey ahead in compilers and systems—the next time you open the source tree of any programming language or toolchain, it will no longer look like an impenetrable wall.
