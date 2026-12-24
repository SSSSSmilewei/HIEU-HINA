# 讨论 11：并行 — 工作表（节选）

> 本页节选自 UC Berkeley CS61C（2026 年秋季）讨论 11 的官方材料，由 HINA Association 转录，供站内学习使用：包含官方答案的预检，以及官方工作表指南。完整的官方 PDF（工作表、预检和解答）已从本条目链接。© UC Berkeley CS61C 课程团队；仅供本校内部非商业学习使用。本页中文翻译为机器辅助翻译；如有任何出入，以英文原文为准。此处的代码片段、表格和内存示意图格式已简化——请以本条目链接的官方 PDF 为准。

## 预检 — 并行（官方）

**1.1** 对于需要给一个含 10000 个元素的数组中的每个元素加上一个常数值的任务，SIMD 会很适用。

<details><summary>官方答案</summary>

**正确。** SIMD 旨在利用数据级并行：让一条指令同时对多个数据元素执行多个相同的操作。由于每个加法操作相互独立，且元素数量非常大，这是 SIMD 的理想用例。

</details>

**1.2** SIMD 架构通过降低指令延迟来提高性能。

<details><summary>官方答案</summary>

**错误。** SIMD 通过提高吞吐量来提升性能，因为它允许我们并行地同时执行多个操作。它并不会降低每条指令的延迟。

</details>

**1.3** SIMD 非常适合控制流繁重的任务（即包含许多分支/if 语句的任务）。

<details><summary>官方答案</summary>

**错误。** 数据级并行在我们需要对大量数据重复执行相同操作时最能发挥优势。控制流语句会打断计算的连续流动，这使得包含这些语句的程序难以利用 SIMD。

</details>

**1.4** SIMD 向量指令会调用兼容 CPU 架构上可用的大型“向量”寄存器，以一次对多个值执行一个操作。2 衡量性能 为了衡量处理器的性能，我们使用性能铁律：Time = Instructions/Program ∗ Cycles/Instruction ∗ Time/Cycle 在讨论处理器性能时，经常使用以下术语：延迟：执行一条指令所需的时间。Time Instruction 吞吐量：单位时间内可以执行的指令数。#Instructions Unit Time 3 Flynn 分类法 我们可以使用一种称为 Flynn 分类法的系统对硬件架构进行分类。Flynn 分类法将架构分为四类：• SISD（单指令、单数据）：单条指令流作用于单个数据流（例如：RISC-V 数据通路）• SIMD（单指令、多数据）：单条指令流作用于多个数据流。（例如：Intel SIMD 指令扩展）• MISD（多指令、单数据）：多条指令流作用于单个数据流。在实践中很少使用，61C 不涉及。• MIMD（多指令、多数据）：多个自主处理器同时在不同数据上执行不同指令。（例如：多核）在本课程中，我们将主要关注 SISD 和 SIMD。4 数据级并行 SIMD 架构通过利用一种称为数据级并行的并行形式来提高性能。数据级并行的核心思想是向量化计算。在向量化计算中，一个操作会同时作用于多个元素（这些元素属于同一个向量）。SIMD 架构上的向量寄存器足够大，可以容纳多个值；当执行一条向量指令时，会对该向量中的每个值执行相同的操作。下面展示了一个例子。一些采用 x86 架构的机器可以使用 Intel Intrinsics（Intel 专有技术），它允许我们在 C 代码中使用这些更宽的“向量”寄存器来发挥 DLP 的能力。下面是可用 Intel intrinsic 指令的一小部分选择。它们都使用 128 位寄存器执行操作。类型 __m128i 用于这些寄存器保存 4 个 int、8 个 short 或 16 个 char 的情况；__m128d 用于 2 个双精度浮点数，__m128 用于 4 个单精度浮点数。在出现 epiXX 的地方，epi 代表 e;xtended p;acked i;nteger，XX 是整数中的位数。例如，epi32 表示我们将 128 位寄存器视为 4 个 32 位整数的向量。函数 描述
__m128i 128 位向量的数据类型。
创建一个包含四个有符号 32 位整数的向量，
__m128i _mm_set1_epi32(int i) 其中每个元素都等于 i。
加载内存地址
__m128i _mm_loadu_si128(__m128i *p) p 处的 4 个连续整数到 128 位向量中。
void _mm_storeu_si128(__m128i *p, __m128i a) 将向量 a 存储到内存地址 p
返回一个向量 = __m128i _mm_add_epi32(__m128i a, __m128i b) (𝑎0 + 𝑏0 , 𝑎1 + 𝑏1 , 𝑎2 + 𝑏2 , 𝑎3 + 𝑏3 )
返回一个向量 = __m128i _mm_mullo_epi32(__m128i a, __m128i b) (𝑎0 𝑏0 , 𝑎1 𝑏1 , 𝑎2 𝑏2 , 𝑎3 𝑏3 )。
函数 描述
对 a 和 b 中的 128 位执行按位与，__m128i _mm_and_si128(__m128i a, __m128i b) 并返回结果。
返回向量的第 𝑖 个元素将被 __m128i _mm_cmpeq_epi32(__m128i a, __m128i b) 设置为 0xFFFFFFFF，如果 a 和 b 的第 𝑖 个元素相等，否则将被设置为 0。

