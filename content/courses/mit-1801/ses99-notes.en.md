# Taylor's Series, Continued

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Review of Taylor&rsquo;s Series

Professor Jerison was away for this lecture, so Professor Haynes Miller took his place.

A **power series** or **Taylor's series** is a way of writing a function as a sum of integral powers of $x$:

$$
f(x) = a_0 + a_1x + a_2x^2 + \cdots
$$

Polynomials are power series; they go on for a finite number of terms and then end, so that all of the $a_j$ equal 0 after a certain point. Since polynomials are a special type of power series, it's not surprising that power series behave almost exactly like polynomials.

Given a power series $f(x) = \displaystyle\sum_{n=0}^\infty a_nx^n$ there is a number $R$ ($0 \le R \le \infty$) for which, when $|x| < R$, the sum $\displaystyle\sum_{n=0}^\infty a_nx^n$ converges, and when $|x| > R$ the sum diverges. $R$ is called the **radius of convergence**.

For $|x| < R$, $f(x)$ has all its higher derivatives, and Taylor's formula tells us that $a_n = \dfrac{f^{(n)}(0)}{n!}$. So:

$$
f(x) = f(0) + f'(0)x + \frac{f''(0)}{2!}x^2 + \cdots
$$

Whenever you write out a power series you should say what the radius of convergence is.

**Example** (due to Euler): $e^x$.

We know that if $f(x) = e^x$ then $f^{(n)}(x) = e^x$ for all $n$, and so $f^{(n)}(0) = 1$. Applying Taylor's formula we see that:

$$
e^x = 1 + x + \frac{1}{2!}x^2 + \frac{1}{3!}x^3 + \cdots, \qquad R = \infty.
$$

The radius of convergence of this series is infinity; in other words, the series converges for any value of $x$.

**Question**: How many terms of the series do we need to write out?

**Answer**: Write out enough terms so that you can see what the pattern is.

**Question**: What functions can be written as power series?

**Answer**: Any function that has a reasonable expression can be written as a power series. This is not a very precise answer because the true answer is a little bit complicated. For now, it's enough that any of the functions that occur in calculus (like sines, cosines, and tangents) all have power series expansions.

## Clip 2: Taylor&rsquo;s Series of 1/(1 + x)

Our next example is the Taylor's series for $\dfrac{1}{1 + x}$; this series was first described by Isaac Newton. Remember the formula for the geometric series:

$$
\frac{1}{1 - x} = 1 + x + x^2 + x^3 + \cdots \qquad (|x| < 1).
$$

If we replace $x$ by $-x$ we get:

$$
\frac{1}{1 + x} = 1 - x + x^2 - x^3 + \cdots, \qquad R = 1.
$$

You may recall that the graph of this function has an infinite discontinuity at $x = -1$; this gives us an idea of what $R$ might be. If we try to replace $x$ by $-1$ we get something of the form $\infty = \infty$; the radius of convergence of this series is 1.

Instead of deriving this from the formula for the geometric series, we could also have computed it using Taylor's formula. Try it!

**Question**: If you put in $x = -1$ the series diverges. If you put in 1, it looks like it would converge.

**Answer**: The graph of $y = \dfrac{1}{1 + x}$ looks smooth at $x = 1$, but there is still a problem. If the series converges for $|x| < |a|$ and then diverges at $x = a$, the radius of convergence is $|a|$; that's it.

What happens if we plug $x = 1$ into the series $1 - x + x^2 - x^3 + \cdots$? Let's look at the partial sums $S_N = \displaystyle\sum_{n=0}^N a_nx^n$:

$$
S_0 = 1, \quad S_1 = 0, \quad S_2 = 1, \quad S_3 = 0, \quad S_4 = 1, \quad \ldots
$$

Even though these don't go off to infinity, they still don't converge.

## Clip 3: Taylor&rsquo;s Series of sin(x)

In order to use Taylor's formula to find the power series expansion of $\sin x$ we have to compute the derivatives of $\sin(x)$:

$$
\sin'(x) = \cos(x), \qquad \sin''(x) = -\sin(x), \qquad \sin'''(x) = -\cos(x), \qquad \sin^{(4)}(x) = \sin(x).
$$

Since $\sin^{(4)}(x) = \sin(x)$, this pattern will repeat.

Next we need to evaluate the function and its derivatives at 0:

$$
\sin(0) = 0, \qquad \sin'(0) = 1, \qquad \sin''(0) = 0, \qquad \sin'''(0) = -1, \qquad \sin^{(4)}(0) = 0.
$$

Again, the pattern repeats.

Taylor's formula now tells us that:

$$
\sin(x) = 0 + 1x + 0x^2 + \frac{-1}{3!}x^3 + 0x^4 + \cdots = x - \frac{x^3}{3!} + \frac{x^5}{5!} - \frac{x^7}{7!} + \cdots
$$

Notice that the signs alternate and the denominators get very big; factorials grow very fast.

The radius of convergence $R$ is infinity; let's see why. The terms in this sum look like:

$$
\frac{x^{2n+1}}{(2n + 1)!} = \frac x1 \cdot \frac x2 \cdot \frac x3 \cdots \frac{x}{2n + 1}.
$$

Suppose $x$ is some fixed number. Then as $n$ goes to infinity, the factors on the right in the product above will be very, very small numbers, and there will be more and more of them as $n$ increases.

In other words, the terms in the series will get smaller as $n$ gets bigger; that's an indication that $x$ may be inside the radius of convergence. But this would be true for any fixed value of $x$, so the radius of convergence is infinity.

Why do we care what the power series expansion of $\sin(x)$ is? If we use enough terms of the series we can get a good estimate of the value of $\sin(x)$ for any value of $x$.

This is very useful information about the function $\sin(x)$, but it doesn't tell the whole story. For example, it's hard to tell from the formula that $\sin(x)$ is periodic. The period of $\sin(x)$ is $2\pi$; how is this series related to the number $\pi$?

Power series are very good for some things but can also hide some properties of functions.
