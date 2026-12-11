# Worked Example: Integration Intuition

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

When calculating areas, it's a good idea to check your answer against a rough visual estimate of the region's area. For each graph shown below, select the value that's closest to the shaded area.

**Graph 1**: the shaded region between the line $y = 2x$ and the $x$-axis, from $x = 0$ to $x = 2$ (the line has height 4 at $x = 2$).

Approximate area: a) 2    b) 4    c) 8    d) 16

**Graph 2**: the shaded region from $x = 0$ to $x = 1$, below the line $y = 1$ and above the curve $y = \sqrt x$ (the curve rises from the origin to $(1, 1)$).

Approximate area: a) $\frac14$    b) $\sqrt2$    c) $\frac12$    d) $\frac23$

**Graph 3**: the shaded region from $x = \frac12$ to $x = 1$, below a decreasing curve (like $y = \frac1x$, with height about 2 at $x = \frac12$ and about 1 at $x = 1$).

Approximate area: a) $\frac12$    b) $\frac34$    c) $\frac32$    d) 2

(The original consists of three graphs, described here in words; the scale on the coordinate axes is important in estimating the area.)

<details>
<summary>Solution</summary>

**Graph 1**: The shaded region is a triangle with base 2 and height 4, so its area is $\frac12 \cdot 2 \cdot 4 = 4$ and the answer is (b). The scale on the $x$- and $y$-axes is important in estimating the area of a region.

**Graph 2**: Drawing a diagonal between $(0, 0)$ and $(1, 1)$ we see that the shaded region fits inside a triangle with area $\frac12$. This rules out answers (b) and (d). (Don't be intimidated by numbers like $\sqrt2$ and $\pi$. Learn their values, rounded off for use in estimation.) Either of answers (a) and (c) is reasonable. By comparing the shaded area to that of a square with area $\frac14$, we might conclude that (c) is the best answer.

(*Translator's note: the exact area of this region is $1 - \int_0^1 \sqrt x\,dx = 1 - \frac23 = \frac13$, which is closer to $\frac14$ (a difference of about 0.08) than to $\frac12$ (a difference of about 0.17), so by the "closest" criterion (a) is actually the better answer. Once you have learned the Fundamental Theorem of Calculus you will be able to compute this exact value yourself.*)

**Graph 3**: This region is comparable to a rectangle of area $\frac12$ topped by one of area $\frac14$, so the best answer appears to be (b). A common error in this problem is to consider only the height of the region, assuming that the width of its base is 1.

(If the curve is $y = \frac1x$, the exact area is $\ln 2 \approx 0.69$, which is indeed closest to $\frac34$.)

</details>
