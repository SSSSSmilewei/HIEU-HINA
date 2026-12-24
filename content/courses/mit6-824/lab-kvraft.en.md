# Official Local Lab 4: Fault-tolerant Key/Value Service

> This page follows the official MIT 6.5840 materials (© MIT), lightly edited. For internal study use only.

## Goals and Background

In this lab (numbered Lab 4 on the official lab page: Fault-tolerant Key/Value Service) you will build a fault-tolerant key/value storage service on top of the Raft library you wrote in the previous lab. To clients, the service looks similar to the single-server key/value store of Lab 2: clients interact through a Clerk, which implements the Put and Get methods with the same semantics as Lab 2 — Puts are at-most-once, and the Puts/Gets together must form a linearizable history.

The difference is that the service is no longer a single server but a set of servers that use Raft to maintain identical databases. Your key/value service should continue to process client requests as long as a majority of the servers are alive and can communicate, in spite of other failures or network partitions. After this lab, you will have implemented all parts of the Raft interaction diagram — Clerk, Service, and Raft — with your own hands.

Providing linearizability is relatively easy for a single server. It is harder once the service is replicated: all servers must choose the same execution order for concurrent requests, must avoid replying to clients using state that isn't up to date, and must recover after a failure in a way that preserves all acknowledged client updates. Those three requirements are the real subject of this lab.

The lab has three parts:

- In Part A, you implement a replicated-state machine package, rsm, using your Raft implementation; rsm is agnostic of the requests that it replicates.
- In Part B, you implement a replicated key/value service using rsm, but without snapshots.
- In Part C, you wire in the snapshot implementation from Raft Lab 3D, which allows Raft to discard old log entries.

You should review the extended Raft paper, in particular Section 7 (but not Section 8 — you are not asked to implement the read-only optimization). For a wider perspective, have a look at Chubby, Paxos Made Live, Spanner, ZooKeeper, Harp, Viewstamped Replication, and Bolosky et al. — real-world systems in exactly this family. The official page's final piece of advice: start early.

## Architecture

The official lab splits the service into layers, and understanding who lives where and talks to whom is the most important preparation before you start coding:

