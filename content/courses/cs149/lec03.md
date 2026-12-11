# 第 3 讲：并行编程抽象（ISPC）

> 本页是海纳协会依据 Stanford CS149（Kayvon Fatahalian、Kunle Olukotun）官方课表主题与 CMU 15-418 官方幻灯片自编的中英双语讲义整理稿。课程内容 © Stanford University 与 Carnegie Mellon University；整理稿仅供本校师生内部非商业学习交流使用，不得对外转载。

好的性能来自两件事：把并行表达对，把并行映射到机器对。本讲先建立「编程抽象」的三个视角，再落到本课指定的教学语言 ISPC——它把「写一份程序、数据并行执行」抽象成 SPMD 模型，并且严格地把「程序说了什么」与「机器怎么执行」分成两层。

## 三种编程抽象视角

共享地址空间：所有线程读写同一个地址空间，通信就是普通的读写共享变量，同步靠锁等机制——多核 CPU 上最自然的模型，也是第 4–5 讲的主角。消息传递：每个进程有自己的私有地址空间，数据交换必须通过显式的 send/receive——分布式系统的标准模型，第 9 讲 Spark 的思想前身。数据并行：程序把「对整个数据集做同样操作」写成 map 一类的结构，不显式管理线程，由系统决定怎么分布执行——ISPC 与 GPU 计算都属于这一类。三个视角并不互斥：同一个应用的不同层可以用不同抽象。选择抽象的准则有两条：表达力（容易写出正确的并行程序）与可移植性（不绑死某台具体机器的实现）。

## ISPC 与 SPMD 模型

ISPC（Intel SPMD Program Compiler，Stanford 的开源项目）是 C 语言的一个扩展。写法核心是 SPMD（Single Program Multiple Data）：写一份函数体，启动时由编译器实例化出若干「程序实例」（program instance）并发执行，这一组实例合称一个 gang。实例数不是程序员写死的：编译器按目标机器的 SIMD 宽度决定（比如面向 8 宽 AVX2 就编出 8 个实例），代码里可以用内建的 `programCount` 与 `programIndex` 查询。从调用方看，ISPC 函数（用 `export` 导出）像普通 C 函数一样调用，且要等全部实例结束才返回——fork-join 语义，不会与调用方并行。下面用官方讲义的 sinx 例子（泰勒级数近似求 sin）：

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

要点在 `foreach`：它声明「N 个迭代彼此独立、可以任意分布」，编译器把迭代切给 gang 里的 8 个实例，再把这 8 个实例在时间上叠成一条 8 宽的 SIMD 循环。生成的机器码不是 8 个线程，而是一串同时算 8 个元素的向量指令。如果 `foreach` 体内出现条件分歧，SIMD 用掩码逐通道取舍——两侧都要算一遍再合并，分歧越重效率越低。

## foreach：迭代怎么分给实例

ISPC 的 `foreach` 默认把迭代空间连续分块给各实例：N=16、8 个实例时，每个实例负责 2 个连续元素（16/8=2）。另一种写法是手写交错分布：`for (int i = programIndex; i < N; i += programCount)`——语义等价，但把分布方式显式暴露在代码里，抽象层次更低、可移植性更差。这正反衬出 `foreach` 的价值：它只声明「做什么」（每个迭代恰好执行一次），不说「谁来做」，把分布的决定权留给编译器。

## 任务抽象与抽象/实现的分离

同一份 `foreach` 代码可以跑在不同的实现上：编译成 SIMD 指令在单核执行（默认路径），或者用 ISPC 的任务抽象——`launch[count]` 启动多个任务、每个任务本身是一个 gang，运行时把这些任务分布到多核，`sync` 等全部任务完成。于是「程序怎么并行」与「并行跑在哪里」被解耦了：程序员面向抽象写 `foreach`，编译器与运行时负责把抽象映射到 SIMD 通路或多核任务。这就是课程反复强调的「抽象与实现分离」（interchangeable implementations）——好的抽象让同一份代码在不同代、不同形态的机器上重新映射，而不必重写。判断一个抽象好不好，就看这种可交换性能撑多远。

## 小结

- 三种视角：共享地址空间（通信=读写共享变量）、消息传递（通信=显式收发）、数据并行（通信隐含在数据分布里）。
- ISPC/SPMD：gang 的宽度由编译器按目标机器决定；`foreach` 声明迭代独立；`launch`/`sync` 提供任务级的 fork-join。
- 抽象与实现分离：同一份代码既能编成 SIMD 单核版本，也能借任务系统铺到多核。
- 掩码有代价：控制流分歧会让 SIMD 两侧都算、效率减半——写数据并行代码要尽量避免发散。

下一讲放下「交给编译器」的路线，回到手写并行程序本身：分解、分配、编排、映射的四步流程，以及共享地址空间里的同步基础。