下面是一个向数组中每个元素加 1 的函数示例：
void add_one_naive(int32_t *a, size_t len) {
    for (int i = 0; i < len; i += 1) {
        a[i] = a[i] + 1;
    }
}
下面是使用 SIMD 向量指令重写的同一个函数：
void add_one_simd(int32_t *a, size_t len) {
    __m128i vector; //declare a 128-bit SIMD register
    // declare a SIMD register with four 1s
    __m128i vector_ones = _mm_set1_epi32(1);
    for (int i = 0; i < len / 4 * 4; i += 4) {
        // load memory segment (4 ints) into vector. Note that
        // the memory address must be typecast as __m128i * (vector pointer)
        vector = _mm_loadu_si128((__m128i *)(a+i));
        // compute vectorized addition
        vector = _mm_add_epi32(vector, vector_ones);
        // store data in the vector back to memory
        _mm_storeu_si128((__m128i *)(a + i), vector)
    }
    // Handle Tail Case (if len isn't divisible by 4)
    for (int i = len / 4 * 4; i < len; i += 4) {
        // a[i] = a[i] + 1;
    }
}
注意，向量化函数以 4 的倍数进行操作，并一直执行到循环条件 len / 4 * 4（提示：这在 C 中求值结果是什么？）。由于 128 位向量长度，我们只能以 4 个整数为单位进行操作，因此当输入数组不是 4 的倍数时，我们必须包含一个尾部处理分支。5 Amdahl 定律 Amdahl 定律可用于衡量通过并行化可获得的最大加速比：Speedup = frac (1 − fracoptimized ) + factor optimized improvement 例如，通过并行将程序中 25% 的性能提高 4 倍：Speedup = (1 − 0.75) + 0.25 = 0.25 + 0.0625 = 0.25 + 0.0625 = 0.3125 = 3.2 ……这意味着通过向程序引入并行，我们获得了 3.2x 的整体性能提升！6 预检查：线程级并行（T/F？）

<details><summary>官方答案</summary>

**正确。** 例如，我们可以将四个 32 位整数打包到一个 128 位寄存器中，并使用诸如 __m128i __mm_add_epi32(__m128i a, __m128i b) 这样的指令，一次性对这四个整数执行相同的算术运算。

</details>

**6.1** 多线程代码总是会比单线程代码性能更好。

<details><summary>官方答案</summary>

**错误。** 并非所有代码都适合并行化。具有许多依赖关系的代码可能需要很长的临界区，这可能比单线程代码更慢。此外，创建新线程需要时间，这会拖慢程序。

</details>

**6.2** 竞态条件发生在多个线程试图同时修改同一资源时。

<details><summary>官方答案</summary>

