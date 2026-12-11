# Lecture 3: GFS

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

The paper for this lecture is *The Google File System*, by Sanjay Ghemawat, Howard Gobioff, and Shun-Tak Leung (SOSP 2003).

## Why Are We Reading This Paper?

The GFS paper is a "classic": it describes one of the first distributed file systems for data-center applications such as large MapReduce jobs. It touches on many themes of 6.5840 — parallel performance, fault tolerance, replication, and consistency. It is a good systems paper, with details that run from the applications all the way down to the network, and it is a successful real-world design.

GFS has since been replaced at Google by a system called Colossus, with the same overall goals but improvements in master performance and fault tolerance. In addition, many applications within Google have switched to more database-like storage systems such as BigTable and Spanner. Much of the GFS design lives on in HDFS, the storage system for the Hadoop open-source MapReduce.

## Important Distributed System Ideas

GFS is a showcase for ideas that recur throughout this course:

- Build fault-tolerant applications using fault-tolerant storage.
- Sharding.
- Primary-backup replication protocol.
- Leases to ensure just one primary.
- Checksums for detecting faulty hardware and software.
- Sacrifice consistency for performance and simplicity.

## GFS Context

Many Google services needed a big, fast, unified storage system — MapReduce, the crawler, the indexer, log storage and analysis. The system was shared among multiple applications, e.g. crawl, index, analyze. It had to provide huge capacity, huge performance, and fault tolerance. Two caveats, though: GFS was meant just for internal Google use, and it was aimed at batch big-data performance, not interactive use.

## GFS Overview

The system has 100s or 1000s of clients (e.g. MapReduce worker machines), 100s of chunkservers, each with its own disk, and one coordinator.

## The Capacity Story

Big files are split into 64 MB chunks. Each file's chunks are striped/sharded over the chunkservers, so a file can be much larger than any one disk. Each chunk is stored in a Linux file.

## The Throughput Story

Clients talk directly to the chunkservers to read and write data. If lots of clients access different chunks, the result is huge parallel throughput — for reads as well as writes.

## The Fault Tolerance Story

Each 64 MB chunk is stored (replicated) on three chunkservers. Client writes are sent to all of a chunk's copies, while a read just needs to consult one copy.

## Reading a File: The Steps

What are the steps when client C wants to read a file?

1. C sends the file name and offset to the coordinator (CO), if it hasn't already cached them. The CO has a file name -> array-of-chunk-handles table, and a chunk handle -> list-of-chunkservers table.
2. The CO finds the chunk handle for that offset.
3. The CO replies with the chunk handle plus the list of chunkservers.
4. C caches the handle and the chunkserver list.
5. C sends its request to the nearest chunkserver, with the chunk handle and offset.
6. The chunkserver reads from the chunk file on disk and returns the data to the client.

Clients only ask the coordinator where to find a file's chunks, and they cache the name -> chunk handle info. The coordinator does not handle data, so it is (hopefully) not heavily loaded.

## What About Writes?

For a write, the client knows which chunkservers hold the replicas that must be updated. How should we manage the updating of a chunk's replicas?

## A Bad Replication Scheme

Here is a scheme that is *not* what GFS does: the client sends the update to each replica chunkserver, and each chunkserver applies the update to its own copy.

What can go wrong? Two clients may write the same data at the same time — that is, "concurrent writes". The chunkservers may see the updates in different orders, and the risk is that, later, two clients may read different content.

## Primary/Secondary Replication

The idea behind GFS's actual scheme is primary/secondary replication (also called primary/backup). For each chunk, one server is designated as the "primary". Clients send write requests just to the primary, and the primary alone manages the interactions with the secondary servers. (Some designs send reads just to the primary, some also to the secondaries.)

The primary chooses the order for all client writes, and tells the secondaries — with sequence numbers — so that all replicas apply writes in the same order, even for concurrent client writes. There are still many details to fill in, and we'll see a number of variants in the upcoming papers.

## Writing a File: The Steps (Figure 2)

What are the steps when C wants to write a file at some offset? This is the paper's Figure 2.

1. C asks the CO about the file's chunk at that offset.
2. The CO tells C the primary and the secondaries.
3. C sends the data to all of them (just temporary...), and waits for all replies (?).
4. C asks the primary P to write.
5. P checks that its lease hasn't expired.
6. P writes its own chunk file (a Linux file).
7. P tells each secondary to write (copying the temporary data into the chunk file).
8. P waits for all secondaries to reply, or times out; a secondary can reply "error", e.g. out of disk space.
9. P tells C "ok" or "error".
10. C retries from the start if there was an error.

## What May a Client Read After a Failed Write?

Replicas may return different data. The primary P updated its own state, but secondary S1 did not (failed? slow? network problem?). If client C1 reads from P while client C2 reads from S1, they will see different results!

Such a departure from ideal behavior is an "anomaly". In a non-replicated system this couldn't happen — the data can be *inconsistent*. Note: a successful write does not lead to inconsistency.

## The Result of Concurrent Writes

