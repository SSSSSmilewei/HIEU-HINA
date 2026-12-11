# Lecture 11: Distributed Transactions

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

## Where We Are: Distribution for Performance

Today's topics: distributed transactions = concurrency control + atomic commit. The reading is the assigned sections of Chapter 9 of the 6.033 textbook (on-line textbook chapter "Atomicity", sections 9.1.5, 9.1.6, 9.5.2, 9.5.3, and 9.6.3).

So far in the course, we have mostly used distribution for fault tolerance: multiple servers trying to look like one reliable server. Now we look at many servers for performance: split the data up (shard it) over multiple servers, for parallelism. That's fine as long as clients use data items one at a time. But what if an application operation involves records in different shards? Failures? Atomicity? When data lives on many machines, multi-step operations over that data — and what happens when a crash interrupts one — become critical questions, and the gold standard for good behavior here is transactions. These ideas will show up in the upcoming papers (Spanner, FaRM).

Client application actions often involve multiple reads and writes: a bank transfer has to debit and credit; installing bi-directional links in a social graph touches two records; inserting a new record also adds to an index. We'd like to hide interleaving and failure from application writers.

This is an old problem in databases, and the traditional solution is transactions. The programmer marks the beginning and end of a sequence of code as a transaction; the system then automatically provides good behavior.

## Example Transactions

x and y are bank balances — records in database tables; both start out as $10. T1 and T2 are transactions:

- T1: transfer $1 from y to x;
- T2: audit, to find the total amount of money in the bank.

```
T1:             T2:
BEGIN-X         BEGIN-X
  add(x, 1)       tmp1 = get(x)
  add(y, -1)      tmp2 = get(y)
END-X            print tmp1, tmp2
                END-X
```

T1 moves a dollar between the two accounts; T2 reads both and prints what it saw. Each transaction is a small, correct-looking piece of code — but if their operations interleave arbitrarily, or a crash interrupts one of them, the combined results can be wrong in ways the programmer never had to think about in single-threaded code.

The "END-X" indicates that the transaction would like to commit: it asks the transaction system to attempt to commit. As we'll see, the commit may succeed, or it may fail.

## What Correct Behavior Means: ACID

What is correct behavior for a transaction? Usually called "ACID":

- Atomic — all writes or none, despite failures;
- Consistent — obeys application-specific invariants;
- Isolated — no interference between transactions — serializable;
- Durable — committed writes are permanent.

ACID transactions are magic: the programmer writes straightforward serial code, and the system automatically adds locking and automatically adds fault tolerance. Of course, we need to implement this magic.

The reading FAQ gives the classic motivation: to transfer $100 from Alice's account to Bob's, it would be awkward if a crash left Alice debited by $100 but Bob not credited. With transactions you write BEGIN TRANSACTION / decrease Alice's balance / increase Bob's balance / END TRANSACTION, and the system guarantees both changes happen or neither — even if there's a failure — and that no other transaction observes the intermediate situation where only one balance has changed.

A note on trends: some storage systems provide transactions, some don't. SQL databases provide transactions, but transactions are slow, particularly for sharded data — so for a while simple key/value stores gained popularity, with just put and get on single records. But transactions are coming back. Today's lecture: ACID for distributed transactions, with data sharded over multiple servers.

## What Does Serializable Mean?

You execute some concurrent transactions, which yield results. "Results" means both output and changes in the DB. The results are serializable if there exists a serial execution order of the transactions that yields the same results as the actual execution. (Serial means one at a time: wait for one transaction to finish before starting the next. This definition should remind you of linearizability.)

You can test whether an execution's result is serializable by looking for a serial order that yields the same results. For our example, the possible serial orders are:

- T1; T2
- T2; T1

So the correct (serializable) results are:

- T1; T2 : x=11 y=9, printed "11,9"
- T2; T1 : x=11 y=9, printed "10,10"

The results for the two orders differ; either is OK. No other result is OK for a serializable system. The implementation might have executed T1 and T2 in parallel, but it must still yield results as if in a serial order.

What if T1's operations run entirely between T2's two get()s? Would the result be serializable? T2 would print 10,9 — but "10,9" is not one of the two serializable results! What if T2 runs entirely between T1's two add()s? T2 would print 11,10 — but "11,10" is not one of the two serializable results! What if x's server does the increment but y's server can't? x=11 y=10 is not one of the serializable results!

How does serializability relate to linearizability? They are similar notions from different communities: both require the final outcome to be the same as some serial execution. Serializability refers to entire transactions, each involving multiple operations and multiple records; linearizability usually refers to single operations on single records. And linearizability requires the equivalent serial execution to respect the real-time order of the actual execution, while serializability usually does not.

