# Exercises: Orthogonal Matrices and Gram-Schmidt

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 17.1

(4.4 #10.b Introduction to Linear Algebra: Strang) Orthonormal vectors are automatically linearly independent.

Matrix proof: show that $Qx = 0$ implies $x = 0$. Since $Q$ may be rectangular, you can use $Q^T$ but not $Q^{-1}$.

<details>
<summary>Solution</summary>

By definition, $Q$ is a matrix whose columns are orthonormal, and so we know that $Q^T Q = I$ (where $Q$ may be rectangular). Then:

$$
Qx = 0 \;\Longrightarrow\; Q^T Q x = Q^T 0 \;\Longrightarrow\; Ix = 0 \;\Longrightarrow\; x = 0.
$$

Thus the nullspace of $Q$ is the zero vector, and so the columns of $Q$ are linearly independent: there are no non-zero linear combinations of the columns that equal the zero vector. Thus, orthonormal vectors are automatically linearly independent.

</details>

## Problem 17.2

(4.4 #18.) Given the vectors $a$, $b$ and $c$ listed below, use the Gram-Schmidt process to find orthogonal vectors $A$, $B$, and $C$ that span the same space:

$$
a = (1, -1, 0, 0), \quad b = (0, 1, -1, 0), \quad c = (0, 0, 1, -1).
$$

Show that $\{A, B, C\}$ and $\{a, b, c\}$ are bases for the space of vectors perpendicular to $d = (1, 1, 1, 1)$.

<details>
<summary>Solution</summary>

We apply Gram-Schmidt to $a$, $b$, $c$. First, we set

$$
A = a = (1, -1, 0, 0).
$$

Next we find $B$:

$$
B = b - \frac{A^T b}{A^T A} A = (0, 1, -1, 0) + \frac{1}{2}(1, -1, 0, 0) = \left(\frac12, \frac12, -1, 0\right).
$$

And then we find $C$:

$$
C = c - \frac{A^T c}{A^T A} A - \frac{B^T c}{B^T B} B = (0, 0, 1, -1) + \frac{2}{3}\left(\frac12, \frac12, -1, 0\right) = \left(\frac13, \frac13, \frac13, -1\right).
$$

We know from the first problem that the elements of the set $\{A, B, C\}$ are linearly independent, and each vector is orthogonal to $(1, 1, 1, 1)$. The space of vectors perpendicular to $d$ is three dimensional (since the row space of $(1, 1, 1, 1)$ is one-dimensional, and the number of dimensions of the row space added to the number of dimensions of the nullspace add to 4). Therefore $\{A, B, C\}$ forms a basis for the space of vectors perpendicular to $d$.

Similarly, $\{a, b, c\}$ is a basis for the space of vectors perpendicular to $d$ because the vectors are linearly independent, orthogonal to $(1, 1, 1, 1)$, and because there are three of them.

</details>
