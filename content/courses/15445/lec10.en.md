# Lecture 10: Transactions and Concurrency Control

> These notes were compiled by the HINA Association from the official CMU 15-445 lecture notes (by Andy Pavlo et al.); the English and Chinese versions are aligned paragraph by paragraph. Official notes © the CMU Database Group; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

## 10.1 Why Transactions?

- The lost update problem (concurrency control): how can we avoid race conditions when updating records at the same time?\n- The durability problem (recovery): how can we ensure the correct state in case of a power failure?

A transaction is the execution of a sequence of one or more operations (for example, SQL queries) on a shared database to perform some higher-level function; it is the basic unit of change in a DBMS. Partial transactions are not allowed — a transaction must be atomic. Example: move 100 from Andy's bank account to his promoter's account, in three steps:

1. Check whether Andy has 100.\n2. Deduct 100 from his account.\n3. Add 100 to his promoter's account.

Either all of the steps need to be completed, or none of them should be completed.

A strawman system executes one transaction at a time with a single worker: copy the entire database file, edit the copy, let it become the current database on success or discard it on failure. Strictly correct but slow — no concurrency, and a whole-file copy per transaction. A better approach lets independent transactions run concurrently while keeping correctness and fairness (equal priority, no starvation); but a concurrent schedule is hard to make both correct and fast: if Andy only has 100 and pays two promoters at once, who gets paid? Arbitrary interleaving of operations can lead to two kinds of outcomes:

- Temporary inconsistency: unavoidable, but not an issue.\n- Permanent inconsistency: unacceptable, causes problems with the correctness and integrity of data.

## 10.2 Formal Definitions

Formally, a database is a fixed set of named data objects $A, B, C, \ldots$ (attributes, tuples, pages, tables, or even databases — but all objects in one problem must be of the same type). A transaction is a sequence of read and write operations on those objects, written $R(A)$ and $W(B)$; for simplicity assume the database has a fixed size, so there are only reads and updates. The client defines the boundaries: in SQL a transaction starts with `BEGIN` and ends with either `COMMIT` (all modifications saved; the DBMS may override and abort instead) or `ABORT` (all changes undone, as if the transaction never happened); aborts can be self-inflicted or caused by the DBMS.

## 10.3 ACID: Four Criteria for Correctness

The criteria used to ensure the correctness of a database are captured by the acronym ACID:

- Atomicity: either all actions in the transaction happen, or none happen.\n- Consistency: if each transaction is consistent and the database is consistent before the transaction starts, it is guaranteed to be consistent when the transaction completes; data is consistent if it satisfies all validation rules (constraints, cascades, triggers).\n- Isolation: a transaction executes with the illusion that it is alone in the system, and concurrent execution should have the same result as some sequential execution.\n- Durability: if a transaction commits, its effects on the database should persist.

There are two implementation routes for atomicity and durability — logging and shadow paging:

- Logging: the DBMS logs all actions of a transaction so it can undo them on abort; undo records are kept both in memory and on disk. For audit and efficiency reasons, almost all modern systems use logging for atomicity and durability — the changes of committed transactions must be stored in non-volatile memory.\n- Shadow paging: the DBMS makes copies of the pages modified by the transaction, the transaction edits the copies, and the pages become visible only on commit. Typically slower at run time than logging; the benefit is trivially simple recovery — delete the pages of uncommitted transactions. Since run-time performance is usually preferred over recovery performance, this is rarely used in practice.

