# Exercises: Positive Definite Matrices and Minima

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 27.1

(6.5 #33. Introduction to Linear Algebra: Strang) When $A$ and $B$ are symmetric positive definite, $AB$ might not even be symmetric, but its eigenvalues are still positive. Start from $ABx = \lambda x$ and take dot products with $Bx$. Then prove $\lambda > 0$.

<details>
<summary>Solution</summary>

$$
\begin{aligned}
ABx &= \lambda x \\
(ABx)^T Bx &= (\lambda x)^T Bx \\
(Bx)^T A^T Bx &= \lambda x^T Bx \\
(Bx)^T A (Bx) &= \lambda (x^T Bx),
\end{aligned}
$$

Here $A^T = A$ is used, because $A$ is symmetric. Since $A$ is positive definite, $(Bx)^T A(Bx) > 0$; since $B$ is positive definite, $x^T Bx > 0$. So $\lambda$ must also be positive.

</details>

## Problem 27.2

Find the quadratic form associated with the matrix $\begin{bmatrix} 1 & 5 \\ 7 & 9 \end{bmatrix}$. Is this function $f(x, y)$ always positive, always negative, or sometimes positive and sometimes negative?

<details>
<summary>Solution</summary>

To find the quadratic form, compute $x^T Ax$:

$$
f(x, y) = \begin{bmatrix} x & y \end{bmatrix} \begin{bmatrix} 1 & 5 \\ 7 & 9 \end{bmatrix} \begin{bmatrix} x \\ y \end{bmatrix} = x(x + 5y) + y(7x + 9y) = x^2 + 12xy + 9y^2.
$$

This expression can be positive, for example when $y = 0$ and $x \ne 0$.

It is also sometimes negative, because $A$ (more precisely, the corresponding symmetric matrix $\begin{bmatrix} 1 & 6 \\ 6 & 9 \end{bmatrix}$) is not positive definite. For instance, $f(2, -2) = -8$. So the quadratic form associated with the matrix $A$ is **sometimes positive and sometimes negative**. Another way to reach this conclusion is to note that the determinant $9 - 36 = -27$ of $\begin{bmatrix} 1 & 6 \\ 6 & 9 \end{bmatrix}$ is negative, so it is not positive definite.

[Translator's note: the original argues using $\det A = -26$. The quadratic form depends only on the symmetric part $\begin{bmatrix} 1 & 6 \\ 6 & 9 \end{bmatrix}$ of the matrix, so using its determinant is the more accurate test; the conclusion is unchanged.]

</details>