**正确。** 编写并行代码时，竞态条件可能会产生意外的副作用。下面给出一个例子：void race_condition(int n, int *a) { int result = 0; #pragma omp parallel for for (int i = 0; i < n; i += 1) { result += a[i]; } } 访问 a[i]、将 result + a[i] 相加，以及将结果存回 result，都是彼此独立的操作，线程可能在这些操作期间并发执行。这些问题可以用临界区解决！

</details>

**6.3** 每个线程都有自己的一组寄存器、程序计数器、堆和全局变量

<details><summary>官方答案</summary>

6.3 每个线程都有自己的一组寄存器、程序计数器、堆和全局变量 错误。每个线程都有自己的一组寄存器和程序计数器，但堆和全局变量由所有线程共享。

</details>

**6.4** 多线程程序仍然可以在单核处理器上执行 7 线程级并行 多线程通过利用一种称为线程级并行的并行形式来提高性能。线程级并行的核心思想是从单条执行流拆分为多条并发执行的执行流。多线程程序从一个主线程开始，当需要并行时，主线程会创建多个线程（见第 31 讲）。并行任务 I 并行任务 II 并行任务 III A A 主线程 B A B C B C D 在本课程中，我们使用 OpenMP 库来创建和管理线程。考虑下面的 hello world 示例程序，它让每个线程打印“hello world from thread #”：int main() { #pragma omp parallel { int thread_id = omp_get_thread_num(); printf("hello world from thread %d\n", thread_id); } } 该程序会创建一组并行线程。每个线程打印一条 hello world 消息以及它自己的线程编号。我们来逐项解读 pragma omp parallel 这一行：• pragma 告诉编译器，该行的其余部分是一条指令。• omp 声明该指令用于 OpenMP。• parallel 表示其后的语句块（花括号 ({/}) 内的部分）应由不同的线程并行执行。注意，每个线程都有自己的寄存器（包括栈指针）和程序计数器 (PC)。然而，堆中的内存和全局变量由所有线程共享。8 OpenMP OpenMP 提供了在 C 程序中使用多线程的简便接口。一些 OpenMP 指令示例：• parallel 指令表示每个线程都应运行一份代码块中的代码。如果代码块中有 for 循环，每个线程都会运行该 for 循环的所有迭代。#pragma omp parallel { ... } 注意：左花括号必须另起一行，否则会出现编译错误！• parallel for 指令会把 for 循环的迭代分配给多个线程。不同线程运行 for 循环的不同迭代。所有线程间的确切执行顺序以及每个线程执行的迭代次数都是不确定的，因为 OpenMP 库会为了性能对线程做负载均衡。下面两段代码是等价的。#pragma omp parallel for for (int i = 0; i < n; i++) { ... } #pragma omp parallel { #pragma omp for for (int i =0; i < n; i++) { ... } } • critical 指令只允许同一时刻有一个线程访问其后的一行代码或代码块。在修改线程间共享的资源时，它可用于防止竞态条件。// Assume arr has length n int fast_sum(int *arr, int n) { int result = 0; int result2 = 0; #pragma omp parallel for for (int i = 0; i < n; i++) { #pragma omp critical result += arr[i]; // limited to one thread access at once } return result; } • 给定应处于临界区的变量以及对该变量执行的操作，parallel for reduction(operation : var) 指令会为循环创建并优化临界区。下面给出一个例子。// Assume arr has length n int fast_sum(int *arr, int n) { int result = 0; #pragma omp parallel for reduction(+: result) for (int i = 0; i < n; i++) { result += arr[i]; } return result; } 此外，还有两个 OpenMP 函数可能对你有用：• int omp_get_thread_num() 返回正在执行这段代码的线程的编号 • int omp_get_num_threads() 返回正在执行这段代码的硬件线程总数 9 竞态条件 两个线程试图访问同一内存可能导致竞态条件。考虑下面的代码：void example(int n, int *a) { int result = 0; #pragma omp parallel for for (int i = 0; i < n; i += 1) { result += a[i]; } } 单个线程要计算 result += a[i] 这一行，需要：(a) 读取 a[i] 的值 (b) 计算 result + a[i] 的值 (c) 把新值存回 result 不同线程的指令经常交错执行。如果不定义临界区，这些线程可能在任意时刻执行步骤 (a)、(b)、(c)，result 的值就可能无法确定。为了解决这个问题，可以引入临界区，限制同一时刻只有一个线程执行 result += a[i]：void example(int n, int *a) { int result = 0; #pragma omp parallel for for (int i = 0; i < n; i += 1) { #pragma omp critical result += a[i]; } } 也可以用 reduction 指令来修复（见上文）！

<details><summary>官方答案</summary>

6.4 多线程程序仍然可以在单核处理器上执行 正确。单核处理器会在不同线程之间交错执行。7 线程级并行 多线程通过利用一种称为线程级并行的并行形式来提高性能。线程级并行的核心思想是从单条执行流拆分为多条并发执行的执行流。多线程程序会从主线程开始，当需要并行时会创建多个线程（见第 31 讲）。并行任务 I 并行任务 II 并行任务 III A A 主线程 B A B C B C D 在本课程中，我们使用 OpenMP 库来创建和管理线程。考虑示例 hello world 程序，它从每个线程打印“hello world from thread #”：int main() { #pragma omp parallel { int thread_id = omp_get_thread_num(); printf("hello world from thread %d\n", thread_id); } } 该程序将创建一个并行线程组。每个……（完整推理见官方解答 PDF）

</details>

## 完整练习表

完整练习表涵盖 Amdahl 定律、SIMD 向量化机会、OpenMP 正确性（竞争、归约）以及缓存一致性基础。

先在不展开答案的情况下完成预检查，然后使用本条目链接的官方 PDF（练习表 + 解答）完成练习表。本条目中的站内练习题会以交互方式重新测试相同的要点。