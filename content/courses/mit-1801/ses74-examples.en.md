# Worked Example: Integration by Partial Fractions

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Use the method of partial fractions to evaluate the integral

$$
\int \frac{x^2 + 2x + 3}{(x + 1)(x + 2)(x + 3)}\,dx.
$$

<details>
<summary>Solution</summary>

First check whether the numerator can be factored, with one of the factors cancelling a term in the denominator; it cannot. Since all the terms in the denominator are linear, no further factoring is needed. The numerator is a quadratic polynomial and the denominator is a cubic, so polynomial long division is not needed.

The partial fraction decomposition is

$$
\frac{x^2 + 2x + 3}{(x + 1)(x + 2)(x + 3)} = \frac{A}{x + 1} + \frac{B}{x + 2} + \frac{C}{x + 3}.
$$

Now use the cover-up method to find $A$: cover up $x + 1$ and every term not containing $x + 1$, then substitute the value that makes $x + 1$ equal to 0 — namely $x = -1$ — to get

$$
\frac{(-1)^2 + 2 \cdot (-1) + 3}{(-1 + 2)(-1 + 3)} = 1 = A.
$$

Repeat this process for $B$ and $C$:

$$
\frac{(-2)^2 + 2(-2) + 3}{(-2 + 1)(-2 + 3)} = B \;\Longrightarrow\; B = -3,
$$

$$
\frac{(-3)^2 + 2(-3) + 3}{(-3 + 1)(-3 + 2)} = C \;\Longrightarrow\; C = 3.
$$

We arrive at

$$
\frac{x^2 + 2x + 3}{(x + 1)(x + 2)(x + 3)} = \frac{1}{x + 1} - \frac{3}{x + 2} + \frac{3}{x + 3}.
$$

Substituting $x = 0$ gives $\dfrac12 = 1 - \dfrac32 + 1$, so the decomposition is probably correct.

We can now break the integral into three relatively simple integrals. Here is one of them, worked out in detail using the substitution $u = x + 3$; the other two are similar:

$$
\int \frac{3}{x + 3}\,dx = 3\int \frac1u\,du = 3\ln|u| + c = 3\ln|x + 3| + c.
$$

Altogether,

$$
\int \frac{x^2 + 2x + 3}{(x + 1)(x + 2)(x + 3)}\,dx = \int \left(\frac{1}{x + 1} - \frac{3}{x + 2} + \frac{3}{x + 3}\right)dx = \ln|x + 1| - 3\ln|x + 2| + 3\ln|x + 3| + c.
$$

You can try to check by differentiating, but that amounts to verifying that the partial fraction decomposition is correct — a time-consuming task.

</details>
