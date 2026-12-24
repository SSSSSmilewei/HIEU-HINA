> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv6.1. Handling `if/else`

The grammar specifications added/changed in this section are as follows:

```ebnf
Stmt ::= ...
       | ...
       | ...
       | "if" "(" Exp ")" Stmt ["else" Stmt]
       | ...;
```

## An example

```c
int main() {
  int a = 2;
  if (a) {
    a = a + 1;
  } else a = 0;  // 在实际写 C/C++ 程序的时候别这样, 建议 if 的分支全部带大括号
  return a;
}
```

## Lexical/Syntax Analysis

This section adds the keywords `if` and `else`. You need to modify your lexer to support them. At the same time, you need to design an AST for `if/else` statements and update your parser implementation.

If you have completely followed the previous content of this document, for example, chosen C/C++ + Flex/Bison or Rust + lalrpop to implement your compiler, then when you add the syntax of `if/else` to your parser, you should encounter some problems caused by grammar ambiguity. For example, Bison will prompt you that a shift/reduce conflict has occurred, and lalrpop will detect an ambiguous grammar and refuse to generate a parser.

The reason this problem arises is that, in SysY (C language), the `else` part of the `if/else` statement is optional. Once a combination of several `if` and one `else` appears, under the premise of conforming to the EBNF grammar definition, we can find more than one grammatical derivation (or reduction) method. For example, for the following SysY program:

```c
if (a) if (b) x; else y;
```

We can derive it as follows:

```
Stmt
-> "if" "(" Exp ")" Stmt
-> "if" "(" "a" ")" "if" "(" Exp ")" Stmt "else" Stmt
-> "if" "(" "a" ")" "if" "(" "b" ")" "x" ";" "else" "y" ";"
```

Or as follows:

```
Stmt
-> "if" "(" Exp ")" Stmt "else" Stmt
-> "if" "(" "a" ")" "if" "(" Exp ")" Stmt "else" "y" ";"
-> "if" "(" "a" ")" "if" "(" "b" ")" "x" ";" "else" "y" ";"
```

Although both can reach the same destination, the routes we take are different.

This can cause some problems. For example, the parser you generate using Bison or lalrpop will try to reduce to the nonterminals in the EBNF based on the tokens returned by the lexer. You can understand reduction as the inverse process of derivation, so for the above SysY program, the parser can also perform syntax reduction in two completely different ways. That is, in this process, you may obtain two completely different ASTs—this leads to “ambiguity,” and you certainly do not want to see this happen.

The above problem about parsing `if/else` can be said to be quite classic; it even has a separate name: the dangling `else` problem ([dangling else problem](https://en.wikipedia.org/wiki/Dangling_else)). To avoid such a problem, SysY's semantics stipulate that `else` must match the nearest `if`.

But you might say: this problem even makes the parser unable to "work normally"; the compiler cannot reach the semantic analysis stage at all and fails directly at the parsing stage, so how can we deal with it? Actually, this problem can be solved directly at the grammar level; you only need to slightly modify the grammar of `if/else` (Tip: split it), and you can completely avoid this problem.

> **Note:** In later Lv. stages, you may encounter more similar parsing conflict problems; at this point, **you need to think about how to solve them yourself**.

## Semantic Analysis

No new content is needed. Just remember to perform semantic analysis on each part of `if/else` (the condition and each branch).

## IR Generation

Starting from this chapter, the structure of the programs you generate is no longer linear, but has branches. As [we mentioned in Lv1](https://pku-minic.github.io/online-doc/#/lv1-main/ir-gen?id=koopa-ir-%E5%9F%BA%E7%A1%80), the structure of a Koopa IR program can be divided hierarchically into programs, functions, basic blocks, and instructions. And you can use basic blocks and control transfer instructions to express branch semantics in Koopa IR.

In Koopa IR, there are two kinds of control transfer instructions:

1. **`br <cond>, <target1>, <target2>` instruction:** performs a conditional branch, where `<cond>` is an integer and the two targets are basic blocks. If `<cond>` is non-zero, jump to the beginning of basic block `<target1>` for execution; otherwise, jump to `<target2>`.
2. **`jump <target>` instruction:** performs an unconditional jump, where `<target>` is a basic block. Directly jump to the beginning of basic block `<target>` for execution.

In previous Koopa IR programs, there was only one entry basic block `%entry`. Now, you can mark the targets of control-flow transfers by splitting out new basic blocks.

The Koopa IR generated by the example program is:

```koopa
fun @main(): i32 {
%entry:
  @a = alloc i32
  store 2, @a
  // if 的条件判断部分
  %0 = load @a
  br %0, %then, %else

// if 语句的 if 分支
%then:
  %1 = load @a
  %2 = add %1, 1
  store %2, @a
  jump %end

// if 语句的 else 分支
%else:
  store 0, @a
  jump %end

// if 语句之后的内容, if/else 分支的交汇处
%end:
  %3 = load @a
  ret %3
}
```

Note that the end of a basic block must be one of the `br`, `jump`, or `ret` instructions (and these instructions can only appear at the end of a basic block). That is, even if two basic blocks are adjacent, such as basic block `%else` and basic block `%end` in the above program, if you want to express the semantics of executing the latter after the former, you must also add a `jump` instruction targeting the latter at the end of the former basic block. This differs from the concept of labels in assembly language.

> **Note:** In the above textual Koopa IR program, the four basic blocks all appear to be adjacent, but after actually converting to the in-memory form, these basic blocks do not have any so-called “adjacent” relationship. Through control transfer instructions, they establish a graph-like topological relationship, that is, these basic blocks form a control-flow graph ([control-flow graph](https://en.wikipedia.org/wiki/Control-flow_graph)).
<br><br>
Most of the time, the compiler is dealing with graph structures such as control-flow graphs, but once target code is generated, the compiler has to flatten the graph structure into a linear structure—because in the process of the processor loading a program from memory and executing it, the concept of a “graph” does not exist at all. This compression process inevitably loses a lot of information, and this is also the gap that exists between compiler optimization and architecture.

## Target Code Generation

RISC-V also has several instructions/pseudo-instructions that can represent branches and jumps; you can use two of them to translate the `br` and `jump` instructions in Koopa IR:

1. **`bnez <reg>, <target>`:** Determine the value of `<reg>`. If it is not 0, jump to the target; otherwise, continue executing the next instruction.
2. **`j <target>`:** Unconditionally jump to `<target>`.

Meanwhile, in RISC-V assembly, you can use the form `<label>:` to define a label, marking the target of a control transfer instruction.

The RISC-V assembly generated by the example program is:

```
  .text
  .globl main
main:
  addi sp, sp, -32
  li t0, 2
  sw t0, 0(sp)
  lw t0, 0(sp)
  sw t0, 4(sp)

  # if 的条件判断部分
  lw t0, 4(sp)
  bnez t0, then
  j else

  # if 语句的 if 分支
then:
  lw t0, 0(sp)
  sw t0, 8(sp)
  lw t0, 8(sp)
  li t1, 1
  add t0, t0, t1
  sw t0, 12(sp)
  lw t0, 12(sp)
  sw t0, 0(sp)
  j end

  # if 语句的 else 分支
else:
  li t0, 0
  sw t0, 0(sp)
  j end

  # if 语句之后的内容, if/else 分支的交汇处
end:
  lw t0, 0(sp)
  sw t0, 16(sp)
  lw a0, 16(sp)
  addi sp, sp, 32
  ret
```
