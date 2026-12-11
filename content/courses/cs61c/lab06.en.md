# Lab 6: CPU and Pipelining

> This page was written by the Haina Association based on official course materials (CS61C Fall 2026, cs61c.org/fa26/labs/lab06/): the lab explanation is translated from the official lab page, and the comprehension checks are adapted from the official exercises; see the link below this entry for the official original text. For internal non-commercial learning and exchange use at this school only.

Official Lab 6 uses Logisim to turn the processor knowledge from lecture into circuits: first build a RISC-V immediate generator, then experience firsthand why single-cycle circuits are slow and how pipelining makes them faster. The circuits must be drawn in Logisim, and **cannot be done on this site**; this page explains each exercise clearly, and the exercises are completed on your local machine.

## Official Exercises

| Exercise | Content |
|---|---|
| Exercise 1 (Constructing Immediates) | RISC-V has five immediate types: I, S, B, U, and J. This exercise implements an **S-type** immediate generator: `ex1.circ` inputs a 32-bit store instruction and outputs the sign-extended 32-bit immediate—you must use a **splitter** to extract the two fields `imm[11:5]` and `imm[4:0]` and reassemble them. This exercise is directly useful for Project 3. |
| Exercise 2 (Constructing the BrUn Control Signal) | `BrUn` tells the branch comparator whether this comparison is signed or unsigned: set it to 1 for unsigned branch comparisons and 0 for signed, and `beq`/`bne` do not need to be considered. Build the circuit correctly according to the official table—this control signal appears exactly as is in the Project 3 CPU. |
| Exercise 3 (Inefficiency Everywhere) | A long-latency combinational logic chain (register initial value is 0): understand that the **critical path** determines the clock period—the entire chain must finish in one cycle, so the period can only be made very long. |
| Exercise 4 (Get It Pipelined) | **Add pipeline registers** to the Exercise 3 circuit to divide it into stages, making each stage shorter and increasing the clock frequency. Also note: after pipelining, a piece of data takes multiple cycles to traverse, and the intermediate multi-cycle latency must be compensated for with "delay matching" (inserting bubbles/alignment). |
| Exercise 5 (Debugging Circuits) | The official materials provide a **buggy** `num_checker` circuit (determines whether a 32-bit number is odd, even, zero, greater than fifteen, or exactly equal to 5 or 10), and ask you to use Logisim debugging techniques to find where the error is. The test harness structure is very similar to that of Project 3, making this a required lesson before formally starting the project. |

Each exercise has an official test (`tests/ex#-test.circ` + `tests/out/*.ref`); run `python3 test.py` in the `lab06` directory. `ex3_answers.txt`, `ex4_answers.txt`, and `ex5_answers.txt` are analysis answer files that the official materials ask you to **fill in yourself** (compare locally against the official grading), not ready-made answers.

## How This Site Fits with This Track

- Lecture notes: Lectures 20–22 (Single-Cycle Datapath and Controller), Lectures 23–25 (Pipelining and Hazards).
- Discussion 8 (Datapath) and Discussion 9 (Pipelining, Hazards) have corresponding exercises.
- Project 3 (CS61CPU) uses the same set of Logisim skills to draw a real CPU; see the "Project 3" entry.

## Official Adapted Comprehension Check

See this entry's practice problem (adapted from the official exercise: S-type immediate bit fields, critical path, and pipeline segmentation).