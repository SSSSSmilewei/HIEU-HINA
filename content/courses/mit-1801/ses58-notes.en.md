# Volume of a Sphere: Revolving about the x-Axis

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Volume of a Sphere

Let's practice the method of disks by finding the volume of a soccer ball. We'll find the volume of the solid of revolution formed by rotating a circle with center at $(a, 0)$ and radius $a$ about the $x$-axis. This will sweep out a ball of radius $a$. Our goal is to find the volume of this ball.

Remember that our integrand will be $dV = \pi y^2\,dx$. In order to use this, we need a formula for $y$ in terms of $x$, so we need the equation of the circle of radius $a$ centered at $(a, 0)$:

$$
(x - a)^2 + y^2 = a^2.
$$

Describe $y$ in terms of $x$:

$$
y^2 = a^2 - (x - a)^2 = a^2 - (x^2 - 2ax + a^2) = 2ax - x^2.
$$

We can stop here (without taking any square roots) because the value we need to plug into our formula is $y^2$. We get:

$$
V = \int \pi(2ax - x^2)\,dx.
$$

Of course, we can't evaluate this integral without knowing the limits of integration. Luckily, those limits are easy to find in this example. We're integrating with respect to $x$. The lowest value of $x$ in our circle is $x = 0$ and the highest is $2a$, so $x$ ranges between 0 and $2a$. Our formula for the volume of a ball becomes:

$$
V = \int_0^{2a} \pi(2ax - x^2)\,dx = \pi\left(ax^2 - \frac{x^3}{3}\right)\Big|_0^{2a} = \pi\left(4a^3 - \frac{8a^3}{3}\right) - 0 = \left(\frac{12}{3} - \frac83\right)\pi a^3 = \frac43\pi a^3.
$$

One nice thing about this formula is that we've found more than just the volume of the ball. If we change the upper limit of integration, we can also find the volume of a piece sliced off the ball:

$$
V(x) = \text{volume of a slice of width } x \text{ cut from the sphere} = \int_0^x \pi(2at - t^2)\,dt = \pi\left(ax^2 - \frac{x^3}{3}\right).
$$

If we plug in $x = a$, we should get half the volume of the sphere:

$$
V(a) = \text{volume of a hemisphere} = \pi\left(a \cdot a^2 - \frac{a^3}{3}\right) = \frac23\pi a^3 = \frac12\left(\frac43\pi a^3\right).
$$

This is a good way to check our work.

The formula $V(x) = \pi\left(ax^2 - \dfrac{x^3}{3}\right)$ turns out to be useful in predicting the behavior of particles in a fluid. When large spherical particles are being pushed around by small ones, will they tend to cluster together or to stick to the sides of the container? Finding the answer to this question involves adding the volumes of two slices off a sphere to find the volume of a lens-shaped region.
