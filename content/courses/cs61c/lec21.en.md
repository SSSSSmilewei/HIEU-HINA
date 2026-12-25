> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Supporting Loads and Stores

### Learning Outcomes

* Implement a datapath that supports loads (I-Type) and stores (S-Type).
* Explain why certain control signals can be marked as "don't care" (*).
* Implement partial loads and stores for the course project, and gain a basic understanding of the minimum requirements for the DMEM block.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 19.1 - Single-Cycle CPU Datapath II: Supporting Loads" <https://www.youtube.com/embed/TnDpXz75SGA>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 19.2 - Single-Cycle CPU Datapath II: Datapath for Stores" <https://www.youtube.com/embed/Sra2m_9mgCU>

>

### Building a Processor with DMEM access

Loads and stores participate in the `MEM` phase of [the five step process](/courses/cs61c/learn/lec03#introduction). We therefore introduce additional logic connecting DMEM to the ALU and the RegFile. fig-lw-new-blocks describes DMEM access for load instructions.

![Load datapath additions: DMEM connected to the ALU-computed address and a writeback mux selecting between ALU result and memory data.](/learn/cs61c/assets/datapath-lw-new-blocks.webp)

*For the `MEM` phase of a load instruction, connect DMEM to the ALU and use a mux before `WB` (Write Back) phase.*

**DMEM**: To read the memory at an address, we use the ALU to compute the address as `alu = R[rs1] + imm`. This  readily reuses the circuitry for arithmetic and logical I-Type instructions.

**Mux**: We now include a mux after the ALU and DMEM that uses the control signal `WBSel` to select between two values for `wdata` (the data to write to `R[rd]`):

* Arithmetic and Logical R-Type or I-Type instructions: The output of the ALU (`alu`), which is now wired both into `addr` and into the new mux.
* Load instructions: The output of DMEM (`mem`).

<!-- ::::{figure}
:label: anim-datapath-lw
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-load.pptx
:width: 100%
:title: "Slides tracing through the `lw` Datapath."
:::
The `lw` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file. 
:::: -->

### Tracing the Load Datapath

Recall that [load](/courses/cs61c/learn/lec10#load-word) instructions are [I-Type](/courses/cs61c/learn/lec13#load-instructions) because they read a register, have an immediate, and write to a register a 32-bit value read from memory. 

For `lw`, we use a similar datapath to `addi`, but we use the ALU to compute an address to pass into DMEM. State updates:

* RegFile: We **read** _one_ register `rs1` and write one register `rd`. The value to write is a **word** (again, `lw`) that is read from memory.
* PC: We **read** from and **write** to PC. The value to write is `pc + 4`.
* DMEM: We **read** the memory word at address `R[rs1] + imm`.

> 🎥 Official Lecture Video (YouTube): "Slides tracing through the `lw` Datapath." <https://docs.google.com/presentation/d/e/2PACX-1vRxeC98vPTgADlY5t3P_seJfptV4jyHqG7xxR6X7tcr52EXVEiCtcOQBg_0cgacHA/pubembed?start=false&loop=false>

*The `lw` datapath. Use the menu bar to trace through the animation or access the [original Google slides](https://docs.google.com/presentation/d/1UahZFjwYvnpvTWXY9JrPKPvzLzPE00Jg/edit?usp=sharing).*

1. **Instruction Fetch**: Increment PC to next instruction (see [R-Type datapath](/courses/cs61c/learn/lec20#tracing-the-add-datapath)). Read the instruction `inst` from IMEM.

1. **Instruction Decode**: Fetch `R[rs1]` from RegFile, build the immediate `imm` for [I-Type instructions](/courses/cs61c/learn/lec13#design-decisions-for-i-type) (see [I-Type datapath](/courses/cs61c/learn/lec20#learning-outcomes-3)). Also configure control logic:
    * Configure `ImmSel` to `I`-type immediates.
    * Set `RegWEn` to `1`.
    * Set `BSel` to `1`.
    * Set `ALUSel` to `Add`.
    * Set `MemRW` to `Read`.
    * Set `WBSel` to `0`.

    After some delay, the immediate generator block updates its output signal `imm` to the appropriate sign-extended 32-bit immediate value, register value `R[rs1]` is read, and control signals are set.

1. **Execute**: Because the control line `BSel=1` selects the generated immediate `imm` for ALU input `B`, our ALU computes `R[rs1] + imm`.

1. **Memory**: Read memory at address `alu = R[rs1] + imm`. After some delay, the output signal `mem` has the value `Mem[R[rs1] + imm]`.

1. **Write Back**: Write DMEM output to the destination register and connect the output of the `WBSel` mux to RegFile's `wdata` input.

    Around the next rising clock edge, `wdata`, `RegWEn`, and `rd` should be held stable through setup and hold time of RegFile.

### Tracing the Store Datapath

By contrast, [store](/courses/cs61c/learn/lec10#store-word) instructions, by contrast, are [S-Type](/courses/cs61c/learn/lec13#learning-outcomes-3) because they read two registers, have an immediate, and write to memory. Stores do not write data to registers.

We **do not** need to add additional blocks for stores, but we will need to:

* Upgrade the Immediate Generator to support immediates in S-Type instructions; we encourage you to read [that section](/courses/cs61c/learn/lec20#immediate-generator-block) afterwards.
* Wire `R[rs2]` to `wdata` (DMEM input signal).

> 🎥 Official Lecture Video (YouTube): "Slides tracing through the `sw` Datapath." <https://docs.google.com/presentation/d/e/2PACX-1vRiHxdtVBLJ-3cMkMSg7t09c_DM0b4oXInmUggpSThdg0P3Cp4O7gh4ojtZhFfd8g/pubembed?start=false&loop=false>

*The `sw` datapath. Use the menu bar to trace through the animation or access the [original Google slides](https://docs.google.com/presentation/d/1QO1RMuVSP-5Y_18RVc8Oy_QMXSK0JYqN/edit?usp=sharing).*

1. **Instruction Fetch**: Increment PC to next instruction (see [R-Type datapath](/courses/cs61c/learn/lec20#tracing-the-add-datapath)).

1. **Instruction Decode**: Fetch `R[rs1]` and `R[rs2]` from RegFile, and build the immediate `imm` for S-Type instructions. Also configure control logic (see below).

1. **Execute**: Because the control line `BSel=1` selects the generated immediate `imm` for ALU input `B`, our ALU computes `R[rs1] + imm`.

1. **Memory**: Write memory at address `alu = R[rs1] + imm` by holding `addr` and `wdata` (DMEM input). 

    Around the next rising clock edge, `wdata` (DMEM input), `MemRW`, and `addr` should be held stable through setup and hold time of DMEM.

1. **Write Back**: (We don't write to RegFile, so skip this.)

> **Note:** Control Signals for Stores
>
> * Configure `ImmSel` to `S`-type immediates.
> * Set `RegWEn` to `0`. This means **no** write back to RegFile.
> * Set `BSel` to `1`.
> * Set `ALUSel` to `Add`.
> * Set `MemRW` to `Write`. This means write to `DMEM` on next rising clock edge.
> * Set `WBSel` to _whatever_.
>
> We **don't care** about the signal `WBSel` because `RegWEn` is set to `0`. We write "don't care" as `*`, implying that `WBSel` can be `0` or `1` for store instructions.
>

### Partial Loads and Stores: Course project details

This section discusses how to implement partial loads and stores. The details in this section are specific to the course project. We start by introducing additional functions of the course project's DMEM block.

> **Note:** Review Partial Loads and Stores
>
> We recommend you review a [previous section](/courses/cs61c/learn/lec10#partial-loads-and-stores) on partial loads and stores before continuing.

Recall from an [earlier section](/courses/cs61c/learn/lec10#endianness-and-alignment) that according to the RISC-V standard, loads and stores of words should specify word-aligned addresses. DMEM memory accesses in this course (and in the course project) therefore follow the following conventions:

* All DMEM memory accesses are **word** accesses. Addresses must be 32-bits wide and a **multiple of 4**.
* Loads read a word (4 bytes) at a time.
* Stores write at most 4 bytes at a time, specified by a [bitmask](/courses/cs61c/learn/lec06#c-bitwise-operations).

Consider fig-aligned-memory, which shows each byte in memory, referred to by its 32-bit address.

* In a single access, DMEM can access a set of 4 bytes in one of the red boxes in the diagram, e.g., bytes at memory addresses `0-1-2-3` or `12-13-14-15`.
* In a single access, DMEM cannot access a set of 4 bytes across two red boxes in the diagram, e.g., bytes at memory addresses `13-14-15-16`. This would take two accesses.

![Byte-addressed memory drawn in rows with red boxes around each aligned 4-byte word boundary to illustrate valid word accesses.](/learn/cs61c/assets/datapath-aligned-memory.svg)

*Diagram of aligned memory (Red boxes around every 4 bytes).*

> **Note:** Don't think about endianness
> Endianness is relevant when you're trying to interpret a set of 4 bytes as a word (e.g. integer, address) to do some calculation on it. At this level of abstraction, we only need to worry about which bits are loaded and stored, not what they mean.

#### Word-aligned DMEM

* **DMEM forces memory accesses to be with addresses of multiples of 4 bytes.** DMEM always zeros out the bottom 2 bits of any address you provide (i.e., round down to the nearest multiple of 4), and then accesses 4 bytes starting at this modified address.

    For example, if you give DMEM the address `19` = `0b010011`, DMEM will zero out the bottom 2 bits to get `16` = `0b010000`, and then start at this modified address to access 4 bytes (`16-17-18-19`).

    You don't need to zero out the bottom 2 bits yourself--the provided DMEM implementation will automatically do this for any address you provide.

* **Assume memory accesses in instructions do not cross word boundaries**. All instructions should follow RV32I standard convention and will not cross a word boundary in memory (i.e., a single access will never cross a red line in fig-aligned-memory).
  * All `lw` and `sw` instructions will use memory addresses that end in `0b00` (i.e. are a multiple of 4).
  * All `lh`, `lhu`, `sh` instructions will use memory addresses that end in `0b00`, `0b01`, or `0b10` (never an address that ends in `0b11`[^why]).
  * All `lb`, `lbu`, `sb` instructions use any memory addresses.[^why]

* **DMEM uses only the lower 16 bits**. Due to Logisim size limitations, the memory unit only uses the lower 16 bits of the provided address, discarding the upper 16 bits. This means that the memory can only store $2^{16}$ bytes of data.

    The provided tests will always set the upper 16 bits of addresses to 0, and any tests you write should avoid using the upper 16 bits when interacting with memory.

* **Partial Stores**: See the section below for partial-store-specific details, e.g., unit tests.

[^why]: We leave it to you to determine why these cases would/would not cross 32-bit word boundaries.

#### Partial Load

The `partial_load.circ` circuit in the course project is designed to take the 32 bits of data read from DMEM, extract the relevant data, then process the data to put into a 32-bit register. The signals for this subcircuit are in tab-partial-load.

| **Name** | **Direction** | **Bit Width** | **Description** |
| :--- | :--- | :--- | :--- |
| `Instruction` | Input | 32 | The load instruction being executed. |
| `MemAddress` | Input | 32 | The memory address to read from.[^addr-vs-access] |
| `DataFromMem` | Input | 32 | The data read from DMEM. |
| `DataToReg` | Output | 32 | The data to put in the register. |

[^addr-vs-access]: Important: The bottom two bits of the `MemAddress` address (e.g., computed from the instruction) are NOT zeroed. However, DMEM will convert the address to a multiple of 4 before accessing memory.

**Behavior**: For loads, DMEM will always read 32 bits of memory starting at an address that is a multiple of 4 bytes. The partial load subcircuit then uses the instruction itself to determine what bytes to extract.

**Example 1**. Suppose we had a `lb` instruction on address `6` = `0b000110`.

* DMEM will read the 4 bytes at addresses `4-5-6-7`.
* We want just the byte at address `6` (again, a `lb` instruction).
* The bottom 2 bits of the address `6` are `0b10`, so we want the 2nd byte (zero-indexed, i.e., bits 16-23) of the data read from DMEM.

**Example 2**. Suppose we had a `lh` instruction on address `9` = `0b001001`.

* DMEM will read the 4 bytes at addresses `8-9-10-11`. 
* We want the two bytes at addresses `9-10` (again, a `lh` instruction).
* The bottom 2 bits of the address `9` are `0b01`, so we want to start extracting at the 1st byte (zero-indexed) and extract two bytes, i.e., bits 8-23 of the data read from DMEM.

| Instruction | `MemAddress[1:0]`[^addr-vs-access] | Value to put in `DataToReg` |
| :--- | :--- | :--- |
| `lb` | `00` | `SignExt(DataFromMem[7:0])` |
| `lb` | `01` | `SignExt(DataFromMem[15:8])` |
| `lb` | `10` | `SignExt(DataFromMem[23:16])` |
| `lb` | `11` | `SignExt(DataFromMem[31:24])` |
| `lh` | `00` | `SignExt(DataFromMem[15:0])` |
| `lh` | `01` | `SignExt(DataFromMem[23:8])` |
| `lh` | `10` | `SignExt(DataFromMem[31:16])` |
| `lw` | `00` | `DataFromMem` |

#### Partial Store

The `partial_store.circ` circuit in the course project is designed to take data from a register, process it, and store the relevant bytes to memory. The signals for this subcircuit are in tab-partial-store.

| **Signal Name** | **Direction** | **Bit Width** | **Description** |
| :--- | :--- | :--- | :--- |
| `Instruction` | Input | 32 | The store instruction being executed. |
| `MemAddress` | Input | 32 | The memory address to store to.[^addr-vs-access] |
| `DataFromReg` | Input | 32 | The data from the register. |
| `MemWEn` | Input | 1 | The control signal indicating whether writing to memory is enabled for this instruction. |
| `DataToMem` | Output | 32 | The data to store to memory. |
| `MemWriteMask` | Output | 4 | The write mask indicating whether each byte of `DataToMem` will be written to memory. |

**Behavior**: For stores, DMEM will write bitmasked data to memory at an address that is a multiple of 4 bytes. Each bit in the 4-bit **write-mask** `MemWriteMask` corresponds to the 4 bytes of the word; if a bit in `MemWriteMask` is 0, DMEM will not store the corresponding byte of `DataToMem` to memory.

**Example 1**: Suppose we had a `sb` instruction on address `3` = `0b000011`.

* Of the word's byte addresses `0-1-2-3`, we actually want to just write one byte at address `3`, because the bottom 2 bits of the address `3` are `0b11` (and it is an `sb` instruction).
* Make a 32-bit value where bits 24-31 are the 8 bits we want to store to memory.[^doesnt-matter]
* Make a 4-bit writemask `0b1000`, which says to only write the third byte to memory, leaving the other bytes in the memory word unchanged.

**Example 2**: Suppose we had a `sh` instruction on address `2` = `0b000010`.

* Of the word's byte addresses `0-1-2-3`, we actually want to write two bytes at addresses `2` and `3`, because the bottom 2 bits of the address `2` are `0b10` (and it is an `sh` instruction).
* Make a 32-bit value where bits 16-31 are the 16 bits we want to store to memory.[^doesnt-matter]
* Make a 4-bit writemask `0b1100`, which says to only write the second and third bytes to memory, leaving the other bytes in the memory word unchanged.

[^doesnt-matter]: The lower bits 0-23 can be all zeros, though in practice these bits don't matter because of `MemWriteMask`.

Note that `sh` and `sb` instructions specify data as the lower bits of a 32-bit value, i.e., bottom 16 bits and bottom 8 bits, respectively. See tab-partial-store-details.

| Instruction | `MemAddress[1:0]`[^addr-vs-access]  | `DataToMem[31:24]` | `DataToMem[23:16]` | `DataToMem[15:8]` | `DataToMem[7:0]` | `MemWriteMask` |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `sb` | `00` | `0` | `0` | `0` | `DataFromReg[7:0]` | `0001` |
| `sb` | `01` | `0` | `0` | `DataFromReg[7:0]` | `0` | `0010` |
| `sb` | `10` | `0` | `DataFromReg[7:0]` | `0` | `0` | `0100` |
| `sb` | `11` | `DataFromReg[7:0]` | `0` | `0` | `0` | `1000` |
| `sh` | `00` | `0` | `0` | `DataFromReg[15:8]` | `DataFromReg[7:0]` | `0011` |
| `sh` | `10` | `DataFromReg[15:8]` | `DataFromReg[7:0]` | `0` | `0` | `1100` |
| `sw` | `0b00` | `DataFromReg[31:24]` | `DataFromReg[23:16]` | `DataFromReg[15:8]` | `DataFromReg[7:0]` | `1111` |

Tips/reminders for the course project:

* Recall that **we should not write** when our instruction is not a store. When `MemWEn` control signal is 0, `MemWriteMask` should be set to `0b0000`.
* The bytes in `DataToMem` that aren't being written to the file (i.e. where `MemWriteMask` is 0) can technically be any value[^doesnt-matter], but tab-partial-store-details lists them as 0s in the table. The unit test for this part also assumes that those bytes will be 0.

## Supporting Branches

### Learning Outcomes

* Implement a datapath that supports conditional branches (B-Type).
* Explain how the input/output signals of the branch comparator help determine (for all B-Type instructions) if a branch is "taken."
* Explain how the PCSel control signal determines the instruction to execute in the next clock cycle.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 19.3 - Single-Cycle CPU Datapath II: Implementing Branches" <https://www.youtube.com/embed/XTgyEsFRvWg>

>

To support [branch instructions](/courses/cs61c/learn/lec14#learning-outcomes-1) like `beq` we must consider **state element updates**, **arithmetic operations**, and **data selectors**.

_State element updates_:

* RegFile: We **read** two registers `rs1` and `rs2` and compare the values `R[rs1]` and `R[rs2]`. We do not write to any registers.
* PC: We **read** from and **write** to PC. The value to write now **conditionally** depends on the result of the two-register comparison, which determines whether a branch is *taken*:
  * **taken**: `pc + imm`
  * **not taken**: `pc + 4`
* DMEM: No reading nor writing.

Like before, we **reuse** what already exists in our R-, I-, and S-Type datapath. Even with this, we will need to add three new blocks and some additional control logic.

#### Branch Comparator

There are **three** arithmetic operations that branch instructions must (proactively) perform.

1. `pc + 4`. This hardware is already in our datapath.
1. `pc + imm`.
1. Compare `R[rs1]` and `R[rs2]`.

We only have one general-purpose [ALU](/courses/cs61c/learn/lec20#arithmetic-logic-unit-alu) available during the `EX` phase of our single-cycle datapath. We use this ALU to compute `pc + imm`. We discuss details [below](#mux-for-alu-input)

Since this ALU is now busy, we must introduce additional combinational logic to compute a comparison of `R[rs1]` and `R[rs2]` within the same clock cycle. We call this new combinational logic block the [**branch comparator**](#branch-comparator-block).

We discuss the details of the branch comparator at the [end of this section](#branch-comparator-block).

#### MUX for PC input

To conditionally update the input to the `PC` element, we introduce a new **mux** that selects between `pc + imm` and `pc + 4` to feed into the `PC` element. We also therefore introduce a new **control signal** `PCSel` to feed into this mux.

These two new blocks are shown in fig-branch-new-blocks. The branch comparator performs a logical operation to compare `R[rs1]` and `R[rs2]` and feeds two 1-bit-wide signals, `BrEq` and `BrLT`, into control logic. The new mux uses `PCSel` to update `PC` based on the branch result.

![Branch datapath additions: branch comparator output into control logic and a PCSel mux choosing between PC plus four and branch target.](/learn/cs61c/assets/datapath-branch-new-blocks.webp)

*The branch comparator block and the `PCSel` mux, with `PCSel` control signal.*

#### MUX for ALU input

We need **one more mux** in our datapath to compute `PC + imm` with our existing ALU. The new mux in fig-branch-new-blocks-asel selects the ALU input `A` based on a new control signal, `ASel`.

* Set `ASel` to `1` to pass in the program counter value `pc`.
* Set `ASel` to `0` to pass in the register value `R[rs1]`.

![Datapath showing additional ASel mux before the ALU which selects either register data or PC so branches can compute PC plus immediate.](/learn/cs61c/assets/datapath-branch-new-blocks-asel.webp)

*Branches require two muxes with two control signals: `PCSel` and `ASel`. The latter determines one of the inputs to our ALU.*

#### Immediate Generator Block

We must also update the Immediate Generator block, `ImmGen`. Immediates in B-Type are [different from I-Type and S-Type](/courses/cs61c/learn/lec14#b-type-vs-i-type-s-type-immediate-formats) and have an [implicit trailing zero](/courses/cs61c/learn/lec14#risc-v-extension-16-bit-instructions). Read more in the [Immediate Generator section](/courses/cs61c/learn/lec20#i-type-s-type-b-type).

### Tracing the Branch Datapath

Let's walk through the updated datapath for branch instructions (B-Type):

<!-- <iframe src='https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-branch.pptx' width='100%' height='600px' frameborder='0'> -->

<iframe src="https://docs.google.com/presentation/d/e/2PACX-1vTmG8BNrBej6JPZP0ojYqkOD7YGviC9zxdYq340Lr6970db52IUXk4_5-v8tt4Cpw/pubembed?start=false&loop=false" frameborder="0" width="100%" height="600px" title="Slide walkthrough of datapath for branch instructions."></iframe>

1. **Instruction Fetch**: At the beginning of the clock cycle, read PC and fetch the current instruction from IMEM.

    Before the next rising clock edge, set up `PCSel`, and ensure that the input to PC is stable. If `PCSel=taken`, update PC to the output of the ALU. Else, update to next instruction `pc + 4`.

1. **Instruction Decode**: Fetch `R[rs1]` and `R[rs2]` from RegFile, build the immediate `imm` for B-Type instructions. Also configure control logic (see below).

1. **Execute**: Compute `pc + imm` using the ALU. Because control signals are `ASel=1` and `BSel=1`, the two muxes before the ALU will select `pc` and `imm`, respectively. Because `ALUSel=Add`, the ALU will add these two values together.

    The branch comparator compares `R[rs1]` and `R[rs2]` (doing an unsigned comparison if `BrUn=1`) and outputs two signals, `BrEq` and `BrLT`, to the control logic.

    After some delay, the output of the ALU is stable at the mux controlled by `PCSel`. Additionally, the control signal `PCSel` is stable after the control logic uses the `BrEq` and `BrLT` signals to determine whether to take the branch (see details [below](#set-pcsel)).

1. **Memory**: (We don't access DMEM, so skip this.)

1. **Write Back**: (We don't write to RegFile, so skip this.)

> **Note:** Control Signals for Branches
>
> * Configure `ImmSel` to `UB`-type immediates.
> * Set `RegWEn` to `0`. This means **no** write back to RegFile.
> * Set `BrUn` to `1` if the branch comparator should perform an unsigned comparison. If the branch comparator should perform a signed comparison, set to `0`.
> * Set `ASel` to `1`.
> * Set `BSel` to `1`.
> * Set `ALUSel` to `Add`.
> * Set `MemRW` to `Read`. This means **no** write to `DMEM`.
> * Set `WBSel` to _don't care_ (*)[^dont-care]
> * Set `PCSel` to `taken` if `BrEq` and `BrLT` signals indicate the branch should be taken. Set `not taken` otherwise. See [below](#set-pcsel).
>
> [^dont-care]: Review [Control Signals for Stores](#tracing-the-store-datapath) for an explanation of "don't care."
>

### Branch Comparator Block

The Branch Comparator Block in fig-element-branch-comparator takes two data inputs and a control input, then outputs the result of comparing the two inputs. 

![Branch comparator block with inputs A and B, select signal BrUn, and outputs BrEq and BrLT for signed or unsigned branch decisions.](/learn/cs61c/assets/datapath-element-branch-comparator.webp)

*Branch Comparator Block*

| Name | Direction | Bit Width | Description |
| :-- | :-- | :-- | :-- |
| `A` (`BrData1`) | Input | 32 | First value to compare |
| `B` (`BrData2`) | Input | 32 | Second value to compare |
| `BrUn` | Input | 1 | `1` when an **unsigned** comparison is wanted, and `0` when a **signed** comparison is wanted. Control signal. |
| `BrEq` | Output | 1 | Set to `1` if `A == B`, i.e., the two values are equal. |
| `BrLT` (`BrLt`) | Output | 1 | Set to `1` if `A < B`. Perform an unsigned comparison if `BrUn=1`, and signed otherwise. |

> **Note:** How does this branch comparator compute branch "taken"?
>
> Review [B-Type instructions](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-control): `beq`, `bne`, `blt`, `bltu`, `bge`, `bgeu`. Remember that all other branch comparisons are pseudoinstructions.

This branch block is used to implement branches on the datapath with logic shown in fig-branch-branch-comparator:

![Datapath diagram with a branch comparator taking values from two registers, using the BrUn flag as a select input, and outputting BrEq and BrLT signals to the control-logic block. The control-logic block also determines PCSel for whether the branch is taken, and receives inst[31:0].](/learn/cs61c/assets/datapath-branch-branch-comparator.webp)

The control logic sets two control signals:

1. Sets `BrUn` based on the current instruction, i.e., sets `BrUn=1` if the instruction is `bltu` or `bgeu`.
2. Sets `PCSel` based on branch flags `BrLT` and `BrEq`.

In other words, the control logic subcircuit feeds input into the branch comparator _and_ uses output of the branch comparator to compute additional control signals.[^control-logic].

#### Set `PCSel`

Note that the two output signals `BrLT` and `BrEq` are sufficient for determining the results of all branch comparisons:

* `beq`, `bne`: Check `BrEq` and set `PCSel` accordingly.
* `blt` (and `bltu`): If `BrLT=1`, then `PCSel=taken`.
* `bge` (and `bgeu`): If `BrLT=0`, then `PCSel=taken`. For integers $A$ and $B$, checking $A \geq B$ is equivalent to checking $A \nless B$.

[^control-logic]: See a [later section](/courses/cs61c/learn/lec22#learning-outcomes) for more details.

## Supporting Jumps

### Learning Outcomes

* Implement a datapath that supports unconditional jumps (`jal` and `jalr`).
* Compare the control signals set for `jal` and `jalr`.
* Explain why unconditional jumps do not use the branch comparator.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 19.5 - Single-Cycle CPU Datapath II: Adding JAL" <https://www.youtube.com/embed/op--CudioaA>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 19.4 - Single-Cycle CPU Datapath II: Adding JALR to Datapath" <https://www.youtube.com/embed/l5ML8v9R8w8>

>

> **Note:** Review jump instructions
>
> RISC-V has two unconditional jump instructions. 
> For a general overview of unconditional jumps, review [this section](/courses/cs61c/learn/lec12#jump-instructions).
>
> * `jal` (Jump and link): The sole J-Type instruction; review [J-Type details](/courses/cs61c/learn/lec14#learning-outcomes-2).
> * `jalr` (Jump and link register): An I-Type instruction; review [`jalr` instruction format details](/courses/cs61c/learn/lec13#jalr-i-type).
>

### Datapath updates for `jal`

To support `jal`:

* RegFile: We read no registers but write one register `rd`. The value to write is `pc + 4`, i.e., the "link" to the next instruction.
* PC: We **read** from and **write** to PC. The value to write is `pc + imm`.

We can reuse many components of our R-, I-, S-, and B-Type datapath. We will need to **update** two blocks, shown in fig-jal-new-blocks.

![Depiction of jump datapath updates: immediate generator extended for J-type and writeback mux widened to include the PC plus four link value.](/learn/cs61c/assets/datapath-jal-new-blocks.webp)

*Update the Immediate Generator block and the `WBSel` mux.*

**Immediate Generator**: Upgrade the [Immediate Generator](/courses/cs61c/learn/lec20#immediate-generator-block) to support immediates in J-Type instructions.

**Mux**: The `WBSel` mux must now select between **three values** for `wdata` (the data to write to `R[rd]`):

* Arithmetic and Logical R-Type or I-Type instructions: The output of the ALU (`alu`), which is now wired both into `addr` and into the new mux.
* Load instructions: The output of DMEM (`mem`).
* Jump instructions: `pc + 4`.

### Tracing the `jal` Datapath

<!-- ::::{figure}
:label: anim-datapath-jal
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-jal.pptx
:width: 100%
:title: "Slides tracing through the `jal` Datapath."
:::
The `jal` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 Official Lecture Video (YouTube): "Slides tracing through the `jal` Datapath." <https://docs.google.com/presentation/d/e/2PACX-1vRG-3tt1Kr0wyvIhKtNd4_QUT38Kn7gL8ulf_jXpKi8sUlQJ4Vk9cRW0woMIXuXbQ/pubembed?start=false&loop=false>

*The `jal` datapath. Use the menu bar to trace through the animation or access the [original Google slides](https://docs.google.com/presentation/d/1NTWJNNbw4Pk-2SlUlo8JLNw8fOSHKXvQ/edit?usp=sharing).*

1. **Instruction Fetch**: At the beginning of the clock cycle, read PC and fetch the current instruction from IMEM. Feed `pc` and `pc + 4` to blocks.

    Before the next rising clock edge, set the output of the ALU to the input of PC.

1. **Instruction Decode**: Build the immediate `imm` for J-Type instructions. Also configure control logic (see below).

1. **Execute**: Compute `pc + imm` using the ALU. Because control signals are `ASel=1` and `BSel=1`, the two muxes before the ALU will select `pc` and `imm`, respectively. Because `ALUSel=Add`, these two values will be added together using the ALU to produce `pc + imm`.

1. **Memory**: (We don't access DMEM, so skip this.)

1. **Write Back**: Write `pc + 4` output to the destination register by connecting the output of the `WBSel` mux to RegFile's `wdata` input.

    Around the next rising clock edge, `wdata`, `RegWEn`, and `rd` should be held stable through setup and hold time of RegFile.

> **Note:** Control Signals for `jal`
>
> * Configure `ImmSel` to `J`-type immediates.
> * Set `RegWEn` to `1`, i.e., write back to RegFile.
> * Set `BrUn` to _don't care_ (*)[^dont-care]. The `jal` instruction does not use the branch comparator.
> * Set `ASel` to `1`.
> * Set `BSel` to `1`.
> * Set `ALUSel` to `Add`.
> * Set `MemRW` to `Read`. This means **no** write to DMEM.
> * Set `WBSel` to `2` (to select `pc + 4` in anim-datapath-jal).
> * Set `PCSel` to `taken`.
>
> [^dont-care]: Review [Control Signals for Stores](#tracing-the-store-datapath) for an explanation of "don't care."
>

### Datapath updates for `jalr`

To support `jalr`:

* RegFile: We **read** one register `rs1` and write one register `rd`. The value to write is `pc + 4`, i.e., the "link" to the next instruction.
* PC: We **read** from and **write** to `PC`. The value to write is `R[rs1] + imm`.

We do **not need any updates** to our datapath to support `jalr`! Because `jalr` is I-Type, the immediate generator block already supports it. Instead, for `jalr`, we need to set our control signals accordingly.

### Tracing the `jalr` Datapath

<!-- ::::{figure}
:label: anim-datapath-jalr
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-jalr.pptx
:width: 100%
:title: "Slides tracing through the `jalr` Datapath."
:::
The `jalr` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 Official Lecture Video (YouTube): "Slides tracing through the `jalr` Datapath." <https://docs.google.com/presentation/d/e/2PACX-1vTeMjM-GcVH1ueYM4pQwmgUPEBfKJ4xf3PgkGmcv3eYiSOGlLuUZ4ty02YeXq1gqw/pubembed?start=false&loop=false>

*The `jalr` datapath. Use the menu bar to trace through the animation or access the [original Google slides](https://docs.google.com/presentation/d/1E4qsF1FVE6fhnl1wTnp824rWql7BIc6r/edit?usp=sharing).*

1. **Instruction Fetch**: At the beginning of the clock cycle, read PC and fetch the current instruction from `IMEM`. Feed `pc + 4` to blocks.

    Before the next rising clock edge, set the output of the ALU to the input of PC.

1. **Instruction Decode**: Fetch `R[rs1]` from RegFile and build the immediate `imm` for I-Type instructions. Also configure control logic (see below).

1. **Execute**: Compute `R[rs1] + imm` using the ALU. Because control signals are `ASel=0` and `BSel=1`, the two muxes before the ALU will select `R[rs1]` and `imm`, respectively. Because `ALUSel=Add`, the ALU will add these two values together.

1. **Memory**: (We don't access DMEM, so skip this.)

1. **Write Back**: Write `pc + 4` output to the destination register and connect the output of the `WBSel` mux to RegFile's `wdata` input.

    Around the next rising clock edge, `wdata`, `RegWEn`, and `rd` should be held stable through setup and hold time of RegFile.

> **Note:** Control Signals for `jalr`
>
> * Configure `ImmSel` to `I`-type immediates.
> * Set `RegWEn` to `1`, i.e., write back to RegFile.
> * Set `BrUn` to _don't care_ (*)[^dont-care]. The `jalr` instruction does not use the branch comparator.
> * Set `ASel` to `0`.
> * Set `BSel` to `1`.
> * Set `ALUSel` to `Add`.
> * Set `MemRW` to `Read`. This means **no** write to DMEM.
> * Set `WBSel` to `2` (to select `pc + 4` in anim-datapath-jalr).
> * Set `PCSel` to `taken`.
>

## Supporting U-Type

### Learning Outcomes

* Implement a datapath that supports U-Type instructions (`lui` and `auipc`).
* Explain why the ALU (in our course datapath) needs to support wiring the input `B` directly to its output.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 19.6 - Single-Cycle CPU Datapath II: Adding U-Types" <https://www.youtube.com/embed/8q8l0tXs_Lc>

>

At this point, we have a datapath that can support R-, I-, S-, B-, and J-Type instructions. There is just one instruction format left: the **U-Type** (**upper immediate**) instruction. Review [U-Type instructions](/courses/cs61c/learn/lec14#learning-outcomes-4) before continuing.

### Updates needed for U-Type

To support U-Type:

* RegFile: We read no registers but write one register `rd`.
* PC: We **read** from and **write** to PC. The value to write is `pc + 4`.

There are **two** updates we need to make:

* The [**immediate generator**](/courses/cs61c/learn/lec20#immediate-generator-block) must now support immediates in U-Type instructions.
* The [ALU](/courses/cs61c/learn/lec20#arithmetic-logic-unit-alu) must support passing the immediate through (i.e., select only ALU input `B` and ignore input `A`). This operation is needed for the `lui` instruction.

### Tracing the `lui` Datapath

<!-- ::::{figure}
:label: anim-datapath-lui
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-lui.pptx
:width: 100%
:title: "Slides tracing through the `lui` Datapath."
:::
The `lui` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 Official Lecture Video (YouTube): "Slides tracing through the `lui` Datapath." <https://docs.google.com/presentation/d/e/2PACX-1vQaJ2vmNAHWYtsHOqepOlL_mOnOM3HPvfvhTAO_CLlNLoEo17GiOuslYVycWHUb_w/pubembed?start=false&loop=false>

*The `lui` datapath. Use the menu bar to trace through the animation or access the [original Google slides](https://docs.google.com/presentation/d/11CKXsYN9z-0RRWkwVz-Ae6ZvZIcirluV/edit?usp=sharing).*

1. **Instruction Fetch**: At the beginning of the clock cycle, read PC and fetch the current instruction from IMEM.

    Before the next rising clock edge, set `pc + 4` to the input of PC.

1. **Instruction Decode**: Build the immediate `imm` for U-Type instructions. Also configure control logic (see below).

1. **Execute**: Get the value `imm` and set as the ALU output.

1. **Memory**: (We don't access DMEM, so skip this.)

1. **Write Back**: Write the ALU output to the destination register and connect output of the `WBSel` mux to RegFile's `wdata` input.

    Around the next rising clock edge, `wdata`, `RegWEn`, and `rd` should be held stable through setup and hold time of RegFile.

> **Note:** Control Signals for `lui`
>
> * Configure `ImmSel` to `U`-type immediates.
> * Set `RegWEn` to `1`, i.e., write back to RegFile
> * Set `BrUn` to _don't care_ (*)[^dont-care].
> * Set `ASel` to _don't care_ (*)[^dont-care].
> * Set `BSel` to `1`.
> * Set `ALUSel` to connect the input `B` directly to the output (project name: `bsel`).
> * Set `MemRW` to `Read`. This means **no** write to `DMEM`.
> * Set `WBSel` to `1` (to select `alu` output in anim-datapath-lui).
> * Set `PCSel` to `not taken`.
>
> [^dont-care]: Review [Control Signals for Stores](#tracing-the-store-datapath) for an explanation of "don't care."
>

### Tracing the `auipc` Datapath

<!-- ::::{figure}
:label: anim-datapath-auipc
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-auipc.pptx
:width: 100%
:title: "Slides tracing through the `auipc` Datapath."
:::
The `auipc` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 Official Lecture Video (YouTube): "Slides tracing through the `auipc` Datapath." <https://docs.google.com/presentation/d/e/2PACX-1vQTNKmHKQSo2p_zRGfFjMYdnQ5QoIcEeFI57fdjlvmkOQJKbXAZ42_Y6x5iT8TNGw/pubembed?start=false&loop=false>

*The `auipc` datapath. Use the menu bar to trace through the animation or access the [original Google slides](https://docs.google.com/presentation/d/117GS6W-vKD25dAOlAd9ycbFZpMBSAgp1/edit?usp=sharing).*

1. **Instruction Fetch**: At the beginning of the clock cycle, read PC and fetch the current instruction from IMEM. Feed `pc` to `EX` phase.

    Before the next rising clock edge, set `pc + 4` to the input of PC.

1. **Instruction Decode**: Build the immediate `imm` for U-Type instructions. Also configure control logic (see below).

1. **Execute**: Compute `pc + imm` using the ALU. Because control signals are `ASel=1` and `BSel=1`, the two muxes before the ALU will select `pc` and `imm`, respectively. Because `ALUSel=Add`, the ALU will add these two values together.

1. **Memory**: (We don't access DMEM, so skip this.)

1. **Write Back**: Write the ALU output to the destination register and connect output of the `WBSel` mux to RegFile's `wdata` input.

    Around the next rising clock edge, `wdata`, `RegWEn`, and `rd` should be held stable through setup and hold time of RegFile.

> **Note:** Control Signals for `auipc`
>
> * Configure `ImmSel` to `U`-type immediates.
> * Set `RegWEn` to `1`, i.e., write back to RegFile
> * Set `BrUn` to _don't care_ (*)[^dont-care].
> * Set `ASel` to `1`
> * Set `BSel` to `1`.
> * Set `ALUSel` to `Add`.
> * Set `MemRW` to `Read`. This means **no** write to `DMEM`.
> * Set `WBSel` to `1` (to select `alu` output in anim-datapath-auipc).
> * Set `PCSel` to `not taken`.
>