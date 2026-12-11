# Exam 3: Problems and Solutions

> This page is the original English exam and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only.

**Suggested approach**: Find a full 50 minutes and, without looking at your notes, do all three problems as if it were a real exam; then open the solutions to compare answers and grade yourself (out of 100 points).

## Problem 1 (34 points)

(a) If a square matrix $A$ has all $n$ of its **singular values** equal to 1 in the SVD, what basic classes of matrices does $A$ belong to? (Singular, symmetric, orthogonal, positive definite or semidefinite, diagonal)

(b) Suppose the (orthonormal) columns of $H$ are eigenvectors of $B$:

$$
H = \frac12\begin{bmatrix} 1 & 1 & -1 & -1 \\ 1 & -1 & -1 & 1 \\ 1 & 1 & 1 & 1 \\ 1 & -1 & 1 & -1 \end{bmatrix}, \qquad H^{-1} = H^T.
$$

The eigenvalues of $B$ are $\lambda = 0, 1, 2, 3$. Write $B$ as the product of 3 specific matrices. Write $C = (B + I)^{-1}$ as the product of 3 matrices.

(c) Using the list in question (a), which basic classes of matrices do $B$ and $C$ belong to? (Separate question for $B$ and $C$.)

<details>
<summary>Solution</summary>

(a) If $\Sigma = I$ then $A = UV^T$ = product of orthogonal matrices = orthogonal matrix.

2nd proof: All $\sigma_i = 1$ implies $A^TA = I$. So $A$ is orthogonal.

($A$ is **never** singular, and it won't always be symmetric — take $U = \begin{bmatrix} 0 & -1 \\ 1 & 0 \end{bmatrix}$ and $V = I$, for example. This also shows it can't be diagonal, or positive definite or semidefinite.)

(b) $B = H\Lambda H^{-1}$ with $\Lambda = \begin{bmatrix} 0 & & & \\ & 1 & & \\ & & 2 & \\ & & & 3 \end{bmatrix}$.

$(B + I)^{-1} = H(\Lambda + I)^{-1}H^{-1}$ (same eigenvectors), with $(\Lambda + I)^{-1} = \begin{bmatrix} 1 & & & \\ & 1/2 & & \\ & & 1/3 & \\ & & & 1/4 \end{bmatrix}$.

(c) $B$ is singular, symmetric, positive semidefinite.

$C$ is symmetric positive definite.

</details>

## Problem 2 (33 points)

(a) Find three eigenvalues of $A$, and an eigenvector matrix $S$:

$$
A = \begin{bmatrix} -1 & 2 & 4 \\ 0 & 0 & 5 \\ 0 & 0 & 1 \end{bmatrix}.
$$

(b) Explain why $A^{1001} = A$. Is $A^{1000} = I$? Find the three diagonal entries of $e^{At}$.

(c) The matrix $A^TA$ (for the same $A$) is

$$
A^TA = \begin{bmatrix} 1 & -2 & -4 \\ -2 & 4 & 8 \\ -4 & 8 & 42 \end{bmatrix}.
$$

