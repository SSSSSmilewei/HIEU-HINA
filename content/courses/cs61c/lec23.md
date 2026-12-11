> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。

## 性能指标

### 学习目标

* 解释延迟与吞吐量之间的区别。
* 给出计算机体系结构中延迟和吞吐量度量的示例。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 21.1 讲 - 流水线 I：流水线》<https://www.youtube.com/embed/dTmErM78vD4>

>

> **注意**：复习流水线电路
>
> 我们在讨论流水线电路中的寄存器时简要提到了吞吐量和延迟，这部分内容在同步数字系统单元的[本节](#sec-pipelining-circuits)中有所涵盖。我们建议在继续之前复习该节。
>

在讨论[指令时序](#sec-instruction-timing)时，我们计算了单周期数据通路可能达到的最快时钟频率。根据[一些假设](#tab-timing-steps)，我们确定最短时钟周期 800 ps 由 load 指令的关键路径决定。这导致最大时钟频率为 1.25 GHz，意味着 CPU 每秒可以完成 1.25 billion 条指令。

考虑本课程的一大重要思想：**性能测量与改进**。我们能否提升处理器的性能？这个问题究竟是什么意思并不显而易见。可能的**性能度量**有很多：

* 单条指令的执行时间
* 单个作业的执行时间
* 在给定时间单位内执行的总指令数
* 每条指令的能耗
* 芯片整个生命周期内的成本

### 延迟、吞吐量与能效

本课程中我们考虑三种性能度量：

* **延迟**：计算机端到端完成某件事所需的时间：一条指令、一个程序/任务、一组任务等。
* **吞吐量**：计算机一旦开始运行后执行任务、指令等的效率。
* **能效**：每个任务消耗多少能量

根据分析单位（在计算机体系结构语境中，即我们试图优化的对象），这些度量的单位可能会有所不同。我们通过一个交通类比来讨论这种张力。

### 交通类比

考虑两辆车：一辆跑车和一辆公交车，其特性见 tab-transportation-params。

| 类别 | 跑车 | 公交车 |
| :--- | :--- | :--- |
| 载客量 | 2 people | 50 people |
| 行驶速度 | 200 mph | 50 mph |
| 燃油效率 | 5 mpg | 2 mpg |

要比较哪种交通工具表现“更好”，我们必须确定一个**基准任务**，例如以下任务：

> 在 50 英里的距离内运送 100 名乘客。[^round-trip]

[^round-trip]: 假设为 50 英里往返，或 50 英里单程，其中车辆在每次行程完成后立即瞬移返回。还假设乘客上下车、加油、交通等造成的延迟均可忽略。

接下来，让我们考虑这两种交通工具在 tab-transportation-measures 中若干不同性能指标下完成此任务的表现：

| 指标 | 跑车 | 公交车 |
| :--- | :--- | :--- |
| 每次行程时间 | 15 分钟 | 60 分钟 |
| 100 名乘客所需时间 | 750 分钟（50 次 2 人行程） | 120 分钟（2 次 50 人行程） |
| 每小时乘客数 | 每小时 8 名乘客 | 每小时 50 名乘客 |
| 每名乘客加仑数 | 5 加仑 | 0.5 加仑 |

跑车必须跑很多趟，尽管每次单独行程的时间很短。相比之下，公交车由于容量更大，能更快且以更少能量完成整体任务。虽然跑车每次行程的延迟表现更好，但公交车的吞吐量高得多，且每乘客能效也好得多。

让我们在 tab-performance-compare 中把这个类比转换回计算机世界。

| 交通类比 | 指标 | 在计算机中 |
| :--- | :--- | :--- |
| 每次行程时间 | **延迟** | 指令延迟 |
| 100 名乘客所需时间 | **延迟** | **程序执行时间**（例如更新显示所需时间） |
| 每小时乘客数 | **吞吐量** | **单位时间总任务数**（例如每小时处理的服务器请求数）或**指令吞吐量**（例如每秒指令数） |
| 每名乘客加仑数 | **能效** | **每任务能耗**（例如每次电池充电可观看多少部电影） |

### 本课程内容

在本单元中，我们用关于延迟和吞吐量的讨论来引出 RISC-V 五级流水线，它相比单周期情形提高了指令吞吐量。在描述该架构的细节之后，我们考虑如何修复[流水线冒险](#sec-pipeline-hazards)——即指令无法正确执行的情况。

接着我们用“处理器性能铁律”讨论延迟，它指出了在给定处理器上影响程序执行时间的高层组成部分，无论具体实现如何。

虽然这不是本课程的重点，但我们也必须提到现实行业中的指标，例如生命周期成本。跑车可能是 \$64,000，预期“寿命”为 8 年，而公交车可能是 \$400,000，预期寿命为 12 年。

## 流水线洗衣

### 学习成果

* 用洗衣作类比来理解流水线架构。
* 比较顺序架构和流水线架构的延迟与吞吐量。
* 理解流水线通过提高指令吞吐量来提升性能，而不是通过减少单条指令的执行时间。指令吞吐量是重要指标，因为真实程序会执行数十亿条指令。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 21.4 - Pipelining I: Introduction to Pipelining》<https://www.youtube.com/embed/y52uRSQGYms>

>

**流水线**的概念将提高我们的计算吞吐量。在进入 RISC-V 流水线之前，让我们先从一个现实生活中的洗衣例子开始。任何洗过大量衣服的人都已经直觉地使用了流水线。洗衣的四个步骤如图 fig-laundry-setup 所示：

![洗衣房布置示意图，将洗衣机、烘干机和折叠任务映射到流水线式阶段，其中每个阶段依次耗时 30 minutes。](https://notes.cs61c.org/content/pipeline/images/laundry-setup.png)

*洗衣类比。*

1. **洗衣机阶段**（30 minutes）。将一批脏衣物放入洗衣机。
1. **烘干机阶段**（30 minutes）。洗衣机完成后，将湿衣物放入烘干机。
1. **“折叠”阶段**（30 minutes）。烘干机完成后，将干衣物放在桌子上并折叠。
1. **“收纳”阶段**（30 minutes）。折叠完成后，将衣服放入抽屉。

假设我们的洗衣**基准测试任务**涉及自助洗衣店或共用洗衣房[^laundry-assumptions]中的四个人，他们都需要在周日晚上洗衣服。在 fig-laundry-setup 中，每个人用标有其编号（1 到 4）的洗衣袋表示。

[^laundry-assumptions]: 共用洗衣房有一台洗衣机、一台烘干机、一个折叠台，以及一组神秘地位于房间内、数量无限但唯一的抽屉。

### 顺序洗衣

考虑一种使用洗衣房的**顺序**方式，其中同一时间只能有一个人使用房间，[^sequential-assumptions]如图 fig-laundry-sequential 所示。
第 1 个人下午 6 点开始，晚上 8 点完成全部四个步骤；然后，第 2 个人晚上 8 点开始、10 点完成，接着是第 3 个人，最后是第 4 个人，直到凌晨 2 点才完成。

[^sequential-assumptions]: 想象共用洗衣房只有一把钥匙。在洗涤阶段开始时，你会瞬间取得钥匙，打开房间并进入，然后重新锁上房间，使其他人无法进入。然后就在折叠阶段结束时，你瞬间打开房间，出去并重新锁上，然后放回钥匙。

![顺序洗衣日程，其中一个人的一批衣物在下一人开始前完整完成所有阶段（洗衣机、烘干机、折叠者和收纳者）。](https://notes.cs61c.org/content/pipeline/images/sequential-laundry.png)

*顺序洗衣的时间线。*

这种实现方式仅洗 **4 批** 衣物就要花 **8 小时**。如果仔细观察这四种主要资源，它们大多被浪费了；毕竟，每个人在推进四个步骤时，都会独占使用洗衣机、烘干机、台面和抽屉中的一种。例如，洗衣机在整个两小时中只使用了 30 分钟。

我们当然可以通过尝试并发执行这些步骤来做得更好，其中每个人执行不同的步骤。这就是**流水线**背后的直觉。

### 流水线洗衣

现在考虑一种使用洗衣房的**流水线**方式，[^pipelined-assumptions]其中第 1 个人一用完洗衣机并取出湿衣服送去烘干机，第 2 个人就可以把自己的脏衣服放进洗衣机，依此类推。在 fig-laundry-parallel 中，第 1 个人仍然下午 6 点开始、晚上 8 点完成，但现在第 4 个人可以早得多地在晚上 7:30 开始，并在晚上 9:30 前完成。呼！

[^pipelined-assumptions]: 假设现在门未上锁。自助洗衣店老板已经弄明白了。

![流水线洗衣安排，在不同顾客之间重叠洗衣机、烘干机和折叠工作，以优化时间。当前面的人进入烘干阶段（阶段 2）后，下一个人就可以开始洗衣机阶段（阶段 1）。](https://notes.cs61c.org/content/pipeline/images/parallel-laundry.png)

*流水线洗衣的时间线。*

这种实现对于同样的 **4 loads** 衣物只花费 **3.5 hours**。在不同的 30-minute 间隔内，顾客共享这四个资源，因为他们正在完成洗衣流程的不同步骤（fig-different-phases）。在 7:30-8pm，四个资源都被顾客占用。

![流水线洗衣的两个同步视图：左侧是一个时间线，显示四位顾客各自在前面的人开始烘干阶段后立即开始自己的洗衣机阶段；右侧是给定 30 minute 增量内按顺序排列的洗衣阶段聚焦推进过程，显示该 30 minutes 内每个阶段如何由不同顾客使用。](https://notes.cs61c.org/content/pipeline/images/customers-different-phases.png)

*流水线洗衣的两个视图：随时间变化（左）与给定时间间隔内洗衣房的快照（例如 7-7:30pm）。*

### 洗衣：延迟与吞吐量

摘自 P&H 4.6：

流水线的悖论在于：从把一只脏袜子放进洗衣机，到它被烘干、折叠并收好，这段时间并不会因为流水线而缩短；对于许多批衣物来说流水线更快，原因是所有环节都在并行工作，因此每小时能完成更多批衣物。流水线提高了我们洗衣系统的\*吞吐量\*。因此，流水线不会减少完成一批衣物所需的时间，但当我们有许多批衣物要洗时，吞吐量的提升会减少完成这些工作的总时间。

tab-laundry-compare 展示了我们洗衣基准任务上的性能指标：

| 指标 | 洗衣类比 | 顺序 | 流水线 |
| :--- | :--- | :--- | :--- |
| 程序执行时间 | 完成全部 4 批衣物的时间 | 8 小时 | 3.5 小时 |
| 指令延迟 | 完成单批衣物的时间 | 2 小时 | 2 小时 |
| 指令吞吐量 | 每 30 分钟平均\*批衣物数 | 0.25 | 1\*|

注（\*）：对于我们这个只有 4 位顾客的小任务，吞吐量是近似值。在这种情况下，4 批衣物在七个 30 分钟间隔内完成，即每个 30 分钟间隔约完成 0.57 批衣物。不过，如果我们有许多顾客，流水线就会完全“填满”，此时每 30 分钟恰好有 1 位顾客完成。我们在 tab-laundry-compare 中报告这一稳态。

<!--
:::{figure} images/ipc-timeline.png
:label: fig-ipc-timeline
:width: 100%
:alt: "IPC-style timeline showing one completed customer per cycle after initial pipeline fill."

IPC Timeline diagram showing one customer per "cycle" in laundry analogy.
:::
-->

### RISC-V 处理器：顺序与流水线

让我们把这个洗衣类比转回我们的 RISC-V 处理器。

考虑像 `add t0 t1 t2` 这样的指令在**单周期处理器**中如何访问硬件。就像我们计算[指令时序](#sec-instruction-timing)时那样，fig-single-cycle-processor-hl 用其[主要硬件单元](#tab-timing-steps)表示五个阶段[^pedantic]。

[^pedantic]: Steps? Phases? Stages? See this [note](#sec-phases-stages) from when we discussed the five steps to a RISC-V instruction.

![单周期处理器执行一条 add 指令的阶段图标，按硬件资源显示读/写阴影。这些阶段包括 IF 与 IMEM 块、ID 与 Reg 块、EX 与 ALU、MEM 与 DMEM 块，以及 WB 与 Reg 块。](https://notes.cs61c.org/content/pipeline/images/single-cycle-processor-hl.png)

*单周期处理器执行指令 `add t0 t1 t2` 的高层示意图。我们采用对[五个阶段](#sec-five-steps)中每个阶段的图形表示，其中每个符号表示该阶段访问的主要硬件资源。阴影表示该单元是被读取（即，在 `IF` 中 IMEM 的右半部分被加阴影，在 `ID` 中 RegFile 的右半部分被加阴影）还是被写入（即，在 `WB` 中 RegFile 的左半部分被加阴影）。对于 R-Type 指令，MEM 是透明的，因为 `add` 不访问数据内存。*

假设我们使用单周期处理器按顺序执行三条指令。

```bash
add t0 t1 t2
or  t3 t4 t5
lw  t6 8(t7)
```

在我们的**单周期 CPU**中，_在一个时钟周期内，按顺序只能有一条指令访问任何资源_。如 fig-sequential-processor 所示，执行这三条指令将花费 $3 \cdot t_{cycle}$ 时间，其中 $t_{instruction} = t_{cycle}$。

![三条指令的单周期处理器时间线，每条指令占用整个周期，并等待前一条指令完成所有阶段后才开始。](https://notes.cs61c.org/content/pipeline/images/sequential-processor.png)

*三条指令的单周期处理器使用情况。指令时间 $t_{instruction}$ 等于一个时钟周期的长度，$t_{cycle}$。*

另一方面，在**流水线**处理器中，多条指令可以在单个周期内访问不同资源。沿用我们的洗衣类比，我们希望设计一个流水线处理器，使其能够产生 fig-pipelined-processor 中的以下时间线。

![五级流水线处理器时间线，展示三条指令在 IF 到 WB 各阶段重叠。](https://notes.cs61c.org/content/pipeline/images/pipelined-processor.png)

*三条指令的流水线 RISC-V 处理器使用情况。在第一个周期，`add` 处于 `IF` 阶段。在第二个周期，`or` 处于 `IF` 阶段，而 `add` 已进入 `ID` 阶段。在第三个周期，`lw` 处于 `IF` 阶段，而 `or` 和 `add` 已分别进入 `ID` 和 `EX` 阶段。现在每条指令需要 **五个周期** 执行，但时钟周期可以按最长阶段的持续时间来定时。*

如果我们考察 `add t0 t1 t2` 指令以及它如何访问 _流水线_ 处理器，就会观察到类似 fig-pipelined-processor-hl 的情况。

![add 指令的高层流水线处理器资源使用图，展示逐阶段的硬件活动。](https://notes.cs61c.org/content/pipeline/images/pipelined-processor-hl.png)

*流水线处理器执行指令 `add t0 t1 t2` 的高层图。阴影的含义在 fig-single-cycle-processor-hl 的图注中描述。*

注：

* 我们用 [流水线寄存器](#sec-pipelining-circuits) 分隔每个阶段，这意味着 **每个流水线阶段需要一个时钟周期**。我们将在 [下一节](#sec-five-stage-pipeline) 中更详细地讨论这种设计。
* `add` 指令现在需要 **五个周期** 执行，因此 $t_{instruction} = 5 \cdot t_{cycle}$。
* 三条指令合起来现在需要 $7 \cdot t_{cycle}$ 的时间来执行。
* 每个周期都 _短得多_，因此整体程序执行时间比单周期处理器更短。

> **提示**：流水线处理器时钟
>
> 在流水线处理器中，**仍然只有一个时钟**，它用于所有阶段。时钟周期受 _最慢_ 阶段的持续时间限制。

流水线处理器中的所有阶段都采用_相同_的长度。让我们假设采用单周期处理器中相同的阶段时长，即我们[指令时序](#sec-instruction-timing)中的 tab-timing-steps。在流水线中，尽管 `ID` 和 `WB` 阶段中的硬件可能更快地计算出值，但单一时钟意味着它们将花费与其他阶段一样长的时间。

| 步骤 | 操作时间 | 单周期阶段时长 | 流水线阶段时长 |
| :-- | :-- | :-- | :-- |
| 取指令（`IF`） | 200 ps | 200 ps | 200 ps |
| 指令译码（`ID`） | 100 ps | 100 ps | 200 ps |
| 执行（`EX`） | 200ps | 200 ps | 200 ps |
| 访存（`MEM`） | 200ps | 200 ps | 200 ps |
| 写回（`WB`） | 100ps | 100 ps | 200 ps |

让我们在 tab-processor-compare 中比较这一性能。

| 比较 | 顺序 | 流水线 |
| :--- | :--- | :--- |
| 高层示意图 | INSERT | INSERT |
| 步骤时序 | （见 tab-timing-steps-compare）<br/> 200 ps（`IF`、`EX`、`MEM`）；100 ps（`ID`、`WB`） | 200 ps（所有阶段长度相同） |
| 时钟周期，$t_{cycle}$ | 200 + 100 + 200 + 200 + 100 = 800 ps | 200 ps |
| 指令延迟<br/>$t_{instruction}$ | $t_{cycle}$ = 800 ps | $5 \cdot t_{cycle}$ = 1000 ps |
| 时钟频率 | 1/800 ps = 1.25 GHz | 1/200 ps = 5 GHz |

#### 流水线加速比

基于 tab-processor-compare，我们的**吞吐量增益**（也就是流水线加速比）接近指令间时间之比。一种方法是使用例如 1 million 条 `lw` 指令的基准程序，对单周期处理器和流水线处理器进行计时[^no-hazards]：

[^no-hazards]: 我们假设该程序中不存在[加载数据冒险](#sec-data-hazards-load)。

* 单周期处理器需要 $10^{6} \cdot t_{cycle}$ = 800,000,000 ps。
* 流水线处理器需要 $10^{6} \cdot t_{cycle} + 4 \cdot t_{cycle}$ = 200,000,800 ps，其中有四个周期用于容纳流水线的“启动”时间（此时并非流水线的所有阶段都被使用）。

如果我们取总执行时间的比值：

$$ \dfrac{800,000,000 \text{ps}}{200,000,800 \text{ps}} \approx \dfrac{800 \text{ps}}{200 \text{ps}} = 4$$

> **注意**：为什么不是 5x 加速比？
>
> 流水线的各级并不完全均衡，而且流水线还有一些额外开销，我们将在[下一章](#sec-pipeline-hazards))中看到。
>

> **提示**：指令级并行
>
> 流水线是一种使用同一处理器硬件**并行执行指令**的方法。
>
> 摘自 P&H 4.6：
> > 流水线通过\*提高指令吞吐量，而不是减少单条指令的执行时间\*来提升性能。但指令吞吐量才是重要指标，因为真实程序会执行数十亿条指令。
>

#### 瀑布图

我们不再像 fig-pipelined-processor 中那样反复绘制同样的小图，而是使用 tab-pipelined-waterfall 来说明流水线处理器中的指令执行。这个**瀑布图**应从左到右阅读：最左列是 RISC-V 指令；其余所有列都按其时间步（时钟周期，从 1 开始）索引。对于每一行，某个时间步列中的条目表示该指令当前正在执行的阶段，否则为空白。为简单起见，我们将 `MEM` 写作 M。

## RISC-V 5 级流水线

### 学习成果

* 解释流水线寄存器如何在 5 级流水线的各阶段之间传递数据。
* 对比 RISC-V 指令的五个步骤在 5 级流水线处理器和单周期处理器中的实现方式。
* 讨论流水线控制的方法。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 22.3 讲 - 流水线 II：流水线数据通路》<https://www.youtube.com/embed/n5czmvbyX1w>

>

> **注意**：复习流水线电路
>
> 我们强烈建议先阅读**流水线电路中的寄存器**，同步数字系统单元的[本节](#sec-pipelining-circuits)对此进行了介绍。
>

在本节中，我们将单周期处理器转换为 RISC-V **五级流水线处理器**。
流水线处理器将[RISC-V 指令的五个步骤](#sec-five-steps)“分离”为**阶段**，其中指令按阶段执行，不同指令的阶段在同一时钟周期内**并行**执行。

### 流水线数据通路

在下面的可视化之间切换，以查看五级流水线数据通路。在每个时钟上升沿，**流水线寄存器**将数据和控制信号传递到下一阶段。我们在[下文](#sec-pipeline-control)讨论控制。

**【5 级流水线数据通路】**

![带有 IF、ID、EX、MEM 和 WB 的五级流水线数据通路，各级之间由流水线寄存器分隔。](https://notes.cs61c.org/content/pipeline/images/five-stage-pipeline.png)

*五级 RISC-V 数据通路图。流水线寄存器插入在各阶段之间，用于保存信号直到下一个时钟周期。*

**【单周期数据通路】**

![为便于比较而划分为五个逻辑指令执行步骤的单周期数据通路。](https://notes.cs61c.org/content/pipeline/images/five-stage-single-cycle.png)

*单周期 RISC-V 数据通路，划分为[五个步骤](#sec-five-steps)。*

> **注**：流水线寄存器
>
> 每个阶段需要处理来自不同指令的数据。为此，五级流水线在每个阶段之间插入**流水线寄存器**。
>
> **流水线寄存器**是插入在阶段之间的寄存器，用于保留在某一阶段计算出的各条指令的结果，以供下一阶段使用。这些寄存器使得单个处理器的各个部分可以被多条指令共享。
>

正如[单周期数据通路](#sec-single-cycle)一样，在五级流水线中，数据和控制信号通常仍然从左向右流动。也仍然有两个环路。我们扩展原先引自 P&H 4.7 的引文：

> 指令和数据在执行完成时通常从左向右经过五个阶段。回到我们的洗衣类比，衣物在流水线上移动时变得更干净、更干燥、更有条理，而且它们从不向后移动。
>
> 然而，这种指令从左到右的流动有两个例外：
>
> * 写回阶段，它将结果放回数据通路中间的寄存器堆
> * 选择 PC 的下一个值，即在递增的 PC 和来自 MEM 阶段的分支地址之间进行选择
>
> 从右向左流动的数据不会影响当前指令；这些反向的数据移动只影响流水线中较晚的指令。注意，第一个从右到左的数据流可能导致数据冒险，第二个则导致控制冒险。[^hazards]

[^hazards]: We discuss [hazards](#sec-pipeline-hazards) in a later section of this chapter.

我们根据流水线寄存器插入其间的两个阶段来定义它们，例如，`IF/ID` 流水线寄存器指的是 `IF` 和 `ID` 阶段之间的寄存器。摘自 P&H 4.7：

> 回到我们的洗衣类比，我们可能会在每对阶段之间放一个篮子，用来盛放下一步要用的衣物。

### RISC-V 流水线处理器的五个阶段

我们现在结合 fig-five-stage-pipeline 中新的五级流水线数据通路，重新审视 [RISC-V 指令的五个步骤](#sec-five-steps)。以下是这五个步骤。

> 此处官方笔记嵌入了另一节的内容（#sec-five-steps），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/pipeline/>

以下是五级 RISC-V 流水线处理器的各个阶段，每个阶段对应一个步骤。

> **注**：RISC-V 指令的五个 _阶段_
>
> 1. **取指（`IF`）**：从 IMEM 取出当前指令并计算 `PC + 4`。
>
>     在后续阶段（`MEM`）中并发执行的一条指令会设置控制信号 `PCSel`，以决定下一条要执行的指令。
> 1. **译码（`ID`）**：根据指令的各个位译码出操作，从 RegFile 读取寄存器，并生成 32-bit 立即数。
>
>     `IF/ID` 流水线寄存器提供指令位。
> 1. **执行（`EX`）**：使用 ALU 执行寄存器-寄存器算术（R-Type）、寄存器-立即数算术（I-Type、S-Type）、PC-立即数算术（加载、B-Type、`jal`、`auipc`），或取得立即数（`lui`）。
>
>     `ID/EX` 流水线寄存器为 ALU 提供操作数，以及决定 ALU 操作的指令位。
>
>     此外，使用分支比较器比较源寄存器的值，并将结果传入控制单元。
> 1. **访存（`MEM`）**：从 DMEM 加载数据（或向 DMEM 存储数据）。
>
>     `EX/MEM` 流水线寄存器提供内存地址和要写入的数据。
>
>     此外，此时分支比较器的结果已经可知。使用控制单元确定 `PCSel` 控制信号。在[后续章节](#sec-control-hazards)中，我们将讨论这种设计如何导致**控制冒险**，或潜在的指令乱序执行。
> 1. **写回（`WB`）**：写回 RegFile。
>
>     `MEM/WB` 流水线寄存器提供要写入的数据，以及决定写入什么内容的指令位（用于 `WBSel` 多路选择器）。
>
>     回想一下，在我们对[指令时序](#sec-instruction-timing)的讨论中，单周期数据通路的 `WB` 阶段仅包含一个 MUX 和寄存器建立时间，因为当时假设 RegFile 元件执行上升沿触发的写入。在[后续章节](#sec-data-hazards)中，我们将讨论一种修改后的 RegFile 元件，它可以在时钟的 _下降沿_ 执行写入。

### 5 级数据通路中的流水线寄存器

下面，我们从 _送入_ 每组流水线寄存器的内容这一角度来解释 fig-five-stage-pipeline-registers。例如，在讨论 `IF/ID` 寄存器时，我们描述当前正在 `IF` 阶段执行的指令。

> 🎥 官方讲座视频（YouTube）：《逐步演示五级数据通路中的流水线寄存器（包括送入每组寄存器的内容）的动画，如本节所述。访问 [原始 Google Slides](https://docs.google.com/presentation/d/1U2q6p5iPYqNPFLD4cDYgE2T4o7FA0dfSVsiAt0qBCsA/edit?usp=sharing)》<https://docs.google.com/presentation/d/e/2PACX-1vSMgaBei-28IrooFMzb-ygC5ZURZV2WCwkfozWm8e6q74JxnLWYUySPoWurEwVVUgAL7rDPgbnxmULt/pubembed?start=false&loop=false>

*逐步演示本节中逐条列举文本的动画。访问 [原始 Google Slides](https://docs.google.com/presentation/d/1U2q6p5iPYqNPFLD4cDYgE2T4o7FA0dfSVsiAt0qBCsA/edit?usp=sharing)。更完整的图见 fig-five-stage-summary。*

> **注**：`IF/ID`：显示解释
>
> 当前处于 `IF` 阶段的指令会将以下内容送入 `IF/ID` 流水线寄存器：
>
> * `PC`：PC（即该指令的地址）会被保存，以备后续时钟周期需要，例如在 `EX` 阶段，条件分支/无条件跳转指令使用 ALU 计算 PC 相对地址。
> * `inst`：在此阶段从 IMEM 读取的指令数据会被保存，以便在该指令的下一阶段 `ID` 中立即使用，例如用于确定源寄存器。回想一下，在 `IF` 阶段，计算机无法知道可能正在取的是哪种类型的指令，因此它必须为任何指令做好准备，将可能需要的信息沿流水线向下传递（P&H 4.7）。

> **注**：`ID/EX`：显示解释
>
> 当前处于 `ID` 阶段的指令会将以下内容送入 `ID/EX` 流水线寄存器：
>
> * `PC`：保持不变，但该指令在后续阶段可能仍需要它（见 `IF/ID` 的讨论）。我们在 `IF/ID` 和 `ID/EX` 流水线寄存器之间直接传递此数据。
> * `RegReadData1`：在该指令的 `ID` 阶段从 RegFile 读取的 `rdata1` 输出信号。
> * `RegReadData2`：在该指令的 `ID` 阶段从 RegFile 读取的 `rdata2` 输出信号。
> * `imm`：立即数生成器的输出，在该指令的 `ID` 阶段产生。
> * `inst`：同样，我们将指令及其数据传递到该指令的下一阶段 `EX`。
>

> **注**：`EX/MEM`：显示解释
>
> 当前处于 `EX` 阶段的指令会将以下内容送入 `EX/MEM` 流水线寄存器：
>
> * `PC`：作为该指令 `EX` 阶段的一部分保持不变，但在该指令的后续周期中可能需要，例如在 `auipc` 中。
> * `ALUOut`：在此阶段计算出的 ALU 结果。
> * `RegRead2`：寄存器 `rs2` 中的数据；如果该指令是存储指令（S 型），它将在其 `MEM` 阶段需要此数据。
> * `inst`：同样，我们将指令及其数据传递到该指令的下一阶段 `MEM`。

> **注**：`MEM/WB`：显示解释
>
> 当前处于 `MEM` 阶段的指令会将以下内容送入 `MEM/WB` 寄存器。
>
> * `ALU`：在该指令的 `MEM` 阶段保持不变，但在该指令的下一阶段 `WB` 中需要作为写回 RegFile 的选项之一。
> * `PC+4`：为了避免将 `PC` 和 `PC + 4` 都沿流水线向下传递，我们增加一个附加子电路，以在该指令的下一阶段 `WB` 中重新计算 `PC + 4`，作为写回选项之一。
> * `Mem`：在此阶段读取的 DMEM 读取结果。
> * `inst`：我们在这里重复了一遍。:-)

### 流水线控制

由于对数据通路进行流水线化不会改变控制线的含义，我们可以使用相同的控制值，但现在按流水线阶段将控制信号分组，如 tab-controller-signals-pipeline 和 fig-five-stage-control 所示。

| 名称 | 阶段 |
| :-- | :-- |
| `ImmSel` | `ID` |
| `BrUn` | `EX` |
| `ASel` | `EX` |
| `BSel` | `EX` |
| `ALUSel` | `EX` |
| `MemRW` | `MEM` |
| `PCSel` | `MEM` |
| `WBSel` | `WB` |
| `RegWEn` | `WB` |

我们注意到，在 `IF` 阶段没有什么需要特别控制的，因为读取指令存储器和写 PC 的控制信号总是隐式置为有效。

> **提示**：快速检查
>
> 假设我们在五级流水线数据通路上执行一条 B-Type 指令。在该指令的哪个阶段，我们会知道条件分支是否跳转？
>

> **注**：显示答案
>
> 这个问题有意使用口语化表述：CPU“知道条件分支是否跳转”是什么意思？
>
> 这通常属于 *控制* 的范畴——而不是数据。按照这个定义，我们不妨假设把“跳转/不跳转”定义为当我们知道要写入 PC 的是哪个值（即 `PCSel` 的值）的时刻。如 fig-five-stage-control 所示，`PCSel` 信号在 **`MEM` 阶段** 确定。
>
> 控制逻辑在 `MEM` 阶段计算 `PCSel` 的结果——但分支比较器的输出在 `EX` 阶段才可用。
>  因此，*数据* 比相应的 *控制* 信号早一个阶段就绪！关于利用这一发现的另一种设计，请参见 CS 152。
>

![标注了在后续阶段传递和使用的控制信号的五级流水线图。](https://notes.cs61c.org/content/pipeline/images/five-stage-with-control.png)

*带控制逻辑的五级 RISC-V 处理器图。*

#### 实现流水线控制

实现控制意味着为每条指令在每个阶段将这些控制线设置为正确的值。

上面的 fig-five-stage-control 展示了**一种**方法。现在每个阶段都有一个单独的控制单元，它根据该阶段当前正在执行的指令来确定控制信号。不同控制信号组的输入说明了这一点：`inst (ID)`、`inst (EX)`、`inst (M)` 和 `inst (WB)`。

> **注**：点击显示第二种方法。
>
> 另一种方法在指令译码期间（`ID`）尽可能多地计算控制信号，因为除 `PCSel` 之外的所有控制信号都可以从指令推导出来。如 fig-pipelined-control 所示，这种方法扩展了流水线寄存器，使其包含控制信息，从而在阶段之间流水线传递控制“字”。这种方法复用了单周期处理器中的大量控制电路，但它打破了 tab-controller-signals-pipeline 中的分组。
>

![新增的流水线寄存器字段，用于承载在阶段之间与数据通路值一起流动的控制位。](https://notes.cs61c.org/content/pipeline/images/pipelined-control.png)

*用于控制的附加流水线寄存器示意图。*

>

### 总结

完整的五级流水线处理器如图 fig-five-stage-summary 所示；这也出现在课程参考卡上。

![五级数据通路及相关流水线控制路径的组合汇总图。](https://notes.cs61c.org/content/pipeline/images/five-stage-summary.png)

*五级 RISC-V 处理器图：数据通路与控制。*

我们学习过的 5 级流水线在许多设备中都很常见：汽车、家用电器等。

## 处理器性能铁律

### 学习成果

* 解释处理器性能“铁律”的公式组成部分。
* 应用处理器性能“铁律”在程序基准测试上比较处理器架构。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] Lecture 21.2 - Pipelining I: Processor Performance Iron Law》<https://www.youtube.com/embed/4vLGgSuP27E>

>

衡量处理器性能的主要指标之一是执行程序所需的时间，也称为**程序执行时间**。然而，通常有许多参数会影响这一性能指标。

为了厘清这些参数，我们将它们分解为所谓的处理器性能**“铁律”**。公式 eq-iron-law 给出了这个经典的 CPU 性能公式：

$$
\frac{\text{time}}{\text{program}} = \frac{\text{instructions}}{\text{program}} \cdot \frac{\text{cycles}}{\text{instructions}} \cdot \frac{\text{time}}{\text{cycles}}
$$

该公式使用分数将**程序执行时间**（$\text{time}/\text{program}$，以 s、ms、ns 等为单位）展开为三个分量的乘积，这三个分量分别涉及指令数、每条指令的周期数和时钟周期。摘自 P&H 1.6：

> 这个公式特别有用，因为它们分离出了影响性能的[三个]关键因素。我们可以用这些公式比较两种不同的实现，或者在已知某个设计方案对这三个参数的影响时评估该设计备选方案。

#### 每个程序的指令数

$$\frac{\text{instructions}}{\text{program}}$$

公式 eq-iron-law 的第一个组成部分是**程序基准测试**中的指令数量。程序基准测试由以下因素决定：

* 任务规范。例如，执行图像压缩与尝试下围棋非常不同。
* 算法及其运行时间，例如 O(N{sup}`2`) 或 O(N)[^big-o]。
* 编程语言。高级语言提供了任务的紧凑描述，但可能“膨胀”成非常多的汇编指令；用汇编编写代码可能更高效，但我们已经看到用汇编编写代码很繁琐。
* 编译器，与编程语言紧密耦合。某些编译器（或编译器选项）会生成具有最少指令集的汇编代码，或生成具有最少潜在控制冒险或数据冒险的汇编代码。
* 指令集架构（ISA）。大多数 RISC 架构比 CISC 型处理器需要更多的汇编级指令，不过孤立地看，这不能成为“固定”的预期。

[^big-o]: 关于 Big-O 记号，参见 CS 61B 或同等的数据结构与算法课程。

#### 每条指令的周期数（CPI）

$$\frac{\text{cycles}}{\text{instructions}}$$

公式 eq-iron-law 中的第二个组成部分是**每条指令的周期数**，即 CPI。摘自 P&H 1.6：

> 由于不同指令根据其执行内容可能花费不同的时间，CPI 是程序中执行的所有指令的平均值。

示例：

* RISC-V [单周期处理器](#sec-single-cycle)：CPI = 1。
* 本章讨论的 RISC-V [五级流水线处理器](#sec-five-stage-pipeline)：CPI $\approx$ 1。由于[流水线冒险](#sec-pipeline-hazards)导致的停顿，CPI 通常略大于 1。
* **复杂指令**：如果在程序基准测试中使用，CPI >> 1。例如，取一个 ISA，它将 C `strcpy` 函数指定为汇编级的 `strcpy`。汇编级的 `strcpy` 必然比，比如说，汇编级的 `add` 产生更多周期。
* [超标量处理器](#sec-superscalar)：CPI < 1。

要测量 CPI，需要在程序基准测试上运行处理器。在同一个程序基准测试上，由于 ISA 和处理器实现的差异，不同处理器会有不同的 CPI。尽管如此，CPI 提供了一种比较**同一 ISA 的两种不同实现**的方法，因为程序基准测试（以及程序中的指令数）将相同。

#### 时钟周期

$$ \frac{\text{time}}{\text{cycles}}$$

时钟周期是单个时钟周期所需的时间，是时钟频率的倒数，以秒（或 ms、ns 等）为单位测量。时钟周期由以下因素决定：[^ee-105]

* 处理器实现，例如经过组合逻辑的[关键路径](#sec-critical-path)。
* 通过逻辑门的延迟，由工艺决定（例如 5nm 与 14nm 与 28nm）
* 功耗预算。例如，台式机处理器以 4GHz 之类的时钟频率运行，但消耗的能量远多于频率更接近 2-2.5 GHz 的手机。功耗也由电源电压决定。较低的电压会降低晶体管速度，但会提高能效。更多信息请阅读关于能效的[可选章节](#sec-energy-efficiency)。

[^ee-105]: 更多信息请选修 EE 105 之类的高年级课程。

### 使用铁律

摘自 P&H 1.6：

> 始终牢记，计算机性能唯一完整且可靠的度量是时间。例如，改变指令集以降低指令数，可能会导致一种具有更慢时钟周期时间或更高 CPI 的组织，从而抵消指令数上的改进。同样，由于 CPI 取决于所执行指令的类型，执行指令数最少的代码未必最快。

例如，设想试图减少每程序指令数这一组件的波动。这比看起来更难，并且取决于你想比较什么：

* 比较处理器在**两个不同任务**上的性能，例如图像压缩与 Go。保持编程语言和编译器相同。如果使用同一个处理器，ISA 必然相同。
* 比较同一 ISA 的**两种实现**，保持汇编指令程序相同（这固定了任务、算法、编程语言和编译器）。
* 要比较两种 ISA，保持任务的高级语言实现相同。尽量找到对两种 ISA 具有相似优化的编译器。

#### 指令吞吐量

**指令吞吐量**可以按单位时间内完成的指令数来衡量，并且是最后两个组件的倒数之积。等价地，它等于 CPI 的倒数乘以时钟频率 $f$。

$$
\begin{aligned}
\text{throughput} &= \frac{\text{instructions}}{\text{time}} \\
&= \frac{\text{instructions}}{\text{cycles}} \cdot \frac{\text{cycles}}{\text{time}} \\
&= \frac{f}{\text{CPI}}
\end{aligned}
$$

我们注意到，指令吞吐量以公式 eq-iron-law 最后两个组件的倒数之积的形式嵌入 Iron Law 中：

$$
\begin{aligned}
\frac{\text{time}}{\text{program}} &= \frac{\text{instructions}}{\text{program}} \cdot \frac{\text{cycles}}{\text{instructions}} \cdot \frac{\text{time}}{\text{cycles}} \\
&= \frac{\text{instructions}}{\text{program}} \cdot \frac{1}{\text{throughput}} \\
\end{aligned}
$$

$$
\begin{aligned}
\frac{1}{\text{throughput}} &= \frac{\text{cycles}}{\text{instructions}} \cdot \frac{\text{time}}{\text{cycles}}
\end{aligned}
$$

**官方练习（先自己想一想，再展开解答对照）**
假设我们有两个处理器 A 和 B，并在图像压缩这样的任务上评估性能。哪个处理器执行这个程序会更快？

|  | 处理器 A | 处理器 B |
| :--- | :--- | :--- |
| 指令数 | 1 million | 1.5 million |
| 平均 CPI | 2.5 | 1 |
| 时钟频率 | 2.5 GHz | 2 GHz |

<details>
<summary>官方解答</summary>


尽管执行的指令更多且时钟频率更低，**处理器 B 在此任务上更快**！处理器 B 明显更好的 CPI 帮助它克服了其他劣势。


| 指标 | 处理器 A | 处理器 B |
| :--- | :--- | :--- |
| 指令数 | 1 million | 1.5 million |
| 平均 CPI | 2.5 | 1 |
| 时钟频率，`f` | 2.5 GHz | 2 GHz |
| **程序执行时间** | 1 ms | 0.75 ms |
| **指令吞吐量（每 ns）** | 1 inst/ns | 2 inst/ns |

处理器 A 的程序执行时间：

$$10^6 \times 2.5 \times 1/(2.5 \times 10^9) = 1 \times 10^{-3} = 1 \text{ms}$$

处理器 B 的程序执行时间：
$$(1.5 \times 10^6 )\times 1 \times 1/(2 \times 10^9) = 1.5/2 \times 10^{-3} = 0.75 \text{ms}$$


</details>

**官方练习（先自己想一想，再展开解答对照）**

与 CPI 相关的一个指标是 IPC，即每周期指令数。以下哪些说法是正确的？选择所有适用项。

1. IPC 是在一个额外时钟周期内平均完成的指令数。
1. CPI 是完成一条额外指令平均所需的周期数。
1. CPI 是执行每条指令平均所需的时钟周期数。

<details>
<summary>官方解答</summary>


1. 正确
1. 正确
1. **错误**。如果多条指令同时执行，这种 CPI 定义会“重复计算”时间。这个定义描述的是**指令延迟**。

</details>

## 超标量

### 学习成果

* 理解超标量处理器的 CPI < 1。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第 23.3 讲 - 流水线 III：超标量》<https://www.youtube.com/embed/M95RT-gqah8>

>

我们可以尝试多种策略来进一步提高性能：

1. **提高时钟频率。** 受技术和功耗限制。
2. **增加流水线深度。** 通过更深的流水线“重叠”指令执行，例如 10 或 15 级。每级工作量更少意味着时钟周期更短/功耗更低。但全部三种类型的冒险都有**更大的可能性**。而且更多停顿意味着我们的平均 CPI 将大于 1。
3. 设计**超标量处理器**。台式机、笔记本电脑、手机等通常有若干这类处理器，并与更简单的 5 级流水线处理器结合使用。

在高层次上，超标量处理器是**多发射**的，这意味着它们每个时钟周期启动多条指令。在超标量处理器中，多个执行单元并行执行指令，其中每个执行单元都有自己的流水线。

![超标量时间线，显示多条指令使用并行发射槽在同一时钟周期开始执行。](https://notes.cs61c.org/content/pipeline/images/superscalar-processors.png)

*超标量处理器每个时钟周期启动多条指令。*

处理器硬件还必须具有某种动态“乱序”执行能力，它会动态重排指令以减少冒险的影响。

我们指出，超标量处理器在单个处理器中的多条流水线上执行多条指令，应与多核处理器形成对比，后者每个核有独立的线程。

超标量处理器每个时钟周期启动多条指令。在我们的[处理器性能铁律](#sec-iron-law)中，超标量处理器的平均 CPI < 1，因为 IPC > 1（每个时钟周期完成多条指令）。

<!-- reprint of iron-law -->




<!-- ```{math} :label: superscalar-law
\frac{\text{time}}{\text{program}} = \frac{\text{instructions}}{\text{program}} * \frac{\text{cycles}}{\text{instructions}} * \frac{\text{time}}{\text{cycles}}

``` -->

![ARM Cortex-A53 基准测试图，y 轴为 CPI，并在 CPI 等于 1 处标出水平参考线。](https://notes.cs61c.org/content/pipeline/images/arm-a53-benchmark.png)

*ARM A53 基准测试（黄色水平线处 $\text{CPI}=1$）。*

## 能效

### 学习成果

* 建立一个可用于衡量能效的框架。

> **注**：🎥 讲座视频
>
> 🎥 官方讲座视频（YouTube）：《[CS61C FA20] 第21.3讲 - 流水线 I：能效》<https://www.youtube.com/embed/N9pySCtYFHI>

>

能效对于移动设备和数据中心中的仓库级计算机都至关重要。
在数据中心，能源成本可能仅在一两年后就超过硬件成本。

同样重要的是要注意，功率通常_不是_衡量效率的好指标。功率仅仅是能量交换的速率，而能量才是实际存储在电池中的东西，也是公用事业公司向我们收费的依据。

$$
\frac{\text{energy}}{\text{program}} = \frac{\text{instructions}}{\text{program}} * \frac{\text{energy}}{\text{instructions}}
$$

$$
\text{power} = \frac{\text{energy (J)}}{\text{second}} = \frac{\text{energy (J)}}{\text{instruction}} * \frac{\text{instructions}}{\text{cycle}} * \frac{\text{cycles}}{\text{second}}
$$

观看视频以了解更多信息！

<!--

### Visuals

:::{figure} images/processor-perf-trends.png
:label: fig-processor-trends
:width: 70%
:alt: "Historical processor performance trend chart spanning decades with an overall growth curve over time."

48 years of processor performance trends.
:::

:::{figure} images/inv-symbol.png
:label: fig-inv-symbol
:width: 35%
:alt: "Logic symbol for an inverter gate with one input and one inverted output."

Inverter (INV) symbol.
:::

:::{figure} images/inv-schematic.png
:label: fig-inv-schematic
:width: 35%
:alt: "Transistor-level schematic of an inverter showing complementary pull-up and pull-down devices."

Inverter (INV) schematic.
:::

:::{figure} images/clock-rate-power-trends.png
:label: fig-power-trends
:width: 70%
:alt: "Clock-rate and power trend chart over time illustrating frequency growth and power limits."

36 years of clock rate and power trends.
:::
-->

## 总结

### 总而言之$\dots$

为了进行流水线化，我们将数据通路划分为 5 个离散阶段，每个阶段在完成整条指令执行的过程中完成不同的功能并访问不同的资源。
回顾这五个阶段：

* 在 IF 阶段，我们使用程序计数器访问存储在 IMEM 中的指令。
* 然后，在 ID 阶段，我们从指令位中分离出所需的不同部分，并生成立即数、来自 RegFile 的寄存器值以及其他控制信号。
* 随后，利用这些值和信号，我们在 EX 阶段完成必要的 ALU 操作。
* 接下来，任何与 DMEM 相关的操作（不要与 RegFile 或 IMEM 混淆）都在 MEM 阶段完成，
* 最后，我们进入 WB 阶段，在此阶段我们将想要的计算值写回 RegFile 中的返回寄存器。

这 5 个阶段由寄存器分隔，使得数据通路的不同阶段可以在同一时钟周期内运行。

* 不同指令可以同时使用不同阶段。在每个时钟周期，特定阶段所需的输入在时钟上升沿被采样（并在 clk-to-q 延迟后可用）。
* 在该阶段对输入进行操作后，相应的输出被送入**流水线寄存器**以供下一阶段使用。流水线寄存器也可能需要传递一些信息，这些信息对于紧接着的下一阶段可能并不需要，而是供未来某个阶段使用。

> 此处官方笔记嵌入了另一节的内容（#fig-five-stage-summary），站内不重复收录，见课程笔记原文：<https://notes.cs61c.org/content/pipeline/>

RISC-V ISA 是为流水线设计的：

* 所有指令都是 32 位宽。
    * 易于取指（`IF`）和译码（`ID`），各自在一个时钟周期内完成。
    * 与 CISC（复杂）x86 对比：指令宽度为 1 到 15 字节！
* 一小组标准指令格式。
    * 可以在一个阶段（第 2 阶段，`ID`）内译码/读取寄存器。
* 加载/存储寻址在概念上：
    * 在第 3 阶段（`EX`）用 ALU 计算地址；并且
    * 在一个阶段（第 4 阶段，`MEM`）内访问内存。
    * 内存操作数全部对齐
    * 内存访问只花费一个周期。

### 教材阅读

P&H 4.6, 4.7, 4.8

### 补充参考资料

### 练习

检验你的知识！

#### 短练习

**官方练习（先自己想一想，再展开解答对照）**

1. **判断题**：通过对 CPU 数据通路进行流水线化，每条指令都会执行得更快，因为流水线化降低了每条指令的延迟（从而带来性能提升）。

<details>
<summary>官方解答</summary>

**错误。** 因为我们在数据通路的每个阶段之间插入寄存器，所以一条指令完成通过 5 个阶段的执行所需时间将比单周期数据通路更长。单条指令需要多个时钟周期才能通过所有阶段，而时钟周期基于关键路径（耗时最长的阶段）。

</details>

**官方练习（先自己想一想，再展开解答对照）**

2. **判断题**：与单周期 CPU 相比，流水线化的 CPU 数据通路使指令以更高的吞吐量执行。

<details>
<summary>官方解答</summary>

**正确。** 回顾一下，吞吐量是单位时间内处理的指令数。流水线化带来更高的吞吐量，因为多条指令可以同时处于数据通路的不同阶段。

</details>