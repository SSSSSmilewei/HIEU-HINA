# Exercises: Multiplication and Inverse Matrices

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 3.1

Add $AB$ to $AC$ and compare with $A(B + C)$:

$$
A = \begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix}, \quad B = \begin{bmatrix} 1 & 0 \\ 0 & 0 \end{bmatrix}, \quad C = \begin{bmatrix} 0 & 0 \\ 5 & 6 \end{bmatrix}.
$$

<details>
<summary>Solution</summary>

We first add $AB$ to $AC$:

$$
AB = \begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix} \begin{bmatrix} 1 & 0 \\ 0 & 0 \end{bmatrix} = \begin{bmatrix} 1 & 0 \\ 3 & 0 \end{bmatrix}, \qquad AC = \begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix} \begin{bmatrix} 0 & 0 \\ 5 & 6 \end{bmatrix} = \begin{bmatrix} 10 & 12 \\ 20 & 24 \end{bmatrix}
$$

$$
\Longrightarrow AB + AC = \begin{bmatrix} 1 & 0 \\ 3 & 0 \end{bmatrix} + \begin{bmatrix} 10 & 12 \\ 20 & 24 \end{bmatrix} = \begin{bmatrix} 11 & 12 \\ 23 & 24 \end{bmatrix}.
$$

We then compute $A(B + C)$:

$$
B + C = \begin{bmatrix} 1 & 0 \\ 0 & 0 \end{bmatrix} + \begin{bmatrix} 0 & 0 \\ 5 & 6 \end{bmatrix} = \begin{bmatrix} 1 & 0 \\ 5 & 6 \end{bmatrix}
$$

$$
\Longrightarrow A(B + C) = \begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix} \begin{bmatrix} 1 & 0 \\ 5 & 6 \end{bmatrix} = \begin{bmatrix} 11 & 12 \\ 23 & 24 \end{bmatrix} = AB + AC.
$$

Therefore, $AB + AC = A(B + C)$.

</details>

## Problem 3.2

(2.5 #24. Introduction to Linear Algebra: Strang) Use Gauss-Jordan elimination on $[\,U \ I\,]$ to find the upper triangular $U^{-1}$:

$$
UU^{-1} = I: \qquad \begin{bmatrix} 1 & a & b \\ 0 & 1 & c \\ 0 & 0 & 1 \end{bmatrix} \begin{bmatrix} x_1 & x_2 & x_3 \end{bmatrix} = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}.
$$

<details>
<summary>Solution</summary>

Row reduce $[\,U \ I\,]$ to get $[\,I \ U^{-1}\,]$ as follows (here, $R_i$ = row $i$):

$$
\left[\begin{array}{ccc|ccc} 1 & a & b & 1 & 0 & 0 \\ 0 & 1 & c & 0 & 1 & 0 \\ 0 & 0 & 1 & 0 & 0 & 1 \end{array}\right]
\xrightarrow[R_2 = R_2 - cR_3]{R_1 = R_1 - aR_2}
\left[\begin{array}{ccc|ccc} 1 & 0 & b - ac & 1 & -a & 0 \\ 0 & 1 & 0 & 0 & 1 & -c \\ 0 & 0 & 1 & 0 & 0 & 1 \end{array}\right]
$$

$$
\xrightarrow{R_1 = R_1 - (b - ac)R_3}
\left[\begin{array}{ccc|ccc} 1 & 0 & 0 & 1 & -a & ac - b \\ 0 & 1 & 0 & 0 & 1 & -c \\ 0 & 0 & 1 & 0 & 0 & 1 \end{array}\right] = [\,I \ U^{-1}\,].
$$

So

$$
U^{-1} = \begin{bmatrix} 1 & -a & ac - b \\ 0 & 1 & -c \\ 0 & 0 & 1 \end{bmatrix}.
$$

[Translator's note: The original writes the first step as $R_2 = R_2 - cR_2$ and the final result as $[\,I \ L^{-1}\,]$; these should be $R_2 = R_2 - cR_3$ and $[\,I \ U^{-1}\,]$, and the translation has been corrected.]

</details>
