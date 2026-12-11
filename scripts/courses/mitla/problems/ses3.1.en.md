# Exercises: Symmetric Matrices and Positive Definiteness

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 25.1

(6.4 #10. Introduction to Linear Algebra: Strang) Here is a quick "proof" that the eigenvalues of all real matrices are real:

**False Proof:** $Ax = \lambda x$ gives $x^T Ax = \lambda x^T x$ so $\lambda = \dfrac{x^T Ax}{x^T x}$ is real.

There is a hidden assumption in this proof which is not justified. Test each step on the 90° rotation matrix

$$
\begin{bmatrix} 0 & -1 \\ 1 & 0 \end{bmatrix}
$$

with $\lambda = i$ and $x = (i, 1)$ to find the flaw.

<details>
<summary>Solution</summary>

We can easily confirm that $Ax = \lambda x = \begin{bmatrix} -1 \\ i \end{bmatrix}$. Next, check if $x^T Ax = \lambda x^T x$ is true for the 90° rotation matrix:

$$
x^T Ax = \begin{bmatrix} i & 1 \end{bmatrix} \begin{bmatrix} -1 \\ i \end{bmatrix} = 0, \qquad \lambda x^T x = i \begin{bmatrix} i & 1 \end{bmatrix} \begin{bmatrix} i \\ 1 \end{bmatrix} = 0,
$$

So $x^T Ax = \lambda x^T x$ holds. ✓

Note that $x^T x = 0$. Since the next and last step involves dividing by this term, the hidden assumption must be that $x^T x \ne 0$. If $x = (a, b)$, then

$$
x^T x = \begin{bmatrix} a & b \end{bmatrix} \begin{bmatrix} a \\ b \end{bmatrix} = a^2 + b^2.
$$

The "proof" assumes that the squares of the components of the eigenvector cannot sum to zero: $a^2 + b^2 \ne 0$. This may be false if the components are complex. (The correct approach is to use $\bar{x}^T x = |a|^2 + |b|^2$.)

</details>

## Problem 25.2

(6.5 #32.) A **group** of nonsingular matrices includes $AB$ and $A^{-1}$ if it includes $A$ and $B$. "Products and inverses stay in the group." Which of these are groups?

a) Positive definite symmetric matrices $A$.

b) Orthogonal matrices $Q$.

c) All exponentials $e^{tA}$ of a fixed matrix $A$.

d) Matrices $D$ with determinant 1.

<details>
<summary>Solution</summary>

a) The positive definite symmetric matrices do **not** form a group. To show this, we provide a counterexample in the form of two positive definite symmetric matrices $A$ and $B$ whose product is not a positive definite symmetric matrix.

$$
A = \begin{bmatrix} 2 & 1 \\ 1 & 1 \end{bmatrix}, \quad B = \begin{bmatrix} 1 & 1/2 \\ 1/2 & 1 \end{bmatrix} \quad\Longrightarrow\quad AB = \begin{bmatrix} 2.5 & 2 \\ 1.5 & 1.5 \end{bmatrix},
$$

It is not symmetric.

b) The orthogonal matrices **form** a group. If $A$ and $B$ are orthogonal matrices, then

$$
A^T A = I \Rightarrow A^{-1} = A^T \Rightarrow A^{-1} \text{ is orthogonal},
$$

$$
B^T B = I \Rightarrow (AB)^T AB = B^T A^T A B = B^T B = I \Rightarrow AB \text{ is orthogonal}.
$$

c) The exponentials $e^{tA}$ of a fixed matrix $A$ **form** a group. For the elements $e^{pA}$ and $e^{qA}$:

$$
(e^{pA})^{-1} = e^{-pA} \text{ is of the form } e^{tA}, \qquad e^{pA}e^{qA} = e^{(p+q)A} \text{ is of the form } e^{tA}.
$$

d) The matrices $D$ with determinant 1 **form** a group. If $\det A = 1$, then $\det A^{-1} = 1$. If matrices $A$ and $B$ both have determinant 1, their product also has determinant 1:

$$
\det(AB) = \det(A)\det(B) = 1.
$$

</details>
