> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Machine Language

### Learning Outcomes

* Know that machine instructions follow instruction formats.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 11.1 - RISC-V Instruction Formats I: Intro" <https://www.youtube.com/embed/DsDnNqL4gCo>

>

Recall from [earlier](/courses/cs61c/learn/lec03#introduction) that an ISA specifies [assembly instructions](/courses/cs61c/learn/lec09#assembly-language), machine instructions, and fundamental architecture features like [registers](/courses/cs61c/learn/lec09#rv32i-registers), [memory access](/courses/cs61c/learn/lec10#learning-outcomes), and [instruction execution](/courses/cs61c/learn/lec11#learning-outcomes).

To fully utilize the ISA, we must write [machine instructions](/courses/cs61c/learn/lec09#machine-language), which are the bit representations of assembly instructions.

> **Note:** Program binaries are ISA-dependent
>
> Programs are distributed in binary form, i.e., as assembled machine code. Programs are each bound to a specific instruction set, and there are different instruction sets for different architectures (e.g., phone vs. PC). A RISC-V program executable will not run on an Intel machine![^backwards-compatible]
>
> [^backwards-compatible]: That being said, many instruction sets are backwards-compatible and evolve over time. e.g., latest PCs with x86 ISA today can still run programs from Intel 8088 (1981)!
>

### Instruction Formats

In our discussion of [instruction execution](/courses/cs61c/learn/lec11#learning-outcomes) and the program counter, we learned that all RV32I instructions are [word sized](/courses/cs61c/learn/lec11#the-program-counter-pc).[^instruction-word] Simplification works for RISC-V: Instructions are same size as a data word (32 bits) so that they can leverage the same hardware for memory access.

How do we go about translating `add x1 x2 x3` to the 32-bit word `00000000001100010000000010110011`?

[^instruction-word]: We cover RV32I (32-bit integer instructions). The same 32-bit instructions are used for RV32, RV64, RV128.

RISC-V defines six basic **instruction formats**, where similar instructions use the same format. Each instruction format divides an instruction word into **fields**; each field tells the processor something about the instruction.

We hope you treat these two chapters like a puzzle hunt, where you learn how to decipher the rightmost columns of the [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card) and the [Instruction Types](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types) table.

* This chapter: R-Type, I-Type, S-Type
* Next chapter: B-Type, U-Type, J-Type

## R-type Instruction Format

### Learning Outcomes

* Identify an instruction format type by the `opcode` field.
* Translate between R-type assembly instructions and machine instructions.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 11.2 - RISC-V Instruction Formats I: R-Format Layout" <https://www.youtube.com/embed/MpFv2_nuXv4>

>

Like with [IEEE 754 floating point numbers](/courses/cs61c/learn/lec08#ieee-754-single-precision-floating-point), the 32 bits of a machine instruction are split into fields. Like floating point, each field has a **name** and occupies a given set of bit positions (and therefore has a fixed width). Unlike floating point, the field names and locations themselves depend on the **instruction type**.

As an example, an R-type instruction is shown in fig-opcode-field. The field named `opcode` occupies the least-significant bits (bit positions 0 to 6); the `opcode` field is 7 bits wide. Also notice that the assembly instruction `opname rd rs1 rs2` shares _some_ nomenclature with instruction fields, _but not all_. For example, `rs1`, `rs2`, and `rd` are field names, but `opname` is not.

![Template for reading a 32-bit RISC-V instruction word: annotations show bit positions, field names (for example opcode), and field widths; the bar is partitioned into funct7, rs2, rs1, funct3, rd, and opcode from bits 31 down to 0.](/learn/cs61c/assets/rv-isa-formats-i-opcode-field.webp)

*Field names and locations depend on the instruction format.*

> **Note:** Instruction formats specify which fields are where!
> Different instruction formats may have different fields. Sometimes, different formats may specify _different places_ for the same field name!

> **Tip:** Use `opcode` to determine instruction format!
>
> Fortunately, all RISC-V [instruction formats](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types) reserve the 7 lowest bits to the `opcode` field. Each instruction format is assigned a **distinct** set of opcode values.
>
> When translating a machine instruction to assembly, the hardware first looks at the 7-bit `opcode` **first** to identify the instruction format type. **Once the format type is identified**, the hardware then knows how to treat the rest of the instruction.

### R-Type: Fields

The R-Type instruction format is the first row of the [instruction format table](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types) of the [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card). All **register-register arithmetic instructions use R-Type** (the "R" is for Register). We now use "arithmetic" to encompass arithmetic and bitwise operations: `add`, `xor`, `sll`, etc. 
We recommend you reference the [arithmetic instructions table](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-arithmetic) as you explore the R-Type instruction format below.

fig-r-type (fig-opcode-field with less annotation) shows the R-Type format. Notice that all register-register arithmetic instructions follow the same assembly instruction syntax `opname rd rs1 rs2`.

![RISC-V R-type layout depicting assembly format: opname rd rs1 rs2 above a 32-bit bar with fields funct7 (bits 31–25), rs2 (bits 24–20), rs1 (bits 19–15), funct3 (bits 14–12), rd (bits 11–7), and opcode (bits 6–0), with rs1 and rs2 as source registers and rd as a destination register.](/learn/cs61c/assets/rv-isa-formats-i-r-type.webp)

*The R-Type Instruction Format.*

**Register operands**: The three R-Type fields named  `rs1`, `rs2`, `rd` map to their equivalent assembly instruction operands. Each field is a 5-bit unsigned integer ($0$ to $31$) corresponding to a register number (`x0-x31`). Register names (e.g., `a0`) are translated first into their register number (e.g., `x10`), then their bit pattern (e.g., `01010`).

* `rs1`: “Source” Register, first operand
* `rs2`: "Source" Register, second operand
* `rd`: "Destination" Register gets the result of the arithmetic computation.

**Other fields**: The assembly instruction operation `opname` is mapped across three fields:

* `opcode`: All R-type instructions have the same 7-bit opcode: `0110011`.
* `funct3`, `funct7`: The arithmetic operation to perform. `funct3` field is 3 bits wide; `funct7` is 7 bits wide.

> **Note:** Why do we use 17 bits to specify the operation/opcode?
> Across the entire base RV32I instruction set, there are certainly fewer instructions than the $2^{32}$ possible representable things in a 32-bit word, so some redundancy is unavoidable. Good design demands good premises.
>
> Different instruction formats **reuse the same bit positions for the same fields wherever possible**. Keeping the instruction formats as similar as possible reduces hardware complexity. The register fields `rs1`, `rs2`, and `rd` are therefore prioritized, and opcode fields like `funct3` and `funct7` occupy the remaining bits.
>

### Assembly Instruction $\rightarrow$ Machine Instruction

Consider fig-rtype-add-example, which translates `add x18 x19 x10` to a machine instruction.

![Encoding of add x18 x19 x10: funct7 is 0b0000000, rs2 is 0b01010 for register x10, rs1 is 0b10011 for register x19, funct3 is 0b000, rd is 0b10010 for register x18, and opcode is 0b0110011, with arrows tying add to funct7 and funct3 and register names to their five-bit fields.](/learn/cs61c/assets/rv-isa-formats-i-rtype-add-example.webp)

*The R-Type instruction `add x18 x19 x10`.*

> **Note:** Translate instructions from assembly to machine code
>
> 1. **Determine instruction format type**. Use the [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card).
>
> 1. **Determine operation field codes**. Use the [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card) to determine the `opcode` and (if applicable) `funct3` and `funct7`.
>
> 1. **Translate registers, immediates, etc.**
>
> 1. (if needed for human readability) **Convert to hexadecimal**.
>

1. **Determine instruction format type**. `add` is R-type because it performs arithmetic on two register operands. We use the [arithmetic instructions table](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-arithmetic) on the RISC-V green card.

1. **Determine operation field codes**.

    * `opcode`: `0110011` (for all R-Type instructions).
    * `funct3`: `000` for `add`
    * `funct7`: `0000000` for `add`

1. **Translate registers, immediates, etc.**

    * `rs1`: Register `x19`. Translate $19$ to 5-bit unsigned integer representation `10011`.
    * `rs2`: Register `x10`. Translate $10$ to 5-bit unsigned integer representation `01010`.
    * `rd`: Register `x18`. Translate $18$ to 5-bit unsigned integer representation `10010`.

1. (if needed) Convert to hexadecimal.

    * We leave this as an exercise to you!

### Machine Instruction $\rightarrow$ Assembly Instruction

Steps for translating machine code into assembly:

1. If needed, convert to binary. Then, find the opcode and use that to determine the instruction format type.
1. Split into fields according to instruction format type.
1. For R-Type, determine the assembly instruction `opname` with the `funct3`, `funct7` fields.
1. For R-Type, determine register operands and (if needed) register names.

The last two steps are **R-Type**-specific. In general, you should always do the first two steps, regardless of instruction format type. Then, perform type-specific conversions to reconstruct the original assembly instruction.

> **Tip:** Quick Check
>
> Translate this word into a RISC-V instruction:
> `0x01B342B3`.
>
> In binary: `0b0000 0001 1011 0011 0100 0010 1011 0011`.
>
> * **A.** `slt  x5  x6 x27`
> * **B.** `slt x27  x5  x6`
> * **C.** `slt  x5 x27  x6`
> * **D.** `xor s11  t0  t1`
> * **E.** `xor  t0  t1 s11`
> * **F.** `xor  t0 s11  t1`
> * **G.** Something else

> **Note:** Show Answer
>
> **E.** `xor  t0  t1 s11`
>

Explanation:

1. We have already converted `0x01B342B3` to binary: `0b0000 0001 1011 0011 0100 0010 1011 0011`.

    **Then, find the opcode and use that to determine the instruction format type.** The `opcode` field is always the lowest 7 bits of the instruction, regardless of format. `0110011` is the opcode for R-Type instructions.

2. **Split into fields according to instruction format type.**. For translation, it is not particularly useful to visually space out nybbles, as above. In fig-practice-hex-xor, the 32-bit pattern above is visually split into the six fields of the R-Type instruction format.

![Worked R-type example: funct7 is 0b0000000, rs2 is 0b11011, rs1 is 0b00110, funct3 is 0b100, rd is 0b00101, and opcode is 0b0110011, corresponding to xor x5 x6 x27 once fields are translated.](/learn/cs61c/assets/rv-isa-formats-i-practice-hex-xor.webp)

*Once an instruction's type is known, the instruction bits can be mapped to fields.*

3. **Determine the assembly instruction `opname`**. The `funct3` field is `100`; the `funct7` field is `0000000`. We look up these fields on our [green card](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-arithmetic) and discover the instruction is `xor`.

4. **Determine registers**. Use the [register convention table](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-calling-convention) for register names.

    * `rd`: `00101` is $5$, so register `x5`, aka `t0`.
    * `rs1`: `00110` is $6$, so register `x6`, aka `t1`
    * `rs2`: `11011` is $27$, so register `x27`, aka `s11`.

Given the above, the instruction is **E.** `xor  t0  t1 s11`.

### Design Decisions for R-Type

Consider all 10 R-Type instructions shown in tab-r-type, which is a reformatting of the rightmost columns of the [equivalent table](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-arithmetic) on the RISC-V green card.

Analyze this table. What do you notice? What do you wonder? The below discussion questions practice the following:

1. Read and interpret instruction fields
1. Develop your design intuition for architecture.

| Instruction | funct7 | rs2 | rs1 | funct3 | rd | opcode |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `add` | `0000000` | `rs2` | `rs1` | `000` | `rd` | `0110011` |
| `sub` | `0100000` | `rs2` | `rs1` | `000` | `rd` | `0110011` |
| `and` | `0000000` | `rs2` | `rs1` | `111` | `rd` | `0110011` |
| `or` | `0000000` | `rs2` | `rs1` | `110` | `rd` | `0110011` |
| `xor` | `0000000` | `rs2` | `rs1` | `100` | `rd` | `0110011` |
| `sll` | `0000000` | `rs2` | `rs1` | `001` | `rd` | `0110011` |
| `srl` | `0000000` | `rs2` | `rs1` | `101` | `rd` | `0110011` |
| `sra` | `0100000` | `rs2` | `rs1` | `101` | `rd` | `0110011` |
| `slt` | `0000000` | `rs2` | `rs1` | `010` | `rd` | `0110011` |
| `sltu` | `0000000` | `rs2` | `rs1` | `011` | `rd` | `0110011` |

> **Tip:** Discussion Question 1
> R-Type: How many unique `opcode`’s?

> **Note:** Show Explanation
> One `opcode` for all R-Types: `0110011`.

> **Tip:** Discussion Question 2
> R-Type: How many unique `funct3`’s? unique `funct7`’s?

> **Note:** Show Explanation
>
> * `funct3`: 8 unique, despite there being 10 instructions.
> * `funct7`: 2 unique. The remaining two instructions vary in `funct7` fields.

> **Tip:** Discussion Question 3
> Which instructions share `funct3` fields? What are their corresponding `funct7` fields?

> **Note:** Show Explanation
>
> * `funct3` field `000`: `add` and `sub`. To differentiate, look at `funct7` field.
>     * `sub` has a `1` in bit 30, whereas `add` does not.
> * `funct3` field `101`: `srl`, `sra`.  To differentiate, look at `funct7` field.
>     * `sra` has a `1` in bit 30, whereas `srl` does not.
>

> **Tip:** Discussion Question 4
> For the instructions you found in the previous part, how _else_ are they similar? Why might this be useful?

> **Note:** Show Explanation
>
> We have pre-expanded this box because it is so important.
>
> * `add` and `sub` can share hardware. To execute `sub rd rs1 rs2` with an `add`, the hardware should negate register `rs2` value. Bit 30 is therefore a **flag**, or boolean indicator, that indicates when it is necessary to perform a two's complement **negation** of the bits of `rs2` before adding (for `sub`). If Bit 30 is off, just `add` like normal.
> * `srl` and `sra` are both right-shifts and can share hardware. The difference is **sign-extension**. Bit 30 is therefore a flag that indicates when it is necessary to sign-extend and insert leading `1`'s (for `sra`). If Bit 30 is off, just zero-extend for `srl`.

## I-Type

### Learning Outcomes

* Translate between I-type assembly instructions and machine instructions.
* Reason about why load and `jalr` are I-Type instructions.
* Translate `jr` and `ret` pseudoinstructions to machine instructions.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 11.3 - RISC-V Instruction Formats I: I-Format Layout" <https://www.youtube.com/embed/EtLGVuSFwkU>

>

We now turn to our next instruction format: I-Type. While the "I" is for Immediate, the I-Type instruction format is used for a variety of instructions:

* **Register-immediate** arithmetic instructions
* Load instructions
* The `jalr` instruction
* (out of scope) Environment calls and breakpoints

The I-Type instruction format is the second and third rows of the [instruction format table](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types).

### I-Type: Fields

We first discuss arithmetic instructions of the form `opname rd rs1 imm` like `addi`, `xori`, etc. The format is shown in fig-i-type:

![RISC-V I-type layout: assembly opname rd rs1 imm above a 32-bit bar with imm[11:0] (bits 31–20), rs1 (bits 19–15), funct3 (bits 14–12), rd (bits 11–7), and opcode (bits 6–0), labeling the 12-bit immediate, source register, and destination register fields.](/learn/cs61c/assets/rv-isa-formats-i-i-type.webp)

*The I-Type Instruction Format.*

I-Type Fields:

* **Register operands**: Notice that the register fields  `rs1` and `rd` are in the same positions in I-Type and [R-type](#r-type-fields); this intentional design reduces hardware complexity.
* **Constant operand**: The **immediate field**[^imm-reminder] `imm` specifies a 12-bit-wide numeric constant. The I-Type has no second source register `rs2`, so `imm` reuses those bit positions to encode a larger numeric constant across bits 15 to 31.

    The 12-bit immediate is a two's complement integer with range $-2^{11} = -2048$ to $2^{11} - 1 = 2047$. Before using this 12-bit-wide value in an operation, the hardware **sign-extends** it to a 32-bit-wide value.
* **Operation fields**: `opcode`, `funct3`

[^imm-reminder]: Again, immediates are called as such because their bit patterns are directly encoded into the machine instruction.

### Assembly Instruction $\rightarrow$ Machine Instruction

Consider fig-itype-addi-example, which translates `addi x15 x1 -50` to a machine instruction.

![Encoding of addi x15 x1 -50: imm[11:0] holds two’s complement 0b111111001110 for -50, rs1 is 0b00001 for x1, funct3 is 0b000 for add, rd is 0b01111 for x15, and the opcode is 0b0010011 for I-type arithmetic.](/learn/cs61c/assets/rv-isa-formats-i-itype-addi-example.webp)

*The I-Type instruction `addi x15 x1 -50`.*

We follow the [steps for translating assembly into machine code](#assembly-instruction-machine-instruction) from earlier:

1. **Determine instruction format type**. `addi` is I-type because it performs arithmetic between a register operand and a constant operand. We use the [arithmetic instructions table](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-arithmetic) on the RISC-V green card.

1. **Determine operation field codes**.

    * `opcode`: `0010011` for all register-immediate arithmetic instructions
    * `funct3`: `000` for `add`

1. **Translate registers, immediates, etc.**

    * `rs1`: Register `x1`. Translate $1$ to 5-bit unsigned integer representation `00001`.
    * `rd`: Register `x15`. Translate $15$ to 5-bit unsigned integer representation `01111`.
    * `imm`: $-50$ as 12-bit two's complement:
        * $+50$ is `0000 0011 0010`.
        * Flip bits: `1111 1100 1101`.
        * Add one to get $-50$: `1111 1100 1110`.

1. (if needed) Convert to hexadecimal.

    * We leave this as an exercise to you!

### I-Type vs. R-Type

fig-comparison-itype-rtype compares the two instruction formats we have seen so far:

![Side-by-side R-type and I-type instruction format comparison: both formats share bit positions for opcode, rd, funct3, and rs1; R-type uses bits 31–20 for funct7 plus rs2, while I-type replaces that region with a 12-bit immediate imm[11:0].](/learn/cs61c/assets/rv-isa-formats-i-comparison-itype-rtype.webp)

*I-Type instruction set comparison to R-Type instruction set.*

Again, good design demands good compromises. If we only had the single R-Type format and specified `imm` as a 5-bit field replacing `rs2`, then we'd only be able to represent 32 immediate values. The I-Type field therefore expands the `imm` field across the R-type's `rs2` and `funct7` fields to at least guarantee we can represent a wider range of $2^{12}$ immediate values.

The I-type design's consistency with R-type simplifies how hardware processes these two instruction formats. Constants are frequently short and can fit into the 12-bit `imm` field. For larger constants, we must use additional instructions like `lui` (load upper-immediate), which we discuss later.

Notice the 3-bit `funct3` field is not sufficient to specify the 9 register-immediate arithmetic instructions, much less any load instructions. The I-Type therefore still has a few details. Onward!

### Arithmetic Shifts ("I*-Type")

While there is no official "I*-Type" instructions, the [RV32I Unprivileged Manual](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-5-1-integer-register-immediate-instructions) says:

> Shifts by a constant are encoded as a specialization of the I-type format.

In this course we will call these "I*-Type" (where the asterisk is "mostly I-Type, save some details"). Consider tab-istar-type and the following excerpt from the manual:

> The operand to be shifted is in rs1, and the shift amount is encoded in the lower 5 bits of the I-immediate field. The right shift type is encoded in bit 30.

| Instruction | imm[11:5] | imm[4:0] | rs1 | funct3 | rd | opcode |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `slli` | `0000000` | `imm[4:0]` | `rs1` | `001` | `rd` | `0010011` |
| `srli` | `0000000` | `imm[4:0]` | `rs1` | `101` | `rd` | `0010011` |
| `srai` | `0100000` | `imm[4:0]` | `rs1` | `101` | `rd` | `0010011` |

Observations:

* Arithmetic bitshift operations need only a 5-bit **unsigned** immediate, in `imm[4:0]`. The maximum bitshift is 31; anything larger will shift all data off the register, which is 32 bits wide.

* The upper seven bits[^itype-funct7] are **not** part of the immediate and used very similarly to the `funct7` field for R-Type instructions `sll`, `srl`, and `sra`.

    * Like with R-type, Bit 30 is a flag that indicates when it is necessary to sign-extend.
    * If Bit 30 is on, insert leading `1`'s (for `srai`).
    * If Bit 30 is off, just zero-extend for `srli` (and `slli`, where left-shifts are only ever logical).

[^itype-funct7]: The course [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card) labels these upper 7 bits as "funct7"–a misnomer, because I-Types don't have a `funct7` field. As per the [RISC-V Unprivileged Manual](https://docs.riscv.org/reference/isa/unpriv/rv32.html#2-5-1-integer-register-immediate-instructions) these upper 7 bits should really be relabeled `imm[11:5]`–part of the `imm[11:0]` field, but not considered part of the numeric constant.

### Load Instructions

Remember, instruction formats are simply just formats. The operation specifies what the hardware actually does. However, keeping the same instruction format allows us to simplify and reuse certain hardware.

**Load instructions** are one such example.
Recall from an [earlier section](/courses/cs61c/learn/lec10#load-word):

> The **load word** instruction:
> 
> * **Computes a memory address** `R[rs1]+imm`
> * **Load a word** from this address in memory, `M[R[rs1] + imm][31:0]` into a **destination register**, `rd`.

Loads can therefore use the I-Type instruction format (fig-load-operation-isa):

* `imm`, `rs1`, `rd` fields
* `opcode` (as all instructions do). Loads use opcode `000 0011`.
* `funct3` specifies partial loads and signed/unsigned loads.

![I-type layout for loads: syntax loadop rd imm(rs1) with immediate imm[11:0] as a byte offset added to the base rs1, funct3, rd as destination of the loaded value, and the load opcode field; color-coding differentiates the immediate, source register, and destination register.](/learn/cs61c/assets/rv-isa-formats-i-load-operation-isa.webp)

*Load instructions use I-Type instruction format.*

Observations:

* The fact that loads perform a memory access is irrelevant to how we specify the instruction. The instruction bits simply provide enough information for the hardware to decode and execute the correct instruction.
* Loads _do_ share some similarities with other I-Type instructions. Notably, loads also perform **register-immediate addition** to compute the memory address as `R[rs1] + imm`. Loads can therefore reuse any hardware needed for register-immediate arithmetic instructions.

We recommend reviewing [the earlier chapter](/courses/cs61c/learn/lec10#learning-outcomes-1) for the description of each load instruction in tab-i-type-loads.

| Instruction | imm[11:0] | rs1 | funct3 | rd | opcode |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `lb` | `imm[11:0]` | `rs1` | `000` | `rd` | `0000011` |
| `lbu` | `imm[11:0]` | `rs1` | `100` | `rd` | `0000011` |
| `lh` | `imm[11:0]` | `rs1` | `001` | `rd` | `0000011` |
| `lhu` | `imm[11:0]` | `rs1` | `101` | `rd` | `0000011` |
| `lw` | `imm[11:0]` | `rs1` | `010` | `rd` | `0000011` |

#### Load Example

> **Tip:** Quick Check
>
> Translate `lw x14 8(x2)` to a machine instruction.
>

> **Note:** Show Explanation
>

![Encoding of lw x14 8(x2): imm[11:0] 0b000000001000 for offset 8, rs1 is 0b00010 for register x2, funct3 is 0b010, rd is 0b01110 for x14, and opcode is 0b0000011 for loads.](/learn/cs61c/assets/rv-isa-formats-i-practice-lw.webp)

*The I-Type instruction `lw x14 8(x2)`.*

>
> We follow the [steps for translating assembly into machine code](#assembly-instruction-machine-instruction) from earlier:
>
> 1. **Determine instruction format type**. `lw` is I-type. We use the [memory table](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-memory) on the RISC-V green card.
>
> 1. **Determine operation field codes**.
>
>     * `opcode`: `0000011` for load instructions
>     * `funct3`: `010` for load **word**
>
> 1. **Translate registers, immediates, etc.**
>
>     * `rs1`: Base Register `x2`. Translate $2$ to 5-bit unsigned integer representation `00010`.
>     * `rd`: Register `x14`. Translate $14$ to 5-bit unsigned integer representation `01110`.
>     * `imm`: address offset $+8$ as 12-bit two's complement: `0000 0000 1000`.

### `jalr`: I-Type

We recommend reviewing [jump instructions](/courses/cs61c/learn/lec12#jump-instructions) before continuing:

> **J**ump **a**nd **L**ink **R**egister (`jalr rd rs1 imm`). Link the "return address" (`PC + 4`) to a register `rd`. Then perform an unconditional jump by setting `PC` to `R[rs1] + imm`.

The `jalr` instruction can also be supported with the I-Type format (fig-jalr-isa):

* `imm`, `rs1`, `rd` fields
* `opcode` (as all instructions do). `jalr` uses opcode `110 0111`.
* `funct3` is not particularly needed, since there is only one `jalr` instruction. However, because the I-Type format requires it, `jalr` uses `000`.

![I-type jalr layout including the immediate field imm[11:0] as an offset added to source register rs1 to form the jump target, funct3, rd receiving the link value PC plus four, and opcode; annotations differentiate the offset, base register, and link destination.](/learn/cs61c/assets/rv-isa-formats-i-jalr-isa.webp)

*jalr instruction format. The program counter is updated to the base register plus a numeric constant, e.g., `PC = R[rs1] + imm`.*

Observations:

* Like with loads, the fact that `jalr` accesses PC is irrelevant to how we specify the instruction. 
* Like with loads, `jalr` also performs **register-immediate addition**, `jalr` can therefore reuse register-immediate arithmetic hardware to compute the jump address `R[rs1] + imm`.

> **Note:** What about `jr` and `ret`?
>
> Pseudoinstructions are not allocated additional `opcode` nor `funct3` specifications, because they are not real RISC-V instructions.
>
> Pseudoinstructions `jr rs1` and `ret` are `jalr x0 rs1 0` and `jalr x0 ra 0`, respectively.

### Design Decisions for I-Type

This section is intended for you to develop your intuition for I-Type instructions using what you learned in this section.

Consider the I-Type instructions[^ebreak-ecall] shown in tab-i-type, which is a reformatting of the rightmost columns of relevant tables on the RISC-V green card.

[^ebreak-ecall]: `ecall`, `ebreak` are out of scope in our discussion, but see more details in the [RISC-V Green Card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card) and the [RISC-V Unprivileged Manual](https://docs.riscv.org/reference/isa/unpriv/rv32.html#ecall-ebreak).

| Instruction | imm[11:0] | rs1 | funct3 | rd | opcode |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `addi` | `imm[11:0]` | `rs1` | `000` | `rd` | `0010011` |
| `andi` | `imm[11:0]` | `rs1` | `111` | `rd` | `0010011` |
| `ori` | `imm[11:0]` | `rs1` | `110` | `rd` | `0010011` |
| `xori` | `imm[11:0]` | `rs1` | `100` | `rd` | `0010011` |
| `slti` | `imm[11:0]` | `rs1` | `010` | `rd` | `0010011` |
| `sltiu` | `imm[11:0]` | `rs1` | `011` | `rd` | `0010011` |
| `lb` | `imm[11:0]` | `rs1` | `000` | `rd` | `0000011` |
| `lbu` | `imm[11:0]` | `rs1` | `100` | `rd` | `0000011` |
| `lh` | `imm[11:0]` | `rs1` | `001` | `rd` | `0000011` |
| `lhu` | `imm[11:0]` | `rs1` | `101` | `rd` | `0000011` |
| `lw` | `imm[11:0]` | `rs1` | `010` | `rd` | `0000011` |
| `jalr` | `imm[11:0]` | `rs1` | `000` | `rd` | `1100111` |
| `ecall` | `000000000000` | `00000` | `000` | `00000` | `1110011` |
| `ebreak` | `000000000001` | `00000` | `000` | `00000` | `1110011` |

| Instruction | imm[11:5] | imm[4:0] | rs1 | funct3 | rd | opcode |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `slli` | `0000000` | `imm[4:0]` | `rs1` | `001` | `rd` | `0010011` |
| `srli` | `0000000` | `imm[4:0]` | `rs1` | `101` | `rd` | `0010011` |
| `srai` | `0100000` | `imm[4:0]` | `rs1` | `101` | `rd` | `0010011` |

> **Tip:** Discussion Question 1
> I-Type: How many unique `opcode`’s?

> **Note:** Show Explanation
> 1. Arithmetic: `0010011`
> 1. Load: `0000011`
> 1. jalr: `1100111`
> 1. Other (`ecall`, `ebreak`): `1110011`

> **Tip:** Discussion Question 2
> Compare the I-Type `funct3` fields to the R-Type `funct3` fields (R-Type [table](#design-decisions-for-r-type) from a previous section).

> **Note:** Show Explanation
>
> Same eight unique `funct3` fields as corresponding R-format operation (remember, no `subi`)
>
> | funct3 | R-Type  | I-Type |
> | :--: | :--: | :--: |
> | `000` | `add` | `addi` |
> | `000` | `sub` | |
> | `111` | `and` | `andi` |
> | `110` | `or` | `ori` |
> | `100` | `xor` | `xori` |
> | `001` | `sll` | `slli` |
> | `101` | `srl` | `srli` |
> | `101` | `sra` | `srai` |
> | `010` | `slt` | `slti` |
> | `011` | `sltu` | `sltiu` |
>

> **Tip:** Discussion Question 3
> In [tab-i-type(b)](#arithmetic-shifts-i-type), what are "I*-Type" instructions, i.e., what kind of arithmetic operations are specified? Why do we only need 5 bits for `imm`? What are the upper 7 bits used for? What similarities are there to R-type?

See explanation [above].

> **Tip:** Discussion Question 4
> Why does load also use I-Type instruction format?
> What about `jalr`?

First question: see explanation [above]. Second question: See a later section.

## S-Type

### Learning Outcomes

* Translate between S-type assembly instructions and machine instructions.
* Reason about why store instructions, `sb`, `sh`, and `sw`, have their own instruction format.
* Reason about why the `imm` immediate field is split into two bitranges in S-Type format.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 11.5 - RISC-V Instruction Formats I: S-Format" <https://www.youtube.com/embed/JmxA8jF-LME>

>

Our next instruction format is S-Type, the format used for **S**tore instructions `sb`, `sh`, and `sw`. While load instructions fit nicely into the [I-Type](#learning-outcomes-2) format, store instructions use registers differently than the instructions we've seen so far. We need a special instruction format to translate store instructions into machine code.

Recall from an [earlier section](/courses/cs61c/learn/lec10#store-word):

> The **store word** instruction:
>
> * **Computes a memory address** `R[rs1]+imm`
> * **Store a word** from register `rs2`, `R[rs2][31:0]`, to this address in memory, `M[R[rs1] + imm][31:0]`.

[Stores](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-memory) therefore need the following fields:

* `rs1`: "base" register which stores the base memory address
* `rs2`: "source" register which stores the data to be stored in memory
* `imm`: 2's complement "offset" to add to the "base" register to form the memory address to use in store (store address = R\[base register\]) + (immediate offset)
* `opcode` (as all instructions do). Stores use opcode `0100011`.
* `funct3` specifies partial stores.

Store instructions have two operand registers, like in [R-type](#learning-outcomes-1) instructions, but do not have a destination register `rd`. Instead, S-type instructions have an immediate value, like in [I-type](#learning-outcomes-2) instructions. Therefore, we use a new instruction format: S-type for "Store"-type.

### S-Type: Fields

The S-Type instruction format is the fourth row of the [Instruction format table](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types) of the [RISC-V green card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card).

The format for these `storeop rs2 imm(rs1)` instructions is shown in fig-s-type:

![RISC-V S-type for stores: syntax is storeop rs2 imm(rs1) with imm split as imm[11:5] and imm[4:0]. rs2 is the data source register, rs1 is the base address source register, and funct3 and opcode specify the type of store; a bracket shows the two immediate pieces concatenating to form imm[11:0] added to the contents of the base register for the target memory address.](/learn/cs61c/assets/rv-isa-formats-i-s-type.webp)

*The S-Type Instruction Format.*

**Register operands**: Notice that the register fields `rs1` and `rs2` are in the same positions in S-Type and R-type; this intentional design reduces hardware complexity.

**Constant operand**: Similar to I-Type, the **immediate field** `imm` specifies a 12-bit-wide immediate value. However, in S-type, the immediate field is split into two different bit positions. The lower 5 bits of the immediate `imm[4:0]` are in bits `[11:7]` and the upper 7 bits `imm[11:5]` are in bits `[31:25]` in the machine code instruction.

The 12-bit immediate is still a two's complement integer with range $-2^{11} = -2048$ to $2^{11} - 1 = 2047$, like in I-type. The difference is that we now have to either split up the bits or put them together to recover the immediate, depending on if we are translating to machine code or to assembly code.

### Assembly Instruction $\rightarrow$ Machine Instruction

Consider the translation of `sw x14 36(x2)` to the machine instruction shown in fig-practice-sw.

![Encoding of sw x14 36(x2): imm[11:5] is 0b0000001, rs2 is 0b01110 for register x14, rs1 is 0b00010 for register x2, funct3 is 0b010, imm[4:0] is 0b00100, and opcode is 0b0100011, concatenating the split immediate and translating the store fields for a word store.](/learn/cs61c/assets/rv-isa-formats-i-practice-sw.webp)

*The S-Type instruction `sw x14 36(x2)`.*

We follow the [steps for translating assembly into machine code](#assembly-instruction-machine-instruction) from earlier:

1. **Determine operation field codes**.

    * `opcode`: `0100011` for all S-Type instructions
    * `funct3`: `010` for `sw`

1. **Translate registers and immediates.**

    * `rs1`: Register `x2`. Translate $2$ to 5-bit unsigned integer representation `0b00010`.
    * `rs2`: Register `x14`. Translate $14$ to 5-bit unsigned integer representation `0b01110`.
    * `imm`: $36$ as a 12-bit two's complement, split into 7 upper-bits and 5 lower-bits:
        * $+36$ is `0b0000 0010 0100`.
        * Split offset bits into upper and lower bit positions as shown in fig-practice-sw-imm: upper-bits `imm[11:5] = 0b0000001`, lower-bits `imm[4:0] = 0b00100`

1. (if needed) Convert to hexadecimal.

    * We leave this as an exercise to you!

![Two-cell table showing how offset 36 is packed into S-type immediate fields: imm[11:5] is 0b0000001 and imm[4:0] is 0b00100, which concatenate to the 12-bit offset.](/learn/cs61c/assets/rv-isa-formats-i-practice-sw-imm.webp)

*Immediate (offset) value for the S-Type instruction `sw x14 36(x2)`.*

### S-Type vs. I-Type vs. R-Type

fig-R-I-S-type-comparison compares the three instruction formats we have seen so far:

![Three 32-bit instruction formats comparing R-type (funct7, rs2, rs1, funct3, rd, opcode), I-type (imm[11:0], rs1, funct3, rd, opcode), and S-type (imm[11:5], rs2, rs1, funct3, imm[4:0], opcode), with shared positions for opcode, funct3, and rs1 and color coding denoting different register and immediate fields.](/learn/cs61c/assets/rv-isa-formats-i-R-I-S-type-comparison.webp)

*S-Type instruction set comparison to I-type and R-Type instruction sets.*

Again, like in I-Type, S-Type instructions expand the `imm` field across the R-Type's `funct7` field. However, in contrast to I-Type, store instructions use a second source operand register `rs2` and need to use bits `[24:20]` to encode which register to use to access the data to be stored to memory.

However, if we only had the 7-bit field replacing `funct7`, then we'd only be able to represent 128 immediate values. Since S-Type instructions do not write to a destination register `rd`, we have another 5-bit field to use to represent a 12-bit `imm` field. The immediate in store instructions represents an offset to be added to a base address. These offset constants are frequently short and can fit into the 12-bit `imm` field.

> **Note:** Why split up the immediate field in S-Type?
>
> RISC-V ISA design prioritizes keeping **register** fields in the same place in the machine code so that these values are easy to find when processing the instruction. We keep the bit positions used for source registers `rs1` and `rs2` (registers we are reading from) and destination register `rd` (register we are writing to) constant.
>
> The processor knows:
>
> * If we are reading the value of a register, the source register `rs1` will be in bits `[19:15]`.
> * If we have a second source register to read from, `rs2` will be in bits `[24:20]` in the instruction.
> * If we are writing a value to a destination register, `rd` will be in bits `[11:7]`.
>
> Immediate values are less critical and can be moved around in the machine code. Since S-Type instructions do not use the `rd` field, we can use these bits to extend the space we have to represent `imm`, but split into two bit positions `[31:25]` and `[11:7]`.
>

The consistency between the three instruction type formats allows for simple hardware design!

### Reference for S-Type Instructions

This section is intended as a reference for S-Type instructions based on what you learned in this section.

Consider the S-Type instructions shown in tab-s-type from the RISC-V green card.

| Instruction | imm[11:5] | rs2 | rs1 | funct3 | imm[4:0] | opcode |
| :-- | -- | -- | -- | -- | -- | --: |
| `sb` | `imm[11:5]` | `rs2` | `rs1` | `000` | `imm[4:0]` | `0100011` |
| `sh` | `imm[11:5]` | `rs2` | `rs1` | `001` | `imm[4:0]` | `0100011` |
| `sw` | `imm[11:5]` | `rs2` | `rs1` | `010` | `imm[4:0]` | `0100011` |

Recall that store instructions write to memory with only specified bytes. We do not need sign/logical extension.

> **Note:** `funct3` Field
>
> Notice that the `funct3` field in S-Type instructions exactly matches those of the load instruction using I-Type format.
>
> * Store/load **byte** (8-bits): `sb` and `lb` both have a `funct3` field of `000`.
> * Store/load **half word** (16-bits): `sh` and `lh` both have a `funct3` field of `001`.
> * Store/load **word** (32-bits): `sw` and `lw` both have a `funct3` field of `010`

<!--

#### TODO: put this somewhere

:::{warning} Why do we use 17 bits to specify the operation?

Remember there are only 10 R-Type, 17 I/I*-Type, and 3 S-Type instructions! Across the entire base RV32I instruction set, there are certainly fewer instructions than the $2^32$ possible representable things in a 32-bit word, so some redundancy is unavoidable.

More importantly, we will see that to simplify architecture design, different instruction formats **reuse the same bit positions for the same fields wherever possible**. The register fields `rs1`, `rs2`, and `rd` are therefore prioritized, and fields like `funct3` and `funct7` occupy the remaining bits.

:::

-->

## Summary

### And in Conclusion$\dots$

Simplification works for RISC-V: Instructions are same size as a data word (32 bits) so that they can leverage the same hardware for memory access.

This chapter covers three (of the six) machine language instruction formats:

* R-Type
* I-Type
* S-Type

### Textbook Readings

P&H 2.5, 2.10

### Additional References