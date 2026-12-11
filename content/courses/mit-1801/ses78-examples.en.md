# Worked Example: Arc Length of y = ln x

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Express as an integral the arc length of the graph of $y = \ln x$ between $x = 1/10$ and $x = 1$. (You need not evaluate it.)

<details>
<summary>Solution</summary>

The arc length formula is $\displaystyle\int_{\text{start}}^{\text{end}} ds$.

If the arc is part of the graph of $y = f(x)$, then $ds = \sqrt{dx^2 + dy^2}$, or equivalently

$$
\frac{ds}{dx} = \sqrt{1 + \left(\frac{dy}{dx}\right)^2}.
$$

In our example, $y = \ln x$, $\dfrac{dy}{dx} = \dfrac1x$, so

$$
\text{arc length} = \int_{1/10}^1 \sqrt{1 + \left(\frac1x\right)^2}\,dx = \int_{1/10}^1 \frac{\sqrt{x^2 + 1}}{x}\,dx.
$$

If this integral is evaluated numerically or by other means, its value should turn out to be slightly larger than $|\ln(1/10)| = \ln(10)$. (The arc length cannot be less than the vertical distance traveled, $\ln 10$; the numerical value is about 2.53, while $\ln 10 \approx 2.30$.)

</details>
