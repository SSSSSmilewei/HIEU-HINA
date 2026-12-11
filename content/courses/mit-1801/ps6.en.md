# Problem Set 6: Definite Integrals and the Fundamental Theorem of Calculus

> This page contains the problems assigned for this problem set of MIT OpenCourseWare 18.01SC, from the 18.01 Exercises by David Jerison and Arthur Mattuck, together with the official solutions; the Chinese translation below is ours. Problem numbers follow the original booklet so you can check against the PDFs linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Do a section on your own before unfolding the solutions.

This problem set covers Part A of Unit 3 (Sessions 43–50).

## 3B. Definite Integrals

**3B-2** Express using $\Sigma$-notation: a) $3 - 5 + 7 - 9 + 11 - 13$   b) $1 + \frac14 + \frac19 + \cdots + \frac{1}{n^2}$

<details>
<summary>Solution</summary>

a) $\displaystyle\sum_{n=1}^6 (-1)^{n+1}(2n + 1)$   b) $\displaystyle\sum_{k=1}^n \frac{1}{k^2}$

</details>

**3B-3 b)** Using 4 equal subintervals, write down the upper, lower, left and right Riemann sums for $\displaystyle\int_{-1}^3 x^2\,dx$.

<details>
<summary>Solution</summary>

The subintervals have width 1, with division points $-1, 0, 1, 2, 3$.

Left sum $= (-1)^2 + 0^2 + 1^2 + 2^2 = 6$; right sum $= 0^2 + 1^2 + 2^2 + 3^2 = 14$;

upper sum $= (-1)^2 + 1^2 + 2^2 + 3^2 = 15$; lower sum $= 0^2 + 0^2 + 1^2 + 2^2 = 5$.

(The upper sum takes the maximum value on each subinterval and the lower sum the minimum. On $[-1, 0]$, $x^2$ is decreasing, so the maximum is at the left end and the minimum at the right end; on the other subintervals it is increasing.)

</details>

**3B-4 a)** Calculate the difference between the upper and lower Riemann sums for $\displaystyle\int_0^b x^2\,dx$ using $n$ subintervals. Does the difference tend to zero as $n$ tends to infinity?

<details>
<summary>Solution</summary>

$x^2$ is increasing on $0 \le x \le b$, so the upper sum is the right sum and the lower sum is the left sum. The difference between the right and left Riemann sums is

$$
\frac bn[f(x_1) + \cdots + f(x_n)] - \frac bn[f(x_0) + \cdots + f(x_{n-1})] = \frac bn[f(x_n) - f(x_0)].
$$

Here $x_n = b$ and $x_0 = 0$, so the formula is $\dfrac bn(f(b) - f(0))$.

a) $\dfrac bn(b^2 - 0) = \dfrac{b^3}{n}$. Yes, it tends to zero as $n \to \infty$.

</details>

**3B-5** Relate the following limit to a Riemann sum and evaluate it:

$$
\lim_{n \to \infty} \frac{\sin(b/n) + \sin(2b/n) + \cdots + \sin((n - 1)b/n) + \sin(nb/n)}{n}.
$$

<details>
<summary>Solution</summary>

The expression is the right Riemann sum for the integral $\displaystyle\int_0^1 \sin(bx)\,dx$ (subinterval width $\frac1n$, right endpoint $x = \frac in$), so the limit is

$$
\int_0^1 \sin(bx)\,dx = -\frac1b\cos(bx)\Big|_0^1 = \frac{1 - \cos b}{b}.
$$

</details>

## 3C. The Fundamental Theorem of Calculus

**3C-1** Find the area under the graph of $y = \dfrac{1}{\sqrt{x - 2}}$ over $3 \le x \le 6$.

<details>
<summary>Solution</summary>

$$
\int_3^6 (x - 2)^{-1/2}\,dx = 2(x - 2)^{1/2}\Big|_3^6 = 2\left[4^{1/2} - 1^{1/2}\right] = 2.
$$

</details>

