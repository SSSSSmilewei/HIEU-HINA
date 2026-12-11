# Exercises: Transposes, Permutations, Vector Spaces

> This page is the original English problems and solutions from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. Try each problem yourself before opening the solution.

## Problem 5.1

(2.7 #13. Introduction to Linear Algebra: Strang)

a) Find a 3 by 3 permutation matrix with $P^3 = I$ (but not $P = I$).

b) Find a 4 by 4 permutation $\hat{P}$ with $\hat{P}^4 \ne I$.

<details>
<summary>Solution</summary>

a) Let $P$ move the rows in a cycle: the first to the second, the second to the third, and the third to the first. So

$$
P = \begin{bmatrix} 0 & 0 & 1 \\ 1 & 0 & 0 \\ 0 & 1 & 0 \end{bmatrix}, \quad P^2 = \begin{bmatrix} 0 & 1 & 0 \\ 0 & 0 & 1 \\ 1 & 0 & 0 \end{bmatrix}, \quad P^3 = I.
$$

b) Let $\hat{P}$ be the block diagonal matrix with 1 and $P$ on the diagonal: $\hat{P} = \begin{bmatrix} 1 & 0 \\ 0 & P \end{bmatrix}$. Since $P^3 = I$, also $\hat{P}^3 = I$. So $\hat{P}^4 = \hat{P} \ne I$.

</details>

## Problem 5.2

Suppose $A$ is a four by four matrix. How many entries of $A$ can be chosen independently if:

a) $A$ is symmetric?

b) $A$ is skew-symmetric? ($A^T = -A$)

<details>
<summary>Solution</summary>

a) The most general form of a four by four symmetric matrix is:

$$
A = \begin{bmatrix} a & e & f & g \\ e & b & h & i \\ f & h & c & j \\ g & i & j & d \end{bmatrix},
$$

Therefore **10** entries can be chosen independently.

b) The most general form of a four by four skew-symmetric matrix is:

$$
A = \begin{bmatrix} 0 & -a & -b & -c \\ a & 0 & -d & -e \\ b & d & 0 & -f \\ c & e & f & 0 \end{bmatrix},
$$

Therefore **6** entries can be chosen independently.

</details>

## Problem 5.3

(3.1 #18.) True or false (check addition or give a counterexample):

a) The symmetric matrices in $M$ (with $A^T = A$) form a subspace.

b) The skew-symmetric matrices in $M$ (with $A^T = -A$) form a subspace.

c) The unsymmetric matrices in $M$ (with $A^T \ne A$) form a subspace.

<details>
<summary>Solution</summary>

a) **True**: $A^T = A$ and $B^T = B$ lead to $(A + B)^T = A^T + B^T = A + B$, and $(cA)^T = cA$.

b) **True**: $A^T = -A$ and $B^T = -B$ lead to $(A + B)^T = A^T + B^T = -A - B = -(A + B)$, and $(cA)^T = -cA$.

c) **False**:

$$
\begin{bmatrix} 1 & 1 \\ 0 & 0 \end{bmatrix} + \begin{bmatrix} 0 & 0 \\ 1 & 1 \end{bmatrix} = \begin{bmatrix} 1 & 1 \\ 1 & 1 \end{bmatrix}.
$$

</details>
