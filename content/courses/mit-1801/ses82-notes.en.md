# Polar Coordinates

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Polar Coordinates

Polar coordinates involve the geometry of circles. Just as Professor Jerison loves the number zero, the rest of MIT loves circles.

Polar coordinates are another way of describing points in the plane. Instead of giving $x$ and $y$ coordinates, we'll describe the location of a point by:

- $r$ = distance to origin;
- $\theta$ = angle between the ray from the origin to the point and the horizontal axis.

(This is the geometric idea, but it is not a perfect match for how polar coordinates are actually used.)

> Figure 1: Polar coordinates describe a radius $r$ and an angle $\theta$.

If we wish to relate polar coordinates back to rectangular coordinates (i.e. find the $x$ and $y$ coordinates of a point $(r, \theta)$), we use the following formulas:

$$
x = r\cos\theta, \qquad y = r\sin\theta.
$$

This is the official, unambiguous definition of polar coordinates, from which we get the geometric description above and also the following:

To convert rectangular coordinates to polar coordinates, use:

$$
r = \sqrt{x^2 + y^2}, \qquad \theta = \tan^{-1}\left(\frac yx\right).
$$

This is close to being a good formula, and it's useful.

The ambiguity in these formulas comes from the fact that $r$ could be negative, $-\sqrt{x^2 + y^2}$, and $\theta$ could also be $\tan^{-1}\left(\dfrac{-y}{-x}\right)$. You must refer to your diagram when using these formulas to convert from rectangular to polar coordinates.

**Two Coordinate Systems**

The coordinate system that we're used to is the rectangular coordinate system. The notation $(x, y)$ describes a location in that plane that is $x$ units to the right of the origin and $y$ units above the origin. As shown in Figure 2, the lines $y = k$ are lines of constant height; the lines $x = c$ are made up of all the points that are exactly $c$ units to the right of the origin.

> Figure 2: The lines $y = k$ (horizontal) and $x = c$ (vertical) in a rectangular coordinate system.

In the polar coordinate system, the notation $(r, \theta)$ describes a point $r$ units away from the origin at an angle of $\theta$ (radians). In Figure 3, each ray $\theta = c$ radiating from the origin is made up of points $(r, \theta)$ which all have the same angle $\theta$. The circles $r = k$ about the origin are made up of points which are all the same distance $k$ from the origin.

> Figure 3: Circles $r = k$ and rays $\theta = c$ in a polar coordinate system (the figure shows $r = 1$, $r = 2$, and $\theta = 0$, $\theta = \frac\pi2$, $\theta = -\frac\pi4$).

The polar coordinate system is just a different way of describing the locations of points in the plane.

## Clip 2: Simple Examples in Polar Coordinates

We've just learned about the polar coordinate system, which is very useful in multivariable calculus and in physics. Here are some examples to help you get used to it.

**Example**: $(x, y) = (1, -1)$.

> Figure 1: The point $(1, -1)$ in rectangular coordinates.

How do you describe this point in polar coordinates? There's more than one right answer:

1. $r = \sqrt2$, $\theta = \frac{7\pi}{4}$;
2. $r = \sqrt2$, $\theta = -\frac\pi4$;
3. $r = -\sqrt2$, $\theta = \frac{3\pi}{4}$.

Some of these answers are easier to make sense of than others, but they are all "legal" correct answers. This ambiguity is something you'll have to adapt to when working with polar coordinates.

**Question**: Don't the radii have to be positive, because they represent a distance from the origin?

**Answer**: When we said $r$ was the distance to the origin in polar coordinates, that was a lie. The only unambiguous description of polar coordinates is:

$$
x = r\cos\theta, \qquad y = r\sin\theta.
$$

All the others are flawed in some way, but still useful.

It's useful to think of $r$ as a distance, but it's not always accurate to think this way.

**Example**: $r = a$. In polar coordinates, $r = a$ describes a circle of radius $a$ centered at the origin.

**Example**: $\theta = c$. The equation $\theta = c$ describes a ray in polar coordinates.

**Warning**: This implicitly assumes that $0 \le r < \infty$. If we instead assume $-\infty < r < \infty$, we'd get a line, not a ray.

**Typical Conventions in Polar Coordinates**

