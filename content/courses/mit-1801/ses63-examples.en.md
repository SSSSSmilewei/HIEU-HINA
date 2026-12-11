# Worked Example: Numerical Integration

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

Compare the trapezoidal rule with a left Riemann sum. The information used to compute the area of each trapezoid (the two endpoints) is twice the information used to compute the area of each rectangle. This suggests that the result obtained using the trapezoidal rule with $n = 6$ should be about as accurate as the result obtained using a Riemann sum with $n = 12$.

a) Open the interactive demo **Riemann Sums** (see the “Interactive Demo” link at the bottom of the page). Set the function to $x^3 - 2x$ and choose the trapezoidal rule. Make sure that $n = 6$. Write down the demo's estimate of the integral.

b) Select “Evaluation point” to switch to a Riemann sum approximation. Move the slider to 0.5 so that the evaluation point is at the midpoint of each subinterval. Set $n = 12$ and write down the demo's estimate of the integral.

c) Compute $\displaystyle\int_{-1}^2 (x^3 - 2x)\,dx$ by hand. Is the $n = 12$ Riemann sum about as accurate as the $n = 6$ trapezoidal rule? Why or why not?

(If you cannot open the interactive demo, you can compute (a) and (b) yourself using the formulas.)

<details>
<summary>Solution</summary>

**a)** Estimate = 0.93750.

**b)** Estimate = 0.72656.

**c)**

$$
\int_{-1}^2 (x^3 - 2x)\,dx = \left[\frac14x^4 - x^2\right]_{-1}^2 = \left(\frac14 \cdot 16 - 4\right) - \left(\frac14 - 1\right) = \frac34 = 0.75.
$$

In this example, the Riemann sum gives a much more accurate estimate than the trapezoidal rule.

Although computing the area of a single trapezoid requires more information than computing the area of a single rectangle, the trapezoidal rule as a whole uses only one more piece of information than the left Riemann sum. Compare the two formulas:

$$
\text{trapezoidal rule estimate} = \Delta x\left(\frac{y_0}{2} + y_1 + y_2 + \cdots + y_{n-1} + \frac{y_n}{2}\right),
$$

$$
\text{left Riemann sum estimate} = \Delta x(y_0 + y_1 + y_2 + \cdots + y_{n-1}).
$$

When the number of subintervals $n$ is large enough, the trapezoidal rule gives a result very similar to the Riemann sum; verify this with the interactive demo. As Professor Jerison mentioned in lecture, the estimate given by the trapezoidal rule is exactly the average of the left and right Riemann sums.

In contrast, doubling the number of subintervals roughly doubles the amount of information used in the approximation, and hence greatly improves the likelihood of getting close to the exact answer.

(The Riemann sum here uses the midpoints, so it is called the “midpoint rule”; the midpoint rule is on its own much more accurate than Riemann sums using the left or right endpoints.)

</details>
