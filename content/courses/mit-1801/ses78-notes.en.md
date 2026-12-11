# Computing the Length of a Curve

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Arc Length

Now that we're done with techniques of integration, we'll return to doing some geometry; this will lead to some of the tools you'll need in multivariable calculus. Our first topic is **arc length**, which is calculated using another cumulative sum which will have an associated story and picture.

Suppose you have a roadway with mileage markers $s_0, s_1, s_2, \ldots, s_n$ along the road. The distance traveled along the road — the arc length — is described by this parameter $s$. If we look at the road as a graph, we can let $a$ be the x-coordinate of the first point $s_0$ on the curve or road and $b$ be the x-coordinate of the end point $s_n$ of the curve, and $x_i$ as the x-coordinate of $s_i$. This is reminiscent of what we did with Riemann sums.

> Figure 1: Straight line approximation of arc length: a small piece of arc $ds$ is approximated by the hypotenuse of a right triangle whose legs are $dx$ and $dy$.

We'll approximate the length $s$ of the curve by summing the straight line distances between the points $s_i$. As $n$ increases and the distance between the $s_i$ decreases, the straight line distance from $s_{i-1}$ to $s_i$ will get closer and closer to the distance $\Delta s$ along the curve. We can use the Pythagorean theorem to see that that distance equals $\sqrt{(\Delta x)^2 + (\Delta y)^2}$. In other words:

$$
(\Delta s) \approx \underbrace{\sqrt{(\Delta x)^2 + (\Delta y)^2}}_{\text{hypotenuse}}.
$$

We apply the tools of calculus to this estimate; in the infinitesimal this is exactly correct:

$$
(ds)^2 = (dx)^2 + (dy)^2.
$$

In the future we'll omit the parentheses and write this as $ds^2 = dx^2 + dy^2$. These are squares of differentials; try not to mistake them for differentials of squares.

The next thing we do is take the square root:

$$
ds = \sqrt{dx^2 + dy^2}.
$$

This is the formula that Professor Jerison has memorized, but you can rewrite it in several useful ways. For instance, you can factor out the $dx$ to get:

$$
\frac{ds}{dx} = \sqrt{1 + \left(\frac{dy}{dx}\right)^2}.
$$

This is the form we'll be using today; when we add up all the infinitesimal values of $ds$ we'll find that:

$$
\begin{aligned}
\text{arc length} &= \text{distance from } s_0 \text{ to } s_n \text{ along the curve} \\
&= \int_a^b \sqrt{1 + \left(\frac{dy}{dx}\right)^2}\,dx = \int ds = \int_a^b \sqrt{1 + f'(x)^2}\,dx \qquad (y = f(x)).
\end{aligned}
$$

**Question**: Is $f'(x)^2$ equal to $f''(x)$?

**Answer**: No. Suppose $f(x) = x^2$. Then $f'(x) = 2x$, $f'(x)^2 = 4x^2$ and $f''(x) = 2$.

**Question**: What are the limits of integration on $\displaystyle\int ds$, above?

**Answer**: If you're integrating with respect to $s$ you'll start at $s_0$ and end at $s_n$. If you're integrating with respect to a different variable you'll have different limits of integration, as happens when we change variables. The values $s_0$ and $s_n$ are mileage markers along the road; they're not the same as $a$ and $b$. When we measure arc length, remember that we're measuring distance along a curved path.

## Clip 2: Example: y=mx

This is a basic example that should help you get some perspective on this method.

$$
y = mx, \qquad y' = m, \qquad ds = \sqrt{1 + (y')^2}\,dx = \sqrt{1 + m^2}\,dx.
$$

The length of the curve $y = mx$ on the interval $0 \le x \le 10$ is:

$$
\int_0^{10} \sqrt{1 + m^2}\,dx = 10\sqrt{1 + m^2}.
$$

We've drawn a picture to confirm this; see Figure 1.

> Figure 1: Arc length of $y = mx$ over $0 \le x \le 10$: a right triangle with base of length 10 and height $10m$.

