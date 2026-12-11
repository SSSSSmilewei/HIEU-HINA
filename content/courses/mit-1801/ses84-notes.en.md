# Polar Coordinates and Graphing

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Graph of r = 2a cos(θ)

Let's get some more practice in graphing and polar coordinates. We just found the area enclosed by the curve $r = 2a\cos\theta$ ($-\frac\pi2 \le \theta \le \frac\pi2$). What happens when $\theta$ doesn't lie in this range?

> Figure 1: The off-center circle $r = 2a\cos\theta$.

When $\frac\pi2 < \theta < \pi$, $r$ is negative. For example, when $\theta = \frac{3\pi}{4}$, $\cos\theta = -\frac{\sqrt2}{2}$, and $r = -a\sqrt2$. If we move a distance of negative $a\sqrt2$ in the direction of angle $\frac{3\pi}{4}$, we arrive at the point $\left(-a\sqrt2, \frac{3\pi}{4}\right)$, which is $(a, -a)$ in rectangular coordinates.

In fact, because we know that the points on the curve must have the property

$$
(x - a)^2 + y^2 = a^2,
$$

in rectangular coordinates, we know that as $\theta$ increases, the point $(2a\cos\theta, \theta)$ must remain on that same curve. As $\theta$ ranges from 0 to $2\pi$ (or from $-\frac\pi2$ to $\frac{3\pi}{2}$), the point $(2a\cos\theta, \theta)$ travels around the circle twice.

A common mistake is to choose the wrong limits of integration and count the same area twice, or cancel a positive area with an overlapping negative one.

**Question:** Can you find the area using the limits of integration 0 and $\pi$?

**Answer:** Yes. The integral $\displaystyle\int_0^\pi \frac12(2a\cos\theta)^2\,d\theta$ gives a correct answer.

However, $r = 2a\cos\theta$, $0 \le \theta \le \pi$ is an awkward way to describe a circle. As $\theta$ ranges from 0 to $\frac\pi2$, $r$ is positive and $(r, \theta)$ moves along the top half of the circle. As $\theta$ sweeps through the second quadrant ($\frac\pi2 < \theta < \pi$), $r$ is negative and so the curve appears in the fourth quadrant.

When we work with negative values of $r$ it's easy to get confused, so when possible it's a good idea to choose our limits of integration so that $r$ is positive.

## Clip 2: Graph of r = sin(2θ)

This curve is a favorite; a similar curve appears in the homework. We'll plot a few points $(\sin 2\theta, \theta)$ to get an idea of what the graph of this curve looks like:

| $\theta$ | $r = \sin 2\theta$ |
|---|---|
| $0$ | $0$ |
| $\frac\pi4$ | $1$ |
| $\frac\pi2$ | $0$ |

Note that $\sin 2\theta > 0$ for $0 < \theta < \frac\pi2$. So the curve starts at the origin, goes out to the point $\left(1, \frac\pi4\right)$ (which is $\left(\frac{\sqrt2}{2}, \frac{\sqrt2}{2}\right)$ in rectangular coordinates), then returns to the origin as $\theta$ moves to point "up".

> Figure 1: The graph of $r = \sin 2\theta$ for $0 < \theta < \frac\pi2$: a petal in the first quadrant.

Because of the symmetries of the sine function, the curve will do something similar in each quadrant. However, it's useful to watch the curve being drawn in order to understand how its parts are connected.

The "loops" in the graph are caused by $r = \sin 2\theta$ changing sign each time the graph intersects the origin. When $\frac\pi2 < \theta < \pi$, our angle is in the second quadrant; the portion of the graph corresponding to those values of $\theta$ appears opposite the angle, in the fourth quadrant.

If we want to compute the area of one petal of this rose, we have to be careful to use the right bounds for $\theta$.

> Figure 2: The graph of $r = \sin 2\theta$: a four-leaf rose. The order in which the curve is drawn is marked 1 through 8: 1 is the first half of the petal in the first quadrant ($0 < \theta < \frac\pi4$), 2 its second half; 3 and 4 are drawn in the fourth quadrant; 5 and 6 in the third quadrant; 7 and 8 in the second quadrant.

## Clip 3: Polar Coordinates and Conic Sections

Suppose we want to graph the curve described by

$$
r = \frac{1}{1 + 2\cos\theta}
$$

Again we start by plotting some points on this curve:

| $\theta$ | $r$ |
|---|---|
| $0$ | $\frac13$ |
| $\frac\pi2$ | $1$ |
| $-\frac\pi2$ | $1$ |

By using the equations

$$
x = r\cos\theta, \qquad y = r\sin\theta
$$

we can convert these polar coordinates to rectangular coordinates, as shown in Figure 1. For example, when $\theta = \frac\pi2$, $r = 1$, so

$$
x = r\cos\theta = 0, \qquad y = r\sin\theta = 1.
$$

