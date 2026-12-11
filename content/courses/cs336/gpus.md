> 本页讲义由海纳协会依据 Stanford CS336 2026 春第 5 讲（GPUs, TPUs，Tatsu Hashimoto 主讲）的公开材料编写：讲座 © 斯坦福 CS336 课程组（cs336.stanford.edu，MIT 许可），中文整理为非官方译文，仅供本校师生内部非商业学习交流；视频分 P、官方可执行讲座见本条目链接。技术名词、公式与代码和官方材料一致，如有出入以官方原文为准。

## 第 5 讲：GPU 与 TPU——执行模型、带宽与算力

这一讲把训练循环拉回硬件：大语言模型的每一步训练，最终都是成千上万个线程束在几十 GB 显存和每秒几百 TFLOPS 的乘加单元之间搬运数据、完成计算。GPU 的执行模型与存储层级是后面三讲（内核、并行）的地基：为什么大矩阵乘喂得饱算力而逐元素操作喂不饱、为什么 FlashAttention 要绕开显存写内核、为什么并行的账要按通信量来算——全都落在「算力与带宽谁先饱和」这一杆秤上。

### 执行模型：从 SM 到 warp

一块 A100 由 108 个流式多处理器（SM）组成，每个 SM 相当于一台小型 SIMD 机器。你发射的内核（下一讲的正式主角）被切成成千上万个线程块调度到各 SM 上，块内部再按 32 个线程一组切成线程束（warp）。warp 才是 GPU 真正的调度单位：同一 warp 的 32 个线程锁步执行同一条指令（SIMT 模型），走不同分支的线程只能串行通过各自的路径（branch divergence）。每个 SM 最多同时驻留 2048 个线程（64 个 warp），远超 ALU 每拍能发射的 warp 数——GPU 靠几千个线程的并行度去掩盖每次显存访问几百拍的高延迟：这个 warp 在等数据，调度器就切到别的 warp 继续算。

访存效率同样以 warp 为单位结算。同一 warp 的 32 个线程若访问一段连续显存（比如矩阵的一行），硬件会把它们合并成少量宽事务（coalescing）；若各访各的零散地址，事务数成倍增加，实测带宽可以掉一个数量级。写内核时「相邻线程访问相邻地址」不是风格偏好，而是带宽利用率的先决条件。

### 存储层级：寄存器、共享内存与 HBM

离计算单元越近的存储越小也越快。A100 的层级由近及远：

| 存储层级 | 容量量级 | 带宽量级 |
| --- | --- | --- |
| 寄存器（每 SM 256 KB） | 每线程至多 255 个，全卡约 27 MB | 与流水线同拍，最快 |
| 共享内存 / L1（每 SM 192 KB） | 每块几十 KB，程序员显式管理 | 聚合约 20 TB/s 量级 |
| L2 缓存 | 全卡 40 MB | 约 5 TB/s |
| HBM2e 显存 | 40/80 GB | 1.555 TB/s（40 GB 版） |

关键的直觉是相邻两层差一个数量级、寄存器与 HBM 差三个数量级：数据每在 HBM 与运算单元之间往返一次，就比常驻共享内存慢上百倍。所以内核优化的第一反应是把要反复使用的数据一次性搬进共享内存（tiling），在近处算完再写回。下一讲 Triton 的 block 编程模型，本质就是把这套「搬运—计算—写回」写成代码。

### Roofline：算术强度决定你是谁

一个内核每秒能完成多少 FLOPs，被两道天花板压住：峰值算力 $P_{\max}$ 与显存带宽 $\mathrm{BW}$。定义算术强度为每搬运一字节显存完成的浮点运算数，可达性能是两者中较小的一个：

$$
\mathrm{AI} = \frac{\mathrm{FLOPs}}{\mathrm{bytes}}, \qquad
P_{\text{attainable}} = \min\!\left(P_{\max},\; \mathrm{BW} \times \mathrm{AI}\right)
$$

算术强度低于某个分界点时受带宽限制（时间花在搬数据上），高于它时受算力限制（乘加单元先饱和），分界点就是脊点。A100 的 bf16 稠密峰值 312 TFLOPS、HBM 带宽 1.555 TB/s，代入得：

$$
\mathrm{AI}^{*} = \frac{P_{\max}}{\mathrm{BW}} = \frac{312 \times 10^{12}\ \mathrm{FLOP/s}}{1.555 \times 10^{12}\ \mathrm{B/s}} \approx 200.6\ \mathrm{FLOP/B}
$$

拿两个极端对号入座。大 GEMM（如 $8192\times 8192\times 8192$）读进一次 A、B 矩阵就能反复使用，算术强度上千，是计算受限——优化方向是把张量核心喂饱；逐元素操作（bias 相加、激活函数）每读一个数只做一两次运算就要写回，算术强度约 0.25 FLOP/B，是带宽受限——算得再快也没用，时间全花在搬数据上。注意力里的行内 softmax 属于后者，这正是下一讲 FlashAttention 的靶子。

### 张量核心与 bf16、tf32

