# Lecture 9: ZooKeeper

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

## Overview

Today's reading is "ZooKeeper: Wait-free Coordination for Internet-scale Systems" by Patrick Hunt, Mahadev Konar, Flavio P. Junqueira, and Benjamin Reed (2010 USENIX Annual Technical Conference).

Today's lecture considers ZooKeeper from two angles:

- a simpler foundation for fault-tolerant applications;
- an example use of Raft-like replication.

ZooKeeper is very widely used, so it is worth paying attention. Etcd, another popular coordination service, is influenced by ZooKeeper's design.

The paper's main contribution is the detailed design of a storage system specialized for fault-tolerant, high-performance configuration management: watches, sessions, the choice of consistency, and the specific semantics of the operations. It builds on existing work such as Chubby and Paxos, and much of what is interesting for us is the underlying idea — one can obtain fault tolerance by keeping the critical state in fault-tolerant storage while running the computation in ordinary (non-fault-tolerant) servers.

## Fault Tolerance Without Replicating the Computation

If we wanted to make a fault-tolerant service like the MapReduce coordinator, we could replicate it with Raft, and that would be OK! But building directly on Raft is hard: a replicated state machine is awkward to program — everything has to be framed as events, committed, and only then executed. Is there a simpler way?

You can think of state machine replication (Raft) as replicating the computation; the state is replicated only as a side-effect. Can we have fault tolerance without replicating the computation? Yes! Use an ordinary non-replicated server, and have that server keep its state in a fault-tolerant storage service. When the server crashes, a new server is started and reads the state back from the storage.

ZooKeeper is designed to be exactly that required fault-tolerant storage. The MapReduce coordinator can then be written in ordinary straight-line code: it writes its state updates to ZooKeeper, much like saving in a file.

What might the MapReduce coordinator store in ZooKeeper?

- the coordinator's IP address, the set of jobs, the status of tasks, the set of workers, and the task assignments;
- the data in ZooKeeper is updated on each change (but the big data itself lives in GFS, not ZooKeeper);
- workers can read the coordinator's IP address, and maybe even the task assignments, from ZooKeeper.

This is MapReduce using ZooKeeper for "configuration management": keeping track of a collection of servers, and helping servers find each other.

What if the MapReduce coordinator fails? We were not replicating it on a backup coordinator server — but we don't need one! Just pick any computer, start the MapReduce coordinator software on it, and have it read the state from ZooKeeper. The new coordinator can pick up where the failed one left off. This makes a lot of sense in a big cloud, where it is easy to allocate a replacement server.

## The Challenges

The plan above raises several challenges:

- failure detection (of the MapReduce coordinator);
- election (just one MapReduce coordinator at a time — no split brain!);
- recovering and repairing state from ZooKeeper (the old MapReduce coordinator might have been in the middle of updating it);
- dealing with the possibility that the old MapReduce coordinator is still alive and active!;
- performance.

ZooKeeper helps with all of these.

## ZooKeeper's Architecture

ZooKeeper's servers are arranged much like Raft: there is a ZK leader, ZK followers, and clients that talk to them. The ZK leader is Raft-like: Raft-like log, commit, replicated execution and state. (ZooKeeper's own replication protocol is ZAB, an atomic broadcast system with leader election built in, much like Raft.)

The ZK leader chooses the order for incoming writes and assigns each one a ZXID; all followers execute the writes in the same order. ZK followers execute client reads (reads are not sent to the ZK leader). For now, we'll treat ZooKeeper itself as a black box.

## The Data Model

ZooKeeper's data model (Figure 1 in the paper) is a file-system-like tree of znodes. Each znode has a name, content, children, and a path name; the names and the hierarchy help different applications avoid interfering with each other. Each znode also has a version number, which will matter for the conditional setData() below.

There are three types of znodes:

- regular
- ephemeral
- sequential: the znode's name plus a sequence number

## The API

The operations (Section 2.2 of the paper):

