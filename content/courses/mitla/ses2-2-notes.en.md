# Projections onto Subspaces

> This page is the original English lecture summary from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the figures.

## Projections

If we have a vector $b$ and a line determined by a vector $a$, how do we find the point on the line that is closest to $b$?

> Figure 1: The point $p$ closest to $b$ on the line determined by $a$.

We can see from Figure 1 that this closest point $p$ is at the intersection formed by a line through $b$ that is orthogonal to $a$. If we think of $p$ as an approximation of $b$, then the length of $e = b - p$ is the error in that approximation.

We could try to find $p$ using trigonometry or calculus, but it's easier to use linear algebra. Since $p$ lies on the line through $a$, we know $p = xa$ for some number $x$. We also know that $a$ is perpendicular to $e = b - xa$:

$$
a^T(b - xa) = 0 \;\Longrightarrow\; x\,a^T a = a^T b \;\Longrightarrow\; x = \frac{a^T b}{a^T a},
$$

and $p = ax = a\dfrac{a^T b}{a^T a}$. Doubling $b$ doubles $p$. Doubling $a$ does not affect $p$.

## Projection matrix

We'd like to write this projection in terms of a **projection matrix** $P$: $p = Pb$. From

$$
p = xa = \frac{a a^T b}{a^T a},
$$

so the matrix is:

$$
P = \frac{a a^T}{a^T a}.
$$

Note that $aa^T$ is a three by three matrix (in $\mathbb{R}^3$), not a number; matrix multiplication is not commutative.

The column space of $P$ is spanned by $a$ because for any $b$, $Pb$ lies on the line determined by $a$. The rank of $P$ is 1. $P$ is symmetric. $P^2 b = Pb$ because the projection of a vector already on the line through $a$ is just that vector. In general, projection matrices have the properties:

$$
P^T = P, \qquad P^2 = P.
$$

## Why project?

As we know, the equation $Ax = b$ may have no solution. The vector $Ax$ is always in the column space of $A$, and $b$ is unlikely to be in the column space. So, we project $b$ onto a vector $p$ in the column space of $A$ and solve $A\hat{x} = p$.

## Projection in higher dimensions

In $\mathbb{R}^3$, how do we project a vector $b$ onto the closest point $p$ in a plane?

If $a_1$ and $a_2$ form a basis for the plane, then that plane is the column space of the matrix $A = \begin{bmatrix} a_1 & a_2 \end{bmatrix}$.

We know that $p = \hat{x}_1 a_1 + \hat{x}_2 a_2 = A\hat{x}$. We want to find $\hat{x}$. There are many ways to show that $e = b - p = b - A\hat{x}$ is orthogonal to the plane we're projecting onto, after which we can use the fact that $e$ is perpendicular to $a_1$ and $a_2$:

$$
a_1^T(b - A\hat{x}) = 0, \qquad a_2^T(b - A\hat{x}) = 0.
$$

In matrix form, $A^T(b - A\hat{x}) = 0$. When we were projecting onto a line, $A$ only had one column and so this equation looked like: $a^T(b - xa) = 0$.

Note that $e = b - A\hat{x}$ is in the nullspace of $A^T$ and so is in the left nullspace of $A$. We know that everything in the left nullspace of $A$ is perpendicular to the column space of $A$, so this is another confirmation that our calculations are correct.

We can rewrite the equation $A^T(b - A\hat{x}) = 0$ as:

$$
A^T A \hat{x} = A^T b.
$$

When projecting onto a line, $A^T A$ was just a number; now it is a square matrix. So instead of dividing by $a^T a$ we now have to multiply by $(A^T A)^{-1}$.

In $n$ dimensions,

$$
\begin{aligned} \hat{x} &= (A^T A)^{-1} A^T b, \\ p = A\hat{x} &= A(A^T A)^{-1} A^T b, \\ P &= A(A^T A)^{-1} A^T. \end{aligned}
$$

It's tempting to try to simplify these expressions, but if $A$ isn't a square matrix we can't say that $(A^T A)^{-1} = A^{-1}(A^T)^{-1}$. If $A$ does happen to be a square, invertible matrix then its column space is the whole space and contains $b$. In this case $P$ is the identity, as we find when we simplify. It is still true that:

$$
P^T = P, \qquad P^2 = P.
$$

## Least Squares

> Figure 2: Three points and a line close to them.

Suppose we're given a collection of data points $(t, b)$:

$$
\{(1, 1),\ (2, 2),\ (3, 2)\},
$$

and we want to find the closest line $b = C + Dt$ to that collection. If the line went through all three points, we'd have:

$$
\begin{aligned} C + D &= 1 \\ C + 2D &= 2 \\ C + 3D &= 2, \end{aligned}
$$

which is equivalent to:

$$
\underbrace{\begin{bmatrix} 1 & 1 \\ 1 & 2 \\ 1 & 3 \end{bmatrix}}_{A} \underbrace{\begin{bmatrix} C \\ D \end{bmatrix}}_{x} = \underbrace{\begin{bmatrix} 1 \\ 2 \\ 2 \end{bmatrix}}_{b}.
$$

In our example the line does not go through all three points, so this equation is not solvable. Instead we'll solve:

$$
A^T A \hat{x} = A^T b.
$$
