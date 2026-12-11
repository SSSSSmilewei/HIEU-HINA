# Discussion 9: Scheme, Scheme Lists

> This page is written by the HINAA (海纳协会) to explain how to complete this discussion on our site. The problems are adapted from the official materials; see the links at the bottom of the page for the official original. This translation is unofficial, provided for non-commercial study use within our school only, and all rights belong to the original authors.

## What This Discussion Practices

Lectures 26–29 move into Scheme: the evaluation rules for prefix expressions and special forms, building and accessing "pairs" with `cons` / `car` / `cdr`, and quoted lists. This discussion ties them together into one comprehensive exercise: **Perfect Fit**—determining whether a given total can be made up of `n` distinct perfect squares, testing how you design a recursive process and enumerate the cases without overlap or omission.

## What to Do This Time

The problems of this discussion have been adapted into the 3 practice problems at the bottom of the page, which can be answered directly in the browser:

1. Perfect Fit: whether n squares can make up the total
2. Perfect Fit: evaluating `(fit 9 3)`
3. Perfect Fit: completing the helper procedure f

All three share the same official problem: problem 1 asks for the conclusion, problem 2 asks for one specific value, and problem 3 asks you to fill in the blanks in the recursion. Scheme's "What would the interpreter display" questions work as usual: write lists as `(1 2 3)` and write `#t`, `#f` for true and false.

## How to Use It

Discussions were originally pencil-and-paper exercises done in small groups. We recommend working out the idea on paper first, then verifying it with code in the practice problems. The official problems and reference solutions are linked at the bottom of the page; please look at the solutions only after thinking the problems through seriously.

When stuck, think in this order:

1. What are the **base cases** of the recursion? (When the remaining total, the required count, or the candidate squares each run out.)
2. The **two choices** of the recursion: do we use the current candidate `k*k`? If we do, the total decreases by `k*k` and the count by 1; in both cases the "next candidate" starts from `k + 1`, which keeps the squares distinct.
