> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv1.4. IR Generation

In the previous section, our compiler could already parse simple SysY programs containing only `main` functions into an AST—this is good, and there is no harm in it, because we can do many things on this basis, for example: generate IR.

Once IR generation is complete, your compiler has already taken initial shape. Because some infrastructure exists, such as LLVM IR, many modern compilers only go as far as IR generation and then leave the subsequent work to this infrastructure. For the compiler practice, after completing the IR generation part, you can run online judging and then get the first bucket of points (?) for the practice part of the compiler principles course.

This section will describe how to turn the AST you designed into the IR used in the compiler practice: Koopa IR.

## Semantic Analysis

Before generating IR, you may remember that we discussed the structure of a compiler in the [first section](https://pku-minic.github.io/online-doc/#/lv1-main/structure) of this chapter:

* The compiler first performs lexical/syntax analysis on the source code and generates an AST.
* Then it performs semantic analysis on the AST, builds a symbol table, performs type checking, reports semantic errors, and so on.
* Next, it traverses the AST after semantic analysis and generates IR.

We will give the syntax specification and semantic specification of the content covered in each chapter at the [beginning](https://pku-minic.github.io/online-doc/#/lv1-main/) of the chapter. A fully functional compiler should be able to check whether the input program conforms to the semantic specification and report an error when a semantic error occurs.

However, in the course practice, all test cases are SysY programs that conform to the syntax/semantic specifications. **We do not require the compiler you write to have the ability to handle syntax/semantic errors, nor will we test such content.** But we hope that students with extra capacity can check these issues in their own compilers and handle them appropriately, for example, like `clang` or `rustc`, provide error messages accurate to the line and column, or even have advanced features such as ignoring errors and continuing scanning, and giving suggestions for correcting errors.

For example, in this chapter, you can check whether the name of the function you scanned is `main` before generating IR or while generating IR. If not, output an error message to `stderr` and exit, while returning a non-zero exit code.

## Koopa IR Basics

> **Note:** We recommend that you read the [Lv0.2. Koopa IR Introduction](https://pku-minic.github.io/online-doc/#/lv0-env-config/koopa) section before completing the content of this section.

In Koopa IR, the largest unit is `Program`, which represents a Koopa IR program. `Program` consists of several global variables (`Value`) and functions (`Function`). `Function` in turn consists of several basic blocks (`BasicBlock`); a basic block contains a series of instructions, and instructions are also `Value`. Therefore, the structure of a Koopa IR program is as follows:

* `Program`
  * Global variable list:
    * `Value` 1.
    * `Value` 2.
    * ...
  * Function list:
    * `Function` 1.
      * Basic block list:
        * `BasicBlock` 1.
          * Instruction list:
            * `Value` 1.
            * `Value` 2.
            * ...
        * `BasicBlock` 2.
        * ...
    * `Function` 2.
    * ...

You may all understand the concepts of “global variable”, “function”, and “instruction” mentioned above, and these concepts in Koopa IR are consistent with similar concepts in programming languages. Then, what is a “basic block”?

A basic block ([basic block](https://en.wikipedia.org/wiki/Basic_block)) is a very common concept in the field of compilation. It refers to a collection of instructions, and a basic block satisfies:

* **Only one entry point:** If an instruction in any basic block is to perform a jump, it can only jump to the beginning of a basic block, and cannot jump into the middle.
* **Only one exit point:** In a basic block, only the last instruction can transfer control flow, that is, jump to another basic block, or return from the function (execute the `return` operation).

The existence of basic blocks can simplify many analyses that need to be performed during compilation, so Koopa IR requires that instructions in a function must be classified by basic block in advance. At the same time, Koopa IR stipulates that the first basic block of a function is the function's entry basic block, that is, when the function is executed, the instructions in the first basic block are executed first.

At this stage, we can temporarily ignore global variables, and we can also temporarily assume that the function list of `Program` contains only one `Function`, and the basic block list of `Function` contains only one `BasicBlock` (that is, the entry basic block).

Next, there must be instructions in a basic block, that is, `Value`. Koopa IR mainly has the following types of `Value` (see [the documentation of `ValueKind`](https://docs.rs/koopa/latest/koopa/ir/entities/enum.ValueKind.html) for details):

* **Various constants:** integer constants (`Integer`), zero initializers (`ZeroInit`), etc.
* **Parameter references:** function parameter references (`FuncArgRef`), etc., used to refer to the passed-in parameters.
* **Memory allocation:** global memory allocation (`GlobalAlloc`, all global variables are this kind of thing) and local memory allocation (`Alloc`).
* **Memory access instructions:** load (`Load`) and store (`Store`).
* **Pointer arithmetic:** `GetPtr` and `GetElemPtr`.
* **Binary operations:** `Binary`, for example, operations such as addition, subtraction, multiplication, division, modulo/comparison all belong to this category.
* **Control transfer:** conditional branch (`Branch`) and unconditional jump (`Jump`).
* **Function-related:** function call (`Call`) and function return (`Return`).

It looks like there are many, many of them, but in fact, in this chapter we will only use the function return instruction and integer constants, namely `Return` and `Integer`.

So, the current goal is very clear:

1. We should generate a Koopa IR program.
2. The program contains a function named `main`.
3. The function contains an entry basic block.
4. The basic block contains a return instruction.
5. The return value of the return instruction is the value following the `return` statement in SysY, that is, an integer constant.

This program looks like this when written out:

```koopa
fun @main(): i32 {  // main 函数的定义
%entry:             // 入口基本块
  ret 0             // return 0
}
```

Pretty simple, right? Of course, you may still have some questions:

* **Why does this function appear to be called `@main` instead of `main`?** This is a rule in Koopa IR: the names of `Function`, `BasicBlock`, and `Value` must start with `@` or `%`. The former indicates that this is a “named symbol”, and the latter indicates that this is a “temporary symbol”.
  * There is actually no difference between the two, but we usually use the former to represent symbols that appear in SysY, and the latter to represent symbols generated by your compiler when generating IR. Because `main` is defined in SysY, this function is called `@main`. For details on symbol names, see [Koopa IR specification](https://pku-minic.github.io/online-doc/#/misc-app-ref/koopa?id=%E7%AC%A6%E5%8F%B7%E5%90%8D%E7%A7%B0).
* **What is `i32`?** Koopa IR is a strongly typed IR, which means that things such as function parameters, return values, and all instructions are typed.
  * `i32` refers to a 32-bit signed integer (**32**-bit signed **i**nteger), corresponding to `int` in SysY. For quite a long period in the early stage of the compiler practice, you will only see this one type.
  * The Koopa IR parser can perform type inference, so we can omit some type annotations. For example, you see `ret 0` appear at the end of the program; this `0` is also typed. But the parser knows that `0` is just an integer, and its type is `i32`, so we do not need to write `ret i32 0`. This seems useless at present, but later it can help us simplify many complex descriptions.
* **What is `%entry`?** As explained earlier, `%entry` is the name of this basic block. Because the basic block is defined by your compiler, it starts with `%`.
  * Koopa IR does not constrain the definition of names; this basic block can be called whatever you want. If you are too lazy to name it, you can set up a counter and define the names of basic blocks and `Value` as `%0`, `%1`, ... and so on. However, giving them somewhat meaningful names will make it easier for you to debug the IR output by the compiler.

## Generating Koopa IR

Generating Koopa IR is very simple: we have already introduced how to output your AST earlier, for example, implement a `Dump` method for all ASTs and then call the `Dump` method. Outputting Koopa IR in string form is similar, so we will not elaborate further here.

You may notice that we just mentioned “Koopa IR in string form”. Does Koopa IR have other forms besides the string form?

Hello, yes, it does. Koopa IR currently has two forms:

1. **Text form:** It is the string form you saw earlier, convenient for humans to read.
2. **In-memory form:** That is, the form of a data structure; you can understand it as another kind of "AST", convenient for programs to process.

The textual IR output by your compiler will eventually be read by related tools of Koopa IR (such as `koopac`), turned into in-memory IR, and then further processed. The Koopa IR framework also provides interfaces for converting between the two forms of IR.

So, considering the above, you have the following approaches to generating IR:

* Traverse the AST and output textual IR. This is the simplest and works for compilers implemented in any language.
* Call the interfaces provided by the Koopa IR framework. Students using Rust can try this; see the Koopa IR framework's [crates.io](https://crates.io/crates/koopa) and [documentation](https://docs.rs/koopa) for details.
* Define data structures representing Koopa IR (such as instructions/basic blocks/functions, etc.) just as you define an AST, then traverse the AST to output this structure, and then traverse this structure to output a string.
* For those using C/C++, based on the previous item, you can consider converting this structure into a raw program, and then use the relevant interfaces in `libkoopa` to convert the raw program into Koopa IR programs in other forms.

> **Warning:** Regarding the last approach, you can refer to the [header file](https://github.com/pku-minic/koopa/blob/master/libkoopa/include/koopa.h) of `libkoopa`, which defines the relevant structures of raw program, as well as the relevant interfaces exposed by the Koopa IR framework to C/C++. For students familiar with C/C++, this content should not be difficult to understand.
<br><br>
Because the documentation author MaxXing has been continuously producing content single-handedly, the content about the infrastructure provided by `libkoopa` and how to use this infrastructure to generate in-memory Koopa IR programs has not yet been completed. I hope he has time to write it.

> **Note:** If you develop your compiler in C/C++ based on the Make/CMake template, then your compiler will be automatically linked with the `libkoopa` library in the lab environment, and you do not need to make any modifications.
