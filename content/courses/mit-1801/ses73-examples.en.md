# Worked Example: Completing the Square

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Use completing the square to evaluate the integral $\displaystyle\int \frac{dx}{\sqrt{2x - x^2}}$.

<details>
<summary>Solution</summary>

We would like to put the expression $2x - x^2$ inside the square root into one of the forms listed in the table of common trigonometric substitutions. The presence of the subtracted $x^2$ suggests that we are aiming for an expression like $\sqrt{b^2 - x^2}$.

You can look up the formula for completing the square, or notice that $2x - x^2$ is part of $-1 + 2x - x^2 = -(x - 1)^2$, or solve for $a$ and $c$ in the following equation:

$$
2x - x^2 = c - (x + a)^2 \;\Longrightarrow\; -x^2 + 2x = c - (x^2 + 2ax + a^2) = -x^2 - 2ax + c - a^2.
$$

Comparing like terms gives

$$
2x = -2ax \;\Longrightarrow\; a = -1, \qquad 0 = c - a^2 \;\Longrightarrow\; c = 1.
$$

In other words, $2x - x^2 = 1 - (x - 1)^2$.

We can now set up the integral, which involves the expression $\sqrt{1 - (x - 1)^2}$. The summary of trigonometric substitutions suggests: if the integral contains $\sqrt{b^2 - u^2}$, substitute $u = b\sin\theta$. So we substitute

$$
x - 1 = \sin\theta, \qquad dx = \cos\theta\,d\theta.
$$

$$
\int \frac{dx}{\sqrt{2x - x^2}} = \int \frac{dx}{\sqrt{1 - (x - 1)^2}} = \int \frac{\cos\theta\,d\theta}{\sqrt{1 - \sin^2\theta}} = \int \frac{\cos\theta\,d\theta}{\cos\theta} = \int d\theta = \theta + c = \arcsin(x - 1) + c.
$$

If you know that $\dfrac{d}{dv}\arcsin v = \dfrac{1}{\sqrt{1 - v^2}}$, this answer is easy to check.

</details>
