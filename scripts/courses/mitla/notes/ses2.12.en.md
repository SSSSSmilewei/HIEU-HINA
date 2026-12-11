# Exam 2 Review

> This page is the original English lecture summary from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the figures.

## Material Covered by the Exam

- **Orthogonal matrices** $Q = \begin{bmatrix} q_1 & \cdots & q_n \end{bmatrix}$, $Q^T Q = I$.
  - Projections – the Least Squares "best fit" solution to $Ax = b$.
  - The Gram-Schmidt process for getting an orthonormal basis from any basis.
- **Determinants** $\det A$
  - Properties 1–3 that define the determinant.
  - The big formula for the determinant with $n!$ terms, each with $+$ or $-$.
  - The cofactors formula, leading to a formula for $A^{-1}$.
- **Eigenvalues** $Ax = \lambda x$
  - $\det(A - \lambda I) = 0$.
  - Diagonalization: If $A$ has $n$ independent eigenvectors, then $S^{-1}AS = \Lambda$ (this is $Ax = \lambda x$ for all $n$ eigenvectors at once).
  - Powers of $A$: $A^k = (S\Lambda S^{-1})^k = S\Lambda^k S^{-1}$.

## Sample Questions

### 1. Projection onto a Line

Let $a = \begin{bmatrix} 2 \\ 1 \\ 2 \end{bmatrix}$.

a) Find the projection matrix $P$ that projects onto $a$.

To answer this, we just use the formula for $P$. Ordinarily $P = A(A^T A)^{-1}A^T$, but here $A$ is a column vector so:

$$
P = \frac{aa^T}{a^T a} = \frac{1}{9} \begin{bmatrix} 4 & 2 & 4 \\ 2 & 1 & 2 \\ 4 & 2 & 4 \end{bmatrix}.
$$

b) What is the rank of $P$?

$P$ has rank 1 because each of its columns is some multiple of its second column, or because it projects onto a one dimensional subspace.

c) What is the column space of $P$?

The line determined by $a$.

d) What are the eigenvalues of $P$?

Since $P$ has rank 1 we know it has a repeated eigenvalue of 0. We can use its trace or the fact that it's a projection matrix to find that $P$ has the eigenvalue 1. The eigenvalues of $P$ are 0, 0 and 1.

e) Find an eigenvector of $P$ that has eigenvalue 1.

Eigenvector $a = \begin{bmatrix} 2 \\ 1 \\ 2 \end{bmatrix}$ has eigenvalue one. Because $P$ is a projection matrix, any vector in the space it's projecting onto will be an eigenvector with eigenvalue 1.

f) Suppose $u_{k+1} = Pu_k$ with initial condition $u_0 = \begin{bmatrix} 9 \\ 9 \\ 0 \end{bmatrix}$. Find $u_k$.

We're repeatedly projecting a vector onto a line:

$$
u_1 = Pu_0 = a\frac{a^T u_0}{a^T a} = \frac{27}{9}a = 3a = \begin{bmatrix} 6 \\ 3 \\ 6 \end{bmatrix}.
$$

$u_2$ is the projection of $u_1$ onto the line determined by $a$. But $u_1$ already lies on the line through $a$. In fact, $u_k = P^k u_0 = Pu_0 = \begin{bmatrix} 6 \\ 3 \\ 6 \end{bmatrix}$.

g) The exam might have a difference equation $u_{k+1} = Au_k$ in which $A$ is not a projection matrix with $P^k = P$. In that case we would find its eigenvalues and eigenvectors to calculate $u_0 = c_1x_1 + c_2x_2 + c_3x_3$. Then $u_k = c_1\lambda_1^k x_1 + c_2\lambda_2^k x_2 + c_3\lambda_3^k x_3$. (For the projection matrix $P$ above, two eigenvalues are 0 and the third is 1, so two terms vanish and for the third $\lambda^k = 1$. Then $u_1 = u_2 = u_3 = \cdots$.)

### 2. Least Squares

We're given the following data points:

| $t$ | $y$ |
|---|---|
| 1 | 4 |
| 2 | 5 |
| 3 | 8 |

a) Find the straight line through the origin that best fits these points.

The equation of this line will be $y = Dt$. There's only one unknown, $D$. We would like a solution to the 3 equations:

$$
1 \cdot D = 4, \qquad 2 \cdot D = 5, \qquad 3 \cdot D = 8,
$$

or $\begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix} D = \begin{bmatrix} 4 \\ 5 \\ 8 \end{bmatrix}$, if we put this in the form $Ax = b$. To find the best value for $D$ we solve the equation:

$$
A^T A\hat{D} = A^T b: \qquad 14\hat{D} = 38, \qquad \hat{D} = \frac{38}{14} = \frac{19}{7}.
$$

We conclude that the best fit line through the origin is $y = \dfrac{19}{7}t$. We can roughly check our answer by noting that the line $y = 3t$ runs fairly close to the data points.