We see that the arc whose length we're computing is the hypotenuse of a triangle, and the Pythagorean theorem tells us that its length is:

$$
\sqrt{10^2 + (10m)^2} = 10\sqrt{1 + m^2}.
$$

You may be disdainful of how obvious this is. But if we can figure out these formulas for linear functions, we can use calculus to subdivide other functions into infinitesimal linear parts and then solve the problem for those functions. This is the main point of these integrals.

## Clip 3: Example: Circular Arc

$$
y = \sqrt{1 - x^2}
$$

describes the graph of a semicircle. We'll find the arc length of the piece of this semicircle above the interval $0 \le x \le a$. (See Figure 1.)

> Figure 1: Arc length of $y = \sqrt{1 - x^2}$ over $0 \le x \le a$.

We'll use the variable $\alpha$ to denote the arc length along the circle. We could calculate the exact value of $\alpha$ using trigonometry, but we'll first find it using calculus. We start by finding $y'$:

$$
y' = \frac{-x}{\sqrt{1 - x^2}}, \qquad ds = \sqrt{1 + (y')^2}\,dx = \sqrt{1 + \left(\frac{-x}{\sqrt{1 - x^2}}\right)^2}\,dx.
$$

Yuck. Let's simplify $1 + \left(\dfrac{-x}{\sqrt{1 - x^2}}\right)^2$ in a separate calculation:

$$
1 + (y')^2 = 1 + \left(\frac{-x}{\sqrt{1 - x^2}}\right)^2 = 1 + \frac{x^2}{1 - x^2} = \frac{1 - x^2 + x^2}{1 - x^2} = \frac{1}{1 - x^2}.
$$

Plugging this in and using our formula for arc length, we get:

$$
\alpha = \int_0^a \frac{dx}{\sqrt{1 - x^2}} = \sin^{-1}x\Big|_0^a \;\Longrightarrow\; \alpha = \sin^{-1}a.
$$

(So $\sin\alpha = a$.)

> Figure 2: The arc length equals $\alpha$: starting from the vertex $(0, 1)$, travel an arc length $\alpha$ along the unit circle and arrive at the point with x-coordinate $a$; the central angle spanned by this arc is also $\alpha$.

This is a little deeper than it looks; we went a distance $\alpha$ along the arc of a circle that has radius 1 and ended up at a point whose x-coordinate was $a$.

Previously, if we had an angle whose measure was $\alpha$ radians, we'd say:

$$
\sin\alpha = a.
$$

You may have been told that radians measured the arc length along the curve of the circle, but this is the first time you've been able to derive it.

Remember that our first definition of the exponential function $e^x$ involved the slope of its graph, but later we were able to define the natural log function as an integral. The same sort of thing is happening here; if you want to know what radians are you have to calculate this arc length. This gives you a new definition of the arcsine function, which gives you a new definition of the sine function, which leads to an improved definition and understanding of trig functions.

## Clip 4: Example: Length of a Parabola

> Figure 1: Arc length of $y = x^2$ over $0 \le x \le a$.

To find the arc length of a parabola we start with:

$$
y = x^2, \qquad y' = 2x, \qquad ds = \sqrt{1 + (2x)^2}\,dx = \sqrt{1 + 4x^2}\,dx.
$$

So the arc length of the parabola over the interval $0 \le x \le a$ is:

$$
\int_0^a \sqrt{1 + 4x^2}\,dx.
$$

This is the answer to the question, but it would be more useful to us if we could write it in a simpler form. That's why we studied techniques of integration. To evaluate this integral we use the following trig substitution:

$$
x = \frac12\tan u, \qquad dx = \frac12\sec^2u\,du.
$$

When we do, we find that:

$$
\int_0^a \sqrt{1 + 4x^2}\,dx = \left[\frac14\ln\left(2x + \sqrt{1 + 4x^2}\right) + \frac12x\sqrt{1 + 4x^2}\right]_0^a.
$$

(You may have seen parts of this calculation in a recitation video.)
