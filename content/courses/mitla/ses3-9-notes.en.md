# Exam 3 Review

> This page is the original English lecture summary from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the figures.

The exam will cover the material through the singular value decomposition. Linear transformations and change of basis will be covered on the final.

The main topics on this exam are:

- Eigenvalues and eigenvectors
- Differential equations $\dfrac{du}{dt} = Au$ and exponentials $e^{At}$
- Symmetric matrices $A = A^T$: These always have real eigenvalues, and they always have "enough" eigenvectors. The eigenvector matrix $Q$ can be an orthogonal matrix, with $A = Q\Lambda Q^T$.
- Positive definite matrices
- Similar matrices $B = M^{-1}AM$. Matrices $A$ and $B$ have the same eigenvalues; powers of $A$ will "look like" powers of $B$.
- Singular value decomposition

## Sample Problems

### 1. Differential Equation with a Skew Symmetric Matrix

This is a question about a differential equation with a skew symmetric matrix. Suppose

$$
\frac{du}{dt} = Au = \begin{bmatrix} 0 & -1 & 0 \\ 1 & 0 & -1 \\ 0 & 1 & 0 \end{bmatrix} u.
$$

The general solution to this equation will look like

$$
u(t) = c_1e^{\lambda_1t}x_1 + c_2e^{\lambda_2t}x_2 + c_3e^{\lambda_3t}x_3.
$$

**a) What are the eigenvalues of $A$?**

The matrix $A$ is singular; the first and third rows are dependent, so one eigenvalue is $\lambda_1 = 0$. We might also notice that $A$ is antisymmetric ($A^T = -A$) and realize that its eigenvalues will be imaginary.

To find the other two eigenvalues, we'll solve the equation $|A - \lambda I| = 0$:

$$
\begin{vmatrix} -\lambda & -1 & 0 \\ 1 & -\lambda & -1 \\ 0 & 1 & -\lambda \end{vmatrix} = -\lambda^3 - 2\lambda = 0.
$$

We conclude $\lambda_2 = \sqrt2\,i$ and $\lambda_3 = -\sqrt2\,i$.

At this point we know that our solution will look like:

$$
u(t) = c_1x_1 + c_2e^{\sqrt2\,it}x_2 + c_3e^{-\sqrt2\,it}x_3.
$$

We can now see that the solution doesn't increase without bound or decay to zero. The size of $e^{i\theta}$ is the same for any $\theta$; the exponentials here correspond to points on the unit circle.

**b) The solution is periodic. When does it return to its original value? (What is its period?)**

This is not likely to be on the exam, but we can quickly remark that $e^{\sqrt2\,it} = e^0$ when $\sqrt2\,t = 2\pi$, or when $t = \pi\sqrt2$.

**c) Show that two eigenvectors of $A$ are orthogonal.**

The eigenvectors of a symmetric matrix or a skew symmetric matrix are always orthogonal. One choice of eigenvectors of $A$ is:

$$
x_1 = \begin{bmatrix} 1 \\ 0 \\ 1 \end{bmatrix}, \qquad x_2 = \begin{bmatrix} -1 \\ \sqrt2\,i \\ 1 \end{bmatrix}, \qquad x_3 = \begin{bmatrix} 1 \\ \sqrt2\,i \\ -1 \end{bmatrix}.
$$

Don't forget to conjugate the first vector when computing the inner product of vectors with complex number entries.

[Translator's note: Checking against the matrix $A$ above, $Ax_2 = (-\sqrt2\,i, -2, \sqrt2\,i) = -\sqrt2\,i\,x_2$, so $x_2$ here corresponds to $\lambda_3 = -\sqrt2\,i$ and $x_3$ to $\lambda_2 = \sqrt2\,i$; the conclusion that the eigenvectors are pairwise orthogonal is unchanged.]

**d) The solution to this differential equation is $u(t) = e^{At}u(0)$. How would we compute $e^{At}$?**

If $A = S\Lambda S^{-1}$ then $e^{At} = Se^{\Lambda t}S^{-1}$ where

$$
e^{\Lambda t} = \begin{bmatrix} e^{\lambda_1t} & & \\ & \ddots & \\ & & e^{\lambda_nt} \end{bmatrix}.
$$

So $e^{At}$ comes from the eigenvalues in $\Lambda$ and the eigenvectors in $S$.

**Fact**: A matrix has orthogonal eigenvectors exactly when $AA^T = A^TA$; i.e. when $A$ commutes with its transpose. This is true of symmetric, skew symmetric and orthogonal matrices.

[Translator's note: For complex matrices, the condition should be written $AA^H = A^HA$; such matrices are called normal matrices.]

### 2. Deducing Properties of the Matrix from its Eigenvalues and Eigenvectors

We're told that a three by three matrix $A$ has eigenvalues $\lambda_1 = 0$, $\lambda_2 = c$ and $\lambda_3 = 2$ and eigenvectors

$$
x_1 = \begin{bmatrix} 1 \\ 1 \\ 1 \end{bmatrix}, \qquad x_2 = \begin{bmatrix} 1 \\ -1 \\ 0 \end{bmatrix}, \qquad x_3 = \begin{bmatrix} 1 \\ 1 \\ -2 \end{bmatrix}.
$$

**a) For which $c$ is the matrix diagonalizable?**

