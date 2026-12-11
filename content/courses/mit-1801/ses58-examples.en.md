# Worked Example: The Volume of an Oblate Spheroid

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Rotate the region enclosed by the curve $x^2 + 4y^2 = 4$ and $x = 0$ (either half of it) about the $y$-axis; the resulting solid of revolution is an example of an **oblate spheroid**. Find its volume.

<details>
<summary>Solution</summary>

The volume can be computed by the method of shells or by the method of disks. The equation expressing $y$ in terms of $x$ is a little simpler than the equation expressing $x$ in terms of $y$, so we integrate with respect to $y$ and use the disk method.

First, solve for $x$:

$$
x^2 + 4y^2 = 4 \;\Longrightarrow\; x^2 = 4 - 4y^2 \;\Longrightarrow\; x = \pm\sqrt{4 - 4y^2} = \pm2\sqrt{1 - y^2}.
$$

The problem says we may use either half of the region, so choose $x = 2\sqrt{1 - y^2}$.

Next, determine the limits of integration. If you are familiar with ellipses, you know that $(0, 1)$ and $(0, -1)$ are the highest and lowest points of the ellipse. If not, you can at least see that when $|y| > 1$, the expression for $x$ is undefined. The limits of integration are therefore $y = -1$ and $y = 1$.

Our integral adds up the volumes of disks with radius $2\sqrt{1 - y^2}$ and thickness $dy$:

$$
\int_{-1}^1 \pi\left(2\sqrt{1 - y^2}\right)^2\,dy = 4\pi\int_{-1}^1 (1 - y^2)\,dy = 4\pi\left[y - \frac{y^3}{3}\right]_{-1}^1 = 4\pi\left[\left(1 - \frac13\right) - \left(-1 + \frac13\right)\right] = \frac{16\pi}{3}.
$$

This is two-thirds of the volume of the cylinder enclosing this oblate spheroid (radius 2, height 2, volume $8\pi$), so it is probably correct.

</details>
