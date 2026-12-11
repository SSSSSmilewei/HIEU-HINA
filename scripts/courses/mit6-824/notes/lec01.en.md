# Lecture 1: Introduction & MapReduce

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

## What Is a Distributed System?

6.5840 is a course in distributed systems engineering. A "distributed system" is a group of computers cooperating to provide a service. The back-ends of popular apps — for example, a messaging service — along with big web sites and cloud providers, are all distributed systems that you use every day.

The focus of this course is distributed *infrastructure* rather than any particular application. The pieces of infrastructure we will study are storage, transaction systems, and "big data" processing frameworks — the machinery that other software is built on.

Distributed systems are hard to build. The main sources of difficulty are:

- Concurrency: many activities are in progress at the same time, and their interleaving must still produce correct results.
- Complex interactions: the components communicate in ways that are hard to predict and hard to reason about.
- Performance bottlenecks: some component or network link eventually limits the whole system.
- Partial failure: some of the computers fail while the rest keep running.

Why are distributed systems useful? The lecture gives four reasons:

- To increase capacity via parallel processing — more machines, more total work per second.
- To tolerate faults via replication — if one machine dies, its copies keep the service alive.
- To match the distribution of physical devices, for example sensors, where the data is born far from where you would want to process it.
- To increase security via isolation — separate compartments contain the damage of a break-in.

And why take this course? Four answers:

- It is interesting — hard problems, and powerful solutions to them.
- There is big demand for people who understand this, driven by the rise of big web sites.
- It is an active research area, with important unsolved problems.
- It is challenging — the labs will take a lot of your time.

## Course Structure

The course web site is https://pdos.csail.mit.edu/6.5840. The lecturers are Frans Kaashoek and Robert Morris; the teaching assistants are Baltasar Dinis, Ayana Alemayehu, Upamanyu Sharma, Yun-Sheng Chang, Danny Villanueva, Brian Shi, Nour Massri, and Beshr Islam Bouli.

Lectures are paper discussions, together with context and lab guidance. There is one paper per lecture — research papers, some classic, some new — covering ideas, problems, implementation details, and evaluation. Please read the paper before class! The web site poses a question about each paper, and you should submit your answer before the start of the lecture. Optionally, you can also submit a question of your own for us.

There are two exams: a mid-term exam held in class, and a final exam during finals week. The exams cover papers, lectures, and labs. You must attend the exams!

The labs have two goals: a deeper grasp of some important techniques, and experience with distributed programming. The first lab is due a week from Friday, with about one lab per week after that for a while:

- Lab 1: distributed big-data framework (like MapReduce)
- Lab 2: client/server vs unreliable network
- Lab 3: fault tolerance using replication (Raft)
- Lab 4: a fault-tolerant database
- Lab 5: scalable database performance via sharding

We grade the labs using a set of tests. We give you all the tests — none are secret, so you can check your work against the real grading criteria as you go.

There is an optional final project at the end, in groups of 2 or 3. The final project substitutes for Lab 5. You think of a project and clear it with us; it involves code, a short write-up, and a demo on the last day.

A warning: debugging the labs can be time-consuming. Start early, ask questions on Piazza, and make use of the TA office hours.

## Main Topics

This is a course about infrastructure: storage, communication, and computation. A big goal of all our designs will be to hide the complexity of distribution from applications, so that an application programmer can use a cluster as easily as a single correct machine.

Topic: fault tolerance. With 1000s of servers and a big network, there are constant failures, and we'd like to hide them. "High availability" means the service continues despite failures. The big idea for achieving this is replication: if one server crashes, the system can proceed using the other replica(s).

Topic: consistency. General-purpose infrastructure needs well-defined behavior — for example, the guarantee that "read(x) yields the value from the most recent write(x)." Guaranteeing specified behavior is hard! For example, "replica" servers are hard to keep identical.

Topic: performance. A common goal is scalable throughput: N servers should yield N times the total throughput, via parallel CPU, RAM, disk, and network. Scaling gets harder as N grows, for example because of load imbalance.

Topic: tradeoffs. Fault tolerance, consistency, and performance are enemies.

