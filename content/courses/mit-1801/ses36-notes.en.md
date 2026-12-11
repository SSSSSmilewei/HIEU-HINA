# Differentials

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Differentials

Today we move on from differentiation to integration. For this we'll need a new notation for quantities called **differentials**.

Given a function $y = f(x)$, the differential of $y$ is

$$
dy = f'(x)\,dx.
$$

Because $y = f(x)$, we sometimes call this the differential of $f$. Both $dy$ and $f'(x)\,dx$ are called differentials. You can think of

$$
\frac{dy}{dx} = f'(x)
$$

as a quotient of differentials. Get used to this idea; it comes up in many contexts, including this class and multivariable calculus.

This arises from the Leibniz interpretation of a derivative as a ratio of "infinitesimal" quantities; differentials are sort of like infinitely small quantities.

Working with differentials is much more effective than using the notation coined by Newton; good notation can help you think much faster. Leibniz's notation was adopted on the Continent and Newton's dominated in Britain; as a result the British fell behind by one or two hundred years in the development of calculus.

## Clip 2: Differentials and Linear Approximation

Linear approximation allows us to estimate the value of $f(x + \Delta x)$ based on the values of $f(x)$ and $f'(x)$. We replace the change in horizontal position $\Delta x$ by the differential $dx$. Similarly, we replace the change in height $\Delta y$ by $dy$. (See Figure 1.)

> Figure 1: We use $dx$ and $dy$ in place of $\Delta x$ and $\Delta y$: from $x$ to $x + dx$, the height gained along the tangent line is $dy$.

**Example**: Find the approximate value of $(64.1)^{1/3}$.

**Method 1 (using differentials)**

We're going to use a linear approximation of the function $y = f(x) = x^{1/3}$. Our base point will be $x_0 = 64$ because it's easy to compute $y_0 = 64^{1/3} = 4$. By definition, $dy = f'(x)\,dx = \frac13x^{-2/3}\,dx$:

$$
dy = \frac13(64)^{-2/3}\,dx = \frac13 \cdot \frac{1}{16}\,dx = \frac{1}{48}\,dx.
$$

We want to approximate $(64.1)^{1/3}$, so $x + dx = 64.1$ and $dx = 0.1 = \frac{1}{10}$. At the value $64.1 = x_0 + dx$, $f(x)$ is exactly equal to $y_0 + \Delta y$ (because this is how we defined $\Delta y$) and is approximately equal to $y_0 + dy$, where $dy$ is linear in $dx$ as derived above.

In essence, the point $(x_0 + dx, y_0 + dy)$ is an infinitesimally small step away from $(x_0, y_0)$ along the tangent line. Of course $\frac{1}{10}$ is not infinitesimally small, which is why this is an approximation rather than an exact value.

$$
(64.1)^{1/3} \approx y_0 + dy \approx 4 + \frac{1}{48}dx \approx 4 + \frac{1}{48} \cdot \frac{1}{10} \approx 4.002.
$$

**Method 2 (review)**

When we compare this to our previous notation we discover that the calculations are the same; only the notation has changed.

The basic formula for linear approximation is:

$$
f(x) \approx f(a) + f'(a)(x - a).
$$

Here $a = 64$ and $f(x) = x^{1/3}$, so $f(a) = f(64) = 4$ and $f'(a) = \frac13a^{-2/3} = \frac{1}{48}$.

Our approximation then becomes:

$$
x^{1/3} \approx 4 + \frac{1}{48}(x - 64), \qquad (64.1)^{1/3} \approx 4 + \frac{1}{48} \cdot \frac{1}{10} \approx 4.002.
$$

We get the same answer as before, by doing a nearly identical calculation.
