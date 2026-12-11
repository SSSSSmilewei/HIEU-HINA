# Worked Example: Integral of sin x + cos x

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Consider the following integral:

$$
\int_0^\pi \bigl(\sin x + \cos x\bigr)\,dx.
$$

a) Use what you have learned about definite integrals to guess the value of this integral.

b) Find antiderivatives of $\cos x$ and $\sin x$. Check your work.

c) Use the addition property of integrals to compute the value of $\displaystyle\int_0^\pi (\sin x + \cos x)\,dx$. Check your work by comparing to your answer from part a.

<details>
<summary>Solution</summary>

**a)** The addition property of integrals tells us that:

$$
\int_0^\pi (\sin x + \cos x)\,dx = \int_0^\pi \sin x\,dx + \int_0^\pi \cos x\,dx.
$$

We saw in lecture that $\displaystyle\int_0^\pi \sin x\,dx = 2$.

The value of $\displaystyle\int_0^\pi \cos x\,dx$ equals the (signed) area between the graph of $y = \cos x$ and the $x$-axis. Between 0 and $\pi$ the amount of area above the axis equals the amount below the axis, so $\displaystyle\int_0^\pi \cos x\,dx = 0$.

We conclude that:

$$
\int_0^\pi (\sin x + \cos x)\,dx = 2.
$$

**b)** The derivative of $\sin x$ is $\cos x$, so $\sin x$ is an antiderivative of $\cos x$.

The derivative of $\cos x$ is $-\sin x$. To find a function whose derivative is $\sin x$ we multiply by $-1$ to get $-\cos x$.

Check your work:

$$
\frac{d}{dx}(-\cos x) = -(-\sin x) = \sin x; \qquad \frac{d}{dx}\sin x = \cos x.
$$

**c)**

$$
\begin{aligned}
\int_0^\pi (\sin x + \cos x)\,dx &= \int_0^\pi \sin x\,dx + \int_0^\pi \cos x\,dx && (\text{additivity property}) \\
&= -\cos x\Big|_0^\pi + \sin x\Big|_0^\pi && (\text{Fundamental Theorem of Calculus}) \\
&= [-\cos\pi - (-\cos 0)] + [\sin\pi - \sin 0] \\
&= [-(-1) + 1] + [0 - 0] = 2.
\end{aligned}
$$

This agrees with our answer to part a.

</details>
