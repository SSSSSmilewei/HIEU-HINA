> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Performance Metrics

### Learning Outcomes

* Explain the difference between latency and throughput.
* Give examples of latency and throughput measures in computer architecture.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 21.1 - Pipelining I: Pipelining" <https://www.youtube.com/embed/dTmErM78vD4>

>

> **Note:** Review pipelined circuits
>
> We briefly mention throughput and latency when we discuss registers in pipelined circuits, covered in [this section](/courses/cs61c/learn/lec18#learning-outcomes-4) of the Synchronous Digital Systems unit. We recommend reviewing that section before continuing.
>

In our discussion of [instruction timing](/courses/cs61c/learn/lec22#learning-outcomes-1), we computed the fastest clock frequency possible for our single-cycle datapath. With [some assumptions](/courses/cs61c/learn/lec22#the-single-cycle-datapath-clock-is-slow), we determined that the shortest clock period 800 ps was determined by the critical path of load instructions. This resulted in a maximum clock frequency of 1.25 GHz, meaning the CPU could finish 1.25 billion instructions per second.

Consider one of the great ideas of this course: **Performance measurement and improvement**. Can we improve our processor's performance? It's not obvious what we mean by this question. There are many **performance measures** possible:

* Execution time of a single instruction
* Execution time of a single job
* Total number of instructions executed in a given unit of time
* Energy per instruction
* Cost over the lifetime of a chip

### Latency, Throughput, and Energy Efficiency

We consider three performance measures in this course:

* **Latency**: How long end-to-end a computer takes to complete something: an instruction, a program/task, a set of tasks, etc.
* **Throughput**: How efficiently a computer executes tasks, instructions, etc., once it gets going.
* **Energy Efficiency**: How much energy is consumed per task

Depending on the unit of analysis (in the computer architecture context, what we are trying to optimize), our units for these measures may vary. We discuss this tension with a transportation analogy.

### Transportation Analogy

Consider two vehicles: a sports car and a bus, with the features in tab-transportation-params.

| Category | Sports Car | Bus |
| :--- | :--- | :--- |
| Passenger Capacity | 2 people | 50 people |
| Travel Speed | 200 mph | 50 mph |
| Gas Mileage | 5 mpg | 2 mpg |

To compare which vehicle performs "better," we must determine a **benchmark task**, such as the following:

> Transport 100 passengers over 50 miles.[^round-trip]

[^round-trip]: Assume 50 miles round trip, or 50 miles one-way where the vehicle immediately warps back upon completion of each trip. Also assume passenger loading/unloading, gas refilling, traffic, etc., all incurs negligible delay.

Next, let's consider how the two vehicles fare on this task across several different performance measures in tab-transportation-measures:

| Measure | Sports Car | Bus |
| :--- | :--- | :--- |
| Time per trip | 15 mins | 60 mins |
| Time for 100 passengers | 750 mins (50 2-person trips) | 120 mins (2 50-person trips) |
| Passengers per hour | 8 passengers/hour | 50 passengers per hour |
| Gallons per passenger | 5 gallons | 0.5 gallons |

The sports car has to take many trips, even though each individual trip time is short. By contrast, the bus completes the overall task faster and with less energy because of its higher capacity. While the sports car has better **latency** per trip, the bus has much better throughput and energy efficiency per passenger.

Let us translate this analogy back to the computer world in tab-performance-compare.

| Transportation Analogy | Measure | In a Computer |
| :--- | :--- | :--- |
| Time per trip | **Latency** | Instruction latency |
| Time for 100 passengers | **Latency** | **Program execution time** (e.g. time to update display) |
| Passengers/hour | **Throughput** | **Total tasks per unit time** (e.g. # of server requests handled per hour) or **instruction throughput** (e.g., instructions/second) |
| Gallons per passenger | **Energy Efficiency** | **Energy per task** (e.g. how many movies you can watch per battery charge) |

### In This Course

In this unit, we use this discussion of latency and throughput to motivate our RISC-V five-stage pipeline, which increases instruction throughput from the single-cycle case. After describing the details of this architecture, we consider how to fix [pipeline hazards](/courses/cs61c/learn/lec24#learning-outcomes)—when instructions cannot execute properly.

We then discuss latency with the "iron law of processor performance," which identifies the high-level components that impact program execution time on a given processor, regardless of implementation.

While not the focus of our class, we must also mention real industry metrics like cost over lifetime. The sports car might be \$64,000 with a "life" expectancy of 8 years, whereas the bus may be \$400,000 with an expectancy of 12 years.

## Pipelining Laundry

### Learning Outcomes

* Use laundry as an analogy to understand pipelined architectures.
* Compare latency and throughput of sequential and pipelined architectures.
* Understand that pipelining improves performance by increasing instruction throughput, in contrast to decreasing the execution time of an individual instruction. Instruction throughput is the important metric because real programs execute billions of instructions.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 21.4 - Pipelining I: Introduction to Pipelining" <https://www.youtube.com/embed/y52uRSQGYms>

>

The concept of **pipelining** will increase our compute throughput. Before we jump into our RISC-V pipeline, let's first start with a real-life example of laundry. Anyone who has done a lot of laundry has intuitively used pipelining. The four steps of laundry are shown in fig-laundry-setup:

![Laundry-room setup diagram mapping washer, dryer, and folding tasks to pipeline-style stages where each stage takes a sequential 30 minutes.](/learn/cs61c/assets/pipeline-laundry-setup.webp)

*Laundry analogy.*

1. **Washer Stage** (30 minutes). Place one dirty load of clothes in the washer.
1. **Dryer Stage** (30 minutes). When the washer is finished, place the wet load in the dryer.
1. **"Folder" Stage** (30 minutes). When the dryer is finished, place the dry load on a table and fold.
1. **"Stasher" Stage** (30 minutes). When folding is finished, put clothes in drawers.

Suppose our laundry **benchmark task** involves four people in a laundromat, or shared laundry room[^laundry-assumptions], who all need to do their laundry on a Sunday evening. In fig-laundry-setup, each person is denoted by a laundry bag with their number (1 through 4).

[^laundry-assumptions]: The shared laundry room has a single washer, a single dryer, a single folding counter, and infinite but single set of drawers mysteriously located in the room itself.

### Sequential Laundry

Consider a **sequential** approach to using laundry, where only one person can use the room at a time,[^sequential-assumptions] as shown in fig-laundry-sequential.
Person 1 starts at 6pm and finishes all four steps at 8pm; then, Person 2 starts and finishes 8-10pm, followed by Person 3, and finally Person 4, who doesn't finish until 2am.

[^sequential-assumptions]: Imagine there is a single key for the shared laundry room. At the beginning of the washing stage, you instantaneously obtain the key, unlock the room and enter, and relock the room so no one else can enter. Then right at the end of the folding stage, you instantaneously unlock the room, exit and relock, and put back the key.

![Sequential laundry schedule where one person's load fully completes all stages (washer, dryer, folder, and stasher) before the next person starts.](/learn/cs61c/assets/pipeline-sequential-laundry.webp)

*Timeline for sequential laundry.*

This implementation takes **8 hours** for just **4 loads** of laundry. If we look closely at the four major resources, they are mostly wasted; after all, each person exclusively uses one of the washer, dryer, counter, and drawers as they are progressing through the four steps. The washer, for example, was only used for 30 minutes of the whole two hours.

We can certainly do better by trying to perform these steps concurrently, where each person performs a different step. This is the intuition behind **pipelining**.

### Pipelined Laundry

Now consider a **pipelined** approach to using laundry,[^pipelined-assumptions] where as soon as Person 1 is done with the washer and takes out their wet clothes to move to the dryer, Person 2 can put their own dirty clothes in the washer, and so on. In fig-laundry-parallel, Person 1 still starts at 6pm and finishes at 8pm, but now Person 4 can start much earlier at 7:30pm and finish by 9:30pm. Phew!

[^pipelined-assumptions]: Assume the door is unlocked now. The laundromat owner figured it out.

![Pipelined laundry schedule with overlapping washer, dryer, and folding work across different customers to optimize time. The next person can start the washer stage (stage 1) once the person ahead of them moves onto the dryer stage (stage 2).](/learn/cs61c/assets/pipeline-parallel-laundry.webp)

*Timeline for pipelined laundry.*

This implementation takes just **3.5 hours** for the same **4 loads** of laundry. At different 30-minute intervals, customers share the four resources because they are completing different steps of their laundry routine (fig-different-phases). At 7:30-8pm, all four resources are occupied by customers.

![Two synchronized views of pipelined laundry: on the left, a timeline showing the four customers each starting their washer stage as soon as the person ahead of them starts the dryer stage, and on the right, a focused progression of the laundry stages in order for a given 30 minute increment, showing how each stage in that 30 minutes is used by a different customer.](/learn/cs61c/assets/pipeline-customers-different-phases.webp)

*Two views of pipelined laundry: Over time (left) versus the snapshot of the laundry room during a given time interval (e.g., 7-7:30pm).*

### Laundry: Latency vs. Throughput

From P&H 4.6:

> The pipelining paradox is that the time from placing a single dirty sock in the washer until it is dried, folded, and put way is not shorter for pipelining; the reason pipelining is faster for many loads is that everything is working in parallel, so more loads are finished per hour. Pipelining improves \*throughput\* of our laundry system. Hence, pipelining would not decrease the time to complete one load of laundry, but when we have many loads of laundry to do, the improvement in throughput decreases the total time to complete the work.

tab-laundry-compare shows performance measures on our laundry benchmark task:

| Measure | Laundry Analogy | Sequential | Pipelined |
| :--- | :--- | :--- | :--- |
| Program execution time | Time to finish all 4 loads | 8 hours | 3.5 hours |
| Instruction latency | Time to finish a single load | 2 hours | 2 hours |
| Instruction throughput | Average\* number of loads per 30 mins | 0.25 | 1\*|

Note (\*): Throughput is approximate for our tiny 4-customer task. In this case, 4 loads complete in seven 30-minute intervals, or approximately 0.57 loads per 30-minute interval. If we had many customers, though, the pipeline is fully "filled," where exactly 1 customer will finish each 30 minutes. We report this steady-state in the tab-laundry-compare.

<!--
:::{figure} images/ipc-timeline.png
:label: fig-ipc-timeline
:width: 100%
:alt: "IPC-style timeline showing one completed customer per cycle after initial pipeline fill."

IPC Timeline diagram showing one customer per "cycle" in laundry analogy.
:::
-->

### RISC-V Processor: Sequential and Pipelined

Let us translate this laundry analogy back our RISC-V processor.

Consider how an instruction like `add t0 t1 t2` accesses the hardware in the **single-cycle processor**. Like when we computed [instruction timing](/courses/cs61c/learn/lec22#learning-outcomes-1), fig-single-cycle-processor-hl represents the five phases[^pedantic] with its [major hardware unit](/courses/cs61c/learn/lec22#the-single-cycle-datapath-clock-is-slow).

[^pedantic]: Steps? Phases? Stages? See this [note](/courses/cs61c/learn/lec03#introduction) from when we discussed the five steps to a RISC-V instruction.

![Single-cycle processor phase icons for one add instruction with read and write shading by hardware resource. The phases include IF with IMEM block, ID with Reg block, EX with ALU, MEM with DMEM block, and WB with Reg block.](/learn/cs61c/assets/pipeline-single-cycle-processor-hl.webp)

*High-level diagram of single-cycle processor executing the instruction `add t0 t1 t2`. We adopt a graphic representation of each of the [five phases](/courses/cs61c/learn/lec03#introduction), where each symbol represents the major hardware resource accessed in that phase. The shading illustrates if the unit is read (i.e., the right half is shaded for IMEM in `IF` and RegFile in `ID`) or the unit is written (i.e., the left half is shaded for RegFile in `WB`). For R-Type instructions, MEM is transparent because `add` does not access the data memory.*

Suppose we use the single-cycle processor to execute three instructions, in sequence.

```bash
add t0 t1 t2
or  t3 t4 t5
lw  t6 8(t7)
```

In our **single-cycle CPU**, _only one instruction can access any resources in one clock cycle, in sequence_. As in fig-sequential-processor, executing these three instructions will take $3 \cdot t_{cycle}$ time, where $t_{instruction} = t_{cycle}$.

![Single-cycle processor timeline for three instructions, each instruction occupying an entire cycle and waiting to begin until the previous instruction has completed all stages.](/learn/cs61c/assets/pipeline-sequential-processor.webp)

*Single-cycle processor usage for three instructions. The instruction time $t_{instruction}$ is equal to the length of one clock cycle, $t_{cycle}$.*

In a **pipelined** processor, on the other hand, multiple instructions access different resources in a single cycle. Following our laundry analogy, we would like to design a pipelined processor that can produce the following timeline in fig-pipelined-processor.

![Five-stage pipelined processor timeline for three instructions overlapped across IF through WB stages.](/learn/cs61c/assets/pipeline-pipelined-processor.webp)

*Pipelined RISC-V processor usage for three instructions. In the first cycle, `add` is in the `IF` stage. In the second cycle, `or` is in the `IF` stage, while `add` has moved onto the `ID` stage. In the third cycle, `lw` is in the `IF` stage, while `or` and `add` have moved onto the `ID` and `EX` stages, respectively. Each instruction now takes **five cycles** to execute, but the clock cycle can be timed to the duration of the longest stage.*

If we examine our `add t0 t1 t2` instruction and how it accesses the _pipelined_ processor, we observe something like fig-pipelined-processor-hl.

![High-level pipelined processor resource-use diagram for add showing stage-by-stage hardware activity.](/learn/cs61c/assets/pipeline-pipelined-processor-hl.webp)

*High-level diagram of pipelined processor executing the instruction `add t0 t1 t2`. Shading is described in the caption of fig-single-cycle-processor-hl.*

Notes:

* We have [pipeline registers](/courses/cs61c/learn/lec18#learning-outcomes-4) separating each stage, meaning that **each pipeline stage takes one clock cycle**. We discuss this design in more detail in the [next section](#learning-outcomes-2).
* The `add` instruction now takes **five cycles** to execute, so $t_{instruction} = 5 \cdot t_{cycle}$.
* The three instructions together now take $7 \cdot t_{cycle}$ time to execute.
* Each cycle is _much_ shorter, so the overall program execution time is shorter than the single-cycle processor.

> **Tip:** The pipelined processor clock
>
> In the pipelined processor, there **is still one clock**, which is used for all stages. The clock period is limited by the duration of the _slowest_ stage.

All stages in the pipelined processor take the _same_ length. Let us assume the same phase durations from the single-cycle processor as tab-timing-steps from our [instruction timing](/courses/cs61c/learn/lec22#learning-outcomes-1). In the pipeline, even though the hardware in the `ID` and `WB` stages may compute values faster, a singular clock means they will take as long as the other stages.

| Step | Operation time | Single-cycle phase duration | Pipelined stage duration |
| :-- | :-- | :-- | :-- |
| Instruction Fetch (`IF`) | 200 ps | 200 ps | 200 ps |
| Instruction Decode (`ID`) | 100 ps | 100 ps | 200 ps |
| Execute (`EX`) | 200ps | 200 ps | 200 ps |
| Memory Access (`MEM`) | 200ps | 200 ps | 200 ps |
| Write Back (`WB`) | 100ps | 100 ps | 200 ps |

Let's compare this performance in tab-processor-compare.

| Comparison | Sequential | Pipelined |
| :--- | :--- | :--- |
| High-level diagram | INSERT | INSERT |
| Step timing | (see tab-timing-steps-compare) <br/> 200 ps (`IF`, `EX`, `MEM`); 100 ps (`ID`, `WB`) | 200 ps (all stages same length) |
| Clock period, $t_{cycle}$ | 200 + 100 + 200 + 200 + 100 = 800 ps | 200 ps |
| Instruction latency<br/>$t_{instruction}$ | $t_{cycle}$ = 800 ps | $5 \cdot t_{cycle}$ = 1000 ps |
| Clock frequency | 1/800 ps = 1.25 GHz | 1/200 ps = 5 GHz |

#### Pipeline speedup

Based on tab-processor-compare, our **throughput gain**, or pipelining speedup, is close to the ratio of times between instructions. One approach is to time the single-cycle and pipelined processors against a benchmark program like 1 million `lw` instructions[^no-hazards]:

[^no-hazards]: We assume no [load data hazards](/courses/cs61c/learn/lec24#load-data-hazards) in this program.

* The single-cycle processor takes $10^{6} \cdot t_{cycle}$ = 800,000,000 ps.
* The pipelined processor takes $10^{6} \cdot t_{cycle} + 4 \cdot t_{cycle}$ = 200,000,800 ps, where there are four cycles to accommodate the "startup" time of the pipeline (where not all stages of pipeline are used).

If we take the ratio of total execution times:

$$ \dfrac{800,000,000 \text{ps}}{200,000,800 \text{ps}} \approx \dfrac{800 \text{ps}}{200 \text{ps}} = 4$$

> **Note:** Why not a 5x speedup?
>
> Stages are imperfectly balanced, and there is some additional overhead to pipelining, which we will see in the [next chapter](/courses/cs61c/learn/lec24#learning-outcomes)).
>

> **Tip:** Instruction-level parallelism
>
> Pipelining is a means of **executing instructions in parallel** using the same processor hardware.
>
> From P&H 4.6:
> > Pipelining improves performance by \*increasing instruction throughput, in contrast to decreasing the execution time of an individual instruction\*. but instruction throughput is the important metric because real programs execute billions of instructions.
>

#### Waterfall diagrams

Instead of repeatedly drawing the same tiny diagram as in fig-pipelined-processor, we will use tab-pipelined-waterfall to illustrate instruction execution in pipelined processors. This **waterfall diagram** should be read left-to-right: the leftmost column is the RISC-V instruction; all other columns are indexed by their time step (clock cycle, starting from 1). For each row, an entry in a time step column indicates the stage that the instruction is currently executing, or blank otherwise. For simplicity, we write `MEM` as M.

## The RISC-V 5-Stage Pipeline

### Learning Outcomes

* Explain how pipeline registers pass data in-between stages of the 5-stage pipeline.
* Contrast the ways that the five-steps of a RISC-V instruction are implemented in a 5-stage pipelined processor and a single-cycle processor.
* Discuss approaches to pipelining control.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 22.3 - Pipelining II: Pipelining Datapath" <https://www.youtube.com/embed/n5czmvbyX1w>

>

> **Note:** Review pipelined circuits
>
> We strongly recommend first reading about **registers in pipelined circuits**, covered in [this section](/courses/cs61c/learn/lec18#learning-outcomes-4) of the Synchronous Digital Systems unit.
>

In this section, we transform the single-cycle processor into our RISC-V **five-stage pipelined processor**. 
A pipelined processor "separates" the [five steps to a RISC-V instruction](/courses/cs61c/learn/lec03#introduction) into **stages**, where instructions execute in stages, and stages of different instructions execute in **parallel** during the same clock cycle.

### Pipelined Datapath

Toggle between the visualizations below to visualize the five-stage pipelined datapath. At each rising clock edge, **pipeline registers** carry data and control signals to the next stage. We discuss control [below](#pipelined-control).

**[5-Stage Pipelined Datapath]**

![Five-stage pipeline datapath with IF, ID, EX, MEM, and WB separated by pipeline registers.](/learn/cs61c/assets/pipeline-five-stage-pipeline.webp)

*Five-stage RISC-V datapath diagram. Pipeline registers are inserted between stages to hold signals until the next clock cycle.*

**[Single-Cycle Datapath]**

![Single-cycle datapath partitioned into the five logical instruction-execution steps for comparison.](/learn/cs61c/assets/pipeline-five-stage-single-cycle.webp)

*Single-cycle RISC-V datapath, separated into the [five steps](/courses/cs61c/learn/lec03#introduction).*

> **Note:** Pipeline registers
>
> Each stage needs to process data from a different instruction. To do so, the five-stage pipeline inserts **pipeline registers** between each stage.
>
> **Pipeline registers** are registers inserted between stages that retain the results of individual instructions computed in one stage to be used in the next stage. These registers allow for portions of a single processor to be shared by multiple instructions.
>

Just like [the single-cycle datapath](/courses/cs61c/learn/lec03#learning-outcomes), in the five-stage pipeline, data and control signals still generally move left to right. There are also still two loops. We extend our original quote from P&H 4.7:

> Instructions and data move generally from left to right through the five stages as they complete execution. Returning to our laundry analogy, clothes get cleaner, drier, and more organized as they move through the line, and they never move backward.
>
> There are, however, two exceptions to this left-to-right flow of instructions:
>
> * The write-back stage, which places the results back into the register file in the middle of the datapath
> * The selection of the next value of the PC, choosing between the incremental PC and the branch address from the MEM stage
>
> Data flowing from right to left do not affect the current instruction; these reverse data movements influence only later instructions in the pipeline. Note that the first right-to-left flow of data can lead to data hazards and the second leads to control hazards.[^hazards]

[^hazards]: We discuss [hazards](/courses/cs61c/learn/lec24#learning-outcomes) in a later section of this chapter.

We define pipeline registers by the two stages they are inserted between, e.g., `IF/ID` pipeline registers refer to the registers between the `IF` and `ID` stages. From P&H 4.7:

> Returning to our laundry analogy, we might have a basket between each pair of stages to hold the clothes for the next step.

### Five Stages of the RISC-V Pipelined Processor

We now revisit the [five steps to a RISC-V instruction](/courses/cs61c/learn/lec03#introduction) in the context of our new five-stage pipelined datapath in fig-five-stage-pipeline. Here are the five steps.

> The official notes here embed content from another section (#sec-five-steps); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/pipeline/>

And here are the stages of the five-stage RISC-V pipelined processor, one step per stage.

> **Note:** Five _stages_ of a RISC-V instruction
>
> 1. **Instruction Fetch (`IF`)**: Fetch the current instruction from IMEM and compute `PC + 4`.
>
>     An instruction concurrently executing in a later stage (`MEM`) sets the control signal `PCSel` to determine the next instruction to execute.
> 1. **Instruction Decode (`ID`)**: Decode the operation from the bits of the instruction, read registers from the RegFile, and generate a 32-bit immediate.
>
>     The `IF/ID` pipeline registers provide the instruction bits.
> 1. **Execute (`EX`)**: Use the ALU to either perform register-register arithmetic (R-Type), register-immediate arithmetic (I-Type, S-Type), PC-immediate arithmetic (loads, B-Type, `jal`, `auipc`), or get the immediate (`lui`).
>
>     The `ID/EX` pipeline registers provide the operands for the ALU, as well as the instruction bits that determine the ALU operation.
>
>     Additionally, use the Branch Comparator to compare the source register values, and pass the results into the control unit.
> 1. **Memory Access (`MEM`)**: Load data from (or store data to) DMEM.
>
>     The `EX/MEM` pipeline registers provide the memory address and the data to write.
>
>     Additionally, the results of the Branch Comparator are known at this time. Use the control unit to determine the `PCSel` control signal. In a [later section](/courses/cs61c/learn/lec25#learning-outcomes), we discuss how this design may lead to **control hazards**, or potential out-of-order execution of instructions.
> 1. **Write Back (`WB`)**: Write back to the RegFile.
>
>     The `MEM/WB` pipeline registers provide the data to write, as well as the instruction bits that determine what to write (for the `WBSel` mux).
>
>     Recall that in our discussion of [instruction timing](/courses/cs61c/learn/lec22#learning-outcomes-1) the `WB` phase of the single-cycle datapath simply included a MUX and register setup time, because it was assumed that the RegFile element performed rising-edge triggered writes. In a [later section](/courses/cs61c/learn/lec24#learning-outcomes-2), we discuss a modified RegFile element that can perform writes on the _falling edge_ of the clock.

### Pipeline Registers in the 5-Stage Datapath

Below, we explain fig-five-stage-pipeline-registers from the perspective of what is fed _into_ each set of pipeline registers. For example, when discussing `IF/ID` registers, we describe the instruction currently executing in the `IF` stage.

> 🎥 Official Lecture Video (YouTube): "Animation that steps through the pipeline registers in the five stage datapath, including what is fed into each, as discussed in this section. Access [original Google Slides](https://docs.google.com/presentation/d/1U2q6p5iPYqNPFLD4cDYgE2T4o7FA0dfSVsiAt0qBCsA/edit?usp=sharing)" <https://docs.google.com/presentation/d/e/2PACX-1vSMgaBei-28IrooFMzb-ygC5ZURZV2WCwkfozWm8e6q74JxnLWYUySPoWurEwVVUgAL7rDPgbnxmULt/pubembed?start=false&loop=false>

*Animation that steps through the enumerated text in this section. Access [original Google Slides](https://docs.google.com/presentation/d/1U2q6p5iPYqNPFLD4cDYgE2T4o7FA0dfSVsiAt0qBCsA/edit?usp=sharing). A more complete picture is in fig-five-stage-summary.*

> **Note:** `IF/ID`: Show Explanation
>
> An instruction that is currently in the `IF` stage passes the following into `IF/ID` pipeline registers:
>
> * `PC`: The PC (i.e., address of this instruction) is saved in case it is needed in a later clock cycle, e.g., in the `EX` stage, where conditional branch/unconditional jump instructions use the ALU to compute PC-relative addresses.
> * `inst`: The instruction data, which is read from IMEM during this stage, is saved for immediate use in the instruction's next stage, `ID`, e.g., to determine source registers. Recall that in the `IF` stage, the computer cannot know which type of instruction is potentially being fetched, so it must prepare for any instruction, passing potentially needed information down the pipeline (P&H 4.7).

> **Note:** `ID/EX`: Show Explanation
>
> An instruction that is currently in the `ID` stage passes the following into `ID/EX` pipeline registers:
>
> * `PC`: Unchanged but may still be needed by this instruction in a later stage (see `IF/ID` discussion). We pass this data directly between the `IF/ID` and `ID/EX` pipeline registers.
> * `RegReadData1`: The `rdata1` output signal from RegFile read during this instruction's `ID` stage.
> * `RegReadData2`: The `rdata2` output signal from RegFile, read during this instruction's `ID` stage.
> * `imm`: The output of the immediate generator, produced in this instruction's `ID` stage.
> * `inst`: Again, we pass the instruction along with its data onto the instruction's next stage, `EX`.
>

> **Note:** `EX/MEM`: Show Explanation
>
> An instruction that is currently in the `EX` stage passes the following into `EX/MEM` pipeline registers:
>
> * `PC`: Unchanged as part of this instruction's `EX` stage but may be needed in later cycles of this instruction, e.g., with `auipc`.
> * `ALUOut`: The ALU result, computed during this stage.
> * `RegRead2`: The data in register `rs2`; if this instruction is a store (S-Type), it will need this data in its `MEM` stage.
> * `inst`: Again, we pass the instruction along with its data onto the instruction's next stage, `MEM`.

> **Note:** `MEM/WB`: Show Explanation
>
> An instruction that is currently in the `MEM` stage passes the following into `MEM/WB` registers.
>
> * `ALU`: Unchanged in this instruction's `MEM` stage, but needed as one of the options to write back to the RegFile in this instruction's next stage, `WB`.
> * `PC+4`: To avoid sending both `PC` and `PC + 4` down the pipeline, we add an additional subcircuit to recalculate `PC + 4` as one of the write-back options in this instruction's next stage, `WB`.
> * `Mem`: The result of reading DMEM, read in this stage.
> * `inst`: We are repeating ourselves here. :-)

### Pipelined Control

Since pipelining the datapath leaves the meaning of the control lines unchanged, we can use the same control values but now group together the control signals by pipeline stage, as in tab-controller-signals-pipeline and fig-five-stage-control.

| Name | Stage |
| :-- | :-- |
| `ImmSel` | `ID` |
| `BrUn` | `EX` |
| `ASel` | `EX` |
| `BSel` | `EX` |
| `ALUSel` | `EX` |
| `MemRW` | `MEM` |
| `PCSel` | `MEM` |
| `WBSel` | `WB` |
| `RegWEn` | `WB` |

We note there is nothing special to control in the `IF` stage, because the control signals to read instruction memory and to write the PC are always implicitly asserted.

> **Tip:** Quick Check
>
> Suppose we execute a B-Type instruction on a five-stage pipelined datapath. In which stage of this instruction will we know whether the conditional branch is taken?
>

> **Note:** Show Answer
>
> The question is worded colloquially by intention: What does it mean for the CPU to "know whether the conditional branch is taken"?
>
> This generally falls under the purview of *control*--not data. Using this definition, let's suppose we define "taken/not taken" to be when we know which value to write to the PC, i.e., the value of `PCSel`. As shown in fig-five-stage-control, the `PCSel` signal is determined in **the `MEM` stage.**
>
> The control computes the result of `PCSel` in the `MEM` stage—but the output of the Branch Comparator is available in the `EX` stage.
>  So the *data* is ready one stage earlier than the corresponding *control* signal! See CS 152 for an alternate design that leverages this finding.
>

![Five-stage pipeline diagram annotated with control signals carried and used at later stages.](/learn/cs61c/assets/pipeline-five-stage-with-control.webp)

*Five-stage RISC-V processor diagram with control.*

#### Implementing Pipelined Control

Implementing control means setting these control lines to the correct values in each stage for each instruction.

fig-five-stage-control above shows a **one** approach. Each stage now has a separate control unit that determines the control signals based on the instruction currently executing in that stage. This is illustrated by the inputs to the different control signal groups: `inst (ID)`, `inst (EX)`, `inst (M)`, and `inst (WB)`.

> **Note:** Click to show a second approach.
>
> Another approach computes as many control signals as possible during instruction decode (`ID`) because all control signals but `PCSel` can be derived from the instruction. As shown in fig-pipelined-control, this extends the pipeline registers to include control information to pipeline control "words" between stages. This approach reuses much of the control circuitry from our single-cycle processor, but it breaks from the grouping in tab-controller-signals-pipeline.
>

![Added pipeline register fields for control bits flowing alongside datapath values between stages.](/learn/cs61c/assets/pipeline-pipelined-control.webp)

*Diagram of additional pipelined register for control.*

>

### Summary

The full five-stage pipeline processor is shown in fig-five-stage-summary; this is also on the course reference card.

![Combined summary diagram of five-stage datapath and associated pipelined control paths.](/learn/cs61c/assets/pipeline-five-stage-summary.webp)

*Five-stage RISC-V processor diagram: datapath and control.*

The 5-stage pipeline we have studied is commonplace in many devices: cars, appliances, etc.

## Iron Law of Processor Performance

### Learning Outcomes

* Explain the equation components of the "iron law" of processor performance.
* Apply the "iron law" of processor performance to compare processor architectures on program benchmarks.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 21.2 - Pipelining I: Processor Performance Iron Law" <https://www.youtube.com/embed/4vLGgSuP27E>

>

One of the primary metric to measure processor performance is the time it takes to execute a program, also known as **program execution time**. However, there are generally many parameters that affect this performance metric.

To disentangle these parameters, we break them down into what we will call the **"iron law" of processor performance**. Equation eq-iron-law shows this classic CPU performance equation:

$$
\frac{\text{time}}{\text{program}} = \frac{\text{instructions}}{\text{program}} \cdot \frac{\text{cycles}}{\text{instructions}} \cdot \frac{\text{time}}{\text{cycles}}
$$

This equation uses fractions to expand the **program execution time** ($\text{time}/\text{program}$ measured in s, ms, ns, etc.) into the product of three components that involve instruction count, cycles per instruction, and clock period. From P&H 1.6:

> This formula is particularly useful because they separate [three] key factors that affect performance. We can use these formulas to compare two different implementations or to evaluate a design alternative if we know its impact on these three parameters.

#### Instructions per program

$$\frac{\text{instructions}}{\text{program}}$$

The first component of Equation eq-iron-law is the count of instructions in the **program benchmark**. The program benchmark is determined by the following:

* The task specification. For example, performing image compression is very different from trying to play a game of Go.
* The algorithm and its runtime, e.g., O(N{sup}`2`) or O(N)[^big-o].
* The programming language. Higher-level languages provide a compact description of a task but may "blow up" into very many assembly instructions; it might be more efficient to code in assembly, but we have seen that coding in assembly is tedious.
* The compiler, tightly coupled with the programming language. Some compilers (or compiler options) generate assembly code with a minimal set of instructions, or assembly code with a minimal set of potential control or data hazards.
* The instruction set architecture (ISA). Most RISC architectures require more assembly-level instructions than CISC-type processors, though this cannot be a "fixed" expectation in isolation.

[^big-o]: For Big-O notation, see CS 61B or an equivalent Data Structures and Algorithms course.

#### Cycles per Instruction (CPI)

$$\frac{\text{cycles}}{\text{instructions}}$$

The second component in Equation eq-iron-law is **cycles per instruction**, or CPI. From P&H 1.6:

> Since different instructions may take different amounts of time depending on what they do, CPI is an average of all the instructions executed in the program.

Examples:

* RISC-V [single-cycle processor](/courses/cs61c/learn/lec03#learning-outcomes): CPI = 1.
* RISC-V [five-stage pipelined processor](#learning-outcomes-2) discussed in this chapter: CPI $\approx$ 1. CPI is often slightly greater than 1 because of stalls due to [pipeline hazards](/courses/cs61c/learn/lec24#learning-outcomes).
* **Complex instructions**: CPI >> 1, if used in a program benchmark. For example, take an ISA that specifies the C `strcpy` function as an assembly-level `strcpy`. The assembly-level `strcpy` will necessarily incur more cycles than, say, an assembly-level `add`.
* [Superscalar processors](#learning-outcomes-4): CPI < 1.

To measure CPI, run a processor on a program benchmark. On the same program benchmark, processors will have different CPI because of differences in the ISA and the processor implementation. Nevertheless, CPI provides one way of comparing **two different implementations of the same ISA**, since the program benchmark (and number of instructions in the program) will be the same.

#### Clock period

$$ \frac{\text{time}}{\text{cycles}}$$

The clock period is the time it takes for a single clock cycle and is the inverse of the clock frequency and is measured in seconds (or ms, ns, etc.). The clock period is determined by the following:[^ee-105]

* Processor implementation, e.g., the [critical path](/courses/cs61c/learn/lec18#computing-maximum-clock-frequency) through combinational logic.
* The delay through logic gates, determined by the technology (e.g., 5nm vs. 14nm vs. 28nm)
* The power budget. For example, desktop processors run at clock frequencies like 4GHz but burn much more energy than phones, who run at frequencies closer to 2-2.5 GHz. Power is also determined by supply voltage. Lower voltage reduces transistor speed but improves energy efficiency. For more information, read the [optional section](https://notes.cs61c.org/content/pipeline/energy#sec-energy-efficiency) on energy efficiency.

[^ee-105]: For more information, take upper-division courses like EE 105.

### Using the Iron Law

From P&H 1.6:

> Always bear in mind that the only complete and reliable measure of computer performance is time. For example, changing the instruction set to lower the instruction count may lead to an organization with a slower clock cycle time or higher CPI that offsets the improvement in instruction count. Similarly, because CPI depends on the type of instructions executed, the code that executes the fewest number of instructions may not be the fastest.

For example, imagine trying to reduce the variance in the instructions per program component. This is harder than it seems and will depend on what you want to compare:

* Compare a processor's performance on **two different tasks**, like image compression vs. Go. Keep the programming language and compiler the same. The ISA will necessarily be the same if you are using one processor.
* Compare **two implementations** of an ISA, keep the assembly instruction program the same (this fixes the task, the algorithm, the programming language, and the compiler).
* To compare two ISAs, keep the high-level language implementation of the task the same. Try to find a compiler with similar optimizations for both ISAs.

#### Instruction Throughput

**Instruction throughput** can be measured as instructions completed per unit of time and is the product of the inverse of the last two components. Equivalently, it is the inverse of CPI multiplied by the clock frequency $f$.

$$
\begin{aligned}
\text{throughput} &= \frac{\text{instructions}}{\text{time}} \\
&= \frac{\text{instructions}}{\text{cycles}} \cdot \frac{\text{cycles}}{\text{time}} \\
&= \frac{f}{\text{CPI}}
\end{aligned}
$$

We note that instruction throughput is embedded into the Iron Law as the product of the inverse of the last two components of Equation eq-iron-law:

$$
\begin{aligned}
\frac{\text{time}}{\text{program}} &= \frac{\text{instructions}}{\text{program}} \cdot \frac{\text{cycles}}{\text{instructions}} \cdot \frac{\text{time}}{\text{cycles}} \\
&= \frac{\text{instructions}}{\text{program}} \cdot \frac{1}{\text{throughput}} \\
\end{aligned}
$$

$$
\begin{aligned}
\frac{1}{\text{throughput}} &= \frac{\text{cycles}}{\text{instructions}} \cdot \frac{\text{time}}{\text{cycles}}
\end{aligned}
$$

**Official practice (think it through yourself first, then expand the solution to check)**
Suppose we have two processors, A and B, and we evaluate performance on a task like image compression. Which processor will execute this program faster?

|  | Processor A | Processor B |
| :--- | :--- | :--- |
| # Instructions | 1 million | 1.5 million |
| Average CPI | 2.5 | 1 |
| Clock rate | 2.5 GHz | 2 GHz |

<details>
<summary>Official Solution</summary>


Despite executing more instructions and having a slower clock rate, **Processor B is faster for this task**! Processor B's significantly better CPI helps it overcome other disadvantages.


| Measure | Processor A | Processor B |
| :--- | :--- | :--- |
| # Instructions | 1 million | 1.5 million |
| Average CPI | 2.5 | 1 |
| Clock rate, `f` | 2.5 GHz | 2 GHz |
| **Program execution time** | 1 ms | 0.75 ms |
| **Instruction throughput (per ns)** | 1 inst/ns | 2 inst/ns |

Program execution time for Processor A:

$$10^6 \times 2.5 \times 1/(2.5 \times 10^9) = 1 \times 10^{-3} = 1 \text{ms}$$

Program execution time for Processor B:
$$(1.5 \times 10^6 )\times 1 \times 1/(2 \times 10^9) = 1.5/2 \times 10^{-3} = 0.75 \text{ms}$$


</details>

**Official practice (think it through yourself first, then expand the solution to check)**

A related metric to CPI is IPC, or instructions per cycle. Which of the following statements are true? Select all that apply.

1. IPC is the average number of instructions that will complete with one additional clock cycle.
1. CPI is the average number of cycles needed to complete one additional instruction.
1. CPI is the average number of clock cycles needed to execute each instruction.

<details>
<summary>Official Solution</summary>


1. True
1. True
1. **False**. If multiple instructions are executing, this definition of CPI would "double-count" time. This definition describes **instruction latency**.

</details>

## Superscalar

### Learning Outcomes

* Understand that a superscalar processor has CPI < 1.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 23.3 - Pipelining III: Superscalar" <https://www.youtube.com/embed/M95RT-gqah8>

>

We can try multiple strategies to further increase performance:

1. **Increase clock rate.** Limited by technology and power dissipation.
2. **Increase pipeline depth.** "Overlap" instruction execution through deeper pipeline, e.g., 10 or 15 stages. Less work per stage means shorter clock cycle/lower power. But there is **more potential** for all three types of hazards. And more stalling means that our average CPI will be greater than 1.
3. Design a **superscalar processor**. Desktops, laptops, cell phones, etc. often have a few of these, combined with simpler 5-stage pipeline processors.

At a high-level, superscalar processors are **multiple-issue**, meaning they start multiple instructions per clock cycle. In a superscalar processor, multiple execution units execute instructions in parallel, where each execution unit has its own pipeline.

![Superscalar timeline showing multiple instructions beginning execution in the same clock cycle using parallel issue slots.](/learn/cs61c/assets/pipeline-superscalar-processors.webp)

*Superscalar processors start multiple instructions per clock cycle.*

The processor hardware must also have some sort of dynamic "out-of-order" execution, where it reorders instructions dynamically to reduce impact of hazards.

We note that superscalar processors, where multiple instructions are executed on multiple pipelines in a single processor, should be contrasted with multicore processors, which have separate threads per core.

Superscalar processors start multiple instructions per clock cycle.In our [Iron Law of Processor Performance](#learning-outcomes-3), superscalar processors have average CPI < 1 because IPC > 1 (multiple instructions completed per clock cycle).

<!-- reprint of iron-law -->




<!-- ```{math} :label: superscalar-law
\frac{\text{time}}{\text{program}} = \frac{\text{instructions}}{\text{program}} * \frac{\text{cycles}}{\text{instructions}} * \frac{\text{time}}{\text{cycles}}

``` -->

![ARM Cortex-A53 benchmark plot with CPI on the y-axis and a highlighted horizontal reference line at CPI equals one.](/learn/cs61c/assets/pipeline-arm-a53-benchmark.webp)

*ARM A53 Benchmark (horizontal yellow line where $\text{CPI}=1$).*

## Energy Efficiency

### Learning Outcomes

* Develop a working framework for measuring energy efficiency.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 21.3 - Pipelining I: Energy Efficiency" <https://www.youtube.com/embed/N9pySCtYFHI>

>

Energy efficiency is vital for both mobile devices and warehouse-scale computers in data centers.
In a data center, the cost of energy can overshadow the hardware cost after just a year or two.

It is also important to note that power is generally _not_ a good measure of efficiency. Power is merely the rate of exchange, whereas energy is what is actually stored in the battery and what the utility company charges us for.

$$
\frac{\text{energy}}{\text{program}} = \frac{\text{instructions}}{\text{program}} * \frac{\text{energy}}{\text{instructions}}
$$

$$
\text{power} = \frac{\text{energy (J)}}{\text{second}} = \frac{\text{energy (J)}}{\text{instruction}} * \frac{\text{instructions}}{\text{cycle}} * \frac{\text{cycles}}{\text{second}}
$$

Watch the video for more information!

<!--

### Visuals

:::{figure} images/processor-perf-trends.png
:label: fig-processor-trends
:width: 70%
:alt: "Historical processor performance trend chart spanning decades with an overall growth curve over time."

48 years of processor performance trends.
:::

:::{figure} images/inv-symbol.png
:label: fig-inv-symbol
:width: 35%
:alt: "Logic symbol for an inverter gate with one input and one inverted output."

Inverter (INV) symbol.
:::

:::{figure} images/inv-schematic.png
:label: fig-inv-schematic
:width: 35%
:alt: "Transistor-level schematic of an inverter showing complementary pull-up and pull-down devices."

Inverter (INV) schematic.
:::

:::{figure} images/clock-rate-power-trends.png
:label: fig-power-trends
:width: 70%
:alt: "Clock-rate and power trend chart over time illustrating frequency growth and power limits."

36 years of clock rate and power trends.
:::
-->

## Summary

### And in Conclusion$\dots$

In order to pipeline, we separate the datapath into 5 discrete stages, each completing a different
function and accessing different resources on the way to executing an entire instruction.
Recall the five stages:

* In the IF stage, we use the Program Counter to access our instruction as it
is stored in IMEM.
* Then, we separate the distinct parts we need from the instruction bits in the ID
stage and generate our immediate, the register values from the RegFile, and other control signals.
* Afterwards, using these values and signals, we complete the necessary ALU operations in the EX
stage.
* Next, anything we do in regards with DMEM (not to be confused with RegFile or IMEM) is done in the MEM stage,
* Finally, we hit the WB stage, where we write the computed value that we want back into the return register in the RegFile.

These 5 stages, divided by registers, allow operating different stages of the datapath in the same
clock period.

* Different instructions can use different stages at the same time. At each clock cycle,
the necessary inputs into a particular stage are sampled at the rising clock edge (and available
after the clk-to-q delay).
* After the stage operates on the inputs, the corresponding outputs are
fed into **pipeline registers** for the next stage.  Pipeline registers may also be required to pass
information that may not be necessary for the next immediate stage, but some future stage.

> Here the official notes embed content from another section (#fig-five-stage-summary); it is not duplicated on this site. See the original course notes: <https://notes.cs61c.org/content/pipeline/>

The RISC-V ISA is designed for pipelining:

* All instructions are 32 bits wide.
    * Easy to fetch (`IF`) and decode (`ID`), each in one clock cycle.
    * Contrast with CISC (Complex) x86: 1- to 15-byte-wide instructions!
* A small set of standard instruction formats.
    * Can decode/read registers in one stage (2nd, `ID`).
* Load/store addressing conceptually:
    * Calculate address in 3rd stage (`EX`) with ALU; and
    * Access memory in one stage (4th, `MEM`).
    * Memory operands are all aligned
    * Memory access takes only one cycle.

### Textbook Readings

P&H 4.6, 4.7, 4.8

### Additional References

### Exercises

Check your knowledge!

#### Short Exercises

**Official exercise (think it through yourself first, then expand the solution to compare)**

1. **True/False**: By pipelining the CPU datapath, each single instruction will execute faster because pipelining reduces the latency per instruction (resulting in a speed-up in performance).

<details>
<summary>Official Solution</summary>

**False.** Because we insert registers between each stage in the datapath, the time it takes for an instruction to finish execution through the 5 stages will be longer than the single-cycle datapath. A single instruction will take multiple clock cycles to get through all the stages, with the clock cycle based on the critical path (the stage with the longest timing).

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

2. **True/False**: A pipelined CPU datapath results in instructions being executed with higher throughput compared to the single-cycle CPU.

<details>
<summary>Official Solution</summary>

**True.** Recall that throughput is the number of instructions processed per unit time. Pipelining results in a higher throughput because multiple instructions can be in a different stage of the datapath at the same time.

</details>