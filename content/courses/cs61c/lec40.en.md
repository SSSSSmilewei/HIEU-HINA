# Lecture 40: Summary and Outlook (What's Next?)

> This page was compiled by the Haina Association based on official course materials (the CS61C Fall 2026 schedule): Lecture 40 has no official Course Notes, so this page is organized according to the schedule information and course structure; slides and corresponding recordings from previous semesters are available at the links in this entry. For internal non-commercial study and exchange use at this school only.

## The Whole Semester in One Diagram

- **Number Representation** (Lectures 2, 8): Everything starts with bits—unsigned, two's complement, biased notation, and then IEEE 754 floating point.
- **C and Memory** (Lectures 3–7): pointers, arrays, stack and heap, dynamic memory, linked lists, generics and function pointers.
- **RISC-V** (Lectures 9–14): assembly instructions, procedure calls and calling conventions, five instruction formats.
- **CALL and Digital Systems** (Lectures 15–19): from source program to process; transistors, Boolean algebra, combinational logic, state and FSM.
- **Processors** (Lectures 20–25): single-cycle datapath and controller → five-stage pipeline → hazards, forwarding, flushing.
- **Caches** (Lectures 26–29): memory hierarchy, mapping and replacement, write policies, blocking.
- **Parallelism** (Lectures 30–34): performance metrics, SIMD, OpenMP, data races and consistency, MIMD.
- **Virtual Memory** (Lectures 36, 37): address translation, page tables, TLB.

Looking back at the great ideas from Lecture 1, every one of them has become concrete: abstraction (ISA, caches), locality (memory hierarchy, blocking), parallelism (from pipelines to multicore), performance measurement (CPI, AMAT, Amdahl), redundancy (ECC), Moore's Law (why parallelism took center stage).

## How to Review for the Final (Official Guidance + On-Site Paths)

1. **First take the on-site final mock assessment** (entry "Final Exam": adapted from the SU26 final exam, timed, scored with explanations) to reveal weak points.
2. Based on the weak points revealed, return to the corresponding lecture notes (bilingual on this site) and discussion worksheets; check the practice problems under each lecture entry against the official answers.
3. For code-related weak points, go to the assignment workbench for hands-on practice (Labs 1–7, two projects, Cache Lab); for paper problems, go to the official Past Exams page and work through old exams (most come with official solutions).

## Where to Go After Finishing (Official 'What's Next')

Operating Systems (CS162), Compilers (CS164), Parallel Computing and Databases—and the Architecture/Embedded Systems track in the association knowledge block. Carry this course's habit with you: **measure first, then optimize**.