# Higher Derivatives

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Higher Derivatives

**Higher derivatives** are derivatives of derivatives. Given a differentiable function $u = u(x)$ its derivative $u'$ is a new function, which we may be able to differentiate again to get $(u')' = u''$.

For example, if $u(x) = \sin x$ then $u' = \cos x$ and $u'' = -\sin x$. We can go on: $(u'')' = u''' = -\cos x$ ($u''' = u^{(3)}$ is called the **third derivative** of $u$ and $u''$ is the **second derivative**) and $u'''' = u^{(4)} = \sin x$. The function $\sin x$ is a special example—we won't usually “come back to” the function we started with.

Since there's more than one way to write derivatives, there's more than one notation for higher derivatives.

**Notations**

| Newton's notation | Operator $D$ | Leibniz notation | Operator $\frac{d}{dx}$ |
|---|---|---|---|
| $f'(x)$ | $Df$ | $\dfrac{df}{dx}$ | $\dfrac{d}{dx}f$ |
| $f''(x)$ | $D^2f$ | $\dfrac{d^2f}{dx^2}$ | $\left(\dfrac{d}{dx}\right)^2 f$ |
| $f'''(x)$ | $D^3f$ | $\dfrac{d^3f}{dx^3}$ | $\left(\dfrac{d}{dx}\right)^3 f$ |
| $f^{(n)}(x)$ | $D^nf$ | $\dfrac{d^nf}{dx^n}$ | $\left(\dfrac{d}{dx}\right)^n f$ |

The symbols $D$ and $\dfrac{d}{dx}$ represent “operators” which can be applied to a function. When you apply one of these operators to a function you get the derivative of that function.

## Clip 2: Example: Dⁿ xⁿ

Let's calculate the $n$th derivative of $x^n$:

$$
D^n x^n = \;? \qquad (n = 1, 2, 3, \ldots)
$$

Let's start small and look for a pattern:

$$
\begin{aligned}
Dx^n &= nx^{n-1} \\
D^2x^n &= n(n - 1)x^{n-2} \\
D^3x^n &= n(n - 1)(n - 2)x^{n-3} \\
&\;\;\vdots \\
D^{n-1}x^n &= \bigl(n(n - 1)(n - 2) \cdots 2\bigr)x^1
\end{aligned}
$$

We can guess this $n - 1$st derivative from the pattern established by the first three derivatives. The power of $x$ decreases by 1 at every step, so the power of $x$ on the $n - 1$st step will be 1. At each step we multiply the derivative by the power of $x$ from the previous step, so at the $n - 1$st step we'll be multiplying by the previous power 2 of $x$.

Differentiating one more time we get:

$$
D^n x^n = \bigl(n(n - 1)(n - 2) \cdots 2 \cdot 1\bigr) \cdot 1.
$$

The number $n(n - 1)(n - 2) \cdots 2 \cdot 1$ is written $n!$ and is called “$n$ factorial”. What we've just seen forms the basis of a proof by mathematical induction that $D^n x^n = n!$. So $D^n x^n$ is a constant!

The final question for the lecture is: what is $D^{n+1}x^n$?

Answer: It's the derivative of a constant, so it's 0.
