# Parametric Curves

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Parametric Curve

We're going to continue to work in three dimensional space, moving on to parametric equations; in particular we'll discuss parametric curves. This is another topic that will help us prepare for multivariable calculus; it's the beginning of the transition to multivariable thinking.

We're going to consider curves that are described by $x$ being a function of $t$ and $y$ being a function of $t$,

$$
x = x(t), \qquad y = y(t).
$$

The variable $t$ is called a **parameter**. The easiest way to think of parametric curves is as $t$ equaling time and the position $(x(t), y(t))$ describing a trajectory in the plane.

The point $(x(0), y(0))$ describes a position at time $t = 0$. The point $(x(1), y(1))$ describes a later position at time $t = 1$. When we draw the trajectory it's a good idea to draw arrows on the curve that show what direction $(x(t), y(t))$ moves in as $t$ increases.

Our first example will be to figure out

$$
x = a\cos t, \qquad y = a\sin t
$$

what sort of curve is described. To do this we want to figure out what equation describes the curve in rectangular coordinates. Ideally, we quickly realize that:

$$
x^2 + y^2 = (x(t))^2 + (y(t))^2 = a^2\cos^2t + a^2\sin^2t = a^2.
$$

The curve is a circle with radius $a$.

Another thing to keep track of is which direction we're going on this circle. There's more to this curve than just its shape; there's also where we are at what time, as with the trajectory of a planet. We'll figure this out by plotting a few points:

- When $t = 0$, $(x, y) = (a\cos 0, a\sin 0) = (a, 0)$.
- When $t = \frac\pi2$, $(x, y) = \left(a\cos\frac\pi2, a\sin\frac\pi2\right) = (0, a)$.

We deduce that the trajectory moves counterclockwise about the circle of radius $a$ centered at the origin. (See Figure 1.)

Next time we'll learn to keep track of the arc length and to understand how fast $(x(t), y(t))$ is changing.

> Figure 1: A parametrized circle: at $t = 0$ the point is at $(a, 0)$, at $t = \frac\pi2$ it is at $(0, a)$, moving counterclockwise.

## Clip 2: Arclength of Parametric Curves

We've talked about the following parametric representation for the circle:

$$
x = a\cos t, \qquad y = a\sin t.
$$

We noted that $x^2 + y^2 = a^2$ and that as $t$ increases the point $(x(t), y(t))$ moves around the circle in the counterclockwise direction.

> Figure 1: The parametrization $(a\cos t, a\sin t)$ has a counterclockwise trajectory.

We'll now learn how to compute the arc length of the path traced out by this trajectory; the result should match our previous result for the arc length of a circular curve.

Recall our basic relationship:

$$
ds^2 = dx^2 + dy^2 \qquad \text{or} \qquad ds = \sqrt{dx^2 + dy^2}.
$$

We incorporate the parameter $t$ into this formula as follows:

$$
ds = \sqrt{\left(\frac{dx}{dt}\right)^2 + \left(\frac{dy}{dt}\right)^2}\,dt.
$$

So, to compute the infinitesimal arc length $ds$ we start by computing $\dfrac{dx}{dt}$ and $\dfrac{dy}{dt}$:

$$
\frac{dx}{dt} = -a\sin t, \qquad \frac{dy}{dt} = a\cos t.
$$

Hence,

$$
ds = \sqrt{(-a\sin t)^2 + (a\cos t)^2}\,dt = \sqrt{a^2(\sin^2t + \cos^2t)}\,dt = \sqrt{a^2 \cdot 1}\,dt = a\,dt.
$$

From this we conclude that the speed at which the point moves around the circle is $\dfrac{ds}{dt} = a$. Because the speed is constant, we say that the point is moving with **uniform** speed.

Parametrizations such as

$$
x = a\cos kt, \qquad y = a\sin kt
$$

are common in math and physics classes. Again this is a parametrization of the circle, but this time the point is moving with uniform speed $ak$. (We'll assume that both $a$ and $k$ are positive.)

## Clip 3: Remarks on Notation

We've been working with notation like $ds^2$ for a while now; what does this mean, what operations can we legitimately perform with these infinitesimals, and what isn't valid?

The basis for our arc length formula is:

$$
\Delta s^2 \approx \Delta x^2 + \Delta y^2.
$$

We'll now see how our formula

$$
ds = \sqrt{\left(\frac{dx}{dt}\right)^2 + \left(\frac{dy}{dt}\right)^2}\,dt
$$

for parametric arc length can be more rigorously derived from the same basis.

Because $\Delta t$ is not quite equal to 0, we can start by dividing both sides of the formula by $\Delta t^2$:

$$
\Delta s^2 \approx \Delta x^2 + \Delta y^2 \;\Longrightarrow\; \left(\frac{\Delta s}{\Delta t}\right)^2 \approx \left(\frac{\Delta x}{\Delta t}\right)^2 + \left(\frac{\Delta y}{\Delta t}\right)^2.
$$

Finally, we take the limit as $\Delta t$ goes to zero of both sides to conclude that:

$$
\left(\frac{ds}{dt}\right)^2 = \left(\frac{dx}{dt}\right)^2 + \left(\frac{dy}{dt}\right)^2.
$$

(This is what derivatives are all about.)

(*Translator's note: The original text prints the left-hand side here as $\left(\frac{ds}{dx}\right)^2$ and says "$t$ goes to zero"; it should be $\left(\frac{ds}{dt}\right)^2$ and "$\Delta t$ goes to zero". The translation has been corrected accordingly.*)

**Warning**: Never write $\left(\dfrac{dx}{dt}\right)^2 = (x'(t))^2$ as $\dfrac{dx^2}{dt^2}$. If you do, it could be incorrectly interpreted to mean $\dfrac{d^2x}{dt^2} = x''(t)$.

Another unfortunate thing is that we write $\sin^2x$ to mean $(\sin x)^2$, perhaps because typographers are lazy. There is inconsistency in mathematical notation, and we have to work with the conventions that exist.