Consistency has two layers: database consistency — the database accurately represents the real-world entity it models and follows integrity constraints (a person's age cannot be negative), and future transactions see the effects of past committed ones; transaction consistency — if the database is consistent before, it is consistent after, and ensuring that is the application's responsibility.

## 10.4 Isolation and Schedules

Isolation gives each transaction the illusion of running alone: it does not see concurrent transactions, as if the system ran transactions one at a time in serial order. For performance the DBMS must interleave the operations of concurrent transactions while keeping that illusion; a concurrency control protocol is the rule the DBMS uses at run time to decide the interleaving, in two flavors: pessimistic ones assume transactions will conflict and prevent problems up front, optimistic ones assume conflicts are rare and deal with them at commit time. The order in which the DBMS executes operations is called an execution schedule; the goal is to maximize concurrency while ensuring the output is equivalent to some serial execution:

- Serial schedule: a schedule that does not interleave the actions of different transactions.\n- Equivalent schedules: for any database state, if the effect of executing the first schedule is identical to that of the second, the two schedules are equivalent.\n- Serializable schedule: a schedule equivalent to any serial execution of the transactions. Different serial executions can produce different results, but all are considered \"correct\".

### Conflicts

A conflict between two operations occurs if the operations are for different transactions, they are performed on the same object, and at least one of the operations is a write. There are three variations of conflicts:

| Conflict | Alias | Meaning |\n| --- | --- | --- |\n| Read-Write (R-W) | Unrepeatable Read | a transaction cannot get the same value when reading the same object multiple times |\n| Write-Read (W-R) | Dirty Read | a transaction sees the write effects of another transaction before that transaction commits |\n| Write-Write (W-W) | Lost Update | one transaction overwrites the uncommitted data of another concurrent transaction |

There are two types of serializability: conflict serializability and view serializability — the latter is weaker and additionally allows \"blind writes\" (writes performed without reading the value first), but since the DBMS does not know how the application will interpret values, it is difficult to enforce efficiently. In practice, DBMSs support conflict serializability because it can be enforced efficiently.

### Conflict Serializability and the Precedence Graph

Two schedules are conflict equivalent if and only if they involve the same operations of the same transactions and every pair of conflicting operations is ordered the same way in both; a schedule S is conflict serializable if it is conflict equivalent to some serial schedule. The direct check — keep swapping adjacent non-conflicting operations until the schedule becomes serial — becomes too expensive with many transactions; the better tool is the precedence graph: one node per transaction, with an edge from $T_i$ to $T_j$ if an operation $O_i$ of $T_i$ conflicts with an operation $O_j$ of $T_j$ and $O_i$ comes first. The theorem: a schedule is conflict serializable if and only if its precedence graph is acyclic.

Consider two examples, where both $T_1$ and $T_2$ read and write objects A and B:

```text
Schedule S1: R1(A)  W1(A)  R2(A)  W2(A)  R1(B)  W1(B)  R2(B)  W2(B)
  Every conflicting pair on A and B points the same way => edge T1 -> T2
  Acyclic => conflict serializable (equivalent to serial T1 then T2)

Schedule S2: R1(A)  R2(A)  W2(A)  W1(A)
  R1 before W2 gives edge T1 -> T2, but R2 before W1 gives edge T2 -> T1
  Cycle => not conflict serializable
```

In S1 every conflicting pair on A and B points the same way, so the precedence graph has the single edge $T_1 \to T_2$, is acyclic, and the schedule is equivalent to running $T_1$ before $T_2$. In S2 the edges $T_1 \to T_2$ and $T_2 \to T_1$ appear together, forming a cycle — no amount of swapping non-conflicting operations can rescue it.

## 10.5 Two-Phase Locking

At run time, a transaction's operations arrive one by one, and the DBMS must generate a serializable schedule on the fly. Locks protect database objects from concurrent transactions: a centralized lock manager decides whether a transaction can lock each object and keeps a table of who holds what and who is waiting; the lock table need not be durable, since every transaction still active at crash time is aborted. Note that locks differ from latches: latches protect the DBMS's internal data structures from concurrent threads (the page latches in B+ tree crabbing), while locks protect values in the database from concurrent transactions.

There are two basic lock types:

- Shared lock (S-LOCK): allows multiple transactions to read the same object at the same time; if one transaction holds a shared lock, another can also acquire that same shared lock.\n- Exclusive lock (X-LOCK): allows a transaction to modify an object; while it is held, no other transaction can take any lock (S or X) on the object. Only one transaction can hold an exclusive lock at a time.

### The 2PL Protocol

Two-phase locking (2PL) is a pessimistic concurrency control protocol that uses locks to determine on the fly whether a transaction may access an object, without needing to know ahead of time all the queries a transaction will execute. The protocol has two phases:

- Phase #1, Growing: the transaction requests the locks it needs from the lock manager, which grants or denies each request.\n- Phase #2, Shrinking: the transaction enters the shrinking phase immediately after releasing its first lock; from then on it may only release locks, never acquire new ones.

On its own, 2PL is sufficient to guarantee conflict serializability — its schedules have an acyclic precedence graph. But plain 2PL is susceptible to cascading aborts: when one transaction aborts, any transaction that read its uncommitted data must roll back too, wasting the work already done. 2PL can still permit dirty reads, it can deadlock, and it rules out some schedules that are in fact serializable (locking limits concurrency).

### Strict 2PL and Lock Upgrades

A schedule is strict if a value written by a transaction is never read or overwritten by another transaction until the first commits. Strong strict 2PL (a.k.a. rigorous 2PL) has transactions release locks only at commit — no more cascading aborts, and undoing an aborted transaction is just restoring the original values; the cost is more cautious schedules that limit concurrency.

Lock upgrades: when a transaction holding a shared lock on an object needs to write it, it asks the lock manager to upgrade the S-lock to an X-lock. If two transactions hold S-locks on the same object and both want to upgrade, they deadlock each other — one of them must give way.

With strong strict 2PL in the picture, the universe of schedules becomes:

$$\text{Serial} \subset \text{Strong Strict 2PL} \subset \text{Conflict Serializable} \subset \text{View Serializable} \subset \text{All Schedules}$$

### Deadlocks: Detection and Prevention

A deadlock is a cycle of transactions waiting for each other to release locks. 2PL handles deadlocks along two routes: detection after the fact, and prevention before the fact; some systems also abort a transaction whose lock wait exceeds a time limit — simple to implement, but it occasionally sacrifices innocent transactions. For detection, the DBMS builds a waits-for graph with an edge $T_i \to T_j$ whenever $T_i$ waits for $T_j$, and a background thread periodically searches it for cycles; a deadlock missed in one pass is found in the next, so no latches are needed while building the graph, and the check frequency trades \"broken early\" against CPU cycles. On finding a cycle, the DBMS aborts a victim transaction to break it, considering factors such as:

1. By age (newest or oldest timestamp).\n2. By progress (least or most queries executed).\n3. By the number of items already locked.\n4. By the number of transactions that would need to roll back with it.\n5. By the number of times the transaction has been restarted in the past (to avoid starvation).

No single criterion is best; many systems combine several, and after choosing the victim the DBMS decides how far to roll it back — the whole transaction, or just enough to break the deadlock. Prevention instead stops deadlocking waits from arising: transactions get priorities (usually timestamps, older meaning higher), and when a transaction requests a lock held by another, the DBMS kills one of the two so waits happen in only one direction; a restarted transaction keeps its original timestamp to avoid starvation.

- Wait-Die (\"old waits for young\"): if the requesting transaction has a higher priority than the holder, it waits; otherwise it aborts (dies).\n- Wound-Wait (\"young waits for old\"): if the requesting transaction has a higher priority, the holding transaction aborts (gets wounded) and releases the lock; otherwise the requester waits.

To remember these: if the protocol is X-Y, then when the requester has a higher priority it will X, and when it has a lower priority it will Y.

### The Phantom Problem and Predicate Locks

All of the above assumes transactions operate on a fixed set of objects; once insertions, updates, and deletions enter the picture there is a new complication: the phantom — transactions lock only the records that already exist, neglecting those being created, which can lead to non-serializable executions. If $T_1$ counts rows with `grade = 'A'` while $T_2$ inserts such a row and commits, $T_1$'s second count differs from its first. Approaches to the problem:

- Re-execute scans: the DBMS records the WHERE clauses of the transaction's queries and re-runs the scans at commit time to check for changed results.\n- Predicate locking: locks are placed on query predicates, so no other transaction may modify data satisfying them; proposed in System R, rarely implemented due to cost, with HyPer's precision locking being a close cousin.\n- Index locking: index keys protect ranges of data (key-value locks, gap locks, key-range locks, ...) so no new entry falls inside a locked range; without a suitable index a transaction must lock every page of the table, or the table itself.

## 10.6 Timestamp Ordering

Timestamp ordering (T/O) is an optimistic family of concurrency control protocols: assuming conflicts are rare, transactions do not acquire locks, and the DBMS uses timestamps to determine the serializability order. Each transaction $T_i$ gets a unique, monotonically increasing, fixed timestamp $TS(T_i)$; if $TS(T_i) < TS(T_j)$, the DBMS must ensure the schedule is equivalent to the serial schedule with $T_i$ first. Timestamps can come from the system clock (edge cases like daylight saving time), a logical counter (overflow, hard to maintain in a distributed system), or a hybrid of both.

The basic T/O protocol maintains two markers for each object A: the timestamp of the most recent transaction that read it, $RTS(A)$, and the most recent one that wrote it, $WTS(A)$. The read and write rules for a transaction T:

- Read $R_T(A)$: if $TS(T) < WTS(A)$, then A was already overwritten by a younger transaction, and in serial order T should not see the new value — abort and restart T; otherwise perform the read and update $RTS(A) = \max(RTS(A),\, TS(T))$.\n- Write $W_T(A)$: if $TS(T) < WTS(A)$ or $TS(T) < RTS(A)$, a younger transaction has read or written A — abort and restart T; otherwise perform the write and update $WTS(A) = TS(T)$.

Abort-and-restart on violation guarantees the schedule is equivalent to the serial execution ordered by timestamp; the cost is that a transaction can be repeatedly bumped off by younger transactions, wasting all the work it has done.

### The Thomas Write Rule

The Thomas Write Rule relaxes the write rule: when $TS(T) < WTS(A)$, instead of aborting, the DBMS silently skips the write and lets the transaction continue — in the serial order, that value would immediately be overwritten by the younger transaction anyway, so writing it is wasted effort. The other half still holds: if $TS(T) < RTS(A)$ (a younger transaction has read the old value), the transaction must still abort. The rule saves needless aborts, but the relaxed protocol guarantees only view serializability, not conflict serializability.

## 10.7 Optimistic Concurrency Control

Optimistic concurrency control (OCC) validates transactions with timestamps at commit time, and works best when conflicts are rare: ideal when all transactions are read-only or when they access disjoint subsets of data; if the database is large and the workload is not skewed, the probability of conflict is low and OCC is a good choice.

OCC gives each transaction a private workspace: every accessed tuple is copied into the workspace (ensuring repeatable reads), and writes are copied in and modified there, invisible to other transactions. At commit time the DBMS compares the transaction's write set against other transactions for conflicts, and only installs it into the \"global\" database if none are found. Three phases:

1. Read phase: the DBMS tracks the read/write sets of each transaction and stores its writes in the private workspace.\n2. Validation phase: when the transaction commits, the DBMS checks whether it conflicts with other transactions.\n3. Write phase: if validation succeeds, the DBMS applies the private workspace's changes to the database; otherwise it aborts and restarts the transaction.

Timestamps are assigned when transactions enter validation. To admit only serializable schedules, the DBMS checks $T_i$ against others for RW and WW conflicts and keeps all conflicts one-way; validation may go forward (against running transactions, where those not yet in validation get a timestamp of $\infty$) or backward (against already-committed transactions), with the same three conditions in either direction. Under forward validation, if $TS(T_i) < TS(T_j)$, one of the following must hold:

1. $T_i$ completes all three phases before $T_j$ begins its execution (pure serial ordering).\n2. $T_i$ completes its write phase before $T_j$ starts its write phase, and $WriteSet(T_i) \cap ReadSet(T_j) = \emptyset$.\n3. $T_i$ completes its read phase before $T_j$ completes its read phase, and $WriteSet(T_i) \cap ReadSet(T_j) = \emptyset$ and $WriteSet(T_i) \cap WriteSet(T_j) = \emptyset$.

The potential issues of OCC: high copying overhead into the private workspace; validation and write phases become bottlenecks; aborts occur only after a transaction has already executed, making them more wasteful; and timestamp allocation itself can become a bottleneck.

## 10.8 Multi-Version Concurrency Control

Multi-version concurrency control (MVCC) is a much larger concept than just a concurrency control protocol — it involves all aspects of a DBMS's design and implementation, and it is the most widely used scheme: almost every new DBMS of the last ten years uses it, and even some NoSQL systems without multi-statement transactions do. Under MVCC, the DBMS maintains multiple physical versions of a single logical object: writing creates a new version, and reading returns the newest version that existed when the transaction started. The fundamental benefit: writers do not block readers and readers do not block writers; writers on the same object may still block each other.

Consequently, read-only transactions can read a consistent snapshot of the database without any locks; MVCC naturally supports snapshot isolation, with timestamps determining visibility; and as long as garbage collection does not remove old versions, it also supports time-travel queries — queries against the state of the database at some other point in time. A typical MVCC-based design will:

1. Keep versioned storage that holds the different versions of the same logical object.\n2. Take a snapshot of the database (by copying the transaction status table) when a transaction starts.\n3. Use the snapshot to determine which versions of objects are visible to the transaction.

### Version Chains

The DBMS uses the tuple's pointer field to build a version chain per logical tuple — a linked list of versions sorted by timestamp, which transactions traverse to find the version visible to them; indexes always point to the head of the chain (newest or oldest, depending on the implementation). Three storage schemes exist: append-only storage (all versions live in the same table space and each update appends a new version; O2N chains require traversal on look-ups, while N2O chains require updating index pointers per version but usually win since most transactions only want the newest version); time-travel storage (older versions live in a separate time-travel table); and delta storage (only the deltas are stored, and old versions are rebuilt by replaying them in reverse — faster writes, slower reads).

### Snapshot Isolation and Write Skew

Snapshot isolation (SI): a transaction receives a consistent snapshot of the database when it starts — the values it sees come only from committed transactions, it runs in complete isolation until it finishes, and it never has to wait. This is ideal for read-only transactions. Writes are kept in the private workspace (or written to storage with transaction metadata) and become visible only on a successful commit. When two concurrent transactions update the same object, the first writer wins and the later one aborts.

SI has one famous trap: write skew — two concurrent transactions modify different objects, both commit, yet the combined outcome corresponds to no serial execution. The official notes use a jar of marbles: $T_1$ paints all white marbles black, $T_2$ paints all black marbles white. Either serial order ends with the jar all white or all black; under SI the two transactions write disjoint sets of objects and read the old snapshot, so both are allowed to commit — and the result is a color swap matching neither serial order. This is exactly where SI is weaker than serializability.
