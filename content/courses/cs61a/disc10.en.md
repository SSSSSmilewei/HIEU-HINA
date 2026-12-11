# Discussion 10: Interpreters

> This page is written by the HINAA (海纳协会) to explain how to complete this discussion on our site. The problems are adapted from the official materials; see the links at the bottom of the page for the official original. This translation is unofficial, provided for non-commercial study use within our school only, and all rights belong to the original authors.

## What This Discussion Practices

Lectures 28–29 cover the two big parts of an interpreter: splitting text into tokens and assembling the tokens into an expression tree, then evaluating the tree. In a Scheme interpreter written in Python, Scheme expressions are nested `Pair` instances (Lab 9's `Link` follows the same idea). The topic of this discussion is **Representing Expressions**: given a Scheme expression, describe exactly what its internal representation in the interpreter looks like—how many `Pair`s there are and how `car` / `cdr` reach the operator and the operands.

## What to Do This Time

The problem of this discussion has been adapted into the 1 practice problem at the bottom of the page, which can be answered directly in the browser:

1. Representing Expressions: counting the Pair instances

The corresponding official problem also comes with an accompanying "oral discussion" part (it presents an implementation of `scheme_read` and discusses how it handles parentheses), which our site cannot grade; please work through it yourself against the official original.

## How to Use It

Discussions were originally pencil-and-paper exercises done in small groups. We recommend working out the idea on paper first, then verifying it in the practice problems. The official problems and reference solutions are linked at the bottom of the page; please look at the solutions only after thinking the problems through seriously.

Two things to keep in mind while solving:

- Each `Pair` holds exactly two things: `first` and `rest`. A three-element list `(a b c)` takes 3 `Pair`s chained together, and nested lists are counted separately.
- Quoted expressions are **not evaluated**: `(quote (+ 1 2))` simply takes out the list `(+ 1 2)` itself.
