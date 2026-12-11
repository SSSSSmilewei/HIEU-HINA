# Exercises: Orthogonal Vectors and Subspaces

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 16.1

(4.1 #7. Introduction to Linear Algebra: Strang) For every system of $m$ equations with no solution, there are numbers $y_1, \ldots, y_m$ that multiply the equations so they add up to $0 = 1$. This is called **Fredholm's Alternative**:

**Exactly one** of these problems has a solution: $Ax = b$ OR $A^T y = 0$ with $y^T b = 1$.

If $b$ is not in the column space of $A$ it is not orthogonal to the nullspace of $A^T$. Multiply the equations $x_1 - x_2 = 1$, $x_2 - x_3 = 1$ and $x_1 - x_3 = 1$ by numbers $y_1$, $y_2$ and $y_3$ chosen so that the equations add up to $0 = 1$.

<details>
<summary>Solution</summary>

Let $y_1 = 1$, $y_2 = 1$ and $y_3 = -1$. Then the left-hand side of the sum of the equations is:

$$
(x_1 - x_2) + (x_2 - x_3) - (x_1 - x_3) = x_1 - x_2 + x_2 - x_3 + x_3 - x_1 = 0,
$$

and the right-hand side verifies that $y^T b = 1$:

$$
1 + 1 - 1 = 1.
$$

</details>

## Problem 16.2

(4.1 #32.) Suppose I give you four nonzero vectors $r$, $n$, $c$ and $l$ in $\mathbb{R}^2$.

a) What are the conditions for those to be bases for the four fundamental subspaces $C(A^T)$, $N(A)$, $C(A)$, and $N(A^T)$ of a 2 by 2 matrix?

b) What is one possible matrix $A$?

<details>
<summary>Solution</summary>

a) In order for $r$ and $n$ to be bases for $C(A^T)$ and $N(A)$, we must have

$$
r \cdot n = 0,
$$

as the row space and null space must be orthogonal. Similarly, in order for $c$ and $l$ to form bases for $C(A)$ and $N(A^T)$ we need

$$
c \cdot l = 0,
$$

as the column space and the left nullspace are orthogonal. In addition, we need:

$$
\dim N(A) + \dim C(A^T) = n, \qquad \dim N(A^T) + \dim C(A) = m;
$$

however, in this case $n = m = 2$, and as the four vectors we are given are nonzero both of these equations reduce to $1 + 1 = 2$, which is automatically satisfied.

b) One possible such matrix is $A = cr^T$.

Note that each column of $A$ will be a multiple of $c$, so it will have the desired column space. On the other hand, each row of $A$ will be a multiple of $r$, so $A$ will have the desired row space. The nullspaces don't need to be checked, as any matrix with the correct row and column space will have the desired nullspaces (as the nullspaces are just the orthogonal complements of the row and column spaces).

[Translator's note: the original text of a) reads "$n = m = 1$"; for a 2 by 2 matrix it should be $n = m = 2$, and this translation follows the corrected version.]

</details>
