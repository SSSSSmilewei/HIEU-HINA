# New Functions from Old

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Antiderivative of 1/x

We return to our theme of using $f = F'$ to understand $F$.

We recently found the antiderivative of $t^{-2}$. For the most part, it's easy to antidifferentiate $x^n$, except for the tricky case of $\dfrac1x$.

**Example**: Solve the differential equation $L'(x) = \dfrac1x$, $L(1) = 0$.

The second fundamental theorem of calculus tells us that the solution is

$$
L(x) = \int_1^x \frac{dt}{t} = \ln x.
$$

We also know that this antiderivative has to be a logarithm, but it turns out that viewing the function this way makes many computations much easier.

One interesting thing about this solution is that we started with a ratio of polynomials ($\frac1x$) and ended up with a transcendental function. The natural logarithm cannot be written out using the algebraic operations we usually use.

## Clip 2: Area Under the Bell Curve

Besides unfamiliar-but-familiar functions like $\ln x$, we can use definite integrals and Riemann sums to get genuinely **new** functions.

**Example**: The solution of $y' = e^{-x^2}$, $y(0) = 0$ is

$$
F(x) = \int_0^x e^{-t^2}\,dt.
$$

The graph of $e^{-x^2}$ is called the **bell curve**, and $F(x)$ describes the area under the curve. This function is extremely useful in computing probabilities.

> Figure 1: The graph of $e^{-x^2}$: a bell-shaped curve taking its maximum value 1 at $x = 0$ and falling off symmetrically on both sides.

What's exciting about $F(x)$ is that although we have a geometric definition for it and can compute it using Riemann sums, we cannot describe it using any of the functions we have seen before (including logarithms and trig functions). It is a genuinely new function. The problem of describing $F$ is analogous to the problem of computing the value of $\pi$—the area of a circle of radius 1. The number $\pi$ is transcendental; it is not the root (zero) of any polynomial equation with rational coefficients.

Using definite integrals, we can define a large class of new functions, many of which are important tools in science and engineering.

($F(x)$ multiplied by the constant $\frac{2}{\sqrt\pi}$ is the **error function** $\operatorname{erf}(x)$, commonly used in probability and statistics.)
