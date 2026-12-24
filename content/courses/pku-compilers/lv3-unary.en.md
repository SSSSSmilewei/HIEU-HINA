> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv3.1. Unary expressions

Since a large number of productions suddenly appear in the grammar specification at the beginning of this chapter, you may feel somewhat overwhelmed. So we might as well break down this newly added content a bit more and first implement the unary expression part.

The grammar specifications added/changed in this section are as follows:

```ebnf
Stmt        ::= "return" Exp ";";

Exp         ::= UnaryExp;
PrimaryExp  ::= "(" Exp ")" | Number;
Number      ::= INT_CONST;
UnaryExp    ::= PrimaryExp | UnaryOp UnaryExp;
UnaryOp     ::= "+" | "-" | "!";
```

You need to make your compiler support the `+`, `-`, and `!` operations, while also supporting parenthesized expressions.

## An example

```c
int main() {
  return +(- -!6);  // 看起来像个颜文字
}
```

## Lexical analysis/parsing

This section adds three new operators: `+`, `-` and `!`. For C/C++ implementations, you can make slight modifications to the Flex part so that it specially handles these operators. But you should still remember that in Lv1, we added a rule that can match any single character. Because the three newly added operators each happen to consist of only one character, this rule can also be used to match these new contents, so it is also fine if you do not modify the Flex part.

In the parsing part, you need to design some new ASTs according to the grammar rules. You may need to review the [relevant part](https://pku-minic.github.io/online-doc/#/lv1-main/parsing-main?id=%E8%AE%BE%E8%AE%A1-ast) in Lv1 about how to design an AST. Then modify your parser so that it supports generating the corresponding AST according to the newly added grammar rules.

Note that some rules containing `|` currently appear in the EBNF, for example:

```ebnf
PrimaryExp  ::= "(" Exp ")" | Number;
UnaryExp    ::= PrimaryExp | UnaryOp UnaryExp;
```

For this situation, when designing the AST, you can adopt many kinds of handling approaches, for example:

* Design an AST for each rule on the right side of `::=`, and construct the corresponding AST when parsing to the corresponding rule.
* Or, design only one AST for the symbol on the left side of `::=`, so that it covers all rules on the right side of `::=`. For example, in Rust, you can use `enum` to express this behavior.

When implementing the parser, you need to use the syntax supported by the parser to implement `|`; for details, please RTFM or STFW yourself.

## Semantic analysis

Nothing needs to be added for now.

## IR Generation

Consult the [Koopa IR specification](https://pku-minic.github.io/online-doc/#/misc-app-ref/koopa), and you will find that Koopa IR does not support unary operations, but only supports the following binary operations:

* **Comparison operations:** `ne` (not equal), `eq` (equal), `gt` (greater than), `lt` (less than), `ge` (greater than or equal to), `le` (less than or equal to). Returns true (non-zero) or false (0) in integer form.
* **Arithmetic operations:** `add` (addition), `sub` (subtraction), `mul` (multiplication), `div` (division), `mod` (modulo operation).
* **Bitwise operations:** `and` (bitwise AND), `or` (bitwise OR), `xor` (bitwise XOR).
* **Shifts:** `shl` (left shift), `shr` (logical right shift), `sar` (arithmetic right shift).

This is because all currently known meaningful unary operations can be represented by binary operations:

* **Negation (taking the negative)**: subtract the operand from 0.
* **Bitwise NOT**: XOR the operand with all 1s (i.e., `-1`).
* **Logical NOT**: compare the operand with 0 for equality.

Therefore, the example code can generate the following Koopa IR:

```koopa
fun @main(): i32 {
%entry:
  %0 = eq 6, 0
  %1 = sub 0, %0
  %2 = sub 0, %1
  ret %2
}
```

You need to note the following:

* The `+` operation does not actually generate any IR.
* In Koopa IR, `%` can be followed by any positive integer, which likewise denotes a temporary symbol.
* Koopa IR is "single assignment", i.e., all symbols can only be assigned once at definition time, so you must ensure that all symbols within a function (including instructions and basic blocks) have distinct names. The following IR program is invalid:

```koopa
fun @main(): i32 {
%entry:
  %0 = eq 6, 0
  // 不能重复定义符号
  %0 = sub 0, %0
  ret %0
}
```

## Target Code Generation

For the Koopa IR generated from the example code:

```koopa
fun @main(): i32 {
%entry:
  %0 = eq 6, 0
  %1 = sub 0, %0
  %2 = sub 0, %1
  ret %2
}
```

we can further generate the following RISC-V assembly:

```
  .text
  .globl main
main:
  # 实现 eq 6, 0 的操作, 并把结果存入 t0
  li    t0, 6
  xor   t0, t0, x0
  seqz  t0, t0
  # 减法
  sub   t1, x0, t0
  # 减法
  sub   t2, x0, t1
  # 设置返回值并返回
  mv    a0, t2
  ret
```

You need to note:

* In textual Koopa IR, you will often see two instructions that appear one after another, for example `%0 = eq 6, 0` and `%1 = sub 0, %0` in the above example. When processing the in-memory form of Koopa IR, you need to note:
  * In C/C++, there are no such structures as `%0 = ...` and `%1 = ...`. The pointers to the previous `eq` instruction and the next `sub` instruction will be stored in order, one after another, in the instruction list of the `%entry` basic block. The `%0` appearing in the `sub` instruction means that, in the in-memory form, it is actually a pointer to the previous `eq` instruction.
  * In Rust, structures such as `%0 = ...` likewise do not exist. Instruction IDs will be stored in order in the basic block's instruction layout, and at the same time, you can access instruction data by ID in `dfg`. The `%0` appearing in the `sub` instruction means that, in the in-memory form, it is actually the ID of the previous `eq` instruction.
* There are many ways to translate the above Koopa IR into RISC-V assembly; it is not hard to find some more concise translation approaches, although they may not be so simple to implement.
* `x0` is a special register; its value is always 0, and any data written to it will be discarded.
* The registers `t0` through `t6`, as well as the registers `a0` through `a7`, can be used to store temporary values.

> **Note:** You may notice that, if you follow the target code generation approach in which the result of one instruction occupies one temporary register, then when an expression is complex enough, all temporary registers will soon be used up. The test cases in this chapter will avoid this situation; at the same time, you can think for yourself: in what way can this problem be alleviated? In Lv4, we will provide a once-and-for-all approach to solve this problem.
