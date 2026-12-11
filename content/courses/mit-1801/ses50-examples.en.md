# Worked Example: Estimating ln 5

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

a) Use the Mean Value Theorem and the Fundamental Theorem of Calculus to find upper and lower bounds for $\displaystyle\int_1^5 \frac1x\,dx$.

b) Evaluate $\displaystyle\int_1^5 \frac1x\,dx$.

c) Is the answer to (a) a good estimate of the value of $\ln 5$?

<details>
<summary>Solution</summary>

**a)** The Mean Value Theorem tells us that if $F$ is differentiable for $a < x < b$ and continuous for $a \le x \le b$, then there is some value $c$ with $a < c < b$ such that

$$
\frac{F(b) - F(a)}{b - a} = F'(c).
$$

In our example, $F(b) - F(a) = \displaystyle\int_1^5 \frac1x\,dx$, and $F'(x) = \dfrac1x$. We care about the interval $[1, 5]$, so the Mean Value Theorem says that for some $c$ between 1 and 5,

$$
\frac{\int_1^5 \frac1x\,dx}{5 - 1} = \frac1c.
$$

In other words, for some $(1, 5)$ in $c$, $\displaystyle\int_1^5 \frac1x\,dx = \frac4c$.

Over the interval between 1 and 5, $F'(x) = \frac1x$ is largest at $x = 1$ and smallest at $x = 5$. The function $F'(x)$ decreases over the whole interval from 1 to 5, so for any $1 < c < 5$ satisfying $c$, we have $1 > \frac1c > \frac15$. This gives $4 > \displaystyle\int_1^5 \frac1x\,dx > \frac45$, or equivalently,

$$
0.8 < \int_1^5 \frac1x\,dx < 4.
$$

**b)**

$$
\int_1^5 \frac1x\,dx = \ln x\Big|_1^5 = \ln 5 - \ln 1 = \ln 5 \approx 1.609.
$$

In (a) we learned that the answer should lie between 0.8 and 4, so this is about right. You can also check by looking at the graph of $F'(x) = \frac1x$.

**c)** The lower bound $0.8 < \ln 5$ is somewhat useful, but the information $\ln 5 < 4$ is not very useful. Applying the function $e^x$ to both sides of this inequality with a calculator only gives $5 < e^4 \approx 55$.

The Mean Value Theorem gives upper and lower bounds, but they are not necessarily good for estimation. This is just one of many ways to find bounds.

</details>
