> This page was written by the Haina Association (INAA) based on the MIT 6.1810 (Fall 2024) course materials and the papers cited herein, for in-site bilingual teaching; the course and the papers are copyrighted by MIT and their original authors, and are used for non-commercial study within our school only.

## Lecture 15: File System Performance and Fast Crash Recovery (Paper Reading)

Lectures 13 and 14 took xv6's file system and log apart: the log makes a system call's multi-block disk updates either all land or all vanish, so crash recovery scans the log instead of the whole disk. This lecture reads the real history of Linux: ext2 had no journal and relied on fsck's full-disk repair after crashes; Stephen Tweedie's journaling design turned it into ext3, the default Linux server file system and the template for a decade of "journal + in-place" file systems. Keep two questions at hand while reading: why can a journal compress recovery time from hours to seconds, and what does it pay for that?

### Paper information

| Item | Content |
| --- | --- |
| Paper | Journaling the Linux ext2fs Filesystem |
| Author | Stephen C. Tweedie (Red Hat / University of Edinburgh) |
| Year and venue | 1998, 4th Linux Expo; extended 2000 USENIX version, "Journaling the Linux ext2fs Filesystem: What it really does" |
| Place in the course | Lecture 15 reading (file system performance and fast crash recovery) |
| How to read | About ten pages, no mathematics; focus on the design-tradeoff sections and compare with the xv6 text's Chapter 11 (the log layer) |

### A section-by-section guide to the paper

The paper's narrative arc is itself a lesson in "how to argue for a design". It opens by tallying the old costs: fsck takes tens of minutes on large file systems and sometimes repairs by guesswork — quantifying the pain first, to convince the reader the problem is worth solving. It then presents the journaling protocol, and it is worth noticing how the author defines the crash semantics cleanly with just three concepts: descriptor, data, commit record. The bulk of the paper goes to design tradeoffs: whether to journal data, how often to commit, how big a transaction, how large the journal — each with a quantitative estimate; this is the part most worth reading closely, and the source of this lecture's study questions. The ending compares alternatives: log-structured file systems make the log the only form of storage, while ext3 keeps the in-place structures and treats the journal as an aid — the author argues the latter wins on read performance and migration cost. Decide for yourself first, then read the comparison.

### Background and problem: ext2 without a journal

First, pin down "crash". We do not mean bad sectors — that is a different discipline — but "the machine loses its memory mid-write": power loss, a kernel panic, an administrator pulling the plug. Modern drives also carry write caches of their own, so even when the operating system believes it "wrote A, then B, then C in order", the order that actually reached the platters may differ. A file system must give a deterministic answer to such interruptions: after reboot, the on-disk structures are either consistent, or deterministically repairable.

ext2's on-disk layout is the classic Unix layout: superblock, block bitmaps, the inode table, data blocks. A file is strung together by the direct and indirect block pointers in its inode, and a directory is a table of "file name to inode number". The layout has one fundamental property: a single logical modification touches several mutually distant blocks. Appending one block to a file writes at least four places: the new data block, the indirect block (if the file is long enough), the length and pointer in the inode, and the occupancy bit in the bitmap.

A crash can land between any two of those writes. If the power dies after the data block but before the bitmap, the recovered system has "data on disk that nobody claims"; the other way round, "the bitmap says occupied, but no file points at it". Directory operations are worse: creating a file writes the directory block, the inode, and the bitmap; any missing step can leave "a directory entry pointing at a nonexistent inode". Someone must fix the inconsistencies — ext2's answer was fsck: at boot, scan all the file system's metadata — inode table, directory tree, bitmaps, link counts — cross-check them pairwise, and repair mismatches by heuristic guesswork.

fsck has two fatal flaws. First, it is slow: it must read all the metadata before concluding anything, so time grows with the file system — tens of minutes to hours on large servers, with the machine unusable throughout, while what users want is seconds. Second, it is unreliable: the heuristics sometimes cannot tell which side is right and must ask a human; a wrong guess can make things worse. The paper's motivation is plain: crashes are inevitable, repair must be automatic, and it must be fast — so we need a write discipline that keeps the disk consistent, or able to return to consistency quickly.

