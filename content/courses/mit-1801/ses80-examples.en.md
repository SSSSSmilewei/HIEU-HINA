# Worked Example: Exploring a Parametric Curve

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

a) Describe the curve that the parametrization

$$
x = t\cos t, \qquad y = t\sin t, \qquad 0 \le t \le 4\pi
$$

traces out.

b) Write down and simplify (but do not evaluate) the expression for the arc length $\displaystyle\int_0^{4\pi} \frac{ds}{dt}\,dt$ of this curve.

<details>
<summary>Solution</summary>

**a)** We know that the equations

$$
x = a\cos t, \qquad y = a\sin t
$$

describe a circle of radius $a$, where $a$ is a constant.

In the given problem, the multiplier $a$ varies:

$$
x = a(t)\cos t, \qquad y = a(t)\sin t,
$$

where $a(t) = t$. As $t$ increases, the curve still moves counterclockwise around the origin; but its distance from the origin also increases with $t$.

We can better understand the behavior of the curve by computing the coordinates of a few points on it. The following table lists several:

| $t$ | $(x, y)$ |
|---|---|
| $0$ | $(0, 0)$ |
| $\frac\pi4$ | $\left(\frac{\pi\sqrt2}{8}, \frac{\pi\sqrt2}{8}\right)$ |
| $\frac\pi2$ | $\left(0, \frac\pi2\right)$ |
| $\pi$ | $(-\pi, 0)$ |
| $\frac{3\pi}{2}$ | $\left(0, -\frac{3\pi}{2}\right)$ |

We see that the curve starts at $(0, 0)$ and moves counterclockwise, away from the origin. As $t$ increases from 0 to $4\pi$, it winds around the origin twice; the figure it traces is called an **Archimedean spiral**.

**b)** We know that $ds = \sqrt{dx^2 + dy^2}$, so

$$
\frac{ds}{dt} = \sqrt{\left(\frac{dx}{dt}\right)^2 + \left(\frac{dy}{dt}\right)^2}.
$$

Computing gives

$$
\frac{dx}{dt} = -t\sin t + \cos t, \qquad \frac{dy}{dt} = t\cos t + \sin t,
$$

$$
\left(\frac{dx}{dt}\right)^2 = t^2\sin^2t - 2t\sin t\cos t + \cos^2t, \qquad \left(\frac{dy}{dt}\right)^2 = t^2\cos^2t + 2t\sin t\cos t + \sin^2t,
$$

$$
\left(\frac{dx}{dt}\right)^2 + \left(\frac{dy}{dt}\right)^2 = t^2(\sin^2t + \cos^2t) - 2t\sin t\cos t + 2t\sin t\cos t + (\cos^2t + \sin^2t) = t^2 + 1.
$$

Thus

$$
\text{arc length} = \int_0^{4\pi} \frac{ds}{dt}\,dt = \int_0^{4\pi} \sqrt{t^2 + 1}\,dt.
$$

If you wish, the computation can be completed by back-substituting $t = \tan\theta$ and integrating $\sec^3\theta$. The final result can then be checked against the circumference of a suitable circle.

</details>
