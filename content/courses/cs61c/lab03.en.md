# Lab 3: RISC-V and Venus

> This page was compiled by the Haina Association based on official course materials (CS61C Fall 2026, cs61c.org/fa26/labs/lab03/): a summary of the lab instructions and the inclusion criteria for the official assignment package; see the link below this entry for the official original text. For internal non-commercial study and exchange use at this school only.

Official Lab 3 is the first time writing RISC-V assembly, using the official Venus simulator (the online version works out of the box; see the link before Getting Started). **This entry has an assignment workbench attached**, and the on-site grading uses the official Venus simulator:

| On-site problem | Official exercise | Grading method |
|---|---|---|
| `hello-2026` | Exercise 1: Print 2026 | Official Venus runs your `.s` and compares the output |
| `discrete-fn` | Exercise 4: Piecewise function | Graded by official test `ex4_discrete_fn_tester.s` (`.import` your file) |
| `factorial` | Exercise 5: Factorial | Official Venus compares the output |

**Official exercises not included on-site**: Exercises 2 and 3 are interactive walkthroughs of the Venus web version (you'll understand after clicking through them once in the browser), not graded problems; the official "more loops/branching advanced" Activity and the paper-style number systems exercise also belong to the walkthrough category—just do them in the Venus online version according to the official original text.

In the `.s` file, **comments can only be written in English** (the Venus assembler does not recognize non-ASCII characters); this is a pitfall emphasized in the official instructions.