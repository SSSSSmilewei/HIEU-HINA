> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Control Hazards

### Learning Outcomes

* Given instruction sequences and a processor architecture, identify potential control hazards.
* Explain the approach that the RISC-V five-stage pipeline uses to resolve control hazards.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 23.2 - Pipelining III: Control Hazards" <https://www.youtube.com/embed/CnDgqw-bsyQ>

>

From [earlier](/courses/cs61c/learn/lec24#learning-outcomes):

> The official notes here embed content from another section (#block-def-hazard-control); it is not duplicated on this site. See the original course notes:<https://notes.cs61c.org/content/pipeline-hazards/>

Control hazards occur when the instruction fetched may not be the one needed. In other words, _whether_ an instruction executes depends on the outcome of a previous execution. From P&H 4.6:

> Suppose our laundry crew was given the happy task of cleaning the uniforms of a football team. Given how filthy the laundry is, we need to determine whether the detergent and water temperature setting we select are strong enough to get the uniforms clean...In our laundry pipeline, we have to wait until the second stage to examine the dry uniform to see if we need to change the washer setup or not.

Control hazards occur with **jump and branch instructions**. We must begin fetching the instruction following the jump/branch on the following clock cycle. However, the pipeline cannot possibly know what the next instruction should be—since it only _just read_ the jump/branch instruction from memory.

> The official notes here embed content from another section (#block-pcsel-mem); it is not duplicated on this site. See the original course notes:<https://notes.cs61c.org/content/pipeline-hazards/>

> **Note:** Show Answer
>
> This Quick Check was covered in an earlier section: [Pipelined Control](/courses/cs61c/learn/lec23#pipelined-control). Additionally, review `MEM` in the [five stages section](/courses/cs61c/learn/lec23#five-stages-of-the-risc-v-pipelined-processor).
>

We demonstrate a control hazard with B-Type instructions in tab-waterfall-branch. We take the branch in the `MEM` stage, _after_ we know the result of the `ALU` and branch comparator from the `EX` stage. Otherwise, if we don't take the branch, we continue selecting the next instruction as `PC + 4`.

For the `beq` instruction, we must wait until time cycle 4 (`beq`'s `MEM` stage) to determine if the branch is taken. By that time, the next three instructions have already started executing, before the branch outcome was known.

If the branch is indeed taken, to avoid a control hazard we need to ensure that the three instructions `sub`, `or`, and `xor` do not execute to completion. We discuss a naive approach first, then a more clever one.

### Approach 1: Stall on branch

One possibility is that whenever we detect a branch (or jump) instruction, we stall the pipeline when we detect a branch until the correct PC is known. This implementation would involve extra wiring so that as soon as a branch is decoded in the `ID` stage, other instructions are stalled until the branch outcome is determined in the `MEM` stage.

In tab-waterfall-branch-simple, **every branch instruction incurs a three-instruction stall**, regardless if the branch is taken or not.

This approach is simple but slow. It is rather costly if our program has many branches. After all, if we _don't_ take the branch, we should proceed with executing the `sub` instruction after all.

### Approach 2: Assume branch not taken

Another approach could be to _stall only when needed_. In other words, proceed with executing the instructions in sequence, and immediately **flush the pipeline** once it is determined that the branch should be taken. Compare the two cases below.

If a branch is taken, we stall **three cycles**. In tab-waterfall-branch-taken, once it is determined that the branch is taken in cycle 4, flush the pipeline. This involves converting the instructions in the `IF`, `ID`, `EX` stages to no-ops. Then, in cycle 5, the correct instruction (the `sw` instruction branched to) is executed.

If the branch is not taken, we stall **zero cycles**. In tab-waterfall-branch-not-taken, if it is determined that the branch is _not_ taken in cycle 4, do not do anything out of the ordinary. Because the instructions `sub`, `or`, and `xor` are already in the pipeline, we do not waste any cycles on stalling. 

> **Tip:** The 5-Stage Pipeline resolves control hazards by assuming that branches are not taken.
>
> From P&H 4.6:
>
> > One simple approach is to predict always that conditional branches will be untaken. When you're right, the pipeline proceeds at full speed. Only when conditional branches are taken does the pipeline stall.
>

Like most all cases we have seen thus far, we can evaluate the performance of this design—that is, assuming that branches are not taken, then stalling if they are—design on a program benchmark. If we have a program that takes many branches, this design will perform poorly. If we have a program that does not take many branches (even though many branch instructions exist), this design will work great!

### Approach 3: Branch Prediction

The simple approach used by our five-stage pipeline, described in the previous subsection, is an example of **branch prediction**. 

Computers nowadays use a more sophisticated version of branch prediction. A rigid version could predict before the program executes that some conditional branches are taken and some are untaken. This approach may rely on stereotypical behavior or the average case, or even a "coin flip" on each cycle

More complex versions of branch prediction are dynamic and occur in hardware, which make guesses depending on the behavior of each and every conditional branch. These dynamic hardware predictors may change predictions for a conditional branch over the life of a program.

For more approaches to branch prediction and control hazards, see P&H 4.9.

<!--

### Visuals

:::{figure} images/control-hazard.png
:label: fig-control-hazard
:width: 100%
:alt: "Pipeline waterfall diagram table with five instructions in the first column, and then subsequent columns for 9 cycles. Each instruction steps through IF, ID, EX, M, and WB, staggered from the instruction before it, illustrating a control hazard where branch outcome uncertainty affects following instructions."

Waterfall diagram for control hazard with conditional branches.
:::

:::{figure} images/branch-pipeline-diagram.png
:label: fig-branch-pipeline
:width: 100%
:alt: "Branch pipeline diagram showing the full five-stage datapath with labeled stages. The branch comparator in the EX stage is highlighted, along with the PCSel control signal, showing when branch decision information becomes available in the pipeline."

Pipeline diagram showing branch results are ready during MEM.
:::

:::{figure} images/control-hazard-branch.png
:label: fig-control-hazard-branch
:width: 100%
:alt: "Control-hazard waterfall diagram table for the branch-taken case showing flushed or redirected subsequent instructions."

Waterfall diagram if conditional branch taken.
:::

:::{figure} images/control-hazard-no-branch.png
:label: fig-control-hazard-no-branch
:width: 100%
:alt: "Control-hazard waterfall diagram table for the branch-not-taken case showing normal fall-through instruction flow."

Waterfall diagram if conditional branch **not** taken.
:::
-->

## Summary

### And in Conclusion$\dots$

One of the costs of pipelining is that it introduces pipeline hazards. **Hazards**, generally, are issues with something in the CPU’s instruction pipeline that could cause the next instruction to execute
incorrectly.

We discuss three types of hazards:

* Structural hazards (insufficient hardware)
* Data hazards (using outdated values in computation)
* Control hazards (executing the wrong
instructions).

### Textbook Readings

P&H 4.8, 4.10

### Additional References

### Exercises

#### Short Exercises

**Official exercise (think about it yourself first, then expand the solution to compare)**

1. **True/False**: Having two ‘read’ ports as well as a ‘write’ port to the Register File solves the hazard of two instructions that read and write to the same register simultaneously.

<details>
<summary>Official Solution</summary>

**False.** The addition of independent ports to the RegFile allows for multiple instructions to access the RegFile at the same time (such as one instruction reading values of two operands, while another instruction is writing to a return register). However, this does not work if two instructions are reading and writing to the same register at the same time. Some solutions to this data hazard could be to stall the latter instruction or to forward the read value from a previous instruction, bypassing the RegFile completely.

</details>

**Official exercise (think for yourself first, then expand the solution to compare)**

2. **True/False**: Without forwarding or double-pumping, data hazards will usually result in 3 stalls.

<details>
<summary>Solution (official)</summary>

**True.** The next instruction must wait for the previous instruction to finish EX, MEM, and WB, before it can begin its EX.

</details>

**Official exercise (think for yourself first, then expand the solution to compare)**

3. **True/False**: All data hazards can be resolved with forwarding.

<details>
<summary>Official Solution</summary>

**False.** Hazards following lw cannot be fully resolved with forwarding because the output is not known until after the MEM stage. We still need a stall in addition to forwarding from the MEM/WB pipeline register to the EX stage.

</details>

**Official exercise (think for yourself first, then expand the solution to compare)**

4. **True/False**: Stalling is the only way to resolve control hazards.

<details>
<summary>Official Solution</summary>

**False.** There are other more advanced techniques such as branch prediction, which predicts which path the branch will take and flushes the pipeline if the prediction is wrong.

</details>