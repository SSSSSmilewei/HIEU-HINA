> This lab guide was adapted into prose by the HIANA Association from the official MiniLab M9 page of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0), with additional notes on the in-site judged version; it is not the original text. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## [M9] Key-Value Database libkvdb (Judged In-Site)

### 1. Background: Key-Value Databases and Crash Consistency

Modern operating systems and applications rely heavily on efficient, reliable persistent storage: configuration management, caching, metadata storage, logging... In all of these, the key-value database (KVDB) is one of the most common building blocks. Compared with a traditional relational database, a KVDB is simple, easy to embed, and fast — which is why it is everywhere, from embedded systems to browsers and mobile devices.

Databases give us ACID — atomicity, consistency, isolation, durability — and among these, crash consistency is one of the great challenges of persistent storage design: the system may crash at any instant (power loss, a kernel panic, or kill -9), and after the reboot data must be neither corrupted nor lost, committed operations must survive, and no half-written, unrecoverable state may remain. Operating systems and databases answer with write-ahead logging, copy-on-write, atomic renaming, and other techniques.

In this lab you will implement libkvdb, an embedded key-value database library with crash consistency, and through it come to grips with persistence, a core problem of operating systems. Performance is not the point of this lab; correctness and crash consistency come first.

### 2. The Official API and Its Contract

You need to implement the following four functions; the interface is identical to the official one. The database is a single regular file holding all key-value data; the file format and the internals are entirely up to you. The descriptor obtained at open time can be stored in the struct kvdb_t passed in, and you may use read/write/lseek/fsync/fdatasync or mmap/msync.

```c
struct kvdb_t;  // defined in kvdb.h

int kvdb_open(struct kvdb_t *db, const char *path);
int kvdb_put(struct kvdb_t *db, const char *key, const char *value);
int kvdb_get(struct kvdb_t *db, const char *key, char *buf, size_t length);
int kvdb_close(struct kvdb_t *db);
```

- kvdb_open: initialize the database and associate it with the file at path; if the file does not exist, create an empty database; returns 0 on success, −1 on failure;
- kvdb_put: set the value of key to value, overwriting any previous value; returns 0 on success, −1 on failure;
- kvdb_get: look up key and copy the value into buf, at most length−1 bytes plus a trailing \0; returns the number of bytes copied (excluding the \0), or −1 if the key does not exist;
- kvdb_close: close the database and release its resources; returns 0 on success, −1 on failure.

Whatever the internals look like, the following two safety properties are mandatory:

- Process safety and thread safety: multiple threads in multiple processes may open the same database and access it concurrently for a long time; a key written by one process (thread) must be readable by the others;
- crash consistency of writes: the write syscall gives no guarantee of integrity — a write may reach the disk only partially.

### 3. The Correctness Criterion: Serializability

Suppose we could "observe" every access by every process and thread to the same kvdb. All operations must then be serializable: the puts and gets can be arranged into one global order that satisfies the following three properties:

- most-recent-write visibility: a get on a key returns the value written by the most recent put before that get in the global order; if no such put exists, return −1;
- sequential consistency: for any two operations with a happens-before relationship (operation a before operation b within one thread), a must also precede b in the global order;
- concurrency consistency: for two concurrent operations with no happens-before relation (say, two puts to the same key), every get that happens after both must return the same value — the system must behave as if one of the puts was picked as the winner.

The tests check these properties by running concurrent kvdb_put/kvdb_get workloads, randomly killing and restarting processes, and reopening the database file over and over; they also simulate crashes, in which a write issued after a synchronization syscall (fsync and friends) may survive only partially on disk.

Performance is not graded in this lab: a single "giant lock" can pass every test — but the mutual exclusion and the crash consistency must be rigorous.

### 4. Implementation Guide

#### 4.1 Mutual Exclusion: flock

The synchronization primitives from the lectures — spinlocks, mutexes, semaphores, condition variables — all serve threads in shared memory and bottom out in the futex syscall, which takes a memory address. But Linux isolates process address spaces by default: two independently created processes opening the same database cannot, by default, share a mutex (it is possible via a shared mapping plus futex). Whenever applications have a legitimate need, the operating system can deliver: Linux provides the flock (file lock) syscall, which locks a file to give mutual exclusion between processes, used exactly like pthread_mutex_lock — you may create a dedicated lock file (say, a.db.lock) or simply lock the database file itself:

```c
int fd = open("lock.file", O_CREAT | O_RDWR, 0666);
flock(fd, LOCK_EX);
// critical section
flock(fd, LOCK_UN);
close(fd);
```

#### 4.2 Crash Consistency: Write-Ahead Logging

Although we are building a database on disk, it is easiest to reason about it as a data structure in shared memory. Assume mutual exclusion is already correct, so one giant lock keeps us safe; yet a write to memory can silently "evaporate" unless it is explicitly flushed, as in this list insertion:

```c
void list_append(list_t *node, list_t *new_node) {
    new_node->next = node->next;
    new_node->prev = node;
    node->next->prev = new_node;
    node->next = new_node;
}
```

