# Lecture 8: Consistency and Linearizability

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

> This lecture has no public recording; please rely on the notes and the paper.

## Today's Topic: Consistency Models

Today's topic is consistency models, specifically linearizability.

A consistency model is a specification for the relationship between different clients' views of a
service. The lecture will focus on key/value storage with network clients: given a bunch of
put/get calls, what outcomes are valid? We assume that individual operations, in isolation, are
correct.

In ordinary sequential programming, there's nothing to talk about: we expect a read to yield the
last written value.

When might there be any question about what's correct?

- A read simultaneous with a write.
- Replicas.
- Caches.
- Failure and recovery.
- Lost messages and retransmission.

Why does a storage system need an explicit consistency model? For applications, it's hard to be
correct without guarantees from the storage system — for example, a producer computes, and then
executes:

```
put("result", 27)
put("done", true)
```

while a consumer executes:

```
while get("done") == false:
    pause
v = get("result")
```

Is v guaranteed to be 27? For services, it's hard to design or optimize without a specification:
is it OK for clients to read from GFS replicas? From Raft followers?

## The Landscape of Consistency Models

There are lots of consistency models. Today: linearizability. But the course will also see:

- Eventual consistency.
- Causal consistency.
- Fork consistency.
- Serializability.

The driving force behind the choice is the tradeoff among:

- Performance.
- Simplicity.
- Fault tolerance.

## Linearizability: A Specification, and a Gold Standard

Linearizability is a specification — a requirement for how a service must behave — from the
clients' point of view, from outside the service.

It's usually what people mean by "strong consistency". There are few "anomalies" or surprises; it's
a gold standard. But it rules out many optimizations.

It's important for us: Raft is intended for building fault-tolerant linearizable services, and
Lab 4 will be a linearizable key/value store built on Raft.

Starting point: we assume there's a serial spec for what individual operations do — serial
meaning a single server executing operations one at a time:

```
db[]
put(k, v):
    db[k] = v
    return true
get(k):
    return db[k]
```

No surprises here. What about concurrent client operations? "Concurrent" means overlapping in
time: a client sends an RPC request; the request takes some time crossing the network; the
server computes, talks to replicas, and so on; the reply travels back through the network; the
client receives the reply. Other clients may send, receive, or wait during all of that! The
serial spec doesn't tell us what results are legal in concurrent scenarios, so we need a way to
describe them — only then can we talk about which results are and aren't allowed.

## Histories

Definition: a history describes a time-line of possibly-concurrent operations. Each operation is
tagged with the client's start and finish times — the time the client sent the RPC request and
the time it received the reply — as well as the arguments and return values. Example:

```
C1: |-Wx1-| |-Wx2-|
C2:   |---Rx2---|
```

How to read the diagram:

- The x-axis is real time: |- marks the time the client sent the request, and -| the time the client received the reply.
- "Wx1" means put(x, 1); "Rx2" means get(x) returning 2. The record is assumed to start with some undefined value.
- C1 sent put(x, 1), received the reply, then sent put(x, 2) and received the reply; writes have responses, signifying completion.
- C2 sent get(x) and received the reply 2.

A history is a trace of what clients saw (or might see). It is used to check whether an execution
was linearizable, and by designers in "would this be OK?" thought experiments.

## The Definition of Linearizability

Definition: a history is linearizable if:

- You can find a point in time for each operation, lying between its start and finish, and
- The history's result values are the same as a serial execution in the order of those points.

## Example 1: Finding Linearization Points

```
|--Wx1--| |--Wx2--|
   |----Rx2----|
     |--Rx1--|
```

Is this history linearizable? Can we find a linearization point for each operation? We may need
to try a few different point assignments. This order of points satisfies the rules: Wx1 Rx1 Wx2
Rx2.

- Each point lies between the operation's start and finish.
- The sequence satisfies the serial put/get spec.

