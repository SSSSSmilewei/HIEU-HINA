> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv0.3. Introduction to RISC-V

> **Note:** This section will give you a general understanding of the RISC-V instruction set. In subsequent chapters, combined with the practical content, we will introduce in detail the characteristics of the corresponding parts of the RISC-V instruction set.
<br><br>
For more information about RISC-V, please refer to the [RISC-V official website](https://riscv.org/). For relevant definitions of instructions in RISC-V, please refer to the [RISC-V instruction quick reference](https://pku-minic.github.io/online-doc/#/misc-app-ref/riscv-insts).

## What Is RISC-V

In the compiler practice, you will develop a compiler that generates RISC-V assembly. So first, what is RISC-V?

RISC-V, pronounced “risk-five”, is the fifth-generation RISC instruction set architecture (ISA) designed and promoted by the University of California, Berkeley. RISC-V has no historical baggage, has a concise design, is efficient and low-energy, and is highly modular—most importantly, it is also a completely open-source ISA.

The RISC-V instruction set consists of a base instruction set and instruction set extensions. Every RISC-V processor must implement the base instruction set and can support several extensions at the same time. There are two commonly used base instruction sets:

* `RV32I`: 32-bit integer instruction set.
* `RV64I`: 64-bit integer instruction set. Compatible with `RV32I`.

Common standard instruction set extensions include:

* `M` extension: includes instructions related to multiplication and division.
* `A` extension: includes instructions related to atomic memory operations.
* `F` extension: includes instructions related to single-precision floating-point operations.
* `D` extension: includes instructions related to double-precision floating-point operations.
* `C` extension: includes 16-bit-wide compressed versions of commonly used instructions.

We usually use the form `RV32/64I` + extension name to describe the type of RISC-V instruction set supported by a processor/platform, for example, `RV32IMA` indicates that this processor is a 32-bit RISC-V processor that supports the `M` and `A` extensions.

In the course practice, your compiler will generate RISC-V assembly within the range of `RV32IM`.

A program written in RISC-V assembly is as follows:

```asm
  # 代码段.
  .text
  # `main` 函数, 程序的入口.
  .globl main
main:
  addi  sp, sp, -16
  sw    ra, 12(sp)
  sw    s0, 8(sp)
  sw    s1, 4(sp)
  la    s0, hello_str
  li    s1, 0
1:
  add   a0, s0, s1
  lbu   a0, 0(a0)
  beqz  a0, 1f
  call  putch
  addi  s1, s1, 1
  j     1b
1:
  li    a0, 0
  lw    s1, 4(sp)
  lw    s0, 8(sp)
  lw    ra, 12(sp)
  addi  sp, sp, 16
  ret

  # 数据段.
  .data
  # 字符串 "Hello, world!\n\0".
hello_str:
  .asciz "Hello, world!\n"
```

## Compiling/Running RISC-V Programs

Assume you have saved a RISC-V assembly program in the file `hello.S`; you can assemble and link this RISC-V program into an executable file in the lab environment, and then run this executable file:

```
clang hello.S -c -o hello.o -target riscv32-unknown-linux-elf -march=rv32im -mabi=ilp32
ld.lld hello.o -L$CDE_LIBRARY_PATH/riscv32 -lsysy -o hello
qemu-riscv32-static hello
```
