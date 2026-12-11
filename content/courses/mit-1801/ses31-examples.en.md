# Worked Example: Solving an Optimization Problem using Implicit Differentiation

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Suppose you wish to build a grain silo with volume $V$ made up of a steel cylinder and a hemispherical roof. The steel sheets covering the surface of the silo are quite expensive, so you wish to minimize the surface area of your silo. What height and radius should the silo have for a given volume $V$?

Although it is possible to solve this problem by the same method used in the can design question, it turns out to be much simpler to use implicit differentiation to find $\dfrac{d}{dr}SA$.

Answer this question for:

a) a silo with a circular floor (to keep out gophers);

b) a silo with no built-in flooring (for use in regions with no gophers).

<details>
<summary>Solution</summary>

Our first task is to draw a sketch of the silo; this will help us in finding formulas for the total surface area and volume. The silo will have some radius $r$, and its cylindrical wall will have some height $h$.

**a) A silo including a circular floor**

The surface area of the silo's cylindrical wall is the circumference of the base times the height, or $2\pi rh$; the surface area of the roof will be $\frac12(4\pi r^2)$, and the floor will have surface area $\pi r^2$. Hence, the surface area of a silo with a floor is given by:

$$
SA = 2\pi rh + 2\pi r^2 + \pi r^2 = 2\pi rh + 3\pi r^2.
$$

The volume of the cylinder will be $\pi r^2h$ and the volume of the hemispherical "attic" will be $\frac12\left(\frac43\pi r^3\right)$. The total volume of the silo will be:

$$
V = \pi r^2h + \frac23\pi r^3.
$$

We could use this equation to determine that $h = \dfrac{V}{\pi r^2} - \dfrac{2r}{3}$ and then substitute this in to the expression for surface area, but the resulting equation $\dfrac{d}{dr}SA = 0$ is unpleasant. Instead we apply implicit differentiation to the formula for surface area:

$$
\frac{d}{dr}SA = 2\pi h + 2\pi r\frac{dh}{dr} + 6\pi r.
$$

We next use implicit differentiation on the formula for volume ($V$ is constant):

$$
0 = \frac{dh}{dr}\pi r^2 + 2\pi rh + 2\pi r^2 \;\Longrightarrow\; \frac{dh}{dr} = -\frac{2(h + r)}{r}.
$$

Plugging this in to the formula for $\dfrac{d}{dr}SA$:

$$
\frac{d}{dr}SA = 2\pi h + 2\pi r\left(-\frac{2(h + r)}{r}\right) + 6\pi r = 2\pi h - 4\pi(h + r) + 6\pi r = -2\pi h + 2\pi r.
$$

We see that $\dfrac{d}{dr}SA = 0$ exactly when $h = r$; substituting back into the volume formula, $V = \frac53\pi r^3$, so $h = r = \sqrt[3]{\dfrac{3V}{5\pi}}$.

Is this a minimum? There are no other critical points, and the extreme outcomes are a tall, thin silo with an extremely large surface area, or a short, wide silo (as the height approaches 0 and the radius approaches $\sqrt[3]{\dfrac{3V}{2\pi}}$).

After using the volume formula to find expressions for $r$ in terms of $V$, we see that in the case $h = 0$,

$$
SA = 3\pi r^2 = 3\pi\left(\sqrt[3]{\frac{3V}{2\pi}}\right)^2 = \sqrt[3]{\frac{243V^2\pi}{4}}.
$$

while when $h = r = \sqrt[3]{\dfrac{3V}{5\pi}}$,

$$
SA = 5\pi r^2 = 5\pi\left(\sqrt[3]{\frac{3V}{5\pi}}\right)^2 = \sqrt[3]{45V^2\pi}.
$$

Since $45 < \frac{243}{4} = 60.75$, the solution in which $r = h$ has the least surface area.

Note that the silhouette of this silo is a rectangle with a semi-circle on top, which is closer to the shape of a water or oil tank than that of a silo. The tall, thin silos actually used to store grain take up less land area, leaving more room for farmland or other silos.

**b) A silo with an open floor**

The formula for the volume of this silo is identical to the formula for the volume of one with floor included:

$$
V = \pi r^2h + \frac23\pi r^3.
$$

The surface area of the silo is given by adding the surface area of the wall, which is $2\pi rh$, to the surface area of the roof, which is $2\pi r^2$:

$$
SA = 2\pi rh + 2\pi r^2.
$$

For practice, we'll again use implicit differentiation to find $\dfrac{d}{dr}SA$:

$$
\frac{d}{dr}SA = 2\pi h + 2\pi r\frac{dh}{dr} + 4\pi r.
$$

Using implicit differentiation to compute $\dfrac{dh}{dr}$ is exactly the same as in (a): $\dfrac{dh}{dr} = -\dfrac{2(h + r)}{r}$. Plugging this in, we get:

$$
\frac{d}{dr}SA = 2\pi h - 4\pi(h + r) + 4\pi r = -2\pi h.
$$

In this case, the extreme solution $h = 0$ is actually the solution with the least surface area (as long as $h > 0$, increasing $r$ and decreasing $h$ always decreases the surface area). We conclude: if the silo is built without a floor, the silo with the least surface area enclosing a given volume $V$ is a hemisphere!

</details>
