# Worked Example: An Alternative Solution

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

> Figure 1: The shaded region has area $\displaystyle\int_0^b \sqrt{a^2 - x^2}\,dx$. (The portion of the circle of radius $a$ in the first quadrant with $0 \le x \le b$; the points $(0, a)$ and $(b, 0)$ are labeled in the figure.)

As Professor Miller explained in lecture, the area of the region in Figure 1 is $\displaystyle\int_0^b \sqrt{a^2 - x^2}\,dx$. Evaluate this integral using the substitution $x = a\cos\theta$. Hint: pay close attention to the limits of integration.

<details>
<summary>Solution</summary>

In lecture, Professor Miller's drawing was made in such a way that the substitution $a\sin\theta$ seemed more natural than $a\cos\theta$. In this problem, we verify that the two approaches to the area give the same result.

Note that when $x = 0$, $\theta = \pi/2$ (assuming polar coordinates are used). When $x = b$, $\theta = \arccos\left(\frac ba\right) < \pi/2$. As $x$ increases, $\theta$ decreases. Although it is not strictly necessary, the solution presented here swaps the limits of integration so that $\theta$ is increasing on the interval.

$$
\begin{aligned}
\int_0^b \sqrt{a^2 - x^2}\,dx &= \int_{\pi/2}^{\arccos(b/a)} \sqrt{a^2 - (a\cos\theta)^2} \cdot (-a\sin\theta)\,d\theta \\
&= -\int_{\arccos(b/a)}^{\pi/2} \sqrt{a^2 - a^2\cos^2\theta} \cdot (-a\sin\theta)\,d\theta \\
&= a\int_{\arccos(b/a)}^{\pi/2} a\sqrt{1 - \cos^2\theta} \cdot \sin\theta\,d\theta \\
&= a^2\int_{\arccos(b/a)}^{\pi/2} \sqrt{\sin^2\theta} \cdot \sin\theta\,d\theta \\
&= a^2\int_{\arccos(b/a)}^{\pi/2} \sin^2\theta\,d\theta \qquad (\text{from the figure,} \sin\theta > 0) \\
&= a^2\int_{\arccos(b/a)}^{\pi/2} \frac{1 - \cos 2\theta}{2}\,d\theta \\
&= a^2\left[\frac\theta2 - \frac{\sin(2\theta)}{4}\right]_{\arccos(b/a)}^{\pi/2} \\
&= a^2\left[\left(\frac{\pi/2}{2} - \frac{\sin(2 \cdot \frac\pi2)}{4}\right) - \left(\frac{\arccos(b/a)}{2} - \frac{\sin(2\arccos(b/a))}{4}\right)\right] \\
&= a^2\left(\frac\pi4 - \frac{\arccos(b/a)}{2} + \frac{\sin(2\arccos(b/a))}{4}\right).
\end{aligned}
$$

As Professor Miller points out, the identity $\sin(2t) = 2\sin t\cos t$ is useful here:

$$
\int_0^b \sqrt{a^2 - x^2}\,dx = a^2\left(\frac\pi4 - \frac{\arccos(b/a)}{2} + \frac{2\sin(\arccos(b/a))\cos(\arccos(b/a))}{4}\right) = a^2\left(\frac\pi4 - \frac{\arccos(b/a)}{2} + \frac{\sin(\arccos(b/a))\left(\frac ba\right)}{2}\right).
$$

To simplify further, we need to pin down $\arccos\left(\frac ba\right)$. To do so, draw a slanted line in the shaded region of Figure 1, forming a right triangle: the leg of length $b$ meets the hypotenuse of length $a$ at the angle $t$. Hence $\cos t = \frac ba$, i.e. $t = \arccos\left(\frac ba\right)$. Using this figure and the Pythagorean theorem, we find $\sin\left(\arccos\left(\frac ba\right)\right) = \dfrac{\sqrt{a^2 - b^2}}{a}$, so

$$
\int_0^b \sqrt{a^2 - x^2}\,dx = a^2\left(\frac\pi4 - \frac{\arccos(b/a)}{2} + \frac{b}{2a}\frac{\sqrt{a^2 - b^2}}{a}\right) = a^2\left(\frac\pi4 - \frac{\arccos(b/a)}{2}\right) + \frac b2\sqrt{a^2 - b^2} = \frac{a^2\left(\frac\pi2 - t\right)}{2} + \frac{b\sqrt{a^2 - b^2}}{2}.
$$

When Professor Miller did this computation using the substitution $a\sin\theta$, he obtained $\displaystyle\int_0^b \sqrt{a^2 - y^2}\,dy = \frac{a^2\theta_0}{2} + \frac{b\sqrt{a^2 - b^2}}{2}$. Noting that our $\frac\pi2 - t$ equals Professor Miller's $\theta_0$, we can check our computation.

Here is another way to check: the largest sector contained in the shaded region has area $\dfrac\pi4a^2 - \dfrac t2a^2$, and the rest of the shaded region has area $\dfrac12b\sqrt{a^2 - b^2}$.

</details>
