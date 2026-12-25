> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## The Program Counter

### Learning Outcomes

* Understand how the program counter (PC) register updates between instructions.
* Understand how the processor uses the PC to determine which instruction to load and execute.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 09.2 - RISC-V Decisions II: A Bit About Machine Program" <https://www.youtube.com/embed/X6SbnHmeN6w>

>

So far, we have seen that during execution, values are stored in **registers**. **Assembly instructions** operate on registers and load/store values between registers and memory.

We discuss the basics of the RISC-V memory model across the next two chapters.

### Stored Program, Revisited

In an [earlier section](/courses/cs61c/learn/lec03#the-stored-program-computer) we discussed the concept of the **stored-program** computer, which is effectively used for all general-purpose computers today:

> Data doesn't just have to represent numbers; it can represent the program itself.

Recall that assembly language is typically produced by a compiler.[^call] An assembler then produces the machine-readable code. Typically, this is stored as an executable file, which is then loaded in to the **text** segment of memory:

![Diagram of the C address space with text at the lowest addresses, data above text, heap above data growing upward, stack growing downward from the highest addresses, and unused space between heap and stack.](/learn/cs61c/assets/c-memory-management-c-mem-layout.webp)

*The C memory layout (reprint of fig-c-mem-layout from [this section](/courses/cs61c/learn/lec03#learning-outcomes)).*

[^call]: We expand on the compiler-assembler-linker-loader process in a [later section](/courses/cs61c/learn/lec15#learning-outcomes).

RISC-V has a similar memory model. Each RISC-V assembly instruction is stored as **machine code**, i.e., bits. Each assembly instruction translates to a 32-bit machine instruction (in RV32I, our word size is 32 bits). For example, the instruction `slli x12 x10 0x10` translates to the bits `0x01051613`.[^instruction-formats]. These 32-bit machine instructions then compose the machine code executable file.

The machine code executable is too large to fit in registers, so it resides in **memory** (in C, this would be the text segment). The program itself is essentially a sequence of RISC-V instructions, each 32 bits wide, which are usually executed in order until the processor hits a [branch or a jump](#learning-outcomes-1).

[^instruction-formats]: We see how to do this translation later.

### The Program Counter (PC)

How does a computer know which instruction to execute? The processor also keeps track of this value in a **register**! From the [RV32I Specification](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-2-programmers-model-for-base-integer-isa):

> There is one additional unprivileged register: the program counter `PC` holds the address of the current instruction.

The **Program Counter** (PC[^pc]) is effectively a pointer to memory and is a register named `pc`.[^pc-name] The `pc` register is **not** one of the 32 registers numbered `x0` to `x31`. It is a _separate_ register that generally is not explicitly specified as a read/write destination for instructions.

[^pc]: Program Counter, not Personal Computer. 

[^pc-name]: Intel calls the program counter an Instruction Pointer (IP). Verilog syntax is PC, though the [RISC-V Unprivileged Manual](https://docs.riscv.org/reference/isa/unpriv/rv32.html) calls it `pc`.

We revisit our [conceptual computer layout](/courses/cs61c/learn/lec09#conceptual-layout-of-a-computer) from [earlier](/courses/cs61c/learn/lec09#learning-outcomes-1) and focus on the program counter in fig-program-counter.

![Processor and memory block diagram: the datapath contains the program counter, registers, and ALU; an orange arrow labeled instruction address runs from the PC to the program region in memory, and read instruction returns to the control unit.](/learn/cs61c/assets/rv-decision-making-program-counter.webp)

*The program counter holds the address of the current instruction.*

The processor on the left consists of a control unit and a datapath. The memory sits on the right. Inside the datapath, we have our 32 registers and our PC, which is a register internal to the processor that holds the **byte address** of the next instruction to be executed.

The control unit[^control] uses the PC as follows:

1. Read the PC,
1. Fetch an instruction from memory,
1. Execute the instruction using the datapath, and
1. Update the PC to point to the next instruction.

> **Note:** Instructions are word-sized
> Each RV32I instruction is one word wide, so consecutive instructions are located 4 bytes away from one another. This design choice follows the simplicity of RISC-V by keeping pretty much everything to word-width (e.g., register width and memory access with `lw` and `sw`).
>
> By default, the PC is incremented by 4 bytes, corresponding to the next sequential instruction.

[^control]: We discuss the control unit later when we design our processor. For now, we introduce the program counter to explain the full set of assembly instructions.

#### Example: Arithmetic Instruction

The below animation traces through a toy example of how a executing arithmetic instruction updates **both** the destination register **and** the program counter register.

> 🎥 Official Lecture Video (YouTube): "Animation that steps through an example of how executing arithmetic instructions will update both the destination register and the program counter register, as detailed in this section. Access [original Google Slides](https://docs.google.com/presentation/d/1nt1Qum-w_TcAtcdsT9iVIBhmDbTvjEuiFnK4bv7NeRE/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vRzEG3hI-o7XL7oL1njxPvQq0jr7uR3pVlBTtBX6KM82YUC1wROduPqaLwCiS7iU_y9p0hbTTiooPYn/pubembed?start=false&loop=false>

Above, the processor executes one instruction as follows:

1. The processor reads `pc`, which currently holds `0x00000008`.
1. The processor reads the instruction in memory at address `0x00000008`, which is `slli x12 x10 0x10`.
1. The processor executes this instruction by reading and writing registers. If `x10` holds `0x0000 34FF`, then `x12` is updated to `0x34FF0000`.
1. The processor updates `pc` to hold `0x00000008 + 4`, or `0x0000000c`.

Certain instructions will request that the PC be updated differently. These instructions are called **branches** and cause a completely new address to be loaded into the PC. This is the topic of the next two chapters.

## Conditional Branches

### Learning Outcomes

* Write conditional statements in RISC-V.
* Use `bne` instructions for if-conditions that compare on equality.
* Differentiate between conditional branch instructions and unconditional jump instructions.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 08.3 - RISC-V lw, sw, Decisions I: Decision Making" <https://www.youtube.com/embed/OWxcAqFNkpo>

>
> Until 8:50

In the past few chapters, we have learned how to use RISC-V as a calculator. We have learned [arithmetic](/courses/cs61c/learn/lec09#learning-outcomes-3) and [bitwise](/courses/cs61c/learn/lec09#learning-outcomes-4) operations and [data transfers instructions](/courses/cs61c/learn/lec10#learning-outcomes-1) for accessing memory.
To support modern programming languages, however, we need to support **decision-making**–meaning, the computer should be able to _conditionally_ execute certain instructions based on the results of other instructions.

### Review: Control Flow

In C and higher-level languages, we specify decision-making with **control flow** syntax. Recall that in C, typically we execute statements sequentially. Control flow syntax creates structures that "jump" to other lines of code:

* `if` statements (and `if-else`, `if-else-elif`, etc.)
* `for` and `while` loops
* Function calls[^fn-call]

[^fn-call]: More later!

If we consider the processor as a central component, we **transfer** control to subsequent statements for their execution. Control flow can specify **conditional** or **unconditional** transfer to out-of-order statements. Consider the C code in fig-c-control-flow:

![Line-numbered C snippet with foo and main: green and black arrows from the if show conditional paths to the then body or past it otherwise, while blue arrows show unconditional call into foo and return to the line after the call.](/learn/cs61c/assets/rv-decision-making-c-control-flow.webp)

*Illustration of unconditional and conditional control flow transfer.*

The conditional `if` statement conditionally executes Line 4 only if `n > 5`; otherwise, it executes the next statement, on Line 6. By contrast, the call to `foo` in Line 11 unconditionally transfers control to the first statement in `foo` on Line 2; then, when `foo` returns on Line 6, control unconditionally transfers back to Line 12.

### Branches and Jumps

RISC-V implements control flow by changing the order of execution in the code. Specifically, such instructions **transfer control** by updating the [program counter](#the-program-counter-pc) not to the next instruction as is the default, but _another_ instruction. There are two types[^philosophy] of such instructions in RV32I: **unconditional jumps** and **conditional branches**.

[^philosophy]: If jumps are defined as unconditional, are there _conditional_ jumps? What about _unconditional_ branches? Both of these can probably be defined using the other, and you will see this overlap in terminology in lecture, in conversation, and in the literature. The [RISC-V ISA](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-6-control-transfer-instructions) is careful to refer to both "control transfer instructions" and, in almost all cases, associates the adjectives "unconditional" and "conditional" solely with "jump" and "branch," respectively.

**Unconditional jump**. Always set PC to a different instruction. We introduce the primary jump instruction here:

```bash
j Label
```

When run, this instruction will unconditionally **J**ump to the instruction labeled `Label`.

**Conditional branch**. Condition on the comparison of two register values. If the condition is met, set PC to a different instruction. Otherwise, the condition is not met, so set PC to the next instruction. The general format for branch instructions is `bxx rs1 rs2 Label`, where "`xx`" specifies the type of comparison to make.

> **Tip:** What are labels?
> Labels are identifiers to specific lines of code (in C) or assembly instructions (in RISC-V). Labels do not themselves define a line of code, though they must have **unique names**. In assembly, labels are associated with specific instruction addresses. They are then used by the assembler to translate branch and jump instructions into their machine code counterparts.[^labels] 
> [^labels]: More later.

#### Branch Example

How do we use branch instructions? Let's check out `beq` and `bne` in tab-rv-beq-bne:

| Instruction | `beq rs1 rs2 Label` | `bne rs1 rs2 Label` |
| :--: | :--- | :--- |
| Mnemonic | **B**ranch if **eq**ual | **B**ranch if **n**ot **e**qual |
| Comparison condition | Register values are equal:<br/>`R[rs1] == R[rs2]` | Register values are not equal:<br/>`R[rs1] != R[rs2]` |
| Condition is met | `PC = <addr of Label>` |  `PC = <addr of Label>` |
| Condition is not met | `PC = PC + 4` | `PC = PC + 4` |

> **Tip**
> For readable, efficient RISC-V programs, you may need to **negate the branch** condition.

Consider the two examples below, which assume the following mapping of C integer variables to registers:

```bash
x    y    z    i    j
x10  x11  x12  x13  x14
```

> **Tip**: Example 1
>

```c
if (i == j) {
  x = y + z;
} else {
  x = y - z;
}
// …
```

>
> Two reasonable translations of this code to RISC-V assembly are below and leverage two instruction labels, `If` and `End`.
>

```bash
# Choice A
       beq x13 x14 If
       sub x10 x11 x12
       j End
If:    add x10 x11 x12
End:   # …
```

>
> Choice A uses `beq`. If `i` and `j` are equal, jump to the `If` label to execute the conditional `add` instruction. Otherwise, the processor naturally moves to the "else" condition, which is the `sub` instruction, after which it unconditionally jumps with `j End` to skip over the `If`-labeled instruction.
>

```bash
# Choice B
       bne x13 x14 Else
       add x10 x11 x12
       j End
Else:  sub x10 x11 x12
End:   # …
```

>
> Choice B uses `bne` to _invert_ the inequality condition in Line 1 of the C code. If `i` and `j` are not equal, _skip_ the conditional `add` instruction, and go to the `Else` label to execute the `sub` instruction. If the branch is _not_ taken (`i` and `j` are equal), then the processor naturally moves into the next instruction—the `add`, which is exactly what we want–and unconditionally jumps with `j End` to skip over the `Else`-labeled instruction.

> **Tip**: Example 2

```c
if (i == j)	{
	x = y + z;
}
// …
```

>

```bash
# Choice A
       beq x13 x14 If
       j End
If:    add x10 x11 x12
End:   # …
```

>

```bash
# Choice B
       bne x13 x14 End
       add x10 x11 x12
End:   # …
```

>
> Again, both choices are valid. Again, Choice B uses `bne` and more closely represents the original C structure. Choice B also produces fewer instructions and will be better for performance in the long run.

### Branch Instructions Summary

tab-rv-branch lists the conditional branch instructions from the [RISC-V green card Control table](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-control):

| Instruction | Name/Description |
|:--- |:---|
| `beq rs1 rs2 Label` | Branch if Equal |
| `bne rs1 rs2 Label` | Branch if Not Equal |
| `blt rs1 rs2 Label` | Branch if Less Than (signed) (rs1 < rs2) |
| `bge rs1 rs2 Label` | Branch if Greater or Equal (signed) (rs1 >= rs2) |
| `bltu rs1 rs2 Label` | Branch if Less Than (unsigned) |
| `bgeu rs1 rs2 Label` | Branch if Greater or Equal (unsigned) |

This set[^mnemonic] is sufficient to describe the C comparators: `==`, `!=`, `>`, `<`, `>=`, `<=` for signed and unsigned integers. From the [RV32I Specification](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-6-2-conditional-branches):

[^mnemonic]: Here is Professor Bora Nikolic's tip for remembering which branch instructions are supported: "There exists a BLT sandwich (Bacon, Lettuce, Tomato), but I have never seen a BGT sandwich."

> Note, BGT, BGTU, BLE, and BLEU can be synthesized by reversing the operands to BLT, BLTU, BGE, and BGEU, respectively.

In other words, `bgt`, `bgtu`, `ble`, `bleu` are pseudoinstructions! We leave their translation as an exercise to you :-)

We have also discussed one jump **pseudo**instruction in tab-rv-jump. We will explain this pseudoinstruction in more detail in a [future section](/courses/cs61c/learn/lec12#jump-instructions).

| Instruction | Name/Description |
|:--- |:---|
| `j Label` | Unconditional jump |

<!--

| Instruction | Name/Description |
|:--- |:---|
| <pre># Choice B<br/>bne x13 x14 End<br/>add x10 x11 x12<br/>End:   # …</pre> | asdf | -->

## Loops

### Learning Outcomes

* Translate C loops into RISC-V assembly instructions.
* See a `for` loop in assembly.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 08.3 - RISC-V lw, sw, Decisions I: Decision Making"<https://www.youtube.com/embed/OWxcAqFNkpo>

>
>

> **Tip:** Learn one loop, learn them all
>
>
> There are several types of loops in C: `while`, `for`, `do-while`.
>
> As you may recall from an earlier class like CS 61A, each loop structure can be written into one of the other loops (try this with for loops and while loops). Once we learn how to write conditional branches with one loop, we can apply the same branching method to all loops.
>

>
> We'll cover the `for` loop implementation in detail below, then leave the other loops for you to reference later.
>
> ## C code
>
> The below C loop adds up 20 integers in an array `arr` and stores the result in `sum`.
>

```c

>
> int arr[20];
> ... // fill arr with data
> int sum = 0;
> for (int i=0; i<20; i++) {
>     sum += arr[i];
> }
> // ...

```

>
> Implementing loops in assembly is similar to writing loops with `goto` [syntax](#loops). Click to show how we can rewrite the loop above with `goto` and [labels](#branches-and-jumps).
>

> **Note:** Click to show `goto` loop
>

```c

>       int arr[20];
>       …
>       int sum = 0;
>       int i = 0;
> Loop: if(i >= 20) goto End
>       sum += arr[i];
>       i++;
>       goto Loop
> End:  // …

```

>

> **Note:** `goto` is not good C practice
> Do not write `goto` in real C code! For reasons we discuss in the [Appendix](#loops) of this page.

>

>
>
> ## RISC-V translation
>
> Here is the full assembly translation of the [original C code](#loops).
>

```bash
    add   x9  x8  x0
    add  x10  x0  x0
    add  x11  x0  x0
    addi x13  x0  20
Loop:
    bge  x11 x13 End
    lw   x12  0(x9)
    add  x10 x10 x12
    addi  x9  x9   4
    addi x11 x11   1
    j Loop
End:
    ...
```

>
> ### Register Assignments
>

> **Tip:** Quick Check
>
> As you trace the code, try to understand how the register numbers used map to the local variables in the [original C code](#loops).
>
> Reading the [assembly above](#loops), match the registers on the left to one of the C expressions on the right.
>
> | Registers | C expression |
> | :--: | :-- |
> | **1.**   `x8` | **A.** `sum` |
> | **2.**  `x11` | **B.** `i` |
> | **3.**   `x9` | **C.** `20` |
> | **4.**  `x12` | **D.** `arr[0]` |
> | **5.**  `x10` | **E.** `&arr[0]` |
> | **6.**  `x13` | **F.** `arr[i]` |
> | | **G.** `&arr[i]` |
>
> **Hint**: Register `x8` holds the address of `arr`.
>

>

> **Note:** Show Answer
>
> Reference the [assembly above](#loops) as you go through the answers.
>
> 1. Register `x8` holds `&arr[0]`, the address of the first element of the `arr` (equivalently, the address of `arr`).
> 1. Register `x11` holds `i` , the loop variable. Hints are from the `add x11 x0 x0` instruction right before the `Loop`, and the `addi x11 x11 1` instruction before we jump back to the start of the `Loop`.
> 1. Register `x9` holds `&arr[i]`, the address of the current element of the `arr`. Hints are from the first instruction `add x9 x8 x0` and the **integer pointer arithmetic** instruction `add x9 x9 4` before we jump back to the start of the `Loop`.
> 1. Register `x12` holds `arr[i]`, the current element of `arr` (the value, not the address). Hints are from its "initialization"[^wording] with `lw x12 0(x9)` and its use within the loop, `add x10 x10 x12`.
> 1. Register `x10` holds `sum`, the current value of `sum`. The hint is the singular `add x10 x10 x12` instruction in the `Loop`.
> 1. Register `x13` has the immediate value `20` and it is set in `addi x13 x0 20`. This value is used in the `bge` branch instruction, which must compare **registers**.
>
> [^wording]: Note that the physical register is always there, so registers cannot be initialized. Prior to the `lw` instruction, there is just some other data in `x12`; after the `lw` instruction, `x12` holds the bits needed for this instruction sequence.

>
>
> ### Line-by-Line
>
> The assembly again, now commented. Hover to reference the [original C code](#loops).
>

```bash
    add   x9  x8  x0 # &arr[0]
    add  x10  x0  x0 # sum = 0
    add  x11  x0  x0 # i=0
    addi x13  x0  20
Loop:
    bge  x11 x13 End # if i >= 20, then branch
    lw   x12  0(x9)
    add  x10 x10 x12 # sum += arr[i]
    addi  x9  x9   4 # &arr[i+1]
    addi x11 x11   1 # i++
    j Loop
End:
    ...
```

>
> **Line 1**. `add x9 x8 x0`. Put the first (zero-th) element in register `x9`.
>
> **Line 2**. `add x10 x0 x0`. Initialize[^wording-2] the `sum` to zero in register `x10`.
>
> [^wording-2]: The register `x10` is not being initialized; it is a physical storage location for bits. We use initialization to refer to the C variable. Here, the register `x10` is being used to hold the values of the `sum` variable; the `sum` variable is initialized to the value zero.
>
> **Line 3**: `add x11 x0 x0`. Initialize the loop variable `i` to zero in register `x11`.
>
> **Line 4**: `addi x13 x0 20` (`li x13 20`). Put the value `20` in register `x13` to use for the branch instruction.
>
> **Line 5-6**: `bge x11 x13 End`. If the current loop variable is greater than or equal to 20, branch to the End instruction in Line 13.
>
> * `bge` exits loop if `R[x11] >= R[x13]` is true.
> * Otherwise if false, then `i < 20`, so continue in the loop.
> * Note that the labels `Loop` and `End` are not instructions; rather, they are bound to instruction addresses (i.e., `Loop` is the address of the `bge` instruction).
>
> **Line 7**: `lw   x12  0(x9)`. Get the value of `arr[i]` and put it in register `x12`.
>
> **Line 8**: `add  x10 x10 x12`. Add `arr[i]` to the current sum in register `x10`; write the result back to register `x10`.
>
> **Line 9**: `addi  x9  x9   4`. Get the address of the next element, `&arr[i+1]`. Update the byte address in register `x9` by adding 4 (`sizeof(int)` is 4).
>
> **Line 10**: `addi x11 x11 1`. Increment `i` by one. This is needed for the branch instruction comparison.
>
> **Line 11**: `j Loop` Jump to the branch instruction.
>
> **Line 12**: If we reached this instruction, we have exited the loop.
>
> ### Run Demo
>
> You can run the below demo in a RISC-V simulator like Venus.
>

> **Note**: `arr20.s`

```bash
.data
output: .word   1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20

.text
    # `output` is a pointer to an int array
    # set x8 to `output`
    la    x8 output

    add   x9  x8  x0
    add  x10  x0  x0
    add  x11  x0  x0
    addi x13  x0  20
Loop:
    bge  x11 x13 End
    lw   x12  0(x9)
    add  x10 x10 x12
    addi  x9  x9   4
    addi x11 x11   1
    j Loop
End:
    mv a0 x10
    jal print_int

    # passing 10 to ecall will terminate the program
    li a0 10
    ecall

# prints out one integer
# input values: a0: the integer to print
# does not return anything
print_int:
    # to print an integer, we need to make an ecall with a0 set to 1
    # the thing that will be printed is stored in register a1
    # this line copies the integer to be printed into a1
    mv a1 a0
    # set register a0 to 1 so that the ecall will print
    li a0 1
    # print the integer
    ecall
    # return to the calling function
    jr ra
```

>

>
> ## Control Structure Reductions
>
> We describe "go-to" (heh) ways of reducing common loops to structures that are more directly translatable into assembly.
>
> ### `if` conditional
>
> Consider the below C code. The code reduction uses the idea leveraged in [Example 1](#branch-example) and [Example 2](#branch-example) to flip the conditional with a `goto` statement.
>

```c
if(cond) {
    line1;
    line2;
}
line3;
```

>

> **Note:** Show Reduction
>

```c
if(!cond) goto AfterIf;
line1;
line2;

AfterIf:
    line3;
```

>
>
> ### `while` loop
>

```c
while(cond) {
    line1;
    line2;
} 
line3;
```

>

> **Note:** Show Reduction
>

```c
Loop:
    if(!cond) goto AfterLoop;
    line1;
    line2;
    goto Loop;

AfterLoop:
    line3;
```

>
> ### `while` loop with `break`
>
> In the below code, `break` reduces to a `goto` statement:
>

```c
while(true) {
    line;
    break;
}
line;
```

>

> **Note:** Show Translation
>

```c
while(true) {
    line;
    goto AfterWhile;
}
AfterWhile:
    line;
```

>

>
> ### `for` loop
>

```c
for(startline;cond;incline) {
    line1;
    line2;
} 
line3;
```

>
> We recommend first translating `for` loops into the equivalent `while` loop:
>

```c
startline;
while(cond) {
    line1;
    line2;
    incline;
} 
line3;
```

>
> Finally, reduce with `goto`.
>

> **Note**: Show Reduction

```c
startline;

Loop:
    if(!cond) goto AfterLoop
    line1;
    line2;
    incline;
    goto Loop

AfterLoop:
    line3;
```

>
> ### `do-while` loop
>
> The C code:
>

```c
do {
    line1;
    line2;
} while(cond)
line3;
```

>

> **Note**: Show Reduction

```c
Loop:
    line1;
    line2;
    if(cond) goto Loop;
 
line3;
```

>
>
> ## Appendix: `goto`
>
> In C, the `goto Label;` statement sets the next line to execute to be the line [labeled](#branches-and-jumps) with `Label`. This labeled line can be anywhere else in the program.
>
>

> **Note:** `goto` is not good C practice
> Do not write `goto` in real C code!
>
> The use of [goto](https://en.wikipedia.org/wiki/Goto) was historically popular in earlier programming languages, likely because it reflected how assembly languages execute instructions. Nowadays, modern C and higher-level languages advocate for structured control flow statements via `if-else`, `for` and `while` loops, etc.

>
> fig-goto-xkcd gives us one humorous (if not fictional) reason why we should not use `goto` in C programming.
>

![xkcd comic in four panels: a programmer chooses goto main_sub3 instead of restructuring, compiles, then a velociraptor attacks; the joke warns against careless goto use.](/learn/cs61c/assets/rv-decision-making-goto-xkcd.webp)

*Using `goto` could lead to velociraptor attacks. ([xkcd](https://xkcd.com/292/), [explainxkcd](https://www.explainxkcd.com/wiki/index.php/292:_goto))*

>
> Nevertheless, we share a few `goto` examples in C, for those of you who want more practice writing code more amicable to direct assembly translation. We encourage you to take these examples with a grain of salt.
>
> ### `malloc` example
>
> Consider the below code. We would like to rewrite this code in case any `malloc` call fails and returns `NULL`.
>

```c
int* a = malloc(sizeof(int)*1000);
int* b = malloc(sizeof(int)*1000000);
int* c = malloc(sizeof(int)*1000000000);
FILE* d = fopen(filename);
```

>
> The below code is one attempt, though it fails to free previous `malloc` blocks.
>

```c
int* a = malloc(sizeof(int)*1000);
if(a == NULL) allocation_failed();
int* b = malloc(sizeof(int)*1000000);
if(b == NULL) allocation_failed();
int* c = malloc(sizeof(int)*1000000000);
if(c == NULL) allocation_failed();
FILE* d = fopen(filename);
if(d == NULL) allocation_failed();
```

>
> The final code uses `goto` to free previously allocated blocks upon any single failure.
>

```c
int* a = malloc(sizeof(int)*1000);
if(a == NULL) goto ErrorA;
int* b = malloc(sizeof(int)*1000000);
if(b == NULL) goto ErrorB;
int* c = malloc(sizeof(int)*1000000000);
if(c == NULL) goto ErrorC;
FILE* d = fopen(filename);
if(d == NULL) {
           free(c);
ErrorC:    free(b);
ErrorB:    free(a);
ErrorA:    allocation_failed();
}
```

>

## Summary

### And in Conclusion$\dots$

For your reference the tables below show the conditional branching instructions which can also be found on the [61C reference card](https://cs61c.org/sp26/pdfs/resources/reference-card.pdf).

The below are abbreviations that will be used in the table:

* `rs1`: Argument register 1
* `rs2`: Argument register 2
* `rd`: Destination register
* `imm`: Immediate value (integer literal constant)
* `R[register]`: Value contained in register
* `inst`: One of the instructions in the table

[See: Reprint of the RV32I branch instruction reference table with B-type opcode, funct3 comparisons, and PC-relative branch semantics from the branches section.](#branch-instructions-summary)

*Branch Instructions (reprint of tab-rv-branch from [this section](#learning-outcomes-1)).*

### Textbook Readings

P&H 2.6, 2.7, 3.2

### Additional References

See the RISC-V manual links on our [RISC-V green card page](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card).