Clients break writes that span chunks into two writes. Suppose C1 writes records x and y into chunk offsets 0 and 1, and C2 writes records a and b at offsets 0 and 1. A possible state of the replicas then (with no errors at all) is [a y]: x was overwritten by a, and b was overwritten with y — x and b are lost!

## GFS Solution: Atomic Record Append

GFS's answer is atomic record append: the primary picks the offset, and pads if the record spans chunks. For the case above, the result is some interleaving of [a, b, x, and y] — no data is lost, though there are "empty" areas due to padding.

Note that the client doesn't determine where its data is in the file: the primary picks the offset, and the append returns the offset where the client's record was written. Note also that this requires changing applications to use append instead of write.

## What May a Client Read After a Failed Append?

After a failed record append, a reading client may:

- Read from a backup that has the record.
- Read from a backup that didn't apply the append — a hole.
- Read from a backup that recorded both the initial and the retried append — duplicate records.

## Consistency

Consistency is the set of guarantees a storage system offers to applications. GFS's consistency is complex (Table 1 of the paper):

- If the primary tells the client that a write succeeded, and no other client is writing the same part of the file, all readers will see the write — "defined".
- If concurrent writes to the same part of a file all succeed, all readers will see the same content, but maybe a mix of the writes — "consistent". E.g. C1 writes "ab", C2 writes "xy", and everyone might see "xb".
- If the primary doesn't tell the client that the write succeeded, different readers may see different content, or none — "inconsistent".

## Why Are These Anomalies OK?

The GFS designers only intended to support a certain subset of their own applications, written with knowledge of GFS's behavior — probably mostly single-writer files and Record Append. Writers could include checksums and record IDs in their records, and readers could use them to filter out junk and duplicates. Later commentary by Google engineers suggests that it might have been better to make GFS more consistent (see the interview in the Retrospective section below).

## What Might Better Consistency Look Like?

There are many possible answers; the trade-off is between being easy-to-use for client application programmers and easy-to-implement for storage system designers. Maybe the goal is to mimic local disk file behavior. Perhaps:

- Atomic writes: either all replicas are updated, or none, even under failures.
- A read sees the latest write.
- All readers see the same content (assuming no writes).

We'll see more precision later in the course.

## Crash Handling

Let's think about how GFS handles crashes of the various entities in the system.

### A Client Crashes While Writing

Either it got as far as asking the primary to write, or it didn't.

### A Secondary Crashes Just as the Primary Asks It to Write

Three things can happen:

1. The primary may retry a few times; if the secondary revives quickly with its disk intact, it may execute the primary's request, and all is well.
2. The primary gives up, and returns an error to the client. The client can retry — but why would the write work the second time around?
3. The coordinator notices that a chunkserver is down (it periodically pings all the chunkservers), removes the failed chunkserver from all chunk-handle lists, perhaps re-replicates to maintain 3 replicas, and tells the primary the new secondary list.

### Re-replication Can Take a Long Time

Re-replication after a chunkserver failure may take a long time, since a chunkserver failure requires re-replicating all of its chunks. With an 80 GB disk and a 10 MB/s network, a full copy takes an hour or two. So the primary probably retries for a while, and the coordinator lets the system operate with a missing chunk replica before declaring the chunkserver permanently dead. How long to wait before re-replicating? Too short: wasted copying work if the chunkserver comes back to life. Too long: more failures might destroy all copies of the data.

### What If a Primary Crashes?

The failed chunkserver is removed from all chunk-handle lists. For each chunk for which it was primary, the coordinator waits for the lease to expire, then grants the lease to another chunkserver holding that chunk.

## What Is a Lease?

A lease is permission to act as primary for a given time (60 seconds). The primary promises to stop acting as primary before the lease expires, and the coordinator promises not to change primaries until after the expiration. There is a separate lease per actively written chunk.

## Why Are Leases Helpful?

The coordinator must be able to designate a new primary if the present one fails. But the coordinator cannot distinguish "primary has failed" from "primary is still alive but the network has a problem". What if the coordinator designates a new primary while the old one is still active? Then there are two active primaries: C1 writes to P1, C2 reads from P2 and doesn't see C1's write! That's called "split brain", and it's a disaster.

Leases help prevent split brain: the coordinator won't designate a new primary until the current one is guaranteed to have stopped acting as primary.

## What If the Coordinator Crashes?

There are two strategies. First, the coordinator writes its critical state to its disk: if it crashes and reboots with the disk intact, it re-reads the state and resumes operations. Second, the coordinator sends each state update to a "backup coordinator", which also records it to disk; the backup can take over if the main coordinator cannot be restarted.

## What Must the Coordinator Save to Disk?

What information must the coordinator save to disk to recover from crashes?

- The table mapping file name -> array of chunk handles.
- The table mapping chunk handle -> current version number.

What about the list of chunkservers for each chunk? A rebooted coordinator asks all the chunkservers what they store. A rebooted coordinator must also wait one lease time before designating any new primaries.

## Some Open Questions

The lecture deliberately leaves some questions for you to think about:

