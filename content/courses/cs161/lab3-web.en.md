# Lab 3: Web and Protocol Security Programming (Python)

> This page is the in-site lab description by the HINA Association. Full problem details, judging, and hints live in the assignment workspace; this page only explains how it fits the course.

## Which Step It Drills

Three runnable checkers for the Web Security unit: HTML output escaping (the primary defense against XSS), static SQL-injection checking for parameterized queries, and Same-Origin Policy (SOP) plus Content Security Policy (CSP) evaluation—turning "context-aware escaping", "code/data separation", and "origin triples" into working code.

## Judging

Standard I/O judging: pure Python standard library, executed in the sandbox and compared byte by byte against expected outputs. Every rule is specified explicitly in the problem statement so a compliant implementation produces a unique output.

## Suggested Order

1. Read the corresponding textbook chapters first (Chapter 17: SQL Injection; Chapter 19: Same-Origin Policy; Chapter 22: Cross-Site Scripting);
2. Finish the problems in the workspace (three-level hints each; explanations unlock after passing);
3. Carry the discipline back into your own web projects: **keep code and data strictly separated—use parameterized queries for SQL, escape outputs for their HTML context, and layer SOP with CSP for defense in depth**.
