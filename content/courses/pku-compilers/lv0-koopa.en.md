> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv0.2. Introduction to Koopa IR

> **Note:** This section will give you a rough understanding of what Koopa IR is. In subsequent chapters, we will combine it with the practical content to introduce in detail the features of the corresponding parts of Koopa IR.
<br><br>
For the specific definition of Koopa IR, please refer to [Koopa IR specification](https://pku-minic.github.io/online-doc/#/misc-app-ref/koopa).

## What Is Koopa IR

Koopa IR is an intermediate representation (IR) designed for teaching, specifically for the practice of the Peking University Compiler Principles course. In design, it is similar to LLVM IR, but it simplifies a lot of content, making it easy for everyone to get started and understand.

At the same time, we have developed corresponding frameworks for Koopa IR ([koopa](https://github.com/pku-minic/koopa) and [libkoopa](https://github.com/pku-minic/koopa/tree/master/libkoopa)). When programming in C/C++/Rust, you can directly call the framework interfaces to generate/parse/convert Koopa IR.

Koopa IR is a strongly typed IR. All values (`Value`) and functions (`Function`) in the IR have types (`Type`). This design avoids some ambiguities in IR definitions. For example, previous teaching IRs did not distinguish integer variables from array variables at all, which easily caused confusion; at the same time, it can identify some problems in the IR before generating it, such as using an arbitrary integer as a memory address and storing data into it.

In Koopa IR, basic blocks must be explicitly defined. That is, when describing instructions within a function, you must group instructions by basic block, and the instruction at the end of each basic block can only be one of branch/jump/function return instructions. In the data structure representation of the IR, instructions are also classified by basic block. This greatly facilitates IR optimization, because many optimization algorithms analyze/transform programs on the basis of basic blocks.

Koopa IR is also an IR in SSA form. Although this part is not required to be mastered in the course practice, considering that some students may wish to build a more complete and more powerful compiler beyond the requirements of the course practice, we designed Koopa IR to be compatible with both non-SSA form and SSA form. Based on Koopa IR in SSA form, you can carry out more complex and effective compiler optimizations.

A "Hello, world!" program written in Koopa IR is as follows:

```koopa
// SysY 中的 `putch` 函数的声明.
decl @putch(i32)

// 一个用来输出字符串 (其实是整数数组) 的函数.
// 函数会扫描输入的数组, 将数组中的整数视作 ASCII 码, 并作为字符输出到屏幕上,
// 遇到 0 时停止扫描.
fun @putstr(@arr: *i32) {
%entry:
  jump %loop_entry(@arr)

// Koopa IR 采用基本块参数代替 SSA 形式中的 Phi 函数.
// 当然这部分内容并不在实践要求的必选内容之中, 你无需过分关注.
%loop_entry(%ptr: *i32):
  %cur = load %ptr
  br %cur, %loop_body, %end

%loop_body:
  call @putch(%cur)
  %next = getptr %ptr, 1
  jump %loop_entry(%next)

%end:
  ret
}

// 字符串 "Hello, world!\n\0".
global @str = alloc [i32, 15], {
  72, 101, 108, 108, 111, 44, 32, 119, 111, 114, 108, 100, 33, 10, 0
}

// `main` 函数, 程序的入口.
fun @main(): i32 {
%entry:
  %str = getelemptr @str, 0
  call @putstr(%str)
  ret 0
}
```

> **Warning:** The above code is only an example, **you do not need to understand its meaning for now.** In later chapters, we will gradually introduce the relevant content of Koopa IR.

## Experience Koopa IR Online

Once you have set up the official Docker lab environment, run `koopac` (the Koopa IR compiler) and `autotest` directly in the terminal on hand-written `.koopa` files to parse, type-check, and lower them to RISC-V assembly, building hands-on intuition for Koopa IR.

## Run Koopa IR Locally

Suppose you have saved a Koopa IR program in the file `hello.koopa`; you can run this Koopa IR program in the lab environment:

```
koopac hello.koopa | llc --filetype=obj -o hello.o
clang hello.o -L$CDE_LIBRARY_PATH/native -lsysy -o hello
./hello
```
