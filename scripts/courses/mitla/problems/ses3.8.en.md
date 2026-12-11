# Exercises: Left and Right Inverses; Pseudoinverse

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 32.1

Find a right inverse for $A = \begin{bmatrix} 1 & 0 & 1 \\ 0 & 1 & 0 \end{bmatrix}$.

<details>
<summary>Solution</summary>

We apply the formula $A^{-1}_{\text{right}} = A^T(AA^T)^{-1}$:

$$
A^T = \begin{bmatrix} 1 & 0 \\ 0 & 1 \\ 1 & 0 \end{bmatrix}, \qquad
AA^T = \begin{bmatrix} 2 & 0 \\ 0 & 1 \end{bmatrix}, \qquad
(AA^T)^{-1} = \begin{bmatrix} 1/2 & 0 \\ 0 & 1 \end{bmatrix},
$$

$$
A^T(AA^T)^{-1} = \begin{bmatrix} 1/2 & 0 \\ 0 & 1 \\ 1/2 & 0 \end{bmatrix}.
$$

Thus $A^{-1}_{\text{right}} = \begin{bmatrix} 1/2 & 0 \\ 0 & 1 \\ 1/2 & 0 \end{bmatrix}$ is one right inverse of $A$. We can quickly check that $AA^{-1}_{\text{right}} = I$.

</details>

## Problem 32.2

Does the matrix $A = \begin{bmatrix} 4 & 3 \\ 8 & 6 \end{bmatrix}$ have a left inverse? A right inverse? A pseudoinverse? If the answer to any of these questions is "yes", find the appropriate inverse.

<details>
<summary>Solution</summary>

The second row of $A$ is a multiple of the first row, so $A$ has rank 1 and $\det A = 0$. Because $A$ is a square matrix its determinant is defined, and we can use the fact that $\det C \cdot \det D = \det(CD)$ to prove that $A$ can't have a left or right inverse. (If $AB = I$, then $\det A \det B = \det I$ implies $0 = 1$.)

We can find a pseudoinverse $A^+ = V\Sigma^+U^T$ for $A$. We start by finding the singular value decomposition $U\Sigma V^T$ of $A$.

The SVD of $A$ was calculated in the lecture on singular value decomposition, so we know that

$$
\underbrace{\begin{bmatrix} 4 & 3 \\ 8 & 6 \end{bmatrix}}_{A} = \underbrace{\frac{1}{\sqrt5}\begin{bmatrix} 1 & 2 \\ 2 & -1 \end{bmatrix}}_{U} \underbrace{\begin{bmatrix} \sqrt{125} & 0 \\ 0 & 0 \end{bmatrix}}_{\Sigma} \underbrace{\begin{bmatrix} .8 & .6 \\ .6 & -.8 \end{bmatrix}}_{V^T}.
$$

Hence $\Sigma^+ = \begin{bmatrix} 1/\sqrt{125} & 0 \\ 0 & 0 \end{bmatrix}$ and

$$
\begin{aligned}
A^+ = V\Sigma^+U^T &= \begin{bmatrix} .8 & .6 \\ .6 & -.8 \end{bmatrix} \begin{bmatrix} 1/\sqrt{125} & 0 \\ 0 & 0 \end{bmatrix} \frac{1}{\sqrt5}\begin{bmatrix} 1 & 2 \\ 2 & -1 \end{bmatrix} \\
&= \begin{bmatrix} .8 & .6 \\ .6 & -.8 \end{bmatrix} \begin{bmatrix} 1/25 & 0 \\ 0 & 0 \end{bmatrix} \begin{bmatrix} 1 & 2 \\ 2 & -1 \end{bmatrix} \\
&= \frac{1}{125}\begin{bmatrix} 4 & 8 \\ 3 & 6 \end{bmatrix}.
\end{aligned}
$$

To check our work, we confirm that $A^+$ reverses the operation of $A$ on its row space using the bases we found while computing its SVD. Recall that

$$
Av_j = \begin{cases} \sigma_ju_j & j \le r \\ 0 & j > r. \end{cases}
$$

Here $u_1 = \begin{bmatrix} 1/\sqrt5 \\ 2/\sqrt5 \end{bmatrix}$ and $A^+u_1 = \dfrac{1}{5\sqrt{125}}\begin{bmatrix} 4 \\ 3 \end{bmatrix} = \dfrac{1}{\sqrt{125}}\begin{bmatrix} .8 \\ .6 \end{bmatrix} = \dfrac{1}{\sigma_1}v_1$. We can also check that $A^+u_2 = \dfrac{1}{125}\begin{bmatrix} 4 & 8 \\ 3 & 6 \end{bmatrix}\begin{bmatrix} 2 \\ -1 \end{bmatrix} = 0$.

[Translator's note: The original writes the middle step as $\dfrac{1}{\sqrt{125}}\begin{bmatrix} 4 \\ 3 \end{bmatrix}$, missing the factor $\tfrac15$; check: $\tfrac{1}{125}\begin{bmatrix} 4 & 8 \\ 3 & 6 \end{bmatrix}\begin{bmatrix} 1/\sqrt5 \\ 2/\sqrt5 \end{bmatrix} = \tfrac{1}{125\sqrt5}\begin{bmatrix} 20 \\ 15 \end{bmatrix} = \tfrac{1}{5\sqrt{125}}\begin{bmatrix} 4 \\ 3 \end{bmatrix}$. The final conclusion $\tfrac{1}{\sigma_1}v_1$ is correct; the translation corrects the middle step.]

</details>
