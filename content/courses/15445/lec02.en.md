# Lecture 2: Database Storage

> These notes were compiled by the HINA Association from the official CMU 15-445 lecture notes (by Andy Pavlo et al.); the English and Chinese versions are aligned paragraph by paragraph. Official notes © the CMU Database Group; compilation and translation © the HINA Association. Unofficial study aid for on-campus, non-commercial learning only; do not redistribute.

Lecture 1 settled "what the data looks like logically"; this lecture moves one layer down: how the data is actually laid out on disk. We cover files and pages, heap files, page layout (slotted pages), tuple storage and data representation, log-structured storage, and finally storage models and compression. There is one through-line: disk I/O is extremely expensive, and everything at this layer is designed to pay that cost as little as possible.

## 2.1 The Storage Hierarchy

This course focuses on the disk-oriented DBMS architecture: the database is assumed to live primarily on non-volatile disk, and data must be brought into memory before it can be operated on. At the top of the storage hierarchy sit the devices closest to the CPU—fastest, smallest, and most expensive; the farther from the CPU, the larger and slower the devices get, and the cheaper per GB.

Volatile devices: if you pull the power, the data is lost; they support fast random access with byte-addressable locations. We will refer to this storage class as "memory."

Non-volatile devices: they do not need continuous power to retain their bits; they are block/page-addressable—to read a value at some offset, the program must first load the entire 4 KB page containing it into memory. Non-volatile storage is traditionally better at sequential access. We will refer to this class as "disk" and will not make a (major) distinction between SSDs and HDDs.

| Device | Volatile | Addressable unit | Characteristics |
| --- | --- | --- | --- |
| CPU registers & caches | Yes | Byte | Fastest, smallest, most expensive |
| DRAM (memory) | Yes | Byte | Fast random access |
| SSD | No | Block/page | Strong sequential access |
| HDD | No | Block/page | Large capacity, slow, cheap per GB |

A side note: persistent memory is a newer class designed to get the best of both worlds—nearly DRAM speed with the persistence of disk. The most famous example is Optane, which Intel unfortunately announced it would wind down in summer 2022; this course does not cover such devices. Note that NVMe SSDs are not persistent memory—they are ordinary NAND flash drives attached over a faster interface.

To get a feel for the magnitudes: if reading from the L1 cache took one second, reading from an SSD would take about 4.4 hours, and reading from an HDD about 3.3 weeks. This is why the course does not fuss over CPU registers and caches and instead concentrates on hiding the latency of the disk.

## 2.2 Disk-Oriented DBMS at a Glance

The high-level goal: support databases larger than the available memory, and manage disk usage carefully enough that a long stall fetching one page does not stall the whole system—the DBMS should keep processing other queries while it waits on disk. This looks a lot like something the OS already does—virtual memory. The lazy shortcut is to use mmap to map the database file into the process's address space and let the OS move pages around; but whenever mmap hits a page fault, the entire process blocks—and besides, "the operating system is not your friend": the DBMS knows better what data it stores and what queries it runs, and controlling things itself lets it do a better job.

If you really do lean on the OS, there are three escape hatches:

- `madvise`: tell the OS which pages you plan to read.
- `mlock`: tell the OS not to swap a memory range out to disk.
- `msync`: tell the OS to flush a memory range out to disk.

For correctness and performance reasons, however, this course advises: do not use mmap in a DBMS that needs to write; features that look like something the OS could provide are usually implemented better—more control, better performance—by the DBMS itself.

## 2.3 Files and Pages

In its most basic form, a DBMS stores a database as files on disk: some use a file hierarchy, others a single file (e.g., SQLite). The OS knows nothing about the contents—the files are encoded in a DBMS-specific way that only the DBMS can decipher. The storage manager is responsible for managing these files: it represents them as a collection of pages and keeps track of what data has been read and written and how much free space each page has.

