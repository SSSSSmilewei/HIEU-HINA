# Worked Example: Limits of eˣ/x and x/eˣ at Infinity

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

As $x$ tends to infinity, the expressions $\dfrac{e^x}{x}$ and $\dfrac{x}{e^x}$ take the form $\dfrac\infty\infty$. Use the extended version of L'Hôpital's rule to find the following limits, if they exist.

a) $\displaystyle\lim_{x \to +\infty} \frac{e^x}{x}$

b) $\displaystyle\lim_{x \to +\infty} \frac{x}{e^x}$

<details>
<summary>Solution</summary>

The extended version of L'Hôpital's rule tells us that

$$
\lim_{x \to +\infty} \frac{f(x)}{g(x)} = \lim_{x \to +\infty} \frac{f'(x)}{g'(x)},
$$

provided that $\displaystyle\lim_{x \to +\infty} f(x)$ and $\displaystyle\lim_{x \to +\infty} g(x)$ have the right properties and $\displaystyle\lim_{x \to +\infty} \frac{f'(x)}{g'(x)}$ exists. Since we have checked that these two limits are of the form $\dfrac\infty\infty$, we may apply the rule.

**a)** Because it is of the form $\dfrac\infty\infty$, we know that, if the limit exists,

$$
\lim_{x \to +\infty} \frac{e^x}{x} = \lim_{x \to +\infty} \frac{e^x}{1} = \infty.
$$

As $x$ tends to infinity, $\dfrac{e^x}{1}$ tends to infinity as well; so does $\dfrac{e^x}{x}$.

**b)** If the limit exists,

$$
\lim_{x \to +\infty} \frac{x}{e^x} = \lim_{x \to +\infty} \frac{1}{e^x} = 0.
$$

As $x$ tends to infinity, the denominator of this fraction grows faster than the numerator, so the limit of the quotient is 0.

We will soon see how such limits can be used to compare the growth rates of two functions.

</details>
