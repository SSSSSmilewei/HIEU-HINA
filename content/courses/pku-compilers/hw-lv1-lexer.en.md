# In-Site Assignment: SysY-Subset Lexer

> This page is the in-site assignment description by the HINA Association. Full problem details, judging, and hints live in the assignment workspace (the "enter assignment" entry on this item); this page only explains how it fits the course.

## Which Step It Drills

Official documentation Lv1.2 describes lexical analysis with regular rules; this assignment asks you to write a **complete lexer for a SysY subset** in the workspace: keywords vs. identifiers, decimal/octal/hexadecimal integers, `//` and `/* */` comments, and maximal munch for two-character operators. Pick any of C/C++/Python/Rust.

## Relation to the Official Tests

The official `autograder` needs a Docker environment; this adapted in-site assignment is written and judged entirely in the browser (real compilation and runs in the sandbox), drilling the first step of the same pipeline. Once it passes, continue with Lv1.3–Lv1.5 to add the parser and IR generation.

## Suggested Order

1. Read official documentation Lv1.2 (in-site item "Lv1.2 First Look at Lexing & Parsing");
2. Finish this assignment in the workspace (three-level hints inside the problem);
3. Return to your own compiler project and plug this lexer in as a module.
