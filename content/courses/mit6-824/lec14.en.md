# Lecture 14: Optimistic Concurrency Control (FaRM)

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

## Why Are We Reading About FaRM?

There are three reasons to read FaRM. First, it is another take on the classic combination of transactions, replication, and sharding — and this is still an open research area: there is no settled answer yet for how a distributed transaction system should look. Second, it is a serious case study of optimistic concurrency control, a style of concurrency control quite different from the locking we saw with two-phase commit. Third, it shows how to exploit the huge performance potential of RDMA NICs.

## The Overall Setup

Everything runs in one data center. A configuration manager, using ZooKeeper, chooses the primaries and backups. The data is sharded with primary/backup replication:

```
P1 B1
P2 B2
...
```

The system can recover as long as at least one replica of each shard survives; that is, f+1 replicas tolerate f failures. FaRM also has transaction clients, and it runs them in the servers themselves. The transaction code acts as the two-phase-commit Transaction Coordinator (TC). A transaction may read and write objects on any number of shards, which is why a distributed commit protocol — and the TC that runs it — is needed at all.

## The Goal: Millions of Distributed Transactions per Second

The goal is millions of distributed transactions per second. That means the time budget for a single transaction is tens of microseconds. This is very challenging! At traditional per-message RPC costs, even a two- or three-message protocol would blow the whole budget by itself; as we will see, FaRM has to re-engineer almost every layer of the stack to fit inside it.

## How FaRM Gets High Performance

How do they get such high performance?

- sharding the data over many servers (90 in the evaluation)
- the data must fit in total RAM (so there are no disk reads)
- non-volatile RAM (so there are no disk writes)
- one-sided RDMA (fast cross-network access to RAM)
- fast user-level access to the NIC
- a transaction and replication protocol that exploits one-sided RDMA

## Non-Volatile RAM (NVRAM)

FaRM's writes go to RAM, not to disk — that eliminates a huge bottleneck. A RAM write takes 200 ns, a hard-drive write takes 10 ms, and an SSD write takes 100 µs (ns = nanosecond, ms = millisecond, µs = microsecond). But RAM loses its content in a power failure! RAM is not persistent by itself.

Why not just write to the RAM of f+1 machines, to tolerate f failures? That might be enough if failures were always independent — after all, the chance of f+1 machines failing at the same moment is tiny. But a power failure is not independent — it may strike 100% of the machines!

So FaRM's design for power failures is this:

- there are batteries in every rack, which can run the machines for a few minutes;
- the power hardware notifies the software when main power fails;
- the software halts all transaction processing;
- the software writes FaRM's RAM to SSD; this may take a few minutes;
- then the machine shuts down;
- on re-start, FaRM reads the saved memory image back from the SSD.

That is what FaRM means by "non-volatile RAM". The batteries exist precisely to cover power failures; other kinds of failures are not covered this way.

What if a crash prevents the software from writing the SSD — for example a bug in FaRM or the kernel, or a CPU/memory/hardware error? FaRM copes with single-machine crashes by using replication. Crashes (other than power failure) must be independent!

Summary: NVRAM eliminates the persistence write bottleneck, leaving the network and the CPU as the remaining bottlenecks.

## Why the Network Is Often a Performance Bottleneck

FaRM assumes a single data center, so speed-of-light delays are low. But the CPU cost of network data handling is often large! The usual setup for RPC over TCP over a LAN looks like this:

```
app                       app
---                       ---
socket buffers            buffers
TCP                       TCP
NIC driver                driver
NIC  -------------------- NIC
```

Lots of expensive CPU operations are involved: system calls, copying messages, interrupts, and context switches. Each message pays a tax of a system call on the send side, an interrupt on the receive side, copies through socket buffers, and often a context switch. The result is slow: it is hard to build an RPC facility that can deliver more than a few 100,000 messages per second. Wire bandwidth (for example, 10 gigabits/second) is rarely the limit for a short RPC; per-packet CPU costs traditionally limit performance for small messages.

## Kernel Bypass and RDMA

FaRM uses two networking ideas: kernel bypass and RDMA.

