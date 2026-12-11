# Discussion 7: Boolean Algebra, SDS, FSM — Worksheet (selected)

> This page is a selection from the official UC Berkeley CS61C (Fall 2026) Discussion 7 materials, transcribed by the HINA Association for in-site study: the precheck with the official answers, plus a guide to the official worksheet. The complete official PDFs (worksheet, precheck, and solutions) are linked from this entry. © UC Berkeley CS61C course staff; for internal, non-commercial study use within our school only. The Chinese translation of this page is machine-assisted; in case of any discrepancy the English original prevails. Formatting of code snippets, tables and memory diagrams is simplified here—work from the official PDFs linked from this entry.

## Precheck — Boolean Algebra, SDS, FSM (official)

**1.1** Simplifying boolean logic expressions will not affect the performance of the hardware imple mentation.

<details><summary>Official answer</summary>

**False.** Different gate arrangements that implement the same logic can have different propagation delays, which can affect the allowable clock speed.

</details>

**1.2** The fewer logic gates, the faster the circuit (assuming each gate has the same propagation delays).

<details><summary>Official answer</summary>

**False.** A wide circuit with more gates in parallel can have less delay than just a few gates arranged in sequence.

</details>

**1.3** The time it takes for clock to q and register setup can be greater than one clock cycle.

<details><summary>Official answer</summary>

**False.** This can result in instability if registers are connected to each other, as register outputs may not have propagated properly before the next rising edge.

</details>

**1.4** Every possible combinational logic circuit can be expressed by some combination of NOR gates.

<details><summary>Official answer</summary>

**True.** NOR can be used to express AND, OR, and NOT gates. Thus, NOR is functionally complete and can be used to represent any possible Boolean expression, and thus any combinational logic circuit.

</details>

**1.5** The shortest combinational logic path between two state elements is useful in determining circuit frequency and minimum clock cycle. 2 Boolean Logic In digital electronics, it is often important to get certain outputs based on your inputs, as laid out by a truth table. Truth tables map directly to Boolean expressions, and Boolean expressions map directly to logic gates. However, in order to minimize the number of logic gates needed to implement a circuit, it is often useful to simplify long Boolean expressions. We can simplify expressions using the nine key laws of Boolean algebra: Name AND Form OR form Commutative 𝑥⋅𝑦 =𝑦⋅𝑥 𝑥+𝑦 =𝑦+𝑥 Associative (𝑥𝑦)𝑧 = 𝑥(𝑦𝑧) (𝑥 + 𝑦) + 𝑧 = 𝑥 + (𝑦 + 𝑧) Identity 𝑥⋅1=𝑥 𝑥+0=𝑥 Null 𝑥⋅0=0 𝑥+1=1 Absorption 𝑥 ⋅ (𝑥 + 𝑦) = 𝑥 𝑥+𝑥⋅𝑦 =𝑥 Distributive (𝑥 + 𝑦) ⋅ (𝑥 + 𝑧) = 𝑥 + 𝑦𝑧 𝑥 ⋅ (𝑦 + 𝑧) = 𝑥𝑦 + 𝑥𝑧 Idempotent 𝑥⋅𝑥=𝑥 𝑥+𝑥=𝑥 Inverse 𝑥⋅𝑥=0 𝑥+𝑥=1 De Morgan’s 𝑥⋅𝑦 =𝑥+𝑦 𝑥+𝑦 =𝑥⋅𝑦 Additionally, we have many boolean functions which take boolean signals (0 or 1) as input and output a boolean result (0 or 1). When designing digital systems, boolean functions are repre sented as logic gates.

<details><summary>Official answer</summary>

**False.** The minimum clock cycle must allow enough time for every combinational logic delay to settle on an output, so the frequency is based on the longest combinational logic delay possible between state elements.

</details>

