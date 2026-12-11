# Exercises: Diagonalization and Powers of A

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 22.1

(6.2 #6. Introduction to Linear Algebra: Strang) Describe all matrices $S$ that diagonalize this matrix $A$ (find all eigenvectors):

$$
A = \begin{bmatrix} 4 & 0 \\ 1 & 2 \end{bmatrix}.
$$

Then describe all matrices that diagonalize $A^{-1}$.

<details>
<summary>Solution</summary>

To find the eigenvectors of $A$, we first find the eigenvalues:

$$
\det \begin{bmatrix} 4 - \lambda & 0 \\ 1 & 2 - \lambda \end{bmatrix} = 0 \;\Longrightarrow\; (4 - \lambda)(2 - \lambda) = 0.
$$

Hence the eigenvalues are $\lambda_1 = 4$ and $\lambda_2 = 2$. Using these values, we find the eigenvectors by solving $(A - \lambda I)x = 0$:

$$
(A - \lambda_1 I)x = \begin{bmatrix} 0 & 0 \\ 1 & -2 \end{bmatrix} \begin{bmatrix} y \\ z \end{bmatrix} = \begin{bmatrix} 0 \\ 0 \end{bmatrix} \;\Longrightarrow\; y = 2z,
$$

thus any (nonzero) multiple of $(2, 1)$ is an eigenvector for $\lambda_1$.

$$
(A - \lambda_2 I)x = \begin{bmatrix} 2 & 0 \\ 1 & 0 \end{bmatrix} \begin{bmatrix} y \\ z \end{bmatrix} = \begin{bmatrix} 0 \\ 0 \end{bmatrix} \;\Longrightarrow\; y = 0,\ z \text{ is a free variable},
$$

thus any (nonzero) multiple of $(0, 1)$ is an eigenvector for $\lambda_2$. Therefore the columns of the matrices $S$ that diagonalize $A$ are nonzero multiples of $(2, 1)$ and $(0, 1)$. They can appear in either order.

Finally, because $A^{-1} = S\Lambda^{-1}S^{-1}$, the same matrices $S$ will also diagonalize $A^{-1}$.

[Translator's note: In the original, the conclusion gives the second eigenvector as $(1, 0)$, which does not match the $(0, 1)$ found above; the corrected value is used here.]

</details>

## Problem 22.2

(6.2 #16.) Find $\Lambda$ and $S$ to diagonalize $A$:

$$
A = \begin{bmatrix} .6 & .9 \\ .4 & .1 \end{bmatrix}.
$$

What is the limit of $\Lambda^k$ as $k \to \infty$? What is the limit matrix of $S\Lambda^k S^{-1}$? In the columns of this matrix you see the ______.

<details>
<summary>Solution</summary>

Since each of the columns of $A$ sums to one, $A$ is a Markov matrix and definitely has eigenvalue $\lambda_1 = 1$. The trace of $A$ is 0.7, so the other eigenvalue is $\lambda_2 = 0.7 - 1 = -0.3$. To find $S$ we need to find the corresponding eigenvectors:

$$
(A - \lambda_1 I)x_1 = \begin{bmatrix} -.4 & .9 \\ .4 & -.9 \end{bmatrix} \begin{bmatrix} y \\ z \end{bmatrix} = \begin{bmatrix} 0 \\ 0 \end{bmatrix} \;\Longrightarrow\; x_1 = (9, 4).
$$

$$
(A - \lambda_2 I)x_2 = \begin{bmatrix} .9 & .9 \\ .4 & .4 \end{bmatrix} \begin{bmatrix} y \\ z \end{bmatrix} = \begin{bmatrix} 0 \\ 0 \end{bmatrix} \;\Longrightarrow\; y = -z \;\Longrightarrow\; x_2 = (1, -1).
$$

Putting these together, we have:

$$
S = \begin{bmatrix} 9 & 1 \\ 4 & -1 \end{bmatrix}, \qquad \Lambda = \begin{bmatrix} 1 & \\ & -.3 \end{bmatrix}. \qquad \text{As } k \to \infty,\ \Lambda^k \to \begin{bmatrix} 1 & \\ & 0 \end{bmatrix}.
$$

So

$$
S\Lambda^\infty S^{-1} \to \begin{bmatrix} 9 & 1 \\ 4 & -1 \end{bmatrix} \begin{bmatrix} 1 & \\ & 0 \end{bmatrix} \frac{1}{13} \begin{bmatrix} 1 & 1 \\ 4 & -9 \end{bmatrix} = \frac{1}{13} \begin{bmatrix} 9 & 9 \\ 4 & 4 \end{bmatrix}.
$$

In the columns of this matrix you see the **steady state vector**.

</details>
