# Introduction to Quadratic Approximation

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: The Formula for Quadratic Approximation

**Quadratic approximation** is an extension of linear approximation — we're adding one more term, which is related to the second derivative. The formula for the quadratic approximation of a function $f(x)$ for values of $x$ near $x_0$ is:

$$
f(x) \approx f(x_0) + f'(x_0)(x - x_0) + \frac{f''(x_0)}{2}(x - x_0)^2 \qquad (x \approx x_0).
$$

Compare this to our old formula for the linear approximation:

$$
f(x) \approx f(x_0) + f'(x_0)(x - x_0) \qquad (x \approx x_0).
$$

We got from the linear approximation to the quadratic one by adding one more term that is related to the second derivative:

$$
f(x) \approx \underbrace{f(x_0) + f'(x_0)(x - x_0)}_{\text{linear part}} + \underbrace{\frac{f''(x_0)}{2}(x - x_0)^2}_{\text{quadratic part}} \qquad (x \approx x_0).
$$

These are more complicated, and so are only used when higher accuracy is needed.

We'd like to develop a catalog of quadratic approximations similar to our catalog of linear approximations. Let's start by looking at the quadratic version of our estimate of $\ln(1.1)$. The formula for the quadratic approximation turns out to be:

$$
\ln(1 + x) \approx x - \frac{x^2}{2},
$$

and so $\ln(1.1) = \ln\left(1 + \frac{1}{10}\right) \approx \frac{1}{10} - \frac12\left(\frac{1}{10}\right)^2 = 0.095$. This is not the value 0.1 that we got from the linear approximation, but it's pretty close (and slightly more accurate).

## Clip 2: Explaining the Formula by Example

As we saw last time, quadratic approximations are a little more complicated than linear approximation. Use these when the linear approximation is not enough. For example, most modeling in economics uses quadratic approximation. When using approximation you sacrifice some accuracy for the ability to perform complex calculations; using approximations more precise than quadratic approximations can make your calculations too unwieldy to be useful.

The basic formula for quadratic approximation with base point $x_0 = 0$ is:

$$
f(x) \approx f(0) + f'(0)x + \frac{f''(0)}{2}x^2 \qquad (x \approx 0).
$$

This works for values of $x$ near 0; it is just the formula for linear approximation with one new term.

Where did that extra term come from, and what is the $\frac12$ doing in front of the $x^2$? We'll explain this in terms of what happens if the graph of our function is a parabola. If the graph of a function is a parabola, that function is a quadratic function. Ideally, the quadratic approximation of a quadratic function should be identical to the original function.

For instance, consider:

$$
f(x) = a + bx + cx^2; \qquad f'(x) = b + 2cx; \qquad f''(x) = 2c.
$$

Set the base point $x_0 = 0$. Now we try to recover the values of $a$, $b$ and $c$ from our information about the derivatives of $f(x)$:

$$
\begin{aligned}
f(0) &= a + b \cdot 0 + c \cdot 0^2 &&\Longrightarrow\; a = f(0) \\
f'(0) &= b + 2c \cdot 0 = b &&\Longrightarrow\; b = f'(0) \\
f''(0) &= 2c &&\Longrightarrow\; c = \frac{f''(0)}{2}.
\end{aligned}
$$

This tells us what the coefficients of the quadratic approximation formula must be in order for the quadratic approximation of a quadratic function to equal that function. To confirm this, we see that applying the formula to our quadratic function $f(x) = a + bx + cx^2$ yields the quadratic approximation:

$$
f(x) \approx a + bx + \frac{2c}{2}x^2,
$$

This is exactly $f(x)$ itself.

Another way to think about this is that in the linear approximation of a function, the first derivative of the approximation is the same as the first derivative of the function. In a quadratic approximation, the first and second derivatives of the approximation are the same as the first and second derivatives of the function. If the $\frac12$ weren't there, this wouldn't be true.

(*Translator's note: The formula at the start of this section in the original text is still written in the general form with base point $x_0$; this translation rewrites it with base point 0. The two agree when $x_0 = 0$.*)

## Clip 3: Quadratic Approximation at 0 for Several Examples

The formula

$$
f(x) \approx f(x_0) + f'(x_0)(x - x_0) + \frac{f''(x_0)}{2}(x - x_0)^2 \qquad (x \approx x_0)
$$

We'll save the derivation of this formula for later; right now we're going to find the formulas for the quadratic approximations of the functions for which we have a library of linear approximations.

**Basic Quadratic Approximations**

In order to find quadratic approximations, we need to compute the second derivatives of the functions we're interested in:

| $f(x)$ | $f'(x)$ | $f''(x)$ | $f(0)$ | $f'(0)$ | $f''(0)$ |
|---|---|---|---|---|---|
| $\sin x$ | $\cos x$ | $-\sin x$ | 0 | 1 | 0 |
| $\cos x$ | $-\sin x$ | $-\cos x$ | 1 | 0 | $-1$ |
| $e^x$ | $e^x$ | $e^x$ | 1 | 1 | 1 |
| $\ln(1 + x)$ | $\dfrac{1}{1 + x}$ | $\dfrac{-1}{(1 + x)^2}$ | 0 | 1 | $-1$ |
| $(1 + x)^r$ | $r(1 + x)^{r-1}$ | $r(r - 1)(1 + x)^{r-2}$ | 1 | $r$ | $r(r - 1)$ |

Plugging the values of $f(0)$, $f'(0)$ and $f''(0)$ into the quadratic approximation, we get:

1. $\sin x \approx x$ (if $x \approx 0$)
2. $\cos x \approx 1 - \dfrac{x^2}{2}$ (if $x \approx 0$)
3. $e^x \approx 1 + x + \dfrac{x^2}{2}$ (if $x \approx 0$)
4. $\ln(1 + x) \approx x - \dfrac{x^2}{2}$ (if $x \approx 0$)
5. $(1 + x)^r \approx 1 + rx + \dfrac{r(r - 1)}{2}x^2$ (if $x \approx 0$)

We've computed some formulas; now let's think about their meaning.

**Geometric Significance (of the Quadratic Term)**

A quadratic approximation gives a best-fit parabola to a function. For example, let's consider $f(x) = \cos x$ (see Figure 1).

The linear approximation of $\cos x$ near $x_0 = 0$ approximates the graph of the cosine function by the straight horizontal line $y = 1$. This doesn't seem like a very good approximation.

The quadratic approximation to the graph of $\cos x$ is a parabola that opens downward; at $x_0 = 0$ it is much closer to the shape of the graph than the line $y = 1$.

> Figure 1: The quadratic approximation to $\cos x$: the cosine curve and the parabola $1 - x^2/2$ nearly coincide near $x = 0$.

To find the equation of this quadratic approximation, we set $x_0 = 0$ and perform the following calculations:

$$
\begin{aligned}
f(x) &= \cos x &&\Longrightarrow\; f(0) = \cos 0 = 1 \\
f'(x) &= -\sin x &&\Longrightarrow\; f'(0) = -\sin 0 = 0 \\
f''(x) &= -\cos x &&\Longrightarrow\; f''(0) = -\cos 0 = -1.
\end{aligned}
$$

We conclude that:

$$
\cos x \approx 1 + 0 \cdot x - \frac12x^2 = 1 - \frac12x^2.
$$

This is the closest (or "best fit") parabola to the graph of $\cos x$ when $x$ is near 0.