```
s = openSession()
create(s, path, data, flags)
    exclusive -- fails if path already exists
exists(s, path, watch)
    watch=true asks for notification if path is later created/deleted
getData(s, path, watch) -> data, version
setData(s, path, data, version)
    if znode.version = version, then update
    (same version scheme as Lab 2)
getChildren(s, path, watch)
```

An operation raises an exception if the ZK server says it has terminated the session, so that the application won't continue on without knowing.

The ZooKeeper API is designed for synchronization and concurrent access:

- exclusive znode creation: exactly one of a set of concurrent create() calls returns success;
- getData()/setData(x, version) supports mini-transactions;
- sessions and ephemeral znodes help cope with client failure;
- sequential znodes create order among multiple clients;
- watches avoid costly polling.

## Example: Coordinator Election

Here is the paper's "Simple Lock" (Section 2.4), used as a MapReduce coordinator election:

```
s = openSession()
while true:
    if create(s, "/mr/c", ephemeral=true):
        // we won this election and are now coordinator
        setData(s, "/mr/ip", ...)
        setData(s, "/mr/...", ...)
        ...
        break
    else if exists(s, "/mr/c", watch=true):
        // we lost this election
        wait for watch event
```

Three features of the API make this work:

- exclusive create: if multiple clients concurrently attempt to create the same path, only one will succeed;
- ephemeral znode: coordinator failure automatically lets a new coordinator be elected;
- watch: potential replacement coordinators can wait without polling.

If our candidate loses the election, it sets a watch on /mr/c and waits. When the coordinator's ephemeral znode disappears — because ZooKeeper expired the coordinator's session — the watch fires, and the while loop tries the create again.

What do we want if the elected coordinator fails?

- elect a replacement;
- cope with a crash in the middle of updating state in ZooKeeper;
- cope with the possibility that the coordinator *didn't* fail!

Even though /mr/c looks like a lock, the possibility of coordinator failure makes the situation different from, say, a Go sync.Mutex.

## Client Failure and Sessions

What does ZooKeeper do when a client (e.g., the MapReduce coordinator) fails? When the client fails, it stops sending keep-alive messages to ZooKeeper. With no keep-alives, the ZK leader times out and terminates the session.

On session termination, the ZK leader deletes the session's ephemeral znodes *and* ignores further requests from that session (the ephemeral deletions are A-linearizable ZK operations). Now a new MapReduce coordinator can elect itself. The session and the ephemeral znode together act as a lease; the client tags each of its requests with its session ID, which is how ZooKeeper knows which session to expire and which znodes to delete.

## Crash Recovery: the "ready" Znode

What if the MapReduce coordinator crashed while updating state in ZooKeeper? This is crash recovery, related to database logging, and it requires care. The simplest arrangement is that the MapReduce coordinator stores all its information in a single ZooKeeper znode — individual setData() calls are atomic (all-or-nothing with respect to failure).

What if the MapReduce coordinator stores state in multiple znodes? Use the paper's "ready" znode scheme (Section 2.3): delete "ready"; update the znodes; create "ready". A newly elected MapReduce coordinator can then tell whether an update was partial. Workers only act on the data while "ready" exists, so they never observe a half-updated set of znodes. The scheme looks like this:

| Leader | Worker |
|---|---|
| `delete(s, "ready")` | |
| `setData(s, z1)` | |
| `setData(s, z2)` | `if exists("ready", watch=ready):` |
| `create(s, "ready")` | `read z1`, then `read z2` |

A better scheme: write an entirely new set of znodes, then update a znode that indicates which set is current. All three of these approaches end with a "single committing write".

## Fencing: When the Old Coordinator Is Still Alive

What if the old coordinator is alive and thinks it is still the coordinator — but ZooKeeper has decided that it is dead and has deleted its ephemeral /mr/c znode, and a new coordinator has been elected? Will two computers think they are the coordinator? This could happen.

