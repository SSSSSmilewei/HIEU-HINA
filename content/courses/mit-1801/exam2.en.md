# Exam 2: Problems and Solutions

> This page contains an exam of MIT OpenCourseWare 18.01SC together with the official solutions; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0.

**Suggested way to take it**: set aside a full 50 minutes, work through all six problems without looking at the notes as if it were the real exam, then unfold the solutions and compare.

## Problem 1

(a) Write down the general expression for the quadratic approximation to a twice-differentiable function $f(x)$ at $x = a$.

(b) Use your answer to (a) to approximate $\ln(1.2)$, where $\ln x$ is the natural logarithm function.

<details>
<summary>Solution</summary>

(a)

$$
f(x) \approx f(a) + f'(a)(x - a) + \frac{f''(a)}{2}(x - a)^2.
$$

(b) $(\ln x)' = \dfrac1x$ and $(\ln x)'' = -\dfrac{1}{x^2}$.

$$
\ln(1.2) \approx \ln 1 + \ln'(1)(1.2 - 1) + \frac{\ln''(1)}{2}(1.2 - 1)^2 = 0 + 0.2 - \frac12(0.2)^2 = 0.2 - \frac{0.04}{2} = 0.18.
$$

</details>

## Problem 2

Salt is poured onto a pile at 30 cubic feet per minute. The pile is cone-shaped with a circular base, and its height always equals its base diameter. How fast is the height growing when the pile is 10 feet tall?

<details>
<summary>Solution</summary>

$$
h = 2r, \qquad V = \frac13\pi r^2h = \frac13\pi\left(\frac h2\right)^2h = \frac{1}{12}\pi h^3.
$$

$$
\frac{dV}{dt} = \frac14\pi h^2\frac{dh}{dt} \;\Longrightarrow\; \frac{dh}{dt} = \frac{dV}{dt}\left(\frac{4}{\pi h^2}\right) = 30\left(\frac{4}{10^2\pi}\right) = \frac{120}{100\pi} = \frac{12}{10\pi} \text{ ft/min}.
$$

(That is about 0.38 feet per minute.)

</details>

## Problem 3

Sketch the graph of the function

$$
f(x) = x - 3x^{1/3}
$$

carefully. Be sure to label the coordinates of all local maxima and minima, the intervals on which the function increases and decreases, and any asymptotes (if these features are present). Computing the inflection points may help you draw an accurate graph, but is not required.

<details>
<summary>Solution</summary>

When $f(x) = 0$, we have $x - 3x^{1/3} = 0$, so $x^{1/3}(x^{2/3} - 3) = 0$. Thus $f(x) = 0$ at $x = 0, 3\sqrt3, -3\sqrt3$.

$f'(x) = 1 - 3 \cdot \frac13x^{-2/3} = 1 - x^{-2/3}$: the critical points are at $x = \pm1$.

The critical points are $(-1, 2)$ (a local maximum) and $(1, -2)$ (a local minimum).

The tangent line to the graph at $x = 0$ is vertical.

$f(x)$ is increasing on $(-\infty, -1)$ and $(1, \infty)$, and decreasing on $(-1, 1)$.

> Figure: the graph rises from the lower left, passes through $(-3\sqrt3, 0)$, reaches its local maximum at $(-1, 2)$, descends through the origin with a vertical tangent, reaches its local minimum at $(1, -2)$, then rises again through $(3\sqrt3, 0)$ toward the upper right. There are no asymptotes.

