# Limits of Sine and Cosine

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Limit of sin(x)/x

$$
\lim_{x \to 0} \frac{\sin x}{x} = 1
$$

In order to compute specific formulas for the derivatives of $\sin x$ and $\cos x$, we needed to understand the behavior of $\sin x / x$ near $x = 0$ (property B). In his lecture, Professor Jerison uses the definition of $\sin\theta$ as the y-coordinate of a point on the unit circle to prove that $\displaystyle\lim_{\theta \to 0} \frac{\sin\theta}{\theta} = 1$.

We switch from using $x$ to using $\theta$ because we want to start thinking about the sine function as describing a ratio of sides in the triangle shown in Figure 1. The variable we're interested in is an angle, not a horizontal position, so we discuss $\sin\theta / \theta$ rather than $\sin x / x$.

> Figure 1: A circle of radius 1 with an arc whose central angle is $\theta$ (arc length $= \theta$); the perpendicular dropped from the endpoint of the arc to the horizontal radius has length $\sin\theta$.

Our argument depends on the fact that when the radius of the circle shown in Figure 1 is 1, $\theta$ is the length of that arc. This is true when the angle $\theta$ is described in **radians** but NOT when it is measured in **degrees**.

Also, since the radius of the circle is 1, $\sin\theta = \dfrac{|\text{opposite side}|}{|\text{hypotenuse}|}$ equals the length of the edge indicated (the hypotenuse has length 1).

In other words, $\sin\theta / \theta$ is the ratio of edge length to arc length. When $\theta = \pi/2$ radians, $\sin\theta = 1$ and $\sin\theta / \theta = 2/\pi \approx 2/3$. When $\theta = \pi/4$ radians, $\sin\theta = \sqrt2/2$ and $\sin\theta / \theta = 2\sqrt2/\pi \approx 9/10$. What will happen to the value of $\sin\theta / \theta$ as $\theta$ gets closer and closer to 0 radians?

> Figure 2: The sector in Figure 1 as $\theta$ becomes very small: the vertical segment and the arc nearly coincide.

We see from Figure 2 that as $\theta$ shrinks, the length $\sin\theta$ of the segment gets closer and closer to the length $\theta$ of the curved arc. We conclude that as $\theta \to 0$, $\dfrac{\sin\theta}{\theta} \to 1$. In other words,

$$
\lim_{x \to 0} \frac{\sin x}{x} = 1.
$$

This technique of comparing very short segments of curves to straight line segments is a powerful and important one in calculus; it is used several times in this lecture.

## Clip 2: Limit of (1-cos(x))/x

$$
\lim_{\theta \to 0} \frac{1 - \cos\theta}{\theta} = 0
$$

While calculating the derivatives of $\cos x$ and $\sin x$, Professor Jerison said that $\displaystyle\lim_{\theta \to 0} \frac{1 - \cos\theta}{\theta} = 0$. This is true, but in order to be certain that our derivative formulas are correct we should understand why it's true.

As in the discussion of $\sin\theta / \theta$, our explanation involves looking at a diagram of the unit circle and comparing an arc with length $\theta$ to a straight line segment. (Remember that $\theta$ is measured in radians!) As shown in Figure 1, the horizontal distance from the start of the arc to the center is $\cos\theta$, and the horizontal distance between the ends of the arc is $1 - \cos\theta$.

> Figure 1: Same figure as for $\dfrac{\sin x}{x}$, except that the horizontal distance $1 - \cos\theta$ between the vertical edge of the triangle and the perimeter of the circle is marked.

From Figure 2 we can see that as $\theta \to 0$, the horizontal distance $1 - \cos\theta$ between endpoints of the arc (what Professor Jerison calls “the gap”) gets much smaller than the length $\theta$ of the arc. Hence $\dfrac{1 - \cos\theta}{\theta} \to 0$.

> Figure 2: The sector in Figure 1 as $\theta$ becomes very small: the “gap” $1 - \cos\theta$ is nearly invisible.

If you find this hard to believe, you can use a calculator to verify that when $x$ is small, $1 - \cos x$ is much smaller. You might also study the graph of $y = 1 - \cos x$ near $x = 0$, or use a web application to compare $1 - \cos\theta$ to the arc length $\theta$ for very small angles $\theta$.

## Clip 3: Questions and Answers

In the geometric argument that

$$
\lim_{\theta \to 0} \frac{1 - \cos\theta}{\theta} = 0
$$

the relationship between the arc length $\theta$ and the segment length $1 - \cos\theta$ is difficult to visualize. Professor Jerison spends ten minutes answering student questions and clarifying his argument.

