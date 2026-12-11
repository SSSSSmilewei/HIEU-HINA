# Discussion 11: Macros

> This page is written by the HINAA (海纳协会) to explain how to complete this discussion on our site. The problems are adapted from the official materials; see the links at the bottom of the page for the official original. This translation is unofficial, provided for non-commercial study use within our school only, and all rights belong to the original authors.

## What This Discussion Practices

Lecture 31 covers macros: a procedure defined with `define-macro` receives **unevaluated code**, returns new code, and the new code is then evaluated. Macros can do what ordinary procedures cannot: control whether and how many times the operands are evaluated, and even define new syntax. The core of this discussion is **Multiple Assignment**: write an `(assign sym1 sym2 expr1 expr2)` macro so that `(assign x y y x)` truly swaps the values of two variables—the key is **when evaluation happens**: the value of `expr2` must be computed before `sym1` is changed, or the swap fails.

## What to Do This Time

The problem of this discussion has been adapted into the 1 practice problem at the bottom of the page, which can be answered directly in the browser:

1. Multiple Assignment: a macro that can swap two values

The problem asks you to pick the correct one out of three candidate implementations from the official problem. The official problem also has an accompanying "Mystery Macro" warm-up (determining what a macro that replaces a symbol does), which our site includes among Lecture 31's practice problems; you may do those two first.

## How to Use It

Discussions were originally pencil-and-paper exercises done in small groups. We recommend working out the idea on paper first, then verifying it in the practice problems. The official problems and reference solutions are linked at the bottom of the page; please look at the solutions only after thinking the problems through seriously.

Two fixed steps for analyzing a macro:

1. **Expansion**: rewrite the macro call into the new code it returns (expand it once on paper).
2. **Evaluation**: the new code is evaluated **in the environment of the macro call**—the order of this step determines whether the macro is correct.
