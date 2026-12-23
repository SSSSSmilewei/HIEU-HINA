> This page is an English translation of the official Chinese documentation of PKU Compilers Practice (pku-minic/online-doc, doc v2.0.0, © MaxXing, CC BY-NC-SA 4.0), machine-assisted and spot-checked by the HINA Association. It is an unofficial translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed. Original: pku-minic.github.io/online-doc.

# Lv4.2. Variables and Assignment

The grammar specification added/changed in this section is as follows:

```ebnf
Decl          ::= ConstDecl | VarDecl;
ConstDecl     ::= ...;
BType         ::= ...;
ConstDef      ::= ...;
ConstInitVal  ::= ...;
VarDecl       ::= BType VarDef {"," VarDef} ";";
VarDef        ::= IDENT | IDENT "=" InitVal;
InitVal       ::= Exp;

...

Block         ::= ...;
BlockItem     ::= ...;
Stmt          ::= LVal "=" Exp ";"
                | "return" Exp ";";
```

## An Example

```c
int main() {
  int x = 10;
  x = x + 1;
  return x;
}
```

## Lexical Analysis / Parsing

As in the previous section, you need to design a new AST and modify the parser implementation at the same time.

## Semantic Analysis

Similar to the previous section, you still need a symbol table to manage all variable definitions. Unlike constant definitions, variable definitions store the variable's symbol and its corresponding `alloc`, i.e., the variable's memory allocation. The IR generation part of this section will explain the meaning of `alloc` in Koopa IR.

