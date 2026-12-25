> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Amdahl's Law

### Learning Outcomes

* Use Amdahl's Law to quantify the speedup to program execution time, given a specific optimization.
* Use Amdahl's Law to explain the limitations of infinite parallelization and the inherent bottleneck of non-parallel components.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 36.1 - Amdahl's Law”<https://www.youtube.com/embed/QS9b7UDSXr4>

>

### Why parallelism?

To make a better computer and to run our applications faster, we have spent a good portion of time trying to understand the principles behind building a better computer. We have seen pipelining as a way to increase performance by working on multiple instructions at the same time in the pipeline.

Pipelining was the primary way people tried to increase processor performance from the 90s up to the early 2000s, where we kept building deeper and deeper pipelines and simultaneously used that to crank up the clock frequencies. However, as every processor generation came out, the power requirements kept shooting up—unsustainable, really (fig-power-density-pred). Eventually, Moore's Law also tapered off.

![Projected power-density-over-time trend chart from multicore-era analysis spanning 1970 through 2010. The plot includes labeled comparisons to other thermal references, including a hot plate, a nuclear reactor rocket nozzle, and the surface of the sun.](/learn/cs61c/assets/parallel-performance-power-density-prediction.webp)

*Power-Density prediction plot. Source: S. Borkar, Intel, circa 2000.*