A page is a fixed-size block of data; the database is organized into pages on top of the files. Pages can hold different kinds of data (tuples, indexes, etc.), and most systems do not mix kinds within a page; some systems additionally require pages to be self-contained: everything needed to read a page lives on the page itself.

Every page has a unique identifier (page id). If the database is a single file, the page id can simply be the file offset. Page ids can be unique per DBMS instance, per database, or per table. Most DBMSs also have an indirection layer that maps a page id to a file path plus offset—the upper levels ask for "page 42," and the storage manager translates that into a physical location.

Why fixed-size pages? With variable-size pages, a deletion can leave a hole in the file that the DBMS cannot easily refill, which is an engineering headache. Hence most DBMSs use fixed-size pages. Three separate notions of "page" should be kept apart:

1. Hardware page, usually 4 KB.
2. OS page, 4 KB.
3. Database page, 1–16 KB.

DBMSs that specialize in read-only workloads use larger pages. The storage device guarantees an atomic write at the granularity of the hardware page: to write 4 KB, either all 4 KB land or none do. When the database page is larger than the hardware page, a crash midway through a write can leave half a page behind, so the DBMS must take extra measures to keep data safe.

### 2.3.1 Heap Files

How do we locate the physical page for a given page id? The heap file is the most common organization: an unordered collection of pages with tuples stored in random order. There are two ways to locate pages:

- Linked list: a header page holds a list of free pages and a list of data pages. Finding a specific page means a sequential scan down the data-page list.
- Page directory: the DBMS maintains special directory pages recording each data page's location, its free space, a list of free/empty pages, and the page type—one entry per database object.

The page directory costs a little space and buys fast lookup by page id; mainstream systems use it. The linked-list scheme needs a scan even to find one page, so it serves mostly as a teaching contrast.

## 2.4 Page Layout

Every page carries a header that records metadata about the page's contents:

- Page size.
- Checksum.
- DBMS version.
- Transaction visibility information.
- Self-containment (some systems, like Oracle, require it).

The strawman layout: keep a counter in the page and append every new tuple at the end. Trouble comes from deletions and variable-length attributes: deleting leaves holes that cannot be reused, and with variable-length tuples the next tuple may not fit into an earlier hole. So "append tuples sequentially" does not work; the two mainstream layouts are slotted pages and log-structured pages.

### 2.4.1 Slotted Pages

A slotted page maps slots to offsets in the page; it is the most common page layout in DBMSs today. The header maintains three things:

- The number of used slots.
- The offset of the starting location of the last used slot.
- The slot array, which records the starting location of each tuple.

When a tuple is added, the slot array grows from the beginning of the page toward the end while the tuple data grows from the end toward the beginning; when the two meet, the page is full. Deleting a tuple just clears its slot and slides neighboring tuples over the gap—since everyone outside the page accesses tuples indirectly through slots, moving tuples around never breaks references. That is precisely the fix for "no sequential insertion."

A quick computation: with an 8 KB page (8192 bytes), a 32-byte header, 4 bytes per slot entry, and 124-byte fixed-length tuples, usable space is $8192-32=8160$ bytes; each tuple plus its slot entry costs $124+4=128$ bytes, and $8160\div 128=63.75$, so at most 63 tuples fit—with 96 bytes left over, too few for another tuple-plus-slot.

### 2.4.2 Log-Structured Storage

The tuple-oriented slotted-page layout has three ailments:

- Fragmentation: deletions leave gaps, so pages are not fully utilized.
- Useless disk I/O: non-volatile storage moves whole blocks, so updating one tuple drags the whole block in and out.
- Random disk I/O: updating 20 scattered tuples makes the head jump to 20 different places—very slow.