### The core idea: journal first, in place later

Tweedie's answer is write-ahead logging. Carve a contiguous journal region out of the ext2 disk and adopt a new write discipline:

- Step one, write everything this transaction modifies (with the target block numbers) into the journal, then write one commit record. Until the commit record is down, the modification never happened.
- Step two, write the same contents back to their original locations in the file system (the checkpoint).
- Step three, that stretch of the journal is reusable; advance the head.

Recovery then does exactly one thing: scan the journal from the start; replay every transaction that has a commit record (write the journaled blocks back to their original positions again), and discard anything without one. Two properties follow: replay is idempotent — replaying a transaction that already landed changes nothing; and truncated transactions simply do not exist, so no half-applied modification survives. The journal turns "atomicity of multi-block updates" from "hope the power stays on" into "the power may cut whenever it likes".

One performance decision matters most: transactions can be merged. By default ext3 commits once every five seconds; all system calls' modifications in that window accumulate into one transaction that is journaled and committed together. Two gains follow: the fixed costs of a commit (journal writes, commit record, briefly blocking new calls) are amortized over a lot of work, and when several system calls touch the same block the journal holds only the final version (write absorption).

Concretely, the journal region is a sequence of records: each transaction begins with a descriptor block (listing the original block numbers that follow), continues with snapshots of the modified blocks, and ends with a commit block. Recovery walks the sequence: a complete "descriptor—blocks—commit" is replayed; a broken tail ends the walk. The journal is not an infinitely appended file but a circular buffer: once checkpointing finishes, the head advances and the space is reused. Once you grasp "circular buffer + the commit record decides life or death", every one of the paper's discussions about journal size and commit frequency has somewhere to land.

### The life of one write

String the mechanism together along one concrete path. The application calls write to append to a file: the file system fixes up the inode and bitmap in cache — for now they are just dirty in-memory blocks; in ordered mode the data blocks themselves go straight to their original disk locations first. At commit time (the five seconds elapse, or an fsync forces the issue), the file system writes snapshots of all the transaction's metadata blocks into the journal and writes the commit block — from that instant the transaction "is committed". Later, checkpointing writes the snapshots back to their original locations. A crash before the commit: all is as before, the journal stub is discarded. A crash after the commit: recovery replays the journal, and the snapshots land in place again. Note that no one "computes the result and then decides whether to write" — the file system merely follows the write discipline mechanically, and correctness is a property of the discipline itself.

### Three journaling modes: choosing between metadata and data

What goes into the journal is the file system's biggest degree of freedom. ext3 offers three positions:

| Mode | Journaled | Ordering of data vs. metadata | Character |
| --- | --- | --- | --- |
| journal | metadata + file contents | everything goes through the journal | safest, rolls back written data; heaviest write amplification |
| ordered | metadata only | file contents hit disk before metadata commits | the safety/performance compromise, long the default |
| writeback | metadata only | unconstrained | fastest; after a crash a new file may show old contents |

