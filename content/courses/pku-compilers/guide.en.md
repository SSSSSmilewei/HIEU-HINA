# Study Guide: How to Work Through This Course

> This page is written by the HINA Association to explain how we organize PKU Compilers Practice on this site. All technical content comes from the official online documentation (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0); the in-site lecture notes are the verbatim official Chinese text with an English translation alongside. This guide itself is not part of the official documentation.

## What This Course Is

This course walks you through building a real compiler from scratch: compiling the simplified C language SysY down to RISC-V assembly. You get no framework code—only a route split into nine levels (Lv0–Lv9) and a hand-holding document. Unlike the "fill in the blanks" experience of CS61A and CS61B, you start from a compiler that can only handle `int main()`, and each level adds one capability—constants and variables, block scopes, `if`/`while`, functions, arrays—until you end up with a compiler that produces real, runnable RISC-V programs.

The intermediate representation is the purpose-built Koopa IR: it resembles LLVM IR in form, but cuts everything irrelevant to the practice, and comes with the runtime library `libkoopa`, so parsing, generating and modifying IR require no wheel reinvention. The compiler itself can be written in any language; officially you pick one of C/C++/Rust.

## Materials and Languages

- **Official Chinese documentation**: `pku-minic/online-doc` (doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0). The in-site lecture notes are exactly this text, one module per level and one entry per section, ordered by the official table of contents.
- **English translation**: every in-site note page has an English translation (an unofficial, machine-assisted translation by the HINA Association, spot-checked), switchable between Chinese / English / side-by-side; for technical terms, code, and IR or assembly examples, the Chinese original is authoritative.
- **Appendices**: the SysY language specification, the Koopa IR specification, an RISC-V instruction cheat sheet, and the `libkoopa` interface all live in the "Appendices and Reference" module—handy while working on assignments.
- **Going further**: after Lv9 there is a "new beginning" covering register allocation, SSA form, and optimizations, collected as optional modules at the end.

## Study Order (Lv0–Lv9)

1. **Preface**: lab instructions, prerequisites, and what to do when stuck—read it first; do not skip the academic-integrity section.
2. **Lv0**: environment setup. The official flow uses Docker; you can also study without it (see the next section).
3. **Lv1**: compiler structure, a first look at lexical/syntax analysis, parsing the `main` function, and emitting Koopa IR.
4. **Lv2**: translating Koopa IR into RISC-V assembly—run your first self-generated program.
5. **Lv3–Lv7**: expressions, constants and variables, blocks and scopes, `if`, `while`—keep extending the language subset.
6. **Lv8–Lv9**: functions and global variables, arrays; the compiler takes shape.
7. **Final assessment**: a timed quiz covering lexical analysis, grammars, semantic analysis, intermediate code, optimization, and RISC-V code generation.

After finishing the relevant sections of each level, hack on your own compiler and verify with the official tests (or the in-site assignments). The official course packs the nine levels into roughly six weeks; for part-time study, two levels per week—about 60 hours total—is realistic.

## In-Site Assignments vs. the Official Tests

The official autograding setup (`pku-minic/autograder`) expects you to run the `autograder` script inside a local Docker environment. Separately, this site hosts four **milestone assignments** that you write, submit, and get judged entirely in the assignment workspace—no environment setup needed:

- **Lexer** (in the Lv1 module): a complete lexer for a SysY subset;
- **Expression evaluation and three-address IR generation** (Lv3): recursive-descent parsing plus linear IR output;
- **Nested-scope symbol table and constant propagation** (Lv4);
- **Linear-scan register allocation** (Lv9).

All four are multi-language stdin/stdout problems (pick C/C++/Python/Rust), judged by real runs in the site sandbox, testing the core front/middle/back-end algorithms of a compiler. They are condensed adaptations of the official coursework and cannot replace your own compiler project—the finish line of this course is a compiler that passes all the official tests.

## Final Assessment

The closing "final timed assessment" is adapted from the official documentation and course content, covering lexical analysis, grammars and LL(1)/LR(1) parsing, semantic analysis, Koopa IR intermediate code, optimization, and RISC-V code generation. While the exam is open, answers are never sent to the page and the assignment-workspace AI tutor is disabled; after submission you can review the explanation for every question, retake the exam, and keep your best score.

## If External Links Do Not Open

- If the official docs on GitHub Pages (pku-minic.github.io/online-doc) are unreachable: clone the repository `github.com/pku-minic/online-doc` and read it with any Markdown viewer; community mirrors also exist on domestic code-hosting sites (such as Gitee)—search for `pku-minic online-doc`.
- The in-site notes are a complete copy of the official documentation, so offline study can rely on the in-site text; the image links point to GitHub Pages, and if they fail only the illustrations are affected, not the body text.
- The same applies to the autograder repository `pku-minic/autograder`—clone it and run it locally.