- Who or what decides the coordinator is dead, and chooses a replacement? The paper does not say. Could the coordinator replicas ping the coordinator, and automatically take over if there is no response?
- Suppose the coordinator reboots and polls the chunkservers. What if a chunkserver has a chunk, but it wasn't a secondary — i.e. the current primary wasn't keeping it up to date? The coordinator remembers the version number per chunk on disk, and increments it each time it designates a new primary for the chunk. Each chunkserver also remembers its version number per chunk. When a chunkserver reports to the coordinator, the coordinator compares version numbers, and only accepts the chunk if it has the current version.
- What if a client has cached a stale (wrong) primary for a chunk?
- What if the reading client has cached a stale server list for a chunk?
- What if the primary crashes before sending an append to all secondaries? Could a secondary that *didn't* see the append be chosen as the new primary? Is it a problem that the other secondary *did* see the append?

## What Would Strict Consistency Take?

What would it take to have no anomalies at all — strict consistency, i.e. all clients see the same file content? It's too hard to give a real answer, but here are some of the issues:

- All replicas should complete each write, or none — an "atomic write". Perhaps tentative writes until all replicas promise to complete it? Don't expose a write until all have agreed to perform it!
- The primary should detect duplicate client write requests.
- If the primary crashes, some replicas may be missing the last few operations; they must sync up.
- Clients must be prevented from reading from stale ex-secondaries.

You'll see solutions to all of these in Labs 2, 3, and 4!

## Can GFS Break Its Guarantees?

Are there circumstances in which GFS will break its guarantees — e.g. a write succeeds, but subsequent readers don't see the data?

- All coordinator replicas permanently lose state (permanent disk failure): reads will fail.
- All chunkservers holding the chunk permanently lose their disk content: reads will fail.
- CPU, RAM, network, or disk yields an incorrect value: the checksum catches some cases, but not all. A read may report "success" but yield the wrong data! The errors above were "fail-stop", but this is a "byzantine" failure.
- Time is not properly synchronized, so leases don't work out: there may be multiple primaries, and a write might go to one while a read goes to the other. Again a read may report "success" but yield the wrong data — a byzantine failure.

## Performance (Figure 3)

GFS delivers large aggregate throughput for reads. Figure 3 reports 94 MB/sec total for 16 clients + 16 chunkservers, or 6 MB/second per client. Is that good? A single disk's sequential throughput was about 30 MB/s, and one NIC about 10 MB/s. The system was close to saturating the inter-switch link's 125 MB/sec (1 Gbit/sec), so multi-client scalability is good. Table 3 reports 500 MB/sec for cluster A, which was a lot.

Writes to different files came in lower than the possible maximum; the authors blame their network stack (but give no detail). Concurrent appends to a single file are limited by the server that stores the last chunk. And it's hard to interpret these numbers after 15 years — e.g. how fast were the disks?

## Retrospective

A retrospective interview with the GFS engineers ([GFS: Evolution on Fast Forward](https://queue.acm.org/detail.cfm?id=1594206)) describes what went wrong as GFS grew:

- File count was the biggest problem: the eventual numbers grew to 1000x those in Table 2! The metadata became hard to fit in the coordinator's RAM, and the coordinator's scanning of all files and chunks for garbage collection was slow.
- 1000s of clients put too much CPU load on the coordinator.
- Coordinator fail-over was initially manual, taking 10s of minutes — too long.
- Applications had to be designed to cope with GFS's semantics and limitations, which was more painful than expected.

BigTable is one answer to the many-small-files problem, and Colossus apparently shards the coordinator data over many coordinators (see [A peek behind Colossus, Google's file system](https://cloud.google.com/blog/products/storage-data-transfer/a-peek-behind-colossus-googles-file-system)).

## Summary

GFS is a case study of performance, fault tolerance, and consistency, specialized for MapReduce applications. The good ideas:

- A global cluster file system as universal infrastructure.
- Separation of naming (coordinator) from storage (chunkserver).
- Sharding for parallel throughput.
- Huge files and chunks to reduce overheads.
- A primary to choose the order for concurrent writes.
- Leases to prevent split brain.

The not-so-great parts:

- Single coordinator performance: it ran out of RAM and CPU.
- Chunkservers not very efficient for small files.
- Lack of automatic fail-over to a coordinator replica.
- Maybe the consistency was too relaxed.

## Paper Reading Guide

- Read Sections 2.4 and 2.5 closely: how clients ask the master (the paper's name for the coordinator) for chunk locations and then talk directly to the chunkservers, and why 64 MB chunks keep the master's metadata small and enable huge transfers — at what cost for small files.
- Study Section 2.7 and Table 1: the "defined / consistent / undefined / inconsistent" file-region states, and how the write steps of Section 3.1 (Figure 2) produce each of them.
- Follow Section 3.1's lease mechanism (60-second initial timeout, extended via HeartBeat) as the way GFS guarantees a single primary, and Section 3.3's atomic record append: its append-at-least-once semantics can leave padding and duplicate records, which applications filter out with checksums and unique record IDs (see the official FAQ).
- Pay attention to the machinery that keeps replication honest: chunk version numbers for stale replica detection (Section 4.5), checksums over every 64 KB block (Section 5.2), and what the master must persist (the operation log, Section 2.6.3); then skim the measurements of Section 6 to judge the "94 MB/sec" and "500 MB/sec" claims.