Why journal only metadata by default? File content blocks are inherently "allowed to be incomplete after a crash" — users already accept losing the last few seconds of writes; what is unacceptable is broken metadata: directories pointing at nonexistent inodes, bitmaps contradicting reality — errors that make the whole file system unusable. Metadata-only cuts the journal traffic by more than half. But it hides a trap: if the new data block is not yet on disk while the journaled inode has already committed to "pointing" at it, a crash can expose old file contents, or even unzeroed leftovers. The ordered mode's countermeasure does not change the protocol: before committing, write this transaction's data blocks to disk (the paper's "dependent data"), then commit the metadata — pushing the worst case back to "lose a few seconds of writes".

On your own Linux box you can inspect the dial directly:

```bash
dumpe2fs -h /dev/sda1 2>/dev/null | grep -i journal
mount | grep ext
```

### Where fast recovery comes from

Now the first motivating question. fsck is slow because its subject is "all the metadata of the entire file system" — recovery cost scales with file system size. Journal recovery's subject is "the blocks written in the last few seconds before the crash" — recovery cost scales with recent work; replaying a few megabytes of journal usually finishes within a second. It is the same lesson as xv6's log: the cost of crash recovery should be set by the amount of unfinished work, not by the size of the warehouse.

### Comparison with the xv6 log layer

Put the paper next to Chapter 11 of the textbook and the skeletons are isomorphic: both buffer changes, gather a transaction, commit once, then install; both recover by scanning the log and replaying complete transactions. The differences are all in engineering tradeoffs:

| Dimension | xv6 log | ext3 |
| --- | --- | --- |
| Commit timing | immediately at the end of each system call | every five seconds by default |
| Transaction size | one system call (30-block cap) | all system calls within a few seconds |
| Concurrency during commit | new system calls block | old transactions install while new ones are accepted |
| Write amplification | journal written once per transaction | amortized by merging and absorption |
| Data | xv6 journals data blocks; no metadata/data split | ordered by default: metadata only |

Read this table backwards once: xv6 chooses "commit at once, freeze everything" because a teaching kernel wants the shortest chain of reasoning; ext3 chooses "batch for five seconds, run concurrently" because production wants throughput. The paper's value is that it puts a price tag on every step of that extra complexity. While reading, match xv6's `begin_op`/`end_op` against the paper's running/committing transactions one to one.

Now walk xv6's commit details once more, to confirm the isomorphism is no illusion. Chapter 11's flow: inside the system call, `log_write` registers each to-be-modified block in the log region; `end_op` triggers the commit — write the log header, write the log body block by block, write the header a second time to mark it committed; then install (copy) the logged blocks to their original locations; finally advance the head. ext3's descriptor block is the log header, the commit block is "the second header write", installation is the checkpoint, and advancing the head is journal reuse. Even the small quirk of "writing the header twice" is identical on both sides — because the minimal requirement of atomicity is that "the transaction's fate is decided by whether one particular block reached disk". xv6's code is only a few hundred lines; having read it closely, you will find that every "design tradeoff" in the paper is something you have already pushed through with your own hands in the minimal model.

### Open problems and what came after

Journaling is not a free lunch. First, write amplification: metadata is written twice by default (journal plus original location), and ordered mode adds a data flush round-trip; in the SSD era that overhead motivated file systems designed against the flash translation layer directly. Second, journal management itself: the journal cannot grow forever; checkpointing must advance, and when the journal fills the system must stop and install old transactions first — exactly xv6's behavior when its log fills, the same "stall point" on both sides. Third, the semantic boundary: a five-second commit means "the system call returned success" is not "the data is durable"; applications that need the guarantee must call fsync to force a commit — that is the interface databases used to coexist with ext3.

The paper was written while ext3 was still being designed, and some parameters drifted from the final implementation; the author updated them item by item in the 2000 extended version. The historical outcome: ext3 served for nearly a decade; ext4 inherited the journaling (journal checksums, larger transactions); later came journal-first designs like btrfs and a new generation aimed at NVMe — but the three steps "journal first, then in place, the commit record decides life or death" have not changed to this day.

### Questions to think about

- Appending one block to a file writes which four on-disk structures? What will fsck see if the crash lands between any two of the writes?
- Why must the commit record be written last? If it were written before the journal body, what would recovery do?
- In ordered mode, why must data reach disk before metadata? Name an observable post-crash error when that order is violated.
- ext3 accepts new transactions while old ones install; which structural property of the journal does that rely on? Why can xv6 skip it?
- An application requires "write returning success means durable". What must it do on a default five-second ext3, and what does that cost?
- What happens when the journal fills? Compare with xv6's log cap (LOGSIZE): which side behaves more like a "stall"?
- Replay must be idempotent. Construct a case where "one block is replayed twice in a single recovery" would go wrong, and name the rule of the protocol that prevents it.
- ext3's journal is itself an on-disk data structure; who guarantees its consistency? (Hint: why does the descriptor-plus-commit-record combination not need yet another journal behind it?)
