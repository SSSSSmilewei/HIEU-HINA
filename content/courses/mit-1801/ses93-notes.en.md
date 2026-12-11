# Indefinite Integrals and Singularities

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Indeﬁnite Integrals over Singularities

When computing $\displaystyle\int_0^\infty \frac{dx}{\sqrt{x^2 + 10}}$ we had to take an extra step to avoid the integral $\displaystyle\int_0^1 \frac{dx}{x}$. We'll now go back and discuss integration near singular points.

Integrals like $\displaystyle\int_0^1 \frac{dx}{x}$ are known as **improper integrals of the second kind**. Examples include:

$$
\int_0^1 \frac{dx}{\sqrt x}, \qquad \int_0^1 \frac{dx}{x}, \qquad \int_0^1 \frac{dx}{x^2}.
$$

These integrals turn out to be fairly straightforward to calculate:

$$
\int_0^1 \frac{dx}{\sqrt x} = \int_0^1 x^{-1/2}\,dx = \frac{1}{1/2}x^{1/2}\Big|_0^1 = 2x^{1/2}\Big|_0^1 = 2 \cdot 1^{1/2} - 2 \cdot 0^{1/2} = 2.
$$

$$
\int_0^1 \frac{dx}{x} = \ln x\Big|_0^1 = \ln 1 - \ln 0 \quad (\text{diverges}).
$$

$$
\int_0^1 \frac{dx}{x^2} = -x^{-1}\Big|_0^1 = -\frac11 - \left(-\frac10\right) \quad (\text{diverges}).
$$

(The original uses the term “indefinite integrals” here, but it is improper integrals that are meant; the translation renders the term uniformly as “improper integrals”.)

However, you can get into trouble if you're not careful. Consider the following calculation:

$$
\int_{-1}^1 \frac{dx}{x^2} = -x^{-1}\Big|_{-1}^1 = -(1^{-1}) - \bigl(-(-1)^{-1}\bigr) = -1 - 1 = -2.
$$

This is ridiculous! As we see from Figure 1, $\dfrac{1}{x^2}$ is always positive. The area under the graph of $y = \dfrac{1}{x^2}$ between $-1$ and 1 is clearly greater than 2; in particular it cannot be a negative number.

In fact, the area under the graph of $y = \dfrac{1}{x^2}$ between $-1$ and 1 is infinite, not $-2$. The calculation above is nonsense.

> Figure 1: The graph of $y = \dfrac{1}{x^2}$ (from $-1$ to 1, shooting up to infinity at $x = 0$).

## Clip 2: Improper Integrals of the Second Kind, Continued

We'll continue our discussion of integrals of functions which have singularities at finite values; for example, $f(x) = \dfrac1x$. If $f(x)$ has a singularity at 0 we define

$$
\int_0^1 f(x)\,dx = \lim_{a \to 0^+} \int_a^1 f(x)\,dx.
$$

As before, we say the integral converges if this limit exists and diverges if not.

> Figure 1: The area under the graph of $y = \dfrac1x$ from $a$ to 1.

We treat this infinite vertical “tail” the same way we treated horizontal tails. Figure 1 shows a function whose value goes to positive infinity as $x$ goes to zero from the right hand side. We don't know whether the area under its graph between 0 and 1 is going to be infinite or finite, so we cut it off at some point $a$ where we know it will be finite. Then we let $a$ go to zero from above ($a \to 0^+$) and see whether the area under the curve between $a$ and 1 goes to infinity or to some finite limit.

**Example**: $\displaystyle\int_0^1 \frac{dx}{\sqrt x}$.

$$
\int_0^1 \frac{dx}{\sqrt x} = \int_0^1 x^{-1/2}\,dx = \frac{1}{1/2}x^{1/2}\Big|_0^1 = 2x^{1/2}\Big|_0^1 = 2 \cdot 1^{1/2} - 2 \cdot 0^{1/2} = 2.
$$

This is a convergent integral.

**Example**: $\displaystyle\int_0^1 \frac{dx}{x}$.

$$
\int_0^1 \frac{dx}{x} = \ln x\Big|_0^1 = \ln 1 - \ln 0^+ = 0 - (-\infty) = +\infty.
$$

This integral diverges.

In general:

$$
\int_0^1 \frac{dx}{x^p} = \frac{x^{-p+1}}{-p + 1}\Big|_0^1 \quad (p \ne 1) = \frac{1^{-p+1}}{-p + 1} - \frac{0^{-p+1}}{-p + 1} = \begin{cases} \dfrac{1}{1 - p} & p < 1, \\[1ex] \text{diverges} & p \ge 1. \end{cases}
$$

## Clip 3: Overview of Improper Integrals

Now let's contrast the two types of improper integrals we've looked at — one in which $x$ goes to infinity and one in which $x$ approaches a point of singularity.

We have just considered functions like:

$$
\frac{1}{x^{1/2}} \ll \frac1x \ll \frac{1}{x^2} \qquad (x \to 0^+).
$$

Conversely,

