# Using Quadratic Approximations

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: List of Approximations

Last class we derived a list of quadratic approximations for values of $x$ near 0. Using the formula

$$
f(x) \approx f(0) + f'(0)x + \frac{f''(0)}{2}x^2 \qquad (x \approx 0)
$$

We can (and eventually will) calculate the following approximations:

- $\sin x \approx x$ (if $x \approx 0$)
- $\cos x \approx 1 - \dfrac{x^2}{2}$ (if $x \approx 0$)
- $e^x \approx 1 + x + \dfrac{x^2}{2}$ (if $x \approx 0$)
- $\ln(1 + x) \approx x - \dfrac{x^2}{2}$ (if $x \approx 0$)
- $(1 + x)^r \approx 1 + rx + \dfrac{r(r - 1)}{2}x^2$ (if $x \approx 0$)

Eventually you will recognize and remember all of these formulas, but it may take time and practice.

We have not derived the final two approximations on this list; we'll use them in several examples then describe their derivation.

## Clip 2: Example: ln((1+1/k)k)

Here's an example of the power of linear approximation, and of what quadratic approximation can do for us that linear approximation cannot.

Recall that when we discussed exponential and logarithmic functions we said that:

$$
a_k = \left(1 + \frac1k\right)^k
$$

tends to $e$ as $k$ goes to infinity. We did that by taking the logarithm of both sides:

$$
\ln a_k = k\ln\left(1 + \frac1k\right),
$$

and then analyzing the limit on the right hand side. That was a fairly difficult calculation which is made much easier by linear approximation. Since the linear approximation of $\ln(1 + x)$ is just $x$,

$$
\ln a_k = k\ln\left(1 + \frac1k\right) \approx k \cdot \frac1k = 1.
$$

Can we conclude that $\ln a_k = 1$ so that $a_k = e$? (We used an approximation “$\approx$” in the above, not “$=$”.) The linear approximation only works when $x$ is near 0, but as $k$ goes to infinity, $\frac1k$ is indeed near 0. So as $k$ approaches infinity, the linear approximation gets closer and closer to the exact value of the function, and $\ln a_k$ approaches 1. Linear approximation is often used in this way to evaluate limits.

Now if we want to find the rate of convergence — if we want to find out how fast the value of $k\ln\left(1 + \frac1k\right)$ approaches 1 — we need to look at the size of $\ln a_k - 1$ for large values of $k$. To do this you'll use quadratic approximation; the formula for the quadratic approximation of the natural log function was given above:

$$
\ln(1 + x) \approx x - \frac{x^2}{2} \qquad (x \text{ near } 0).
$$

You need the next higher order term to get a more detailed understanding of $\displaystyle\lim_{k \to \infty} \ln a_k$; this question will come up in recitation.

(For example, the quadratic approximation gives $\ln a_k \approx k\left(\frac1k - \frac{1}{2k^2}\right) = 1 - \frac{1}{2k}$, so $\ln a_k - 1$ is about $-\frac{1}{2k}$.)

**Question**: How do we know when to use a linear approximation and when to use a quadratic one?

**Answer**: This is a very good question. For now the questions you get will specify whether to use a linear or a quadratic approximation. As time goes on you should try to get a feel for when you can get away with a linear approximation. In general, only use a quadratic approximation if a linear approximation won't work, because quadratic approximations are much more complicated (as you'll see in the next example).

In real life when you're faced with a problem like this — for example, determining the effects of gravity on an orbiting satellite — nobody is going to tell you anything. You won't even be told whether a linear approximation is relevant; you're on your own.

## Clip 3: Example: Approximation of a Complicated Function

Last lecture we computed the linear approximation for $x$ near 0 of

$$
\frac{e^{-3x}}{\sqrt{1 + x}} = e^{-3x}(1 + x)^{-1/2}
$$

This lecture we'll compute a quadratic approximation for this function when $x$ is near 0.

To do this we need to use the quadratic approximations for $e^{-3x}$ and $(1 + x)^{-1/2}$. We'll use the following two approximation formulas:

$$
e^x \approx 1 + x + \frac12x^2, \qquad (1 + x)^r \approx 1 + rx + \frac{r(r - 1)}{2}x^2,
$$

substituting $-3x$ for $x$ in the first and $r = -\frac12$ in the second:

$$
e^{-3x}(1 + x)^{-1/2} \approx \left(1 + (-3x) + \frac12(-3x)^2\right)\left(1 + \left(-\frac12\right)x + \frac{\left(-\frac12\right)\left(-\frac32\right)}{2}x^2\right).
$$

This looks awful! But we can ignore any terms of higher degree than $x^2$ and avoid doing those multiplications when we apply the distributive law, so it's not as bad as it looks.

$$
e^{-3x}(1 + x)^{-1/2} \approx 1 - 3x - \frac12x + \frac32x^2 + \frac92x^2 + \frac38x^2.
$$

Now we combine like terms:

$$
e^{-3x}(1 + x)^{-1/2} \approx 1 - \frac72x + \frac{51}{8}x^2.
$$

Remember that this approximation is only valid for $x \approx 0$, and notice that the first two terms are exactly the linear approximation we got last time.

As you can see, calculations with quadratic approximations are much more involved than those with just linear approximations.

**Question**: Why do we get to drop all the higher order terms?

**Answer**: Because in the situation in which we're going to apply this, $x$ is a very small number like $\frac{1}{100}$. That means that $x^2 \approx \frac{1}{10000}$ and $x^3 \approx \frac{1}{1000000}$. We don't need an exact answer, so we can safely ignore anything as small as a millionth, which is what our $x^3$ terms represent.

## Clip 4: Approximating ln(1+x) and (1+x)r

- $\sin x \approx x$ (if $x \approx 0$)
- $\cos x \approx 1 - \dfrac{x^2}{2}$ (if $x \approx 0$)
- $e^x \approx 1 + x + \dfrac{x^2}{2}$ (if $x \approx 0$)
- $\ln(1 + x) \approx x - \dfrac{x^2}{2}$ (if $x \approx 0$)
- $(1 + x)^r \approx 1 + rx + \dfrac{r(r - 1)}{2}x^2$ (if $x \approx 0$)

Now that we've seen a couple of examples of quadratic approximation, we'll derive the last two formulas in the list above. The general formula for a quadratic approximation is

$$
f(x) \approx f(0) + f'(0)x + \frac{f''(0)}{2}x^2 \qquad (x \approx 0).
$$

As usual, we chose the base point $x_0 = 0$. Shown below are the first and second derivatives of the functions we're interested in and their values at $x_0 = 0$. Combining this with the general formula yields the quadratic approximations listed above.

| $f(x)$ | $f'(x)$ | $f''(x)$ | $f(0)$ | $f'(0)$ | $f''(0)$ |
|---|---|---|---|---|---|
| $\sin x$ | $\cos x$ | $-\sin x$ | 0 | 1 | 0 |
| $\cos x$ | $-\sin x$ | $-\cos x$ | 1 | 0 | $-1$ |
| $e^x$ | $e^x$ | $e^x$ | 1 | 1 | 1 |
| $\ln(1 + x)$ | $\dfrac{1}{1 + x}$ | $\dfrac{-1}{(1 + x)^2}$ | 0 | 1 | $-1$ |
| $(1 + x)^r$ | $r(1 + x)^{r-1}$ | $r(r - 1)(1 + x)^{r-2}$ | 1 | $r$ | $r(r - 1)$ |

We can approximate most common functions using algebraic combinations of the functions in this library.
