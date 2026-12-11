# Project 4 Guide: Concurrency Control

> This guide was compiled by the HINA Association from the official CMU 15-445 project documents (BusTub Project 3/4, 15445.courses.cs.cmu.edu, © CMU Database Group); the English and Chinese versions are aligned paragraph by paragraph. Compilation and translation © the HINA Association. For on-campus, non-commercial learning only; do not redistribute.

Project 4 gives BusTub transactions: you will implement optimistic multi-version concurrency control (MVOCC), letting concurrent transactions read and write the same tables without taking locks on each other. It is the finale of the four-project sequence and the first time you face real multi-threading and isolation levels. This page is the HINA architecture guide: we start with the official task landscape, then explain where MVCC lives in BusTub together with its core data structures and commit protocol, continue with the local build-and-test steps, and finish by mapping 2PL, timestamp ordering, optimistic concurrency control, and MVCC from Lecture 10 onto the project. Commands are quoted verbatim from the official documents and repository; wherever something is not spelled out, the official README prevails.

## 1. Official Task Overview (Fall 2024)

HINA follows the Fall 2024 official project: four required tasks, two optional bonus tasks, and two leaderboard benchmarks, completed individually. Before starting, run `git pull public master` to fetch the latest code and re-run cmake; the official page recommends reading the whole write-up once before writing any code—it is long, but the Task 1 and Task 2 sections are very specific, and missing them costs more than reading does.

| Task | What to do | Key points |
| --- | --- | --- |
| Task #1 Timestamps | 1.1 timestamp allocation; 1.2 the Watermark | A transaction's read timestamp at `Begin` equals the commit timestamp of the most recently committed transaction; commit timestamps increase monotonically and fix the serialization order; the watermark is the lowest read timestamp among in-flight transactions and must be computed in O(log N) |
| Task #2.1 Storage Format | `ReconstructTuple` and the `UndoLog` structure | The version chain = the newest version in the table heap + undo logs in the workspaces of transactions; replaying deltas from newest to oldest reconstructs any past version |
| Task #2.2 Sequential Scan | `CollectUndoLogs` and the MVCC SeqScan | Three cases: the stored version is already current for the read timestamp; it was changed by an uncommitted or newer transaction, so walk the version chain; it was changed by the current transaction itself (check the temporary timestamp) |
| Task #3 MVCC Executors | 3.1 insert; 3.2 commit and `TxnMgrDbg`; 3.3 generating undo logs; 3.4 update/delete and write-write conflicts; 3.5 stop-the-world garbage collection | Each transaction keeps at most one UndoLog per RID; on a write-write conflict the transaction becomes TAINTED and an `ExecutionException` is thrown |
| Task #4 Primary Key Index | 4.1 index insert; 4.2 index scan / delete / update; 4.3 primary-key updates | An index entry, once created, always points to the same RID; inserting into a deleted slot is an in-place update; updating a primary key = delete the old key + insert the new one |
| Bonus tasks (optional) | Abort; serializable verification | Bonus 1: actually roll back the changes of a TAINTED transaction; Bonus 2: optimistic backward validation at commit, adding the SERIALIZABLE isolation level |
| Leaderboard | The T-NET trading benchmark | Two benchmarks, snapshot isolation and serializable, ranked by throughput and space usage respectively |

Points distribution per the official page: reaching Task 4.1 earns about 80 points (another passage in the write-up says 85; the actual Gradescope score prevails), completing 4.2 and 4.3 brings 100, and the two bonus tasks add 20 more; all concurrent tests are public, and all hidden tests are single-threaded.

The official page is blunt about prerequisites: the correctness of this project depends on the correctness of Projects 1 and 2. Project 3 may be incomplete—you will simply rewrite most of the access method executors on top of MVCC storage; but Task 4.2 needs the "SeqScan as IndexScan" optimizer rule, and the leaderboard tests need the aggregation executor from Project 3.

## 2. Where MVCC Lives in BusTub

Up through Project 3, BusTub is a single-version database: each tuple has only its latest value. Project 4 adds multi-versioning without touching the table heap's structure: the table heap always stores the newest version, and every tuple additionally carries a chain of undo logs recording "what changed from the previous version to this one". The tuple in the table heap and its undo logs form a singly-linked list called the version chain—not every version is stored in full, only the deltas between versions. To read an old version, you "undo" the deltas written after your read timestamp, one by one, from newest to oldest. This follows the same idea as the delta table from the lecture notes, except BusTub does not persist anything: undo logs live in each transaction's in-memory workspace, and the transaction manager keeps a pointer to the newest undo log of every tuple. The official page notes that high-level versions of this protocol are used by systems such as HyPer and DuckDB.