b) What vector did we just project onto what line?

There are two ways to think about least squares problems. The first is to think about the best fit line in the $ty$-plane. The other way is to think in terms of projections – we're projecting $b = \begin{bmatrix} 4 \\ 5 \\ 8 \end{bmatrix}$ onto the column space of $A$ (the line through $(1, 2, 3)$) to get as close as possible to a solution to $Ax = b$.

### 3. Two Orthogonal Vectors in a Plane

The vectors $a_1 = \begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix}$ and $a_2 = \begin{bmatrix} 1 \\ 1 \\ 1 \end{bmatrix}$ determine a plane. Find two orthogonal vectors in the plane.

To answer this question we use the Gram-Schmidt process. We start with $a_1$ and find a second vector $B$ perpendicular to $a_1$ by subtracting the component of $a_2$ that lies in the $a_1$ direction:

$$
B = a_2 - \frac{a_1^T a_2}{a_1^T a_1}a_1 = \begin{bmatrix} 1 \\ 1 \\ 1 \end{bmatrix} - \frac{6}{14}\begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix} = \begin{bmatrix} 1 \\ 1 \\ 1 \end{bmatrix} - \begin{bmatrix} 3/7 \\ 6/7 \\ 9/7 \end{bmatrix} = \begin{bmatrix} 4/7 \\ 1/7 \\ -2/7 \end{bmatrix}.
$$

Because the dot product of $a_1$ and $B$ is zero, we know this answer is correct. These are our orthogonal vectors.

### 4. Eigenvalues and Invertibility

We're given a 4 by 4 matrix $A$ with eigenvalues $\lambda_1, \lambda_2, \lambda_3, \lambda_4$.

a) What conditions must the $\lambda_i$ satisfy for the matrix to be invertible?

$A$ is invertible if and only if none of the $\lambda_i$ are 0. If one of the $\lambda_i$ is zero, then there is a non-zero vector in the nullspace of $A$ and $A$ is not invertible.

b) What is $\det A^{-1}$?

The eigenvalues of $A^{-1}$ are the inverses of the eigenvalues of $A$, so $\det A^{-1} = \dfrac{1}{\lambda_1}\cdot\dfrac{1}{\lambda_2}\cdot\dfrac{1}{\lambda_3}\cdot\dfrac{1}{\lambda_4}$.

c) What is $\operatorname{trace}(A + I)$?

We know the trace of $A$ is the sum of the eigenvalues of $A$, so $\operatorname{trace}(A + I) = (\lambda_1 + 1) + (\lambda_2 + 1) + (\lambda_3 + 1) + (\lambda_4 + 1) = \lambda_1 + \lambda_2 + \lambda_3 + \lambda_4 + 4$.

### 5. Determinants of Tridiagonal Matrices

Remember the family of tridiagonal matrices; for example:

$$
A_4 = \begin{bmatrix} 1 & 1 & 0 & 0 \\ 1 & 1 & 1 & 0 \\ 0 & 1 & 1 & 1 \\ 0 & 0 & 1 & 1 \end{bmatrix}.
$$

Let $D_n = \det A_n$.

a) Use cofactors to show that $D_n = aD_{n-1} + bD_{n-2}$ and find values for $a$ and $b$.

Using the cofactor formula we find that the determinant of $A_4$ is:

$$
D_4 = 1\begin{vmatrix} 1 & 1 & 0 \\ 1 & 1 & 1 \\ 0 & 1 & 1 \end{vmatrix} - 1\begin{vmatrix} 1 & 1 & 0 \\ 0 & 1 & 1 \\ 0 & 1 & 1 \end{vmatrix} + 0 - 0 = 1 \cdot D_3 - 1 \cdot 1 \cdot D_2 = D_3 - D_2.
$$

In general, $D_n = D_{n-1} - D_{n-2}$. The answer is $a = 1$ and $b = -1$.

b) In part (a) you found a recurrence relation $D_n = aD_{n-1} + bD_{n-2}$. Find a way to predict the value of $D_n$ for any $n$. Note: if your computations are all correct it should be true that $\lambda_1^6 = \lambda_2^6 = 1$.

We can quickly compute $D_1 = 1$ and $D_2 = \begin{vmatrix} 1 & 1 \\ 1 & 1 \end{vmatrix} = 0$. We set up the system for $D_n = D_{n-1} - D_{n-2}$:

$$
\begin{bmatrix} D_n \\ D_{n-1} \end{bmatrix} = \begin{bmatrix} 1 & -1 \\ 1 & 0 \end{bmatrix} \begin{bmatrix} D_{n-1} \\ D_{n-2} \end{bmatrix},
$$

This gives an equation of the form $u_k = Au_{k-1}$.

To find the eigenvalues $\lambda_i$, solve $\det(A - \lambda I) = 0$:

$$
\begin{vmatrix} 1 - \lambda & -1 \\ 1 & -\lambda \end{vmatrix} = \lambda^2 - \lambda + 1 = 0.
$$

The quadratic formula gives us $\lambda = \dfrac{1 \pm \sqrt{1 - 4}}{2}$, so:

$$
\lambda_1 = \frac{1 + \sqrt{3}i}{2} = e^{i\pi/3}, \qquad \lambda_2 = \frac{1 - \sqrt{3}i}{2} = e^{-i\pi/3}.
$$

The magnitude of these complex numbers is 1. This tells us that the system is stable. The fact that $\lambda_1^6 = \lambda_2^6 = 1$ tells us that $A^6 = I$ and so the sequence of vectors $u_k = Au_{k-1}$ will repeat every 6 steps.

To finish answering the problem, we can use the recurrence relation $D_n = D_{n-1} - D_{n-2}$ starting from $D_1 = 1$ and $D_2 = 0$ to find $D_3 = -1$, $D_4 = -1$, $D_5 = 0$ and $D_6 = 1$. The sequence will then repeat, with $D_7 = D_1 = 1$, $D_8 = D_2 = 0$ and so on. If $n = 6j + k$ for positive integers $j$ and $k$, then $D_n = D_k$.

### 6. A Family of Symmetric Matrices

Consider the following family of symmetric matrices:

$$
A_2 = \begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}, \quad A_3 = \begin{bmatrix} 0 & 1 & 0 \\ 1 & 0 & 2 \\ 0 & 2 & 0 \end{bmatrix}, \quad A_4 = \begin{bmatrix} 0 & 1 & 0 & 0 \\ 1 & 0 & 2 & 0 \\ 0 & 2 & 0 & 3 \\ 0 & 0 & 3 & 0 \end{bmatrix}, \quad \ldots
$$

a) Find the projection matrix $P$ onto the column space of $A_3$.

We know that $A_3$ is singular because column 3 is a multiple of column 1, so $P$ is a projection matrix onto a plane. Columns 1 and 2 form a basis for the column space of $A_3$, so we could use the formula $P = A(A^T A)^{-1}A^T$ with $A = \begin{bmatrix} 0 & 1 \\ 1 & 0 \\ 0 & 2 \end{bmatrix}$ to find:

$$
P = \begin{bmatrix} 1/5 & 0 & 2/5 \\ 0 & 1 & 0 \\ 2/5 & 0 & 4/5 \end{bmatrix}.
$$

However, there may be a quicker way to solve this problem. To check our work we multiply $P$ by the column vectors of $A$ to see that $PA = A$.

b) What are the eigenvalues and eigenvectors of $A_3$?

$$
|A_3 - \lambda I| = \begin{vmatrix} -\lambda & 1 & 0 \\ 1 & -\lambda & 2 \\ 0 & 2 & -\lambda \end{vmatrix} = -\lambda^3 + 5\lambda.
$$

Setting $|A_3 - \lambda I| = 0$ gives us $\lambda(-\lambda^2 + 5) = 0$, so $\lambda_1 = 0$, $\lambda_2 = \sqrt{5}$, $\lambda_3 = -\sqrt{5}$. We check that the trace of $A_3$ equals the sum of its eigenvalues.

Next we solve $(A_3 - \lambda I)x = 0$ to find our eigenvectors. A good strategy for doing this is to choose one component of $x$ to set equal to 1, then determine what the other components of $x$ must be for the product to equal the zero vector.

$(A_3 - 0I)x = 0$ has the solution $x_1 = \begin{bmatrix} -2 \\ 0 \\ 1 \end{bmatrix}$.

$(A_3 - \sqrt{5}I)x = 0$ has the solution $x_2 = \begin{bmatrix} 1 \\ \sqrt{5} \\ 2 \end{bmatrix}$.

$(A_3 + \sqrt{5}I)x = 0$ has the solution $x_3 = \begin{bmatrix} 1 \\ -\sqrt{5} \\ 2 \end{bmatrix}$.

If time permits, we can check this answer by multiplying each eigenvector by $A_3$.

c) (This is not difficult.) What is the projection matrix onto the column space of $A_4$?

How could this not be difficult? If $A_4$ is invertible, then its column space is $\mathbb{R}^4$ and the answer is $P = I$.

To confirm that $A_4$ is invertible, we can check that its determinant is non-zero. This is not difficult if we use cofactors:

$$
\det A_4 = (-1)\left(1 \cdot \begin{vmatrix} 0 & 3 \\ 3 & 0 \end{vmatrix} + 2 \cdot \begin{vmatrix} 0 & 3 \\ 0 & 0 \end{vmatrix}\right) = 9.
$$

Because $A_4$ is invertible, the projection matrix onto its column space is $I$.

d) Bonus question: Prove or disprove that $A_n$ is singular if $n$ is odd and invertible if $n$ is even.
