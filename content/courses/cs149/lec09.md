# 第 9 讲：分布式计算：Spark

> 本页是海纳协会依据 Stanford CS149（Kayvon Fatahalian、Kunle Olukotun）官方课表主题与 CMU 15-418 官方幻灯片自编的中英双语讲义整理稿。课程内容 © Stanford University 与 Carnegie Mellon University；整理稿仅供本校师生内部非商业学习交流使用，不得对外转载。

单机的内存和磁盘总有尽头：数据到 TB、PB 量级，一台机器既装不下也算不动，只能上集群。但跨机器的消息要微秒级、还可能丢，多核的经验没法直接平移。本讲以 Spark 为主线：怎么把「数据并行」表达成对不可变数据集的转换流水线，让框架把计算搬到数据旁、把丢掉的部分重算回来。

## 从单机到集群：数据不动，代码动

集群上最贵的资源不是计算，是**搬数据**。把一个函数发到数据所在的机器（几 KB），和把 TB 级数据拖到函数所在的机器（几十分钟起），成本差好几个数量级——分布式计算的第一性原理是「**数据不动、代码动**」。规模感：1 TB 输入摊在 100 台机器上，每台磁盘顺序读 100 MB/s，光把数据扫一遍就是：

$$
\frac{10^{12}\ \text{B}}{100 \times 100\ \text{MB/s}} = 100\ \text{s}
$$

同一块盘单机扫要 10,000 秒——并行读取是分布式系统买给你的第一份性能。MapReduce（2004）确立了这套模型：map → shuffle → reduce，每阶段中间结果落盘，形状固定但极其皮实。Spark（2009 年诞生于 UC Berkeley AMPLab）保留思想、放宽形状：算子任意组合成 DAG、中间结果可驻留内存、容错不再只靠落盘。两者共同的关键词是 **producer–consumer locality**：如果消费者要的数据全部由上游某一分区产出，两者就能在同一任务里流水线跑完，中间结果不必物化——这正是下一节「窄依赖」的本质。

## RDD 与血缘

Spark 的核心抽象是 **RDD**（resilient distributed dataset）：**不可变**、**分区**存放的只读数据集，外加把它变换出来的「配方」——lineage（血缘）。代码里写的是转换（transformation：`map`、`filter`、`reduceByKey`……），它们只把血缘图接长、不干活；直到动作（action：`count`、`saveAsTextFile`……）触发，框架才按图施工——这叫**懒执行**。懒不是偷懒：看到全图才能全局优化、才能把窄依赖融合成流水线、才能少物化。

```python
lines = sc.textFile("hdfs://cluster/logs.txt")
words = lines.flatMap(lambda s: s.split())
pairs = words.map(lambda w: (w, 1))
counts = pairs.reduceByKey(lambda a, b: a + b)
counts.saveAsTextFile("hdfs://cluster/out")   # action: the job runs here
```

不可变买到的礼物是**重放**：血缘上每一步都是确定性函数，任何分区丢了，沿血缘把「丢的那一份」重算即可——用重算代替复制存储，容错几乎零成本。

## 窄依赖、宽依赖与 stage

血缘图里的边分两种。**窄依赖（narrow）**：子 RDD 的每个分区只依赖父 RDD 的**一个**分区——`map`、`filter`、`flatMap`。窄链可在同一任务里流水线执行、中间不落盘，丢了重算的代价也小。**宽依赖（wide）**：子分区依赖父分区的**多个**——`reduceByKey`、`groupByKey`、未共分区的 `join`。这时同 key 的数据必须物理聚到一处，这就是 **shuffle**：按 key 重新分区、写中间文件、走网络、可能溢写磁盘——集群上最主要的一次大规模数据搬运。

| 算子 | 依赖 | 要 shuffle 吗 |
| --- | --- | --- |
| map / filter / flatMap | 窄 | 否 |
| mapPartitions / union | 窄 | 否 |
| reduceByKey / groupByKey | 宽 | 是（按键重分区） |
| join（未共分区） | 宽 | 是 |

DAGScheduler 从终点往回走，在宽依赖处下刀，把血缘图切成 **stage**：两个 shuffle 边界之间是一条可流水线的窄链；每个 stage 内部再按分区数拆成 task，一个 task 处理一个分区。shuffle 边界同时也是**容错边界**：重算最多回溯到最近的 shuffle 输出或缓存，往前全是窄链、代价可控。

## executor 与调度

运行期的分工：**driver** 程序持有 SparkContext，把 action 变成 DAG、切成 stage 与 task；**executor** 是集群各节点上的常驻进程，持有分区、跑 task、兼作缓存（`persist`）。TaskScheduler 派 task 时玩的是**数据本地化调度**：优先派给持有该分区的机器（PROCESS_LOCAL），退而求其次同机架（NODE_LOCAL / RACK_LOCAL），实在不行才跨机架——和操作系统调度用缓存局部性是同一思想，尺度放大到网络。

## 容错：重算，而不是复制

节点崩了怎么办？MapReduce 的答案：task 超时重跑，中间结果全在盘上，重试即可。Spark 的答案：**沿血缘重算**。`reduceByKey` 这类 shuffle 的 map 端输出由写方持久化，读方丢了分区通常只需重读；连 shuffle 输出也丢了，才退回上游 RDD 的对应分区重放窄链。血缘太长时可以显式 checkpoint 截断。

与 MapReduce 对比的一句话：MR 每步落盘、形状固定为 map-shuffle-reduce；Spark 让 DAG 任意组合、热数据驻内存、窄链融合——本质区别不是「快一点」，而是编程模型从「写两个函数」升级成「组合一阶数据流算子」。

## 本讲小结

- 数据不动、代码动：搬 TB 级数据贵到离谱，搬函数几乎免费。
- RDD = 不可变分区数据集 + lineage；转换懒执行，动作触发计算。
- 窄依赖可流水线融合；宽依赖触发 shuffle，stage 在 shuffle 边界切开。
- task 按（stage、分区）派发；executor 常驻；调度优先数据本地化。
- 容错 = 沿血缘重算；shuffle 输出与缓存是重算起点；checkpoint 截断长链。

第 10 讲从集群退回单机多核：每个核都带私有缓存，副本之间如何不打架——缓存一致性协议登场。
