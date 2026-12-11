> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## What is tested

The final assessment is a timed quiz covering all 16 lectures:

- **Static analysis foundations**: the trade-off between Rice's theorem and soundness/completeness, three-address code and basic block partitioning, transfer functions for reaching definitions and live variables, the must semantics and initial-value pitfalls of available expressions, lattices/semilattices and the fixed-point theorem, the relationship between MOP and iterative solutions, and Worklist.
- **Interprocedural analysis and pointers**: Java call types and CHA's Dispatch/Resolve, call graphs and reachable methods, the five types of pointer analysis statements and rules, pointer flow graphs, field-sensitive store/load, and context sensitivity (k-CFA, object sensitivity).
- **Applications and advanced topics**: the source/sink model of taint analysis, Datalog rules and least fixed points, CFL reachability and realizable paths, the applicability conditions of IFDS (distributive), and the claims of Soundiness.

## How to review

1. Go through the summaries and self-check questions of the 16 lecture handouts; **redo every worked example** (reaching definitions iteration tables, CHA resolution, pointer analysis propagation, constant propagation lattice operations).
2. Independently rewrite the problems in the 5 assignment packages on the site—the calculation problems in the assessment are of the same type as the assignment problems.
3. Self-check three common places where points are frequently lost: why the initial value of available expressions is the universal set; why MOP may be more precise than the iterative solution, and when they are equal; why taint analysis prefers false positives.

## Exam instructions

- Time limit is 90 minutes. Timing starts after clicking "Start"; the exam is submitted automatically when time is up; answers are saved automatically.
- You may consult the handouts and your own notes; you **must not** use AI, and do not discuss with others; during the quiz, the AI teaching assistant on the assignment platform will be disabled.
- For calculation problems, compute the exact value; for fill-in-the-blank questions, leading and trailing whitespace is ignored. After submission, you can see the score, answer, and explanation for each question; you may retake the exam, and the best score will be used.
- The passing score is 70 (out of 100); those who reach the passing score will receive the association's completion certificate.
