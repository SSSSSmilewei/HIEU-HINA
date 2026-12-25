> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Introduction

### Learning Outcomes

* Identify the five steps to executing a RISC-V instruction.
* Explain that the processor datapath describes the flow of data between state elements of the processor.
* Explain that the processor control describes the signals needed to ensure the datapath operations correctly execute the instructions.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 18.1 - Single-Cycle CPU Datapath I: RISC-V Processor Design" <https://www.youtube.com/embed/YAMqWaTZy8k>

>

In this chapter, we will design a RISC-V processor and connect the software and hardware parts of our CS 61C story. In the [below figure](#learning-outcomes), this chapter designs the hardware that can actually execute RISC-V code. 

![Layered abstraction diagram: compiler, assembler, then machine code above an ISA line, with hardware architecture and logic circuits below. The right side shows matching examples from C and RISC-V assembly through binary, a processor block diagram, and NAND gate logic.](/learn/cs61c/assets/great-ideas-1-abstraction.webp)

*Great Idea #1: Abstraction.*

There are **many** such variations of RISC-V processor hardware; we will discuss one such processor this chapter, and a second one soon. There are many other designs of RISC-V chips on the market[^sifive]. Ultimately, _all RISC-V processors must correctly execute RISC-V instructions_. Let's see how!

[^sifive]: See [SiFive](https://www.sifive.com/boards/hifive-premier-p550) for some additional examples.

> **Tip:** Hardware descriptions are inherently parallel
>
> Before we continue, remember that we emphasize parallelism in this course. Even at the hardware level, all gates operate in parallel, and state elements are all synchronized to the same clock. This means that these functional units are all operating in parallel!
>

![Modern machine-structures stack highlighting parallelism: software layers above ISA, hardware organization below, with explicit multicore, vector, and accelerator-style parallel components.](/learn/cs61c/assets/great-ideas-new-school-machine-structures.webp)

*"New-School" Machine Structures leverage parallelism in both software and hardware.*

If we execute a single instruction on a single clock cycle, combinational logic blocks might be operating on garbage until they get the right values from state elements, and we will often need to wait until the end of the clock cycle before we can guarantee stable values for the next instruction. In the next chapter, we will discuss pipelining, which lets us execute multiple instructions in parallel.

### Datapath vs. Control

To build a processor, recall the basic computer layout below (from a [previous chapter](/courses/cs61c/learn/lec09#learning-outcomes-1)). The processor on the left of the figure is the active part of the computer that does all the work. It accesses memory to read/write data, it executes instructions, and it makes decisions on which instruction to execute next.

> Here the official notes embed content from another section (#fig-von-neumann); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/datapath/>

Inside the processor, there are two main components:

* **Datapath** ("the brawn"): The portion of the processor that contains the hardware necessary to perform operations required by the processor. The RISC-V datapath describes the flow of data between core elements of the RISC-V processor.
* **Control** ("the brain"): The portion of the processor (also in hardware) that tells the datapath what needs to be done. The control describes the signals needed to ensure the elements of the datapath correctly execute a RISC-V instruction.

> **Note:** Datapath vs. Control
>
> Control and Datapath are two _abstractions_ that together comprise the CPU. Under the hood, both are designed with combinational logic and state elements.

One analogy comes from the operation of the [International Space Station](https://en.wikipedia.org/wiki/International_Space_Station) (ISS). The space station is like the datapath that has all the hardware needed to perform operations in space. Mission control is on the Earth and, given some data from the space station, sends directions back to the ISS. Both the space station and mission control have computers (e.g., combinational logic) and state, and both are needed to ensure correct operation of the International Space Station as a system.

![Photo of the International Space Station used as an analogy for the processor datapath as hardware that performs operations.](/learn/cs61c/assets/datapath-space-iss.webp)

*The RISC-V datapath is like a space station.*

![Photo of mission-control operators used as an analogy for control logic that directs datapath actions.](/learn/cs61c/assets/datapath-space-mission-control.webp)

*The RISC-V control logic is like mission control.*

### Single-Cycle Processor

A CPU is a complex digital logic system that updates state using combinational logic. It has two types of elements (discussed in the [next section](#learning-outcomes-1)):

* [State elements](#learning-outcomes-1) that contain state, e.g., registers, memory, etc.
* Combinational Logic Blocks that operate on data values, e.g., [ALU](/courses/cs61c/learn/lec19#learning-outcomes-2), [muxes](/courses/cs61c/learn/lec19#learning-outcomes), combinational logic, etc.

Our goal for this chapter is to design a **single-cycle processor** that **executes one instruction each cycle**, starting from fetching the instruction all the way to updating the PC for the next instruction.

* During each clock cycle, the current outputs of the state elements _drive the inputs_ to combinational logic, whose outputs settle at the inputs to the state elements before the next rising clock edge.
* Then, at the **rising clock edge**, all the state elements are _updated_ with the combinational logic outputs, and execution moves to the next clock cycle.

#### The Processor as a State Machine?

Theoretically, to design our CPU we could implement something like fig-monolithic-datapath. We could make a "finite" state machine that considers every instruction as a separate state, then specifies combinational logic for transitioning to every other possible instruction.

![Strawman monolithic CPU datapath drawn as one bulky logic blob connected to state elements, illustrating why per-instruction hardware duplication is impractical.](/learn/cs61c/assets/datapath-monolithic-datapath.webp)

*A strawman, bulky approach to implementing our datapath. We discuss the state elements listed in the figure in the [next section](#learning-outcomes-1).*

> **Note:** Problem: A single "monolithic" block would be bulky and inefficient
>
> While we could theoretically build a separate "bubble" of combinational logic for every single instruction and use multiplexers to select between them, that is not practical because many instructions share the same data path.

### 5 Steps to a RISC-V Instruction

Instead of the complicated FSM approach above, we will break up the process into **five steps**, then connect the steps to create the whole processor circuit. For each instruction, we will determine whether additional logic needs to be incorporated into each phase.

The benefit of this approach is two-fold:

1. Smaller steps are easier to design
1. Modularity means that we can optimize one step without touching the others.

> **Note:** Five steps to a RISC-V instruction
>
> 1. **Instruction Fetch (`IF`)**: Fetch the instruction from [memory](#imem-instruction-memory) and increment the [program counter](#program-counter).
> 1. **Instruction Decode (`ID`)**: Determine the operation from the bits of the instruction and read registers from the [register file](#register-file-regfile).
> 1. **Execute (`EX`)**: Use the [Arithmetic Logic Unit (ALU)](/courses/cs61c/learn/lec19#learning-outcomes-2) to perform the operation.
> 1. **Memory Access (`MEM`)**: Load data from [memory](#dmem-data-memory), or store data[^mem-phase] to memory.
> 1. **Write Back (`WB`)**: Write back[^wb-phase] to the [register file](#register-file-regfile).

In the single-cycle datapath, all phases of one RV32I instruction will execute within the same cycle[^mem-phase][^wb-phase]: Instruction Fetch (`IF`) starts on the first rising edge of a clock, and Write Back (`WB`) finishes[^wb-phase] the final result on the next rising edge.

> **Note:** Not all steps are needed for every instruction!
>
> For example, our [R-Type instructions](#learning-outcomes-2), does not need memory access, and [stores](/courses/cs61c/learn/lec21#learning-outcomes) do not need to write back to the register file. Nevertheless, across the different RISC-V instruction formats, the actions are largely the same, regardless of the exact instruction. From P&H 4.1:
>
> > The simplicity and regularity of the RISC-V instruction set simplify the implementation by making the execution of many of the instruction classes similar.
>

[^mem-phase]: It is more accurate to say that during `MEM`, we setup the data to store back to `DMEM` by ensuring that the input to `DMEM` is stable before the next rising edge of the clock. Then, on the rising edge, `MEM` stores the correct value to memory. See more: [DMEM](#dmem-data-memory)

[^wb-phase]: For our single-cycle datapath, it is more accurate to say that during `WB`, we set up the value to write back to the Register File by ensuring that the input D of register `rd` is stable at setup time, before the next rising edge of the clock. Then, on the rising edge, the register `rd` takes this value, then after a clk-to-q delay, has the correct value on its output Q. See more: [RegFile](#register-file-regfile)

In the next section, we introduce the key elements of a RISC-V **datapath**. For now, we share fig-five-step-single-cycle-datapath and let you guess at the meaning of each hardware block.

![Single-cycle datapath overview labeled by IF, ID, EX, MEM, and WB showing state elements, ALU and mux paths across one instruction cycle.](/learn/cs61c/assets/datapath-five-step-single-cycle-datapath.webp)

*Five steps of a single-cycle datapath. See [this section](#learning-outcomes-1) for descriptions of each hardware block.*

We emphasize the layer of abstraction between datapath and control with fig-five-step-single-cycle-control below. The control logic selects "needed" datapath lines based on the instruction. The control logic specifies if data needs to be written to memory or registers, which arithmetic or logical operation to execute, selectors for MUXes, etc.

![Same five-step datapath annotated with control influence, highlighting how control signals select active data paths for each instruction.](/learn/cs61c/assets/datapath-five-step-single-cycle-control.webp)

*As the datapath computes values, the control logic selects the necessary values needed to execute the instruction.*

From P&H Section 4.7:

> **Quote**
> Instructions and data move generally from left to right through the five [steps] as they complete execution.
>
> There are, however, two exceptions to this left-to-right flow of instructions:
>
> * The write-back [step], which places the results back into the register file in the middle of the datapath
> * The selection of the next value of the PC, choosing between the incremental PC and the branch address...
>
> Data flowing from right to left do not affect the current instruction; these reverse data movements influence only later instructions in the pipeline.

> **Note:** 5 Phases? 5 Stages?
>
> For now for our current single-cycle datapath approach, we will use the term **phase** to refer to each of the five steps to execute an instruction within a single clock cycle.
>
> You will see the literature refer to a "5-stage RISC-V pipeline." In our class, we reserve the term **stage** to refer to a step in a **pipelined architecture**, where an instruction takes up to five clock cycles to execute, one cycle per step. We discuss this later.
>

Finally, we note that this single-cycle approach is not practical, since the clock cycle must stretch to accommodate the slowest instruction that takes all five steps. After designing the single-cycle datapath, we will look at faster implementations that leverage **pipelining**.

## State Elements on the Datapath

### Learning Outcomes

* Describe the main state elements on the single-cycle RISC-V datapath.
* Identify when data is written on synchronous state elements on the RISC-V datapath.
* Compare and contrast read and write behaviors of RISC-V state elements.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 18.2 - Single-Cycle CPU Datapath I: Building a RISC-V Processor" <https://www.youtube.com/embed/8Dv725H2-Os>

>

As mentioned in the previous section, a CPU has two types of elements, reflecting the design of many digital logic systems.

* [State elements](#learning-outcomes-1) that contain state: registers and memory
* Combinational Logic Blocks that operate on data values: [ALU](/courses/cs61c/learn/lec19#learning-outcomes-2), other combinational logic, etc.

In this section, we discuss the **state elements** needed in a RISC-V processor. We will discuss and introduce the combinational logic blocks as we build out the full datapath.

#### Program Counter

The Program Counter (PC) is a 32-bit register in fig-element-pc and holds the value of the **current instruction**, i.e., instruction to execute in the current clock cycle.

![Program counter block: one N-bit register with data-in, write-enable, clock input, and N-bit data output.](/learn/cs61c/assets/datapath-element-pc.webp)

*The Program Counter, PC, is a single 32-bit register in the CPU.*

> **Note:** PC Signals
>
> **Input**:
>
> * _Data_: N-bit data input bus
> * _Control_: Write Enable bit. 1: asserted/high, 0: deasserted/low.
> * Clock signal.
>
> **Output**:
>
> * _Data_: N-bit data output bus
>

**Behavior**:

* _Read_: At all other times, Data Out will not change; it will output its current value.
* _Write_: **Rising-edge triggered**. On rising clock edge, if Write Enable is 1, set Data Out to Data In (delay of clk-to-q).

#### Register File (Regfile)

The **Register File** (or RegFile) has 32 registers: register numbers `x0` to `x31`.

![Register file block taking in a 32-bit wdata, 5-bit rd, 5-bit rs1 register value, and 5-bit rs2 register value inputs. The register block outputs two 32-bit rdata1 and rdata2 output values and is controlled by a RegWEn and clk signal.](/learn/cs61c/assets/datapath-element-regfile.webp)

*The RegFile is symbolically written as RegFile and is composed of registers `x0` to `x31`.*

| Name | Direction | Bit Width | Description |
| :-- | :-- | :-- | :-- |
| `rs1` (`ReadIndex1`) | Input | 5 | Determines which register's value is sent to the `rdata1` (`ReadData1`) output |
| `rs2` (`ReadIndex2`) | Input | 5 | Determines which register's value is sent to the `rdata2` (`ReadData2`) output |
| `rd` (`WriteIndex`) | Input | 5 | The register to write to on the next rising edge of the clock (if `RegWEn` is 1) |
| `wdata` (`WriteData`) | Input | 32 | The data to write into `rd` on the next rising edge of the clock (if `RegWEn` is 1) |
| `RegWEn` | Input | 1 | Determines whether data is written to the register file on the next rising edge of the clock |
| `clk` | Input | 1 | Clock input |
| `rdata1` (`ReadData1`) | Output | 32 | The value of the register identified by `rs1` (`ReadIndex1`) |
| `rdata2` (`ReadData2`) | Output | 32 | The value of the register identified by `rs2`(`ReadIndex2`) |

**Behavior**:

* Registers are accessed via their 5-bit register numbers:
  * `R[rs1]`: `rs1` selects register to put on `rdata1` bus out.
  * `R[rs2]`: `rs2` selects register to put on `rdata2` bus out.
  * `R[rd]`: `rd` selects register to be written via `wdata` when `RegWEn` is set to 1.
* _Read_: As long as `rs1` and `rs2` are valid, then `rdata1` and `rdata2` are valid after access time, _regardless of what `RegWEn` is set to_.
* _Write_: **Rising-edge-triggered write**. On rising clock edge, if `RegWEn` is set to 1, write `wdata` to `R[rd]`.

> **Note:** The clock signal is only a factor on write!
>
> For _read_ operations, the RegFile behaves like **a combinational logic block**. Put another way, the read operation is _not_ timed to the rising clock edge and constantly occurs, updating data outputs based on inputs (after some access time delay). This is a necessary assumption to ensure our single-cycle datapath executes all phases of an instruction within one cycle.

#### DMEM: Data Memory

For this class, memory is "magic." Assume a 32-bit byte-addressed memory space, and memory access occurs with 32-bit words. We go into more detail with our course projects.

For our single-cycle datapath, we must access memory **twice**: once during `IF` (Instruction Fetch) to read the instruction from memory, and once during `MEM` (Memory Access) if we load/store data from/to memory. We therefore need two memory blocks: IMEM and DMEM for instruction memory and data memory, respectively.[^imem-dmem-cache]

[^imem-dmem-cache]: Under the hood, IMEM and DMEM are placeholders for L1 caches: `L1i`, `L1d`. See a [later section](https://notes.cs61c.org/content/caches-intro/memory-hierarchy#sec-multi-level-caches).

The Data Memory block DMEM has edge-triggered writes, just like RegFile.

![Data memory block with 32-bit address and 32-bit write-data inputs, MemRW and clk control signals, and 32-bit rdata output.](/learn/cs61c/assets/datapath-element-dmem.webp)

*The Data Memory block DMEM. Read operations behave like combinational logic, whereas write operations occur on the rising clock edge.*

| Name | Direction | Bit Width | Description |
| :-- | :-- | :-- | :-- |
| `addr`  | Input | 32 | The address in memory to read from or write to |
| `wdata` | Input | 32 | Data to write to memory |
| `MemRW` | Input | 1 | Determines whether data is written to memory on the next rising edge of the clock |
| `clk` | Input | 1 | Clock input |
| `rdata` (`MemReadData`) | Output | 32 | Data at `addr` (`MemAddress`) from memory |

**Behavior**: DMEM read/writes behave similarly to Regfile, though now we provide memory addresses as input, not register numbers.

* Read: Address `addr` selects word to put on `rdata` bus. If `MemRW` is 0 and `addr` is valid, then `rdata` is valid after access time.
* Write: **Rising-edge-triggered write**. On rising clock edge, if `MemRW` is set to 1, write `wdata` to address `addr`.

> **Note:** Partial Loads and Stores
>
> We implement a more complicated DMEM block in our project; see the [Partial Loads and Stores section](/courses/cs61c/learn/lec21#partial-loads-and-stores-course-project-details).

#### IMEM: Instruction Memory

The Instruction Memory block IMEM is a **read-only memory** that fetches instructions.[^imem-foot]

[^imem-foot]: We will need to write the instruction memory when we load the program, which we ignore for simplicity.

![Instruction memory block with 32-bit address input and 32-bit instruction output, modeled as read-only combinational fetch logic. On the right, IMEM block signal.](/learn/cs61c/assets/datapath-element-imem.webp)

*In our CPU, the Instruction Memory block IMEM is read-only and behaves like combinational logic.*

| Name | Direction | Bit Width | Description |
| :-- | :-- | :-- | :-- |
| `addr` (N/A) | Input | 32 | The address in memory to read from |
| `inst` (`Instruction`) | Output | 32 | The instruction at memory address `addr`(`ProgramCounter`) |

**Behavior**:

* Read: Address `addr` selects word to put on `inst` bus. If `addr` is valid, then `inst` is valid after access time.

> **Note:** IMEM is not clocked!
>
> In our CPU, we assume IMEM is a read-only state element and is **not clocked**. It therefore _always_ behaves like a combinational logic block.
>

## R-Type Datapath, ALU

### Learning Outcomes

* Implement a datapath that supports R-Type instructions.
* Compare the datapath elements and logic needed to support `add` and `sub` instructions.
* Reason about the high-level design of an ALU element that supports RV32I instructions.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 18.3 - Single-Cycle CPU Datapath I: R-Type Add Datapath”<https://www.youtube.com/embed/f1cZGi4mZqo>

>
> Until 7:40. The add timing from 7:40 onwards is discussed in a [later section](/courses/cs61c/learn/lec22#learning-outcomes-1).

> **Note**: 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 18.4 - Single-Cycle CPU Datapath I: Sub Datapath”<https://www.youtube.com/embed/fVjZzX46SU4>

>

### Building a processor that `add`s

To start off, let's build the simplest processor we can: a processor that can process only one instruction: `add`. Programs will just be a series of `add`s:

```bash
add x18 x18 x10
add x18 x18 x18
add ...
```

> **Tip:** Review the `add` instruction
>
> * [The `add` instruction](/courses/cs61c/learn/lec09#learning-outcomes-3)
> * [R-Type instruction formats](/courses/cs61c/learn/lec13#learning-outcomes-1)
> * [The Program Counter](/courses/cs61c/learn/lec11#learning-outcomes)

In order to support `add` in our datapath, we consider the  two state elements changed by this instruction's operations:

* RegFile: We **read** two registers `rs1` and `rs2` and write one register `rd`. The value to write is the **sum** between the two read register values, `R[rs1] + R[rs2]`.
* PC: We **read** from and **write** to the PC register. The value to write is `PC + 4`.

Other state elements:

* IMEM: The processor must **read** the RV32I instruction from the read-only IMEM during the `IF` (Instruction Fetch) phase.
* DMEM: The processor does not additionally access memory via a load or store. The `add` instruction does not participate in the `MEM` phase of [the five step process](#5-steps-to-a-risc-v-instruction).

> **Note:** Goal: Iteratively Build Processor
> In these notes, we will iteratively build the processor, meaning we will introduce important combinational logic blocks as the processor supports more instructions. Some animations will therefore not include the entire datapath. For exercises involving the full datapath, see the end of this chapter.

![Datapath variant for add-only execution with IMEM, PC, RegFile, and ALU active while DMEM is disconnected and unused.](/learn/cs61c/assets/datapath-add-no-dmem.webp)

*For now, we disconnect DMEM since it is unused for `add` (fig-add-no-dmem). We will add it back when we discuss [loads and stores](/courses/cs61c/learn/lec21#learning-outcomes).*

### Tracing the `add` Datapath

Given the above analysis, we can now connect wires between key elements of our processor.

<!-- ::::{figure}
:label: anim-datapath-add
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-add.pptx
:width: 100%
:title: "Slides tracing through the `add` Datapath."
:::
The `add` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 Official lecture video (YouTube): “Slides tracing through the `add` Datapath.”<https://docs.google.com/presentation/d/e/2PACX-1vTjoG1_5TXfFBOQnHyRBwkrcRobHXJH4WCXyt57uABZuIpE3eBShew6e1ma0qVJ3A/pubembed?start=false&loop=false>

*The `add` datapath. Use the menu bar to trace through the animation or access the [original Google slides](https://docs.google.com/presentation/d/1Md-1g2Cme3ScuGS4jPW23wFhUi8ysedu/edit?usp=sharing).*

1. **Instruction Fetch**:
    * On the rising clock edge, the `pc` wire updates to the instruction to execute in this cycle. It feeds into IMEM which, after some delay, updates the `inst` output signal.
    * Increment the PC to the next instruction. The `pc` wire also feeds into a small adder that adds `4`. The output to this small adder is wired to the input of the `PC` register, set up and ready to update on the next rising clock edge.

1. **Instruction Decode**: We only have one instruction, so decoding is simply decoding the specific bits to identify the registers. We use the green card and our [R-Type format](https://notes.cs61c.org/content/misc/rv32i-green-card#tab-rv32i-types) to introduce a splitter on the `inst` signal to "index" into the RegFile as follows:
    * Wire `inst[7:11]` (bits 7 through 11, inclusive) to the `rd` input of RegFile.
    * Wire `inst[15:19]` to the `rs1` input of RegFile.
    * Wire `inst[20:24]` to the `rs2` input of RegFile.

    After some delay, the RegFile updates the `rdata1` and `rdata2` signals to the values of `R[rs1]` and `R[rs2]`, where `rs1` and `rs2` are determined from the instruction `inst`.

1. **Execute**: Our ALU (see [below](#arithmetic-logic-unit-alu)) should perform the *Addition* operation. For now, we just mark this block as an Adder. Feed in the two RegFile output signals into the `A` and `B` inputs of the "ALU" (marked as an Add block in anim-datapath-add). After some delay, the block's output signal is updated to the *sum* of the two input values.

1. **Memory**: (We don't access memory, so skip this.)

1. **Write Back**: Connect the output signal of the ALU to the `wdata` input signal of the RegFile. Set the RegFile control signal `RegWEn` to `1` to indicate that `wdata` should be written to `R[rd]` on the next rising clock edge.

    Around the next rising clock edge, `wdata`, `RegWEn`, and `rd` should be held stable through setup and hold time of RegFile.

### Building a processor that `add`s and `sub`s

Next, let's improve our processor by supporting two instructions: `add` and `sub`. Example program:

```bash
add x18 x18 x10
sub x18 x18 x18
sub ...
add ...
```

Let's again consider the state elements changed by this instruction's operations:

* RegFile: We still **read** two registers `rs1` and `rs2` and write one register `rd`. But now the value to write is the **difference** between the two read register values, `R[rs1] - R[rs2]`.
* PC: We **read** from and **write** to the PC register. The value to write is `pc + 4`.

`sub` is almost the same as `add`, except now the ALU subtracts. We implement the support for both `add` and `sub` by assuming more complexity in the Control Logic "block" (fig-sub-datapath).

![Datapath for add and sub where control logic decodes instruction bits and drives ALUSel while register and PC paths remain the same.](/learn/cs61c/assets/datapath-sub-datapath.webp)

*To implement `sub` and `add`, we update control logic.*

> **Note:** Show explanation
>
> * Control logic takes as input all 32 bits of the instruction `inst`.
> * Outputs the `RegWEn` signal, connected to RegFile. Set as `1` to ensure we write `wdata` to `R[rd]`.
> * Outputs `ALUSel` control signal, connected to ALU, which selects the ALU operation to output. Output an "add" or "sub" signal, depending on the instruction.

How do we determine `add` or `sub`? Recall our discussion of [Design Decisions for R-Type](/courses/cs61c/learn/lec13#design-decisions-for-r-type): `add` and `sub` have the same `opcode` and `funct3` fields, but different `funct7` fields. Importantly, the `inst[30]` bit is `1` for `sub` and `0` for `add`.

### Building an R-Type processor

We can extend our reasoning above to build a processor that implements all [R-Type instructions](/courses/cs61c/learn/lec13#design-decisions-for-r-type):

* Build an ALU that supports all R-Type arithmetic and logic operations on operands `R[rs1]` and `R[rs2]`.
* Build a Control Logic block that use the instruction bits `inst` to select the appropriate ALU operations and set `ALUSel` accordingly.

### Arithmetic Logic Unit (ALU)

We encourage revisiting this section after reading a few more example datapath traces.

In the [previous chapter](/courses/cs61c/learn/lec19#learning-outcomes-2) we implemented a basic four-operation ALU. As shown in fig-element-alu and tab-alu-signals, the RISC-V ALU takes the same input and output, but the control signal `ALUSel` is much wider to accommodate the functionality needed for the full RISC-V datapath.

![ALU block symbol with inputs A, B, and ALUSel and output ALUResult, representing arithmetic and logic operations used across instruction types.](/learn/cs61c/assets/datapath-element-alu.webp)

*ALU Block.*

| Name | Direction | Bit Width | Description |
| :-- | :-- | :-- | :-- |
| `A` | Input | 32  | Data to use for Input A in the ALU operation |
| `B` | Input | 32  | Data to use for Input B in the ALU operation |
| `ALUSel` | Input | 4 | Selects which operation the ALU should perform (see tab-alu-operations) |
| `ALUResult` | Output | 32 | Result of the ALU operation |

In the full RISC-V implementation, our ALU (fig-element-alu) must perform arithmetic for many signals:

* Register-register arithmetic and logical operations for R-Type instructions
* Register-immediate arithmetic and logical operations for [I-Type](#learning-outcomes-3) instructions
* Base + Immediate address computation for [loads and stores](/courses/cs61c/learn/lec21#learning-outcomes)
* PC-relative address computation (See datapath for [Branches](/courses/cs61c/learn/lec21#learning-outcomes-1) and [Jumps](/courses/cs61c/learn/lec21#learning-outcomes-2))
* Upper immediate computation (see datapath for [U-Type](/courses/cs61c/learn/lec21#learning-outcomes-3))

#### Course Project Details

Below, we detail the ALU operations that must be implemented for the **course project**'s datapath.

> **Note:** Course Project vs. RISC-V ISA
>
> Note that the implementation of functional units like the ALU are **intentionally unspecified** in the ISA. In general, you cannot/should not expect all RISC-V architectures to follow any of the specifications in tab-alu-signals, including but not limited to:
>
> * The specified `ALUSel` values (e.g., that add has `ALUSel=0`)
> * Support for general multiplication (not in the Base RV32I ISA)
> * `bsel`, which is needed for our datapath's support for [U-Type](/courses/cs61c/learn/lec21#learning-outcomes-3).

| `ALUSel` Value <br/>(for Project) | Operation | ALU Function |
| :-- | :-- | :-- |
| 0  |  add   | `ALUResult = A + B` |
| 1  | sll    | `ALUResult = A << B[4:0]`|
| 2  | slt    | `ALUResult = (A < B (signed)) ? 1 : 0` |
| 3  | Unused | - |
| 4  | xor    | `ALUResult = A ^ B` |
| 5  | srl    | `ALUResult = (unsigned) A >> B[4:0]` |
| 6  | or     | `ALUResult = A \| B` |
| 7  | and    | `ALUResult = A & B` |
| 8  | mul    | `ALUResult = (signed) (A * B)[31:0]` |
| 9  | mulh   | `ALUResult = (signed) (A * B)[63:32]` |
| 10 | Unused | - |
| 11 | mulhu  | `ALUResult = (A * B)[63:32]` |
| 12 | sub    | `ALUResult = A - B` |
| 13 | sra    | `ALUResult = (signed) A >> B[4:0]` |
| 14 | Unused | - |
| 15 | bsel   | `ALUResult = B` |

Observations/reminders:

* When performing shifts, only the lower 5 bits of `B` are needed, because only shifts of up to 32 are supported.
* The comparator component might be useful for implementing instructions that involve comparing inputs. See the [branch implementation](/courses/cs61c/learn/lec21#learning-outcomes-1) later in this chapter.
* A multiplexer (MUX) might be useful when deciding between operation outputs (recall our [basic 4-operation ALU](/courses/cs61c/learn/lec19#learning-outcomes-2)). Consider first processing the input for **all** operations first, and then outputting the one of your choice.
* See general multiplication notes below.

#### General Multiplication

An ALU that implements the `mul`, `mulh`, and `mulhu` instructions can support parts of the [RISC-V "M" extension](https://docs.riscv.org/reference/isa/unpriv/m-st-ext.html).

| Instruction | Name | Description | Type | Opcode | Funct3 | Funct7 |
| :--- | :--- | :--- | :---: | :------ | :--- | :--- |
| `mul rd rs1 rs2` | MULtiply | `R[rd] = (R[rs1] * R[rs2])[31:0]` | R | `011 0011` | `000` | `000 0001` |
| `mulh rd rs1 rs2` | MULtiply Higher Bits | `R[rd] = (R[rs1] * R[rs2])[63:32]` (Signed) | R | `011 0011` | `001` | `000 0001` |
| `mulhu rd rs1 rs2` | MULtiply Higher Bits (Unsigned) |  `R[rd] = (R[rs1] * R[rs2])[63:32]` (Unsigned)  | R | `011 0011` | `011` | `000 0001` |

The result of multiplying 2 32-bit numbers can be up to 64 bits of information, but we're limited to 32-bit data lines, so `mulh` and `mulhu` are used to get the upper 32 bits of the product. The `Multiplier` component has a `Carry Out` output (with the description "the upper bits of the product") which might be particularly useful for certain multiply operations.

## Supporting Immediates

### Learning Outcomes

* Implement a datapath that supports R-Type and I-Type arithmetic/logical instructions by reusing the ALU and adding an immediate generator block.
* Explain why a MUX is needed at the `B` input of the ALU.
* Design an immediate generator block that outputs a 32-bit immediate value from a 32-bit instruction.
* Extend the immediate generator block to support multiple immediate formats based on instruction format: I-, S-, B-, J-, and U-Type.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 18.5 - Single-Cycle CPU Datapath I: Datapath with Immediates" <https://www.youtube.com/embed/vtZ6UAboFRk>

>

### Building a R-Type + `addi` processor

Let's extend our R-Type datapath to support I-Type arithmetic and logical instructions, starting with `addi`. To support `addi`:

* RegFile: We **read** _one_ register `rs1` and write one register `rd`. The value to write is `R[rs1] + imm`, the **sum** of the read register value and an immediate.
* PC: We **read** from and **write** to PC. The value to write is `pc + 4`.

The `addi` instruction updates the same two states as R-Type instructions. But we now need to build an immediate `imm`!

To do so, we **reuse** what already exists in our R-Type datapath, then consider what additional blocks we need to add. In fig-addi-cloud, we notice:

* We can leave the `PC = PC + 4` portion of the datapath unchanged.
* We can reuse much of the read/writing of the RegFile portion of the datapath. We still want to read `R[rs1]` and write `R[rd]`.
* We want add two 32-bit values, so we should probably reuse the `ALU` to "add."
  * We can keep the wire to ALU's input signal `A` unchanged.
  * We want to change the input signal `B` to be set to an immediate `imm` so that the ALU computes `alu = R[rs1] + imm`.

![Datapath overlay for addi showing reused R-type paths and highlighted need for immediate generation and ALU input selection.](/learn/cs61c/assets/datapath-addi-cloud.webp)

*`addi`: Reuse `PC = PC + 4` loop and ideally the "add" operation in the ALU.*

We therefore need **additional logic** that, for I-Type instructions, feeds in an immediate `imm` to ALU input `B` (instead of `R[rs2]`, used for R-Type). fig-addi-new-blocks introduces the two new blocks and wires them to our existing datapath:

1. A new **mux** selects the ALU input `B` based on a new control signal `BSel`. Read about muxes/multiplexors in a [previous section](/courses/cs61c/learn/lec19#learning-outcomes).
    * Set `BSel` to `1` to pass in the immediate `imm`.
    * Set `Bsel` to `0` to pass in the register value `R[rs2]`.
1. A new block, the **immediate generator**, generates a 32-bit value `imm` from the instruction bits `inst`.

![Updated datapath introducing an ImmGen block and BSel mux feeding the ALU B input with either register data or immediate.](/learn/cs61c/assets/datapath-addi-new-blocks.webp)

*`addi`: Add the `BSel` mux and the `ImmGen` block.*

### Tracing the `addi` Datapath

Let's walk through the `addi` datapath with this new knowledge.

<!-- ::::{figure}
:label: anim-datapath-addi
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-addi.pptx
:width: 100%
:alt: "Addi datapath trace slide showing control choices and data flow from IMEM and RegFile through ALU to writeback."
:title: "Slides walking through the `addi` Datapath."
:::
The `addi` datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file. 
:::: -->

> 🎥 Official lecture video (YouTube): “Slides tracing through the `addi` Datapath.”<https://docs.google.com/presentation/d/e/2PACX-1vTd4As46cq50NW45y6rUi3eNLajyd-yaaiO2hky-fUgX5G5i5vQCgvdo0hQ78c2Bg/pubembed?start=false&loop=false>

*The `addi` datapath. Use the menu bar to trace through the animation or access the [original Google slides](https://docs.google.com/presentation/d/1P6cAJaZCHFy5jj-MFHh4L2hy7XHpCH47/edit?usp=sharing).*

1. **Instruction Fetch**: Increment PC to next instruction (see [R-Type datapath](#tracing-the-add-datapath)). Read the instruction `inst` from IMEM.

1. **Instruction Decode**:
    * Read `R[rs1]` from RegFile (see [R-Type](#tracing-the-add-datapath)).
    * Set up the destination register `rd` for writing.
    * Build the immediate `imm`. For [I-Type instructions](/courses/cs61c/learn/lec13#design-decisions-for-i-type), wire the upper 12 bits of the instruction `inst[31:20]` to the input to the Immediate Generator block.
    * Configure control logic.
        * Configure `ImmSel` to `I`-type immediates (for now, we only have one type of immediate).
        * Set `RegWEn` to `1`.
        * Set `BSel` to `1`.
        * Set `ALUSel` to `Add`.

    After some delay, the immediate generator block's output signal `imm` is updated to the appropriate sign-extended 32-bit immediate value, register value `R[rs1]` is read, and control signals are set.

1. **Execute**: Because the control line `BSel=1` selects the generated immediate `imm` for ALU input `B`, our ALU computes `R[rs1] + imm`.

1. **Memory**: (We don't access DMEM, so skip this.)

1. **Write Back**: Write ALU output to the destination register by connecting `alu` to RegFile's `wdata` input (see [R-Type](#tracing-the-add-datapath)).

    Around the next rising clock edge, `wdata`, `RegWEn`, and `rd` should be held stable through setup and hold time of RegFile.

> **Note:** RegFile still outputs two signals!
>
> In our datapath, read operations are like combinational logic, meaning RegFile, IMEM, and DMEM perform reads based on the input signals. There is no way to "turn off" read operations.
>
> Data `inst[24:20]` still feeds into RegFile, which still outputs `R[rs2]`.
> However, control `Bsel=1` means `R[rs2]` data line is ignored.
>
> In general, our diagrams will omit unselected data lines from lighting.
>

### Immediate Generator Block

We encourage revisiting this section after reading a few more example datapath traces.

> **Note:** The Immediate Generator is combinational logic
>
> In the full RISC-V implementation, our Immediate Generator (fig-element-immgen) generates 32-bit values for all instruction formats that have immediates. The precise 32-bit output `imm` depends on the instruction `inst`, which specifies:
>
> * The immediate "type," based on the instruction format type: I-, S-, B-, J-, and U-Type.
> * The immediate bits in the instruction, which depends on the instruction type.
>
> We recommend reviewing the "bit swirling" of immediates from a [previous section](/courses/cs61c/learn/lec14#b-type-vs-i-type-s-type-immediate-formats).
>

![ImmGen block for I-type immediates: input is inst[31:20] and output is imm[31:0] using sign extension. Block is controlled by ImmSel control signal.](/learn/cs61c/assets/datapath-element-immgen.webp)

*Immediate Generator Block*

| Name | Direction | Bit Width | Description |
| :-- | :-- | :-- | :-- |
| Input | `inst` (`Instruction`) | 32 | The instruction being executed |
| Input | `ImmSel` | 3  | Value determining how to reconstruct the immediate |
| Output | `imm` (`Immediate`) | 32 | Value of the immediate in the instruction |

Recall that the bits of the immediate are stored in different bits of the instruction, depending on the type of the instruction. The `ImmSel` signal, which is implemented in the control logic, will determine which type of immediate this subcircuit should generate.

The immediate storage formats are listed below in tab-immgen-types.

<table style="border: 1px solid black; border-collapse: collapse; font-family: monospace; width: 100%;">
  <thead>
    <tr style="background-color: #f2f2f2;">
      <th style="border: 1px solid black; padding: 5px; text-align: left;">Type</th>
      <th style="border: 1px solid black; padding: 5px; text-align: left;">ImmSel (default)</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">Bits 31-20</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">Bits 19-12</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">Bit 11</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">Bits 10-5</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">Bits 4-1</th>
      <th style="border: 1px solid black; padding: 5px; text-align: center;">Bit 0</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">I</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b000</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="3"><code>inst[31]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="3"><code>inst[30:20]</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">S</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b001</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="3"><code>inst[31]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[30:25]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="2"><code>inst[11:7]</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">B</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b010</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="2"><code>inst[31]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[7]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[30:25]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[11:8]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>0</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">U</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b011</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="2"><code>inst[31:12]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="4"><code>0</code></td>
    </tr>
    <tr>
      <td style="border: 1px solid black; padding: 5px;">J</td>
      <td style="border: 1px solid black; padding: 5px;"><code>0b100</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[31]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[19:12]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>inst[20]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;" colspan="2"><code>inst[30:21]</code></td>
      <td style="border: 1px solid black; padding: 5px; text-align: center;"><code>0</code></td>
    </tr>
  </tbody>
</table>

Observations/reminders:

* You should treat I*-type immediates as I-type immediates, since the ALU should only use the lowest 5 bits of the B input when computing shifts.
* Recall that all immediates are 32 bits and **sign-extended**. Sign extension is shown in tab-immgen-types as `inst[31]` repeated in the upper bits.
* U-type instructions require left-shifting the immediate by 12 bits (e.g. `lui` is written as `rd = imm << 12` on the reference card). This should be done in the immediate generator so that the datapath doesn't need to perform any extra shifting.

In the following subsections, we "iteratively" build the immediate generator to support I-Type, then S-Type, then B-Type. We leave the implementation of J-Type and U-Type immediates to you and the course project.

#### I-Type

First, suppose our datapath only supported immediates from I-Type instructions. In this case, the immediate generator would perform two operations as shown in fig-immgen-i-type.

![Depiction of ImmGen for I-type and S-type using a mux to select low immediate bits while sharing sign extension and mid-bit wiring.](/learn/cs61c/assets/datapath-immgen-i-type.webp)

*Immediate Generator Block: I-Type*

> **Note:** Show Explanation
>
> 1. `imm[31:12]`: **Sign-extend**. Copy the **sign bit** `inst[31]` to the upper 20 bits of the immediate, `imm[31:12]`.
> 1. `imm[11:0]`: **Wire**. Directly connect the upper 12 bits of the instruction `inst[31:20]` to the lower 12 bits of the output `imm[11:0]`.
>

#### I-Type, S-Type

Next, suppose our datapath supported immediates from both I-Type and S-Type instructions. The immediate generator must set the lower bits `imm[4:0]` based on the immediate type. In fig-immgen-i-s-type, we implement this selection with a MUX.

![ImmGen for I-type and S-type with a mux routing scattered instruction bits and shared sign extension.](/learn/cs61c/assets/datapath-immgen-i-s-type.webp)

*Immediate Generator Block: I-Type, S-Type*

> **Note:** Show Explanation
>
> 1. `imm[31:12]`: **Sign-extend**. In both instruction formats, `inst[31]` is the sign bit of the immediate. Copy the **sign bit** `inst[31]` to the upper 20 bits of the immediate, `imm[31:12]`.
> 1. `imm[11:5]`: **Wire**. Directly connect the instruction bits `inst[31:25]` to the output `imm[11:5]`.
> 1. `imm[4:0]`: **Select**. Select the five bits to fill `imm[4:0]`: `inst[24:20]` if I-Type, and `inst[11:7]` if S-Type.

#### I-Type, S-Type, B-Type

Finally, suppose our datapath supports I-Type, S-Type, and B-Type instructions. The immediate generator design is shown in fig-immgen-i-s-b-type, now with even more MUXes.

![ImmGen for I-type, S-type, and B-type with multiple muxes routing scattered instruction bits, sign extension, and implicit zero placement.](/learn/cs61c/assets/datapath-immgen-i-s-b-type.webp)

*Immediate Generator Block: I-Type, S-Type, B-Type*

> **Note:** Show Explanation
>
> 1. `imm[31:12]`: **Sign-extend**. In all three instruction formats, `inst[31]` is the sign bit of the immediate. Copy the sign bit `inst[31]` to the upper 20 bits of the immediate, `imm[31:12]`.
> 1. `imm[11]`: **Select** `inst[31]` if I-Type or S-Type, and `inst[7]` if B-Type.
> 1. `imm[10:5]`: **Wire**. Directly connect the instruction bits `inst[30:25]` to the output `imm[10:5]`.
> 1. `imm[4:1]`: **Select**. `inst[24:21]` if I-Type, and `inst[11:8]` if S- or B-Type.
> 1. `imm[0]`: **Select**. `inst[20]` if I-Type, `inst[7]` if S-Type, and `0` ([implicit](/courses/cs61c/learn/lec14#risc-v-extension-16-bit-instructions)) if B-Type.
>

#### Course Project Details

| `ImmGen` Value <br/>(for Project) | Immediate Type |
| :-- | :-- |
| `0b000` | I |
| `0b001` | S |
| `0b010` | B |
| `0b011` | U |
| `0b100` | J |