Fault tolerance and consistency require communication — for example, sending data to a backup server, or checking whether cached data is up to date — but communication is often slow and hard to scale up. Many designs sacrifice consistency to gain speed: a read(x) might *not* yield the latest write(x)! That is painful for application programmers (or users), who now see a weaker contract than "one machine behaves like one correct machine." Over the semester we will see many consistency/performance design points along this spectrum.

Topic: implementation. RPC, threads, and concurrency control — plus the labs, where you build such systems yourself.

## Case Study: MapReduce

Let's talk about MapReduce (MR). It is a good illustration of 6.5840's main topics, it was hugely influential, and it is the focus of Lab 1.

The context: multi-hour computations on multi-terabyte data-sets — building a search index, or sorting, or analyzing the structure of the web, for example. These computations are only practical with 1000s of computers.

A big goal of the design was to make them easy for non-specialist programmers. The programmer just defines Map and Reduce functions — often simple sequential code — and MR manages, and hides, all aspects of distribution. MR is a framework / library; the "application" is just Map() and Reduce().

Here is an abstract view of a MapReduce job — word count:

```
Input1 -> Map -> a,1 b,1
Input2 -> Map ->     b,1
Input3 -> Map -> a,1     c,1
                    |   |   |
                    |   |   -> Reduce -> c,1
                    |   -----> Reduce -> b,2
                    ---------> Reduce -> a,2
```

The job runs in four steps:

1. The input is (already) split into M pieces.
2. MR calls Map() for each input split; each call produces a list of key/value pairs — the "intermediate" data — and each Map() call is a "task".
3. When the Maps are done, MR gathers all the intermediate values for each key, and passes each key plus its values to a Reduce call.
4. The final output is the set of key/value pairs produced by the Reduce()s.

The word-count code is short:

```
Map(d)
  chop d into words
  for each word w
    emit(w, "1")
Reduce(k, v[])
  emit(len(v[]))
```

MapReduce scales well: N "worker" computers might get you N times the throughput. Map()s can run in parallel, since they don't interact; the same is true of Reduce()s. Thus more computers mean more throughput — very nice!

At the same time, MapReduce hides much complexity: sending Map+Reduce code to servers, tracking which tasks have finished, "shuffling" intermediate data from Maps to Reduces, balancing load over servers, and recovering from crashed servers.

To get these benefits, MapReduce restricts applications:

- Only one pattern (Map -> shuffle -> Reduce).
- No interaction or state (other than via intermediate output).
- Only batch: no real-time or streaming processing.

## How a Job Runs: the Paper's Figure 1

Input and output are stored on the GFS cluster file system, because MR needs huge parallel input and output throughput. GFS splits files over many servers and many disks, in 64 MB chunks; Maps read in parallel and Reduces write in parallel. GFS replicates data on 2 or 3 servers, for fault tolerance. GFS is a big win for MapReduce.

MR writes Map() output to local disk, split into files by hash(key) mod R. Each "hash bucket" contains multiple keys, and the Map workers all hash the same way.

In the shuffle, each Reduce task processes one hash bucket. MR fetches each Reduce task's bucket from every Map worker, merges and sorts by key, and calls Reduce() for each key. Each Reduce task writes a separate output file on GFS.

The "coordinator" (the paper calls it the master) manages all the steps in a job: it tracks the state of each task and hands out tasks to worker machines.

## What Will Limit Performance?

We care about the performance limit because that limit is the thing to optimize. Is it CPU? memory? disk? network?

In 2004 the authors were limited by network speed. What does MR send over the network? Maps read their input from GFS; Reduces fetch the Map intermediate output, which is often as large as the input (for sorting, for example); and Reduces write their output files to GFS.

How fast was the paper's network (Section 5.1)? The cluster had 1800 machines connected by a two-level switched network: a root switch, a second level of switches below it, and the machines at the bottom. Each switch must have had about 42 ports (the square root of 1800). MR's shuffle requires every worker to fetch data from every other worker, and only 1/42nd of the traffic stays within a local switch — so MR's shuffle sends most of its data through the root switch. The paper's root switch carried 100 to 200 gigabits per second in total; spread over 1800 machines, that is about 55 megabits per second per machine. 55 Mbit/s is small: less than disk or RAM speed.