How many eigenvalues of $A^TA$ are positive? zero? negative? (Don't compute them but explain your answer.) Does $A^TA$ have the same eigenvectors as $A$?

<details>
<summary>Solution</summary>

(a) The eigenvalues are $-1, 0, 1$ since $A$ is triangular.

$$
\lambda = -1 \text{ has } x = \begin{bmatrix} 1 \\ 0 \\ 0 \end{bmatrix}, \qquad
\lambda = 0 \text{ has } x = \begin{bmatrix} 2 \\ 1 \\ 0 \end{bmatrix}, \qquad
\lambda = 1 \text{ has } x = \begin{bmatrix} 7 \\ 5 \\ 1 \end{bmatrix}.
$$

Those vectors $x$ are the columns of $S$ (upper triangular!).

(b) $A = S\Lambda S^{-1}$, $A^{1001} = S\Lambda^{1001}S^{-1}$. Notice $\Lambda^{1001} = \Lambda$, while $A^{1000} \ne I$ ($A$ is singular) ($0^{1000} = 0 \ne 1$).

$e^{At}$ has $e^{-1t}$, $e^{0t} = 1$, $e^t$ on its diagonal. *Proof using series*: $\sum_0^\infty (At)^n/n!$ has triangular matrices, so the diagonal has $\sum(-t)^n/n! = e^{-t}$, $\sum 0^n/n! = 1$, $\sum t^n/n! = e^t$.

*Proof using $S\Lambda S^{-1}$*:

$$
e^{At} = Se^{\Lambda t}S^{-1} = \begin{bmatrix} 1 & \times & \times \\ 0 & 1 & \times \\ 0 & 0 & 1 \end{bmatrix} \begin{bmatrix} e^{-t} & & \\ & 1 & \\ & & e^t \end{bmatrix} \begin{bmatrix} 1 & \times & \times \\ 0 & 1 & \times \\ 0 & 0 & 1 \end{bmatrix}.
$$

(Here $\times$ denotes the entries we don't care about; both triangular matrices have 1's on their diagonals.)

(c) $A^TA$ has 2 positive eigenvalues (it has rank 2, and its eigenvalues can never be negative).

One eigenvalue is zero, because $A^TA$ is singular. And $3 - 2 = 1$.

(Or: $A^TA$ is symmetric, so the eigenvalues have the same signs as the pivots. Do elimination: the pivots are 1, 0, and $42 - 16 = 26$.)

[Translator's note: The original solution does not answer the last question. The answer is **no**: $A^TA$ is symmetric, so its eigenvectors can be chosen pairwise orthogonal, while the eigenvectors $(1, 0, 0)$, $(2, 1, 0)$, $(7, 5, 1)$ of $A$ are not orthogonal to each other. For example, $A^TA(1, 0, 0) = (1, -2, -4)$, which is not a multiple of $(1, 0, 0)$.]

</details>

## Problem 3 (33 points)

Suppose the $n \times n$ matrix $A$ has $n$ orthonormal eigenvectors $q_1, \ldots, q_n$ and $n$ positive eigenvalues $\lambda_1, \ldots, \lambda_n$. Thus $Aq_j = \lambda_jq_j$.

(a) What are the eigenvalues and eigenvectors of $A^{-1}$? *Prove that your answer is correct.*

(b) Any vector $b$ is a combination of the eigenvectors:

$$
b = c_1q_1 + c_2q_2 + \cdots + c_nq_n.
$$

What is a quick formula for $c_1$ using orthogonality of the $q$'s?

(c) The solution to $Ax = b$ is also a combination of the eigenvectors:

$$
A^{-1}b = d_1q_1 + d_2q_2 + \cdots + d_nq_n.
$$

What is a quick formula for $d_1$? You can use the $c$'s even if you didn't answer part (b).

<details>
<summary>Solution</summary>

(a) $A^{-1}$ has eigenvalues $\dfrac{1}{\lambda_j}$ with the same eigenvectors:

$$
Aq_j = \lambda_jq_j \longrightarrow q_j = \lambda_jA^{-1}q_j \longrightarrow A^{-1}q_j = \frac{1}{\lambda_j}q_j.
$$

(b) Multiply $b = c_1q_1 + \cdots + c_nq_n$ by $q_1^T$. Orthogonality gives $q_1^Tb = c_1q_1^Tq_1$ so

$$
c_1 = \frac{q_1^Tb}{q_1^Tq_1} = q_1^Tb.
$$

(c) Multiplying $b$ by $A^{-1}$ will multiply each $q_i$ by $\dfrac{1}{\lambda_i}$ (part (a)). So $c_i$ becomes

$$
d_1 = \frac{c_1}{\lambda_1} \quad \left( = \frac{q_1^Tb}{\lambda_1q_1^Tq_1} \text{ or } \frac{q_1^Tb}{\lambda_1} \right).
$$

</details>
