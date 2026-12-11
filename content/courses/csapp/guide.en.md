> This page was written by the HINA Association for bilingual teaching on this platform; CMU 15-213 course materials are copyrighted by the Carnegie Mellon University course staff and are used only for non-commercial learning within our school.

## Study Guide: Read This Page Before You Start

CMU 15-213 (Introduction to Computer Systems, CSAPP) is Carnegie Mellon's "computer systems for programmers" course, and its textbook is the famous *Computer Systems: A Programmer's Perspective* (CS:APP, 3rd edition, by Randal E. Bryant and David R. O'Hallaron). It takes a top-down, programmer's-eye view of "what really happens when your C code runs on a machine": how numbers live in memory, assembly and machine code, caches and virtual memory, linking, processes and signals, and concurrency—the mandatory jump from "can write code" to "understands the machine". The on-site course is organized around the **Fall 2015 public recordings** (the semester with the most complete public videos, 26 lectures), while notes and labs are aligned with the latest official semester (cs.cmu.edu/~213).

### 1. Who This Course Is For, and Prerequisites

- Required: you can write basic C (pointers, arrays, structs), ideally having written some data-structure code (equivalent to our learning line's "CS61A / CS61B or similar"). No assembly or computer-architecture background is assumed.
- Not for you if: you have never written C—please learn C first, or Data Lab will be impassable.
- Self-study pace: the official semester runs about 20 weeks; we suggest 1.5–2 hours a day, finishing all notes and labs in roughly 4 months. Much of that time goes to the labs—the real work of this course happens in the labs, not in the videos.

### 2. Overall Order and Module Map

The course is split into eight modules following the textbook chapters. Proceed in order, but you don't need to finish a module before starting its lab—labs follow their lectures:

| Module | Lectures | Textbook chapters | On-site labs |
| --- | --- | --- | --- |
| Overview and data representation | 1–4 | Ch. 1–2 | Data Lab (bit puzzles) |
| Machine-level programming | 5–10 | Ch. 3 | Bomb Lab (defusing a binary bomb), Attack Lab (buffer-overflow attacks) |
| Memory hierarchy and caching | 11–12 | Ch. 6 | Cache Lab (cache simulator and blocked transpose) |
| Linking | 13 | Ch. 7 | On-site linking lab (a mini readelf) |
| Exceptional control flow | 14–17 | Ch. 8 | Shell Lab (a mini shell) |
| System-level I/O and virtual memory | lectures around 18 | Ch. 9–10 | —— |
| Dynamic memory allocation | 19–20 | Ch. 9.9 | Malloc Lab (implicit free-list allocator) |
| Networking and concurrency | 21–26 | Ch. 11–12 | Concurrency lab (multithreaded bank and bounded queue) |

There is also a final exam (adapted from official past exams) to take after all notes and labs are done.

### 3. How to Study Each Lecture

1. Watch the video first (the Bilibili version with Chinese subtitles or the official Panopto stream both work), following along with the official slides.
2. Read the on-site bilingual notes: they render as English paragraph on top, Chinese translation below; when a term trips you up, go back to the English original.
3. Do the comprehension-check exercises (practice) in the lecture item: adapted from official in-class exercises, graded instantly.
4. When you reach a lab node, open the corresponding lab item: on-site labs are written, submitted, and judged right in the browser.

### 4. How the On-Site OJ Assignments Work

The site ships six auto-graded labs for this course (Data Lab, Cache Lab, the linking lab, Shell Lab, Malloc Lab, and the concurrency lab):

- Each lab item is a workbench: problem statement and three-level hints on the left, a Monaco editor on the right, template files pre-loaded—edit and submit.
- Judging is instant: compile, run the hidden test cases, compare outputs; rule violations (such as Data Lab's operator restrictions) are called out by name.
- Submissions are unlimited; the verdict details show each case's input, expected output, and actual output.
- Bomb Lab and Attack Lab need local interactive debugging (gdb disassembly): the site provides full bilingual lab guides (defusal strategy, attack methods, assembly drills) but no online judging; finish the other labs first if you want to stay in the browser.

### 5. Local Setup (Optional): Linux and Docker

Most students can stay on the site's judge for everything—no setup needed. To run the official flow (`btest`, `dlc`, `make`, …), pick one:

- Native Linux: Ubuntu 22.04 / Debian 12 / Fedora all work; install `build-essential` (or `gcc` + `make`) and `gdb`—that covers every lab.
- Windows / macOS users: Docker is easiest—`docker run -it --rm -v $PWD:/work -w /work ubuntu:22.04 bash`, then `apt-get update && apt-get install -y build-essential gdb` inside. macOS can also install `gcc` via Homebrew, but some labs (Shell Lab's signal behavior) assume Linux.
- Remote alternatives: GitHub Codespaces or a school Linux lab machine all work; the key is a Linux box with `gcc` and `gdb`.

### 6. Quick Index of Videos and Materials

- The full 26-lecture Bilibili video set (Chinese subtitles): the first link in this item's resources.
- Official latest-semester page (lecture PDFs, lab handouts, past exams): cs.cmu.edu/~213.
- Fall 2015 page (the semester matching the videos): linked in this item's resources.
- Textbook *Computer Systems: A Programmer's Perspective*, 3rd edition: obtain the Chinese or English copy yourself; the on-site notes cover the core content, and the textbook serves as the deep reference.

### 7. Common Pitfalls

- In Data Lab, do not use `!`, `-`, loops, or large constants: the legality check names the exact rule you broke.
- Every Bomb Lab bomb is unique: register on the official self-study page for your own bomb, or defuse offline with the on-site guide.
- In Cache Lab's blocked transpose, get it correct before optimizing: even the naive transpose passes correctness; optimization is step two.
- In Malloc Lab, write the implicit free list first and pass all four checks, then consider explicit lists or segregated fits.
- Watching videos is easy, doing labs is where it stalls: the real progress bar of this course is "did the lab pass", not "did the video finish".
