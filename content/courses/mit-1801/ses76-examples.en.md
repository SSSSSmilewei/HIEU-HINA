# Worked Example: ∫x⁴cos x dx

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

This problem offers lots of practice with integration by parts.

Find the integral of $x^4\cos x$.

<details>
<summary>Solution</summary>

One application of integration by parts simplifies this integral, but does not resolve it. We must repeat integration by parts several more times (or look up the recursion formula for the integral of $x^n\cos x$) to finish the job.

Differentiating $\cos x$ does not simplify it, while the derivative of $x^4$ is simpler. (In general, when you see sine, cosine, or the exponential function, consider letting it play the role of $v'$.) We use the following setup for integration by parts:

$$
u = x^4, \quad v = \sin x, \qquad u' = 4x^3, \quad v' = \cos x,
$$

to get

$$
\int x^4\cos x\,dx = x^4\sin x - \int 4x^3\sin x\,dx.
$$

We have no formula for $\displaystyle\int 4x^3\sin x\,dx$, but a similar integration by parts brings us closer:

$$
u = 4x^3, \quad v = -\cos x, \qquad u' = 12x^2, \quad v' = \sin x
$$

$$
\Longrightarrow\quad \int 4x^3\sin x\,dx = -4x^3\cos x + \int 12x^2\cos x\,dx.
$$

Two more integrations by parts are needed to finish the problem:

$$
u = 12x^2, \quad v = \sin x, \qquad u' = 24x, \quad v' = \cos x
$$

$$
\Longrightarrow\quad \int 12x^2\cos x\,dx = 12x^2\sin x - \int 24x\sin x\,dx,
$$

$$
u = 24x, \quad v = -\cos x, \qquad u' = 24, \quad v' = \sin x
$$

$$
\Longrightarrow\quad \int 24x\sin x\,dx = -24x\cos x + \int 24\cos x\,dx.
$$

All the pieces are now in place and can be assembled into the final answer:

$$
\begin{aligned}
\int x^4\cos x\,dx &= x^4\sin x - \int 4x^3\sin x\,dx \\
&= x^4\sin x - \left(-4x^3\cos x + \int 12x^2\cos x\,dx\right) \\
&= x^4\sin x + 4x^3\cos x - \left(12x^2\sin x - \int 24x\sin x\,dx\right) \\
&= x^4\sin x + 4x^3\cos x - 12x^2\sin x + \left(-24x\cos x + \int 24\cos x\,dx\right) \\
&= x^4\sin x + 4x^3\cos x - 12x^2\sin x - 24x\cos x + 24\sin x + c.
\end{aligned}
$$

</details>
