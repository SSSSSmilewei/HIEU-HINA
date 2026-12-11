# Lab 7: Parallel Programming

> This page was written by the Haina Association based on official course materials (CS61C Fall 2026, cs61c.org/fa26/labs/lab07/): the lab explanation is translated from the official lab page, and the comprehension checks are adapted from the official exercises; the official original text is available at the link below this entry. For internal non-commercial study and exchange use only.

Official Lab 7 covers two kinds of parallelism: **data-level parallelism** (SIMD, one instruction processes multiple data at once) and **thread-level parallelism** (OpenMP, multiple threads divide the work). The code problems in this lab **can be auto-graded on this site**—this entry has a workbench attached; both problems (the SIMD sum in Exercise 1 and the OpenMP dot product in Exercise 2) are written on-site, submitted on-site, and graded by adapted official tests.

## Official Exercises

| Exercise | Content | On-site |
|---|---|---|
| Exercise 1 (Write SIMD code) | The official material first demonstrates using SSE intrinsics to sum an 8-element array, then requires implementing `sum_simd` (4 elements per instruction) and `sum_simd_unrolled` (8 elements per instruction), and comparing correctness against a scalar reference. | **Workbench**: `simd-sums` |
| Exercise 2 (Parallelize dot product with OpenMP) | `dotp_naive` is a serial dot product; implement three parallel versions `dotp_critical`, `dotp_reduction`, `dotp_manual_reduction`, and understand the differences and costs of `critical`, `reduction`, and manual reduction. | **Workbench**: `openmp-dotp` |

The grading criteria for the two exercises and the on-site adaptations of the official tests (Exercise 1 removes unstable timing assertions; Exercise 2 adjusts the repetition count and thread sweep and sets `OMP_WAIT_POLICY=passive`) are specified item by item in the workbench's assignment package description.

## Demo Code in the Official Text

- The SSE sum demo at the beginning of Exercise 1: how the four intrinsics—load, compare, mask, and accumulate—process 4 `int` at a time.
- `openmp_example.c`: the OpenMP version of "Hello World"; run it and you will know how threads are started (the workbench starter files include this demo).

## Accompanying Lecture Notes

Lecture 30 (Parallelism and Performance, dgemm), Lecture 31 (SIMD), Lecture 32 (OpenMP), Lecture 33 (Data Races and Cache Coherence). Complete the lab before answering this item's comprehension check (adapted from the official exercises).