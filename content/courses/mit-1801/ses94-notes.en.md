# Infinite Series

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Inﬁnite Series

Remember that we're dealing with infinity; we'll be studying **infinite series**. The most important and useful series is the **geometric series**. We'll start with a concrete example:

$$
1 + \frac12 + \frac14 + \frac18 + \cdots
$$

We can visualize this infinite sum by marking its partial sums on the number line, as shown in Figure 1. The figure shows the results of adding 1, then adding $\frac12$, then adding $\frac14$, then adding $\frac18$. Note that the value of each partial sum is midway between the value of the previous sum and 2. We say that the series converges to 2:

$$
1 + \frac12 + \frac14 + \frac18 + \cdots = 2.
$$

> Figure 1: The partial sums $1, \frac32, \frac74, \frac{15}{8}, \ldots$ marked on the number line; adding a term gives the number halfway between the previous value and 2.

Note that we never get to 2; we just get halfway there infinitely often. This is known as Zeno's paradox — if a rabbit gives a tortoise a head start in a race, the rabbit can never pass the tortoise, because it must cross half the distance between itself and the tortoise infinitely many times. One resolution of this paradox requires understanding time as a continuum, which Zeno failed to do.

In general, a **geometric series** is a series of the form:

$$
1 + a + a^2 + a^3 + \cdots = \frac{1}{1 - a} \qquad (|a| < 1)
$$

We'll see how this formula is derived later.

## Clip 2: Divergent Series

As with improper integrals, we're concerned about when infinite series converge. We're also interested in what goes wrong when a series diverges — when it fails to converge. Recall that when $|a| < 1$,

$$
1 + a + a^2 + a^3 + \cdots = \frac{1}{1 - a}.
$$

How does this fail when $|a| \ge 1$?

One simple example of a divergent series is a geometric series with $a$ equal to 1:

$$
1 + 1 + 1 + 1 + \cdots = \frac{1}{1 - 1} = \frac10.
$$

This almost makes sense! Since the sum is infinite, we conclude that the series diverges.

Now let's try $a = -1$. We get:

$$
1 - 1 + 1 - 1 + \cdots
$$

If we look at the partial sums of this sequence, we see that they alternate between 1 and 0. If we plug $a = -1$ into our formula $\dfrac{1}{1 - a}$, it predicts that the sum is $\dfrac12$, which is halfway between 0 and 1, but is still wrong. Using the formula here is the equivalent of computing an improper integral without checking for singularities; it gives you an interesting but wrong result.

Because the partial sums of the series alternate between 0 and 1 without ever tending toward a single number, we say that this series is also divergent. The geometric series only converges when $|a| < 1$.

We'll look at one more case: $a = 2$. According to the formula,

$$
1 + 2 + 2^2 + 2^3 + \cdots = \frac{1}{1 - 2} = -1.
$$

This is clearly wrong. The series diverges; the left hand side is obviously infinite and the right hand side is $-1$. But number theorists actually have a way of making sense out of this, if they're willing to give up on the idea that 0 is less than 1 (namely, the 2-adic numbers).

## Clip 3: Notation for Series

It's easier to understand and explain mathematics if we have good notation for what we're discussing. In this case, we define the **partial sum** to be:

$$
S_N = \sum_{n=0}^N a_n.
$$

Now we can do something similar to what we did for improper integrals and define:

$$
S = \sum_{n=0}^\infty a_n = \lim_{N \to \infty} S_N.
$$

Once again, we have two choices. If the limit exists, we say that the series **converges**. If the limit does not exist, we say that the series **diverges**.

## Clip 4: Examples of Series

**Example**: $\displaystyle\sum_{n=1}^\infty \frac{1}{n^2}$.

We'll now look at some other interesting series and will return to the (very important) geometric series later.

The series $\displaystyle\sum_{n=1}^\infty \frac{1}{n^2}$ turns out to be very similar to the improper integral $\displaystyle\int_1^\infty \frac{dx}{x^2}$, which is convergent. The series is also convergent.

It's easy to calculate that $\displaystyle\int_1^\infty \frac{dx}{x^2} = 1$. To calculate

$$
\sum_{n=1}^\infty \frac{1}{n^2} = \frac{\pi^2}{6}
$$

is difficult. This was computed by Euler in the early 1700s.

**Example**: $\displaystyle\sum_{n=1}^\infty \frac{1}{n^3}$.

Notice that the series in these examples start with $n = 1$; we can't start with $n = 0$ because $a_0$ would be of the form $\dfrac10$. That's ok — we can start these series at any positive value of $n$ and it won't make a difference to whether they converge or diverge.

The series $\displaystyle\sum_{n=1}^\infty \frac{1}{n^3}$ is similar to the integral $\displaystyle\int_1^\infty \frac{dx}{x^3}$, which converges to $\dfrac12$. The series $\displaystyle\sum_{n=1}^\infty \frac{1}{n^3}$ was only recently proved to converge to an irrational number; there is no elementary way of describing its value.

We've been loosely comparing series to integrals; we can make this formal by using a Riemann sum with $\Delta x = 1$.