- Clerk (the client library): clients call Put/Get through it; it is in charge of finding which kvserver is the current Raft leader, and retries on a different server when it guesses wrong.
- kvserver (the key/value server): each server has an associated rsm/Raft peer; the Put/Get RPC handlers hand operations to rsm.Submit() for replication.
- rsm (the replicated-state-machine layer): a thin layer sitting between the service and Raft. Submit() calls raft.Start() to put the operation in the Raft log; a reader goroutine keeps reading the applyCh, hands committed operations to the service to execute, and routes results back to the Submit() calls still waiting.
- Raft (your previous lab's work): replicates operations to a majority and commits them in the same order on every peer.

To replicate itself with rsm, the service must implement the StateMachine interface defined in rsm, whose core is the DoOp() method: it takes a committed operation (argument and return type are both any), executes it, and hands the result back. rsm knows nothing about what it replicates — the Part A tester uses it to replicate "increment one integer"; in Part B, your key/value service is the service implementing StateMachine.

In the official wording, the sequence of events for a client request is:

1. The client sends a request to the service leader.
2. The leader calls rsm.Submit() with the request.
3. rsm.Submit() calls raft.Start() with the request, and then waits.
4. Raft commits the request and sends it on all peers' applyChs.
5. On each peer, the rsm reader goroutine reads the request from the applyCh and passes it to the service's DoOp().
6. On the leader, the reader goroutine hands the DoOp() return value to the Submit() goroutine that originally submitted the request.
7. Submit() returns that value as its own result to the client.

The official notes also say: you should not need to add any fields to Raft's ApplyMsg, or to Raft RPCs such as AppendEntries, but you are allowed to do so. The skeleton code lives in src/kvraft1, with the rsm package in src/kvraft1/rsm; the files you mainly modify are kvraft1/client.go and kvraft1/server.go. You may re-use your Lab 2 code (e.g., copying from kvsrv1/client.go), but it is not a requirement.

## Implementation Steps

### Part A: the replicated state machine (rsm)

- What to do: implement a reader goroutine that reads the applyCh in src/kvraft1/rsm/rsm.go, together with the rsm.Submit() function.
- What the officials require: Submit() should wrap each client operation in an Op structure along with a unique identifier, call raft.Start(), then wait until the operation has committed and been executed, and return the result of executing it (the value returned by DoOp()). If raft.Start() indicates that this peer is not the Raft leader, Submit() should return rpc.ErrWrongLeader.
- Suggested approach: on the leader, two things happen at once — several server goroutines have called Start() and are waiting for results, while the reader goroutine keeps receiving newly committed operations. Use the unique identifier in Op to match "operations appearing on the applyCh" with "Submit() calls still waiting", and route results back through a channel. You must also handle the window where leadership is lost just after Start(): watch for Raft's term changing, or for a different request showing up at the index Start() returned, and return ErrWrongLeader in that case. An ex-leader partitioned off by itself may wait indefinitely — any client in the same partition cannot reach a new leader either, so waiting until the partition heals is fine.
- How to check yourself: get all the 4A tests passing on a clean, reliable network first, and learn to read the statistics printed after Passed.

```
$ cd src
$ make RUN="-run 4A" rsm1
```

### Part B: key/value service without snapshots

- What to do: implement the Clerk and kvserver in kvraft1/client.go and kvraft1/server.go; each kvserver has an associated rsm/Raft peer, and the replicas maintain identical key/value databases.
- What the officials require: the Clerk sends Put/Get RPCs to the kvserver whose Raft is the leader, retrying on a different kvserver if it sends to the wrong one or cannot reach it; if the operation commits, the leader replies to the Clerk with the result, and if it fails to commit (say, the leader was replaced), the server reports an error and the Clerk retries elsewhere. The kvserver's Put()/Get() RPC handlers submit operations through rsm.Submit(); as rsm reads commands from the applyCh it invokes the DoOp() you implement, which applies the operation to the database. Every Get must also go through the Raft log — the official text explicitly says you don't have to implement the Section 8 read-only optimization, and that a server not part of a majority must not complete a Get, so that it does not serve stale data. Each Clerk.Put() must result in just a single execution for a particular version number; if the reply to a retried Put is lost, return ErrMaybe. The official text also advises adding locking from the start, because avoiding deadlocks sometimes affects overall design; the tester runs your code with the race detector by default.
- Suggested approach: you can copy your client code straight from Lab 2's kvsrv1/client.go, then add the logic of remembering which kvserver turned out to be the leader and trying it first — skipping a full leader hunt on every RPC matters for the speed tests. On the server side, wrap each Put/Get in an Op and submit it; first make TestBasic4B pass with no dropped messages and no failures, then work up to retries, partitions, and restarts.
- How to check yourself: reliably pass all the 4B tests — passing once does not count.

```
$ cd src
$ make RUN="-run 4B" kvraft1
```

### Part C: key/value service with snapshots

- What to do: make kvserver and rsm cooperate with Raft to save space: when the persisted log grows too long, write the service state into a snapshot in the persister, so that a rebooting server no longer replays the whole log.
- What the officials require: the tester passes maxraftstate to StartKVServer(), which passes it to rsm; it indicates the maximum allowed size of your persistent Raft state in bytes (including the log, but not including snapshots). rsm should compare it against rf.PersistBytes(); whenever the Raft state size approaches this threshold, save a snapshot by calling Raft's Snapshot(), obtaining the snapshot contents from the kvserver through the Snapshot() method of the StateMachine interface. If maxraftstate is -1, you do not have to snapshot. When a server restarts, it should read the snapshot with persister.ReadSnapshot() and, if its length is greater than zero, pass it to the StateMachine's Restore(). Capitalize all fields of structures stored in the snapshot — GOB encoding only exports capitalized fields. You must also teach rsm to handle applyCh messages that contain snapshots.
- Suggested approach: the official text asks you to think about when rsm should snapshot and what should be included beyond just the server state. This part is good at flushing out latent bugs in your Raft and rsm; after every Raft change, go back and re-run the full Lab 3 test suite.
- How to check yourself: pass the 4C tests (TestSnapshotRPC4C, TestSnapshotSize4C, TestSnapshotRecover4C, etc.), and make sure 4A, 4B, and the Lab 3 tests still pass.

```
$ cd src
$ make RUN="-run 4C" kvraft1
```

## Local Testing

The evaluation commands are wrapped in make targets, which internally run go test -v -race with a -run filter; you can also run go test -race directly inside the kvraft1 directory to hammer on one misbehaving test.

- Reading the output: after each Passed, the numbers are the real time in seconds, the number of peers, the number of RPCs sent (including client RPCs), and the number of key/value operations executed.
- Time budget: the officials consider 400 seconds of real time and 700 seconds of CPU time a reasonable amount for the full lab. If you are far over, suspect your own retry storms or lock granularity before blaming the machine.
- Failure signals: signal: killed usually means the tester timed out; a linearizability check complaint means your history isn't linearizable; a race-detector report means some shared variable lacks locking, and must be fixed.
- Not a failure: occasionally you will see "linearizability check timed out, assuming history is ok" — the checker itself timed out and assumed the history was fine; this is not a test failure.
- Run repeatedly: the partition and restart tests are somewhat random, and the officials require you to pass reliably — run the same suite several times before drawing conclusions.

## Common Pitfalls

- Leadership lost mid-flight: a successful Start() does not mean the operation will commit. Submit() must notice the term changing, or a different request landing at the index Start() returned, and return ErrWrongLeader so the Clerk can retry elsewhere — not wait until nightfall.
- Get bypassing the log: answering a Get straight from the local map serves stale data — an ex-leader or a lagging replica both hold "old state", and linearizability breaks on the spot. The officials say to Submit() every Get into the log too.
- Duplicate execution: network retries may cause the same Put to execute twice. At-most-once requires a single execution per version number; if the reply to a retried Put is lost, return ErrMaybe and tell the client "uncertain" honestly.
- Forgetting locks: the officials suggest designing locking in from the start; the race detector is on by default, and a reported race should not be ignored.
- Lowercase snapshot fields: GOB only serializes capitalized fields; sneak a lowercase field into a snapshot structure and data goes "mysteriously missing" after a restart. The official wording: capitalize all fields of structures stored in the snapshot.
- Waiting while holding a lock: Submit() holds a lock while waiting for its result, while the reader goroutine needs the same lock to deliver it — the classic deadlock recipe. Wait on a channel, and keep locks scoped to the few genuinely shared fields.
- The linearizability bottom line: an operation that starts after a previous one has finished must observe its effects, and re-sent requests must execute at most once; guarding only against "stale reads" is not enough. These two invariants are exactly what the 4B tests grade.
- Regressing Raft: Part C often sends you back to your Raft code. After every change, re-run all Lab 3 tests plus 4A/4B — don't fix here and break there.
