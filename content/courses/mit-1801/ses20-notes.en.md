# Hyperbolic Functions

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Derivatives of Hyperbolic Sine and Cosine

**Hyperbolic sine** (pronounced "sinsh"):

$$
\sinh x = \frac{e^x - e^{-x}}{2}.
$$

**Hyperbolic cosine** (pronounced "cosh"):

$$
\cosh x = \frac{e^x + e^{-x}}{2}.
$$

$$
\frac{d}{dx}\sinh x = \frac{d}{dx}\left(\frac{e^x - e^{-x}}{2}\right) = \frac{e^x - (-e^{-x})}{2} = \cosh x.
$$

Likewise,

$$
\frac{d}{dx}\cosh x = \sinh x.
$$

(Note that this is different from $\dfrac{d}{dx}\cos x$: there is no minus sign.)

Important identity:

$$
\cosh^2 x - \sinh^2 x = 1.
$$

Proof:

$$
\cosh^2 x - \sinh^2 x = \left(\frac{e^x + e^{-x}}{2}\right)^2 - \left(\frac{e^x - e^{-x}}{2}\right)^2 = \frac14\left(e^{2x} + 2 + e^{-2x}\right) - \frac14\left(e^{2x} - 2 + e^{-2x}\right) = \frac14(2 + 2) = 1.
$$

**Why are these functions called "hyperbolic"?**

Let $u = \cosh x$ and $v = \sinh x$; then

$$
u^2 - v^2 = 1,
$$

This is the equation of a **hyperbola**.

Regular trig functions are "circular" functions. If $u = \cos x$ and $v = \sin x$, then

$$
u^2 + v^2 = 1,
$$

This is the equation of a **circle**.