**3C-2 a)** Evaluate $\displaystyle\int_0^2 \sqrt{3x + 5}\,dx$.

**3C-3 a)** Evaluate $\displaystyle\int_1^2 \frac{x\,dx}{x^2 + 1}$.

<details>
<summary>Solution</summary>

3C-2 a) $\dfrac23 \cdot \dfrac13(3x + 5)^{3/2}\Big|_0^2 = \dfrac29\left(11^{3/2} - 5^{3/2}\right)$.

3C-3 a) $\dfrac12\ln(x^2 + 1)\Big|_1^2 = \dfrac12[\ln 5 - \ln 2] = \dfrac12\ln\dfrac52$.

</details>

**3C-5 a)** Find the area under one arch of $\sin x$.

<details>
<summary>Solution</summary>

$$
\int_0^\pi \sin x\,dx = -\cos x\Big|_0^\pi = -(\cos\pi - \cos 0) = 2.
$$

</details>

## 3E. Change of Variables; Estimating Integrals

**3E-6** Prove the following estimates by comparing the given integral with an integral that is easier to evaluate:

b) $\displaystyle\int_0^\pi \sin^2 x\,dx < 2$   c) $\displaystyle\int_{10}^{20} \sqrt{x^2 + 1}\,dx > 150$

<details>
<summary>Solution</summary>

b) On $(0, \pi)$, $0 < \sin x < 1$, so $\sin^2 x < \sin x$. Therefore

$$
\int_0^\pi \sin^2 x\,dx < \int_0^\pi \sin x\,dx = -\cos x\Big|_0^\pi = -(-1 - 1) = 2.
$$

c)

$$
\int_{10}^{20} \sqrt{x^2 + 1}\,dx > \int_{10}^{20} \sqrt{x^2}\,dx = \frac{x^2}{2}\Big|_{10}^{20} = \frac12(400 - 100) = 150.
$$

</details>

## 4J. Other Applications

**4J-1** Suppose it takes $k$ units of energy to raise one cubic meter of water one meter. About how much energy $E$ does it take to pump out a circular well of diameter 1 meter and depth 100 meters, filled with water? (Justify your answer.) (It is enough to set up the integral; you need not evaluate it.)

<details>
<summary>Solution</summary>

Divide the water in the well into $n$ equal disks of thickness $\Delta y$.

Volume of each disk: $\pi\left(\frac12\right)^2\Delta y$.

Energy needed to lift the disk at depth $y_i$ to the surface: $\dfrac\pi4ky_i\Delta y$.

Add up the energies of all the disks and take the limit:

$$
E = \lim_{n \to \infty} \sum_{i=1}^n \frac\pi4ky_i\Delta y = \int_0^{100} \frac\pi4ky\,dy \quad \left(= \frac{\pi k}{4}\frac{y^2}{2}\Big|_0^{100} = \frac{\pi k10^4}{8}\right).
$$

</details>

**4J-2** A radioactive substance decays exponentially: the amount $x$ (in grams) follows the law $x = x_0e^{-kt}$ as a function of time (in minutes), where $x_0$ is the initial amount at $t = 0$. If one gram of the substance emits $r$ units of radiation per minute, about how much radiation $x_0$ is emitted by $R$ grams of it over one hour? (Justify your answer.)

<details>
<summary>Solution</summary>

Divide the hour into $n$ equal time intervals of length $\Delta t$.

At time $t_i$ ($i = 1, \ldots, n$), there are $x_0e^{-kt_i}$ grams of the substance, which emits about $rx_0e^{-kt_i}\Delta t$ units of radiation during the interval $[t_i, t_i + \Delta t]$.

Add up and take the limit:

$$
R = \lim_{n \to \infty} \sum_{i=1}^n rx_0e^{-kt_i}\Delta t = \int_0^{60} rx_0e^{-kt}\,dt = rx_0\frac{e^{-kt}}{-k}\Big|_0^{60} = \frac{rx_0}{k}\left(1 - e^{-60k}\right).
$$

</details>
