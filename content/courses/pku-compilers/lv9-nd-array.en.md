> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv9.2. Multi-dimensional arrays

The grammar specifications added/changed in this section are as follows:

```ebnf
ConstDef      ::= IDENT {"[" ConstExp "]"} "=" ConstInitVal;
ConstInitVal  ::= ConstExp | "{" [ConstInitVal {"," ConstInitVal}] "}";
VarDef        ::= IDENT {"[" ConstExp "]"}
                | IDENT {"[" ConstExp "]"} "=" InitVal;
InitVal       ::= Exp | "{" [InitVal {"," InitVal}] "}";

LVal          ::= IDENT {"[" Exp "]"};
```

## An example

```c
int main() {
  int arr[2][3] = {1, 2};
  return arr[0][2];
}
```

## Lexical analysis / parsing

For the grammar rules that change in this section, simply design a new AST and update your parser implementation.

## Semantic analysis

The relevant notes from the previous section can be extended to this section; the only thing to note is that **initializer lists for multi-dimensional arrays are more complex.** For example, in the sample program, the array `int[2][3]` uses an initializer list of the form `{1, 2}`. We can write it out more completely:

```c
int arr[2][3] = {{1, 2, 0}, {0, 0, 0}};
```

It seems easy to understand: flatten this 2 by 3 array, the first two elements have already been given, and the subsequent elements can just be filled with 0, right? However, the actual situation is even more complex than you might imagine, for example the following initializer list:

```c
int arr[2][3][4] = {1, 2, 3, 4, {5}, {6}, {7, 8}};
```

This one is not so easy to understand. If you encounter such difficult-to-understand examples, you can use the website we mentioned earlier—[Compiler Explorer](https://godbolt.org/)—to directly view the assembly corresponding to the C code. For example, in the above example, if we treat `arr` as a global array, then the corresponding assembly is:

```
arr:
  .word   1
  .word   2
  .word   3
  .word   4
  .word   5
  .word   0
  .word   0
  .word   0
  .word   6
  .word   0
  .word   0
  .word   0
  .word   7
  .word   8
  .word   0
  .word   0
  .zero   16
  .zero   16
```

We have previously introduced the meanings of `.word` and `.zero`, so it is not difficult for you to restore the above assembly code back to an initializer list:

```c
int arr[2][3][4] = {
  {{1, 2, 3, 4}, {5, 0, 0, 0}, {6, 0, 0, 0}},
  {{7, 8, 0, 0}, {0, 0, 0, 0}, {0, 0, 0, 0}}
};
```

Therefore, we recommend that before processing SysY initializer lists, you should first convert the initializer list into a form already filled with 0s; this will greatly reduce the difficulty of handling it. This is because the program input by the user may not necessarily contain a valid initializer list, for example:

```c
int arr[2][2][2] = {{}, 1, {}};
```

Therefore, this step should be placed in the semantic analysis phase, so that you can report semantic errors while converting. However, considering that the test inputs are guaranteed to be valid and some students will not implement semantic analysis, it is also acceptable to place this step in the IR generation phase.

Reading this, I think the question you care most about should be: how exactly should you understand SysY's initialization lists, and then convert them into a zero-filled form? Actually, when handling initialization lists in SysY (or the C language), you can follow these principles:

1. Record the total lengths $len_1, len_2, \cdots, len_n$ of each dimension of the $n$-dimensional array to be processed. For example, the lengths of the dimensions of `int[2][3][4]` are 2, 3, and 4, respectively.

Given that the documentation writer's ability to summarize is a bit lacking, you can write a few more initialization lists on [Compiler Explorer](https://godbolt.org/) to further appreciate the meaning of the above content.

!> **Warning:** When you inspect array initialization in Compiler Explorer, if you notice that the compiler (e.g., GCC) reports a related warning about the initializer list you wrote, then you can consider this initializer list to be invalid. You can turn all warnings into compilation errors by adding `-Werror` to the compilation options (the text box in the right panel of the website).
<br><br>
For example, for the code `int arr[2][3][4] = {1, 2, {3}};`, GCC will report the warning “braces around scalar initializer” at `{3}`. That is, GCC considers `{3}` to actually represent the scalar (scalar) `3`, rather than the aggregate type (aggregate) `{3}`.
<br><br>
In SysY, your compiler does not need to be smart enough to correct user errors like this. When encountering the above `{3}`, your compiler only needs to consider that a new initializer list appears here, and then report an error according to the rules.

## IR Generation

Similar to the previous section, this will not be repeated here.

## Target Code Generation

This section does not use any new Koopa IR instructions and does not involve any new concepts in Koopa IR, so there is nothing to modify in this part.
