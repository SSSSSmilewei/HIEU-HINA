> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 26 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 26: File System Implementation

### 26.1 Implementing Data Structures on a Block Device

A file system is a data structure: as the previous lecture said, anything that implements readdir, mkdir, getattr, open, ... is a file system — procfs, sysfs, even a Galgame file system qualify. This lecture implements one on a block device (a block-accessible sequence of bytes). Three primitives suffice: bread (load), bwrite (store), and bsync (__sync_synchronize) — which sounds worrying again: is this not the devil's box once more?

Real block devices are themselves data structures stacked on data structures: the GPT partition table (part of UEFI) carves out partitions like /dev/nvme0n1p1; LVM groups physical volumes (PVs) into volume groups (VGs) and slices logical volumes (LVs) out of them — one-to-many, many-to-one, many-to-many all allowed; user-space tools such as vgdisplay, lvextend and resize2fs operate on these structures, and a strace reveals every move; the NVMe namespace is "LVM at the hardware level".

The first cost of implementing a file system is amplification: bread and bwrite must move whole blocks, so updating a single byte (a file's modification time) still means read-modify-write of a block; on an SSD the FTL's map-table updates amplify it further. The remedy is again caching: keep a copy in faster memory, let bread/bwrite hit the cache first and go to the device only on a miss; write-back is asynchronous, and locality helps by keeping related metadata together.

### 26.2 Requirements Analysis and the Superblock

First, requirements: what must be persisted? Three things — file data (bytes), file metadata (name, size, permissions, timestamps, ...), and the directory structure (the mapping from names to files). The core data structure questions follow: how is metadata stored? What structure maps a file's virtual block numbers to physical ones? How are directories implemented?

Measurements of real file systems yield a few regularities: most files are small (on the order of 2 KB) while a few big files use most of the space; directories are typically small (roughly twenty entries at most); file systems are roughly half full. A design should follow these regularities.

Every data structure needs an entrance — the head of a list, the root of a tree, the header of an ELF or BMP file. A file system places its "root struct" at a fixed position, the Superblock: magic number, block size, total and free blocks, total and free inodes, the starting positions of each region, ... mkfs creates it, and mount identifies the file system type by it. It is the single most critical block — corruption is painful to repair — so it is usually backed up in several copies.

### 26.3 FAT: The Choice for Small File Systems

FAT starts from poverty: a 5.25-inch floppy holds 160 KiB per side, 320 sectors of 512 bytes — any elaborate data structure would be an outrageous luxury. Its core is a single array: the disk is allocated in clusters (a power-of-two multiple of sectors), and each FAT entry records "which cluster follows this one" — 0 marks free, a special value marks end-of-chain. A file is a cluster chain; a directory is an array of directory entries (a "directory file"), and the DOS 8.3 short names saved every last byte; no hard links, and long names had to be crammed in later through the LFN patch.

```c
// FAT: the whole allocation state is one flat array.
// fat[c] = the next cluster of the file containing c.
cluster_t fat[NUM_CLUSTERS];  // 0 = free, 0x0fffffff = end of file
```

The price of chains is fragmentation: when a file's clusters are scattered, lseek on a large file causes significant read amplification. And a "quick format" only clears the FAT and the root directory cluster while leaving data clusters untouched — exactly the loophole MiniLab M8's recovery exploits.

### 26.4 inodes: The UNIX Separation

UNIX chose separation: in the graph G(V, E), vertices and edges are stored apart. The inode (index node) stores the file itself — mode, links, user/group, size, timestamps and index pointers; a directory is merely a table of "name → inode" entries. fstat reads the inode directly (in FAT, computing a file's size means walking the chain and summing — much clumsier); blocks are allocated from bitmaps, giving better locality; "one file, many names" (hard links) holds naturally. For indexing, ext2 uses 12 direct pointers plus single, double and triple indirect ones: small files are one hop away, large files still indexable, at the price of a bigger inode; ext4 even stores symbolic links of up to 60 bytes directly inside the inode.

```c
// ext2-style inode index: direct blocks first, then indirections.
uint32_t i_block[12];   // 12 direct block pointers
uint32_t i_indir;       // single indirect
uint32_t i_2indir;      // double indirect
uint32_t i_3indir;      // triple indirect
```

The two designs side by side:

| | FAT | The inode family |
| --- | --- | --- |
| Metadata | Scattered in entries and FAT chains | Concentrated in inodes |
| Hard links | Unsupported | Multiple entries reference one inode |
| Locating large files | Hop cluster by cluster along the FAT | Direct and indirect pointers |
| Suits | Small devices, simple needs | General-purpose file systems |

### 26.5 Crash Consistency: fsck and the Journal

The data structure hides danger: one append touches several places — allocating the data block (writing the bitmap), writing the data, updating metadata (size, time, index): multi-location writes. Worse, the storage hierarchy itself reorders: block cache, request queue (DMA), the computer inside the storage device, another queue; the device writes in whatever order it deems "best" — the HDD plans head movement, the SSD reorders into the FTL — so bread and bwrite live as a relaxed memory model, and the devil's box opens again. At a power cut, queued writes carry no ordering guarantee; early SSDs could even leave a corrupted FTL data structure behind after a crash.

The old strategy was "earn first, repay later": crashes lost data, corrupted directories, even made file systems unmountable — then came the repair shop. File System Checking (fsck) reconstructs the "most likely" data structure from whatever G(V, E) survived on disk. It is an algorithm problem, but beware: fsck itself can crash; forcibly killing a VM can corrupt a Git repository (git fsck repairs it) — Git is append-only by design, and Linus refused to weigh it down for this.

The modern answer is the journal (write-ahead log). Understand the data structure from another angle: instead of storing only "the current state", append-only record every historical operation — with history, the real structure can be rebuilt at any time. The procedure: append TXBegin and the operations, flush and wait for the disk; append TxEnd (the data reaching disk happens-before TxEnd reaching disk); then apply the operations to the real file system (checkpointing) and reclaim the log space; on recovery, replay(operations). Appends are precisely the writes that modern storage handles fastest — LSM trees share the same root: only the MemTable is writable (with its own WAL), a full MemTable triggers a flush, the disk holds nothing but immutable SSTables, and bad structures get merged — amortized O(1), with small trees overriding large ones.

```text
1. append TXBegin; operations; flush them to the disk
2. append TxEnd; flush          -- ops "happen-before" TxEnd on disk
3. checkpoint: apply the ops to the real structures, reclaim log space
crash before step 3?  on mount, replay(operations) to recover
```

Journaling has further tricks. Batching — xv6 and jbd merge several syscalls into one transaction and write back periodically. Checksums — ext4 drops TxBegin/TxEnd and records the transaction length plus a checksum, which simultaneously verifies the log's integrity. Metadata journaling — the ext4 default: data dominates disk writes, so only inodes and bitmaps are journaled; the directory structure stays consistent, but the data itself may be lost.

### 26.6 Application-Level Crash Consistency

Even with metadata journaling in the file system, an application's writes can still be reordered: the sequence of writing a.txt.tmp, unlinking a.txt and renaming the replacement is crash-unsafe without an fsync — in 2016, Node.js could not even save a file safely. jyy's PhD work was a crash consistency checker: it straces every write to data files and every fsync-family call, and decides which inconsistencies a crash could produce. Today, with a coding agent, one can read the paper and build a simple version in half a day — a much better reproduction.

The sync() family is the application's toolbox: sync() flushes every file system — a tool for shutdown and the command line, a performance bug inside a program; syncfs(fd) flushes the entire file system behind fd; fsync(fd) flushes the file's data and all its metadata; fdatasync(fd) flushes only the data and the metadata that is strictly necessary — the weakest, yet enough to bound data loss, and the foundation for an application's own WAL.

### 26.7 Takeaways

- Understand the file system as a data structure, and both classic and modern designs read clearly: organize data the right way, for the right hardware and the right workload;
- FAT reduces files to cluster chains in one flat array; the inode family trades separation and indexing for hard links and large files;
- Multi-location writes plus reordered flushing equal crash inconsistency: fsck patches afterwards, the journal (WAL) insures beforehand;
- Applications must care about crash consistency too: write a temporary file, fsync, rename.

### 26.8 Reading

- OSTEP Chapter 40, File System Implementation;
- OSTEP Chapter 41, Locality and The Fast File System;
- OSTEP Chapter 42, Crash Consistency: FSCK and Journaling;
- OSTEP Chapter 43, Log-Structured File Systems.
