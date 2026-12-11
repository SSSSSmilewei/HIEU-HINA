# In-Site Assignment: Nested-Scope Symbol Table and Constant Propagation

> This page is the in-site assignment description by the HINA Association. Full problem details, judging, and hints live in the assignment workspace (the "enter assignment" entry on this item); this page only explains how it fits the course.

## Which Step It Drills

Official documentation Lv4 asks your compiler to maintain a symbol table (constants and variables), and Lv5.1 requires **nested scopes**; this assignment combines the two steps into an evaluator: parse declarations and assignments, maintain a stack of symbol tables, propagate constants, and print on `write` statements.

Pick any of C/C++/Python/Rust; write in the workspace, submit, and get judged by real compilation and byte-exact comparison in the sandbox.

## Relation to the Official Tests

The official `autograder` needs a Docker environment; this adapted in-site assignment condenses the core algorithm of the same stage into an auto-graded stdin/stdout problem. Once it passes, return to your own compiler project and implement the full version per the official documentation.

## Suggested Order

1. Read the relevant official documentation sections (Lv4.1 constants, Lv4.2 variables and assignment, Lv5.1 implementation);
2. Finish this assignment in the workspace;
3. Return to your own compiler and wire in the full version of this stage.
