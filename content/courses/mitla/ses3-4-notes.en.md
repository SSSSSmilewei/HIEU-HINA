# Similar Matrices and Jordan Form

> This page is the original English lecture summary from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the figures.

We've nearly covered the entire heart of linear algebra – once we've finished singular value decompositions we'll have seen all the most central topics.

## AᵀA is Positive Definite

A matrix is positive definite if $x^T Ax > 0$ for all $x \ne 0$. This is a very important class of matrices; positive definite matrices appear in the form of $A^T A$ when computing least squares solutions. In many situations, a rectangular matrix is multiplied by its transpose to get a square matrix.

Given a symmetric positive definite matrix $A$, is its inverse also symmetric and positive definite? Yes, because if the (positive) eigenvalues of $A$ are $\lambda_1, \lambda_2, \ldots, \lambda_d$ then the eigenvalues $1/\lambda_1, 1/\lambda_2, \ldots, 1/\lambda_d$ of $A^{-1}$ are also positive.

If $A$ and $B$ are positive definite, is $A + B$ positive definite? We don't know much about the eigenvalues of $A + B$, but we can use the properties $x^T Ax > 0$ and $x^T Bx > 0$ to show that $x^T(A + B)x > 0$ for $x \ne 0$ and so $A + B$ is also positive definite.

Now suppose $A$ is a rectangular ($m \times n$) matrix. $A$ is almost certainly not symmetric, but $A^T A$ is square and symmetric. Is $A^T A$ positive definite? We'd rather not try to find the eigenvalues or the pivots of this matrix, so we ask when $x^T A^T Ax$ is positive.

Simplifying $x^T A^T Ax$ is just a matter of moving parentheses:

$$
x^T(A^T A)x = (Ax)^T(Ax) = |Ax|^2 \ge 0.
$$

The only remaining question is whether $Ax = 0$. If $A$ has rank $n$ (independent columns), then $x^T(A^T A)x = 0$ only if $x = 0$, so $A^T A$ is positive definite.

Another nice feature of positive definite matrices is that you never have to do row exchanges when row reducing – there are never 0's or unsuitably small numbers in their pivot positions.

## Similar Matrices A and B = M⁻¹AM

Two square matrices $A$ and $B$ are **similar** if $B = M^{-1}AM$ for some matrix $M$. This allows us to put matrices into families in which all the matrices in a family are similar to each other. Then each family can be represented by a diagonal (or nearly diagonal) matrix.

### Distinct Eigenvalues

If $A$ has a full set of eigenvectors we can create its eigenvector matrix $S$ and write $S^{-1}AS = \Lambda$. So $A$ is similar to $\Lambda$ (choosing $M$ to be this $S$).

If $A = \begin{bmatrix} 2 & 1 \\ 1 & 2 \end{bmatrix}$ then $\Lambda = \begin{bmatrix} 3 & 0 \\ 0 & 1 \end{bmatrix}$, and so $A$ is similar to $\begin{bmatrix} 3 & 0 \\ 0 & 1 \end{bmatrix}$. But $A$ is also similar to:

$$
\underbrace{\begin{bmatrix} 1 & -4 \\ 0 & 1 \end{bmatrix}}_{M^{-1}} \underbrace{\begin{bmatrix} 2 & 1 \\ 1 & 2 \end{bmatrix}}_{A} \underbrace{\begin{bmatrix} 1 & 4 \\ 0 & 1 \end{bmatrix}}_{M} = \begin{bmatrix} 1 & -4 \\ 0 & 1 \end{bmatrix} \begin{bmatrix} 2 & 9 \\ 1 & 6 \end{bmatrix} = \underbrace{\begin{bmatrix} -2 & -15 \\ 1 & 6 \end{bmatrix}}_{B}.
$$

In addition, $B$ is similar to $\Lambda$. All these similar matrices have the same eigenvalues, 3 and 1; we can check this by computing the trace and determinant of $A$ and $B$.

**Similar matrices have the same eigenvalues!**

In fact, the matrices similar to $A$ are all the 2 × 2 matrices with eigenvalues 3 and 1. Some other members of this family are $\begin{bmatrix} 3 & 7 \\ 0 & 1 \end{bmatrix}$ and $\begin{bmatrix} 1 & 7 \\ 0 & 3 \end{bmatrix}$.

To prove that similar matrices have the same eigenvalues, suppose $Ax = \lambda x$. We modify this equation to include $B = M^{-1}AM$:

$$
\begin{aligned}
AMM^{-1}x &= \lambda x \\
M^{-1}AMM^{-1}x &= \lambda M^{-1}x \\
BM^{-1}x &= \lambda M^{-1}x.
\end{aligned}
$$

The matrix $B$ has the same $\lambda$ as an eigenvalue. $M^{-1}x$ is the corresponding eigenvector.

If two matrices are similar, they have the same eigenvalues and the same number of independent eigenvectors (but probably not the same eigenvectors).

When we diagonalize $A$, we're finding a diagonal matrix $\Lambda$ that is similar to $A$. If two matrices have the same $n$ distinct eigenvalues, they'll be similar to the same diagonal matrix.

### Repeated Eigenvalues

