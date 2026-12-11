# Optional Lecture: Cache Coherence — Frangipani

> This page follows the official MIT 6.5840 materials (© MIT), lightly edited. For internal study use only.

This page corresponds to Lecture 11 of the spring 2020 course. The assigned paper is **Frangipani: A Scalable Distributed File System** by Thekkath, Mann, and Lee (SOSP 1997). Frangipani is a distributed file system transparent to applications, and it packs a whole set of hard problems — cache coherence, distributed transactions, and distributed crash recovery — into one design: a complete worked instance of themes that recur throughout the mainline course. There is a 2020 recording with Chinese subtitles (episode 11 of the spring-2020 Bilibili playlist); read this page first, then the paper and the video.

## Why Are We Reading This Paper?

- **Cache coherence**: each workstation caches file data, yet reads must still see the most recent writes — a complete engineering instance of the "linearizability" topic of Lecture 8.
- **Distributed transactions**: operations such as create-file and rename touch multiple disk blocks; Frangipani makes them atomic, with no half-done states leaking out.
- **Distributed crash recovery**: any workstation may crash at any moment; recovery is performed by another workstation while the file system stays available.
- **The interaction among the three**: the same locks must both "reveal" writes and "conceal" writes, with the log in between — how the three mechanisms interlock is the heart of the paper.

## The Intended Use: A File System for One Lab

Frangipani's target environment is a single lab of collaborating engineers — the authors' own research lab, where people program, process text, and read e-mail at the workstations in their offices. Two features characterize this setting:

- most file access is to the user's own files — exclusive use is the common case;
- but any file may need to be shared among any of the workstations — collaboration between users, or one user logging into several workstations.

So the design goal in one sentence: make exclusive access (the common case) fast, and sharing (the occasional case) correct. When the paper was written, this was a very common workstation scenario.

## Overall Design: Simple Shared Storage, Complex Clients

Frangipani is a network file system that is completely transparent to existing applications: text editors and the like run unmodified, much like Athena's AFS. The overall structure:

```text
[ applications: editors, compilers, e-mail, ... ]
                 |
[ workstations running Frangipani ] ---- [ lock server ]
                 |
                 v
[ Petal: fault-tolerant, striped shared block storage ]
```

- Petal is a block storage service: replicated, striped, and sharded for performance.
- What Frangipani stores in Petal is just what an ordinary hard-disk file system stores: directories, i-nodes, file content blocks, free bitmaps.
- Frangipani itself is a decentralized file service: each workstation caches the data it uses, which is where the performance comes from.

Why is this design good for the intended use?

- **Strong consistency**: what humans expect of a file system is reads seeing the latest writes, and Frangipani's locks deliver exactly that.
- **Write-back caching**: all updates are applied first in the workstation's cache only — creating files, creating directories, rename all touch the cache first; if everything needed is already cached, an update proceeds without any RPCs. This is also why the file-system code must reside in the workstation, not in a server.
- **Complexity in the clients, not the shared servers**: one more workstation adds CPU power as well as load. Complex central servers were the recognized bottleneck of earlier systems such as NFS and AFS.

## Challenge 1: Cache Coherence

Suppose WS1 wants to create and write /grades: it reads the / information from Petal into its cache, then adds an entry for "grades" **in the cache only**, without writing back — what if it wants to keep modifying? Now WS2 runs `ls /` or `cat /grades` and reads the stale data still in Petal; write-back caches make stale reads a threat to be taken seriously. This is the **coherence** problem.

Frangipani's goal is **caching AND linearizability**: reads always see the last write. Cache coherence protocols are common in multi-core CPUs, file servers, and distributed shared memory.

Frangipani's coherence protocol (simplified) has a lock server (LS) with one lock per file/directory:

```text
lock server (LS): one lock per file/directory
  file    owner
  --------------
  x       WS1
  y       WS1

workstation (WS) Frangipani cache:
  file/dir  lock  content
  ------------------------
  x         busy  ...
  y         idle  ...
```

The rules on the workstation side: don't cache unless you hold the lock; acquire the lock, then read from Petal; write modified data to Petal, then release the lock. A held lock is either busy (using the cached data right now) or idle (holding but not using it at the moment) — idle is already an optimization (data stays cached for fast reuse). The locks are really named by i-numbers; the lock server understands nothing about file systems or Petal. The protocol has just four messages:

- request (WS → LS): ask for a lock;
- grant (LS → WS): hand the lock over;
- revoke (LS → WS): ask for the lock back;
- release (WS → LS): give the lock up.

A complete example: WS1 modifies file z, then WS2 reads z.

```text
WS1                       LS            WS2
read z
  --request(z)-->
                          owner(z)=WS1
  <--grant(z)---
(read+cache z data from Petal)
(modify z locally)
(cached lock now idle)
                                        read z
                          <--request(z)--
  <--revoke(z)--
(write modified z to Petal)
  --release(z)-->
                          owner(z)=WS2
                            --grant(z)-->
                                        (read z from Petal)
```

