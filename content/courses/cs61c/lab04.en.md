# Lab 4: RISC-V Calling Convention

> This page was written by the Haina Association based on official course materials (CS61C Fall 2026, cs61c.org/fa26/labs/lab04/): a summary of the lab instructions and the inclusion criteria for the official assignment package; see the link below this entry for the official original text. For internal non-commercial study and exchange use at this school only.

Official Lab 4 practices the **calling convention** throughout: three deliberately broken recursive exponentiation programs, each of which never stops—you need to figure out which save/restore is missing and fix it until it “runs correctly + zero violations from the official checker.” **This entry has an assignment workbench attached**, and the on-site grading uses the official grading method (`venus -cc` calling convention checker):

| On-site problem | Official exercise | Official grading method |
|---|---|---|
| `cc-pow-inc-arr` | Exercise 1: Exponentiation + increment array (`ra` save issue) | Program self-test passes + calling convention checker 0 violations |
| `cc-recursive-s0` | Exercise 2: Recursive exponentiation (`s0` version, callee-saved registers) | Same as above |
| `cc-recursive-t` | Exercise 3: Recursive exponentiation (`t0` version, caller-saved registers) | Same as above |

The common thread across the three problems: `jal` will overwrite `ra`, so a recursive function must save it itself; `s0` is callee-saved (if changed, it must be restored), and `t0` is caller-saved (if you want to use it across a call, you must save it yourself). Once you fix these three problems, the calling convention will click—Discussion 5 and Lecture 12 are exactly paired with this.

**Tip**: If the on-site grading information contains a report beginning with `[CC Violation]`, that is the list of violating registers and line numbers produced by the official checker; fix accordingly.