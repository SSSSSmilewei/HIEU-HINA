# Worked Example: Cube Root of x

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Show that for any non-zero starting point $x_0$, Newton's method will never find the exact value $x$ for which $x^3 = 0$.

<details>
<summary>Solution</summary>

Given a value $x_0$ close to some $x$ where $f(x) = 0$, Newton's method usually produces a series of values $x_0, x_1, x_2, \ldots$ whose values approach $x$. However, there is no guarantee that any of those values $x_i$ actually equal $x$.

Newton's method generates a sequence according to the formula:

$$
x_{k+1} = x_k - \frac{f(x_k)}{f'(x_k)}
$$

In our example, $f(x) = x^3$ and $f'(x) = 3x^2$, so:

$$
x_{k+1} = x_k - \frac{x_k^3}{3x_k^2} = x_k - \frac{x_k}{3} = \frac23x_k.
$$

Starting with $x_0$, Newton's method generates the sequence:

$$
x_1 = \frac23x_0, \quad x_2 = \frac23x_1 = \frac{2^2}{3^2}x_0, \quad x_3 = \frac{2^3}{3^3}x_0, \quad \ldots, \quad x_n = \frac{2^n}{3^n}x_0.
$$

If $x_0 \ne 0$, the values of the $x_i$ get closer and closer to the desired value 0 but never exactly equal zero.

(Note that convergence here is slower than usual: the error is only multiplied by $\frac23$ at each step, rather than squared. The reason is that at the root $x = 0$ we have $f'(0) = 0$, which violates the condition that $|f'|$ not be too small.)

</details>
