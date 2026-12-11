# 选学：大数据处理 Spark

> 本页整理自 MIT 6.5840 官方课程材料（© MIT），仅供协会内部非商业学习使用；非官方翻译。

本讲对应 2020 春季课程第 15 讲，指定论文是 Zaharia 等人的《Resilient Distributed Datasets: A Fault-Tolerant Abstraction for In-Memory Cluster Computing》（NSDI 2012）。Spark 用**弹性分布式数据集（Resilient Distributed Dataset，RDD）**把 MapReduce 的「两步计算」推广成任意深度的数据流：靠内存缓存与血统（lineage）重建，同时买到表达力、性能和容错。它与主线第 1 讲 MapReduce、第 18 讲 Ray 连成一条发展线。2020 春有本讲的中文字幕录像（B 站 2020 春合集第 15 集）。

## 为什么看 Spark

- 数据中心的批量计算里用得非常广泛；
- 把 MapReduce 推广成了数据流（dataflow）；
- 对迭代式应用的支持远好于 MapReduce；
- 少见的「研究做成了」的案例：拿了 ACM 博士论文奖。

本讲围绕三个主题：编程模型、执行策略、容错。

## 用 Spark 写 PageRank

先看例子。下面是 Spark 源码仓库里的 SparkPageRank.scala，与论文 3.2.2 节的代码相同、只是更详细：

```scala
val lines = spark.read.textFile("in").rdd
val links1 = lines.map{ s =>
  val parts = s.split("\\s+")
  (parts(0), parts(1))
}
val links2 = links1.distinct()
val links3 = links2.groupByKey()
val links4 = links3.cache()
var ranks = links4.mapValues(v => 1.0)

for (i <- 1 to 10) {
  val jj = links4.join(ranks)
  val contribs = jj.values.flatMap{
    case (urls, rank) =>
      urls.map(url => (url, rank / urls.size))
  }
  ranks = contribs.reduceByKey(_ + _).mapValues(0.15 + 0.85 * _)
}

val output = ranks.collect()
output.foreach(tup => println(s"${tup._1} has rank:  ${tup._2} ."))
```

输入是从一次大型网页爬取里抽出的链接表，每行一条「源页面 目标页面」；数据量巨大。输出是每个页面的「重要度」（page-rank）。用户模型：85% 的概率顺着当前页面的链接走，15% 的概率随机跳一个页面——page-rank 实际在估计用户访问每个页面的概率。算法是迭代的：反复模拟用户点链接，rank 逐渐收敛。这样的迭代计算在 MapReduce 里写起来又别扭又慢。

讲义给了一个玩具输入（文件 in，只有 u1、u2、u3 三个页面），在本地机器（不是集群）上跑 `./bin/run-example SparkPageRank in 10`，10 轮后：

```text
in:
u1 u3
u1 u1
u2 u3
u2 u2
u3 u1

$ ./bin/run-example SparkPageRank in 10
u2 has rank:  0.2610116705534049 .
u3 has rank:  0.9999999999999998 .
u1 has rank:  1.7389883294465944 .
```

看起来 u1 是最重要的页面。

## 一步步拆开这段代码

在 Scala 解释器（spark-shell）里逐段看。`val lines = spark.read.textFile("in").rdd`——lines 是什么？它装着文件 in 的内容吗？`lines.collect()` 给出一列字符串、每行一条；如果再 collect 一次，会**重新读**一遍文件 in——默认什么都没缓存。

接着往下：`lines.map{...}` 逐行解析，把每个字符串 "x y" 变成元组 (x, y)；`distinct()` 排序或哈希把重复项凑到一起；`groupByKey()` 把同一个键的所有实例凑到一起；`links3.cache()` 把结果留在内存（cache() 就是 persist 到内存）；`ranks = links4.mapValues(v => 1.0)` 给每个页面初始 rank 1.0。

第一轮循环：`links4.join(ranks)` 把每个页面的链接列表与当前 rank 拼到一起；flatMap 对每个链接产出「源页面 rank ÷ 源页面链接数」的贡献；`reduceByKey(_ + _)` 把指向同一页面的贡献加总，再 `mapValues(0.15 + 0.85 * _)` 套上阻尼公式。

关键点：到最后那行 collect() 之前，这些代码只是构造一张**血统图（lineage graph）**，不处理任何数据。collect() 是一个**动作（action）**，由它触发整段计算真正执行；循环本身也只是往图上加节点——每轮生成的是新的 ranks 与 contribs。

血统图长什么样？论文图 3：一张由转换阶段构成的数据流图，是整个计算的完整配方。注意循环只是往图上加节点，图里并没有真正的环。对多步计算来说，这种编程模型比 MapReduce 方便得多——MapReduce 一个作业只有 map→reduce，多步计算就要反复读写分布式文件系统。

Scala 代码跑在论文图 2 的 driver 机器上：driver 构造血统图，把代码编译成 Java 字节码发给 worker 机器，再管理执行与数据搬运。

