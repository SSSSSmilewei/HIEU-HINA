# Geometric Interpretation of the Definite Integral

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Areas Between Curves

Suppose you have two curves, $y = f(x)$ above and $y = g(x)$ below. You want to find the area between the two curves, bounded on the left by $x = a$ and on the right by $x = b$.

> Figure 1: Finding the area between two curves: the upper curve $f(x)$, the lower curve $g(x)$, and a thin vertical strip of width $dx$.

As we did with Riemann sums, we can (approximately) chop this area up into thin rectangles. Each rectangle will have width $dx$ and height $f(x) - g(x)$, so will have area

$$
\underbrace{(f(x) - g(x))}_{\text{height}}\underbrace{dx}_{\text{bottom}}.
$$

In order to get the whole area, sum the areas of all these rectangles:

$$
A = \int_a^b \bigl(f(x) - g(x)\bigr)\,dx.
$$

There are two key steps to solving problems with integrals. The first is figuring out what to integrate. The function being integrated is called the **integrand**. The second is finding the limits of integration — in this case $a$ and $b$. Once we have these we can compute the integral, either numerically or by finding an antiderivative. Without the integrand and limits of integration we can't find the value of the integral.

## Clip 2: Example: Area Between x = y2 and y = x − 2

First, graph these functions. If you skip this step you'll have a hard time figuring out what the boundaries of your area are, which makes it very difficult to compute the area!

> Figure 1: Finding the area between two intersecting curves: the rightward-opening parabola $x = y^2$ and the line $y = x - 2$, which intersect at $(1, -1)$ and $(4, 2)$.

There are two ways of finding the area between these two curves: the hard way and the easy way.

**Hard Way: Slice It Vertically**

First, we'll try chopping the region up into vertical rectangles.

> Figure 2: The area between $x = y^2$ and $y = x - 2$ split into two subregions by $x = 1$.

If we slice the region between the two curves this way, we need to consider two different regions. Where $x > 1$, the region's lower bound is the straight line. For $x < 1$, however, the region's lower bound is the lower half of the sideways parabola. The left end of the region is at $x = 0$.

We must find the crossing points of the two curves; in other words, we find the values of $x$ and $y$ that satisfy both equations simultaneously:

$$
x = y^2 \quad\text{and}\quad y = x - 2,
$$

so:

$$
y = y^2 - 2 \;\Longrightarrow\; y^2 - y - 2 = 0 \;\Longrightarrow\; (y - 2)(y + 1) = 0.
$$

We conclude that $y = 2$ or $y = -1$. We can plug these values of $y$ back in to either equation to find the associated $x$ values: when $y = 2$, $x = y + 2 = 4$. If we perform a similar calculation with $y = -1$, we'll find that the two points of intersection are $(1, -1)$ and $(4, 2)$.

The equation of the upper half of the sideways parabola is $y = \sqrt x$, and that of the lower half is $y = -\sqrt x$. The equation of the lower right hand boundary of the region is just $y = x - 2$.

We find the area $A$ between the two curves by integrating the difference between the top curve and the bottom curve in each region:

$$
A = \underbrace{\int_0^1 \bigl(\overbrace{\sqrt x}^{\text{top}} - \overbrace{(-\sqrt x)}^{\text{lower left}}\bigr)\,dx}_{\text{left}} + \underbrace{\int_1^4 \bigl(\overbrace{\sqrt x}^{\text{top}} - \overbrace{(x - 2)}^{\text{lower right}}\bigr)\,dx}_{\text{right}}.
$$

The rest of this calculation is easy; just evaluate the integrals.

$$
\begin{aligned}
A &= 2\int_0^1 \sqrt x\,dx + \int_1^4 (-x + \sqrt x + 2)\,dx = 2\left[\frac23x^{3/2}\right]_0^1 + \left[-\frac12x^2 + \frac23x^{3/2} + 2x\right]_1^4 \\
&= \frac43 + \left(-8 + \frac{16}{3} + 8\right) - \left(-\frac12 + \frac23 + 2\right) = \frac92.
\end{aligned}
$$

**Easy Way: Slice It Horizontally**

There's a much quicker way to complete this area calculation; you should look for an easier way as soon as you notice the need to split the region into parts. The quicker way is similar in principle but reverses the roles of $x$ and $y$; in this method we slice the area in question into **horizontal** rectangles.

> Figure 3: The area between $x = y^2$ and $y = x - 2$, and one horizontal rectangle of height $dy$.

The height of these rectangles is $dy$; we get their width by subtracting the horizontal coordinate of the edge on the left curve from the horizontal coordinate of the edge on the right curve. (If you get mixed up and subtract the right from the left you'll get a negative answer.) The left curve is the sideways parabola $x = y^2$. The right curve is the straight line $y = x - 2$, or $x = y + 2$.

The limits of integration come from the points of intersection we've already calculated. In this case we'll be adding the areas of rectangles going from the bottom to the top (rather than left to right), so from $y = -1$ to $y = 2$:

$$
A = \int_{y=-1}^{y=2} \bigl((y + 2) - y^2\bigr)\,dy = \left[-\frac{y^3}{3} + 2y + \frac{y^2}{2}\right]_{-1}^2 = \left(-\frac83 + 4 + 2\right) - \left(\frac13 - 2 + \frac12\right) = \frac92.
$$

You'll notice that if you plug the limits of integration into the integrand, you get 0. This makes sense; as $y$ goes toward $-1$ and 2 the width of the rectangles approaches 0.
