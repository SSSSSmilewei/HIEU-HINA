# Worked Example: Weighted Averages

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

The **centroid** (or center of mass) of a plane region is the point at which the region would balance perfectly, like a plate balanced on the tip of a stick. The coordinates of the centroid are given by weighted averages.

The horizontal coordinate of the centroid is $\bar x = \dfrac{\int x\,dA}{\int dA}$, where $dA$ is an infinitesimal element of area; the weight function in this average is simply $x$.

Similarly, the vertical coordinate of the centroid is $\bar y = \dfrac{\int y\,dA}{\int dA}$.

Find the centroid of the parabolic region enclosed by $x = -1$, $x = 3$, $y = (x - 1)^2$ and $y = 4$ — namely, the point $(\bar x, \bar y)$.

<details>
<summary>Solution</summary>

> Figure: The region between the parabola $y = (x - 1)^2$ and the line $y = 4$, from $x = -1$ to $x = 3$.

By the symmetry of the region, we might guess that $\bar x = 1$. For practice, we compute it anyway. Because we integrate with respect to $x$, the area element $dA$ is a vertical rectangle with its base on $y = (x - 1)^2$, its top on $y = 4$, and width $dx$:

$$
\bar x = \frac{\int_{-1}^3 x\bigl(4 - (x - 1)^2\bigr)\,dx}{\int_{-1}^3 \bigl(4 - (x - 1)^2\bigr)\,dx}.
$$

$$
\int_{-1}^3 x\bigl(4 - (x - 1)^2\bigr)\,dx = \int_{-1}^3 (3x - x^3 + 2x^2)\,dx = \left[\frac32x^2 - \frac14x^4 + \frac23x^3\right]_{-1}^3 = \left(\frac32 \cdot 9 - \frac14 \cdot 81 + \frac23 \cdot 27\right) - \left(\frac32 - \frac14 - \frac23\right) = 10\frac23,
$$

$$
\int_{-1}^3 \bigl(4 - (x - 1)^2\bigr)\,dx = \int_{-1}^3 (3 - x^2 + 2x)\,dx = \left[3x - \frac13x^3 + x^2\right]_{-1}^3 = \left(9 - 9 + 9\right) - \left(-3 + \frac13 + 1\right) = 10\frac23.
$$

We conclude that $\bar x = \dfrac{10\frac23}{10\frac23} = 1$.

To find $\bar y$ we integrate with respect to $y$. The width of the area element $dA$ equals the width of the region, and its height is $dy$. The equation of the left side of the region is $x = 1 - \sqrt y$, and the equation of the right side is $x = 1 + \sqrt y$, so the width is $(1 + \sqrt y) - (1 - \sqrt y) = 2\sqrt y$:

$$
\bar y = \frac{\int_0^4 y(2\sqrt y)\,dy}{\int_0^4 2\sqrt y\,dy}.
$$

$$
\int_0^4 y(2\sqrt y)\,dy = 2\int_0^4 y^{3/2}\,dy = 2 \cdot \frac25y^{5/2}\Big|_0^4 = \frac45(2^5 - 0) = \frac{128}{5},
$$

$$
\int_0^4 2\sqrt y\,dy = 2\int_0^4 y^{1/2}\,dy = 2 \cdot \frac23y^{3/2}\Big|_0^4 = \frac43(2^3 - 0) = \frac{32}{3}.
$$

So $\bar y = \dfrac{128/5}{32/3} = \dfrac{12}{5} = 2.4$.

The center of mass of the parabolic region is at $(1, 2.4)$; considering that the part of the region near the top ($y = 4$) is wider and “heavier” than the part near the bottom ($y = 0$), this seems reasonable.

</details>