The matrix is diagonalizable if it has 3 independent eigenvectors. Not only are $x_1$, $x_2$ and $x_3$ independent, they're orthogonal. So the matrix is diagonalizable for all values of $c$.

**b) For which values of $c$ is the matrix symmetric?**

If $A = Q\Lambda Q^T$ is symmetric its eigenvalues (the entries of $\Lambda$) are real. On the other hand, if $c$ is real, then $A^T = (Q^T)^T\Lambda^TQ^T = Q\Lambda Q^T = A$ is symmetric. The matrix is symmetric for all real numbers $c$.

(Here $Q$ consists of the three eigenvectors, normalized.)

**c) For which values of $c$ is the matrix positive definite?**

All positive definite matrices are symmetric, so $c$ must be real. The eigenvalues of a positive definite matrix must be positive. The eigenvalue 0 is not positive, so this matrix is not positive definite for any values of $c$. (If $c \ge 0$ then the matrix is positive semidefinite.)

**d) Is it a Markov matrix?**

In a Markov matrix, one eigenvalue is 1 and the other eigenvalues have absolute value at most 1. Because $\lambda_3 = 2$, this cannot be a Markov matrix for any value of $c$.

**e) Could $P = \tfrac12 A$ be a projection matrix?**

Projection matrices are real and symmetric so their eigenvalues are real. In addition, we know that their eigenvalues are 1 and 0 because $P^2 = P$ implies $\lambda^2 = \lambda$. So $\tfrac12 A$ could be a projection matrix if $c = 0$ or $c = 2$.

Note that it was the fact that the eigenvectors were orthogonal that made it possible to answer many of these questions.

## Singular Value Decomposition

Singular value decomposition (SVD) is a factorization

$$
A = (\text{orthogonal})(\text{diagonal})(\text{orthogonal}) = U\Sigma V^T.
$$

We can do this for any matrix $A$. The key is to look at the symmetric matrix $A^TA = V\Sigma^T\Sigma V^T$; here $V$ is the eigenvector matrix for $A^TA$ and $\Sigma^T\Sigma$ is the matrix of eigenvalues $\sigma_i^2$ of $A^TA$. Similarly, $AA^T = U\Sigma\Sigma^TU^T$ and $U$ is the eigenvector matrix for $AA^T$. (Note that we can introduce a sign error if we're unlucky in choosing eigenvectors for the columns of $U$. To avoid this, use the formula $Av_i = \sigma_i u_i$ to calculate $U$ from $V$.)

On the exam, you might be asked to find the SVD of a matrix $A$ or you might be given information on $U$, $\Sigma$ and $V$ and asked about $A$.

### 3. Deducing A from Σ

Suppose $\Sigma = \begin{bmatrix} 3 & 0 \\ 0 & 2 \end{bmatrix}$ and $U$ and $V$ each have two columns.

**a) What can we say about $A$?**

We know $A$ is a two by two matrix, and because $U$, $V$ and $\Sigma$ are all invertible we know $A$ is nonsingular.

**b) What if $\Sigma = \begin{bmatrix} 3 & 0 \\ 0 & -5 \end{bmatrix}$?**

This is not a valid possibility for $\Sigma$. The singular values – the diagonal entries of $\Sigma$ – are never negative in a singular value decomposition.

**c) What if $\Sigma = \begin{bmatrix} 3 & 0 \\ 0 & 0 \end{bmatrix}$?**

Then $A$ is a singular matrix of rank 1 and its nullspace has dimension 1. The four fundamental subspaces associated with $A$ are spanned by orthonormal bases made up of selected columns of $U$ and $V$. In this example, the second column of $V$ is a basis for the nullspace of $A$.

### 4. A Matrix that is Both Symmetric and Orthogonal

We're told that $A$ is symmetric and orthogonal.

**a) What can we say about its eigenvalues?**

The eigenvalues of symmetric matrices are real. The eigenvalues of orthogonal matrices $Q$ have $|\lambda| = 1$; multiplication by an orthogonal matrix doesn't change the length of a vector. So the eigenvalues of $A$ can only be 1 or $-1$.

**b) True or false: $A$ is sure to be positive definite.**

False – it could have an eigenvalue of $-1$, as in $\begin{bmatrix} 1 & 0 \\ 0 & -1 \end{bmatrix}$.

**c) True or false: $A$ has no repeated eigenvalues.**

False – if $A$ is a three by three matrix or larger, it's guaranteed to have repeated eigenvalues because every $\lambda$ is 1 or $-1$.

**d) Is $A$ diagonalizable?**

Yes, because all symmetric and all orthogonal matrices can be diagonalized. In fact, we can choose the eigenvectors of $A$ to be orthogonal.

**e) Is $A$ nonsingular?**

Yes; orthogonal matrices are all nonsingular.

**f) Show that $P = \tfrac12(A + I)$ is a projection matrix.**

We could check that $P$ is symmetric and that $P^2 = P$:

$$
P^2 = \left(\tfrac12(A + I)\right)^2 = \tfrac14(A^2 + 2A + I).
$$

Because $A$ is orthogonal and symmetric, $A^2 = A^TA = I$, so

$$
P^2 = \tfrac14(A^2 + 2A + I) = \tfrac12(A + I) = P.
$$

Or we could note that since the eigenvalues of $A$ are 1 and $-1$ then the eigenvalues of $\tfrac12(A + I)$ must be 1 and 0.

These questions all dealt with eigenvalues and special matrices; that's what the exam is about.
