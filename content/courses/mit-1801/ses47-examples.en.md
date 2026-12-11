# Worked Example: Practice with Definite Integrals

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Use antidifferentiation to compute the following definite integrals. Check your work using the geometric definition of the definite integral, graphing and estimation.

a) $\displaystyle\int_0^2 x^2\,dx$    b) $\displaystyle\int_1^e \frac1x\,dx$    c) $\displaystyle\int_{-\pi/4}^0 \sin x\,dx$

<details>
<summary>Solution</summary>

**a)** The antiderivative of $x^2$ is $\frac13x^3$ (plus a constant), so:

$$
\int_0^2 x^2\,dx = \frac13x^3\Big|_0^2 = \frac13 \cdot 2^3 - \frac13 \cdot 0^3 = \frac83.
$$

> Figure: the region under $y = x^2$ between 0 and 2.

Geometrically, the area under the curve appears to be between 2 and 4, so our answer seems to be correct.

**b)** The antiderivative of $\frac1x$ is $\ln|x|$.

$$
\int_1^e \frac1x\,dx = \bigl[\ln|x|\bigr]_1^e = \ln e - \ln 1 = 1 - 0 = 1.
$$

> Figure: the region under $y = \frac1x$ between 1 and $e$ (about 2.72).

The area under the curve does appear to be between 1 and 1.5.

**c)** The antiderivative of $\sin x$ is $-\cos x$.

$$
\int_{-\pi/4}^0 \sin x\,dx = -\cos x\Big|_{-\pi/4}^0 = -\cos 0 - (-\cos(-\pi/4)) = -1 + \frac{1}{\sqrt2} = \frac{1 - \sqrt2}{\sqrt2} \approx -0.29.
$$

> Figure: the region below the $x$-axis between $-\frac\pi4$ (about $-0.79$) and 0, under $y = \sin x$.

We're computing the area of a region that lies below the $x$-axis, so we expect the answer to be negative. The estimate $-0.29$ seems very small but is in fact close to the correct value, as we see when we compare the shaded region to a rectangle with side lengths 0.5 and 0.4.

</details>
