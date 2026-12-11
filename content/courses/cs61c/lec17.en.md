> This page shows the original English text of the UC Berkeley CS61C course notes (Course Notes, 61c-teach/course-notes), assembled by our generation script in the official table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced by the HINA Association and spot-checked) is available via the language toggle or shown paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, linked from this entry. Official exercises and their official solutions (collapsed) are kept in the text—attempt each exercise before expanding its solution.

## Logic Gates

### Learning Outcomes

* Use truth tables to enumerate the input-output relationships of a basic logic gate and a combinational logic circuit.
* Describe the functionality of N-input logic gates (in particular, the 3-input XOR gate).

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 16.1 - Combinational Logic: Truth Tables" <https://www.youtube.com/embed/KOXgVikIYi4>

>

> **Note:** 🎥 Lecture Video
>
> 🎥 Official Lecture Video (YouTube): "[CS61C FA20] Lecture 16.2 - Combinational Logic: Logic Gates" <https://www.youtube.com/embed/vX8BhDk3qhc>

>

To design circuits that perform complex operations on binary signals, we must first define primitive operators called **logic gates**. Logic gates are
simple circuits (each with only a handful of transistors) that can be wired together to implement any combinational logic function. In CS 61C we consider logic gates to be primitive elements; they are the basic building blocks for our circuits.

The simplest logic gates are **binary** or **unary** operators that take as input one/two binary variables and output one binary value.

> **Note:** AND logic gate
>
>

*y = AND(a,b) = a & b 1. Function Definition*

>

