# Optional Lecture: Big Data Processing — Spark

> This page follows the official MIT 6.5840 materials (© MIT), lightly edited. For internal study use only.

This page corresponds to Lecture 15 of the spring 2020 course. The assigned paper is **Resilient Distributed Datasets: A Fault-Tolerant Abstraction for In-Memory Cluster Computing** by Zaharia et al. (NSDI 2012). With **Resilient Distributed Datasets (RDDs)**, Spark generalizes MapReduce's fixed two-step pipeline into a dataflow of arbitrary depth: in-memory caching plus lineage reconstruction buy expressivity, performance, and fault tolerance all at once. Together with the mainline lectures on MapReduce (Lecture 1) and Ray (Lecture 18) it forms one line of development. There is a 2020 recording with Chinese subtitles (episode 15 of the spring-2020 Bilibili playlist).

## Why Look at Spark?

- It is widely used for datacenter computations.
- It generalizes MapReduce into dataflow.
- It supports iterative applications far better than MapReduce.
- It is a rare case of research that made it: the work won the ACM doctoral thesis award.

The lecture has three main topics: the programming model, the execution strategy, and fault tolerance.

## PageRank in Spark

Let's look at an example. Here is SparkPageRank.scala from the Spark source repository — like the code in Section 3.2.2 of the paper, with more detail:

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

The input is a link table extracted from a big web crawl, one "from-url to-url" per line; the input is vast. The output is the "importance" (page-rank) of each page. The user model: an 85% chance of following a link from the current page, a 15% chance of jumping to a random page — page-rank is really estimating the probability that someone will visit each page. The algorithm is iterative: it simulates rounds of users clicking links, and the ranks gradually converge. In MapReduce this iterative computation would be awkward and slow.

The lecture uses a toy input (file "in", with just the three pages u1, u2, u3) and runs it on a local machine (not a cluster) with `./bin/run-example SparkPageRank in 10`; after 10 iterations:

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

Apparently u1 is the most important page.

## Taking the Code Apart, Step by Step

Let's go through it in the Scala interpreter (spark-shell). `val lines = spark.read.textFile("in").rdd` — what is lines? Does it contain the content of file "in"? `lines.collect()` yields a list of strings, one per line; if we run lines.collect() again, it **re-reads** file "in" — by default nothing is kept.

Going on: `lines.map{...}` acts on each line in turn, parsing each string "x y" into the tuple (x, y); `distinct()` sorts or hashes to bring duplicates together; `groupByKey()` brings the instances of each key together; `links3.cache()` keeps the result in memory (cache() is persist in memory); `ranks = links4.mapValues(v => 1.0)` gives each page an initial rank of 1.0.

First loop iteration: `links4.join(ranks)` brings each page's link list together with its current rank; the flatMap contributes, for each link, the "from" page's rank divided by its number of links; `reduceByKey(_ + _)` sums the contributions reaching each page, and `mapValues(0.15 + 0.85 * _)` applies the damping formula.

The key point: until the final collect(), this code merely builds a **lineage graph**; it does not process the data. collect() is an **action**; it causes the whole computation to execute. The loop, too, only adds nodes to the graph — each iteration creates new ranks and contribs.

What does the lineage graph look like? Figure 3 of the paper: a graph of transformation stages — a data-flow graph, a complete recipe for the computation. Note that the loop merely adds nodes; there is not actually a cycle. For multi-step computation this programming model is much more convenient than MapReduce — one MapReduce job gives you a single map→reduce, so multi-step computations keep writing to and re-reading the distributed file system.

The Scala code runs in the driver machine of Figure 2: the driver builds the lineage graph, compiles the code into Java bytecodes and sends them to the workers, then manages execution and data movement.

## The Execution Model: Partitions and Narrow Dependencies

What execution looks like:

- the input lives in HDFS (like GFS); the input files are already partitioned over many storage servers — the first 1,000,000 lines in one partition, the next batch in another, and so on;
- there are more partitions than machines, for load balance;
- each worker takes a partition and applies the lineage graph to it in order;
- when computations on different partitions are independent ("narrow" dependencies), no inter-machine communication is required after the first read: a worker pipelines the series of transformations over the input stream.

This is already more efficient than MapReduce: data flows directly from one transformation into the next; MapReduce would need multiple Map+Reduce jobs, each step storing results to GFS and then reading them back.

## Wide Dependencies and the Shuffle

