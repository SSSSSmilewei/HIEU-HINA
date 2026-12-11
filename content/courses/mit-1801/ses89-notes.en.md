# L'Hôpital's Rule and Rates of Growth

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Rate of Growth of x ln(x)

$$
\lim_{x \to 0^+} \underbrace{x}_{\to 0}\,\underbrace{\ln x}_{\to -\infty}
$$

This expression is in an indeterminate form, but it looks like it might be the wrong type. This isn't a fraction, so we have to think about how to apply L'Hôpital's rule.

In the expression, the factor $x$ is approaching 0 while the factor $\ln x$ is approaching negative infinity. We're multiplying a number that's getting smaller and smaller by one that's getting larger and larger; the result could be really large or really small, depending on rates of growth.

The first step in finding the limit is to rewrite the expression as a ratio, rather than as a product. We'll choose to write it as:

$$
x\ln x = \frac{\ln x}{1/x}.
$$

This is an expression of the type $\dfrac{-\infty}{\infty}$, which is one of the forms we can apply L'Hôpital's rule to. Let's do that:

$$
\lim_{x \to 0^+} x\ln x = \lim_{x \to 0^+} \frac{\ln x}{1/x} = \lim_{x \to 0^+} \frac{1/x}{-1/x^2} \;(\text{L'Hôpital}) = \lim_{x \to 0^+} (-x) = 0.
$$

We conclude that $x$ goes to 0 faster than $\ln x$ goes to negative infinity, and so the limit of the product is 0. You might not have been able to guess this in advance.

## Clip 2: Rate of Growth of epx

When we looked at $\displaystyle\lim_{x \to 0^+} x\ln x$ we found that the value of the limit was 0, so $x$ shrinks to 0 faster than $\ln x$ grows to negative infinity. The next two examples illustrate similar rate properties, which will be important when we study improper integrals and elsewhere.

**Example**: $\displaystyle\lim_{x \to \infty} xe^{-px}$ ($p > 0$).

The expression $xe^{-px}$ is a product, not a ratio, so we need to rewrite it before we use L'Hôpital's rule. We choose to rewrite it as $\dfrac{x}{e^{px}}$. This is of the form $\dfrac\infty\infty$, so we can use L'Hôpital's rule to calculate:

$$
\lim_{x \to \infty} xe^{-px} = \lim_{x \to \infty} \frac{x}{e^{px}} = \lim_{x \to \infty} \frac{1}{pe^{px}} \;(\text{L'Hôpital}) = \frac{1}{\infty} = 0.
$$

We conclude that when $p > 0$, $x$ grows more slowly than $e^{px}$ as $x$ goes to infinity.

**Example**: $\displaystyle\lim_{x \to \infty} \frac{e^{px}}{x^{100}}$ ($p > 0$).

This example doesn't give us much more information, but it's good practice. The value of this limit gives us information about the relative rates of growth of $e^{px}$ and $x^{100}$.

The expression $\displaystyle\lim_{x \to \infty} \frac{e^{px}}{x^{100}}$ is of the form $\dfrac\infty\infty$, so we can use L'Hôpital's rule again. In fact, there are two ways we could use it. The slow way looks like:

$$
\lim_{x \to \infty} \frac{e^{px}}{x^{100}} = \lim_{x \to \infty} \frac{pe^{px}}{100x^{99}} \;(\text{L'Hôpital}) = \lim_{x \to \infty} \frac{p^2e^{px}}{100 \cdot 99x^{98}} \;(\text{L'Hôpital}) = \lim_{x \to \infty} \frac{p^3e^{px}}{100 \cdot 99 \cdot 98x^{97}} \;(\text{L'Hôpital}) = \cdots
$$

We could apply L'Hôpital's rule 100 times and we'd eventually get an answer.

The clever way is to rewrite the expression as follows:

$$
\lim_{x \to \infty} \frac{e^{px}}{x^{100}} = \lim_{x \to \infty} \left(\frac{e^{px/100}}{x}\right)^{100} = \left(\lim_{x \to \infty} \frac{\frac{p}{100}e^{px/100}}{1}\right)^{100} \;(\text{L'Hôpital}) = \infty.
$$

In this example, $\displaystyle\lim_{x \to a} \frac{f'(x)}{g'(x)} = \infty$, another possible outcome of L'Hôpital's rule.

We conclude that $e^{px}$ grows faster than $x^{100}$ when $p$ is positive. In fact, $e^{px}$ grows faster than any polynomial in $x$; exponential functions grow faster than powers of $x$.

## Clip 3: Comparing Growth of ln(x) and x1/3

We have one more item on our original list of limits to cover; again, we'll look at a slight variation on the original problem. We're going to find:

$$
\lim_{x \to \infty} \frac{\ln x}{x^{1/3}}.
$$

This limit is of the form $\dfrac\infty\infty$, so we apply L'Hôpital's rule to find:

$$
\lim_{x \to \infty} \frac{\ln x}{x^{1/3}} = \lim_{x \to \infty} \frac{1/x}{\frac13x^{-2/3}} \;(\text{L'Hôpital}) = \lim_{x \to \infty} 3x^{-1/3} = 0.
$$

We conclude that $\ln x$ grows more slowly than $x^{1/3}$ or any positive power of $x$ as $x$ approaches infinity. In other words, $\ln x$ increases very slowly.

**Question**: When we discussed extensions of L'Hôpital's rule, we learned that we're allowed to change some hypotheses. How many hypotheses can we change at once?

**Answer**: We can make any or all of the three changes listed. However, $\dfrac{f(x)}{g(x)}$ must always be of the form $\dfrac\infty\infty$, $\dfrac{-\infty}{\infty}$, or $\dfrac00$.