Can the old coordinator still modify state in ZooKeeper? This cannot happen! When ZooKeeper times out a client's session, two things happen atomically: ZooKeeper deletes the client's ephemeral nodes, and ZooKeeper stops listening to the session — it will reject all operations. So the old coordinator can no longer modify or read data in ZooKeeper. If it tries, its client ZooKeeper library will raise an exception, forcing the client to realize it is no longer the coordinator.

Assuming the application stores all state in ZooKeeper, this prevents the deposed winner from interfering with the new one.

"Fencing" is a term for ignoring requests from a client declared dead, even if it is actually alive.

## The Failure-Detector Pattern

This illustrates an important pattern in distributed systems: a single entity (here ZooKeeper) decides which computers are alive or dead — a "failure detector". It may not be correct, e.g. if the network drops messages, but everyone obeys its decisions. Agreement is more important than being right, in order to avoid split brain.

But the possibility of being wrong means that we need to fence — hence ZooKeeper's session termination.

## Designing for Performance

ZooKeeper is optimized primarily for read/watch performance; write performance is secondary. The design has three main parts:

1. Many ZK follower servers; clients are spread over them for parallelism. A client sends all its operations to its own ZK follower. The ZK follower executes reads locally, from its replica of the ZK data, to avoid loading the ZK leader; it forwards only writes to the ZK leader.
2. Watch, not poll: the ZK follower (not the ZK leader) keeps the watch information.
3. Clients of ZooKeeper can launch asynchronous operations: send a request; the completion notification is delivered to the code separately (unlike an RPC). A client can launch many operations without waiting, and ZooKeeper processes async operations efficiently in a batch — fewer messages, fewer disk writes.

The client library numbers the asynchronous operations, and ZooKeeper executes them in that order — e.g. update a bunch of znodes, then create the "ready" znode.

## A-Linearizability and Wait-Freedom

A ZooKeeper client can have many asynchronous requests outstanding at once. By the rules of ordinary linearizability, such overlapping requests would be concurrent and could be executed in any order; ZooKeeper instead guarantees to execute each client's requests in the order the client sent them. The paper calls this A-linearizability — asynchronous linearizability. It is what makes the "bunch of updates then create ready" pattern safe: no one can observe "ready" before the writes that precede it in the client's stream.

The title of the paper mentions wait-freedom: a wait-free implementation guarantees that any process can complete any operation in a finite number of steps, regardless of the execution speeds of the other processes. No ZooKeeper API call is defined in a way that would require one client to wait for another; watches are factored out into a separate notification mechanism, and clients can synthesize more complex blocking abstractions (the paper's locks and barriers) out of atomic test-and-set updates plus watches.

## What a ZooKeeper Read May Not See

A ZooKeeper read may not see the latest completed writes, since the client's follower may be behind (not in the write's majority). A committed write only needs a majority: a follower outside that majority may not have received the write yet — though the leader does try hard to keep the followers up to date, so a follower is usually only a few writes behind. When is it OK for reads not to see recent writes?

- data merely displayed to humans;
- read-only data;
- data that can be checked, e.g. a GFS chunk-server.

When is it not OK?

- read-modify-write, e.g. to increase a counter;
- when a group of items needs to be consistent.

ZooKeeper does provide some guarantees for reads:

- every client sees writes appear in the same order (by ZXID);
- a client read sees all of its own previous writes (so a follower may have to delay a read);
- a client's reads move only forward in time (by ZXID), even if the client switches ZK followers.

This is called "client FIFO order", and it is good enough for the examples above.

Why is it OK to respond with slightly out-of-date data? Even if ZooKeeper guaranteed fresh results as of the moment it executed the read, those results could easily be out of date by the time the reply arrived at the client — some other client might send a write just after ZooKeeper replied. For a typical use — a MapReduce worker that registers itself and watches a directory of task assignments — hearing about a new assignment a little late doesn't matter.

The situation where these read semantics can cause trouble is when different clients compare notes: client C1 might perform a read and see a new value, and after that client C2 might perform a read and see an older value. This cannot happen in a linearizable system, but it can happen with ZooKeeper.