What if the underlying store only allows creating new pages and never overwriting (e.g., HDFS, Google Colossus, some object stores)? Log-structured storage works under exactly that assumption, drawing on log-structured file systems (LSFS) and log-structured merge trees (LSM trees). The DBMS stores no tuples in pages and modifies nothing in place; it only records log entries of changes: a change first applies to the in-memory MemTable (in-place, fast) and is then flushed sequentially to disk as an SSTable. Each record carries the tuple's unique identifier, the operation type (PUT/DELETE), and—for a PUT—the tuple's contents; effectively only the latest value per key is kept. All disk writes are sequential, existing pages are immutable, and random I/O drops sharply—a great fit for append-only storage.

To read a record, the DBMS first checks the MemTable; if the key is not found, it walks the SSTable levels from newest to oldest (each SSTable is sorted by key and can be binary-searched). Brute-force scanning level by level is slow, so the DBMS can maintain an in-memory SummaryTable recording each SSTable's min/max keys plus a key filter per level (e.g., Bloom filters), avoiding pointless disk probes.

Compaction: write-heavy workloads pile up a large number of SSTables on disk. Periodically, the DBMS uses a sort-merge algorithm to compact several pages into one, keeping only the most recent change for each tuple—this saves space and speeds up reads. In universal compaction, any log files can be merged together; in level compaction, level 0 holds the smallest files and levels are merged into progressively larger files... A tiering strategy also exists but is out of scope for this course.

The trade-offs of log-structured storage:

- Fast sequential writes; great for append-only storage.
- Reads may be slow.
- Compaction is expensive.
- Subject to write amplification: one logical write may trigger multiple physical writes.

Another route is index-organized storage: the layout still resembles a slotted page, but the table's tuples are stored directly, sorted by key, inside the index data structure itself—no secondary index is needed for ordered scans.

## 2.5 Tuple Storage

A tuple is essentially a sequence of bytes (they need not be contiguous), and interpreting those bytes as attribute types and values is the DBMS's job. The tuple header stores metadata:

- Visibility information for the DBMS's concurrency control protocol (which transaction created/modified the tuple).
- A bitmap for NULL values.
- Note that the DBMS does not store the database schema here—that is the system catalog's business.

The tuple's data is stored contiguously in the order the attributes were declared when the table was created. Most DBMSs do not allow a tuple to exceed the size of a page.

Every tuple in the database is assigned a unique identifier, most commonly the page id plus the slot (or offset); applications cannot rely on these ids meaning anything. If two tables are frequently queried together, the DBMS can "pre-join" them—a denormalized layout that places related tuples on the same page—so a read needs only one page, at the cost of larger tuples and more expensive updates.

### 2.5.1 Data Representation

A tuple's data is a byte array prefixed by a header; the type information is not in there—it is up to the DBMS to remember how to interpret it. A data representation scheme is how a DBMS stores the bytes for a value. To keep the CPU from misbehaving or doing extra work, tuples must stay word-aligned, and there are two common techniques:

- Padding: add empty bits after attributes so the tuple is word-aligned.
- Reordering: permute the physical order of attributes to align them.

There are five high-level datatypes that can be stored in tuples: integers, variable-precision numbers, fixed-point precision numbers, variable-length values, and dates/times.

Integers are stored in their "native" C/C++ types as specified by the IEEE-754 standard; they are fixed length. Examples: `INTEGER`, `BIGINT`, `SMALLINT`, `TINYINT`.

Variable-precision numbers likewise use native IEEE-754 types and are fixed length; the CPU executes operations on them directly, which is fast—at the price that some numbers cannot be represented exactly and computation incurs rounding errors. Examples: `FLOAT`, `REAL`.

Fixed-point precision numbers have arbitrary precision and scale, stored as an exact, variable-length binary representation (almost like a string) plus metadata such as the data length and where the decimal point sits. They are used where rounding errors are unacceptable (money, for example), with a performance penalty. Examples: `NUMERIC`, `DECIMAL`.

Variable-length data is of arbitrary length, with a header recording the string's length so the next value can be located, optionally plus a checksum. Most DBMSs do not allow a tuple to exceed a page; the ones that do move the overflow to a special overflow page and keep a reference in the tuple, and overflow pages can chain further. Some systems allow large values to live in an external file with the tuple holding a pointer (photos, for example)—but the DBMS cannot manipulate the file's contents, so there is no durability or transaction protection. Examples: `VARCHAR`, `VARBINARY`, `TEXT`, `BLOB`.

