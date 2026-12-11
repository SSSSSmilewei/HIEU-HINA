# Exercises: Projection Matrices and Least Squares

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 16.1

(4.3 #17. Introduction to Linear Algebra: Strang) Write down three equations for the line $b = C + Dt$ to go through $b = 7$ at $t = -1$, $b = 7$ at $t = 1$, and $b = 21$ at $t = 2$. Find the least squares solution $\hat{x} = (C, D)$ and draw the closest line.

<details>
<summary>Solution</summary>

$$
\begin{bmatrix} 1 & -1 \\ 1 & 1 \\ 1 & 2 \end{bmatrix} \begin{bmatrix} C \\ D \end{bmatrix} = \begin{bmatrix} 7 \\ 7 \\ 21 \end{bmatrix}.
$$

The solution $\hat{x} = \begin{bmatrix} 9 \\ 4 \end{bmatrix}$ comes from

$$
\begin{bmatrix} 3 & 2 \\ 2 & 6 \end{bmatrix} \begin{bmatrix} C \\ D \end{bmatrix} = \begin{bmatrix} 35 \\ 42 \end{bmatrix}.
$$

The closest line is $b = 9 + 4t$.

</details>

## Problem 16.2

(4.3 #18.) Find the projection $p = A\hat{x}$ in the previous problem. This gives the three heights of the closest line. Show that the error vector is $e = (2, -6, 4)$. Why is $Pe = 0$?

<details>
<summary>Solution</summary>

$p = A\hat{x} = (5, 13, 17)$ gives the heights of the closest line. The error is $b - p = (2, -6, 4)$. This error $e$ has $Pe = Pb - Pp = p - p = 0$.

</details>

## Problem 16.3

(4.3 #19.) Suppose the measurements at $t = -1, 1, 2$ are the errors $2, -6, 4$ in the previous problem. Compute $\hat{x}$ and the closest line to these new measurements. Explain the answer: $b = (2, -6, 4)$ is perpendicular to ______ so the projection is $p = 0$.

<details>
<summary>Solution</summary>

If $b$ equals the error $e$ then $b$ is perpendicular to the **column space** of $A$. Projection $p = 0$.

</details>

## Problem 16.4

(4.3 #20.) Suppose the measurements at $t = -1, 1, 2$ are $b = (5, 13, 17)$. Compute $\hat{x}$ and the closest line and $e$. The error is $e = 0$ because this $b$ is ______.

<details>
<summary>Solution</summary>

If $b = A\hat{x} = (5, 13, 17)$ then $\hat{x} = (9, 4)$ and $e = 0$ since $b$ is **in the column space of $A$**.

</details>

## Problem 16.5

(4.3 #21.) Which of the four subspaces contains the error vector $e$? Which contains $p$? Which contains $\hat{x}$? What is the nullspace of $A$?

<details>
<summary>Solution</summary>

$e$ is in $N(A^T)$; $p$ is in $C(A)$; $\hat{x}$ is in $C(A^T)$; $N(A) = \{0\}$ = zero vector only.

</details>

## Problem 16.6

(4.3 #22.) Find the best line $C + Dt$ to fit $b = 4, 2, -1, 0, 0$ at times $t = -2, -1, 0, 1, 2$.

<details>
<summary>Solution</summary>

The least squares equation is

$$
\begin{bmatrix} 5 & 0 \\ 0 & 10 \end{bmatrix} \begin{bmatrix} C \\ D \end{bmatrix} = \begin{bmatrix} 5 \\ -10 \end{bmatrix}.
$$

Solving gives $C = 1$, $D = -1$; the best line is $1 - t$. The $t$'s are symmetric, so $A^TA$ is diagonal.

</details>
