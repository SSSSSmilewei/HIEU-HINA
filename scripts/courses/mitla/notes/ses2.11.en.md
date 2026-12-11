# Markov Matrices; Fourier Series

> This page is the original English lecture summary from MIT OpenCourseWare 18.06SC, © MIT OpenCourseWare (Gilbert Strang), CC BY-NC-SA 4.0. The Chinese translation shown alongside is unofficial and for non-commercial study within the association only. See the linked original PDF for the figures.

In this lecture we look at Markov matrices and Fourier series – two applications of eigenvalues and projections.

## Eigenvalues of Aᵀ

The eigenvalues of $A$ and the eigenvalues of $A^T$ are the same:

$$
(A - \lambda I)^T = A^T - \lambda I,
$$

so property 10 of determinants tells us that $\det(A - \lambda I) = \det(A^T - \lambda I)$. If $\lambda$ is an eigenvalue of $A$ then $\det(A^T - \lambda I) = 0$ and $\lambda$ is also an eigenvalue of $A^T$.

## Markov Matrices

A matrix like:

$$
A = \begin{bmatrix} .1 & .01 & .3 \\ .2 & .99 & .3 \\ .7 & 0 & .4 \end{bmatrix}
$$

in which all entries are non-negative and each column adds to 1 is called a **Markov matrix**. These requirements come from Markov matrices' use in probability. Squaring or raising a Markov matrix to a power gives us another Markov matrix.

When dealing with systems of differential equations, eigenvectors with the eigenvalue 0 represented steady states. Here we're dealing with powers of matrices and get a steady state when $\lambda = 1$ is an eigenvalue.

The constraint that the columns add to 1 guarantees that 1 is an eigenvalue. All other eigenvalues will be less than 1. Remember that (if $A$ has $n$ independent eigenvectors) the solution to $u_k = A^k u_0$ is $u_k = c_1\lambda_1^k x_1 + c_2\lambda_2^k x_2 + \cdots + c_n\lambda_n^k x_n$. If $\lambda_1 = 1$ and all other eigenvalues are less than one the system approaches the steady state $c_1 x_1$. This is the $x_1$ component of $u_0$.

Why does the fact that the columns sum to 1 guarantee that 1 is an eigenvalue? If 1 is an eigenvalue of $A$, then:

$$
A - 1I = \begin{bmatrix} -.9 & .01 & .3 \\ .2 & -.01 & .3 \\ .7 & 0 & -.6 \end{bmatrix}
$$

should be singular. Since we've subtracted 1 from each diagonal entry, the sum of the entries in each column of $A - I$ is zero. But then the sum of the rows of $A - I$ must be the zero row, and so $A - I$ is singular. The eigenvector $x_1$ is in the nullspace of $A - I$ and has eigenvalue 1. It's not very hard to find $x_1 = \begin{bmatrix} .6 \\ 33 \\ .7 \end{bmatrix}$.

We're studying the equation $u_{k+1} = Au_k$ where $A$ is a Markov matrix. For example $u_1$ might be the population of (number of people in) Massachusetts and $u_2$ might be the population of California. $A$ might describe what fraction of the population moves from state to state, or the probability of a single person moving. We can't have negative numbers of people, so the entries of $A$ will always be positive. We want to account for all the people in our model, so the columns of $A$ add to $1 = 100\%$.

For example:

$$
\begin{bmatrix} u_{\text{Cal}} \\ u_{\text{Mass}} \end{bmatrix}_{t=k+1} = \begin{bmatrix} .9 & .2 \\ .1 & .8 \end{bmatrix} \begin{bmatrix} u_{\text{Cal}} \\ u_{\text{Mass}} \end{bmatrix}_{t=k}
$$

assumes that there's a 90% chance that a person in California will stay in California and only a 10% chance that she or he will move, while there's a 20% chance that a Massachusetts resident will move to California. If our initial conditions are $\begin{bmatrix} u_{\text{Cal}} \\ u_{\text{Mass}} \end{bmatrix}_0 = \begin{bmatrix} 0 \\ 1000 \end{bmatrix}$, then after one move $u_1 = Au_0$ is:

$$
\begin{bmatrix} u_{\text{Cal}} \\ u_{\text{Mass}} \end{bmatrix}_1 = \begin{bmatrix} .9 & .2 \\ .1 & .8 \end{bmatrix} \begin{bmatrix} 0 \\ 1000 \end{bmatrix} = \begin{bmatrix} 200 \\ 800 \end{bmatrix}.
$$

For the next few values of $k$, the Massachusetts population will decrease and the California population will increase while the total population remains constant at 1000.

To understand the long term behavior of this system we'll need the eigenvectors and eigenvalues of $\begin{bmatrix} .9 & .2 \\ .1 & .8 \end{bmatrix}$. We know that one eigenvalue is $\lambda_1 = 1$. Because the trace $.9 + .8 = 1.7$ is the sum of the eigenvalues, we see that $\lambda_2 = .7$.

Next we calculate the eigenvectors:

