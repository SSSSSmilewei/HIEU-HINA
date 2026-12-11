# Antiderivatives

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Antiderivatives

This is a new notation and also a new concept. $G(x) = \displaystyle\int g(x)\,dx$ is the **antiderivative** of $g$. Other ways of saying this are:

$$
G'(x) = g(x), \qquad\text{or}\qquad dG = g(x)\,dx.
$$

There are a few things to notice about this definition. It includes a differential $dx$. It also includes the symbol $\displaystyle\int$, called an **integral sign**; the expression $\displaystyle\int g(x)\,dx$ is an integral. Another name for the antiderivative of $g$ is the **indefinite integral** of $g$. (We'll learn what “indefinite” means in this context very shortly.)

If $G(x)$ is the antiderivative of $g(x)$ then $G'(x) = g(x)$. To find the antiderivative of a function $g$ (to integrate $g$), we need to find a function whose derivative is $g$. In practice, finding antiderivatives is not as easy as finding derivatives, but we want to be able to integrate as many things as possible. We'll start with some examples.

**Example: $\sin x$**

We start with the integral of $g(x) = \sin x$. This is a function whose derivative is $\sin x$. What function has $\sin x$ as its derivative?

**Student**: $-\cos x$.

Because the derivative of $-\cos x$ is $\sin x$, this is an antiderivative of $\sin x$. If

$$
G(x) = -\cos x, \qquad\text{then}\qquad G'(x) = \sin x.
$$

On the other hand, if we had instead chosen $G(x) = -\cos x + 7$ we would still have had $G'(x) = \sin x$. Because the derivative of a constant is 0, we can add any constant to $G(x)$ and still have an antiderivative of $\sin x$. We write:

$$
\int \sin x\,dx = -\cos x + c,
$$

and call this the **indefinite** integral of $\sin x$ because $c$ can be any constant — it's an indefinite value. Whenever we take the antiderivative of something, our answer is ambiguous up to a constant.

## Clip 2: Antiderivative of xa

What function has the derivative $x^a$? We know that the exponent decreases by one when we differentiate, so we guess $x^{a+1}$. This doesn't quite work:

$$
d(x^{a+1}) = (a + 1)x^a\,dx.
$$

We have to divide both sides by the constant $(a + 1)$ to get the correct answer:

$$
d\left(\frac{x^{a+1}}{a + 1}\right) = x^a\,dx, \qquad \int x^a\,dx = \frac{x^{a+1}}{a + 1} + c.
$$

But wait! Although it's true that $d(x^{a+1}) = (a + 1)x^a\,dx$, it is not always true that $\displaystyle\int x^a\,dx = \frac{x^{a+1}}{a + 1} + c$. When $a = -1$ the denominator is zero. However, we can still say that $\displaystyle\int x^a\,dx = \frac{x^{a+1}}{a + 1} + c$ for $a \ne -1$.

What happens when $a = -1$? What is $\displaystyle\int \frac1x\,dx$?

So far we've used the formulas $\dfrac{d}{dx}\cos x = -\sin x$ and $\dfrac{d}{dx}x^{n+1} = (n + 1)x^n$. An important part of integration is remembering formulas for derivatives and “reading them backward”. In this case, the formula we need is $\dfrac{d}{dx}\ln x = \dfrac1x$. Using this, we get $\displaystyle\int \frac1x\,dx = \ln x + c$.

This formula is fine when $x > 0$, but $\ln x$ is not defined when $x$ is negative. The more standard form of this equation is:

$$
\int \frac{dx}{x} = \ln|x| + c.
$$

The absolute value doesn't change anything when $x > 0$, so we only need to check this formula when $x$ is negative. In order to do so, we have to differentiate $\ln|x|$:

$$
\begin{aligned}
\frac{d}{dx}\ln|x| &= \frac{d}{dx}\ln(-x) && (x < 0 \text{ if } |x| = -x) \\
&= \frac{1}{-x}\frac{d}{dx}(-x) && (\text{chain rule}) \\
&= \frac{-1}{-x} = \frac1x.
\end{aligned}
$$

If we graph $\ln|x|$ we can see that this function does have slope $\dfrac1x$.

> Figure 1: Graphs of $y = \ln(-x)$ (the part with $x < 0$, above) and $y' = \dfrac1x$ (below).

## Clip 3: More Antiderivatives

**Example**: $\displaystyle\int \sec^2 x\,dx$

Searching for antiderivatives will help you remember the specific formulas for derivatives. In this case, you need to remember that $\dfrac{d}{dx}\tan x = \sec^2 x$:

$$
\int \sec^2 x\,dx = \tan x + c.
$$

**Example**: $\displaystyle\int \frac{1}{\sqrt{1 - x^2}}\,dx$

An alternate way to write this integral is $\displaystyle\int \frac{dx}{\sqrt{1 - x^2}}$. This is consistent with the idea that $dx$ is an infinitesimal quantity which can be treated like any other number.

We remember $\dfrac{d}{dx}\sin^{-1}x = \dfrac{1}{\sqrt{1 - x^2}}$ and conclude that:

$$
\int \frac{dx}{\sqrt{1 - x^2}} = \sin^{-1}x + c.
$$

**Example**: $\displaystyle\int \frac{dx}{1 + x^2}$

$$
\int \frac{dx}{1 + x^2} = \tan^{-1}x + c.
$$

When looking for antiderivatives, you'll spend a lot of time thinking about derivatives. For a little while you may get the two mixed up and differentiate where you were meant to integrate, or vice-versa. With practice, this problem goes away.

Here is a list of the antiderivatives presented in this lecture:

1. $\displaystyle\int \sin x\,dx = -\cos x + c$ where $c$ is any constant.
2. $\displaystyle\int x^n\,dx = \frac{x^{n+1}}{n + 1} + c$ for $n \ne -1$.
3. $\displaystyle\int \frac{dx}{x} = \ln|x| + c$. (This takes care of the exceptional case $n = -1$ in 2.)
4. $\displaystyle\int \sec^2 x\,dx = \tan x + c$.
5. $\displaystyle\int \frac{dx}{\sqrt{1 - x^2}} = \sin^{-1}x + c$ (where $\sin^{-1}x$ denotes “inverse sine” or arcsin, and not $\dfrac{1}{\sin x}$).
6. $\displaystyle\int \frac{dx}{1 + x^2} = \tan^{-1}x + c$.

## Clip 4: Unique Up to a Constant

**Theorem**: If $F'(x) = f(x)$ and $G'(x) = f(x)$, then $F(x) = G(x) + c$.

In other words, once we've found one antiderivative of a function we know that any other antiderivative we might find will only differ from it by some added constant.

**Proof**: If $F' = G'$ then $(F - G)' = F' - G' = f - f = 0$.

Recall that we proved as a corollary of the Mean Value Theorem that if a function's derivative is zero then it is constant. Hence $G(x) - F(x) = c$ (for some constant $c$). That is, $G(x) = F(x) + c$.

This is a very important fact. It's the basis for calculus; the reason why it makes sense to do calculus at all. This theorem tells us that if we know the rate of change of a function we can find out everything else about the function except this starting value $c$.
