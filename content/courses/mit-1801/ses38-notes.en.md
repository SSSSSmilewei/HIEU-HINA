# Integration by Substitution

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Substitution

We want to compute $\displaystyle\int x^3(x^4 + 2)^5\,dx$.

We already have a formula for $\displaystyle\int x^n\,dx$, so we could expand $(x^4 + 2)^5$ and integrate the polynomial. That would be messy. Instead, we'll use the method of **substitution**.

Finding the exact integral of a function is much harder than finding its derivative; occasionally it's impossible. In this unit we're only going to use one method, which means that whenever you see an integral, either you'll be able to divine immediately what the answer is, or you'll use substitution. The method of substitution is tailor-made for differential notation.

To use the method of substitution, find the messiest function in your integral; in this case, that will be $u = x^4 + 2$. The differential of $u$ is $du = u'\,dx = 4x^3\,dx$. Luckily, we can substitute these two expressions into our original integral and simplify it considerably.

The original problem was to find $\displaystyle\int x^3(x^4 + 2)^5\,dx$. We can replace $(x^4 + 2)^5$ by $u^5$, and $x^3\,dx$ by $\frac14du$:

$$
\int x^3(x^4 + 2)^5\,dx = \int \underbrace{(x^4 + 2)^5}_{u^5}\underbrace{x^3\,dx}_{\frac14du} = \frac14\int u^5\,du = \frac14 \cdot \frac16u^6 + c = \frac{u^6}{24} + c.
$$

This is not the answer to the question, because this answer is expressed in terms of $u$. The problem was posed in terms of the variable $x$. We change variables back to $x$ by plugging in our definition of $u$:

$$
\frac{u^6}{24} = \frac{(x^4 + 2)^6}{24}.
$$

We conclude that:

$$
\int x^3(x^4 + 2)^5\,dx = \frac{(x^4 + 2)^6}{24} + c.
$$

## Clip 2: Integration by &ldquo;Advanced Guessing&rdquo;

**Example**: $\displaystyle\int \frac{x\,dx}{\sqrt{1 + x^2}}$

If we use the method of substitution, we start by setting $u$ equal to the ugliest part of our integral:

$$
u = 1 + x^2, \qquad du = 2x\,dx.
$$

The calculation looks like:

$$
\int \frac{x\,dx}{\sqrt{1 + x^2}} = \int \frac{\frac12du}{\sqrt u} = \frac12\int u^{-1/2}\,du = \frac12 \cdot \frac{u^{1/2}}{1/2} + c = u^{1/2} + c = \sqrt{1 + x^2} + c.
$$

A better way to compute this is what we call "advanced guessing". Once you've done enough of these problems that you know what's going to happen, you can look at the $\sqrt{1 + x^2}$ in the denominator and guess that the answer will involve $(1 + x^2)^{1/2}$. Once you've made a guess, differentiate it and see if it works!

$$
\frac{d}{dx}(1 + x^2)^{1/2} = \frac12(1 + x^2)^{-1/2}(2x) = \frac{x}{\sqrt{1 + x^2}}.
$$

As you can see, using this method we quickly confirm that:

$$
\int \frac{x\,dx}{\sqrt{1 + x^2}} = (1 + x^2)^{1/2} + c.
$$

This method is highly recommended, but it takes some getting used to.

**Example**: $\displaystyle\int e^{6x}\,dx$

We know that the derivative of $e^x$ is $e^x$, so we guess $e^{6x}$. Then we check our guess using the chain rule:

$$
\frac{d}{dx}e^{6x} = e^{6x}(6) = 6e^{6x}.
$$

This has a multiple of 6 that's not in the integral we're trying to compute, so we should divide our guess by 6 to get the correct answer:

$$
\int e^{6x}\,dx = \frac16e^{6x} + c.
$$

We could also have used the substitution $u = 6x$. It would have worked, but it would have taken much longer.

## Clip 3: More Examples of Integration

**Example**: $\displaystyle\int xe^{-x^2}\,dx$

For this, we guess $e^{-x^2}$, hoping that the chain rule will somehow provide the missing factor of $x$ in the integral. As usual, we take the derivative to check:

$$
\frac{d}{dx}e^{-x^2} = e^{-x^2}(-2x) = -2xe^{-x^2}.
$$

We're off by a factor of $-2$, so we divide our original guess by this constant to reach the conclusion that:

$$
\int xe^{-x^2}\,dx = -\frac12e^{-x^2} + c.
$$

**Caution**: If you solve integrals by guessing and don't check your answer by taking a derivative, you're likely to make mistakes.

**Example**: $\displaystyle\int \sin x\cos x\,dx$

What's a good guess?

**Student**: $\sin^2 x$.

Let's check it!

$$
\frac{d}{dx}\sin^2 x = 2\sin x\cos x.
$$

So:

$$
\int \sin x\cos x\,dx = \frac12\sin^2 x + c.
$$

An equally acceptable answer is:

$$
\int \sin x\cos x\,dx = -\frac12\cos^2 x + c.
$$

This seems like a contradiction; let's check our answer:

$$
\frac{d}{dx}\cos^2 x = (2\cos x)(-\sin x) = -2\sin x\cos x.
$$

Both answers are correct! But we just proved that antiderivatives are unique up to a constant. What's going on?

It turns out that the difference between the two answers is a constant:

$$
\frac12\sin^2 x - \left(-\frac12\cos^2 x\right) = \frac12(\sin^2 x + \cos^2 x) = \frac12.
$$

So:

$$
\frac12\sin^2 x - \frac12 = \frac12(\sin^2 x - 1) = \frac12(-\cos^2 x) = -\frac12\cos^2 x.
$$

The two answers are, in fact, equivalent. The constant $c$ is shifted by $\frac12$ from one answer to the other.

**Example**: $\displaystyle\int \frac{dx}{x\ln x}$

We will assume $x > 0$ so that $\ln x$ is defined. We don't quickly come up with a good guess, so we use the method of substitution (which is the only other method we know). The ugliest part of the integral is the natural log, so we choose:

$$
u = \ln x.
$$

One advantage of this choice is that taking the differential of $\ln x$ makes it simpler: $du = \dfrac{dx}{x}$. Substitute these into the integral to get:

$$
\int \frac{dx}{x\ln x} = \int \underbrace{\frac{1}{\ln x}}_{\frac1u}\underbrace{\frac{dx}{x}}_{du} = \int \frac{du}{u} = \ln|u| + c = \ln|\ln x| + c.
$$

For this example, the method of substitution is better than guessing.
