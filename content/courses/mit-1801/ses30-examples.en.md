# Worked Example: Can Design

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

There are many factors to consider in food packaging, including marketing, durability, cost and materials. In this problem we minimize the cost of materials for a can.

Find the height and radius that minimize the surface area of a can whose volume is 1 liter $= 1000\ \text{cm}^3$.

<details>
<summary>Solution</summary>

We start by drawing a sketch of the can.

The formula for its volume is (area of base) · (height) $= \pi r^2h$. Its surface consists of three parts — top, bottom and sides. The surface areas of the top and bottom are both $\pi r^2$. The surface area of the sides is found by multiplying the circumference of the bottom by the height of the can; it is $2\pi rh$.

We now have the two equations:

$$
V = 1 \text{ liter} = \pi r^2h, \qquad SA = 2\pi r^2 + 2\pi rh.
$$

We wish to minimize the surface area, which suggests taking a derivative. Since $h$ is dependent on $r$ we cannot take the derivative of $SA$ directly yet. We solve the volume equation for $h$ (measuring lengths in decimeters, so that 1 liter $= 1\ \text{dm}^3$):

$$
1 = \pi r^2h \;\Longrightarrow\; h = \frac{1}{\pi r^2}.
$$

We can now plug this expression in to the surface area equation and take the derivative with respect to $r$:

$$
SA = 2\pi r^2 + 2\pi r\frac{1}{\pi r^2} = 2\pi r^2 + \frac2r, \qquad \frac{d}{dr}SA = 4\pi r - \frac{2}{r^2}.
$$

To find the critical points, we set the derivative equal to zero and solve for $r$:

$$
4\pi r - \frac{2}{r^2} = 0 \;\Longrightarrow\; 4\pi r = \frac{2}{r^2} \;\Longrightarrow\; r^3 = \frac{1}{2\pi} \;\Longrightarrow\; r = \frac{1}{\sqrt[3]{2\pi}}.
$$

We now know that there is a critical point at $r = \dfrac{1}{\sqrt[3]{2\pi}}$, but we do not know if this corresponds to a minimum surface area. We must also consider the "endpoints" of the graph of our function.

As $r$ approaches 0, the can is increasingly tall and thin; the area of the sides of the can approaches infinity. This is not the best solution.

As $r$ increases, the surface area $2\pi r^2 + \dfrac2r$ goes to infinity, so the minimum is not at this endpoint either.

We conclude that the critical point $r = \dfrac{1}{\sqrt[3]{2\pi}}$ probably represents the minimum surface area. To be sure, we calculate $h$ and estimate the size of the can:

$$
h = \frac{1}{\pi r^2} = \frac{1}{\pi\left(\frac{1}{\sqrt[3]{2\pi}}\right)^2} = \sqrt[3]{\frac4\pi}.
$$

(Note that $h = 2r$: the most material-efficient can has height equal to the diameter of its base.)

One liter is 1000 cubic centimeters (a cube 10 centimeters on a side), so the radius $r = \sqrt[3]{\dfrac{1}{2\pi}}$ decimeters is about $\approx 5.4$ centimeters, and the height is about $h \approx 10.8$ centimeters. This is about the same size as the bottom half of a 2 liter bottle, so it seems like a reasonable answer.

</details>
