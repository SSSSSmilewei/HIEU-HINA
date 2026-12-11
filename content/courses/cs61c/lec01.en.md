# Lecture 1: Course Introduction and Great Ideas in Computer Architecture

> This page was compiled by the Haina Association based on official course materials (CS61C Fall 2026, Lecture 1 slides and course page): the official Lecture 1 has no Course Notes; this page is organized according to the key points of the official slides; for videos and slides, see the links in this entry. For internal non-commercial study and exchange use only.

## What This Course Is About

CS61C (Great Ideas in Computer Architecture) answers one question: **How does the C program you write step by step become machine code and run on a processor?** Walk through the entire chain from top to bottom:

Application → High-level language (C) → Assembly language (RISC-V) → Machine language (01 strings) → Processor architecture (datapath, pipeline, cache) → Logic gates → Transistors.

The CS61 trio: 61A teaches you to **write programs** (abstraction, recursion, interpreters), 61B teaches you to **organize data** (data structures and algorithms), and 61C teaches you to **make programs actually run on the machine** (performance, memory, parallelism).

## Six Great Ideas Running Through the Entire Course (Official Slides)

1. **Abstraction**: lower layers provide simple interfaces to upper layers, hiding complexity—function calls, instruction sets, and caches are all abstractions. The greatest abstraction in this course is the "instruction set architecture (ISA)": software only sees RISC-V instructions and cannot see the circuits.
2. **Moore's Law**: transistor density roughly doubles every two years—it is the underlying reason why this course's material has not become outdated over decades, and it also brought about the later parallel shift and the power wall.
3. **Locality & Memory Hierarchy**: programs tend to repeatedly use data they just used (temporal locality) and data next to it (spatial locality), so "the faster the storage, the smaller and more expensive it is," forming a pyramid (registers → cache → memory → disk), Lectures 26–29.
4. **Parallelism**: instruction-level parallelism (pipelining), data-level parallelism (SIMD), thread-level parallelism (multicore)—the protagonists of the second half of the course.
5. **Performance Measurement & Improvement**: "fast" must be quantified: CPI, clock frequency, Amdahl's law, rather than feeling.
6. **Dependability via Redundancy**: parity bits, error-correcting codes (ECC), backup components—data not being corrupted is not luck; it is bought by spending extra resources.

## After completing this, you should be able to

**match up** the fields of a C struct, a sequence of assembly instructions, a circuit diagram, and a line of cache hit statistics; explain why a program is fast or slow, and actually get hands-on to make it faster (blocking, SIMD, OpenMP—Lab 7 and the cache lab are exactly for this).

## There are no official course notes for this lecture

The official Course Notes start covering from Lecture 2 (number representation); Lecture 1 only has slides. The corresponding recording from a previous semester is episode 1 of the Bilibili source (see the video in this entry), and its order is basically consistent with this semester's slides.