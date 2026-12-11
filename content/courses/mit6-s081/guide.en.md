> This page was written by the HINA Association for bilingual teaching on this platform; MIT 6.1810 (formerly 6.S081) course materials and the xv6 book belong to the MIT course staff and the book authors (Russ Cox, Frans Kaashoek, Robert Morris), who release the book under an MIT license; used only for non-commercial learning within our school.

## Study Guide: Read This Page Before You Start

MIT 6.1810 (named 6.S081 until fall 2020, and 6.828 before that) is MIT's operating-systems course: you start by reading a real, small Unix kernel—xv6—from scratch, then extend and debug it lab by lab. It is nothing like a "watch videos to learn concepts" course: every lecture maps to runnable kernel source, and every lab demands an implementation that survives the full stress-test suite. The on-site course follows the **fall 2024 semester** (pdos.csail.mit.edu/6.828/2024) for the schedule and labs; lecture videos come from the **fall 2020 public semester** (2024 was not recorded—2020 is the most recent fully public set), linked from each lecture item.

### 1. Who This Course Is For, and Prerequisites

- Required: solid C (pointers, structs, function pointers, macros) and basic data structures; some prior systems reading helps. xv6 is pure C; RISC-V assembly is taught in the course itself.
- Required: basic Linux command line (make, git, a shell).
- Not for you if: your C is still shaky—take that first (the Data Lab and Malloc Lab on our CSAPP line are good warm-ups).
- Self-study pace: the official semester runs about 14 weeks; we suggest 4–5 months, most of it spent in the labs—watching videos without doing labs means you did not take the course.

### 2. Overall Order and Module Map

The course has four blocks, and the order is not negotiable—each lab builds on the previous one's machinery:

| Block | Content | On-site items |
| --- | --- | --- |
| OS interfaces and organization | System calls, user/kernel mode, processes | Book ch. 1–2; lectures 1–3; labs util, syscall |
| Address spaces and traps | Page tables (Sv39), traps, interrupts | Book ch. 3–5; lectures 4–8; labs pgtbl, traps |
| Virtual memory and concurrency | Page faults, locking, scheduling, sleeping | Book ch. 6–9; lectures 9–15; labs cow, thread, lock |
| File systems and integration | File system, logging, mmap, networking | Book ch. 10–12; lectures 16–22; labs fs, net, mmap |

The companion **xv6 book** (12 chapters) has a chapter-by-chapter bilingual close-reading page on site (book-01 through book-12), cross-referenced with notes and labs. The final exam comes last.

### 3. How to Study Each Lecture

1. Read the matching book chapter (the on-site bilingual close-reading pages, English above and Chinese below).
2. Watch the lecture recording (the dubbed Bilibili version or the official YouTube), following the official slides.
3. Read the on-site bilingual notes—they string the book's mechanisms into a roadmap of "what this week's lab asks you to build".
4. Do the comprehension-check exercises in the lecture item, then enter that week's lab.

### 4. How Labs Work: On-Site Judging vs. Local QEMU

There are two kinds of labs, handled very differently:

- **On-site judged labs** (lab-util, lab-os-core): write, submit, and get verdicts in seconds, in the browser, with no setup.
  - lab-util: pingpong (two-pipe communication), primes (the concurrent sieve), find (name search over a directory tree), and xargs—implemented with standard Linux system calls (fork/pipe/execvp/opendir); the on-site adaptation of the official puzzles.
  - lab-os-core: three core xv6 data structures pulled out to write by hand—the Sv39 three-level page-table walk, the free-list page allocator `kalloc`, and the LRU block cache `bcache`, verified byte-for-byte by the judging drivers.
- **Local QEMU labs** (syscall, pgtbl, traps, cow, thread/net, lock, fs, mmap): the site provides full bilingual lab guides (which files to change, how the official tests run, common pitfalls, and answers to the reflection questions), but actually building and running needs your own environment—see the next section.

### 5. Local Setup: Running the Real xv6 Kernel

- OS: native Linux (Ubuntu 22.04 / Debian 12 / Fedora) is best; on Windows use WSL2, on macOS use UTM or Docker.
- Toolchain: `gcc`, `gdb`, `make`, `git`, plus the RISC-V cross-compiler `gcc-riscv64-unknown-elf` and the emulator `qemu-system-misc` (on Ubuntu/Debian, plain `apt install`; if the packaged version is too old, build from source following the official instructions).
- Get the code: `git clone https://github.com/mit-pdos/xv6-riscv.git`, then `cd xv6-riscv && make qemu`—seeing the kernel boot menu means success.
- Run tests: `make grade` inside the lab branch; single tests as described in each lab guide.
- When stuck, read the "common pitfalls" section of the on-site lab guide first, then chase the kernel with gdb (the guide teaches exactly that).

### 6. Quick Index of Videos and Materials

- The full Bilibili video set (fall 2020, remade with Chinese dubbing): the first link in this item's resources; the 2020-to-2024 lecture mapping table is in the guide's video section.
- Official fall 2020 YouTube recordings: linked inside each lecture item.
- Official course page (schedule, labs, quizzes): pdos.csail.mit.edu/6.828/2024.
- The xv6 book PDF (rev4) and the source repository: linked in this item's resources.

### 7. Common Pitfalls

- xv6 labs stack week over week: branch per lab, and commit often.
- The page-table lab is where PTE bit-packing goes wrong; the bit arithmetic is drillable separately in the on-site lab-os-core walk problem.
- In the lock lab, `make grade` can pass while `kalloctest` still reports contention—that is a lock-granularity issue, not a correctness issue.
- If the RISC-V toolchain fights you, do the on-site judged labs first; do not stall the whole course on setup.
- The reflection questions at the end of each lab are the essence—do not skip them; both the final quiz and interviews love them.
