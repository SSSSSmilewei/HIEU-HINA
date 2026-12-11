# Worked Example: Surface Area of a Wine Glass

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Professor Jerison found the volume of the “wine glass” shape formed by rotating the graph of $y = e^x$ ($0 \le x \le 1$) about the $y$-axis. Set up (but do not evaluate) the integral for the surface area of this shape.

<details>
<summary>Solution</summary>

The main difference between this problem and the example from lecture is that we rotate about the $y$-axis instead of the $x$-axis. Accordingly, what we add up are the areas of circular “ribbon” strips, whose radius is $x$ (not $y$) and whose width is $ds$:

$$
\text{area} = \int_{x_1}^{x_2} 2\pi x\,ds.
$$

Recalling that $\dfrac{ds}{dx} = \sqrt{1 + \left(\dfrac{dy}{dx}\right)^2}$, we get

$$
\text{area} = \int_0^1 2\pi x\sqrt{1 + (e^x)^2}\,dx = \int_0^1 2\pi x\sqrt{1 + e^{2x}}\,dx.
$$

Numerical methods give the value of this integral as close to 7. A cone whose base is at the rim of the glass and whose vertex is at the center of the bottom has lateral surface area about 6, so our answer seems plausible.

</details>
