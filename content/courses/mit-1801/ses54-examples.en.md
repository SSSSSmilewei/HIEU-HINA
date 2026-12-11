# Worked Example: Logarithms and Exponentials

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

a) Prove that for $x > 1$,

$$
a\int_{1/x}^1 \frac1t\,dt = \int_{(1/x)^a}^1 \frac1t\,dt.
$$

b) Let $x > 1$. What is the geometric interpretation of the result in (a)?

c) What does this tell you about the area between the graph of $\frac1x$ and the $x$-axis over the interval from 0 to 1?

<details>
<summary>Solution</summary>

**a)** Don't be frightened by the word “prove”: solving this problem only requires evaluating two definite integrals and observing that they are equal!

$$
a\int_{1/x}^1 \frac1t\,dt = a\ln t\Big|_{1/x}^1 = a(\ln 1 - \ln(1/x)) = -a\ln(1/x) = a\ln x,
$$

$$
\int_{(1/x)^a}^1 \frac1t\,dt = \ln t\Big|_{(1/x)^a}^1 = \ln 1 - \ln\left((1/x)^a\right) = -a\ln(1/x) = a\ln x.
$$

Evaluating these two definite integrals, we see that their values are equal.

**b)** Since $\displaystyle\int_c^1 \frac1t\,dt$ equals the area between the graph of $y = \frac1t$ and the $t$-axis over the interval from $c$ to 1, the answer to (a) tells us:

> $\frac1t$ the area under the graph of $(1/x)^a$ and 1 equals the area under it between $1/x$ and 1, multiplied by $a$.

**c)** As $a$ becomes very large, $(1/x)^a$ tends to 0. Even though the area under the graph of $\frac1t$ between $1/x$ and 1 is small, $a$ times that area still goes to infinity as $a$ does. In other words, the area between the graph of $\frac1x$ and the $x$-axis over the interval from 0 to 1 is **infinite**.

We will return to this when we discuss improper integrals near the end of the course.

</details>