![Truth table for two-input AND listing all combinations of inputs a and b with output y as reprinted from the combinational logic reference.](https://notes.cs61c.org/content/sds-combinational-logic/#tab-and)

*2. Truth Table*

>

![Cartoon AND gate symbol shaped like the letter D in AND, used as a mnemonic linking the gate outline to the word AND.](https://notes.cs61c.org/content/sds-combinational-logic/images/and-gate-mnemonic.png)

*3. Graphical Representation[^mnemonic] [^mnemonic]: Mnemonic: The AND gate is shaped like the "D" in AN**D**.*

>

![CMOS transistor-level schematic of a two-input AND gate showing complementary pull-up and pull-down networks that implement the AND truth function.](https://notes.cs61c.org/content/sds-combinational-logic/images/and-transistor.png)

*4. Transistor Circuit*

>
>
> Four different representations:
>
> 1. The function definition `y = AND(a, b)`. The second line uses the C bitwise operation `&`.
> 1. The truth table for `y = AND(a, b)`. Each row enumerates each input combination and the corresponding output value.
> 1. The logic gate symbol for AND, used as a graphical representation in digital circuit diagrams. 
> 1. CMOS transistor circuit for the AND logic gate.[^and-cmos]
>
> [^and-cmos]: Out of scope for this course, but those interested, [read more](https://electronics.stackexchange.com/a/226028) about AND.
>

### Common Logic Gates

Here are some common logic gates, many of which you have already seen as [C bitwise operations](#sec-c-bitwise-ops). For each we define its name, a graphical representation, and a truth table that defines its function.

<!-- begin grid -->

**[Gate]**

![Two-input AND gate symbol: flat left edge with inputs a and b, rounded right edge with output y.](https://notes.cs61c.org/content/sds-combinational-logic/images/and-gate.png)

**[Truth Table]**

![Truth table for two-input AND with rows for each binary pattern of a and b and the resulting output y.](https://notes.cs61c.org/content/sds-combinational-logic/#tab-and)

**[Gate]**

![Two-input OR gate symbol: curved input edge with inputs a and b, pointed output edge with output y.](https://notes.cs61c.org/content/sds-combinational-logic/images/or-gate.png)

**[Truth Table]**

![Truth table for two-input OR with rows for each binary pattern of a and b and the resulting output y.](https://notes.cs61c.org/content/sds-combinational-logic/#tab-or)

**[Gate]**

![NOT gate symbol: triangle pointing right with inversion bubble on the tip, input a, and output y.](https://notes.cs61c.org/content/sds-combinational-logic/images/not-gate.png)

**[Truth Table]**

![Truth table for unary NOT showing input a and inverted output y for both logic levels.](https://notes.cs61c.org/content/sds-combinational-logic/#tab-not)

**[Gate]**

![Two-input NAND gate symbol: AND shape with inversion bubble on the output side, inputs a and b, and output y.](https://notes.cs61c.org/content/sds-combinational-logic/images/nand-gate.png)

**[Truth Table]**

| a | b | y |
| :--: | :--- | :--- |
| 0 | 0 | 1 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

**[Gate]**

![Two-input NOR gate symbol: OR shape with inversion bubble on the output side, inputs a and b, and output y.](https://notes.cs61c.org/content/sds-combinational-logic/images/nor-gate.png)

**[Truth Table]**

| a | b | y |
| :--: | :--- | :--- |
| 0 | 0 | 1 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 0 |

**[Gate]**

![Two-input XOR gate symbol: OR outline with extra curved line on the input side, inputs a and b, and output y.](https://notes.cs61c.org/content/sds-combinational-logic/images/xor-gate.png)

**[Truth Table]**

![Truth table for two-input XOR with rows for each binary pattern of a and b and the resulting output y.](https://notes.cs61c.org/content/sds-combinational-logic/#tab-xor)

<!-- end grid -->

> **Note:** Check the Truth Tables
>
> Click on the tabs above to show each gate's graphical representation and its **truth table**.
>
> For each input pattern of 1’s and 0’s, there exists a single output pattern. Truth tables enumerate this input/output relationship. For the 2-input logic gates below, there are four rows.

Notes:

* [AND](#fig-and-gate), [OR](#fig-or-gate), [NOT](#fig-not-gate) and [XOR](#fig-xor-gate) follow from the C bitwise operations you learned earlier.
  * The NOT gate is commonly called an **inverter**. Note the "bubble" (circle).
* [NAND](#fig-nand-gate) is "NOT" AND. Note the bubble on its output.
* [NOR](#fig-nor-gate) is "NOT" OR. Again, note the bubble.

> **Tip:** Compose logic gates to build circuits
>
> In general, the complete set of logic gates shown above is not needed.
> Select subsets are sufficient, though for simplicity a larger subset is usually employed.
>
> Any combinational logic function can be implemented with:
>
> * Just the set of AND and NOT
> * Just the set of OR and NOT
> * NAND gates only (NAND is known as a **universal gate**)
> * NOR gates only (again, also a universal gate)
> * **AND, OR, and NOT** are particularly useful; we will see why when we discuss boolean algebra in a [later section](#sec-boolean-algebra).

### N-Input Logic Gates

Except for NOT (which is a unary operator), we have shown 2-input versions of these common gates. Versions of these gates with more
than two inputs also exist. For performance reasons, the number of inputs to logic gates is usually restricted to around a maximum of four.

![Four-input AND gate symbol: stacked inputs a, b, c, and d on the left and single output y on the curved right edge.](https://notes.cs61c.org/content/sds-combinational-logic/images/and-gate-n.png)

*4-input AND gate. The output `y` is `1` if and only if `a`, `b`, `c`, and `d` are all `1`.*

The function of these gates with more than two inputs is generally self-evident and can be determined by repeatedly composing the equivalent 2-input gate. For example, `AND(a, b, c, d) = AND(a, AND(b, AND(c, d))) = AND(AND(a, b), AND(c, d))`, etc. There are a few exceptions, such as the exclusive-or gate; let's try your reasoning with some quick checks.

> **Tip:** What is an N-input [NAND](#fig-nand-gate)?
>
> An N-input NAND is NOT of an (N-input AND).

> **Tip**: What is an N-input [NOR](#fig-nor-gate)?
>
> An N-input NOR is NOT of an (N-input OR).

> **Tip:** [Important] What is an N-input [XOR](#fig-xor-gate)?
>
> An N-input XOR is 1 if the number of 1s on all the inputs is **odd**.
>
> Consider the 3-input XOR gate, where `y = XOR(a, b, c) = XOR(a, XOR(b, c))`, etc. Validate with the truth table:
>
>
> | a | b | c | y |
> | :---: | :---: | :---: | :---: |
> | 0 | 0 | 0 | 0 |
> | 0 | 0 | 1 | 1 |
> | 0 | 1 | 0 | 1 |
> | 0 | 1 | 1 | 0 |
> | 1 | 0 | 0 | 1 |
> | 1 | 0 | 1 | 0 |
> | 1 | 1 | 0 | 0 |
> | 1 | 1 | 1 | 1 |

### Designing Combinational Logic Circuits

Simple logic gates can be wired together to build useful circuits. In fact, any combinational logic block can be implemented with nothing but AND, OR, and NOT logic gates.

However, to understand what a circuit actually does, we need more than just its circuit diagram: we need a concise description of its operation.

## Boolean Algebra

### Learning Outcomes

* Identify the AND, OR, and NOT operations in Boolean Algebra.
* Simplify Boolean Algebra expressions using laws of Boolean Algebra.

> **Note**: 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 16.3 - Combinational Logic: Boolean Algebra"<https://www.youtube.com/embed/W_WJXNfXBJU>

>

> **Note**: 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 16.4 - Combinational Logic: Laws of Boolean Algebra"<https://www.youtube.com/embed/8ORLlBY2E7Q>

>

In the [previous section](#sec-logic-gates) we explained how to generate a truth-table from a given circuit (we simply need to evaluate it for input combinations). The big question is: How do we go _the other way_? How do we derive a circuit of logic gates from a truth-table?

> **Tip:** There is a one-to-one correspondence between circuits composed of AND, OR, NOT gates and Boolean Algebra equations.
>
> The basic operations (i.e., primitive functions) of **Boolean algebra** are also AND, OR, and NOT–defined with the exact truth tables we saw in the [logic gate section](#sec-common-logic-gates). Boolean algebra is a mathematical system (i.e., algebra) with theorems and equations. Because of Boolean algebra we can apply math to give theory to hardware design, minimization, and more.

> **Note:** History: George Boole and Claude Shannon
>
> In the 19th Century, the mathematician George Boole (1815-1864), developed a mathematical system (algebra) involving logic, later becoming known as **Boolean algebra**. His variables took on the values of TRUE and FALSE. Later, Claude Shannon (the father of information theory, 1916–2001) wrote his Master’s thesis on how to map Boolean algebra to digital circuits.

### Boolean Algebra Operations

| Operation | Boolean Algebra Notation | Notes |
| :-- | :--: | :-- |
| AND(a, b) | $a \cdot b$, $ab$ | Basic operation. The $\cdot$ is often dropped, as in the second notation. |
| OR(a, b) | $a + b$ | Basic operation. |
| NOT(a) | $\overline{a}$ | Basic operation. |

> **Note:** Boolean algebra has neither multiplication nor addition!
>
> In Boolean algebra, operations $\cdot$ and $+$ **do not represent multiplication nor addition of integer values**! Rather, these operator symbols represent AND and OR, respectively, on **Boolean** variables $a$ and $b$.

We can also define operations for NAND, NOR, and XOR (though these are not considered basic operations).

| Operation | Boolean Algebra Notation | Notes |
| :-- | :--: | :-- |
| NAND(a, b) | $\overline{a \cdot b}$ </br>$\overline{ab}$ | "Not AND" |
| NOR(a, b) | $\overline{a + b}$ | "Not OR" |
| XOR(a, b) | $a \oplus b$ | Not a basic operation, but common <br/>enough to have its own symbol.[^xor-bool] |

[^xor-bool]: $a \oplus b = (a + b)\overline{ab} = a\overline{b}+\overline{a}b$

### Why use Boolean Algebra

The value of Boolean algebra for circuit design comes from the fact that Boolean expressions can be manipulated mathematically. In general, it is _much easier_ to manipulate equations than it is to directly manipulate circuits.

1. **Simplify Circuits.** A Boolean algebra expression can be simplified. This simplification will lead directly to a circuit simplification. Using fewer gates means using fewer transistors—cheaper and more energy-efficient!

2. **Verify circuits.** Another use for Boolean algebra is in circuit verification. Given a circuit and a Boolean equation, we can ask the question, "Do the two different representations represent the same function?" The first step
would be to derive a new Boolean expression based on the circuit. Then through algebraic manipulation we could manipulate the expressions until they match, thereby “proving” the eqivalence of the two.

#### Example

We can use Boolean algebra to verify the below simplification. The [first circuit](#fig-equivalent-circuit) ($y = ab + a + c$), which uses three gates, is **equivalent** to the [second circuit](#fig-equivalent-circuit-or) ($y = a + c$), which uses just one OR gate. We describe this approach at the [end of this section](#sec-or-simplify-proof).

![Cascade of an AND on b and a into an OR with a, and then an OR with c to output y, equivalent to y equals a OR c after simplification.](https://notes.cs61c.org/content/sds-combinational-logic/images/equivalent-circuit.png)

*First circuit: $y = ab + a + c$.*

![Equivalent single two-input OR gate with inputs a and c and output y.](https://notes.cs61c.org/content/sds-combinational-logic/images/equivalent-circuit-or.png)

*Second equivalent circuit: $y = a + c$.*

 We will revisit this example.

### Laws of Boolean Algebra

Along with Boolean algebra comes a collection of laws that apply to Boolean expressions. These
are simple algebraic equalities that are known to be true. We can
manipulate other Boolean expressions through successive application of these laws.

tab-boolean-laws lists the
most important of the common Boolean laws.

| AND Form | OR Form | |
| :---: | :---: | :--- |
| $x \cdot y = y \cdot x$ | $x + y = y + x$ | Commutativity |
| $(xy)z = x(yz)$ | $(x + y) + z = x + (y + z)$ | Associativity |
| $x \cdot 1 = x$ | $x + 0 = x$ | Identity |
| $x \cdot 0 = 0$ | $x + 1 = 1$ | Laws of 0's and 1's |
| $xy + x = x$ | $(x + y)x = x$ | Uniting Theorem |
| $x(y + z) = xy + xz$ | $x + yz = (x + y)(x + z)$ | Distributivity |
| $x \cdot x = x$ | $x + x = x$ | Idempotence |
| $x \cdot \overline{x} = 0$ | $x + \overline{x} = 1$ | Inverse (Complement) |
| $\overline{xy} = \overline{x} + \overline{y}$ | $\overline{x + y} = \overline{x} \cdot \overline{y}$ | DeMorgan's Laws |

Some laws are similar to ordinary (non-Boolean) algebra, but many are specific to Boolean algebra and rely on variables taking on precisely **two** truth values: 1 (true) and 0(false).

Because of the symmetry of Boolean algebra all these laws come in two versions (the two columns
above), one being called the dual version of the other. Practically speaking, this means you only need
to remember one version of the law, and the other one can be naturally derived.

> **Tip:** Use the reference card
>
> Know how to use these formulas for simplifying and verifying circuits, but no need to memorize. See the CS 61C reference card!
>

#### Proofs

Analyze the proofs below, which fall into two categories:

* Exhaustive proof, i.e., making truth tables (where again, truth tables enumerate the input/output relationship for all possible input values) then identifying the columns that represent the left-hand and/or right-hand sides of the equation.
* Algebraic manipulation by using other laws.

> **Note:** Law of 0's, Law of 1's
> | $x$ | $x \cdot 0$ |
> | :---: | :---: |
> | 0 | 0 |
> | 1 | 0 |
> | $x$ | $x + 1$ |
> | :---: | :---: |
> | 0 | 1 |
> | 1 | 1 |
> 

<!-- note -->

>

> **Note:** Distributivity
>
> Coming soon...
>
$$
\begin{aligned}
    (x + y)(x + z) &= x \cdot x + xz + xy + yz && \text{Distributivity} \\
    &= x + xy + xz + yz && \text{Idempotence (AND)} \\
    &= x + x(y + z) + yz && \text{Distributivity (Prop. 1)} \\
    &= x + yz && \text{Uniting Theorem (AND)}
\end{aligned}
$$

> 

<!-- note -->

>

> **Note:** Idempotence
> | $x$ | $x \cdot x$ |
> | :---: | :---: |
> | 0 | 0 |
> | 1 | 1 |
> | $x$ | $x + x$ |
> | :---: | :---: |
> | 0 | 0 |
> | 1 | 1 |
> 

<!-- note -->

>

> **Note:** DeMorgan's Laws
>
> At a high-level: “distribute” the inversion (e.g., dual) over x, y and operator.
>
> | $x$ | $y$ | $xy$ | $\overline{xy}$ | $\overline{x}$ | $\overline{y}$ | $\overline{x} + \overline{y}$ |
> | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
> | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
> | 0 | 1 | 0 | 1 | 1 | 0 | 1 |
> | 1 | 0 | 0 | 1 | 0 | 1 | 1 |
> | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
> | $x$ | $y$ | $x + y$ | $\overline{x + y}$ | $\overline{x}$ | $\overline{y}$ | $\overline{x} \cdot \overline{y}$ |
> | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
> | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
> | 0 | 1 | 1 | 0 | 1 | 0 | 0 |
> | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
> | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
> 

<!-- note -->

>
> ### Example, revisited
>
> Let us return to the example described [above](#sec-or-simplify-setup) and prove that the [first circuit](#fig-equivalent-circuit) is equivalent to the [second circuit](#fig-equivalent-circuit-or).
>
$$
\begin{aligned}
    y &= ab + a + c  && \text{Equation derived from original circuit} \\
      &= a(b + 1) + c && \text{Distributivity} \\
      &= a(1) + c     && \text{Law of 1's} \\
      &= a + c        && \text{Identity (AND)}
\end{aligned}
$$
>

## Canonical Form, CL Design

### Learning Outcomes

* Practice translating between the three representations for a combinational logic block: truth table, boolean expression, and gate diagram.
* Practice using laws of Boolean Algebra.
* Practice modular design: compose complex circuits using smaller circuits.

> **Note:** 🎥 Lecture Video
>
> 🎥 Official lecture video (YouTube): "[CS61C FA20] Lecture 16.5 - Combinational Logic: Canonical Forms"<https://www.youtube.com/embed/aZ6o8dDwgmM>

>

Our goal this lecture is to build combinational logic blocks. We can summarize this approach with the following diagram:

![Diagram with three bubbles describing three representations of combinational logic: Truth Table, Boolean Expression, and Gate Diagram. The representations are connected with curved arrows showing conversions between them.](https://notes.cs61c.org/content/sds-combinational-logic/images/cl-block-representation.png)

*The three representations of a combinational logic block: truth table, Boolean expression, and gate diagram. We can translate between different representations.*

fig-cl-block-representation shows the three possible representations for a combinational logic block.

* The **truth table** form is unique—for every combinational logic block, there is only one truth table. The uniqueness of the truth table makes it a useful way to clearly define the function of a combinational logic block.
* There are multiple **Boolean expressions** possible for any combinational logic block. Boolean expressions are useful for algebraic manipulation, particularly simplification.
* Multiple **gate level** representations for any combinational logic blocks. The gate diagram gives us a prescription for converting to an actual transistor circuit; each gate in the
diagram can be replaced by a small transistor circuit that achieves its respective gate level function.

> **Note:** The truth table is unique
> For a given combinational logic block, there is only one truth table. By contrast, a combinational logic block can have multiple Boolean expressions and multiple circuit diagrams.

This section discusses how to translate between the different representations of a combinational logic block. This section ends with how to _compose_ circuits from smaller blocks.

#### Example: Majority Circuit

Consider the below equation. This describes a **three-input majority circuit** because the output y takes on the value that matches the majority of the
input values.

$$
y = ab + bc + ac
$$

Equation eq-majority-circuit has the corresponding truth table

| a | b | c | y |
| :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 0 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 1 |
| 1 | 0 | 0 | 0 |
| 1 | 0 | 1 | 1 |
| 1 | 1 | 0 | 1 |
| 1 | 1 | 1 | 1 |

and has the corresponding gate circuit

![Three two-input AND gates pairwise on a, b, and c feed a three-input OR gate to output y, implementing the majority function with a note on wire junctions.](https://notes.cs61c.org/content/sds-combinational-logic/images/majority-circuit.png)

*Circuit corresponding to $y = ab + bc + ac$.*

The equation says that the output y is the OR ($+$) of three terms, where each term is the AND of two input variables ($\cdot$ or concatenation). The correspondence between eq-majority-circuit and the circuit in fig-majority-circuit should be clear. The three product terms are implemented using AND gates and the final sum by the three input OR gate.

### Canonical Form

Let’s go back to the truth table as our definition of a desired function. Starting from a truth table, by inspection, it is possible to write a Boolean expression that matches its behavior. The type of Boolean expression that we will write is called the **"sum-of-products" canonical form**.

The canonical form gets its name from the fact that it is formed by taking the sum (OR) of a set of terms, each term being a product (AND) of input variables or their complements.

* Every place (row) where a 1 appears in the output, we will use a product (AND) term in the Boolean expression.
* Each AND term includes all the input variables in either complemented or uncomplemented form.
* A variable appears in complemented form if it is a 0 in the row of the truth table, and as a 1 if it appears as a 1 in
the row.

> **Note:** Why does Sum-of-Products work?
>
> In the canonical form, the product terms are all different enumerations of the inputs. The output is 1 if at least one[^input] of the products is one. The output is zero if none of the products are one. Logically, this is the same functionality defined by the truth table!
>
> [^input]:  In fact, "exactly" one, because input combinations are unique. In Sum-of-Products we opt for OR (instead of "XOR") in order to simplify expressions with laws of Boolean Algebra.
>
> Barring associativity and commutativity of terms, the sum-of-products canonical form is unique.

### Example: Truth Table $\rightarrow$ Boolean Expression $\rightarrow$ Gate Diagram

Any CL circuit that can be practically specified as a truth table can be represented with a Boolean
expression by writing its **canonical form**. Following that, through algebraic manipulation, it can be simplified, then translated to a circuit of logic gates.

> **Tip:** Example
> Design a circuit that implements the 3-input function described by the below truth table.
>
> | $a$ | $b$ | $c$ | $y$ |
> | :---: | :---: | :---: | :---: |
> | 0 | 0 | 0 | 1 |
> | 0 | 0 | 1 | 1 |
> | 0 | 1 | 0 | 0 |
> | 0 | 1 | 1 | 0 |
> | 1 | 0 | 0 | 1 |
> | 1 | 0 | 1 | 0 |
> | 1 | 1 | 0 | 1 |
> | 1 | 1 | 1 | 0 |

**1. Use the truth table to build the canonical form.** The canonical form equation has four product terms, one for each of the 1’s in the output $y$.

$$y = \overline{a} \overline{b} \overline{c} + \overline{a} \overline{b} c + a \overline{b} \overline{c} + a b \overline{c}$$

> **Note:** Click to show annotated truth table
>
> | $a$ | $b$ | $c$ | $y$ | Product |
> | :---: | :---: | :---: | :---: | :--- |
> | 0 | 0 | 0 | 1 | $\overline{a} \cdot \overline{b} \cdot \overline{c}$ |
> | 0 | 0 | 1 | 1 | $\overline{a} \cdot \overline{b} \cdot c$ |
> | 0 | 1 | 0 | 0 | |
> | 0 | 1 | 1 | 0 | |
> | 1 | 0 | 0 | 1 | $a \cdot \overline{b} \cdot \overline{c}$ |
> | 1 | 0 | 1 | 0 | |
> | 1 | 1 | 0 | 1 | $a \cdot b \cdot \overline{c}$ |
> | 1 | 1 | 1 | 0 | |
>

**2. Simplify using Boolean Algebra laws, if needed.**

$$
\begin{aligned}
    y &= \overline{a} \overline{b} \overline{c} + \overline{a} \overline{b} c + a \overline{b} \overline{c} + a b \overline{c} && \text{Sum of Products} \\
      &= \overline{a} \overline{b} (\overline{c} + c) + a \overline{c} (\overline{b} + b) && \text{Distributivity} \\
      &= \overline{a} \overline{b} (1) + a \overline{c} (1) && \text{Inverse (OR) } x + \overline{x} = 1 \\
      &= \overline{a} \overline{b} + a \overline{c} && \text{Identity (AND) } x \cdot 1 = x
\end{aligned}
$$

**3. Draw the gate diagram.** The circuit specified by the canonical form is one of many circuits that implement the original 3-input function.

![Sum-of-products style circuit: NOT gates on a, b, and c; one AND combines NOT a with NOT b, another AND combines a with NOT c; both outputs drive an OR gate to output y.](https://notes.cs61c.org/content/sds-combinational-logic/images/sum-product-example.png)

*Circuit specified by canonical form in [example](#sec-sum-product-example).*

> **Tip**: Follow-up
> Try designing this circuit with just NOR gates.

### Example: Simplify Circuits

Simplifying circuits involves taking a gate diagram and writing its Boolean expression, simplifying it, then translating back to a gate diagram.

> **Tip:** See the circuit simplification in the [previous section](#sec-boolean-algebra).
>
> * [Setup](#sec-or-simplify-setup)
> * [Proof](#sec-or-simplify-proof)

### Example: Verify Circuit (Majority Circuit, Revisited)

In our [three-input majority circuit](#sec-majority-circuit), we can use the truth table to build the canonical form:

$$y = \overline{a}bc + a\overline{b}c + ab\overline{c} + abc$$

> **Note:** Click to show annotated truth table
>
>
> | $a$ | $b$ | $c$ | $y$ | Product |
> | :---: | :---: | :---: | :---: | :--- |
> | 0 | 0 | 0 | 0 | |
> | 0 | 0 | 1 | 0 | |
> | 0 | 1 | 0 | 0 | |
> | 0 | 1 | 1 | 1 | $\overline{a} \cdot b \cdot c$ |
> | 1 | 0 | 0 | 0 | |
> | 1 | 0 | 1 | 1 | $a \cdot \overline{b} \cdot c$ |
> | 1 | 1 | 0 | 1 | $a \cdot b \cdot \overline{c}$ |
> | 1 | 1 | 1 | 1 | $a \cdot b \cdot c$ |
>

We can then use Boolean algebra to verify that the canonical form is equivalent to the intuitive [majority circuit equation](#eq-majority-circuit):

$$
\begin{aligned}
    y &= \overline{a}bc + a\overline{b}c + ab\overline{c} + abc \\
      &= (\overline{a}bc + abc) + a\overline{b}c + ab\overline{c} + abc && \text{Idempotence: } x = x + x \\
      &= (\overline{a} + a)bc + a\overline{b}c + ab\overline{c} + abc && \text{Distributivity} \\
      &= (1)bc + a\overline{b}c + ab\overline{c} + abc && \text{Inverse (OR)} \\
      &= bc + (a\overline{b}c + abc) + ab\overline{c} + abc && \text{Idempotence (again)} \\
      &= bc + a(\overline{b} + b)c + ab\overline{c} + abc && \text{Distributivity} \\
      &= bc + ac + ab(\overline{c} + c) && \text{Distributivity} \\
      &= bc + ac + ab(1) && \text{Inverse (OR)} \\
      &= bc + ac + ab && \text{Simplified Expression}
\end{aligned}
$$

### Example: Gate Diagram $\rightarrow$ Truth Table

To generate a truth table from a given circuit, we just need to evaluate the output for all possible input combinations.

> **Tip**: What is the truth table of the below circuit?

![One-bit equality circuit: an AND of a and b in parallel with an AND of NOT a and NOT b, both outputs feed an OR gate to output y, representing logic where y is high when both bits match.](https://notes.cs61c.org/content/sds-combinational-logic/images/compare-2-circuit.png)

*Circuit for 2-bit compare block.*

>

Truth Table:

| a | b | y |
| :--: | :--- | :--- |
| 0 | 0 | 1 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 1 |

> **Note:** Show Explanation
>
> * Top AND gate: This gate output is `1` only if `a` and `b` are both `1`.
> * Bottom AND gate. Because of the two NOT gates right before input, this gate output is `1` only if NOT `a` and NOT `b` are both `1`, i.e., `a` and `b` are both `0`.[^not-nand]
> * OR gate. The output `y` is `1` if at least one of the AND gates is `1`.
>
> [^not-nand]: Notably, this circuit is not a NAND gate; we leave the proof to you. We suggest writing things out with truth tables.

#### 2-Bit Compare

After some thought, you may have realized that this combinational logic circuit can be described as a **compare**: Take two inputs and returns `1` if the two inputs are equal and `0` otherwise. We use this functionality in a [later example](#sec-compose-circuits).[^compare-xor]

[^compare-xor]: We note that the outputs of the two AND gates will never _both_ be `1`, so we could have replaced the OR gate with an XOR gate.

### Composing Circuits: 32-Bit Comparator

We would like to a circuit that **compares two 32-bit values**; this 32-bit compare circuit can be used in our processor to implement the equality comparison for the RV32I instruction `beq rs1 rs2 Label`.

![Block symbol with 32-bit slash buses for A and B entering the top of the block. A single output Z results from the block; the block interior shows equals with subscript 32 and a question mark, representing that the combinational logic checks for equality.](https://notes.cs61c.org/content/sds-combinational-logic/images/compare-32-block.png)

*32-bit compare circuit.*

> **Tip:** The power of **modular design**
>
> The truth table of the 32-bit comparator is too large for us to write by hand  (it has $2^{64}$ rows, for each combination of the bits of `A` and `B`). This means writing a canonical form, much less building a circuit from it, is intractable.
>
> If truth tables are too big to construct, decompose by defining smaller circuits first, then compose the larger circuit with these smaller circuit blocks. This is the power of **modular design**.

We'd therefore like to use the 2-bit compare circuit we built in [a previous example](#sec-compare-2). We represent the circuit as a **combinational logic block**, as below. This block helps abstraction; any time you see the block in fig-compare-2-block, know it is implemented as the circuit in fig-compare-2-circuit.

![Rectangular block with single-bit inputs a and b on top and output y below. An equals subscript of one with a question mark inside the block denotes a one-bit compare that checks for equality.](https://notes.cs61c.org/content/sds-combinational-logic/images/compare-2-block.png)

*Bitwise compare circuit; a block representation of the mystery circuit in fig-compare-2-circuit.*

By way of comparison, for the 32-bit compare circuit(fig-compare-32-block):

* The value `A` is a 32-bit value, because of the **wire bundle** (the wire is marked with a notch). Similarly, value `B` is 32-bits.
* The value `z` is a 1-bit value.

Functionally, `z` is `1` only if all of `A`'s bits are equal to all of `B`'s bits. In other words, we can perform 32 bitwise comparisons, then AND them together. The underlying circuit for our compare block is therefore as follows:

![Thirty-two parallel one-bit equality blocks on paired inputs a31 b31 through a0 b0, all feeding a single 32-input AND gate whose output is z. The output z is high when every bit pair matches.](https://notes.cs61c.org/content/sds-combinational-logic/images/compare-32-circuit.png)

*32-bit compare circuit diagram, assuming we have implemented the bitwise compare circuit. The 32-input AND gate can be implemented recursively with 2- or 4-input AND gates.*

## Summary

### And in Conclusion$\dots$

Our goal this lecture was to build combinational logic blocks. We can summarize this approach with the following diagram:

![Diagram with three bubbles describing three representations of combinational logic: Truth Table, Boolean Expression, and Gate Diagram. The representations are connected with curved arrows showing conversions between them.](https://notes.cs61c.org/content/sds-combinational-logic/#fig-cl-block-representation)

*fig-cl-block-representation in [previous section](#sec-cl-practice).*

We discussed how to convert among these three representations, as represented by the arcs in the diagram. Here is a summary:

* **Truth table to Boolean Expression.** Write the canonical form (Sum-of-Products) and follow with algebraic simplification if desired.
* **Boolean Expression to Truth table.** Evaluate expression for all input combinations and record output values.
* **Boolean Expression to Gates.** Use AND gates for the AND operators, OR gates for the OR operators, and inverters for the NOT operator. Wire up the gates the match the structure of the expression.
* **Gates to Boolean Expression.** Reverse the above process.
* **Gates to Truth table.** Pass through all input combination and evaluate output.
* **Truth table to Gates.** Map to Boolean expression then to gates.

In digital electronics, it is often important to get certain outputs based on your inputs, as laid out by a truth table. Truth tables map directly to Boolean expressions, and Boolean expressions map directly to logic gates. However, in order to minimize the number of logic gates needed to implement a circuit, it is often useful to simplify long Boolean expressions.

We can simplify expressions using the nine key laws of Boolean algebra:

![Reprint of the nine fundamental Boolean algebra laws table with expressions for identity, null, idempotent, inverse, commutative, associative, distributive, absorption, and De Morgan properties.](https://notes.cs61c.org/content/sds-combinational-logic/#tab-boolean-laws)

*Laws of Boolean Algebra (reprint of tab-boolean-laws from [this section](#sec-boolean-algebra)).*

Additionally, we have many boolean functions which take boolean signals (0 or 1) as input and output a boolean result (0 or 1). When designing digital systems, boolean functions are represented as logic gates. Common logic gates can be found in [this section](#sec-common-logic-gates)

There are two basic types of circuits: **combinational logic** circuits and state elements.
Combinational logic circuits simply change based on their inputs after whatever propagation
delay is associated with them. For example, if an AND gate (pictured below) has an associated propagation delay of 2ps, its output will change based on its input as follows:

![The left diagram depicts a two-input AND gate with inputs INPUT_A and INPUT_B and low output; the right diagram shows the associated timing waveforms for a, b, and output showing AND behavior with visible propagation delay after input edges.](https://notes.cs61c.org/content/sds-combinational-logic/images/SDS_Precheck_Disc8.png)

You should notice that the output of this AND gate always changes 2ps after its inputs change.
**State elements**, on the other hand, can remember their inputs even after the inputs change. State elements change value based on a clock signal. A rising edge-triggered register, for example, samples its input at the rising edge of the clock (when the clock signal goes from 0 to 1).

### Textbook Readings

P&H A.3-A.6

### Additional References

These notes would not be possible without Professor John Wawrzynek's CS 61C handouts:

* [Boolean Handout](../resources/boolean.pdf)

### Exercises

Check your knowledge!

#### Conceptual Review

**Official exercise (think about it yourself first, then expand the solution to check your answer)**

1. **True/False**: Simplifying boolean logic expressions will not affect the performance of the hardware implementation.

<details>
<summary>Solution (official)</summary>

**False**. Different gate arrangements that implement the same logic can have different propagation delays, which can affect the allowable clock speed.

</details>

**Official exercise (think about it yourself first, then expand the solution to check your answer)**

2. **True/False**: The fewer logic gates, the faster the circuit (assuming each gate has the same propagation delays).

<details>
<summary>Solution (official)</summary>

**False**. A wide circuit with more gates in parallel can have less delay than just a few gates arranged in sequence.

</details>

**Official exercise (think about it yourself first, then expand the solution to check your answer)**

3. **True/False**: The time it takes for clock-to-q and register setup can be greater than one clock cycle.

<details>
<summary>Official Solution</summary>

**False**. This can result in instability if registers are connected to each other, as register outputs may not have propagated properly before the next rising edge.

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

4. **True/False**: Every possible combinational logic circuit can be expressed by some combination of NOR gates.

<details>
<summary>Official Solution</summary>

**True**. NOR can be used to express AND, OR, and NOT gates. Thus, NOR is functionally complete and can be used to represent any possible Boolean expression, and thus any combinational logic circuit.

</details>

**Official exercise (think it through yourself first, then expand the solution to compare)**

5. **True/False**: The shortest combinational logic path between two state elements is useful in determining circuit frequency and minimum clock cycle.

<details>
<summary>Official Solution</summary>

**False**. The minimum clock cycle must allow enough time for every combinational logic delay to settle on an output, so the frequency is based on the longest combinational logic delay possible between state elements.

</details>

#### Short Exercises

**Official exercise (think it through yourself first, then expand the solution to compare)**

1. Label each of the following logic gates with their respective boolean function, and draw a truth table representing their outputs:

![Row of seven standard gate symbols: NOT, AND, OR, XOR, NAND, NOR, and XNOR.](https://notes.cs61c.org/content/sds-combinational-logic/images/exercises-1-gates.png)

<details>
<summary>Official Solution</summary>

**NOT, AND, OR, XOR, NAND, NOR, XNOR**

Here are the outputs for each boolean function combined into a single truth table. All possible combinations of the inputs ${x}$ and ${y}$ are shown on the left, and the output of the boolean function based on the current inputs is shown on the right
| Input(s) | NOT | AND | OR | XOR | NAND | NOR | XNOR |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| ${x}$ ${y}$ | $\bar{x}$ | ${x}\cdot{y}$ | ${x}+{y}$ | ${x}\oplus{y}$| $\overline{{x}\cdot{y}}$ | $\overline{{x}+{y}}$ | $\overline{{x}\oplus{y}}$ |
| 0  0 | 1 | 0 | 0 | 0 | 1 | 1 | 1 |
| 0  1 | 1 | 0 | 1 | 1 | 1 | 0 | 0 |
| 1  0 | 0 | 0 | 1 | 1 | 1 | 0 | 0 |
| 1  1 | 0 | 1 | 1 | 0 | 0 | 0 | 1 |

</details>