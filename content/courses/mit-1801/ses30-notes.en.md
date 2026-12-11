# Optimization Problems (II)

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Minimal Surface Area of a Box: Direct Solution

This is an example of a **minimization problem with a constraint**.

**Example**: Find the box (without a top) with least surface area for a fixed volume.

Again, we start by drawing a diagram and choosing variables. (This time we'll have four variable names.) I'll make things simpler by telling you in advance that the best box has a square bottom — knowing that the length of the box equals its width will let us use one fewer variable. It's often true that the correct answer is something symmetric, but you weren't expected to know this in advance.

Draw a picture of an open-topped box whose length and width equal $x$ and whose height is $y$. The volume of the box is $V = x^2y$, and its surface area is the area of the base plus the area of the four sides: $A = x^2 + 4(xy)$.

The big difference between this problem and the last is that we have the constraint that the box must have a certain volume — this determines the relationship between $x$ and $y$:

$$
y = \frac{V}{x^2}.
$$

We can use this to rewrite the formula for $A$ in terms of a single variable:

$$
A(x) = x^2 + 4x\frac{V}{x^2} = x^2 + \frac{4V}{x}.
$$

Now that we have a formula for the quantity we're trying to minimize — the surface area — we'll follow the same procedure as before: look for the critical points, then check the endpoints and any discontinuities.

To find the critical points, we take the derivative of $A(x)$ and set it equal to zero:

$$
\begin{aligned}
A'(x) &= 2x - \frac{4V}{x^2} = 0 \\
2x &= \frac{4V}{x^2} \\
x^3 &= 2V \\
x &= 2^{1/3}V^{1/3} \qquad (\text{critical point}).
\end{aligned}
$$

We are not done; we don't even know whether this critical point gives us the most or the least surface area.

Let's check the ends: what are they? What's the smallest possible value of $x$?

**Student**: $x > 0$.

This is a good answer! We can't build a box with a negative side length.

What's the largest possible value of $x$? It's true that $x < \sqrt{V/y}$, but since we said $y = \dfrac{V}{x^2}$ we can't use this as a limit.

**Student**: $x$ is less than infinity?

That's right. $0 < x < \infty$.

This is an important realization: if there's no obvious limit on a variable, the upper limit is infinity. And infinity is a very important endpoint, and usually an easy endpoint to check.

We have to consider the possibility that if we shrink the sides all the way to $x = 0$ we'll get a better box. It would be a very strange box — maybe infinitely tall — but it might have the least surface area; we'll have to see.

$$
A(0^+) = \left.\left(x^2 + \frac{4V}{x}\right)\right|_{x = 0^+}.
$$

Here the term $\dfrac{4V}{x}$ goes to infinity as $x$ approaches 0 from the positive side; a box whose surface area approaches infinity is a bad box.

At the other end we get:

$$
A(\infty) = \left.\left(x^2 + \frac{4V}{x}\right)\right|_{x = \infty},
$$

This is also infinite.

We can now draw a schematic for our graph. The surface area goes to infinity both as $x$ goes to 0 (from the positive side) and as $x$ goes to infinity. There's only one critical point — only one place where the graph can turn around — so that point must be where the surface area reaches its minimum.

An alternative to checking ends is the **second derivative test**. The second derivative test is not recommended; for most of the problems in this class it will be hard to use. However, this problem is simple enough that we are able to use it:

$$
A'(x) = 2x - \frac{4V}{x^2}, \qquad A''(x) = 2 + \frac{8V}{x^3}.
$$

The second derivative is always positive (because $x$ is always positive), so the graph of $A(x)$ is always concave up. This tells us that the critical point is at the lowest point of a "smile shape", and so must correspond to a minimum value of $A(x)$.

**Question**: Is this the answer to the question, or do we have to calculate $y$ and $A$ and so on?

**Answer**: What answer is appropriate depends on what the question is. We know that $x = 2^{1/3}V^{1/3}$. If we're going to build the box, we'll also need to know the value of $y$, which is the height of the box:

$$
y = \frac{V}{x^2} = \frac{V}{(2^{1/3}V^{1/3})^2} = 2^{-2/3}V^{1/3}.
$$

We could figure out the value of $A$; this would be appropriate if we wanted to know how much money it was going to cost to build this box:

$$
\begin{aligned}
A &= x^2 + \frac{4V}{x} = (2^{1/3}V^{1/3})^2 + \frac{4V}{2^{1/3}V^{1/3}} = 2^{2/3}V^{2/3} + 4V \cdot 2^{-1/3}V^{-1/3} \\
&= 2^{2/3}V^{2/3} + 2 \cdot 2^{2/3}V^{2/3} = 3 \cdot 2^{2/3}V^{2/3}.
\end{aligned}
$$

So one possible answer to this problem is that the box with minimum surface area has:

$$
\text{length} = 2^{1/3}V^{1/3}, \qquad \text{height} = 2^{-2/3}V^{1/3}, \qquad \text{surface area} = 3 \cdot 2^{2/3}V^{2/3}.
$$

However, there are much more meaningful ways of answering this question. If we use **dimensionless** variables, it won't make a difference whether the sides of the box are measured in inches or kilometers, and we may learn more about the problem. One famous dimensionless quantity is $\pi$, the ratio of the circumference of a circle to its diameter.

For example, $\dfrac{A}{V^{2/3}} = 3 \cdot 2^{2/3}$ is a dimensionless quantity: if $A$ is measured in square meters and $V$ in cubic meters, the dimensions will cancel. If you increase the volume, you'll increase the surface area by the $\frac23$ power of the volume.

The other dimensionless quantity is:

$$
\frac xy = \frac{2^{1/3}V^{1/3}}{2^{-2/3}V^{1/3}} = 2.
$$

This is the best answer to the question; it tells us that the box with minimum surface area has a base edge that is twice its height. This is the optimal shape of the box.

(*Translator's note: The original text here says "the base is twice as wide as the height"; $x$ is the edge length of the base, and $y$ is the height.*)

**Question**: Could we have gotten the answer if we weren't told that the bottom was square?

**Answer**: Yes. You can do it all in one step if you use multivariable calculus and include variables for both the length and width of the box. Or you can do it in two steps using ideas from this class by first figuring out which rectangle has the smallest perimeter for a fixed area.

**Question**: Why did you divide $x$ by $y$?

**Answer**: We were looking for dimensionless quantities. The lengths $x$ and $y$ are measured in the same units, and $x/y$ gives you the proportions of the box. Another word for what we're interested in here is **proportions**. These are universal, independent of the volume $V$. The proportions would be the same for any box, at any scale; this is why they provide the nicest answer.

## Clip 2: Minimal Surface Area of a Box: Implicit Differentiation

**Example**: Find the box (without a top) with least surface area for a fixed volume.

Another way to solve this problem is by using implicit differentiation. As before, this method has some advantages and some disadvantages.

We start the same way:

$$
V = x^2y, \qquad A = x^2 + 4xy.
$$

The goal is to find the minimum value of $A$ while holding $V$ constant.

Next, we just differentiate:

$$
\frac{d}{dx}V = 2xy + x^2\frac{dy}{dx} \;\Longrightarrow\; 0 = 2xy + x^2y',
$$

So $y' = -\dfrac{2y}{x}$.

$$
\frac{dA}{dx} = 2x + 4y + 4xy'.
$$

And when we plug in $y' = -\dfrac{2y}{x}$, we get:

$$
\frac{dA}{dx} = 2x + 4y + 4x\left(-\frac{2y}{x}\right) = 2x + 4y - 8y = 2x - 4y.
$$

To find the critical points, we set $\dfrac{dA}{dx}$ equal to zero and get $0 = 2x - 4y$, or

$$
\frac xy = 2.
$$

This method gets to the answer faster and gets the nicer answer — the scale-invariant proportions.

The disadvantage is that we did not check whether this critical point is a maximum, a minimum, or neither.

**Question**: How would we check it?

**Answer**: By looking at the values of $A(0^+)$ and $A(\infty)$, or perhaps by using your intuition — would a very tall box with a tiny base have more or less surface area than a box that's the lower half of a cube? What about a very short box with a wide base?
