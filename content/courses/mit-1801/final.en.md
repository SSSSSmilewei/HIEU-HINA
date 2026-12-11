# Final Exam: Problems and Solutions

> This page contains an exam of MIT OpenCourseWare 18.01SC together with the official solutions; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0.

**Suggested way to take it**: set aside a full 3 hours, work through all 14 problems (Problem 15 is a bonus) without looking at the notes as if it were the real exam, then unfold the solutions and compare.

## Problem 1

Differentiate the following:

(a) $f'(x)$, where $f(x) = x^3e^x$;

(b) $f^{(7)}(x)$, the seventh derivative of $f$, where $f(x) = \sin(2x)$.

<details>
<summary>Solution</summary>

**(a)** By the product rule,

$$
(x^3e^x)' = 3x^2e^x + x^3e^x = e^x(3x^2 + x^3).
$$

**(b)** If $f(x) = \sin(2x)$, then $f^{(7)}(x) = -128\cos(2x)$, because

$$
\begin{aligned}
f^{(1)}(x) &= 2\cos(2x), & f^{(2)}(x) &= -4\sin(2x), & f^{(3)}(x) &= -8\cos(2x), & f^{(4)}(x) &= 16\sin(2x), \\
f^{(5)}(x) &= 32\cos(2x), & f^{(6)}(x) &= -64\sin(2x), & f^{(7)}(x) &= -128\cos(2x).
\end{aligned}
$$

</details>

## Problem 2

(a) Find the tangent line to $y = 3x^2 - 5x + 2$ at $x = 2$. Write your answer in the form $y = mx + b$, where $m$ is the slope and $b$ is the $y$-intercept.

(b) Prove that the curve implicitly defined by the equation

$$
xy^3 + x^3y = 4
$$

has no horizontal tangent line.

<details>
<summary>Solution</summary>

**(a)** The tangent line to $y = 3x^2 - 5x + 2$ at $x = 2$ has slope equal to the slope of the curve at $x = 2$ and passes through the point $(2, 4)$.

The slope of the tangent line is $y'(2) = 6x - 5 = 6(2) - 5 = 7 = m$.

Use the slope and the known point to find the $y$-intercept $b$ of the tangent line: $\dfrac{4 - b}{2 - 0} = 7 \Rightarrow b = -10$.

So the tangent line is

$$
y = mx + b = 7x - 10.
$$

**(b)** If the curve had a horizontal tangent line, then at some point the first derivative of $y$ with respect to $x$ would equal zero.

Differentiate the equation $xy^3 + x^3y = 4$:

$$
y^3 + x(3y^2)y' + 3x^2y + y'x^3 = 0 \;\Longrightarrow\; y'(3xy^2 + x^3) = -y^3 - 3x^2y.
$$

If $y'$ were equal to 0, then $-y^3 - 3x^2y = 0$. This holds if both $x$ and $y$ are zero, or if $y^3 = -3x^2y$ with $x$ and $y$ nonzero.

The first case is impossible, because $xy^3 + x^3y = 4$ cannot hold when both $x$ and $y$ are zero.

The second case is also impossible: $y^3 = -3x^2y \Rightarrow y^2 = -3x^2$ (in this case $y$ is nonzero, so we can divide by $y$); the left side is nonnegative, while the right side is negative when $x \ne 0$, so they cannot be equal. (If $x = 0$, then $y = 0$, which is the first case again.)

Therefore $y'$ is never zero, and the curve defined by $xy^3 + x^3y = 4$ has no horizontal tangent line.

</details>

## Problem 3

(a) Compute $\dfrac{d}{dx}\left(\dfrac{x}{x + 1}\right)$ from the **definition** of the derivative.

(b) Evaluate the limit

$$
\lim_{x \to \sqrt3} \frac{\tan^{-1}(x) - \pi/3}{x - \sqrt3},
$$

where, as usual, $\tan^{-1}(x)$ denotes the inverse tangent function.

<details>
<summary>Solution</summary>

**(a)**