## Implementation Details

Some implementation details related to performance:

- Data must fit in memory, so reads are fast (no need to read disk). So you can't store huge data in ZooKeeper.
- ZooKeeper logs writes to disk, so committed updates aren't lost in a crash or power failure. This hurts performance; batching can help throughput.
- Periodically, ZooKeeper writes complete snapshots to disk, so it can truncate the on-disk log. The "fuzzy" technique allows snapshotting concurrently with write operations.

About those "fuzzy" snapshots: a server writes the snapshot from its in-memory database while writes continue, so a snapshot does not correspond to one specific point in the log. After a reboot, ZooKeeper replays the log entries from the point at which the snapshot started, and the replay fixes the snapshot into a consistent state. This is safe because the leader logs each client operation as an idempotent transaction — a sequential create(), for example, is logged as a transaction that already names the assigned sequence number. If the log were replayed naively over a snapshot that already contains znode "x7", the create could produce a second znode "x8"; idempotence is what prevents that.

## Performance

Figure 5 of the paper shows throughput. Overall, ZooKeeper can handle tens of thousands of operations per second. Is this a lot? Enough? Questions worth asking while reading the graph:

- Why do the lines go up as they move to the right?
- Why does the performance at 0% reads go down as the number of servers increases?
- Why does the "3 servers" line change to be the worst at 100% reads?
- What might limit the 0%-read point to about 20,000? (Each operation is a 1000-byte write...)

What about latency? Why might we care about latency, and what's a good target? Table 2 / Section 5.2 implies 1.3 milliseconds (1 / 776) for a single worker (client) waiting after each write request.

Where might the 1.3 milliseconds come from — disk writes? communication? computation? (How can it be this fast, given mechanical disk rotation times? A 7200 RPM disk takes about 4 milliseconds for half a rotation, longer than the reported latency; the reading FAQ admits this is a puzzle — faster storage or a battery-backed write cache would explain it.) And why only ~2000 requests per second rather than Figure 5's 20,000?

A useful yardstick from the reading FAQ: three ZooKeeper servers process about 21,000 writes per second, while a typical 6.5840 Raft with three servers commits on the order of tens of operations per second with a mechanical disk — maybe hundreds per second with an SSD.

How long does it take to recover from a ZK server failure? Is this an important consideration? Figure 8 shows what happens: leader failure causes a pause for timeout and election — visually, on the order of a few seconds. Follower failure causes only a brief decrease in total throughput.

Why not a long pause for follower failure? And what are the likely tradeoffs and obstacles for leader recovery time?

## ZooKeeper's Legacy and Shortcomings

ZooKeeper has been very successful: it is a good foundation for building fault-tolerant applications. See ZooKeeper's Wikipedia page for a list of projects that use it.

Areas where it could be improved:

- too bad reads aren't linearizable;
- sessions are pretty blunt; it might be better to have per-znode leases;
- it is not easy to shard: the znode tree has no obvious places to slice, and sessions are global;
- multi-znode transactions would be nice.

See etcd and Consul for other design decisions in the same design space.

## Paper Reading Guide

- Focus on Section 2: the data model (znodes, version numbers, ephemeral and sequential znodes), the operation semantics (exclusive create, versioned setData, watches), and the recipes the API is designed to support (locks, the "ready" znode, barriers).
- Pay close attention to the consistency guarantees in Section 2.3: writes are linearizable, but reads are only guaranteed "client FIFO order" (A-linearizability). Think about how this trade-off buys read/watch performance: followers serve reads locally while the leader orders writes by ZXID.
- Sessions and ephemeral znodes act as a lease: on session expiration ZooKeeper atomically deletes the session's ephemeral znodes and ignores any further requests from that session — this is what makes fencing work.
- Read the evaluation (Section 5: Figure 5, Table 2, Figure 8) with the questions above in mind: where do throughput and latency come from, and what happens when a ZooKeeper server fails?
