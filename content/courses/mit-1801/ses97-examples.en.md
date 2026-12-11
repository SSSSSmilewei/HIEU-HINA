# Worked Example: Finding the Radius of Convergence

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Find the radius of convergence of the power series

$$
\sum_{n=1}^\infty \frac{x^n}{n}
$$

using the ratio test.

<details>
<summary>Solution</summary>

As Christine explained in recitation, to find the radius of convergence of the series $\displaystyle\sum_{n=n_0}^\infty c_nx^n$, use the ratio test to find $L = \displaystyle\lim_{n \to \infty} \left|\frac{c_{n+1}x^{n+1}}{c_nx^n}\right|$. The value of $L = 1$ for which $|x|$ is the radius of convergence of the power series.

Here,

$$
\frac{c_{n+1}x^{n+1}}{c_nx^n} = \frac{x^{n+1}/(n + 1)}{x^n/n} = x \cdot \frac{n}{n + 1}.
$$

Taking the limit as $n$ tends to infinity gives

$$
L = \lim_{n \to \infty} \left|\frac{c_{n+1}x^{n+1}}{c_nx^n}\right| = \lim_{n \to \infty} \left|x \cdot \frac{n}{n + 1}\right| = \lim_{n \to \infty} \left|x \cdot \left(1 - \frac{1}{n + 1}\right)\right| = |x|.
$$

When $|x| < 1$, $L < 1$, and the ratio test tells us the series converges. When $|x| > 1$, $L > 1$, and the series diverges. The radius of convergence is 1.

This gives a sense of how close the harmonic series $\displaystyle\sum_{n=1}^\infty \frac1n$ (the case $x = 1$) is to converging.

</details>
