# An Interesting Limit Involving e

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Value of e

Find the value of

$$
\lim_{n \to \infty} \left(1 + \frac1n\right)^n
$$

the limit.

Technically this is not a calculus problem, but we will use some calculus to solve it. There are two reasons to discuss this now: first, that the answer is very interesting, and second, that it has another moving exponent — the exponent $n$ in the problem is changing as we take the limit.

Whenever we're faced with a moving exponent, our first step is to use a logarithm to turn the exponent into a multiple:

$$
\ln\left[\left(1 + \frac1n\right)^n\right] = n\ln\left(1 + \frac1n\right).
$$

Now we want to start thinking about the limit of this quantity as $n$ approaches infinity. We've had a lot of practice thinking about limits as $\Delta x$ approaches zero and very little practice with numbers approaching infinity, so it makes sense to try to rephrase this from a question about a very large number $n$ to a question about a very small number $\Delta x$.

The quantity $\Delta x = 1/n$ will approach zero as $n$ goes to infinity. If $\Delta x = 1/n$ then $n = 1/\Delta x$, and we get:

$$
\lim_{n \to \infty} \left[n\ln\left(1 + \frac1n\right)\right] = \lim_{\Delta x \to 0} \left[\frac{1}{\Delta x}\ln(1 + \Delta x)\right].
$$

This doesn't look like much of an improvement, but by subtracting $0 = \ln 1$ from $\ln(1 + \Delta x)$ we can put it in a familiar form:

$$
\begin{aligned}
\lim_{\Delta x \to 0} \left[\frac{1}{\Delta x}\ln(1 + \Delta x)\right] &= \lim_{\Delta x \to 0} \frac{1}{\Delta x}\bigl(\ln(1 + \Delta x) - \ln 1\bigr) \\
&= \lim_{\Delta x \to 0} \frac{\ln(1 + \Delta x) - \ln 1}{\Delta x} \\
&= \left.\frac{d}{dx}\ln x\right|_{x = 1} = \left.\frac1x\right|_{x = 1} = 1.
\end{aligned}
$$

By strategically subtracting zero ($\ln 1$), we were able to turn this ugly limit into a difference quotient, which we could then evaluate using calculus.

Now we just have to work backward to figure out the answer to our original question:

$$
\lim_{n \to \infty} \left(1 + \frac1n\right)^n = \lim_{n \to \infty} e^{\ln\left[\left(1 + \frac1n\right)^n\right]} = e^{\lim_{n \to \infty} \ln\left[\left(1 + \frac1n\right)^n\right]} = e^1 = e.
$$

That's right,

$$
\lim_{n \to \infty} \left(1 + \frac1n\right)^n = e,
$$

and we now have a way to get a numerical value for $e$. Using this formula we can find the value of $e$ with as much precision as our calculators will allow. For example,

$$
\left(1 + \frac{1}{10000}\right)^{10000} \approx 2.7182.
$$

(*Translator's note: The second equality moves the limit into the exponent, using the continuity of the exponential function $e^x$. The original text calls the form $\ln(1 + \Delta x) - \ln 1$ divided by $\Delta x$ a "difference equation"; what it actually refers to is the difference quotient.*)

## Clip 2: Value of e, Revisited

We calculated that if $a_k = \left(1 + \frac1k\right)^k$, then $\displaystyle\lim_{k \to \infty} a_k = e$ by first showing that $\displaystyle\lim_{k \to \infty} \ln a_k = 1$. Since $e^{\ln a_k} = a_k$, as $k$ goes to infinity $a_k = e^{\ln a_k}$ will tend toward $e^1 = e$.

The key point here was that $a_k = e^{\ln a_k}$; that the natural log function is the inverse of the exponential function.

**Question**: Shouldn't $\ln a_k$ tend towards zero, because $a_k$ tends toward 1?

**Answer**: It's true that $\left(1 + \frac1k\right)$ tends toward 1, and so $\ln\left(1 + \frac1k\right)$ tends toward 0. But that's not the limit we want; we're asking about $\ln a_k = k \cdot \ln\left(1 + \frac1k\right)$. As $\ln\left(1 + \frac1k\right)$ is tending toward 0, $k$ tends toward infinity. That's why we needed to use limits and derivatives to figure out what the limit of this expression was.

(*Translator's note: The claim that "$a_k$ tends toward 1" is the questioner's misunderstanding; the base $1 + \frac1k$ of $a_k$ tends toward 1, but $a_k$ itself tends toward $e$.*)

We know that $\displaystyle\lim_{k \to \infty} a_k = e$, and all equalities can be read in both directions. So $e = \displaystyle\lim_{k \to \infty} \left(1 + \frac1k\right)^k$. In other words, this limit is a formula for $e$.

By looking at the formula from a different angle, we discover that we can use the expression $\left(1 + \frac1k\right)^k$ to compute a base $e$ for which the graph of $e^x$ has slope 1 when $x = 0$.

Often we can improve our understanding of mathematics by looking at things in several different ways, and that's what we're going to be doing at the end of this lecture on derivatives.
