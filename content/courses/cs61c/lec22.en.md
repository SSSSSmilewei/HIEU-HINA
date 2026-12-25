> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Control Logic Design

### Learning Outcomes

* Given an instruction, identify control signals.
* Explain how a ROM can be used in control logic to translate instruction bits ("address input") into control signals ("word output").
* Implement control logic with ROM and combinational logic blocks.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 20.4 - Single-Cycle CPU Control: Control Logic Design”<https://www.youtube.com/embed/VZHbfvhIEq8>

>

In this section we discuss how to implement the **controller**, i.e., the control logic block. Here is fig-five-step-single-cycle-control from [our chapter introduction](/courses/cs61c/learn/lec03#learning-outcomes) to jog your memory.

> The official notes here embed content from another section (#fig-five-step-single-cycle-control); it is not duplicated on this site. See the original course notes:<https://notes.cs61c.org/content/datapath/>

### Review Control Signals

Before continuing, review the following video, which practices identifying and setting the control signals that set the datapath operation for two different instructions: `sw` and `beq`.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): “[CS61C FA20] Lecture 20.2 - Single-Cycle CPU Control: Datapath Control”<https://www.youtube.com/embed/wM85LGWD54U>

Then, confirm the control signals for the subset of instructions shown in tab-control-truth-table.

| Instruction | PCSel | ImmSel | BrUn | ASel | BSel | ALUSel | MemRW | RegWEn | WBSel |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `add` | +4 | * | * | Reg | Reg | Add | Read | 1 | ALU |
| `sub` | +4 | * | * | Reg | Reg | Sub | Read | 1 | ALU |
| `addi` | +4 | I | * | Reg | Imm | Add | Read | 1 | ALU |
| `lw` | +4 | I | * | Reg | Imm | Add | Read | 1 | Mem |
| `sw` | +4 | S | * | Reg | Imm | Add | Write | 0 | * |
| `beq` | (tab-branch-truth-table) | B | * | PC | Imm | Add | Read | 0 | * |
| `bne` | (tab-branch-truth-table) | B | * | PC | Imm | Add | Read | 0 | * |
| `blt` | (tab-branch-truth-table) | B | 0 | PC | Imm | Add | Read | 0 | * |
| `bltu` | (tab-branch-truth-table) | B | 1 | PC | Imm | Add | Read | 0 | * |
| `jalr` | ALU | I | * | Reg | Imm | Add | Read | 1 | PC+4 |
| `jal` | ALU | J | * | PC | Imm | Add | Read | 1 | PC+4 |
| `auipc` | +4 | U | * | PC | Imm | Add | Read | 1 | ALU |

Remember that branches conditionally update PC based on the output of the [branch comparator block](/courses/cs61c/learn/lec21#branch-comparator-block). The block's output signals `BrEq` and `BrLT` are fed into the control logic, which then sets `PCSel` selector that wires into the `PCSel` mux. See the partial truth table below (tab-branch-truth-table).

| Instruction | Branch? | BrEq | BrLT | PCSel |
| :--- | :--: | :--: | :--: | :--: |
| `beq` | not taken | 0 | * | +4 |
| `beq` | taken | 1 | * | ALU |
| `bne` | not taken | 1 | * | +4 |
| `bne` | taken | 0 | * | ALU |
| `blt` | taken | * | 1 | ALU |
| `bltu` | taken | * | 1 | ALU |

### Control Logic / Controller

The **control logic subcircuit** (i.e., the **controller**) takes the instruction bits (and `BrEq`, `BrLT`) and outputs all the control signals needed to execute that instruction. The control signals are listed in tab-controller-signals.

| Name | Bit Width | Purpose |
| :--- | :--- | :--- |
| `PCSel` | 1 | Selects the ALU input for all B-type instructions where the branch is taken (according to the branch comparator output) and all jumps. Selects the PC+4 input for all other instructions. |
| `ImmSel` | 3 | Selects the instruction format so the immediate generator can extract the immediate correctly. See tab-immgen-operations in the [Immediate Generator section](/courses/cs61c/learn/lec20#immediate-generator-block) |
| `RegWEn` | 1 | 1 if the instruction writes to a register, and 0 otherwise. |
| `BrUn` | 1 | 1 if the branch instruction is unsigned, and 0 if the branch instruction is signed. Don't care for all other instructions. |
| `ASel` | 1 | Selects whether to send the data in `rdata1` (`RegReadData1`) or the PC to the ALU. |
| `BSel` | 1 | Selects whether to send the data in `rdata2` (`RegReadData2`) or the immediate to the ALU. |
| `ALUSel` | 4 | Selects the correct operation for the ALU. See tab-alu-operations in the [ALU section](/courses/cs61c/learn/lec20#arithmetic-logic-unit-alu). |
| `MemRW` | 1 | 1 if the instruction writes to memory, and 0 otherwise. |
| `WBSel` | 2 | Selects whether to write the memory read from DMEM, the ALU output, or PC+4 to `rd`. |

In general, there are two approaches to implementing control logic:

1. **Read-Only Memory (ROM)**:  A ROM reads out words at a given input address. Because the ROM is read-only, it is populated with the needed ones and zeros at design time.

    The regular structure of a ROM means it can easily designed and reprogrammed to fix errors (e.g., during prototyping) or when adding instructions (like extensions for compressed instructions). ROMs are also popular when designing control logic manually, like in this course.

1. **Combinational Logic** using AND, OR, and NOT gates. In real chip design, control is typically designed with logic gates because it is more compact and much faster than ROM alternatives. Today, chip designers use logic synthesis tools to convert truth tables to networks of gates. See this approach [below](#combinational-logic-approach).

### ROM Approach

In this course, we implement the controller design in fig-control-design, which has two subcircuits:

1. **Read-Only Memory (ROM)**: The ROM takes in a 9-bit address constructed from the instruction bits, then outputs a 14-bit "word" that can be decoded into the needed control signals.

2. The **Take branch?** combinational logic block takes in the Branch Comparator outputs and outputs the `PCSel` control signal.

![Controller design with ROM block and decoder symbol generating most control signals from instruction bits and a take-branch logic block generating PCSel from BrEq and BrLT.](/learn/cs61c/assets/datapath-control-design.webp)

*Suggested control design has two parts.*

> **Tip**: Instruction Bits
>
> Why do we only need the 9 instruction bits `inst[30, 14:12, 6:2]`?
>

> **Note:** Show Answer
>
> By reducing the address input, we can reduce the size of our ROM.
>
> In RV32I, the instruction type is defined by the fields `opcode`, `funct3`, and `funct7`, where the latter two are present based on instruction format type. This would imply a 17-bit-wide address to our ROM.
>
> However, upon closer inspection, we realize that several of these bit fields are redundant, resulting in a "9-bit ISA" for RV32I:
>
> * `inst[6:2]`: The five unique bits of the 7-bit wide `opcode` field. In RV32I, only the upper five bits of `opcode` are unique. The lower two bits `inst[1:0]` are fixed in RV32I because they are reserved for extensions (e.g., compressed instructions).
> * `inst[14:12]` The three unique bits of the `funct3` field.
> * `inst[30]`: The only unique bit of the 7-bit wide `funct7` field. This singular bit differentiates `add` from `sub` and `sll` from `srl` (for more details, see [this section](/courses/cs61c/learn/lec13#design-decisions-for-r-type)).
>
> In other words, in RV32I, the instruction type is encoded using only **9 bits**.

> **Tip**: Decoder
>
> What does the decoder do?
>

> **Note:** Show Answer
>
> The decoder takes the 14-bit output word from the ROM and splits it into the control signals in tab-controller-signals, *with the exception* of `PCSel`.

> **Tip:** The `PCSel` control signal
>
> Why do we need a "Part 2"? Why is `PCSel` not directly encoded in the ROM?

> **Note:** Show Answer
>
> The `PCSel` control signal cannot be encoded in the ROM since it depends on `BrEq` and `BrLT` for B-Type/branch instructions. These signals are computed with the branch comparator (from the datapath), which depends on outputs of datapath elements driven by control signals from the ROM unit.
> To complete the control logic, implement the "Take branch?" block as combinational logic to drive the `PCSel` output.

> **Tip**: Stable waveforms
>
> How can we ensure that `PCSel` is stable?

> **Note:** Show Answer
>
> Because the two "parts" of control logic use different data signals that are stable at different parts of the clock cycle, it is possible that early in the cycle, `PCSel` may hold an incorrect value before `BrEq` and `BrLT` are computed using the stable inputs `R[rs1]` and `R[rs2]` of the [branch comparator](/courses/cs61c/learn/lec21#branch-comparator-block). Close to the end of the cycle, `BrEq` and `BrLT` will be stable, thereby setting `PCSel` to the correct value.
>
> The clock cycle must be (at least) long enough to accommodate:
>
> * `ID`: Reading register values `R[rs1]` and `R[rs2]`
> * `EX`: Computing `PC + imm` with the ALU
> * Control: Setting up `BrUn` (and all other `inst`-based signals)
> * `EX`: Comparison using the branch comparator
> * Control: Setting up `PCSel` based on `BrEq` and `BrLT`
>

### Combinational Logic Approach

Because the ROM effectively performs a lookup on a giant [truth table](#review-control-signals), we can alternatively implement our control logic subcircuit entirely using AND, OR, and NOT gates. We can use our trusty [Sum of Products](/courses/cs61c/learn/lec17#canonical-form) approach to write the canonical form, then reduce the expression using Boolean Algebra Laws.

**Example 1**: Suppose we wanted to implement a signal that is high if we have an R-Type instruction. The opcode for all R-Type instructions is `0110011` (instruction bits `inst[7:0]`), so our corresponding boolean expression is:

$$
\text{R-Type} = (\overline{\texttt{inst}[6]} \cdot \texttt{inst}[5] \cdot \texttt{inst}[4] \cdot \overline{\texttt{inst}[3]} \cdot \overline{\texttt{inst}[2]})
$$

**Example 2**: Suppose we wanted to implement the `BrUn` signal. The `BrUn` signal is high if we have a B-Type instruction AND if that instruction's `funct3` indicates an unsigned compare.

| `Instruction` | Opcode <br/>(`inst[6:0]`) | Funct3<br/>(`inst[14:12]`) |
| :--- | :--- | :--- |
| `beq rs1 rs2 label` | `110 0011` | `000` |
| `bne rs1 rs2 label` | `110 0011` | `001` |
| `blt rs1 rs2 label` | `110 0011` | `100` |
| `bltu rs1 rs2 label` | `110 0011` | `110` |
| `bge rs1 rs2 label` | `110 0011` | `101` |
| `bgeu rs1 rs2 label` | `110 0011` | `111` |

Considering the fields of the relevant instructions above, we can write an expression for `BrUn`:

$$
\begin{aligned}
\texttt{BrUn} &= (\text{B-Type}) \cdot (\text{Unsigned Compare}) \\
&= (\texttt{inst}[6] \cdot \texttt{inst}[5] \cdot \overline{\texttt{inst}[4]} \cdot \overline{\texttt{inst}[3]} \cdot \overline{\texttt{inst}[2]}) \cdot (\texttt{inst}[13])
\end{aligned}
$$

## Instruction Timing

### Learning Outcomes

* Practice interpreting waveforms in timing diagrams.
* Given an instruction, identify the critical path through the single-cycle datapath.
* Approximate instruction timing based on the five phases of instruction execution.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 20.3 - Single-Cycle CPU Control: Instruction Timing" <https://www.youtube.com/embed/eLT0FOLdtn8>

>

How should we time our single-cycle datapath? How should we set the clock frequency? In this section, we develop an approximation of instruction timing using the [five steps to a RISC-V instruction](/courses/cs61c/learn/lec03#introduction).

> The official notes here embed content from another section (#sec-five-steps); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/datapath/>

### Timing Diagram for `add`

First, let's consider the delays in our beloved `add` instruction. Review the `add` datapath in anim-datapath-add-full.

<!-- ::::{figure}
:label: anim-datapath-add-full
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-add-full.pptx
:width: 100%
:title: "Slides tracing through the `add` Datapath (Full)."
:::
The `add` datapath, updated from an [earlier section](/courses/cs61c/learn/lec20#learning-outcomes-2)'s simple `add`-only datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 Official Lecture Video (YouTube): "Slides tracing through the `add` Datapath (Full)." <https://docs.google.com/presentation/d/e/2PACX-1vTNTZZVVOA6hREQLorL6y7AEwzfidYgLpsBBc9YEAda0Dxih_yFBL3ykPOPSysa7w/pubembed?start=false&loop=false>

*The `add` datapath, updated from an [earlier section](/courses/cs61c/learn/lec20#learning-outcomes-2)'s simple `add`-only datapath. Use the menu bar to trace through the animation or access the [original Google slides](https://docs.google.com/presentation/d/10ORU8oWu4rSY7J6uSWl_6OxrJLVLt9EQ/edit?usp=sharing).*

fig-timing-add shows the waveforms for executing an `add x1 x2 x3` instruction at address `0x100`, followed by `add x6 x7 x9` at address `0x104`.

![Timing waveforms for two consecutive add instructions, showing PC, instruction, register read, ALU, and writeback stabilization within a clock period.](/learn/cs61c/assets/datapath-timing-add.webp)

*Timing diagram for `add`. Only relevant signal waveforms are shown.*

> **Note:** Explanation of fig-timing-add
>
> 1. **Instruction Fetch** (`IF`).
>
>     * On the rising edge of the clock, update the program counter register with its input signal. After some delay $t_{clk-to-q}$, the value of the program counter `0x100` appears at the output signal `pc`.
>
>     * Concurrently perform the following:[^concurrent]
>
>         * Increment PC to the next instruction with the simple adder. After some delay, the signal `pc + 4` is ready with `0x104` at the input to the PCSel mux.[^bundle-delay].
>
>         * Fetch an instruction from `IMEM`. After some delay, `inst[31:0]` is updated with the machine code for `add x1 x2 x3`.
>
> 1. **Instruction Decode** (`ID`). Concurrently perform the following:[^concurrent-2]
>     * Retrieve the values of the source registers `rs1` and `rs2` from RegFile. After some delay, the output signals `R[rs1]` and `R[rs2]` are ready with the values of registers `x2` and `x3`.
>     * Decode the instruction to determine the [control logic signals](#review-control-signals).
> 1. **Execute** (`EX`).
>     * Use the two muxes to select the appropriate input signals to the ALU. After some delay, these input signals carry the two source register values.[^mux-delay]
>     * After some more delay, the ALU's output signal `alu` is set to the sum of the two source registers `x2` and `x3`.
> 1. **Memory** (`MEM`). (We don't access memory, so do not incorporate memory delay in our analysis.)
> 1. **Write Back** (`WB`). Use the `WBSel` mux to select the `alu` output signal as the `wb` signal to the `wdata` input of the RegFile. After some delay, the signal is set to the sum of the two source registers.
>
>     Additionally, account for setup time needed to hold the `wb` signal stable before the rising clock edge.
>
> [^concurrent]: These processes take a comparable amount of time, though which is longer depends on the specific technology. In fig-timing-add, the adder happens to complete faster than the `IMEM` memory fetch.
>
> [^concurrent-2]: In fig-timing-add, the control logic decoding of the instruction happens to complete faster than the `RegFile` register read. We will assume this precedence in later analysis.
>
> [^bundle-delay]:  Note that the waveform represent bundles of wires with a hexadecimal value (contrast this with the clock's binary high-low signal). The PC output `pc` bundle of wires update at the same time, because [flip-flops](/courses/cs61c/learn/lec18#whats-inside-a-register-flip-flops) are wired in parallel. By contrast, the `pc+4` output does not stabilize simultaneously. Because the [adder](/courses/cs61c/learn/lec19#learning-outcomes-1) cascades single-bit adders in series, the least significant bits stabilize sooner than the more significant bits. In timing diagrams, we always show the transition to the correct value. For `pc+4`, this occurs after the propagation delay of the most significant bit.
>
> [^mux-delay]: There are two multiplexers controlled with ASel and BSel, respectively. Both propagation delays occur concurrently, so we only count for one mux's propagation delay.
>

### Critical path delay by instruction

Different instructions use different components of the datapath. We now update our definition of [critical path](/courses/cs61c/learn/lec18#computing-maximum-clock-frequency) to consider the path between clocked element inputs and outputs that _matter_ for the given instruction. For example, accessing DMEM does not matter for an `add`, whereas setting up the RegFile data to write back does not matter for `sw`.

| Delay | Description |
| :-- | :-- |
| $t_{\texttt{clk-to-q}}$ | clk-to-q delay to transfer register input value to the output. |
| $t_{\texttt{setup}}$ | Setup time to hold the register input stable before the rising clock edge. |
| $t_{\texttt{mux}}$ | Propagation delay through a mux; assume the same delay for all muxes. |
| $t_{\texttt{add}}$ | Propagation delay through the simple adder that increments PC to the next instruction. |
| $t_{\texttt{RegFile}}$ | Delay to read a register value from RegFile. |
| $t_{\texttt{IMEM}}$ | Delay to read the instruction from IMEM. |
| $t_{\texttt{DMEM}}$ | Delay to read a word from DMEM. |
| $t_{\texttt{ALU}}$ | Propagation delay through the ALU. |
| $t_{\texttt{Imm}}$ | Propagation delay through the immediate generator. |
| $t_{\texttt{BrComp}}$ | Propagation delay through the branch comparator. |

> **Tip:** Compute the delay along the critical path for each instruction.
>
> 1. `add`
> 1. `lw`
> 1. `beq`
>
> Options:
> * **A.** $t_{\texttt{clk-to-q}} + t_{\texttt{Add}} + t_{\texttt{IMEM}} + t_{\texttt{RegFile}} + t_{\texttt{BrComp}} + t_{\texttt{ALU}} + t_{\texttt{DMEM}} + t_{\texttt{mux}} + t_{\texttt{Setup}}$
> * **B.** $t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + t_{\texttt{RegFile}} + 2 \cdot t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{Setup}}$
> * **C.** $t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + \max\{t_{\texttt{RegFile}}, t_{\texttt{Imm}}\} + t_{\texttt{ALU}} + 2 \cdot t_{\texttt{mux}} + t_{\texttt{DMEM}} + t_{\texttt{Setup}}$
> * **D.** $t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + \max\{t_{\texttt{RegFile}}, t_{\texttt{Imm}}\} + t_{\texttt{ALU}} + 3 \cdot t_{\texttt{mux}} + t_{\texttt{Setup}}$
> * **E.** Something else
>

> **Note:** Show Answer for `add`
>
> **B**. There are two "loops" that we consider:[^concurrent-2]
>
> * The PC update loop, measured from the PC output to the PC input: $t_{\texttt{clk-to-q}} + t_{\texttt{Add}} + t_{\texttt{mux}} + t_{\texttt{setup}}$
> * The loop through the ALU, measured from the PC output to the RegFile input: $t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + t_{\texttt{Reg}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{mux}} + t_{\texttt{setup}}$
>
$$
\begin{aligned}
\text{Critical path delay}
  =& t_{\texttt{clk-to-q}} \\
    & + \max \{ t_{\texttt{Add}} + t_{\texttt{mux}}, t_{\texttt{IMEM}} + t_{\texttt{Reg}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{mux}} \} \\
    & + t_{\texttt{setup}} \\
  =& t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + t_{\texttt{Reg}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{mux}} + t_{\texttt{setup}} \\
  =&t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + t_{\texttt{RegFile}} + 2 \cdot t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{Setup}}
\end{aligned}
$$
>
> The critical path uses the longer loop through the ALU.

<!-- ::::{figure}
:label: anim-datapath-beq-full
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-beq-full.pptx
:width: 100%
:title: "Slides tracing through the `beq` Datapath (Full)."
:::
The `beq` datapath, updated from an [earlier section](/courses/cs61c/learn/lec21#learning-outcomes-1)'s simpler datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 Official lecture video (YouTube): “Slides tracing through the `beq` Datapath (Full).”<https://docs.google.com/presentation/d/e/2PACX-1vRFDNojlD-1rvzMR9dQTJ8JZ2CllIZwaS6yYCdE1CumfoKjRXqeOekErcrTywda-w/pubembed?start=false&loop=false>

*The `beq` datapath, updated from an [earlier section](/courses/cs61c/learn/lec21#learning-outcomes-1)'s simpler datapath. Use the menu bar to trace through the animation or access the [original Google slides](https://docs.google.com/presentation/d/1iI-seGm2A7lSpHoGKM81b67utfyINT1H/edit?usp=sharing).*

> **Note:** Show Answer for `beq`
>
> **E**. Something else.
>
> We leave this derivation to you. Note you may need to make new placeholder delays for control logic...!

<!-- ::::{figure}
:label: anim-datapath-lw-full
:::{iframe} https://view.officeapps.live.com/op/embed.aspx?src=https://github.com/61c-teach/course-notes/raw/refs/heads/main/content/datapath/pptx/datapath-lw-full.pptx
:width: 100%
:alt: "Full lw datapath trace slide including IMEM fetch, ALU address generation, DMEM read, and writeback mux path to RegFile."
:title: "Slides tracing through the `lw` Datapath (Full)."
:::
The `lw` datapath, updated from an [earlier section](/courses/cs61c/learn/lec21#learning-outcomes)'s simpler datapath. Use the menu bar to trace through the animation or download a copy of the PDF/PPTX file.
:::: -->

> 🎥 Official lecture video (YouTube): “Slides tracing through the `lw` Datapath (Full).”<https://docs.google.com/presentation/d/e/2PACX-1vQqpuC67HJ6YsCXhnQ5YA1zqtUPBy-KRSnwjJzHgYdry8wwPkA6fm5pvToseVpxhQ/pubembed?start=false&loop=false>

*The `lw` datapath, updated from an [earlier section](/courses/cs61c/learn/lec21#learning-outcomes)'s simpler datapath. Use the menu bar to trace through the animation or access the [original Google slides](https://docs.google.com/presentation/d/1QV6naVOhLr3PVoKszzY-ipUCigknXs3D/edit?usp=sharing).*

> **Note:** Show Answer for `lw`
>
> **C**. Load uses hardware in all five phases of the datapath. We still consider the two "loops" through the datapath[^concurrent-2]:
>
> * The PC update loop, still measured from the PC output to the PC input.
> * The much longer loop, measured from the PC output through the ALU _and_ DMEM, to the RegFile input. We now consider additional hardware for loads:
>   * **Instruction Decode**: The immediate generation block sets `imm` concurrently with the RegFile retrieving the source register value `R[rs1]`. We denote this delay as the larger of the two, $\max\{t_{\texttt{RegFile}}, t_{\texttt{Imm}}\}$.
>   * **Execute**: The ALU output computes the memory address, so we incur $t_{\texttt{ALU}}$.
>   * **Memory**: The DMEM read now matters, so we incur DMEM read time, $t_{\texttt{DMEM}}$.
>
$$
\begin{aligned}
\text{Critical path delay}
  =& t_{\texttt{clk-to-q}} \\
   & + \max \{ t_{\texttt{add}} + t_{\texttt{mux}}, \\
   & t_{\texttt{IMEM}} + t_{\texttt{Imm}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{DMEM}} + t_{\texttt{mux}}, \\
   & t_{\texttt{IMEM}} + t_{\texttt{RegFile}} + t_{\texttt{mux}} + t_{\texttt{ALU}} + t_{\texttt{DMEM}} + t_{\texttt{mux}} \} \\
   & + t_{\texttt{setup}} \\
  =& t_{\texttt{clk-to-q}} + t_{\texttt{IMEM}} + \max\{t_{\texttt{RegFile}}, t_{\texttt{Imm}}\} + t_{\texttt{ALU}} + 2 \cdot t_{\texttt{mux}} + t_{\texttt{DMEM}} + t_{\texttt{setup}}
\end{aligned}
$$

> **Note:** Load uses all [five steps](/courses/cs61c/learn/lec03#introduction)!
>
> While most all instructions use three or four of the five steps, loads are the only instructions that must both read from DMEM (Memory) _and_ Write Back to the RegFile.

### The single-cycle datapath clock is slow

To determine the **clock frequency** for the single-cycle datapath, we compute delays of each instruction's critical path, then set the clock period as the **worst-case** delay incurred over all instructions.

To put some numbers to our earlier analysis, we will _simplify_ our time estimates with tab-timing-steps, which assumes that the timing of each of the [five steps to a RISC-V instruction](/courses/cs61c/learn/lec03#introduction) are dominated by the major functional hardware units.

| Step | Operation time | Major hardware unit |
| :--- | :--- | :--- |
| Instruction Fetch (`IF`) | 200 ps | Read an instruction word from IMEM. |
| Instruction Decode (`ID`) | 100 ps | Read register values from the RegFile. |
| Execute (`EX`) | 200 ps | Perform arithmetic/logical operations in the ALU. |
| Memory Access (`MEM`) | 200 ps | Read or write data from DMEM. |
| Write Back (`WB`) | 100 ps | Write back to the RegFile. For single-cycle, we assume this is the delay of the WBSel mux and setup time. |

We can then produce the simplified timing diagram in fig-timing-phases for an instruction that uses all phases—like our `lw` instruction from earlier. 
We can additionally construct
tab-timing-instructions, which shows the time required for various instruction formats.

![Phase-based timing diagram labeling IF, ID, EX, MEM, and WB intervals used to approximate single-cycle instruction delay.](/learn/cs61c/assets/datapath-timing-phases.webp)

*Approximate timing diagram for the [five steps to a RISC-V instruction](/courses/cs61c/learn/lec03#introduction) in the single-cycle-datapath.*

| Instruction | IF (200ps) | ID (100ps) | EX (200ps) | MEM (200ps) | WB (100ps) | Total |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `add` | X | X | X | | X | 600ps |
| `beq` | X | X | X | | | 500ps |
| `jal` | X | X | X | | X | 600ps |
| `lw` | X | X | X | X | X | 800ps |
| `sw` | X | X | X | X | | 700ps |

While tab-timing-instructions above shows the shortest time to complete each instruction, we note that the single-cycle datapath, like all synchronous digital systems, shares a single clock.

> **Note:** The single-cycle datapath is timed to the slowest instruction
>
> Even though some instructions can be as fast as 500 ps, our single-cycle datapath design requires that the time for every instruction is **800 ps**, because we must set the clock period to allow for the slowest instruction: **loads**.
>
> In our single-cycle datapath, this means a **maximum clock frequency of 1.25 GHz**—despite each individual phase taking at most 200 ps.

We further note that each instruction's critical path often involves accessing major hardware units in _sequence_. In other words, for most of each clock period, much of our hardware is idle and not computing additional data!

We address these performance issues and more in our _pipelined_ datapath design up next. Stay tuned!

## Control and Status Registers

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 20.1 - Single-Cycle CPU Control: Control and Status Registers" <https://www.youtube.com/embed/WgV4h7NTp5U>

>

So far we have designed the datapath and control logic to support instructions in the RV32I base ISA to run any compiled C program. We are still missing a few components required for every computer.

### Control and Status Registers (CSRs)

**Control and status registers** (CSRs) are separate from the register file (`x0`-`x31`). CSRs are not in the base ISA, but they are pretty much mandatory for every implementation. Because the ISA is modular, CSRs are necessary for counters and timers, and communication with peripherals. In other words, CSRs monitor status and performance, such as counting the number of cycles executed and communicating with peripherals (like printers) or other units on the same chip (like floating-point co-processors).

The RISC-V ISA allows space for addressing up to 4096 CSRs. Communication is often done by placing a control word into the register for a peripheral to pick up; when done, the peripheral places its status (ready, waiting, or done) back in the register.  Sometimes this communication is just a single bit, drawing parallels to the postal service mailbox where raising a flag indicates mail is ready to be picked up. This is why single-bit pieces of information in processors are called flags, which we "set" and "clear."

Read more about CSRs in the [RISC-V Privileged ISA Specification, Volume II  Chapter 2](https://docs.riscv.org/reference/isa/priv/priv-csrs.html).

#### CSR Instruction Formats

CSR instructions are separate from the base ISA in their own standard extension module. The CSR instruction format are similar to [I-Type](/courses/cs61c/learn/lec13#learning-outcomes-2), except the upper 12-bit field is reserved for the CSR address `csr` (instead of immediate `imm`).

tab-csr-types shows the two instruction format types for CSR instructions:

<table style="border: 1px solid black; border-collapse: collapse; font-family: monospace; width: 100%;">
  <thead>
    <tr style="background-color: #f2f2f2;">
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>31</span><span>25</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>24</span><span>20</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>19</span><span>15</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>14</span><span>12</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>11</span><span>7</span></div></th>
      <th style="border: 1px solid black; padding: 5px;"><div style="display: flex; justify-content: space-between;"><span>6</span><span>0</span></div></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td colspan="2" style="border: 1px solid black; text-align: center;">csr</td>
      <td style="border: 1px solid black; text-align: center;">rs</td>
      <td style="border: 1px solid black; text-align: center;">funct3</td>
      <td style="border: 1px solid black; text-align: center;">rd</td>
      <td style="border: 1px solid black; text-align: center;">opcode</td>
    </tr>
    <tr>
      <td colspan="2" style="border: 1px solid black; text-align: center;">csr</td>
      <td style="border: 1px solid black; text-align: center;">uimm</td>
      <td style="border: 1px solid black; text-align: center;">funct3</td>
      <td style="border: 1px solid black; text-align: center;">rd</td>
      <td style="border: 1px solid black; text-align: center;">opcode</td>
    </tr>
  </tbody>
</table>

* **Register operand** `rs`: Use a source register.
* **Immediate operand**, `uimm`: Use a 5-bit immediate value that is always zero-extended to 32 bits. (No arithmetic is performed on status bits).

All CSR instructions have `opcode` field `1110011` (SYSTEM).

#### CSR Instructions

> **Note:** This section is from the RISC-V ISA
>
> Read more about CSR Instructions in the Zicsr extension in the [RISC-V Unprivileged Specification, Volume I Chapter 6](https://docs.riscv.org/reference/isa/unpriv/zicsr.html).

The instructions in tab-csr-instructions-reg generally work by swapping values between CSRs and general-purpose registers. 

| Instruction | `rd` is `x0` | `rs1` is `x0` | Reads CSR | Writes CSR |
| :--- | :--- | :--- | :--- | :--- |
| CSRRW | Yes | - | No | Yes |
| CSRRW | No | - | Yes | Yes |
| CSRRS/CSRRC | - | Yes | Yes | No |
| CSRRS/CSRRC | - | No | Yes | Yes |

* The **CSRRW (Atomic Read/Write CSR)** instruction copies the value of a specific CSR to a destination register (`rd`) while concurrently copying[^atomic] the value from the source register (`rs1`) into that CSR. 
* The **CSRRS (Atomic Read and Set Bits in CSR)** instruction reads the value of a CSR and writes it into destination `rd`, while concurrently setting[^atomic] bits in the CSR corresponding to high bits initially in `rs1` (if the CSR bit is writable).
* The **CSRRC (Atomic Read and Clear Bits in CSR)** instruction works like CSRRS, except now `rs` high bits will cause the corresponding bits in the CSR to be concurrently cleared[^atomic] (if the CSR bit is writable).
* In all instructions, if `rd` is `x0`, then the instruction shall not read the CSR and shall not cause any of the side effects that might occur on a CSR read.

[^atomic]: These pairs of concurrent operations are called **atomic**; we discuss this idea later.

The immediate operand instructions in tab-csr-instructions-imm work similarly to their register operand counterparts. These instructions update the CSR based on a 5-bit unsigned immediate `uimm` field that is zero-extended to 32 bits.

| Instruction | `rd` is `x0` | `uimm` is `0` | Reads CSR | Writes CSR |
| :--- | :--- | :--- | :--- | :--- |
| CSRRWI | Yes | - | No | Yes |
| CSRRWI | No | - | Yes | Yes |
| CSRRSI/CSRRCI | - | Yes | Yes | No |
| CSRRSI/CSRRCI | - | No | Yes | Yes |

There are pseudoinstructions that do not read the CSR, opting to set `rd=x0`:

* `csrw csr rs1` is `csrrw x0 csr rs1`. This pseudoinstruction just writes `rs1` to the specified CSR.
* `csrwi csr uimm` is `csrrwi x0 csr uimm`. This pseudoinstruction just writes `uimm` to the specified CSR.

#### Implementation

Implementing CSR and CSR instructions is not "magic"; like the RegFile, CSRs are just a block of registers. However, clocks and write enable signals are still essential to avoid accidentally "scribbling" over any CSRs.

### System Instructions

There are a few more instructions in the base set that share the same SYSTEM opcode `1110011` that you will inevitably encounter:

* `ecall` (I-Type) makes requests to supporting execution environment (OS), such as system calls (aka **syscalls**)
* `ebreak` – (I-Type) used (e.g. by debuggers) to transfer control to a debugging environment.
* `fence` – sequences memory (and I/O) accesses as viewed by other threads or co-processors.

> **Note:** Read the RV32I Base ISA
>
> * [Section 2.1.8: Environment Call and Breakpoints](https://docs.riscv.org/reference/isa/unpriv/rv32.html#ecall-ebreak): `ecall`, `ebreak`
> * [Section 2.1.7: Memory Ordering Instructions](https://docs.riscv.org/reference/isa/unpriv/rv32.html#fence): `fence`
>

## Summary

### And in Conclusion$\dots$

> **Note**: 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 19.7 - Single-Cycle CPU Datapath II: Summary" <https://www.youtube.com/embed/1WTP44UAtp4>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 20.5 - Single-Cycle CPU Control: Summary" <https://www.youtube.com/embed/qgGy_Ra9hr0>

>

Our **single-cycle datapath** is a synchronous digital system that has the capabilities of
executing RISC-V instructions in **one cycle each**. It is divided into multiple stages of execution, where each stage is responsible for a completing a certain task.

1. **IF** Instruction Fetch:
    * Send address to the instruction memory (IMEM), and read IMEM at that address.
    * Hardware units: PC register, +4 adder, PCSel mux, IMEM
1. **ID** Instruction Decode:
    * Generate control signals from the instruction bits, generate the immediate, and read registers from the RegFile.
    * Hardware units: RegFile, ImmGen
1. **EX** Execute:
    * Perform ALU operations, and do branch comparison.
    * Hardware units: ASel mux, BSel mux, branch comparator, ALU
1. **MEM** Memory
    * Read from or write to the data memory (DMEM).
    * Hardware units: DMEM
1. **WB** Writeback
    * Write back either PC + 4, the result of the ALU operation, or data from memory to the RegFile.
    * Hardware units: WBSel mux, RegFile

The **critical path** changes based on instruction. Not all instructions use all hardware units, and therefore not all instructions are active in all five phases of execution ("stages" is the terminology we use for pipelined processors).

The **controller** (e.g., control logic subcircuit) specifies how to execute instructions and it is implemented as ROM (read-only-memory) or as logic gates.

### Textbook Readings

P&H 4.1, 4.3, 4.4, 4.5

### Exercises

**Official practice (think for yourself first, then expand the solution to compare)**

1. **True/False**: If the logic delay of reading from IMEM is reduced, then any (non-empty) program using the single cycle datapath will speed up.

<details>
<summary>Solution (official)</summary>

**True** Since every instruction must read from IMEM during the instruction fetch stage, making the IMEM faster will speed up every single instruction.

</details>

**Official practice (think for yourself first, then expand the solution to compare)**

2. **True/False**: It is possible to feed both the immediate generator’s output and the value in rs2 to the ALU in a single instruction.

<details>
<summary>Official Solution</summary>

**False** You may only use either the immediate generator or the value in register rs2. Notice in our datapath, there is a mux with a signal (BSel) that decides whether we use the output of the immediate generator or the value in rs2.

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

3. **True/False**: The single cycle datapath uses the outputs of all hardware units for each instruction.

<details>
<summary>Solution (official)</summary>

**False** All units are active in each cycle, but their output may be ignored (gated) by control signals.

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

4. **True/False**: It is possible to execute the stages of the single cycle datapath in parallel to speed up execution of a single instruction.

<details>
<summary>Solution (official)</summary>

**False** Each stage depends on the value produced by the stage before it (e.g., instruction decode depends on the instruction fetched).

</details>

5. **True/False**: Stores and loads are the only instructions that require input/output from DMEM.

<details>
<summary>Solution (official)</summary>

**True** For all other instructions, we don’t need to read the data that is read out from DMEM, and thus don’t need to wait for the output of the MEM stage.

</details>