$$
(A - \lambda_1 I)x_1 = \begin{bmatrix} -.1 & .2 \\ .1 & -.2 \end{bmatrix} x_1 = 0,
$$

so we choose $x_1 = \begin{bmatrix} 2 \\ 1 \end{bmatrix}$. The eigenvalue 1 corresponds to the steady state solution, and $\lambda_2 = .7 < 1$, so the system approaches a limit in which 2/3 of 1000 people live in California and 1/3 of 1000 people are in Massachusetts. This will be the limit from any starting vector $u_0$.

To know how the population is distributed after a finite number of steps we look for an eigenvector corresponding to $\lambda_2 = .7$:

$$
(A - \lambda_2 I)x_2 = \begin{bmatrix} .2 & .2 \\ .1 & .1 \end{bmatrix} x_2 = 0,
$$

so let $x_2 = \begin{bmatrix} -1 \\ 1 \end{bmatrix}$.

From what we learned about difference equations we know that:

$$
u_k = c_1 1^k \begin{bmatrix} 2 \\ 1 \end{bmatrix} + c_2 (.7)^k \begin{bmatrix} -1 \\ 1 \end{bmatrix}.
$$

When $k = 0$ we have:

$$
u_0 = \begin{bmatrix} 0 \\ 1000 \end{bmatrix} = c_1 \begin{bmatrix} 2 \\ 1 \end{bmatrix} + c_2 \begin{bmatrix} -1 \\ 1 \end{bmatrix},
$$

so $c_1 = \dfrac{1000}{3}$ and $c_2 = \dfrac{2000}{3}$.

In some applications Markov matrices are defined differently – their **rows** add to 1 rather than their columns. In this case, the calculations are the transpose of everything we've done here.

## Fourier Series and Projections

### Expansion with an Orthonormal Basis

If we have an orthonormal basis $q_1, q_2, \ldots, q_n$ then we can write any vector $v$ as $v = x_1q_1 + x_2q_2 + \cdots + x_nq_n$, where:

$$
q_i^T v = x_1 q_i^T q_1 + x_2 q_i^T q_2 + \cdots + x_n q_i^T q_n = x_i.
$$

Since $q_i^T q_j = 0$ unless $i = j$, this equation gives $x_i = q_i^T v$.

In terms of matrices, $\begin{bmatrix} q_1 & \cdots & q_n \end{bmatrix} \begin{bmatrix} x_1 \\ \vdots \\ x_n \end{bmatrix} = v$, or $Qx = v$. So $x = Q^{-1}v$. Because the $q_i$ form an orthonormal basis, $Q^{-1} = Q^T$ and $x = Q^T v$. This is another way to see that $x_i = q_i^T v$.

### Fourier Series

The key idea above was that the basis of vectors $q_i$ was orthonormal. Fourier series are built on this idea. We can describe a function $f(x)$ in terms of trigonometric functions:

$$
f(x) = a_0 + a_1\cos x + b_1\sin x + a_2\cos 2x + b_2\sin 2x + \cdots.
$$

This Fourier series is an infinite sum and the previous example was finite, but the two are related by the fact that the cosines and sines in the Fourier series are orthogonal.

We're now working in an infinite dimensional vector space. The vectors in this space are functions and the (orthogonal) basis vectors are $1, \cos x, \sin x, \cos 2x, \sin 2x, \ldots$

What does "orthogonal" mean in this context? How do we compute a dot product or **inner product** in this vector space? For vectors in $\mathbb{R}^n$ the inner product is $v^T w = v_1w_1 + v_2w_2 + \cdots + v_nw_n$. Functions are described by a continuum of values $f(x)$ rather than by a discrete collection of components $v_i$. The best parallel to the vector dot product is:

$$
f^T g = \int_0^{2\pi} f(x)g(x)\,dx.
$$

We integrate from 0 to $2\pi$ because Fourier series are periodic: $f(x) = f(x + 2\pi)$.

The inner product of two basis vectors is zero, as desired. For example:

$$
\int_0^{2\pi} \sin x \cos x\,dx = \left.\frac{(\sin x)^2}{2}\right|_0^{2\pi} = 0.
$$

How do we find $a_0$, $a_1$, etc. to find the coordinates or **Fourier coefficients** of a function in this space? The constant term $a_0$ is the average value of the function. Because we're working with an orthonormal basis, we can use the inner product to find the coefficients $a_i$:

$$
\begin{aligned}
\int_0^{2\pi} f(x)\cos x\,dx &= \int_0^{2\pi} (a_0 + a_1\cos x + b_1\sin x + a_2\cos 2x + \cdots)\cos x\,dx \\
&= 0 + \int_0^{2\pi} a_1\cos^2 x\,dx + 0 + 0 + \cdots \\
&= a_1\pi.
\end{aligned}
$$

We conclude that $a_1 = \dfrac{1}{\pi}\displaystyle\int_0^{2\pi} f(x)\cos x\,dx$. We can use the same technique to find any of the values $a_i$.
