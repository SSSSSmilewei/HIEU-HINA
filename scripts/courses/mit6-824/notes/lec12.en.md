# Lecture 12: Spanner

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

## Why Spanner?

Today's paper is Google's Spanner (OSDI 2012). It was unusually ambitious for its time: it set out to provide wide-area distributed transactions and consistent wide-area replication, that is, correct transactions over data spread across data centers around the world.

The paper's neat ideas are the following:

- Two-phase commit over Paxos.
- Read-only transactions without locking, via Snapshot Isolation.
- Read-only reads from the local replica, but fresh.
- Synchronized time for external consistency.

Spanner is used a lot inside Google. It has also been influential outside of Google; for example, CockroachDB follows the same design.

What was the motivating use case? Google's F1 advertising database (Section 5.4 of the paper). Previously the data was sharded over many MySQL and BigTable databases, which was awkward. F1 needed:

- Synchronous replication over data centers, so that data survives the failure of an entire data center (a failure zone).
- Cross-shard transactions.
- External consistency / linearizability / serializability.
- Automatic re-sharding.

The F1 workload is dominated by read-only transactions (Table 6 in the paper) — a fact that will drive most of Spanner's design.

## Basic Organization

The basic organization looks like this:

```
Datacenter A:
    "clients" are web servers, e.g. for gmail
    data is sharded over multiple servers:
        a-m
        n-z
Datacenter B:
    has its own local clients
    and its own copy of the data shards:
        a-m
        n-z
Datacenter C:
    same setup
```

Replication is managed by Paxos, with one Paxos group per shard. This Paxos is similar to Raft — replicas, a leader, a quorum, a log. The replicas of each group sit in different data centers, which hopefully fail independently.

Why this arrangement?

- Sharding allows huge total throughput via parallelism: many shards, each with its own servers, can process requests at the same time.
- Replicas at different data centers cope with whole-site failures: even if an entire data center goes down, the data is still served from the others.
- Paxos requires only a majority, so it tolerates slow or distant replicas.
- Clients can read a local replica — fast!

What are the challenges? Entirely local read-only transactions pose some problems:

- Can we have multi-record read-only transactions without locking?
- Data on the local replica may not be fresh, if that replica was not in the Paxos majority.

In addition, a transaction may involve multiple shards, and therefore multiple Paxos groups.

Spanner treats read/write and read-only transactions differently.

## Read/Write Transactions

First, read/write transactions. Here is an example read/write transaction, a bank transfer:

```
BEGIN
  x = x + 1
  y = y - 1
END
```

We don't want any read or write of x or y sneaking in between our two operations. And after the commit finishes, all reads should see our updates.

The summary: two-phase commit (2PC) with Paxos-replicated participants. We are omitting timestamps for now, and this protocol is for read/write transactions, not read-only ones. The diagram (C is the client, A and B are the two shard leaders, TC is the transaction coordinator):

```
1. C sends Rx, Ry to A, B.
2. A, B update lock tables.
3. C commits, sends Wx Wy to A and B.
4. A, B log prepare.
5. A, B send "yes" to TC.
6. TC logs commit.
7. TC sends commit to A, B, C.
8. A, B update tables, release locks.
```

Walking through the protocol:

- The client sends each read to the Paxos leader of the relevant shard (Section 2.1). Each shard first acquires a lock on the relevant record; it may have to wait. There is a separate lock table per shard, kept in the shard leader. Read locks are not replicated via Paxos, so a leader failure leads to an abort.
- The client keeps its writes private until commit.
- When the client commits (Section 4.2.1), it chooses a Paxos group to act as the two-phase-commit Transaction Coordinator (TC), and sends the writes to the relevant shard leaders.
- Each written shard leader acquires or upgrades the lock(s) on the written record(s), logs a "prepare" record via Paxos to replicate the lock and the new value, and tells the TC it is prepared — or tells the TC "no" if it crashed and lost its lock table.
- The Transaction Coordinator decides commit or abort, logs the decision to its group via Paxos, and tells the participant leaders and the client the result.
- Each participant leader logs the TC's decision via Paxos, performs the writes (the values were already logged during the commit), and releases the transaction's locks.

Some points about the design so far, just for read/write transactions:

- Locking (two-phase locking) ensures serializability.
- 2PC is widely hated because it blocks with locks held if the TC fails. Replicating the TC with Paxos solves this problem!
- Read/write transactions take a long time: inter-data-center messages, synchronous disk writes. Tables 4 and 6 in the paper suggest 10 ms to 100 ms.
- But there is lots of parallelism — many clients, many shards — so total throughput can be high if the system is busy.

## Read-Only Transactions

Now for read-only (r/o) transactions. These can involve multiple reads, from multiple shards. Table 6 shows that 99.9% of transactions are read-only! So we want to make them fast, even at the expense of read/write transactions. But they must still be strictly serializable.

