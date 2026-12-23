> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv3.3. Comparison and Logical Expressions

The grammar specifications added/changed in this section are as follows:

```ebnf
Exp         ::= LOrExp;
PrimaryExp  ::= ...;
Number      ::= ...;
UnaryExp    ::= ...;
UnaryOp     ::= ...;
MulExp      ::= ...;
AddExp      ::= ...;
RelExp      ::= AddExp | RelExp ("<" | ">" | "<=" | ">=") AddExp;
EqExp       ::= RelExp | EqExp ("==" | "!=") RelExp;
LAndExp     ::= EqExp | LAndExp "&&" EqExp;
LOrExp      ::= LAndExp | LOrExp "||" LAndExp;
```

## An Example

```c
int main() {
  return 1 <= 2;
}
```

## Lexical Analysis / Parsing

Same as the previous section. Note, however, that this section introduces some two-character operators, such as `<=` in the example. You need to modify the lexer to accommodate this change.

## Semantic Analysis

Nothing to add for now.

## IR Generation

The example code can generate the following Koopa IR:

```koopa
fun @main(): i32 {
%entry:
  %0 = le 1, 2
  ret %0
}
```

!> **Warning:** Koopa IR only supports bitwise AND and OR, but not logical AND and OR; however, you can construct these operations using other operations.
<br><br>
See the description in the next part of this section for details.

## Target Code Generation

The RISC-V assembly for the key parts is as follows:

```
  li    t0, 1
  li    t1, 2
  # 执行小于等于操作
  sgt   t1, t0, t1
  seqz  t1, t1
```

If you consult [RISC-V specification](https://github.com/riscv/riscv-isa-manual/releases/download/Ratified-IMAFDQC/riscv-spec-20191213.pdf) Chapter 24 (Instruction Set Listings, 130 pages), you will find that RISC-V only supports less-than instructions (`slt` etc.). The `sgt` appearing in the above assembly is a pseudo-instruction, that is, this instruction does not actually exist, but is implemented using other instructions.

It is known that the `slt t0, t1, t2` instruction means to determine whether the value of register `t1` is less than the value of `t2`, and write the result (0 or 1) into register `t0`. Think:

* How is `sgt t0, t1, t2` (determining whether the value of `t1` is greater than the value of `t2`) implemented?
* What is the principle of determining less than or equal to in the above assembly?
* How can RISC-V assembly be used to determine greater than or equal to?

You can use [the method mentioned in Lv2](https://pku-minic.github.io/online-doc/#/lv2-code-gen/code-gen?id=%E7%94%9F%E6%88%90%E6%B1%87%E7%BC%96) to see how Clang translates these operations into RISC-V assembly, for example [this example](https://godbolt.org/z/59bxe767c).
