# Lab 5: Logisim Digital Logic

> This page was compiled by the Haina Association based on official course materials (CS61C Fall 2026, cs61c.org/fa26/labs/lab05/): the lab walkthrough is translated from the official lab page, and the comprehension checks are adapted from the official exercises; the official original text can be found at the link below this entry. For internal non-commercial study and exchange use at this school only.

Official Lab 5 introduces **Logisim**—a graphical teaching tool for designing and simulating digital logic circuits, and key preparation for Project 3 (CS61CPU, which also involves drawing circuits). Circuits must be wired and simulated in Logisim's graphical interface, which **cannot be done on this site**; this page explains the official lab clearly, and please complete the exercises on your local machine.

## Getting Started

- Logisim is a GUI program, so run it on a local machine with a graphical interface (not in headless environments such as WSL or SSH): Java 9+ (16+ recommended), Python 3.6+.
- Use the officially distributed version (`bash tools/download_tools.sh`); it fixes bugs and adds course-specific features, and differs from other versions online.
- Run `java -jar ../tools/logisim-evolution.jar` in the `lab05` directory to open it.
- **Do not move the official input/output pins**; if the pin positions change, the official tests will not connect; Logisim does not autosave, so save frequently.

## Official Practice

| Exercise | Content |
|---|---|
| Exercise 1 (Introduction) | Get familiar with the interface: the circuit selector, input/output pins, using the Poke tool to change input values, wires, and ground/power. |
| Exercise 2 (Subcircuits) | Just like helper functions in a C program, a schematic can have subcircuits. Follow the official steps to build the top-level circuit and experience "subcircuit = encapsulation and reuse." |
| Exercise 3 (Storing State) | Implement `AddMachine`: an adder + a register + the constant 1, incrementing by 1 on each clock cycle. Learn to place a register, connect the clock (the `clk` pin), wire up the feedback loop, and manually tick the clock with `Simulate → Tick Half Cycle` or enable the automatic clock. |
| Exercise 4 (Rotate Right) | Implement `RotRight`: rotate the 16-bit input right by a 4-bit `AMOUNT`. The official materials provide four subcircuit skeletons: `rot1`, `rot2`, `rot4`, and `rot8`. First implement each of them separately (a splitter splits the bits apart and reassembles them), then combine them with a **multiplexer**: bit-by-bit selection of rotation amount = 8? 4? 2? 1?. You may not use Logisim's built-in shifter, and you may not use clock components. |
| Exercise 5 (Reflection and Feedback Form) | The official reflection and feedback form; this is not a programming problem. |
| Exercise 6 (Optional) | The midterm feedback survey; this is not a programming problem. |

## How the official tests work and how to self-test locally

Each exercise has a test harness circuit (`tests/ex#-test.circ`): your circuit is imported into the test harness, connected to test signals, and the output is compared line by line with the reference output (`tests/out/ex#-test.ref`). Run `python3 test.py` in the `lab05` directory.

## Official Adaptation Comprehension Check

Answer after completing the exercise; check the answers against the specifications of the official exercise (see the practice problems in this entry).