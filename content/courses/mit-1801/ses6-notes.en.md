# Computation of Derivatives

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Differentiation

Working toward our goal of "differentiating everything", this lecture introduces some useful new formulas.

There are two basic types of derivative formulas:

1. **Specific formulas**: the power rule, for example.
2. **General formulas**: $(u + v)' = u' + v'$, and $(cu)' = cu'$ (where $c$ is a constant).

We need both kinds of formulas to take derivatives of polynomials, for example.

This lecture focuses on the basic trig functions, finding specific formulas for the derivatives of the sine function and the cosine function.

## Clip 2: Derivative of a Sum

One of our examples of a general derivative formula was

$$
(u + v)'(x) = u'(x) + v'(x).
$$

(Remember that by $(u + v)(x)$ we mean $u(x) + v(x)$.)

In other words, the derivative of the sum of two functions is the sum of their derivatives. We'll now prove that this is true for any pair of functions $u$ and $v$, provided that those functions have derivatives. Since we don't know in advance what functions $u$ and $v$ are, we can't use any specific information about the functions or the slopes of their graphs; all we have to work with is the formal definition of the derivative.

When we apply the definition of the derivative to the function $(u + v)(x)$, we get

$$
(u + v)'(x) = \lim_{\Delta x \to 0} \frac{(u + v)(x + \Delta x) - (u + v)(x)}{\Delta x}.
$$

Since $(u + v)(x)$ is just $u(x) + v(x)$,

$$
(u + v)'(x) = \lim_{\Delta x \to 0} \frac{u(x + \Delta x) + v(x + \Delta x) - u(x) - v(x)}{\Delta x}.
$$

Combining like terms, we see that:

$$
(u + v)'(x) = \lim_{\Delta x \to 0} \left[\frac{u(x + \Delta x) - u(x)}{\Delta x} + \frac{v(x + \Delta x) - v(x)}{\Delta x}\right].
$$

Because $u$ and $v$ are differentiable, both difference quotients have limits as $\Delta x \to 0$, so the limit of the sum is the sum of the limits:

$$
(u + v)'(x) = \lim_{\Delta x \to 0} \frac{u(x + \Delta x) - u(x)}{\Delta x} + \lim_{\Delta x \to 0} \frac{v(x + \Delta x) - v(x)}{\Delta x}.
$$

The two limits above are exactly the definitions of the derivatives of $u$ and $v$, so we have proved that $(u + v)'(x) = u'(x) + v'(x)$.

(*Translator's note: the original justifies this step with "because $u$ and $v$ are differentiable (and therefore continuous)"; what is actually used is that the two difference quotients have limits. The translation follows the latter formulation.*)
