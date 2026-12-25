# Worked Example: Connecting Piecewise Polynomials Smoothly

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

For each part below, make $f(x)$ differentiable by finding all values of $a$ and $b$.

a) $f(x) = \begin{cases} ax^2 + bx + 6, & x \le 0; \\ 2x^5 + 3x^4 + 4x^2 + 5x + 6, & x > 0. \end{cases}$

b) $f(x) = \begin{cases} ax^2 + bx + 6, & x \le 1; \\ 2x^5 + 3x^4 + 4x^2 + 5x + 6, & x > 1. \end{cases}$

<details>
<summary>Solution</summary>

**a)** This problem is similar to one we have seen before. The piecewise function $f(x)$ is made up of two polynomial functions, each continuous and differentiable. The only point where the derivative of $f(x)$ could fail to exist is $x = 0$.

Our task is to find the values of $a$ and $b$ that guarantee that, however the limit is computed, the limit

$$
\lim_{\Delta x \to 0} \frac{f(\Delta x) - f(0)}{\Delta x}
$$

has a definite value.

First make $f(x)$ continuous by choosing suitable $a$ and $b$:

$$
\lim_{x \to 0^-} f(x) = \lim_{x \to 0^-} (ax^2 + bx + 6) = 6, \qquad \lim_{x \to 0^+} f(x) = \lim_{x \to 0^+} (2x^5 + 3x^4 + 4x^2 + 5x + 6) = 6.
$$

For all $a$ and $b$, $f(x)$ is continuous at $x = 0$.

Next, differentiate $f(x)$ where the derivative exists:

$$
f'(x) = \begin{cases} 2ax + b, & x < 0; \\ 10x^4 + 12x^3 + 8x + 5, & x > 0. \end{cases}
$$

Finally, make the two pieces of $f(x)$ have matching slopes at $x = 0$ by choosing $a$ and $b$:

$$
\lim_{x \to 0^-} f'(x) = \lim_{x \to 0^-} (2ax + b) = b, \qquad \lim_{x \to 0^+} f'(x) = \lim_{x \to 0^+} (10x^4 + 12x^3 + 8x + 5) = 5.
$$

Conclusion: when $b = 5$ and $a$ is arbitrary, $f(x)$ is differentiable.

This makes sense: the two pieces of the graph of $f(x)$ always meet at $(0, 6)$, and the single condition $b = 5$ is enough to ensure that their tangent lines have the same slope there.

**b)** This part is done the same way as the previous one. Since the definition of $f(x)$ changes at $x = 1$, the requirement that $f(x)$ be continuous now constrains the values of $a$ and $b$:

$$
\lim_{x \to 1^-} f(x) = \lim_{x \to 1^-} (ax^2 + bx + 6) = a + b + 6, \qquad \lim_{x \to 1^+} f(x) = 2 + 3 + 4 + 5 + 6 = 20.
$$

So $a + b + 6 = 20$, i.e. $a + b = 14$, makes $f(x)$ continuous.

To determine where $f$ is differentiable, first find the slope of the tangent line to the graph of $f(x)$ at every $x \ne 1$:

$$
f'(x) = \begin{cases} 2ax + b, & x < 1; \\ 10x^4 + 12x^3 + 8x + 5, & x > 1. \end{cases}
$$

At this point we could replace $a$ by $14 - b$. For simplicity, we choose not to:

$$
\lim_{x \to 1^-} f'(x) = 2a + b, \qquad \lim_{x \to 1^+} f'(x) = 10 + 12 + 8 + 5 = 35.
$$

For $f(x)$ to be differentiable, it must be continuous, and the left and right limits of the derivative must agree at $x = 1$. In other words:

$$
a + b = 14, \qquad 2a + b = 35.
$$

Subtracting the first equation from the second gives $a = 21$ and $b = -7$. (Substituting $a = 14 - b$ into the second equation and solving for $b$ gives the same result.)

Conclusion: when $a = 21$ and $b = -7$, $f(x)$ is differentiable. You can check this with a graph.

</details>
