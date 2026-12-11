# Lecture 31: Macros

> These notes were compiled by 海纳协会 (HINAA) from the official slides "Macros"; they are not a translation of the official notes. The textbook Composing Programs has no section on macros.

## Quasiquote

There are two ways to quote an expression:

- Quote: `'(a b)` yields `(a b)`
- Quasiquote: `` `(a b) `` also yields `(a b)`

The difference is that a comma `,` inside a quasiquoted expression can **unquote** a part, causing that part to be evaluated:

```scheme
(define b 4)
`(a ,(+ b 1))    ; 得到 (a 5)
```

Quasiquote is especially well suited to generating Scheme expressions:

```scheme
(define (make-add-lambda n) `(lambda (d) (+ d ,n)))
(make-add-lambda 2)    ; 得到 (lambda (d) (+ d 2))
```

### Example: Generating a Factorial Expression

Define `fact-expr`: it takes an integer `n` and returns a nested multiplication expression whose value is the factorial of `n`.

```scheme
scm> (fact-expr 5)
(* 5 (* 4 (* 3 (* 2 1))))

(define (fact-expr n)
  (if (<= n 1)
      1
      `(* ,n ,(fact-expr (- n 1)))))
```

The `*` takes no comma because what we want is the symbol `*` itself; `n` and the recursive call take commas because what we want are their values.

## Macros: Transforming Source Code

A **macro** is a transformation applied to a program's source code before it is evaluated. Many languages have macros, but in a Lisp-like language where "programs are lists", macros are the easiest to get right. CS61A's Scheme defines macros with the special form `define-macro`:

```scheme
(define-macro (twice expr)
  (list 'begin expr expr))

scm> (twice (print 2))   ; 相当于 (begin (print 2) (print 2))
2
2
```

The evaluation of a macro call expression:

1. Evaluate the operator, which yields a macro.
2. Call the macro's procedure with the **unevaluated** operand expressions.
3. Evaluate the expression returned by the macro.

If `twice` were written as an ordinary procedure, the operand `(print 2)` would be evaluated once before the call (printing a single 2), and the procedure would receive only the return value of `print`, with no way to run it twice.

Exercise: define the macro `second` so that `(second (+ 5 7))` evaluates to 5 — the macro receives the expression `(+ 5 7)` itself, whose second element is 5, so the macro body is `(car (cdr expr))`.

### Example: Repeated Execution

Define the macro `repeat`: it takes a number `n` and an expression `expr`, evaluates `expr` `n` times, and its result is the value of the last evaluation. For example, `(repeat (+ 2 2) (print 3))` is equivalent to `(begin (print 3) (print 3) (print 3) (print 3))`.

```scheme
; 返回一个包含 n 个 expr 的列表
(define (repeated-expr n expr)
  (if (zero? n) nil (cons expr (repeated-expr (- n 1) expr))))

(define-macro (repeat n expr)
  (cons 'begin (repeated-expr (eval n) expr)))
```

Note that the `n` received by the macro is also the unevaluated expression `(+ 2 2)`, so `eval` is needed to obtain its value.

An alternative is to have the macro generate a recursive helper procedure instead of copying `expr` `n` times:

```scheme
(define (repeated-expr n expr)
  `((define (repeater k)
      (if (= k 1) ,expr (begin ,expr (repeater (- k 1)))))
    (repeater ,n)))
```

## Example: A `for` Macro

Define the macro `for`, which evaluates an expression for every value in a sequence and returns the list of the results:

```scheme
scm> (for x '(2 3 4 5) (* x x))
(4 9 16 25)
```

This is equivalent to `(map (lambda (x) (* x x)) '(2 3 4 5))`, so the macro only needs to generate that `map` expression:

```scheme
(define-macro (for sym vals expr)
  (list 'map (list 'lambda (list sym) expr) vals))

; 用准引用改写
(define-macro (for sym vals expr)
  `(map (lambda (,sym) ,expr) ,vals))
```

One step further: how can `(for x (2 3 4 5) (* x x))` work without the quote mark? Just quote `vals` inside the generated expression: `` `(map (lambda (,sym) ,expr) ',vals) ``.

## Summary

- Quasiquote `` ` `` together with unquote `,` makes it easy to assemble expressions.
- A macro receives unevaluated code, returns new code, and the new code is then evaluated.
- Macros can do what ordinary procedures cannot: control whether operands are evaluated and how many times, and even define new syntax.
