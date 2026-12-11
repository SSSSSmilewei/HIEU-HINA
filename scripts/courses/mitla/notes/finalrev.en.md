# Final Course Review

> This page is the original English lecture summary from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the figures.

Once more, we review questions from a previous exam to prepare ourselves for an upcoming exam.

## 1. Deducing the Matrix from its Solutions

Suppose we know that $A$ is an $m \times n$ matrix of rank $r$, $Ax = \begin{bmatrix} 1 \\ 0 \\ 0 \end{bmatrix}$ has no solution, and $Ax = \begin{bmatrix} 0 \\ 1 \\ 0 \end{bmatrix}$ has exactly one solution.

**a) What can we say about $m$, $n$ and $r$?**

The product $Ax$ is a vector in three dimensions, so $m = 3$.

The fact that $Ax = \begin{bmatrix} 1 \\ 0 \\ 0 \end{bmatrix}$ has no solution tells us that the column space is not all of $\mathbb{R}^3$. In addition, we know that the column space contains $\begin{bmatrix} 0 \\ 1 \\ 0 \end{bmatrix}$, so $r$ is not zero: $1 \le r < 3$.

The fact that $Ax = \begin{bmatrix} 0 \\ 1 \\ 0 \end{bmatrix}$ has exactly one solution tells us that the nullspace of $A$ contains only the zero vector and so $n = r$. Hence $1 \le n < 3$.

**b) Write down an example of a matrix $A$ that fits this description.**

The vector $\begin{bmatrix} 0 \\ 1 \\ 0 \end{bmatrix}$ must be in the column space, so we'll make it a column of $A$. The simplest way to answer this question is to stop here.

$$
A = \begin{bmatrix} 0 \\ 1 \\ 0 \end{bmatrix}.
$$

In this solution, $n = r = 1$ and $m = 3$.

To find a solution in which $n = r = 2$, add a second column. Make sure that $\begin{bmatrix} 1 \\ 0 \\ 0 \end{bmatrix}$ is not in the column space:

$$
A = \begin{bmatrix} 0 & 0 \\ 1 & 0 \\ 0 & 1 \end{bmatrix}.
$$

There are many other correct answers to this question.

**c) Cross out all statements that are false about any matrix with the given properties (which are $1 \le r = n$, $m = 3$).**

1. $\det A^TA = \det AA^T$
2. $A^TA$ is invertible
3. $AA^T$ is positive definite

One good approach to this problem is to use our sample matrix to test each statement.

1. If we leave this part to last, we can quickly answer it (false) using what we learn while answering the following two parts.
2. The matrix $A^TA$ is invertible if $r = n$; i.e. if the columns of $A$ are independent. The nullspace of our $A$ contains only the zero vector, so this statement is true. For each of our sample matrices, $A^TA$ equals the identity and so is invertible. Note that this means $\det A^TA \ne 0$.
3. We know that $m = 3$ and $r < 3$, so $AA^T$ will be a 3 × 3 matrix with rank less than 3; it can't be positive definite. (It is true that for any matrix $A$ with real valued entries, $AA^T$ is positive semidefinite.) For our test matrices, $AA^T$ has at least one row that's all zeros, so 0 is an eigenvalue (and is not positive). Note also that $\det AA^T = 0$ and so statement 1 must be false. (However, if $A$ and $B$ are square matrices then $\det BA = \det AB = \det A\det B$.)

**d) Prove that $A^Ty = c$ has at least one solution for every right hand side $c$, and in fact has infinitely many solutions for every $c$.**

We know $A^T$ is an $n \times m$ matrix with $m = 3$ and rank $r = n < m$.

If $A^T$ has full row rank, the equation $A^Ty = c$ is always solvable. We have $n$ rows and rank $r = n$, so $A^T$ has full row rank. Therefore $A^Ty = c$ has a solution for every vector $c$.

The solvable system $A^Ty = c$ will have infinitely many solutions if the nullspace of $A^T$ has positive dimension. We know $\dim N(A^T) = m - r > 0$, so $A^Ty = c$ has infinitely many solutions for every $c$.

## 2. Column Vectors

Suppose the columns of $A$ are $v_1$, $v_2$ and $v_3$.

