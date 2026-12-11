# Exercises: Eigenvalues and Eigenvectors

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 21.1

(6.1 #19. Introduction to Linear Algebra: Strang) A three by three matrix $B$ is known to have eigenvalues 0, 1 and 2. This information is enough to find three of these (give the answers where possible):

a) The rank of $B$

b) The determinant of $B^T B$

c) The eigenvalues of $B^T B$

d) The eigenvalues of $(B^2 + I)^{-1}$

<details>
<summary>Solution</summary>

a) $B$ has 0 as an eigenvalue and is therefore singular (not invertible). Since $B$ is a three by three matrix, this means that its rank can be at most 2. Since $B$ has two distinct nonzero eigenvalues, its rank is exactly **2**.

b) Since $B$ is singular, $\det B = 0$. Thus $\det(B^T B) = \det(B^T)\det(B) = \mathbf{0}$.

c) There is **not enough** information to find the eigenvalues of $B^T B$. For example:

$$
B = \begin{bmatrix} 0 & & \\ & 1 & \\ & & 2 \end{bmatrix} \text{ then } B^T B = \begin{bmatrix} 0 & & \\ & 1 & \\ & & 4 \end{bmatrix}; \qquad B = \begin{bmatrix} 0 & 1 & \\ & 1 & \\ & & 2 \end{bmatrix} \text{ then } B^T B = \begin{bmatrix} 0 & & \\ & 2 & \\ & & 4 \end{bmatrix}.
$$

d) If $p(t)$ is a polynomial and if $x$ is an eigenvector of $A$ with eigenvalue $\lambda$, then

$$
p(A)x = p(\lambda)x.
$$

We also know that if $\lambda$ is an eigenvalue of $A$ then $1/\lambda$ is an eigenvalue of $A^{-1}$. Hence the eigenvalues of $(B^2 + I)^{-1}$ are $\dfrac{1}{0^2 + 1}$, $\dfrac{1}{1^2 + 1}$ and $\dfrac{1}{2^2 + 1}$, or **1, 1/2 and 1/5**.

</details>

## Problem 21.2

(6.1 #29.) Find the eigenvalues of $A$, $B$, and $C$ when

$$
A = \begin{bmatrix} 1 & 2 & 3 \\ 0 & 4 & 5 \\ 0 & 0 & 6 \end{bmatrix}, \quad B = \begin{bmatrix} 0 & 0 & 1 \\ 0 & 2 & 0 \\ 3 & 0 & 0 \end{bmatrix}, \quad C = \begin{bmatrix} 2 & 2 & 2 \\ 2 & 2 & 2 \\ 2 & 2 & 2 \end{bmatrix}.
$$

<details>
<summary>Solution</summary>

Since the eigenvalues of a triangular matrix are its diagonal entries, the eigenvalues of $A$ are **1, 4 and 6**. For $B$ we have:

$$
\det(B - \lambda I) = (-\lambda)(2 - \lambda)(-\lambda) - 3(2 - \lambda) = (\lambda^2 - 3)(2 - \lambda).
$$

Hence the eigenvalues of $B$ are $\pm\sqrt{3}$ and **2**. Finally, for $C$ we have:

$$
\begin{aligned}
\det(C - \lambda I) &= (2 - \lambda)[(2 - \lambda)^2 - 4] - 2[2(2 - \lambda) - 4] + 2[4 - 2(2 - \lambda)] \\
&= -\lambda^3 + 6\lambda^2 = -\lambda^2(\lambda - 6).
\end{aligned}
$$

The eigenvalues of $C$ are **6, 0 and 0**.

We can quickly check our answers by computing the determinants of $A$ and $B$ (which equal the product of the eigenvalues), and by noting that $C$ is singular.

[Translator's note: The original writes $\det(C - \lambda I)$ as $\lambda^3 - 6\lambda^2$; expanded, this should be $-\lambda^3 + 6\lambda^2$, differing by a sign. This does not affect the eigenvalues, and the corrected form is used here.]

</details>