Kernel bypass: the application interacts directly with the NIC — there are no system calls and no kernel. The NIC DMAs data into and out of user RAM. The FaRM software polls the DMA areas to check for incoming messages, and the NIC polls the DMA areas to check for outgoing messages. Because both sides poll shared memory, interrupts are eliminated: a poll costs a few instructions, and the CPU and NIC never interrupt each other. (In the lecture's diagram: the FaRM user program, the CPU cores, the DMA queues, and the NIC.)

RDMA (remote direct memory access): a remote NIC directly reads or writes memory. The sender provides a memory address, and the remote CPU is not involved at all! This is "one-sided RDMA". A one-sided read fetches an entire cache line, atomically — a reader never sees half of one. RDMA NICs use a reliable protocol, with ACKs. One server's throughput is 10+ million operations per second (Figure 2), and the latency is 5 microseconds (from their NSDI 2014 paper).

Performance would be amazing if clients could directly access database records on the servers via one-sided RDMA!

## Combining One-Sided RDMA with Replication and Transactions

But how do we combine one-sided RDMA with replication and transactions? The protocols we have seen so far require active server participation — for example, to check and set locks, to check leases, or to indicate when data is safely persisted. They are not immediately compatible with one-sided RDMA. In a one-sided operation only the two NICs are involved: no code on the target machine runs at all, so there is nothing on the target that could check a lock or a lease.

## Optimistic Concurrency Control

There are two classes of concurrency control for transactions:

- Pessimistic (two-phase locking): wait for the lock on the first use of an object, and hold it until commit/abort. Conflicts cause delays.
- Optimistic: read objects without locking, and don't install writes until commit. The commit "validates" to see whether other transactions conflicted. If valid: commit the writes. If invalid: abort. This is called Optimistic Concurrency Control (OCC).

FaRM uses OCC. The reason: OCC lets FaRM read using one-sided RDMA reads, so the server needn't actively participate in reads. Under pessimistic locking, the server would have to be involved in every read — grant the lock, check the lease — which conflicts with one-sided RDMA. Under OCC, reads just happen without anyone's permission; only the commit needs the servers' help. How does FaRM's OCC validate? We'll look at Figure 4 in a minute.

## The FaRM Transaction API

The FaRM transaction API, simplified:

```
txCreate()
o = txRead(oid)  -- RDMA
o.f += 1
txWrite(oid, o)  -- purely local
ok = txCommit()  -- Figure 4
```

What's an oid? It is a ⟨region #, address⟩ pair. The region number indexes a mapping to [primary, backup1, ...]. The target RDMA NIC uses the address directly to read RAM. So an oid is really a "which machines hold this object, and where in their RAM does it live" pair: the region number names the replicas, and the address tells their NICs where to point.

The server memory layout: servers hold regions, each of which is an array of objects. The object layout is a header with a version number, and a lock flag in the high bit of the version number — sharing a header word lets the primary test the lock and check the version in one atomic instruction. For each other server there is an incoming log and an incoming message queue; senders write via RDMA, and the local FaRM reads them by polling. All of this lives in non-volatile RAM — that is, it is written to SSD on a power failure.

## Figure 4: The Transaction Execution / Commit Protocol

Let's consider the steps in Figure 4 one by one. We'll focus on concurrency control, not fault tolerance.

Execute phase. The TC (the client) reads the objects it needs from the servers — including the records that it will write — using one-sided RDMA reads, without locking. This is the optimism in Optimistic Concurrency Control. The TC reads even the objects it plans to write, because its writes are buffered locally: to compute x = x + 1 it must first fetch the current x. The TC remembers the version numbers, and buffers its writes locally.

Now the TC commits. There are two big goals:

- atomic distributed commit — all writes or none;
- serializability — as if the transaction ran entirely before or after every other transaction.

LOCK is the first message in the commit protocol. The TC sends it to the primary of each written object, using RDMA to append to its log at each primary. The LOCK record contains the oid, the version number the transaction read, and the new value. The LOCK is now logged in the primary's NVRAM, so it will survive a power failure. The LOCK message is both a write-ahead log entry and an RPC request to the primary — the same bytes serve as durable log record and as request, because the log is written by one-sided RDMA.

What does the primary do on receipt of a LOCK? The FaRM software polls the incoming logs in RAM and sees our LOCK. If the object is locked, or the version number differs from what the transaction read, it sends a "no" reply to the TC. Otherwise it sets the object's lock flag and replies "yes" — but it does not yet modify the data! The lock check, the version check, and setting the lock are atomic, using an atomic compare-and-swap instruction; the "locked" flag is the high-order bit in the object's version number. The atomicity matters in case another CPU is also processing a LOCK, or a client is reading the object with RDMA.

The TC waits for all LOCK reply messages. If any reply is "no", the transaction aborts: the TC appends ABORT to the primaries' logs so that they can release the locks, and txCommit() returns "no".

Let's ignore VALIDATE and COMMIT-BACKUP for the moment. At this point the primaries need to know the TC's decision.

The TC appends COMMIT-PRIMARY to the primaries' logs. The TC waits only for the RDMA hardware acknowledgement (ack), not for the primary to process the log entry; the hardware ack means the record is safe in the primary's NVRAM. Note the asymmetry: LOCKs are processed by the primaries' CPUs, but COMMIT-PRIMARY needs only the NIC's hardware ack — the primary may apply the write whenever it gets around to its log. The TC then returns "yes" from txCommit().

When the primary processes the COMMIT-PRIMARY in its log, it copies the new value to the object's memory, increments the object's version number, and clears the object's lock flag.

The commit point is when the first COMMIT-PRIMARY is written, since at that point the transaction's results can be revealed. Before that point, the transaction could still be aborted without anyone having seen its effects; after it, the writes are on their way to being visible.

## An Example: Two Concurrent Increments of x

Suppose T1 and T2 both want to increment x, that is, x = x + 1. What results does serializability allow — that is, what outcomes are possible if the transactions ran one at a time?

- x = 2, with both clients told "success";
- x = 1, with one client told "success" and the other "aborted";
- x = 0, with both clients told "aborted".

Any serializable execution must end in one of these three states — in particular, "both succeed and x = 1" (a lost update) is not allowed.

In the timing diagrams below, Rx0 means "read x, and the value seen is 0", Lx means "send the LOCK for x", Vx means "VALIDATE x", and Cx means "send the COMMIT-PRIMARY".

What if T1 and T2 are exactly in step?

```
T1: Rx0  Lx  Cx
T2: Rx0  Lx  Cx
```

What will happen?

Or T2 may lag a little, so that its LOCK arrives after T1's lock and commit:

```
T1:    Rx0  Lx  Cx
T2: Rx0          Lx  Cx
```

Or T2 may start only after T1 has committed:

```
T1: Rx0  Lx  Cx
T2:             Rx0  Lx  Cx
```

The intuition for why FaRM's OCC provides serializability is that it checks "was the execution the same as running one at a time?" If there was no conflicting transaction, the versions won't have changed. If there was a conflicting transaction, one or the other will see a lock or a changed version number. Concretely: whichever transaction's LOCK or VALIDATE arrives second will see either the other's lock flag or its version number having moved.

## VALIDATE: An Optimization for Read-Only Objects

What about VALIDATE in Figure 4? It is an optimization for objects that the transaction only reads. VALIDATE is a one-sided RDMA read that re-fetches the object's version number and lock flag; if the lock is set, or the version number changed since the read, the TC aborts. VALIDATE does not set the lock, and is thus faster than a LOCK+COMMIT pair. For an object the transaction doesn't write, LOCK+COMMIT would be overkill: the transaction doesn't need to lock what it isn't going to write, it only needs to check that what it read is still valid.

Here is the classic test example for transactions. x and y are initially zero:

```
T1:
  if x == 0:
    y = 1
T2:
  if y == 0:
    x = 1
```

Running T1 then T2 yields y = 1, x = 0. Running T2 then T1 yields x = 1, y = 0. Aborts could leave x = 0, y = 0. But serializability forbids x = 1, y = 1.

Suppose T1 and T2 run simultaneously:

```
T1:  Rx  Ly  Vx  Cy
T2:  Ry  Lx  Vy  Cx
```

What will happen? The LOCKs will both succeed! The VALIDATEs will both fail, since the lock bits are both set. So both transactions abort — which is OK.

How about this interleaving:

```
T1:  Rx  Ly  Vx      Cy
T2:  Ry          Lx  Vy  Cx
```

T1 commits, and T2 aborts, since T2's Vy sees T1's lock or a higher version. But we can't have *both* V's before the other's L, so VALIDATE seems correct in this example. And it is fast: one one-sided VALIDATE read rather than LOCK+COMMIT writes.

A purely read-only FaRM transaction uses only one-sided RDMA reads: no writes, no log records, no locking. Very fast!

## Fault Tolerance

What about fault tolerance? Suppose some computers crash and don't reboot. The most interesting case is that the TC and some primaries crash — but we assume one backup from each shard survives.

The critical issue is this: if a transaction was interrupted by a failure, and a client could have been told that the transaction committed, or a committed value could have been read by another transaction, then the transaction must be preserved and completed during recovery. In other words, recovery has an absolute rule: once a transaction's results may have become visible, it must be completed — you can never "un-commit".

Look at Figure 4 again. A committed write might be revealed as soon as the first COMMIT-PRIMARY is sent, since the primary writes the new value and unlocks. So by that point, all of the transaction's writes must be on all f+1 replicas of all relevant shards. The good news: LOCK and COMMIT-BACKUP achieve this. LOCK tells all primaries the new value(s); COMMIT-BACKUP tells all backups the new value(s). The TC doesn't send COMMIT-PRIMARY until all LOCKs and COMMIT-BACKUPs complete. The backups may not have processed their COMMIT-BACKUPs yet, but the records are already in their NVRAM logs.

Similarly, the TC doesn't return to the client until at least one COMMIT-PRIMARY is safe in a primary log. Without the COMMIT-PRIMARY, the risky case is this: the TC replies "yes" to the application after the COMMIT-BACKUPs (before COMMIT-PRIMARY), and then the TC and all backups fail. Now the only evidence left is the LOCK records. But even a complete set of LOCK records doesn't tell us whether the TC committed — maybe the TC aborted due to a failed VALIDATE! Writing the COMMIT-PRIMARY handles the risk, because the TC's decision will survive f failures of any shard: there is one shard with a full set of COMMIT-BACKUP and COMMIT-PRIMARY records, any of which is evidence that the TC decided to commit. (Translator's note: the original notes say "the primary decided to commit" here; per the protocol, the decision is the TC's, and the commit records are its durable evidence.)

## Does FaRM Fall Short of Perfection?

FaRM is very impressive — but does it fall short of perfection? Each of the following is a place where the design traded something away for speed:

- It works best if there are few conflicts, due to OCC.
- The data must fit in total RAM.
- Replication is only within a datacenter (no geographic distribution).
- The data model is low-level; you would need, for example, an SQL library on top.
- It requires somewhat unusual RDMA and NVRAM hardware.

## How Does FaRM Differ from Spanner?

Both systems shard, replicate, and use two-phase commit (2PC) for transactions. They picked opposite bottlenecks to attack: Spanner attacks wide-area network delay, FaRM attacks CPU costs.

Spanner focuses on coping with network delay due to geographic replication: Paxos tolerates delay, and TrueTime lets them read from local replicas. Performance: a read/write transaction takes 10 to 100 ms (Tables 3 and 6).

FaRM focuses on reducing CPU costs: RDMA, direct NIC access, and NVRAM to avoid disk writes. RDMA leads them to Optimistic Concurrency Control (OCC). Performance: 58 microseconds for simple transactions (Section 6.3, Figure 7) — that is, 100 times faster than Spanner.

## Summary

- Super high speed distributed transactions.
- The hardware is exotic (NVRAM and RDMA), but may be common soon.
- FaRM uses OCC for speed, and to allow fast one-sided RDMA reads.

## Paper Reading Guide

- Focus on Section 4 and Figure 4: the LOCK → VALIDATE → COMMIT-BACKUP → COMMIT-PRIMARY sequence, and why the commit point is the first COMMIT-PRIMARY. Both the concurrency-control argument and the fault-tolerance argument live in this figure.
- Watch how one-sided RDMA drives the design: reads are lock-free one-sided reads; LOCK and COMMIT are RDMA appends to NVRAM logs; VALIDATE is a one-sided read. The FAQ stresses that RDMA-based messaging eliminates the interrupts, system calls, data copies, and context switches that make traditional RPC slow.
- Understand the NVRAM trick: batteries plus an SSD flush on power failure. The FAQ argues that FaRM wouldn't make sense without non-volatile RAM, because one-sided log writes like COMMIT-BACKUP would not persist across power failures; writing every log update to SSD would cost about 100 µs per write instead of a few microseconds.
- Keep the limitations in mind (from the lecture and the FAQ): OCC produces aborts under conflict; the data must fit in RAM; the design is single-datacenter; the API is low-level; the hardware is special.
