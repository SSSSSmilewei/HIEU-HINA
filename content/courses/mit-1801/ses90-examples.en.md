# Worked Example: lim x^{1/x}

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Use the extended version of L'Hôpital's rule to compute $\displaystyle\lim_{x \to \infty} x^{1/x}$.

<details>
<summary>Solution</summary>

This computation is very similar to the computation of $\displaystyle\lim_{x \to 0^+} x^x$ from lecture, except that the indeterminate form is not $0^0$ but $\infty^0$.

As before, we rewrite the problem using the exponential and natural logarithm functions:

$$
x^{1/x} = e^{\ln x^{1/x}} = e^{\frac{\ln x}{x}}.
$$

Thus $\displaystyle\lim_{x \to \infty} x^{1/x} = \lim_{x \to \infty} e^{\frac{\ln x}{x}}$. Because the function $e^t$ is continuous,

$$
\lim_{x \to \infty} e^{\frac{\ln x}{x}} = e^{\lim_{x \to \infty}\frac{\ln x}{x}}.
$$

We can now focus on the limit in the exponent; $\displaystyle\lim_{x \to \infty} \frac{\ln x}{x}$ is an indeterminate form of type $\dfrac\infty\infty$, so L'Hôpital's rule applies:

$$
\lim_{x \to \infty} \frac{\ln x}{x} = \lim_{x \to \infty} \frac{1/x}{1} \;(\text{if this limit exists}) = 0.
$$

We conclude that $\displaystyle\lim_{x \to \infty} x^{1/x} = e^{\lim_{x \to \infty}\frac{\ln x}{x}} = e^0 = 1$.

This means that as $n$ tends to infinity, the $n$th root of $n$ tends to 1.

</details>
