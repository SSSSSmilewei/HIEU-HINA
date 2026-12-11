# Problem Set 9: Trigonometric Integrals and Trigonometric Substitution

> This page contains the problems assigned for this problem set of MIT OpenCourseWare 18.01SC, from the 18.01 Exercises by David Jerison and Arthur Mattuck, together with the official solutions; the Chinese translation below is ours. Problem numbers follow the original booklet so you can check against the PDFs linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Do a section on your own before unfolding the solutions.

This problem set covers Part A of Unit 4 (Sessions 68–73).

## 5B. Direct Substitution

Evaluate the following integrals.

**5B-9** $\displaystyle\int e^x(1 + e^x)^{-1/3}\,dx$

<details>
<summary>Solution</summary>

Let $u = 1 + e^x$, $du = e^x\,dx$:

$$
\int e^x(1 + e^x)^{-1/3}\,dx = \int u^{-1/3}\,du = \frac32(1 + e^x)^{2/3} + c.
$$

</details>

**5B-11** $\displaystyle\int \sec^2 9x\,dx$

<details>
<summary>Solution</summary>

Let $u = 9x$, $du = 9\,dx$:

$$
\int \sec^2 9x\,dx = \frac{\tan 9x}{9} + c.
$$

</details>

**5B-13** $\displaystyle\int \frac{x^2\,dx}{1 + x^6}$. Hint: try $u = x^3$.

<details>
<summary>Solution</summary>

$u = x^3$, $du = 3x^2\,dx$; then

$$
\int \frac{x^2\,dx}{1 + x^6} = \int \frac{du}{3(1 + u^2)} = \frac{\tan^{-1}u}{3} + c = \frac{\tan^{-1}(x^3)}{3} + c.
$$

</details>

**5B-16** Using substitution, changing the limits of integration, evaluate $\displaystyle\int_{-1}^1 \frac{\tan^{-1}x\,dx}{1 + x^2}$.

<details>
<summary>Solution</summary>

Let $u = \tan^{-1}x$, $du = \dfrac{dx}{1 + x^2}$:

$$
\int_{-1}^1 \frac{\tan^{-1}x\,dx}{1 + x^2} = \int_{\tan^{-1}(-1)}^{\tan^{-1}1} u\,du = \int_{-\pi/4}^{\pi/4} u\,du = \frac{u^2}{2}\Big|_{-\pi/4}^{\pi/4} = 0.
$$

($\tan x$ is odd, so $\tan^{-1}x$ is odd too, and the integral had to be 0.)

</details>

## 5C. Trigonometric Integrals

Evaluate the following integrals.

**5C-5** $\displaystyle\int \sin^3x\cos^2x\,dx$

<details>
<summary>Solution</summary>

Let $u = \cos x$, $du = -\sin x\,dx$:

$$
\int \sin^3x\cos^2x\,dx = \int (1 - \cos^2x)\cos^2x\sin x\,dx = \int -(1 - u^2)u^2\,du = -\frac{u^3}{3} + \frac{u^5}{5} + c = -\frac{\cos^3x}{3} + \frac{\cos^5x}{5} + c.
$$

</details>

**5C-7** $\displaystyle\int \sin^2(4x)\cos^2(4x)\,dx$

<details>
<summary>Solution</summary>

$$
\int \sin^2(4x)\cos^2(4x)\,dx = \int \frac{\sin^2 8x\,dx}{4} = \int \frac{(1 - \cos 16x)\,dx}{8} = \frac x8 - \frac{\sin 16x}{128} + c.
$$

The slower method uses

$$
\sin^2(4x)\cos^2(4x) = \left(\frac{1 - \cos(8x)}{2}\right)\left(\frac{1 + \cos(8x)}{2}\right),
$$

and then multiplies out and handles $\cos^2(8x)$ by a similar trick.

