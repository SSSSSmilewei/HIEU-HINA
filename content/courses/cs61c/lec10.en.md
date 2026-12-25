> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Load from, Store to

### Learning Outcomes

* Remember the adage: Load _from_ memory, Store _to_ memory.
* Explain why an ISA needs to define instructions for accessing memory.

> **Note:** 🎥 Lecture Video - Load from, Store to
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 08.1 - RISC-V lw, sw, Decisions I: Storing in Memory" <https://www.youtube.com/embed/wXGhuhLKkqg>

>
> Until 7:33[^egg-test]. Beyond that, there is a useful review of endianness, which we have covered in an [earlier section](/courses/cs61c/learn/lec06#learning-outcomes-1).
>
> [^egg-test]: This lecture video starts with an amusing egg test. I personally believe it will help you grasp the concepts of the P&H textbook, but I haven't tried it out yet.
>

Because registers are scarce, it is important to be cautious and reuse them as temporary storage. Generally, it is the job of an optimizing compiler to minimize register footprint. However, when we work with larger amounts of data, we have to "spill" out of the registers and over to memory.

RISC-V defines instructions for accessing memory. 
Recall our basic computer layout (see the figure below). The processor communicates with memory by issuing **addresses** to read or write data:

* **Load from** memory: Reading data from the memory into the processor.
* **Store to** memory: Writing data from the processor to the memory.

> **Note:** Which "direction" for memory access?
>
> As computer architects, our world is processor-centric–because that's where all the action happens. So the direction of this operation is with respect to the operation: load _from_, store _to_.
>
> It is important to practice using the correct terminology; doing so will help you better internalize core concepts!

### RISC-V is Load-Store

RISC-V is known as a [load-store architecture](https://en.wikipedia.org/wiki/Load%E2%80%93store_architecture)[^load-store]—referring to how it defines memory access and operations on data (see the figure below).

![Processor-centric diagram: register x4 faces a four-byte word in memory at 0x100 with byte offsets plus zero through plus three. A purple arrow labeled load from points memory to the register; a green arrow labeled store points from the register to memory, demonstrating how the load and store operations work.](/learn/cs61c/assets/rv-data-transfer-load-store.webp)

*Load and store between register and memory.*

RISC-V only permits operations on data in **registers**. Any operations on data from memory must involve multiple instructions:

1. **Load** in the data from memory into registers
2. **Execute** the operation on registers in the processor.
3. (if needed) **Store** the data back to memory.

[^load-store]: Other models exist, often in CISC land. The x86 ISA permits arithmetic operations where one operand is in memory and the other is in a register.

RISC-V defines a set of `load` and `store` instructions for moving data between memory and registers. Let's check these instructions out!

## Data Transfer Instructions

### Learning Outcomes

* Use load and store assembly instructions and compute memory addresses as base register plus immediate offset.
* Sign-extend signed partial loads with `lb` and `lh`.
* Explain why partial stores do not need to sign- or zero-extend.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 08.2 - RISC-V lw, sw, Decisions I: Data Transfer Instructions" <https://www.youtube.com/embed/Vo2WL9acC5M>

>
> 5:00 onwards
>

### RISC-V Data Transfer Basics

Consider the memory access syntax for loading and storing words shown in the table below:

| Instruction | Name | Description |
| :--- | :--- | :--- |
| `lw rd imm(rs1)` | Load Word | `R[rd] = M[R[rs1] + imm][31:0]`[^verilog] |
| `sw rs2 imm(rs1)` | Store Word | `M[R[rs1] + imm][31:0] = R[rs2][31:0]`[^verilog] |

[^verilog]: Like before, we use Verilog syntax to more precisely define the operation, but you aren't expected to learn Verilog for this course.

#### Load Word

The **load word** instruction:

* **Computes a memory address** `R[rs1]+imm`
* **Load a word** from this address in memory, `M[R[rs1] + imm][31:0]`...
* ...into a **destination register**, `rd`.

The memory address is computed with register and immediate arithmetic. `rs1` is called the **base register**. The immediate `imm` is called the **offset** and is a numeric constant that must be known at assembly time.

> **Tip:** Memory access reflects array access
>
> You may be wondering why the RISC-V ISA decided to format memory instructions to involve an arithmetic computation of the address (base register plus offset), then some memory access. The intuition comes from array accesses in high-level languages.
>
> Remember C arrays? In C, [square-bracket indexing](/courses/cs61c/learn/lec04#array-indexing-uses-pointer-arithmetic) was syntactic sugar for **pointer arithmetic**, then dereference (i.e., memory access). With the design of `lw`, we can translate array access with one instruction: the base register `rs1` functions like a pointer to the start of the array, and the offset is the (byte-wise) stride. Wow!!!

Let's look at an example:

```
lw x10 12(x5)
```

In the figure below, executing this `lw` instruction loads the word `0x00564253` from memory (at address `0x10C`) into register `x10`.

![Load-word example: x5 holds base 0x100; the assembled little-endian word at 0x10C in memory is highlighted and loaded into register x10 as 0x00564253, with a purple load-from arrow from memory to x10.](/learn/cs61c/assets/rv-data-transfer-lw-example.webp)

*Illustration of `lw x10 12(x5)`.*

> **Note:** Show Explanation
>
> `lw x10 12(x5)` fields:
>
> * Operation: Load word (4 bytes on RV32I)
> * Base register: `x5`, where the value at this register is `R[x5]` or `0x100`.
> * Offset: the immediate `12`
> * Destination register: `x10`.
>
> Read an [earlier section](/courses/cs61c/learn/lec06#words-endianness) for how to read the little endian memory layout.
>
> 1. Compute address: `0x100 + 12` is `0x10C`.
> 2. Read the word at address `0x10C`. Starting from this address, the bytes are `0x53`, `0x42`, `0x56`, and `0x00`.
> 3. If we assume the memory layout is showing a **little endian** architecture, we construct the 32-bit value `0x00564253`. Set `x10` to this 32-bit word.

#### Store Word

The **store word** instruction:

* **Computes a memory address** `R[rs1]+imm` from the base register `rs1` and the offset `imm`.
* **Store the word** in the **source register** `rs2` ...
* ...to the word in memory, `M[R[rs1] + imm][31:0]`.

Let's look at an example:

```
sw x10 0(x5)
```

In the figure below, executing this `sw` instruction stores the word `0x12345678` in register `x10` to memory (at address `0x100`).

![Store-word example: x10 holds 0x12345678 and x5 holds 0x100; a green store-to arrow shows the word in register x10 written in little-endian into four bytes of memory starting at address 0x100.](/learn/cs61c/assets/rv-data-transfer-sw-example.webp)

*Illustration of `sw x10 0(x5)`.*

> **Note:** Show Explanation
>
> `sw x10 0(x5)` fields:
>
> * Operation: Store word (4 bytes on RV32I)
> * Base register: `x5`, where the value at this register is `R[x5]` or `0x100`.
> * Source register: `x10`.
> * Offset: the immediate `0`
>
> Read an [earlier section](/courses/cs61c/learn/lec06#words-endianness) for how to read the little endian memory layout.
>
> 1. Compute address: `0x100 + 0` is `0x100`.
> 2. The word in register `x10` is `0x12345678`.
> 3. Store this word at address `0x100`. Starting from this address, the bytes should be `0x78`, `0x56`, `0x34`, and `0x12` (again, assuming a little endian architecture).

#### Endianness and Alignment

This section is a good time to step back and realize that we have now learned enough to interpret the _actual RISC-V specification_!

From the [RV32I Specification](https://docs.riscv.org/reference/isa/unpriv/rv32.html#ldst):

>  In RISC-V, endianness is byte-address invariant.
> 
> In a system for which endianness is byte-address invariant, the following property holds: if a byte is stored to memory at some address in some endianness, then a byte-sized load from that address in any endianness returns the stored value.

RISC-V therefore supports **both little-endian and big-endian architectures**, and loads and stores are consistent with the endianness of the architecture. As an example:

> In a little-endian configuration, multibyte stores write the least-significant register byte at the lowest memory byte address, followed by the other register bytes in ascending order of their significance. Loads similarly transfer the contents of the lesser memory byte addresses to the less-significant register bytes.

From the [RV32I Specification](https://docs.riscv.org/reference/isa/unpriv/rv32.html#ldst):

> Regardless of EEI[^eei], loads and stores whose effective addresses are naturally aligned shall not raise an address-misaligned exception. Loads and stores whose effective address is not naturally aligned to the referenced datatype (i.e., the effective address is not divisible by the size of the access in bytes) have behavior dependent on the EEI.
> ...
> Misaligned accesses are occasionally required when porting legacy code...

According to the RISC-V standard, loads and stores of words **should specify word-aligned addresses**. For RV32I, this means `R[rs1] + imm` should be a multiple of 4. Addresses that are not word-aligned produce behavior that is implementation-dependent. Put another way, while RISC-V technically allows misaligned accesses to support legacy code, it is very slow and messy. You should treat the "should" as a "must" to avoid "scribbling" all over the memory. :-)

[^eei]: The execution environment interface (EEI). We do not discuss the EEI in this course.

### Partial Loads and Stores

We often work with data types smaller than 32 bits, like 8-bit characters[^colors]. It would be wasteful to use a full word for these, so RISC-V supports instructions for **bytewise** data transfers.

[^colors]: Additionally, RGB colors are 24-bit values; each of the three color channels is 8-bit wide.

Recall that registers are themselves are **word-sized**. The RV32I specification therefore defines what to do with the other bytes when loading or storing **byte-sized** or **half-word-sized** data.

#### Store

| Instruction | Name | Description |
| :--- | :--- | :--- |
| `sb rs2 imm(rs1)` | Store Byte | `M[R[rs1] + imm][7:0] = R[rs2][7:0]` |
| `sh rs2 imm(rs1)` | Store Half-word | `M[R[rs1] + imm][15:0] = R[rs2][15:0]` |
| `sw rs2 imm(rs1)` | Store Word | `M[R[rs1] + imm][31:0] = R[rs2][31:0]` |

The table above demonstrates the [RV32I Specification](https://docs.riscv.org/reference/isa/unpriv/rv32.html#ldst):

> The SW, SH, and SB instructions store 32-bit, 16-bit, and 8-bit values from the low bits of register rs2 to memory.

Consider the instruction:

```
sb x10 0(x5)
```

As shown in the figure below, this store byte instruction then ignores the upper bytes in the source register `x10` and only considers the **least significant byte** `R[x10][7:0]` (the value `0xEF`). This single byte is then stored to memory at address `0x100`.

![Store-byte example for sb x10 0(x5): only the least significant byte 0xEF of the contents of register x10 is written to address 0x100 (held in register x5), leaving other bytes in the word unchanged.](/learn/cs61c/assets/rv-data-transfer-storebyte.webp)

*Example store byte instruction in memory.*

#### Load

The Load Byte instruction `lb` plucks a single byte from memory and (analogous to `sb`) places the byte in `R[rd][7:0]`, the lowest byte position of the destination register `rd`. However, unlike `store`s, `load`s of sub-word widths must consider what to put in the upper bits, or `R[rd][31:8]` (see `x10` in the figure below).

![Load-byte example for lb x10 0(x5): byte EF at address 0x100 is placed in the low byte of x10 while the upper three bytes are filled by sign extension, shown as question marks before 0xEF in the updated register x10.](/learn/cs61c/assets/rv-data-transfer-loadbyte.webp)

*Example load byte instruction in memory. `lb x10 0(x5)` loads in `0xEF` but _also_ must determine how to fill the upper 24 bits of `x10`.*

Because assembly _operations_ determine how to interpret operands, we therefore define **two** "load byte" operations: Load Byte `lb` and Load Byte Unsigned `lbu`.

* `lb`: If the target value should be a signed two's complement number, **sign extend**. The most significant bit of the byte loaded from memory determines if the number is negative. In the figure above, `0xEF` (`0b11101111`) has sign bit `1` yields a result `R[x10]` of `0xFFFFFFEF`. If the byte loaded in were, say, `0x73` (`0b01110011`), we fill in upper bits with `0` to yield a result `R[x10]` of `0x00000073`.[^avocado]
* `lbu`: If the target value should be an unsigned number, simply zero-extend. If the instruction in the figure above were instead `lbu x10 0(x5)`, then the result `R[x10]` would be `0x000000EF`, regardless of the bits of `0xEF`.

[^avocado]: In the lecture video, Professor Nikolic makes the analogy that sign extension is like putting a dollop of avocado on one side of toast, then smearing the top bit all over the upper bits.

| Instruction | Name | Description |
| :--- | :--- | :--- |
| `lb rd imm(rs1)` | Load Byte | `R[rd] = M[R[rs1] + imm][7:0]` (Sign-extend) |
| `lbu rd imm(rs1)` | Load Byte (Unsigned) | `R[rd] = M[R[rs1] + imm][7:0]` (Zero-extend) |
| `lh rd imm(rs1)` | Load Half-word | `R[rd] = M[R[rs1] + imm][15:0]` (Sign-extend)|
| `lhu rd imm(rs1)` | Load Half-word (Unsigned)| `R[rd] = M[R[rs1] + imm][15:0]` (Zero-extend)|
| `lw rd imm(rs1)` | Load Word | `R[rd] = M[R[rs1] + imm][31:0]` |

> **Note:** Why is there no "Store Byte Unsigned"?
>
> When you store a byte to memory, you just pluck the byte and put it at a specific location in _memory_. No filling or extension is required, nor is it preferred (e.g., maybe you are updating one single character in a C string). By contrast, `load`s put data into _registers_.
>
> Remember in assembly, all register values are just treated as bits. There is therefore no guarantee about how future instructions will use the destination register, so our partial loads should write all 32 bits of the destination register.
>

## Short Examples

### Learning Outcomes

* Practice loads and stores.
* Translate array accesses in C code into assembly instructions (see Long Example).

No video. We recommend pulling up the [memory section](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-memory) of the [RISC-V Green Card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card).

### Example 1

Consider the assembly code:

```
li x11 0x93F5 
sw x11 0(x5)
lb x12 1(x5)
```

Suppose that the memory layout starts as in the figure below. After executing these instructions, what is in `x12`?

![Initial state: registers x5, x11, and x12 hold 0x100, 0xABCDEFAB, and 0xCDEFABCD beside a little-endian memory grid from 0x100 through 0x10C with associated byte values.](/learn/cs61c/assets/rv-data-transfer-examplex12.webp)

*Starting memory layout for [Example 1](#example-1).*

_Hint_: See the section on [pseudoinstructions](/courses/cs61c/learn/lec09#pseudoinstructions) like `li`.

> **Note:** Show Answer
>
> `R[x12]` is `0xFFFF FF93`.
>

> **Note:** Explain `li x11 0x93F5`
>
> Load Immediate (`li rd imm`) is `addi rd x0 0x93F5`. The pseudoinstruction therefore maps to `addi x11 x0 0x93F5`, so set `R[x11]` (the value of register `x11`) to the bits `0x000093F5`.
>

![After load immediate: x11 updates to 0x000093F5 while x5 and x12 are unchanged and memory still shows the original byte grid.](/learn/cs61c/assets/rv-data-transfer-examplex12-sol1.webp)

*Solution (1/3) for [Example 1](#example-1).*

>

> **Note:** Explain `sw x11 0(x5)`
>
> Compute memory address as base register + offset, or `R[x5] + 0` = `0x100 + 0` = `0x100`. Store `R[x11]` (the value of `x11`) to memory at address `0x100`. On this (assumed) little endian architecture, `0xF5` gets stored at the lowest byte `0x100`.
>

![After store word: the word at 0x100 is highlighted in green as 0x000093F5 in little-endian, matching the updated value of x11, with other addresses of memory unchanged.](/learn/cs61c/assets/rv-data-transfer-examplex12-sol2.webp)

*Solution (2/3) for [Example 1](#example-1).*

>

> **Note:** Explain `lb x12 1(x5)`
>
> Compute memory address as base register + offset, or `R[x5] + 1` = `0x100 + 1` = `0x101`. Load byte `0x93` from memory at address `0x101` into the lowest byte of register `x12`.
>
> `lb` means we must sign-extend. The top bit of 0x93 is 1, so fill top 24 bits with `1`s:
>

```
0x93 = 0b1001 0011
--> 0b1…1 1001 0011
--> 0xFFFF FF93
```

>

![After load byte: byte 0x93 at offset plus one from 0x100 is highlighted and x12 holds an updated sign-extended value 0xFFFFFF93 while x5 and x11 retain prior values.](/learn/cs61c/assets/rv-data-transfer-examplex12-sol3.webp)

*Solution (3/3) for [Example 1](#example-1).*

>
> **Solution**: `R[x11]` (the value in `x11`) is `0xFFFFFF93`.

#### Example 2

Suppose that `x` and `y` are `int *` pointers whose values are in registers `x3` and `x5`.

How do we translate the statement `*x = *y;` into assembly?

Consider the following instructions:

1. add x3 x5 zero
2. add x5 x3 zero
3. lw x3 0(x5)
4. lw x5 0(x3)
5. lw x8 0(x5)
6. sw x8 0(x3)
7. lw x5 0(x8)
8. sw x3 0(x8)

And consider the following choices:

* A. 1
* B. 2
* C. 3
* D. 4
* E. 5 → 6
* F. 6 -> 5
* G. 7 → 8
* H. Something else

> **Note:** Answer (nothing here)
>
> We leave the solution to you, for now!

## Example: Stack Arrays

### Learning Outcomes

* Use the stack pointer to push large amounts of data onto the stack.
* Translate array accesses in C code into assembly instructions.
* Identify one register convention by name: the stack pointer `sp` is register `x2`.

No video. We recommend pulling up the [memory section](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-memory) of the [RISC-V Green Card](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card).

### Local variables on the stack

So far, we have been able to translate very tiny amounts of C code to fit into registers. If we have too many (data) words to fit into registers, we must use memory.

### Register Conventions and Register Names

As mentioned [earlier](/courses/cs61c/learn/lec09#register-names-and-numbers), a register can also be referred to by its **register name**. Register names define **convention**—that is, specifying how assembly instructions should use specific registers for specific common functions. These restrictions help build "agreement" upon how to translate separate components of a program so that the assembly instructions slot together.

> **Note:** The stack pointer `sp`
>
> One such register name is the stack pointer `sp`, corresponding to register `x2`. Like in C, the RV32 memory model pushes and pops stack frames during program execution; each stack frame corresponds to data local to the current scope. All assembly instructions can use `sp` to access to the current stack frame and can push or pop data on and off the stack.
>
> A **register convention** means that all assembly instructions should respect the convention. In an assembly instruction, writing `sp` is _equivalent_ to writing `x2`! It is therefore important that no rogue instructions use `x2` as, say, temporary storage and accidentally overwrite `sp`. Doing so may cause other instructions that use `sp` to inadvertently read and write memory at other addresses other than the stack!
>

The RISC-V green card lists all [register names](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-calling-convention); we begin introducing and using them in this example.

### Problem Description

Translate the below C program by **only** using the temporary registers `t0`, `t1`, `t2`, and the stack pointer `sp` . You may access memory as needed.

```c

int a = 5;
char b[] = "string"; // Array will get stored on stack
int c[10];
uint8_t d = b[3];
c[4] = a+d;
c[a] = 20;
```

### Setup

We will use temporary registers to store addresses, arithmetic data, and so on. We will store local variable on the stack by assigning each variable to some offset from our stack pointer `sp`.

The exact addresses of these local variables don't matter, so long as we're consistent. Suppose we use the following assignment:

| Variable | Address relative to stack pointer |
| :-- | :--: |
| `int a` | `0(sp)` |
| `char b[7]` | `4(sp)` | 
| `int c[10]` | `12(sp)` | 
| `uint8_t d` | `52(sp)` |

### Solution

Here is the full assembly translation of the [original C code](#problem-description):

```bash
li t0 5            # R[t0] = 5
sw t0 0(sp)        # store int a on stack
li t0 0x69727473   # load "stri"
sw t0 4(sp)        # store first part of string
li t1 0x0000676E   # load rest of string
sw t1 8(sp)        # store rest of string
lb t0 7(sp)        # 4(sp) from b, 3(sp) from [3] 
sb t0 52(sp)       # store into d
lw t0 0(sp)        # load a 
lbu t1 52(sp)      # load d
add t2 t0 t1       # R[t2] = a+d
sw t2 28(sp)       # 12(sp) from c, 16(sp) from [4] 
li t0 20           # R[t0] = 20
lw t1 0(sp)        # R[t1] = a
slli t1 t1 2       # 5*sizeof(int) = 5*4 = 5<<2
addi t1 t1 12      # t1 from [a], 12 from c  
add t1 t1 sp       # compute &c[a]
sw t0 0(t1)        # c[a] = 20
```

We discuss line-by-line translation below. For each section, try to use the image to interpret why we specified the corresponding assembly instructions. Then, check your reasoning.

#### Line 2: `int a = 5;`

```bash
li t0 5            # R[t0] = 5
sw t0 0(sp)        # store int a on stack
```

![Slide for int a = 5: assembly li and sw store 0x00000005 at 0(sp) on the stack; higher stack words show placeholder garbage with a map linking a, b, c, and d to sp offsets.](/learn/cs61c/assets/rv-data-transfer-sp-example-1.webp)

*Line 1 of [Stack Pointer Example](#problem-description).*

> **Note:** Show Explanation
>
> To initialize `int a = 5`, store a 4B word onto the stack. Because `sw` requires our word data to be in a register first, execute `li` (load immediate) and then `sw`.
>

#### Line 3: Initialize string `char b[] = "string";`

We would like to store the bytes of `"string"` onto our stack, starting at location `4(sp)`. There is a straightforward but tedious way to do so, and a concise way that requires a bit of cleverness.

One approach (straightforward but tedious):

```bash
li t0 0x73
sb t0 4(sp)
li t0 0x74
sb t0 5(sp)
li t0 0x72
sb t0 6(sp)
li t0 0x69
sb t0 7(sp)
li t0 0x6E
sb t0 8(sp)
li t0 0x67
sb t0 9(sp)
sb x0 10(sp)
```

![Byte-by-byte string setup: repeated li and sb instructions place ASCII for string plus a null at 4(sp) through 10(sp); associated stack diagram highlights stored characters in red against garbage elsewhere.](/learn/cs61c/assets/rv-data-transfer-sp-example-2-costly.webp)

*Line 2 of [Stack Pointer Example](#problem-description).*

> **Note:** Show Explanation
> The char bytes of `"string"` are `{0x73, 0x74, 0x72, 0x69, 0x6E, 0x67, 0x00}` as per ASCII. Use `li` and `sb` repeatedly to store these bytes at addresses `4(sp)`, `5(sp)`, etc. Detail: We don't `li` for the null terminator and instead directly store `x0`, the hardwired `0`, for the null terminator `'\0'`  (which has ASCII value `0x00`).

Alternate approach with much fewer instructions:

```bash
li t0 0x69727473   # load "stri"
sw t0 4(sp)        # store first part of string
li t1 0x0000676E   # load rest of string
sw t1 8(sp)        # store rest of string
```

![Concise string setup: two immediates pack stri and ng with padding, then sw at 4(sp) and 8(sp) lay out little-endian words; registers t0 and t1 hold the packed constants.](/learn/cs61c/assets/rv-data-transfer-sp-example-2-concise.webp)

*Line 2 of [Stack Pointer Example](#problem-description), concise version.*

> **Note:** Show Explanation
>
> We could cut the 13 load immediate/store byte instructions into 4 instructions: load immediate, store word.
>
> This requires us to think about characters not as individual bytes, but rather groups of 4 characters. Remember, characters are stored as bits, and those bits can also represent integers. As long as we store the right 32-bit value into data, then those 32 bits can be interpreted as characters when we need it.
>
> Second, note that words are stored as little endian. But character arrays should be stored in increasing address order. If we are representing every group of 4 characters as a 4B word, we will need to reverse the bytes such that the first character is stored at the earliest address, and the fourth character at the highest address. If we don't do this, our character string will not be stored properly in order.
>
> * First 4B word: `{'s', 't', 'r', 'i'}` is `{0x73, 0x74, 0x72, 0x69}`. On this little endian architecture, we should store the 32-bit immediate `0x69727473`. Little endian means least significant byte is stored at the lowest address. `0x73` (`'s'`) is stored at `4(sp)`, `0x74` (`'t'`) at `5(sp)`, etc.
>
> * Second 4B word: `{'n', 'g', '\0'}` is `{0x6E, 0x67, 0x00}`, i.e. just three bytes. But we need to make a 4-byte immediate, so a reasonable choice would be to sub in zero as the fourth byte. On this little endian architecture, we should store the 32-bit `0x0000676E` (where the "zero pad" is from my choice to insert a zero byte after the null terminator). Little endian means least significant byte is stored at the lowest address, so `sw t1 8(sp)` indicates `0x6E` (`'n'`) is stored at `8(sp)`, `0x67` (`'g'`) at `9(sp)`, `0x00` (`'\0'`) at `10(sp)`, and our dummy extra byte at `11(sp)`.
>
> Two detailed questions raised in class a while ago:
>
> * Why use `t0` and `t1`? Why not just `t0`? Yes, I could've done this (the original solution also minimized registers used). But I wanted to draw the two immediates stored to separate registers on the slide.
>
> * `li` is a pseudoinstruction that generally resolves to `addi`. Doesn't `addi` only allow for 12b immediates, not the 32b immediates specified? Yes, you're totally right. `li` as a pseudoinstruction sometimes resolves to a pair of instructions, `lui`/`addi` , where the former is "load upper immediate." `lui` lets us load the upper 20 bits, and addi lets us load the lower 12 bits. More later; it turns out there is a complex signed addition note to consider :-)

#### Line 4: Uninitialized array `int c[10];`

No instructions needed.

![Uninitialized int c[10]: slide notes no instructions run; stack shows int a and string data unchanged while 12(sp) onward remains labeled random garbage for c’s reserved space.](/learn/cs61c/assets/rv-data-transfer-sp-example-3.webp)

*Line 3 of [Stack Pointer Example](#problem-description).*

> **Note:** Show Explanation
>
> We're not actually storing any data into memory, so no instructions need to be executed. At this time it's good to remember that our Setup was a design decision (that we, as the human compiler, made) that doesn't actually resolve to any instructions, either.

#### Line 4: Read array element `uint8_t d = b[3];`

```bash
lb t0 7(sp)        # 4(sp) from b, 3(sp) from [3] 
sb t0 52(sp)       # store into d
```

![uint8_t d = b[3]: lb from 7(sp) loads byte 0x69 into t0, then sb writes that byte to 52(sp); memory highlights the indexed character and d’s low byte.](/learn/cs61c/assets/rv-data-transfer-sp-example-4.webp)

*Line 4 of [Stack Pointer Example](#problem-description).*

> **Note:** Show Explanation
>
> This step practices how to do array indexing, thereby revealing the true reason why lb and sw use the base register + offset convention for addresses. Load `b[3]` (located at `(3 + (4 + R[sp]))`) and store byte to the location of `d` (located at `52 + R[sp]`).

#### Line 5: Store array element `c[4] = a + d;`

```bash
lw t0 0(sp)        # load a 
lbu t1 52(sp)      # load d
add t2 t0 t1       # R[t2] = a+d
sw t2 28(sp)       # 12(sp) from c, 16(sp) from [4] 
```

![c[4] = a + d example: lw and lbu bring int a and uint8_t d into t0 and t1, add puts the sum in t2, and sw stores it at 28(sp); a diagram lists word offsets 12 through 32 for c[0] through c[5].](/learn/cs61c/assets/rv-data-transfer-sp-example-5.webp)

*Line 5 of [Stack Pointer Example](#problem-description).*

> **Note:** Show Explanation
>
> This step practices (1) more array indexing, and (2) how to add together two variables that were originally stored in memory.
>
> 1. In order to add two variables stored in memory, we need to load both variables from memory into registers (L9-10), then add them (L11).
>
> 2. The last line computes `&c[4]`. Since `c` starts at `12(sp)`, and `sizeof(int)` is `4`, `c[4]` is located 16 bytes from the start of `c`, or (12 + 16) = 28 bytes from `sp`.
>

#### Line 6: Variable array indexing `c[a] = 20;`

This line is the most challenging of the bunch, so we recommend working it out via Venus once you learn how to use Venus in lab.

```bash
li t0 20           # R[t0] = 20
lw t1 0(sp)        # R[t1] = a
slli t1 t1 2       # 5*sizeof(int) = 5*4 = 5<<2
addi t1 t1 12      # t1 from [a], 12 from c  
add t1 t1 sp       # compute &c[a]
sw t0 0(t1)        # c[a] = 20
```

> **Note:** Show Explanation
>
> This step is different from the previous one because we must compute the array address using another variable, `a`. So we can't just compute relative addressing. Instead, we must compute the absolute address in registers first, then store at that address.
>
> * **Line 1.** Register `t0` contains the data we'd like to store, `20`.
>
> * **Lines 2-5.** Compute our address `&c[a]`, which in bytes is `4*a + &c` (because `sizeof(int)` is `4`), which relative to the stack pointer is `4*a + 12 + sp`.
>
>   * **Line 2.** Load in `a` to `t1`.
>
>   * **Line 3.** Multiply `a` by `4`. This is equivalent to bitshifting left by 2. We haven't covered `slli` explicitly in lecture, but looking this up in our [refcard](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-arithmetic) we see that `slli` is shift left logical immediate.
>
    ```
    0x5 = 0b101     # a
    0b10100         # a << 2 
    = 20 = 0x14     # a << 2 in decimal, hex
    ```
>
>   * **Line 4.** Add `12`. This is the offset of `c` with respect to `sp`.
>
    ```
    20 + 12 = 32   # in decimal
    = 0x20         # in hex 
    ```
>
>   * **Line 5.** Add sp. This completes the address.
>
> * **Line 6**: Store the desired data (register `t0`) at the desired address (register `t1` , with zero offset, because we've computed the absolute address already).

### Quick Checks

> **Tip:** Quick Check 1
>
> Consider Line 18 from [the assembly translation](#solution). As discussed in our explanation of [C line 6](#line-6-variable-array-indexing-ca-20), this is:
>

```bash
sw t0 0(t1)        # c[a] = 20
```

>
> When this instruction is executed, what C expression is the closest representation of the value in register `t1`?
>
> * **A.** `&c`
> * **B.** `&a`
> * **C.** `c[20]`
> * **D.** `c[a]`
> * **E.** `&c[a]`
> * **F.** Something else
>

> **Note:** Show Answer
>
> **E.** `&c[a]`. Register `t1` originally held the value of `a` (loaded in [Line 14](#solution)), then got overwritten in Lines 15-17 to compute `(a * 4) + 12 + R[sp]`. The register value `R[t1]` is used as an address–it is the memory location to which we store the word `R[t0]`.
>
> Note: The value in register `t1` is written symbolically (with Verilog syntax) as `R[t1]`. 
>

> **Tip:** Quick Check 2
>
> Consider C Line 6 itself.
>

```c
c[a] = 20;
```

>
> Why translate into the six lines discussed in our explanation of [C line 6](#line-6-variable-array-indexing-ca-20)? Why might a compiler NOT simply translate this C statement to a single `sw` instruction like `sw t0 20(sp)`?
>

> **Note:** Show Answer
>
> `a` is a variable. Its value happens to be `5` at runtime, but compilers can’t necessarily simulate program runtime!

## Summary

### And in Conclusion$\dots$

For your reference the tables below show the memory instructions which can also be found on the [61C reference card](https://cs61c.org/sp26/pdfs/resources/reference-card.pdf).

The below are abbreviations that will be used in the table:

* `rs1`: Argument register 1
* `rs2`: Argument register 2
* `rd`: Destination register
* `imm`: Immediate value (integer literal constant)
* `R[register]`: Value contained in register
* `inst`: One of the instructions in the table

[See: Reprint of the RV32I load instruction reference table with opcode, funct3, assembly forms, and semantic descriptions from the data transfer section.](#load)

*Load Instructions (reprint of the table above from [this section](#learning-outcomes-1)).*

[See: Reprint of the RV32I store instruction reference table with opcode, funct3, assembly forms, and semantic descriptions from the data transfer section.](#store)

*Store Instructions (reprint of the table above from [this section](#learning-outcomes-1)).*

### Textbook Readings

P&H 2.6, 2.7, 2.9, 2.10, 3.2

### Additional References

See the RISC-V manual links on our [RISC-V green card page](https://notes.cs61c.org/content/misc/rv32i-green-card#sec-green-card).