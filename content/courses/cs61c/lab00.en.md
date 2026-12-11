# Lab 0: Environment Setup

> This page was written by the Haina Association based on the official course materials (CS61C Fall 2026, cs61c.org/fa26/labs/lab00/) and explains how this item is completed on this site; see the link below this item for the official original text. For internal non-commercial study and exchange use at this school only.

The task of official Lab 0 is to **set up a local development environment**: configure a Berkeley hive server account and SSH, install Git, Python 3, and Java, and clone the lab skeleton repository, preparing for all subsequent labs and projects. It is a pure environment lab with no programming problems.

## Learning on This Site Does Not Require Lab 0

All coding segments on this site are completed in the browser workbench, and judging runs in the Association's own sandbox (C uses gcc, RISC-V assembly uses the official Venus simulator), so **you can complete this course without setting up an environment**: the coding problems in Labs 1–4, Lab 7, and the two projects are all contained in the workbench; open an item and you can write, submit, and view per-test-case results. This is the reason this item has no corresponding assignment package on this site.

## What Official Lab 0 Does

1. **hive account and SSH**: Enrolled students use the on-campus hive server for remote development. Self-learners do not have a Berkeley account, so this step can simply be skipped—the on-site sandbox and hive play the same role.
2. **Local tools**: The official requirements are Git, Python 3.6+, and Java 9+ (Logisim requires 16+). Local Java is truly needed only for the Logisim labs (Labs 5 and 6) and Project 3; the C and RISC-V parts can all be done on this site.
3. **Clone the lab repository**: The official instructions pull the skeleton from `61c-teach/fa26-lab-starter`. The on-site workbench already has the official starter code for each lab built in, and it automatically enters your repository on your first submission.

## If You Want to Set Up the Official Environment Locally (Optional)

1. Install Git, Python 3, and Java 17 (as long as `java -version` runs).
2. `git clone https://github.com/61c-teach/fa26-lab-starter.git`.
3. For Lab 5, download the Logisim tool using `bash tools/download_tools.sh` in the repository; the Venus online simulator works out of the box (see the Venus link under Before You Begin).

If you want automatic grading after completing the lab locally: the on-site assignment workbench can grade the C and RISC-V exercises; for Logisim circuits, use the official `test.py` (bundled in each lab directory).