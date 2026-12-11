# Lecture 6: Function Abstraction

> These notes were compiled by 海纳协会 (HINAA) from the official slides "Functional Abstraction"; they are not a translation of the official notes. The textbook Composing Programs has no section corresponding to this lecture; the related material can be found in Section 1.3.6, "Functions as Abstractions", and Section 1.4, "Designing Functions".

## A Function Is an Abstraction

A function has inputs and outputs:

- It may have no input, for example a function that only prints a greeting.
- It may also have no output. A function with no return value must be doing something else, such as printing on the screen or moving a robot. These "effects other than the return value" are called **side effects**.

The contract that describes what a function does is called the function's **specification** (spec for short).

## What Goes Into a Specification

A specification usually includes:

| Item | Description | Example with `double` |
|---|---|---|
| Name | What the function is called | `double` |
| Input | What parameters there are, their types, and any requirements | `n`, a number |
| Output | What is returned; write "none" if there is no return value | Twice the input |
| Side effects | Whether it prints, mutates data, and so on | None |
| Example calls | A few concrete calls and their results | `double(10)` returns `20` |

In Python, the specification is usually written in the function's **docstring**, with the example calls written as doctests:

```py
def double(n):
    """Return twice n.

    >>> double(10)
    20
    """
```

## What Does **Not** Go Into a Specification

A specification does not say "how". This is exactly the beauty of function abstraction: it stipulates only what the function must accomplish, not how it is done.

For `double(n)`, the following implementations all satisfy the same specification:

- `return n * 2`
- `return n + n`
- When `n` is a positive integer, starting from 0 and adding 1 `n` times

This gives the writer of the function great freedom: as long as the specification is satisfied, the algorithm is one's own choice and can later be replaced by a faster one, without changing a single line of the code that calls the function. Conversely, the user of a function only needs to read the specification, not the function body.

## In-Class Example: A Game of Subtracting from 10 to 0

The lecture used a small game to demonstrate how to break a problem into functions:

- Two players alternate turns; each move subtracts 1 or 2 from the current total.
- The total starts at 10, and the game ends when it reaches 0.
- The player who moves last wins (in other words, if it is your turn and there is no move left, you lose).

To write this game, first write a specification for each part, then implement them separately:

- A **strategy** is a function: it takes the current total and returns whether this move subtracts 1 or 2.
- One function makes two strategies play against each other: it takes two strategies, calls them in turn, and returns the winner.
- Different strategies can be swapped for one another and compared with one another, as long as they follow the same specification.

This game has a simple winning strategy: always leave the opponent facing a multiple of 3. Since 10 is not a multiple of 3, the first player can always win by subtracting 1 on the first move and then keeping the remaining total a multiple of 3.

Project 1, Hog, is organized around exactly the same idea: each strategy is a function, and the game's main loop depends only on the strategies' specification, without caring how a strategy makes its decisions internally.

## Summary

- Specification = name, input, output, side effects, example calls.
- A specification states "what", not "how".
- Write the specification and the example calls first, then the function body; once written, use the doctests to check that the implementation meets the specification.