What about distinct()? groupByKey()? join()? reduceByKey()? These need to look not at a single partition but at data from **all** partitions, because all records with a given key must be considered together — these are the paper's "wide" dependencies, as opposed to "narrow" ones.

Wide dependencies are implemented much like MapReduce's intermediate output; the flow:

- the driver knows where the wide dependencies are (e.g. between map() and distinct(): the upstream transformation, the downstream transformation);
- after the upstream transformation, the output is split by the shuffle criterion (typically a key) into buckets in memory, one per downstream partition;
- the driver waits until the upstream transformation completes (it orchestrates this);
- each downstream worker fetches its bucket from every upstream worker — the data is now partitioned in a new way.

Wide is expensive: all the data moves across the network, and it is a barrier — all workers must wait until all are done.

## persist() and Data Reuse

What if data is re-used, e.g. links4 in our page-rank? By default it must be re-computed each time — e.g. re-read from the input file. persist() and cache() cause the data to be kept in memory for re-use. Re-using persisted data is another big advantage of Spark over MapReduce.

Because it can see the whole lineage graph, Spark can optimize too: it streams records one at a time through the sequence of narrow transformations (better locality, friendly to CPU data caches, and no need to hold an entire partition in memory); and it notices when shuffles aren't needed because the inputs are already partitioned the same way, e.g. links4.join(ranks).

## Fault Tolerance: Lineage Reconstruction

What if one machine crashes? Its memory and computation state are lost. The driver re-runs, on other machines, the transformations for the partitions the crashed machine was responsible for. Usually each machine is responsible for many partitions, so the load can be spread and re-computation is pretty fast. For narrow dependencies, only the lost partitions have to be re-executed.

What about failures where wide dependencies are involved? Re-computing one failed partition requires information from **all** partitions, so all partitions may have to re-execute from the start — even though they did not fail. To cope, Spark supports checkpoints to HDFS (like GFS): the driver then only has to recompute along the lineage from the latest checkpoint. For page-rank, perhaps checkpoint ranks every 10th iteration.

## Limitations

- Spark is geared up for batch processing of bulk data: all records are treated the same way;
- transformations are "functional" — input becomes output; there is no notion of modifying data in place.

That is also why it does not fit the stateful, low-latency applications of Lecture 18 (Ray).

## Summary

- Compared with MapReduce, Spark improves expressivity and performance at the same time.
- Giving the framework a view of the **complete dataflow** is the key: it enables both performance optimizations and failure recovery.
- The keys to performance: leave data in memory between transformations (versus MapReduce's write-to-GFS-then-read), and re-use of data kept in memory (links in page-rank).

## Connections to the Mainline Course

- **Lecture 1, MapReduce (Lab 1)**: Spark is a direct generalization of MapReduce; the workers, partitioning, and shuffle embryo you wrote in lab1 grow here into a dataflow graph of arbitrary depth. Think about where exactly your lab1 solution was "born with only two steps".
- **Lecture 3, GFS**: the input lives in HDFS — the open-source cousin of GFS, whose story is Lecture 3; GFS and MapReduce/Spark were designed as one combination.
- **Lectures 6 and 8, Raft and linearizability**: that line of systems tolerates failures with **replicas** and provides strong consistency; Spark tolerates failures with **re-computation**, prioritizes throughput, and offers no transactional semantics. The same word "fault tolerance" sits at two ends of the design space.
- **Lecture 18, Ray**: the Ray paper calls itself a modern version of MapReduce/Spark; the lineage idea is inherited — neither copies intermediate data, both trade re-computation for fault tolerance, and Ray only refines the unit of reconstruction down to the future.

## Paper Reading Guide

- The RDD abstraction: the transformation vs action distinction is the key to the whole paper — only actions like collect() and count() trigger execution; everything else just builds the lineage graph.
- Section 3.2.2 of the paper has a simplified version of the page-rank code; read it against the source version used in this lecture.
- Narrow vs wide dependencies (shuffle and barriers) are the key to both execution and fault tolerance: narrow dependencies pipeline, and after a failure only the lost partitions re-execute; wide dependencies shuffle, and a failure may force everyone to re-execute — checkpoints exist for exactly this.
- Read Figure 2 (where the driver sits) and Figure 3 (the lineage graph) alongside this page; think it through: why does "the loop does not create a cycle in the lineage graph" matter so much for fault tolerance?
