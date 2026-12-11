# Linear Approximation

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Linear Approximation

We're starting a new unit: **applications of differentiation**.

We're going to do two applications today. The first is **linear approximation**, which is encompassed by the single formula:

$$
f(x) \approx f(x_0) + f'(x_0)(x - x_0),
$$

but it will take at least half an hour to explain how this formula is used.

## Clip 2: Linear Approximation to ln x at x=1

If you have a curve $y = f(x)$, it and its tangent line

$$
y = f(x_0) + f'(x_0)(x - x_0)
$$

are approximately the same.

> Figure 1: The tangent line as a linear approximation to a curve: the line $y = b + a(x - x_0)$ is tangent to the curve $y = f(x)$ at the point $(x_0, f(x_0))$, where $b = f(x_0)$ and $a = f'(x_0)$.

The tangent line approximates $f(x)$. It gives a good approximation near the tangent point $x_0$; as you move away from $x_0$, however, the approximation grows less accurate.

$$
f(x) \approx f(x_0) + f'(x_0)(x - x_0)
$$

**Example 1** Let $f(x) = \ln x$. Then $f'(x) = \dfrac1x$. We'll use the base point $x_0 = 1$ because we can easily evaluate $\ln 1 = 0$. Note also that $f'(x_0) = \dfrac11 = 1$.

Then the formula for linear approximation tells us that:

$$
\ln x \approx \ln 1 + 1 \cdot (x - 1) = 0 + (x - 1) = x - 1.
$$

Graph the curve $y = \ln x$ and the line $y = x - 1$. You'll see that the two graphs are very close together when $x = x_0 = 1$. You'll also see that they're only near each other when $x$ is near 1.

The point of linear approximation is that the curve (in this case $y = \ln x$) is approximately the same as the tangent line ($y = x - 1$) when $x$ is close to the base point $x_0$.

## Clip 3: Linear Approximation and the Definition of the Derivative

Another way to understand the formula for linear approximation involves the definition of the derivative:

$$
f'(x_0) = \lim_{\Delta x \to 0} \frac{\Delta f}{\Delta x}.
$$

Look at this backward:

$$
\lim_{\Delta x \to 0} \frac{\Delta f}{\Delta x} = f'(x_0).
$$

We can interpret this to mean that

$$
\frac{\Delta f}{\Delta x} \approx f'(x_0) \qquad \text{when } \Delta x \approx 0 \text{}.
$$

In other words, the average rate of change $\dfrac{\Delta f}{\Delta x}$ is nearly the same as the infinitesimal rate of change $f'(x_0)$.

Multiply both sides by $\Delta x$ and remind ourselves what $\Delta x$ and $\Delta f$ are abbreviations for; we can then see that this and the original formula

$$
f(x) \approx f(x_0) + f'(x_0)(x - x_0)
$$

are one and the same:

$$
\begin{aligned}
\frac{\Delta f}{\Delta x} &\approx f'(x_0) \\
\Delta f &\approx f'(x_0)\Delta x \\
f(x) - f(x_0) &\approx f'(x_0)(x - x_0) \\
f(x) &\approx f(x_0) + f'(x_0)(x - x_0).
\end{aligned}
$$

So we have two different ways of writing a formula for linear approximation. When you're solving linear approximation problems, try to choose the most appropriate formula for the problem you're working on.

## Clip 4: Approximations at 0 for Sine, Cosine and Exponential Functions

Here is a list of several linear approximations which you may want to memorize. Half the work of memorizing a linear approximation is memorizing the derivative of a function at a base point, so memorizing these formulas should improve your knowledge of derivatives.

To make things as simple as possible, we always use base point $x_0 = 0$ and assume that $x \approx 0$. Then our general formula becomes

$$
f(x) \approx f(0) + f'(0)x.
$$

Remember that when $x$ is not near zero, this approximation probably won't work.

(Later we'll discuss exactly how close $x$ has to be to zero; this is partly a matter of intuition and is very important in applications.)

We want to find linear approximations for the functions $\sin x$, $\cos x$ and $e^x$ when $x$ is near 0. We'll start by building a table of values of $f'(x)$, $f(0)$, and $f'(0)$; from these we can "read off" the linear approximations.

| $f(x)$ | $f'(x)$ | $f(0)$ | $f'(0)$ |
|---|---|---|---|
| $\sin x$ | $\cos x$ | 0 | 1 |
| $\cos x$ | $-\sin x$ | 1 | 0 |
| $e^x$ | $e^x$ | 1 | 1 |

We can now plug the values for $f(0)$ and $f'(0)$ into our formula $f(x) \approx f(0) + f'(0)x$ to get linear approximations for these functions:

1. $\sin x \approx x$   (if $x \approx 0$)   (see part (a) of Fig. 1)
2. $\cos x \approx 1$   (if $x \approx 0$)   (see part (b) of Fig. 1)
3. $e^x \approx 1 + x$   (if $x \approx 0$)

> Figure 1: Linear approximations to sine and cosine at $x = 0$. (a) $\sin x$ and the line $y = x$; (b) $\cos x$ and the line $y = 1$.

## Clip 5: Approximations at 0 for ln(1+x) and (1+x)r

Next, we compute two linear approximations that are slightly more challenging. Here's the table of values:

| $f(x)$ | $f'(x)$ | $f(0)$ | $f'(0)$ |
|---|---|---|---|
| $\ln(1 + x)$ | $\dfrac{1}{1 + x}$ | 0 | 1 |
| $(1 + x)^r$ | $r(1 + x)^{r-1}$ | 1 | $r$ |

and here are the linear approximations we get from the table:

1. $\ln(1 + x) \approx x$   (if $x \approx 0$)
2. $(1 + x)^r \approx 1 + rx$   (if $x \approx 0$)

Remember that we computed the linear approximation to $\ln x$ at $x_0 = 1$. Since our base point wasn't 0 we couldn't include that here. Because $\ln x \to -\infty$ as $x \to 0$, a linear approximation of $\ln x$ near $x_0 = 0$ is useless to us. Instead we have a linear approximation of the function $\ln(1 + x)$ near our default base point $x_0 = 0$, which works out to nearly the same thing as a linear approximation of $\ln x$ near $x_0 = 1$.

Similarly, we found a linear approximation to $(1 + x)^r$; not to $x^r$. For some values of $r$, $x^r$ is not well behaved when $x = 0$. If we really need an approximation of $x^r$ we can get one by a change of variables.

For example, in a previous example we computed that $\ln u \approx u - 1$ for $u \approx 1$ (we've just replaced $x$ by $u$.) Now we change variables by setting $u = 1 + x$. If we plug in $1 + x$ everywhere we had a $u$ we get

$$
\ln(1 + x) \approx (1 + x) - 1 = x,
$$

which is exactly the formula we have above.

If you've memorized $\ln(1 + x) \approx x$ for $x \approx 0$ you can quickly find an approximation for $\ln u$ for $u \approx 1$ through the change of variables $x = u - 1$.

(*Translator's note: Here the original text misprints "for $u \approx 1$" as "for $u \approx 0$"; the translation has been corrected.*)
