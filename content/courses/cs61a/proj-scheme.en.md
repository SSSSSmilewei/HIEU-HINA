# Project 4: A Scheme Interpreter

> This page is rewritten by the HINAA (海纳协会) based on the official project description and is not a translation of the original; when working on the project, please treat the official original as authoritative (see the links at the bottom of the page).

## Introduction

The course's capstone project: write an interpreter for the Scheme language in Python. The starter code already provides the part that reads and parses Scheme expressions; what you will implement is **evaluation**: environments and frames, calls to built-in procedures, special forms, and user-defined procedures. At the end, you will run several Scheme programs with your own interpreter.

Reading Section 3.5 of the textbook and Lecture 29 will help you understand the overall structure of the interpreter.

## What You Will Write

**Phase 1: The Evaluator** (`scheme_classes.py`, `scheme_eval_apply.py`, `scheme_forms.py`)

| Problem | Description |
|---|---|
| 1 | `define` and `lookup` of the `Frame` class: bind a name in a frame and look up a name through its parent frames. |
| 2 | The case of `scheme_apply` that calls a built-in procedure. |
| 3 | The case of `scheme_eval` that evaluates a call expression: evaluate the operator and the operands, then apply. |
| 4 | The special form `define`: assign a value to a name, or define a procedure. |
| 5 | The special form `quote`. |

**Phase 2: Procedures**

| Problem | Description |
|---|---|
| 6 | `eval_all`: evaluate a sequence of expressions one by one and return the value of the last one (needed by `begin` and by procedure bodies). |
| 7 | The special form `lambda`. |
| 8 | `Frame.make_child_frame`: create a new child frame for a procedure call and bind the formal parameters. |
| 9 | The case of `scheme_apply` that calls a user-defined procedure. |
| 10 | The shorthand form of `define` for defining procedures. |

**Phase 3: Mu and Logical Forms**

| Problem | Description |
|---|---|
| 11 | `mu` procedures: dynamic scope—the parent frame is the frame that **calls** the procedure, not the frame where it was defined. |
| 12 | The special forms `and` and `or` (short-circuit evaluation). |
| 13 | The special form `cond`. |

**Phase 4: Writing Programs in Scheme** (`questions.scm`)

| Problem | Description |
|---|---|
| 14 | `enumerate`: pair each element of a list with its index. |
| 15 | Dictionary lists: implement lookup and update using lists made of "key value" pairs. |
| 16 | One Scheme problem from the Schémémon mini-game. |

There are also optional extra-credit challenge problems.

## How to Work on It

1. Download the starter code and unzip it. After finishing each problem, run `python3 ok -q problem_number --local`.
2. Run `python3 scheme.py` to start your own Scheme interpreter and experiment with it interactively.
3. Knowledge used: Scheme (Lectures 26–27), the calculator and interpreters (Lectures 28–29), the linked list `Pair`. We recommend finishing Lab 9 first.
