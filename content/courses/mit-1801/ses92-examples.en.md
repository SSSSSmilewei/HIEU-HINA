# Worked Example: Confirming That an Integral Converges

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Use limit comparison to show that $\displaystyle\int_1^\infty \frac{dx}{(5x + 2)^2}$ is finite.

<details>
<summary>Solution</summary>

Earlier we showed that $\displaystyle\int_1^\infty \frac{dx}{(5x + 2)^2} = \frac{1}{35}$. That computation was not too hard, but many computations are hard. Limit comparison gives us a useful technique for handling intractable integrals.

We know that if $x$ tends to infinity and $f(x) \sim g(x)$, then $\displaystyle\int_a^\infty f(x)\,dx$ and $\displaystyle\int_a^\infty g(x)\,dx$ either both converge or both diverge.

The first step is to find a function $g(x) = \dfrac{1}{(5x + 2)^2}$ comparable to the given function $f(x)$. You could expand the denominator and discard the lower-order terms, taking $f(x) = \dfrac{1}{25x^2}$; or you could recall the computation of the integral and try $f(x) = \dfrac{1}{x^2}$. It turns out that the former strategy is the right one (the ratio of $\frac{1}{x^2}$ to $g(x)$ tends to 25, not to 1).

To check that $f(x) = \dfrac{1}{25x^2} \sim \dfrac{1}{(5x + 2)^2} = g(x)$, we must show

$$
\lim_{x \to \infty} \frac{f(x)}{g(x)} = 1.
$$

$$
\lim_{x \to \infty} \frac{f(x)}{g(x)} = \lim_{x \to \infty} \frac{\frac{1}{25x^2}}{\frac{1}{(5x + 2)^2}} = \lim_{x \to \infty} \frac{(5x + 2)^2}{25x^2} = \lim_{x \to \infty} \frac{25x^2 + 20x + 4}{25x^2} = \lim_{x \to \infty} \left(1 + \frac{4}{5x} + \frac{4}{25x^2}\right) = 1.
$$

(If we had taken $f(x) = \dfrac{1}{(5x + 2)^2}$ and $g(x) = \dfrac{1}{25x^2}$, we would have had to simplify $\dfrac{25x^2}{(5x + 2)^2}$. Since the reciprocal of this fraction is much easier to handle, it is best in that case to go back to the beginning and swap the roles of $f(x)$ and $g(x)$.)

At this point we have confirmed that $\dfrac{1}{25x^2} \sim \dfrac{1}{(5x + 2)^2}$, so $\displaystyle\int_1^\infty \frac{dx}{(5x + 2)^2}$ converges if and only if $\displaystyle\int_1^\infty \frac{dx}{25x^2}$ converges. We may know that for $k > 1$, $\displaystyle\int_1^\infty \frac{dx}{x^k}$ converges; or we can just evaluate this simpler integral:

$$
\int_1^\infty \frac{dx}{25x^2} = \frac{1}{25}\int_1^\infty x^{-2}\,dx = \frac{1}{25}\left[-x^{-1}\right]_1^\infty = \frac{1}{25}\left(0 - (-1)\right) = \frac{1}{25}.
$$

We conclude: if $g(x) = \dfrac{1}{(5x + 2)^2}$ and $f(x) = \dfrac{1}{25x^2}$, then $f(x) \sim g(x)$, so $\displaystyle\int_1^\infty \frac{dx}{(5x + 2)^2}$ definitely converges, because $\displaystyle\int_1^\infty \frac{dx}{25x^2} = \frac{1}{25}$ converges.

</details>
