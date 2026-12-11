# Projection Matrices and Least Squares

> This page is the original English lecture summary from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the figures.

## Projections

Last lecture, we learned that $P = A(A^T A)^{-1} A^T$ is the matrix that projects a vector $b$ onto the space spanned by the columns of $A$. If $b$ is perpendicular to the column space, then it's in the left nullspace $N(A^T)$ of $A$ and $Pb = 0$. If $b$ is in the column space then $b = Ax$ for some $x$, and $Pb = b$.

A typical vector will have a component $p$ in the column space and a component $e$ perpendicular to the column space (in the left nullspace); its projection is just the component in the column space.

The matrix projecting $b$ onto $N(A^T)$ is $I - P$:

$$
e = b - p, \qquad e = (I - P)b.
$$

Naturally, $I - P$ has all the properties of a projection matrix.

## Least squares

> Figure 1: Three points and a line close to them.

We want to find the closest line $b = C + Dt$ to the points $(1, 1)$, $(2, 2)$, and $(3, 2)$. The process we're going to use is called **linear regression**; this technique is most useful if none of the data points are outliers.

By "closest" line we mean one that minimizes the error represented by the distance from the points to the line. We measure that error by adding up the squares of these distances. In other words, we want to minimize $\|Ax - b\|^2 = \|e\|^2$.

If the line went through all three points, we'd have:

$$
\begin{aligned} C + D &= 1 \\ C + 2D &= 2 \\ C + 3D &= 2, \end{aligned}
$$

but this system is unsolvable. It's equivalent to $Ax = b$, where:

$$
A = \begin{bmatrix} 1 & 1 \\ 1 & 2 \\ 1 & 3 \end{bmatrix}, \quad x = \begin{bmatrix} C \\ D \end{bmatrix}, \quad b = \begin{bmatrix} 1 \\ 2 \\ 2 \end{bmatrix}.
$$

There are two ways of viewing this. In the space of the line we're trying to find, $e_1$, $e_2$ and $e_3$ are the vertical distances from the data points to the line. The components $p_1$, $p_2$ and $p_3$ are the values of $C + Dt$ near each data point; $p \approx b$.

In the other view we have a vector $b$ in $\mathbb{R}^3$, its projection $p$ onto the column space of $A$, and its projection $e$ onto $N(A^T)$.

We will now find $\hat{x} = \begin{bmatrix} \hat{C} \\ \hat{D} \end{bmatrix}$ and $p$. We know:

$$
A^T A \hat{x} = A^T b: \qquad \begin{bmatrix} 3 & 6 \\ 6 & 14 \end{bmatrix} \begin{bmatrix} \hat{C} \\ \hat{D} \end{bmatrix} = \begin{bmatrix} 5 \\ 11 \end{bmatrix}.
$$

From this we get the **normal equations**:

$$
\begin{aligned} 3\hat{C} + 6\hat{D} &= 5 \\ 6\hat{C} + 14\hat{D} &= 11. \end{aligned}
$$

We solve these to find $\hat{D} = 1/2$ and $\hat{C} = 2/3$.

We could also have used calculus to find the minimum of the following function of two variables:

$$
e_1^2 + e_2^2 + e_3^2 = (C + D - 1)^2 + (C + 2D - 2)^2 + (C + 3D - 2)^2.
$$

Either way, we end up solving a system of linear equations to find that the closest line to our points is $b = \dfrac{2}{3} + \dfrac{1}{2}t$.

This gives us:

| $i$ | $p_i$ | $e_i$ |
|---|---|---|
| 1 | $7/6$ | $-1/6$ |
| 2 | $5/3$ | $1/3$ |
| 3 | $13/6$ | $-1/6$ |

or $p = \begin{bmatrix} 7/6 \\ 5/3 \\ 13/6 \end{bmatrix}$ and $e = \begin{bmatrix} -1/6 \\ 2/6 \\ -1/6 \end{bmatrix}$. Note that $p$ and $e$ are orthogonal, and also that $e$ is perpendicular to the columns of $A$.

## The matrix AᵀA

We've been assuming that the matrix $A^T A$ is invertible. Is this justified?

**If $A$ has independent columns, then $A^T A$ is invertible.**

To prove this we assume that $A^T A x = 0$, then show that it must be true that $x = 0$:

$$
\begin{aligned} A^T A x &= 0 \\ x^T A^T A x &= x^T 0 \\ (Ax)^T (Ax) &= 0 \\ Ax &= 0. \end{aligned}
$$

Since $A$ has independent columns, $Ax = 0$ only when $x = 0$.

As long as the columns of $A$ are independent, we can use linear regression to find approximate solutions to unsolvable systems of linear equations. The columns of $A$ are guaranteed to be independent if they are **orthonormal**, i.e. if they are perpendicular unit vectors like $\begin{bmatrix} 1 \\ 0 \\ 0 \end{bmatrix}$, $\begin{bmatrix} 0 \\ 1 \\ 0 \end{bmatrix}$ and $\begin{bmatrix} 0 \\ 0 \\ 1 \end{bmatrix}$, or like $\begin{bmatrix} \cos\theta \\ \sin\theta \end{bmatrix}$ and $\begin{bmatrix} -\sin\theta \\ \cos\theta \end{bmatrix}$.
