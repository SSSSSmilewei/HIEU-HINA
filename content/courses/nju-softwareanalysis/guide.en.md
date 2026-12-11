> This page is an English translation of the Chinese study notes compiled by the HINA Association for NJU Software Analysis (Static Program Analysis, by Yue Li and Tian Tan, tai-e.pascal-lab.net); the Chinese notes are based on the official slides and public materials of the course. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.

## What is this course

**Nanjing University's *Software Analysis* (NJU Software Analysis: Static Program Analysis)** is taught by Yue Li and Tian Tan and is one of the most well-known public courses in programming languages and static analysis in China. The course answers one core question: **how to automatically analyze and infer program behavior without running the program**—for finding defects (null pointers, injection vulnerabilities), supporting compiler optimizations (dead code elimination, constant folding), and understanding large codebases. The theoretical part covers data-flow analysis, lattices and fixed points, interprocedural analysis, pointer analysis, taint analysis, Datalog, and IFDS; the practical part is accompanied by the self-developed Java static analysis framework Tai-e, and eight official assignments put the pseudocode from the lectures into practice one by one.

Basis for organizing the course packages on this site:

- **Lecture notes text**: Chinese study notes compiled by the Haina Association based on the official course slides (tai-e.pascal-lab.net/lectures.html, full set of PDFs for all 16 lectures) and public lecture notes, with a machine-assisted English translation for reference.
- **Videos**: Full set of 16 lecture recordings from the Spring 2020 semester on Bilibili—one separate link per lecture, all from **BV numbers directly referenced on the official course homepage** (uploaded by the uploader "甜品专家", publicly listed on the official page).
- **Assignments**: The official labs A1–A8 (Tai-e framework, Java) adapted into 5 assignment packages (Python) that can be automatically graded on the site, see the table below.

## Learning Order and Modules

Proceed in the order of the official 16 lectures; the four parts are closely interlinked, and **skipping lectures is not recommended**:

1. **Foundations of Static Analysis** (Lectures 1–6 + Assignments 1 and 2): Introduction and Rice's Theorem, Three-Address Code and Control-Flow Graph, three classic data-flow analyses (reaching definitions, live variables, available expressions), lattices and the fixed-point theorem, MOP and Worklist. This is the foundation of the entire course; the formulas must be derived by hand.
2. **Interprocedural and Pointer Analysis** (Lectures 7–12 + Assignments 3 and 4): call graph and CHA, pointer analysis rules and pointer flow graph, field sensitivity, context sensitivity. The three lectures on pointer analysis (Lectures 8–10) are the heaviest part of the entire course; you must follow the worked examples and calculate step by step.
3. **Security Applications and Advanced Topics** (Lectures 13–16 + Assignment 5): taint analysis (source/sink/propagation), Datalog declarative analysis, CFL reachability and IFDS, Soundness and Soundiness.
4. **End-of-Course Assessment**: timed quiz covering all content from the 16 lectures.

Estimated time commitment: about 60 hours: videos about 30 hours (around 2 hours per lecture), on-site assignment package 15 hours, and the remaining time for review and assessment is up to you.

## How to submit and how in-site assignments are graded

The official lab implements the analysis algorithms in the Tai-e (Java) framework; on this site, the same algorithms are adapted into **language-agnostic text input/output problems** (stdin → stdout, judged by Python):

| In-site assignment | Corresponding official | Coverage |
| --- | --- | --- |
| Assignment 1: Data-flow analysis | A1 | Live variables analysis (backward may), available expressions analysis (forward must) |
| Assignment 2: Constant propagation and dead code | A2 + A3 | UNDEF/constant/NAC three-valued lattice, pruning and dead assignments |
| Assignment 3: Class hierarchy analysis | A4 | Dispatch and Resolve, CHA call graph and reachable methods |
| Assignment 4: Pointer analysis | A5 | Andersen inclusion constraints, field-sensitive PFG (store/load) |
| Assignment 5: Taint and Datalog | A8 + Lecture 14 | Taint as objects propagating along the PFG, naive Datalog evaluator |

- **Judging environment**: The on-site sandbox is pure Python 3.11 (no third-party libraries). The problem statement fixes the input format; you only need to implement the algorithm itself from the course pseudocode.
- Each problem has three levels of hints; when stuck, use AI Q&A and discuss with Dingzi.
- For the **official complete assignments** (Tai-e framework, Java, more comprehensive hidden test cases), please use them together with the official lab homepage (tai-e.pascal-lab.net) and the official OJ (oj.pascal-lab.net); links are provided on the course page. If you want to experience "real framework-level implementation", finish the on-site problems before going to the official version.

## Prerequisites and Tools

- **Prerequisites**: Data structures and algorithms; familiarity with at least one programming language (the official assignments are in Java, and the on-site problems are in Python; compiler principles are not required, but helpful).
- **Tools**: The on-site assignments only require the ability to write Python; doing the official assignments requires JDK 11+ and Maven/Gradle (the official documentation has an environment setup guide).
- Math: Lattices and fixed points require a little foundation in discrete mathematics (partial order, monotonicity); Lecture 5 will start from scratch.

## Study Advice

- **Work through the worked examples yourself**: the essence of this course lies in "running the algorithm once on a small program." Every lecture in the notes comes with a complete worked example — work it out yourself first, then check the answer.
- **Draw diagrams**: control-flow graphs, Hasse diagrams of lattices, and pointer flow graphs are all worth drawing on paper; for Lectures 9–10, it is almost impossible to understand the propagation process without looking at diagrams.
- **Three-question self-check**: is this analysis may or must? Is the direction forward or backward? Is the merge a union or an intersection? — Get these three questions right, and you understand half of data-flow analysis.
- **Pair with the videos**: the lecture notes on the site correspond lecture by lecture to the official recordings; for passages you don't understand, read the notes first and then rewatch the video — the two instructors explain things in great detail.

## What if external links cannot be opened?

Bilibili videos and official slides (direct PDF links) are stable long-term. If the official lab homepage is occasionally inaccessible, mirrors and source code can be found on the instructor group's homepage (pascal-group.bitbucket.io/teaching.html) and GitHub (pascal-lab/Tai-e-assignments); the lecture notes on this site are self-contained, so you can complete the main learning path and on-site assignments offline as well.
