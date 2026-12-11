# Using the Mean Value Theorem

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: The Mean Value Theorem and Linear Approximation

What's the difference between the mean value theorem and the linear approximation?

The linear approximation to $f(x)$ near $a$ has the formula:

$$
f(x) \approx f(a) + f'(a)(x - a) \qquad (x \text{ near } a).
$$

If we let $\Delta x = x - a$, we get:

$$
f(x) - f(a) \approx f'(a)\Delta x, \qquad \frac{\Delta f}{\Delta x} \approx f'(a).
$$

Similarly the MVT says:

$$
f(b) = f(a) + f'(c)(b - a) \qquad (\text{for some } c,\ a < c < b).
$$

If $b$ is near $a$ then we can write $b - a = \Delta x$ and rewrite the theorem as:

$$\n\frac{\Delta f}{\Delta x} = f'(c) \qquad (\text{for some } c,\ a < c < b).
$$

The mean value theorem tells us that $\dfrac{\Delta f}{\Delta x}$ is **exactly equal to** $f'(c)$ for some $c$ between $a$ and $b$. We don't know precisely where $c$ is; it depends on $f$, $a$, and $b$.

As Professor Jerison says in the video, this is telling us that the average change on the interval is between the maximum and minimum values $f'(x)$ reaches on the interval $[a, b]$ (because the derivative is continuous):

$$
\min_{a \le x \le b} f'(x) \le \frac{f(b) - f(a)}{b - a} = f'(c) \le \max_{a \le x \le b} f'(x).
$$

In other words, the average speed of your trip is somewhere between your minimum speed and your maximum speed.

Linear approximation is based on the assumption that the average speed is approximately equal to the initial (or possibly final) speed. Figure 1 illustrates the approximation $1 + x \approx e^x$.

If the interval $[a, b]$ is short, $f'(x)$ won't vary much between $a$ and $b$; the max and the min should be pretty close. The mean value theorem tells us absolutely that the slope of the secant line from $(a, f(a))$ to $(x, f(x))$ is no less than the minimum value and no more than the maximum value of $f'$ on that interval, which assures us that the linear approximation does give us a reasonable approximation of $f$.

> Figure 1: The mean value theorem vs. linear approximation: the points $(a, f(a))$ and $(x, f(x))$ on the curve $y = f(x)$, and the tangent line $y = f(a) + f'(a)(x - a)$; the difference between the height of the tangent line at $x$ and $f(x)$ is the error.

## Clip 2: The Mean Value Theorem and Inequalities

The mean value theorem tells us that if $f$ and $f'$ are continuous on $[a, b]$ then, for some value $c$ between $a$ and $b$,

$$
\frac{f(b) - f(a)}{b - a} = f'(c).
$$

Since $f'$ is continuous, $f'(c)$ must lie between the minimum and maximum values of $f'(x)$ on $[a, b]$. In other words:

$$
\min_{a \le x \le b} f'(x) \le \frac{f(b) - f(a)}{b - a} = f'(c) \le \max_{a \le x \le b} f'(x).
$$

This is the form that the mean value theorem takes when it is used in problem solving (as opposed to mathematical proofs), and this is the form that you will need to know for the test.

In practice, you may even forget the mean value theorem and remember only the following three (when $a < b$):

- If $f' > 0$ on $(a, b)$, then $f(b) > f(a)$.
- If $f' < 0$ on $(a, b)$, then $f(b) < f(a)$.
- If $f' = 0$ on $(a, b)$, then $f(b) = f(a)$.

These can be used to prove mathematical inequalities. The following examples compare the function $e^x$ to its linear and quadratic approximations and are the first steps toward a deeper understanding of the function.

**Example**: Show that $e^x > 1 + x$ for $x > 0$.

To prove this, we'll instead show that $f(x) = e^x - (1 + x)$ is always positive. We know that $f(0) = e^0 - (1 + 0) = 0$ and $f'(x) = e^x - 1$. When $x$ is positive, $f'(x)$ is positive because $e^x > 1$.

We know that if $f'(x) > 0$ on an interval then $f(x)$ is increasing on that interval, so we can conclude that $f(x) > f(0)$ for $x > 0$. In other words,

$$
e^x - (1 + x) > 0 \iff e^x > 1 + x.
$$

**Example**: Show that $e^x > 1 + x + \dfrac{x^2}{2}$ for $x > 0$.

The value of $1 + x + \dfrac{x^2}{2}$ is slightly greater than that of $1 + x$, but it turns out that it's still less than the value of $e^x$. We let $g(x) = e^x - \left(1 + x + \dfrac{x^2}{2}\right)$ and do the same thing we did before:

$$
g(0) = 1 - 1 = 0, \qquad g'(x) = e^x - (1 + x).
$$

We know $g'(x) > 0$ because we proved $f(x) > 0$ in the above example. Since $g'(x)$ is positive, $g$ is increasing for $x > 0$, so $g(x) > g(0)$ when $x > 0$, so $e^x - \left(1 + x + \dfrac{x^2}{2}\right) > 0$ and $e^x > 1 + x + \dfrac{x^2}{2}$.

We can keep on going: $e^x > 1 + x + \dfrac{x^2}{2} + \dfrac{x^3}{3!}$ for $x > 0$. Eventually, the result is

$$
e^x = 1 + x + \frac{x^2}{2} + \frac{x^3}{3!} + \cdots \quad (\text{an infinite sum}).
$$

We will be discussing this when we get to Taylor series near the end of the course.
