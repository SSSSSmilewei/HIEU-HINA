> This page was written by the HINA Association; the exam questions are adapted from official MIT 6.1810/6.S081 past quizzes and the book's chapter exercises, copyrighted by the MIT course staff, and used only for non-commercial learning within our school.

## Exam Notes: How the Final Quiz Works

After reading all 12 book chapters and finishing both the on-site and local labs, use this final quiz to check your mastery of the course. The paper is adapted by the HINA Association from official MIT 6.1810 past quizzes (the public 2019–2024 papers) and the labs' reflection questions, covering the full spine: system calls and processes, page tables and traps, interrupts, locks and scheduling, file systems, and concurrency.

### 1. Format

- Question types: single-choice, multiple-choice, and blanks—all objective, roughly 30 questions, 90 minutes.
- Per-question scores, standard answers, and explanations appear after submission; retakes are unlimited and the best score counts.
- Grading conventions: hex with the `0x` prefix and uppercase letters; blanks ignore leading/trailing whitespace; every acceptable spelling is listed in the explanation.
- Open book: the on-site bilingual book pages and your own notes are allowed; do **not** use AI, and do not discuss with others.

### 2. Content Distribution

| Module | Approx. count | Book chapters and lectures |
| --- | --- | --- |
| System calls and processes | 4–6 | Ch. 1–2; lectures 1–3 |
| Page tables and traps | 5–7 | Ch. 3–4; lectures 4–6 |
| Interrupts and device drivers | 3–5 | Ch. 5; lectures 7–8 |
| Locks, scheduling, sleeping | 5–7 | Ch. 6–8; lectures 9–15 |
| File systems and logging | 5–7 | Ch. 9–11; lectures 16–19 |
| Page faults, mmap, and integration | 3–5 | Ch. 6, 12; lectures 20–22 |

### 3. Pre-Exam Self-Check List

- How user/kernel mode switches work, and the full system-call path (ecall → trampoline → syscall()).
- Sv39 page tables: extracting the three indices, computing physical addresses from the PTE's ten-bit offset, and what SATP holds.
- The three faces of a trap—system call, interrupt, exception—and where their entry paths differ.
- When spinlocks vs. sleep locks apply; why `push_off/pop_off` manage interrupts.
- How the scheduler switches process contexts; the invariants of `sleep`/`wakeup` (the rule about holding locks while sleeping).
- Path resolution, inodes, indirect blocks, and the log's recovery protocol.
- How cow, lazy allocation, and mmap are each built on page faults.
- The three pillars of multiprocess safety: atomicity, ordering, visibility.

Passing the threshold (70%) counts as completing the course.
