# Combining the Fundamental Theorem of Calculus and the Mean Value Theorem

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Review of the Fundamental Theorem

Remember that the First Fundamental Theorem of Calculus (FTC1) says that if $F' = f$, then $\displaystyle\int_a^b f(x)\,dx = F(b) - F(a)$.

We used this to evaluate definite integrals; today we're going to reverse that and read the equation backward:

$$
F(b) - F(a) = \int_a^b f(x)\,dx,
$$

and use the derivative $f = F'$ to understand the function $F$.

## Clip 2: The Fundamental Theorem and the Mean Value Theorem

Our goal is to use information about $F'$ to derive information about $F$. Our first example of this process will be to compare the first fundamental theorem to the Mean Value Theorem.

We'll use the notation $\Delta F = F(b) - F(a)$ and $\Delta x = b - a$. The first fundamental theorem then tells us that:

$$
\Delta F = \int_a^b f(x)\,dx.
$$

If we divide both sides by $\Delta x$, we get:

$$
\frac{\Delta F}{\Delta x} = \underbrace{\frac{1}{b - a}\int_a^b f(x)\,dx}_{\text{Average}(f)},
$$

The expression on the right is the **average value** of the function $f(x)$ on the interval $[a, b]$.

Why is this the average of $f$ and not of $F$? Consider the following Riemann sum:

$$
\int_0^n f(x)\,dx \approx f(1) + f(2) + \cdots + f(n).
$$

This is a cumulative sum of values of $f(x)$. The quantity:

$$
\frac{\int_0^n f(x)\,dx}{n} \approx \frac{f(1) + f(2) + \cdots + f(n)}{n}
$$

is an average of values of $f(x)$; in the limit, the average value of $f(x)$ on the interval $[a, b]$ is given by $\dfrac{1}{b - a}\displaystyle\int_a^b f(x)\,dx$.

We'll rewrite the first fundamental theorem one more time as:

$$
\Delta F = \text{Average}(F')\,\Delta x.
$$

In other words, the change in $F$ equals the average of the infinitesimal changes (the rate of change) times the amount of time elapsed. We can now use inequalities to compare this to the Mean Value Theorem, which says that $\dfrac{F(b) - F(a)}{b - a} = F'(c)$ for some $c$ between $a$ and $b$. We can rewrite this as:

$$
\Delta F = F'(c)\Delta x.
$$

The value of $\text{Average}(F')$ in the first fundamental theorem is very specific, but the $F'(c)$ from the Mean Value Theorem is not; all we know about $c$ is that it's somewhere between $a$ and $b$.

Even if we don't know exactly what $c$ is, we know for sure that $F'(c)$ is less than the maximum value of $F'$ on the interval from $a$ to $b$, and that it's greater than the minimum value of $F'$ on that interval:

$$
\left(\min_{a<x<b} F'(x)\right)\Delta x \le \Delta F = F'(c)\Delta x \le \left(\max_{a<x<b} F'(x)\right)\Delta x.
$$

The first fundamental theorem of calculus gives us a much more specific value — $\text{Average}(F')$ — from which we can draw the same conclusion:

$$
\left(\min_{a<x<b} F'(x)\right)\Delta x \le \Delta F = \text{Average}(F')\,\Delta x \le \left(\max_{a<x<b} F'(x)\right)\Delta x.
$$

The Fundamental Theorem of Calculus is much stronger than the Mean Value Theorem; as soon as we have integrals, we can abandon the Mean Value Theorem. We get the same conclusion from the fundamental theorem that we got from the Mean Value Theorem: the average is always bigger than the minimum and smaller than the maximum. Either theorem gives us the same conclusion about the change in $F$:

$$
\left(\min_{a<x<b} F'(x)\right)\Delta x \le \Delta F \le \left(\max_{a<x<b} F'(x)\right)\Delta x.
$$

## Clip 3: The Mean Value Theorem and Estimation

The following problem appeared on the second exam:

Given that $F'(x) = \dfrac{1}{1 + x}$ and $F(0) = 1$, the Mean Value Theorem implies that $A < F(4) < B$ for which $A$ and $B$?

> Figure 1: The graph of $F'(x) = \dfrac{1}{1 + x}$ between 0 and 4, falling from height 1 to height $\frac15$; the horizontal lines $y = 1$ and $y = \frac15$ are drawn.

To solve this, we first apply the Mean Value Theorem in such a way that the value $F(4)$ appears, then use our knowledge of the formula for $F'(c)$ to find limits on that value. Remember that $c$ is an unknown value between (in this case) 0 and 4.

$$
F(4) - F(0) = F'(c)(4 - 0) = \frac{1}{1 + c} \cdot 4 \qquad (\text{Use the MVT on } F(4)).
$$

We don't know what $\frac{1}{1 + c}$ is, but we know that $\frac{1}{1 + x}$ decreases as $x$ increases from 0, so:

$$
1 = \frac11 > \frac{1}{1 + c} > \frac{1}{1 + 4} = \frac15.
$$

Hence:

$$
4 > \frac{1}{1 + c} \cdot 4 > \frac45.
$$

We conclude that:

$$
4 > F(4) - F(0) > \frac45,
$$

and since $F(0) = 1$, we have:

$$
5 > F(4) > \frac95.
$$

Our final answer is $A = \frac95$ and $B = 5$.

Now let's compare this to what we can do with the Fundamental Theorem of Calculus:

$$
F(4) - F(0) = \int_0^4 \frac{dx}{1 + x}.
$$

Based on what we know about the graph of $y = \frac{1}{1 + x}$ and the area under it, we can deduce that:

$$
F(4) - F(0) = \int_0^4 \frac{dx}{1 + x} < \int_0^4 1\,dx = 4,
$$

and that:

$$
F(4) - F(0) = \int_0^4 \frac{dx}{1 + x} > \int_0^4 \frac15\,dx = \frac45.
$$

So once again, we have:

$$
\frac45 < F(4) - F(0) < 4.
$$

Geometrically, we interpret $\displaystyle\int_0^4 \frac{dx}{1 + x}$ as the area under a curve. We get an upper bound on the area by comparing it to the area of a rectangle whose height is the maximum value of $\frac{1}{1 + x}$ on the interval, and get a lower bound by comparing it to a rectangle whose height is the minimum value of $\frac{1}{1 + x}$ on $[0, 4]$.

We could think of this as estimating $\displaystyle\int_0^4 \frac{dx}{1 + x}$ by comparing it to two different Riemann sums, each with only one rectangle:

$$
\text{lower Riemann sum} < \int_0^4 \frac{dx}{1 + x} < \text{upper Riemann sum}.
$$
