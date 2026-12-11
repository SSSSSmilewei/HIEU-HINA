> This lecture note was compiled into prose by the HIANA Association from the official slides of Lecture 23 of Yanyan Jiang's Spring 2026 course (jyywiki.cn, CC BY-NC 4.0) and the recorded Bilibili lecture; the slides are outlines and this page fills in the explanations and examples — it is not an official transcript. The course and lab assignments belong to the Operating Systems course group of Nanjing University; for non-commercial, on-campus study only.

## Lecture 23: Storing Persistent Data

### 23.1 Entering "Persistence"

Virtualization and concurrency manipulate state that vanishes at a power cut. Now the course enters its third thread, persistence: data must survive the loss of power. The word's dictionary meaning — "a firm continuance in spite of difficulty or opposition" — fits: data persists against power loss and crashes. Ancestors carved words into stone; a computer needs a bit circuits can read and rewrite, and electromagnetism bridges the physical and the digital.

A storage device is still what a driver drives: registers on a bus, at heart an abstraction of "a sequence of bytes" — RAM's is word-addressable, the persistent one block-addressed. This lecture: how media evolved from tape to flash; why disks and flash are read/write-asymmetric; and how many cache layers one plain write passes through — and what fsync guarantees.

### 23.2 The World of Media: From Tape to Flash

**Magnetic tape (1928)** stores bits on a magnetic coating: reading amplifies the current induced by changing flux; writing flips cell spins with a strong field. Density is extreme — archival tape uses semiconductor-grade processes, tens of terabytes per cartridge, cheap and durable — but random access is nearly impossible: reading the middle means spooling there. Tape keeps its niche: cold backup, and sequential audio/video.

**The drum (1932) and hard disk (1956)** roll the line into a plane: thousands of tracks on spinning platters, latency bounded by one rotation. Cheap, dense and capacious, the hard disk was the workhorse of computer systems for decades (a broken one can even be repaired); the price is fast-moving mechanics: milliseconds to seek, more to rotate into place. **The floppy (1971)** separates head from medium, making data movable: extremely cheap, tiny, unreliable, yet it once carried whole operating systems; the 3.5-inch shell was already "hard"; it survives as the "save" icon.

**The compact disc (1980)** digs pits into transparent plastic, coats it with reflective film; a laser reads pit-versus-land as bits. One CD holds 74 minutes of stereo at 44.1 kHz, 16-bit; Eight-to-Fourteen modulation spaces the pits. Stamping takes seconds: huge capacity, near-zero cost, trivially copied — ideal for content distribution until the Internet outpaced it. Project Silica carves data into glass for write-once, long-term storage.

**The SSD (1991)** drops mechanics: a bit is charge on a floating gate — charged one state, discharged another; precise voltages pack multiple bits per cell (MLC two, TLC three, QLC four). As an integrated circuit, flash is shock-proof, reliable and naturally parallel — bigger means faster, a scaling mechanics cannot offer.

The five media at a glance:

| Medium | Sequential | Random | Strength | Typical use |
| --- | --- | --- | --- | --- |
| Tape | Tolerable | Nearly impossible | Extreme density, low cost | Cold backup, AV |
| Hard disk | High | Millisecond positioning | Capacity, cheap | Main online storage |
| Floppy | Low | Low | Removable medium | Early software |
| Optical disc | Fair | Slow read, hard write | Near-zero copy cost | Content distribution |
| Flash | Very high | Very high | Parallel circuits | Phones to datacenters |

### 23.3 Disks and Flash: Read/Write Asymmetry

On hard disks the asymmetry is geometric: a 7200 rpm platter turns once per 8.3 ms, seeking takes a few more; random access is one to two orders slower than sequential. The "elevator" scheduler and later AHCI/NCQ mitigate; before SSDs, all of it became history.

In flash the asymmetry is physical: reading a page is fast; writing requires erase-before-write, and erase works only in much larger blocks; erases are finite — after thousands to tens of thousands of cycles a cell wears out (erase saturation). QLC tolerates about a thousand program cycles.

```text
for i in range(1000):
    Path("a.txt").write_text(str(i))  # may wear out the cells behind a.txt
```

Why do SSDs not die daily? A complete computer system hides inside. The Flash Translation Layer (FTL) spreads writes across physical cells (wear leveling), keeps a logical-to-physical table (L2P), rewrites random writes as appends, and collects garbage. The recurring equation holds inside hardware: "Random read + append-only write = any data structure". Your SSD, USB stick, even TF card contains a CPU, memory and firmware — the SD/TF standard does not even require an FTL; and since a device is just registers, devices can be faked — avoid suspiciously cheap USB sticks.

### 23.4 The Abstraction: Block Devices

Random access costs addressing. Disks rotate into position; flash addresses through Die, Plane, Block, Page (commonly 16 KB) — gating inside a page would waste circuits, so a page moves in parallel as a whole. The OS therefore abstracts a storage device as a randomly accessible sequence of blocks:

```c
// The kernel's view of a storage device:
// a randomly addressable array of fixed-size blocks.
struct block disk[NUM_BLOCKS];
```

The abstraction is not free: block access brings read/write amplification — updating a one-byte timestamp still means read-modify-write of a whole block, and the FTL amplifies further; block-versus-word addressing is the root of it all, and block size is a space-throughput trade-off. NVMe Zoned Namespaces expose append-only zones to those wanting the extremes. In Linux a block driver implements `struct block_device_operations` and a request queue; file systems send I/O down the bio layer — invisible to applications, yet deciding every byte's fate. The block sequence can even be mmap-ed into the address space — a trick M8 will use.

### 23.5 The Journey of One write, and fsync

Chain the whole path. When an application calls write, the data is still nowhere near the disk:

```text
write(fd, buf, len)
  -> page cache: dirty pages kept in memory, written back asynchronously
    -> block layer: requests merged and reordered in queues
      -> device cache (volatile!) -> FTL remapping -> flash cells
```

Every layer caches and reorders: performance comes from here, so does risk. Return from write only means the data reached the page cache — as M3's stdio lesson taught, "handed to the kernel" is not "on the disk"; the block layer merges and schedules; the on-device cache is volatile too, and the drive's internal computer flushes in whatever order it deems best. At a power cut, queued requests get no ordering guarantee — the stage for Lecture 26's crash consistency. Everyday proof: copy a big file to a USB stick, yank it as the bar finishes, and the file is often broken. So every must-not-lose write relies on fsync(fd): push data and all necessary metadata to stable storage and wait for confirmation — only then a commit is real; the database write-ahead log builds on this. fdatasync(fd) flushes only data plus minimal metadata; sync() is a global shutdown tool. The model: write is layered, asynchronous, possibly reordered delivery; fsync is getting the receipt.

### 23.6 Takeaways

- Memory or persistent storage, electricity wins — its density and speed are unmatched;
- Mechanics: sequential fast, random slow; flash: fast reads, erase-before-write, limited life — the FTL disguises it as a clean block device;
- The storage abstraction is a randomly accessible sequence of blocks; amplification is the hidden cost;
- One write is a multi-layer asynchronous delivery; fsync forces data and metadata onto stable storage;
- With media and block devices in hand, the next lecture builds the file system API on this byte sequence;
- Further reading: SSD Guide, Coding for SSDs, and Jim Gray's 2006 verdict — "Tape is Dead, Disk is Tape, Flash is Disk, RAM Locality is King".

### 23.7 Reading

- OSTEP Chapter 37, Hard Disk Drives;
- OSTEP Chapter 44, Flash-based SSDs.
