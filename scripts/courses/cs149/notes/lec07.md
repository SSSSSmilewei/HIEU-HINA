# 第 7 讲：GPU 架构与 CUDA 编程

> 本页是海纳协会依据 Stanford CS149（Kayvon Fatahalian、Kunle Olukotun）官方课表主题与 CMU 15-418 官方幻灯片自编的中英双语讲义整理稿。课程内容 © Stanford University 与 Carnegie Mellon University；整理稿仅供本校师生内部非商业学习交流使用，不得对外转载。

CPU 的目标是让**一个**线程尽快跑完（时延导向）；GPU 反其道而行：单线程慢点没关系，只要每条指令后面都排着海量线程，整体吞吐量就高（吞吐导向）。实现靠**多线程**：每个核心同时驻留几十个 warp，一个 warp 因访存停顿，硬件立刻切到下一个——用切换把几百周期的访存时延**藏**起来，而不是靠大缓存**缩短**。CUDA 是 NVIDIA 为这类机器设计的编程模型：把程序写成「对每个元素做同一件事」，组织与调度交给硬件。本讲讲清这套架构与编程模型，为第 8 讲的数据并行原语打地基。

## 吞吐导向 vs 时延导向

同样的晶体管预算，两种花法：CPU 把大头花在乱序执行、分支预测和大缓存上，为单线程时延服务；GPU 把大头花在 ALU 上，控制简单、缓存小，用几十倍的线程数把空转填满。

| 特征 | CPU（时延导向） | GPU（吞吐导向） |
| --- | --- | --- |
| 核心 | 少而强（几个到几十个） | 多而简（数千个小核心） |
| 单核控制 | 乱序执行、分支预测 | 顺序、锁步执行 |
| 缓存 | 大（几十 MB），为复用服务 | 小（每 SM 几十 KB 量级），为带宽聚合服务 |
| 应对访存时延 | 缩短：缓存 + 预取 | 隐藏：切换到别的 warp |
| 常驻线程数 | 每核 1–2 个 | 每核几十个 warp |

一句话总结：**CPU 用缓存缩短时延，GPU 用多线程隐藏时延**。GPU 赢的前提是程序提供足够多的并行工作把机器喂饱——线程不够，藏时延就成了空转。

## SIMT 与 warp

GPU 的调度单位是 **warp**：32 个线程捆在一条取指/译码流水上，各自有自己的寄存器组。执行方式叫 **SIMT**（single instruction, multiple threads，单指令多线程）：形式上每线程有独立程序计数器，硬件上按接近 SIMD 的方式锁步执行。一个 block 的线程按 32 个一组切分：

$$
\text{warp size} = 32, \qquad \text{warps per block} = \left\lceil \frac{\text{threads per block}}{32} \right\rceil
$$

**分支发散（warp divergence）**：warp 内 32 个线程在 `if/else` 各走各支时，硬件没法分头执行——只能把两支**串行**跑完，每支只激活走这支的线程，其余掩蔽。发散不出错，但代价是两支时间相加；把分支安排成「整个 warp 同走一支」是写 kernel 的基本功。

## CUDA 编程模型

CUDA 把线程组织成三级：**grid → block → thread**。kernel 是一份对所有线程广播的函数（SPMD 风格），每个线程用内建变量算出自己的全局索引，处理「自己的那份」元素：

```cuda
// SAXPY: y[i] = a * x[i] + y[i], one thread per element
__global__ void saxpy(int n, float a, const float *x, float *y) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n)
    y[i] = a * x[i] + y[i];
}
// launch: (N + 255) / 256 blocks of 256 threads each
saxpy<<<(N + 255) / 256, 256>>>(N, 2.0f, dx, dy);
```

block 内可以同步：`__syncthreads()` 是块内屏障，配合片上共享内存做块内协作（比如矩阵乘分块）。block 之间硬件**不**提供同步——没有全局屏障，不同 block 会在不同 SM、不同时刻执行。因此启动的 block 数通常远多于 SM 数（**超订**）：调度器把访存密集与计算密集的 warp 混排，把机器填满。

## 存储层次与合并访存

CUDA 程序员眼中的存储层次，从快到慢：

- **寄存器**：每线程私有，最快；每线程上限约 255 个，超出的部分「溢出」到本地内存，性能骤降。
- **共享内存**：每 block 私有的片上 SRAM（每 SM 几十 KB），低延迟高带宽，块内协作（分块、交换）的舞台。
- **L1/L2 缓存**：L1 每 SM 私有（常与共享内存共用同一块 SRAM），L2 全 GPU 共享。
- **HBM 显存**：主存，容量大、带宽 TB/s 量级，但一次访问几百个周期——一切「藏时延」的技巧都是冲它来的。

**合并访存（coalesced access）**：一个 warp 的 32 个线程访问 32 个**连续**地址（32 × 4 B = 128 B）时，硬件合并成一次（或极少数几次）显存事务；跨步、按 2 的幂跨步、随机散布会拆成最多 32 次独立事务，有效带宽掉一个数量级。CUDA 第一条性能军规：**相邻线程访问相邻地址**。

```cuda
__global__ void copyCoalesced(const float *in, float *out, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) out[i] = in[i];          // consecutive threads, consecutive
}                                      // addresses: one coalesced access

__global__ void copyStrided(const float *in, float *out, int n, int stride) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) out[i] = in[i * stride]; // each thread jumps: up to 32
}                                      // separate memory transactions
```

## 占用率

每个 SM 同时驻留的 warp 数有上限（如 48 或 64 个），受三个资源约束：寄存器总量、共享内存总量、block 槽位。**占用率（occupancy）**定义为：

$$
\text{occupancy} = \frac{\text{resident warps per SM}}{\text{maximum resident warps per SM}}
$$

占用率高，意味着访存停顿后可切换的 warp 池大，时延藏得住。常用手段：控制每线程寄存器数（防溢出）、少占共享内存、block 大小取 128–256 的常见值。但占用率不是越高越好：warp 内的指令级并行（ILP）也能藏时延，占用率高而 ILP 低的 kernel 照样喂不饱内存系统。它是重要仪表，不是终极目标。

## 本讲小结

- GPU 是吞吐导向处理器：简单核心 + 海量线程，靠切换藏时延，而不是靠缓存缩短时延。
- warp 是 32 线程的调度单位，SIMT 锁步执行；分支发散把两支串行化，时间相加。
- CUDA 三级组织 grid/block/thread；块内 `__syncthreads()` 同步，跨 block 无硬件同步，靠超订填满机器。
- 存储层次：寄存器 → 共享内存 → L1/L2 → HBM；相邻线程访问相邻地址才能合并访存。
- 占用率 = 驻留 warp / 最大 warp，是「藏时延的本钱」，但不是性能的充分条件。

第 8 讲把这些 kernel 背后反复出现的模式提炼成 map、reduce、scan 等数据并行原语——它们是 Spark SQL 和 GPU 加速库共同的底座。
