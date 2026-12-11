# Worked Example: The Average Bank Balance

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

A sum of money $A_0$ is compounded continuously at interest rate $r$ and grows according to

$$
A(t) = A_0e^{rt} \qquad (t = \text{time in years})
$$

This gives the balance as a function of time.

a) What is the average balance in the bank over $T$ years?

b) Check your answer by substituting $A_0 = 100$ dollars, $r = 0.05$, $T = 1$. Does the result seem reasonable?

<details>
<summary>Solution</summary>

**a)** The average value of the function $f(x)$ over the interval $[a, b]$ is

$$
\frac{1}{b - a}\int_a^b f(x)\,dx.
$$

In our example, the function is $A(t) = A_0e^{rt}$ and the interval is $[0, T]$. Noting that an antiderivative of $e^{rt}$ is $\frac1re^{rt}$, we get

$$
\operatorname{Avg}(A) = \frac{1}{T - 0}\int_0^T A_0e^{rt}\,dt = A_0\frac{1}{rT}e^{rt}\Big|_0^T = \frac{A_0}{rT}\left(e^{rT} - e^0\right) = \frac{A_0}{rT}(e^{rT} - 1).
$$

This is the difference between the ending balance and the starting balance, divided by the interest rate times the time!

**b)** If $r = 0.05$ and $T = 1$, then

$$
\operatorname{Avg}(A) = \frac{100}{0.05}\left(e^{0.05} - 1\right) \approx 102.5 \text{ dollars}.
$$

This seems reasonable, because with simple interest (instead of continuous compounding) the starting balance would be 100 dollars and the ending balance would be 105 dollars.

</details>