So: yes, this history is linearizable (and it's an answer to The Question).

Note: either read could have returned either 1 or 2. Linearizability often allows multiple
different outcomes — we often can't predict in advance, but we can check afterwards.

Note: the service may not have executed the operations at those points! We're not concerned here
with how the service operated internally; we only care that the client-visible results could
have resulted from execution in some point order.

What can we do with the linearizability definition?

- For the designer: could this optimization result in non-linearizable results?
- For the programmer: what can I assume and expect as a client?
- For testing: generate requests, check the observed history.

Why is it called "linearizability"? The linearization points turn concurrent operations into a
serial execution — "linear". Thus "linearizable" in the sense that the results are the same as
some linear execution of the operations.

## Examples 2 and 3: Concurrent Reads and Writes

Example 2:

```
|-Wx1-| |----Wx2----|
                |-Rx1-|
```

Linearizable? If yes, what are the linearization points? The lesson: a concurrent read/write can
go either way.

Example 3 is like example 2, but:

```
|-Wx1-| |----Wx2----|
  |---Rx2---|
              |-Rx1-|
```

We can try a few assignments of linearization points. How about Wx1 Wx2 Rx2 Rx1? Not valid,
because "Wx2 Rx1" doesn't conform to the serial spec. How do we show something *isn't*
linearizable? Show that no assignment of points works — that is, every assignment breaks either
the time rule or the value rule.

No assignment works for example 3! Wx2's point must be before Rx2's point, so Wx2's point is
also before Rx1's point, so the second read got an impossible value.

Thus, if a system can produce this history, the system isn't linearizable: it has a bug, or it
never promised linearizability. The Rx1 *would* have been legal had there been no Rx2 — reads,
not just writes, can affect what's subsequently legal.

So, if we want linearizability: once any read sees a write, all strictly-subsequent reads must
also see it — this rules out split-brain. And you can't forget a revealed write — this rules
out, for example, forgetting data due to a crash.

GFS is not linearizable: it can produce example 3, since the Rx1 could come from a replica that
hasn't yet been updated. If we wanted GFS to be linearizable, one approach would be to have
client reads go through the primary too. It would be slower!

## Example 4: All Clients Must See the Same Order

```
|--Wx0--|  |--Wx1--|
            |--Wx2--|
C1:      |-Rx2-| |-Rx1-|
C2:      |-Rx1-| |-Rx2-|
```

Can there be a serial order? C1 needs Wx2 Rx2 Wx1 Rx1; C2 needs Wx1 Rx1 Wx2 Rx2. We can't have
both "Wx2 before Wx1" and "Wx2 after Wx1", so the history is not linearizable.

So: the service can choose either order for concurrent writes, but all clients must see the
writes in the same order. This is important when there are replicas or caches: they must all
appear to execute operations in the same order.

## Example 5: No Stale Reads

```
|-Wx1-|
        |-Wx2-|
                |-Rx1-|
```

No order is possible — not linearizable. So: linearizability rules out "stale" reads, even if
the reader doesn't know there was a write. The time rule requires reads to see the latest
completed update; this "no stale data" rule restricts caching and replication designs.

## What Linearizability Outlaws

Linearizability outlaws many design possibilities and anomalies:

- Split brain (two active leaders).
- Forgetting completed writes after a crash and reboot.
- Reading from lagging replicas or out-of-date caches.

## Example 6: Retransmitted Requests Must Execute at Most Once

C1 sends put(x, 1) and C2 sends put(x, 2). The service receives C1's request; the network drops
the response; C1's RPC library re-sends the request. Is it legal for the service to execute
*both* of C1's request messages? If it did, and C3 then read three times, we might see:

```
C1: |--------Wx1---------| (due to retransmission)
C2:        |-Wx2-|
C3:   |-Rx1-| |-Rx2-|  |-Rx1-|
```

This history is not linearizable! So, if we want linearizability: repeated requests from
retransmissions should be executed only once. The Raft paper mentions this issue (and a
solution) in Section 8.

## Beyond Read/Write Operations

Linearizable systems are not limited to just read and write operations:

- Increment.
- Append.
- Test-and-set (to implement locks).
- Any self-contained single-object operation.

Application programmers like linearizability:

- Reads see the latest data — never stale.
- All clients see the same data (when there aren't writes).
- All clients see data changes in the same order — so my put("result", 27); put("done", true) example works.

These benefits will be clearer when we look at weaker consistencies. Can we have better
semantics than linearizability — what might you want that linearizability won't support?

- Transactions: atomic *groups* of operations on different objects — linearizability only thinks about individual operations, not groups.
- Operations that themselves invoke other services.

## Implementing Linearizability

How can we implement linearizability? It depends on how much replication, caching, and fault
tolerance we want.

Consider a single serial server that doesn't crash: the server picks an order for concurrently
arriving client requests, executes them in that order one at a time, and replies to each before
starting the next. Plus duplicate request suppression.

This simple implementation directly implements the linearizability definition: it executes in
serial order, one at a time; it executes an operation only after receiving it, and doesn't
reply until the operation is finished (thus it can't eagerly reply to put()s).

Good news: the server does not have to reason about histories, linearization points, or
concurrency.

What about fault-tolerant linearizability? Primary-backup replication — like GFS, but it would
need modifications, for example reading only via the primary. Raft! And we'll see more examples
later.

## The Cost of Strong Consistency

What about the performance of linearizable systems? There's a fundamental performance limit
imposed by the no-stale-reads rule: a write on the west coast completes, and then a read starts
on the east coast. There *must* be communication of the written value, *and* either the reader
or the writer must wait for that communication. The speed of light is a serious problem: dozens
of milliseconds cross-country, which can limit serial throughput to a few tens of operations
per second.

Generally:

- Bad news: the serial aspect makes it hard to get parallel speedup for individual objects.
- Bad news: with replication, there's a lot of communication and waiting.
- Bad news: with replication, the replicas must be reachable, which limits fault tolerance.
- Good news: you can shard by key.

## Eventual Consistency: A Weaker Model

Example: eventual consistency — a weak model. Keep multiple copies of the data, for example in
different datacenters, for speed. A read consults any replica (say the closest); a write
updates any replica (again, say the closest), and the replica responds once that one update is
done. Replicas synchronize updates in the background — eventually, the other replicas will see
my update.

Many systems provide eventual consistency: it's faster than linearizability, especially with
replicas in different cities for fault tolerance; and it's more available — any one replica
will do, with no waiting for primary/backup communication or a Raft quorum. Examples:
Amazon's Dynamo; Cassandra; GFS (sort of).

But eventual consistency exposes anomalies to the application programmer:

- Reads can see stale data — a problem for password changes and ACL changes.
- Writes may appear out of order — this breaks my result/done example.
- Different clients may see different data.
- Concurrent writes to the same item need to be resolved somehow: C1 does put(x, 1) and C2 does put(x, 2); the two writes may initially be applied at different replicas, and only later pushed to the others. How do we merge concurrent new values? How do we ensure all replicas choose the same final value, so that eventually they are identical?
- Eventual consistency cannot support, for example, test-and-set.

## Strong Consistency versus Availability

A general pattern: you can usually choose only one of:

- Strong consistency.
- Maximum availability.

But not both. Strong consistency makes you wait to update replicas, and you can't proceed if too
many replicas are unavailable — thus poor availability. Eventual consistency can proceed even if
no other replicas are reachable — but it has poor consistency.

Next week: ZooKeeper, an interesting service built on a Raft-like protocol, combining strong and
weak consistency. The Jepsen site has a good illustrated overview of the consistency-model
landscape: https://jepsen.io/consistency/models

## Paper Reading Guide

- Sections 1.1–1.2 (introduction and motivation): the two intuitive requirements — each operation should appear to "take effect" instantaneously, and the order of non-concurrent operations should be preserved. The FIFO queue histories of Figure 1 build intuition for what counts as acceptable concurrent behavior (H2 is unacceptable: y is dequeued before x, even though x was enqueued first; H3 is acceptable: x is dequeued before its own enqueue completes; H4 is unacceptable: y is dequeued twice), as do the register histories of Figure 2.
- Section 2 (the formal definition): the machinery of histories, sequential histories, and linearizations — the formal counterpart of the lecture's "pick a point between start and finish, then check against the serial spec" definition; the lecture's definition is the paper's, in plainer words.
- Section 3.1 (Locality): Theorem 1 — a history is linearizable if and only if, for each object x, the sub-history restricted to x is linearizable. Locality is what lets a concurrent system be designed and verified one object at a time; a non-local correctness property would require a centralized scheduler, or extra constraints among objects to keep their scheduling compatible.
