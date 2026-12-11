# Comparison of Series

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Comparison of the Harmonic Series

We're going to compare:

$$
\sum_{n=1}^\infty \frac1n
$$

to $\displaystyle\int_1^\infty \frac{dx}{x}$, using Riemann sums to show that the series diverges. The same sort of reasoning is applicable to the previous two examples.

We'll use a Riemann sum with $\Delta x = 1$ to calculate the area under the graph of $y = \dfrac1x$. We also get to choose whether to compute the upper Riemann sum or the lower one; we'll do both.

> Figure 1: Upper Riemann sum for $y = \dfrac1x$ (not to scale): starting from $x = 1$, rectangles of width 1 and heights $1, \frac12, \frac13, \ldots$, all extending above the curve.

The upper Riemann sum is the sum of the areas of the rectangles indicated in Figure 1. If we stop at the rectangle just before $N$ we see that the area under the curve from 1 to $N$ is $\displaystyle\int_1^N \frac{dx}{x}$, and that that's less than the sum of the areas of the rectangles:

$$
\int_1^N \frac{dx}{x} < 1 + \frac12 + \frac13 + \cdots + \frac{1}{N - 1}.
$$

(There are only $N - 1$ rectangles here because the distance between 1 and $N$ is $N - 1$.) If $S_N = 1 + \frac12 + \frac13 + \cdots + \frac1N$, then because there's one more term in the sum we have:

$$
\int_1^N \frac{dx}{x} < 1 + \frac12 + \frac13 + \cdots + \frac{1}{N - 1} < S_N.
$$

Thus we know that the value of the integral is less than the value of $S_N$. This will allow us to prove conclusively that the series diverges:

$$
\int_1^N \frac{dx}{x} < S_N \;\Longrightarrow\; \ln x\Big|_1^N < S_N \;\Longrightarrow\; \ln N - \ln 1 < S_N \;\Longrightarrow\; \ln N < S_N.
$$

As $N$ goes to infinity, $\ln N$ goes to infinity and so $S_N$ must also go to infinity. By definition,

$$
\sum_{n=1}^\infty \frac1n = \lim_{N \to \infty} S_N,
$$

so the series $\displaystyle\sum_{n=1}^\infty \frac1n$ diverges.

> Figure 2: Lower Riemann sum for $y = \dfrac1x$ (not to scale): starting from $x = 1$, rectangles of width 1 and heights $\frac12, \frac13, \frac14, \ldots$, all lying below the curve.

Now we'll use the lower Riemann sum to see that $S_N$ goes to infinity at the same rate as $\displaystyle\int_1^N \frac{dx}{x}$. Since the sum of the areas of the rectangles shown in Figure 2 is less than the area under the curve, we know that:

$$
\int_1^N \frac{dx}{x} > \frac12 + \frac13 + \cdots + \frac1N = S_N - 1.
$$

Recall that $\displaystyle\int_1^N \frac{dx}{x} = \ln N$, so we get:

$$
S_N - 1 < \int_1^N \frac{dx}{x} \;\Longrightarrow\; S_N < (\ln N) + 1.
$$

Combining this with the result from the upper Riemann sum, we conclude:

$$
\ln N < S_N < (\ln N) + 1.
$$

The value of $S_N$ is hard to calculate exactly, but now we know that it's between $\ln N$ and $(\ln N) + 1$, which we can compute.

## Clip 2: Comparison Tests

**Integral Comparison**

We used integral comparison when we applied Riemann sums to understanding $\displaystyle\sum_1^\infty \frac1n$ in terms of $\displaystyle\int_1^\infty \frac{dx}{x}$, and we've made several other comparisons between integrals and series in this lecture. Now we learn the general theory behind this technique.

**Theorem**: If $f(x)$ is decreasing and $f(x) > 0$ on the interval from 1 to infinity, then either the sum $\displaystyle\sum_1^\infty f(n)$ and the integral $\displaystyle\int_1^\infty f(x)\,dx$ both diverge or they both converge, and:

$$
\left|\sum_{n=1}^\infty f(n) - \int_1^\infty f(x)\,dx\right| < f(1).
$$

For example, when $S_N = \displaystyle\sum_1^N \frac1n$ we showed that $|S_N - \ln N| < 1$.

Since it's very difficult to compute infinite sums and it's easy to compute improper integrals, this is an extremely useful theorem.

**Limit Comparison**

**Theorem**: If $f(n) \sim g(n)$ (i.e. if $\displaystyle\lim_{n \to \infty} \frac{f(n)}{g(n)} = 1$) and $g(n) > 0$ for all $n$, then either both $\displaystyle\sum_{n=1}^\infty f(n)$ and $\displaystyle\sum_{n=1}^\infty g(n)$ converge or both diverge.

This says that if $f$ and $g$ behave the same way in their tails, their convergence properties will be similar.

## Clip 3: Examples of Comparison

**Example**: $\displaystyle\sum_{n=0}^\infty \frac{1}{\sqrt{n^2 + 1}}$.

We know that $\dfrac{1}{\sqrt{n^2 + 1}}$ is comparable to $\dfrac{1}{\sqrt{n^2}} = \dfrac1n$, so by limit comparison we know that $\displaystyle\sum_{n=1}^\infty \frac{1}{\sqrt{n^2 + 1}}$ converges or diverges as $\displaystyle\sum_{n=1}^\infty \frac1n$ does. We proved earlier that $\displaystyle\sum_{n=1}^\infty \frac1n$ diverges, so $\displaystyle\sum_{n=0}^\infty \frac{1}{\sqrt{n^2 + 1}}$ must diverge as well.

Note that we can include the $n = 0$ term in $\displaystyle\sum_{n=0}^\infty \frac{1}{\sqrt{n^2 + 1}}$ but not in $\displaystyle\sum_{n=1}^\infty \frac1n$. This is ok; the limit comparison test is concerned only with long term behavior, not with the early partial sums.

**Example**: $\displaystyle\sum_{n=2}^\infty \frac{1}{\sqrt{n^5 - n^2}}$.

Because we have a subtraction in the denominator we have to be careful not to divide by zero; we start our series at $n = 2$.

We compare $\dfrac{1}{\sqrt{n^5 - n^2}}$ to $\dfrac{1}{\sqrt{n^5}} = \dfrac{1}{n^{5/2}}$. If we choose the right function to be the numerator, it's relatively simple to show that they are similar:

$$
\lim_{n \to \infty} \frac{f(n)}{g(n)} = \lim_{n \to \infty} \frac{\frac{1}{\sqrt{n^5}}}{\frac{1}{\sqrt{n^5 - n^2}}} = \lim_{n \to \infty} \frac{\sqrt{n^5 - n^2}}{\sqrt{n^5}} = \lim_{n \to \infty} \sqrt{\frac{n^5}{n^5} - \frac{n^2}{n^5}} = \sqrt{1 - 0} = 1.
$$

Since the two functions are similar, we can apply the limit comparison test and conclude that because $\displaystyle\sum_{n=1}^\infty \frac{1}{n^{5/2}}$ converges ($\frac52 > 1$), $\displaystyle\sum_{n=2}^\infty \frac{1}{\sqrt{n^5 - n^2}}$ must also converge.
