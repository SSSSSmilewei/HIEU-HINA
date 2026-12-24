> This section was originally marked as a placeholder in the PKU Compilers Practice online documentation (`pku-minic/online-doc`, CC BY-NC-SA 4.0). It has been authored by the HINA Association as an in-site bilingual essay tied to the course's SysY → Koopa IR → RISC-V journey, for internal non-commercial learning only; do not redistribute.

# Why Study Compilers?

Many students ask the same question when they first encounter a compilers course: "Industrial compilers like GCC, Clang/LLVM, `rustc`, and V8 are already extraordinarily mature, and I may never build a brand-new programming language for a living—why spend dozens of hours building a SysY-to-RISC-V compiler from scratch?"

It is a question worth answering honestly. Among the four foundational undergraduate systems courses (Operating Systems, Computer Architecture, Computer Networks, and Compilers), Compilers is the bridge that connects the abstract world of high-level languages to the concrete world of hardware instructions. Even if you never write another compiler after graduation, the architectural judgment and low-level intuition gained from building one will keep paying dividends throughout your engineering career.

## 1. Eliminating the "Language Black Box"

Before you build a compiler, many everyday language mechanisms feel like magic:

- **Scope and lifetime**: Why does an inner `{ int x = 2; }` shadow an outer `x`, and why does the outer value reappear as soon as execution leaves the block? After implementing nested symbol tables in Lv4–Lv5, you see it is simply a stack of hash tables pushed and popped alongside lexical blocks.
- **Expression evaluation and short-circuiting**: Why does `a && b` skip evaluating `b` when `a == 0`, while argument evaluation order in C is unspecified? After Lv3 and Lv6, you translate `&&` and `||` directly into conditional branches across basic blocks—short-circuiting is fundamentally **control flow**, not arithmetic.
- **Function calls and recursion**: How can a recursive function call itself arbitrarily deep without local variables trampling one another? After building RISC-V stack frames and calling conventions in Lv8, you see firsthand how `ra`, `sp`, `a0–a7`, and stack-slot offsets turn an abstract function call into concrete memory frames.
- **Arrays, pointers, and memory layout**: Why must all dimensions of a multidimensional array parameter except the first be known at compile time? After lowering `getelemptr` and `getptr` in Lv9, stride arithmetic immediately explains why C arrays decay to pointers.

Once you can mentally trace how a snippet of C, C++, Rust, or Go lowers into IR and assembly, reading compiler diagnostics, hunting down undefined behavior (UB), and profiling performance bottlenecks become dramatically easier.

## 2. Practicing Real Software Architecture and Modularity

Unlike self-contained algorithm problems of a few hundred lines, even a compact SysY compiler connects a dozen cooperating subsystems—**lexing, parsing, AST construction, semantic checking, symbol tables, IR generation, control-flow graphs, instruction selection, register allocation, and stack-frame management**—evolving continuously from Lv1 through Lv9.

Along the way, you internalize several of the highest-leverage principles in software engineering:

1. **A clean intermediate representation (IR) sets the ceiling of the system**: Generating RISC-V directly from an AST quickly collapses under its own weight by Lv6–Lv9. Introducing **Koopa IR** cleanly decouples front-end language semantics from back-end target code generation—the exact design insight behind LLVM's dominance.
2. **Incremental iteration and regression testing**: Every new level must preserve every previously passing test. Writing minimal reproducers, interpreting `autotest` logs, and committing cleanly with Git are core habits for any large codebase.
3. **Invariant-driven design**: Every basic block ends with a terminator (`br`/`jump`/`ret`), every SSA value is defined once, and the stack pointer stays 16-byte aligned. Enforcing structural invariants eliminates entire categories of elusive bugs up front.

## 3. Compiler Techniques Appear Everywhere in Modern Software

"Compilation" extends far beyond turning C into assembly. Once you master lexing/parsing, AST traversal, IR transformations, and code generation, you recognize compiler architecture everywhere:

- **Developer tooling and front-end ecosystems**: The TypeScript compiler, Babel, ESLint, Prettier, code formatters, and IDE language servers (LSP).
- **Databases and analytics engines**: SQL parsers, logical/physical query plans (ASTs and IRs), cost-based query optimizers (equivalence-preserving passes), and vectorized/JIT execution in DuckDB, ClickHouse, and Spark.
- **AI and deep-learning systems**: PyTorch 2.0's `torch.compile`, Triton, TVM, XLA, and MLIR—modern AI systems optimization is fundamentally **domain-specific compilation** over tensor computation graphs.
- **Security and program analysis**: Static vulnerability scanners, taint analysis, decompilers, and binary instrumentation all rest on control-flow graphs (CFGs), dataflow analysis, and SSA form.

## 4. A Singular Engineering Satisfaction

When the compiler you built from an empty directory finally translates a hundred-line SysY program—quicksort, matrix multiplication, a Mandelbrot renderer, or even a Lisp interpreter—into clean RISC-V assembly that executes flawlessly in QEMU, you experience a rare clarity: there really is no magic inside the machine, only layers of cleanly designed abstractions you now understand from top to bottom. Carry that curiosity forward and start with Lv0!
