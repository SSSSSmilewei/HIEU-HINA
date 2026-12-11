# Project 3: CS61CPU

> This page was written by the Haina Association based on official course materials (CS61C Fall 2026, cs61c.org/fa26/projects/proj3/): the project explanation is translated from the official project page; the official original text is available at the link below this entry. For internal non-commercial study and exchange use only.

Building from scratch in Logisim a **CPU capable of running real RISC-V instructions** is the capstone project of this course: Part A first builds components (ALU, register file, immediate generator, etc.), Part B connects the components into a complete datapath and controller, and finally adds a two-stage pipeline.

## Project Structure (Official)

- **Part A** (due 10/21): `alu.circ` (arithmetic logic unit, including `BrUn` signed/unsigned comparison), `regfile.circ` (register file of 32 32-bit registers, dual read ports + single write port), `imm_gen.circ` (immediate generator for five instruction formats), and other component-level circuits, each with an official test harness.
- **Part B** (due 11/20): connect the components into a complete single-cycle CPU and run the official RISC-V test programs; then transform it into a **two-stage pipeline** (instruction fetch / execute) and handle the hazards therein.
- Official grading is on Gradescope; for local testing use `test.py` in the project (the same mechanism as Labs 5 and 6: test harness circuit + reference output).

## How This Site Fits In

Circuits must be drawn in the Logisim graphical interface, and **the site cannot grade them**; what the site provides is:

- **Knowledge preparation**: Lecture 16–22 handouts (transistors → Boolean algebra → combinational logic → state → datapath → controller); the main text of Lectures 20–22 includes official Exercises.
- **Hands-on preparation**: Lab 5 (Logisim introduction, subcircuits, registers, rotate right), Lab 6 (S-type immediate generator, BrUn, pipeline segmentation, debugging a buggy circuit)—every exercise in these two labs is a scaled-down version of a component or idea in this project.
- **Paper exercises**: Discussion 7 (Boolean algebra, SDS, FSM), Discussion 8 (datapath).
- The midterm mock assessment has datapath and control signal questions (entry "Midterm Exam Part 1").

## Official Reminder (Translation)

- Use the officially distributed version of Logisim; **do not move the pins provided by the official version**; the test harness interfaces based on pin positions.
- You may work alone or in a team of two (once you form a team on the official platform, you cannot change it).
- Logisim does not autosave, so save and submit frequently; for debugging tips, see the official Common Errors page.
- Parts A and B are scored separately, and Part B depends on all components from Part A.