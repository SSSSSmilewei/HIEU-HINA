# Integrals and Averages

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Average Value

You already know how to take the average of a finite set of numbers:

$$
\frac{a_1 + a_2}{2} \qquad\text{or}\qquad \frac{a_1 + a_2 + a_3}{3}.
$$

If we want to find the average value of a function $y = f(x)$ on an interval, we can average several values of that function:

$$
\text{average value} \approx \frac{y_1 + y_2 + \cdots + y_n}{n}.
$$

As was mentioned previously, if we let the number of values $n$ approach infinity we get

$$
\text{continuous average} = \frac{1}{b - a}\int_a^b f(x)\,dx = \operatorname{Ave}(f).
$$

> Figure 1: The curve $y = f(x)$ on $a \le x \le b$.

Why does this describe the average value of $f(x)$? Imagine that you have $n + 1$ equally spaced points $a = x_0 < x_1 < x_2 < \cdots < x_n = b$. The distance between each pair of points is $\Delta x = \dfrac{b - a}{n}$. Let $y_0 = f(x_0)$, $y_1 = f(x_1)$, ... $y_n = f(x_n)$.

Then the Riemann sum approximating the area under the curve is

$$
(y_1 + y_2 + \cdots + y_n)\Delta x.
$$

As $n$ approaches infinity this approaches the area under the curve, which is

$$
\int_a^b f(x)\,dx.
$$

$$
\frac{1}{b - a}\int_a^b f(x)\,dx \approx \frac{1}{b - a}(y_1 + y_2 + \cdots + y_n)\Delta x = \frac{1}{b - a}(y_1 + y_2 + \cdots + y_n)\frac{b - a}{n} = \frac{y_1 + y_2 + \cdots + y_n}{n},
$$

so

$$
\frac{1}{b - a}\int_a^b f(x)\,dx \approx \frac{y_1 + y_2 + \cdots + y_n}{n}.
$$

The only difference between the average value and the integral (area under the curve) is that we're dividing by the length of the interval.

**Example:** Find the average value of $f(x) = c$ on the interval $[a, b]$, where $a$, $b$ and $c$ are arbitrary constants.

$$
\frac{1}{b - a}\int_a^b c\,dx = \frac{1}{b - a} \cdot (\text{a } (b - a) \times c \text{ rectangle}) = \frac{1}{b - a} \cdot (b - a) \cdot c = c.
$$

If the value of $f(x)$ is always $c$, then the average value of $f(x)$ had better be $c$. This confirms that our formula for the average value of a function works, and in particular it confirms that $\dfrac{1}{b - a}$ is the correct normalizing factor. In this case our Riemann sum becomes

$$
\frac{y_1 + y_2 + \cdots + y_n}{n} = \frac{\overbrace{c + c + \cdots + c}^{n \text{ terms}}}{n} = \frac{nc}{n} = c,
$$

and we see why we needed the $n$ in the denominator.

## Clip 2: Average Height (3 min)

Find the average height of a point on a unit semicircle.

> Figure 1: The unit semicircle (of area $\pi/2$) and an interval of width $dx$.

Here $f(x) = \sqrt{1 - x^2}$, $-1 \le x \le 1$, so $a = -1$ and $b = 1$. The average value of $f(x)$ is

$$
\operatorname{Avg}(f) = \frac{1}{b - a}\int_a^b f(x)\,dx = \frac12\int_{-1}^1 \sqrt{1 - x^2}\,dx = \frac12(\text{area of the unit semicircle}) = \frac12\left(\frac\pi2\right) = \frac\pi4.
$$

(We will eventually learn how to find the antiderivative of $\sqrt{1 - x^2}$ in the unit on techniques of integration.)

## Clip 3: Average Height with Respect to Arc Length

Find the average height of a point on a unit semicircle with respect to the arc length $\theta$.

When taking averages, it's extremely important to specify the variable with respect to which the average is taking place. The answer may be different depending on the variable!

> Figure 1: Equal arc lengths correspond to different distances on the $x$-axis (different weighting).

As you can see from Figure 1, equal distances along the arc of the semicircle overshadow different lengths on the $x$-axis. Taking the average with respect to $\theta$ will weight the lower parts of the semicircle more heavily than the higher ones. We expect the average with respect to arc length to be less than $\dfrac\pi4$.

The average is still given by $\dfrac{1}{b - a}\displaystyle\int_a^b f(\theta)\,d\theta$. This time, $a = 0$ and $b = \pi$. The integrand is $y = \sin\theta$, which is the height of the semicircle in terms of $\theta$. So our average height is

$$
\frac{1}{b - a}\int_a^b f(\theta)\,d\theta = \frac1\pi\int_0^\pi \sin\theta\,d\theta = \frac1\pi(-\cos\theta)\Big|_0^\pi = \frac1\pi(-\cos\pi - (-\cos 0)) = \frac2\pi.
$$

Let's see if we can check our work. The average height with respect to arc length is $\dfrac2\pi$. The average height with respect to horizontal distance is $\dfrac\pi4$. Points on the semicircle with lower height "count for more" in the computation with respect to arc length, so we'd expect a lower average. This does turn out to be the case because

$$
\frac2\pi < \frac\pi4 \iff 8 < \pi^2.
$$

Since $\pi^2 > 9$, we have reason to believe we've found the right answer.

**Question:** How do we interpret the result of the average with respect to arc length?

**Answer:** One way of thinking of it anticipates our next subject, which is probability. Suppose you picked a point at random along the base of the semicircle (with equal likelihood between $-1$ and 1) and checked the height above that point. The expected value of that height is given by the first calculation: $\dfrac\pi4$.

The second calculation tells you the expected value of the height of a point picked at random on the **arc** of the semicircle, if you were equally likely to pick any point on the semicircle.

Those two average heights are different because distance along the semicircle is different from distance along the $x$-axis.

**Question:** Shouldn't the average with respect to arc length have a bigger value because the arc length is longer?

**Answer:** Averages never work that way; when we multiply by $\dfrac{1}{b - a}$ we are dividing by the total length.

However, the average of a constant is that same constant regardless of what variable we use, because we compensate by dividing by $b - a$. The difference between an integral and an average is that we're dividing by that total.