(*Translator's note: the official solution mislabels the local maximum as $(1, 2)$; since $f(-1) = -1 - 3(-1) = 2$, the correct point is $(-1, 2)$, which is also what the official figure shows. The translation uses $(-1, 2)$.*)

</details>

## Problem 4

A metal storage tank is to be made in the shape of a right circular cylinder topped by a hemisphere. Find the dimensions of the tank that use the least metal to enclose a fixed volume $V$.

<details>
<summary>Solution</summary>

Start with a picture. Let the radius be $r$ and the height of the cylindrical part be $h$.

$$
\text{constant } V = \frac12\left(\frac43\pi r^3\right) + \pi r^2h = \frac23\pi r^3 + \pi r^2h.
$$

(We assume that) the amount of metal is proportional to the surface area, so we minimize the surface area $SA$:

$$
SA = \frac12(4\pi r^2) + (2\pi r)h + \pi r^2 = 3\pi r^2 + 2\pi rh.
$$

$$
h = \frac{V - \frac23\pi r^3}{\pi r^2}, \qquad SA = 3\pi r^2 + 2\pi r\left(\frac{V - \frac23\pi r^3}{\pi r^2}\right) = 3\pi r^2 + \frac{2V}{r} - \frac43\pi r^2 = \frac53\pi r^2 + \frac{2V}{r}.
$$

$\dfrac{d}{dr}SA = \dfrac{10}{3}\pi r - \dfrac{2V}{r^2}$. Setting this to 0 (for $r \ne 0$):

$$
\frac{10}{3}\pi r = \frac{2V}{r^2} \;\Longrightarrow\; V = \frac53\pi r^3.
$$

This tells us $r = \sqrt[3]{\dfrac{3V}{5\pi}}$, and

$$
h = \frac{\frac53\pi r^3 - \frac23\pi r^3}{\pi r^2} = \frac{\pi r^3}{\pi r^2} = r.
$$

$h = r = \sqrt[3]{\dfrac{3V}{5\pi}}$ is the critical point. To see that it is in fact the minimum, check the boundary cases $r = 0$ and $h = 0$.

When $r = 0$, $SA = 0 + \infty$. That is not a minimum.

When $h = 0$, $SA = 3\pi r^2$ and $V = \frac23\pi r^3$. So at $h = 0$ we get $r = \sqrt[3]{\dfrac{3V}{2\pi}}$ and $SA = 3\pi\left(\dfrac{3V}{2\pi}\right)^{2/3}$.

When $h = r = \sqrt[3]{\dfrac{3V}{5\pi}}$, $SA = 5\pi\left(\dfrac{3V}{5\pi}\right)^{2/3}$.

Cubing both surface areas to compare them:

$$
125 \cdot \frac{9}{25} = 45 < 27 \cdot \frac94 = 60.75.
$$

We conclude that the critical point gives the smallest surface area, so the answer to the problem is $h = r = \sqrt[3]{\dfrac{3V}{5\pi}}$.

</details>

## Problem 5

Explain why Newton's method, applied to finding a zero of $f(x) = x^3 - 3x + 7$ with initial guess $x_1 = 2$, eventually fails.

<details>
<summary>Solution</summary>

Newton's method says $x_n = x_{n-1} - \dfrac{f(x_{n-1})}{f'(x_{n-1})}$. Here $f'(x) = 3x^2 - 3$.

With $x_1 = 2$: $x_2 = 2 - \dfrac{f(2)}{f'(2)} = 2 - \dfrac99 = 1$.

$x_3 = 1 - \dfrac{f(1)}{f'(1)} = 1 - \dfrac50$, which is undefined.

In particular, $f'(x_2) = 0$. The problem is that the tangent line to the graph of $f$ at $x = x_2 = 1$ is horizontal. It never crosses the $x$-axis, so Newton's method cannot continue.

</details>

## Problem 6

Prove that

$$
\sqrt{1 + x} < 1 + \frac12x, \qquad x > 0.
$$

<details>
<summary>Solution</summary>

Let $g(x) = 1 + \dfrac12x - \sqrt{1 + x}$. We want to show that $g(x) > 0$ for $x > 0$.

$g(0) = 1 + 0 - 1 = 0$, so by the Mean Value Theorem it is enough to show that $g'(x) > 0$ for all $x > 0$.

$$
g'(x) = 0 + \frac12 - \frac12 \cdot \frac{1}{\sqrt{1 + x}} = \frac12 - \frac{1}{2\sqrt{1 + x}}.
$$

Since $x > 0$,

$$
\sqrt{1 + x} > \sqrt1 = 1, \qquad\text{so}\qquad \frac{1}{\sqrt{1 + x}} < 1, \qquad -\frac{1}{2\sqrt{1 + x}} > -\frac12.
$$

Therefore $g'(x) = \dfrac12 - \dfrac{1}{2\sqrt{1 + x}} > \dfrac12 - \dfrac12 = 0$.

We have shown that $g(0) = 0$ and that $g'(x) > 0$ for $x > 0$; hence $g(x) > 0$ for $x > 0$, which means that $\sqrt{1 + x} < 1 + \dfrac12x$ for $x > 0$.

</details>
