> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv6.2. Short-Circuit Evaluation

This section has no changes to the grammar specification.

## An Example

```c
int main() {
  int a = 0, b = 1;
  if (a || b) {
    a = a + b;
  }
  return a;
}
```

## Lexical Analysis / Parsing

Because the grammar specification is unchanged, there is nothing to modify in this part.

## Semantic Analysis

Same as above; there is nothing to modify for now.

## IR Generation

The logical operators in SysY programs, namely `||` and `&&`, follow short-circuit evaluation semantics when evaluated. Short-circuit evaluation means that when evaluating a logical expression, the left-hand side (LHS) of the expression is evaluated first; if the result of the left-hand side of the expression is already sufficient to determine the evaluation result of the entire expression, the right-hand side (RHS) of the expression is no longer evaluated.

For example, for an `||` expression, if the value of the LHS is 1, then by the nature of the OR operation, no matter what value the RHS evaluates to, the evaluation result of the entire expression must be 1, so the RHS is no longer evaluated at this point. The same applies to `&&` expressions.

The idea behind a compiler's implementation of short-circuit evaluation is actually no different from the above idea. For example, short-circuit evaluating `lhs || rhs` essentially performs this operation:

```c
int result = 1;
if (lhs == 0) {
  result = rhs != 0;
}
// 表达式的结果即是 result
```

Your compiler can follow the above idea and, when generating IR, translate logical expressions into several branches, jumps, and assignments.

Of course, at present there is no difference between performing short-circuit evaluation and non-short-circuit evaluation on logical expressions. To demonstrate this difference, the RHS must be an expression with a side effect ([side effect](https://en.wikipedia.org/wiki/Side_effect_(computer_science))). In SysY, only expressions containing function calls can possibly produce side effects, such as calling a function that may modify global variables, or a function that may perform I/O operations, etc. However, for your compiler to successfully pass the subsequent tests, you must implement this feature correctly.

What is the use of short-circuit evaluating logical expressions? First, it can eliminate many unnecessary computations. For example, if the RHS of an expression performs a very time-consuming computation, and the programming language supports short-circuit evaluation, then when evaluating the LHS is enough to determine the result of the logical expression, the computer does not need to bother computing the RHS again. In addition, by taking advantage of the properties of short-circuit evaluation, you can simplify the way certain programs are written; for example, in C/C++ you can write:

```cpp
void *ptr = ...;
if (ptr != nullptr && check(ptr)) {
  // 执行一些操作
  // ...
}
```

The compiler will ensure that when function `check` is called, pointer `ptr` is always non-null; in this case, function `check` can safely dereference the pointer without worrying about a segmentation fault.

## Target Code Generation

This section does not use any new Koopa IR instructions, nor does it involve new concepts in Koopa IR, so there is nothing that needs to be changed in this part.
