# Worked Example: The Lemniscate

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

The curve described in polar coordinates by $r^2 = \cos(2\theta)$ is called a **lemniscate**.

a) For which $\theta$ values does the point $(r, \theta)$ exist?

b) For which $\theta$ values is the length of $r$ smallest?

c) For which $\theta$ values is the length of $r$ largest?

d) Using the information you have gathered, sketch the curve.

<details>
<summary>Solution</summary>

It is best to work this problem with the graph of $\cos(2\theta)$ at hand.

**a)** (In this course) we cannot take the square root of a negative number, so wherever $\cos(2\theta)$ is negative, $r$ is undefined. The function $f(\theta) = \cos\theta$ takes negative values on the interval $\pi/2 < \theta < 3\pi/2$, and in general on every interval of width $\pi$ centered at an odd multiple of $\pi$. The graph of the function $g(\theta) = \cos(2\theta)$ is the graph of $f(\theta)$ compressed horizontally by a factor of 2, so $\cos(2\theta)$ is negative on intervals of width $\pi/2$ centered at odd multiples of $\pi/2$; that is, on the intervals $\pi/4 < \theta < 3\pi/4$, $5\pi/4 < \theta < 7\pi/4$, and so on.

For all other values of $\theta$, the points $\left(\sqrt{\cos(2\theta)}, \theta\right)$ and $\left(-\sqrt{\cos(2\theta)}, \theta\right)$ are both on the lemniscate.

(*Translator's note: the original says here that $\cos(2\theta)$ is “zero” on these intervals; in context it should be “negative”, and the translation has been corrected.*)

**b)** When $\cos(2\theta) = 0$, $r(\theta) = 0$. This is the smallest value $r$ can take (because $r$ is defined by a square root). Looking at the graph of $\cos(2\theta)$, we see that when $2\theta$ is an odd multiple of $\pi/2$, i.e. when $\theta$ is an odd multiple of $\pi/4$, $\cos(2\theta) = 0$.

When $\theta = \ldots, -3\pi/4, -\pi/4, \pi/4, 3\pi/4, \ldots$, the radius $r$ has length 0.

**c)** When $\cos(2\theta) = 1$, $r = \pm1$. The value of $\cos(2\theta)$ never exceeds 1, so the length of $r = \pm\sqrt{\cos(2\theta)}$ never exceeds 1 unit.

Returning to the graph of $\cos(2\theta)$, we see that when $\theta$ is a multiple of $\pi$, the radius $r$ is longest: $\theta = \ldots, -2\pi, -\pi, 0, \pi, 2\pi, \ldots$

**d)** We know that the curve $(r, \theta)$ traces a path on each interval $k\pi - \pi/4 < \theta < k\pi + \pi/4$, and does not exist outside these intervals. On each such interval, $r$ starts at its minimum 0, grows to its maximum 1, and then decreases. You can compute the point $\theta = k\pi \pm \pi/8$ at $(r, \theta)$, and then guess the path the curve takes between the two extremes. The final result looks roughly like a figure eight lying on its side (an ∞ shape): two loops, one on either side of the origin, meeting at the origin, with farthest points $(\pm1, 0)$.

</details>
