> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Flynn's Taxonomy

### Learning Outcomes

* Explain what "parallelizing a program" means.
* Identify the four different categories of Flynn's Taxonomy: SISD, SIMD, MISD, and MIMD.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 32.3 - Flynn Taxonomy, SIMD Instructions: Flynn's Taxonomy"<https://www.youtube.com/embed/sbXviUwXRxA>

>

Can we be more efficient in writing sequential C code on a serial processor? We discussed some optimizations in an [earlier section](#sec-dgemm-sequential). We can write assembly code and do better with "micro" optimizations like loop unrolling—but in general, compilers are pretty good nowadays and it's not that easy to beat them. We can rewrite our programs to make better use of the memory hierarchy, like we explored with our cache blocking exercise earlier.

But how do we leverage **hardware** improvements? That is the topic of this section.

### Parallelism: Software vs. Hardware

Because of the abrupt shift in processor design towards parallelism, there are a LOT of closely related terms when it comes to parallelism. tab-hw-sw-parallelism is an adaptation of P&H 6.1 to clarify the terms used in software versus hardware. The biggest confusion is often between **concurrency** and **parallelism**.[^stackoverflow]

[^stackoverflow]: For more about concurrency and parallelism, see [StackOverflow](https://stackoverflow.com/questions/1050222/what-is-the-difference-between-concurrency-and-parallelism).

<style>
    .hwsw-table {
        width: 100%;
        border-collapse: collapse;
        text-align: center;
        font-family: sans-serif;
    }
    .hwsw-table th, .hwsw-table td {
        border: 1px solid #ddd;
        padding: 12px;
    }
    .hwsw-table thead tr, .hwsw-table .label-cell {
        background-color: #f2f2f2;
        font-weight: bold;
    }
</style>

<table class="hwsw-table">
    <thead>
        <tr>
            <th></th>
            <th colspan="2">Software</th>
        </tr>
        <tr>
            <th class="label-cell">Hardware</th>
            <th>Sequential</th>
            <th>Concurrent</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td class="label-cell"><b>Serial</b></td>
            <td>Basic matrix multiply running on single-core system</td>
            <td>Operating System running on single-core system</td>
        </tr>
        <tr>
            <td class="label-cell"><b>Parallel</b></td>
            <td>Basic matrix multiply running on modern laptop</td>
            <td>Operating System running on modern laptop</td>
        </tr>
    </tbody>
</table>

Notes:

* Software is inherently sequential or concurrent.
* Hardware is serial or parallel.
* Concurrent software can run on serial and parallel hardware; similarly, sequential software can run on serial and parallel hardware.
* **"Parallelizing" a program** colloquially means figuring out how to write a software program to run efficiently on parallel hardware. This can involve making naturally sequential software have high performance on parallel hardware, or to make concurrent processors have high performance on multicore systems as the number of cores (processors) increases.

The last of these points is the most important.

### Flynn's Taxonomy

Now let's shift towards classifying serial and parallel **hardware** using **Flynn's Taxonomy**.[^flynn] There are four entries in tab-flynn-taxonomy that classify different levels of parallelism based on **data streams** and **instruction streams**.

[^flynn]: Professor Michael J. Flynn was Professor Emeritus at Stanford University. In 1962, he proposed a taxonomy of computer architectures. Flynn's taxonomy is still used today to describe modern processors. [Wikipedia](https://en.wikipedia.org/wiki/Flynn%27s_taxonomy)

<style>
    .flynn-table {
        width: 100%;
        border-collapse: collapse;
        text-align: center;
        font-family: sans-serif;
    }
    .flynn-table th, .flynn-table td {
        border: 1px solid #ddd;
        padding: 12px;
    }
    .flynn-table thead tr, .flynn-table .label-cell {
        background-color: #f2f2f2;
        font-weight: bold;
    }
</style>

<table class="flynn-table">
    <thead>
        <tr>
            <th></th>
            <th colspan="2">Data Streams</th>
        </tr>
        <tr>
            <th class="label-cell">Instruction Streams</th>
            <th>Single</th>
            <th>Multiple</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td class="label-cell"><b>Single</b></td>
            <td>SISD</td>
            <td>SIMD</td>
        </tr>
        <tr>
            <td class="label-cell"><b>Multiple</b></td>
            <td>MISD</td>
            <td>MIMD</td>
        </tr>
    </tbody>
</table>

* [SISD](#fig-sisd) (**Single Instruction, Single Data**, pronounced "SIS-dee"): A serial computer that exploits no parallelism in either the instruction or data streams.
* [SIMD](#fig-simd) (**Single Instruction, Multiple Data**, pronounced "SIM-dee"): Computer that applies a single instruction stream to multiple data streams for operations that may be naturally parallelized. 
* [MISD](#fig-misd) (**Multiple Instruction, Single Data**, pronounced "MIZ-dee"): Exploits multiple instruction streams against a single data stream for data operations that can be naturally parallelized.
* [MIMD](#fig-mimd) (**Multiple Instruction, Multiple Data**, pronounced "MIM-dee"): Multiple autonomous processors simultaneously executing different instructions on different data.

Toggle the tabs below to discover examples of each type of architecture.

<!-- start grid -->

**[SISD]**

![Flynn taxonomy SISD diagram with a data pool on the left and an instruction pool on the top that both feed into a processor unit box in the center.](https://notes.cs61c.org/content/parallel-dlp/images/sisd.png)

*SISD: Single Instruction/Single Data Stream*

**[SISD Uses]**

A sequential processor steps through the instruction pool, matches it with the data in memory, and processes each instruction-data pair one at a time.

* Our RISC-V processor (single-cycle or five-stage pipeline)
* (out of scope) Superscalar processors because the programming model is sequential

**[SIMD]**

![Flynn taxonomy SIMD diagram a data pool on the left that feeds into four parallel processor unit boxes in the center. A single instruction pool at the top similarly feeds into the four parallel processor units.](https://notes.cs61c.org/content/parallel-dlp/images/simd.png)

*SIMD: Single Instruction/Multiple Data Stream*

**[SIMD Uses]**

Issue one instruction (e.g., "add") that operates on multiple data pairs at the same time. Useful for neural nets, imaging, and scientific applications.

* Intel SIMD instruction extensions (see later section on [Intel intrinsics](#sec-intrinsics))
* NVIDIA Graphics Processing Unit (GPU)[^nvidia]

[^nvidia]: See [NVIDIA Graphics Cards](https://www.nvidia.com/en-us/geforce/graphics-cards/).

**[MISD]**

![Flynn taxonomy MISD diagram with a single stream data pool that feeds into one processor unit and then the other, and an instruction pool that feeds into both processor units in parallel.](https://notes.cs61c.org/content/parallel-dlp/images/misd.png)

*MISD: Multiple Instruction/Single Data Stream*

**[MISD Uses]**

None nowadays.

* Historical significance, e.g., certain kinds of array processors
* Professor Nikolic: "It’s like whether you'd like your eggs scrambled or sunny side up and saying, 'both'."

**[MIMD]**

![Flynn taxonomy MIMD diagram with a data pool that feeds four streams of data through four parallel processor units and then another four parallel processor units, and an instruction pool that feeds the first set of processor units in parallel and the second set of four processor units in parallel with a second instruction stream.](https://notes.cs61c.org/content/parallel-dlp/images/mimd.png)

*MIMD: Multiple Instruction/Multiple Data Stream*

**[MIMD Uses]**

Anything system involving multiple processors operating concurrently.

* Multicore processors (e.g., modern laptops)
* Warehouse Scale Computers (e.g., datacenters)

<!-- end grid -->

(#sec-spmd)=

> **Note:** What is most common?
>
> SISD is what we have done up to now in CS 61C. However, in modern architectures, **SIMD and MIMD** are the most commonly encountered today—usually both in the same system.[^spmd]

[^spmd]: For what it's worth, most programs written today assume a SPMD (single program, multiple data) model. With SPMD, we write a single program that uses multiple degrees of parallelism across processors of a MIMD computer with some cross-processor coordination.

Over the next few lectures, we will explore these architectures and write programs that exploit the hardware parallelism available. Stay tuned!!!

## SIMD Architectures

### Learning Outcomes

* Explain how element-wise vector addition and element-wise vector multiplication are SIMD operations.
* Understand that SIMD ISAs are extensions of base integer/floating-point ISAs.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 32.4 - Flynn Taxonomy, SIMD Instructions: SIMD Architectures" <https://www.youtube.com/embed/pSkO2Fi9Q0o>

>

In this section we discuss **SIMD instructions** (Single-Instruction, Multiple Data), sometimes known as **vector instructions**. While we will not build a SIMD architecture, we will see how a programmer can use a SIMD architecture to improve performance.

### Data-Level Parallelism

SIMD architectures exploit **Data-Level Parallelism** (DLP) with simultaneous operation on multiple data streams. Instead of doing math on one number at a time, SIMD instructions instead do math on several numbers at a time, in a single clock cycle.

**SIMD Addition**: fig-simd-add compares SIMD addition to scalar addition. On the scalar side, we fetch one `add` instruction and apply it to one pair of operands, `A` and `B`. On the SIMD side, we do a **vector add**: we still fetch one `add` instruction, but now we perform vector addition, element by element, for both of the vectors `A` and `B`. For the eight-element **vectors** in fig-simd-add, vector addition therefore performs *one* addition ("single instruction") on *eight* pairs of operands ("multiple data") .

![Side-by-side comparison of SIMD versus scalar addition. Left: eight parallel lanes drawn as paired segments so one add instruction updates eight independent sums at once. Right: a single add operates on one A and one B operand producing one result. Labels and lane groupings make clear that SIMD amortizes decode and issue cost across many data elements while scalar issues one result per instruction.](https://notes.cs61c.org/content/parallel-dlp/images/simd-add.png)

*(left) SIMD addition; (right) Scalar addition.*

**SIMD multiplication**: A common vector operation is to multiply some coefficient vector `c` by some data vector `x`, element-wise. While this can be accomplished in scalar mode with loops (fig-simd-mul), vector multiplication would again load in one multiplication and apply it to multiple pairs of operands within vectors.

![Upper portion: short code snippets in Python, C, and Snap! illustrating vectorized multiply idioms. Lower portion: schematic with four side-by-side operand lanes feeding element-wise multiplies that merge into one four-wide result register block. The juxtaposition highlights that one vectorized multiply maps to multiple scalar products executed together.](https://notes.cs61c.org/content/parallel-dlp/images/simd-mul.png)

*(left) SIMD multiplication; (right) Scalar multiplication.*

> **Note:** SIMD performance improvement
>
> * Instead of fetching and decoding the same instruction multiple times, we fetch and decode the instruction just once.
> * Vector operations (e.g., element-wise addition, element-wise multiplication) are independent between different data streams. In fig-simd-mul, the outcome of multiplying one pair of operands will not impact the outcome of multiplying another pair of operands within the same vector.
> * Pipelining/concurrency in memory access due to spatial locality. We can load in one block of data from the memory hierarchy, operate on the block in parallel, and then store the block back to memory hierarchy all at once.
>

### SIMD Architecture History

Vector architectures and SIMD architectures[^vector-vs-simd] have existed for a long time. The first noted SIMD machine was the TX-2 at MIT Lincoln Lab in 1957. The TX-2 had the ability to run full 36-bit-wide data, split it into two 17-bit operands, or split it into four nine-bit operands.[^bits]

[^vector-vs-simd]: SIMD architectures and vector architectures are different, but the distinction is beyond the scope of this course. For those curious, most modern vector architectures support a "reduce-add" operation, which sums the elements of a vector together to a scalar result. SIMD architectures do not support such scalar result operations. From [Wikipedia](https://en.wikipedia.org/wiki/Vector_processor): "Pure (fixed-width, no predication) SIMD is often mistakenly claimed to be 'vector' (because SIMD processes data which happens to be vectors)."

[^bits]: Remember, standardized bytes/words wasn't around back then.

![Composite slide with a horizontal timeline of early SIMD-related systems (including MIT Lincoln Lab TX-2 milestones) beside a small table summarizing register widths or intrinsic register families coexisting with those systems. Timeline ticks and table headers are legible enough to convey chronological progression next to hardware capabilities.](https://notes.cs61c.org/content/parallel-dlp/images/simd-ext.png)

*First SIMD Extensions: MIT Lincoln Labs TX-2, 1957.*

![Black-and-white photograph of the TX-2 memory-bank hardware at MIT Lincoln Laboratory: rows of cabinet frames, wiring bundles, and indicator hardware typical of late-1950s machines. The image grounds the historical discussion of early partitioned arithmetic in real physical equipment.](https://notes.cs61c.org/content/parallel-dlp/images/simd-tx2.png)

*Memory Bank of the TX-2 Computer. MIT Lincoln Lab. [source](https://www.billbuxton.com/Lincoln.html)*

### Intel SIMD Architectures

SIMD architectures saw wide commercial use when they were introduced on Intel computers in the late 1990s.[^intel] At the time, more consumers were running more multimedia applications on PCs[^pc]. These audio and video applications necessitated media applications, which typically involves one-dimensional vectors or two-dimensional matrices.

As a result, SIMD architectures were implemented that performed operations like those in fig-simd-ops. These operations would have two source operands in wide registers, apply the operation to these wide registers, then write the result to a destination wide register.

[^pc]: Personal Computers, not program counters.

[^intel]: See: Intel [Advanced Digtal Media Boost](https://intelmicrotech.blogspot.com/2009/11/intel-advanced-digital-media-boost.html) from 2009.

![Block diagram of a SIMD arithmetic instruction with four parallel lanes. Two source SIMD registers are labeled X3 through X0 and Y3 through Y0; each lane feeds a dedicated operator bubble (add, multiply, or other OP) drawn beneath the sources. A destination SIMD register on the right collects lane outputs X3 OP Y3 through X0 OP Y0, emphasizing identical opcode semantics across lanes.](https://notes.cs61c.org/content/parallel-dlp/images/simd-ops.png)

*SIMD operands: two source SIMD register operands, one destination SIMD register. If the source registers pack four values of equal width, then the destination register similarly packs four values of the same width.*

#### Intel SIMD ISAs

Intel SIMD instruction set architectures (ISAs) are **extensions** to the base Intel x86/x87 architecture. The naming of Intel SIMD extensions has changed with functionality. Every few years, there are new instructions, wider registers, and more parallelism.

fig-intel-evolution shows different Intel SIMD ISAs over time.

* MMX (Multimedia Extension) was the first SIMD extension on 64-bit registers in Intel's Pentium 2 Processor (1997).
* SSE (Streaming SIMD Extension) uses 128-bit registers and first appeared in Pentium 3 and 4 (1999-2000).
* AVX (Advanced Vector Extension) uses 256-bit registers and first appeared in 2011.
* AVX-512 uses 512-bit registers and is found in the most recent Intel processors.

![Horizontal timeline of Intel SIMD ISA generations from MMX (1997, 64-bit multimedia registers) through SSE family (128-bit XMM), AVX and AVX2 (256-bit YMM), toward AVX-512 (512-bit ZMM) on recent cores. Tick marks or callouts note wider vectors and added instruction groups while emphasizing that newer CPUs retain decoding for older SIMD opcodes for backward compatibility.](https://notes.cs61c.org/content/parallel-dlp/images/intel-evolution.png)

*Intel x86 SIMD Evolution: SIMD extensions on top of x86 and x87 ([floating point](https://en.wikipedia.org/wiki/X87)).*

All Intel processors are backwards compatible, so even older SIMD extensions like MMX are still around with us. We will see how this complicates documentation for [Intel intrinsics](#sec-intrinsics).

## DGEMM: SIMD with Intel Intrinsics

### Learning Outcomes

* Compare SIMD-extended matrix multiplication with sequential programs.
* Compare performance using different `gcc` optimization flags: `-O0`, `-O2`, `-O3`.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 32.2 - Flynn Taxonomy, SIMD Instructions: Matrix Multiplication"<https://www.youtube.com/embed/_z_0l6FmnbU>

>

Before continuing, we recommend reviewing:

* [DGEMM benchmark](#sec-dgemm-benchmark)
* [Performance optimizations](#sec-dgemm-sisd) on a sequential program

> The official notes here embed content from another section (#fig-dgemm), which is not duplicated on this site; see the original course notes:<https://notes.cs61c.org/content/parallel-dlp/>

> **Tip:** DGEMM Benchmark with SIMD
>
> Updated benchmark:
>
> * GCC: no optimization (flag `-O0`) unless otherwise stated
> * Matrix dimensions: 512 by 512 (the precise matrices may vary by program)
> * Timing library: `<time.h>` (except for OpenMP)
> * Machine: Course hive machines
> * Intel SIMD extension: AVX (256-bit-wide registers packing **four** double-precision floating point values)
>
> See lecture for example benchmark code. The benchmark will be hosted on the course notes in a future semester.

### DGEMM 7: Naive SIMD DGEMM

With the ability to perform SIMD multiplication, it is tempting to use our new 256-bit-wide registers to load in blocks of row A and blocks of column B for the element-wise multiplication necessary for dot products, as shown in fig-dgemm-simd-naive.

![Diagram of naive SIMD DGEMM using three matrix panels labeled A, B, and C. Row 0 of A and several columns of B are outlined or shaded to show which operands load into wide SIMD registers for one dot-product step; element C[0,0] is emphasized as the accumulator slot. The figure illustrates packing several independent multiplies from the same dot product into one SIMD instruction stream before summing into C.](https://notes.cs61c.org/content/parallel-dlp/images/dgemm-simd-naive.png)

*"Naive" SIMD DGEMM that leverages SIMD architecture registers to parallelize multiplications _within_ a single dot product. The outlined boxes indicate which values are loaded into the 256-bit-wide registers.[^block-assumption] [^block-assumption]: In fig-dgemm-simd-naive, we assume a cache that has 256-bit blocks. This carries over the cache assumption from our [cache blocking discussion](#sec-cache-blocking).*

This naive SIMD implementation does better than our naive DGEMM but worse than specifying narrow registers with the `register` keyword in C:

```bash
C               0.768672 seconds
registers:      0.277462 seconds
simd,naive:     0.416584 seconds
```

The non-compulsory cache miss persists in our naive SIMD implementation—we are still loading in multiple rows of B instead of columns of B.

### DGEMM 8: Transpose SIMD DGEMM

We next apply cache blocking by first transposing B, then leveraging our 256-bit-wide (four-double) registers for element-wise multiplication:

![Same three-matrix layout as the naive SIMD case but B is shown transposed so consecutive memory accesses align with SIMD loads. Row 0 of A and contiguous strips along the transposed B layout are highlighted to indicate 256-bit-wide register fills; C[0,0] remains the highlighted output cell. The diagram stresses that transposing B turns column walks into row-major-friendly blocks for the SIMD kernel.](https://notes.cs61c.org/content/parallel-dlp/images/dgemm-simd-transpose.png)

*"Transposed" SIMD DGEMM that uses a transposed B to load in columns of B to streamline memory accesses. The outlined boxes indicate which values are loaded into the 256-bit-wide registers.*

```bash
C               0.768672 seconds
registers:      0.277462 seconds
simd,naive:     0.416584 seconds
simd,transpose: 0.275622 seconds
```

This version is certainly speedier, but it does not prove huge benefits beyond our `register` keyword approach.

### DGEMM 9: Tiled SIMD DGEMM

Recall that cache blocking is any re-design of our algorithm to adjust memory accesses. [Earlier](#sec-cache-blocking-tiling), we discussed a submatrix tiling approach to matrix multiplication—where we compute multiple elements of C with the current set of rows of A and set of columns of B.

In fig-dgemm-simd-block, we assume that the product of a scalar with a vector can be computed as a vector operation, provided that the scalar is copied to each element in a vector of the same length.

![Tiled SIMD matrix-multiply illustration split into left and right regions. Left: a row of C with four adjacent elements accumulated in parallel, starting at C[i,j]. Right: cloud-shaped grouping where four elements from row k of B are scaled by the scalar A[i,k] and summed across k iterations; arrows or indices suggest the inner k loop. Together the panels show how a tile reuses A and B data while updating a short vector of C entries per step.](https://notes.cs61c.org/content/parallel-dlp/images/dgemm-simd-block.png)

*Compute four elements of C (starting with $C_{ij}$) by iteratively adding the result of scaling four elements of the $k$-th row of B (starting with $B_{kj}$) with $A_{ik}$.*

We can extend this idea to a tiled SIMD approach shown in fig-simd-dgemm-animate.

> 🎥 Official Lecture Video (YouTube): "Slides walking through tiled SIMD `dgemm` matrix multiplication, as discussed in this section." <https://docs.google.com/presentation/d/e/2PACX-1vQmMcdwMl4VdgEpOtv6WFcddT58fZmS6APz_ZPHzDX4LasA6KPpDdgOZGdtShY4J4cdS3htIpi4wSZz/pubembed?start=false&loop=false>

*SIMD `dgemm` tiled matrix multiplication. The outlined boxes indicate which values are loaded into the 256-bit-wide registers. Use the menu bar to trace through the animation or access the [original Google Slides](https://docs.google.com/presentation/d/1luqaX7cXBd158mvN9ZJDBcNa5O2MK4aWIZcrm1wsXeo/edit?usp=sharing).*

> **Note:** Show Explanation
>
> fig-simd-dgemm-animate shows an 8-by-8 matrix multiplication.
>
> 1. `i = 0`. Compute elements $C_{0j}$ for $j = 0, 1, 2, 3$; let this be $\vec{c}$. Let $\vec{b}$ be the corresponding part of the $k$-th row of $B$.
>
>     1a through 1h: Loop through $k = 0, ..., 7$. Compute the result of $A_{ik} \cdot \vec{b}$ and add to the four elements of $\vec{c}$.
> 1. `i = 0`, still. Next, compute elements $C_{0j}$ for $j = 4, 5, 6, 7$; let this be $\vec{c}$. Let $\vec{b}$ be the corresponding part of the $k$-th row of $B$. Again, loop through the index $k$ to add the resulting scalar-by-vector to the elements of $\vec{c}$.
> 1. `i = 1`. Compute elements $C_{1j}$ for $j = 0, 1, 2, 3$.
> 1. `i = 1`. Compute elements $C_{1j}$ for $j = 4, 5, 6, 7$.

The "tiled" cache blocking SIMD approach performs slightly worse than the transposed SIMD approach.

```bash
C               0.768672 seconds
registers:      0.277462 seconds
simd,naive:     0.416584 seconds
simd,transpose: 0.275622 seconds
simd,tiled:     0.356344 seconds
```

### DGEMM 10: GCC Optimization

Finally, let's compile using different `gcc` optimization flags. In tab-dgemm-gcc-simd, we can see that even with mild `gcc` optimizations like `-O1`, SIMD vastly outperforms any SISD approach.

*DGEMM SIMD runtime (in seconds) with different optimization flags.*

|  |  |  |  |  |
|---|---|---|---|---|
| Program | `-O0` | `-O1` | `-O2` | `-O3` |
| [DGEMM](#code-dgemm) (original) | 0.768672 | 0.197168 | 0.197538 | 0.193889 |
| [DGEMM with registers](#code-dgemm-reg) | 0.277462 | 0.191474 | 0.191921 | 0.126439 |
| [DGEMM, naive SIMD](#code-dgemm-simd-naive) | 0.416584 | 0.048405 | 0.049970 | 0.049045 |
| [DGEMM transpose SIMD](#code-dgemm-simd-transpose) | 0.275622 | 0.031824 | 0.032188 | 0.031978 |
| [DGEMM tile SIMD](#code-dgemm-simd-tile) | 0.356344 | 0.033386 | 0.035177 | 0.037030 |

Generally speaking, most of the speedup comes not from doing multiple math operations at a time, but instead from doing a **large memory load/store** at a time.

### DGEMM SIMD Code

The three algorithms discussed in this section leverage Intel SIMD extensions. You will see in the code below that the SIMD instructions are written in C as [Intel Intrinsics](#sec-intrinsics). More next!

**[DGEMM, SIMD naive]**

```c

matrix_d_t *dgemm_simd(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL; 
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j+=4) { // 4 doubles at a time
            avx256_t v_C = avx_load(C->data + i*C->ncols +j);
            for (int k = 0; k < A->ncols; k++) {
                avx256_t s_A = avx_set_num(A->data[(i*A->ncols)+k]);
                avx256_t v_B = avx_load(B->data+k*B->ncols+j);
                // C_ij += a_ik * B_jk (for j = 0...3)
                v_C = avx_mul_add(s_A, v_B, v_C);
            }
            avx_store(C->data+i*C->ncols+j, v_C);
    }
  }
  return C;
}
```

**[DGEMM, SIMD Transpose]**

```c

matrix_d_t *dgemm_simd_transpose(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  matrix_d_t *B_T = transpose_mat_d(B);
  for (int i = 0; i < A->nrows; i++) {
    for (int j = 0; j < B->ncols; j++) {
      double *ptr_A = A->data+(i*A->ncols);
      double *ptr_B_T = B_T->data+(j*B_T->ncols);
      int k = 0;
  
            // 4 doubles at a time
            avx256_t v_C = avx_set_num(0);
            for (; k < A->ncols/4*4; k+= 4) {
                avx256_t v_A = avx_load(ptr_A+k);
                avx256_t v_B = avx_load(ptr_B_T+k);
                v_C = avx_mul_add(v_A, v_B, v_C);
            }
  
      double mem[4] __attribute__ ((aligned (64)));
            avx_store(mem, v_C);
            double sum = mem[0] + mem[1] + mem[2] + mem[3];

            // tail case
            for(; k < A->ncols; k++) {
                sum += ptr_A[k]*ptr_B_T[k];
            }
            C->data[i*C->ncols+j] = sum;
    }
  }
  free_mat_d(B_T);
  return C;
}
```

**[DGEMM, SIMD Tiled]**

```c

static inline void matmul_simd_tile(int si, int sj, int sk,
                 matrix_d_t *A, matrix_d_t *B, matrix_d_t *C) {
    for (int i = si; i < si + BLOCKSIZE; i++) {
        for (int j = sj; j < sj + BLOCKSIZE; j+=4) { // 4 doubles at a time
            avx256_t v_C = avx_load(C->data+i*C->ncols+j);

            for (int k = sk; k < sk + BLOCKSIZE; k++) {
                avx256_t s_A = avx_set_num(A->data[(i*A->ncols)+k]);
                avx256_t v_B = avx_load(B->data+k*B->ncols+j);
                v_C = avx_mul_add(s_A, v_B, v_C);
            }
            avx_store(C->data+i*C->ncols+j, v_C);
        }
    }
}
matrix_d_t *dgemm_simd_block(matrix_d_t *A, matrix_d_t *B) {
  if (A->ncols!=B->nrows) return NULL;
  matrix_d_t *C = init_mat_d(A->nrows, B->ncols);
  for (int si = 0; si < A->nrows; si += BLOCKSIZE) {
    for (int sj = 0; sj < B->ncols; sj += BLOCKSIZE) {
            for (int sk = 0; sk < A->ncols; sk+= BLOCKSIZE) {
                matmul_simd_tile(si, sj, sk, A, B, C);
            }
    }
  }
  return C;
}
```

**[DGEMM (original)]**

> Here the official notes embed content from another section (#code-dgemm); it is not duplicated on this site—see the original course notes: <https://notes.cs61c.org/content/parallel-dlp/>

**[AVX intrinsics]**

```c

typedef __m256d avx256_t;

// Loads 8 doubles at memory address A into a avx256_t
static inline avx256_t avx_load(double *A) {
  return _mm256_load_pd(A);
}

// Stores the avx256_t at SRC to DST. Each avx256_t element gets stored in a 
// different index of the array passed into DST.
static inline void avx_store(double *dst, avx256_t src) {
  _mm256_store_pd(dst, src);
}

// Creates a avx256_t where every element is equal to num
static inline avx256_t avx_set_num(double num) {
  return _mm256_set1_pd(num);
}

// A * B + C
static inline avx256_t avx_mul_add(avx256_t A, avx256_t B, avx256_t C) {
  return _mm256_fmadd_pd(A, B, C);
}
```

<!-- 

:::{figure} images/simd-col-major.png
:label: fig-simd-col-major
:width: 100%
:alt: "On the left: cloud symbol encompassing a 4-element column vector times a single element. On the right, two column vectors multiplied together, the first identical to the original column vector, and the second is a new 4-element column vector set with four copies of the original single element. A right-pointing arrow connects the two sides and is labeled vec_setnum."

SIMD Scalar `dgemm` Matrix Multiplication - result stored in column major order.
:::

:::{table} SIMD Pseudo Functions and their Descriptions
:label: tab-simd-funcs

| SIMD Pseudo Functions | Description |
| :--- | :--- |
| `vector vec_load(double *A);` | Loads four doubles at memory address A into a vector. | 
| `void vec_store(double *dst, vector src);` | Stores `src` to `dst`. |
| `vector vec_setnum(double num);` | Creates a vector where every element is equal to `num`. |
| `vector vec_add(vector A, vector B);` | Returns the result of adding A and B element-wise. |

::: -->

## Intel Intrinsics

### Learning Outcomes

* Understand how Intel Intrinsics exposes the Intel SIMD ISA(s) in the high-level C language.
* Write C code that leverages Intel Intrinsics.
* Given an Intel intrinsic, interpret register width and (if applicable) packed data type.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 32.5 - Flynn Taxonomy, SIMD Instructions: SIMD Array Processing" <https://www.youtube.com/embed/MHIrM4VFzBk>

>

We have discussed [earlier](#sec-simd-intel-isa) that Intel SIMD instruction set architectures (ISAs) are **extensions** to the base Intel x86/x87 architecture. ISAs specify **assembly instructions**. In this section, we discuss at a high-level the assembly instruction format, then focus more on how to call these assembly instructions from our high-level C program using **Intel Intrinsics**.

### Intel ISA, continued

SIMD instructions act as extensions to a base instruction set, with different systems supporting different SIMD instructions.

#### Intel SIMD Registers

The "wide" registers that Intel SIMD architectures use are separate from the general-purpose and floating-point registers used in x86/x87. For example, the SSE2 extension has 128-bit registers. As shown in fig-intel-simd-regs, these 128-bit-wide registers can be interpreted as values **packed** in different ways: two 64-bit words, four 32-bit words, and so on.

![Figure comparing how the same physical register bits can be interpreted under SSE versus AVX. Upper drawing: 128-bit XMM lanes illustrated as stacked rectangles enumerating packings such as four single-precision floats, two doubles, sixteen bytes, eight 16-bit words, four 32-bit doublewords, two 64-bit quadwords, or one 128-bit chunk. Lower drawing: 256-bit YMM lanes showing eight floats or four doubles packed side by side. Labels indicate bit width per lane so readers can map intrinsic types to register pictures.](https://notes.cs61c.org/content/parallel-dlp/images/intel-simd-regs.png)

*Intel SSE/AVX-128 128-bit-wide registers and AVX 256-bit-wide registers pack different numbers of data types. On Intel architectures, words are 16-bits, so single-precision floating point is a double-word (32bit) and double-precision floating point is a quadword (64-bit).*

As a side note, registers from legacy extensions operate on the lower bits of modern extensions, as shown in fig-intel-simd-regs-compatible.

![Compatibility diagram for AVX YMM versus legacy XMM registers. Foreground: three wide YMM register blocks (dots imply a larger physical register file) each spanning 256 bits. Background: faint half-width XMM overlays occupying only the low 128 bits of each YMM, showing that SSE instructions still target the lower lanes while AVX instructions may use the full width. Arrows or shading clarify alias relationships between XMM and YMM names.](https://notes.cs61c.org/content/parallel-dlp/images/intel-simd-regs-compatible.png)

*AVX 256-bit-wide YMM registers. Legacy SSE instructions (which use the XMM registers) can still be used to operate on the lower 128 bits of the YMM registers.*

#### Intel SIMD Assembly Instructions

Assembly instructions, e.g., in SSE, operate on SSE registers. Expand the below code for examples of SSE extension assembly instructions.

> **Note:** SSE: Adding single-precision floating-point values
>
> Computation to be performed:
>

```c
// pseudocode
vec_res.x = v1.x + v2.x;
vec_res.y = v1.y + v2.y;
vec_res.z = v1.z + v2.z;
vec_res.w = v1.w + v2.w;
```

>
> SSE Instruction Sequence:
>

```bash
# v1.w | v1.z | v1.y | v1.x -> xmm0
movaps  address-of-v1, %xmm0 

# v1.w+v2.w | v1.z+v2.z | v1.y+v2.y | v1.x+v2.x -> xmm0
addps   address-of-v2, %xmm0  

movaps  %xmm0, address-of-vec_res
```

We will not discuss Intel assembly instructions too much in this course. Instead, because we leverage a compiler like `gcc` to translate C into assembly, we will directly write such instructions into our high-level C programs using **Intel intrinsics**.

#### Final comments

RISC-V doesn't have a standard vector library, so we're using x86's SIMD extension operators on the course hive machines.
In practice, this doesn't matter too much since arithmetic syntax works similarly to RISC-V.

Some notes:

* There's still only one PC, so we can't vectorize branch or jump instructions.
* Since we only have limited instructions available, we can't do different math operations to vector components.
* The biggest list of SIMD architectures comes from efficient loading and storing (though of course there are small efficiencies from performing arithmetic operations in parallel). However, with SIMD registers we can only easily load/store to/from memory **consecutive chunks** of memory.[^vector-vs-simd]
* Each instruction needs its own circuitry, so we're limited to the set of instructions that came with the CPU. Large registers require significant amounts of circuitry, so they are expensive to implement, and often have higher cycles/instruction than standard instructions.

[^vector-vs-simd]: Again, vector architectures are not SIMD architectures, even though SIMD architectures implement some vector operations. Again, one big difference is that SIMD operations are limited to consecutive memory access, whereas vector architecture operations are not.

### Intel Intrinsics

**Intel Intrinsics** are C functions and procedures that provide access to assembly language.
With intrinsics, we can program using assembly instructions indirectly. There is a one-to-one correspondence between a given Intel intrinsic and an Intel SIMD extension assembly instruction (e.g., SSE, AVX).

#### Variable Declaration

C has typed variables (in contrast to assembly, which only has hardware registers that store bits). To use Intel intrinsics, we must declare registers as C variables of a specific Intel intrinsic variable type.

![Annotated register strip for a declared Intel intrinsic variable such as __m256d. One horizontal bar is partitioned into four equally wide slots labeled X3 down to X0 left-to-right, each representing one double-precision lane inside a 256-bit AVX register. Caption ties the drawing to the C intrinsic type that packs four doubles for vectorized arithmetic.](https://notes.cs61c.org/content/parallel-dlp/images/intrinsic-reg.png)

*In the Intel AVX family of extensions, registers are 256-bits wide. The corresponding Intel intrinsic `__m256d reg;` declaration indicates that `reg` is a 256-bit-wide AVX register that packs four double-precision floating point values.*

| Type | Intel Intrinsic Family | Description |
| :--- | :--- | :-- |
| `__m256` | AVX | 256 bit register for storing floats |
| `__m256d` | AVX |  256 bit register for storing doubles |
| `__m256i` | AVX |  256 bit register for storing 32-bit integers |
| `__m128`, `__m128d`, `__m128i` | SSE | 128 bit registers |

Once declared, we can use the Intel intrinsic name similarly to C variables. Importantly, the name is associated with available registers, so we can't just initialize, say, an array of `__mm256d`s.

#### Procedures

Once we have declared Intel intrinsic variables, we can call Intel intrinsics. While these look like functions and procedures, each and every function call maps directly to an assembly instruction for the SIMD hardware. 

| Intel Intrinsic | Assembly Instruction | Comments |
| :-- | :-- | :-- |
| `_mm_load_ps`	| `movaps` | Load/Store operation. Aligned, packed single-precision float |
| `_mm_store_ps` | `movaps` | Load/Store operation. Aligned, packed single-precision float |
| `_mm_add_pd` | `addpd` | add packed double |
| `_mm_mul_pd` | `mulpd` | multiply, packed double |

### Understanding Intel Intrinsics Format

Luckily, most intel intrinsic procedures and data types are formatted similarly. fig-intrinsics-format provides a guide.

![Pedagogical poster of Intel intrinsic naming conventions with three stacked panels. Top: generic template string _mm<width>_<operation>_<element type> with each underscore-delimited field explained. Middle: worked example _mm256_add_epi32 showing eight 32-bit signed integer lanes inside a 256-bit vector and how the mnemonic encodes width, add, and packed 32-bit integers. Bottom: load example targeting a 128-bit register with four 32-bit floats, including memory alignment hints implied by the intrinsic suffix.](https://notes.cs61c.org/content/parallel-dlp/images/intrinsics-format.png)

*Intel Instructions and Formats.*

> **Note:** Show Explanation
>
> In fig-intrinsics-format, we see that intrinsic signatures follow the form: `_mm<register_width>_<instruction>_<datatype>`.[^epi]
>
> [^epi]: The `p` in `epi32` and `ps` stands for "packed." The `e` in `epi32` likely stands for "extended" (e.g., from MMX to SSE), and the `s` in `si64` likely stands for "scalar." [Stack Overflow](https://stackoverflow.com/questions/70911872/what-are-the-names-and-meanings-of-the-intrinsic-vector-element-types-like-epi6)
>
> `__m256i _mm256_add_epi32 (__m256i a, __m256i b);` Two 256-bit-wide parameters packed with 32-bit integers, returns one 256-bit-wide result packed with 32-bit integers. From [Intel Intrinsics Guide](https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html#ig_expand=4760,4769,986,305,3107,4022,4016,6546,4648,218,476,92&techs=SSE_ALL,AVX_ALL&text=_mm256_add_epi32):
>
>   > Add packed 32-bit integers in a and b, and store the results in dst.
>
> `__m128 _mm_load_ps (float const* mem_addr);` Parameter is a pointer to a single-precision `float`. Returns a 128-bit-wide result packed with four `float`s. From [Intel Intrinsics Guide]: 
>
>   > Load 128-bits (composed of 4 packed single-precision (32-bit) floating-point elements) from memory into dst. mem_addr must be aligned on a 16-byte boundary or a general-protection exception may be generated.

> **Tip:** Read the Intel Intrinsics Documentation
>
> The best way to get familiar with Intel Intrinsics is to understand fig-intrinsics-format and keep the documentation handy: [Intel Intrinsics Guide](https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html)
>

### Example

> **Tip:** Quick Check
>
> What does the [below pseudocode](#code-simd-ex-pseudo) do? We have abstracted away the Intel Intrinsics for now so you can focus on the vector flow of the code.
>

```c

void simd_example_pseudo() {
    int arr[8] = {3, 1, 4, 1, 5, 9, 2, 6};
    // 1. 
    sse128_t sum_sse = sse_set_zero();
    // sum_sse: {0, 0, 0, 0}

    // 2. P
    sse128_t tmp = sse_load(arr);
    sum_sse = sse_add(sum_sse, tmp);
    // sum_sse: {3, 1, 4, 1}

    // 3. 
    tmp = sse_load(arr + 4);
    // tmp: {5, 9, 2, 6}
    sum_sse = sse_add(sum_sse, tmp);
    // sum_sse: {3 + 5, 1 + 9, 4 + 2, 1 + 6}
    // sum_sse: {8, 10, 6, 7}

    // 4. 
    int tmp_arr[4];
    sse_store(tmp_arr, sum_sse);
    int sum = tmp_arr[0] + tmp_arr[1] + tmp_arr[2] + tmp_arr[3];
    printf("sum: %d\n", sum);
}
```

> **Note:** Show Answer
>
> 1. Make 4-element subtotal array `sum_sse`.
> 1. Process array `arr` elements 0-3 by putting them into `sum_sse`.
> 1. Process array `arr` elements 4-7 by adding them to `sum_sse`.
> 1. Compute the sum of elements in `sum_sse`. Do this by storing the `sum_sse` packed values into a C `int` array `tmp_arr`, then summing the values of `tmp_arr` using regular C.

Let's rewrite this pseudocode with Intel Intrinsics, can you explain how the [below code](#code-simd-ex-sse) implements the vector pseudocode from earlier?

**[Intel Intrinsics]**

```c
int simd_example_sse() {
    int arr[8] = {3, 1, 4, 1, 5, 9, 2, 6};

    // 1.
    __m128i sum_sse = _mm_setzero_si128();
    // sum_sse: {0, 0, 0, 0}

    // 2.
    __m128i tmp = _mm_loadu_si128((__m128i *) arr);
    sum_sse = _mm_add_epi32(sum_sse, tmp);
    // sum_sse: {3, 1, 4, 1}

    // 3.
    tmp = _mm_loadu_si128((__m128i *) (arr + 4));
    sum_sse = _mm_add_epi32(sum_sse, tmp);
    // sum_sse: {3 + 5, 1 + 9, 4 + 2, 1 + 6}

    // 4.
    int tmp_arr[4];
    _mm_storeu_si128((__m128i *) tmp_arr, sum_sse);
    int sum = tmp_arr[0] + tmp_arr[1] + tmp_arr[2] + tmp_arr[3];

    printf("sum: %d\n", sum);
    return sum;
}
```

**[Vector pseudocode]**

> Here the official notes embed content from another section (#code-simd-ex-pseudo); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/parallel-dlp/>

> **Tip:** Quick Check
>
> Consider the `sum` variable in Line 21 of the [SSE code](#code-simd-ex-sse). Why can't we compute `sum` as the result of an Intel intrinsic procedure call?

> **Note:** Show Answer
> This is not a "single instruction, multiple-data" operation, because the data channels are not independent. Instead, summing up the elements of an array (a "cumulative sum") implies that subsequent additions depends on prior additions.

> **Tip:** Quick Check
>
> Consider the load and store instructions used in Lines 14 and 20 of the [SSE code](#code-simd-ex-sse):
>
> * `tmp = _mm_loadu_si128((__m128i *) (arr + 4));`
> * `_mm_storeu_si128((__m128i *) tmp_arr, sum_sse);`
>
> What does the `u` in `loadu` and `storeu` mean? Why does this matter for SIMD architectures?
>

> **Note:** Show Answer
>
> From the [Intel Intrinsics Guide](https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html#ig_expand=4760,4769,986,305,3107,4022,4016,6546,4648,218,476,92,4013,4106&techs=SSE_ALL,AVX_ALL&text=_mm_loadu_si128) for `_mm_loadu_si128`:
>
> > Load 128-bits of integer data from memory into dst. mem_addr does not need to be aligned on any particular boundary.
>
> Looking through the [Intel Intrinsics Guide](https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html#ig_expand=4760,4769,986,305,3107,4022,4016,6546,4648,218,476,92,4013,4106,4029,4029&techs=SSE_ALL,AVX_ALL&text=load_si128), we find the very similar function signature, `_mm_load_si128`:
>
> > Load 128-bits of integer data from memory into dst. mem_addr must be aligned on a 16-byte boundary or a general-protection exception may be generated.
>
> In other words, `_mm_loadu_si128` is more flexible and allows for loading in packed values that are not aligned on an (Intel word) boundary in memory. `_mm_loadu_si128` is slower than `_mm_load_si128`.

tab-simd-intel describes some more common operations. Note we use a `vector` pseudocode here; this is consistent with many final exam examples.

| SIMD Pseudocode | Intel Intrinsic (SSE or AVX) | Description |
| :--- | :--- | :--- |
| `vector vec_load(int32_t *A);` | `__m128i _mm_loadu_si128(__m128i *p)` | Loads four integers at memory address A into a vector. | 
| `void vec_store(int32_t *dst, vector src);` | `void _mm_storeu_si128(__m128i *p, __m128i a)` | Stores `src` to `dst`. |
| `vector vec_setnum(int32_t num);` | n/a | Creates a vector where every element is equal to `num`. |
| `vec_setnum(0);` | `__m128i _mm_setzero_si128()` | Creates a vector with all elements set to zero. |
| `vec_setnum(*p);` | `__m256d _mm256_broadcast_sd(double const *p)` | Creates a vector with all elements set to double (from memory). |
| `vector vec_add(vector A, vector B);` | `__m128i _mm_add_epi32(__m128i a, __m128i b)` | Returns the result of adding A and B element-wise. |

### Common mistakes with SIMD instructions

* Trying to directly access a 32-bit chunk of a SIMD register (such as through typecasting)
  * Need to do an explicit load/store, since registers are different from memory
* Trying to `_mm_load` or `_mm_store` with unaligned addresses
  * Use `loadu` or `storeu` if you must, or try to get your addresses aligned.
  * For `malloc`s, `aligned_alloc` (from C `<stdlib.h>`, C11 or later) gives you an aligned address.

<!-- * For local variables, you can set an attribute. -->

* Forgetting the "tail" case
  * If your data isn't an array whose length is a multiple of your SIMD register size (e.g., 4), you need to handle the last iterations of your dataset one-by-one instead of, e.g., 4 at a time.
* Using too many SIMD registers (or creating a large array of registers)
  * Ends up throttling your code because the compiler ends up trying load/store SIMD registers to the stack a bunch of times.

## Summary

### And in Conclusion$\dots$

### Textbook Readings

P&H 1.7, 1.8, 2.11, 4.10, 4.11, 5.10, 6.1-6.3, 6.5, 6.7

### Additional References

### Exercises

Check your knowledge!

#### Conceptual Review

#### Short Exercises