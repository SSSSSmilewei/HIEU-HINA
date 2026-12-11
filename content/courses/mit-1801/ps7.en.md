# Problem Set 7: Volumes

> This page contains the problems assigned for this problem set of MIT OpenCourseWare 18.01SC, from the 18.01 Exercises by David Jerison and Arthur Mattuck, together with the official solutions; the Chinese translation below is ours. Problem numbers follow the original booklet so you can check against the PDFs linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Do a section on your own before unfolding the solutions.

This problem set covers Part B of Unit 3 (Sessions 51–59).

## 4B. Volumes by Slicing; Volumes of Revolution

**4B-2** Rotate the regions of problem 4B-1 about the $y$-axis, and find the volumes of the resulting solids of revolution. (Only the two regions below, parts e and g of 4B-1, are assigned for this problem set.)

e) $y = 2x - x^2$, $y = 0$   g) $y = \sqrt{ax}$, $y = 0$, $x = a$

<details>
<summary>Solution</summary>

e) $x^2 - 2x + y = 0 \Rightarrow x = 1 \pm \sqrt{1 - y}$. Using washers:

$$
\int_0^1 \pi\left[\left(1 + \sqrt{1 - y}\right)^2 - \left(1 - \sqrt{1 - y}\right)^2\right]dy = \int_0^1 4\pi\sqrt{1 - y}\,dy = -\frac83\pi(1 - y)^{3/2}\Big|_0^1 = \frac{8\pi}{3}.
$$

(Unlike parts (e) and (a) of 4B-1: when revolved about the $y$-axis, the solid of revolution in 2(e) is not the same as the one in 2(a).)

g) The curve can be written $x = \dfrac{y^2}{a}$, with $y$ running from 0 to $a$. Using washers (outer radius $a$, inner radius $\dfrac{y^2}{a}$):

$$
\int_0^a \pi\left(a^2 - \left(\frac{y^2}{a}\right)^2\right)dy = \pi\left(a^2y - \frac{y^5}{5a^2}\right)\Big|_0^a = \frac45\pi a^3.
$$

</details>

**4B-5** Find the volume of the solid obtained by rotating an equilateral triangle of side $a$ about one of its sides.

<details>
<summary>Solution</summary>

Put the side of rotation on the $x$-axis, with one end at the origin. Of the two other sides, the one starting from the origin is $y = \sqrt3x$ for $0 \le x \le a/2$. By symmetry (the triangle is symmetric about $x = a/2$), the volume is

$$
2\int_0^{a/2} \pi y^2\,dx = 2\int_0^{a/2} \pi(\sqrt3x)^2\,dx = 2\pi \cdot 3 \cdot \frac{(a/2)^3}{3} = \frac{\pi a^3}{4}.
$$

(This is exactly the sum of the volumes of two cones of base radius $\frac{\sqrt3}{2}a$ and height $\frac a2$: $2 \cdot \frac13\pi\left(\frac{3a^2}{4}\right)\frac a2 = \frac{\pi a^3}{4}$.)

</details>

## 4C. Volumes by Cylindrical Shells

**4C-2** Find the volume obtained by rotating the region $0 \le y \le x^2$, $x \le 1$ about the $y$-axis.

<details>
<summary>Solution</summary>

Using shells:

$$
\int_0^1 2\pi xy\,dx = \int_0^1 2\pi x^3\,dx = \frac\pi2.
$$

</details>

**4C-3** Using both the shell method and the disk (washer) method, find the volume obtained by rotating the region $\sqrt x \le y \le 1$, $x \ge 0$ about the $y$-axis.

<details>
<summary>Solution</summary>

Shells:

$$
\int_0^1 2\pi x(1 - y)\,dx = \int_0^1 2\pi x(1 - \sqrt x)\,dx = \frac\pi5.
$$

Disks (the region can be written as $0 \le x \le y^2$, $0 \le y \le 1$):

$$
\int_0^1 \pi x^2\,dy = \int_0^1 \pi y^4\,dy = \frac\pi5.
$$

</details>

## 4J. Other Applications

**4J-3** A very shallow circular reflecting pool has uniform depth $D$ and radius $R$ (in meters). A disinfectant is released at the center of the pool; a few hours later it has spread symmetrically outward, and its concentration at a distance $r$ meters from the center is $\dfrac{k}{1 + r^2}$ grams per cubic meter.

How much disinfectant $A$ was released into the pool in total? (Justify your answer.)

<details>
<summary>Solution</summary>

Divide the pool into $n$ concentric thin cylindrical shells of radius $r_i$ ($i = 1, \ldots, n$) and thickness $\Delta r$.

The volume of the $i$-th shell is about $2\pi r_iD\,\Delta r$.

The amount of disinfectant in the $i$-th shell is about $\dfrac{k}{1 + r_i^2}2\pi r_iD\,\Delta r$.

Adding up and taking the limit:

$$
A = \lim_{n \to \infty} \sum_{i=1}^n \frac{k}{1 + r_i^2}2\pi r_iD\,\Delta r = \int_0^R 2\pi kD\frac{r}{1 + r^2}\,dr = \pi kD\ln(1 + r^2)\Big|_0^R = \pi kD\ln(1 + R^2) \text{ g}.
$$

</details>