**a) Solve $Ax = v_1 - v_2 + v_3$.**

This is just the "column method" of multiplying matrices from the first lecture. Choose $x = \begin{bmatrix} 1 \\ -1 \\ 1 \end{bmatrix}$.

**b) True or false: if $v_1 - v_2 + v_3 = 0$, then the solution to (2a) is not unique. Explain your answer.**

True. Any scalar multiple of $x = \begin{bmatrix} 1 \\ -1 \\ 1 \end{bmatrix}$ will be a solution.

Another way of answering this is to note that $A$ has a nontrivial nullspace, and we can always add any vector in the nullspace to a solution $x$ to get a different solution.

[Translator's note: The original text here reads "$A^T$ has a nontrivial nullspace"; by the context this should be $A$, and the text above has been corrected.]

**c) Suppose $v_1$, $v_2$ and $v_3$ are orthonormal (forget about (2b)). What combination of $v_1$ and $v_2$ is closest to $v_3$?**

If we imagine the right triangle out from the origin formed by $av_1 + bv_2$ and $v_3$, the Pythagorean theorem tells us that $0v_1 + 0v_2 = 0$ is the closest point to $v_3$ in the plane spanned by $v_1$ and $v_2$.

## 3. Markov Matrix

Suppose we have the Markov matrix

$$
A = \begin{bmatrix} .2 & .4 & .3 \\ .4 & .2 & .3 \\ .4 & .4 & .4 \end{bmatrix}.
$$

Note that the sum of the first two columns of $A$ equals twice the third column of $A$.

**a) What are the eigenvalues of $A$?**

Zero is an eigenvalue because the columns of $A$ are dependent. ($A$ is singular.)

One is an eigenvalue because $A$ is a Markov matrix.

The third eigenvalue is $-.2$ because the trace of $A$ is $.8$. So $\lambda = 0, 1, -.2$.

**b) Let $u_k = A^ku(0)$. If $u(0) = \begin{bmatrix} 0 \\ 10 \\ 0 \end{bmatrix}$, what is $\lim_{k\to\infty} u_k$?**

We'll start by computing $u_k$ and then find the steady state. This means finding a general expression of the form:

$$
u_k = c_1\lambda_1^kx_1 + c_2\lambda_2^kx_2 + c_3\lambda_3^kx_3
$$

When we plug in the eigenvalues we found in part (3a), this becomes

$$
u_k = 0 + c_2x_2 + c_3(-.2)^kx_3.
$$

We see that as $k$ approaches infinity, $c_2x_2$ is the only term that does not go to zero. The key eigenvector in any Markov process is the one with eigenvalue one.

To find $x_2$, solve $(A - 1I)x_2 = 0$:

$$
\begin{bmatrix} -.8 & .4 & .3 \\ .4 & -.8 & .3 \\ .4 & .4 & -.6 \end{bmatrix} x_2 = 0.
$$

The best way to solve this might be by elimination. However, because the first two columns look like multiples of 4 and the third column looks like a multiple of 3, we might get lucky and guess $x_2 = \begin{bmatrix} 3 \\ 3 \\ 4 \end{bmatrix}$. This gives us $u_\infty = c_2\begin{bmatrix} 3 \\ 3 \\ 4 \end{bmatrix}$. We know that in a Markov process, the sum of the entries of $u_k$ is the same for all $k$. The sum of the entries of $u(0)$ is 10, so $c_2 = 1$ and $u_\infty = \begin{bmatrix} 3 \\ 3 \\ 4 \end{bmatrix}$.

## 4. Constructing 2 by 2 Matrices

Find a two by two matrix that:

**a) projects onto the line spanned by $a = \begin{bmatrix} 4 \\ -3 \end{bmatrix}$.**

The formula for this matrix is $P = \dfrac{aa^T}{a^Ta}$. This gives us

$$
P = \begin{bmatrix} 16/25 & -12/25 \\ -12/25 & 9/25 \end{bmatrix}.
$$

(To test this answer, we can quickly check that $\det P = 0$.)