If two eigenvalues of $A$ are the same, it may not be possible to diagonalize $A$. Suppose $\lambda_1 = \lambda_2 = 4$. One family of matrices with eigenvalues 4 and 4 contains only the matrix $\begin{bmatrix} 4 & 0 \\ 0 & 4 \end{bmatrix}$. The matrix $\begin{bmatrix} 4 & 1 \\ 0 & 4 \end{bmatrix}$ is not in this family.

There are two families of similar matrices with eigenvalues 4 and 4. The larger family includes $\begin{bmatrix} 4 & 1 \\ 0 & 4 \end{bmatrix}$. Each of the members of this family has only one (independent) eigenvector.

The matrix $\begin{bmatrix} 4 & 0 \\ 0 & 4 \end{bmatrix}$ is the only member of the other family, because for any invertible matrix $M$,

$$
M^{-1} \begin{bmatrix} 4 & 0 \\ 0 & 4 \end{bmatrix} M = 4M^{-1}M = \begin{bmatrix} 4 & 0 \\ 0 & 4 \end{bmatrix}.
$$

## Jordan Form

Camille Jordan found a way to choose a "most diagonal" representative from each family of similar matrices; this representative is said to be in **Jordan normal form**. For example, both $\begin{bmatrix} 4 & 1 \\ 0 & 4 \end{bmatrix}$ and $\begin{bmatrix} 4 & 0 \\ 0 & 4 \end{bmatrix}$ are in Jordan form. This form used to be the climax of linear algebra, but not any more. Numerical applications rarely need it.

We can find more members of the family represented by $\begin{bmatrix} 4 & 1 \\ 0 & 4 \end{bmatrix}$ by choosing diagonal entries to get a trace of 8, then choosing off-diagonal entries to get a determinant of 16:

$$
\begin{bmatrix} 4 & 1 \\ 0 & 4 \end{bmatrix}, \quad \begin{bmatrix} 5 & 1 \\ -1 & 3 \end{bmatrix}, \quad \begin{bmatrix} 4 & 0 \\ 17 & 4 \end{bmatrix}, \quad \begin{bmatrix} a & b \\ (8a - a^2 - 16)/b & 8 - a \end{bmatrix}.
$$

(None of these are diagonalizable, because if they were they would be similar to $\begin{bmatrix} 4 & 0 \\ 0 & 4 \end{bmatrix}$. That matrix is only similar to itself.)

What about this one?

$$
A = \begin{bmatrix} 0 & 1 & 0 & 0 \\ 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 \end{bmatrix}.
$$

Its eigenvalues are four zeros. Its rank is 2, so the dimension of its nullspace is $4 - 2 = 2$. It has two independent eigenvectors and two "missing" eigenvectors. When we look instead at

$$
B = \begin{bmatrix} 0 & 1 & 7 & 0 \\ 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 \end{bmatrix},
$$

its rank and the dimension of its nullspace are still 2, but it's not as nice as $A$. $B$ is similar to $A$, which is the Jordan normal form representative of this family. $A$ has a 1 above the diagonal for every missing eigenvector and the rest of its entries are 0.

Now consider:

$$
C = \begin{bmatrix} 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 1 \\ 0 & 0 & 0 & 0 \end{bmatrix}.
$$

Again it has rank 2 and its nullspace has dimension 2. Its four eigenvalues are 0. Surprisingly, it is **not** similar to $A$. We can see this by breaking the matrices into their **Jordan blocks**: $A$ consists of a 3 × 3 block and a 1 × 1 block, while $C$ consists of two 2 × 2 blocks.

A Jordan block $J_i$ has a repeated eigenvalue $\lambda_i$ on the diagonal, zeros below the diagonal and in the upper right hand corner, and ones above the diagonal:

$$
J_i = \begin{bmatrix} \lambda_i & 1 & 0 & \cdots & 0 \\ 0 & \lambda_i & 1 & & 0 \\ \vdots & & \ddots & \ddots & \vdots \\ 0 & 0 & & \lambda_i & 1 \\ 0 & 0 & \cdots & 0 & \lambda_i \end{bmatrix}.
$$

Two matrices may have the same eigenvalues and the same number of eigenvectors, but if their Jordan blocks are different sizes those matrices can not be similar.

**Jordan's theorem** says that every square matrix $A$ is similar to a Jordan matrix $J$, with Jordan blocks on the diagonal:

$$
J = \begin{bmatrix} J_1 & 0 & \cdots & 0 \\ 0 & J_2 & \cdots & 0 \\ \vdots & & \ddots & \vdots \\ 0 & 0 & \cdots & J_d \end{bmatrix}.
$$

In a Jordan matrix, the eigenvalues are on the diagonal and there may be ones above the diagonal; the rest of the entries are zero. The number of blocks is the number of eigenvectors – there is one eigenvector per block.

To summarize:

- If $A$ has $n$ distinct eigenvalues, it is diagonalizable and its Jordan matrix is the diagonal matrix $J = \Lambda$.
- If $A$ has repeated eigenvalues and "missing" eigenvectors, then its Jordan matrix will have $n - d$ ones above the diagonal ($d$ is the number of independent eigenvectors).

We have not learned to compute the Jordan matrix of a matrix which is missing eigenvectors, but we do know how to diagonalize a matrix which has $n$ distinct eigenvalues.