The point: the locks plus the rules force reads to see the last write, and "last write" is itself defined by the locks. Note also: before releasing a lock, the workstation must write back the modified **file content along with the meta-data** to Petal, so the next owner of the lock reads the newest content from Petal — coherence for content as well as meta-data.

Optimizations are already hiding in the protocol: the idle state is one; besides, Frangipani distinguishes shared read locks from exclusive write locks, so several workstations can read the same file at once.

## Challenge 2: Atomicity

What if WS1 and WS2 concurrently create /a and /b in the same directory — will they overwrite each other's changes to /? There is no central file server to sort this out: this is the **atomicity** problem. Are partially complete multi-write operations visible? A file create initializes an i-node and then adds a directory entry; could a rename leave both names visible, or neither?

Frangipani implements transactional file-system operations:

- one operation corresponds to one system call (create file, remove file, rename, ...);
- the workstation first acquires locks on **all** the data it will modify;
- it performs the operation with all locks held;
- only after the entire operation is complete does it respond to a revoke and release locks.

So no other workstation ever sees a half-done operation, and no other workstation can perform a conflicting update at the same time. Notice the same locks doing two opposite things: for cache coherence they **reveal** writes; for atomic transactions they **conceal** writes.

## Challenge 3: Crash Recovery

What if a workstation dies while holding locks? The others want to keep working. Can we just revoke the dead workstation's locks? It may hold modified, not-yet-written-back data in its cache; worse, it may **already have started writing back** — say, the new directory entry is in Petal while the i-node is not yet initialized. Wait for it to reboot? It may never come back.

Frangipani's answer is write-ahead logging (WAL): before writing any of an operation's cached blocks to Petal, first write the log to Petal. So even if the crashed workstation did only some of the Petal writes, whoever recovers can finish the rest from the log. Two arrangements here are unusual:

- **A separate log for each workstation**: avoids a logging bottleneck and suits the decentralized design; the cost is that updates to a given file are scattered over many logs.
- **The logs live in shared Petal storage, not on local disks**: WS2 can read WS1's log to recover WS1 — exactly what makes recovery-by-others possible.

What goes in the log? The paper is not explicit — the notes say "a bit of guess-work" — but a reasonable reading is:

- a log sequence number;
- an array of updates, each (block number, new version number, address, new bytes);
- only meta-data updates — no file content.

For example, "create d/f" produces a log entry with a two-entry update array: add an "f" entry (with the new i-number) to d's content block, and initialize the i-node for f. The log entry starts out in the workstation's local memory only.

When the lock server revokes a lock on **modified data**, the workstation must complete three steps in order (log first, data second — the heart of WAL):

1. force the entire log to Petal;
2. send the cached updated blocks to Petal;
3. only then release the locks to the lock server.

Recovery itself: when WS1 crashes holding locks, **nothing happens at first** — until WS2 requests a lock WS1 holds: the LS sends a revoke to WS1, gets no answer, times out, and tells WS2 to recover WS1 from WS1's log in Petal. WS2 reads WS1's log, performs the Petal writes the log describes, and tells the LS it is done; only then does the LS release WS1's locks. Every log lives in Petal, readable by any workstation — that is the key to the whole scheme.

The genuinely hard part: recovery replays just one log, while other workstations' modifications to the same files are interleaved with it — why is that safe? Consider:

```text
WS1: delete(d/f)                crash
WS2:               create(d/f)
WS3:                                  recover WS1
```

WS3 is recovering WS1 and never even looks at WS2's log. Won't recovery replay the delete? **No** — the defense is **version numbers**: every meta-data block (i-node) in Petal carries a version number, and each logged operation records the block's version plus one. During recovery an operation is replayed only if its version is greater than the block's current version — that is, only the part of the operation "not yet written" gets completed. Above, WS2's create already bumped d's version, so WS1's logged delete is simply dead.

Does WS3, while recovering, need to acquire the d or d/f lock? No: if the block's version is unchanged since before the operation, WS1 never did its write and so never released the lock; nobody else can hold it — WS3 may update Petal directly, safely.

The log does not hold **file content** — with consequences:

- content writes may reach Petal in an order different from the order in which the application called write();
- without a crash, the locks hide this reordering, so it does not matter;
- after a crash, Petal may be left holding a random subset of the recent writes;
- for most programs this is fine — after a crash the program's output was unlikely to be complete anyway; careful programs (a text editor, a database) use fsync(); this mirrors Linux with a local disk.