**Doesn't $\theta$ also tend to 0?**

Yes. Whenever we take a derivative we're dividing by a quantity that tends to zero. The quantity $\displaystyle\lim_{\theta \to 0} \frac{1 - \cos\theta}{\theta}$ happens to be the derivative of $\cos\theta$ evaluated at zero (up to a sign). It should not surprise us that this ratio has the form “zero divided by zero”. What we're interested in is that as $\theta$ goes to zero, the straight line approximating the arc of length $\theta$ becomes much longer than the “gap” of length $1 - \cos\theta$.

As the angle $\theta$ decreases and we “zoom in”, it turns out that the ratio between the size of the “gap” and the length of the “bowstring” gets smaller and smaller—the gap shrinks faster than the bowstring. So, as the measure of the angle $\theta$ approaches 0, the ratio $\dfrac{1 - \cos\theta}{\theta}$ also approaches 0.

In the example of $\dfrac{\sin\theta}{\theta}$ we were comparing two quantities that were about the same size and which approached zero at approximately the same rate, so their ratio approached 1.

**Where is the Stata Center?**

The Stata Center is a building at MIT that is approximately 100 meters away from the hall in which this lecture is given.

**Is $\dfrac{\cos\theta - 1}{\theta}$ the same as $\dfrac{1 - \cos\theta}{\theta}$?**

$\dfrac{\cos\theta - 1}{\theta}$ is the negative of $\dfrac{1 - \cos\theta}{\theta}$:

$$
-\frac{1 - \cos\theta}{\theta} = \frac{-1 + \cos\theta}{\theta} = \frac{\cos\theta - 1}{\theta}.
$$

**What do you mean by “arc length”?**

The arc in question is the portion of the unit circle swept out by the angle $\theta$. Its arc length is its length.

**Why is its length $\theta$?**

Because we are measuring the angle $\theta$ in radians and because the radius of the circle has length 1, the length of the arc swept out by $\theta$ will equal the angle $\theta$.

This is especially important in the discussion of $\dfrac{\sin\theta}{\theta}$. If we were measuring $\theta$ in degrees, for example, we would have to compute the arc length before we could compare it to the vertical distance $\sin\theta$. The arc length only equals $\theta$ when $\theta$ is measured in radians.

The best way to measure $\theta$ in this calculation is by length along the unit circle, which is what radians are. Unfortunately, we won't see a proof of this until near the end of the course.

**Why is the length of the radius equal to 1?**

When working with trig functions like $\cos x$ it's extremely useful to think about a circle with radius 1 centered at the point $(0, 0)$, because a point $(x, y)$ at angle $\theta$ on the circle will have coordinates $(\cos\theta, \sin\theta)$.

The radius shown on the blackboard looks like it's more than one unit long because we “zoomed in” on it as $\theta$ became too small to see.

**I'm having trouble visualizing how $\dfrac{1 - \cos\theta}{\theta} \to 0$.**

You are probably not the only one.

First, visualize the angle $\theta$ getting smaller and smaller.