How does MR minimize network use? The coordinator tries to run each Map task on the GFS server that stores its input. All the computers run both GFS and MR workers, so Map input is usually read from GFS data on the local disk, not over the network. Intermediate data goes over the network just once: the Map worker writes it to local disk, and the Reduce workers read it from the Map worker disks over the network. (Storing it in GFS would require at least two trips over the network.)

How does MR get good load balance? We care because if one server has more work than the others, or is slower, then the other servers will lie idle (wasted) at the end, waiting. Ideally, MR divides the work so that all workers finish at the same time; but tasks vary in size, and computers vary in speed. The solution is many more tasks than worker machines: the coordinator hands out new tasks to workers who finish their previous tasks, so faster servers do more tasks than slower ones, and slow servers are given less work, which reduces their impact on the total time.

## Fault Tolerance

What if a worker computer crashes? We want the MR framework to hide such failures. Does MR have to re-run the whole job from the beginning? It does not: the coordinator re-runs just the failed Map()s and Reduce()s.

Now suppose MR runs a Map task twice, and one Reduce sees the first execution's output while another Reduce sees the second execution's output. Then the two Map executions had better produce identical intermediate output! Map and Reduce should be pure deterministic functions: they are only allowed to look at their arguments/input — no state, no file I/O, no interaction, no external communication, no random numbers. The programmer is responsible for ensuring this determinism.

## Other Failures and Problems

What if the coordinator gives two workers the same Map() task — perhaps because it incorrectly thinks one worker died? It will tell the Reduce workers about only one of them.

What if the coordinator gives two workers the same Reduce() task? They will both try to write the same output file on GFS! The atomic GFS rename prevents mixing; one complete file will be visible.

What if a single worker is very slow — a "straggler" — perhaps due to flakey hardware? The coordinator starts a second copy of the last few tasks.

What if a worker computes incorrect output, due to broken hardware or software? Too bad! MR assumes "fail-stop" CPUs and software.

And what if the coordinator itself crashes? The paper gives its own short answer for master failure in Section 3.3 — read it, and consider how comfortable you are with it.

## The Paper's Performance: Figure 2

Figure 2 of the paper shows a "grep"-style job processing a terabyte (1000 GB) of input on 1764 workers. The X-axis is time; the Y-axis is the total rate at which the job reads its input. The peak rate of 30,000 MB/s (30 GB/s) is huge!

Why 30,000 MB/s? That works out to 17 MB/s per worker machine — 140 megabits per second — which is more than our estimate of 55 Mbit/s of network bandwidth. The input was probably read directly from the two local GFS disks of each worker, so each disk was probably reading at about 9 MB/second.

Two questions worth pondering: why is the main period of activity about 30 seconds? And why does it take 50 seconds for the throughput to reach its maximum?

## Current Status

MapReduce was hugely influential: Hadoop, Spark, our Lab 1, and many other systems are its descendants.

It is probably no longer in use at Google. It was replaced by Flume / FlumeJava (see the paper by Chambers et al.), while GFS was replaced by Colossus (for which there is no good description) and BigTable.

Next lecture: programming — Go, threads, and RPC.

## Paper Reading Guide

- Read Section 3.1 (Execution Overview) with Figure 1 open, and follow one job end to end: M input splits, M map tasks, R partitions by hash(key) mod R, reduce workers that fetch, sort, and call Reduce(). That execution flow is the backbone that the rest of the paper hangs on.
- Focus on Section 3.3 (Fault Tolerance): how the master detects failed workers and re-executes their tasks, why completed map tasks must be re-run when a worker dies while completed reduce tasks need not, and the discussion of semantics in the presence of failures — which is where this lecture's requirement that Map and Reduce be deterministic comes from.
- Do not skip the three short sections 3.4–3.6 (Locality, Task Granularity, Backup Tasks): they are the mechanisms behind this lecture's discussion of network minimization, load balance, and stragglers.
- Read Section 5's evaluation with the lecture's numbers in hand — Section 5.1's 1800 machines and ~55 Mbit/s per machine, Figure 2's grep job reading a terabyte at 30 GB/s — and try to answer the two open questions about the 30-second plateau and the 50-second ramp-up.
