# Introduction to the Fundamental Theorem of Calculus

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: The First Fundamental Theorem of Calculus

**The fundamental theorem of calculus** is probably the most important thing in this entire course. There will be two versions of it; when we need to abbreviate we'll refer to the first as FTC1 and the second as FTC2. ("FTC" is short for Fundamental Theorem of Calculus.)

**Theorem:** If $f(x)$ is continuous and $F'(x) = f(x)$, then

$$
\int_a^b f(x)\,dx = F(b) - F(a).
$$

This may look familiar; when we talked about antiderivatives we wrote

$$
F(x) = \int f(x)\,dx.
$$

The output of an indefinite integral is a function or family of functions; the output of a definite integral is a real number. The fundamental theorem of calculus is the connection between definite and indefinite integrals.

**Notation:** We need not always name the antiderivative function; we can use the following abbreviation:

$$
F(b) - F(a) = F(x)\Big|_a^b = F(x)\Big|_{x=a}^{x=b}.
$$

The latter form is useful when you wish to emphasize which variable you will substitute the values for.

This allows us to rewrite the fundamental theorem of calculus as

$$
\int_a^b f(x)\,dx = F(x)\Big|_a^b.
$$

## Clip 2: Using the First Fundamental Theorem

Our first example is the one we worked so hard on when we first introduced definite integrals:

**Example:** $F(x) = x^3/3$.

When we differentiate $F(x)$ we get $f(x) = F'(x) = x^2$. The fundamental theorem of calculus tells us that

$$
\int_a^b x^2\,dx = \int_a^b f(x)\,dx = F(b) - F(a) = \frac{b^3}{3} - \frac{a^3}{3}.
$$

This is more compact in the new notation. We'll use it to find the definite integral of $x^2$ on the interval from 0 to $b$, to get exactly the result we got before:

$$
\int_0^b x^2\,dx = \int_0^b f(x)\,dx = F(x)\Big|_0^b = \frac{x^3}{3}\Big|_0^b = \frac{b^3}{3}.
$$

By using the fundamental theorem of calculus we avoid the elaborate computations, difficult sums, and evaluation of limits required by Riemann sums.

**Example:** Area under one "hump" of $\sin x$.

> Figure 1: The graph of $\sin x$ on $0 < x < \pi$: a single hump rising from 0 up to 1 and back down to 0.

The area under the curve $y = \sin x$ between 0 and $\pi$ is given by the definite integral $\displaystyle\int_0^\pi \sin x\,dx$. The antiderivative of $\sin x$ is $-\cos x$, so we apply the fundamental theorem of calculus with $F(x) = -\cos x$ and $f(x) = \sin x$:

$$
\int_0^\pi \sin x\,dx = -\cos x\Big|_0^\pi.
$$

Be careful with the arithmetic on the next step; it's easy to make a mistake:

$$
-\cos x\Big|_0^\pi = -\cos\pi - (-\cos 0) = -(-1) - (-1) = 2.
$$

So the area under one hump of the graph of $\sin x$ is simply 2 square units.

**Example:** $\displaystyle\int_0^1 x^{100}\,dx$

$$
\int_0^1 x^{100}\,dx = \frac{x^{101}}{101}\Big|_0^1 = \frac{1}{101} - 0 = \frac{1}{101}.
$$
