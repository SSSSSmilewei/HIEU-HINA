> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Data Multiplexors

### Learning Outcomes

* Draw an n-bit wide, k-to-1 mux circuit.
* Explain how the mux uses its control signal to select its output from a set of data inputs.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 17.1 - Combinational Logic Blocks: Data Multiplexors" <https://www.youtube.com/embed/iaJVhHQN0ys>

>

Last time we saw how to represent and design **combinational logic blocks**. In this section we will study a few special logic blocks; data multiplexors, an adder/subtractor circuit, and an arithmetic/logic unit.

### The Mux

A data **multiplexor**, commonly called a **mux** or a **selector**, is a circuit that selects its output value from a set of input values. Below are two mux circuits.

![1-bit 2-to-1 multiplexer symbol with data inputs a and b, select input s, and output y.](https://notes.cs61c.org/content/sds-blocks/images/mux-2.png)

*A 1-bit wide, 2-to-1 MUX.*

![n-bit 2-to-1 multiplexer symbol with n-bit inputs A and B, 1-bit select s, and n-bit output Y.](https://notes.cs61c.org/content/sds-blocks/images/mux-n.png)

*An n-bit wide, 2-to-1 MUX.*

Both of these muxes have two **data** inputs and one output. Additionally, each mux has a special **control signal** labeled s, for **select**. The s signal is also input, but it is used to control which of the two input values is directed to the output.

fig-mux-2 shows a **1-bit wide**, **2-to-1** mux circuit:

* 2-to-1 because it takes two data inputs `a` and `b` and outputs one of them.
* It is 1 bit wide because all data signals (`a` and `b`) are 1 bit in width.
* Notice, however, that the `s` signal is a single bit wide. This is because it must choose between the 2 inputs.

fig-mux-n shows an **n-bit wide**, **2-to-1** mux circuit:

* 2-to-1 because it takes two data inputs `A` and `B` and outputs one of them.
* It is n bits wide because all data signals (`A` and `B`) are n bits in width.
* The `s` signal is still a single bit wide because it must choose between the 2 inputs.

The function of, say, the [1-bit wide 2-to-1 mux](#fig-mux-2) can be described with two rules:

$$
\texttt{y} = 
\begin{cases}
\texttt{a} & \text{when } \texttt{s} = 0 \\
\texttt{b} & \text{when } \texttt{s} = 1 \\
\end{cases}
$$

To remind us of which value of s corresponds to which input, within the mux symbol we commonly label each input with its corresponding s value.

> **Tip:** Use muxes to select data!
> A mux is used whenever a circuit must choose data from multiple sources.
>
> An n-bit wide N-to-1 MUX has N data inputs, 1 control input, and 1 output. The control input S selects between the other N inputs.
>

> **Tip:** Quick Check: Fill in the blanks
>
> > A 32-bit wide 4-to-1 MUX selects between `__(1)__` input signals, each of which is `__(2)__` bits wide. This mux circuit has `__(3)__` selector bits.
>

> **Note:** Show Answer
>

![32-bit 4-to-1 mux block with four 32-bit data inputs A, B, C, D, a 2-bit select S, and a single n-bit output Y.](https://notes.cs61c.org/content/sds-blocks/images/mux-4.png)

*32-bit 4-to-1 mux circuit.*

>
> 1. 4 input signals
> 2. 32 bits wide
> 3. 2 selector bits
>

Muxes find common use within the design of microprocessors, e.g., those that implement RISC-V.

### MUX: Implementation

In most applications, you will have access to a mux; you will not need to build your own from scratch. Nevertheless, it is good to remember that like all combinational logic blocks, the function of muxes can be described using a truth table and thereby implemented as a logic gate circuit.

#### 1-bit wide, 2-to-1 MUX

How do we implement the mux in fig-mux-2, discussed above?

This circuit can be expressed in Boolean algebra:

$$ y = \overline{s} a + s b $$

Expand the dropdown items below to show the gate circuit and derive the above expression.

> **Note:** Show Gate Diagram
>
> fig-mux-2-circuit shows the gate diagram for a 1-bit wide, 2-to-1 mux with inputs `a` and `b` and output `c`. Below, $c = \overline{s} a + s b$.
>

![Gate-level 1-bit 2-to-1 mux implementing c equals (not s and a) OR (s and b).](https://notes.cs61c.org/content/sds-blocks/images/mux-2-circuit.png)

*Gate diagram for a 1-bit wide, 2-to-1 mux.*

> **Note:** Show Truth Table
>
>
> | s | ab | y |
> | :--: | :--: | :--: |
> | 0 | 00 | 0 |
> | 0 | 01 | 0 |
> | 0 | 10 | 1 |
> | 0 | 11 | 1 |
> | 1 | 00 | 0 |
> | 1 | 01 | 1 |
> | 1 | 10 | 0 |
> | 1 | 11 | 1 |
>
>

> **Note:** Show Boolean Algebra Explanation
>
> To come up with the logic equation and the associated gate-level circuit diagram we can apply
> the technique that we studied [last chapter](#sec-boolean-algebra). We write the sum-of-products canonical form and simplify through algebraic manipulation:
>
$$
\begin{aligned}
     c 
     &= \overline{s} a \overline{b} + \overline{s} a b + s \overline{a} b + sab && \text{Sum of Products} \\
     &= \overline{s} (a \overline{b} + ab) + s (\overline{a} b + ab) && \text{Distributive Property} \\
     &= \overline{s} (a (\overline{b} + b)) + s ((\overline{a} + a) b) && \text{Distributive Property} \\
     &= \overline{s} (a \cdot 1) + s (1 \cdot b) && \text{Inverse (OR)} \\
     &= \overline{s} a + sb && \text{Identity (AND)} \\
\end{aligned}
$$
>
> Intuitively this result makes sense; When the control input, `s`, is a `0`, the expression on the right-hand side of the expression reduces to `a`, and when it is a `1`, the expression reduces to `b`.

#### 1-bit wide 4-to-1 mux

Often times we find the need to extend the number of data inputs of a multiplexor. For instance consider a 4-to-1 multiplexor in fig-mux-4-bits:

![1-bit 4-to-1 mux symbol with inputs a through d, select bits s1 s0, and 1-bit output e.](https://notes.cs61c.org/content/sds-blocks/images/mux-4-bits.png)

*A 1-bit wide 4-to-1 MUX.*

fig-mux-4-block shows how this larger mux can be formed by wiring together smaller MUXes.

![4-to-1 mux built from three 2-to-1 muxes. Initially, two 2-to-1 muxes are selected with select bit s0, and the outputs feed the third 2-to-1 mux that uses select bit s1 to get the final resulting output e.](https://notes.cs61c.org/content/sds-blocks/images/mux-4-block.png)

*4-to-1 multiplexor (MUX) circuit diagram.*

This circuit design leverages the hierarchical nature of multiplexing. The first layer of muxes uses the $s_0$ input to narrow the four inputs down to two, then the second layer uses $s_1$ to choose the final output.

> **Note:** Show Boolean Algebra Approach
>
$$
\texttt{e} = 
\begin{cases}
\texttt{a} & \text{when } \texttt{S} = 00 \\
\texttt{b} & \text{when } \texttt{S} = 01 \\
\texttt{c} & \text{when } \texttt{S} = 10 \\
\texttt{d} & \text{when } \texttt{S} = 11 \\
\end{cases}
$$
>
> An alternate approach could start by enumerating the truth-
> table—in this case the function has 4 single bit data inputs and one 2-bit wide control input, for a total of 6 single bit inputs. The truth table would have $2^6 = 64$ rows. Certainly, a feasible approach. If we were to do this, we would end up with the following logic equation:
>
> $$e = \overline{s_1 s_0} a
>      + \overline{s_1} s_0 b
>      + s_1 \overline{s_0} c
>      + s_1 s_0 d$$
>

## Adder/Subtractor

### Learning Outcomes

* Implement an n-bit adder as a cascade of 1-bit adders.
* Recall that XOR is a conditional inverter and can be used with SUB to augment the adder block into an adder/subtractor block.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 17.3 - Combinational Logic Blocks: Adder/Subtractor" <https://www.youtube.com/embed/NkgFywLV65U>

>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 17.4 - Combinational Logic Blocks: Subtractor Design" <https://www.youtube.com/embed/QFPvVUKTCFk>

>

fig-add-sub-block shows the add/subtract block used in our [basic ALU](#sec-alu):

![Adder-subtractor block with 32-bit inputs A and B, control signal SUB, 32-bit output Y, and overflow flag.](https://notes.cs61c.org/content/sds-blocks/images/adder-sub-block.png)

*Adder/Subtractor block.*

This single circuit is capable of addition and subtraction:

* two 32-bit wide data inputs `A` and `B`
* a 1-bit wide control input `SUB`.
* a 32-bit wide data output `Y`
* a 1-bit wide output `overflow`.

When SUB=1, the circuit performs the subtraction `A - B`. When SUB=0 the circuit performs the addition `A + B`.

The "special" output, labeled **overflow** signals for [integer overflow](#sec-integer-overflow). Upon performing an addition or subtraction, this output will be a 1 if the result is too large to fit in 32 bits. We return to this fact [later](#sec-adder-overflow).

To design our adder/subtractor circuit, we will start out by studying the design of an adder circuit, then later augment it to also perform subtraction.

### Cascading Intuition

One strawman[^strawman] method for arriving at the detailed gate-level circuit for the adder would be to follow the procedure we learned in the previous chapter[^cl-practice]. Unfortunately, that technique is only effective for very narrow adders (e.g., 1-bit or 2-bit wide), because the size of the truth table is too large for wider adders.

Therefore, we turn to **modular design**: Find a way to break the design up into smaller more manageable pieces. We will design the smaller
pieces individually, then wire them together to create the entire wide adder.

[^strawman]: Wikipedia: [Straw Man](https://en.wikipedia.org/wiki/Straw_man)
[^cl-practice]: As discussed in the [previous chapter](#sec-cl-practice): Start with a truth table, write the canonical Boolean equation, then simplify.

> **Note:** Cascade 1-bit adders
> Instead of computing canonical form for a truth table, deconstruct an n-bit adder into a **cascade** of 1-bit adders.
>
> **Long-hand addition** gives us a good guide on how to break up the adder into pieces.

Consider adding two 4-bit numbers `A`= a<sub>3</sub>a<sub>2</sub>a<sub>1</sub>a<sub>0</sub> and `B`= b<sub>3</sub>b<sub>2</sub>b<sub>1</sub>b<sub>0</sub>:

$$
\begin{array}{c c c c c}
    & \texttt{c}_{\texttt{3}} & \texttt{c}_{\texttt{2}} & \texttt{c}_{\texttt{1}} & \\
    & \texttt{a}_{\texttt{3}} & \texttt{a}_{\texttt{2}} & \texttt{a}_{\texttt{1}} & \texttt{a}_{\texttt{0}} \\
    + & \texttt{b}_{\texttt{3}} & \texttt{b}_{\texttt{2}} & \texttt{b}_{\texttt{1}} & \texttt{b}_{\texttt{0}} \\
    \hline
    & \texttt{y}_{\texttt{3}} & \texttt{y}_{\texttt{2}} & \texttt{y}_{\texttt{1}} & \texttt{y}_{\texttt{0}}
\end{array}
$$

Example, where `A` is `1011` and `B` is `0001`:

$$
\begin{array}{c c c c c}
    & \texttt{0} & \texttt{1} & \texttt{1} & \\
    & \texttt{1} & \texttt{0} & \texttt{1} & \texttt{1} \\
    + & \texttt{0} & \texttt{0} & \texttt{0} & \texttt{1} \\
    \hline
    & \texttt{1} & \texttt{1} & \texttt{0} & \texttt{0}
\end{array}
$$

> **Note:** Explanation
>
> When we add by hand:
>
> * Begin by adding together the two least significant bits of A and B, a<sub>0</sub> and b<sub>0</sub>, respectively (call this the zero-th spot). From that addition, we generate a **result bit**, y<sub>0</sub>, and possibly a **carry out** bit c<sub>1</sub>.
> * Then we move over to the next more significant column (the first spot), adding the **carry in** bit c<sub>1</sub> from the previous stage along with the next two bits of `A` and `B`, a<sub>1</sub> and b<sub>1</sub>, respectively.
> * We then continue the process by moving left one column at a time until we have finished all n columns. In Equation eq-add-4, n is 4.

### 1-bit Adder

Addition in the i<sup>th</sup> spot produces two outputs:

* **Result bit**, i.e., y<sub>i</sub>
* **Carry bit** (e.g., c<sub>i+1</sub> which feeds into the addition in the (i+1)<sup>th</sup> spot addition. We name a carry bit according to the stage to which it is an input.

#### Zero-th spot

We build our intuition for implementing a 1-bit adder by considering the adder in the zero-th spot (least significant stage). This computes the least significant result bit, $\texttt{y}_{\texttt{0}}$, and the **carry-out** bit of the least significant stage, $\texttt{c}_{\texttt{1}}$.

![1-bit adder block demonstrating a single bit-wise addition between a0 and b0, producing output y0 and carry bit c1 to be included in the next single bit addition. The left depicts the fully written 4-bit addition between 4-bit a and 4-bit b, resulting in 4-bit y. There is no carry-in bit in this first single-bit addition between a0 and b0.](https://notes.cs61c.org/content/sds-blocks/images/adder-1-zero.png)

*1-bit adder in zero-th spot, _without_ carry-in bit.*

By inspection of the truth table in tab-adder-1-zero, we can directly write the logic equations for this stage[^xor-and].

[^xor-and]: `^`: XOR, `&`: AND

| $\texttt{a}_{\texttt{0}}$ | $\texttt{b}_{\texttt{0}}$ | $\texttt{y}_{\texttt{0}}$ | $\texttt{c}_{\texttt{1}}$ |
| :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |

$$
\begin{aligned}
\\ \\ \\
    \texttt{s}_{\texttt{0}} &= \texttt{a}_{\texttt{0}} \texttt{ \^ \ } \texttt{b}_{\texttt{0}} \\
    \texttt{c}_{\texttt{1}} &= \texttt{a}_{\texttt{0}} \texttt{ \& } \texttt{b}_{\texttt{0}}
\end{aligned}
$$

#### First spot

Next, consider the logic for the next significant stage (and all subsequent stages):

![Single bit addition between bit a1 and b1 with carry bit c1 from previous addition, and producing sum bit y1 and a second carry-out bit c2.](https://notes.cs61c.org/content/sds-blocks/images/adder-1-one.png)

*1-bit adder in first spot, _with_ carry-in bit.*

Even though the truth table is larger, the logic equations are still straightforward to write—at least, if we remember what we learned from previous sections.

| $\texttt{a}_{\texttt{1}}$ | $\texttt{b}_{\texttt{1}}$ | $\texttt{c}_{\texttt{1}}$ | $\texttt{y}_{\texttt{1}}$ | $\texttt{c}_{\texttt{2}}$ |
| :---: | :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 | 0 |
| 0 | 1 | 0 | 1 | 0 |
| 0 | 1 | 1 | 0 | 1 |
| 1 | 0 | 0 | 1 | 0 |
| 1 | 0 | 1 | 0 | 1 |
| 1 | 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 1 | 1 |

$$
\begin{aligned}
\\ \\ \\ \\ \\ 
\begin{aligned}
    \texttt{y}_{\texttt{1}} &= \texttt{XOR}(\texttt{a}_{\texttt{1}}, \texttt{b}_{\texttt{1}}, \texttt{c}_{\texttt{1}}) \\
    \texttt{c}_{\texttt{2}} &= \texttt{MAJ}(\texttt{a}_{\texttt{1}}, \texttt{b}_{\texttt{1}}, \texttt{c}_{\texttt{1}}) \\
    &= \texttt{a}_{\texttt{1}}\texttt{b}_{\texttt{1}} + \texttt{a}_{\texttt{1}}\texttt{c}_{\texttt{1}} + \texttt{b}_{\texttt{1}}\texttt{c}_{\texttt{1}}
\end{aligned}
\end{aligned}
$$

> **Tip:** Why does the truth table have 8 rows?
>
> The truth table now has
> 8 rows, because there are three inputs into this stage:
>
> * a bit from each of A and B, along with
> * the **carry-in** bit for this current stage, which is also the carry-out from the previous stage.

> **Tip:** Why XOR for result bit, and MAJ (Majority) for carry bit?
>
> By carefully inspecting the truth-table you will notice:
>
> * **Result bit** $\texttt{y}_{\texttt{1}}$: The sum output is the **XOR of the three inputs**. Recall that an [N-bit XOR](#sec-n-xor) is a 1 when the number of 1’s in the input is odd.
> * **Carry-out bit** $\texttt{c}_{\texttt{2}}$: The carry-out function is the **majority function**. Recall that a [3-way majority circuit](#sec-majority-circuit) is a 1 when the number of 1’s in its input is greater than the number of 0's.

#### General case

Let us finally consider the logic for the i<sup>th</sup> spot, where $i = 0, ..., n-1$ for an $n$-bit wide addition. We will encapsulate the operations of one stage, or column, of the add operation into a small block, shown in fig-adder-1-i:

![Generic depiction of the i-th full-adder block with inputs ai, bi, and carry bit ci, as well as outputs yi and c_i+1. This shows an intermediate single-bit adder step in a n-bit by n-bit summation.](https://notes.cs61c.org/content/sds-blocks/images/adder-1-i.png)

*1-bit adder in i<sup>th</sup> spot, _with_ carry-in bit.*

You can think of this block as a **1-bit adder**. It’s official name is a full-adder cell, but most people confuse this with an n-bit adder, which it certainly is not.

The 1-bit adder's gate-level circuit diagrams for its internals are in fig-adder-1-i-circuit. The logic equation can be pattern-matched from our earlier discussion and is Equation eq-adder-1-i.

![Gate-level full-adder implementation using XOR for the sum bit and combinational logic with 3 AND gates and an OR gate to calculate the carry-out bit.](https://notes.cs61c.org/content/sds-blocks/images/adder-1-i-circuit.png)

*1-bit-adder circuit.*

$$

\begin{aligned}
\\ \\ \\
\begin{aligned}
    \texttt{y}_{\texttt{i}} &= \texttt{XOR}(\texttt{a}_{\texttt{i}}, \texttt{b}_{\texttt{i}}, \texttt{c}_{\texttt{i}}) \\
    \texttt{c}_{\texttt{i+1}} &= \texttt{MAJ}(\texttt{a}_{\texttt{i}}, \texttt{b}_{\texttt{i}}, \texttt{c}_{\texttt{i}}) \\
    &= \texttt{a}_{\texttt{i}}\texttt{b}_{\texttt{i}} + \texttt{a}_{\texttt{i}}\texttt{c}_{\texttt{i}} + \texttt{b}_{\texttt{i}}\texttt{c}_{\texttt{i}}
\end{aligned}
\\ \\ \\
\end{aligned}
$$

> **Note:** What about the zero-th spot?
> We will not bother creating a special block for the first column of the adder, because anything it can do the 1-bit adder block can do as well. We just need to figure out where to attach the carry-in (i.e., $\texttt{c}_{\texttt{0}}$). More on this later.

### N-bit Adder

The next step in the design of our adder circuit is to wire together a collection of our 1-bit adders to create an **n-bit adder**. All we need to do is to wire the carry-out output of one stage into the carry-in input of the next, from least significant to most, as shown in fig-cascade-add:

![Ripple-carry n-bit adder made by cascading 1-bit adders from bit 0 to bit n-1, with an initial carry-in bit c0 tied low.](https://notes.cs61c.org/content/sds-blocks/images/cascade-add.png)

*(Incomplete) Cascading n-bit adder. The carry-in bit c<sub>0</sub> is set to GND, but the carry-out bit c<sub>n</sub> is currently unused.*

Inputs are applied at the top and _after some delay_, associated with the delay through the logic gates for the blocks, and the delay of the carry from stage to stage, the final result appears at the bottom.

**What to do with carry-in bit c<sub>0</sub>?** For the adder to produce the correct result, convince yourself that c<sub>0</sub> must be connected to a source of logic 0 (GND in the circuit). But we will find something more interesting to do for c<sub>0</sub> when we discuss the [subtractor](#sec-subtractor) below.

**What to do with carry-out bit c<sub>n</sub>?** The carry-out from the most significant stage, c<sub>n</sub>, can be used as the (n+1)<sup>th</sup> bit of the result (remember, adding two n-bit numbers could result in a (n+1)-bit result). However, in most uses for an adder, we must generate an n bit result. For instance, RV32I registers can only store 32 bits, so the result of the add instruction must be a 32-bit number. In this case, we must signal **overflow**, which we discuss next.

#### Overflow

As discussed in our initial [adder/subtractor design](#fig-add-sub-block), an overflow output must be generated to indicate when the result cannot fit into n bits. Recall from an [earlier section](#sec-integer-overflow) that overflow can occur when adding a pair of negative numbers or when adding a pair of positive numbers.

We can make the following observations about adds in this circuit. Remember, the most significant stage is the stage associated with the sign bit, i.e., stage n-1.

* If there was a **carry in** to the most significant stage, **but no carry out** of that stage, then A and B were both _positive_ and the result of the addition **overflowed**, erroneously generating a 1 in the sign bit position.
* If there was a **carry out** of the most significant stage, **but no carry in** to that stage, then A and B were both _negative_ and the result of addition **overflowed**.
* In all other cases, the value of the carry in to the most significant stage matches the carry out, and there was **no overflow**.

We demonstrate this intuition in fig-2bit-add-overflow-table for a 2-bit adder.

![Table diagram showing different outputs from 2-bit addition with varying carry-bits and signed interpretations, highlighting cases used to reason about overflow.](https://notes.cs61c.org/content/sds-blocks/images/2bit-add-overflow-table.png)

*2-bit adder overflow table diagram. The three highlighted additions overflow and produce incorrect results.*

> **Note:** Show Explanation of fig-2bit-add-overflow-table
>
> fig-2bit-add-overflow-overview provides a high-level idea of addition with 2-bit numbers `A` and `B`. Keep the integer wheel on the left in mind when adding integers.
>

![The left shows 2-bit signed addition outcomes on a value wheel, including wraparound behavior. The right shows a similar 2-bit signed addition table showing various output possibilities and their interpretations in decimal.](https://notes.cs61c.org/content/sds-blocks/images/2bit-add-overflow-overview.png)

*High-level 2-bit adder overflow table diagram.*

>
> Three overflow results are boxed in fig-2bit-add-overflow-table:
>
> * $1 + 1 = -2$, not $2$
> * $-2 + (-2) = 0$, not $-4$
> * $-1 + (-2) = 1$, not $-3$
>
> The original fig-2bit-add-overflow-table shows the bit patterns of these three additions (among others), resulting in the three observations in this section.
>
> Note it is still permissible to add operands with different signs. For example, $1 + (-2) = -1$ and $0 + 1 = 1$ do not produce overflow.
>

Based on these observations, we can design a simple circuit that generates the overflow output signal by **comparing** the carry-in and carry-out of stage n-1. A simple
circuit that indicates when two signals are different in value is the **XOR gate**.

$$ \texttt{overflow} = \texttt{c}_{\texttt{n}} XOR \texttt{c}_{\texttt{n-1}} $$

fig-cascade-add-overflow shows our full n-bit adder:

![Complete ripple-carry adder represented with sequential single-bit adder blocks for bits a0 and b0 through a_n-1 and b_n-1. Overflow detection is computed after the adder logic for bit a_n-1 and b_n-1 using an XOR gate with inputs c_n and c_n-1 from before the final adder block.](https://notes.cs61c.org/content/sds-blocks/images/cascade-add-overflow.png)

*Cascading n-bit adder with overflow.*

### Subtractor

We mentioned earlier that addition and subtraction are closely related, and therefore we would expect that their respective circuits are similar. We can therefore build on the addition circuit to integrate subtraction, thereby serving both purposes.

As discussed in our initial [adder/subtractor design](#fig-add-sub-block), a control bit SUB signals if the add/subtract block should perform subtraction. We note the following holds, due to two's complement:

* When SUB=0 the circuit performs the addition `A + B`.
* When SUB=1, the circuit performs the subtraction `A - B`. The following statements are equivalent:
  * Compute `A + (-B)`, where `B` is the two's complement.
  * Compute `A + ~B + 1`. This is the definition of two's complement: invert bits and add 1.

This last observation gives us a very clean way to augment our adder circuit to be a combined adder and subtractor:

1. Add 1 to the result.
1. Invert the bits of `B`.

> **Tip:** Wire SUB to c<sub>0</sub>
>
> We don’t really need a second adder to perform the +1, because we have the unused input c<sub>0</sub> (the carry in bit for the zero-th spot).
>
>   * When SUB=0, connect c<sub>0</sub> to 0.
>   * When SUB=1, connect c<sub>0</sub> to 1 to add an extra 1 in with the least significant column, achieving the extra +1. 
>
> In other words, wire SUB to c<sub>0</sub>.
>

> **Tip:** XOR SUB with the bits of B
> The other augmentation needed for subtraction is to invert all the bits of B before feeding them into the top of the adder. Of course, we want the inversion to be **conditional** on which operation we wish the circuit to perform: ADD or SUB.
>
> Once again, we turn to our old friend the XOR gate. If looked at the right way, an XOR gate is an conditional inverter (review your [properties of bitwise operations](#sec-bitwise-props)!).
>
> * If one of the inputs to an XOR gate is a 0, then the output takes on the value of the other input.
> * On the other hand, if one of the inputs to an XOR gate is a 1, then the other input passes through, **inverted**.
>
> We can therefore conditionally invert B, by passing each of its bits through an XOR gate with SUB on the way to the input of the adder!

The augmented adder design is shown below. When the input SUB is 1 the block performs subtraction, when SUB=0 the block performs addition.

![The same n-bit adder circuit with overflow detection, but now with subtractor design using XOR gates to conditionally invert B based on a control input SUB that is determining the initial carry-in bit c0.](https://notes.cs61c.org/content/sds-blocks/images/nbit-add-sub.png)

*N-bit adder/subtractor design circuit diagram.*

## Arithmetic Logic Unit

### Learning Outcomes

* Design a basic Arithmetic Logic Unit (ALU).
* Use mux circuits in the ALU.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 17.2 - Combinational Logic Blocks: ALU" <https://www.youtube.com/embed/oVc3yo3cZj8>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 17.4 - Combinational Logic Blocks: Subtractor Design" <https://www.youtube.com/embed/QFPvVUKTCFk>

>

Most processor implementations include a special combinational logic block called an arithmetic logic unit (ALU). In RISC-V, the ALU is used to compute the result in the R-type instructions, such as, `add`, `sub`, `and`, or `addi`, `ori`, etc.

### ALU Block

We are going to consider the design of a simpler version of the ALU than the one in our RISC-V processor. Ours will include only four basic functions:

* ADD
* SUB
* (bitwise) AND
* (bitwise) OR

This ALU is implemented as a combinational logic block in fig-alu:

* two 32-bit wide data inputs, `A` and `B`;
* a 32-bit wide data output, `R`; and
* a 2-bit wide control input, `S`

![Basic ALU block symbol with 32-bit inputs A and B, 2-bit control S, and 32-bit result R. The black-box ALU symbol can consist of operations such as add, subtract, and, or.](https://notes.cs61c.org/content/sds-blocks/images/alu.png)

*Basic ALU: ADD, SUB, AND, and OR*

> **Tip:** What is the input S to an ALU?
>
> S is a selector and is used to indicate which of the four possible operations the ALU is to perform (see [an earlier section](#sec-mux) on muxes). Typically, the S input will be controlled by the processor based on the operation of the instruction currently executing on the processor (for RISC-V R-type, the `func7` and `func3` fields).
>

In our basic ALU, S is used to select R as one of the four operations:

$$

\texttt{R} = 
\begin{cases}
\texttt{A + B} & \text{when } \texttt{S} = 00 \\
\texttt{A - B} & \text{when } \texttt{S} = 01 \\
\texttt{A \& B} & \text{when } \texttt{S} = 10 \\
\texttt{A | B} & \text{when } \texttt{S} = 11 \\
\end{cases}
$$

### ALU Circuit

The internal design of our simple ALU is shown in fig-alu-circuit:

![Internal ALU datapath showing AND, OR, and add-subtract blocks in parallel. A 4-to-1 mux selects the final 32-bit result from the outputs of the parallel logic blocks.](https://notes.cs61c.org/content/sds-blocks/images/simple-alu.png)

*Basic ALU circuit with three blocks (AND, OR, add/subtract) and a 4-to-1 mux.*

For our simple ALU we will need an add/subtract block, an AND block, and an OR block. Each of these blocks will take two 32-bit inputs and produce a 32-bit output. Read more about implementing these blocks [below](#sec-alu-internal).

> **Note:** More Explanation
>
> The high bit of `S` ($s_1$) and the low bit of `S` ($s_0$) are used to implement Equation eq-alu:
>
> * $s_1=0$: The add/subtract block
>   * $s_0=0$: Specify add; note that $s_0$ is therefore used for both the MUX and the add/subtract block.
>   * $s_0=1$: Specify subtract
> * $s_1=1$: One of the AND or OR blocks
>   * $s_0=0$: Specify AND
>   * $s_0=1$: Specify OR

> **Note:** In the ALU, all results are computed but exactly one is selected.
>
> A common way to implement an ALU is to provide an instance of a combinational logic block for each of the possible ALU functions. The inputs, A and B, get distributed to all the blocks, and the output of the
> proper block is selected with a mux.
>
> In this configuration, every function of the ALU is computed internally to the ALU on every cycle, but only one of the results is sent to the output.
>

#### Implementing the Internal Blocks

The logical operations as defined by the RISC-V ISA are bitwise operations.

* AND: $r_i$, is $a_i$ `&` $b_i$, for the $i$-th bits of the output `R`, `A`, and `B`, respectively. Perform this bitwise operation as a collection of 32 AND gates, where each AND gate is responsible for one of the 32 resultant bits.
* OR: Similarly, the OR block is a collection of 32 OR gates.
* The add/subtract block is a significantly more complex block than the AND or OR blocks; its design is the subject of the [next section](#sec-adder-subtractor). For now, we note that a subtractor circuit is very similar to an adder, hence why we provide a single circuit that is capable of either operation.

## Summary

### And in Conclusion$\dots$

* Use muxes to select among input
  * S input bits selects 2<sup>S</sup> inputs
  * Each input can be n-bits wide, indep of S
  * Can implement muxes hierarchically
* ALU can be implemented using a mux
  * Coupled with basic block elements
* N-bit adder-subtractor done using N 1-bit adders with XOR gates on input
  * XOR serves as conditional inverter

### Additional References

These notes would not be possible without Professor John Wawrzynek's CS 61C handouts:

* [Blocks Handout](https://inst.eecs.berkeley.edu/~cs61c/sp21/resources-pdfs/blocks.pdf)