# Exercises: Singular Value Decomposition

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 29.1

(Based on 6.7 #4. Introduction to Linear Algebra: Strang) Verify that if we compute the singular value decomposition $A = U\Sigma V^T$ of the Fibonacci matrix $A = \begin{bmatrix} 1 & 1 \\ 1 & 0 \end{bmatrix}$, we get

$$
\Sigma = \begin{bmatrix} \dfrac{1 + \sqrt5}{2} & \\ & \dfrac{\sqrt5 - 1}{2} \end{bmatrix}.
$$

<details>
<summary>Solution</summary>

$$
A^T A = AA^T = \begin{bmatrix} 2 & 1 \\ 1 & 1 \end{bmatrix}.
$$

The eigenvalues of this matrix are the roots of $x^2 - 3x + 1$, which are $\dfrac{3 \pm \sqrt5}{2}$. So

$$
\sigma_1^2 = \frac{3 + \sqrt5}{2}, \qquad \sigma_2^2 = \frac{3 - \sqrt5}{2}.
$$

To check that $\Sigma = \begin{bmatrix} \sigma_1 & 0 \\ 0 & \sigma_2 \end{bmatrix}$, we square the entries of the matrix $\Sigma$ given above:

$$
\left(\frac{1 + \sqrt5}{2}\right)^2 = \frac{1 + 2\sqrt5 + 5}{4} = \frac{3 + \sqrt5}{2}. \;\checkmark
$$

$$
\left(\frac{\sqrt5 - 1}{2}\right)^2 = \frac{5 - 2\sqrt5 + 1}{4} = \frac{3 - \sqrt5}{2}. \;\checkmark
$$

</details>

## Problem 29.2

(6.7 #11.) Suppose $A$ has orthogonal columns $w_1, w_2, \ldots, w_n$ of lengths $\sigma_1, \sigma_2, \ldots, \sigma_n$. Calculate $A^T A$. What are $U$, $\Sigma$, and $V$ in the SVD?

<details>
<summary>Solution</summary>

Since the columns of $A$ are orthogonal, $A^T A$ is a diagonal matrix with entries $\sigma_1^2, \ldots, \sigma_n^2$. Since $A^T A = V\Sigma^2 V^T$, we find that $\Sigma^2$ is the matrix with diagonal entries $\sigma_1^2, \ldots, \sigma_n^2$, and thus that $\Sigma$ is the matrix with diagonal entries $\sigma_1, \ldots, \sigma_n$.

Referring again to the equation $A^T A = V\Sigma^2 V^T$, we conclude also that $V = I$.

The equation $A = U\Sigma V^T$ then tells us that $U$ must be the matrix whose columns are $\dfrac{w_i}{\sigma_i}$.

</details>
