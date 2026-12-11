# Integration by Parts

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Integration by Parts

Unlike the previous method, we already know everything we need to understand integration by parts. Integration by parts is like the reverse of the product rule

$$
(uv)' = u'v + uv'
$$

combined with the Fundamental Theorem of Calculus.

To derive the formula for integration by parts, we just rearrange and integrate the product rule:

$$
(uv)' = u'v + uv' \;\Longrightarrow\; uv' = (uv)' - u'v \;\Longrightarrow\; \int uv'\,dx = \int (uv)'\,dx - \int u'v\,dx \;\Longrightarrow\; \int uv'\,dx = uv - \int u'v\,dx.
$$

The **integration by parts formula** is:

$$
\int uv'\,dx = uv - \int u'v\,dx.
$$

For definite integrals, it becomes:

$$
\int_a^b uv'\,dx = uv\Big|_a^b - \int_a^b u'v\,dx.
$$

## Clip 2: Integral of Natural Log

This looks intractable, but if we fit it into the form $\displaystyle\int uv'\,dx$, integration by parts makes the calculation relatively easy.

Here's the idea: if we let $u = \ln x$, then when we apply the formula for integration by parts we'll get an integral involving $u' = \frac1x$. The key element is that the derivative of $u = \ln x$ is easier to integrate than what we started with.

In order to fit the form $\displaystyle\int uv'\,dx$ we need a function $v$. If we choose $v = x$, then $v' = 1$, and:

$$
\int \ln x\,dx = \int uv'\,dx.
$$

The formula for integration by parts is:

$$
\int uv'\,dx = uv - \int u'v\,dx.
$$

So by plugging in $u = \ln x$ and $v = x$, we get:

$$
\int \underbrace{\ln x}_{uv'}\,dx = \underbrace{\ln x \cdot x}_{uv} - \int \underbrace{\frac1x}_{u'}\underbrace{x}_{v}\,dx = x\ln x - x + c.
$$

## Clip 3: Integral of ln(x)2

To finish learning the method of integration by parts, we just need a lot of practice. To this end, we'll do two slightly more complicated examples.

To integrate:

$$
\int (\ln x)^2\,dx,
$$

Assign:

$$
u = (\ln x)^2, \quad u' = \frac{2(\ln x)}{x}, \qquad v = x, \quad v' = 1.
$$

When we differentiate $u$ we get something simpler, which is a good start. Plugging $u$ and $v$ into the formula for integration by parts, we get:

$$
\int \underbrace{(\ln x)^2}_{uv'}\,dx = \underbrace{(\ln x)^2 \cdot x}_{uv} - \int \underbrace{2\ln x\frac1x}_{u'}\underbrace{x}_{v}\,dx = x(\ln x)^2 - 2\int \ln x\,dx.
$$

We haven't solved the problem, but we're back to the previous case; we recently computed that $\displaystyle\int \ln x\,dx = x\ln x - x + c$. So we have:

$$
\int (\ln x)^2\,dx = x(\ln x)^2 - 2\underbrace{(x\ln x - x)}_{\int \ln x\,dx} + c.
$$

As we'll see in the next example, this is typical. Integration by parts frequently involves replacing a "hard" integral by an easier one.

## Clip 4: A Reduction Formula

When using a **reduction formula** to solve an integration problem, we apply some rule to rewrite the integral in terms of another integral which is a little bit simpler. We may have to rewrite that integral in terms of another integral, and so on for $n$ steps, but we eventually reach an answer.

For example, to compute:

$$
\int (\ln x)^n\,dx,
$$

we repeat the integration by parts from the previous example $n - 1$ times, until we're just calculating $\displaystyle\int (\ln x)\,dx$.

For our first step we use:

$$
u = (\ln x)^n, \quad u' = \frac{n(\ln x)^{n-1}}{x}, \qquad v = x, \quad v' = 1.
$$

Then:

$$
\int (\ln x)^n\,dx = x(\ln x)^n - n\int (\ln x)^{n-1}\frac1x \cdot x\,dx = x(\ln x)^n - n\int (\ln x)^{n-1}\,dx.
$$

So, if:

$$
F_n(x) = \int (\ln x)^n\,dx,
$$

then we've just shown that:

$$
F_n(x) = x(\ln x)^n - nF_{n-1}(x).
$$

This is an example of a reduction formula; by applying the formula repeatedly, we can write down what $F_n(x)$ is in terms of $F_1(x) = \displaystyle\int \ln x\,dx$ or $F_0(x) = \displaystyle\int 1\,dx$.

We illustrate the use of this reduction formula by applying it to the preceding two examples. We start by computing $F_0(x)$ and $F_1(x)$:

$$
\begin{aligned}
F_0(x) &= \int (\ln x)^0\,dx = x + c, \\
F_1(x) &= x(\ln x)^1 - 1F_0(x) && (\text{using the recursion}) \\
&= x\ln x - x + c && (\text{Example 1}), \\
F_2(x) &= x(\ln x)^2 - 2F_1(x) && (\text{using the recursion}) \\
&= x(\ln x)^2 - 2(x\ln x - x) + c \\
&= x(\ln x)^2 - 2x\ln x + 2x + c && (\text{Example 2}).
\end{aligned}
$$

This is how reduction formulas work in general.

## Clip 5: Another Reduction Formula

To compute $\displaystyle\int x^ne^x\,dx$, we derive another reduction formula. We could replace $e^x$ by $\cos x$ or $\sin x$ in this integral and the process would be very similar.

Again, we'll use integration by parts to find a reduction formula. Here we choose:

$$
u = x^n,
$$

because

$$
u' = nx^{n-1}
$$

is a simpler (lower degree) function. If $u = x^n$, then we'll have to have:

$$
v' = e^x, \qquad v = e^x.
$$

(Note that the antiderivative of $v$ is no more complicated than $v'$ was — another indication that we've chosen correctly.)

On the other hand, if we used $u = e^x$, then $u' = e^x$ would not be any simpler.

Performing the integration by parts, we get:

$$
\int \underbrace{x^ne^x}_{uv'}\,dx = \underbrace{x^ne^x}_{uv} - \int \underbrace{nx^{n-1}e^x}_{u'v}\,dx.
$$

If:

$$
G_n(x) = \int x^ne^x\,dx,
$$

then we get the reduction formula:

$$
G_n(x) = x^ne^x - nG_{n-1}(x).
$$

Let's illustrate this by computing a few integrals. First, we directly compute:

$$
G_0(x) = \int x^0e^x\,dx = e^x + c.
$$

Now we can use the reduction formula to conclude that:

$$
G_1(x) = xe^x - G_0(x) = xe^x - e^x + c.
$$

So $\displaystyle\int xe^x\,dx = xe^x - e^x + c$.

**Question**: How do you know when this method will work?

**Answer**: Good question! The answer is "only through experience and practice". To use this method on an integrand, we need one factor $u$ of the integrand to get simpler when we differentiate, and the other factor $v$ not to get more complicated when we integrate.

We've seen how to use integration by parts to derive reduction formulas. We could also find these formulas by advanced guessing — guess what the formula should be and then check it. Either method is valid.
