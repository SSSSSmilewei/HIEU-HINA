# Worked Example: How to Check Your Answer

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

While it may be difficult to solve a differential equation, it is fairly easy to see if a proposed solution is correct. Check the following results by plugging the proposed answer into the original equation.

a) $y = \dfrac13e^x$ is a solution to $4y'' - y = e^x$.

b) $y = \dfrac1x$ is a solution to $x^2\dfrac{d^2y}{dx^2} + 3x\dfrac{dy}{dx} + y = 0$.

<details>
<summary>Solution</summary>

**a)** If $y = \frac13e^x$, then $y' = \frac13e^x$ and $y'' = \frac13e^x$. We now plug these expressions in to the original equation:

$$
4y'' - y = 4\left(\frac13e^x\right) - \frac13e^x = \frac33e^x = e^x.
$$

It is true that $4y'' - y = e^x$ when $y = \frac13e^x$.

**b)** Here $y = x^{-1}$, $\dfrac{dy}{dx} = -x^{-2}$ and $\dfrac{d^2y}{dx^2} = 2x^{-3}$. Plugging in to the original equation we get:

$$
x^2\frac{d^2y}{dx^2} + 3x\frac{dy}{dx} + y = x^2 \cdot 2x^{-3} + 3x \cdot (-x^{-2}) + x^{-1} = 2x^{-1} - 3x^{-1} + x^{-1} = 0.
$$

Therefore $y = \dfrac1x$ is a solution to the differential equation.

</details>