(*Translator's note: In the original text, the table writes $r$ as $-1$ for $\theta = \frac\pi2$, and the body text then says $y = -1$; by the formula, $r = 1$ when $\theta = \pm\frac\pi2$, with $\theta = \frac\pi2$ corresponding to the point $(0, 1)$ and $\theta = -\frac\pi2$ to the point $(0, -1)$, consistent with the figure in the original text. The translation has been corrected.*)

> Figure 1: Rectangular coordinates of some points on the curve $r = \dfrac{1}{1 + 2\cos\theta}$: $(0, -1)$, $\left(\frac13, 0\right)$, $(0, 1)$, joined by a dashed line with arrows from bottom to top.

When $-\frac\pi2 < \theta < \frac\pi2$, the denominator $1 + 2\cos\theta$ is positive and so $r$ is positive; the curve traced over this interval must look something like the dotted line in Figure 1.

It's possible for the denominator to be 0:

$$
1 + 2\cos\theta = 0 \;\Longrightarrow\; \cos\theta = -\frac12 \;\Longrightarrow\; \theta = \arccos\left(-\frac12\right) \;\Longrightarrow\; \theta = \pm\frac{2\pi}{3}.
$$

The radius $r$ goes to infinity as $\theta$ approaches $\frac{2\pi}{3}$ and $-\frac{2\pi}{3}$, so the curve will extend infinitely far in those directions.

> Figure 2: The graph of the curve $r = \dfrac{1}{1 + 2\cos\theta}$: a branch passing through $(0, -1)$, $\left(\frac13, 0\right)$, $(0, 1)$, with its two ends extending without bound toward the upper left and the lower left; the two dashed lines from the origin in the directions $\pm\frac{2\pi}{3}$ mark the directions it approaches.

This is as much as we'll be able to figure out about the graph without converting its equation from polar to rectangular coordinates. Let's do that.

**Rectangular Equation**

What is the rectangular $(x, y)$ equation for $r = \dfrac{1}{1 + 2\cos\theta}$?

To answer this question we could use our formulas $x = r\cos\theta$ and $y = r\sin\theta$ and then try to simplify, but if we're clever we can manipulate our original formula until it appears in terms of $x$ and $y$:

$$
r = \frac{1}{1 + 2\cos\theta} \;\Longrightarrow\; r + 2r\cos\theta = 1 \;\Longrightarrow\; r = 1 - 2r\cos\theta \;\Longrightarrow\; r = 1 - 2x.
$$

Multiplying both sides by the denominator simplified the expression and allowed us to make the substitution $x = r\cos\theta$. The variable $\theta$ no longer appears.

If we square both sides of this new equation, we can get rid of the variable $r$ as well:

$$
r = 1 - 2x \;\Longrightarrow\; r^2 = (1 - 2x)^2 \;\Longrightarrow\; x^2 + y^2 = 1 - 4x + 4x^2 \;\Longrightarrow\; -3x^2 + y^2 + 4x - 1 = 0.
$$

This is a standard calculation with a standard result; whenever we start with $\dfrac{1}{a + b\cos\theta}$ or $\dfrac{1}{a + b\sin\theta}$ we'll end up with an equation like this.

Because the signs of the coefficients of $x^2$ and $y^2$ are different, this is the equation of a hyperbola. (If the signs match, the equation describes an ellipse; if one of these coefficients is 0, the graph is a parabola.) We can now conclude that the dashed lines in Figure 2 are the directions of the asymptotes of the graph.

To complete our understanding of the curve $r = \dfrac{1}{1 + 2\cos\theta}$, we ask: what happens when the denominator $1 + 2\cos\theta$ is negative?

Since we know that the equation for the curve in rectangular coordinates is $-3x^2 + y^2 + 4x - 1 = 0$, we can guess that when $\frac{2\pi}{3} < \theta < \frac{4\pi}{3}$, the curve must trace out the other branch of the hyperbola.

(*Translator's note: In the original text this interval is printed as $\frac{3\pi}{2} < \theta < \frac{5\pi}{2}$; the interval on which the denominator is negative is $\frac{2\pi}{3} < \theta < \frac{4\pi}{3}$, and the translation has been corrected.*)

**Connection to Kepler's Second Law**

There is a beautiful connection between the basic formula for area and these types of curves.

As you may know, the trajectories of comets are hyperbolas, and ellipses are the trajectories of planets or asteroids. When you represent hyperbolas and ellipses in polar coordinates like this, it turns out that:

$$
r = 0 \text{ is a focus of the hyperbola (or ellipse)}.
$$

Polar coordinates are the natural way to express the trajectory of a planet or comet if you want the center of gravity (the sun) to be at the origin.

The formula

$$
dA = \frac12r^2\,d\theta
$$

> Figure 3: Both branches of the curve $r = \dfrac{1}{1 + 2\cos\theta}$ (a hyperbola).

is a central formula in astronomy. Kepler's second law says that a line joining a comet or planet to the sun sweeps out equal areas in equal time periods. In other words, the rate of change of the area swept out is constant:

$$
\frac{dA}{dt} = \text{constant}.
$$

This tells us that as a comet travels around the sun, its speed varies, and varies predictably. Since we know $dA = \frac12r^2\,d\theta$, we can conclude that:

$$
\frac{dA}{dt} = \frac12r^2\frac{d\theta}{dt}.
$$

Combining this with Kepler's second law we get:

$$
\frac12r^2\frac{d\theta}{dt} = \text{constant}.
$$

In modern-day terms, what this formula says is that angular momentum is conserved. The objects Kepler was observing weren't subject to friction or air resistance, but this equation is the same one used to describe why a top keeps spinning after you let it go, or why an ice skater spins faster when she pulls her arms and legs in.
