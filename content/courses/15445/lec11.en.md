# Lecture 11: Logging and Recovery

> These notes were compiled by the HINA Association from the official CMU 15-445 lecture notes (by Andy Pavlo et al.); the English and Chinese versions are aligned paragraph by paragraph. Official notes © the CMU Database Group; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

## The Problem This Lecture Solves

A database promises its users atomicity (Atomicity), consistency (Consistency), isolation (Isolation), and durability (Durability). Atomicity and durability are the two promises most severely tested by a crash: once a transaction commits, its changes must take effect permanently; once a transaction fails, its half-finished changes must be cleanly removed. Crash recovery is the technique that upholds these two promises: whatever failure occurs, the restarted database must return to a consistent state — committed changes are not lost, and uncommitted changes leave no trace.

The problem stems from the gap between volatile storage and non-volatile storage. Recall the buffer pool lecture: the DBMS reads pages into the buffer pool, modifies them in memory, and writes them back at a time of its choosing. At the moment the DBMS returns a "committed" acknowledgment to the client, the pages that the transaction changed may still be sitting in memory; if power fails at that instant, everything in memory evaporates, and the user faces the accident of "the commit was confirmed, but the data is gone."

Every recovery algorithm consists of two parts:

- Actions during normal transaction processing: give the DBMS the ability to recover when a failure happens;
- Actions after a failure: restore the database to a state that satisfies atomicity, consistency, and durability.

## Failure Classification

Start by classifying failures, because different failures call for entirely different responses:

- Transaction Failure: a single transaction can no longer proceed — either because of an internal logical error (division by zero, constraint violations) or because the DBMS aborts it (deadlock, violating the serialization order). The blast radius is minimal: rolling back this one transaction is enough.
- System Failure: the entire DBMS stops abruptly — power loss, an operating system crash, or the DBMS process being killed. Everything in memory is lost, but the disk is intact. This is the most common failure type and the default scenario of this lecture: after a restart the data is still on disk; only the in-memory dirty pages are gone.
- Media Failure: the non-volatile storage itself is destroyed (a broken disk, a machine-room-scale disaster). The DBMS usually assumes such failures never happen (the fail-stop assumption); when one does occur, salvation comes from archived backups and off-site redundancy, which is beyond the scope of this lecture.

## The Two Primitives of Recovery: UNDO and REDO

Every recovery algorithm is built on two primitives:

- UNDO: remove the effects of an incomplete or aborted transaction, restoring the data it changed to its previous values;
- REDO: re-apply the effects of a committed transaction. After a crash, a committed transaction's changes may not yet be on disk; REDO writes them again, honoring the durability promise.

Note that not every recovery algorithm needs both actions — whether and when each is needed depends on the buffer pool policies of the next section.

## Buffer Pool Policies: STEAL and FORCE

Whatever policy it adopts, the DBMS must uphold two guarantees:

- once the DBMS acknowledges that a transaction has committed, all of its changes must be durable and cannot be lost;
- when a transaction aborts, none of its partial changes may be persisted to disk.

Around these two guarantees, the buffer pool faces two orthogonal policy questions.

**Steal or not (STEAL)**: is the DBMS allowed to write a transaction's modified dirty pages back to disk before the transaction commits?

- `STEAL`: allowed. When the buffer pool needs a frame, it evicts dirty pages of uncommitted transactions all the same;
- `NO-STEAL`: not allowed. Dirty pages of uncommitted transactions must stay in memory.

**Force or not (FORCE)**: when a transaction commits, must the DBMS first write all of its changes to disk before returning a commit acknowledgment to the client?

- `FORCE`: yes. To commit is to reach the disk;
- `NO-FORCE`: no. The commit acknowledgment may be returned before the dirty pages are flushed.

The two dimensions combine into four policies, and the recovery work they require differs enormously:

| Policy combination | Can uncommitted changes reach disk (UNDO needed?) | Are committed changes guaranteed on disk (REDO needed?) |
|---|---|---|
| `NO-STEAL` + `FORCE` | No (no UNDO) | Yes (no REDO) |
| `STEAL` + `FORCE` | Yes (UNDO needed) | Yes (no REDO) |
| `NO-STEAL` + `NO-FORCE` | No (no UNDO) | No (REDO needed) |
| `STEAL` + `NO-FORCE` | Yes (UNDO needed) | No (REDO needed) |

The easiest to implement is `NO-STEAL` + `FORCE`: an aborted transaction never touched disk, so no UNDO is needed; a committed transaction is fully flushed at commit time, so no REDO is needed. But the price is steep: the data a transaction modifies (its write set) must fit entirely in memory, otherwise there is nowhere to put the dirty pages and the transaction cannot run; every commit writes all changed pages to disk, runtime performance suffers, and the extra writes wear out SSDs, which have limited erase cycles.

For exactly this reason, almost every real DBMS chooses `STEAL` + `NO-FORCE`: the buffer pool evicts dirty pages freely and commits need no flush, giving the best runtime performance. The price is that recovery needs both UNDO (uncommitted changes may already be on disk) and REDO (committed changes may not yet be on disk). The rest of this lecture is about doing these two things fast and correctly.

## Old Approaches That Avoid Logging

Before discussing logs, first look at two older approaches that preserve atomicity without any log, and understand why they were abandoned.

### Shadow Paging

Shadow paging maintains two versions of the database: the master contains only the changes of committed transactions; the shadow records the changes of uncommitted ones. Transactions modify only the shadow copy; at commit time, the DBMS atomically switches the root pointer so that the shadow becomes the new master, and the old master is eventually garbage collected. This is a `NO-STEAL` + `FORCE` system.

In implementation, the database pages are organized as a tree rooted at a single root page; the tree has two copies, the master page table and the shadow page table, and the root pointer always points to the current master. A transaction modifies only the shadow copy: pages it changes are copied to temporary space on disk, the shadow page table is updated to point to the new pages, and the master page table keeps pointing to the old ones. A commit is a single atomic overwrite of the root pointer — before the overwrite, the disk-resident database contains none of the transaction's changes; after it, all of them take effect at once.

Recovery is beautifully simple: UNDO is deleting the shadow pages, leaving the master and the root pointer alone; REDO is not needed at all. But the drawbacks stack up:

- committing flushes the page table, the root page, and every changed page — lots of random, non-contiguous writes and high commit overhead;
- copying the whole page table is expensive, when in fact only the paths leading to changed pages need copying;
- related data is scattered across different pages, fragmenting the data, and old pages need garbage collection;
- only one writer transaction (or a batch of transactions) is supported at a time.

### Journal File

Another approach: before modifying a page, first copy the original page into a separate journal file, and only then overwrite the official version; on restart, if a journal file exists, the DBMS blindly overwrites the pages with the originals, restoring the data to its state before the uncommitted transaction touched it. SQLite used exactly this scheme before 2010, and switched to write-ahead logging afterwards.

## Write-Ahead Logging

Shadow paging and the journal file both make physical backups for undo at the granularity of data pages, so their cost grows with the data volume. Write-ahead logging (WAL) takes an entirely different approach: it does not back up the data itself, it only appends a note of "who changed what, where, from what value to what value." Its rule: for every modification to the database, the DBMS first writes a log record to a log file on stable storage, and only then may it modify the disk page itself; the log retains enough information for the post-crash DBMS to perform the necessary UNDO and REDO.

WAL corresponds to the `STEAL` + `NO-FORCE` policy. Shadow paging commits with large writes to randomly scattered pages; the WAL log file is a purely sequential write, which is much faster than random writes. The best runtime combination paired with the fastest way to write — that is why almost every DBMS uses WAL. The price is slower recovery than shadow paging: after a crash, the log must be replayed.

Concretely, WAL has two iron rules; violating either can break atomicity or durability:

1. **Log records reach disk before data pages**: before the DBMS writes a database page back to disk, all log records corresponding to that page's changes must already be safely on non-volatile storage;
2. **Commit passes through the log before acknowledgment**: before announcing to the outside world that a transaction has committed, all of the transaction's log records (including the `COMMIT` record) must already be on stable storage.

The implementation flow: when a transaction starts, write a `<BEGIN>` record; when a modification happens, first append a record to the in-memory log buffer (the WAL buffer), then modify the page in the buffer pool; when the transaction finishes, write a `<COMMIT>` record, and flush the log before returning an acknowledgment to the application — a sequential, synchronous write, and one log page can hold many records. Afterwards, the buffer pool is free to write dirty pages back whenever it likes, as long as it does not violate the first iron rule. The DBMS can also use the group commit optimization: batch the logs of several transactions into one flush to amortize the fixed overhead; a flush is triggered when the log buffer fills up, or when enough time has passed since the last one.

### What Goes into a Log Record

Each update log record must contain at least the information needed to roll back or replay a single object's modification:

- Transaction ID: which transaction made the change;
- Object ID: which object was changed;
- Before Value: used by UNDO to restore the old value;
- After Value: used by REDO to re-apply the new value;
- assorted system-dependent data: for example timestamps and checksums.

### Three Logging Schemes

What to record, and how finely, depends on the implementation; there are three schemes:

- Physical Logging: records byte-level changes at specific locations in the database. A classic example is `git diff`.
- Logical Logging: records the high-level operations executed by transactions, not restricted to a single page. Each record carries less data than physical logging — one record can cover multiple tuples across multiple pages; but under non-deterministic concurrency control, recovery of concurrent transactions is difficult to implement correctly, and recovery must re-execute every transaction, which takes longer. Classic examples are the UPDATE, DELETE, and INSERT statements a transaction invokes.
- Physiological Logging: a hybrid of the two: log records target a single page but do not pin down the page's internal data organization — tuples are identified by page number plus slot number rather than hard-coded byte offsets, so the DBMS can still reorganize pages after a log record has reached the disk. This is the choice of the vast majority of DBMSs.

## Log Sequence Numbers (LSN)

On top of all this, WAL gives every log record a globally unique, monotonically increasing log sequence number (LSN). The various components of the system each track the LSNs relevant to them:

| Name | Location | Meaning |
|---|---|---|
| `flushedLSN` | Memory | Last record of the log on disk (how far the log has been flushed) |
| `pageLSN` | page x | LSN of the most recent update to page x |
| `recLSN` | Dirty Page Table | LSN of the first update to page x since it was last flushed |
| `lastLSN` | Active Transaction Table | Latest record LSN written by the transaction |
| `MasterRecord` | Disk | LSN of the latest successful checkpoint |

Every data page carries its own `pageLSN` — the LSN of the log record of the page's most recent update — updated whenever the page is modified; the in-memory `flushedLSN` is updated whenever the log buffer is flushed. Together they turn the first iron rule into a testable condition: before writing page x back to disk, the log must have been flushed at least far enough to cover `pageLSN_x`:

$$\textit{flushedLSN} \ge \textit{pageLSN}_{x}$$

### Transaction Commit and Transaction End

When a transaction commits, the DBMS first writes a `COMMIT` record into the log buffer, then flushes the log up to and including that `COMMIT` record. Only after the `COMMIT` record is safely on disk does the DBMS return a "committed" acknowledgment to the application. At some later point, the DBMS writes a `TXN-END` record, indicating that the transaction is completely finished in the system and will produce no more log records. `TXN-END` is internal bookkeeping and does not need to be flushed immediately.

### Transaction Abort and Compensation Log Records (CLR)

Aborting a transaction is essentially performing an undo for a single transaction, which calls for two new pieces of machinery. First, log records gain a `prevLSN` field: the LSN of the transaction's previous record. The DBMS uses it to chain each transaction's log records into a linked list, so undo walks the chain instead of scanning the whole log.