Spanner eliminates three big costs for read-only transactions:

- No two-phase commit, no transaction manager, no locks (!). This avoids the slow inter-data-center message to the Paxos leader, and avoids forcing read/write transactions to wait via locks.
- Reads come from local replicas, again to avoid Paxos and cross-data-center messages. Note that the local replica may not be up to date!
- Tables 3 and 6 show that this read-only cleverness yields 10x lower latency than read/write transactions. This is a big deal.

How can Spanner be correct despite cutting these corners? The correctness constraints on read-only transactions are:

- Serializable: the same results as if the transactions were executed one-by-one, even though they may actually execute concurrently. That is, a read-only transaction must essentially fit between the read/write transactions — it must see all writes from prior transactions and nothing from subsequent ones — even though it is concurrent with read/write transactions, and without locking!
- Externally consistent (== linearizable == "strict" serializability): if T1 completes before T2 starts, T2 must see T1's writes. "Before" here refers to real (wall-clock) time. This must hold even though T2 doesn't know about T1, may be in a different data center, and takes no locks.

## Why Not Just Read the Latest Committed Values?

Why not have read-only transactions just read the latest committed values? Suppose there are two bank transfers, and a transaction that reads both balances:

```
T1:  Wx  Wy  C
T2:                 Wx  Wy  C
T3:             Rx             Ry
```

