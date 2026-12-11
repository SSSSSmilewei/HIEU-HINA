# Final Timed Assessment: What It Covers and How It Works

> This assessment is adapted by the HINA Association from the official course documentation and the historical teaching content of PKU Compilers Practice, covering the course's core checkpoints; questions, options, and explanations were written by the association and verified one by one.

## Scope

The assessment covers every key stage of a compiler pipeline:

- **Lexical analysis**: token categories of the SysY subset, keywords vs. identifiers, integer bases, comment handling;
- **Grammars and parsing**: context-free grammars, recursive descent, deciding between and basic actions of LL(1) and LR(1);
- **Semantic analysis**: symbol tables, scope nesting, redefinition detection;
- **Intermediate code**: reading and writing Koopa IR (`alloc`, `load`/`store`, branches, basic blocks) and three-address code;
- **Optimization**: basic reasoning about constant folding and dead-code elimination;
- **Code generation**: common RISC-V instructions, stack-frame layout, calling conventions (`a0`–`a7` for arguments), array addressing.

## How It Works

- Timed and open-book: you may consult the in-site notes, the official documentation, and your own notes, but **no AI** and no discussion with others; while the exam is open, the assignment-workspace AI tutor is disabled.
- Question types: single choice, multiple choice, and fill-in-the-blank; blanks are graded by exact-match on normalized text (numbers and instructions must match the standard form—both `sw a0, 8(sp)` and `sw a0 8(sp)` are accepted, but misspellings are not).
- The pass line defaults to 70%; after submission you can review the answer and explanation of every question. You may retake the exam, and your best score counts.
- Take it after finishing the Lv1–Lv9 notes; every explanation names the official documentation section it comes from, so go back and patch up where you missed.

## Preparation Advice

Work through the official examples of Lv1 (lexing/parsing), Lv4–Lv5 (symbol tables and scopes), and Lv8–Lv9 (functions, calling conventions, array addressing) by hand—the exam questions are modeled exactly on that material. The appendix cheat sheets "RISC-V instructions" and "Koopa IR specification" can be kept open during the exam.