**b) has eigenvalues $\lambda_1 = 0$ and $\lambda_2 = 3$ and eigenvectors $x_1 = \begin{bmatrix} 1 \\ 2 \end{bmatrix}$ and $x_2 = \begin{bmatrix} 2 \\ 1 \end{bmatrix}$.**

Here the formula we need is $A = S\Lambda S^{-1}$:

$$
A = \begin{bmatrix} 1 & 2 \\ 2 & 1 \end{bmatrix} \begin{bmatrix} 0 & 0 \\ 0 & 3 \end{bmatrix} \begin{bmatrix} 1 & 2 \\ 2 & 1 \end{bmatrix}^{-1} = \begin{bmatrix} 1 & 2 \\ 2 & 1 \end{bmatrix} \begin{bmatrix} 0 & 0 \\ 0 & 3 \end{bmatrix} \begin{bmatrix} -1/3 & 2/3 \\ 2/3 & -1/3 \end{bmatrix} = \begin{bmatrix} 4 & -2 \\ 2 & -1 \end{bmatrix}.
$$

If time permits, we can check this by computing the products $Ax_i$.

**c) has real entries and cannot be factored as $B^TB$ for any $B$.**

We know that $B^TB$ will always be symmetric, so any asymmetric matrix has this property. For example, we could choose $\begin{bmatrix} 0 & 0 \\ 1 & 0 \end{bmatrix}$.

**d) is not symmetric, but has orthogonal eigenvectors.**

We know that symmetric matrices have orthogonal eigenvectors, but so do other types of matrices (e.g. skew symmetric and orthogonal) when we allow complex eigenvectors. Two possible answers are:

$$
\begin{bmatrix} 0 & 1 \\ -1 & 0 \end{bmatrix}\ (\text{skew symmetric}), \qquad \begin{bmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{bmatrix}\ (\text{orthogonal}).
$$

## 5. Least Squares

Applying the least squares method to the system

$$
\begin{bmatrix} 1 & 0 \\ 1 & 1 \\ 1 & 2 \end{bmatrix} \begin{bmatrix} c \\ d \end{bmatrix} = \begin{bmatrix} 3 \\ 4 \\ 1 \end{bmatrix} = b
$$

gives the best fit vector $\begin{bmatrix} \hat c \\ \hat d \end{bmatrix} = \begin{bmatrix} 11/3 \\ -1 \end{bmatrix}$.

**a) What is the projection $p$ of $b = \begin{bmatrix} 3 \\ 4 \\ 1 \end{bmatrix}$ onto the column space of $A = \begin{bmatrix} 1 & 0 \\ 1 & 1 \\ 1 & 2 \end{bmatrix}$?**

We know that $11/3$ times the first column minus 1 times the second column is the closest point $p$ in the column space to $\begin{bmatrix} 3 \\ 4 \\ 1 \end{bmatrix}$, so the answer is

$$
A\begin{bmatrix} \hat c \\ \hat d \end{bmatrix} = \frac{11}{3}\begin{bmatrix} 1 \\ 1 \\ 1 \end{bmatrix} - \begin{bmatrix} 0 \\ 1 \\ 2 \end{bmatrix} = \begin{bmatrix} 11/3 \\ 8/3 \\ 5/3 \end{bmatrix}.
$$

**b) Draw the straight line problem that corresponds to this system.**

Plotting the entries of the second column of $A$ against the entries of $b$ we get the three points $(0, 3)$, $(1, 4)$ and $(2, 1)$ shown in Figure 1. The best fit line is $\hat c + \hat dt = \dfrac{11}{3} - t$.

**c) Find a different vector $b \ne 0 \in \mathbb{R}^3$ so that the least squares solution is $\begin{bmatrix} \hat c \\ \hat d \end{bmatrix} = \begin{bmatrix} 0 \\ 0 \end{bmatrix}$.**

$A\begin{bmatrix} \hat c \\ \hat d \end{bmatrix}$ is the projection of $b$ onto the column space, so to get a zero projection we need to find a vector orthogonal to the columns. We could get the answer $b = \begin{bmatrix} 1 \\ -2 \\ 1 \end{bmatrix}$ by inspection, or we could use the cross product of the columns to find a value for $b$.

Thank you for taking this course!