**2.1** Label each of the following logic gates with their respective boolean function, and draw a truth table representing their outputs: 3 SDS There are two basic types of circuits: combinational logic circuits and state elements. Combinational logic circuits simply change based on their inputs after whatever propagation delay is associated with them. For example, if an AND gate (pictured below) has an associated propagation delay of 2ps, its output will change based on its input as follows: You should notice that the output of this AND gate always changes 2ps after its inputs change. State elements, on the other hand, can remember their inputs even after the inputs change. State elements change value based on a clock signal. A rising edge triggered register, for example, samples its input at the rising edge of the clock (when the clock signal goes from 0 to 1). Like logic gates, registers also have a delay associated with them before their output will reflect the input that was sampled. This is called the clk-to-q delay. (“Q" often indicates output). This is the time between the rising edge of the clock signal and the time the register’s output reflects the input change. The input to the register samples has to be stable for a certain amount of time around the rising edge of the clock for the input to be sampled accurately. The amount of time before the rising edge the input must be stable is called the setup time, and the time after the rising edge the input must be stable is called the hold time. Hold time is generally included in clk to q delay, so clk to q time will usually be greater than or equal to hold time. Logically, the fact that clk to q ≥ hold time makes sense since it only takes clk to q seconds to copy the value over, so there’s no need to have the value fed into the register for any longer. Examine the register circuit and assume setup time of 2.5ps, hold time of 1.5ps, and a clk-to-q time of 1.5ps. The clock signal has a period of 13ps. Notice that the value of the output in the diagram doesn’t change immediately after the rising edge of the clock. Until enough time has passed for the output to reflect the input, the value held by the output is garbage; this is represented by the shaded gray part of the output graph. Clock cycle time must be small enough that inputs to registers don’t change within the hold time and large enough to account for clk to q times, setup times, and combinational logic delays. A few important SDS relationships are below: 𝜏critical path delay = 𝜏clk-to-q + 𝜏combinational logic delay + 𝜏setup time where 𝜏combinational logic delay is the maximum combinational logic delay for any register → register path in the circuit. The path with the maximum delay is called the “critical path”. Additionally, circuits must satisfy hold time constraints because hold times may be violated if data propagates too quickly (see above): 𝜏clk-to-q + 𝜏smallest combinational delay ≥ 𝜏hold time 4 FSM A finite state machine is a type of simple automaton where the next state and output depend only on the current state and input. Each state is represented by a circle, and every proper finite state machine has a starting state, signified either with the label “Start” or a single arrow leading into it. Each transition between states is labeled [input]/[output]. For example, below is a finite state machine with two states (0 and 1). It outputs 1 when the state changes, and 0 when the state stays the same. The machine starts in state 0. When the input is 0, it stays in its current state and outputs 0. When the input is 1, it switches to the other state and outputs 1. When in state 1, the machine behaves the same way: it stays in state 1 and outputs 0 when the input is 0, and switches back to state 0 with an output of 1 when the input is 1. 0/0 Start 1/1 1/1 Start 0 0/0 With combinational logic and registers, any FSM can be implemented in hardware!

<details><summary>Official answer</summary>

2.1 Label each of the following logic gates with their respective boolean function, and draw a truth table representing their outputs: NOT, AND, OR, XOR, NAND, NOR, XNOR Here are the outputs for each boolean function combined into a single truth table. All possible combinations of the inputs 𝑥 and 𝑦 are shown the left, and the output of the the boolean function based on the current inputs is shown on the right. Input(s) NOT AND OR XOR NAND NOR XNOR 𝑥 𝑦 𝑥 𝑥⋅𝑦 𝑥+𝑦 𝑥⊕𝑦 𝑥⋅𝑦 𝑥+𝑦 𝑥⊕𝑦 0 0 1 0 0 0 1 1 1 0 1 1 0 1 1 1 0 0 1 0 0 0 1 1 1 0 0 1 1 0 1 1 0 0 0 1 3 SDS There are two basic types of circuits: combinational logic circuits and state elements. Combinational logic circuits simply change based on their inputs after whatever propagation delay is associated with them. For example, if an AND gate (pictured below) has an associated propagation delay of 2ps, its output will change based on its input as follows: You should notice that the output of this AND gate always changes 2ps after its … (full reasoning in the official solutions PDF)

</details>

## The full worksheet

The full worksheet drills boolean algebra simplification (De Morgan's, identities), truth tables to expressions, combinational building blocks, and FSM state transition diagrams.

Do the precheck first without unfolding the answers, then work through the worksheet from the official PDFs (worksheet + solutions) linked from this entry. The in-site practice questions on this entry re-test the same points interactively.