We want every operation on the data structure to be all-or-nothing: losing any one of the pointer assignments is a consistency disaster. The simplest reliable way to get crash consistency is write-ahead logging: before writing the data proper, append the operation's content (key, value) as a log record to a log area (you can carve out a section of the database file for this); only after the log has been made durable (fsync or fdatasync to disk) do you apply the operation to the data area and update the data structure; afterwards the record may be marked done or cleaned up. Every kvdb_open then performs a consistency check: scan the log and re-apply every recorded-but-not-yet-applied operation, bringing the database back to a consistent state.

> Do not use the sync syscall: sync performs an operating-system-wide synchronization across every mounted device. With a hundred disks each holding plenty of dirty data, calling sync merely to save one small file brings unacceptable overhead and latency.

#### 4.3 From Hash Tables to LSM-Trees

An in-memory key-value store (C++ unordered_map, Python dict, ...) usually uses a hash table: with O(1) "random access" in memory, a good hash function completes the key-to-value lookup in near-constant time. On a block-addressed storage device, however, this causes massive write amplification: consecutive puts scatter evenly across the buckets, and each put writes a whole block.

The core data structure of modern key-value stores is therefore the Log-Structured Merge Tree (LSM-tree): sequential writes far outperform random ones on storage devices (especially SSDs), so writes are buffered in memory, packed into small structures, and flushed in batches; the small structures are then repeatedly merged into medium and larger ones — cold data sinks to the bottom of the tree while hot data stays on top, exactly matching the key-value workload where recently written data is used most. Interested readers can study LevelDB, an excellent first project; RocksDB, also LSM-based, is widely used underneath distributed databases and message queues. This lab does not grade performance — any structure that is "good enough" will do.

### 5. In-Site Judging: Four Phases

The in-site judged version uses exactly the official interface: implement the four functions declared in kvdb.h, starting from the kvdb.c skeleton. A read-only driver does the judging — it reads one word from standard input to select a phase, performs the property checks inside the driver, and prints xxx ok or xxx FAIL; any implementation meeting the specification produces exactly the same output.

| Phase | What it checks |
| --- | --- |
| basic | single-threaded most-recent-write visibility, overwrites, and reopening the database |
| crash | write 6 keys, then truncate the file to 6 fixed offsets one by one, reopening and verifying all keys after each cut |
| threads | 2 threads write 60 keys each, verified in full after joining |
| multiproc | a child process writes while the parent reads, verifying cross-process visibility |

The "truncation" in the crash phase simulates a torn write at crash time: with the file cut at any byte offset, kvdb_open must still succeed, and every key must read back either some complete value that was once written, or "not found" — never corrupted garbage; kvdb_put returning 0 means the commit succeeded — committed operations must not be lost, and fsync and fdatasync are your friends.

Limits and constraints: keys and values are strings of at most 100 bytes; total writes per phase are at most 200 KB; the time limit is 4000 ms (compiled with -pthread) and the memory limit is 256 MB.

Three hints from the in-site judge statement are worth copying here. First, "append-only log + per-record checksum" is the easiest format to get right: on kvdb_open, replay the log sequentially and drop the trailing records whose checksums do not match (exactly the torn part of a crash); each put appends, calls fdatasync, and only then returns. Second, concurrent multi-process writes to the same file need flock (or fcntl record locks), and multi-threading additionally needs in-process mutual exclusion. Third, the most common architecture makes kvdb_open "replay the log to build an in-memory index, then serve gets from memory"; when replaying after a truncation, stop where the checksum fails instead of crashing.

### 6. Working Locally and with the Official Judge

The official route: run git pull origin M9 inside the lab repository to fetch the framework, then run make submit in the lab directory to submit to the official Online Judge (an Ubuntu 22.04 container with gcc 11.4; tokens are issued to your university email). M9's soft deadline equals its hard deadline — after the final exam — with no bonus points.

The in-site route: write and submit kvdb.c on this site's lab page; the four phases are judged instantly, and the environment matches the official judge. It is wise to first work out locally which property each phase demands, and to self-test crash and concurrency scenarios before submitting.

Please follow the AIGC policy in the lab instructions: parts unrelated to the OS (test scripts, utility code) may be AI-generated; for parts that touch OS interfaces (flock, fsync, mmap, ...), you may ask an AI how a syscall works, but you must make the calls, debug, and observe the results yourself.

### 7. Takeaways

- the minimal crash-consistency recipe: append the log, fdatasync it to disk, then write the data area, and replay on open — the essence of WAL;
- serializability = a global order exists: most-recent-write visibility, happens-before preserved, and a definite winner for concurrent writes;
- flock was born for cross-process mutual exclusion, futex for threads in shared memory — one problem, answers at two levels;
- on-disk structures trade off: hash tables bring write amplification; LSM-trees pay with sequential writes and level-by-level merges;
- correctness structure (mutual exclusion + WAL) before optimization — performance is not graded here.

### 8. Reading

- the official lab page (jyywiki OS/2026 labs/M9) and the in-site problem statement;
- the flock(2), fcntl(2), fsync(2), and msync(2) manual pages;
- the LevelDB handbook and the RocksDB documentation;
- Lecture 26 (file system implementation and crash consistency) and Lecture 27 (database systems) on this site.
