> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Signals, Waveforms, and the Clock

### Learning Outcomes

* Interpret the waveform diagram of the clock signal.
* Identify the propagation delay of a combinational logic circuit.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 14.3 - Intro to Synchronous Digital Systems: Signals and Waveforms" <https://www.youtube.com/embed/EQYtPrBWvrU>

>

In the [previous chapter](/courses/cs61c/learn/lec16#learning-outcomes), we discussed a chip, which is composed of wires and transistors (among other things):

![Labeled die photograph of a system-on-chip: major regions outlined for GPU, system cache, CPU clusters with L2 caches, neural engine, and DDR memory interfaces along the die edges.](/learn/cs61c/assets/sds-intro-apple-a14.webp)

*Apple A14 Bionic Chip (sources: [Wikipedia](https://en.wikipedia.org/wiki/Apple_A14), [TechInsights](https://www.techinsights.com/blog/two-new-apple-socs-two-market-events-apple-a14-and-m1). fig-apple-a14 in [Intro to SDS](/courses/cs61c/learn/lec16#learning-outcomes).*

Surrounding the inner part of the chip—the core—is a set of connections to the outside world. Usually these connect through some wires in the plastic or ceramic package to the printed circuit board (PCB). In the case of most computers this PCB would be the motherboard. Some of these connections go to the main memory and the system bus. A fair number of the pins are used to connect to the power supply. The power supply takes the 110 Volt AC from the wall socket (provided by PG&E) and converts it to low voltage DC (usually in the range of around 1 to 5 volts, depending on the particular chip used). The DC voltage is measured relative to ground potential (GND). Power connections to the chip from the power supply are of two types; GND, and DC Voltage (labeled "Vdd").

The energy provided by the power supply drives the operation of the processor. The energy is used to move electric charge from place to place in the circuits and in the process is dissipated as heat. These days a processor may use on the order of 10 watts—like a not-so-bright light bulb.

### The Clock

Another special connection to the chip is the **clock input signal**[^sds-handout]. The clock signal is generated on the motherboard and sent to the chip, where it is distributed throughout the processor on internal wires.

[^sds-handout]: These notes are adapted from Professor John Wawrzynek's notes: [SDS Handout](https://github.com/61c-teach/course-notes/blob/main/content/resources/sds.pdf).

> **Tip:** The clock signal is the **heartbeat of the system**.
>
> It controls the **timing** of the flow of electric charge (and thus **information**) through out the processor and off-chip to the memory and system bus.

If we had a very small probe we could examine the signal on the clock wires, by looking at the voltage level on the wire.
We would see a blur, because the clock signal is oscillating at a very high frequency (around **1 billion cycles/second or 1GHz**, these days). If we could record it for a brief instant and plot it out we would see something like fig-clock-waveform.

![Ideal square-wave clock waveform: alternating low and high plateaus with period T and sharp rising and falling edges.](/learn/cs61c/assets/sds-state-clock-waveform.webp)

*Waveform for a clock signal if recorded and plotted over time.*

> **Note:** The **clock signal** is very regular.
>
> This signal is a repeating "square wave". One clock cycle (tick) is the time from any place on the waveform to the same place on the next instance of the waveform.

For CS 61C, we will almost always measure the clock period from the rising-edge of the signal to the next rising-edge. We will see later that the clock signal is a very important signal and is present in all synchronous digital systems.

> **Note:** Why are they called *rising* and *falling* edges of the clock signal?
>
> The idea of *rising* and *falling* edges comes from the idea of imagining that the signal might start at a low voltage and rise to the high voltage, stay there for half the period, and then fall to the low voltage, where it stays for another half period, etc.

### Signals and Waveforms

Similarly to the clock signal, we can look at other signals in the circuit. For instance, suppose we found an adder circuit. How would we know it's an adder circuit? We could put a recording probe at its input and observe a waveform[^sds-handout] like fig-adder-waveform.

[^sds-handout]: These notes are adapted from Professor John Wawrzynek's notes: [SDS Handout](https://github.com/61c-teach/course-notes/blob/main/content/resources/sds.pdf).

![Top depicts a block representing adder circuit with many single bit inputs and many outputs. Bottom depicts a clock waveform, showing adder input bits holding stable levels between transitions and changing in relation to clock edges.](/learn/cs61c/assets/sds-state-adder-waveform.webp)

*Waveform for signals in an adder circuit if recorded and plotted over time.*

If we had two probes, we could look at two signals simultaneously. Imagine that we probe the two least significant bits of one of the inputs to the adder. Based on the recorded waveforms, displayed above the clock signal in fig-adder-waveform, we can make the following observations.

1. Most of the time, the signals are in one of two positions: **low voltage** or **high voltage**.

> **Note:** Why?
>
> By convention, low voltage is used to represent a binary `0` and high voltage is used to represent a binary `1`. At different points in time, the particular bit position of the input to the adder has a value of `0`, and at other times, has a value of `1`.

2. When the signals are at the high or low voltage levels, they are sometimes not quite all the way to the voltage extremes.

> **Note:** Why?
>
> The transistor circuits that make up the adder and its subcircuits are robust against small errors in voltage. If the signal is *close* to high voltage, it is interpreted as a logic `1`, and similarly, if it is *close* to 0 volts, it is interpreted as a logic `0`. Therefore, errors (or deviations from ideal voltages) do not accumulate as signals move from circuit to circuit.
>
> The circuits have the property that they take input signals that may not be ideal, in the sense of being exactly at the voltage extremes, and produce outputs precisely at the voltage extremes. This **restoration property** is a critical property of digital circuits!

3. Changes in the signals seem to correspond to changes in the clock signal, but they don't always change every time the clock cycle changes.

> **Note:** Why?
>
> In synchronous systems, all changes follow clock edges. The clock signal is used throughout the system to control when signals may take on new values.

#### Signal Wires

Signal wires are often grouped together to transmit words of data, as shown in fig-sig-wires. This drawing shows a collection of 4 wires used to transmit a 4-bit word. The waveforms show how the signals on the wires might change over time. Lower-case letters are used to label the individual wires and signals. The corresponding upper-case letter is used to label the collection of wires (sometimes referred to as a *bus*). Drawing a single waveform that represents all the signals on the bus is difficult because, at any instant, each wire could have a different value. If we need to show the timing of the changes of the signals on a bus, we can draw a waveform like fig-sig-wires. Here, we draw the bus signal as simultaneously high and low voltage, and label each closed section with the value on the bus at that instant. In addition to the values on the bus, the timing of the changes is another important piece of information we can observe from waveforms like this.

![Four individual signal waveforms for x3, x2, x1, and x0, plus a bus waveform drawn with crossed transition bands, labeling the 4-bit value held on the bus in each stable interval.](/learn/cs61c/assets/sds-state-signal-wires.webp)

*Waveform diagram of signal change over time along 4 wires.*

### Circuit Delay: Propagation Delay

> **Tip:** Propagation Delay
>
> A measure of the delay from input to output, in general, is called the **propagation delay**. Propagation delay occurs in all circuits, including combinational logic circuits.
>
> However, the propagation delay of a circuit, like the adder, is always less than the clock period. We discuss this more in a [later section](#computing-maximum-clock-frequency).

### Summary: Synchronous Digital System

fig-general-model-sds shows the general model for our synchronous systems:

![Synchronous system sketch: combinational logic blocks interleaved with registers, optional feedback, and a clock distribution that connects only to register clock pins.](/learn/cs61c/assets/sds-state-general-model-sds.webp)

*General model for SDS.*

* Our circuit is a collection of combinational logic blocks (CL blocks) separated by registers.
* Registers may be back-to-back; CL blocks may be back-to-back.
* Feedback is optional.
* Clock signal(s) connects only to clock input of registers. Combinational logic blocks are stateless and not clocked.

## The Register

### Learning Outcomes

* Identify properties of a memory circuit.
* Describe the behavior of a positive edge-triggered d-type flip-flop.
* Identify setup time, hold time, and clk-to-q delay in a FF timing diagram.
* Explain the importance of setup time and hold time for sampling an input.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 15.2 - State, State Machines: Register Details Flip-flops" <https://www.youtube.com/embed/OPj9eUw5O_M>

>

As we've seen in a [previous section](/courses/cs61c/learn/lec17#learning-outcomes-2), combinational logic circuits provide all the necessary functions needed to execute instructions, including all the arithmetic and logic operations, incrementing the program counter value, determining when to branch, calculating the new PC target values, etc, but they have no memory of their previous inputs or outputs. The **memory circuit**[^sds-handout] is an example of another type of circuit used to make processors that does remember its inputs. This memory circuit is used to implement the general purpose register, as shown in fig-reg-circuit.

[^sds-handout]: These notes are adapted from Professor John Wawrzynek's notes: [SDS Handout](https://github.com/61c-teach/course-notes/blob/main/content/resources/sds.pdf).

![Register symbol with n-bit data input D, stored n-bit output Q, and LOAD control that determines when a new value is captured.](/learn/cs61c/assets/sds-state-register-circuit.webp)

*Diagram of a register implemented through a memory circuit.*

### The General Register: A Memory Circuit

Under the control of a special input, called **LOAD**, the register captures the value of the input signal and holds onto it indefinitely, or until another value is loaded. The value stored by the register appears at the output of the register (a very short time after it gets loaded). If the processor loads a value in a register at one point in time, it can come back later and read that same value back. Even if different values appear at the input to the register in the interim, the output value of the register will not change unless instructed to do so by signaling with the **LOAD** input. So, as long as the processor has control over the signaling of the **LOAD** input, it has total control over what gets saved and when.

Often the system clock signal **CLK** (see [The Clock](#the-clock)), is used as the LOAD signal on a register, as shown in fig-clk-reg. This configuration means that, for this register, a new value is loaded on each clock cycle. This is a valuable configuration we will explore in a [future section](#use-a-register).

![Clocked register, whose capture is determined by CLK instead of an explicit LOAD line, updating stored n-bit inputs to n-bit outputs on each active clock edge.](/learn/cs61c/assets/sds-state-clocked-register.webp)

*Diagram of a clocked register implemented through a memory circuit.*

### What's inside a register? Flip-Flops

As shown in fig-reg-comps, an `n`-bit wide register is nothing other than `n` instances of a simpler circuit[^state-handout].

[^state-handout]: These notes are adapted from Professor John Wawrzynek's notes: [State Handout](https://github.com/61c-teach/course-notes/blob/main/content/resources/state.pdf).

![n-bit register drawn as n parallel D flip-flops sharing a common clock and producing a bundled n-bit Q output.](/learn/cs61c/assets/sds-state-register-components.webp)

*Diagram of a register built from `n` instances of simpler circuits called **flip-flops**.*

We call these simple circuits **flip-flops** (FF), which are 1-bit wide registers named from the fact that when in operation, it flips (and flops) between holding a `0` or a `1`. The `CLK` (or `LOAD`) signal is sent to the `CLK` (or `LOAD`) input of all `n` FFs. Each FF is responsible for storing one bit of the `n`-bit data stored by the register. By register convention, the input is labeled `D` and the output is labeled `Q`. In the case of a single bit, the input is labeled `d` and the output is labeled `q`.

#### Edge-Triggered D-Type Flip Flop

The most common type of FF is called the **edge-triggered d-type flip flop**. Internally, each FF comprises around 10 transistors. The operation of the FF is illustrated as a waveform diagram in fig-ff-waveform. The figure shows the operation of a **positive** edge-triggered d-type flip-flop, one of two types of edge-triggered d-type flip-flops. The other type is a _negative_ edge-triggered d-type flip-flop—but for CS 61C, we will focus on positive edge flip-flops.

![Clock, data d, and output q waveforms for a D flipflop, showing the output q being updated to match input d only after a rising clock edge.](/learn/cs61c/assets/sds-state-ff-waveform.webp)

*Waveform diagram of the operation of an edge-triggered d-type FF.*

#### Positive Edge-Triggered D-Type Flip-Flops

For positive edge-triggered d-type FFs, on each positive (rising) clock edge, the `d` input is sampled and transferred to the `q` output. At all other times, the `d` input is ignored.

> **Tip:** How do we verify the behavior of a positive edge-triggered d-type FF?
>
> We leave the verification of this process as an exercise for you! Start by looking at the waveforms of positive edge-triggered d-type FFs. You should see that the only time the `q` output changes is right after the rising edge of the clock. The `d` input can go up and down many times within a single clock cycle, but only its value right at the rising edge of the clock is important. This is when the input is sampled.
>
> You may also notice times when the FF output doesn't change in response to the rising clock edge. This happens only when the `d` input and the `q` output are already the same value!

> **Note:** Click to see an example simulator wavefrom diagram!
>

![Example waveform diagram produced through a digital tool depicting timing rails for clk, d, and q showing edge-triggered sampling consistent with a Verilog or simulator trace.](/learn/cs61c/assets/sds-state-waveform-diagram.webp)

*Simulator waveform diagram for a positive d-type FF.*

#### FF Timing Diagram

A detailed FF timing diagram for a positive edge-triggered d-type FF is shown in fig-ff-timing. Like combinational logic circuits, FFs cannot change their outputs instantaneously. Additionally, time is needed to transfer inputs internally. Therefore, the `d` input must be stable for a short amount of time before the rising clock edge (called the **setup time**) and remain stable for a short amount of time after the edge (called the **hold time**). Together, the setup and hold times create a time window when the `d` input cannot change. If it changes in this window, the FF will not reliably capture the new input. Note that, once the FF captures the new input in response to the rising clock edge, it also takes a small amount of time to transfer the new value to the output (called the **clk-to-q delay**)[^hold-time-clk-to-q].

![Annotated timing diagram focused on the CLK rising clock edge. The diagram labels intervals around the rising clock edge for setup time before the edge (A), hold time after the edge (B), and clk-to-q delay until output q is stable following the edge (C); d must stay stable across the setup-hold window.](/learn/cs61c/assets/sds-state-timing-diagram.webp)

*Timing diagram of a positive edge-triggered d-type FF.*

Looking at fig-ff-timing above:

* `A` illustrates the **setup time**.
* `B` illustrates the **hold time**.
* `C` illustrates the **clk-to-q delay**.
* The vertically dashed yellow lines illustrate the time window during which the input `d` must be stable (from the start of the setup time until the end of the hold time).

[^hold-time-clk-to-q]: There is no particular relation between hold time and clk-to-q delay, because the former describes the input and the latter describes the output. However, in practice hold time is less than clk-to-q delay.

## Timing a Synchronous System

### Learning Outcomes

* Explain why registers help stabilize synchronous systems.
* Compute the delay of a circuit's critical path.
* Determine the maximum clock frequency for a given circuit.
* Explain a hold time violation and how to avoid it.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 15.1 - State, State Machines: Accumulator"<https://www.youtube.com/embed/NJp8PSGsV9U>

>

> **Note**: 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 15.3 - State, State Machines: Accumulator revisited"<https://www.youtube.com/embed/Q8jlosmglo0>

Combination logic circuits produce outputs based purely on their
input signals. They are used for a wide variety of functions. State elements, on the other hand, have a small number of very specific uses. These are circuits that remember their input signal values.

> **Tip:** Registers can be used to control the flow of signals between combination logic circuits.
>
> The accumulator example in this section should convince you that there are places where state elements are necessary for correct circuit function.
>
> Nevertheless, introducing state elements will impact how much can occur in a given clock period. We discuss this below.
>

> **Tip:** Registers can be used to increase the achievable clock frequency.
>
> With the concept of pipeline registers, we can add registers to a circuit to actually improve performance. We discuss this idea in the [next section](#learning-outcomes-4).

### Accumulator Example

Consider the design of a circuit whose job is to form the sum of a list of integers, $X_0, X_1, X_2, \dots, X_{n-1}$. Assume that some other circuit applies the numbers from the list one at a time—one per clock cycle. Below is a graphical depiction of an abstraction of our circuit used to form the sum–we’ll call the block "sum". The $X$ values are applied, one per cycle, and after  $n$ cycles the sum is present at the output, S.

![Abstract accumulator box symbol with inputs x_i applied and accumulated in sum S, available after n clock cycles.](/learn/cs61c/assets/sds-state-accumulator-block.webp)

*Block diagram for accumulator.*

What should we put inside the sum block to achieve the desired function? Obviously the circuit involves an adder. Also, on each step we need to take the current sum and pass it back to the adder so that it can add another X value to it.

#### Strawman: Unstable Circuit

fig-accumulator-circuit-unstable is our first try:

![Strawman adder with its sum output fed straight back to the adder input, lacking a register so the sum races and over-counts within one cycle.](/learn/cs61c/assets/sds-state-accumulator-circuit-unstable.webp)

*Circuit diagram for accumulator.*

Let’s examine the operation of this circuit in detail to see if it does the job. Assume that $S$ begins at $0$. We then apply $X_0$. After a short delay (the adder propagation delay, $\tau_{add}$)  $S$ will change to $X_0$. Then after another $\tau_{add}$ of delay, S will change to $X_0 + X_0$, then after another $\tau_{add}$ of delay, S will change to $X_0 + X_0 + X_0$, etc. Because $\tau_{add}$ is typically less than the clock period, **all of these adds of $X_0$ will
happen before $X_1$ is applied.**

This is clearly not the correct operation of "sum". The circuit is out of control! We need some way to control the computation, **one step at a time**.

#### Use a Register

The way to control the computation is to put a register in the **feedback path** (the connection from the output of the adder to its input), as shown in fig-accumulator-circuit-register.

![Adder circuit with a feedback path through a clocked register with reset, holding the partial sum stable between X updates.](/learn/cs61c/assets/sds-state-accumulator-circuit-register.webp)

*Circuit diagram for accumulator with reset.*

The register holds the current value of $S$ while the next one is being formed. After we are happy with the next $S$, we load it into the register and apply the new $X$ value, then wait for a new $S$ to appear at the output of the adder. The process is repeated for all $n$ $X$ values.

**Reset signals** are a common feature of register circuits. In the [circuit diagram](#use-a-register), this is the "reset" input signal to the register. This is a signal that can be used to clear the register value, and thus gives us a way to initialize the circuit.

> **Note:** More on Reset Signals
>
> The "reset" input to the register is a special input that clears the register so that it holds all 0’s.
>
> The most common type of reset input is a called a **synchronous reset**: If the reset input signal has the value 1 on the _rising edge_ of the clock signal, then the register is cleared, regardless of the value of the input D. In other words, the reset signal has priority over the data input and forces the register to all 0’s.

#### Waveform diagram

fig-accumulator-timing shows the waveforms demonstrating the **rough** operation of the [accumulator circuit](#use-a-register), for a few iterations. Results are generated nicely one at time. In this example, the register is used to hold up the transfer of data from
one place to another in the circuit.

The output of the circuit is labeled $S_i$, and the output of the register is labeled $S_{i-1}$ to remind us that the register delays the signal for 1 cycle. So if the output of the circuit is holding the result of the i{sup}`th` iteration, then the register holds the result of the (i − 1){sup}`th` iteration.

![Timing diagram with aligned waveforms for clock, input X, adder output S_i, and one-cycle-delayed register output S_i-1, showing one accumulation per period in this circuit.](/learn/cs61c/assets/sds-state-accumulator-timing.webp)

*Rough timing diagram for accumulator, now with the waveform for the register output $S_{i-1}$.*

> **Note:** Show explanation of fig-accumulator-timing
>
> Start by looking at the timing of the change on the output of the register $S_{i−1}$. This follows the positive-edge of the clock after a small delay (the clk-to-q time of the flip-flops used to implement the register). We assume that the input $X$ is applied at precisely the same time. The two values move through the adder together and after a small delay (the adder propagation delay $\tau_{add}$) a new result appears at the output of the adder, $S_i$. Then all is quiet until the rising edge of the clock. At that time the output value is transferred to the register and the whole process repeats.

#### Different signal arrival times

In practice $X_i$ may not necessarily arrive at the same time as the feedback value, $S_{i−1}$. The waveforms below in fig-accumulator-timing-realistic show $X$ arriving **a little bit later** than $S_{i−1}$.

![Similar accumulator timing diagram as the ideal case, but X switches slightly after S_i-1 so the adder output briefly becomes undefined while input is unstable, and then settles before the next sample edge.](/learn/cs61c/assets/sds-state-accumulator-timing-realistic.webp)

*Even though $X_i$ and $S_{i-1}$ arrive at different times to the accumulator, the clock period is long enough that $S_i$ is stable before the next rising edge of the clock.*

> **Note:** Show explanation of fig-accumulator-timing-realistic
> When the register first captures $X_0$, for a small time period the $X$ input still has $X_0$, therefore
> the adder begins to compute $X_0 + X_0$! However, this erroneous calculation is quickly aborted when the $X$ input changes to $X_1$. Unfortunately, the aborted computation will probably make it through the adder, creating a sort of instability at the output. However, the instability in $S_i$ has no effect on $S_{i−1}$, as it captures its value from $S_i$ before it goes bad.

As seen above, on each cycle there is a small time period where the adder has inconsistent inputs. This sort of arrival mismatch and subsequent output instability is common in many circuits. In properly designed circuits, this instability never happens around the rising-edge of the clock and therefore gets ignored by the registers and downstream circuitry.

### Computing Maximum Clock Frequency

Notice that the maximum clock frequency (minimum clock period) is limited by the propagation delay of the add/shift operation. If we try to make the clock period too short, then the add/shift logic
would not have sufficient time to generate its output and the output register would capture an incorrect value.

At the same time, we seek to create high-bandwidth circuits, which produce many outputs per second. We'd like to find an ideal balance between a high-frequency clock and stable outputs.

> **Tip:** The minimum clock period is the delay on the critical path.
>
> **Critical path of a circuit**: The path between input(s) and output(s) that incurs worst-case (maximum) delay. Typically this is determined by identifying the longest delay from any register (flip-flop) output to any register (flip-flop) input.

> **Tip:** The maximum clock frequency is the inverse of the minimum clock period.
>
> $T$ is clock period (in seconds, or nanoseconds), and $f$ is clock frequency (in cycles/second, or s{sup}`-1`, or Hz, or GHz). 
>
> Relationship: $f = 1/T$.

fig-critical-path shows a typical circuit.

![Template register-to-register path: clk-to-q(blue arrow), combinational logic delay (pink arrow), and setup time (green arrow) budget show what factors in the path set the minimum clock period.](/learn/cs61c/assets/sds-state-critical-path.webp)

*To determine the minimum clock period, compute the delay on the critical path.*

In this circuit, the critical path is:

$$\text{critical path} = \text{clk-to-q delay} + \text{CL delay} + \text{setup time}$$

where clk-to-q delay and setup time are properties of the register (e.g., internal flip flops), and CL delay is the delay through the combinational logic block.

> **Tip:** Quick Check
>
> What is the maximum clock frequency for the circuit shown in fig-critical-path-practice?
>
> * **A.** 5 GHz
> * **B.** 200 MHz
> * **C.** 500 MHz
> * **D.** 1/7 GHz
> * **E.** 1/6 GHz
> * **F.** Something else
>
> Assume all registers have 1 ns clk-to-q delay, setup time, and hold time; AND gates have 1 ns propagation delay; and all unconnected inputs come from registers.
>

![Practice combinational logic drawing with several 2-input AND gates and a flip-flop. The critical-path delay is currently unlabeled and left for an exercise.](/learn/cs61c/assets/sds-state-critical-path-practice.webp)

*Example circuit.*

> **Note:** Show Answer
>
> * **B.** 200 MHz
>
> The critical path is highlighted in fig-critical-path-answer.
>

![Same AND-chain circuit with the longest register-to-register critical path highlighted in yellow. This critical path passes through three of the four total AND gates.](/learn/cs61c/assets/sds-state-critical-path-answer.webp)

*Example circuit, with highlighted critical path.*

>
> $$
> \begin{align}
> \text{critical path}
>   &= \text{clk-to-q delay} + \text{delay of 3 AND gates} + \text{setup time} \\
>   &= 1 \text{ns} + 3 \text{ns} + 1 \text{ns} \\
>   &= 5 \text{ns}
> \end{align}
> $$
>
> The minimum clock period is 5 ns = $10^{-9}$ seconds per cycle. The maximum frequency is therefore $1/(5 \times 10^{-9} \text{s}) = (0.2 \times 10^9) \text{s}^{-1} = (200 \times 10^6) \text{Hz}$, or 200 MHz.
>

### Hold Time Violations

Above, the critical path determines the maximum clock frequency we can use to ensure a stable input to our register elements. We next present a different problem: **hold time violations**.

Recall from [earlier](#learning-outcomes-1) that the **hold time** is the duration during which a register's input d must be stable _after_ the rising edge of the clock. There are some cases where data propagates through the circuit so fast that the input to registers becomes unstable during the hold time.

While rare[^hold-time-violation], this may occur if the _best-case_ delay between clocked elements is _shorter_ than the hold time. To mitigate this, we could add arbitrary delay to the circuit's combinational logic to increase the best-case delay.

[^hold-time-violation]: See the relevant footnote in a [previous section](#learning-outcomes-1).

## Finite State Machines

### Learning Outcomes

* Define the components of a Finite State Machine (FSM).
* Describe how circuits can be represented as FSMs.
* Describe how FSMs transition between states.
* Express an example sequence detector circuit as a waveform diagram, FSM, truth table, and circuit.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 15.5 - State, State Machines: Finite State Machines" <https://www.youtube.com/embed/zVilpcMgdf0>

>

Finite State Machines (FSMs)[^state-handout] are a useful abstraction for many types of computing tasks. These show up in many areas of computer science and are often used in hardware design. As an example, for a hardware controlled cache in a processor design, a FSM would be used to control the set of actions associated with servicing loads and stores from the processor. It would go through a series of "states" as it responds to requests from the processor, as times needing to access main memory and put new data into the cache. We can imagine describing the cache behavior as an algorithm or program, and this algorithm would be implemented in hardware with a FSM!

[^state-handout]: These notes are adapted from Professor John Wawrzynek's notes: [State Handout](https://github.com/61c-teach/course-notes/blob/main/content/resources/state.pdf).

### Finite State Machines

A FSM has a set of **inputs**, a set of **outputs**, and a finite collection of **states**. At any point in time, the machine is in one of the states. Each state can have one or more arcs that takes the machine from the current state to a new state when certain input values appear. Output values are associated with arcs, meaning that when a machine leaves a state, it can change its output value, depending on which new state it is transitioning to and which input value was seen. FSM states are given unique names and, by convention, arcs are labeled with their associated input and output values as seen in fig-fsm.

![Three-state bubble-and-arc diagram with bidirectional moves between states and a self-loop on the middle state.](/learn/cs61c/assets/sds-state-fsm.webp)

*Three state FSM diagram with transition arcs and a self-loop.*

> **Note:** What is a "self-loop"?
>
> Self-loops are FSM arcs that represent no change in state (see State 2 in fig-fsm). These arcs indicate that a certain input, associated with that arc, did not change the machine's current state. However, these self-loop arcs can still be associated with a change in output value.

### Example: Three One's

Given combinational logic circuits and registers, FSMs can be implemented in hardware. As an example, let's consider a small circuit that is used to detect the occurrence of three 1's in a row in an input sequence of bits.

#### Waveform Diagram

In this circuit, we assume single bit values are applied one per cycle to the input of the FSM, as shown in the timing diagram in fig-three1s-timing. On the cycle when the third 1 of a string of three 1's appears at the input of the FSM, the machine's output changes to a 1 for one cycle. After, the output returns to 0 until the FSM detects another string of three 1's.

![Timing diagram for input and output of a sequence detector FSM where the output asserts for one cycle when the third consecutive one arrives in the input.](/learn/cs61c/assets/sds-state-three1s-timing.webp)

*Input and output timing diagram for a circuit detecting three sequential 1 bits.*

#### Finite State Machine

To design the FSM for this example circuit, we start by drawing the state diagram. 

* The `S0` state is the state the machine is in when it begins counting 1's. This occurs both at the beginning of the sequence, and every time the machine resets and begins looking for a sequence of three 1's again.
* The `S1` state is the state the machine is in when it has seen one `1`.
* The `S2` state is the state the machine is in when it has seen two sequential `1` bits.

In state `S0`, if the machine sees a `1`, it transitions to state `S1` with `0` output. If the machine sees a `0`, there is a self-loop and it remains in `S0` with `0` output.

In state `S1`, if the machine sees a `1`, the output still remains `0` and the machine transitions to state `S2`. If the machine sees a `0`, it resets, returning to state `S0` with `0` output.

In state `S2`, if the machine sees another `1`, then the output is changed to a `1` and the machine resets, returning to state `S0`. If the machine is in state `S2` and it sees a `0`, then the output remains `0` and the machine resets, returning to state `S0`.

Using the states and state transitions identified above, we can draw the FSM state diagram (fig-three1s-fsm) with labeled states and labeled transition arcs.

![Finite state machine diagram with states S0, S1, and S2 counting run length of input ones, resetting on an input zero, and setting the output high for one cycle when leaving state S2.](/learn/cs61c/assets/sds-state-three1s-fsm.webp)

*Complete FSM state diagram for three-state circuit detecting three sequential `1` bits.*

#### Truth Table

Using the FSM state diagram we drew above (fig-three1s-fsm), we can now construct a truth table for our example circuit. To map our state diagram to the truth table, we use the bit patterns `00`, `01`, and `10`, for states `S0`, `S1`, and `S2`, respectively.

The left half of the table shows the present state (PS), also called the current state, and the input value. The right half of the table shows the resulting next state (NS) and output value. tab-three1s-tt shows the truth table for our example sequence detecting circuit.

| PS | INPUT | NS | OUTPUT |
| :--- | :--- | :--- | :--- |
| `00` | `0` | `00` | `0` |
| `00` | `1` | `01` | `0` |
| `01` | `0` | `00` | `0` |
| `01` | `1` | `10` | `0` |
| `10` | `0` | `00` | `0` |
| `10` | `1` | `00` | `1` |

#### Circuit

In the hardware implementation of a FSM, we assume that the state transitions are controlled by the clock. 

On each clock cycle, the machine:

1. Checks the inputs
2. Transitions to a new state
3. Produces a new output

In order to do these steps, we need a register (fig-three1s-reg) to hold the current state of the machine. We assign a unique bit pattern, as in the truth table, for each of the states in the state diagram. The register can then keep track of which state the machine is currently in by holding the bit pattern corresponding to the particular state.

Next, we need to design a circuit that implements a function to map the input and present state to the next state and output, as outlined in the truth table in tab-three1s-tt. We can use a combinational logic circuit (fig-three1s-cl) since this circuit doesn't need to remember anything on its own.

![Present-state register block holding encoded state bits with clocked update for the sequence detector.](/learn/cs61c/assets/sds-state-three1s-register.webp)

*1. Register design for present state (PS).*

![Combinational logic block mapping present state and external input to next-state bits and output.](/learn/cs61c/assets/sds-state-three1s-cl.webp)

*2. CL design for PS/INPUT $\rightarrow$ NS/OUTPUT.*

Recall that input bits are applied to the FSM one per clock cycle. Therefore, we want to force a state transition on each clock cycle and can put the combinational logic block in a loop with the state register as shown in fig-three1s-circuit.

![Closed-loop datapath where the state register feeds the next-state logic, and whose output loops back to the register inputs with a common clock.](/learn/cs61c/assets/sds-state-three1s-circuit.webp)

*State register and combinational logic implementation of example sequence detector circuit.*

On each clock cycle, the combinational logic block looks at the present state and input value to produce the bit pattern for the next state and value of the output (`0` or `1`). On the rising edge of the clock, the new state value is captured by the register and the process starts again.

> **Note:** What's inside the CL block?
>
> CL blocks contain the combinational logic needed to implement the circuit's truth table. In most cases, we use a collection of logic gates to implement any CL function. In CS 61C, we use these logic gates as the basic building blocks for our circuits!
>
> The CL for this example sequence detector circuit is shown in fig-three1s-cl-gates.
>
> See [Logic Gates](/courses/cs61c/learn/lec17#learning-outcomes) and [Boolean Algebra](/courses/cs61c/learn/lec17#learning-outcomes-1) for more details on the common gates and how to translate a truth table into combinational logic!
>

![Gate-level schematic for next-state and output logic derived from the three-ones sequence detector truth table.](/learn/cs61c/assets/sds-state-three1s-cl-gates.webp)

*Combinational logic for example sequence detector circuit.*

## Pipelining for Performance

> **Note:** This content is out of scope for the midterm exam.
>
> This content is covered when we discuss pipelining in the [five-stage RISC-V datapath](/courses/cs61c/learn/lec23#learning-outcomes-2).

### Learning Outcomes

* Explain how registers can be used to improve **throughput** performance of a circuit.
* Compare how input data is fed through a *pipelined* circuit and a *non-pipelined* circuit.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 15.4 - State, State Machines: Pipelining for Performance" <https://www.youtube.com/embed/fxjbBygDzBo>

>

In a [previous section](#use-a-register), we saw an example of where a register was needed to ensure correct circuit behavior. Now, we'll see how registers can also be used to increase the achievable clock frequency and, thus, improve the performance of the circuit through pipelining [^state-handout].

[^state-handout]: These notes are adapted from Professor John Wawrzynek's notes: [State Handout](https://github.com/61c-teach/course-notes/blob/main/content/resources/state.pdf).

### Non-Pipelined Circuit

Suppose we had the need to cascade two combinational logic circuits, an adder and a shifter. The idea of this circuit is that, when input values arrive, they are added together and then shifted by some amount. We can imagine that this circuit composition is part of a processor. fig-non-pipelined-adder illustrates this example circuit on the left and timing diagram on the right.

![On the left, a non-pipelined-adder, comprised of a register, adder logic, shifter, and a second register. On the right, timing diagrams showing the common clock and how input and shifter output values change to result in one full add-then-shift completed per clock cycle.](/learn/cs61c/assets/sds-state-non-pipelined-adder.webp)

*Diagram of a *non-pipelined* add/shift circuit and the associated timing diagram.*

We assume that the input values come from a register (shown in fig-non-pipelined-adder as one combined register block) and the output goes into a register. On each clock cycle, we simultaneously capture a new pair of input values in the input register and the previous result in the output register. The waveforms for the operation of this circuit are shown on the right in fig-non-pipelined-adder. There is a delay of one clock cycle from input (output of the input register) to output (output of the output register $R_{i-1}$).

### Pipelined Circuit

The maximum clock frequency (minimum clock period) is limited by the propagation delay of the add/shift operation. If we try to make the clock period too short, then the add/shift logic would not have sufficient time to generate its output. Consequently, the output register would capture an incorrect value.

If we felt that the clock period for the correctly functioning circuit was too long, we could choose to split up the add/shift operation into two cycles, performing the *add* operation on the first cycle and the *shift* operation on the second cycle. We can implement this idea by introducing a new register between the two blocks, as shown on the left in fig-pipelined-adder.

![On the left, a pipelined-adder, comprised of a register, adder logic, additional pipeline register, shifter, and a third register. On the right, timing diagrams showing the common clock and how inputs and all intermediate output values change to result in a two-stage overlap so each stage works every cycle at a shorter period.](/learn/cs61c/assets/sds-state-pipelined-adder.webp)

*Diagram of a *pipelined* add/shift circuit and the associated timing diagram.*

On each clock cycle, data moves from the output of `reg1`, through the adder, to the input of `reg2`, or moves from the output of `reg2`, through the shifter, to the input of `reg3`. Since the data no longer needs to move through both blocks in a single clock cycle, the clock frequency can be increased. The waveforms for this pipelined add/shift operation are shown on the right in fig-pipelined-adder.

> **Note:** Can this circuit take new input values on each clock cycle?
>
> **Yes!** An interesting observation about this new pipelined circuit is that, after the data moves through the adder and gets captured in `reg2`, on the next clock cycle, when the data moves into the shifter, new data can simultaneously move into the adder since the adder is now free. Therefore, new input data values can be fed into the circuit on each clock cycle.

### Adding Registers to Improve Performance

As illustrated by the equations below, there will now be a **two** clock cycle delay from the insertion of a set of data into the circuit until when it appears at the output. However, the new clock period is shorter, so in absolute time, the delay from data insertion until output (i.e., **latency**) is not significantly worse. More importantly, because of the transformation and the new higher clock rate, results will be generated at a higher rate (more outputs per second, i.e., **throughput**).

$$
\begin{aligned}
\text{Critical path delay} &= t_{\texttt{clk-to-q}} + t_{\texttt{add}} + t_{\texttt{shift}} + t_{\texttt{setup}} \\
\text{latency} &= t_{\texttt{clk-to-q}} + t_{\texttt{add}} + t_{\texttt{shift}} + t_{\texttt{setup}} \\
\end{aligned}
$$

$$
\begin{aligned}
\text{Critical path delay} &= \max \{ t_{\texttt{clk-to-q}} + t_{\texttt{add}} + t_{\texttt{setup}}, t_{\texttt{clk-to-q}} + t_{\texttt{shift}} + t_{\texttt{setup}} \} \\
\\
\text{Latency} &= t_{\texttt{clk-to-q}} + t_{\texttt{add}} + t_{\texttt{setup}} + t_{\texttt{clk-to-q}} + t_{\texttt{shift}} + t_{\texttt{setup}}
\end{aligned}
$$

Pipelining is a good transformation if you are evaluating on results/time, or **throughput**. If you are more interested in **latency** (or delay) for any one set of input values, then this transformation is less ideal.

<!-- ## Visuals

:::{figure} #fig-general-model-sds
:width: 100%
:alt: "Synchronous system sketch: combinational logic blocks interleaved with registers, optional feedback, and a clock distribution that connects only to register clock pins."

General model for SDS. @fig-general-model-sds in [a previous section](#learning-outcomes).
:::

:::{figure} images/general-model-sds-pipeline.png
:label: fig-general-model-pipeline
:width: 100%
:alt: "Same SDS structure with extra pipeline registers slicing long combinational paths to raise clock frequency."

Example diagram of pipelined general SDS model.
::: -->

## Summary

### And in Conclusion$\dots$

A **finite state machine** is a type of simple automaton where the next state and output depend only on the current state and input. Each state is represented by a circle, and every proper finite state machine has a starting state, signified either with the label “Start” or a single arrow leading into it. Each transition between states is labeled [input]/[output].

For example, fig-disc8-fsm below is a finite state machine with two states (0 and 1). It outputs 1 when the state
changes, and 0 when the state stays the same.

The machine starts in state 0. When the input is 0, it stays in its current state and outputs 0. When the input is 1, it switches to the other state and outputs 1. When in state 1, the machine behaves the same way: it stays in state 1 and outputs 0 when the
input is 0, and switches back to state 0 with an output of 1 when the input is 1.

![Two-state machine with state bubbles 0 and 1: input 0 in either state creates a self-loop with output 0, where input 1 in either state changes state and results in output 1. A start state is labeled to the left and points immediately to state 0.](/learn/cs61c/assets/sds-state-FSM_Precheck_Disc8.webp)

*FSM diagram for the description above.*

With combinational logic and registers, any FSM can be implemented in hardware!

The input to the register has to be stable for a certain amount of time around the rising edge of the clock for the input to be sampled accurately. The amount of time before the rising edge the input must be stable is called the **setup time**, and the time after the rising edge the input must be stable is called the **hold time**. Hold time is generally included in clk-to-q delay, so clk-to-q time will usually be greater than or equal to hold time.

Logically, the fact that clk-to-q ≥ hold time makes sense since it only takes clk-to-q seconds to copy the value over, so there’s no need to have the value fed into the register for any longer. Examine the register circuit in fig-reg-circuit-ex-disc8 and assume **setup** time of 2.5ps, **hold** time of 1.5ps, and a **clk-to-q** time of 1.5ps. The clock signal has a period of 13ps.

![Register block diagram on the left beside a waveform timing diagram with clock, data, and output waves showing setup, hold, and clk-to-q times. The timing diagram also depicts a shaded unstable interval until after the clk-to-q time of the first rising clock edge (when the first output stabilizes).](/learn/cs61c/assets/sds-state-register_circuit_example.webp)

*Example register circuit with timing diagram.*

Notice that the value of the output in the diagram doesn’t change immediately after the rising edge of the clock. Until enough time has passed for the output to reflect the input, the value held by the output is garbage; this is represented by the shaded gray part of the output graph. Clock cycle time must be small enough that inputs to registers don’t change within the hold time and large enough to account for clk-to-q times, setup times, and combinational logic delays.

A few important SDS relationships are below:

$$\tau_{\text{critical path delay}} = \tau_{\text{clk-to-q}} + \tau_{\text{combinational logic delay}} + \tau_{\text{setup time}}$$

where $\tau_{\text{combinational logic delay}}$ is the maximum combinational logic delay for any register $\rightarrow$ register
path in the circuit. The path with the maximum delay is called the **critical path**

Additionally, circuits must satisfy hold-time constraints because hold times may be violated if
data propagates too quickly:

$$\tau_{\text{clk-to-q}} + \tau_{\text{smallest combinational delay}} \geq \tau_{\text{hold time}}$$

### Textbook Readings

P&H A.3-A.6

### Additional References

* [Intro to SDS Handout](https://github.com/61c-teach/course-notes/blob/main/content/resources/sds.pdf) - Clocks, Delay
* [State Handout](https://github.com/61c-teach/course-notes/blob/main/content/resources/state.pdf) - Registers, FSMs

### Exercises

Check your knowledge!

#### Conceptual Review

**Official exercise (think it through yourself first, then expand the solution to compare)**

1. **True/False**: Register "clk-to-q" delay is the time between the rising edge of the clock signal and the register's hold time.

<details>
<summary>Solution (official)</summary>

**False.** "clk-to-q" delay is the time between the rising edge of the clock signal and the time it takes for the register’s output to reflect the new input.

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

2. **True/False**: State elements only update their output on the rising edge of the clock, even if the inputs change between clock rising edges.

<details>
<summary>Official Solution</summary>

**True.** State elements will update their output on the rising edge of the clock signal. Between rising edges, the state element’s output will remain constant regardless of the inputs.

</details>