通用 CUDA 核心做 fp32 乘加只有 19.5 TFLOPS；张量核心（tensor core）是专为矩阵乘设计的乘累加单元：A100 上 bf16 与 fp16 输入都是 312 TFLOPS（稠密），tf32 是 156 TFLOPS。训练大模型的标准姿势是权重与激活用 bf16（8 位指数、8 位尾数，动态范围与 fp32 相同），精度损失对最终指标几乎无感，吞吐却比 fp32 高一个数量级；tf32 则是不改代码就能吃到张量核心的默认档位。注意官方讲座反复强调：以上都是**稠密**数字；2:4 结构化稀疏能再翻倍到 624 TFLOPS，那是营销口径，正常训练用不上。

### 算例：脊点、大 GEMM 与 MFU

把上面的量级写成程序跑一遍（用 A100 40 GB 的公开规格）：

```python
# A100 (40 GB, SXM): dense bf16 peak 312 TFLOPS, HBM bandwidth 1.555 TB/s
peak, bw = 312e12, 1.555e12
print(f"ridge point AI* = peak / bw = {peak / bw:.1f} FLOP/B")

# MFU 50%: the throughput a real training run actually achieves
print(f"achieved throughput = {312 * 0.5:.0f} TFLOPS")

# Big square GEMM (M = N = K = 8192, bf16): read A and B once, write C once
M = N = K = 8192
flops, bytes = 2 * M * N * K, (M*K + K*N + M*N) * 2
print(f"GEMM: {flops:.2e} FLOP over {bytes:.2e} B -> AI = {flops/bytes:.0f} FLOP/B")
print(f"GEMM time: compute-bound floor {flops/peak*1e3:.2f} ms vs memory floor {bytes/bw*1e3:.3f} ms")

# Elementwise ReLU over the same square matrix: read once, write once
n = M * N
print(f"ReLU: {n} FLOP over {4*n} B -> AI = {n/(4*n):.2f} FLOP/B")
```

衡量真实训练效率的指标是 MFU（模型算力利用率）：理论 FLOPs（前向 $2ND$、反向 $4ND$，合计 $6ND$）除以实际用时与峰值算力之积：

$$
\mathrm{MFU} = \frac{6ND}{t \cdot P_{\max}}
$$

实跑输出：脊点 200.6 FLOP/B；MFU 50% 对应 156 TFLOPS——练手题第 3 题就是 $312\times 0.5=156$。$8192^3$ 的 GEMM 共 $1.10\times 10^{12}$ FLOP、只搬 $4.03\times 10^{8}$ B，算术强度 2731 FLOP/B，计算下限 3.52 ms 远高于访存下限 0.26 ms，是标准的计算受限；同样的矩阵做逐元素 ReLU，算术强度 0.25 FLOP/B，比脊点低近三个数量级，纯带宽受限。大模型训练的典型 MFU 只有 30%–60%：差的那些就藏在内核发射开销、带宽受限算子与多卡通信里。

### TPU：脉动阵列的另一种答案

TPU 走的是另一条路线：用通用性换矩阵乘的极致吞吐。它的核心是脉动阵列（MXU）——数据像流水一样从一端泵入，在阵列里逐拍推进、与驻留的权重相乘累加；一份数据进阵列能参与多拍计算，对大 GEMM 的高算术强度天然友好。代价是控制流简单，对不规则算子（embedding 查表、动态形状）不如 GPU 灵活。对大模型训练这种绝大部分时间在跑 GEMM 的负载，TPU 与 GPU 是同一张 roofline 图的两种实现：本讲的算术强度、存储层级、带宽墙概念在 TPU 上原样成立。

### 常见坑

- **营销峰值与稠密峰值**：官方宣传页常写 A100「624 TFLOPS」，那是 2:4 结构化稀疏的口径，稠密 bf16 是 312 TFLOPS；核算 MFU、对比硬件一律用稠密数，否则利用率直接虚高一倍。
- **小算子不合并**：一次内核发射（kernel launch）有微秒级固定开销，几百个逐元素小算子串行发射，GPU 大部分时间在等指令而不是在算；能融合的算子要融合，下一讲的 fused kernel 正是干这个的。
- **测量时不锁频**：GPU 默认动态调频，跑基准前先用 `nvidia-smi -lgc` 锁住核心频率，否则热降频会把 10% 的真实差距放大成 30%。
- **对带宽受限算子抠计算**：逐元素、归一化这类算子的时间花在搬运而不在乘加，优化方向是少搬数据（融合、原地操作、低精度存储），不是让它算得更快。
- **访存不合并且不自知**：warp 内线程各访各的零散地址，合并访问失效，带宽利用率骤降；写内核先让相邻线程访问相邻地址，再用 profiler 核对实测带宽。

### 动手与自查

先回[本讲条目](/courses/cs336/learn/gpus)过三道练手题：判断大 GEMM 与逐元素操作各自受什么限制，以及 MFU 50% 时 A100 的实际吞吐是多少 TFLOPS。再到作业台打开[作业 2「Systems」](/workspace/cs336/a2-systems)，其中显存核算与并行策略两题把本模块的量级计算写成了可判题的程序；官方作业 2 的剖析（profiling）部分需要真 GPU 与 PyTorch，请配合官方仓库与云 GPU 完成。合上讲义你应该能脱口而出：脊点怎么算、为什么大 GEMM 计算受限、逐元素操作输在哪。