$$
\frac{1}{x^{1/2}} \gg \frac1x \gg \frac{1}{x^2} \qquad (x \to \infty).
$$

In general, we found that improper integrals of functions smaller than $\dfrac1x$ converge while improper integrals of functions larger than or equal to $\dfrac1x$ diverge. Whether a function is smaller or larger than $\dfrac1x$ depends on the function and on what limit we're taking:

$$
\frac{1}{x^{1/2}} \ll \underbrace{\frac1x \ll \frac{1}{x^2}}_{\text{the integral diverges}} \qquad (x \to 0^+),
$$

$$
\underbrace{\frac{1}{x^{1/2}} \gg \frac1x}_{\text{the integral diverges}} \gg \frac{1}{x^2} \qquad (x \to \infty).
$$

> Figure 1: The area under the graph of $y = \dfrac1x$: $\displaystyle\int_0^1 \frac{dx}{x} = \infty$, $\displaystyle\int_1^\infty \frac{dx}{x} = \infty$.

As shown in Figure 1, the graph of $f(x) = \dfrac1x$ is symmetric to itself by a reflection across the line $y = x$. The total area under the curve to the right of $x = 1$ is infinite, and so is the area under the curve between $x = 0$ and $x = 1$.

The graph of $y = \dfrac{1}{x^{1/2}}$ lies below that of $y = \dfrac1x$ on the left and above $\dfrac1x$ on the right. (See Figure 3.) The total area under the graph of $y = \dfrac{1}{x^{1/2}}$ to the right of $x = 1$ is infinite, but the area under the curve between $x = 0$ and $x = 1$ is 2. (See Figure 2.)

> Figure 2: The area under the graph of $y = \dfrac{1}{x^{1/2}}$: $\displaystyle\int_0^1 \frac{dx}{x^{1/2}} = 2$, $\displaystyle\int_1^\infty \frac{dx}{x^{1/2}} = \infty$.
>
> Figure 3: The graph of $y = \dfrac1x$ (dashed) superimposed on the graph of $y = \dfrac{1}{x^{1/2}}$.

Compare this to the area under the graph of $y = \dfrac{1}{x^2}$. Here the area to the right of 1 is finite (it equals 1), and the area between 0 and 1 is infinite. (See Figure 4.)

(*Translator's note: the original gives the value of $\displaystyle\int_1^\infty \frac{dx}{x^2}$ as 2 both here and in Figure 4; it should be 1, and the translation corrects this.*)

By comparing the sizes of the vertical and horizontal “tails” of the functions we can get a geometric sense of the difference between convergent and divergent improper integrals.

> Figure 4: The area under the graph of $y = \dfrac{1}{x^2}$: $\displaystyle\int_0^1 \frac{dx}{x^2} = \infty$, $\displaystyle\int_1^\infty \frac{dx}{x^2} = 1$.
>
> Figure 5: The graph of $y = \dfrac1x$ superimposed on the graph of $y = \dfrac{1}{x^2}$.

## Clip 4: An Improper Integral of the Second Kind

Suppose we want to calculate:

$$
\int_0^\infty \frac{dx}{(x - 3)^2}.
$$

In calculating $\displaystyle\int_0^\infty \frac{dx}{(x - 3)^2}$ you must worry about two pieces — say $\displaystyle\int_0^5 \frac{dx}{(x - 3)^2}$ and $\displaystyle\int_5^\infty \frac{dx}{(x - 3)^2}$.

> Figure 1: $\displaystyle\int_0^5 \frac{dx}{(x - 3)^2} = \infty$ (the graph shoots up to infinity at $x = 3$).

The singularity in the graph of $y = \dfrac{1}{(x - 3)^2}$ is comparable to that of $y = \dfrac{1}{x^2}$ near $x = 0$. The area under the graph of $y = \dfrac{1}{(x - 3)^2}$ between 0 and 5 is infinite.

However, $\displaystyle\int_5^\infty \frac{dx}{(x - 3)^2}$ converges.

Unfortunately, the total $\displaystyle\int_0^\infty \frac{dx}{(x - 3)^2}$ diverges because it's the sum of a divergent improper integral and a convergent one.

If you failed to notice the singularity at $x = 3$ you might have calculated the value of this integral to be finite, the same way we calculated the false value of $\displaystyle\int_{-1}^1 \frac{dx}{x^2}$. In that case you might still be saved from a terrible error by noticing that you calculated a negative value for the integral of a function that is everywhere positive.

**Question**: How do we know when and where to look for “bad spots” in an integrand?

**Answer**: If either limit of integration is infinite, check the limits as $x$ goes to infinity and/or minus infinity. Also, check any singularity, like $x$ going to 3 in the integrand $\dfrac{1}{(x - 3)^2}$. In other words, look in all the places where the integrand may be infinite. Once you've identified the problem areas, you can focus on each one separately by splitting the domain of integration into parts.

Specific things to watch for are negative exponents — anything of the form $\dfrac{1}{x^n}$ goes to infinity as $x$ approaches zero. This includes all the integrals we computed using partial fractions; whenever there's something in the denominator that can be zero, there's a singularity.