- $0 \le r < \infty$;
- $-\pi < \theta \le \pi$ or $0 \le \theta < 2\pi$.

These are typical, but not universal; different assumptions and ranges are used in different contexts.

## Clip 3: Translating y = 1 into Polar Coordinates

We'll take a simple description from rectangular coordinates, $y = 1$, and translate it into polar coordinates. To do this, we plug in the (definitive) formula $y = r\sin\theta$:

$$
y = r\sin\theta \;\Longrightarrow\; 1 = r\sin\theta \;\Longrightarrow\; r = \frac{1}{\sin\theta}.
$$

In rectangular coordinates, the line has equation $y = 1$. In polar coordinates, its equation is $r = \dfrac{1}{\sin\theta}$.

> Figure 1: $r = \dfrac{1}{\sin\theta}$, which is the horizontal line $y = 1$.

As indicated in Figure 1, for different values of $\theta$, points on the horizontal line are different distances $r$ from the origin. That distance $r$ is $\dfrac{1}{\sin\theta}$.

We need one more piece of information to complete this problem: what is the range of $\theta$? When $\theta = 0$, the denominator of the expression describing $r$ is 0; this corresponds to one end of the line. As $\theta$ increases from 0 to $\pi$, $r$ decreases to 1 at $\theta = \frac\pi2$ and then increases to infinity again.

Our final answer is:

$$
r = \frac{1}{\sin\theta}, \qquad 0 < \theta < \pi.
$$

**Question**: Is it typical to express $r$ as a function of $\theta$? Does it matter?

**Answer**: In this course, our answers will almost always describe $r$ as a function of $\theta$, but it's not required. We do it this way because, compared to

$$
\theta = \sin^{-1}\left(\frac1r\right),
$$

we prefer:

$$
r = \frac{1}{\sin\theta}.
$$

## Clip 4: Equation of an Off-Center Circle

This is a standard example that comes up a lot. Circles are easy to describe, unless the origin is on the rim of the circle. We'll calculate the equation in polar coordinates of a circle with center $(a, 0)$ and radius $a$. You should expect to repeat this calculation a few times in this class and then memorize it for multivariable calculus, where you'll need it often.

(*Translator's note: The original text gives the radius as "$(2a, 0)$" here; it should be $a$. This has been corrected in the translation.*)

> Figure 1: The circle through the origin $(0, 0)$ with center $(a, 0)$.

In rectangular coordinates, the equation of this circle is:

$$
(x - a)^2 + y^2 = a^2.
$$

We could plug in $x = r\cos\theta$ and $y = r\sin\theta$ to convert to polar coordinates, but there's a faster way. We start by expanding and simplifying:

$$
\begin{aligned}
(x - a)^2 + y^2 &= a^2 \\
x^2 - 2ax + a^2 + y^2 &= a^2 \\
x^2 - 2ax + y^2 &= 0 \\
(x^2 + y^2) - 2ax &= 0 \\
r^2 - 2ar\cos\theta &= 0 \\
r^2 &= 2ar\cos\theta \\
\Longrightarrow\quad r &= 2a\cos\theta \quad (\text{ or } r = 0).
\end{aligned}
$$

We used the facts that $x^2 + y^2 = r^2$ and $x = r\cos\theta$ to conclude that there are two values of $r$ that satisfy this equation: $r = 2a\cos\theta$ and $r = 0$. These are the equations describing $r$ in terms of $\theta$ that describe this circle in polar coordinates.

In order to use the equation $r = 2a\cos\theta$, we need to figure out the appropriate range of values for $\theta$. By looking at the graph, we see that $-\frac\pi2 < \theta < \frac\pi2$. Our final equation is:

$$
r = 0 \quad \text{or} \quad r = 2a\cos\theta, \quad -\frac\pi2 < \theta < \frac\pi2.
$$

> Figure 2: The off-center circle in polar coordinates: a ray from the origin making the angle $\theta$ with the $x$-axis meets the circle at a distance $r$ from the origin.

To check our work, let's find some points on this curve:

- At $\theta = 0$, $r = 2a$, so $x = 2a$ and $y = 0$.
- At $\theta = \frac\pi4$, $r = 2a\cos\frac\pi4 = a\sqrt2$. Hence $x = a$ and $y = a$.