Second is the compensation log record (CLR): a record describing the action of undoing a previous update. A CLR has all the fields of an update record, plus an `undoNextLSN` pointer — the LSN of the next record to be undone. CLRs are appended to the log like any other record, but a CLR never needs to be undone; nor does the DBMS wait for CLRs to be flushed before notifying the application that the transaction has been aborted. These two points make transaction rollback both fast and robust.

The full abort flow: first append an `ABORT` record to the log buffer; then undo each of the transaction's updates in reverse order, writing one CLR per undone update and restoring the old value; after everything is undone, write the `TXN-END` record.

## Checkpoints: Save Points for the Log

WAL has a built-in nuisance: the log file grows forever. After a crash the DBMS must replay the whole log, and the bigger the log, the slower the recovery. The remedy is to take a checkpoint (checkpoint) periodically: flush the buffer pool's dirty pages to disk and record the progress in the log, so that recovery starts from the checkpoint instead of from the beginning of the log.

How often to take checkpoints is a trade-off: too often, and the running system's performance suffers; too rarely, and recovery time after a restart grows.

### Blocking Checkpoints

The most straightforward implementation:

- stop accepting new transactions and wait for all active transactions to finish;
- flush all in-memory log records and dirty pages to stable storage;
- write a `<CHECKPOINT>` record to the log and flush it.

This guarantees a consistent snapshot and easy recovery, but the system grinds to a halt while the checkpoint runs — poor runtime performance.

### Slightly Better Blocking Checkpoints and Two Tables

A step up: instead of waiting for active transactions to finish, pause them and record the system's internal state at the instant the checkpoint begins. That state consists of two tables, which will reappear throughout recovery:

- Active Transaction Table (ATT): the currently active transactions, one entry per transaction with `transactionId`, `status` (Running, Committing, Undo Candidate), and `lastLSN`; an entry is removed only after the transaction's `TXN-END` is written to the log;
- Dirty Page Table (DPT): pages in the buffer pool that have been modified but not yet written back to disk, one entry per dirty page recording `recLSN`; regardless of whether the transaction that dirtied a page is running, committed, or aborted, the page goes into the table.

### Fuzzy Checkpoints

The stop-the-world cost of blocking checkpoints is still too high; ARIES uses fuzzy checkpoints: while the checkpoint runs, other transactions keep running too. The DBMS marks the checkpoint's boundaries with two log records:

- `<CHECKPOINT-BEGIN>`: the checkpoint begins. When this record is written, a snapshot is taken of the ATT and DPT, referenced by the `<CHECKPOINT-END>` record; transactions started after the checkpoint began are not in the snapshot;
- `<CHECKPOINT-END>`: the checkpoint completes, containing that ATT + DPT snapshot.

After the checkpoint completes, the LSN of the `<CHECKPOINT-BEGIN>` record is written into the `MasterRecord` on disk. That is where recovery looks for the most recent checkpoint.

## ARIES: Recovery in Three Phases

ARIES (Algorithms for Recovery and Isolation Exploiting Semantics) is the recovery algorithm that IBM Research developed in the early 1990s for the DB2 system, and the classic paradigm of modern database recovery. First remember its three key ideas:

- Write-ahead logging: every change is logged before it is applied (`STEAL` + `NO-FORCE`);
- Repeating history during redo: on restart, replay all pre-crash actions as they happened, restoring the database to its exact state at the moment of the crash;
- Logging changes during undo: undo actions themselves are also logged (as CLRs), so that a crash during undo still cannot cause a change to be undone twice.

After a crash and restart, the DBMS executes three phases in order:

1. Analysis: scan the log forward from the checkpoint and rebuild the active transaction table and dirty page table as of the crash;
2. Redo: replay all actions from an appropriate point, restoring the database to the instant of the crash;
3. Undo: roll back, in reverse LSN order, the transactions that had not committed when the crash hit.

### Analysis Phase

Starting from the most recent checkpoint pointed to by `MasterRecord` (the position of `<CHECKPOINT-BEGIN>`), scan the log forward and rebuild the ATT and DPT:

- on a `TXN-END` record: remove that transaction from the ATT;
- on any other record: add the transaction to the ATT with undo-candidate status; on a commit record, change the status to committed;
- on an update record: if the affected page is not yet in the DPT, add it, with its `recLSN` set to this record's LSN.

The payoff at the end of analysis: the ATT tells the DBMS which transactions were active at the crash; the DPT tells it which dirty pages may never have reached disk.

### Redo Phase

The goal is to repeat history: reconstruct the database's state at the moment of the crash. Starting from the smallest `recLSN` in the DPT, the DBMS scans the log forward and re-applies every update — including updates of transactions that are about to be rolled back, and CLRs too. For each update record or CLR, skip it if any of the following holds; otherwise, replay it:

- the affected page is not in the DPT — the page is clean, so the change is already on disk;
- the page is in the DPT, but this record's LSN is smaller than the page's `recLSN` — the change was already propagated to disk;
- the page's `pageLSN` on disk is already greater than or equal to the record's LSN — the change already took effect (the page must be fetched from disk to check).

To redo an action, the DBMS re-applies the change from the log record and sets that page's `pageLSN` to the record's LSN. Note that redo generates no new logging and no forced flushes. At the end of the phase, the DBMS writes `TXN-END` records for all committed transactions in the ATT and removes them from it.

### Undo Phase

Finally, it rolls back the transactions that had not committed at the moment of the crash — those with undo-candidate status in the ATT. The DBMS works in reverse LSN order: at each step it undoes the record with the largest `lastLSN` in the ATT (the `lastLSN` values lead the way, so no traversal of the log is needed), writing one CLR per undone change. When every transaction has been rolled back, the DBMS flushes the log and is ready to accept new transactions.

### What If the DBMS Crashes During Recovery

- a crash during analysis: on restart, simply run the whole recovery again;
- a crash during redo: run redo again — replay is idempotent, and re-applying the same change yields the same result;
- a crash during undo: again, CLRs and `undoNextLSN` have it covered: a change that has already been undone will not be undone a second time.

There are two further engineering tricks to speed recovery up: in the redo phase, assume there will be no further crash and flush changes to disk asynchronously in the background; in the undo phase, roll back lazily — clean up a page's leftovers only when a new transaction actually touches it — and application writers should avoid long-running transactions.

## Why Recovery Is Fast: Idempotent Replay

Back to the opening question: why do modern DBMSs dare to use `STEAL` + `NO-FORCE`, the policy with the heaviest recovery burden? ARIES's answer: it turns recovery into something mechanical, repeatable, and interruptible. The redo phase never deliberates over "should this be replayed" — it simply repeats history, because replay is idempotent: applying the same change to the same data over and over yields exactly the same result as applying it once, so doing extra work never goes wrong. The deliberation is compressed into the two small tables of the analysis phase; the undo phase, armed with CLRs, can be interrupted and resumed at any time. Combined with fuzzy checkpoints, the cost at runtime is a few background flushes, and the cost of recovery is a single sequential scan starting from the checkpoint — and sequential scanning is exactly what disks do best.

## Summary

- Failures come in three classes — transaction, system, and media; recovery algorithms act both during normal operation and after failures, safeguarding atomicity and durability;
- buffer pool policy combinations: `NO-STEAL` + `FORCE` is the easiest to recover from but the most constrained at runtime; `STEAL` + `NO-FORCE` runs fastest and is the choice of nearly every DBMS;
- WAL's two iron rules: before a data page reaches disk, its log records must already be there; before a commit is acknowledged, the transaction's entire log must already be there;
- records carry LSNs, pages carry `pageLSN`, undo actions are written as CLRs, and a CLR never needs to be undone again;
- checkpoints evolved from blocking to fuzzy, resolving the tension between unbounded log growth and slow recovery;
- ARIES in three phases: analysis rebuilds the ATT and DPT, redo repeats history, undo rolls back in reverse LSN order and logs everything it does.