Finally, network partitions. WS1 holds a lock; a partition happens; WS2 decides WS1 is dead, recovers it, and releases WS1's locks. If WS1 is actually alive, can it later write data covered by that lock? No — locks carry **leases**: the owner may not use a lock past its lease period, and the LS does not start recovery until the lease expires. Paxos is hiding in here too: the configuration managers for the lock servers and the Petal servers all use Paxos, so that despite a partition there are never two lock servers, and each Petal shard has exactly one primary.

## Petal: Fault-Tolerant Block Storage

Petal gives Frangipani fault-tolerant storage, and is worth a look on its own:

- the interface is block read/write, compatible with existing file systems;
- it looks like one huge disk, but is really many servers with many disks — big and fast;
- data is striped in 64-KB blocks;
- a virtual disk: a 64-bit sparse address space, allocated on write, with an internal address-translation map;
- primary/backup replication (one backup): the primary sends each write to the backup;
- Paxos elects the primary for each virtual address range.

Petal's own recovery is neat too. Let S1 and S2 be a pair; S1 fails and S2 carries on alone; when S1 restarts it has missed a lot of updates — but S2 remembers a list of **every block it wrote**, so S1 only has to re-read those blocks, not the whole disk. Petal uses logging internally for the virtual→physical map and the missed-write list.

## Performance and Limitations

Numbers from 1997 are hard to judge directly, but two questions are always fair: does the system saturate the hardware (disk bandwidth, network bandwidth)? Does total throughput grow with more hardware — does each added Frangipani workstation contribute capacity as well as load? Scenarios to care about: reading and writing lots of little files (e.g. my e-mail), and reading and writing huge files.

Small files (paper Figure 5): the x-axis is the number of active workstations, each running a file-intensive benchmark over its own files and directories; the y-axis is the completion time of a single workstation. The curve is flat — no significant shared bottleneck; good scaling. The natural explanation: each workstation mostly serves itself from its own cache, and Petal's many disks add parallel I/O.

Big files: a single disk delivers 6 MB/s; Petal stripes past that:

| item | value |
| --- | --- |
| one disk | 6 MB/s |
| 7 Petal servers × 9 disks each (raw disk bandwidth) | 336 MB/s |
| through Petal | only about 100 MB/s |
| one Frangipani workstation, write (Table 3) | 15 MB/s — limited by the network link |
| one Frangipani workstation, read (Table 3) | 10 MB/s — weak pre-fetch (could be 15 MB/s) |

With many workstations (paper Figures 6 and 7): reads scale well with more machines; writes hit the hardware limits of Petal (and replication doubles the write volume). What workloads would hurt Frangipani? Lots of read/write sharing? Lots of small files?

And the limitations:

- it is most useful for, say, programmer workstations — elsewhere, not so much: a file system is not a great API for many applications (e.g. a web site);
- Frangipani enforces permissions itself, so **the workstations must be trusted** — Athena could not run Frangipani on its public lab workstations;
- the Frangipani/Petal split is a little awkward: both layers log; Petal may accept updates from a workstation that is actually "down"; and there are more RPC messages than in a simple file server.

## Connections to the Mainline Course

- **Lecture 3, GFS**: Petal and GFS both build storage as a shared service, but Petal is a "disk" while GFS faces applications directly; Frangipani offers strict file-system semantics where GFS relaxes consistency for huge files and throughput. Both put the complex logic in the clients and keep the servers simple.
- **Lecture 8, linearizability**: Frangipani's lock protocol exists to have caching and linearizability at once; Lecture 16's memcached is the opposite end — giving up strong consistency for speed. The two mark the ends of a spectrum for cache-based systems.
- **Lectures 4 and 6, Paxos and Raft**: Frangipani itself contains no consensus, yet Paxos in the configuration managers of the lock server and Petal guarantees uniqueness — another example of consensus quietly doing its job in a corner of the system.
- **Lecture 11 (2PC) and Lecture 12 (Spanner)**: Frangipani's "take all the locks, do it in one go, then release" is the plainest multi-machine transaction; Spanner does the same with cross-machine consensus plus two-phase commit, across data centers. Genealogically, Frangipani (1997) is the ancestor.

Ideas worth remembering: **complex clients sharing simple storage may scale**; cache coherence; distributed transactions; distributed crash recovery; and the interactions among them — themes the rest of the mainline course keeps revisiting.

## Paper Reading Guide

- Read with the core picture in mind: the file-system code runs in the workstations, and Petal is just a reliable shared disk. Keep asking yourself: on which machine does this happen?
- Focus on the coherence protocol: the four lock messages, shared read vs exclusive write locks, and write-back-before-release — read it as a worked example of linearizability.
- Crash recovery: per-workstation logs in shared storage, version numbers against stale replay, leases against the "back from the dead". The official FAQ question — "WS1 modifies an i-node, WS2 modifies the same i-node, WS1 crashes" — is precisely about version numbers.
- Performance (paper Figures 5-7, Table 3): small-file scaling and big-file hardware limits; think about which workloads would hurt.
