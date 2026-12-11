> This page was written by the HINA Association; the exam questions are adapted from official CMU 15-213 past exams and belong to the original course staff, used only for non-commercial learning within our school.

## Exam Notes: How the Final Quiz Works

After finishing the 26 lectures and the six on-site labs, use this final quiz to check your mastery of the whole course. The paper is adapted by the HINA Association from official CMU 15-213 past finals (the public Fall 2015 semester and the official self-study exams), covering the full course: number representation and arithmetic, machine-level programming, caching, linking, processes and signals, virtual memory and dynamic allocation, and concurrency.

### 1. Format

- Question types: single-choice, multiple-choice, and numeric/expression blanks—all objective, roughly 30 questions, 120 minutes.
- Every question comes with an explanation: after submission you can see per-question scores, standard answers, and step-by-step explanations; retakes are unlimited and the best score counts.
- Grading follows the real-exam conventions: hex with the `0x` prefix and uppercase letters; blanks ignore leading/trailing whitespace.
- Open book: lecture notes and your own notes are allowed; do **not** use AI, and do not discuss with others—otherwise the score is not yours.

### 2. Content Distribution

| Module | Approx. count | Lectures |
| --- | --- | --- |
| Data representation and arithmetic | 6–8 | 2–4 |
| Machine-level programming | 6–8 | 5–10 |
| Memory hierarchy and caching | 4–6 | 11–12 |
| Linking and exceptional control flow | 4–6 | 13–17 |
| Virtual memory and dynamic allocation | 4–6 | 18–20 |
| System-level I/O, networking, and concurrency | 4–6 | 21–26 |

### 3. Pre-Exam Self-Check List

Go through this before you start; if any line feels shaky, go back to that lecture:

- Two's-complement range and overflow detection; converting to and from unsigned.
- Reading stack frames, calling conventions, and jump tables in assembly; hand-tracing a short assembly snippet.
- Given an address sequence, computing hits/misses/evictions for direct-mapped and set-associative caches.
- The basics of static vs. dynamic linking, symbol resolution, and relocation.
- The semantics of fork/exec/waitpid and the basic rules of signal handling.
- Virtual-to-physical address translation, and the relationship between the TLB and page tables.
- Allocation and coalescing policies of the implicit free-list allocator.
- Mutexes, condition variables, and the producer-consumer problem.

Passing the threshold (70%) counts as completing the course.
