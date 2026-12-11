# Eigenvalues and Eigenvectors

> This page is the original English lecture summary from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the figures.

The subject of eigenvalues and eigenvectors will take up most of the rest of the course. We will again be working with square matrices. Eigenvalues are special numbers associated with a matrix and eigenvectors are special vectors.

## Eigenvectors and Eigenvalues

A matrix $A$ acts on vectors $x$ like a function does, with input $x$ and output $Ax$. **Eigenvectors** are vectors for which $Ax$ is parallel to $x$. In other words:

$$
Ax = \lambda x.
$$

In this equation, $x$ is an **eigenvector** of $A$ and $\lambda$ is an **eigenvalue** of $A$.

### Eigenvalue 0

If the eigenvalue $\lambda$ equals 0 then $Ax = 0x = 0$. Vectors with eigenvalue 0 make up the nullspace of $A$; if $A$ is singular, then $\lambda = 0$ is an eigenvalue of $A$.

### Examples

Suppose $P$ is the matrix of a projection onto a plane. For any $x$ in the plane $Px = x$, so $x$ is an eigenvector with eigenvalue 1. A vector $x$ perpendicular to the plane has $Px = 0$, so this is an eigenvector with eigenvalue $\lambda = 0$. The eigenvectors of $P$ span the whole space (but this is not true for every matrix).

The matrix $B = \begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}$ has an eigenvector $x = \begin{bmatrix} 1 \\ 1 \end{bmatrix}$ with eigenvalue 1 and another eigenvector $x = \begin{bmatrix} 1 \\ -1 \end{bmatrix}$ with eigenvalue $-1$. These eigenvectors span the space. They are perpendicular because $B = B^T$ (as we will prove).

## det(A − λI) = 0

An $n \times n$ matrix will have $n$ eigenvalues, and their sum will be the sum of the diagonal entries of the matrix: $a_{11} + a_{22} + \cdots + a_{nn}$. This sum is the **trace** of the matrix. For a two by two matrix, if we know one eigenvalue we can use this fact to find the second.

Can we solve $Ax = \lambda x$ for the eigenvalues and eigenvectors of $A$? Both $\lambda$ and $x$ are unknown; we need to be clever to solve this problem:

$$
\begin{aligned} Ax &= \lambda x \\ (A - \lambda I)x &= 0. \end{aligned}
$$

In order for $\lambda$ to be an eigenvalue, $A - \lambda I$ must be singular. In other words, $\det(A - \lambda I) = 0$. We can solve this **characteristic equation** for $\lambda$ to get $n$ solutions. If we're lucky, the solutions are distinct. If not, we have one or more **repeated eigenvalues**.

Once we've found an eigenvalue $\lambda$, we can use elimination to find the nullspace of $A - \lambda I$. The vectors in that nullspace are eigenvectors of $A$ with eigenvalue $\lambda$.

[Translator's note: the original text reads "In order for $\lambda$ to be an eigenvector, $A - \lambda I$ must be singular"; this should be "eigenvalue", so this translation follows the corrected version.]

## Calculating Eigenvalues and Eigenvectors

Let $A = \begin{bmatrix} 3 & 1 \\ 1 & 3 \end{bmatrix}$. Then:

$$
\det(A - \lambda I) = \begin{vmatrix} 3 - \lambda & 1 \\ 1 & 3 - \lambda \end{vmatrix} = (3 - \lambda)^2 - 1 = \lambda^2 - 6\lambda + 8.
$$

Note that the coefficient 6 is the trace (sum of diagonal entries) and 8 is the determinant of $A$. In general, the eigenvalues of a two by two matrix are the solutions to the equation

$$
\lambda^2 - \operatorname{trace}(A)\cdot\lambda + \det A = 0
$$

for $\lambda$.

Just as the trace is the sum of the eigenvalues of a matrix, **the product of the eigenvalues of any matrix equals its determinant.**

For $A = \begin{bmatrix} 3 & 1 \\ 1 & 3 \end{bmatrix}$, the eigenvalues are $\lambda_1 = 4$ and $\lambda_2 = 2$. We find the eigenvector $x_1 = \begin{bmatrix} 1 \\ 1 \end{bmatrix}$ for $\lambda_1 = 4$ in the nullspace of $A - \lambda_1 I = \begin{bmatrix} -1 & 1 \\ 1 & -1 \end{bmatrix}$.

$x_2$ will be in the nullspace of $A - 2I = \begin{bmatrix} 1 & 1 \\ 1 & 1 \end{bmatrix}$. The nullspace is an entire line; $x_2$ could be any vector on that line. A natural choice is $x_2 = \begin{bmatrix} -1 \\ 1 \end{bmatrix}$.

Note that these eigenvectors are the same as those of $B = \begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}$. Adding $3I$ to the matrix $B = \begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}$ added 3 to each of its eigenvalues and did not change its eigenvectors, because $Ax = (B + 3I)x = \lambda x + 3x = (\lambda + 3)x$.

## A Caution

Similarly, if $Ax = \lambda x$ and $Bx = \alpha x$, $(A + B)x = (\lambda + \alpha)x$. It would be nice if the eigenvalues of a matrix sum were always the sums of the eigenvalues, but this is only true if $A$ and $B$ have the same eigenvectors. The eigenvalues of the product $AB$ aren't usually equal to the products $\lambda(A)\lambda(B)$, either.

## Complex Eigenvalues

The matrix $Q = \begin{bmatrix} 0 & -1 \\ 1 & 0 \end{bmatrix}$ rotates every vector in the plane by 90°. It has trace $0 = \lambda_1 + \lambda_2$ and determinant $1 = \lambda_1 \cdot \lambda_2$. Its only real eigenvector is the zero vector; any other vector's direction changes when it is multiplied by $Q$. How will this affect our eigenvalue calculation?

$$
\det(Q - \lambda I) = \begin{vmatrix} -\lambda & -1 \\ 1 & -\lambda \end{vmatrix} = \lambda^2 + 1.
$$

$\det(Q - \lambda I) = 0$ has solutions $\lambda_1 = i$ and $\lambda_2 = -i$. If a matrix has a complex eigenvalue $a + bi$ then the complex conjugate $a - bi$ is also an eigenvalue of that matrix.

**Symmetric matrices have real eigenvalues.** For **antisymmetric matrices** like $Q$, for which $A^T = -A$, all eigenvalues are imaginary ($\lambda = bi$).

## Triangular Matrices and Repeated Eigenvalues

For triangular matrices such as $A = \begin{bmatrix} 3 & 1 \\ 0 & 3 \end{bmatrix}$, the eigenvalues are exactly the entries on the diagonal. In this case, the eigenvalues are 3 and 3:

$$
\det(A - \lambda I) = \begin{vmatrix} 3 - \lambda & 1 \\ 0 & 3 - \lambda \end{vmatrix} = (3 - \lambda)(3 - \lambda) = 0,
$$

so $\lambda_1 = 3$ and $\lambda_2 = 3$. To find the eigenvectors, solve

$$
(A - \lambda I)x = \begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix} x = 0,
$$

to get $x_1 = \begin{bmatrix} 1 \\ 0 \end{bmatrix}$. There is **no** independent eigenvector $x_2$.
