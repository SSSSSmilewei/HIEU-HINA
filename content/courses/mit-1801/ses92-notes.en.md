# Comparison of Integrals

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Comparison

Recall that we're trying to find out whether the tail of a function is fat or thin — whether we can safely ignore the values of the function after a certain point or whether the area under the graph of the function is infinite. If you can't directly compute the area of the tail you can use **limit comparison** to compare your function to some function whose values you are able to compute.

If $f(x) \sim g(x)$ as $x$ goes to infinity then $\displaystyle\int_a^\infty f(x)\,dx$ and $\displaystyle\int_a^\infty g(x)\,dx$ either both converge or both diverge.

(Remember that "$f \sim g$ as $x$ goes to infinity" means that $\dfrac{f(x)}{g(x)} \to 1$ as $x \to \infty$.)

**Example**: $\displaystyle\int_0^\infty \frac{dx}{\sqrt{x^2 + 10}}$.

Since $\sqrt{x^2 + 10} \sim \sqrt{x^2} = x$, we can compare this integral to $\displaystyle\int_1^\infty \frac{dx}{x}$. (Because $1/x$ is singular at $x = 0$ we'll start by ignoring the finite value $\displaystyle\int_0^1 \frac{dx}{\sqrt{x^2 + 10}}$ — if it turns out that the integral converges we can add it later.)

$$
\int_1^\infty \frac{dx}{\sqrt{x^2 + 10}} \sim \int_1^\infty \frac{dx}{x}.
$$

We know that $\displaystyle\int_1^\infty \frac{dx}{x}$ diverges, so limit comparison tells us that $\displaystyle\int_0^\infty \frac{dx}{\sqrt{x^2 + 10}}$ diverges as well.

**Question**: Why did we switch the lower limit from 0 to 1?

**Answer**: Because $\displaystyle\int_0^1 \frac{dx}{x}$ is infinite for unrelated reasons, and we didn't want that to affect our results. The interval between 0 and 1 is not the part of the function that we care about. What we're really worried about is what the area of the tail of the function is. We could just as well have done the comparison:

$$
\int_{100}^\infty \frac{dx}{\sqrt{x^2 + 10}} \sim \int_{100}^\infty \frac{dx}{x},
$$

which leads us to the same conclusion — the area of the tail of the graph of $\dfrac{1}{\sqrt{x^2 + 10}}$ is infinite.

## Clip 2: Functions Without Elementary Anti-Derivatives

We could have used a trig substitution to compute $\displaystyle\int_0^\infty \frac{dx}{\sqrt{x^2 + 10}}$ in the previous example. We can use the limit comparison method to determine whether an integral is finite even if we're unable to find an antiderivative.

For instance, we can't evaluate $\displaystyle\int_{10}^\infty \frac{dx}{\sqrt{x^3 + 3}}$. But because

$$
\frac{1}{\sqrt{x^3 + 3}} \sim \frac{1}{\sqrt{x^3}} = \frac{1}{x^{3/2}},
$$

we know that:

$$
\int_{10}^\infty \frac{dx}{\sqrt{x^3 + 3}} \sim \int_{10}^\infty \frac{dx}{x^{3/2}},
$$

and so we know that the integral converges to some finite value.

## Clip 3: Comparison Example

We've been told that $\displaystyle\int_{-\infty}^\infty e^{-x^2}\,dx = \sqrt\pi$. We can't compute the exact value of this integral, but can use a simple comparison to check that the value is finite.

We start by using the fact that this is an even function, symmetric about the $y$-axis, to rewrite the integral as:

$$
\int_{-\infty}^\infty e^{-x^2}\,dx = 2\int_0^\infty e^{-x^2}\,dx.
$$

The function $f(x) = e^{-x^2}$ goes to zero so quickly that we can't find a function $g(x)$ that's comparable to $f(x)$ for a limit comparison, so we'll have to use an ordinary comparison to determine whether this improper integral converges.

Because $x^2 \ge x$ when $x \ge 1$, we know that $-x^2 \le -x$ and $e^{-x^2} \le e^{-x}$ for $x \ge 1$. To show that $\displaystyle\int_{-\infty}^\infty e^{-x^2}\,dx$ converges we split the integral again at $x = 1$. We compare integrals using our understanding that increasing the integrand increases the value of the integral:

$$
\int_{-\infty}^\infty e^{-x^2}\,dx = 2\int_0^\infty e^{-x^2}\,dx = 2\int_0^1 e^{-x^2}\,dx + 2\int_1^\infty e^{-x^2}\,dx \le 2\int_0^1 e^{-x^2}\,dx + 2\int_1^\infty e^{-x}\,dx \quad (\text{the integrand is larger}).
$$

Since $\displaystyle\int_0^1 e^{-x^2}\,dx$ is finite and $\displaystyle\int_1^\infty e^{-x}\,dx$ converges, we conclude that $\displaystyle\int_0^\infty e^{-x^2}\,dx$ converges.

Ordinary comparison is a good tool for proving the convergence of integrals whose integrands decay very rapidly.