Date and time representations vary widely across systems; typically they are (micro/milli)seconds since the Unix epoch. Examples: `TIME`, `DATE`, `TIMESTAMP`.

### 2.5.2 Representing NULLs

There are three common approaches to representing nulls:

- Centralized null bitmap: a bitmap in the header marks which attributes are null—the most common approach.
- Special values: designate a sentinel value per type to mean NULL (e.g., INT32 minimum).
- Per-attribute null flag: store a flag next to every attribute—NOT recommended: to preserve word alignment, each value costs more than a single bit, wasting memory.

## 2.6 Tuple Updates: In-Place vs. Append-Only

Contrast the two layouts from the update side: in the slotted-page scheme, updating a tuple means writing bytes in place (in-place)—while wrestling with fragmentation, useless I/O, and random I/O; in the log-structured scheme, an update appends a new record (append-only), and the old version is reclaimed at compaction—sequential writes buy write throughput, at the cost of multi-level merges on reads and compaction overhead. Neither wins across the board: the read/write mix and whether the underlying storage permits overwrites decide the choice.

## 2.7 Storage Models

Above the page layout there is one more choice: whether a table's tuples are laid out row-wise or column-wise. That is decided by the workload. OLTP (Online Transaction Processing): fast, short-running, repetitive operations—simple queries touching a single entity at a time, write-heavier than read-heavy—think of the Amazon storefront: adding to a cart and purchasing only touch your own account. OLAP (Online Analytical Processing): long-running, complex queries (often aggregates) that read large portions of the database, usually analyzing data collected on the OLTP side—think personalized ads derived from all users' carts and purchases. HTAP: both workloads running together on the same database instance, a recently popular hybrid.

- OLTP: write-heavy.
- OLAP: read-heavy.
- HTAP: a mix of both.

### 2.7.1 Row Storage (NSM)

The N-ary Storage Model (NSM) stores all of a single tuple's (row's) attributes contiguously in one page, hence the name row store. It is ideal for write-heavy OLTP workloads dominated by single-entity access: fetching the whole row takes one page fetch. NSM pages are typically some constant multiple of the 4 KB hardware page. Advantages:

- Fast inserts, updates, and deletes.
- Good for queries that need the entire tuple (OLTP).
- Can use index-oriented physical storage for clustering.

Disadvantages:

- Inefficient for scanning large portions of the table or a subset of the attributes.
- Poor memory locality in access patterns.
- Hard to compress: multiple value domains share a single page.

### 2.7.2 Column Storage (DSM)

The Decomposition Storage Model (DSM) stores all tuples' values for a single attribute (column) contiguously in one block of data, hence the name column store. It is ideal for OLAP: many read-only queries scan only a subset of the table's attributes. Advantages:

- Reads only the columns a query needs, wasting less I/O per query.
- Better locality and cached-data reuse make query processing faster.
- Better data compression.

Disadvantages:

- Slow point queries, inserts, updates, and deletes—tuples are split apart and must be stitched back on reads.

To stitch tuples back together, two common approaches exist:

- Fixed-length offsets: the $i$-th value of every column belongs to the same tuple, so every value in a column must be the same length—the most common approach.
- Embedded tuple ids: every attribute value carries a tuple id (e.g., a primary key), plus a stored mapping telling the system how to jump to that id's attribute values; since every attribute entry stores an id, the overhead is large, so it is less common.

### 2.7.3 PAX

The hybrid Partition Attributes Across (PAX) storage model vertically partitions attributes within a database page: rows are first horizontally partitioned into row groups, and inside each row group the attributes are vertically partitioned into columns—each row group acts like a miniature column store for its subset of rows, aiming to combine columnar processing speed with row storage's spatial locality. A PAX file has a global header containing a directory with offsets to the file's row groups, and each row group maintains its own header with metadata about its contents.

