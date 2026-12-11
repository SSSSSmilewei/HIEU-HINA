# Exam 3: Problems and Solutions

> This page contains an exam of MIT OpenCourseWare 18.01SC together with the official solutions; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0.

**Suggested way to take it**: set aside a full 50 minutes, work through all six problems without looking at the notes as if it were the real exam, then unfold the solutions and compare.

## Problem 1

Find the area between the curves $x = y^2 - 4y$ and $x = 2y - y^2$.

<details>
<summary>Solution</summary>

Let $f(y) = y^2 - 4y = y(y - 4)$. Then $f(y) = 0$ when $y = 0$ or $y = 4$.

Let $g(y) = 2y - y^2 = y(2 - y)$. Then $g(y) = 0$ when $y = 0$ or $y = 2$.

> Figure: with $y$ on the horizontal axis and $x$ on the vertical axis, both parabolas pass through the origin; $x = 2y - y^2$ arches upward and returns to the axis at $y = 2$, while $x = y^2 - 4y$ bends downward; they intersect again at $y = 3$. The region between them is shaded.

The graphs of $f$ and $g$ intersect at $(0, 0)$ and at one more point. To find it:

$$
f(y) = g(y) \;\Longrightarrow\; y^2 - 4y = 2y - y^2 \;\Longrightarrow\; 2y^2 - 6y = 0 \;\Longrightarrow\; 2y(y - 3) = 0.
$$

The graphs intersect at $y = 0$ and $y = 3$. At $y = 3$, $f(y) = -3$, so the second intersection point is $(x, y) = (-3, 3)$. (You can check by computing $g(3)$.)

On the interval between the two intersections, $g(y) > f(y)$. The distance between the two graphs is

$$
g(y) - f(y) = (2y - y^2) - (y^2 - 4y) = 6y - 2y^2.
$$

The area between the two graphs is

$$
\int_0^3 (6y - 2y^2)\,dy = \left[3y^2 - \frac23y^3\right]_0^3 = \left(3 \cdot 3^2 - \frac23 \cdot 3^3\right) - 0 = 27 - 18 = 9.
$$

</details>

## Problem 2

Find the volume of the solid obtained by rotating the region bounded by the curve $y = e^x$, the line $y = 2$ and the line $x = 0$ about the line $y = -1$. Only set up the integral representing the volume; you do not have to evaluate it.

<details>
<summary>Solution</summary>

> Figure: the region lies between $x = 0$ and $x = \ln 2$, above the curve $y = e^x$ and below the line $y = 2$; the axis of rotation $y = -1$ is drawn as a dashed line.

**Washer method** (vertical strips, integrating with respect to $x$): the outer radius is $2 - (-1) = 3$ and the inner radius is $e^x - (-1) = 1 + e^x$, so

$$
\int_0^{\ln 2} \pi\left(3^2 - (1 + e^x)^2\right)dx.
$$

**Shell method** (horizontal strips, integrating with respect to $y$): $y$ runs from 1 to 2, each strip has length $x = \ln y$, and its distance from the axis of rotation is $y + 1$, so

$$
\int_1^2 2\pi(y + 1)\ln y\,dy.
$$

Either integral is an acceptable answer.

</details>

## Problem 3

Evaluate the following.

(a)

$$
\lim_{n \to \infty}\sum_{i=1}^n \left(1 + i \cdot \frac3n\right)^2\frac3n
$$

(b) The continuous function $f$ satisfies

$$
x\sin\pi x = \int_0^{x^2} f(t)\,dt,
$$

Find $f(4)$.

<details>
<summary>Solution</summary>

**(a)** Idea: recognize the sum as a Riemann sum and evaluate it as an integral.

Divide the interval $[0, 3]$ into $n$ pieces and take the function $f(x) = (1 + x)^2$. The right-hand Riemann sum is

$$
\sum_{i=1}^n \left(1 + i\frac3n\right)^2\frac3n.
$$

So

$$
\lim_{n \to \infty}\sum_{i=1}^n \left(1 + i\frac3n\right)^2\frac3n = \int_0^3 (1 + x)^2\,dx = \int_0^3 (1 + 2x + x^2)\,dx = \left[x + x^2 + \frac13x^3\right]_0^3 = (3 + 9 + 9) - 0 = 21.
$$

