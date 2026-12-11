# In-Site Assignment: Expression Evaluation and Three-Address IR Generation

> This page is the in-site assignment description by the HINA Association. Full problem details, judging, and hints live in the assignment workspace (the "enter assignment" entry on this item); this page only explains how it fits the course.

## Which Step It Drills

Official documentation Lv3 introduces unary, arithmetic, comparison, and logical expressions; this assignment asks you to parse one line of expression with **recursive descent**, evaluate it with SysY semantics (int32 wraparound, division truncating toward zero), and emit a **linear three-address IR** — every constant loaded into a fresh temp, every operation emitting one instruction.

Pick any of C/C++/Python/Rust; write in the workspace, submit, and get judged by real compilation and byte-exact comparison in the sandbox.

## Relation to the Official Tests

The official `autograder` needs a Docker environment; this adapted in-site assignment condenses the core algorithm of the same stage into an auto-graded stdin/stdout problem. Once it passes, return to your own compiler project and implement the full version per the official documentation.

## Suggested Order

1. Read the relevant official documentation sections (Lv3.1 unary expressions, Lv3.2 arithmetic expressions, Lv3.3 comparison and logical expressions);
2. Finish this assignment in the workspace;
3. Return to your own compiler and wire in the full version of this stage.