## 2.8 A Tour of Storage Compression

In disk-oriented DBMSs, disk I/O is (almost) always the main bottleneck, so compression is widely used—read-only analytical workloads love it: a little extra CPU for decompression buys many more useful tuples per I/O. Pure in-memory DBMSs are more subtle: queries need not fetch from disk, but compression reduces DRAM requirements and may cut CPU costs during execution, so they balance speed against compression ratio. An ideal database compression scheme must:

- Produce fixed-length values (the only exception is variable-length data kept in separate pools)—because the DBMS follows word alignment and accesses data by offsets.
- Let the DBMS postpone decompression as long as possible (late materialization).
- Be lossless—nobody likes losing data; any lossy compression must happen at the application level.

Completely random bits cannot be compressed, but real-world data sets have two exploitable traits:

- Highly skewed distributions of attribute values (e.g., Zipfian distributions).
- High correlation between attributes of the same tuple (zip code with city, order date near ship date).

By granularity, compression comes in four levels:

- Block level: compress a block of tuples of the same table.
- Tuple level: compress the contents of the entire tuple (NSM only).
- Attribute level: compress a single attribute value within one tuple.
- Columnar level: compress multiple values of one or more attributes across multiple tuples (DSM only), which allows more complicated schemes.

Naive compression applies a general-purpose algorithm (gzip, LZ4, Snappy, Zstd, ...) directly; engineering practice often picks lower compression ratios in exchange for faster compress/decompress. MySQL InnoDB compresses disk pages, pads them to a power of 2 KB, and stores them in the buffer pool—but every read or update must first decompress the buffered data. Such algorithms know nothing about the data's structure or the query's access plan, so late materialization is off the table, and the compression scope is limited: one giant block for the whole table will not work, so the table must be broken into smaller chunks compressed separately.

Columnar compression schemes are more "well-informed" encodings. Run-Length Encoding (RLE) compresses runs of consecutive identical values in a column into (value, start offset, run length) triplets; sorting the column cleverly first—clustering duplicates—to further boost compression. Small example: for the column A, A, B, B, B, C the encoding is (A, 0, 2), (B, 2, 3), (C, 5, 1)—six values become three triplets.

Bit-packing: when all values of an attribute are smaller than its declared largest size, store them with fewer bits; the mostly encoding variant sets a special marker for the occasional out-of-range value and keeps those in a look-up table. Bitmap encoding: store a separate bitmap for each unique value of an attribute, where the $i$-th bit says whether the $i$-th tuple takes that value; it is only practical for low cardinalities—bitmap size grows linearly with the value's cardinality, and with high cardinality the bitmap can exceed the original data (sparse cases can use Roaring bitmaps). Delta encoding: store the difference between consecutive values in the same column instead of the values, with the base value inlined or in a look-up table, and the deltas can further be RLE-compressed. Incremental encoding: record common prefixes/suffixes of adjacent values and their lengths to avoid duplication—best for sorted data.

Dictionary encoding is the most common database compression scheme: frequent patterns in values are replaced with smaller codes, and the DBMS stores only the codes plus a dictionary mapping codes back to original values. The dictionary must support fast encoding and decoding (so hash functions are out—hashing is not invertible), and the encoding must be order-preserving: codes order the same way as original values, so comparisons and range queries can run directly on the codes with results consistent with the original data; some queries (like string matching) even run faster because of it.

## 2.9 Summary

- A disk-oriented DBMS organizes the database into fixed-size pages; heap files with page directories solve "locate the page for a page id."
- Slotted pages add a slot-array indirection so variable-length tuples can be deleted and updated; log-structured storage trades sequential writes and compaction for write throughput.
- Data representation serves word alignment and variable-length values; row stores pair with OLTP, column stores with OLAP, PAX splits the difference; dictionary encoding and friends make every I/O count.
