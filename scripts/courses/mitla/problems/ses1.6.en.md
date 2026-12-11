# Exercises: Column Space and Nullspace

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 6.1

(3.1 #30. Introduction to Linear Algebra: Strang) Suppose $S$ and $T$ are two subspaces of a vector space $V$.

a) Definition: The sum $S + T$ contains all sums $s + t$ of a vector $s$ in $S$ and a vector $t$ in $T$. Show that $S + T$ satisfies the requirements (addition and scalar multiplication) for a vector space.

b) If $S$ and $T$ are lines in $\mathbb{R}^m$, what is the difference between $S + T$ and $S \cup T$? That union contains all vectors from $S$ and $T$ or both. Explain this statement: The span of $S \cup T$ is $S + T$.

<details>
<summary>Solution</summary>

a) Let $s$, $s'$ be vectors in $S$, let $t$, $t'$ be vectors in $T$, and let $c$ be a scalar. Then

$$
(s + t) + (s' + t') = (s + s') + (t + t'), \qquad c(s + t) = cs + ct.
$$

Thus $S + T$ is closed under addition and scalar multiplication; in other words, it satisfies the two requirements for a vector space.

b) If $S$ and $T$ are distinct lines, then $S + T$ is a plane, whereas $S \cup T$ is only the two lines. The span of $S \cup T$ is the set of all combinations of vectors in this union of two lines. In particular, it contains all sums $s + t$ of a vector $s$ in $S$ and a vector $t$ in $T$, and these sums form $S + T$.

Since $S + T$ contains both $S$ and $T$, it contains $S \cup T$. Further, $S + T$ is a vector space. So it contains all combinations of vectors in itself; in particular, it contains the span of $S \cup T$. Thus the span of $S \cup T$ is $S + T$.

</details>

## Problem 6.2

(3.2 #18.) The plane $x - 3y - z = 12$ is parallel to the plane $x - 3y - z = 0$. One particular point on this plane is $(12, 0, 0)$. All points on the plane have the form (fill in the first components):

$$
\begin{bmatrix} x \\ y \\ z \end{bmatrix} = \begin{bmatrix} \ \ \\ 0 \\ 0 \end{bmatrix} + y \begin{bmatrix} \ \ \\ 1 \\ 0 \end{bmatrix} + z \begin{bmatrix} \ \ \\ 0 \\ 1 \end{bmatrix}.
$$

<details>
<summary>Solution</summary>

The equation $x = 12 + 3y + z$ says it all:

$$
\begin{bmatrix} x \\ y \\ z \end{bmatrix} = \begin{bmatrix} 12 + 3y + z \\ y \\ z \end{bmatrix} = \begin{bmatrix} 12 \\ 0 \\ 0 \end{bmatrix} + y \begin{bmatrix} 3 \\ 1 \\ 0 \end{bmatrix} + z \begin{bmatrix} 1 \\ 0 \\ 1 \end{bmatrix}.
$$

[Translator's note: The original problem statement writes the second plane as $x - 3y - x = 0$; it should be $x - 3y - z = 0$, and the translation has been corrected.]

</details>

## Problem 6.3

(3.2 #36.) How is the nullspace $N(C)$ related to the spaces $N(A)$ and $N(B)$, if $C = \begin{bmatrix} A \\ B \end{bmatrix}$?

<details>
<summary>Solution</summary>

$N(C) = N(A) \cap N(B)$ contains all vectors that are in both nullspaces:

$$
Cx = \begin{bmatrix} Ax \\ Bx \end{bmatrix} = 0
$$

if and only if $Ax = 0$ and $Bx = 0$.

</details>
