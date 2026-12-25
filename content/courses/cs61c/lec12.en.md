> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Procedure Calls

### Learning Outcomes

* Remember the six fundamental steps to procedure calls.
* Differentiate between a caller and a callee.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 09.3 - RISC-V Decisions II: RISC-V Function Calls" <https://www.youtube.com/embed/XZAHwb7Smj0>

>
> Until 9:10
>

To round off our discussion of RISC-V, let's discuss how RISC-V implements **procedure calls**[^procedures].

[^procedures]: Terminology: The RISC-V manual refers to **procedure** calls and returns, whereas C refers to **function** calls and returns. For more information, see [this Wikipedia page](https://en.wikipedia.org/wiki/Function_(computer_programming)) and [this C wikibooks page](https://en.wikibooks.org/wiki/C_Programming/Procedures_and_functions).

We first outline the fundamental steps of procedure calls in this section. We then we revisit a few topics in detail:

| Topic | Previous Chapters | This Chapter |
| :-- | :--: | :--: |
| Unconditional Jumps | [Usage in branches](/courses/cs61c/learn/lec11#learning-outcomes-1) | [General jump instructions](#jump-instructions) |
| Stack Frames | [Stack arrays](/courses/cs61c/learn/lec10#learning-outcomes-3) | [Pushing/popping stack frames](#risc-v-stack-frames) | 
| Register conventions | [Register names](/courses/cs61c/learn/lec09#register-names-and-numbers), <br/>[Register conventions](/courses/cs61c/learn/lec10#register-conventions-and-register-names) | [Calling convention](#learning-outcomes-2) |

Finally, we see some examples of recursive procedures in RISC-V.

### Function Calls in C

We begin by developing our intuition about how **state** changes during a function call in C.
Consider this slightly silly C code. What information must the compiler or programmer keep track of to perform the two `mult` calls in `main`?

```c
int main() {
  int j = ...;
  int k = ...;

  int i = mult(j, k); // first call to mult
  int m = mult(i, i); // second call to mult
}

/* very silly mult function with parameters,
   local variables, and return value */
int mult(int mcand, int mlier) {
  int product = 0;
  while (mlier > 0) {
    product = product + mcand;
    mlier = mlier - 1;
  }
  return product;
}
```

Some notes:

* Parameters: `j` and `k` need to be copied as arguments to `mult`
* `mult` can access its own local variables (e.g., `product`)
* `mult` should be able to execute instructions
* `mult` instructions are located somewhere, and `main` instructions are somewhere else
* After `mult` returns to `main`, `main`'s local variables (e.g., `j` and `k`) should still be there, untouched

#### House-Sitting Analogy

Recall that in our computer layout, there is **only one computer** with a fixed set of registers. Procedure calls therefore involve "sharing" compute and storage space. When we make a procedure call, we need to keep track of program **data** (e.g., which local variables belong to whom), procedure **control** (e.g., which procedure is executing and which is waiting), and **parameter passing**.

Procedure calls are kind of like house-sitting. Imagine that you have have parents[^out-of-state] that ask ("call") you to watch their house for a night.

[^out-of-state]: Or anyone, really. Imagine this analogy applies to any group of people who call on you to do something for them, and you have to use their property to complete the task. Assume reasonable compensation. :-)

1. **Set up.** Before you arrive, your parents prep some essentials that they know you'll need; they put these on the table.
1. **Transfer control.** Your parents hide the key. They call you over and leave; they also tell you where they hid the key (under the potted plant.)
1. **Prologue.** The first thing you do (after unlocking the door) is make space for your stuff. Your parents left some stuff on the table that's not for you; you put these things in the closet. You know you're going to use some more things that don't all fit on the table, so you make some more space in the hallway closet.
1. **Perform the desired task.** You watch the pet dog (or cat). Sleep over. Eat dinner. Do homework. Watch TV. Surf the internet.
1. **Epilogue.** To clean up, you put your parents' things from the closet back on the table. You restore the house to the original state (including the closet). You leave them a nice gift, also on the table.
1. **Epilogue: Return control to point of origin.** You put the key back in the agreed location (under the potted plant). After you leave, you call your parents telling them to come back.

In this analogy, your parents' home is the computer. Registers are the table. The closet/garbage/house storage is memory. The essentials your parents prep for you are the arguments. The nice gift you leave is the return value. Your parents are the **caller** procedure, and you are the **callee** procedure.

#### Fundamental Steps

> **Tip:** Procedure calls generally involve two parties:
>
> * **CalleR**: the calling procedure
> * **CalleE**: the procedure being called
>

> **Note:** Six Fundamental Steps to Procedure Calls
>
> 1. [Caller] **Set up arguments**. Put arguments in registers.
> 1. [Caller] **Transfer control to procedure**. Use `jal` (jump-and-link) instruction: `jal ra fnLabel`
> 1. [Callee] **Prologue**. Acquire (local) storage resources: stack space (e.g., push a frame on the stack), save register values, etc.
> 1. [Callee] **Perform the desired task**.
> 1. [Callee] **Epilogue**. Put the return value in a place where the caller can access it, restore register values, and release local storage on stack (e.g., pop frame off the stack).
> 1. [Callee] **Epilogue: Return control to point of origin**. Use the `jr` instruction: `jr ra`
>

We revisit these six fundamental steps in a [later section](#fundamental-steps-revisited).

## Jumps and Stack Frames

### Learning Outcomes

* Identify use cases for unconditional jump instructions and pseudoinstructions–in particular, know how to jump to procedures and return from procedures.
* Compare RISC-V stack frames to C stack frames.
* Write RISC-V instructions that allocate and deallocate stack frames.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 10.3 - RISC-V Procedures: Memory Allocation" <https://www.youtube.com/embed/XPlSOQKV8mM>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 09.3 - RISC-V Decisions II: RISC-V Function Calls" <https://www.youtube.com/embed/XZAHwb7Smj0>

>
> 9:10 onwards
>

### Jump instructions

Transferring control between procedures simply means unconditional jumps to different program instructions. Notably, if one procedure (**caller**) calls another (**callee**), the callee must know how to **return** to the caller.

Recall that unconditional jumps are instructions that, when executed, set PC to a different instruction. We therefore need jump instructions that keep track of instruction **return addresses**.

> **Note:** An important instruction pair
>
> Use the register named `ra` (actually register number `x1`) with the following instructions:
>
> * **Transfer control to procedure.** `jal ra fnLabel` to simultaneously save the return address in register `ra` and jump to the address of `fnLabel`, transferring control to the callee.
> * **Return control to point of origin.** `jr ra` to jump to the return address, saved in register `ra`.
>

Above, "save the return address" means to save the address of the **next instruction**, `PC + 4`, into the named register `ra`. "Jump to an address" means to update the `PC` so that on the next cycle, the computer executes a different, out-of-order instruction.

Let's discuss this in more detail below.

#### Jump pseudoinstructions vs. real instructions

Unconditional jumps are not particularly tricky to understand (we hope). However, it is important to note that of their many use cases, there are only two **real** unconditional jump instructions shown in tab-rv-jumps: `jal` and `jalr`. The rest (`jr`, `ret`, `j,` another `jal`) are **pseudoinstructions**.

| Instruction or Pseudoinstruction | Name | Description | If pseudo, translation |
| --- | --- | --- | --- |
| `jal rd label` | Jump And Link | `R[rd] = PC + 4;`<br/>`PC = PC + offset` |  - |
| `jalr rd rs1 imm` | Jump And Link Register | `R[rd] = PC + 4;`<br/>`PC = R[rs1] + imm` | - |
| `j label` | Jump | `PC = PC + offset` | `jal x0 label` |
| `jal label` | Jump And Link (Pseudo) | `R[ra] = PC + 4`<br/>`PC = PC + offset` | `jal ra label` |
| `jr rs1` | Jump Register | `PC = R[rs1]` | `jalr x0 rs1 0` |
| `ret` | RETurn (`jr ra`) | `PC = R[ra]` | `jalr x0 ra 0` |

There are two real instructions above.

**J**ump **a**nd **L**ink (`jal rd label`). Write the address of the **next instruction**, `PC + 4`, to register `rd`. Then perform an unconditional jump to `label` by setting `PC` to the address of the instruction with label `label`. The **linking** means that we form a link that can be used to return to the caller. (In this respect, `jal` should really be called "Link and Jump").

* Pseudoinstruction `j label` is used to implement conditional statements and loops, as discussed in an [earlier section](/courses/cs61c/learn/lec11#learning-outcomes-1). `jal x0 label` effectively discards the link/return address, because register `x0` is hardwired to zero.
* Pseudoinstruction `jal label` is expanded to `jal ra label`, where register name `ra` is the **return address** or register number `x1`. We discuss this reasoning below.

**J**ump **a**nd **L**ink **R**egister (`jalr rd rs1 imm`). Link the "return address" (`PC + 4`) to a register `rd`. Then perform an unconditional jump by setting `PC` to `R[rs1] + imm`.

* Pseudoinstruction `jr rs1` is instruction `jalr x0 rs1 0`, meaning that we discard the link and jump directly to the address in register `rs1`.
* Pseudoinstruction `ret` is instruction `jalr x0 ra 0` and is equivalent to `jr ra`. Discard the link and jump directly to the return address in named register `ra`.

> **Tip**: Quick Check
>
> Why have both `jal` and `jalr`?
>

> **Note:** Show Explanation
>
> `jal` specifies a jump target by **label**. `jal` supports procedure calls because presumably, you should know the name of the procedure you are calling.
>
> `jalr` specifies a jump target by **register**. `jalr` supports procedure returns because you don't necessarily know the name of the procedure that called you (nor should you expect that you were called at the beginning of said procedure); rather you should just know the address to return to. We will see in a later chapter how `jalr` facilitates jumps with *absolute addressing*.

### `leaf` Function Example

> **Note**: 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): [CS61C FA20] Lecture 10.1 - RISC-V Procedures: Function Call Example<https://www.youtube.com/embed/THhKfRlQTyU>

### RISC-V Stack Frames

In a [previous section](/courses/cs61c/learn/lec10#learning-outcomes-3) we have already seen how we can store and load arrays to and from the stack. The **stack pointer** holds the address of the top of the stack. In this section we discuss how stack frames get allocated and deallocated between **function calls**.

When we discussed [the C stack](/courses/cs61c/learn/lec05#learning-outcomes-1), we saw [an animation](/courses/cs61c/learn/lec05#how-the-stack-works) that pushed and popped stack frames between function calls. Importantly:

> The stack grows downward. The stack pointer (`sp`) points to the top of the stack, i.e., the address of the current stack frame.

RISC-V stack frames (mostly) operate like C stack frames. By [RV32I register convention](/courses/cs61c/learn/lec10#register-conventions-and-register-names), the stack pointer is stored in the **`sp` register**, which is register number `x2`.

A RISC-V procedure can choose to use a stack frame by manipulating sp:

* When the callee gains control, in the **prologue**, allocate/push the stack frame by **decrementing** `sp` (again, the stack grows downward).

* When the callee wraps up in the **epilogue**, deallocate/pop the stack frame by **incrementing** `sp`.

The slidedeck in fig-rv-stack-anim animates allocation and deallocation on the stack via the stack pointer.

> 🎥 Official Lecture Video (YouTube): "Animation that steps through allocation and deallocation on the memory stack using the stack pointer, as detailed in this section. Access [original Google Slides](https://docs.google.com/presentation/d/1Ns11j8poIPDE7Bwg-qg5Dk6pokKuU-LdP_c8SwWpFTU/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vRmZPYooswNdpDJwrvmnf4LB5h0emERgb162lLWy88ytNPuWI-qcS0X_HiNt5XQgIPvtQ4Ed-6nW2I2/pubembed?start=false&loop=false>

*An extended animation of stack memory management in RISC-V.*

> **Note:** Explanation of fig-rv-stack-anim
>
> 1. `main` allocates 12B of space for its stack frame by decrementing `sp` by `12`. This happens in the first line of `main`, implying that stack frame allocation is part of `main`'s prologue. From the perspective of `main`, the stack pointer `sp` holds `0xFFFFFFD4`, which is the bottom of `main`'s stack frame. At some point, `main` calls `fooA`.
> 1. In `fooA`'s prologue, `fooA` allocates 8B of stack space by decrementing `sp` by `8`. From the perspective of `fooA`, the stack pointer `sp` holds `0xFFFFFFCC`, which is the bottom of `foo`'s stack frame.
> 1. In `fooA`'s epilogue, it deallocates the same 8B of space by incrementing `sp` by `8`. Before returning with `jr ra`, `fooA` (as the callee) has restored `main`'s stack pointer to `0xFFFFFFD4`.
> 1. When `main` regains "control," it sees the right stack pointer, `0xFFFFFFD4`.
>
> Across function calls, the caller `main`'s stack pointer is preserved. We discuss this register calling convention in [another section](#register-calling-convention).

> **Note:** Not all RISC-V procedures need stack space!
>
> Some procedures have small local storage footprint; perhaps their equivalent C code uses just a few 32-bit variables. When translating these procedures, we can avoid expensive load/store memory operations and use [register conventions](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-calling-convention) to limit logic to volatile/temporary registers.

Like in C, pushing and popping stack frames simply corresponds to decrementing and incrementing the stack pointer. A previous callee's data may therefore stay in memory that is marked as "free" for the next callee to scribble over it. Refer to the [C stack discussion](/courses/cs61c/learn/lec05#learning-outcomes-1) for potential security issues.

## Calling Convention

<!-- do not reference this one generally; reference sec-rv-calling-convention-->

### Learning Outcomes

* Explain why register calling convention helps implement procedure calls in RISC-V.
* Identify whether the caller or callee is responsible for each of the six fundamental steps to procedure calls.
* Use the RISC-V green card to determine whether registers are caller-saved, callee-saved, or neither.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 10.2 - RISC-V Procedures: Register Conventions"<https://www.youtube.com/embed/TLskZ9Ic-T8>

>

We have previously discussed [register names](/courses/cs61c/learn/lec09#register-names-and-numbers) and [register conventions](/courses/cs61c/learn/lec10#register-conventions-and-register-names):

> Register names define **convention**—that is, specifying how assembly instructions should use specific registers for specific common functions. These restrictions help build "agreement" upon how to translate separate components of a program so that the assembly instructions slot together.

Consider the [register convention table](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-calling-convention) on the RISC-V green card. So far we have only discussed a few register conventions–namely, the stack pointer `sp` and the return address `ra`.

The remainder of the register conventions we will discuss in this course[^gp-tp] pertain to how to use registers between **procedure calls**.

[^gp-tp]: Out of scope: `gp` (global pointer, used to store a reference to the heap) and `tp` (thread pointer, used to store separate stacks for threads). Consider these registers "off-limits"–using them violates register conventions!

### Motivation

> **Note:** Avoid clobbering
>
> Because all instructions use the same RISC-V register conventions, register values can get **clobbered** with nested procedure calls–meaning that values can get overwritten.

In the C code below, `main` calls `sum_square`, which makes two calls to `mult`.

```c

int main() {
  int z = sum_square(3, 4);
  ...
}

int mult(int x, int y) {
  return x * y;
}

int sum_square(int x, int y) {
  return mult(x, x) + mult(y, y);
}
```

As we discussed in [a previous section](#learning-outcomes), `jal ra Label` and `jr ra` are a common instruction pair that saves a return address into register `ra`. Register naming conventions mean that in both instructions, `ra` refers to the same register number `x1`. However, necessarily `sum_square` will want to jump back to some `ra`, but this will be overwritten by both calls to `mult`. We therefore need to save `sum_square`'s return address somewhere before the call to `mult`—let's use the stack!

> **Tip:** Quick Check
>
> Suppose that we did not use the stack to store register values. From the RISC-V green card [register conventions](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-calling-convention), we know:
>
> * Register `ra` is register `x1` and has the return address that a callee should use to return to the caller.
> * Register `a0` is register `x10` and is the zero-th argument for a callee.
> * Register `a0` is **also** the register that holds a return value when a callee returns to the caller.
>
> If we _did not_ store anything to the stack, what might go wrong when we try to call `factorial(2)` using the factorial declaration below?
>

```c
// assume non-negative numbers
int factorial(int n) {
  if (n == 1) return 1;
  int a = n*factorial(n-1);
  return a;
}
```

>

> **Note:** Show Explanation
>
> Using the [fundamental steps of procedure calls](#fundamental-steps) discussed in an earlier section, we share what happens from the **caller** `factorial(2)`'s perspective.
>
> 1. `factorial(2)` Prepare for **callee** `factorial(1)` by putting the argument `1` to register `a0`.
> 1. Transfer control to callee `factorial(1)` by executing a `jal ra factorial` instruction.
> 1. (omitted; `factorial(1)`'s task)
> 1. (omitted; `factorial(1)`'s task)
> 1. (omitted; `factorial(1)`'s task)
> 1. (omitted; `factorial(1)`'s task)
>
> At this point, `factorial(2)` has regained control and expects that `a0` has the return value from `factorial(1)`. 
>
> Next, `factorial(2)` wants to multiply this return value by its own argument, `2`. Unfortunately, at this point, register `a0` has been overwritten!

### Register Calling Convention

Consider the [fundamental steps of function calls](#fundamental-steps). As part of Step 2 (where a caller transfers control and execution to a callee), how might a caller "save" their current registers?

> **Note:** Strawman solution
>
> We _could_ push and pop a caller's 31 registers `x1` to `x31` to the stack between procedure calls. While simple, this approach is costly: we rarely use all 31 registers (given register conventions) so we could be copying extraneous data with expensive memory operations.

Instead, RISC-V defines a **calling convention**:

> A set of generally accepted rules as to which registers will be unchanged after a procedure call, and which registers may be changed.

In other words, to minimize expensive loads and stores between procedure calls, RISC-V calling convention divides registers into two categories:

* Volatile, temporary registers that are **not** preserved across a procedure call.
* Saved registers that **are** preserved across the procedure call.

> **Tip:** Calling convention does not imply that any registers are off-limits!
>
> A procedure can both be a caller _and_ a callee! When a procedure is in control, it has access to all registers. What calling convention *implies* is a two-way contract:
>
> 1. **Caller expectation**: When the callee returns from executing, the caller should expect that volatile registers may have changed, but saved registers are unchanged.
> 1. **Callee expectation**: The callee can change values in saved registers, but it must restore original values before returning. The callee can change values in temporary registers without restoring values.

There are multiple ways of specifying this convention. The [ASM Manual](https://github.com/riscv-non-isa/riscv-asm-manual/blob/main/src/asm-manual.adoc#general-registers) specifies the convention as whether registers are preserved across a procedure call ("yes" or "no"). The convention in tab-calling-convention-copy specifies who must **save** the register values ("caller" or "callee").

* **Caller-saved volatile registers**. The caller is responsible for saving these register values for itself before calling a callee. After the callee returns, the caller can then restore these values if needed.
* **Callee-saved saved registers**. The callee is responsible for saving and restoring these register values. These two steps are often performed in the [prologue and epilogue](#fundamental-steps), respectively.

| Register(s) | Name | Description | Saver |
| :--- | :--- | :--- | :---: |
| `x0` | `zero` | Constant 0 | - |
| `x1` | `ra` | Return Address | Caller |
| `x2` | `sp` | Stack Pointer | Callee |
| `x3` | `gp` | Global Pointer[^gp-tp] | - |
| `x4` | `tp` | Thread Pointer[^gp-tp] | - |
| `x5-7` | `t0-2` | Temporary Registers | Caller |
| `x8` | `s0` / `fp` | Saved Register 0 / Frame Pointer | Callee |
| `x9` | `s1` | Saved Register | Callee |
| `x10-11` | `a0-1` | Procedure Arguments / Return Values | Caller |
| `x12-17` | `a2-7` | Procedure Arguments | Caller |
| `x18-x27` | `s2-11` | Saved Registers | Callee |
| `x28-31` | `t3-6` | Temporaries | Caller |

> **Note:** Saving and restoring registers
>
> A caller can use saved registers to save/restore register values; meanwhile, a callee can use temporary registers to save/restore caller registers.
>
> Both caller and callee can also use the stack to save/restore register values:
>
> * **Save registers**. Allocate space on the stack frame first by decrementing `sp`, then store register values to stack memory.
> * **Restore registers**. Load values from stack memory into registers, then deallocate space on the stack frame (by incrementing `sp`).
>
> Generally, register saving and restoring is considered part of the stack frame. Many designers find it useful to decrement and increment the stack pointer exactly once in the prologue and epilogue, respectively—this corresponds to pushing and popping the stack frame.
>

### Fundamental Steps, Revisited

In light of calling convention, we revisit the [Six Fundamental Steps to Procedure Calls](#fundamental-steps) from a [previous section](#learning-outcomes) in more detail:

> **Note:** Six Fundamental Steps to Procedure Calls, Revisited
>
> | Step | Who | Original Description | Revisited Description
> | :---: | :--- | :--- | :--- |
> | 1 | Caller | **Set up arguments**. Put arguments in registers. | **Set up for callee**. Save caller-saved registers if needed, either by copying to `s0-s11` or to stack. Put arguments in `a0`, …, `a7`, stack, etc. |
> | 2 | Caller | **Transfer control to procedure**. Use `jal` (jump-and-link) instruction: `jal ra fnLabel` | - |
> | 3 | Callee | **Prologue**. Acquire (local) storage resources: stack space (e.g., push a frame on the stack), save register values, etc. | **Prologue.** Push a new stack frame by decrementing `sp`. Save registers like `s0-s11` if callee needs to use them. Save `ra` if callee will call subroutine. Allocate enough space for local non-register variables like stack arrays. |
> | 4 | Callee | **Perform the desired task.** | - |
> | 5 | Callee | **Epilogue**. Put the return value in a place where the caller can access it, restore register values, and release local storage on stack (e.g., pop frame off the stack). | Put return value in `a0` (or `a1` if necessary). Restore `ra` if callee called a subroutine. Pop current stack frame by incrementing `sp`. |
> | 6 | Callee | **Epilogue: Return control to point of origin**. Use the `jr` instruction: `jr ra` | **Epilogue: Return control to caller.** Use the `jr` instruction: `jr ra` |
>

## Recursive Procedure Calls

### Learning Outcomes

* Identify the prologue and epilogue of a procedure.
* Practice procedure calls, using recursive procedures as an example.
* Identify use cases for unconditional jump instructions and pseudoinstructions–in particular, know how to jump to procedures and return from procedures.

We recommend pulling up the [register convention section](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-calling-convention) of the [RISC-V Green Card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card). We also recommend referencing the [Fundamental Steps](#fundamental-steps) ([revisited version](#fundamental-steps-revisited)) of procedure calls.

> The official notes embed the content of another section here (#sec-rv-procedure-call-steps-revisited); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/rv-procs/>

### Recursive Example: `factorial`

Consider the below assembly implementation of `factorial`. We have omitted some lines for simplicity; see the full code at the end of this section.

```bash
main:
  li a0 3
  jal ra factorial
  …
factorial:
  addi sp sp -8
  sw ra 0(sp)
  sw s0 4(sp)
  mv s0 a0
  li t0 1
  bne s0 t0 recurse
  li a0 1
  j epilogue
recurse:
  addi a0 s0 -1
  jal ra factorial
  mul a0 s0 a0
epilogue:
  lw ra 0(sp)
  lw s0 4(sp)
  addi sp sp 8
  jr ra
```

> **Tip:** Quick Check
> Which lines correspond to the prologue and epilogue of the `factorial` procedure?

> **Note:** Show Answer
>
> Start with the **epilogue**, which is labeled (the label `epilogue` on line 18  is tied to the `lw` instruction on line 19). Instructions on lines 19, 20, and 21 load values back into saved register `s0` and return address `ra`, then increment the stack pointer `sp`. Finally, line 22 `jr ra` returns to the caller function.
>
> If the epilogue is "tear down," the **prologue** is "set up." We can see that instructions on lines 6, 7, and 8 decrement the stack pointer `sp` and store **callee-saved** registers `s0` and `ra` on the stack, which are used in the procedure itself.

#### Discussion Questions

[Hover here](#recursive-example-factorial) for the RISC-V assembly.

> **Note**: Expand for equivalent C code

```c
// assume positive numbers
int factorial(int n) {
  if (n == 1) return 1;
  int a = n * factorial(n-1);
  return a;
}
```

> **Tip:** Prologue
>
> 1. How large is the stack frame?
> 1. Which registers get saved to the stack?

> **Note:** Show Answer
>
> 1. 8B
> 1. Our own `ra`, because we (may) do a recursive function call. Our caller’s `s0`

> **Tip:** Recursive call
> [Line 16](#recursive-example-factorial): As caller, why do we save `s0` before making the recursive call?

> **Note:** Show answer
>
> Recursive factorial (for positive numbers) computes $\text{factorial}(n) = n! = n \cdot (n - 1)!$, for $n > 1$. $\text{factorial}(1) = 1! = 1.$
>
> The [calling convention](#register-calling-convention) means saved registers like `s0` are preserved across the recursive call, so copy argument `a0` ($n$) to saved register `s0` so we can still use this value after the recursive call $(n-1)!$ completes.
>

> **Tip:** Temporary registers
> [Lines 10-11](#recursive-example-factorial): Why do we use the temporary register `t0`?

> **Note:** Show answer
>
> The branch instruction `bne` compares two registers. This instruction checks for our base case, which (as per Line 10) is `1`. We therefore load the immediate `1` into register `t0`.[^a0-s0] [^base-case-zero]
>
> [^a0-s0]: Given the `mv s0 a0` instruction, we could have equivalently replaced the branch instruction `bne s0 t0 recurse` with `bne a0 t0 recurse`. The code likely uses the former to distinguish register naming conventions for register `a0`, which is both the first function argument and the return value. The register `s0` is designated as the value of $n$ in $\text{factorial}(n)$, and the register `a0` will soon become the return value (as per line 12).
> [^base-case-zero]: Factorial is [mathematically defined](https://en.wikipedia.org/wiki/Factorial) over all non-negative numbers, including $0!= 1$. The lecture code pedagogically chooses to ignore the zero case to show you `bne` with two non-zero register values.

> **Tip:** Epilogue
> [Lines 18-22](#recursive-example-factorial) Do we restore registers first or pop stack frame?

> **Note:** Show Answer
>
> First restore registers, whose values are stored on the stack. Then, pop the stack frame, right before returning to the caller.

> **Tip**: [Line 13](#recursive-example-factorial)
> Why `j epilogue`? Why not `jr ra`?

> **Note:** Show Answer
>
> When returning, **the callee** is always responsible for preserving calling convention: restoring saved registers and deallocating the stack frame (e.g., restoring `sp`). While Lines 12 and 13 imply the callee has reached the base case, the base case must also complete the epilogue before returning to the caller.
>

#### Run Demo

The below code is for reference.

> **Note**: Expand for `recursive.s`
>

```bash
#### Recursive factorial
.globl factorial

.text
main:
    li a0 4
    jal ra, factorial

    addi a1, a0, 0
    addi a0, x0, 1
    ecall # Print Result

    addi a1, x0, '\n'
    addi a0, x0, 11
    ecall # Print newline

    addi a0, x0, 10
    ecall # Exit

# factorial takes one argument:
# a0 contains the number which we want to compute the factorial of
# The return value should be stored in a0

factorial:
    # Prologue
    addi sp sp -8
    sw ra 0(sp)
    sw s0 4(sp)
    
    # Body
    mv s0 a0
    li t0 1
    
    bne s0 t0 recurse
    
    # Base Case
    li a0 1
    j epilogue
    
recurse:
    addi a0 s0 -1
    jal ra factorial
    mul a0 s0 a0

epilogue:
    lw ra 0(sp)
    lw s0 4(sp)
    addi sp sp 8
    jr ra
```

>

> **Note:** Expand for suggested Venus simulator settings
>
> * In `main`:
>   * `jal ra, factorial` (e.g., `factorial(4)` function call)
>   * update `li a0 3` to simulate `factorial(3)`
> * Set breakpoints in `factorial`:
>   * the start of the procedure, i.e., `factorial` label
>   * Base case
>   * recursive call
>
> Check register values `a0` and `s0`; suggest switching to `Decimal` view of register values

### Another Recursive Example

Check it out!

```c
int foo(int i) {
  if (i == 0) return 0;
  int a = i + foo(i-1);
  return a;
}
int j = foo(3);
int k = foo(100);
int m = j+k;
```

```bash
  j main
foo:          # int foo(int i)
  addi sp sp -8 # Prologue
  sw ra 0(sp)   # Prologue
  sw s0 4(sp)   # Prologue
  mv s0 a0      # Move i
  bne s0 x0 Next # if i != 0, skip this
  li a0 0       # int a = 0;
  j Epilogue    # Go to Epilogue
              # (to restore stack)
Next: 
  addi a0 s0 -1 # int j = i - 1;
  jal ra foo    # j = foo(j);
  add a0 s0 a0  # int a = i + j;
Epilogue: 
  lw ra 0(sp)   # Epilogue
  lw s0 4(sp)   # Epilogue
  addi sp sp 8  # Epilogue
  jr ra         # return a;
main:
  li a0 3       # int j = foo(3);
  jal ra foo    # call foo
  mv s0 a0      # mv rd rs1 sets rd = rs1
  li a0 100     # int k = foo(100);
  jal ra foo    # call foo
  mv s1 a0      # Saves return value in s1
  add a0 s0 s1  # int m = j+k;
```

## Summary

### And in Conclusion$\dots$

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 10.4 - RISC-V Procedures: Summary" <https://www.youtube.com/embed/E2QbJ3pOnts>

>

<table border="1" style="border-collapse: collapse; width: 100%;">
  <thead>
    <tr>
      <th style="padding: 10px; text-align: left;">Category</th>
      <th style="padding: 10px; text-align: left;">Instructions</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="padding: 10px; vertical-align: middle;">Arithmetic</td>
      <td style="padding: 10px;">
        <ul style="margin: 0;">
          <li><code>add</code></li>
          <li><code>sub</code></li>
          <li><code>and</code></li>
          <li><code>or</code></li>
          <li><code>xor</code></li>
          <li><code>sll</code></li>
          <li><code>srl</code></li>
          <li><code>sra</code></li>
        </ul>
      </td>
    </tr>
    <tr>
      <td style="padding: 10px; vertical-align: middle;">Immediate</td>
      <td style="padding: 10px;">
        <ul style="margin: 0;">
          <li><code>addi</code></li>
          <li><code>andi</code></li>
          <li><code>ori</code></li>
          <li><code>xori</code></li>
          <li><code>slli</code></li>
          <li><code>srli</code></li>
          <li><code>srai</code></li>
          <li><code>li</code> (pseudo)</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td style="padding: 10px; vertical-align: middle;">Loads/Stores</td>
      <td style="padding: 10px;">
        <ul style="margin: 0;">
          <li><code>lw</code></li>
          <li><code>lb</code></li>
          <li><code>lbu</code></li>
          <li><code>sw</code></li>
          <li><code>sb</code></li>
        </ul>
      </td>
    </tr>
    <tr>
      <td style="padding: 10px; vertical-align: middle;">Branches/Jumps</td>
      <td style="padding: 10px;">
        <ul style="margin: 0;">
          <li><code>beq</code></li>
          <li><code>bne</code></li>
          <li><code>bge</code></li>
          <li><code>blt</code></li>
          <li><code>bgeu</code></li>
          <li><code>bltu</code></li>
          <li><code>j</code> (pseudo)</li>
          <li><code>jalr</code></li>
          <li><code>jal</code></li>
          <li><code>jr</code> (pseudo)</li>
        </ul>
      </td>
    </tr>
  </tbody>
</table>

#### Calling Conventions

Let’s review what special meaning we assign to each type of register in RISC-V.

| **Register** | **Convention** | **Saver** |
|---|----|-----|
| `x0` | Stores **zero** | N/A |
| `sp` | Stores the **stack pointer** | Callee |
| `ra` | Stores the **return address** | Caller |
| `a0` - `a7` | Stores **arguments** and **return values** | Caller |
| `t0` - `t6` | Stores **temporary** values that *do not persist* after function calls | Caller |
| `s0` - `s11` | Stores **saved** values that *persist* after function calls | Callee |

To save and recall values in registers, we use the `sw` and `lw` instructions to save and load words
to and from memory, and we typically organize our functions as follows:

```
# Prologue
addi sp, sp, -8 # Room for two registers. (Why?)
sw s0, 0(sp) # Save s0 (or any saved register)
sw s1, 4(sp) # Save s1 (or any saved register)

# Code omitted

# Epilogue
lw s0, 0(sp) # Load s0 (or any saved register)
lw s1, 4(sp) # Load s1 (or any saved register)
addi sp, sp, 8 # Restore the stack pointer
```

#### Calling Conventions in Code Example

Below is an example of calling conventions in a RISC-V function.

The callee-saved registers (like `s0`) are saved at the start of the function and restored before returning, as these registers must be preserved by the function.

The caller-saved registers (like `t1` and `ra`) are saved by the caller before invoking another function, as the callee can modify these registers. **Note**: Although `ra` is a caller-saved register, it is usually saved at the very beginning and end of the function by convention, as shown below.

```
func_a:

 # Prologue: Save callee-saved registers & the return address
 addi sp, sp, -8 # Allocate stack space
 sw ra, 0(sp) # Save return address
 sw s0, 4(sp) # Save s0

 addi t1, x0, 10 # Modify t1
 addi s0, x0, 20 # Modify s0

 # Save caller-saved registers before function call
 addi sp, sp, -4 # Allocate more stack space
 sw t1, 0(sp) # Save t1 (caller-saved register)

 jal func_b # Call another function

 # Restore caller-saved registers after function call
 lw t1, 0(sp) # Restore t1 (caller-saved register)
 addi sp, sp, 4 # Deallocate space for caller-saved register
 addi t1, t1, 5 # Modify t1
 addi s0, s0, 5 # Modify s0

 # Epilogue: Restore callee-saved registers
 lw ra, 0(sp) # Restore return address
 lw s0, 4(sp) # Restore s0
 addi sp, sp, 8 # Deallocate stack space

 ret # Return from func_a
 ```

### Textbook Readings

P&H 2.8

<!-- ## Additional References -->

### Exercises

Check your knowledge!

#### Conceptual Review

**Official exercise (think it through yourself first, then expand the solution to compare)**

1. After calling a function and having that function return, the `t` registers may have been changed during the execution of the function, while a registers cannot.

<details>
<summary>Official Solution</summary>


**False.** `a0` and `a1` registers are often used to store the return value from a function, so the function can set their values to its return values before returning.


</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

2. In order to use the saved registers (`s0`-`s11`) in a function, we must store their values before using them and restore their values before returning.

<details>
<summary>Official Solution</summary>


**True.** The saved registers are callee-saved, so we must save and restore them at the beginning and end of functions. This is frequently done in organized blocks of code called the "function prologue" and "function epilogue."


</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

3. The stack should only be manipulated at the beginning and end of functions, where the callee-saved registers are temporarily saved.

<details>
<summary>Official Solution</summary>


**False.** While it is a good idea to create a separate 'prologue' and 'epilogue' to save callee registers onto the stack, the stack is mutable anywhere in the function. A good example is if you want to preserve the current value of a temporary register, you can decrement the sp to save the register onto the stack right before a function call.


</details>