**(b)** Idea: use the Fundamental Theorem of Calculus.

$$
\begin{aligned}
\frac{d}{dx}(x\sin\pi x) &= \frac{d}{dx}\int_0^{x^2} f(t)\,dt \\
\Longrightarrow\quad \sin\pi x + \pi x\cos\pi x &= f(x^2) \cdot 2x \\
\Longrightarrow\quad f(x^2) &= \frac{1}{2x}\sin\pi x + \frac{1}{2x}\pi x\cos\pi x \\
\Longrightarrow\quad f(4) = f(2^2) &= \frac{1}{2 \cdot 2}\sin 2\pi + \frac\pi2\cos 2\pi = \frac\pi2.
\end{aligned}
$$

</details>

## Problem 4

(a) Find the centroid (i.e., the center of mass, assuming uniform density) of a right triangle with height $h$ and base $r$. For a planar region of uniform density, the coordinates of the center of mass are given by the weighted averages:

$$
\left(\frac{\int xf(x)\,dx}{\int f(x)\,dx},\ \frac{\int yg(y)\,dy}{\int g(y)\,dy}\right).
$$

(b) Pappus's theorem says that the volume of the solid obtained by rotating a region is equal to the area of the region times the distance traveled by the centroid. Use Pappus's theorem and your answer to part (a) to find the volume of a cone with height $h$ and base radius $r$.

<details>
<summary>Solution</summary>

**(a)**

> Figure: a right triangle with the right-angle vertex at the origin, one leg along the horizontal axis from 0 to $r$, and the other along the vertical axis from 0 to $h$.

Note that the hypotenuse of the triangle lies on the line $y = h - \frac hrx$.

You may know from the exercises that the centroid is at $\left(\frac r3, \frac h3\right)$.

If not, the $x$- and $y$-coordinates of the centroid have to be computed separately. The formula for the $x$-coordinate of the centroid is essentially

$$
\frac{\int xf(x)\,dx}{\int f(x)\,dx}.
$$

Here the numerator of this expression is

$$
\int_0^r x\left(h - \frac hrx\right)dx = \int_0^r \left(hx - \frac hrx^2\right)dx = \left[\frac h2x^2 - \frac{h}{3r}x^3\right]_0^r = \left(\frac h2r^2 - \frac{h}{3r}r^3\right) - 0 = \frac h6r^2.
$$

The denominator is just the area of the triangle, $\frac12rh$. So the $x$-coordinate of the centroid is

$$
\frac{hr^2/6}{hr/2} = \frac r3.
$$

For the $y$-coordinate, note that the hypotenuse lies on the line $x = r - \frac rhy$, so the numerator is

$$
\int_0^h y\left(r - \frac rhy\right)dy = \int_0^h \left(ry - \frac rhy^2\right)dy = \left[\frac r2y^2 - \frac{r}{3h}y^3\right]_0^h = \left(\frac r2h^2 - \frac{r}{3h}h^3\right) - 0 = \frac r6h^2.
$$

Dividing by the area of the triangle, the $y$-coordinate of the centroid is

$$
\frac{rh^2/6}{hr/2} = \frac h3.
$$

So the centroid of the right triangle with height $h$ and base $r$ shown in the figure is at $\left(\dfrac r3, \dfrac h3\right)$.

