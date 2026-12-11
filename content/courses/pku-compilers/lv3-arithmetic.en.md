> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv3.2. Arithmetic Expressions

The grammar specifications added/changed in this section are as follows:

```ebnf
Exp         ::= AddExp;
PrimaryExp  ::= ...;
Number      ::= ...;
UnaryExp    ::= ...;
UnaryOp     ::= ...;
MulExp      ::= UnaryExp | MulExp ("*" | "/" | "%") UnaryExp;
AddExp      ::= MulExp | AddExp ("+" | "-") MulExp;
```

## An Example

```c
int main() {
  return 1 + 2 * 3;
}
```

## Lexical Analysis / Parsing

The lexical analysis/parsing part is the same as the previous section. You need to handle the newly added operators, design a new AST according to the newly added grammar specifications, or modify the existing AST, and then make your parser support the newly added grammar specifications.

## Semantic Analysis

Nothing to add.

## IR generation

The example code can generate the following Koopa IR:

```koopa
fun @main(): i32 {
%entry:
  %0 = mul 2, 3
  %1 = add 1, %0
  ret %1
}
```

As common sense, the precedence of the `*`/`/`/`%` operators should be higher than that of the `+`/`-` operators, so the code you generate should compute multiplication first and addition afterward. The SysY grammar specification already reflects operator precedence; if you have built the AST correctly, then when you traverse the AST in postorder, the generated code will naturally take the above form.

## Target code generation

The RISC-V assembly for the key part is as follows:

```
  li  t0, 2
  li  t1, 3
  mul t1, t0, t1
  li  t2, 1
  add t2, t1, t2
```
