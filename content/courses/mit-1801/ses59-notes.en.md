# Volume of a Paraboloid: Revolving About the y-axis

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Volume of a Cauldron

In our next, Halloween themed, example we'll compute the volume of the region shown below.

> Figure 1: The bowl shape (a "cauldron") obtained by rotating $y = x^2$ about the $y$-axis, with the top cut off at $y = a$.

We could use the method of disks to calculate this volume, but instead we will use the other standard method of finding volumes — the **method of shells**.

A cross section of the cauldron has boundaries $y = x^2$ and $y = a$. We revolve this cross section around the $y$-axis to get our cauldron. (Note that we can revolve shapes around the $y$-axis as well as the $x$-axis.) Our "shell" will be the result of revolving a thin rectangle with its base on $y = x^2$ and its top at $y = a$, as shown in Figure 2. This "shell" shape might also be described as a cylinder. Make your own by rolling a piece of paper into a tube!

> Figure 2: Cylindrical shell with radius $x$, thickness $dx$ and height $a - y = a - x^2$; the cross section meets $y = a$ at $x = \sqrt a$.

We need to compute the volume of this shell. Its thickness is $dx$, and its height is $y_{\text{top}} - y_{\text{bottom}} = a - x^2$. Since the shell is very thin, we get a good approximation of its volume by "unrolling" it like a piece of paper and computing the volume of a rectangular slab with thickness $dx$, height $a - x^2$ and width equal to the circumference of the shell. To compute the circumference we multiply the radius $r$ by $2\pi$; our estimate of the shell's volume is then:

$$
dV = (2\pi x)(a - x^2)\,dx = 2\pi(ax - x^3)\,dx.
$$

(We can roughly check our work by noting that we're multiplying three lengths here, so the units do match up on both sides of the equation.)

To compute the volume of the cauldron we'll integrate this; all that's left is to find the limits. The entire volume of the cauldron is swept out by the right side of the parabola as it spins about the $y$-axis, so our limits of integration start at 0 (not $-\sqrt a$). In other words, if we just rotate the right half of this it covers the left half; if we counted the volume swept out by the left half we would be counting the volume twice.

The upper limit of integration is at the farthest rightmost spot, where $y = a$ and $y = x^2$ simultaneously; in other words, at $x = \sqrt a$. Getting the correct limits is as important as getting the right integrand.

So the volume of the cauldron is:

$$
V = 2\pi\int_0^{\sqrt a} (ax - x^3)\,dx = 2\pi\left[a\frac{x^2}{2} - \frac{x^4}{4}\right]_0^{\sqrt a} = 2\pi\left(\frac{a^2}{2} - \frac{a^2}{4}\right) = 2\pi\left(\frac{a^2}{4}\right) = \frac\pi2a^2.
$$

**Question**: How do you know whether the rectangle should be vertical or horizontal?

**Answer**: You can always set it up both ways. One way may be a difficult calculation and one way may be an easier calculation. In the example of $x = y^2$ and $y = x - 2$ the horizontal and the vertical calculations were quite different in character. One of them was really a mess, and one of them was a little easier. This is often the case, and once in a while, one of them is impossible and the other one is possible. By choosing your method carefully you can save yourself a lot of work.

## Clip 2: Warning about Units

Previously, we calculated the volume of a parabolic "cauldron" to be $\dfrac\pi2a^2$. There's something fishy about this expression — it looks as if it has units of area, but it's describing a volume. In general, we must be very aware of what units we're using.

Suppose the height of the cauldron is $a = 100$ cm. Then:

$$
V = \frac\pi2(100)^2\ \text{cm}^3 = \frac\pi2 10^4\ \text{cm}^3 = \frac\pi2 10 \approx 16 \text{ liter}.
$$

Next, suppose that the height of the cauldron is $a = 1$ m. Then:

$$
V = \frac\pi2(1)^2\ \text{m}^3 = \frac\pi2 10^6\ \text{cm}^3 = \frac\pi2 1000 \approx 1600 \text{ liter}.
$$

But 100 cm = 1 m. Why are the answers different?

The problem is that we don't know the units in the equation $y = x^2$. If the units are centimeters, then 100 cm $= 10^2$ cm. If the units are meters, then 1 m $= 1^2$ m. When we use centimeters as units, the cauldron is five times as tall as it is wide, so it looks like this:

> Figure 1: Cauldron cross section for units of centimeters: the top width is 20 cm and the height is 100 cm.

When we interpret $y = x^2$ in meters, we find that the cauldron is twice as wide as it is tall, which seems more likely in the context of the problem.

This confusion about units arose because the equation $y = x^2$ is **not scale-invariant**.
