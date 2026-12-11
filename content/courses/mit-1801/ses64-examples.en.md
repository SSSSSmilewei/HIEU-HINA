# Worked Example: The Normal Distribution via Simpson's Rule

> This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the solution.

This problem uses Simpson's rule to approximate a definite integral that is important in probability.

In the unit on probability we learned that, given a probability density function $f(x)$, one can find a probability by evaluating the definite integral

$$
P(a \le x \le b) = \int_a^b f(x)\,dx
$$

for the probability that $x$ lies between $a$ and $b$. Here we assume that the probability density function $f(x)$ has the property

$$
\int_{-\infty}^\infty f(x)\,dx = 1.
$$

In the next section we will show that $f(x) = \frac{1}{\sqrt\pi}e^{-x^2}$ is a probability density function with this property. For now, assume that the property holds.

**Problem:** Suppose the probability density function for the height of American men (measured in inches $x$) is approximately

$$
h(x) = \frac{1}{2.8\sqrt{2\pi}}e^{-(x - 69)^2/5.6}.
$$

- Use Simpson's rule to estimate the probability that an American man is between 5 and 6 feet tall.
- Use Simpson's rule to estimate the probability that an American man is over 8 feet tall.

<details>
<summary>Solution</summary>

For the first question, 5 feet = 60 inches and 6 feet = 72 inches, so we want to compute

$$
P(60 \le x \le 72) = \int_{60}^{72} h(x)\,dx = \int_{60}^{72} \frac{1}{2.8\sqrt{2\pi}}e^{-(x - 69)^2/5.6}\,dx.
$$

(Note: we have seen that $e^{-x^2}$ has no elementary antiderivative, so we cannot evaluate this definite integral directly with the Fundamental Theorem of Calculus. Some numerical integration is needed.)

Using a calculator, tabulate the values of $h(x)$ (to three significant figures):

| $x$ | $h(x)$ |
|---|---|
| 60 | $7.45 \times 10^{-8}$ |
| 62 | $2.26 \times 10^{-5}$ |
| 64 | $1.60 \times 10^{-3}$ |
| 66 | $2.86 \times 10^{-2}$ |
| 68 | 0.119 |
| 70 | 0.119 |
| 72 | $2.86 \times 10^{-2}$ |

Now apply Simpson's rule to estimate the definite integral as

$$
\frac{\Delta x}{3}\bigl(h(60) + 4h(62) + 2h(64) + 4h(66) + 2h(68) + 4h(70) + h(72)\bigr),
$$

where the width of each subinterval $\Delta x$ is 2 inches. The result is approximately 0.574 (that is, 57.4%).

For the second question, we need to make an assumption about the normal distribution, because strictly speaking the probability is given by

$$
P(96 < x < \infty) = \int_{96}^\infty h(x)\,dx
$$

We don't expect many people to be taller than 8 feet 4 inches. Indeed, $h(100)$ is extremely small, and $h$ is decreasing. So the integral above can be estimated to high accuracy by the definite integral from $x = 96$ to $x = 100$, which in turn can be estimated using Simpson's rule. Tabulate similar data:

| $x$ | $h(x)$ |
|---|---|
| 96 | $4.15 \times 10^{-58}$ |
| 98 | $8.55 \times 10^{-67}$ |
| 100 | $4.22 \times 10^{-76}$ |

Simpson's rule then estimates the integral as

$$
\int_{96}^{100} h(x)\,dx \approx \frac23\bigl(h(96) + 4h(98) + h(100)\bigr) = 2.77 \times 10^{-58}.
$$

This is an extremely small number, so even though the United States has over 300 million people, about half of them male, according to this model built on the normal distribution the chance of seeing someone over 8 feet tall is essentially zero.

(*Translator's note: strictly speaking, the coefficient and the exponent of the given $h(x)$ do not match: the exponent $-(x - 69)^2/5.6$ corresponds to a standard deviation $\sigma = \sqrt{2.8} \approx 1.67$ inches, while the coefficient $\frac{1}{2.8\sqrt{2\pi}}$ corresponds to $\sigma = 2.8$, so $\int_{-\infty}^\infty h(x)\,dx = \frac{1}{\sqrt{2.8}} \approx 0.60$, which is not 1. The point of this problem is to demonstrate the use of Simpson's rule; the numerical results should not be taken as real height statistics.*)

</details>
