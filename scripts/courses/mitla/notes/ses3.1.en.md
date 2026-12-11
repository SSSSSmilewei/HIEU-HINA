# Symmetric Matrices and Positive Definiteness

> This page is the original English lecture summary from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the figures.

Symmetric matrices are good – their eigenvalues are real and each has a complete set of orthonormal eigenvectors. Positive definite matrices are even better.

## Symmetric Matrices

A **symmetric matrix** is one for which $A = A^T$. If a matrix has some special property (e.g. it's a Markov matrix), its eigenvalues and eigenvectors are likely to have special properties as well. For a symmetric matrix with real number entries, the eigenvalues are real numbers and it's possible to choose a complete set of eigenvectors that are perpendicular (or even orthonormal).

If $A$ has $n$ independent eigenvectors we can write $A = S\Lambda S^{-1}$. If $A$ is symmetric we can write

$$
A = Q\Lambda Q^{-1} = Q\Lambda Q^T,
$$

where $Q$ is an orthogonal matrix. Mathematicians call this the **spectral theorem** and think of the eigenvalues as the "spectrum" of the matrix. In mechanics it's called the **principal axis theorem**.

In addition, any matrix of the form $Q\Lambda Q^T$ will be symmetric.

## Real Eigenvalues

Why are the eigenvalues of a symmetric matrix real? Suppose $A$ is symmetric and $Ax = \lambda x$. Then we can conjugate to get $\bar{A}\bar{x} = \bar{\lambda}\bar{x}$. If the entries of $A$ are real, this becomes $A\bar{x} = \bar{\lambda}\bar{x}$. (This proves that complex eigenvalues of real valued matrices come in conjugate pairs.)

Now transpose to get $\bar{x}^T A^T = \bar{x}^T \bar{\lambda}$. Because $A$ is symmetric we now have $\bar{x}^T A = \bar{x}^T \bar{\lambda}$. Multiplying both sides of this equation on the right by $x$ gives:

$$
\bar{x}^T A x = \bar{x}^T \bar{\lambda} x.
$$

On the other hand, we can multiply $Ax = \lambda x$ on the left by $\bar{x}^T$ to get:

$$
\bar{x}^T A x = \bar{x}^T \lambda x.
$$

Comparing the two equations we see that $\bar{x}^T \bar{\lambda} x = \bar{x}^T \lambda x$ and, unless $\bar{x}^T x$ is zero, we can conclude $\lambda = \bar{\lambda}$ is real.

How do we know $\bar{x}^T x \ne 0$?

$$
\bar{x}^T x = \begin{bmatrix} \bar{x}_1 & \bar{x}_2 & \cdots & \bar{x}_n \end{bmatrix} \begin{bmatrix} x_1 \\ x_2 \\ \vdots \\ x_n \end{bmatrix} = |x_1|^2 + |x_2|^2 + \cdots + |x_n|^2.
$$

If $x \ne 0$ then $\bar{x}^T x \ne 0$.

With complex vectors, as with complex numbers, multiplying by the conjugate is often helpful.

Symmetric matrices with real entries have $A = A^T$, real eigenvalues, and perpendicular eigenvectors. If $A$ has complex entries, then it will have real eigenvalues and perpendicular eigenvectors if and only if $A = \bar{A}^T$. (The proof of this follows the same pattern.)

## Projection onto Eigenvectors

If $A = A^T$, we can write:

$$
A = Q\Lambda Q^T = \begin{bmatrix} q_1 & q_2 & \cdots & q_n \end{bmatrix} \begin{bmatrix} \lambda_1 & & & \\ & \lambda_2 & & \\ & & \ddots & \\ & & & \lambda_n \end{bmatrix} \begin{bmatrix} q_1^T \\ q_2^T \\ \vdots \\ q_n^T \end{bmatrix} = \lambda_1 q_1 q_1^T + \lambda_2 q_2 q_2^T + \cdots + \lambda_n q_n q_n^T.
$$

The matrix $q_k q_k^T$ is the projection matrix onto $q_k$, so **every symmetric matrix is a combination of perpendicular projection matrices**.

## Information about Eigenvalues

If we know that eigenvalues are real, we can ask whether they are positive or negative. (Remember that the signs of the eigenvalues are important in solving systems of differential equations.)

For very large matrices $A$, it's impractical to compute eigenvalues by solving $|A - \lambda I| = 0$. However, it's not hard to compute the pivots, and **the signs of the pivots of a symmetric matrix are the same as the signs of the eigenvalues**:

$$
\text{number of positive pivots} = \text{number of positive eigenvalues}.
$$

Because the eigenvalues of $A + bI$ are just $b$ more than the eigenvalues of $A$, we can use this fact to find which eigenvalues of a symmetric matrix are greater or less than any real number $b$. This tells us a lot about the eigenvalues of $A$ even if we can't compute them directly.

## Positive Definite Matrices

A **positive definite matrix** is a symmetric matrix $A$ for which all eigenvalues are positive. A good way to tell if a matrix is positive definite is to check that all its pivots are positive.

Let $A = \begin{bmatrix} 5 & 2 \\ 2 & 3 \end{bmatrix}$. The pivots of this matrix are 5 and $(\det A)/5 = 11/5$. The matrix is symmetric and its pivots (and therefore eigenvalues) are positive, so $A$ is a positive definite matrix. Its eigenvalues are the solutions to:

$$
|A - \lambda I| = \lambda^2 - 8\lambda + 11 = 0
$$

i.e. $4 \pm \sqrt{5}$.

The determinant of a positive definite matrix is always positive but the determinant of $\begin{bmatrix} -1 & 0 \\ 0 & -3 \end{bmatrix}$ is also positive, and that matrix isn't positive definite. If all of the **subdeterminants** of $A$ are positive (determinants of the $k \times k$ matrices in the upper left corner of $A$, where $1 \le k \le n$), then $A$ is positive definite.

The subject of positive definite matrices brings together what we've learned about pivots, determinants and eigenvalues of square matrices. Soon we'll have a chance to bring together what we've learned in this course and apply it to non-square matrices.
