# Exercises: Markov Matrices; Fourier Series

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 24.1

(6.4 #7. Introduction to Linear Algebra: Strang)

a) Find a symmetric matrix $\begin{bmatrix} 1 & b \\ b & 1 \end{bmatrix}$ that has a negative eigenvalue.

b) How do you know it must have a negative pivot?

c) How do you know it can't have two negative eigenvalues?

<details>
<summary>Solution</summary>

a) The eigenvalues of that matrix are $1 \pm b$. If $b > 1$ or $b < -1$, the matrix has a negative eigenvalue.

b) (For a symmetric matrix) the pivots have the same signs as the eigenvalues (the number of negative pivots equals the number of negative eigenvalues). If the matrix has a negative eigenvalue, then it must have a negative pivot.

c) To obtain one negative eigenvalue, we choose either $b > 1$ or $b < -1$ (as stated in part (a)). If we choose $b > 1$, then $\lambda_1 = 1 + b$ is positive while $\lambda_2 = 1 - b$ is negative. If we choose $b < -1$, then $\lambda_1 = 1 + b$ is negative while $\lambda_2 = 1 - b$ is positive. Therefore this matrix cannot have two negative eigenvalues. (Another way to see this: the two eigenvalues sum to the trace, 2, so they cannot both be negative.)

</details>

## Problem 24.2

(6.4 #23.) Which of these classes of matrices do $A$ and $B$ belong to: invertible, orthogonal, projection, permutation, diagonalizable, Markov?

$$
A = \begin{bmatrix} 0 & 0 & 1 \\ 0 & 1 & 0 \\ 1 & 0 & 0 \end{bmatrix}, \qquad B = \frac{1}{3}\begin{bmatrix} 1 & 1 & 1 \\ 1 & 1 & 1 \\ 1 & 1 & 1 \end{bmatrix}.
$$

Which of these factorizations are possible for $A$ and $B$: $LU$, $QR$, $S\Lambda S^{-1}$, or $Q\Lambda Q^T$?

<details>
<summary>Solution</summary>

a) For $A$:

| Fact | Conclusion |
|---|---|
| $\det A = -1 \ne 0$ | $A$ is invertible |
| $AA^T = I$ | $A$ is orthogonal |
| $A^2 = I \ne A$ | $A$ is not a projection |
| Each row and column has exactly one 1, with 0's elsewhere | $A$ is a permutation |
| $A = A^T$, so $A$ is symmetric | $A$ is diagonalizable |
| Each column of $A$ sums to one (and the entries are nonnegative) | $A$ is Markov |

$A = LU$ is not possible because $a_{11} = 0$ (without row exchanges there is no first pivot). $QR$ is possible because $A$ has independent columns, $S\Lambda S^{-1}$ is possible because it is diagonalizable, and $Q\Lambda Q^T$ is possible because it is symmetric.

b) For $B$:

| Fact | Conclusion |
|---|---|
| $\det B = 0$ | $B$ is not invertible |
| $BB^T \ne I$ | $B$ is not orthogonal |
| $B^2 = B$ | $B$ is a projection |
| $B$ does not have exactly one 1 in each row and column | $B$ is not a permutation |
| $B = B^T$, so $B$ is symmetric | $B$ is diagonalizable |
| Each column of $B$ sums to one (and the entries are nonnegative) | $B$ is Markov |

$B = LU$ is possible but $U$ only contains one nonzero pivot. $QR$ is not possible because $B$ has dependent columns, $S\Lambda S^{-1}$ is possible because it is diagonalizable, and $Q\Lambda Q^T$ is possible because it is symmetric.

</details>

## Problem 24.3

(8.3 #11.) Complete $A$ to a Markov matrix and find the steady state eigenvector. When $A$ is a symmetric Markov matrix, why is $x_1 = (1, \ldots, 1)$ its steady state?

$$
A = \begin{bmatrix} .7 & .1 & .2 \\ .1 & .6 & .3 \\ \ \ & \ \ & \ \ \end{bmatrix}.
$$

<details>
<summary>Solution</summary>

Matrix $A$ becomes

$$
A = \begin{bmatrix} .7 & .1 & .2 \\ .1 & .6 & .3 \\ .2 & .3 & .5 \end{bmatrix},
$$

The steady state vector is $(1, 1, 1)$. When $A$ is a symmetric Markov matrix, the elements of each **row** also sum to one. The elements of each row of $A - I$ then sum to zero. Since the steady state vector $x$ is the eigenvector associated with eigenvalue $\lambda = 1$, we solve $(A - \lambda I)x = (A - I)x = 0$ to get $x = (1, \ldots, 1)$.

</details>