(*Translator's note: the original prints the first term of the answer as $\frac18$; it should be $\frac x8$, and this has been corrected here.*)

</details>

**5C-9** $\displaystyle\int \sin^3x\sec^2x\,dx$

<details>
<summary>Solution</summary>

Let $u = \cos x$, $du = -\sin x\,dx$:

$$
\int \sin^3x\sec^2x\,dx = \int \frac{1 - \cos^2x}{\cos^2x}\sin x\,dx = \int -\frac{1 - u^2}{u^2}\,du = u + \frac1u + c = \cos x + \sec x + c.
$$

</details>

**5C-11** $\displaystyle\int \sin x\cos(2x)\,dx$ (use the double-angle formulas.)

<details>
<summary>Solution</summary>

Let $u = \cos x$, $du = -\sin x\,dx$:

$$
\int \sin x\cos(2x)\,dx = \int \sin x(2\cos^2x - 1)\,dx = \int (1 - 2u^2)\,du = u - \frac23u^3 + c = \cos x - \frac23\cos^3x + c.
$$

</details>

## 5D. Back Substitution (Trigonometric Substitution)

Evaluate the following integrals.

**5D-1** $\displaystyle\int \frac{dx}{(a^2 - x^2)^{3/2}}$

<details>
<summary>Solution</summary>

Let $x = a\sin\theta$, $dx = a\cos\theta\,d\theta$:

$$
\int \frac{dx}{(a^2 - x^2)^{3/2}} = \frac{1}{a^2}\int \sec^2\theta\,d\theta = \frac{1}{a^2}\tan\theta + c = \frac{x}{a^2\sqrt{a^2 - x^2}} + c.
$$

</details>

**5D-2** $\displaystyle\int \frac{x^3\,dx}{\sqrt{a^2 - x^2}}$

<details>
<summary>Solution</summary>

Let $x = a\sin\theta$, $dx = a\cos\theta\,d\theta$:

$$
\begin{aligned}
\int \frac{x^3\,dx}{\sqrt{a^2 - x^2}} &= a^3\int \sin^3\theta\,d\theta = a^3\int (1 - \cos^2\theta)\sin\theta\,d\theta \\
&= a^3\left(-\cos\theta + \frac13\cos^3\theta\right) + c \\
&= -a^2\sqrt{a^2 - x^2} + \frac{(a^2 - x^2)^{3/2}}{3} + c.
\end{aligned}
$$

</details>

**5D-7** $\displaystyle\int \frac{\sqrt{x^2 - a^2}\,dx}{x^2}$

<details>
<summary>Solution</summary>

Let $x = a\sec\theta$, $dx = a\sec\theta\tan\theta\,d\theta$:

$$
\begin{aligned}
\int \frac{\sqrt{x^2 - a^2}\,dx}{x^2} &= \int \frac{\tan^2\theta\,d\theta}{\sec\theta} = \int \frac{(\sec^2\theta - 1)\,d\theta}{\sec\theta} = \int (\sec\theta - \cos\theta)\,d\theta \\
&= \ln(\sec\theta + \tan\theta) - \sin\theta + c \\
&= \ln\left(\frac xa + \frac{\sqrt{x^2 - a^2}}{a}\right) - \frac{\sqrt{x^2 - a^2}}{x} + c \\
&= \ln\left(x + \sqrt{x^2 - a^2}\right) - \frac{\sqrt{x^2 - a^2}}{x} + c_1 \qquad (c_1 = c - \ln a).
\end{aligned}
$$

</details>

**Completing the Square**

**5D-10** $\displaystyle\int \frac{dx}{(x^2 + 4x + 13)^{3/2}}$

<details>
<summary>Solution</summary>

$x^2 + 4x + 13 = (x + 2)^2 + 3^2$. Let $x + 2 = 3\tan\theta$, $dx = 3\sec^2\theta\,d\theta$:

$$
\int \frac{dx}{(x^2 + 4x + 13)^{3/2}} = \int \frac{dx}{\left((x + 2)^2 + 3^2\right)^{3/2}} = \frac19\int \cos\theta\,d\theta = \frac19\sin\theta + c = \frac{x + 2}{9\sqrt{x^2 + 4x + 13}} + c.
$$

</details>
