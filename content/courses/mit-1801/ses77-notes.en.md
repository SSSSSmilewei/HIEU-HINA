# Volume of a Wine Glass

> This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip video in this item; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not reproduced here; they are described in words instead.

## Clip 1: Volume of a Wine Glass: Horizontal Slices

Now we know all of the techniques of integration anyone knows. We'll celebrate by using our new techniques to answer an interesting question.

The bowl of an "exponential wine glass" is formed by rotating the portion of the graph of $y = e^x$ that joins $(0, 1)$ and $(1, e)$ about the $y$-axis. Find its volume.

> Figure 1: A wine glass formed by rotating the graph of $y = e^x$ about the $y$-axis.

There are two ways to do this problem: horizontal slices and vertical slices. If we compute the volume using horizontal slices, we add up the volumes of disks of height $dy$ and radius $x = \ln y$. (See Figure 2.)

The volume is therefore

$$
\begin{aligned}
\int_1^e \pi x^2\,dy &= \int_1^e \pi(\ln y)^2\,dy \\
&= \pi F_2(y)\Big|_1^e \qquad (\text{see the example in Session 76}) \\
&= \pi\left[y(\ln y)^2 - 2(y\ln y - y)\right]_1^e \\
&= \pi\left[\bigl(e(\ln e)^2 - 2(e\ln e - e)\bigr) - \bigl(1(\ln 1)^2 - 2(1\ln 1 - 1)\bigr)\right] \\
&= \pi\left[\bigl(e(1)^2 - 2(e \cdot 1 - e)\bigr) - \bigl(1(0)^2 - 2(1 \cdot 0 - 1)\bigr)\right] \\
&= \pi\left[(e - 2(0)) - (-2(-1))\right] \\
&= \pi(e - 2).
\end{aligned}
$$

> Figure 2: Rotating this horizontal slice about the $y$-axis gives a disk.

## Clip 2: Volume of a Wine Glass: Vertical Slices

If we compute the volume of the exponential wine glass using vertical slices, we add up the volumes of shells of height $e - y$, radius $x$, and thickness $dx$.

> Figure 1: Rotating the slice of thickness $dx$ about the $y$-axis gives a shell.

$$
\begin{aligned}
\text{Volume} &= \int_0^1 (e - y)2\pi x\,dx \\
&= \int_0^1 (e - e^x)2\pi x\,dx \\
&= \int_0^1 2\pi ex\,dx - \int_0^1 2\pi xe^x\,dx \\
&= \underbrace{\frac{2\pi e}{2}}_{\text{area of the triangle}} - 2\pi G_1(x)\Big|_0^1 \\
&= \pi e - 2\pi\left[xe^x - e^x\right]_0^1 \\
&= \pi e - 2\pi\left[(e - e) - (0 - 1)\right] \\
&= \pi e - 2\pi \\
&= \pi(e - 2).
\end{aligned}
$$

Both methods give the same answer.