## 执行模型：分区与窄依赖

执行起来的样子：

- 输入在 HDFS 里（与 GFS 同类）；输入文件本身已经分布在许多存储服务器上——前 100 万行算一个分区、后面再一个分区……
- 分区数多于机器数，为了负载均衡；
- 每个 worker 领一个分区，按顺序应用血统图；
- 当不同分区上的计算相互独立（「窄」依赖）时，首次读取之后不再需要机器间通信：worker 把一串转换流水线式地套在输入流上。

这已经比 MapReduce 高效：数据从一个转换直接流进下一个转换；MapReduce 得用多个 Map+Reduce 作业接力，每步之间都要先把结果写进 GFS、再读回来。

## 宽依赖与 shuffle

distinct()、groupByKey()、join()、reduceByKey() 呢？它们要看的不是单个分区而是**所有**分区的数据，因为同一个键的所有记录必须凑在一起处理——这就是论文所说的「宽」依赖（wide），与「窄」相对。

宽依赖的实现很像 MapReduce 的中间输出，流程如下：

- driver 知道宽依赖的位置（比如 map() 与 distinct() 之间：上游转换、下游转换）；
- 上游转换完成后，把输出按 shuffle 标准（通常是键）切进内存里的桶，每个下游分区一个桶；
- driver 等上游转换全部完成（由它统一指挥）；
- 下游 worker 到每个上游 worker 那里取走自己的桶——数据从此按新的方式分区。

宽依赖很贵：全部数据都要过网络，而且它是一道栅栏——所有 worker 都得等所有人干完。

## persist() 与数据重用

数据要复用怎么办？比如 page-rank 里的 links4：默认情况下每次都要重算——比如从输入文件重新读起。persist() 与 cache() 让数据留在内存里备复用。持久化数据的复用是 Spark 相对 MapReduce 的又一大优势。

因为看得见整张血统图，Spark 还能做优化：让记录流式地穿过一串窄转换（局部性好、对 CPU 缓存友好，也省得整块分区驻留内存）；发现 shuffle 可以省掉的情形——输入本来就按同一方式分区，比如 links4.join(ranks)。

## 容错：血统重建

一台机器崩了怎么办？它的内存与计算状态全丢了。driver 在其他机器上重跑「崩溃机器所负责分区」的转换。通常一台机器负责多个分区，负载摊得开，重算相当快。窄依赖下，只有丢失的分区需要重算。

有宽依赖时失败呢？重算一个失败分区需要**所有**分区的信息，于是所有分区都可能要从头重算——哪怕它们并没有失败。为此 Spark 支持往 HDFS（与 GFS 同类）写检查点（checkpoint）：driver 只需沿血统从最近的检查点重算。对 page-rank，可以每 10 轮给 ranks 做一次检查点。

## 局限

- Spark 是为批量处理大体量数据准备的：所有记录一视同仁；
- 转换是「函数式」的——输入变成输出，没有原地修改数据的概念。

因此它也不适合第 18 讲 Ray 里那类有状态、低延迟的应用。

## 小结

- 相对 MapReduce，Spark 同时改进了表达力与性能；
- 让框架看到**完整的数据流**是关键：既能据此做性能优化，又能据此做故障恢复；
- 性能的钥匙：转换之间让数据留在内存（对比 MapReduce 写 GFS 再读回），以及复用内存里的数据（page-rank 的 links）。

## 与主线课程的联系

- **第 1 讲 MapReduce（实验一）**：Spark 是 MapReduce 的直接推广；lab1 里你写的 worker、分区与 shuffle 雏形，在这里长成了任意深度的数据流图。可以想想 lab1 的实现哪里「天生只有两步」。
- **第 3 讲 GFS**：输入放在 HDFS——GFS 的开源同类，存储层就是第 3 讲的内容；GFS 与 MapReduce/Spark 本来就是一套组合。
- **第 6、8 讲 Raft 与线性一致性**：那一路系统靠**副本**容错、提供强一致；Spark 靠**重算**容错、吞吐优先、没有事务语义。同叫「容错」，位置在设计空间的两端。
- **第 18 讲 Ray**：Ray 论文自称 MapReduce/Spark 一类的现代版本；血统思想一脉相承——都不复制中间数据、都靠重算换容错，Ray 只是把重建的单位细化到了 future。

## 论文阅读要点

- RDD 抽象：转换（transformation）与动作（action）之别是全文的钥匙——collect()、count() 这类动作才触发执行，其余只是搭血统图。
- 论文 3.2.2 节有 page-rank 代码的简化版，与本讲用的源码版本对照着读。
- 窄依赖与宽依赖（shuffle 与栅栏）是理解执行与容错的钥匙：窄依赖能流水线、失败只重算丢失分区；宽依赖要 shuffle、失败可能全员重算——检查点就是为此准备的。
- 图 2（driver 的位置）与图 3（血统图）配合本讲阅读；想一想：为什么「循环不在血统图里成环」对容错至关重要？
