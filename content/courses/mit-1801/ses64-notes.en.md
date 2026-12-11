# Numerical Integration (Continued)

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Integral of 1/x, Trapezoids

Continuing our discussion of numerical integration, we'll look at

$$
\int_1^2 \frac{dx}{x}.
$$

Of course, we already know:

$$
\int_1^2 \frac{dx}{x} = \ln x\Big|_1^2 = \ln 2 - \ln 1 = \ln 2.
$$

We can use a calculator to find that this value is approximately 0.693147.

Numerical methods allow us to estimate integrals with accuracy about equal to our accuracy in estimating the integrand. We can approximate the value of $1/x$ pretty well, so we can get a pretty accurate estimate of the value of $\ln 2$. To make life even easier for ourselves, we'll do a very simple case of the approximation — we'll only use two intervals.

> Figure 1: Two intervals; three points on the hyperbola ($x = 1, \frac32, 2$).

We can't expect to get a very good approximation of $\ln 2$ using only two intervals. With only two intervals, we're making estimates of the area under a hyperbola based on only three points (see Figure 1).

**Trapezoidal Rule**

The trapezoidal rule gives us the following formula for the area under the curve:

$$
\text{area} \approx \Delta x\left(\frac12y_0 + y_1 + \frac12y_2\right).
$$

In this case, $\Delta x = \dfrac{b - a}{n} = \dfrac12$ because $b = 2$, $a = 1$, and $n = 2$. By evaluating $y_i = f(x_i) = \dfrac{1}{1 + \frac12i}$ and plugging these values in, we get:

$$
\text{area} \approx \frac12\left(\frac12 \cdot 1 + \frac23 + \frac12 \cdot \frac12\right).
$$

You wouldn't have to perform this addition on an exam, but if there are only two terms you should add them together. When we do put these numbers into a calculator, we find that the trapezoidal rule gives an estimate of about 0.708 for the area of this region; that's pretty close under the circumstances!

## Clip 2: Integral of 1/x, Simpson&rsquo;s rule

If we use Simpson's rule with two intervals to estimate the value of $\displaystyle\int_1^2 \frac{dx}{x}$, the result is surprisingly accurate:

$$
\frac{\Delta x}{3}(y_0 + 4y_1 + y_2) = \frac16\left(1 + 4 \cdot \frac23 + \frac12\right) \approx 0.69444\ldots
$$

This is impressively close to our calculator's estimate of 0.693147. (Our calculator uses more than two intervals!)

The accuracy of Simpson's rule is proportional to $\Delta x^4$. In this example, that means that if we'd used 10 intervals, the error would be about $10^{-4}$; we'd have four-digit accuracy. The calculation isn't even particularly difficult — it's possible to do it by hand. The other rules for numerical approximation aren't as accurate.

The reason Simpson's rule is more accurate is that it matches a parabola to the curve rather than a straight line. Simpson's rule gives the exact area beneath the graphs of functions of degree two or less (parabolas and straight lines), while the other methods are only exact for functions whose graphs are linear.

Oddly, Simpson's rule also gives the exact area under the curve for cubic curves, which explains why the error is comparable to the fourth power of $\Delta x$.

However, Simpson's rule does have problems if the derivative is unbounded (e.g. near 0 for the function $f(x) = \frac1x$) or if the graph is not "smooth" enough.

## Clip 3: Numerical Integration Study Tips

How can we remember the formulas for the trapezoidal rule and Simpson's rule to use on the exam? How can we know if we've remembered the formulas correctly?

Instead of memorizing the entire formula, you might memorize a very simple case:

$$
f(x) = 1,
$$

and reconstitute the complete formula from that. The formula for $f(x) = 1$ is easy to check — if the area under the curve doesn't come out to $b - a$, you're doing it wrong.

Consider the formula for the trapezoid rule:

$$
\text{area} \approx \Delta x\left(\frac12y_0 + y_1 + \cdots + y_{n-1} + \frac12y_n\right).
$$

If the function is $f(x) = 1$, then $y_i = 1$ for each value of $i$:

$$
\Delta x\Bigl(\frac12 + \underbrace{1 + 1 + \cdots + 1}_{n - 1 \text{ terms}} + \frac12\Bigr) = \Delta x\left(\frac12 + (n - 1) + \frac12\right) = \Delta x \cdot n = \frac{b - a}{n} \cdot n = b - a = \int_a^b 1\,dx.
$$

You can do the same thing with Simpson's rule. (Try it: with $\frac{\Delta x}{3}(1 + 4 + 2 + 4 + \cdots + 4 + 1)$, the sum inside the parentheses is $3n$.)
