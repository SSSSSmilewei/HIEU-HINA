# Problem Set 8: Averages

> This page contains the problems assigned for this problem set of MIT OpenCourseWare 18.01SC, from the 18.01 Exercises by David Jerison and Arthur Mattuck, together with the official solutions; the Chinese translation below is ours. Problem numbers follow the original booklet so you can check against the PDFs linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Do a section on your own before unfolding the solutions.

This problem set covers Part C of Unit 3 (Sessions 60–65).

## 4D. Averages

**4D-2** Show that the average value of $1/x$ over the interval $[a, 2a]$ has the form $C/a$, where $C$ is a constant independent of $a$. (Assume $a > 0$.)

<details>
<summary>Solution</summary>

$$
\text{average value} = \frac1a\int_a^{2a}\frac{dx}{x} = \frac1a\ln x\Big|_a^{2a} = \frac1a(\ln 2a - \ln a) = \frac1a\ln\left(\frac{2a}{a}\right) = \frac{\ln 2}{a}.
$$

So $C = \ln 2$.

</details>

**4D-3** A point moves along the $x$-axis, with position function $x = s(t)$. Show that the average value of the velocity $v(t)$ over the time interval $[a, b]$ is equal to the average speed over that time interval.

<details>
<summary>Solution</summary>

Let $s(t)$ be the position function; the velocity is then $v(t) = s'(t)$.

$$
\text{average value of the velocity} = \frac{1}{b - a}\int_a^b s'(t)\,dt = \frac{s(b) - s(a)}{b - a} \quad (\text{by the First Fundamental Theorem}),
$$

which is exactly the average speed over the time interval $[a, b]$.

</details>

**4D-5** If the average value of $f(t)$ between 0 and $x$ is given by a function $g(x)$, express $f(x)$ in terms of $g(x)$.

<details>
<summary>Solution</summary>

By assumption, $g(x) = \dfrac1x\displaystyle\int_0^x f(t)\,dt$. To express $f(x)$ in terms of $g(x)$, multiply both sides by $x$ and apply the Second Fundamental Theorem:

$$
\int_0^x f(t)\,dt = xg(x) \;\Longrightarrow\; f(x) = g(x) + xg'(x).
$$

</details>
