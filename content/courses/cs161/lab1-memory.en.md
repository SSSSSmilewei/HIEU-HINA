# Lab 1: Memory-Safe Programming (C)

> This page is the in-site lab description by the HINA Association. Full problem details, judging, and hints live in the assignment workspace; this page only explains how it fits the course.

## Which Step It Drills

The core lesson of Chapter 3: C's standard string functions and integer arithmetic do not check bounds for you. The three exercises—bounded copy (`strlcpy` semantics), bounded append (`strlcat` semantics), and overflow-checked addition and multiplication—drill the habit of thinking with explicit bounds.

## Judging

`ctest` judging: your `.c` file is compiled with `gcc` and run alongside the read-only official-style test harness. Assertions and canary bytes placed right past the destination buffer catch any out-of-bounds write; all checks must pass for AC.

## Suggested Order

1. Read the corresponding textbook chapters first (Chapter 2: x86 Assembly and the Call Stack; Chapter 3: Memory Safety Vulnerabilities);
2. Finish the problems in the workspace (three-level hints each; explanations unlock after passing);
3. Carry the discipline back into your own C / Python projects: **check bounds before touching pointers; check overflow before doing arithmetic**.
