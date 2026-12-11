# Exam 4: Problems and Solutions

> This page contains an exam of MIT OpenCourseWare 18.01SC together with the official solutions; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0.

**Suggested way to take it**: set aside a full 50 minutes, work through all five problems without looking at the notes as if it were the real exam, then unfold the solutions and compare.

## Problem 1

Evaluate the integral

$$
\int_1^4 \sqrt t\ln t\,dt.
$$

<details>
<summary>Solution</summary>

Integrate by parts:

$$
u = \ln t, \quad v = \frac23t^{3/2}, \qquad du = \frac1t\,dt, \quad dv = \sqrt t\,dt.
$$

Thus

$$
\begin{aligned}
\int_1^4 \sqrt t\ln t\,dt &= \frac23t^{3/2}\ln t\Big|_1^4 - \int_1^4 \frac23\underbrace{t^{3/2} \cdot t^{-1}}_{t^{1/2}}\,dt \\
&= \left[\frac23t^{3/2}\ln t - \frac49t^{3/2}\right]_1^4 \\
&= \frac{16}{3}\ln 4 - \frac49(4^{3/2} - 1) \\
&= \frac{16}{3}\ln 4 - \frac{28}{9}.
\end{aligned}
$$

</details>

## Problem 2

Evaluate the integral

$$
\int_0^{\pi/4} \tan^4\theta\sec^6\theta\,d\theta.
$$

<details>
<summary>Solution</summary>

Recall that $\sec^2\theta = 1 + \tan^2\theta$, so

$$
\int_0^{\pi/4} \tan^4\theta\sec^6\theta\,d\theta = \int_0^{\pi/4} \tan^4\theta(1 + \tan^2\theta)^2\sec^2\theta\,d\theta.
$$

Let $u = \tan\theta$. Then $du = \sec^2\theta\,d\theta$, and $0 \le \theta \le \pi/4 \Rightarrow 0 \le u \le 1$.

$$
\begin{aligned}
\int_0^{\pi/4} \tan^4\theta\sec^6\theta\,d\theta &= \int_0^1 u^4(1 + u^2)^2\,du = \int_0^1 u^4(1 + 2u^2 + u^4)\,du \\
&= \int_0^1 (u^4 + 2u^6 + u^8)\,du = \left[\frac15u^5 + \frac27u^7 + \frac19u^9\right]_0^1 \\
&= \frac15 + \frac27 + \frac19 = \frac{188}{315}.
\end{aligned}
$$

</details>

## Problem 3

Evaluate the integral

$$
\int \frac{10}{(x - 1)(x^2 + 9)}\,dx.
$$

<details>
<summary>Solution</summary>

The partial fraction decomposition is $\dfrac{10}{(x - 1)(x^2 + 9)} = \dfrac{1}{x - 1} - \dfrac{x + 1}{x^2 + 9}$ (the cover-up method gives the coefficient of $\frac{1}{x - 1}$ as $\frac{10}{10} = 1$; then compare coefficients). Therefore

$$
\begin{aligned}
\int \frac{10}{(x - 1)(x^2 + 9)}\,dx &= \int \left(\frac{1}{x - 1} - \frac{x + 1}{x^2 + 9}\right)dx \\
&= \int \frac{1}{x - 1}\,dx - \int \frac{x}{x^2 + 9}\,dx - \int \frac{1}{x^2 + 9}\,dx \\
&= \ln|x - 1| - \frac12\ln(x^2 + 9) - \frac13\tan^{-1}\left(\frac x3\right) + c.
\end{aligned}
$$

</details>

## Problem 4

Evaluate the integral

$$
\int \frac{1}{(5 - 4x - x^2)^{5/2}}\,dx.
$$

<details>
<summary>Solution</summary>

Complete the square:

$$
\int \frac{1}{(5 - 4x - x^2)^{5/2}}\,dx = \int \frac{1}{\left(9 - (2 + x)^2\right)^{5/2}}\,dx.
$$

Let $x + 2 = 3\sin\theta$. Then $dx = 3\cos\theta\,d\theta$, and

$$
\int \frac{1}{\left(9 - (2 + x)^2\right)^{5/2}}\,dx = \int \frac{3\cos\theta}{9^{5/2}(1 - \sin^2\theta)^{5/2}}\,d\theta = \int \frac{3\cos\theta}{3^5\cos^5\theta}\,d\theta = \frac{1}{3^4}\int \sec^4\theta\,d\theta.
$$

Let $u = \tan\theta$. Then $du = \sec^2\theta\,d\theta$. Recall that $\sec^2\theta = 1 + \tan^2\theta$:

$$
\frac{1}{3^4}\int \sec^4\theta\,d\theta = \frac{1}{3^4}\int (1 + \tan^2\theta)\sec^2\theta\,d\theta = \frac{1}{3^4}\int (1 + u^2)\,du = \frac{1}{3^4}\left(u + \frac{u^3}{3}\right) + c = \frac{1}{3^4}\left(\tan\theta + \frac{\tan^3\theta}{3}\right) + c.
$$

We know that $\dfrac{x + 2}{3} = \sin\theta$. Draw a right triangle with opposite side $x + 2$ and hypotenuse 3. By the Pythagorean theorem, $\tan\theta = \dfrac{x + 2}{\sqrt{5 - 4x - x^2}}$. Therefore

$$
\boxed{\int \frac{1}{(5 - 4x - x^2)^{5/2}}\,dx = \frac{1}{3^4}\left(\frac{x + 2}{\sqrt{5 - 4x - x^2}} + \frac{(x + 2)^3}{3(5 - 4x - x^2)^{3/2}}\right) + c.}
$$

</details>

## Problem 5

(a) Set up (but do not evaluate) the integral for the arc length of the curve $x = y + y^3$ from $y = 1$ to $y = 4$.

(b) Set up (but do not evaluate) the integral for the area of the surface obtained by rotating the curve

$$
x = a\cos^3t, \qquad y = a\sin^3t, \qquad 0 \le t \le \pi/2
$$

about the $x$-axis. Here $a$ is an arbitrary constant.

<details>
<summary>Solution</summary>

**(a)** Parametrize the curve: $y = t$, $x = t + t^3$.

$$
\text{arc length} = \int dS = \int_{t=1}^4 \sqrt{(x'(t))^2 + (y'(t))^2}\,dt = \int_1^4 \sqrt{(1 + 3t^2)^2 + 1}\,dt.
$$

**(b)**

$$
\begin{aligned}
\text{surface area} &= 2\pi\int_{t=0}^{\pi/2} |a|\sin^3t\sqrt{(x'(t))^2 + (y'(t))^2}\,dt \\
&= 2\pi\int_0^{\pi/2} |a|\sin^3t\sqrt{(-3a\cos^2t\sin t)^2 + (3a\sin^2t\cos t)^2}\,dt \\
&= 2\pi\int_0^{\pi/2} 3a^2\sin^3t\sqrt{\sin^2t\cos^2t(\cos^2t + \sin^2t)}\,dt \\
&= 6a^2\pi\int_0^{\pi/2} \sin^4t\cos t\,dt.
\end{aligned}
$$

(This integral is actually easy to evaluate: $6a^2\pi \cdot \frac15\sin^5t\Big|_0^{\pi/2} = \frac65\pi a^2$.)

</details>
