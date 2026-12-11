# Lecture 9: Distributed Computing Using Spark

> This page is a bilingual study guide written by the HIANA association based on the official CS149 syllabus topics (Kayvon Fatahalian and Kunle Olukotun, Stanford) and the CMU 15-418 lecture slides. Course material © Stanford University and Carnegie Mellon University; this write-up is for non-commercial study within the association only and may not be redistributed.

A single machine's memory and disk have an end: at TB-to-PB scale, one box can neither hold the data nor chew through it, so computation moves to a cluster. But a cross-machine message costs microseconds and may vanish — multicore experience does not transfer verbatim. This lecture follows the Spark line: how to express data-parallel work as pipelines of transformations over immutable datasets, letting the framework move the computation next to the data and recompute whatever gets lost.

## From One Machine to a Cluster: Move the Code, Not the Data

The most expensive resource on a cluster is not compute, it is **hauling data**. Shipping a function (a few KB) to the machine that holds the data and hauling TBs of data (tens of minutes at best) to the machine that holds the function differ by orders of magnitude — the first principle of distributed computing is **move the computation to the data**. A sense of scale: 1 TB of input spread over 100 machines, each reading its disk sequentially at 100 MB/s, takes this long just to scan once:

$$
\frac{10^{12}\ \text{B}}{100 \times 100\ \text{MB/s}} = 100\ \text{s}
$$

The same disk alone would need 10,000 seconds — parallel reading is the first performance a distributed system buys you. MapReduce (2004) established the model: map → shuffle → reduce, each stage spilling intermediates to disk — inflexible in shape but famously sturdy. Spark (born in 2009 at UC Berkeley's AMPLab) keeps the idea and loosens the shape: arbitrary operator DAGs, intermediates cached in memory, fault tolerance no longer resting only on disk. Their shared keyword is **producer–consumer locality**: when a consumer's input is produced entirely by one upstream partition, both can run pipelined inside the same task without materializing the intermediate — exactly the "narrow dependency" of the next section.

## RDDs and Lineage

Spark's core abstraction is the **RDD** (resilient distributed dataset): an **immutable**, **partitioned** read-only dataset, together with the "recipe" that produced it — the lineage. Code expresses transformations (`map`, `filter`, `reduceByKey`, …) which only extend the lineage graph and do no work; an action (`count`, `saveAsTextFile`, …) triggers the actual computation — lazy evaluation. The laziness is not sloth: only by seeing the whole graph can the framework optimize globally, fuse narrow chains into pipelines, and skip materialization.

```python
lines = sc.textFile("hdfs://cluster/logs.txt")
words = lines.flatMap(lambda s: s.split())
pairs = words.map(lambda w: (w, 1))
counts = pairs.reduceByKey(lambda a, b: a + b)
counts.saveAsTextFile("hdfs://cluster/out")   # action: the job runs here
```

Immutability buys **replay**: every step of the lineage is a deterministic function, so when a partition is lost, just recompute "that one" along the lineage — re-computation replaces replicated storage, and fault tolerance costs almost nothing.

## Narrow, Wide, and Stages

The edges of the lineage graph come in two kinds. A **narrow dependency**: every partition of the child RDD depends on exactly **one** partition of the parent — `map`, `filter`, `flatMap`. A narrow chain can run pipelined inside one task with no intermediate on disk, and losing one partition is cheap to redo. A **wide dependency**: a child partition depends on **many** parent partitions — `reduceByKey`, `groupByKey`, non-co-partitioned `join`. Now all pairs with the same key must physically meet — the **shuffle**: re-partition by key, write intermediate files, cross the network, possibly spill to disk — the single biggest bulk data movement on the cluster.

| Operator | Dependency | Shuffle? |
| --- | --- | --- |
| map / filter / flatMap | narrow | no |
| mapPartitions / union | narrow | no |
| reduceByKey / groupByKey | wide | yes (re-partition by key) |
| join (not co-partitioned) | wide | yes |

The DAGScheduler walks backward from the end and cuts at wide dependencies, slicing the lineage into **stages**: between two shuffle boundaries lies a pipelineable narrow chain; inside a stage, work is split into one task per partition. A shuffle boundary doubles as a **fault-tolerance boundary**: recompute at most back to the nearest shuffle output or cached data — everything before it is a narrow chain, and the cost stays bounded.

## Executors and Scheduling

At runtime the roles split: the **driver** holds the SparkContext, turning actions into DAGs and cutting them into stages and tasks; **executors** are long-lived processes on the cluster nodes that hold partitions, run tasks, and double as the cache (`persist`). Dispatching tasks is **data-locality scheduling**: send each task to the machine that holds its partition (PROCESS_LOCAL), failing that to the same rack (NODE_LOCAL / RACK_LOCAL), and only as a last resort across racks — the same locality thinking as an OS scheduler, scaled up to the network.

## Fault Tolerance: Recompute, Don't Replicate

What happens when a node dies? MapReduce's answer: re-run timed-out tasks; intermediates live on disk, so retries suffice. Spark's answer: **recompute along the lineage**. The map-side output of a shuffle like `reduceByKey` is persisted by the writer, so a lost partition on the read side usually just re-reads; only if the shuffle output is gone too does the framework fall back to the upstream RDD partition and replay the narrow chain. Very long lineages can be truncated with an explicit checkpoint.

One sentence against MapReduce: MR spills every step to disk and fixes the shape as map-shuffle-reduce; Spark lets the DAG take any shape, keeps hot data in memory, and fuses narrow chains — the essential difference is not "a bit faster" but a programming model upgraded from "write two functions" to "compose first-order dataflow operators".

## Summary

- Move the code, not the data: hauling TBs is absurdly expensive; shipping functions is nearly free.
- An RDD is an immutable, partitioned dataset plus its lineage; transformations are lazy, actions pull the trigger.
- Narrow chains pipeline and fuse; wide dependencies trigger shuffles, and stages are cut at shuffle boundaries.
- Tasks are dispatched per (stage, partition); executors are long-lived; scheduling follows data locality.
- Fault tolerance is recompute-along-the-lineage; shuffle outputs and caches are the starting points; checkpoints truncate long chains.

Lecture 10 steps back from the cluster to the multicore chip: every core carries a private cache — how the copies stay out of each other's way is the business of cache coherence.
