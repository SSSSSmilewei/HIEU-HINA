# Project 2: CS61Classify

> This page was prepared by the Haina Association based on official course materials (CS61C Fall 2026, cs61c.org/fa26/projects/proj2/): the project explanation is translated from the official project page, and the grading criteria are marked truthfully according to the on-site assignment package; see the link below this entry for the official original text. For internal non-commercial study and exchange use at this school only.

Implement a set of matrix operations (dot product, matrix multiplication, ReLU, argmax) and reading/writing of binary matrix files in RISC-V assembly, and finally string them together into a **simple neural network** that can recognize handwritten digits (Part A individual functions, Part B integration). Focus on practicing assembly, register conventions, and calling conventions.

## Do It On-Site (Recommended)

**This entry has an assignment workbench attached**: the project is split into 8 OJ problems, and the starter code is the official skeleton (`src/*.s` + official test framework `unittests.py`). On-site judging uses the **official Venus simulator** to run the official Python unit tests (one official test class per problem):

1. `abs` (absolute value), `relu`, `argmax` — Part A warm-up;
2. `dot` (dot product), `matmul` (matrix multiplication, must correctly call your own implementation of `dot`);
3. `read-matrix` / `write-matrix` (reading and writing the official binary matrix format);
4. `classify` (Part B: the entire inference pipeline, integrating all the preceding functions).

Each problem is judged separately according to its official test class (`unittests.TestDot`, etc.), and calling convention violations will be caught by the official checker. AC code is automatically added to your repository.

## How the Official Grading Works

Official grading is on Gradescope (local `python3 framework.py` same tests + hidden tests + style). The on-site integration uses the same set of official public tests; style scores are suggested by the on-site AI teaching assistant.

## Timeline (Official)

Part A is due 9/25, Part B is due 10/8, about 16 class hours. The official instructions for the matrix file format, `convert.py`, and the calling convention checker are all on the project page.