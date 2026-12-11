# Worked Example: Revolution About the x-Axis

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Find the volume of the solid obtained by rotating the region bounded by the following curves about the $x$-axis.

a) $y = 3x - x^2$, $y = 0$

b) $y = \sqrt{ax}$, $y = 0$, $x = a$

<details>
<summary>Solution</summary>

**a)** Begin by sketching the region: it is a parabolic “arch” between $x = 0$ and $x = 3$ with its vertex at $(1.5, 2.25)$.

The volume of the solid can be computed by the method of shells or by the method of disks. Since we are given an equation expressing $x$ in terms of $y$, namely $y = 3x - x^2$, the disk method seems easiest. The radius of each disk is the height of the curve, $3x - x^2$, so the volume of one disk is $\pi(3x - x^2)^2\,dx$. The limits of integration are the $x$-intercepts (intersection points) $x = 0$ and $x = 3$.

The volume of the solid of revolution is

$$
\begin{aligned}
\int_0^3 \pi(3x - x^2)^2\,dx &= \pi\int_0^3 (9x^2 - 6x^3 + x^4)\,dx = \pi\left[3x^3 - \frac32x^4 + \frac15x^5\right]_0^3 \\
&= \pi\left(3 \cdot 3^3 - \frac32 \cdot 3^4 + \frac15 \cdot 3^5\right) - 0 = 3^4\pi\left(1 - \frac32 + \frac35\right) = \frac{3^4\pi}{10} \approx 8\pi.
\end{aligned}
$$

This seems like a reasonable answer; $8\pi$ is the volume of a cylinder of radius 2 and height 2.

**b)** We must sketch this region by hand, or choose a value for $a$ if using an electronic graphing tool. Either way, you will find that the region is half of a parabolic “arch” opening to the right with its vertex at $(0, 0)$. The right edge of the region is the line segment joining $(a, 0)$ and $(a, a)$.

Again, the volume of the solid of revolution can be computed by the method of washers or by the method of shells. Using washers is perhaps slightly easier, but for variety this solution uses shells, integrating with respect to $y$.

Each shell extends from the curve $y = \sqrt{ax}$ (equivalently, $x = \frac{y^2}{a}$) to the line $x = a$. The volume of each shell is $2\pi y\left(a - \dfrac{y^2}{a}\right)dy$. The region extends from $y = 0$ to $y = a$, so the volume of the solid of revolution is

$$
\int_0^a 2\pi y\left(a - \frac{y^2}{a}\right)dy = 2\pi\int_0^a \left(ay - \frac{y^3}{a}\right)dy = 2\pi\left[\frac{ay^2}{2} - \frac{y^4}{4a}\right]_0^a = 2\pi\left(\frac{a^3}{2} - \frac{a^3}{4}\right) = \frac{\pi a^3}{2}.
$$

If you remember that the volume of a cone with radius $a$ and height $a$ is $\frac{\pi a^3}{3}$, you can feel fairly confident that our answer is correct. If you don't know the formula for the volume of a cone, you can compare the answer with the volume of a suitable cylinder.

(As a check, the disk method gives $\displaystyle\int_0^a \pi(\sqrt{ax})^2\,dx = \pi a\frac{a^2}{2} = \frac{\pi a^3}{2}$, the same result. The method of shells is covered in Session 59.)

</details>