## Aborts

A transaction can "abort" if something goes wrong; an abort un-does any modifications. The transaction might voluntarily abort, e.g. if the account doesn't exist or y's balance is <= 0.

The system may force an abort, e.g. to break a locking deadlock. Server failure can also result in an abort.

The result of an abort should be as if the transaction never executed!!! The system must un-do, or not apply, all updates. The application might (or might not) try the transaction again.

Serializable transactions are nice for application programmers: you write a transaction as if there is nothing else going on — ordinary serial code, with no need to worry about locks.

## Concurrency Control

Implementing distributed transactions has two main components: concurrency control (to provide isolation/serializability) and atomic commit (to provide atomicity despite failure). First, concurrency control: the goal is isolated/serializable execution of concurrent transactions, for now on a single DB server (not distributed).

There are two classes of concurrency control for transactions:

- pessimistic: lock records before use; conflicts cause delays (waiting for locks);
- optimistic: use records without locking; commit checks whether the reads/writes were serializable; conflict causes abort + retry. This is called Optimistic Concurrency Control (OCC).

Pessimistic is faster if conflicts are frequent; optimistic is faster if conflicts are rare. Today: pessimistic concurrency control. In a few weeks: optimistic concurrency control (FaRM).

How to choose? Locking makes conflicting transactions wait, while most OCC systems deal with conflict by aborting — and aborts (really the consequent retries) are expensive, so frequent conflict favors locking. When conflicts are rare, OCC wins: it spends no CPU time on lock bookkeeping and rarely aborts. (The validation phase of OCC systems often does use locks, but holds them for shorter periods than pessimistic designs.)

## Two-Phase Locking

"Two-phase locking" (2PL) is one way to implement serializability. Each database record has a lock. The 2PL rules:

- a transaction must acquire a record's lock before using it;
- a transaction must hold its locks until *after* commit or abort.

The "two phases" in the name: first a transaction acquires locks, then it releases them — it isn't allowed to acquire any new lock after the first time it releases one. The reading FAQ shows why with this example: T1 does x = x + 1 and then y = y + 1; T2 computes z = x + y. If T1 released x's lock before acquiring y's, T2 could read the new x, the old y, and commit z = 1 — but with x and y starting at zero, the only serializable values of z are 0 and 2.

For our example: suppose T1 and T2 start at the same time. The transaction system automatically acquires locks as needed, so the first of T1/T2 to use x will get the lock. The other waits until the first completely finishes (reaches END-X). This prohibits the non-serializable interleavings.

Details:

- an executing transaction acquires locks as needed, at first use: add() and get() implicitly acquire the record's lock;
- END-X commits or aborts, then releases all locks;
- all locks are exclusive (for this discussion, no reader/writer locks);
- the full name is "strong strict two-phase locking" — strong strict means hold locks until after commit.

By default, "lock" in 6.5840 means an exclusive lock. Real databases can grant a record to multiple readers or to one writer, but then a transaction that reads a record and later writes it must upgrade its read lock to a write lock — and two transactions that simultaneously want to increment the same record can deadlock during that upgrade. That's one reason this lecture's discussion sticks to exclusive locks.

This is much more structured than, say, Go's Mutexes: the programmer must supply BEGIN-X/END-X, but the DB locks automatically, on first use of each record; the DB unlocks automatically, at transaction end; and the DB may automatically abort a transaction to resolve deadlock. (Consider: could Go mutexes usefully be automatic like this?)

## Why Hold Locks Until After Commit?

Why hold locks until after commit/abort, rather than releasing each lock as soon as the transaction is done with that record? Here's an example of the resulting problem: suppose T2 releases x's lock after get(x). T1 could then execute between T2's two get()s. T2 would print 10,9 — which is not a serializable execution: it matches neither T1;T2 nor T2;T1.

The reading FAQ's example is sharper still. Suppose T1 updates x, then releases x's lock before committing; T2 then acquires the lock, reads x, writes y = x, and commits; and T1 then aborts (or the system crashes and cannot complete T1). x snaps back, but y keeps the incremented value — leaving y greater than x, which no serial execution can produce, and T2's committed result cannot be undone.

## Deadlock

Two-phase locking can produce deadlock:

```
T3        T4
get(x)    get(y)
get(y)    get(x)
```

The system must resolve deadlocks, usually by aborting. Options:

- detect waits-for cycles — maybe too hard when locks are distributed;
- time out;
- wound-wait: pre-emptively abort a newer transaction rather than letting it wait.

The software module that implements acquire() and release() is the lock manager; it may also do the deadlock detection, building the waits-for graph as transactions ask for locks. In some systems it is a separate service running on its own machine (Frangipani's lock service is an example).

Performance with 2PL:

- good: parallelism for transactions that use disjoint records;
- bad: locking has overhead even if the lock is available;
- bad: locking conflicts require waiting.

Two-phase locking is also conservative: it forbids some executions that are actually serializable. The reading FAQ points at a case (T1 reads X; T2 writes Y; T1 writes Y) where 2PL forces T1 to wait for T2 to finish, though it would in fact be serializable for T1 to commit first. A simple sufficient rule is easy to implement and reason about; the price is some lost concurrency.

The Question from the reading: describe a situation where two-phase locking yields higher performance than simple locking. Simple locking: lock *every* record before *any* use; release after abort/commit. Think about this as you read Section 9.5.3 — and note the trade-off in the other direction, too (which scheme can deadlock?).

## Distributed Transactions and Failures

Now: distributed transactions versus failures. Suppose, for our example, that x and y are on different storage servers. What if x's server adds 1, but y's crashes before subtracting? Or x's server adds 1, but y's realizes the account doesn't exist? Or x and y can both do their part, but neither is sure whether the other will? It's a hard problem!

We want "atomic commit": a bunch of computers are cooperating on some task; each computer has a different role; we want atomicity — all execute, or none execute. The challenges are failures and performance.

We're going to look at a protocol called "two-phase commit" (2PC), used by distributed databases for multi-server transactions.

## Two-Phase Commit: the Setting

The setting for 2PC:

- data is sharded among multiple servers;
- each transaction runs on a "transaction coordinator" (TC);
- for each read/write, the TC sends an RPC to the relevant shard server; each shard server is a "participant"; each participant manages the locks for its shard of the data;
- there may be many concurrent transactions and many TCs. The TC assigns a unique transaction ID (TID) to each transaction; every message and every piece of transaction state is tagged with the TID, to avoid confusion.

## Two-Phase Commit Without Failures

The protocol, without failures:

1. The TC sends put(), get(), &c RPCs to A and B. A and B lock records (and wait if already locked). Modifications are tentative, on a copy, and only installed if the transaction commits.
2. The TC gets to END-X. The TC sends PREPARE messages to A and B.
3. If A is able to commit, A responds YES, and A is then in the "prepared" state; otherwise, A responds NO. Same for B.
4. If both A and B said YES, the TC sends COMMIT messages to A and B. If either said NO, the TC sends ABORT messages instead.
5. A/B commit if they receive a COMMIT message from the TC: they copy the tentative records into the real DB, and release the transaction's locks on their records. Then A/B send an ACK to say they have finished committing.

The message flow over time:

```
TC                       A                B
|-- put()/get() RPCs --->|                |
|-- put()/get() RPCs -------------------->|
|<-- replies -------------|                |
|     (A and B lock records; tentative copies)
|-- PREPARE -------------->|               |
|-- PREPARE ------------------------------->|
|<-- YES -----------------|                |
|<-- YES ------------------------------------|
|-- COMMIT --------------->|                |
|-- COMMIT --------------------------------->|
|<-- ACK -----------------|                |
|<-- ACK ------------------------------------|
```

Each participant modifies temporary copies of the records, never the real ones: on a commit decision the temporary values are copied into the real records, on abort they are discarded. For participant B, the states walk from plain data, to holding a TID and locks, to tentative updates, to PREPARED — and everything from the locks onward must be able to survive a crash.

Why is this correct so far? Neither A nor B can commit unless they both agreed.

## Two-Phase Commit with Failures

What if B crashes and restarts? If B crashed *before* it received the PREPARE, it can forget the transaction. If B crashed *after* sending YES, B must remember (despite the crash)! Because A might have received a COMMIT and committed. So B must be able to commit (or not) even after a reboot.

PREPARE requires participants to save state that survives a crash, typically by writing to disk (which is slow). B must save the transaction state on disk before saying YES, including the locks and the tentative data updates. If B reboots, and the disk says PREPARED but it didn't receive a COMMIT from the TC, B must ask the TC, or wait for the TC to re-send. And meanwhile, B must continue to hold the transaction's locks.

What if the TC crashes and restarts? If the TC might have sent a COMMIT before crashing, the TC must remember! Since one participant may already have committed. Thus the TC must write the COMMIT decision to disk before sending COMMIT messages, and repeat the COMMIT if it crashes and reboots, or if a participant asks (i.e., if A/B didn't get the COMMIT message). Participants must filter out duplicate COMMITs (using the TID).

What if the TC never gets a YES/NO from B? Perhaps B crashed and didn't recover; perhaps the network is broken. The TC can time out and tell the participants to abort, since the TC has not sent any COMMIT messages. This is good: it allows the servers to release their locks.

What if B times out or crashes while waiting for the PREPARE from the TC? B has not yet responded to the PREPARE, so the TC can't have decided to commit. So B can unilaterally abort, and release its locks; it should respond NO to any future PREPARE.

What if B replied YES to the PREPARE, but doesn't receive a COMMIT or ABORT? Can B unilaterally decide to abort? No! The TC might have gotten YES from both participants, and sent COMMIT to A, but crashed before sending to B. Then A would commit and B would abort: incorrect. B can't unilaterally commit, either: A might have voted NO. So: if B voted YES, it must "block" — wait for the TC's decision.

Waiting indefinitely with locks held is a real problem: the locks can force a growing set of other transactions to block as well. So people tend to avoid 2PC, or make the coordinators reliable — Spanner, for example, replicates the coordinators (and all other servers) using Paxos.

## Remembering and Forgetting

When can the TC completely forget about a committed transaction? When it has seen an ACK from every participant for the COMMIT. Then no participant will ever need to ask again.

When can a participant completely forget about a committed transaction? After it ACKs the TC's COMMIT message. If it then gets another COMMIT, and has no record of the transaction, it must have already committed and forgotten, and can send an ACK (again).

## Two-Phase Commit in Perspective

Two-phase commit is used in sharded DBs when a transaction uses data on multiple shards. But it has a bad reputation:

- slow: multiple rounds of messages;
- slow: disk writes;
- locks are held over the prepare/commit exchanges, which blocks other transactions;
- a TC crash can cause indefinite blocking, with locks held.

Thus 2PC is usually used only within a single small domain — not between banks, not between airlines, not over a wide area. Faster distributed transactions are an active research area.

Does 2PC have to solve the two-generals problem? No — it never runs into it. In two-phase commit there is just one entity making the decision (the TC), and it can't disagree with itself; and there is no real-time requirement — it's OK for participants to wait as long as needed for the TC's decision. What about three-phase commit, which would let participants decide even if the TC crashes? It only works if participants can reliably distinguish a dead coordinator from a network that isn't delivering packets — impossible in most practical networks (think of a partition), so 3PC can't safely be used.

## Why Logs Appear So Often

Why do logs show up in so many of the designs we look at? A log captures the serial order the system has chosen for operations — so replicas execute them in the same order, and a server sees the same order after a crash+reboot as before. It is also a good way to track pending operations whose fate isn't known yet: Raft followers do exactly this, storing commands until they hear they're committed.

Logs are also fast: both hard drives and SSDs are quicker at sequential appends than at random writes. And write-ahead logging is the standard way for crash-recovery software to see how far the system got, and to implement crash-recoverable atomic transactions.

## Two-Phase Commit and Raft

Raft and two-phase commit solve different problems! Use Raft to get high availability by replicating: to be able to operate when some servers are crashed, the servers all do the *same* thing. Use 2PC when each participant does something different, and *all* of them must do their part.

2PC does not help availability, since all servers must be up to get anything done — it cannot make progress if any participant can't be reached. Raft does not ensure that all servers do something, since it only requires a majority to execute (which is fine, because the peers are replicas).

What if you want high availability *and* atomic commit? Here's one plan: the TC and the shard servers should each be replicated with Raft, and you run two-phase commit among the replicated services. Then you can tolerate failures and still make progress. Spanner uses this arrangement.

## Paper Reading Guide

- Read just these parts of the 6.033 Chapter 9 on-line textbook: 9.1.5, 9.1.6, 9.5.2, 9.5.3, and 9.6.3. The last two sections — two-phase locking and distributed two-phase commit — are the most important.
- From 9.5.3: the two 2PL rules, and why locks must be held until after commit/abort (strong strict 2PL); work through the situations in which non-serializable executions appear if locks are released early.
- From 9.6.3: the PREPARE/YES/COMMIT message flow, why a YES must be durable before it is sent, and why a participant that voted YES must block (holding locks) if the TC fails.
- Keep straight what 2PC is for versus Raft: Raft replicates one computation for availability; 2PC makes different participants all do their part or none — and notice how Spanner will combine the two.
