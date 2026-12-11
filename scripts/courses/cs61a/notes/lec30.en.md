# Lecture 30: Programs as Data

> These notes were compiled by 海纳协会 (HINAA) from the official slides "Programs as Data"; they are not a translation of the official notes. Section 3.5.3 of the textbook Composing Programs, "Data as Programs", discusses the related ideas and is worth reading alongside.

## Review: Lambda Procedures and Frames

In the Scheme project, evaluating a `lambda` expression yields a user-defined procedure. The project represents it with the Python class `LambdaProcedure`, which remembers three things:

```py
class LambdaProcedure:
    def __init__(self, formals, body, env):
        self.formals = formals  # 形参：由符号组成的 Scheme 列表
        self.body = body        # 函数体：由表达式组成的 Scheme 列表
        self.env = env          # 定义它时所在的环境：一个 Frame 实例
```

An environment consists of frames (`Frame` instances); each frame has a parent frame, and provides two methods, `lookup` (look up a name) and `define` (bind a name). Unlike the environment diagrams drawn in lecture, the frames in the project do not store return values.

## Scheme Expressions Are Scheme Lists

A Scheme program is made of expressions, and there are two kinds:

- **Primitive expressions**: `2`, `3.3`, `true`, `+`, `quotient`
- **Combinations**: `(quotient 10 2)`, `(not true)`

Scheme's built-in lists (linked lists) can represent combinations exactly. Therefore, a program can use list operations to construct another program and then evaluate it with `eval`:

```scheme
scm> (list 'quotient 10 2)
(quotient 10 2)
scm> (eval (list 'quotient 10 2))
5
```

In such a language, writing a "program that generates programs" is very direct. This is the most distinctive capability of the Lisp family of languages.

## Example: Flattening Nested Multiplications

Multiplications can nest: `(* 1 2 (* 3 (* 4)) (+ 5 (* 6 (* 7 8))))` evaluates to 8184. Flattening the multiplications nested directly inside a multiplication yields an expression with the same value but a simpler structure:

```scheme
scm> (flatten-nested-* '(* 1 2 (* 3 (* 4)) (+ 5 (* 6 (* 7 8)))))
(* 1 2 3 4 (+ 5 (* 6 7 8)))
scm> (eval (flatten-nested-* '(* 1 2 (* 3 (* 4)) (+ 5 (* 6 (* 7 8))))))
8184
```

The idea:

1. First decide whether an expression is a multiplication call: `(define (is-*-call expr) (and (list? expr) (equal? '* (car expr))))`.
2. Recursively flatten each subexpression of the expression.
3. If the current expression is a multiplication call, turn each of its subexpressions into a list: when a subexpression is itself a multiplication call, take its items with the `*` dropped; otherwise wrap it in a single-element list. Finally, join these lists together with `append`.

Note that the multiplication inside the addition, `(* 6 (* 7 8))`, is also flattened into `(* 6 7 8)`, but it is not merged into the outer multiplication, because an addition sits in between.

## Example: Printing the Evaluation Process

Define `print-evals`: it takes an expression containing only numbers, `+`, `*`, `>`, `if`, and parentheses, and prints each expression evaluated during the evaluation process together with its value, in the order in which their evaluation completes.

```scheme
scm> (define expr '(* 2 (if (> 2 (+ 1 1)) (+ 3 4) (* 5 6))))
scm> (eval expr)
60
scm> (print-evals expr)
* => #[*]
2 => 2
> => #[>]
2 => 2
+ => #[+]
1 => 1
1 => 1
(+ 1 1) => 2
(> 2 (+ 1 1)) => #f
* => #[*]
5 => 5
6 => 6
(* 5 6) => 30
(if (> 2 (+ 1 1)) (+ 3 4) (* 5 6)) => 30
(* 2 (if (> 2 (+ 1 1)) (+ 3 4) (* 5 6))) => 60
```

The key point is that `if` is a special form: the predicate is evaluated first, and then **only** the chosen branch is, so `(+ 3 4)` is never evaluated and never printed. To implement it:

- If the expression is a list and is an `if` expression: first call `print-evals` on the predicate, then, based on the predicate's value, call `print-evals` on the chosen branch only.
- If the expression is a list but not an `if`: call `print-evals` on each of its subexpressions (the operator and the operands).
- Finally, print the expression itself and its value: `(print expr '=> (eval expr))`.

## Summary

- A Scheme program is itself Scheme data (lists): it can be constructed with `list`, `cons`, and quote, and evaluated with `eval`.
- When writing a program that processes programs, reason by cases on the kind of expression, and pay special attention to the evaluation rules of the special forms.
- The quasiquote and macros of the next lecture make "generating programs" much easier to write.
