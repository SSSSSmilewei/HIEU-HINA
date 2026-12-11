# Worked Example: ∫cos³(2x) dx

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Compute $\displaystyle\int \cos^3(2x)\,dx$.

<details>
<summary>Solution</summary>

One could use double- or even triple-angle formulas on this problem, but the integral is actually quite simple to compute using the method Professor Miller presented in lecture. First make the substitution $u = 2x$ (so $\frac12du = dx$). The problem then becomes a direct integral of a trigonometric function with an odd exponent, solved using the identity $\cos^2(u) = 1 - \sin^2(u)$:

$$
\begin{aligned}
\int \cos^3(2x)\,dx &= \frac12\int \cos^3(u)\,du && (u = 2x) \\
&= \frac12\int \cos^2(u)\cos(u)\,du \\
&= \frac12\int (1 - \sin^2(u))\cos(u)\,du \\
&= \frac12\int (1 - v^2)\,dv && (v = \sin u) \\
&= \frac12\left(v - \frac13v^3\right) + c \\
&= \frac12\left(\sin(2x) - \frac13\sin^3(2x)\right) + c,
\end{aligned}
$$

that is,

$$
\int \cos^3(2x)\,dx = \frac12\sin(2x) - \frac16\sin^3(2x) + C.
$$

You can check this answer by differentiating; be sure to apply the chain rule twice when differentiating $\frac16\sin^3(2x)$:

$$
\begin{aligned}
\frac{d}{dx}\left(\frac12\sin(2x) - \frac16\sin^3(2x) + C\right) &= \cos(2x) - \frac16 \cdot 3\sin^2(2x)\cos(2x) \cdot 2 + 0 \\
&= \cos(2x) - \sin^2(2x)\cos(2x) \\
&= \cos(2x) - (1 - \cos^2(2x))\cos(2x) \\
&= \cos(2x) - \cos(2x) + \cos^3(2x) \\
&= \cos^3(2x).
\end{aligned}
$$

</details>
