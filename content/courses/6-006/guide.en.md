# Study Guide: How to Work Through This Course

> This page was written by the HINA Association. The technical content comes from the official MIT 6.006 Introduction to Algorithms Spring 2020 lecture notes (MIT OpenCourseWare; © MIT, CC BY-NC-SA 4.0): the in-site lecture pages are bilingual renderings of the official lecture notes (English original + machine-assisted Chinese translation); the homework is adapted from the coding problems of the official nine Problem Sets; and the final exam is adapted from official Quiz 1–3 and Final materials. This guide itself is not an official document.

## What This Course Is About

6.006 is MIT's Introduction to Algorithms, taught by Erik Demaine, Jason Ku, and Justin Solomon. The Spring 2020 edition is the most complete offering on OCW (all 21 lectures recorded + lecture notes + 9 Problem Sets + 3 quizzes and a final with solutions). Four units:

1. **Foundations and data structures** (Lectures 1–8): the mathematical definitions of algorithms and problems, the word-RAM model ($w=\Theta(\log n)$), dynamic arrays and amortized analysis, sorting (merge/counting/radix) and the comparison lower bound, hashing, binary trees, AVL trees, binary heaps;
2. **Graph algorithms** (Lectures 9–14): BFS, DFS and topological sort, the relaxation framework for weighted shortest paths, Bellman-Ford, Dijkstra, all-pairs shortest paths (Johnson's algorithm);
3. **Dynamic programming** (Lectures 15–18): the SRTBOT six-step framework, shortest paths on DAGs, Fibonacci and bowling, LCS/LIS/coins, interval DP (parenthesization, piano), rod cutting, subset sum and the notion of pseudopolynomial time;
4. **Complexity and closing** (Lectures 19–21): P/NP/NP-completeness and polynomial reductions, course review, and what to take next.

## Materials and Languages

- **Lecture pages**: each entry is the bilingual version of the official lecture notes, English on top and Chinese below (switchable among Chinese / English / side-by-side). The Chinese is machine-translated in bulk and spot-checked; it is unofficial—where they disagree, the English original is authoritative.
- **Videos**: each entry has two sources—the Spring 2020 Bilibili set (32 parts aligned lecture by lecture) and the official OCW YouTube recordings. Notes and videos follow the same order.
- **Practice**: adapted from the notes' key points and official exam material—two questions per lecture to check understanding.

## How to Study, in What Order

Go in module order. Unit 1 is the foundation: asymptotic analysis → the sequence and set interfaces → the cost table of every data structure—you should be able to reproduce that table yourself. Unit 2 strings all shortest-path algorithms on the single thread of "relaxation"; the general framework of Lecture 11 (specializing DAG → Bellman-Ford → Dijkstra) deserves repeated reading. In Unit 3, work each problem through the SRTBOT template—derive the recurrence yourself before reading the notes'. Unit 4 wraps up complexity. The course is about 100 hours; you need Python (6.006 code and pseudocode assume it) and basic discrete math.

## In-Site Homework and Judging

Five assignments are done entirely in the workspace—write Python, submit, see verdicts, no environment setup. All are adapted from the official Problem Set coding problems (official template code, official test samples included):

- **Homework 1** (PS0 + PS1): counting longest increasing subarrays, implementing a doubly linked-list sequence (insert/delete/splice/remove);
- **Homework 2** (PS2 + PS3): interval meeting scheduling (greedy + sorting), anagram substring counting (rolling hash);
- **Homework 3** (PS4): prefix-sum augmentation on a set AVL (an O(1) max_prefix query) and the "tastiest slice";
- **Homework 4** (PS5 + PS6): the shortest move sequence for a Tilt maze (BFS/Dijkstra), Johnson's all-pairs shortest paths;
- **Homework 5** (PS7): SRTBOT in action—the "short company" problem (longest decreasing subsequence DP).

Judging cases: public cases come from the official `tests.py` samples; hidden cases are larger (all expected outputs produced by actually running a reference solution). The written parts of the official Problem Sets (proofs, algorithm-design questions) are linked as PDFs on each homework entry—read at least the statements. **Reference solutions never enter the public repository.**

## Final Exam

The final timed exam is adapted from official Quiz 1–3 and Final material (choice, numeric, and a few code questions), covering all four units. While the exam is open the page holds no answers and the workspace AI assistant is disabled; after submission you can read the explanation for each question, retake the exam, and keep your best score.

## When External Links Don't Open

- If the OCW course page is unreachable: OCW provides a full course-materials zip (this site's cache came from it); the Bilibili videos are unaffected;
- If Bilibili is unreachable, switch to the official YouTube source on each entry (and vice versa);
- If you can't get the CLRS textbook: the in-site notes are self-contained; the textbook is optional further reading.
