# Worked Example: Volume by the Washer Method

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

**Problem:** By integrating with respect to the variable $y$, find the volume of the solid formed by rotating the region enclosed by $y = 0$, $x = 4$ and $y = \sqrt x$ about the line $x = 6$.

<details>
<summary>Solution</summary>

This problem was solved by the method of shells in the recitation video. Here we use the **method of washers**.

First sketch the region; see Figure 1.

> Figure 1: The region to be rotated: the region enclosed by the curve $y = \sqrt x$, the $x$-axis, and the line $x = 4$; the axis of rotation is the line $x = 6$ to its right.

This region is to be rotated about the line $x = 6$. The result is a donut-shaped solid; because the region being rotated does not extend all the way to the line $x = 6$, there is a hole through the middle of the solid.

The simplest way to compute the volume of this solid is the method of shells, integrating with respect to $x$; that is what the recitation video does. Alternatively, we can slice the solid horizontally into washer-shaped slices and add up the volumes of the washers.

Each washer has height $dy$, inner radius $r$, and outer radius $R \ge r$. In this example, the inner radius is determined by the distance between the lines $x = 4$ and $x = 6$, so $r = 2$. The outer radius $R$ is the horizontal distance from the graph of $y = \sqrt x$ to the line $x = 6$. This distance is a function of $y$; at the bottom of the donut it is large (6), and at the top it is small (2).

Because we are integrating with respect to the variable $y$, we need to solve $y = \sqrt x$ for $y$ in terms of $x$:

$$
x = y^2.
$$

The outer radius is the (positive) distance from this $x$-value to $x = 6$, so $R = 6 - y^2$.

The volume of each washer is the volume of a disk of radius $R$ minus the volume of the disk of radius $r$ inside it:

$$
\begin{aligned}
dV &= (\text{volume of a disk of radius } R \text{}) - (\text{volume of a disk of radius } r \text{}) = \pi R^2\,dy - \pi r^2\,dy \\
&= \pi(R^2 - r^2)\,dy = \pi\bigl((6 - y^2)^2 - 2^2\bigr)\,dy = \pi(36 - 12y^2 + y^4 - 4)\,dy = \pi(32 - 12y^2 + y^4)\,dy.
\end{aligned}
$$

The volume of the solid is given by a Riemann sum of washer volumes; that is, by an integral. The bottom of the solid is at $y = 0$, and the highest point is where the curve $y = \sqrt x$ meets the line $x = 4$, so the height is $2 = \sqrt4$.

$$
\text{Volume} = \int_{y=0}^{y=2} dV = \int_0^2 \pi(32 - 12y^2 + y^4)\,dy = \pi\left[32y - 4y^3 + \frac{y^5}{5}\right]_0^2 = \pi\left(64 - 32 + \frac{32}{5}\right) - 0 = \frac{192}{5}\pi.
$$

As a check, we note that this is close to $36\pi$, which is roughly the volume swept out by a washer of cross-sectional area 9 rotating at a radius (radius of revolution) of 2.

</details>
