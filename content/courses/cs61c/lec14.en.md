> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## RISC-V Addressing Modes

### Learning Outcomes

* Contrast PC-relative addressing with absolute addressing.
* Given assembly code with labels, compute PC-relative offsets for conditional branches and unconditional jumps.

We recommend reviewing RISC-V control flow before continuing.

* [One section](/courses/cs61c/learn/lec11#learning-outcomes) describes how by default, the **Program Counter (PC)** is incremented by 4 bytes, corresponding to the next sequential instruction.
* [Another section](/courses/cs61c/learn/lec11#branches-and-jumps) describes unconditional jumps (e.g., `j Label`) and conditional branches (e.g., `beq rs1 rs2 Label`).

### Addressing Modes

There are different **addressing modes**–that is, ways of using operands and/or addresses encoded in the instruction.

We have seen one addressing mode already with [loads and stores](/courses/cs61c/learn/lec10#learning-outcomes-1). These instructions use base or displacement addressing, which computes addresses as a sum of a register in the register file (`x0-31`) and a immediate constant encoded in the instruction.

RISC-V uses two addressing modes to compute _instruction_ addresses to update the PC:

* **PC-relative addressing**, which computes addresses by summing PC with a signed constant offset, e.g., `PC = PC + offset`
* **Absolute addressing**, which computes addresses from a register, e.g., `PC = R[rs1] + imm`.

#### PC-Relative Addressing

In almost all cases, instructions update the PC using **PC-relative addressing**.

* Arithmetic instructions, loads, and stores: `offset` is $+4$
* Branches
* J-Type instructions (see a [later section](#learning-outcomes-2))
* (Effectively, all instructions except `jalr`)

Why? **Position-Independent Code**. If an entire code block is moved, relative offsets within instructions won’t change!

> **Tip:** From Labels to PC-Relative Offsets
>
> Recall that in assembly, unconditional jumps and conditional branches uses labels, e.g., `j Label` and `beq rs1 rs2 Label`. [Labels](/courses/cs61c/learn/lec11#branches-and-jumps) are not instructions and **do not actually "exist"** in machine code.
>
> Building machine instructions therefore requires translating labels into numeric constants that can be used for addressing. All branch and jump instructions that use labels use **PC-relative addressing**.
>
> To translate branch and jump instructions to machine code, we must compute **PC-relative offsets**, which are numeric constants.
>

> **Note**: Example
>

```bash
Loop:
    beq  x19 x10 End
    add  x18 x18 x10
    addi x19 x19  -1
    j    Loop
End:
    # target instr
```

>
> Consider the assembly code above. In each of the following cases, what is the PC-relative offset?
>
> 1. `beq x19 x10 End`, if branch is not taken
> 1. `beq x19 x10 End`, if branch is taken
> 1. `j Loop`

**1.** `beq x19 x10 End`, **if branch is not taken.** In this case, PC updates to the next sequential instruction. The PC-relative offset is **$+4$**.

**2.** `beq x19 x10 End`, **if branch is taken**. In this case, PC updates to the instruction tagged with the `End` label. Consider fig-offsets, which assigns toy addresses to each instruction in the above assembly. Here, the `pc` updates from `beq` (at address `0x0C`) to `End`'s instruction (at address `0x1C`). This difference is `0x10`, or **+16**. This corresponds to the fourth instruction _after_ `beq`.

![Assembly at memory addresses 0x0c–0x1c: Loop beq x19 x10 End, then add and addi instructions, an unconditional j Loop instruction, and an End label for a target instruction; curved arrows show a forward branch from beq to End and a backward jump from j Loop to Loop.](/learn/cs61c/assets/rv-isa-formats-ii-offsets.webp)

*Code illustrated example with jump operation.*

**3.** `j Loop`. In this case, PC updates to the instruction tagged with the `Loop` label (here, `beq`). Still considering fig-offsets, the `pc` updates from `j` (at address `0x18`) to `Loop`'s instruction (at address `0x0C`). This difference is **$-12$**. This corresponds to three instructions _before_ `j`.

#### Absolute Addressing

By contrast, **absolute addressing** supplies a new address to overwrite the PC. This addressing mode is **position-dependent** and is brittle to code movement (as we will see later). 

Only `jalr` (an [I-Type instruction](/courses/cs61c/learn/lec13#jalr-i-type)) uses absolute addressing by setting `PC = R[rs1] + imm`. Doing so often involves building a 32-bit immediate, which is possible using the [U-Type](#learning-outcomes-4) instruction format we discuss in this chapter.

## B-Type

### Learning Outcomes

* Translate between B-Type assembly instructions and machine instructions.
* Identify which instructions use PC-relative addressing and which use absolute addressing.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 12.1 - RISC-V Instruction Formats II: B-Format" <https://www.youtube.com/embed/cH5MqwqX_Kg>

>

> **Note:** These notes are incomplete, but lecture is still in scope
>
> Please refer to the [Spring 2026 lecture slides](https://docs.google.com/presentation/d/18YSyN37XjHEjfkWigPHJWXNJB17AsSiAKW8f9XebE-8/edit?usp=sharing).
>
> More coming soon!
>

#### RISC-V Extension: 16-bit instructions

RISC-V Base ISA for RV32, RV64, RV128 all have 32-bit wide instructions. The "Base" ISA is **extended** by instruction **extensions** that do a range of items: general multiplication, different architecture support, etc.

One such extension is the **16-bit compressed extension** extension, which accommodates _variable-length_ instructions that are multiples of 16-bits in length. To proactively accommodate this and other extensions, the RISC-V Base ISA encodes **half-word branch offsets**, even when there are no 16-bit instructions in the base set.

In this course, we only focus on RISC-V processors with 32-bit instructions. Implications of this half-word branch offset:

* Half of possible branch targets will be errors
* RISC-V conditional branches can only branch to $\pm 2^{10}$ instructions away from the PC.

> **Tip:** Quick Check
>
> **True/False**: If a program only has 32-bit instructions, bit position 8 of all B-Type instructions will always be `0`.

> **Note:** Show Answer
> **True**. In B-Type instructions, branch offsets are encoded as half-word offsets, meaning that `imm[0]` is `0`. If a program only has 32-bit instructions, then conditional branches will only ever be multiples of words, e.g., 4 bytes, and we will only ever jump by two half-words. In this case, constrain `imm[1]` and `imm[0]` to be `0`.

### B-Type vs. I-Type, S-Type: Immediate Formats

Recall a core component of RISC-V design is to keep fields as consistent as possible across instruction formats. We have already seen how source/destination register fields `rs1`, `rs2`, and `rd` are consistent across formats, allowing clearer consistency of which registers to **read** and which to **write**.

RISC-V also tries to keep bit positions of immediates consistent. The "**swirling**" of immediate bits in fig-ISB-type-comparison actually simplifies hardware design!

![Side-by-side comparison of I-type, S-type, and B-type instruction formats, showing how the same immediate bits are packed into each format and how B-type instructions rearrange bits 11 and 12 relative to I-type and S-type while keeping rs1, rs2, funct3, and opcode field bit positions aligned.](/learn/cs61c/assets/rv-isa-formats-ii-ISB-type-comparison.webp)

*I-Type, S-Type, and B-Type instruction format comparison.*

Observations:

* Across I-Type, S-Type, B-Type, the instruction bit `inst[31]` is always the `imm`’s sign bit.
* The 13-bit immediate of B-type has an `imm[0] = 0`, so B-Type tries to keep `imm[10:5]`, `imm[4:1]` in the same places as in the I-Type and S-Type, e.g., instruction bits `inst[30:25]` and `inst[11:8]`.
* S-Type, B-Type instruction formats have **just two bits that change meaning**:
  * The instruction bit `inst[31]` is immediate bit `imm[11]` in S-Type and `imm[12]` in B-Type.
  * The instruction bit `inst[7]` is immediate bit `imm[0]` in S-Type and `imm[11]` in B-Type.

<!--

:::{tip} Quick Check

RV32I: For 32-bit instructions, imm[1] = imm[0] = 0.

:::

### Visuals

:::{figure} images/branch-isa-register.png
:label: fig-branch-isa-register
:width: 100%
:alt: "B-type instruction format layout: branchop rs1 rs2 Label with fields imm[12|10:5], rs2, rs1, funct3, imm[4:1|11], and opcode; brackets label rs1 and rs2 as the two source registers compared by the branch."

Branch operation instruction format with registers.
:::

:::{figure} images/branch-isa-offset.png
:label: fig-branch-isa-offset
:width: 100%
:alt: "B-type encoding plus a second bar reconstructing the 13-bit signed branch offset: instruction bits map to offset bits 12:1, with an implied 0 in the least significant bit 0 position for instruction alignment."

Branch operation instruction format with labeled offset.
:::

:::{figure} images/practice-beq.png
:label: fig-practice-beq
:width: 100%
:alt: "Compact B-type field table with binary values: imm[12|10:5] as 0b0000000, rs2 as 0b01010, rs1 as 0b10011, funct3 as 0b000, imm[4:1|11] as 0b10000, and opcode as 0b1100011, consistent with the instruction beq."

Branch operation instruction example.
:::

:::{figure} images/branch-example.png
:label: fig-branch-example
:width: 100%
:alt: "Annotated encoding of beq x19 x10 End: brackets map rs1 to x19 and rs2 to x10, an arrow ties beq to funct3 000, the opcode field is labeled B-type, and the branch offset is split across imm[12|10:5] and imm[4:1|11] with an implicit bit zero for imm[0]."

Branch operation instruction example.
:::

:::{figure} images/branch-example-sol.png
:label: fig-branch-example-sol
:width: 100%
:alt: "Same beq machine word as above with a second diagram assembling the immediate into a 13-bit signed byte offset 16 (four instructions), matching a forward branch to the End label."

Branch operation instruction example solution.
:::

|   |   |   | funct3 |   | opcode |   |
| :-- | -- | -- | -- | -- | -- | --: |
| `imm[12\|10:5]` | `rs2` | `rs1` | `000` | `imm[4:1\|11]` | `1100011` | `beq` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `001` | `imm[4:1\|11]` | `1100011` | `bne` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `100` | `imm[4:1\|11]` | `1100011` | `blt` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `110` | `imm[4:1\|11]` | `1100011` | `bltu` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `101` | `imm[4:1\|11]` | `1100011` | `bge` |
| `imm[12\|10:5]` | `rs2` | `rs1` | `111` | `imm[4:1\|11]` | `1100011` | `bgeu` |

-->

## J-Type

### Learning Outcomes

* Translate between J-Type assembly instructions and machine instructions.
* Identify use cases for different unconditional jump instructions and pseudoinstructions: `j`, `jr`, `jal`, `jalr`, `ret`.
* Use J-Type instructions for conditional branches.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 12.3 - RISC-V Instruction Formats II: J-Format"<https://www.youtube.com/embed/hkVUmw460Kw>

>

### Jump Instructions

> **Note:** This portion of notes are unwritten, but content is still in scope.
>
> For this subsection, please refer to the [Spring 2026 lecture slides](https://docs.google.com/presentation/d/18YSyN37XjHEjfkWigPHJWXNJB17AsSiAKW8f9XebE-8/edit?usp=sharing), section "Jump Instructions."
>
> Additionally, see `jalr` covered in [I-Type](/courses/cs61c/learn/lec13#jalr-i-type).

The remainder of this page covers in-scope content that was not covered in lecture.

### Conditionally Branching Far Away

Conditional Branches are typically used for if-else statements, for/while loops. In general, because these control structure are usually _pretty small_ (<50 lines of C code), we can use **B-Type instructions**. However, as we saw earlier, B-Type instructions have limited range: $\pm 2^{10}$ instructions from the current instruction (PC).

To jump even further, we can use **J-Type unconditional jumps** in combination with B-Type instructions.

> **Note:** `beq x10 x10 far`
>
> To branch to a far location, e.g., `beq x10 x10 far`, we can equivalently specify the assembly with one more instruction:
>

```bash
    bne  x10 x0 next
    j far
next:
    # next instr
```

Admittedly, J-Type instructions also have a limited range: $\pm 2^{18}$ instructions from the current instruction (PC).

If we wanted to jump to **any** address, RISC-V opts for jumping with [absolute addressing](#absolute-addressing) and `jalr`. As discussed in a [previous section](/courses/cs61c/learn/lec13#jalr-i-type), `jalr` is an I-Type instruction that sets PC to `PC = R[rs1] + imm`, where `imm` specifies a 12-bit immediate `imm`.

* To call functions with absolute addressing, instead of `jal ra Label`[^simultaneous]:

```bash
lui  ra <hi20bits*>
jalr ra ra <lo12bits>
```

[^simultaneous]: The `jalr` instruction will save the jump address to the PC and save the current `PC + 4` to the `ra` in the same cycle (effectively, "simultaneously")

* To break out of loops using absolute addressing, instead of `j Label` (e.g., `jal x0 Label`):

```bash
auipc ra <hi20bits*>
jalr  x0 ra <lo12bits>
```

See the discussion of [U-Type instructions](#learning-outcomes-4) `lui` and `auipc`. Just like with resolving [`li` pseudoinstructions](#load-immediate-pseudoinstruction), `jalr` sign-extends immediates. So if `lo12bits` has sign bit set, increment `hi20bits` by 1.



<!--

### Visuals



:::{figure} images/jal-isa.png
:label: fig-jal-isa
:width: 100%
:alt: "J-type jal instruction format: syntax jal rd Label with bits 31–12 holding the scrambled 20-bit immediate, rd in bits 11–7 holding the destination register, and opcode as 0b1101111 in bits 6–0 for jal instruction; text explains a 21-bit signed PC-relative byte offset with implicit lsb zero and destination register rd loaded with PC plus four."

jal instruction format.
:::

|   |   | opcode |   |
| :-- | -- | -- | --: |
| `imm[20\|10:1\|11\|19:12]` | `rd` | `1101111` | `jal` |

---
title: "A Bit About Machine Program"
subtitle: TODO
---

### Learning Outcomes

* TODO
* TODO


TODO: unconditional branch "definition" -- include this later when we discuss instruction formats

You might wonder if you can just make an unconditional branch using a conditional one, like beq x0, x0, label. While that would always jump, there is a catch: the range of a branch is shorter. Because RISC-V uses 32-bit instructions, we have to fit the instruction type, the registers being compared, and the label (an immediate value) into those 32 bits. A dedicated jump instruction doesn't need to specify registers to compare, so its immediate value can be larger, allowing it to reach farther in the program.

-->

## U-Type

### Learning Outcomes

* Explain why U-Type is needed for building wide immediates.
* Translate the pseudoinstruction `li` (Load Immediate) into machine code.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 12.2 - RISC-V Instruction Formats II: Upper Immediates" <https://www.youtube.com/embed/e6WlS-QsNZc>

>

Recall that [I-Type](/courses/cs61c/learn/lec13#learning-outcomes-2) arithmetic instructions encode a 12-bit immediate as a two's complement integer (i.e., signed); this immediate is then sign-extended to a 32-bit value before performing an operation (e.g., addition to a register). While constants are frequently short and fit into the 12-bit I-Type fields, we inevitably need to encode **wide immediates** to build numeric constants larger than the I-type's 12-bit `imm`.

RISC-V achieves wide immediates as follows:

* Specify 32-bit constants using **two instructions**: an I-Type arithmetic instruction for the 12-bit **lower immediate**, i.e., bits 0 to 11; and and a different instruction for the 20-bit **upper immediate**, i.e., bits 12 to 31. (Again, **reduced** instruction set!)
* Define an instruction format, **U-Type** (the "U" is for Upper immediate), that can be used for instructions that specify upper immediates.

There are two U-Type instructions: `lui` and `auipc`. These are located in the "Other" section of the [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-other).

### Load Upper Immediate (`lui`)

From the P&H textbook (Chapter 2.10), one such instruction, `lui`, is **L**oad **U**pper **I**mmediate:

> ...load a 20-bit constant into bits 12 through 31 of a register. The rightmost 12 bits are filled with zeros.

In tab-lui, we call this upper immediate `immu` and the 32-bit immediate `imm`.

| Instruction | Name | Description |
| :--- | :--- | :--- |
| `lui rd immu` | Load Upper Immediate | `imm = immu << 12`<br/>`R[rd] = imm` |

As shown in fig-u-type-immu, `imm = immu << 12`; this 32-bit numeric constant `imm` is then written to register `rd`.

![32-bit U-Type instruction format: the 20-bit field immu sits in bits 31–12, bits 11–0 are zero, and the full immediate imm is formed by concatenating immu with twelve zero in the least significant bit positions.](/learn/cs61c/assets/rv-isa-formats-ii-u-type-immu.webp)

*For U-Type instructions, `immu` is the top 20 bits of a 32-bit-wide numeric constant `imm` `imm`.*

#### Load Immediate Pseudoinstruction

With this new instruction, we can now return to translating the `li` pseudoinstruction, Load Immediate. When we [introduced](/courses/cs61c/learn/lec09#pseudoinstructions) load immediate, you may have noticed a footnote in tab-mv-li:

> This description is incomplete given the range of `imm` in `addi`. See the [green-card](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-pseudoinstructions) and a [later section](#load-immediate-pseudoinstruction) for the full translation of load immediates.

In other words, when `li` must use a numeric constant wider than the 12 bits accommodated by the I-Type `addi`'s `imm` field it translates to **two** instructions: `lui` and `addi`.

| Pseudoinstruction | Name | Description | Translation |
| :--- | :--- | :--- | :--- |
| `li rd imm` | Load Immediate | `R[rd] = imm` | `lui` (if needed), `addi` |

In other words, `li` translates to `addi` when the immediate is between -2048 and 2047. For anything larger, `li` translates to **two** instructions: `lui` and `addi`.

In general, the compiler or assembler will break large constants across the `lui` and `addi` instructions, as needed. After all, there are some important **caveats** to this process. Hover over the two footnotes below before continuing.

* `lui` to set the upper 20 bits[^lui-caveat]
* `addi` to "set" the lower 12 bits[^addi-caveat]

[^lui-caveat]: And zero out lower 12 bits
[^addi-caveat]: "Set" as in, add a **sign-extended** 12-bit immediate

> **Note:** Translating `li` to real instructions
>
> `addi` extends the sign of its 12-bit immediate. See Example 2 below. Be careful!

> **Tip**: Example 1
> Translate `li x10 0x87654321` to real instructions.
>
> Solution:
>

```bash
lui  x10 0x87654
addi x10 x10 0x321
```

>

> **Note:** Show Explanation
>
> 1. `lui` sets `x10` to `0x87654000`. Note `0x87654` is 20 bits.
> 2. `addi` sets `x10` to `0x87654321 = 0x87654000 + 0x00000321`, where the latter operand is the sign-extended version of the 12-bit immediate `0x321`.
>

> **Tip:** Example 2: Edge Case
> Translate `li x10 0xB0BACAFE` to real instructions.
>
> Does not work:
>

```bash
lui  x10 0xB0BAC
addi x10 x10 0xAFE
```

>
> Solution:
>

```bash
lui  x10 0xB0BAD
addi x10 x10 0xAFE
```

> **Note:** Show Explanation
>
> Let's first consider the strawman[^strawman], which **does not work**:
>
> [^strawman]: Wikipedia: [Straw Man](https://en.wikipedia.org/wiki/Straw_man)
>

```bash
lui  x10 0xB0BAC
addi x10 x10 0xAFE
```

>
> Remember, the `addi` instruction **sign-extends** the 12-bit immediate `imm`. If the sign bit of `imm` is set, then `imm` is negative, **subtracting 1** from the upper 20 bits set by the previous `lui` instruction.
>
> 1. `lui` sets `x10` to `0xB0BAC000`.
> 2. `addi` sets `x10` to `0xB0BAC000 + 0xFFFFFAFE`, because the 12-bit immediate `0xAFE` is a two's complement negative number. `x10` is then set to `0xB0BABAFE`.
>
> fig-li-lui-strawman "cutely"[^pain] illustrates this "subtraction by one" using hexadecimal arithmetic and algebraic properties.
>
> [^pain]: For some definition of "cute"; here, "cool math"
>

![Arithmetic example showing the addition of hexadecimal value 0xB0BAC000 with 0xFFFFFAFE to produce the resulting 0xB0BABAFE word. The arithmetic is separated into an addition of the least significant three nibbles with three 0s, and the most significant 5 nibbles added to -1, represented with five hexadecimal Fs.](/learn/cs61c/assets/rv-isa-formats-ii-li-lui-strawman.webp)

*When `addi`'s immediate `imm` is signed, a naive `lui` immediate `immu` will yield an incorrect numeric constant.*

>
> To solve this, know that `addi` will always follow `lui` when resolving a `li` pseudoinstruction, and `addi` will always sign-extend its immediate `imm`. So if `addi`'s 12-bit `imm` field is negative, **proactively add 1** to `lui`'s 20-bit `immu` field:
>

```bash
lui  x10 0xB0BAD
addi x10 x10 0xAFE
```

>
> 1. `lui` sets `x10` to `0xB0BAD000`.
> 2. `addi` sets `x10` to `0xB0BAD000 + 0xFFFFFAFE`, because the 12-bit immediate `0xAFE` is a two's complement negative number. `x10` is then set to `0xB0BACAFE`.
>

### Add Upper Immediate to PC

Coming soon. Used for [J-Type instructions](#learning-outcomes-2).

| Instruction | Name | Description |
| :--- | :--- | :--- |
| `auipc rd immu` | Add Upper Imm to PC | `imm = immu << 12`<br/>`R[rd] = PC + imm` |

### U-Type: Fields

In order to translate `lui` and `auipc` to machine code, we need an instruction format that supports 20-bit immediates.
The U-Type instruction format is only used by `lui` and `auipc` and is the one of the last rows of the [instruction format table](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types) of the [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card).

![U-type instruction format layout with syntax opname rd immu and fields imm[31:12] (bits 31–12), rd (bits 11–7), and opcode (bits 6–0); additional notes specify that immu is the upper 20 bits of a 32-bit immediate produced by shifting that field left by 12.](/learn/cs61c/assets/rv-isa-formats-ii-u-type.webp)

*The U-Type Instruction Format.*

U-Type has only three fields (fig-u-type):

* **Register operand**: The U-Type field `rd` is the destination register to put the immediate.

* **Opcode**: The U-Type field `opcode` specifies the operation: `auipc` or `lui` (tab-u-type).

* **Constant operand**: The **upper immediate field** (we'll call it `immu`) specifies a 20-bit immediate value. `immu` is **left-shifted** by 12 to form the upper 20 bits of a 32-bit numeric constant `imm` (fig-u-type-immu).

| Instruction | imm[31:12] ("immu") | rd | opcode |
| :-- | :-- | :-- | :-- |
| `auipc` | `imm[31:12]` | `rd` | `0010111` |
| `lui` | `imm[31:12]` | `rd` | `0110111` |

## Summary

### And in Conclusion$\dots$

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): '[CS61C FA20] Lecture 12.4 - RISC-V Instruction Formats II: Summary'<https://www.youtube.com/embed/Ntp8UOhJleU>

>

#### Instruction Translation

Recall that every instruction in RISC-V can be represented as a 32-bit binary value, which encodes
the type of instruction, as well as any registers/immediates included in the instruction. To convert
a RISC-V instruction to binary, and vice-versa, you can use the steps below. The 61C reference
sheet will be very useful for conversions!

**RISC-V ⇒ Binary**

1. Identify the instruction type (R, I, I*, S, B, U, or J)
2. Find the corresponding instruction format
3. Convert the registers and immediate value, if applicable, into binary
4. Arrange the binary bits according to the instruction format, including the opcode bits (and possibly funct3/funct7 bits)

**Binary ⇒ RISC-V**

1. Identify the instruction using the opcode (and possibly funct3/funct7) bits
2. Divide the binary representation into sections based on the instruction format
3. Translate the registers + immediate value
4. Put the final instruction together based on instruction type/format

Below is an example of a series of RISC-V instructions with their corresponding binary translations.

| `example.S` | `example.bin` |
| :--- | :--- |
| `main:`| (N/A) |
| `addi sp,sp,-4` | `11111111110000010000000100010011` |
| `sw   ra 0(sp)` | `00000000000100010010000000100011` |
| `addi s0 sp 4`  | `00000000010000010000010000010011` |
| `mv   a0 a5`    | `00000000000001111000010100010011` |
| `call printf`   | `00000000010001000000000011101111` |
| `...` | (omitted)

### Textbook Readings

P&H 2.5, 2.10

<!-- ## Additional References -->

### Exercises

Check your knowledge!

#### Conceptual Review

**Official exercise (think it through yourself first, then expand the solution to compare)**

1. **True or False**: In RISC-V, the opcode field of an instruction determines its type (R-Type,S-Type, etc.).

<details>
<summary>Official Solution</summary>


**True.** The opcode field of an instruction uniquely identifies the instruction type and allows us to identify the instruction format we’re working with. The opcode is located in the lowest 7 bits of the machine instruction (bits 0-6).

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

2. **True or False**: In RISC-V, the instruction li x5 0x44331416 will always be encoded in 32 bits when translated into binary.

<details>
<summary>Official Solution</summary>


**False.** This is a bit of a trick question. It is true that every regular instruction in RISC-V will always be encoded in 32-bits. However, `li` is actually a pseudo-instruction! Recall that pseudo-instructions can translate into one or more RISC-V instructions. In this case, li will be translated into an `addi` and `lui` instruction. Therefore, `li x5 0x44331416` will actually be encoded in 64-bits, as it represents two RISC-V instructions.

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

3. **True or False**: We can use a branch instruction to move the PC by one byte.

<details>
<summary>Official Solution</summary>


**False.** Branch instruction offsets have an implicit zero as the least significant bit, so we can only move the PC in offsets divisible by 2 (refer back to [this section](#learning-outcomes-2) for an explanation why this is!). The full offset for a branch instruction will be the 13-bit offset `{imm[12:1], 0}`, where we take the immediate bits from our instruction’s binary encoding and add the implicit zero.

</details>

#### Short Exercises

**Official exercise (think it through yourself first, then expand the solution to compare)**

1. Convert the following RISC-V registers into their binary representation:
* `s0`
* `sp`
* `x9`
* `t4`

<details>
<summary>Official Solution</summary>

Note that since we have 32 different registers in RISC-V, we need 5 bits to encode them.
Looking at the 61C reference sheet, we can see that `s0` refers to the `x8` register. To get the final answer, we convert 8 into binary: `0b01000`. Following the same procedure as above, we get the rest of the answers...
* `s0`: `x8` = `0b01000`
* `sp`: `x2` = `0b00010`
* `x9`: `x9` = `0b01001`
* `t4`: `x29` = `0b11101`

</details>