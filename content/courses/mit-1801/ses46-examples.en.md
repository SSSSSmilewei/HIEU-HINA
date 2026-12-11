# Worked Example: Riemann Sum Practice

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Use a Riemann sum with $n = 6$ subdivisions to estimate the value of $\displaystyle\int_0^2 (3x + 2)\,dx$.

<details>
<summary>Solution</summary>

This solution was calculated using the **left Riemann sum**, in which $c_i = x_{i-1}$ is the left endpoint of each of the subintervals of $[a, b]$. To denote the heights of the rectangles we let $y_i = f(x_i)$, and so obtain the following expression for the left Riemann sum:

$$
f(c_1)\Delta x + f(c_2)\Delta x + \cdots + f(c_n)\Delta x = (y_0 + y_1 + \cdots + y_{n-1})\Delta x.
$$

In our example, $n = 6$, $a = 0$, $b = 2$, $\Delta x = \dfrac{b - a}{n} = \dfrac13$, and the values $y_i$ correspond to the height of the graph of $y = 3x + 2$ at the left edge of each interval, as illustrated in Figure 1.

> Figure 1: the rectangles used to compute the Riemann sum: the line $y = 3x + 2$ rises from $(0, 2)$ to $(2, 8)$, with six rectangles of width $\frac13$ underneath, their upper left corners on the line.

We could compute $x_i = a + i\Delta x = \dfrac i3$, and so $y_i = 3x_i + 2 = i + 2$; or we could simply mark off the left endpoints $0, \frac13, \frac23, 1, \frac43, \frac53$ and then read the heights of the rectangles from the graph. In either case, our formula for the left Riemann sum tells us that the area under the graph of $3x + 2$ between $a = 0$ and $b = 2$ is approximately:

$$
(y_0 + y_1 + \cdots + y_5)\Delta x = (2 + 3 + 4 + 5 + 6 + 7) \cdot \frac13 = 9.
$$

Because $\displaystyle\int_0^2 (3x + 2)\,dx$ is the area of a trapezoid with width 2 and sides of height 2 and 8, we can easily check our work:

$$
\int_0^2 (3x + 2)\,dx = 2 \cdot \frac{2 + 8}{2} = 10.
$$

From the figure we see that the left Riemann sum slightly underestimates the area, so our answer of 9 is probably correct.

</details>
