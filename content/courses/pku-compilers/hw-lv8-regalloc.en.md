# In-Site Assignment: Linear-Scan Register Allocation

> This page is the in-site assignment description by the HINA Association. Full problem details, judging, and hints live in the assignment workspace (the "enter assignment" entry on this item); this page only explains how it fits the course.

## Which Step It Drills

The "Register Allocation" section of Lv9+ introduces the classic algorithm that maps virtual registers onto a finite set of physical registers: **linear scan** (Poletto & Sarkar); this assignment asks you to implement it exactly as specified — expire-by-start, allocate the lowest free register, spill the interval with the latest end or spill yourself.

Pick any of C/C++/Python/Rust; write in the workspace, submit, and get judged by real compilation and byte-exact comparison in the sandbox.

## Relation to the Official Tests

The official `autograder` needs a Docker environment; this adapted in-site assignment condenses the core algorithm of the same stage into an auto-graded stdin/stdout problem. Once it passes, return to your own compiler project and implement the full version per the official documentation.

## Suggested Order

1. Read the relevant official documentation sections (Lv9+ register allocation (item adv-reg-alloc));
2. Finish this assignment in the workspace;
3. Return to your own compiler and wire in the full version of this stage.
