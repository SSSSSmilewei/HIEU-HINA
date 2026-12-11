# Derivatives of Other Exponential Functions

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Other Bases

We computed that $\dfrac{d}{dx}a^x = (\ln a)a^x$. So:

$$
\frac{d}{dx}2^x = (\ln 2)2^x, \qquad \frac{d}{dx}10^x = (\ln 10)10^x.
$$

Even if we insist on starting with another base, like 2 or 10, the natural logarithm appears. They come up naturally, independent of our human preferences like base 2 or base 10. The base $e$ may seem strange at first, but it comes up everywhere. After a while you'll learn to appreciate just how natural it is.

## Clip 2: Derivative of ax, Logarithmic

We're learning to differentiate any exponential $a^x$. This is the second of two possible methods.

**Method 2: Logarithmic differentiation**

It turns out that sometimes it is hard to differentiate a function $u$ and easier to differentiate $\ln u$. We'd like to be able to use $\dfrac{d}{dx}\ln u$ to find $\dfrac{d}{dx}u$.

The chain rule tells us that $\dfrac{d}{dx}\ln u = \dfrac{d}{du}\ln u \cdot \dfrac{du}{dx}$, and we know that $\dfrac{d}{du}\ln u = \dfrac1u$, so:

$$
(\ln u)' = \frac{u'}{u}.
$$

How does this help us compute $\dfrac{d}{dx}a^x$?

$$
u = a^x \;\Longrightarrow\; \ln u = \ln(a^x) = x\ln a.
$$

This is pretty easy to differentiate because $\ln a$ is a constant:

$$
(\ln u)' = \ln a.
$$

Since $(\ln u)' = u'/u$, $u' = u(\ln u)'$. So $\dfrac{d}{dx}a^x = a^x\ln a = (\ln a)a^x$.

This uses the same arithmetic as the first method, but we don't have to convert to base $e$.

## Clip 3: Derivative of xx

This example could be done equally well by converting to base $e$, but we're going to do it using logarithmic differentiation. Recall that the rule we use for logarithmic differentiation is $(\ln u)' = u'/u$.

Here we have a “moving” (non-constant) exponent and a moving base.

**Example**: Let $v = x^x$. Find $v'$.

First, we take the natural log of both sides to see that $\ln v = \ln(x^x) = x\ln x$.

Next, we differentiate both sides of the equation, using the product rule and the rule for the derivative of $\ln x$ on the right hand side:

$$
(\ln v)' = \ln x + x \cdot \frac1x.
$$

Now apply the formula $(\ln u)' = u'/u$ to get:

$$
\frac{v'}{v} = 1 + \ln x.
$$

Plugging in $v = x^x$ and solving for $v'$, we get:

$$
\frac{v'}{x^x} = 1 + \ln x \;\Longrightarrow\; v' = x^x(1 + \ln x), \qquad\text{i.e.}\qquad \frac{d}{dx}x^x = x^x(1 + \ln x).
$$

## Clip 4: The Power Rule

What is $\dfrac{d}{dx}x^r$? We answered this question first for positive integer values of $r$, then for all integers, and then for rational values:

$$
\frac{d}{dx}x^r = rx^{r-1}.
$$

We'll now prove that this is true for any real number $r$. We can do this two ways:

**First method: base $e$**

Since $x = e^{\ln x}$, we can say:

$$
x^r = \left(e^{\ln x}\right)^r = e^{r\ln x}.
$$

We take the derivative of both sides to get:

$$
\begin{aligned}
\frac{d}{dx}x^r &= \frac{d}{dx}e^{r\ln x} = e^{r\ln x}\frac{d}{dx}(r\ln x) && (\text{chain rule}) \\
&= e^{r\ln x}\left(\frac rx\right) && (\text{recall that } r \text{ is constant}) \\
&= x^r\left(\frac rx\right) && (\text{since } x^r = e^{r\ln x}) \\
&= rx^{r-1}.
\end{aligned}
$$

**Second method: logarithmic differentiation**

We define $f(x) = x^r$, and take the natural log of both sides to get $\ln f = r\ln x$. The technique of logarithmic differentiation requires us to plug our function into the formula:

$$
(\ln f)' = \frac{f'}{f}.
$$

So we first compute:

$$
\ln f = \ln x^r = r\ln x,
$$

And then take the derivative of both sides to get:

$$
(\ln f)' = \frac rx.
$$

Since $(\ln f)' = \dfrac{f'}{f}$, we have:

$$
f' = f(\ln f)' = x^r\left(\frac rx\right) = rx^{r-1}.
$$

Look over the two methods again—the calculations are almost the same. This is typical. To use the second method we had to introduce a new symbol like $u$ or $f$. In the first method we had to deal with exponents. It's worthwhile knowing both methods.