Therefore, you need to modify your symbol table so that it supports storing the constant information or variable information corresponding to a symbol. In other words, in the symbol table, a symbol can be used to query a data structure, and this data structure can be used to store either variable information or constant information. In C/C++, you can use a `struct`, [tagged union](https://en.wikipedia.org/wiki/Tagged_union), or `std::variant` to implement this property. In Rust, using `enum` (which itself is a tagged union) to implement this property is most appropriate.

When encountering `LVal`, you need to query the information of this symbol from the symbol table, and then use the query result as the result of constant evaluation/IR generation. Note that the following situations are semantic errors:

* During constant evaluation, a variable rather than a constant is queried from the symbol table.
* When processing an assignment statement, the `LVal` on the left side of the assignment statement corresponds to a constant rather than a variable.
* Other situations, such as duplicate definition of a symbol or undefined symbol.

## IR Generation

To implement variables and assignment statements, it is impossible using only the Koopa IR instructions we introduced earlier. For example, you **cannot** translate the example program in this section into the following form:

```koopa
// 错误的
fun @main(): i32 {
%entry:
  %0 = 10
  %0 = add %0, 1
  ret %0
}
```

Although it "looks" very consistent with common sense. But you may still remember that in [Lv3.1](https://pku-minic.github.io/online-doc/#/lv3-expr/unary-exprs?id=ir-%E7%94%9F%E6%88%90) we introduced that Koopa IR is **"single assignment"**, and all symbols can only be assigned once at definition. In the above program, however, `%0` is assigned twice, which is illegal.

To represent the definition, use, and assignment of variables, we must introduce three new instructions: `alloc`, `load`, and `store`:

```koopa
// 正确的
fun @main(): i32 {
%entry:
  // int x = 10;
  @x = alloc i32
  store 10, @x

  // x = x + 1;
  %0 = load @x
  %1 = add %0, 1
  store %1, @x

  // return x;
  %2 = load @x
  ret %2
}
```

The meanings of the three new instructions are as follows:

* `%x = alloc T`: Allocate a block of memory of type `T`. In this section, `T` can only be `i32`. Return a pointer to the allocated memory, that is, the type of `%x` is a pointer to `T`, denoted as `*T`.
  * This operation is very similar to the idiomatic usage of the `malloc` function in C:

```c
// 申请一块可以存放 int 型数据的内存, 这块内存本身的类型是 int*
int *x = (int *)malloc(sizeof(int));
```

* `%x = load %y`: Read data from the memory corresponding to pointer `%y`, and return the read data. If the type of `%y` is `*T`, then the type of `%x` is `T`.
* `store %x, %y`: Write data to the memory corresponding to pointer `%y`, and return nothing. If the type of `%y` is `*T`, then the type of `%x` must be `T`.

Of course, in case you forget the rules of Koopa IR, a reminder again: the `alloc` in the example is called `@x` because this `alloc` corresponds to the variable `x` in SysY. In fact, this `alloc` can be named anything, such as `@AvavaAvA`, `%x`, or `%0`; it is named this way only for debugging convenience.

## Target Code Generation

New Koopa IR instructions appear in this section, and these instructions require us to perform memory allocation. In fact, the “memory allocation” mentioned here may not be quite the same as the “memory allocation” in your mind—the latter usually refers to allocating heap memory in other programming languages, whereas what is referred to here is **usually** allocating stack memory.

Why say “usually”? We mentioned in previous chapters that the RISC-V instruction set defines some registers that can be used to store intermediate results of some operations. We all know (or should know?), the computer's storage system is divided into many levels, and there is an order-of-magnitude difference in access speed between each level; the processor accesses registers much faster than it accesses caches and memory at all levels. If we can find a way to map variables in a SysY/Koopa IR program to registers, then the program's speed will certainly be greatly improved.

In fact, such a method exists, and we call this method [register allocation](https://en.wikipedia.org/wiki/Register_allocation). At this point, what `alloc` corresponds to may no longer be a piece of stack memory, but one (or more) registers. However, implementing a truly efficient register allocation algorithm is extremely difficult: the register allocation problem itself is an [NPC](https://en.wikipedia.org/wiki/NP-completeness) problem, and the compiler must consume a large amount of time to compute the optimal allocation strategy. Considering execution efficiency, compilers in industry usually adopt some heuristic algorithms when performing register allocation, but the implementation of these algorithms is still not so simple.

On the other hand, the number of registers defined in an instruction set is often limited. For example, RISC-V has 32 integer registers at the ISA level, but no more than 28 of them can be used to store variables. If a function in the input program is relatively complex, the compiler cannot map all of its variables to registers. In this case, these variables have to be “spilled” to stack memory.

You can of course choose to implement some complex register allocation algorithms; see [Lv9+.2. Register Allocation](https://pku-minic.github.io/online-doc/#/lv9p-reincarnation/reg-alloc) for related content. But at this point, I suggest you first implement the simplest register allocation method: **put all variables on the stack.** What? Is this even considered register allocation? Registers are not even used at all! As the saying goes, the great truth is simple—you can think that what a register allocation algorithm needs to do is: decide which variables should be placed in registers and which variables should be placed on the stack. Our algorithm merely stubbornly chooses the latter... that's all; it is hard to say it is not a register allocation algorithm.

Before that, you should understand how stack memory is allocated in RISC-V programs.

### Stack Frame

When a program runs in an operating system, the operating system allocates heap memory and stack memory for it. Among them, stack memory is used in a contiguous manner. Before the program (process) executes, the operating system sets a stack pointer for the process—usually a [register](https://en.wikipedia.org/wiki/Stack_register). The stack pointer points to the start of the stack memory.

Within a process, when a function call is executed, the instructions at the beginning of the function move the stack pointer to allocate a memory region on the stack for the function's own use; this region is called a stack frame. During execution, the function accesses stack memory by means of “stack pointer + offset”, so before the function exits, related instructions are responsible for restoring the location pointed to by the stack pointer, to prevent the function that called this function from being unable to access the correct stack memory.

As for why stack memory is called stack memory, it is presumably easy to understand: during function calls and returns, the changes of stack frames in stack memory conform to the LIFO property of a stack.

What does a function usually store in its stack frame? The most obvious thing is the function's return address. The so-called “function call” and “function return” operations can actually be decomposed into the following steps:

* **Function call:** Store the address of the instruction following the function call instruction, so that execution can return after the function call ends. Then jump to the function entry and start executing.
* **Function return:** Find the previously saved return address, then jump to this address and execute the instruction after the function call.

Because the function call chain may be very long, a function's return address is usually placed in memory rather than in a register. This is because, compared with memory, the number of return addresses that registers can hold is pitifully small, and moreover registers are also used to store variables and other data. Therefore, data such as “return address” can be placed in the stack frame.

Digression: when it comes to function calls and returns, you will surely wonder how RISC-V does it. In RISC-V, function calls and returns can be accomplished with the two pseudoinstructions `call` and `ret`. As we mentioned earlier, “pseudoinstructions” are not instructions defined in the ISA; these instructions are usually implemented using other instructions. For example, the pseudoinstruction `call func` represents calling the function `func`; it will actually be replaced by the assembler with:

```
auipc ra, func地址的高位偏移量
jalr  ra, func地址的低位偏移量(ra)
```

The `auipc` instruction is responsible for loading part of the address of `func` into the `ra` register. The `jalr` instruction is responsible for performing the jump operation: add the remaining part of the address of `func` to the address just loaded in `ra` to obtain the complete address, then store the return address (the address of the instruction after `jalr`) into `ra`, and finally jump to the address just calculated to execute the function.

First, why is the address split into two halves? Because in RV32I, both addresses and instructions are 32 bits long. To encode other content in an instruction (such as the operation of the instruction), it is inevitably impossible to stuff the entire address into the instruction.

Then you will find that the `call` instruction actually puts the return address into the `ra` register, rather than directly onto the stack. In fact, the full name of the `ra` register is exactly “return address register”. This is because RISC-V is a RISC instruction set; in RISC, to simplify instruction implementation, usually only load/store-type instructions can access memory, while other instructions only operate on registers.

The `ret` pseudo-instruction will be replaced by the assembler with:

```
jalr x0, 0(ra)
```

This instruction reads the value of the `ra` register, adds an offset of 0 (equivalent to adding nothing) to obtain the jump target address, then places the address of the next instruction into the `x0` register, and finally jumps to the just-computed address for execution.

First, we mentioned earlier that `x0` is a special register whose value is always 0; any operation that attempts to write data to `x0` is equivalent to doing nothing, so `jalr` here is equivalent to not writing any register. Second, `ra` stores the function's return address, so this instruction is actually equivalent to performing a function return operation.

RISC-V implements both function calls and function returns with just one instruction (`auipc` merely loads an address), and it is hard not to be impressed by the ingenuity of RISC-V's design because of this. There are many other such examples in RISC-V. If you are interested, you can look at page 139 of the [RISC-V specification](https://github.com/riscv/riscv-isa-manual/releases/download/Ratified-IMAFDQC/riscv-spec-20191213.pdf), which lists many pseudo-instructions and their corresponding implementations.

But amid this reflection, you may realize that RISC-V's return address is not directly saved in the stack frame; instead, it is placed in a register called `ra`—after all, RISC-V has 32 registers, and using one still leaves plenty to spare. This actually has an advantage: a function can freely decide whether it needs to save the return address to the stack frame. If the current function does not call any other functions, then the value of `ra` will not be overwritten, so we can confidently use `ret` to perform a function return while saving the overhead of one memory write—in fact, the RISC-V assembly generated by your compiler so far handles it this way.

Finally, to summarize, a stack frame usually contains the following:

* **Function return address:** explained above.
* **Certain registers that need to be saved:** During function execution, some registers may be used. To avoid the registers of the "caller" function being clobbered by the "callee" function after the function call completes, when performing a function call, the caller/callee may save certain registers in the stack frame.
* **Local variables spilled to the stack:** Because registers are insufficient, these variables can only be placed on the stack.
* **Function arguments:** In the calling convention, some function arguments are passed using registers. However, because the number of registers is limited, the remaining function arguments are placed in the stack frame.

### RISC-V Stack Frame

In different instruction set architectures, stack frame layouts may all be different. The calling convention of an instruction set architecture ([calling convension](https://en.wikipedia.org/wiki/Calling_convention)) is responsible for specifying what a program's stack frame should look like. For your program to run on a RISC-V machine, especially to interact with other standard RISC-V programs, it must follow the RISC-V calling convention.

The conventions regarding stack frames are roughly as follows:

* The `sp` register is used to hold the stack pointer, and its value must be 16-byte aligned ([RISC-V specification](https://github.com/riscv/riscv-isa-manual/releases/download/Ratified-IMAFDQC/riscv-spec-20191213.pdf) page 107).
* The stack in a function grows from high addresses to low addresses; that is, when entering a function, the value of `sp` should decrease.
* The address stored in `sp` is the address of the topmost element of the current stack frame.
* The stack frame layout is shown in the figure below. Here, the stack frame is divided into three regions, and these three regions do not necessarily exist. For example, if there are no local variables in the function, the size of the local variable region is 0.

![Stack frame layout](https://pku-minic.github.io/online-doc/lv4-const-n-var/riscv-stack-frame.png)

### Code Generation

The content in a Koopa IR program that needs to be saved onto the stack includes:

* The memory allocated for the `alloc` instruction. Currently, your compiler only generates `alloc i32`, so the size of the memory that should be allocated for it is 4 bytes.
* Except for `alloc`, the return values of any other instructions that have return values, such as `%0` and `%1` in `%0 = load @x`, `%1 = add %0, 1`. Of course, instructions that do not have return values, such as `store`, do not need to be handled. Currently, your compiler only uses instructions whose return value type is `i32`, so the size of the memory that should be allocated for them is 4 bytes.

The steps for generating code are as follows:

1. Scan all instructions in the function and calculate the total amount of stack space that needs to be allocated $S$ (in bytes).
2. Calculate the value of $S$ after aligning to 16, denoted as $S^\prime$.
3. At the function entry, generate instructions to update the stack pointer, subtracting $S^\prime$ from the stack pointer. This process is called the function's [prologue](https://en.wikipedia.org/wiki/Function_prologue_and_epilogue#Prologue).
    * You can use the `addi sp, sp, <imm>` instruction to implement this operation; this instruction adds an immediate to `sp`.
    * Note that the range of the immediate in the `addi` instruction is $[-2048, 2047]$, i.e., the range of a 12-bit signed integer. Once the immediate exceeds this range, you can only use `li` to load the immediate into a temporary register (such as `t0`), and then use the `add` instruction to update `sp`.
4. Use the `lw` and `sw` instructions in RISC-V to implement `load` and `store`.
    * `lw <reg1>, <offset>(<reg2>)` means adding the value of `<reg2>` and `<offset>` as a memory address, and then reading a 32-bit data from memory into `<reg1>`.
    * `sw <reg1>, <offset>(<reg2>)` means adding the value of `<reg2>` and `<offset>` as a memory address, and storing the value in `<reg1>` into the 32-bit memory space corresponding to the memory address.
    * The range of the offset in `lw`/`sw` is the same as that of `addi`.
5. For the return values of other instructions used in an instruction, such as `%1` and `%2` in `add %1, %2`, use the `lw` instruction to read data from the stack frame into a temporary register, and then calculate the result.
6. For all instructions that have return values, such as `load` and `add`, after calculating the return value of the instruction, use the `sw` instruction to store the return value into the stack frame.
7. Before the function returns, i.e., before the `ret` instruction, you need to generate instructions to restore the stack pointer, adding $S^\prime$ to the stack pointer. This process is called the function's [epilogue](https://en.wikipedia.org/wiki/Function_prologue_and_epilogue#Epilogue).

How can you determine whether an instruction has a return value? You may recall that Koopa IR is a strongly typed IR, and all instructions have types. If an instruction's type is `unit` (similar to `void` in C/C++), then this instruction does not have a return value.

In C/C++, every `koopa_raw_value_t` has a field named `ty`, and its type is `koopa_raw_type_t`. `koopa_raw_type_t` contains a field called `tag`, which stores the specific kind of this type. If its value is `KOOPA_RTT_UNIT`, this indicates that this type is a `unit` type.

In Rust, every `ValueData` has a method named `ty()`, and this method returns a `&Type`. And `Type` has a method called `is_unit()`; if this method returns `true`, it means this type is a `unit` type.

Or, if you really can't be bothered to make that judgment, allocating stack space for every instruction isn't out of the question either — it's just that this wastes some stack space.

The RISC-V assembly generated by the example program is:

```
  .text
  .globl main
main:
  # 函数的 prologue
  addi sp, sp, -16

  # store 10, @x
  li t0, 10
  sw t0, 0(sp)

  # %0 = load @x
  lw t0, 0(sp)
  sw t0, 4(sp)

  # %1 = add %0, 1
  lw t0, 4(sp)
  li t1, 1
  add t0, t0, t1
  sw t0, 8(sp)

  # store %1, @x
  lw t0, 8(sp)
  sw t0, 0(sp)

  # %2 = load @x
  lw t0, 0(sp)
  sw t0, 12(sp)

  # ret %2, 以及函数的 epilogue
  lw a0, 12(sp)
  addi sp, sp, 16
  ret
```

The stack frame allocation is shown in the following figure:

![Stack frame allocation of the example program](https://pku-minic.github.io/online-doc/lv4-const-n-var/example-stack-frame.png)

In this example, $S$ happens to be aligned to 16 bytes, so $S = S^\prime$. In addition, the RISC-V calling convention does not specify the arrangement of data within the stack frame, such as the order, or whether to align to the top or bottom of the stack (except that function arguments must be aligned to the top of the stack), so you can arrange it however you want, as long as your compiler uses a uniform standard.
