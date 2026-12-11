# Surface Area

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Surface Area

We're going to move to three dimensions now to talk about surface area; we'll be doing a lot with surface area in multivariable calculus. If this starts to look too complicated, keep in mind that all we're doing is integrating infinitesimal pieces of simple, linear functions.

The only surface areas we'll compute in this class are surfaces of rotation. We'll start by rotating the parabola from our last example about the $x$-axis to get the trumpet shape shown in Figure 2. (Remember that we're only interested in the surface—the metal part of the trumpet—and not the interior.)

> Figure 1: The parabola $y = x^2$ ($0 \le x \le a$).
>
> Figure 2: The trumpet-shaped surface formed by rotating the parabola $y = x^2$ about the $x$-axis.

We figure out the formula for the surface area of a surface of rotation in much the same way we figured out the formula for volumes of revolution. Think of a small segment of arc with length $ds$. If that segment is parallel to the $x$-axis, when you rotate it around the axis it sweeps out a shell shape. If the segment is tilted at an angle, then the surface swept out will have more area than a shell, proportional to the amount of tilt. The surface area swept out is proportional to the length $ds$ of the segment.

In our example, the total surface area swept out by a small segment of arc will be:

$$
dA = \underbrace{(2\pi y)}_{\text{circumference}}(ds).
$$

You may also see $S$ used for surface area (and $s$ used for arc length):

$$
dS = (2\pi y)(ds).
$$

The surface area of our trumpet shape will then be:

$$
\text{surface area} = \int_0^a \underbrace{2\pi x^2}_{2\pi y}\,\underbrace{\sqrt{1 + 4x^2}\,dx}_{\text{previous } ds} = \cdots \qquad \left(\text{substitute } x = \tfrac12\tan u\right).
$$

The calculation for this integral is long; if we wanted to, we could use a computer program to get an answer. Our goal is to be able to see that we could get an exact solution to this integral if we had to; i.e. that we could rewrite it as a product of trigonometric functions.

## Clip 2: Surface Area of a Sphere

In this example we will complete the calculation of the area of a surface of rotation. If we're going to go to the effort to complete the integral, the answer should be a nice one; one we can remember. It turns out that calculating the surface area of a sphere gives us just such an answer.

We'll think of our sphere as a surface of revolution formed by revolving a half circle of radius $a$ about the $x$-axis. We'll be integrating with respect to $x$, and we'll let the bounds on our integral be $x_1$ and $x_2$, with $-a \le x_1 \le x_2 \le a$, as sketched in Figure 1.

> Figure 1: Part of the surface of a sphere: the zone between the two planes $x = x_1$ and $x = x_2$ perpendicular to the $x$-axis.

Remember that in an earlier example we computed the length of an infinitesimal segment of a circular arc of radius 1:

$$
ds = \frac{1}{\sqrt{1 - x^2}}\,dx.
$$

In this example we let the radius equal $a$ so that we can see how the surface area depends on the radius. Hence

$$
y = \sqrt{a^2 - x^2}, \qquad y' = \frac{-x}{\sqrt{a^2 - x^2}},
$$

$$
ds = \sqrt{1 + \frac{x^2}{a^2 - x^2}}\,dx = \sqrt{\frac{a^2 - x^2 + x^2}{a^2 - x^2}}\,dx = \sqrt{\frac{a^2}{a^2 - x^2}}\,dx.
$$

The formula for the surface area indicated in Figure 1 is:

$$
\text{area} = \int_{x_1}^{x_2} 2\pi y\,ds = \int_{x_1}^{x_2} 2\pi\underbrace{\sqrt{a^2 - x^2}}_{y}\,\underbrace{\sqrt{\frac{a^2}{a^2 - x^2}}\,dx}_{ds} = \int_{x_1}^{x_2} 2\pi\sqrt{a^2 - x^2}\frac{a}{\sqrt{a^2 - x^2}}\,dx = \int_{x_1}^{x_2} 2\pi a\,dx = 2\pi a(x_2 - x_1).
$$

**Special cases**

When possible, we should test our results by plugging in values to see if our answer is reasonable. Here, if we set $x_1 = 0$ and $x_2 = a$, we should get the surface area of a hemisphere of radius $a$:

> Figure 2: The right hemisphere.

$$
2\pi a(x_2 - x_1) = 2\pi a(a - 0) = 2\pi a^2.
$$

We get the surface area of the whole sphere by letting $x_1 = -a$ and $x_2 = a$:

$$
2\pi a(x_2 - x_1) = 2\pi a(a - (-a)) = 4\pi a^2.
$$

**Question:** Would it be possible to rotate around the $y$-axis?

**Answer:** Yes. If we rotate around the $y$-axis and integrate with respect to $x$ (calculating the surface area of a vertical slice, as we did here) we'd be adding up little strips of area. If we integrate with respect to $y$ and find the surface area between two vertical positions $y_1$ and $y_2$, we'd get exactly the same calculation.

**Question:** Can you compute surface area using shells?

**Answer:** The short answer is "not quite". We use the word shell to describe something which has a thickness $dx$. Shells have volume; integrals which involve shells compute volumes, not surface areas.

To compute surface area you need to sum up the areas of small regions of your surface, but those small regions can have any shape whose area you can measure.
