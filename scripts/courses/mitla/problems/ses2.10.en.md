# Exercises: Differential Equations and exp(At)

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 23.1

(6.3 #14.a Introduction to Linear Algebra: Strang) The matrix in this question is skew-symmetric ($A^T = -A$):

$$
\frac{du}{dt} = \begin{bmatrix} 0 & c & -b \\ -c & 0 & a \\ b & -a & 0 \end{bmatrix} u, \qquad \text{or} \qquad \begin{aligned} u_1' &= cu_2 - bu_3 \\ u_2' &= au_3 - cu_1 \\ u_3' &= bu_1 - au_2. \end{aligned}
$$

Find the derivative of $\|u(t)\|^2$ using the definition $\|u(t)\|^2 = u_1^2 + u_2^2 + u_3^2$. What does this tell you about the rate of change of the length of $u$? What does this tell you about the range of values of $u(t)$?

<details>
<summary>Solution</summary>

$$
\begin{aligned}
\frac{d\|u(t)\|^2}{dt} &= \frac{d(u_1^2 + u_2^2 + u_3^2)}{dt} \\
&= 2u_1u_1' + 2u_2u_2' + 2u_3u_3' \\
&= 2u_1(cu_2 - bu_3) + 2u_2(au_3 - cu_1) + 2u_3(bu_1 - au_2) \\
&= 0.
\end{aligned}
$$

This means $\|u(t)\|^2$ stays equal to $\|u(0)\|^2$. Because $u(t)$ never changes length, it is always on the sphere of radius $\|u(0)\|$ (the original says 'on the circumference of a circle').

</details>

## Problem 23.2

(6.3 #24.) Write $A = \begin{bmatrix} 1 & 1 \\ 0 & 3 \end{bmatrix}$ as $S\Lambda S^{-1}$. Multiply $Se^{\Lambda t}S^{-1}$ to find the matrix exponential $e^{At}$. Check your work by evaluating $e^{At}$ and the derivative of $e^{At}$ when $t = 0$.

<details>
<summary>Solution</summary>

The eigenvalues of $A$ are $\lambda_1 = 1$ and $\lambda_2 = 3$, with corresponding eigenvectors $x_1 = (1, 0)$ and $x_2 = (1, 2)$. This gives us the following values for $S$, $\Lambda$, and $S^{-1}$:

$$
S = \begin{bmatrix} 1 & 1 \\ 0 & 2 \end{bmatrix}, \quad \Lambda = \begin{bmatrix} 1 & 0 \\ 0 & 3 \end{bmatrix}, \quad S^{-1} = \begin{bmatrix} 1 & -1/2 \\ 0 & 1/2 \end{bmatrix}.
$$

We use these to find $e^{At}$:

$$
Se^{\Lambda t}S^{-1} = \begin{bmatrix} 1 & 1 \\ 0 & 2 \end{bmatrix} \begin{bmatrix} e^t & 0 \\ 0 & e^{3t} \end{bmatrix} \begin{bmatrix} 1 & -1/2 \\ 0 & 1/2 \end{bmatrix} = \begin{bmatrix} e^t & 0.5e^{3t} - 0.5e^t \\ 0 & e^{3t} \end{bmatrix} = e^{At}.
$$

Check: when $t = 0$, $e^{At} = \begin{bmatrix} e^t & 0.5e^{3t} - 0.5e^t \\ 0 & e^{3t} \end{bmatrix}$ equals $I$. ✓

$$
\frac{de^{At}}{dt} = \begin{bmatrix} e^t & 1.5e^{3t} - 0.5e^t \\ 0 & 3e^{3t} \end{bmatrix}, \qquad \left.\frac{de^{At}}{dt}\right|_{t=0} = \begin{bmatrix} 1 & 1 \\ 0 & 3 \end{bmatrix} = A. \;\checkmark
$$

</details>
