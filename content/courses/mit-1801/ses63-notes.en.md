# Numerical Integration

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Introduction to Numerical Integration

Many functions don't have easy to describe antiderivatives, so many integrals must be (approximately) calculated by computer or calculator. These calculations also take the form of (simpler) weighted averages. There are many different techniques for computing numerical estimates of definite integrals. We'll go over three of these techniques.

> Figure 1: The area under the curve is divided into $n$ regions of equal width (from $a$ to $b$).

- **Riemann sums**: Riemann sums are a very inefficient way to estimate the area under a continuous curve.
- **Trapezoidal rule**: Much more reasonable than Riemann sums, but still lousy.
- **Simpson's rule**: Slightly trickier, clever, and pretty good.

## Clip 2: Riemann Sums

> Figure 1: The area under the curve is divided into $n$ regions of equal width.

As was mentioned at the start of this unit, Riemann sums approximate the area between the $x$-axis and a curve over the interval $[a, b]$ by a sum of areas of rectangles. Each rectangle has width $x_i - x_{i-1} = \Delta x$; there are $n$ rectangles whose sides have x-coordinates $a = x_0 < x_1 < x_2 < \cdots < x_n = b$. The heights of the rectangles are $y_0 = f(x_0)$, $y_1 = f(x_1)$, …, $y_{n-1} = f(x_{n-1})$ (if the left edge of each rectangle is exactly as high as the graph).

Our goal is to “average” or add these $y$-values to get

$$
\int_a^b f(x)\,dx
$$

approximated.

The formula for the (left) Riemann sum is:

$$
(y_0 + y_1 + \cdots + y_{n-1})\Delta x.
$$

If we let the right hand side of each rectangle be as high as the graph, using right endpoints instead of the left endpoints, we get the right Riemann sum:

$$
(y_1 + y_2 + \cdots + y_n)\Delta x.
$$

## Clip 3: Trapezoidal Rule

$$
\text{area} \approx \Delta x\left(\frac{y_0}{2} + y_1 + y_2 + \cdots + y_{n-1} + \frac{y_n}{2}\right).
$$

> Figure 1: Approximation by areas of trapezoids: adjacent points $y_3$ and $y_4$ are connected by a secant line segment, with width $\Delta x$.

The trapezoidal rule divides up the area under the graph into trapezoids (using segments of secant lines), rather than rectangles (using horizontal segments). As you can see from Figure 1, these diagonal lines come much closer to the curve than the tops of the rectangles used in the Riemann sum.

Remember that the area of a trapezoid is the base times its average height. When applying the trapezoidal rule, the base of a trapezoid has length $\Delta x$ and its two sides have heights $y_{i-1}$ and $y_i$; the $i$-th trapezoid has area $\Delta x\dfrac{y_{i-1} + y_i}{2}$.

> Figure 2: The area of one trapezoid $= \left(\dfrac{y_3 + y_4}{2}\right)\Delta x$.

When we add up the areas of all the trapezoids under the curve, we get:

$$
\text{area} = \Delta x\left(\frac{y_0 + y_1}{2} + \frac{y_1 + y_2}{2} + \frac{y_2 + y_3}{2} + \cdots + \frac{y_{n-1} + y_n}{2}\right) = \Delta x\left(\frac{y_0}{2} + y_1 + y_2 + \cdots + y_{n-1} + \frac{y_n}{2}\right).
$$

Notice that the trapezoidal rule is the average of the left Riemann sum and the right Riemann sum; it gives a more symmetric treatment of the endpoints $a$ and $b$ than a Riemann sum does.

This looks good, and in fact it is much better than a Riemann sum; however, it's still not very efficient.

## Clip 4: Simpson&rsquo;s Rule

This approach often yields much more accurate results than the trapezoidal rule does. Again we divide the area under the curve into $n$ equal parts, but for this rule $n$ must be an even number, because we're estimating the areas of regions of width $2\Delta x$.

> Figure 1: Simpson's rule for $n$ small intervals ($n$ must be even!): 0 to 2 is the first chunk, 2 to 4 the second.

When computing Riemann sums, we approximated the height of the graph by a constant function. Using the trapezoidal rule we used a linear approximation to the graph. With Simpson's rule we match quadratics (i.e. parabolas), instead of straight or slanted lines, to the graph. When $\Delta x$ is small this approximates the curve very closely, and we get a fantastic numerical approximation of the definite integral.

> Figure 2: Using a parabola to approximate the curve: the parabola through the three points $(x_0, y_0)$, $(x_1, y_1)$ and $(x_2, y_2)$; the region from $x_0$ to $x_2$ has width $2\Delta x$.

The derivation of the formula for Simpson's rule is left as an exercise, but the area of this region is essentially the base times some average height of the graph:

$$
\text{area} = (\text{bottom})(\text{average height}) = (2\Delta x)\left(\frac{y_0 + 4y_1 + y_2}{6}\right).
$$

This emphasizes the middle more than the sides, which is consistent with the equations for parabolic approximation.

Simpson's rule gives you the following estimate for the area under the curve:

$$
\text{area} = (2\Delta x)\left(\frac16\right)\bigl[(y_0 + 4y_1 + y_2) + (y_2 + 4y_3 + y_4) + \cdots + (\cdots + y_n)\bigr].
$$

We can combine terms here by exploiting the following pattern in the coefficients:

$$
\begin{array}{ccccccc}
1 & 4 & 1 & & & & \\
 & & 1 & 4 & 1 & & \\
 & & & & 1 & 4 & 1 \\
\hline
1 & 4 & 2 & 4 & 2 & 4 & 1
\end{array}
$$

To get the final form of Simpson's rule:

$$
\int_a^b f(x)\,dx \approx \frac{\Delta x}{3}\bigl(y_0 + 4y_1 + 2y_2 + 4y_3 + 2y_4 + \cdots + 2y_{n-2} + 4y_{n-1} + y_n\bigr).
$$
