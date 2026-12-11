# Discussion 2: Constraint Satisfaction Problems

> This page is written by the HINA Association, adapting the core problems of the official Discussion 2 worksheet with the key points of the official solutions; see the PDF links on the discussion item for the original worksheet and full solutions. For non-commercial study within our school only; all rights belong to the original course staff.

## What to do

This discussion covers Lectures 5–6, on constraint satisfaction problems: modeling constraints, forward checking, arc consistency, and the MRV variable ordering. The core problems below are adapted from the official "Trapped Pacman" worksheet; work through them under time pressure before unfolding the solution boxes. The corridor layout figure and the constraint-graph part of the scheduling problem require the figure, so finish them with the PDF on the discussion item.

## Core problems

### Problem 1: Modeling the Trapped Pacman CSP

Pacman is trapped by 6 corridors; each corridor i is a variable Xi with domain {P (pit), G (ghost), E (exit)}. A pit produces a strong breeze (S), an exit a weak breeze (W), and a ghost no breeze. Standing between two adjacent corridors, Pacman feels the stronger of the two breezes; the official worksheet figure lists all readings. It is also known that two neighboring corridors are never both exits. Describe the constraints of this CSP.

<details>
<summary>Key points of the official solution</summary>

Binary constraints (one valid formulation; others are possible): X1=P or X2=P; X2=E or X3=E; X3=E or X4=E; X4=P or X5=P; X5=P or X6=P; X1=P or X6=P; for each adjacent pair (i, j), not both Xi=E and Xj=E. Unary constraints: from the readings, X2≠P, X3≠P, X4≠P. The same CSP admits several equivalent formulations; the later parts build on this one.

</details>

### Problem 2: Forward checking after X1=E

Enforce the unary constraints first, then assign X1=E and run forward checking. Give the remaining values of X1–X6.

<details>
<summary>Key points of the official solution</summary>

The unary constraints remove P from X2, X3, X4. After X1=E: X2 loses P (from X1=P or X2=P) and E (adjacent corridors cannot both be exits), leaving {G}; X3 keeps {G, E}; X4 keeps {G, E}; X5 keeps {P, G, E}; X6 loses G and E (from X1=P or X6=P), leaving {P}.

</details>

### Problem 3: Tightening with arc consistency

Continuing from Problem 2, apply arc consistency. Give the domains in the official solution.

<details>
<summary>Key points of the official solution</summary>

Propagating along adjacent arcs: X2 is left with only G, which forces X3=E via "X2=E or X3=E", and the constraints with X5 and X6 keep tightening the rest. The official solution ends with X2={G}, X3={G,E}, X4={G,E}, X5={P}, X6={P}. The takeaway: arc consistency deletes any value that conflicts with every remaining value of some neighbor, so domains shrink step by step.

</details>

### Problem 4: Which variable would MRV pick?

Suppose forward checking returns: X1={P}, X2={G,E}, X3={G,E}, X4={G,E}, X5={P}, X6={P,G,E}. Under the minimum-remaining-values heuristic, which variable should the solver assign first?

<details>
<summary>Key points of the official solution</summary>

X1 and X5 are tied with a single remaining value each; MRV picks either one first (ties are broken arbitrarily).

</details>

### Problem 5: All solutions with X6=G

Under the constraints of Problem 1, suppose additionally that X6=G. What solutions does this CSP have?

<details>
<summary>Key points of the official solution</summary>

Exactly two: (P, E, G, E, P, G) and (P, G, E, G, P, G). Enumerate variable by variable: X2, X3, X4 cannot take P, and satisfying each binary constraint in turn yields exactly these two full assignments.

</details>

## How to use it

Do the problems on paper under time pressure, then check against the key points. The scheduling problem asks you to draw a constraint graph—finish it on the official worksheet (PDF link). The related quick self-check problems live in the items of Lectures 5–6, and the official walkthrough video fills in angles you may have missed.
