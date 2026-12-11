# Polar Coordinates, Continued: Area

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Polar Coordinates and Area

How would we calculate an area using polar coordinates? Our basic increment of area will be shaped like a slice of pie. The slice of pie shown in Figure 1

> Figure 1: A slice of pie with radius $r$ and angle $d\theta$; its outer edge is a piece of a circular arc of length $r\,d\theta$.

has a piece of a circular arc along its boundary with arc length $r\,d\theta$. We'll say that $dA$ equals the area of the slice.

How do we express $dA$ in terms of $r$ and $\theta$? The total area of the pie this was sliced from is $\pi r^2$. To find the area $dA$ we note that the proportion of the total area covered equals the proportion of arc length covered. So:

$$
\frac{dA}{\pi r^2} = \frac{r\,d\theta}{2\pi r} \;\Longrightarrow\; dA = \frac{r\,d\theta}{2\pi r} \cdot \pi r^2 \;\Longrightarrow\; dA = \frac12r^2\,d\theta.
$$

This is the basic formula for an increment of area in polar coordinates.

We want to use polar coordinates to compute areas of shapes other than circles. In this case $r$ will be a function of $\theta$. The distance between the curve and the origin changes depending on what angle our ray is at. Our center point of reference is the origin; we think of rays emerging from the origin at some angle $\theta$; $r(\theta)$ is, roughly, the distance we must travel along that ray to get to the curve.

To find the area of a shape like this, we break it up into circular sectors with angle $\Delta\theta$. Since the curve is not a circle the circular sectors won't perfectly cover the region, so we just approximate the area of a wedge between the curve and the origin by:

$$
\Delta A \approx \frac12r^2\Delta\theta.
$$

> Figure 2: A slice from an oddly shaped pie, with outer edge the curve $r = f(\theta)$.

If we take the limit as $\Delta\theta$ approaches zero our sum of sector areas will approach the exact area and we get:

$$
dA = \frac12r^2\,d\theta.
$$

This is very similar to letting $\Delta x$ go to zero in a Riemann sum of rectangle areas.

In the limit, we have:

$$
A = \int_{\theta_1}^{\theta_2} \frac12r^2\,d\theta.
$$

Remember that we're assuming $r$ is a function of $\theta$.

## Clip 2: Area of an Off-Center Circle

Let's find the area in polar coordinates of the region enclosed by the curve $r = 2a\cos\theta$. We've previously shown that this curve describes a circle with radius $a$ centered at $(a, 0)$. In rectangular coordinates its equation is $(x - a)^2 + y^2 = a^2$.

> Figure 1: Off-center circle $r = 2a\cos\theta$.

We're going to integrate an infinitesimal amount of area $dA$. The integral will go from $\theta_1 = -\frac\pi2$ to $\theta_2 = \frac\pi2$. We could find these limits by looking at Figure 1; to draw the circle we might start by moving "down" at angle $-\frac\pi2$. As we move along the bottom of the circle toward $(2a, 0)$ the angle increases to 0, and as we trace out the top of the circle we're moving from angle 0 to angle $\frac\pi2$ ("up").

We might also find the limits of integration by looking at the formula and realizing that the cosine function is positive for $-\frac\pi2 < \theta < \frac\pi2$. When $\theta = \pm\frac\pi2$, $r = 2a\cos\theta$ is 0, so the two ends of the curve meet at the origin.

Our infinitesimal unit of area is $dA = \frac12r^2\,d\theta$, so:

$$
\begin{aligned}
A &= \int_{-\pi/2}^{\pi/2} \frac12r^2\,d\theta = \int_{-\pi/2}^{\pi/2} \frac12(2a\cos\theta)^2\,d\theta = \int_{-\pi/2}^{\pi/2} 2a^2\cos^2\theta\,d\theta \\
&= 2a^2\int_{-\pi/2}^{\pi/2} \cos^2\theta\,d\theta \qquad (\text{half-angle formula}) \\
&= 2a^2\int_{-\pi/2}^{\pi/2} \frac{1 + \cos 2\theta}{2}\,d\theta = a^2\left[\theta + \frac12\sin 2\theta\right]_{-\pi/2}^{\pi/2} \\
&= a^2\left(\frac\pi2 - \left(-\frac\pi2\right)\right) = \pi a^2.
\end{aligned}
$$

We know that the area of a circle of radius $a$ is $\pi a^2$; our answer is correct.
