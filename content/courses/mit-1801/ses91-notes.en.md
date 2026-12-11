# Improper Integrals

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Improper Integrals

An **improper integral** of a function $f(x) > 0$ is:

$$
\int_a^\infty f(x)\,dx = \lim_{N \to \infty} \int_a^N f(x)\,dx.
$$

If this limit exists we say the improper integral **converges**; otherwise we say it **diverges**.

Geometrically, then, the improper integral represents the total area under a curve stretching to infinity. If the integral $\displaystyle\int_a^\infty f(x)\,dx$ converges, the total area under the curve is finite; otherwise it's infinite. (See Figure 1.)

> Figure 1: The area under a curve stretching to infinity (the portion from $a$ to $N$ is shaded).

How can an area that extends to infinity be finite? Obviously the area between $a$ and $N$ (i.e. $\displaystyle\int_a^N f(x)\,dx$) is finite. As $N$ goes to infinity this quantity will either grow without bound or it will converge to some finite value. Our next step is to look at examples of each of these possibilities.

## Clip 2: Integral of e-kx

This is the most fundamental, by far, of the improper integrals. We start by calculating $\displaystyle\int_0^N e^{-kx}\,dx$:

$$
\int_0^N e^{-kx}\,dx = -\frac1ke^{-kx}\Big|_0^N = -\frac1ke^{-kN} - \left(-\frac1ke^0\right) = -\frac1ke^{-kN} + \frac1k.
$$

As $N$ goes to infinity the $\dfrac1k$ does not change, but $-\dfrac1ke^{-kN}$ gets closer and closer to zero. (This is only true if $k$ is positive!) So

$$
\int_0^\infty e^{-kx}\,dx = \lim_{N \to \infty} \int_0^N e^{-kx}\,dx = \frac1k.
$$

We can abbreviate this calculation as follows:

$$
\int_0^\infty e^{-kx}\,dx = -\frac1ke^{-kx}\Big|_0^\infty = -\frac1ke^{-\infty} - \left(-\frac1ke^0\right) \;(\text{using } k > 0) = -0 + \frac1k = \frac1k.
$$

**Question**: What if the limit is infinity?

**Answer**: Good question. There's a difference between the limit existing and the limit being infinite. Where our definition of improper integral says “if this limit exists” it means “exists and is finite”; if infinite limits are allowed they're mentioned explicitly, as in l'Hôpital's rule.

There is another part of this subject which we will not study here. If $f$ changes sign (e.g. $f(x) = \dfrac{\sin x}{x}$) there can be some cancellation in the integral as $f$ oscillates. Sometimes the limit exists, but the total area enclosed above and below the $x$-axis is infinite. In order to avoid this possibility we require that $f(x) > 0$.

**Physical Interpretation**

The number of radioactive particles in some radioactive substance that decay in time $0 \le t \le T$ is given (on average) by:

$$
\int_0^T Ae^{-kt}\,dt
$$

If we let $T$ go to infinity we get:

$$
\int_0^\infty Ae^{-kt}\,dt = \frac Ak = \text{total number of particles}.
$$

The notion that $T$ goes to infinity is an idealization; we're not actually going to wait forever for the substance to decay. However, it's useful for us to write down and use this quantity even if it's not physically realistic. One reason to use this value as opposed to those for finite time intervals is that $\dfrac Ak$ is much easier to work with than $-\dfrac Ake^{-kT} + \dfrac Ak$.

## Clip 3: Integral of e-x2

Another famous improper integral is:

$$
\int_{-\infty}^\infty e^{-x^2}\,dx = \sqrt\pi.
$$

This is a key number in probability. It is used to understand standard deviation, predict outcomes of elections, calculate insurance rates, and estimate income from lotteries.

This number was first calculated numerically around the end of the seventeenth century by de Moivre, who was selling his services to various royalty who were running lotteries. Although he didn't know the exact value of $\sqrt\pi$, he approximated the integral well enough to predict how much money their lotteries would make.

## Clip 4: Integral of 1/x

Our next examples of improper integrals come close to the dividing line between infinite integral values and finite ones. We're exploring this boundary because we often want to know how large a variable value we must account for before we can ignore the rest.

> Figure 1: The “tail” of $e^{-x^2}$ (the area under the part of the curve far from the center).

For example, when calculating probabilities the area of the “tail” of the normal curve gives the probability of an extreme value of $x$ arising. If the area of the tail is negligible you don't have to compute it, but if it's not negligible (if it's a “fat tail”) and you don't take it into account you can get a nasty surprise—like the recent mortgage scandal. The job of a mathematician is to know what finite regions require careful calculation and what areas are too small to affect the final outcome.

How “fat” does a tail have to be before its area becomes infinite and overwhelms the area of the central body? The borderline cases are $x^p$, where $p$ is negative. Let's start by looking at the case of $x^{-1}$; in other words:

$$
\int_1^\infty \frac{dx}{x}.
$$

As usual we start by computing the integral from 1 to $N$ and then let $N$ go to infinity.

$$
\int_1^N \frac{dx}{x} = \ln x\Big|_1^N = \ln N - \ln 1 = \ln N - 0.
$$

As $N$ goes to infinity so does $\displaystyle\int_1^N \frac{dx}{x}$, so we conclude that:

$$
\int_1^\infty \frac{dx}{x} \text{ diverges}.
$$

## Clip 5: Integral of 1/(xp)

We know that $\displaystyle\int_1^\infty \frac{dx}{x}$ diverges. Next we'll find $\displaystyle\int_1^\infty \frac{dx}{x^p}$ for any value of $p$; we'll see that $p = 1$ is a borderline when we do this calculation.

$$
\int_1^\infty \frac{dx}{x^p} = \int_1^\infty x^{-p}\,dx = \frac{x^{-p+1}}{-p + 1}\Big|_1^\infty = \frac{\infty^{-p+1}}{-p + 1} - \frac{1^{-p+1}}{-p + 1} = \frac{\infty^{-p+1}}{-p + 1} + \frac{1}{p - 1}.
$$

Remember that the $\infty$ in this expression is shorthand for “a number approaching infinity”.

When we think about raising a very large number to the $-p + 1$ power we see that there are two cases that split exactly at $p = 1$. When $p = 1$, the exponent is zero and so is the denominator; the expression doesn't make any sense. For all other values of $p$ the expression makes sense and the value of the integral depends on whether $-p + 1$ is positive or negative:

$$
\frac{\infty^{-p+1}}{-p + 1} \text{ is infinite when } -p + 1 > 0, \qquad \frac{\infty^{-p+1}}{-p + 1} \text{ is zero when } -p + 1 < 0.
$$

Check this yourself—this is the sort of problem that will be on the exam.

**Conclusion**: Combining this with our previous example we see that:

$$
\int_1^\infty \frac{dx}{x^p} \text{ diverges when } p \le 1, \qquad \int_1^\infty \frac{dx}{x^p} \text{ converges to } \frac{1}{p - 1} \text{ when } p > 1.
$$

Notice that when $p = 1$ our formula for the antiderivative is wrong; the antiderivative is $\ln x$ and not $\dfrac{x^{-p+1}}{-p + 1}$. We really needed to do three separate calculations to compute the value of this integral: one for $p < 1$, one for $p = 1$ and one for $p > 1$.
