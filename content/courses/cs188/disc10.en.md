# Discussion 10: Naive Bayes

> This page is written by the HINA Association, adapted from the official Discussion 10 worksheet: core problems with key points from the official solutions attached. For the original worksheet and the full solutions, see the PDF links on this item; for non-commercial study within our school only, all rights belong to the original course staff.

## What to do

This discussion matches Lectures 21–22 (naive Bayes) and has two halves: first, walk through naive Bayes end to end on 10 training examples — maximum likelihood parameter tables, classifying a new sample, then Laplace smoothing; second, practice Bayes nets: write the factorization of the joint distribution, plug numbers into one joint probability, and compute a conditional distribution by variable elimination. Everything is counting and multiplying; the point is knowing which table and which terms each step uses.

## Core exercises

### Exercise 1: Maximum likelihood parameter tables

Y, A, and B are all binary variables with values 0 and 1: Y is the class label to predict, and A and B are features. The training data has 10 examples:

| # | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 1 | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 1 | 1 |
| B | 1 | 0 | 0 | 1 | 1 | 1 | 1 | 0 | 1 | 1 |
| Y | 1 | 1 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 |

Compute the maximum likelihood estimates for P(Y), P(A|Y), and P(B|Y).

<details>
<summary>Key points from the official solutions</summary>

- P(Y=0) = 6/10 = 3/5, and P(Y=1) = 4/10 = 2/5.
- P(A=1|Y=0) = 5/6 and P(A=0|Y=0) = 1/6; P(A=1|Y=1) = 3/4 and P(A=0|Y=1) = 1/4.
- P(B=1|Y=0) = 4/6 = 2/3 and P(B=0|Y=0) = 1/3; P(B=1|Y=1) = 3/4 and P(B=0|Y=1) = 1/4.

</details>

### Exercise 2: Classifying the new sample (A=1, B=1)

Using the tables from Exercise 1, which label does the naive Bayes classifier assign to the new data point (A=1, B=1)?

<details>
<summary>Key points from the official solutions</summary>

- P(Y=0)×P(A=1|Y=0)×P(B=1|Y=0) = 3/5×5/6×2/3 = 1/3 ≈ 0.333.
- P(Y=1)×P(A=1|Y=1)×P(B=1|Y=1) = 2/5×3/4×3/4 = 9/40 = 0.225.
- 1/3 > 9/40, so the predicted label is 0.

</details>

### Exercise 3: Laplace smoothing

Re-estimate P(A|Y) with Laplace smoothing using k=2, and write down the new distribution.

<details>
<summary>Key points from the official solutions</summary>

- P(A=1|Y=0) = (5+2)/(6+2×2) = 7/10, and P(A=0|Y=0) = (1+2)/10 = 3/10.
- P(A=1|Y=1) = (3+2)/(4+2×2) = 5/8, and P(A=0|Y=1) = (1+2)/8 = 3/8.
- Smoothing adds k to every count and k times the number of values of the variable (here 2) to the denominator, which rules out zero probabilities.

</details>

### Exercise 4: Bayes net factorization and a joint probability

A Bayes net modeling a student's CS188 programming project has five boolean variables: L (works late), B (bugs introduced), C (drinks coffee), F (maintains high focus), and P (passes the autograder). The structure is L→B, L→C, C→F, B→P, F→P: working late influences both bugs and coffee, coffee influences focus, and bugs together with focus determine passing. The conditional probability tables are:

| L | P(L) |
| --- | --- |
| +l | 0.5 |
| −l | 0.5 |

| L | P(B=+b|L) | P(C=+c|L) |
| --- | --- | --- |
| +l | 0.8 | 0.9 |
| −l | 0.2 | 0.5 |

| C | P(F=+f|C) |
| --- | --- |
| +c | 0.7 |
| −c | 0.3 |

| B | F | P(P=+p|B,F) |
| --- | --- | --- |
| +b | +f | 0.4 |
| −b | +f | 0.9 |
| +b | −f | 0.1 |
| −b | −f | 0.6 |

(1) Write the expression for the joint P(L,B,C,F,P) factored according to the network structure. (2) Compute P(+l, −b, +c, +f, +p).

<details>
<summary>Key points from the official solutions</summary>

- Factorization: P(L,B,C,F,P) = P(L)×P(B|L)×P(C|L)×P(F|C)×P(P|B,F).
- P(+l,−b,+c,+f,+p) = P(+l)×P(−b|+l)×P(+c|+l)×P(+f|+c)×P(+p|−b,+f) = 0.5×0.2×0.9×0.7×0.9 = 0.0567.

</details>

### Exercise 5: Variable elimination for P(P|+l)

Run variable elimination on the network from Exercise 4: the initial factors are P(+l), P(B|+l), P(C|+l), P(F|C), and P(P|B,F), and the hidden variables are eliminated in the order C, then F, then B. For each variable eliminated, write the sum operation and the resulting new factor, and explain how to finally obtain P(P|+l).

<details>
<summary>Key points from the official solutions</summary>

- Eliminate C: f1(F,+l) = Σc P(c|+l)×P(F|c).
- Eliminate F: f2(P,B,+l) = Σf f1(f,+l)×P(P|B,f).
- Eliminate B: f3(P,+l) = Σb P(b|+l)×f2(P,b,+l).
- After the eliminations only a factor over P remains: multiply in the leftover constant factor P(+l) to get the joint P(P,+l), then normalize (divide by the sum over P) to obtain P(P|+l). As a numeric self-check: f1(+f,+l) = 0.66 and the final P(+p|+l) ≈ 0.398.

</details>

## How to use it

The first three exercises share the dataset of Exercise 1: count and fill the tables yourself before checking. In Exercise 2, note that naive Bayes compares the two joint probabilities, so the normalizing denominator is unnecessary. For the last two, write the factorization before plugging in numbers; Exercise 5 is marked optional in the official worksheet. The official worksheet's Bayes net diagram is given here as a text description (L→B, L→C, C→F, B→P, F→P) — compute from that structure; the full conditional probability tables are in the official PDF.