> The official notes here embed content from another section (#fig-great-idea-2); it is not duplicated on this site. See the original course notes:<https://notes.cs61c.org/content/parallel-performance/>

To stay under reasonable power limits, people explored using **parallelism in software and in hardware.** Nowadays, almost all high-performance programs exploit parallelism in some way.

> **Note:** Amdahl's "Heartbreaking" Law
>
> Before proceeding further, we note that **parallel processing programs** have been _much harder to develop_ than sequential programs. **Sequential programs** are simpler and easier to develop, so we _must_ get better performance or better energy efficiency from pursuing a parallel alternative.
>
> In this section we introduce Amdahl's "heartbreaking" law that once again evaluates program execution time—this time, the _improvement_ in execution time given an optimization (i.e., program "improvement" or "enhancement").

### Amdahl's Law

A common pitfall when programmers first start pursuing performance (P&H 1.11):

> Pitfall: Expecting the improvement of one aspect of a computer to increase overall performance by an amount proportional to the size of the improvement.

It reminds us that the opportunity for improvement is affected by how much _fraction of time_ the improved event consumes. 

**Amdahl's Law** is the following straightforward Equation eq-amdahl-01:

$$

\text{Exec. time with improvement} = \frac{\text{Exec. time affected by improvement}}{\text{Amount of improvement}} + \text{Exec. time not affected}
$$

We rewrite Amdahl's Law as Equation eq-amdahl-02 to capture the **speedup** of a given program improvement, enhancement, or optimization:

$$

\text{Speedup with enhancement} &= \frac{\text{Exec. time before enhancement}}{\text{Exec. time after enhancement}} \\
$$

Finally, we rewrite in terms of the proportion of the program that is optimized/affected by the improvement $\text{frac}_{\text{optimized}}$ and the speedup factor to this component of the program $\text{factor}_{\text{improvement}}$ to produce Equation eq-amdahl-03:

$$

\text{Speedup with enhancement} &= \dfrac{1}{\left(1 - \text{frac}_{\text{optimized}}\right) + \dfrac{\text{frac}_{\text{optimized}}}{\text{factor}_{\text{improvement}}}}
$$

Amdahl's Law tells us that overall improvement to program execution time is not linear.

### Amdahl's Law: Examples

The execution time of a third of a program can be accelerated by a factor of 2, due to some enhancement (e.g., multithreading and multicore).

![Two rectangles compare program execution time with and without enhancement using Amdahl's Law. In the top rectangle, one-third of the original program is highlighted as the fraction that can be optimized with parallel programming. In the bottom rectangle, that portion is shown with a two-times speedup, resulting in a shorter total execution time.](/learn/cs61c/assets/parallel-performance-amdahl-ex01.webp)

*The execution time of a third of a program can be accelerated by a factor of 2 due to some enhancement.*

The overall program speedup due to this enhancement can be computed using Amdahl's Law (Equation eq-amdahl-03). Here, $\text{frac}_{\text{optimized}} = 1/3$ and $\text{factor}_{\text{improvement}} = 2$.

$$
\text{speedup} &= \dfrac{1}{2/3 + \frac{1/3}{2}} \\
&= 1.2
$$

Because parallelism is another type of program optimization, performance gains _due to_ parallelism are limited by the ratio of software processing that must be executed sequentially. We illustrate this limitation below.

> **Tip:** Quick Check
>
> Suppose we had 128 processors that can improve the parallelizable component of any program by a factor of 128.
> If we are looking to write a program that gets a **10x speedup** from this parallel architecture, what fraction S of the program can be sequential?
>

![Amdahl's Law equation showing speedup with enhancement as the inverse of the sum of the serial fraction and the parallel fraction divided by the improvement factor. The equation expresses total program speedup given a parallelizable fraction and a specified parallel speedup.](/learn/cs61c/assets/parallel-performance-amdahl-ex02.webp)

*Assuming a program can be optimized with parallelism, the sequential fraction of program is $s = (1 - \text{fract}_{\text{optimized}})$.*

>
> * **A.** 50%
> * **B.** 15%
> * **C.** 10%
> * **D.** 9%
> * **E.** Something else

> **Note:** Show Answer
>
> **D.** 9%.
>
> One approach is to plug in choices until we exceed the desired 10x speedup with enhancement. We discuss this further [below](#parallelism-theoretical-limitations)
>

### Parallelism: Theoretical limitations

Applications can almost **never** be completely parallelized; some code will always remain that must be executed sequentially.

As an analogy, consider fig-parallel-analogy, where we collaborate with an infinitely large set of classmates to write a project report. In parallel, each classmate can do research and update a shared document, thanks to cloud technologies. However, even as the set of classmates approaches infinity, some fraction of the project will inevitably need to run sequentially before and after the large bulk of parallelization, e.g., to coordinate the parallel work itself, or to check for consistencies and print the report. These sequential parts may also increase and eventually outweigh any performance gains in parallelization.

![Process-flow analogy for Amdahl’s limits: a single sequential prelude box leads to three parallel swimlanes where different workers fetch or update files simultaneously, each lane labeled with a distinct employee name; curved arrows show concurrent progress. The three lanes reconverge into a final sequential box representing reporting or integration work that cannot overlap, underscoring that parallel segments still leave serial bookends.](/learn/cs61c/assets/parallel-performance-parallel-analogy.webp)

*Reasonable assumption: Even with parallelization, some fraction of a program will need to run sequentially, e.g., to coordinate the parallel work itself.*

In the simplest case, assume the parallelization speedup due to $P$ processors is $\text{factor}_{\text{improvement}} = P$. If we let $s$ be the sequential fraction of our program, then the eventual speedup is limited by $s$:

$$
\text{Speedup}(P) &= \frac{\text{Original program time}}{\text{Parallelized program time}} \\
&= \frac{1}{s + \dfrac{1 - s}{P}} \\
&\rightarrow \dfrac{1}{s} \text{ as } P \rightarrow \infty 
$$

In a perfect world, as the speedup factor $P$ goes to infinity—if you have a million or a trillion processors—the speedup can still be no bigger than  than 1/s, determined by the sequential portion.[^energy]
This theoretical limit is illustrated in fig-amdahl-plot.

[^energy]: Energy would also be a HUGE limitation here...!

![Amdahl’s Law plot of achievable speedup versus processor count for different serial fractions. The plot shows the trend line for programs with 50% parallel portion, 75% parallel portion, 90% parallel portion, and 95% parallel portion.](/learn/cs61c/assets/parallel-performance-amdahl-plot.webp)

*Plot of Amdahl’s Law: Speedup vs. Number of Processors.*

> **Note:** Show Answer to [Quick Check](#amdahls-law-examples), continued
>
> If we take a vertical line at 128 processors, we see that a 90% parallelizable program (e.g., 10% sequential) achieves less than a 10x speedup, whereas a 95% parallelizable program (e.g., 5% sequential) achieves more than a 16x speedup.
>

![Annotated Amdahl speedup vs. number of processors plot highlighting that all trend lines begin to reach a steady state asymptotic limit in speedup from non-parallelizable program portions once they reach 128 processors.](/learn/cs61c/assets/parallel-performance-amdahl-plot-annotated.webp)

*Consider the speedup described in the [Quick Check](#amdahls-law-examples).*

>
> Option **D** (9% sequential, or 91% parallel) is something in-between.
>

At the end of the day, parallelism in hardware does not solve everything. We will need to choose, design, and write software tasks that actually leverage the parallelism available in our architecture. Onto the next section!

<!-- Other exercises

Consider an enhancement which runs 20 times faster but which is only usable
25% of the time
Speedup w/ E = 1/(.75 + .25/20) = 1.31
What if its usable only 15% of the time?
Speedup w/ E = 1/(.85 + .15/20) = 1.17

Amdahl’s Law tells us that to achieve linear speedup with 100 processors, none of the original computation can be scalar!
To get a speedup of 90 from 100 processors, the percentage of the original program that could be scalar would have to be 0.1% or less
Speedup w/ E = 1/(.001 + .999/100) = 90.99 -->

## Loop Unrolling, GCC

### Learning Outcomes

* Explain why loop unrolling reduces program execution time by reducing branches due to loops.
* Explain the `register` and `inline` keywords in C.
* Use `gcc` flags to specify program optimizations. `gcc` is not explicitly tested in this course but should be useful.

It is very tempting to jump straight into parallelization. We first discuss a few simple optimizations to sequential programs[^sequential-parallel] that work plenty fast.

[^sequential-parallel]: We differentiate these optimizations, which can be done for programs that run on a single-core processor, from parallel optimizations that require special hardware. More later.

### Cost of Operations

As a general rule of thumb, the runtime cost of operations for sequential programs can broken down into several categories:

1. **I/O operations**: Extremely slow. File operations from disk takes a long time! `print`s and other I/O operations are also expensive. As a general programming rule when testing program execution time, avoid printing lots of data. Also avoid repeatedly reading the same files.
2. **Memory operations**: Take about 3-100 clock cycles. RAM is faster than disk, so this category is about 100x faster than file operations. The base speed for memory operations in an architecture can be improved through **caching**. We discuss programming techniques below.
3. **Branch and Jumps** are slower than our last category, arithmetic operations, due to control hazards and more. We discuss programming techniques below.
4. **Arithmetic operations** are the fastest operations and take 1 cycle ideally (though some operations, particularly on CISC architectures, take longer).

> **Note:** Above all, optimize memory access
>
> In most programs, memory operations will likely take the majority of runtime. So reducing the "footprint" of memory operations will often have the largest impact on our runtime—even if it increases our instruction count.

### The `register` keyword

We can save commonly used values in registers. The `register` keyword can be used to request that a C variable gets put in a register, instead of on the stack.

When used, `register` is typically for loop counters and other **frequently used variables.** Toggle between the two code snippets below. The `register` keyword must be used for variable declarations outside of the loop.

**[Register keyword]**

```c
register int limit = max/4;
register int i;
for (i = 0; i < limit; i++) {
    f(i);
}
```

**Original code**

```c
for (int i = 0; i < max/4; i++) {
    f(i);
}
```

We note that the `register` keyword is like a "suggestion," meaning that compilers can choose to ignore this keyword.[^cplusplus] Nevertheless, this optimization can be especially valuable on embedded systems or even x86 architectures, where register files are small.[^x86-architecture] Since different CPUs can have different register files, this optimization is dependent on the architecture.

[^cplusplus]: In fact, the `register` keyword is actually deprecated in C++. Read more on [Wikipedia](https://en.wikipedia.org/wiki/Register_(keyword))

[^x86-architecture]: There are 16 register names in x86-64. In x86, most variables get stored on the stack (unlike RISC-V, which has 32 registers).

Register usage is often implicitly used by `gcc` when optimization flags are specified, so results from this optimization can be inconsistent. More later.

### Loop Unrolling

How might we try reducing the number of jumps and branches in a program? In our matrix multiplication example, we can try **loop unrolling**, which increases the number of steps done per iteration of a loop in order to reduce the total number of branches.

**[Loop Unrolling]**

```c
int i = 0;
for (; i < max/4*4; i+=4) {
    arr[i] = f(i);
    arr[i+1] = f(i+1);
    arr[i+2] = f(i+2);
    arr[i+3] = f(i+3);
}

for (; i < max; i++) {
    arr[i] = i * i;
}
```

**[Loop Unrolling with Function Inlining]**

```c
int i = 0;
for (; i < max/4*4; i+=4) {
    arr[i] = i * i;
    arr[i+1] = (i+1) * (i+1);
    arr[i+2] = (i+2) * (i+2);
    arr[i+3] = (i+3) * (i+3);
}

for (; i < max; i++) {
    arr[i] = i * i;
}
```

**[Original code]**

```c
int f(int i) {return i*i;}
for (int i = 0; i < max; i++) {
    arr[i] = f(i);
}

```

Loop unrolling is already done by some compilers (including `gcc` at optimization level `-O3`, so speedup may be minimal and hard to predict). Because there are more assembly instructions, the resulting executable can also be larger; if a loop is too large, we can exceed the range of branch immediates and take a longer penalty to runtime.

Ultimately, loop unrolling makes code much harder to read and modify. So just unroll code at the end (e.g., with compilation).

#### Function Inlining

Another related optimization is **function inlining**, where we replace a function call with the body of that function. Function calls require some stack setup (e.g., for calling convention), so inling function calls can be extremely useful.

We can use the `inline` keyword to explicitly request function inlining from the compile (though like before, compilers can choose to ignore this keyword). This can be useful if a function is declared for the purposes of abstraction but is rarely used. Duplicating the instruction code at the assembly level will increase the number of assembly instructions but will not complicate the higher-level code.

### Cache blocking

Recall from our discussion of [caches](/courses/cs61c/learn/lec27#learning-outcomes) the concept of **spatial and temporal locality**: Accessing adjacent or recent memory will be on average faster than accessing nonadjacent memory. In general, we would like to minimize cache misses and perform as much computation on spatially and temporally local data as possible–_before_ cache blocks need to be replaced by main memory.

To do so, we leverage the idea of **cache blocking**. Cache blocking is a program optimization that is critical for the programmer to do, because the compiler (`gcc`) does not know the intentions of our program—just the instructions themselves.

> **Note:** Review cache blocking
>
> Review [cache blocking](/courses/cs61c/learn/lec29#learning-outcomes).

### `gcc` Optimization Flags

Thus far, we have been avoiding any compiler optimizations by specifying the `-O0` option to `gcc`:

```bash
gcc -g3 -std=c11 -Wall -O0 matmul.c run_matmul.c -o run_matmul
```

We can specify different optimization levels for `gcc`. From the [GNU gcc docs](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html):

* `-O0`: Reduce compilation time and make debugging produce the expected results. This is the default (though see recommended `-Og` below).
* `-O1`: Optimize. Optimizing compilation takes somewhat more time, and a lot more memory for a large function. With `-O1`, the compiler tries to reduce code size and execution time, without performing any optimizations that take a great deal of compilation time.
* `-O2`: Optimize even more. GCC performs nearly all supported optimizations that do not involve a space-speed tradeoff. This option turns on all optimization flags specified by `-O1` and increases both compilation time and the performance of the generated code.
* `-O3`: Optimize yet more. `-O3` turns on all optimizations specified by `-O2`. These optimizations may optimize at the expense of instruction count or space.

> **Note:** `gcc` is not enough!
>
> GCC can only optimize based on the provided high-level program. It does not know how to change the "algorithm" and incorporate optimizations like cache blocking, multithreading, etc.
>
> Your task as a programmer therefore still involves writing good code that (1) minimizes cache misses, and (2) parallelizing where possible.

We encourage you to look through the linked [GNU gcc docs](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html). We've sampled a few interesting ones below.

> **Note:** Some `-O1` optimizations
>
> * `-fdelayed-branch`(enabled at `-O1`, not at `-Og`): If supported for the target machine, attempt to reorder instructions to exploit instruction slots available after delayed branch instructions.
> * `-fcombine-stack-adjustments`: Tracks stack adjustments (pushes and pops) and stack memory references and then tries to find ways to combine them.
> * `-freorder-blocks`: Reorder basic blocks in the compiled function in order to reduce number of taken branches and improve code locality.
> * `-finline-functions-called-once`: Hopefully self-explanatory.

> **Note:** Some `-O2` optimizations
>
> * `-falign-functions`: Align the start of functions to the next power-of-two greater than or equal to n, skipping up to m-1 bytes. This ensures that at least the first m bytes of the function can be fetched by the CPU without crossing an n-byte alignment boundary. 
> * `-finline-functions`: Consider all functions for inlining, even if they are not declared inline. The compiler heuristically decides which functions are worth integrating in this way.
> * `-foptimize-strlen`: Optimize various standard C string functions (e.g. `strlen`, `strchr` or `strcpy`) ... into faster alternatives.
> * `-foptimize-crc`: Detect loops calculating CRC (performing polynomial long division) and replace them with a faster implementation.
>

> **Note:** Some `-O3` optimizations
>
> * `-floop-interchange`: Perform loop interchange outside of graphite. This flag can improve cache performance on loop nest and allow further loop optimizations, like vectorization, to take place.
> * `-floop-unroll-and-jam`: Apply unroll and jam transformations on feasible loops. In a loop nest this unrolls the outer loop by some factor and fuses the resulting multiple inner loops. Our version of unrolling ([read more](https://dl.acm.org/doi/10.1145/3721145.3725778)).

There is a lovely debugging option called `-Og` that you should use where possible. From the docs:

* `-Og`: Optimize while keeping in mind debugging experience. `-Og` should be the optimization level of choice for the standard edit-compile-debug cycle, offering a reasonable blend of optimization, fast compilation and debugging experience especially for code with a high abstraction penalty. ... `-Og` enables all `-O1` optimization flags except for those known to greatly interfere with debugging.

### Premature Optimization

The optimizations discussed in this section are useful but do not always lead to good code.

The Turing award winner [Don Knuth](https://en.wikipedia.org/wiki/Donald_Knuth) has a great quote on the pitfalls (and benefits!) of efficient, good programming:[^knuth]

[^knuth]: Donald E. Knuth. 1974. Structured Programming with go to Statements. ACM Comput. Surv. 6, 4 (Dec. 1974), 261–301. https://doi.org/10.1145/356635.356640

> The conventional wisdom shared by many of today's software engineers calls for ignoring efficiency in the small; but I believe this is simply an overreaction to the abuses they see being practiced by penny-wise-and-pound-foolish programmers, who can't debug or maintain their "optimized" programs.
> ...
> 
> There is no doubt that the grail of efficiency leads to abuse. Programmers waste enormous amounts of time thinking about, or worrying about, the speed of noncritical parts of their programs, and these attempts at efficiency actually have a strong negative impact when debugging and maintenance are considered. We _should_ forget about small efficiencies, say, about 97% of the time: premature optimization is the root of all evil.
> 
> Yet we should not pass up our opportunities in that critical 3%. A good programmer will not be lulled into complacency by such reasoning, he will be wise to look at the critical code; but only _after_ that code has been identified.

We therefore encourage the following best practices:

* When debugging programs, compile with `-Og` so you can debug your code. With more optimizations, the mapping between high-level and assembly code gets more muddled, and stepping through code gets more esoteric.
* Leave loop unrolling and register declarations to the compiler.
* For `gcc`, use `-O2`. `-O3` often does too much.
*  The `inline` keyword is still useful. Function inlining requires knowing how frequently the function in question will be called.
* Memory accesses are by far one of the most valuable to optimize, so design your algorithms with a good understanding of cache accesses, and leverage cache blocking where needed.

## DGEMM: Matrix Multiplication

### Learning Outcomes

* Explain the DGEMM benchmark: row-major order matrix multiplication.
* Explain why C DGEMM runs faster than Python DGEMM.
* Understand that in practice, library implementations like NumPy DGEMM are plenty fast because they use the optimizations described in this chapter.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 32.2 - Flynn Taxonomy, SIMD Instructions: Matrix Multiplication" <https://www.youtube.com/embed/_z_0l6FmnbU>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 32.6 - Flynn Taxonomy, SIMD Instructions: Matrix Multiply Example" <https://www.youtube.com/embed/V-uBL49SFK0>

>

How might we begin evaluating performance? Remember from our discussion of the [iron law of processor performance](/courses/cs61c/learn/lec23#learning-outcomes-3) that in order to evaluate performance, we must determine a **program benchmark.** Over the next few lectures, we will evaluate different optimizations of a core benchmark to many engineering, data, and image processing tasks today: **matrix multiplication.**

![Machine-learning style matrix multiplication diagram showing sequential layers of a neural network from inputs to outputs where, at each layer, there are input weights and either matrix matrix or matrix vector multiplication.](/learn/cs61c/assets/parallel-performance-matmul-ml.webp)

*A machine learning application is shown. There are many matrix-matrix and matrix-vector multiplications, e.g., in each layer of a multi-layer neural network. Matrix multiplication is also core to tasks in other domains, e.g., image filtering and noise reduction.*

### Matrix Multiplication

Matrix multiplication is defined as $C = AB$ for matrices $A$, $B$, and $C$. If $\mathbb{R}$ is the set of all real numbers, the dimensions of these three matrices are: $A \in \mathbb{R}^{n \times d}, B \in \mathbb{R}^{d \times m}, C \in \mathbb{R}^{n \times m}$.

To compute each element of the resulting matrix $C$, we take the **dot product** of a row of $A$ and a column of $B$. The **dot product** of two vectors is the sum of the element-wise product of the two vectors. fig-matmul-00 shows how we can compute the zero-th row, zero-th column element of $C$, $C_{00}$, by multiplying element-wise the (zero-indexed) zero-th row of $A$ and zero-th column of $B$, then summing everything together.

![Visualization with three matrix rectangles, composed of smaller square representing individual elements. The first rectangle shows a wide matrix A with row 0 highlighted. The middle matrix shows a tall matrix B with the column 0 highlighted. The resulting right matrix is a square matrix with the 0,0 element highlighted, depicting how the dot product of row 0 of A and column 0 of B results in element 0,0 of C.](/learn/cs61c/assets/parallel-performance-matmul-00.webp)

*Compute $C_{00}$ by taking the dot product of row $0$ of $A$ and column $0$ of $B$.*

Similarly, to compute $C_{01}$, we can multiply element-wise the zero-th row of $A$ and first column of $B$, then sum everything together, as in fig-matmul-ij.

![General visualization of computing Cij in a result matrix by dot product of row i of matrix A with column j of matrix B. The visual again shows three rectangles with highlighted row, column, and resulting element to depict the matrix multiplication.](/learn/cs61c/assets/parallel-performance-matmul-ij.webp)

*Compute $C_{ij}$ by taking the dot product of row $i$ of $A$ and column $j$ of $B$.*

```c
// basic matrix multiplication
void dgemm(int N, double **A, double **B, double **C) {
  for (int i = 0; i < N; i++) {
    for (int j = 0; j < N; j++) {
        // for row i, col j of C
        double sum = 0;
        for (int k = 0; k < size; k++) {
        sum += A[i][k] * B[k][j];
        }
        C[i][j] = sum;
    }
  }
}
```

The code above assumes that matrices are stored as two-dimensional arrays, but this will complicate our analysis of memory—particularly as it relates to spatial locality for caches and the memory hierarchy. We therefore describe the row-major order implementation below, which we will use as our benchmark task.

### The DGEMM Code Benchmark

The above matrix multiplication task is common called DGEMM, which stands for **D**ouble-precision **GE**neral **M**atrix **M**ultiply.

The following code represents matrices $A$, $B$, and $C$ as variables `A`, `B`, and `C`, respectively. Further assumptions:

* Heap allocated;
* **Square** with dimensions $n \times n$; and
* Have elements stored in a `double` array, in **row-major order**.

DGEMM: Double-precision General Matrix Multiplication

```c
matrix_d_t *dgemm(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols != B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
    
  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j++) {
      double sum = 0; 
      for (int k = 0; k < A->ncols; k++) {
        sum += A->data[i*A->ncols+k]*B->data[k*B->ncols+j];
      }
      C->data[i*C->ncols+j] = sum;
    } 
  }   
  return C;
} 

```

fig-dgemm shows the innermost loop of the [DGEMM code](#the-dgemm-code-benchmark) to compute $C_{ij}$, where $i = j = 0$.

![Three matrix diagram showing DGEMM nested-loop structure and index mapping over i, j, and k dimensions. Multiplication of row 0 in matrix A with column 0 of matrix B results in element 0,0 in matrix C.](/learn/cs61c/assets/parallel-performance-dgemm.webp)

*DGEMM for $8 \times 8$ square matrices A and B. $C_{00}$ is computed as the dot product of row `i = 0` of A and column `j = 0` of B.*

#### Matrix Dimensions

The P&H textbook assumes that all matrices are square, where `N` specifies both row and column dimensions. For those less familiar with matrix multiplication, reducing to this one value may make it hard to picture matrix multiplication, even if it makes our code simpler.

For the purposes of our course demo, we will assume DGEMM works on a struct that stores the row and column dimensions along with our matrix data. as shown [below](#matrix-dimensions). All matrices are **pointers** to **heap-allocated** structs; these are allocated and freed with `init_mat_d` and `free_mat_d`.

DGEMM Helpers

```c
typedef struct {
    int nrows; 
    int ncols;
  double* data;
} matrix_d_t;
            
matrix_d_t *init_mat_d(int nrows, int ncols);
matrix_d_t *load_mat_d(FILE* f);
void print_mat_d(matrix_d_t *mat);
void free_mat_d(matrix_d_t *mat);
```

| Matrix | C declaration | Rows | Columns |
| :-- | :-- | :-- | :-- |
| $A$ | `matrix_d_t *A;` | `A->nrows` or $n$ | `A->ncols` or $d$ |
| $B$ | `matrix_d_t *B;` | `B->nrows` or $d$ | `B->ncols` or $m$|
| $C$ | `matrix_d_t *C;` | `C->nrows` or $n$ | `C->ncols` or $m$|

Going forward, we will use this syntax, but all of our timing benchmarks and subsequent optimizations will assume that all matrices are square, i.e., $n = d = m$. We will further assume $n$ **powers of two** (or at minimum a multiple of 4). We will test:

* $512 \times 512$
* $1024 \times 1024$
* $2048 \times 2048$
* etc.

In practice, matrix dimensions are passed as parameters to avoid `struct`s and keep indirection to a minimum. We will probably revisit and rewrite this benchmark in future semesters to measure performance more clearly.

#### Row-major order

Assume that matrices $A$, $B$, and $C$ are stored as `A`, `B`, and `C`. In the code, these matrices are stored as arrays of `double` arrays. By convention, these arrays store matrix elements in **row-major order**.[^col-major]

[^col-major]: The **row-major order** convention is used in C and Python (e.g., NumPy), though **column-major order** conventions exist in other languages (e.g., FORTRAN). One reasoning is that in C, `A[i][j]` almost inevitably implies row-major order because it can be rewritten as `(A[i])[j]`, where `A[i]` is a row. Read more on [Wikipedia](https://en.wikipedia.org/wiki/Row-_and_column-major_order).

In fig-matmul-row-major, each element of `A[i]` is the $i$-th row of matrix $A$; furthermore, the zero-th element of the $i+1$-th row immediately follows the last element of the $i$-th row, as shown in fig-matmul-row-major.

![Matrix memory-layout illustration showing row-major storage order for A, B, and C matrices in memory. The top rectangle shows the wide Nx8 matrix with elements labeled 1 through 16. The bottom rectangle shows the Nx8 elements of the matrix laid out in contiguous space in memory where the matrix is stored.](/learn/cs61c/assets/parallel-performance-matmul-row-major.webp)

*Assume that all matrices are stored in **row-major order**.*

We revisit the inner loop of the [DGEMM benchmark code](#the-dgemm-code-benchmark). Flip between the two tabs to see how to compute $C_{ij}$, the element of $C$ in row `i` and column `j` if we assume all matrices are stored in row-major order.

**[Row-major]**

```c
double sum = 0; 
for (int k = 0; k < A->ncols; k++) {
  sum += A->data[i*A->ncols+k]*B->data[k*B->ncols+j];
}
C->data[i*C->ncols+j] = sum;
```

**[2-D]**

```c
double sum = 0;
for (int k = 0; k < size; k++) {
sum += A[i][k] * B[k][j];
}
C[i][j] = sum;
```

> **Note:** Show Explanation
>
> * Row `i`, column `k` of $A$: First find the address of the `i`-th row at `A->data + i*A->ncols`. Then, increment by `k` elements to get the address of the `k`-th element in this row.
> * Row `k`, Column `j` of $B$: First find the address of the `k`-th row at `B->data + k*B->ncols`. Then, increment by `j` elements to get the address of the `j`-th element in this row.
> * Row `i`, Column `j` of $C$: First find the address of the `i`-th row at `C->data + i*C->ncols`. Then, increment by `j` elements to get the address of the `j`-th element in this row.

## DGEMM: Performance Benchmark

### Learning Outcomes

* Explain why C DGEMM runs faster than Python DGEMM.
* Understand that in practice, library implementations like NumPy DGEMM are plenty fast because they use the optimizations described in this unit.
* Compare sequential optimizations on matrix multiplication: loop unrolling, the `register` keyword, and transposing matrices.
* Compare performance using different `gcc` optimization flags: `-O0`, `-O2`, `-O3`.

Review the DGEMM (Double GEneral Matrix Multiplication) algorithm in an [earlier section](#learning-outcomes-2).

> The official notes here embed content from another section (#card-dgemm); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/parallel-performance/>

### Demo Information

> **Tip:** DGEMM Benchmark
>
> For each of the optimizations described in this chapter, we evaluate performance on the same DGEMM benchmark on the same machine to measure the speedup due to specific performance improvements.
>
> * GCC: no optimization (flag `-O0`) unless otherwise stated
> * Matrix dimensions: 512 by 512 (the precise matrices may vary by program)
> * Timing library: `<time.h>` (except for OpenMP)
> * Machine: Course hive machines
>
> See lecture for example benchmark code. The benchmark will be hosted on the course notes in a future semester.
>
> 

<!-- TODO put benchmark here, not in Drive -->

>

**GCC Options**: For now, unless otherwise stated, all C benchmarks are compiled with **no optimization flags** turned on in `gcc` by passing in the option `O0`. 
We discuss `gcc` optimization flags in a [later section](#learning-outcomes-1).

```bash
gcc -g3 -std=c11 -Wall -O0 matmul.c run_matmul.c -o run_matmul
```

**Timing**: For non-threaded programs (no [OpenMP](/courses/cs61c/learn/lec32#learning-outcomes-2)[^openmp-timing]), we use the clock from the C standard library `<time.h>`. The `CLOCKS_PER_SEC` name[^time-h] is used to convert the value returned by the clock() function into seconds.

[^time-h]: See the [UNIX specification](https://pubs.opengroup.org/onlinepubs/7908799/xsh/time.h.html) of `<time.h>` for more information on `CLOCKS_PER_SEC` and `clock()`.

```c
#include <time.h>
int main() {
  ...

  clock_t start = clock();
  matrix_d_t* C = dgemm(A, B);
  clock_t end = clock();

  // execution time in seconds
  double delta_time = (double) (end - start)/CLOCKS_PER_SEC;
  ...
}
```

[^openmp-timing]: For timing multi-threaded programs, see a [later section](/courses/cs61c/learn/lec32#learning-outcomes-3).

**Machine**: The demos in **this section** run on the **shared** course hive machines.  Intel(R) Core(TM) [i7-8700T](https://www.intel.com/content/www/us/en/products/sku/129948/intel-core-i78700t-processor-12m-cache-up-to-4-00-ghz/specifications.html) Processor. 6 cores (2 threads per core) and cache size 12MiB.

For better or for worse, hive machines are shared. Our timing is measured from program start to program end, and we may be sharing the machine with other users. So the improvement from these times is certainly an upper bound :-)

> **Note:** Reported time
>
> We report the runtime of a single run of each program. For our intents and purposes we are just interested in the **order of magnitude** between optimizations.
>
> In practice, one should report (1) the average runtime over, say, 3-5 runs, and (2) the minimum runtime, or some metric of runtime spread. These metrics would better characterize the variance based on server load and matrix complexity.
>

For more accurate numbers, we recommend reading Leiserson et al. 2020.[^leiserson]

[^leiserson]: Charles E. Leiserson et al. "There’s plenty of room at the Top: What will drive computer performance after Moore’s law?" _Science_ Volume 368, Issue 6495 (2020). [DOI:10.1126/science.aam9744](https://doi.org/10.1126/science.aam9744) Code is on [GitHub](https://github.com/neboat/Moore/tree/v1.0.1) as described on [Zenodo](https://zenodo.org/records/3715525).

### DGEMM 1: `int` vs. `double`, FLOPs

The **double-precision** component of DGEMM is challenging because it requires many floating point operations. Integer multiplication and addition are faster than their floating-point analogs:

```bash
dgemm:  0.770195 seconds
igemm:  0.734030 seconds
```

> **Note:** Click to show "IGEMM" (Integer GEneral Matrix Multiplication)
>

```c
typedef struct {
  int nrows; 
  int ncols; 
  int* data;
} matrix_t;
        
matrix_t *init_mat(int nrows, int ncols);
matrix_t *load_mat(FILE* f);
void print_mat(matrix_t *mat);
void free_mat(matrix_t *mat);

matrix_t *igemm(matrix_t *mat_A, matrix_t *mat_B) {
  if (mat_A->ncols != mat_B->nrows) return NULL;
    matrix_t *mat_C = init_mat(mat_A->nrows, mat_B->ncols);
    
  for (int i = 0; i < mat_A->nrows; i++) {
    for (int j = 0; j < mat_B->ncols; j++) {
      int sum = 0; 
      for (int k = 0; k < mat_A->ncols; k++) {
        sum += mat_A->data[i*mat_A->ncols+k]*mat_B->data[k*mat_B->ncols+j];
      }
      mat_C->data[i*mat_C->ncols+j] = sum;
    } 
  } 
  return mat_C;
} 
```

>

To measure **instruction count**, we may find it useful to use a secondary metric that explicitly measures the execution time of the bottleneck operations.

**FLOPS** (Floating Point Operations per Second) counts the number of floating point operations (e.g., floating point adds, floating point multiplications, etc.) and scales by measured program execution time.

tab-flops shows the FLOPS (and megaflops, and gigaflops) of a standard Python or C implementation of DGEMM.

| N | Python (MFLOPS) | Python (GFLOPS) | C (GFLOPS) |
| :--- | :--- | :--- | :--- |
| 32 | 5.4 | 0.0054 | 1.30 |
| 160 | 5.5 | 0.0055 | 1.30 |
| 480 | 5.4 | 0.0054 | 1.32 |
| 960 | 5.3 | 0.0053 | 0.91 |

### DGEMM 2: C vs. Python

The analogous Python code to the the [C DGEMM benchmark](#the-dgemm-code-benchmark):

DGEMM: Python

```python
def matmul(A, B, N): 
    C = [0 for _ in A]
    for i in range(N):
        for j in range(N):
            for k in range(N):
                C[i*N + j] += A[i+k*N] * B[k+j*N]
```

Running and timing C vs. Python on a 512 $\times$ 512 matrix multiplication:

```bash
C:      0.770195 seconds
Python: 32.67397 seconds
```

Implementing DGEMM in C yields more than a 40x improvement than implementing DGEMM in Python! This performance comes from reducing the number of operations the program performs. From P&H 2.21:

> The reasons for the speedup are fundamentally using a compiler instead of an interpreter and because the type declarations of C allow the compiler to produce much more efficient code.

### DGEMM 3: C vs. Python NumPy

Should we move back to C for all our mathematical and scientific computations? In practice, no. Modern scientific computing libraries leverage many of the performance optimizations we will discuss in the next few sections. 

NumPy is a Python library designed specifically to add support for large, multi-dimensional arrays and matrices. Matrix multiplication in NumPy assumes that matrices `A` and `B` are `numpy.ndarray`s:

DGEMM: Python NumPy

```python

import numpy as np

...
A = np.array(A).reshape((N, N))
B = np.array(B).reshape((N, N))
C = A * B
```

Now with NumPy:

```bash
C:      0.770195 seconds
NumPy:  0.000964 seconds
```

That's right—using NumPy gives a nearly 800x improvement over our C benchmark! Instead of reinventing the wheel, for practical reasons in your future work, **we suggest just using scientific libraries like those offered by Python's NumPy**.

NumPy accelerates matrix multiplication by leveraging parallelism and cache blocking, discussed later in this unit.

### DGEMM 4: The `register` keyword

We update our [C dgemm benchmark from before](#the-dgemm-code-benchmark) to use registers for the innermost loop variable `k`, the pointer to elements in matrices `A` and `B`, and the `sum` value that will eventually be written to the corresponding element of matrix `C`.

**[DGEMM with Registers]**

```c

matrix_d_t *dgemm(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols != B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);

  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j++) {
      register double sum = 0;
      register double *ptr_A = (A->data) + (i*A->ncols);
      register double *ptr_B = (B->data) + j;
      register int k = 0;
      for(; k < C->ncols; ){
          sum += (*ptr_A) * (*ptr_B);
          ptr_A++;
          ptr_B += B->ncols;
          k++;
      }
      C->data[i*C->ncols+j] = sum;
    }
  }
  return C;
}
```

**[DGEMM (original)]**

> The official notes embed content from another section here (#code-dgemm); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/parallel-performance/>

> **Note:** Show Explanation
>
> Line 11 uses unconventional loop syntax and is closest to the following:
>

```
for(k = 0; k < C->ncols; ) {...}
```

>
> Note that the initial value of `sum` is already declared in Line 7; this can possibly reduce instruction count if we have a zero register (e.g., `x0`). Ultimately, the code is more readable if we specify Line 11 more normally and delegate additional optimizations to the compiler.
>

On a 512 $\times$ 512 matrix multiplication:

```bash
C          0.768672 seconds
registers: 0.277462 seconds
```

We get a 2.8x improvement by moving frequently accessed values to registers!

### DGEMM 5: Cache blocking with matrix transpose

In this section, we first transpose the $B$ matrix to store it in column-major order (as the variable `B_T`). We additionally include the `register` optimization from before.

**[Transpose + Registers]**

```c

matrix_d_t *dgemm(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  matrix_d_t *B_T = transpose_mat_d(B);
  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j++) {
      register double sum = 0;
      register double *ptr_A = A->data+(i*A->ncols);
      register double *ptr_B_T = B_T->data+(j*B_T->ncols);
      register int k = 0;
      for (; k < A->ncols;) {
        sum+=(*ptr_A) * (*ptr_B_T);
        ptr_A++;
        ptr_B_T++;
        k++;
      }
      C->data[i*C->ncols+j] = sum;
    }
  }
  free_mat_d(B_T);
  return C;
}
```

**[Registers]**

> Here the official notes embed content from another section (#code-dgemm-reg); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/parallel-performance/>

> **Note:** Show Explanation
>
> * Line 4 transposes `B` to produce `B_T`. `B_T` stores the elements of matrix $B$ in column-major order.
> * Line 9 accesses the `j`th column of $B$ (by pointing to the `j`th row of `B_T`)
> * Line 14 increments the pointer to the next element in the `j`th column of $B$ (by incrementing the `ptr_B_T` pointer).
>
> BTW: We use a straightforward transpose implementation. Nothing fancy.
>

```c
matrix_d_t *transpose_mat_d(matrix_d_t *mat) {
    // new data array is "transpose", ncols x nrows
    // data_ij = orig_data_ji
    matrix_d_t *transpose = init_mat_d(mat->ncols, mat->nrows);
    for (int i = 0; i < transpose->nrows; i++) {
        for (int j = 0; j < transpose->ncols; j++) {
            transpose->data[i*transpose->ncols+j] = mat->data[j*mat->ncols+i];
        }
    } 
    return transpose;
}
```

On a 512 $\times$ 512 matrix multiplication:

```bash
C          0.768672 seconds
registers: 0.277462 seconds
transpose: 0.204523 seconds
```

This performance speedup may be less than you expected. Understandably, the matrix transpose in Line 4 will add slow memory accesses, even though it speeds up accesses in the core triple for-loop of matrix multiplication. The transpose optimization should be faster for large matrices but slower for small matrices.[^numpy-transpose]

[^numpy-transpose]: In practice (if you look at the NumPy code), the transpose and a matrix are both used for matrix multiplication; it is natural to assume that the transpose is computed ahead of time and updated when needed. See the reference open-source code for NumPy at the end of the section if you are curious.

### DGEMM 6: GCC optimizations

We run [original DGEMM](#the-dgemm-code-benchmark), [`register` DGEMM](#dgemm-4-the-register-keyword), [transpose DGEMM](#dgemm-5-cache-blocking-with-matrix-transpose) with different `gcc` optimization flags and report the results in tab-dgemm-gcc.

*DGEMM/matrix multiplication runtime (in seconds) with different optimization flags.*

|  |  |  |  |  |
|---|---|---|---|---|
| Program | `-O0` | `-O1` | `-O2` | `-O3` |
| [DGEMM](#the-dgemm-code-benchmark) (original) | 0.768672 | 0.193948 | 0.197389 | 0.193935 |
| [DGEMM with registers](#dgemm-4-the-register-keyword) | 0.277462 | 0.191474 | 0.191921 | 0.126439 |
| [DGEMM transpose](#dgemm-5-cache-blocking-with-matrix-transpose) (and registers) | 0.204523 | 0.132441 | 0.132383 | 0.126460 |

Why doesn't loop unrolling produce (`-O3`) produce wildly faster code? In our current code, it is entirely possible that unrolling is limited because our outer loop is **too large** (the size of N). To enhance code for loop unrolling, we could introduce a fourth nested loop (that iterates for `UNROLL` iterations), then let `gcc` optimize that.[^dgemm-unroll]

[^dgemm-unroll]: We may implement DGEMM unrolling in a future version of this course. For now, we leave this implementation to those of you who are truly inspired. :-)

## Summary

### And in Conclusion$\dots$

### Textbook Readings

P&H 1.7, 1.8, 2.11, 4.10, 4.11, 5.10, 6.1-6.3, 6.5, 6.7

### Additional References

`dgemm` matrix multiplication references in P&H, 2nd edition:

* Section 1.10: 2-D Python code (no figure; embedded in text)
* Figure 2.43: Naive C code
* Figure 3.19: Intel intrinsics, AVX512 (the actual Figure 3.22)
* Figure 3.22: (does not exist but is referenced by several figures)
* Figure 4.78: (does not exist but is referenced by several figures)
* Figure 4.82: Loop Unrolling (the actual Figure 4.78)
* Figure 5.21: Cache Blocking
* Figure 5.48: Cache Blocking + Loop Unrolling
* Figure 6.31: OpenMP

If you’re curious about numpy:

* [xgemm in clBLAS](https://github.com/clMathLibraries/clBLAS/blob/cf9113982fdfc994297d372785ce76eb80911af2/src/library/blas/xgemm.cc#L606)
* [group__GEMM in clBLAS](http://clmathlibraries.github.io/clBLAS/group__GEMM.html#ga15b5b2ba7a28915e41f63342c108949%E2%80%A6)
* [pyclBLAS](
https://github.com/jroose/pyclblas/blob/a6267bd518d4a59536b896b87be674ebcf428b3a/src/pyclblas.py#L4477)
* [NumPy matmul](https://github.com/numpy/numpy/blob/240732d6993bba2ef673f1d1995c4b2b4bef1b2e/numpy/core/src/umath/matmul.c.src#L113-L191)

### Exercises

Check your knowledge!

#### Conceptual Review

#### Short Exercises