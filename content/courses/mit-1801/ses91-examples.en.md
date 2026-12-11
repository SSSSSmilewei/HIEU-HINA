# Worked Example: ∫₁^∞ dx/(5x + 2)²

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Evaluate

$$
\int_1^\infty \frac{dx}{(5x + 2)^2}.
$$

<details>
<summary>Solution</summary>

This is an improper integral; the first step is to express it as the limit of an ordinary integral:

$$
\int_1^\infty \frac{dx}{(5x + 2)^2} = \lim_{N \to \infty} \int_1^N \frac{dx}{(5x + 2)^2}.
$$

Now evaluate the integral using a substitution. Let $u = 5x + 2$, so $du = 5\,dx$ and $dx = \frac15du$. When $x = 1$, $u = 7$; when $x = N$, $u = 5N + 2$. Therefore

$$
\int_1^N \frac{dx}{(5x + 2)^2} = \int_7^{5N+2} \frac{\frac15\,du}{u^2} = \frac15\int_7^{5N+2} u^{-2}\,du = \frac15(-u^{-1})\Big|_7^{5N+2} = \frac15\left(-\frac{1}{5N + 2} - \left(-\frac17\right)\right) = \frac{1}{35} - \frac{1}{5(5N + 2)}.
$$

Taking the limit gives the value of the improper integral:

$$
\int_1^\infty \frac{dx}{(5x + 2)^2} = \lim_{N \to \infty} \int_1^N \frac{dx}{(5x + 2)^2} = \lim_{N \to \infty} \left(\frac{1}{35} - \frac{1}{5(5N + 2)}\right) = \frac{1}{35} - 0 = \frac{1}{35} \approx 0.03.
$$

Geometrically, this tells us: if the graph of $\dfrac{1}{x^2}$ is compressed horizontally (multiplying $x$ by 5) and the result is shifted to the left, then for $x > 1$ the final graph hugs the $x$-axis very closely.

</details>