(*Translator's note: in the original, the axes of the figure are labeled $y$ and $x$ the other way around, and the text first states the centroid as $(h/3, r/3)$, which is inconsistent with the computation that follows. According to the computation, the horizontal axis is $x$ (from 0 to $r$) and the vertical axis is $y$ (from 0 to $h$), so the centroid is $(r/3, h/3)$; the translation follows this convention throughout. The original also says the weight function is "the moment of inertia," which is inaccurate: the weight function here is the height (or width) of the region at each $x$ (or $y$); that phrase has been removed from the problem statement.*)

**(b)** Rotating the triangle above about the $y$-axis (the vertical axis) gives a cone with height $h$ and base radius $r$. The area of the rotated region is $\frac12rh$. The centroid is at distance $r/3$ from the $y$-axis, so the distance traveled in one full revolution is $2\pi r/3$.

Therefore, by Pappus's theorem, the volume of the cone is

$$
\frac12rh \cdot 2\pi\frac r3 = \frac{\pi r^2h}{3}.
$$

</details>

## Problem 5

Given the definite integral

$$
\int_a^b f(x)\,dx,
$$

let $T_n$ be the **trapezoid** approximation with $n$ subintervals, $M_n$ the **midpoint** approximation with $n$ subintervals, and $S_{2n}$ the **Simpson's rule** approximation with $2n$ subintervals. Prove that

$$
\frac13T_n + \frac23M_n = S_{2n}.
$$

<details>
<summary>Solution</summary>

Divide the interval $[a, b]$ into $2n$ subintervals. Let $x_0 = a$, $x_{2n} = b$, $x_i = a + \dfrac{(b - a)i}{2n}$. Then

$$
\begin{aligned}
T_n &= \frac{b - a}{2n}\left(f(x_0) + f(x_{2n}) + 2\sum_{i=1}^{n-1} f(x_{2i})\right), \\
M_n &= \frac{b - a}{n}\left(\sum_{i=1}^n f(x_{2i-1})\right), \\
S_{2n} &= \frac{b - a}{6n}\bigl(f(x_0) + 4f(x_1) + 2f(x_2) + 4f(x_3) + 2f(x_4) + \cdots + 4f(x_{2n-1}) + f(x_{2n})\bigr) \\
&= \frac{b - a}{6n}\left(f(x_0) + f(x_{2n}) + 4\sum_{i=1}^n f(x_{2i-1}) + 2\sum_{i=1}^{n-1} f(x_{2i})\right).
\end{aligned}
$$

Therefore

$$
\frac13T_n + \frac23M_n = \frac13T_n + \frac46M_n = \frac{b - a}{6n}\left(f(x_0) + f(x_{2n}) + 2\sum_{i=1}^{n-1} f(x_{2i}) + 4\sum_{i=1}^n f(x_{2i-1})\right) = S_{2n}.
$$

(*Translator's note: in the original, the last term of the expansion of $S_{2n}$ was printed as $x_{2n}$ instead of $f(x_{2n})$; corrected here.*)

</details>

## Problem 6

A tank contains 1000 liters of brine in which 15 kilograms of salt are dissolved. Pure water flows into the top of the tank at a constant rate of 10 liters per minute. The mixture is kept thoroughly mixed and flows out of the bottom at the same rate, so the volume of liquid in the tank is constant.

(a) Write a differential equation for the rate at which salt leaves the tank.

(b) Solve the differential equation to find an expression for the amount of salt (in kilograms) in the mixture at time $t$.

(c) How long does it take for the amount of salt in the brine to drop to half its original value? (You are given $\ln 2 \approx 0.693$.)

<details>
<summary>Solution</summary>

**(a)** Let $s(t)$ be the amount of salt, in kilograms, at time $t$. Then

$$
\frac{ds}{dt} = -10 \text{ L/min} \cdot \frac{s(t)}{1000}\,\frac{\text{kg}}{\text{L}} = -\frac{s(t)}{100} \text{ kg/min}.
$$

**(b)** Separate variables:

$$
\frac{ds}{s(t)} = -\frac{1}{100}\,dt.
$$

Now integrate:

$$
\ln(s(t)) = -\frac{1}{100}t + c.
$$

To remove the logarithm, exponentiate both sides and let $k = e^c$:

$$
\ln(s(t)) = -\frac{1}{100}t + c \;\Longrightarrow\; e^{\ln(s(t))} = e^{-\frac{1}{100}t + c} \;\Longrightarrow\; s(t) = e^{-\frac{1}{100}t}e^c \;\Longrightarrow\; s(t) = ke^{-\frac{1}{100}t}.
$$

We are given $s(0) = 15$, so $k = 15$. Therefore

$$
\boxed{s(t) = 15e^{-\frac{1}{100}t}}.
$$

**(c)** We need

$$
e^{-\frac{1}{100}t} = \frac12 \;\Longrightarrow\; \ln\left(e^{-\frac{1}{100}t}\right) = \ln\left(\frac12\right) \;\Longrightarrow\; -\frac{1}{100}t = -\ln 2 \;\Longrightarrow\; t = 100 \cdot \ln 2 \approx \boxed{69.3 \text{ minutes}}.
$$

</details>