We want T3 to see both of T2's writes, or neither. We want all of T3's reads to occur at the *same* point relative to T1 and T2. (Locking would fix this: T3's Rx would force T2 to wait in Wx...)

## Snapshot Isolation

The idea is Snapshot Isolation (SI):

- The database stores multiple versions for each record, each labeled with a time, called a "time-stamp".
- A write adds a new version; it does not overwrite.
- Every transaction is assigned a time-stamp.
- All of a read/write transaction's writes get the transaction's time-stamp.
- A read-only transaction's reads see versions as of its time-stamp: the record version with the highest time-stamp less than the transaction's.

Here is our example with Snapshot Isolation:

```
                x@10=9         x@20=8
                y@10=11        y@20=12
  T1 @ 10:  Wx  Wy  C
  T2 @ 20:                 Wx  Wy  C
  T3 @ 15:             Rx             Ry
```

"@ 10" indicates the time-stamp. Now both of T3's reads will be served from the @10 versions. T3 won't see T2's write, even though T3's read of y occurs after T2. Now the results are serializable: T1, then T3, then T2 — the same as if the transactions were executed serially in time-stamp order.

Why is it OK for T3 to read the *old* value of y, even though there is a newer value? T2 and T3 are concurrent, so external consistency allows either order. Remember: a read-only transaction needs to read values as of its own timestamp, and must *not* see later writes.

The nice payoff: T3 can get transactional (serializable) reads without any locking! This reduces communication and blocking of read/write transactions. The cost, so far, is storing multiple versions for Snapshot Isolation.

## Safe Time: Reading From a Lagging Local Replica

There is still a problem: what if T3 reads x from a replica that hasn't seen T1's write — because that replica wasn't in the Paxos majority?

The solution is replica "safe time":

- Paxos leaders send writes in timestamp order.
- Before serving a read at time 20, a replica must see a Paxos write for a time greater than 20. Then it knows it has seen all writes numbered less than 20.
- So the replica may have to delay its response to a read. It must also delay if there are prepared-but-uncommitted read/write transactions (Section 4.1.3).
- Thus read-only transactions can read from the local replica — usually fast.

## What If Clocks Are Not Correct?

The remaining problem: what if clocks are not correct? How can Spanner ensure external consistency for read-only transactions? First, what goes wrong if clocks aren't correct:

- A read-only transaction's TS is too large: its TS will be higher than replica safe times, and reads will block. This is correct but slow — the delay is increased by the amount of clock error.
- A read-only transaction's TS is too small: the transaction will miss writes that committed before the read-only transaction started, since its low TS will cause it to use old versions of records. This violates external consistency!
- A read/write transaction's TS is too large: old writes may seem to a read-only transaction like the latest data.
- A read/write transaction's TS is too small: new writes may seem old to a read-only transaction, and be ignored.

Here is an example of the problem when a read-only transaction's TS is too small:

```
r/w T1 @ 10:         Wx2 C
r/o T2 @  5:                   Rx?
```

("C" for commit.) This would cause T2 to read the version of x from before T1. But T2 started after T1 committed in real time, so external consistency requires that T2 see x=2. So we need a way to deal with incorrect clocks!

What goes wrong with computer clocks?

- The absolute time is never quite right — offset.
- The tick rate varies, and is never exactly right — drift.

You can ask a better clock what time it is: correct your offset, and measure and compensate for drift. But comparisons still have error, due to variable communication delays.

Google's time reference system (Section 5.3) is a tree of time sources — UTC(USNO), GPS satellites, time masters, and servers — queried periodically over the network. There is uncertainty due to network delays, and drift between queries.

## TrueTime

TrueTime is Google's answer:

- The time service yields a TTinterval = [earliest, latest]. The correct time is somewhere in the interval, with high probability.
- The interval width is computed from measured network delays, measured clock drift, and the time since the last synchronization.
- Figure 6: the intervals are usually less than 1 millisecond, but sometimes 10+ ms.
- So server clocks aren't exactly synchronized. But there are some useful guarantees: a time greater than `latest` is guaranteed to be in the future, and a time less than `earliest` is guaranteed to be in the past.

## Commit Wait and External Consistency

How does Spanner ensure that if read/write T1 finishes before read-only T2 starts, then TS2 > TS1? That way T2's snapshot reads see T1's writes, and the results are externally consistent. There are two rules for read/write transactions (Section 4.1.2):

- Start rule: TS = TT.now().latest, when the commit begins. This is the time-stamp that will be written into the database records.
- Commit wait: before releasing locks or replying to the client, delay until TS < TT.now().earliest. This guarantees that TS *is* in the past.

And one rule for read-only transactions (Sections 4.1.4 and 4.2.2):

- TS = TT.now().latest, and read that version (really, the version with the highest timestamp less than TS). The TS is guaranteed *not* to be in the past.

Here is the earlier example, updated with intervals and commit wait. The scenario is that T1 finishes, then T2 starts, and T2 must see T1's writes — that is, we need TS1 < TS2:

```
             TS1=10
             [1,10]     [11,20]
r/w T1:        C..........W
                               TS2=15
                               [5,15]
r/o T2:                          Rx
```

"C" is the start of the commit, and "W" is the end of the commit wait. The assumption is that T2 starts after T1 finishes, so that T2 needs to see T1's writes.

Why does commit wait provide external consistency for read-only transactions?

- We are given that T1 finishes before T2 starts. Commit wait means TS1 is guaranteed to be in the past.
- After the commit wait: TS1 is guaranteed to be in the past, and TS2 = TT.now().latest is guaranteed to be in the future.
- So TS2 > TS1, and T2 will see T1's writes.

Why does this matter? I change my password, wait for the change to finish, then log in via another data center. External consistency guarantees that I'll encounter my new password.

Why does a read/write transaction use TS = TT.now().latest? The above reasoning actually allows any TS that commit-wait forces into the past. But suppose there are sequential read/write transactions, T3 and, after it, T4. We must have TS3 < TS4, so that a read-only transaction that sees T4's writes also sees T3's. The same reasoning as for read-only transactions will cause TS4 to be greater than TS3. So all read/write transactions use TS = TT.now().latest.

## More Generally

More generally:

- Snapshot Isolation gives you serializable read-only transactions. Timestamps set an order, and snapshot versions implement consistent reads at a timestamp: a transaction sees all writes from lower-TS transactions, and none from higher-TS ones.
- Synchronized time plus commit wait yields external consistency, even among transactions at different data centers.
- Safe time allows reading from local replicas that might lag.

Why is all this useful? Fast read-only transactions:

- Read from local replicas!
- No locks!
- Thus the 10x read-only vs read/write latency improvement in Table 3 (and Table 6).

Although:

- Read-only transaction reads may pause due to safe time, while the local replica catches up.
- Read/write transaction commits pause in Commit Wait.
- An accurate (small-interval) TrueTime minimizes these delays. (This is The Question.)

## Summary

To summarize:

- It is rare to see deployed systems offer distributed transactions over geographically distributed data.
- Spanner was a surprising demonstration that it can be practical.
- The timestamping scheme is the most interesting aspect.
- Spanner is widely used within Google, is a commercial Google service, and has been influential.

Next lecture: chain replication, which is simpler than Raft/Paxos.

## Paper Reading Guide

- Focus on the three key ideas: two-phase commit run over Paxos-replicated participants (Sections 2.1 and 4.2.1), so a failed coordinator doesn't block with locks held; snapshot isolation for lock-free read-only transactions (Section 4.1); and synchronized TrueTime plus commit wait for external consistency (Sections 3 and 4.1.2).
- Work through the FAQ's example of how TrueTime bounds time uncertainty from the round-trip of a time query, and the commit-wait argument for why a read-only transaction that starts after a read/write transaction finishes is guaranteed to see its writes.
- Follow the steps of a read/write transaction commit in Section 4.2.1: the client picks a coordinator, each shard leader takes locks and Paxos-logs a prepare record with a prepare timestamp, the coordinator picks a timestamp at least TT.now().latest and greater than all prepare timestamps, waits out commit wait, then commits.
