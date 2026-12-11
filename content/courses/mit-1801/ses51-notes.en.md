# The Second Fundamental Theorem of Calculus

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Second Fundamental Theorem of Calculus

We're going to start with a continuous function $f$ and define a complicated function $G(x) = \displaystyle\int_a^x f(t)\,dt$. The variable $x$ which is the input to function $G$ is actually one of the limits of integration. The function $f$ is being integrated with respect to a variable $t$, and $t$ ranges between $a$ and $x$. The variable $t$ is a dummy variable, and is the variable of integration. Don't get $t$ and $x$ mixed up, even if your textbook does.

**Theorem**: If $f$ is continuous and $G(x) = \displaystyle\int_a^x f(t)\,dt$, then $G'(x) = f(x)$.

From the point of view of differential equations, $G(x)$ solves the differential equation

$$
y' = f, \qquad y(a) = 0
$$

The second fundamental theorem of calculus tells us that we can always solve this equation (by using Riemann sums if necessary).

## Clip 2: Using the Second Fundamental Theorem of Calculus

This is the quiz question which everybody gets wrong until they practice it.

**Example**: Evaluate $\dfrac{d}{dx}\displaystyle\int_1^x \frac{dt}{t^2}$.

This question challenges your ability to understand what the question means. It looks very complicated, but what it really is is an exercise in **recopying**!

By definition, we have a function of the form $G(x) = \displaystyle\int_a^x f(t)\,dt$ like the one in the second fundamental theorem of calculus. The second fundamental theorem then tells us that $G'(x) = f(x)$.

So if $G(x) = \displaystyle\int_1^x \frac{1}{t^2}\,dt$, then $\dfrac{d}{dx}G(x) = \dfrac{1}{x^2}$.

Despite the fact that this looks like a long, elaborate problem, it is actually quite easy to solve.

**Question**: Why not integrate?

**Answer**: Because you don't have to! Differentiating something after antidifferentiating gets you back where you started (up to an arbitrary constant). Here we antidifferentiate first and then differentiate; again we get back the original thing. Here we don't even have to worry about the arbitrary constant, because the derivative of a constant is zero.

Let's see what happens if we do integrate. It's slower than recopying, but it checks that the theorem really works:

$$
\int_1^x t^{-2}\,dt = -t^{-1}\Big|_1^x = -\frac1x - (-1) = 1 - \frac1x.
$$

(Remember that $t$ is the variable of integration, not $x$.) Now differentiate, getting $\dfrac{d}{dx}\displaystyle\int_1^x \frac{dt}{t^2}$:

$$
\frac{d}{dx}\left(1 - \frac1x\right) = 0 - (-x^{-2}) = \frac{1}{x^2}.
$$
