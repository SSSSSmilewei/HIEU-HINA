# Worked Example: The Area of a Smiley Face

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

The region between the curves $y = \frac12x^2 - \frac12$ and $y = x^4 - 1$ is shaped like a smiley face. Find the area of this region.

<details>
<summary>Solution</summary>

Begin by sketching the region whose area we want to find. The “lower lip” of the smile is described by $y = x^4 - 1$; the upper lip corresponds to $y = \frac12x^2 - \frac12$. The smiley face extends from $x = -1$ to $x = 1$, and from $y = -1$ to $y = 0$. (The two curves intersect at $(-1, 0)$ and $(1, 0)$.)

The next step is to decide whether to integrate with respect to $x$ or with respect to $y$. Both equations are already written in the form $y = f(x)$, and the vertical slices of the smiley face are much simpler than the horizontal slices (which come in two pieces), so integrating with respect to $x$ seems wisest.

The sketch tells us that the limits of integration are $-1$ and 1; the equation of the upper curve is $y = \frac12x^2 - \frac12$, and the equation of the lower curve is $y = x^4 - 1$. Thus the area is

$$
\begin{aligned}
\int_{-1}^1 \left[\left(\frac12x^2 - \frac12\right) - (x^4 - 1)\right]dx &= \int_{-1}^1 \left(-x^4 + \frac12x^2 + \frac12\right)dx = \left[-\frac15x^5 + \frac16x^3 + \frac12x\right]_{-1}^1 \\
&= \left(-\frac15 + \frac16 + \frac12\right) - \left(\frac15 - \frac16 - \frac12\right) = \frac{14}{30} + \frac{14}{30} = \frac{14}{15} \approx 1.
\end{aligned}
$$

Compare this answer with the area shown in the figure to check our result.

Another solution is to notice that the left half of the smiley face is the same as the right half, and to compute the area of one side and double it. That approach requires computing

$$
2\int_0^1 \left[\left(\frac12x^2 - \frac12\right) - (x^4 - 1)\right]dx,
$$

which gives the same final answer.

</details>