When $\theta$ is very, very small, we can't see what's going on unless we “blow up” or “zoom in on” the picture. (In fact, if we let $\theta$ decrease all the way to 0, the triangle collapses and $\dfrac{1 - \cos\theta}{\theta} = \dfrac00$. That's why we have to use a limit.)

To estimate the value of $\dfrac{1 - \cos\theta}{\theta}$ as $\theta$ shrinks, we need to look at the geometric interpretations of both the numerator $(1 - \cos\theta)$ and the denominator $\theta$, and compare them.

The numerator is the length of the tiny “gap”, and the denominator is half the length of the “bowstring”. From the picture, we see that the gap is much shorter than the bowstring when $\theta$ is small.

As $\theta$ shrinks, we zoom in further; the bow of the circular arc gets closer and closer to the bowstring, and so the gap gets smaller and smaller while the bowstring appears to stay the same length. So the ratio of the size of the gap to the length of the bowstring gets smaller and smaller, approaching zero.

Not only does the size of the gap go to zero, it goes to zero faster than the length of the bowstring does.

(*Translator's note: The “bowstring” is the chord joining the two points at angles $-\theta$ and $\theta$; it has length $2\sin\theta \approx 2\theta$, so $\theta$ is about half of it.*)

## Clip 4: Derivative of sin(x), Geometric Proof

At the start of the lecture we saw an algebraic proof that the derivative of $\sin x$ is $\cos x$. While this proof was perfectly valid, it was somewhat abstract—it did not make use of the definition of the sine function.

The proof that $\displaystyle\lim_{\theta \to 0} \frac{\sin\theta}{\theta} = 1$ did use the unit circle definition of the sine of an angle. It also showed that when $x = 0$ the derivative of $\sin x$ is 1:

$$
\left.\frac{d}{dx}\sin x\right|_{x = 0} = \lim_{\Delta x \to 0} \frac{\sin(0 + \Delta x) - \sin 0}{\Delta x} = \lim_{\Delta x \to 0} \frac{\sin \Delta x}{\Delta x} = 1.
$$

We'll now prove that the derivative of $\sin\theta$ is $\cos\theta$ directly from the definition of the sine function as the ratio $\dfrac{|\text{opposite side}|}{|\text{hypotenuse}|}$ of the side lengths of a right triangle.

> Figure 1: On the unit circle centered at $O$, the point $P$ corresponds to the angle $\theta$ and the point $Q$ to the angle $\theta + \Delta\theta$. The point $P$ has vertical position $\sin\theta$.

We start with a point $P$ on the unit circle centered at $O$ and the angle $\theta$ associated with $P$. As indicated in Figure 1, $\sin\theta$ is the vertical distance between $P$ and the $x$-axis. Next, we add a small amount $\Delta\theta$ to the angle $\theta$; let $Q$ be the point on the unit circle at angle $\theta + \Delta\theta$. The y-coordinate of $Q$ is $\sin(\theta + \Delta\theta)$. To find the rate of change of $\sin\theta$ with respect to $\theta$ we just need to find the rate of change of $y = \sin\theta$.

> Figure 2: When $\Delta\theta$ is small, segment $PQ$ is approximately equal to the arc $PQ$. A vertical line is drawn upward from $P$ and a horizontal line from $Q$; they meet at $R$, and $\Delta y = |PR|$. Find $\dfrac{dy}{d\theta}$.

As shown in Figure 2, $\Delta y = |PR|$ and segment $PQ$ is a straight line approximation of the circular arc $PQ$. If $\Delta\theta$ is small enough, segment $PQ$ and arc $PQ$ are practically the same, so $|PQ| \approx \Delta\theta$.

We're trying to find $\Delta y$. Since we know the length of the hypotenuse $PQ$, all we need is the measure of $\angle QPR$ to solve for $\Delta y = |PR|$.

Since $\Delta\theta$ is small, segment $PQ$ is (nearly) tangent to the circle, and so the angle $\angle OPQ$ is (nearly) a right angle. We know that $PR$ is vertical, we know that $\theta$ is the angle $OP$ makes with the horizontal, and we can combine these facts to prove that $\angle RPQ$ and $\theta$ are (nearly) equal.¹

The arc length $\Delta\theta$ is approximately equal to the length of the hypotenuse $PQ$, and $\angle RPQ$ is approximately equal to $\theta$. By the definition of the cosine function, $\cos\theta \approx \dfrac{|PR|}{\Delta\theta}$. But $|PR|$ is just the vertical distance between $Q$ and $P$, which is just the difference between $\sin(\theta + \Delta\theta)$ and $\sin\theta$. In other words, when $\Delta\theta$ is very small,

$$
\cos\theta \approx \frac{\sin(\theta + \Delta\theta) - \sin\theta}{\Delta\theta}.
$$

As $\Delta\theta$ approaches 0, segment $QP$ gets closer and closer to the arc $QP$ and the angle $\angle QPO$ gets closer and closer to a right angle, so the value of $\dfrac{\sin(\theta + \Delta\theta) - \sin\theta}{\Delta\theta}$ gets closer and closer to $\cos\theta$. We conclude that:

$$
\lim_{\Delta\theta \to 0} \frac{\sin(\theta + \Delta\theta) - \sin\theta}{\Delta\theta} = \cos\theta,
$$

and thus that the derivative of $\sin\theta$ is $\cos\theta$.

(*Translator's note: In the original text, the hypotenuse that the arc length $\Delta\theta$ is approximately equal to is written as $|PR|$; it should be $|PQ|$, and the translation has been corrected.*)

¹ Professor Jerison does this by rotating and translating the angle $\theta$ to coincide with the angle $\angle RPQ$. Another way to see this is to extend segment $RP$ until it intersects the horizontal line through $O$ at point $S$, then note that $\angle RPQ + \angle QPO + \angle OPS = \pi$ and also $\theta + \angle PSO + \angle OPS = \pi$. Since $\angle QPO \approx \angle PSO$ (both are approximately right angles), we get $\angle RPQ \approx \theta$. (If $\theta > \pi/2$ a different, but similar, argument applies.)
