# Product Rule

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction of Product and Quotient Rules

We've just seen some specific rules for taking the derivatives of the cosine and sine functions. Here are some general rules which we'll discuss in more detail later.

**Product Rule**

$$
(uv)' = u'v + uv'
$$

The way that you should remember this is by thinking about changing one function ($u$ or $v$) at a time. This is a good general procedure when taking derivatives involving multiple functions.

**Quotient Rule**

$$
\left(\frac{u}{v}\right)' = \frac{u'v - uv'}{v^2} \qquad (v \ne 0).
$$

You'll see proofs of these soon, and you should be able to prove facts like these for your homework and exams.

## Clip 2: Introduction to General Rules for Differentiation

We've now seen several specific rules for differentiation; for example, the derivative of $x^n$ is $nx^{n-1}$. We've even seen a few examples using this formula. We've also seen some general rules for extending these calculations. For instance, $(cu)' = c \cdot u'$ and $(u + v)' = u' + v'$.

Today we'll learn more general rules: how to differentiate a product of functions, a quotient of functions, and best of all a composition of functions. At the end we'll learn something about higher derivatives.

## Clip 3: Product Rule

The product rule tells us how to take the derivative of the product of two functions:

$$
(uv)' = u'v + uv'.
$$

This seems odd — that the product of the derivatives is a sum, rather than just a product of derivatives — but in a minute we'll see why this happens.

First, we'll use this rule to take the derivative of the product $x^n \sin x$ — a function we would not be able to differentiate without this rule. Here the first function $u$ is $x^n$, and the second function $v$ is $\sin x$. According to the specific rule for the derivative of $x^n$, $u'$ must be $nx^{n-1}$. If $v = \sin x$ then $v' = \cos x$. The product rule tells us that $(uv)' = u'v + uv'$, so

$$
\frac{d}{dx}\bigl(x^n \sin x\bigr) = nx^{n-1}\sin x + x^n \cos x.
$$

By applying this rule repeatedly, we can find derivatives of more complicated products:

$$
(uvw)' = u'(vw) + u(vw)' = u'vw + u(v'w + vw') = u'vw + uv'w + uvw'.
$$

Now let's see why this is true:

$$
(uv)' = \lim_{\Delta x \to 0} \frac{(uv)(x + \Delta x) - (uv)(x)}{\Delta x} = \lim_{\Delta x \to 0} \frac{u(x + \Delta x)v(x + \Delta x) - u(x)v(x)}{\Delta x}.
$$

We want our final formula to appear in terms of $u$, $v$, $u'$ and $v'$. We know that $u' = \displaystyle\lim_{\Delta x \to 0} \frac{u(x + \Delta x) - u(x)}{\Delta x}$, and we see that $u(x + \Delta x)v(x + \Delta x) - u(x)v(x)$ looks a little bit like $\bigl(u(x + \Delta x) - u(x)\bigr)v(x)$. By using a little bit of algebra we can get $\bigl(u(x + \Delta x) - u(x)\bigr)v(x)$ to appear in our formula; this process is described below.

First, notice that:

$$
u(x + \Delta x)v(x) - u(x + \Delta x)v(x) = 0.
$$

Adding zero to the numerator doesn't change the value of our expression, so:

$$
(uv)' = \lim_{\Delta x \to 0} \frac{u(x + \Delta x)v(x) - u(x)v(x) + u(x + \Delta x)v(x + \Delta x) - u(x + \Delta x)v(x)}{\Delta x}.
$$

We then re-arrange that expression to get:

$$
(uv)' = \lim_{\Delta x \to 0} \left[\left(\frac{u(x + \Delta x) - u(x)}{\Delta x}\right)v(x) + u(x + \Delta x)\left(\frac{v(x + \Delta x) - v(x)}{\Delta x}\right)\right].
$$

We proved that if $u$ and $v$ are differentiable they must be continuous, so the limit of the sum is the sum of the limits:

$$
\lim_{\Delta x \to 0} \left(\frac{u(x + \Delta x) - u(x)}{\Delta x}\right)v(x) + \lim_{\Delta x \to 0} u(x + \Delta x)\left(\frac{v(x + \Delta x) - v(x)}{\Delta x}\right),
$$

or in other words,

$$
(uv)' = u'(x)v(x) + u(x)v'(x).
$$

Note: we also used the fact that

$$
\lim_{\Delta x \to 0} u(x + \Delta x) = u(x),
$$

which is true because $u$ is differentiable and therefore continuous.
