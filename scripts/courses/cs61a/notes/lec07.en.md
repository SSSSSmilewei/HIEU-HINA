# Lecture 7: Function Examples

> This page was compiled by 海纳协会 (HINAA) for official Lecture 7, "Function Examples". This lecture is mainly a set of worked examples; the corresponding textbook section is 1.6.9 (function decorators), and the official slides are only an outline, so the points and examples below were compiled from the slides and the in-class demo code.

This lecture strings the functions, control, and higher-order functions from the first three weeks together through a set of small examples, with this goal: given a piece of small code, be able to state its value clearly without running it. These "miscellaneous" topics are scattered across Sections 1.5 and 1.6 of the textbook, but they appear often on exams.

## Conditional Expressions

Besides the `if` statement, Python also has a conditional form written inside an expression:

```py
then_exp if test_exp else else_exp
```

First `test_exp` is evaluated: if it is true, the value of the whole expression is `then_exp`; otherwise it is `else_exp`. The division of labor with the `if` statement: use a conditional expression to **choose a value**, and an `if` statement to **choose which actions to perform**.

## Truthiness: What Counts as "True"

The built-in function `bool(x)` converts any value into `True` or `False`. These rules are enough to remember:

- The number `0`, `0.0`, the empty string `''`, the empty list `[]`, and `None` all count as false; essentially everything else counts as true.
- `and` / `or` return **one of the operands itself**, not necessarily `True` / `False` (short-circuit evaluation was covered in Lecture 3). The value of `(3 and 4) - 5` is `-1`: the value of `3 and 4` is `4`.
- `print(...)` returns `None`, so `bool(print('fool'))` first displays `fool` and then yields `False`.

## Multiple Return Values and Default Arguments

- `return a, b` actually returns a tuple — "multiple return values" is just sequence unpacking. `x, y = f()` unpacks the tuple and binds it to two names.
- In `def f(x, n=3): ...`, the `n=3` is a default argument: calling `f(5)` gives `n` the value 3, and calling `f(5, 10)` gives `n` the value 10. In the specifications of Lecture 6, the "Input" row should state which parameters have default values.
- A one-line function body can be written directly after `return`: `def square(x): return x * x`.

## compose: Chaining Two Functions Together

The most classic small example of a higher-order function wraps "first do `g`, then do `f`" into a new function:

```py
def compose1(f, g):
    def h(x):
        return f(g(x))
    return h
```

Calling `compose1(square, increment)` yields an `h` that returns `square(increment(x))` for any `x`. In the environment diagram, the parent frame of `h` is the frame of `compose1`, so `f` and `g` remain available the whole time — this is a closure (textbook Section 1.6.3).

## The Connection to Decorators

The textbook reading for this lecture is Section 1.6.9 (function decorators): the `@trace` notation is just syntactic sugar for `triple = trace(triple)`, and `trace` itself is a higher-order function of the same kind as `compose1`. Do the decorator problem in this lecture's practice problems first, then read Section 1.6.9.

## Summary

- A conditional expression chooses a value, an `if` statement chooses actions; test truthiness with `bool`, and remember that short-circuiting returns an operand itself.
- Multiple return values are tuple unpacking; default arguments go into the signature.
- `compose1` is the smallest complete example of a "function that returns a function" and a stepping stone toward understanding decorators.