$$
\begin{aligned}
\frac{d}{dx}\left(\frac{x}{x + 1}\right) &= \lim_{t \to x} \frac{f(t) - f(x)}{t - x} = \lim_{t \to x} \frac{\frac{t}{t + 1} - \frac{x}{x + 1}}{t - x} = \lim_{t \to x} \frac{t(x + 1) - x(t + 1)}{(t - x)(t + 1)(x + 1)} \\
&= \lim_{t \to x} \frac{tx + t - tx - x}{(t - x)(t + 1)(x + 1)} = \lim_{t \to x} \frac{t - x}{(t - x)(t + 1)(x + 1)} = \lim_{t \to x} \frac{1}{(t + 1)(x + 1)} = \frac{1}{(x + 1)^2}.
\end{aligned}
$$

**(b)** As $x \to \sqrt3$, the numerator becomes $\pi/3 - \pi/3 = 0$, and the denominator also tends to zero, so we may apply L'Hospital's rule:

$$
\lim_{x \to \sqrt3} \frac{(\tan^{-1}(x) - \pi/3)'}{(x - \sqrt3)'} = \lim_{x \to \sqrt3} \frac{1/(1 + x^2)}{1} = \frac{1}{1 + (\sqrt3)^2} = \frac14.
$$

(You can also view this as the definition of the derivative of $\tan^{-1}x$ at $x = \sqrt3$.)

</details>

## Problem 4

Sketch the graph of the function

$$
y = \frac{x}{x^2 + 1}
$$

Be sure to describe in words all local maxima and minima, the intervals on which the function increases and decreases, the inflection points, any symmetry, and any vertical or horizontal asymptotes (if these features are present).

<details>
<summary>Solution</summary>

$y' = \dfrac{1 - x^2}{(x^2 + 1)^2}$, $y'' = \dfrac{2x(x^2 - 3)}{(x^2 + 1)^3}$. The function $y = \dfrac{x}{x^2 + 1}$ has the following properties:

- a local maximum at $x = 1$ ($y' = 0$, $y'' < 0$), with $y(1) = \frac12$;
- a local minimum at $x = -1$ ($y' = 0$, $y'' > 0$), with $y(-1) = -\frac12$;
- the function is increasing for $|x| < 1$ ($y' > 0$);
- the function is decreasing for $|x| > 1$ ($y' < 0$);
- inflection points ($y'' = 0$) at $x = 0, \pm\sqrt3$;
- the graph is symmetric about the origin (the function is odd);
- horizontal asymptote $\displaystyle\lim_{x \to \pm\infty} \frac{x}{x^2 + 1} = 0$, i.e. the line $y = 0$;
- no vertical asymptote.

> Figure: the curve passes through the origin; coming from the left just below the $x$-axis, it bottoms out at $x = -1$ at the height $-\frac12$, rises through the origin to its highest point $\frac12$ at $x = 1$, then gradually falls back toward the $x$-axis as it continues to the right.

</details>

## Problem 5

A poster is being designed. The printed text occupies an area of 50 square inches, with margins of 4 inches at the top and bottom and 2 inches on each side. Find the dimensions of the poster that use the least paper. (Be sure to explain why the dimensions you find actually give a minimum.)

<details>
<summary>Solution</summary>

> Figure: a poster with a printed region of width $x$ and height $y$ in the middle, with margins of 2 inches on the left and right and 4 inches at the top and bottom.

The printed text has area 50 square inches, so $xy = 50$, and the total area of the poster is $(x + 4)(y + 8)$. To use the least paper, we minimize the total area of the poster.

$$
(x + 4)(y + 8) = xy + 4y + 8x + 32 = 82 + 4y + 8x,
$$

using the fact that $xy = 50$.

Substituting $y = 50/x$, the area equals

$$
82 + \frac{4(50)}{x} + 8x.
$$

To minimize it, set its first derivative with respect to $x$ equal to zero:

$$
-\frac{200}{x^2} + 8 = 0 \;\Longrightarrow\; x^2 = 25 \;\Longrightarrow\; x = 5,
$$

We keep only the positive root, since $x$ is a physical quantity.

Differentiate $-\dfrac{200}{x^2} + 8$ (that is, take the second derivative of the area), getting $\dfrac{400}{x^3}$, to check that $x = 5$ gives a minimum. Since it is positive at $x = 5$, this point indeed corresponds to a minimum.

If $x = 5$, then from $xy = 50$ we get $y = 10$. So the poster using the least paper is $x + 4 = 9$ inches wide and $y + 8 = 18$ inches tall.

</details>

## Problem 6

A highway patrol plane flies 1 mile above a long, straight road at a constant ground speed of 120 miles per hour. Using radar, the pilot spots a car. The car is 1.5 miles from the plane, and this distance is decreasing at a rate of 136 miles per hour. How fast is the car traveling along the road? (Hint: you may give an exact answer, or use $\sqrt5 \approx 2.2$.)

<details>
<summary>Solution</summary>

Let $y$ be the total distance from the plane to the car, and let $x$ be the horizontal distance between them. The problem asks for the speed $dc/dt$ of the car.

By the Pythagorean theorem, $y = \sqrt{x^2 + 1}$, since the plane is 1 mile above the road. The rate of change $dx/dt$ of the distance is the result of the relative motion of the plane and the car; the plane moves at 120 miles per hour relative to the ground, so the car's speed is the difference between $|dx/dt|$ and 120. Also, since $y = 3/2$ at $t = 0$, at that moment $x = \sqrt{y^2 - 1} = \sqrt{5/4} = \dfrac{\sqrt5}{2}$.

So

$$
\frac{dy}{dt} = \frac12(x^2 + 1)^{-1/2}(2x)\frac{dx}{dt} = -136,
$$

Substituting $x = \dfrac{\sqrt5}{2}$ (at which point $\sqrt{x^2 + 1} = \frac32$) gives

$$
\frac{dx}{dt} = -136 \cdot \frac{3}{\sqrt5} = -\frac{408}{\sqrt5} \approx -\frac{408}{2.2}.
$$

From this we can find the speed of the car:

$$
\frac{dc}{dt} = \frac{408}{\sqrt5} - 120 \approx \frac{408}{2.2} - 120 \approx 65.5 \text{ mph}.
$$

(Note added on this site: with the more accurate value $\sqrt5 \approx 2.236$, $\frac{408}{\sqrt5} - 120 \approx 62.5$ miles per hour; 65.5 is the approximation obtained with the $\sqrt5 \approx 2.2$ that the problem allows.)

</details>

## Problem 7

Evaluate the following limits:

(a)

$$
\lim_{n \to \infty} \sum_{i=1}^n \left(\sqrt{1 + \frac{2i}{n}}\right)\frac2n
$$

(b)

$$
\lim_{h \to 0} \frac1h\int_2^{2+h} \sin(x^2)\,dx
$$

<details>
<summary>Solution</summary>

**(a)** This is the right-hand Riemann sum for $\sqrt{1 + x}$ on $[0, 2]$:

$$
\lim_{n \to \infty} \sum_{i=1}^n \sqrt{1 + \frac{2i}{n}}\,\frac2n = \int_0^2 \sqrt{1 + x}\,dx = \frac23(1 + x)^{3/2}\Big|_0^2 = \frac23(3)^{3/2} - \frac23 = 2\sqrt3 - \frac23.
$$

**(b)**

$$
\lim_{h \to 0} \frac1h\int_2^{2+h} \sin(x^2)\,dx = \lim_{h \to 0} \frac{\int_2^{2+h} \sin(x^2)\,dx}{h}.
$$

By L'Hospital's rule (and the Second Fundamental Theorem of Calculus), it equals

$$
\lim_{h \to 0} \sin\bigl((2 + h)^2\bigr) = \sin(4).
$$

</details>

## Problem 8

Evaluate the following definite integrals:

(a) $\displaystyle\int_0^{\pi/4} \tan x\sec^2x\,dx$

(b) $\displaystyle\int_1^2 x\ln x\,dx$

<details>
<summary>Solution</summary>

**(a)**

$$
\int_0^{\pi/4} \tan x\sec^2x\,dx = \int_0^{\pi/4} \left(\frac{\sin x}{\cos x}\right)\frac{1}{\cos^2x}\,dx = \int_0^{\pi/4} \frac{\sin x}{\cos^3x}\,dx.
$$

Let $u = \cos x$; then $\dfrac{du}{dx} = -\sin x$. Substituting into the integral:

$$
-\int_{x=0}^{x=\pi/4} \frac{du}{u^3} = \frac12\cos(x)^{-2}\Big|_0^{\pi/4} = \frac12\left(\cos(\pi/4)^{-2} - 1\right) = \frac12.
$$

(You could also let $u = \tan x$ directly: $\int_0^1 u\,du = \frac12$.)

**(b)** Integrate by parts:

$$
\int_1^2 x\ln x\,dx = \frac12x^2\ln x\Big|_1^2 - \int_1^2 \frac12x\,dx = \frac12(4)\ln 2 - \frac12\ln 1 - \frac14x^2\Big|_1^2 = 2\ln 2 - \frac34.
$$

</details>

## Problem 9

Evaluate the indefinite integral

$$
\int \frac{x^2\,dx}{\sqrt{9 - x^2}}.
$$

<details>
<summary>Solution</summary>

Use the inverse trigonometric substitution $x = 3\sin\theta$, so $dx = 3\cos\theta\,d\theta$; the integral becomes

$$
\int \frac{9\sin^2\theta(3\cos\theta\,d\theta)}{\sqrt{9 - 9\sin^2\theta}} = 9\int \sin^2\theta\,d\theta.
$$

Now use the double-angle formula $\sin^2\theta = \frac12(1 - \cos 2\theta)$ to get

$$
\frac92\int (1 - \cos 2\theta)\,d\theta.
$$

Evaluate the integral:

$$
\frac92\theta - \frac94\sin 2\theta + C,
$$

where $C$ is the constant of integration. Substituting $x$ back in ($\sin 2\theta = 2\sin\theta\cos\theta = 2 \cdot \frac x3 \cdot \frac{\sqrt{9 - x^2}}{3}$):

$$
\int \frac{x^2\,dx}{\sqrt{9 - x^2}} = \frac92\sin^{-1}\left(\frac x3\right) - \frac12x\sqrt{9 - x^2} + C.
$$

</details>

## Problem 10

The disk bounded by the circle $x^2 + y^2 = a^2$ is rotated about the $y$-axis to form a sphere. Then a hole of diameter $a$ is drilled through the sphere along the $y$-axis (from the north pole to the south pole, like a cored apple). Find the volume of the "cored" sphere. (Hint: sketch the two-dimensional region being rotated and label its pieces to help set up the integral.)

<details>
<summary>Solution</summary>

In general, the volume of the solid obtained by rotating a region about the $y$-axis can be found by the method of shells:

$$
V = 2\pi\int_a^b x\,h(x)\,dx,
$$

where $h(x)$ is the height of the region at $x$.

> Figure: the region to be rotated: the part between the upper semicircle $y = \sqrt{a^2 - x^2}$ and the lower semicircle $y = -\sqrt{a^2 - x^2}$, between $x = a/2$ and $x = a$.

Apply this formula to the region bounded by $\sqrt{a^2 - x^2}$, $-\sqrt{a^2 - x^2}$, $x = a$ and $x = a/2$; the height is $2\sqrt{a^2 - x^2}$, giving

$$
V = 2\pi\int_{a/2}^a x \cdot 2\sqrt{a^2 - x^2}\,dx.
$$

Substitute $u = x^2$, $du = 2x\,dx$:

$$
V = 2\pi\int_{x=a/2}^{x=a} \sqrt{a^2 - u}\,du = 2\pi\left[-\frac23(a^2 - u)^{3/2}\right]_{x=a/2}^{x=a}.
$$

Replacing $u$ by $x^2$ again:

$$
V = -\frac{4\pi}{3}(a^2 - x^2)^{3/2}\Big|_{a/2}^a = -\frac{4\pi}{3}\left(0 - \left(a^2 - (a/2)^2\right)^{3/2}\right) = \frac{4\pi}{3}\left(\frac{3a^2}{4}\right)^{3/2} = \frac{\sqrt3\pi a^3}{2}.
$$

</details>

## Problem 11

The following integral has no elementary antiderivative:

$$
\int_1^5 \frac{e^x}{x}\,dx.
$$

Estimate this definite integral using the trapezoid rule with two trapezoids and the values in the table below (accurate to one decimal place).

| $x$ | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| $e^x/x$ | 2.7 | 3.7 | 6.7 | 13.6 | 29.7 |

(Hint: it may help to sketch roughly the area under the curve being estimated and split it into two trapezoids.)

<details>
<summary>Solution</summary>

Let $y(x) = \dfrac{e^x}{x}$. Using two trapezoids, the picture looks roughly like this:

> Figure: the interval from $x = 1$ to $x = 5$ is split into two trapezoids ($[1, 3]$ and $[3, 5]$); each trapezoid is further split into a rectangle below (regions I and II) and a triangle above (regions III and IV).

The areas of the regions are:

- region I: $(3 - 1)y(1) = 2y(1) = 2(2.7) = 5.4$;
- region II: $(5 - 3)y(3) = 2y(3) = 2(6.7) = 13.4$;
- region III: $0.5(3 - 1)(y(3) - y(1)) = y(3) - y(1) = 6.7 - 2.7 = 4$;
- region IV: $0.5(5 - 3)(y(5) - y(3)) = y(5) - y(3) = 29.7 - 6.7 = 23$.

So the total area is 45.8. (Equivalently, the trapezoid rule gives $\frac22(2.7 + 2 \cdot 6.7 + 29.7) = 45.8$.)

</details>

## Problem 12

Radium-226 decays at a rate (denoted $dm/dt$) proportional to the amount $m$ of radium present at time $t$. Suppose there are 100 milligrams of radium at time $t = 0$.

(a) The half-life of radium-226 is about 1600 years (the half-life is the time it takes for half the mass to decay away). By solving a differential equation, find a formula for the amount of radium remaining after $t$ years.

(b) Find the amount of radium remaining after 1000 years. Simplify your answer using $2^{-10/16} \approx 0.65$.

<details>
<summary>Solution</summary>

**(a)** The decay rate $dm/dt$ of radium-226 is proportional to the amount $m$ of radium at time $t$. So we can write

$$
\frac{dm}{dt} = Am,
$$

where $A$ is a constant. Rearranging the equation and integrating:

$$
\int \frac{dm}{m} = \int A\,dt \;\Longrightarrow\; \ln(m) = At + C' \;\Longrightarrow\; m = e^{At + C'} = e^{At}e^{C'} \;\Longrightarrow\; m = Ce^{At},
$$

where $C$ is a constant. Use the given information to find $A$ and $C$. First, there are 100 milligrams of radium at $t = 0$, so

$$
m(0) = C = 100 \text{ mg}.
$$

We also know that it takes 1600 years for $m$ to decrease by half. Therefore

$$
\frac{50}{100} = 0.5 = e^{1600A} \;\Longrightarrow\; \ln(0.5) = 1600A \;\Longrightarrow\; A = \frac{\ln(0.5)}{1600}.
$$

Finally,

$$
m = Ce^{At} = 100e^{(\ln(0.5)/1600)t} = 100\left(e^{\ln(0.5)}\right)^{t/1600} = 100(0.5)^{t/1600},
$$

where $t$ is measured in years and $m(t)$ in milligrams.

**(b)** At $t = 1000$ years, using the given approximation:

$$
m = 100(0.5)^{1000/1600} = 100(2)^{-10/16} \approx 100(0.65) = 65 \text{ mg}.
$$

</details>

## Problem 13

The **Cornu spiral** is defined by the parametric equations

$$
x = C(t) = \int_0^t \cos(\pi u^2/2)\,du, \qquad y = S(t) = \int_0^t \sin(\pi u^2/2)\,du
$$

That is, the parametric equations are given in terms of the Fresnel functions seen earlier in the course.

Find the arc length of this spiral from $t = 0$ to some fixed time $t = t_0$.

<details>
<summary>Solution</summary>

The arc length $S$ of a curve defined by parametric equations $x(t)$ and $y(t)$ is

$$
S = \int_a^b \sqrt{x'(t)^2 + y'(t)^2}\,dt.
$$

By the Second Fundamental Theorem of Calculus, their derivatives are

$$
x'(t) = \cos\left(\frac{\pi t^2}{2}\right), \qquad y'(t) = \sin\left(\frac{\pi t^2}{2}\right).
$$

Substituting $x'(t)$, $y'(t)$ and the appropriate limits into the arc length formula gives

$$
S = \int_0^{t_0} \sqrt{\cos^2(\pi t^2/2) + \sin^2(\pi t^2/2)}\,dt = \int_0^{t_0} dt = t\Big|_0^{t_0} = t_0.
$$

</details>

## Problem 14

(a) Find the Taylor series of $\ln(1 + x)$ at $a = 0$.

(b) Find the radius of convergence of this Taylor series.

(c) Approximate $\ln\frac32$ using the first two nonzero terms of the power series found in (a).

(d) Use the Taylor inequality to give an upper bound on the error of the approximation in (c).

<details>
<summary>Solution</summary>

**(a)** The Taylor series of a function $f(x)$ at $x = a$ is

$$
f(a) + \frac{f'(a)(x - a)}{1!} + \frac{f^{(2)}(a)(x - a)^2}{2!} + \frac{f^{(3)}(a)(x - a)^3}{3!} + \frac{f^{(4)}(a)(x - a)^4}{4!} + \cdots
$$

So the Taylor series of $\ln(1 + x)$ at $x = a$ is

$$
\ln(1 + a) + \frac{(1 + a)^{-1}(x - a)}{1!} + \frac{-(1 + a)^{-2}(x - a)^2}{2!} + \frac{2(1 + a)^{-3}(x - a)^3}{3!} + \frac{-(2)(3)(1 + a)^{-4}(x - a)^4}{4!} + \cdots
$$

Therefore the Taylor series of $\ln(1 + x)$ at $a = 0$ is

$$
\ln(1) + \frac{x}{1!} + \frac{-x^2}{2!} + \frac{2x^3}{3!} + \frac{-(2)(3)x^4}{4!} + \cdots = 0 + \frac x1 - \frac{x^2}{2} + \frac{x^3}{3} - \frac{x^4}{4} + \cdots = \sum_{n=1}^\infty (-1)^{n+1}\frac{x^n}{n}.
$$

**(b)** Use the ratio test:

$$
\left|\frac{(-1)^{n+2}x^{n+1}/(n + 1)}{(-1)^{n+1}x^n/n}\right| = |x|\frac{n}{n + 1} \to |x| \qquad (n \to \infty).
$$

So the series converges for $|x| < 1$ and diverges for $|x| > 1$; the radius of convergence is 1 (the interior of the interval of convergence is $-1 < x < 1$).

**(c)** $\ln(3/2) = \ln(1 + 0.5)$ can be approximated using the first two nonzero terms of the Taylor series from (a):

$$
\ln(1 + x) \approx \frac x1 - \frac{x^2}{2} = 0.5 - \frac{0.25}{2} = \frac38.
$$

**(d)** The error bound for the approximation in (c) comes from the Taylor inequality:

$$
|R_n(x)| \le M_n\frac{|x|^{n+1}}{(n + 1)!},
$$

where $x = 1/2$ and $n = 2$. Also,

$$
M_2 \ge |f^{(3)}(x)| = \frac{2}{(1 + x)^3}
$$

for all $|x| \le 1/2$; on this interval the maximum is attained at $x = -1/2$, giving $M_2 = 16$. Substituting these numbers into the formula above:

$$
|R_2(0.5)| \le 16\frac{(0.5)^3}{3!} = \frac13.
$$

(Note added on this site: in fact it suffices to estimate $f^{(3)}$ on $[0, \frac12]$ only, where $|f^{(3)}| \le 2$, and the error bound shrinks to $2 \cdot \frac{(0.5)^3}{3!} = \frac{1}{24} \approx 0.042$. The actual error is $\ln 1.5 - 0.375 \approx 0.0305$.)

</details>

## Problem 15 (Bonus)

(Bonus—attempt this problem only if you have finished the exam and still have time.)

Prove or disprove the following claim:

$$
\frac{x}{1 + x^2} < \tan^{-1}(x) < x \qquad \text{for all } x > 0.
$$

<details>
<summary>Solution</summary>

The claim is true. First we show that the derivatives of the three functions satisfy the inequality (for $x > 0$), and then integrate back:

$$
\frac{d}{dx}\left(\frac{x}{1 + x^2}\right) = \frac{1}{1 + x^2} - \frac{2x^2}{(1 + x^2)^2}, \qquad \frac{d}{dx}\tan^{-1}(x) = \frac{1}{1 + x^2}, \qquad \frac{d}{dx}(x) = 1.
$$

$$
\frac{1}{1 + x^2} - \frac{2x^2}{(1 + x^2)^2} < \frac{1}{1 + x^2} < 1 \qquad \text{for all } x > 0.
$$

Integrating from 0 to $t$ (all three functions vanish at 0):

$$
\int_0^t \left(\frac{1}{1 + x^2} - \frac{2x^2}{(1 + x^2)^2}\right)dx < \int_0^t \frac{1}{1 + x^2}\,dx < \int_0^t 1\,dx \qquad \text{for all } t > 0,
$$

$$
\Longrightarrow\quad \frac{t}{1 + t^2} < \tan^{-1}(t) < t \qquad \text{for all } t > 0,
$$

that is,

$$
\frac{x}{1 + x^2} < \tan^{-1}(x) < x \qquad \text{for all } x > 0.
$$

</details>
