# Lab 2: C Debugging

> This page was written by the Haina Association based on the official course materials (CS61C Fall 2026, cs61c.org/fa26/labs/lab02/): a summary of the lab instructions and the inclusion policy for the official assignment package; see the link below this entry for the official original text. For internal non-commercial study and exchange use at this school only.

Official Lab 2 teaches two things: **understanding compiler warnings** and **using GDB / valgrind to find bugs**. **This entry has an assignment station attached**, and the site includes 3 problems that can be auto-graded:

| Site problem | Official exercise | Grading method |
|---|---|---|
| `compiler-warnings` | Exercise 1: Fix 3 compiler warnings | Compile on site with `-Werror`: warnings are errors |
| `pwd-checker` | Exercise 4: Fix the password checker | Compile together with official test `test_pwd_checker.c` (7 test cases) for grading |
| `vector` | Exercise 7: Implement a variable-length array | Graded by official test `ex7_test_vector.c` |

**Official exercises not included on this site** (they must be done interactively in GDB / valgrind, and the site has no debugger interface): Exercises 2 and 3 (introduction to GDB commands; you need to record `commands.txt`), Exercise 5 (use GDB to locate a segmentation fault), Exercise 6 (use valgrind to find a segmentation fault), Exercise 8 (use valgrind to find a memory leak). The **methods** for these exercises are explained in detail in Lecture 5 (Memory Management) of the site's course notes; if you want to actually run GDB/valgrind, just install a set on your own computer according to the official original text. `bork.c` is the official GDB demo program, not a problem.