For isolation levels, the project requires Snapshot Isolation: a transaction sees a consistent snapshot of the database as of its read timestamp, and writers do not block readers. Serializable verification is the optional bonus task. The protocol as a whole is optimistic: no locks anywhere, with conflicts surfacing only at write and commit time.

## 3. Architecture: Transaction Context, Version Chains, and the Commit Protocol

Transaction data lives in three places: the table heap (the newest tuples), the transaction manager (a `PageVersionInfo` per page, holding the pointer to each RID's newest undo log), and the transaction workspace (all undo logs written by that transaction). The connector between the three is `UndoLink`, defined by the officials as follows:

```cpp
/** Represents a link to a previous version of this tuple */
struct UndoLink {
  /* Previous version can be found in which txn */
  txn_id_t prev_txn_{INVALID_TXN_ID};
  /* The log index of the previous version in `prev_txn_` */
  int prev_log_idx_{0};
};
```

An `UndoLink { prev_txn_, prev_log_idx_ }` points at a specific index of some transaction's undo-log buffer. An `UndoLog` stores only the changed columns: `modified_fields_` is a boolean vector as long as the table schema marking which columns were updated; `tuple_` holds the partial tuple, whose values are read through a partial schema constructed for it; `ts_` is the commit timestamp this delta corresponds to; and `is_delete` marks the deletion of the whole tuple. Given a base tuple and a list of undo logs ordered newest to oldest, `ReconstructTuple` rebuilds the past version without looking at any timestamps, purely from what is passed in—so the caller must not feed it extra logs.

The transaction context (`Transaction`) tracks the runtime state: the read timestamp and commit timestamp, the write set (`AppendWriteSet` records the modified RIDs), and the undo-log buffer (`AppendUndoLog` / `ModifyUndoLog`). The high bits of timestamps have a special role: a commit timestamp ranges from 0 to `TXN_START_ID - 1` (`TXN_START_ID = 1 << 62`); when a transaction modifies a tuple it first stamps a "temporary timestamp" `TXN_START_ID + txn id` and swaps it for a real commit timestamp at commit time. Bit 62 rather than bit 63 is used so that temporary timestamps still compare correctly with `<` and `>`; transaction IDs and commit timestamps are two independently increasing counters—do not conflate them. During a sequential scan, seeing your own temporary timestamp means "I modified this"—read it directly; seeing someone else's means walking the version chain and replaying.

The official page provides pseudocode for the commit protocol; only one transaction may enter `Commit` at a time (serialized by `commit_mutex_`):

- Take the commit mutex.
- Obtain a commit timestamp—the officials remind you to use `.load() + 1` here rather than `.fetch_add(1)`; thinking about how `Begin` assigns read timestamps explains why.
- Iterate over the write set and stamp every modified tuple in the table heap with the commit timestamp.
- Set the transaction state to COMMITTED and update its commit timestamp.
- Update `last_committed_ts_` (here you may `.fetch_add(1)`).

Two more pieces matter on the write path. First, the atomic update helpers: `UpdateTupleInPlace` / `UpdateUndoLink` mimic a compare-and-swap and accept a check function; concurrent scenarios require `GetTupleAndUndoLink` / `UpdateTupleAndUndoLink` to read and write the tuple and its undo pointer atomically, or another transaction can slip into the gap between your check and your write. Second, write-write conflict detection: writing a tuple that is being modified by an uncommitted transaction, or that was already modified by a transaction whose commit timestamp is later than your read timestamp, is a conflict—the transaction becomes TAINTED and an `ExecutionException` is thrown; modifying your own modification is not a conflict. Garbage collection (Task 3.5) is stop-the-world: it is triggered manually only while all transactions are paused, walking the table heap and the version chains to determine which undo logs have become invisible to a transaction at the lowest read timestamp; only a finished transaction that no longer holds any visible undo log can be removed from the transaction map. The officials allow dangling pointers to reclaimed logs, on the premise that a correct scan never dereferences them—adding asserts of your own is recommended.

The official page repeatedly stresses one debugging tool: `TxnMgrDbg`, which prints the table heap contents and the version chain of every tuple; the official tests invoke it after each important operation. The gist of the official wording: if you come to office hours without this function written, you will be asked to go write it first—implement it early.

## 4. Local Build and Testing Tutorial

The build, dependency, and style-check workflow is identical to Project 3 (Ubuntu 24.04 / macOS, Debug configuration enables ASAN by default, `make format` / `make check-lint` / `make check-clang-tidy-p4`); see the Project 3 guide for the commands, and defer to the official README. Project 4 adds two interactive tools worth calling out.

First build the shell and rehearse a multi-transaction session (`\txn` switches transactions, `\dbgmvcc` dumps the version chain). The official example:

```console
make -j$(nproc) shell && ./bin/bustub-shell
bustub> CREATE TABLE t1(v1 int, v2 int);
bustub> INSERT INTO t1 VALUES (1, 1), (2, 2), (3, 3);
bustub> \dbgmvcc t1 -- call your `TxnMgrDbg` function to dump the version chain
bustub> BEGIN;
txn?> INSERT INTO t1 VALUES (4, 4);
txn?> \txn -1
bustub> SELECT * FROM t1; -- the newly-inserted row should not be visible to other txns
bustub> \txn ? -- use the id you see before
txn?> COMMIT;
```

For genuine concurrency, use the netcat shell: start the server, then connect from other terminals—each connection gets its own transaction context (your system needs nc installed):

```console
make -j$(nproc) nc-shell && ./bin/bustub-nc-shell
# in another terminal
nc 127.0.0.1 23333
```

Unit tests: the build system turns every `*_test.cpp` under `test/` into a make target of the same name, with the compiled binary placed under `./test/` (see the official `test/CMakeLists.txt`; target names follow the official build files). Taking the `TxnTimestampTest` of Task 1 as an example:

```console
make -j$(nproc) txn_timestamp_test
./test/txn_timestamp_test
```

Likewise there are `txn_scan_test` (should fully pass after Task 2.2), `txn_executor_test` (after Task 3, including the garbage collection cases), `txn_index_test` and `txn_index_concurrent_test` (Task 4; the latter is the project's first concurrent case), and `txn_abort_serializable_test` (the bonus tasks); `make check-tests` runs everything at once.

To test the serializable isolation level, run `set global_isolation_level=serializable;` inside the shell, or pass `--serializable` to the netcat shell. To submit, run `make submit-p4` in the build directory to produce `project4-submission.zip`; if ASAN interferes with debugging, the same `cmake -DCMAKE_BUILD_TYPE=Debug -DBUSTUB_SANITIZER= ..` disables all sanitizers.

## 5. Bridging Lecture 10: Where 2PL, TSO, OCC, and MVCC Each Land

Lecture 10 sorts concurrency control into four schools; against Project 4, each checks out as follows:

- **MVCC (the backbone of this project)**: the version chain plus snapshot isolation is the lecture's "maintain multiple physical versions per logical object" made concrete—writes never overwrite old versions, reads take a snapshot by timestamp, and writers do not block readers.
- **TSO (timestamp ordering)**: the project orders transactions with two sets of timestamps—the read timestamp bounds the visible versions, and the commit timestamp fixes the global serialization order. Timestamps are the referee of this optimistic protocol.
- **OCC (optimistic concurrency control)**: the tone is optimistic—no locks are taken anywhere, and conflicts surface at write time (a write-write conflict aborts) and at commit time (the backward validation of Bonus Task 2: intersecting read/write sets with transactions that committed after the current one started). The lecture's three OCC phases map onto the project as: the private workspace = the transaction's write set and undo-log buffer; validation = the commit-time check; installation = stamping timestamps at commit.
- **2PL (two-phase locking)**: this project does not implement it. In earlier semesters (Fall 2022 and before), Project 4 was a different assignment: implementing a pessimistic LockManager with multiple lock modes and isolation levels, plus a background thread that periodically builds a waits-for graph to find deadlock cycles and picks a victim to abort. Older blog posts describing "Project 4 as a lock manager" refer to that version; the Fall 2024 codebase still keeps the lock manager hooks (the executor context holds a pointer to one), but the assignment has moved wholesale to MVCC.

The watermark and garbage collection correspond to the version-space management that the lecture flags as specific to MVCC: as long as a transaction with a low read timestamp is alive, the old versions (undo logs) it might read cannot be reclaimed—which is also why the officials trigger stop-the-world collection only while all transactions are paused. The isolation-level trade-offs echo the lecture too: snapshot isolation blocks dirty reads and non-repeatable reads but not write skew; Bonus Task 2 closes the last gap with commit-time backward validation, at the price of serialized commits and possible aborts. Deadlocks vanish under an optimistic protocol—without locks there are no wait cycles.

## 6. Tips for HINA Students

Dependencies and order: Project 4 sits on Projects 1 and 2 (the officials' own words), so pass the on-site Proj1 and Proj2 judged assignments first. You can still score full marks on Project 4 with an incomplete Project 3, provided you accept rewriting those executors on top of MVCC. For pacing, finish Lecture 10 (transactions and concurrency control) first, then read the official write-up end to end before coding—the officials say outright that this beats skimming as you go.

Practical advice: implement `TxnMgrDbg` early, and light up the test suites one by one following the official milestones (TxnTimestampTest → TxnScanTest → TxnExecutorTest → the index and concurrent suites → the bonus tasks). The officials also warn that the climb from 80 to 100 points may take as long as everything before it—taking care of the more important things in your life first is a legitimate choice. And as always, academic integrity: do not publish your implementation or debugging details.
